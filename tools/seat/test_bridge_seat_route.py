"""HS-3: the seat route of thaw-bridge with the real runner
(docs/reboot/human_seat_design.md sections 6.4 and 15).

The runner runs in process with the fake provider (USD 0); the seat bot
reaches its seat over WebSocket through a thaw-bridge process, as a browser
would. The Rust tests in thaw-bridge/src/seat.rs cover the framing, the
tokens, takeover and the queue against a fake runner; these check the whole
path:

- the trace through the bridge is the direct-socket trace (the same bot
  answering over the runner's ROUTER), decision for decision, with the same
  turns and results reaching the seat;
- the handshake refusals (401, 404, 403 on the spectator route before the
  end) and the spectator route opening for the seat's token after it;
- an out-of-process runner, a browser-like client that reads its turn and
  goes away (detach), and the standalone bot taking over from it (resume
  resends the open turn).

Skips without the thaw-sim or thaw-bridge binary (`cargo build -p
thaw-bridge`).
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
_BASELINES = _ROOT / "tools" / "baselines"
sys.path.insert(0, str(_BASELINES))
sys.path.insert(0, str(_ROOT))

import llm_agent  # noqa: E402
import seat_bot  # noqa: E402
import ws_client  # noqa: E402

FOG_CONFIG = "fog_r60_1x"


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


def find_bridge_binary() -> Path | None:
    """THAW_BRIDGE_BINARY, else the debug build, else the release build."""
    explicit = os.environ.get("THAW_BRIDGE_BINARY")
    if explicit:
        return Path(explicit) if Path(explicit).is_file() else None
    for profile in ("debug", "release"):
        path = _ROOT / "target" / profile / "thaw-bridge"
        if path.is_file():
            return path
    return None


requires_bridge = pytest.mark.skipif(
    not _sim_binary_available() or find_bridge_binary() is None,
    reason="needs the thaw-sim and thaw-bridge binaries (cargo build -p thaw-bridge)",
)


class Bridge:
    """A thaw-bridge process serving one session's seats."""

    def __init__(self, tmp_path, endpoints, seats=(0,)):
        self.tokens = {seat: secrets.token_hex(16) for seat in seats}
        self.observer = secrets.token_hex(16)
        tokens_file = tmp_path / "tokens.json"
        tokens_file.write_text(json.dumps({
            "seats": {str(seat): token for seat, token in self.tokens.items()},
            "observer": self.observer,
        }))
        self.log = tmp_path / "bridge.log"
        self.proc = subprocess.Popen(
            [str(find_bridge_binary()), "--spectate", "tcp://127.0.0.1:1",
             "--listen", "127.0.0.1:0", "--seat-tokens", str(tokens_file),
             "--seat-endpoints", str(endpoints), "--stats-every", "0",
             "--seat-wait-s", "300"],
            stdout=subprocess.PIPE, stderr=open(self.log, "w"), text=True,
        )
        line = self.proc.stdout.readline()
        assert "-> ws://" in line, line
        self.addr = line.strip().rsplit("ws://", 1)[1]

    def url(self, path):
        return f"ws://{self.addr}{path}"

    def seat_url(self, seat=0, token=None):
        return self.url(f"/seat/{seat}?token={token or self.tokens[seat]}")

    def status(self, path):
        """The HTTP status of an upgrade to path (101 when accepted)."""
        try:
            ws = ws_client.WebSocket.connect(self.url(path), timeout=10)
        except ws_client.HandshakeRefused as refused:
            return refused.status
        ws.close()
        return 101

    def close(self):
        self.proc.kill()
        self.proc.wait(timeout=10)


