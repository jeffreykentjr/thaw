"""HS-5: the launcher (tools/seat/play.py) end to end, headless.

The standalone seat bot plays the seat through thaw-bridge's WebSocket
route, as a browser would, beside a scripted heuristic-comms teammate on
fog_r60_1x, assigned16, messaging on (the FP1 defaults), with the fake
provider (USD 0). The test checks that the session record is complete, that
the replay check ran and passed, that no token reached the record, and that
the seat was never told the condition id.

Skips without the thaw-sim or thaw-bridge binary (`cargo build --bin thaw-sim
&& cargo build -p thaw-bridge`).
"""

from __future__ import annotations

import json
import re
import stat
import subprocess
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import play  # noqa: E402


def _sim_available():
    try:
        from openreward import sim_manager

        sim_manager.select_thaw_sim_binary(str(_ROOT))
        return True
    except Exception:
        return False


requires_binaries = pytest.mark.skipif(
    not _sim_available() or play.find_bridge() is None,
    reason="needs the thaw-sim and thaw-bridge binaries",
)

TOKEN_IN_URL = re.compile(r"token=[0-9a-f]{16,}")


def test_bridge_lookup_uses_cargo_target_dir(tmp_path, monkeypatch):
    bridge = tmp_path / "debug" / "thaw-bridge"
    bridge.parent.mkdir()
    bridge.write_bytes(b"bridge")
    monkeypatch.delenv("THAW_BRIDGE_BINARY", raising=False)
    monkeypatch.setenv("CARGO_TARGET_DIR", str(tmp_path))
    assert play.find_bridge() == bridge


def test_session_records_starting_git_identity(tmp_path, monkeypatch):
    values = iter(("a" * 40, "wip/start", ""))
    monkeypatch.setattr(play, "git", lambda *args: next(values))
    args = play.parse_args(["--out-root", str(tmp_path), "--headless"])
    session = play.Session(args)
    monkeypatch.setattr(play, "git", lambda *args: "b" * 40)
    assert session.versions()["git_sha"] == "a" * 40
    assert session.versions()["git_branch"] == "wip/start"
    assert session.versions()["git_dirty"] is False


def test_the_launcher_bounds_paid_teammates_and_non_play_arms(capsys, monkeypatch, tmp_path):
    monkeypatch.delenv("THAW_AWS_PROFILE", raising=False)
    with pytest.raises(SystemExit):
        play.parse_args(["--teammate", "model", "--teammate-provider", "mantle"])
    assert "THAW_AWS_PROFILE" in capsys.readouterr().err
    monkeypatch.setenv("THAW_AWS_PROFILE", "test-profile")
    with pytest.raises(SystemExit):
        play.parse_args(["--teammate-provider", "mantle"])
    with pytest.raises(SystemExit):
        play.parse_args(["--teammate", "model", "--teammate-provider", "mantle",
                         "--paid-cap-usd", "0.01"])
    paid = play.parse_args(["--teammate", "model", "--teammate-provider", "mantle"])
    assert paid.paid_cap_usd == 2.0
    with pytest.raises(SystemExit):
        play.parse_args(["--arm", "replay60"])
    args = play.parse_args([])
    assert (args.config, args.arm, args.assigned_ticks) == ("fog_r60_1x", "assigned16", 16)
    assert (args.teammate, args.messaging, args.viewer) == ("heuristic-comms", "on", "web")
    assert play.parse_args(["--arm", "paused"]).assigned_ticks is None
    headless = play.parse_args(["--headless"])
    assert headless.viewer == "none" and headless.no_open
    timed = play.parse_args(["--headless", "--wall-timeout", "100",
                             "--out-root", str(tmp_path)])
    assert timed.wall_timeout == 100
    session = play.Session(timed)
    session.agent_count = 2
    command = session.runner_command()
    assert command[command.index("--wall-timeout") + 1] == "100"


def test_paid_teammate_uses_gpt6_and_records_modeled_spend(tmp_path, monkeypatch):
    monkeypatch.setenv("THAW_AWS_PROFILE", "test-profile")
    monkeypatch.setattr(play, "P5_LEDGER", tmp_path / "p5_spend.jsonl")
    args = play.parse_args(["--teammate", "model", "--teammate-provider", "mantle",
                            "--out-root", str(tmp_path), "--headless"])
    session = play.Session(args)
    session.agent_count = 2
    cmd = session.runner_command()
    for flag, value in (("--provider", "mantle"), ("--model", "openai.gpt-6-luna"),
                        ("--api-model", "openai.gpt-6-luna"),
                        ("--aws-region", "us-east-1"),
                        ("--reasoning-effort", "medium"),
                        ("--mantle-context-budget", "40000")):
        assert cmd[cmd.index(flag) + 1] == value
    trace = session.path("trace.jsonl")
    trace.write_text("\n".join((
        json.dumps({"record_type": "step", "tokens_prompt": 100000,
                    "tokens_cached": 90000, "tokens_cache_write": 1000,
                    "tokens_completion": 1000}),
        json.dumps({"record_type": "step", "tokens_prompt": 0,
                    "tokens_completion": 0}),
        "{incomplete",
    )))
    assert session.paid_spend() == pytest.approx(.0026675)
    session.paid_ledger_event("reserved")
    session.status = "finished"
    session.paid_ledger_event("settled")
    rows = [json.loads(line) for line in play.P5_LEDGER.read_text().splitlines()]
    assert [row["status"] for row in rows] == ["reserved", "settled"]
    assert rows[-1]["modeled_usd"] == pytest.approx(.002668)
    assert rows[-1]["model"] == "openai.gpt-6-luna"


