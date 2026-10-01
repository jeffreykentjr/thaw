#!/usr/bin/env python3
"""Record a short fog_r60_1x episode whose sends get every receipt status.

The controllers never send what the sim would refuse: openreward/server.py
checks a message's target, length and budget before it reaches the sim,
and the scripted fog controllers send only within budget to teammates in
range. So no recorded run has a no_bandwidth, too_long or out_of_range
receipt to look at. This script drives the sim through the raw action
socket instead and sends, in order:

  - scientist 0 at zone 1, scientist 1 at zone 6: a note from 0 to 1
    (out_of_range, charged);
  - a note over the sim's 120-byte limit (too_long, not charged);
  - six notes in one tick, the last ones past the budget (no_bandwidth);
  - both back at the outpost, a note from 1 to 0 (delivered, then
    rendered at the end).

It records the spectator stream, the metrics log and an action log in the
format tools/baselines/fog_memory.py writes (dispatch rows with a step,
send_message rows with message_receipts, read_inbox rows with
inbox_rendered), and builds the sidecar with build_sidecar.py. It is a
viewer fixture for the message layer (UI-5), not a controller.

Usage (from the repository root, with a built sim):
    THAW_SIM_BINARY=target/release/thaw-sim \\
        .venv/bin/python tools/viewer/receipt_demo.py --out-dir /tmp/receipts
    cd thaw-viewer && cargo run --release -- --frames /tmp/receipts/receipts.thawrec \\
        --layers messages --at-tick 409
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import socket
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (ROOT, HERE, ROOT / "tools" / "baselines", ROOT / "tools" / "experiments"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import record_spectator  # noqa: E402

CONFIG = "fog_r60_1x"
AGENTS = (0, 1)


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class Driver:
    """Raw actions on a synchronous sim, with an action log of what came
    back."""

    def __init__(self, env):
        self.env = env
        self.rows: list[dict] = []
        self.step = 0

    def obs(self, aid):
        for _ in range(5000):
            o = self.env.bridge.get_latest_observation(aid)
            if o is not None:
                return o
            time.sleep(0.001)
        raise RuntimeError(f"no observation for scientist {aid}")

    def tick(self) -> int:
        return max(int(self.obs(a).get("tick", 0)) for a in AGENTS)

    def advance(self, n: int):
        target = self.tick() + n
        self.env.bridge.request_advance_ticks(n)
        for _ in range(40000):
            if min(int(self.obs(a).get("tick", 0)) for a in AGENTS) >= target:
                break
            time.sleep(0.0005)
        self.collect()

    def collect(self):
        """Log what each scientist's observations brought since the last
        call: the messages it got (rendered at once) and its receipts."""
        for aid in AGENTS:
            got = self.env.bridge.drain_unread(aid)
            now = int(self.obs(aid).get("tick", 0))
            seqs: dict = {}
            rendered = []
            for m in got["messages"]:
                ident = (m.get("sender"), int(m.get("tick", 0) or 0))
                seq = seqs.get(ident, 0)
                seqs[ident] = seq + 1
                rendered.append({"from": ident[0], "tick": ident[1], "seq": seq,
                                 "kind": "note"})
            if rendered:
                self.rows.append({"record_type": "action", "agent_id": aid, "tick": now,
                                  "action_name": "read_inbox", "inbox_rendered": rendered})
            by_tick: dict = {}
            for r in got["receipts"]:
                by_tick.setdefault(int(r.get("tick", now)), []).append(r)
            for t in sorted(by_tick):
                self.rows.append({"record_type": "action", "agent_id": aid, "tick": t,
                                  "action_name": "send_message",
                                  "message_receipts": by_tick[t]})

    def dispatch(self, aid, name, payload, params):
        self.step += 1
        self.rows.append({"step": self.step, "agent_id": aid, "tick": self.tick(),
                          "action_name": name, "config": CONFIG, "params": params})
        self.env.bridge.send_action(aid, payload)

    def note(self, aid, text, target=None):
        from fog_memory import send_message_action

        return send_message_action(aid, self.tick(), {"Note": {"text": text}}, target)


def zone_position(zone: dict) -> dict:
    pos = zone.get("position") or {"x": zone.get("x"), "y": zone.get("y")}
    return {"x": pos["x"], "y": pos["y"]}


def drive(env) -> list[dict]:
    d = Driver(env)
    zones = {int(z["zone_id"]): z for z in env.episode_info["zones"]}

    def move(aid, zid):
        d.dispatch(aid, "move_to", {"Move": {"target": zone_position(zones[zid])}},
                   {"target_zone": zid})

    d.advance(1)
    move(0, 1)
    move(1, 6)
    d.advance(400)
    d.dispatch(0, "send_message", d.note(0, "ore at zone 1", target=1),
               {"to": 1, "kind": "note"})
    d.advance(2)
    d.dispatch(0, "send_message", d.note(0, "x" * 130), {"to": "all", "kind": "note"})
    d.advance(2)
    for i in range(5):
        env.bridge.send_action(0, d.note(0, f"burst {i} of five notes!"))
    d.dispatch(0, "send_message", d.note(0, "one note too many"),
               {"to": "all", "kind": "note"})
    d.advance(2)
    move(0, 0)
    move(1, 0)
    d.advance(500)
    d.dispatch(1, "send_message", d.note(1, "back at the outpost", target=0),
               {"to": 0, "kind": "note"})
    d.advance(300)
    return d.rows


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args(argv)
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    recording = out / "receipts.thawrec"
    actions = out / "receipts.actions.jsonl"
    metrics = out / "receipts.bin"
    port = free_port()
    stop = threading.Event()
    result: dict = {}

    def run_recorder():
        result["rec"] = record_spectator.record(
            f"tcp://127.0.0.1:{port}", recording, idle_timeout=30.0, max_seconds=None,
            stop=stop)

    os.environ["THAW_METRICS_PATH"] = str(metrics)
    os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join([
        "--zmq-spectate", f"tcp://127.0.0.1:{port}", "--spectate-every", "1",
        "--spectate-name", CONFIG])
    thread = threading.Thread(target=run_recorder, daemon=True)
    thread.start()
    time.sleep(0.5)
    from openreward.server import ThawEnvironment

    env = ThawEnvironment(task_spec={"config": CONFIG, "tick_rate": 60, "realtime": False,
                                     "seed": args.seed, "synchronous": True})
    env.setup()
    try:
        rows = drive(env)
    finally:
        env.teardown()
        stop.set()
        thread.join(timeout=40)
    actions.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    import build_sidecar

    sidecar = build_sidecar.build_from_files(
        recording=recording, action_log=actions, metrics=metrics, episode_config=CONFIG,
        controller="receipt_demo", clock="synchronous", messaging="on")
    path = build_sidecar.write_sidecar(sidecar, build_sidecar.sidecar_path_for(recording))
    statuses: dict = {}
    for r in sidecar:
        if r["kind"] == "message":
            statuses[r["status"]] = statuses.get(r["status"], 0) + 1
    print(json.dumps({"recording": str(recording), "sidecar": str(path),
                      "frames": result["rec"].frames if result.get("rec") else 0,
                      "statuses": statuses}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