def _run(tmp_path, *, tag, extra_args, max_steps=40):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", FOG_CONFIG, "--seed", "1",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", "heuristic-mem",
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"bridge_seat/{tag}/seed-1", "--per-agent-serial", *extra_args,
    ]
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [line for line in out.getvalue().splitlines() if line.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-3000:]
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line.strip()]
    io_rows = [json.loads(line) for line in
               Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
    return result, [r for r in rows if r.get("record_type") == "step"], io_rows


# What each scientist did and got back, with the seat's decision fields;
# wall times, reasoning text and the view on screen (its seq depends on
# pings) are left out.
PROJECTION = ("agent_id", "step", "tick_before", "tick_after", "action_name",
              "tool_args_json", "action_result", "action_valid", "tool_result_content",
              "inbox_rendered", "message_receipts", "known_nodes",
              "seat", "seat_source", "seat_turn_id", "decided_tick", "land_tick")


def _decisions(steps):
    return [
        tuple(json.dumps(r.get(k), sort_keys=True) for k in PROJECTION)
        for r in steps if not str(r.get("action_name")).startswith("seat_")
    ]


def _seat_story(io_rows):
    """The logical turns and results sent to the seat, without delivery time.

    The runner resends the open turn after a client's resume, so a turn
    queued before the client attached can reach it twice. The resend has the
    same turn id but may have different reminder and timeout countdowns.
    Reminder delivery also depends on wall time, while the client answers
    each turn id once. Compare each turn's decision fields once, and keep the
    exact result and end messages in their original order."""
    story = []
    seen_turns = {}
    for row in io_rows:
        message = row["msg"]
        if row["dir"] != "out" or message.get("type") not in ("turn", "result", "end"):
            continue
        if message["type"] == "turn":
            entry = json.dumps({k: message[k] for k in (
                "type", "turn_id", "tick", "reason", "tools", "queue_len")},
                sort_keys=True)
            turn_id = message["turn_id"]
            if turn_id in seen_turns:
                assert seen_turns[turn_id] == entry
                continue
            seen_turns[turn_id] = entry
        else:
            entry = json.dumps({k: v for k, v in message.items() if k != "seq"},
                               sort_keys=True)
        story.append(entry)
    return story


def test_seat_story_collapses_resends_without_hiding_result_order():
    turn = {"type": "turn", "seq": 1, "turn_id": 1, "tick": 1,
            "reason": "start", "tools": ["move_to"], "queue_len": 0,
            "reminder_in_s": 60.0, "timeout_in_s": 600.0, "reminded": False}
    resend = {**turn, "seq": 3, "reminder_in_s": 59.95,
              "timeout_in_s": 599.95}
    result = {"type": "result", "seq": 4, "turn_id": 1, "content": "moved"}
    direct = [{"dir": "out", "msg": turn}, {"dir": "out", "msg": result}]
    via_bridge = [{"dir": "out", "msg": turn},
                  {"dir": "out", "msg": resend},
                  {"dir": "out", "msg": result}]
    assert _seat_story(via_bridge) == _seat_story(direct)
    assert _seat_story(direct[:-1]) != _seat_story(direct)
    assert _seat_story(direct[::-1]) != _seat_story(direct)


SEAT = ("--human-seat", "0", "--seat-auto-wait", "off", "--seat-pace-tps", "0")
BASE = ("--messaging", "on", "--assigned-latency-ticks", "16",
        "--scripted-seat", "1:heuristic-comms")


@requires_bridge
def test_the_bridge_reproduces_the_direct_socket_trace(tmp_path):
    endpoints = tmp_path / "seat.json"
    bridge = Bridge(tmp_path, endpoints)
    try:
        # Refused in the handshake, before any runner exists.
        assert bridge.status(f"/seat/0?token={'0' * 32}") == 401
        assert bridge.status("/seat/0") == 401
        assert bridge.status(f"/seat/3?token={bridge.tokens[0]}") == 404
        assert bridge.status(f"/elsewhere?token={bridge.tokens[0]}") == 404
        assert bridge.status(f"/spectate?token={bridge.tokens[0]}") == 403
        assert bridge.status("/spectate") == 401
        assert bridge.status(f"/spectate?token={bridge.observer}") == 101

        via, steps_via, io_via = _run(tmp_path, tag="via_bridge", extra_args=(
            *BASE, *SEAT, "--seat-bot", "heuristic-comms",
            "--seat-endpoints-file", str(endpoints),
            "--seat-bot-url", bridge.seat_url(),
        ))
        direct, steps_direct, io_direct = _run(tmp_path, tag="direct", extra_args=(
            *BASE, *SEAT, "--seat-bot", "heuristic-comms",
        ))

        a, b = _decisions(steps_via), _decisions(steps_direct)
        assert len(a) == len(b) and len(a) > 40
        for index, (x, y) in enumerate(zip(a, b)):
            assert x == y, (index, [(k, u[:200], v[:200])
                                    for k, u, v in zip(PROJECTION, x, y) if u != v])
        assert _seat_story(io_via) == _seat_story(io_direct)
        for key in ("outcome", "survival_ticks", "total_reward"):
            assert via[key] == direct[key]
        block = via["per_agent"]["0"]
        assert block["controller"] == "bot:heuristic-comms"
        assert block["seat_answered_by"] == direct["per_agent"]["0"]["seat_answered_by"]
        assert block["seat_errors"] == {}
        # The bridge sends no resume of its own: the bot's was the only one,
        # one hello, as on the direct socket.
        hellos = [r for r in io_via if r["dir"] == "out" and r["msg"]["type"] == "hello"]
        assert len(hellos) == 1
        sent_in = [r["msg"]["type"] for r in io_via if r["dir"] == "in"]
        assert sent_in[0] == "resume" and "command" in sent_in

        # After the end: the seat's token opens the spectator route, and a
        # new seat connection gets the kept hello and end.
        assert bridge.status(f"/spectate?token={bridge.tokens[0]}") == 101
        late = ws_client.WebSocket.connect(bridge.seat_url(), timeout=10)
        kinds = []
        for _ in range(2):
            kind, text = late.recv(timeout=10)
            assert kind == "text"
            kinds.append(json.loads(text)["type"])
        late.close()
        assert kinds == ["hello", "end"]
        log = bridge.log.read_text()
        assert bridge.tokens[0] not in log and bridge.observer not in log
    finally:
        bridge.close()


@requires_bridge
def test_a_client_that_leaves_and_the_standalone_bot_through_the_bridge(tmp_path):
    """The runner in its own process. A browser-like client reads its first
    turn and closes (the runner hears detach and holds the clock); the
    standalone bot then connects, the runner resends the open turn with its
    id unchanged, and the bot plays the episode out."""
    endpoints = tmp_path / "seat.json"
    trace = tmp_path / "trace_oop.jsonl"
    bridge = Bridge(tmp_path, endpoints)
    cmd = [
        sys.executable, str(_BASELINES / "llm_agent.py"), "--provider", "fake",
        "--model", "openai.gpt-5.6-fake", "--config", FOG_CONFIG, "--seed", "2",
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--max-steps", "12", "--per-agent-serial",
        "--scripted-seat", "1:heuristic-mem", "--human-seat", "0",
        "--assigned-latency-ticks", "16", "--seat-pace-tps", "2000",
        "--seat-endpoints-file", str(endpoints), "--step-log", str(trace),
    ]
    proc = subprocess.Popen(cmd, cwd=str(_ROOT), stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    try:
        first = ws_client.WebSocket.connect(bridge.seat_url(), timeout=60)
        # The client resumes itself, first thing, as the viewer does.
        first.send_text(json.dumps({"type": "resume", "last_seq": 0}))
        first_turn = None
        deadline = time.monotonic() + 120
        while first_turn is None and time.monotonic() < deadline:
            got = first.recv(timeout=1.0)
            if got and got[0] == "text":
                message = json.loads(got[1])
                if message["type"] == "turn":
                    first_turn = message
        assert first_turn is not None, "no turn reached the first client"
        first.close()
        code = seat_bot.main(["--url", bridge.seat_url(), "--timeout-s", "300"])
        out, _ = proc.communicate(timeout=300)
    finally:
        if proc.poll() is None:
            proc.kill()
        bridge.close()
    assert code == 0, out[-3000:]
    assert proc.returncode == 0, out[-3000:]
    result = json.loads([line for line in out.splitlines()
                         if line.startswith("RESULT_JSON: ")][0][len("RESULT_JSON: "):])
    block = result["per_agent"]["0"]
    assert block["seat_answered_by"].get("bot", 0) > 0
    assert block["seat_detaches"] >= 1
    io_rows = [json.loads(line) for line in
               Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
    turns = [r["msg"] for r in io_rows if r["dir"] == "out" and r["msg"]["type"] == "turn"]
    # The open turn was resent to the bot with its id unchanged, and the
    # bot's first command answered it.
    assert [t["turn_id"] for t in turns].count(first_turn["turn_id"]) >= 2
    commands = [r["msg"] for r in io_rows if r["dir"] == "in" and r["msg"]["type"] == "command"]
    assert commands[0]["turn_id"] == first_turn["turn_id"]
    steps = [json.loads(line) for line in trace.read_text().splitlines()
             if '"record_type": "step"' in line]
    assert any(r.get("action_name") == "seat_detached" for r in steps)


@requires_bridge
def test_interact_message_and_quarantine_cross_the_live_bridge(tmp_path):
    """Commands are chosen from seat offers, with effects in later views."""
    import toml
    from tools.seat import board_actions

    config = toml.load(_ROOT / "episodes" / "operate_ice_gate_dev.toml")
    config["agents"]["count"] = 2
    config["interactions"] = config["interactions"][:1]
    config["max_ticks"] = 120
    config["mode"] = "endurance"
    config.pop("scenario", None)
    config["corruption"] = toml.load(_ROOT / "episodes" / "test_corruption_quarantine.toml")["corruption"]
    config_path = tmp_path / "live_seat_actions.toml"
    config_path.write_text(toml.dumps(config))
    script = tmp_path / "idle.json"
    script.write_text(json.dumps(board_actions.idle_teammates(2)))
    trace = tmp_path / "actions.jsonl"

    class Brain:
        def __init__(self):
            self.sent = set()
            self.effects = set()

        def decide(self, turn, state):
            obs = (state.get("view") or {}).get("obs") or {}
            actions = obs.get("available_actions") or {}
            if "interact" in self.sent and any(r.get("route_id") == 0 and r.get("traversable")
                                                for r in obs.get("visible_routes") or []):
                self.effects.add("gate_open")
            if any(q.get("agent_id") == 1 and (q.get("until_tick") or 0) > obs.get("tick", 0)
                   for q in obs.get("quarantined_until") or []):
                self.effects.add("quarantined")
            if (obs.get("agent", {}).get("last_action_outcome") or {}).get("result") in ("started", "pending"):
                return "wait_for", {"max_ticks": 10}
            if "interact" not in self.sent and actions.get("can_interact"):
                self.sent.add("interact")
                return "interact", {"interaction_id": actions["can_interact"][0]["interaction_id"]}
            if "send_message" not in self.sent and actions.get("can_send_message"):
                self.sent.add("send_message")
                return "send_message", {"to": "all", "kind": "note", "note": "gate is open"}
            targets = (actions.get("can_quarantine") or {}).get("targets") or []
            if "quarantine" not in self.sent and 1 in targets:
                self.sent.add("quarantine")
                return "quarantine", {"target": 1}
            return "advance_ticks", {"ticks": 5}

    brain = Brain()
    bridge = Bridge(tmp_path, tmp_path / "seat.json")
    argv = ["llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
            "--config", str(config_path), "--seed", "3", "--synchronous", "--no-realtime",
            "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
            "--fake-policy", f"scripted:{script}", "--max-steps", "25", "--per-agent-serial",
            "--messaging", "on", "--seat-disclose-teammates", "off", *SEAT, "--seat-bot", "view",
            "--seat-endpoints-file", str(tmp_path / "seat.json"),
            "--seat-bot-url", bridge.seat_url(), "--step-log", str(trace)]
    try:
        with mock.patch.object(seat_bot, "ViewBrain", lambda: brain), \
                mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
            llm_agent.main()
        rows = [json.loads(line) for line in trace.read_text().splitlines()]
        calls = [r for r in rows if r.get("agent_id") == 0 and r.get("action_name") in brain.sent]
        assert {r["action_name"] for r in calls} == {"interact", "send_message", "quarantine"}
        assert all(r["seat_source"] == "bot" and r["action_valid"] for r in calls)
        assert {r["action_name"]: r["action_result"] for r in calls} == {
            "interact": "success", "send_message": "delivered", "quarantine": "started",
        }
        assert any(json.loads(r.get("tool_result_content") or "{}").get("agent", {})
                   .get("last_action_outcome", {}).get("detail", "").startswith("scientist 1 quarantined")
                   for r in rows if r.get("record_type") == "step" and r.get("agent_id") == 0)
        assert brain.effects == {"gate_open", "quarantined"}
        sent = next(r for r in calls if r["action_name"] == "send_message")
        assert "delivered" in sent["tool_result_content"]
        assert "gate is open" in sent["tool_args_json"]
        messages = [json.loads(line) for line in Path(str(trace) + ".seat_io.jsonl").read_text().splitlines()]
        assert any(r["dir"] == "out" and r["msg"].get("type") == "result"
                   and "delivered" in str(r["msg"]) for r in messages)
    finally:
        bridge.close()