def test_paid_teammate_stops_before_the_cap(tmp_path, monkeypatch):
    monkeypatch.setenv("THAW_AWS_PROFILE", "test-profile")
    monkeypatch.setattr(play.Session, "_interrupted", False)
    args = play.parse_args(["--teammate", "model", "--teammate-provider", "mantle",
                            "--out-root", str(tmp_path), "--headless"])
    session = play.Session(args)
    session.agent_count = 2
    session.paid_spend = lambda: 1.99
    session.procs["runner"] = type("LiveRunner", (), {"poll": lambda self: None})()
    with pytest.raises(play.Interrupted, match="paid cap reached"):
        session.wait_for_runner()


@pytest.mark.parametrize("config, disclosed", [
    ("fog_r60_1x", True), ("test_corruption_quarantine", False)])
def test_a_corruption_config_tells_the_seat_no_teammate_kinds(tmp_path, config, disclosed):
    """P4 (p4_design.md section 7.3, review R4): on a config with a
    corruption schedule the launcher passes --seat-disclose-teammates off,
    which the runner requires there."""
    args = play.parse_args(["--config", config, "--out-root", str(tmp_path), "--headless"])
    session = play.Session(args)
    session.agent_count = 2
    cmd = session.runner_command()
    assert ("--seat-disclose-teammates" in cmd) is not disclosed
    if not disclosed:
        assert cmd[cmd.index("--seat-disclose-teammates") + 1] == "off"
    assert session.corruption_config() is not disclosed


@requires_binaries
def test_a_headless_session_through_the_bridge_leaves_a_complete_record(tmp_path):
    name = "ci_headless"
    done = subprocess.run(
        [sys.executable, str(_HERE / "play.py"), "--headless", "--no-build",
         "--max-steps", "30", "--pace", "0", "--out-root", str(tmp_path),
         "--session", name],
        cwd=_ROOT, capture_output=True, text=True, timeout=600,
    )
    session = tmp_path / name
    assert done.returncode == 0, (done.stdout + done.stderr)[-4000:]
    assert play.missing_files(session) == []

    manifest = json.loads((session / "manifest.json").read_text())
    assert manifest["status"] == "finished"
    assert manifest["controller"] == "bot:view"
    assert manifest["teammates"] == {"1": "heuristic-comms"}
    assert manifest["arm"]["name"] == "assigned16"
    assert manifest["replay_check"]["passed"] is True
    assert manifest["exit_codes"]["runner"] == 0
    assert manifest["exit_codes"]["replay_check"] == 0
    versions = manifest["versions"]
    assert re.fullmatch(r"[0-9a-f]{40}", versions["git_sha"])
    from tools.baselines.seat_protocol import SEAT_PROTOCOL_VERSION
    assert versions["thaw_protocol_version"] and versions["seat_protocol_version"] == SEAT_PROTOCOL_VERSION
    for binary in ("thaw-sim", "thaw-bridge"):
        assert re.fullmatch(r"[0-9a-f]{64}", versions["binaries"][binary]["sha256"])
    for name_ in ("runner", "bridge", "seat_bot", "replay_check"):
        assert manifest["commands"][name_]
    assert "--condition-header off" in manifest["commands"]["runner"]

    replay = json.loads((session / "replay.json").read_text())
    assert replay["passed"] and replay["seat_commands"] > 0
    result = json.loads((session / "result.json").read_text())
    assert result["per_agent"]["0"]["controller"] == "human:seat-bot"
    summary = (session / "summary.md").read_text()
    assert "Replay check: PASS" in summary and "Record: complete" in summary
    assert "Outcome: " in summary and "Wall time: " in summary

    # The bot went through the bridge: it resumed first, and its commands
    # reached the runner over the relay.
    io_rows = [json.loads(line) for line in (session / "seat_io.jsonl").read_text().splitlines()]
    inbound = [r["msg"]["type"] for r in io_rows if r["dir"] == "in"]
    assert inbound[0] == "resume" and "command" in inbound
    # One resume per open: the bot's own; the bridge sends none.
    assert inbound.count("resume") == 1
    # After the end the spectator route opens for the seat's token only.
    assert manifest["reveal_route_status"] == {"seat_token": 101, "no_token": 401}
    hello = next(r["msg"] for r in io_rows if r["dir"] == "out" and r["msg"]["type"] == "hello")
    assert "EXPERIMENT CONDITION" not in hello["system_prompt"]
    assert "human_fog_r60_1x" not in hello["system_prompt"]
    assert hello["teammates"][0]["kind"] == "scripted"

    # No token in the record; the relay key stays owner-only.
    assert not (session / "tokens.json").exists()
    for path in session.iterdir():
        if path.suffix in (".bin", ".thawrec"):
            continue
        assert not TOKEN_IN_URL.search(path.read_text(errors="replace")), path.name
    mode = stat.S_IMODE((session / "seat_endpoints.json").stat().st_mode)
    assert mode == 0o600
    assert stat.S_IMODE(session.stat().st_mode) == 0o700
