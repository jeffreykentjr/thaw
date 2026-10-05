#!/usr/bin/env python3
"""Record a short quake episode for the viewer's quake rubble.

No committed recording has a quake. This runs `episodes/quake_repair_dev.toml`
with a longer horizon (the quake lands at tick 570 and the config ends at
600, too soon to watch rubble settle), walks scientist 0 into the quake's
zone, and records the spectator stream through tick 900. The temporary
config is written as `episodes/zz_test_quake_<uuid>.toml` and removed after.

Usage (from the repository root, with a built sim):
    THAW_SIM_BINARY=target/release/thaw-sim \\
        .venv/bin/python tools/viewer/quake_demo.py --out thaw-viewer/tests/art_fixtures/art_quake.thawrec
    cd thaw-viewer && cargo run --release -- --frames tests/art_fixtures/art_quake.thawrec \\
        --camera follow --follow 0 --at-tick 600
"""

from __future__ import annotations

import argparse
import os
import shlex
import socket
import sys
import threading
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (ROOT, HERE):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import record_spectator  # noqa: E402

LAST_TICK = 900


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def tick(env) -> int:
    for _ in range(5000):
        o = env.bridge.get_latest_observation(0)
        if o is not None:
            return int(o.get("tick", 0))
        time.sleep(0.001)
    raise RuntimeError("no observation for scientist 0")


def advance(env, n: int):
    target = tick(env) + n
    env.bridge.request_advance_ticks(n)
    for _ in range(40000):
        if tick(env) >= target:
            return
        time.sleep(0.0005)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    out = args.out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    name = f"zz_test_quake_{uuid.uuid4().hex[:8]}"
    config = ROOT / "episodes" / f"{name}.toml"
    source = (ROOT / "episodes" / "quake_repair_dev.toml").read_text()
    config.write_text(source.replace("max_ticks = 600", f"max_ticks = {LAST_TICK + 50}"))
    port = free_port()
    stop = threading.Event()
    result: dict = {}

    def run_recorder():
        result["rec"] = record_spectator.record(
            f"tcp://127.0.0.1:{port}", out, idle_timeout=30.0, max_seconds=None, stop=stop)

    os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join([
        "--zmq-spectate", f"tcp://127.0.0.1:{port}", "--spectate-every", "1",
        "--spectate-name", "quake_repair_dev"])
    thread = threading.Thread(target=run_recorder, daemon=True)
    thread.start()
    time.sleep(0.5)
    from openreward.server import ThawEnvironment

    env = ThawEnvironment(task_spec={"config": name, "tick_rate": 60, "realtime": False,
                                     "seed": 42, "synchronous": True})
    try:
        env.setup()
        zone = next(z for z in env.episode_info["zones"] if int(z["zone_id"]) == 1)
        pos = zone.get("position") or {"x": zone["x"], "y": zone["y"]}
        advance(env, 1)
        env.bridge.send_action(0, {"Move": {"target": {"x": pos["x"], "y": pos["y"]}}})
        advance(env, LAST_TICK - tick(env))
    finally:
        env.teardown()
        stop.set()
        thread.join(timeout=40)
        config.unlink(missing_ok=True)
    frames = result["rec"].frames if result.get("rec") else 0
    print(f"{out}: {frames} frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
