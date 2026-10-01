"""HS-4b end to end: the viewer's input layer plays a human seat.

The real per-agent runner runs `fog_r60_1x` with a human seat 0 beside a
scripted heuristic-comms teammate on the assigned clock with messaging. A
WebSocket front door reaches its seat socket: thaw-bridge's seat route when
the built bridge has one (HS-3), else `seat_ws_relay.py`, a direct relay.
Then the viewer's test `seat::e2e::seat_input_e2e` connects the viewer's
own link and, at each turn, plays scripted gestures through its input layer,
each sent at once with no confirmation step (a click on a zone, a claim
from the composer, a wait and then a shift-click into the queue while the
world runs, an explicit wait, move mode with a typed zone), and waits until
done after that.

The runner's trace must record each gesture as the seat's row: the same
tool and arguments the viewer sent, with the viewer's source (click, key,
composer), the queued move released later with source queue, and the
automatic waits with source auto.

Skips without the thaw-sim binary or cargo. The first run compiles the
viewer's tests, which takes a few minutes.

  .venv/bin/python -m pytest -q tools/viewer/test_seat_input_e2e.py
"""

from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_HERE))

import seat_ws_relay  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


def _bridge_with_seat_route() -> Path | None:
    """The built thaw-bridge, when it has the seat route (HS-3)."""
    for profile in ("debug", "release"):
        path = _ROOT / "target" / profile / "thaw-bridge"
        if not path.exists():
            continue
        try:
            text = subprocess.run([str(path), "--help"], capture_output=True, text=True,
                                  timeout=10).stdout
        except (OSError, subprocess.TimeoutExpired):
            continue
        if "--seat-endpoints" in text:
            return path
    return None


requires = pytest.mark.skipif(
    not _sim_binary_available() or shutil.which("cargo") is None,
    reason="needs the thaw-sim binary and cargo",
)


class FrontDoor:
    """The bridge's seat route, or the direct relay."""

    def __init__(self, tmp_path, endpoints):
        self.bridge = _bridge_with_seat_route()
        self.proc = None
        self.relay = None
        if self.bridge is not None:
            token = secrets.token_hex(16)
            tokens = tmp_path / "tokens.json"
            tokens.write_text(json.dumps({"seats": {"0": token},
                                          "observer": secrets.token_hex(16)}))
            self.proc = subprocess.Popen(
                [str(self.bridge), "--spectate", "tcp://127.0.0.1:1",
                 "--listen", "127.0.0.1:0", "--seat-tokens", str(tokens),
                 "--seat-endpoints", str(endpoints), "--stats-every", "0",
                 "--seat-wait-s", "300"],
                stdout=subprocess.PIPE, stderr=open(tmp_path / "bridge.log", "w"), text=True,
            )
            line = self.proc.stdout.readline()
            assert "-> ws://" in line, line
            addr = line.strip().rsplit("ws://", 1)[1]
            self.url = f"ws://{addr}/seat/0?token={token}"
            self.kind = "bridge"
        else:
            self.relay = seat_ws_relay.Relay(endpoints)
            self.url = self.relay.url(0)
            self.kind = "relay"

    def close(self):
        if self.proc is not None:
            self.proc.kill()
            self.proc.wait(timeout=10)
        if self.relay is not None:
            self.relay.close()


def _args(row):
    raw = row.get("tool_args_json")
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return raw
    if isinstance(raw, dict):
        raw = {k: v for k, v in raw.items() if k != "agent_id"}
    return raw


@requires
def test_the_viewers_gestures_land_as_seat_rows(tmp_path):
    endpoints = tmp_path / "seat.json"
    trace = tmp_path / "trace.jsonl"
    report = tmp_path / "viewer_sent.json"
    runner = subprocess.Popen(
        [sys.executable, str(_ROOT / "tools" / "baselines" / "llm_agent.py"),
         "--provider", "fake", "--model", "openai.gpt-5.6-fake",
         "--config", "fog_r60_1x", "--seed", "1",
         "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
         "--architecture", "per-agent", "--max-steps", "40", "--per-agent-serial",
         "--messaging", "on", "--scripted-seat", "1:heuristic-comms",
         "--human-seat", "0", "--assigned-latency-ticks", "16",
         "--seat-pace-tps", "2000", "--seat-abandon-s", "120",
         "--seat-endpoints-file", str(endpoints), "--step-log", str(trace)],
        cwd=str(_ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    door = None
    try:
        door = FrontDoor(tmp_path, endpoints)
        env = dict(os.environ, THAW_SEAT_E2E_URL=door.url, THAW_SEAT_E2E_OUT=str(report),
                   THAW_SEAT_E2E_TIMEOUT_S="300")
        viewer = subprocess.run(
            ["cargo", "test", "--manifest-path", str(_ROOT / "thaw-viewer" / "Cargo.toml"),
             "seat::e2e::seat_input_e2e", "--", "--ignored", "--exact", "--nocapture"],
            cwd=str(_ROOT / "thaw-viewer"), env=env, capture_output=True, text=True,
            timeout=1800,
        )
        assert viewer.returncode == 0, (viewer.stdout + viewer.stderr)[-4000:]
        out, _ = runner.communicate(timeout=300)
    finally:
        if runner.poll() is None:
            runner.kill()
        if door is not None:
            door.close()
    assert runner.returncode == 0, out[-3000:]
    result = json.loads([line for line in out.splitlines()
                         if line.startswith("RESULT_JSON: ")][0][len("RESULT_JSON: "):])
    sent = json.loads(report.read_text())["sent"]
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line.strip()]
    # The seat's decision rows (control rows such as seat_attached carry no
    # source and consume no step).
    seat_rows = [r for r in rows if r.get("record_type") == "step" and r.get("agent_id") == 0
                 and r.get("seat") == "human" and r.get("seat_source")]
    assert seat_rows, "no seat rows in the trace"

    # Every gesture the viewer sent to answer a turn is one seat row, in
    # order, with its tool, arguments and source.
    answered = [s for s in sent if not s["queued"]]
    person = [r for r in seat_rows if r.get("seat_source") in ("click", "key", "composer")]
    assert [(r["action_name"], _args(r), r["seat_source"]) for r in person] == [
        (s["tool"], s["arguments"], s["source"]) for s in answered
    ], (person, answered)
    sources = {s["source"] for s in answered}
    assert {"click", "key", "composer"} <= sources, sources
    tools = [s["tool"] for s in answered]
    for tool in ("move_to", "send_message", "wait_for", "advance_ticks"):
        assert tool in tools, tools

    # The queued move, released later by the runner with source queue.
    queued = [s for s in sent if s["queued"]]
    assert len(queued) == 1 and queued[0]["tool"] == "move_to", queued
    released = [r for r in seat_rows if r.get("seat_source") == "queue"]
    assert [(r["action_name"], _args(r)) for r in released] == [
        (queued[0]["tool"], queued[0]["arguments"])
    ]
    # The automatic waits after commands, answered by the runner.
    assert any(r.get("seat_source") == "auto" for r in seat_rows)
    # Each seat row names its turn once.
    ids = [r["seat_turn_id"] for r in seat_rows]
    assert len(ids) == len(set(ids))
    block = result["per_agent"]["0"]
    assert block["controller"] == "human:anon"
    assert block["seat_answered_by"].get("click", 0) >= 1
    assert block["seat_answered_by"].get("composer", 0) == 1
    print(f"front door: {door.kind}; {len(seat_rows)} seat rows; "
          f"{len(answered)} answered by the viewer, {len(released)} from its queue")
