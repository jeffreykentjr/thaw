#!/usr/bin/env python3
"""Drive the two scientists of episodes/test_viewer_repel.toml through a
fixed script, so one short run shows every fauna look the viewer draws
(docs/reboot/art_design.md, ART-5). Free: no model calls.

The script, by tick (the leviathan in the outpost zone arrives on 30):
- 40: S0 repels it (one completion, one pip, the window draining);
- 100: S1 repels it too; the second completion inside the window drives
  the leviathan off;
- 150: S0 walks to zone 1 and stands still there, where a stalker lurks
  from tick 200: it hunts, strikes and retreats;
- 150: S1 walks to zone 4, where a second leviathan arrives on 400; S1
  repels it alone (one pip, which expires) and then walks to zone 3, where
  a stalker lurks from 600;
- the second leviathan departs on its own on 1301.

The sim runs synchronously (one tick at a time on request), so the run is
the same every time. The spectator stream goes wherever
THAW_SIM_EXTRA_ARGS points it (tools/viewer/record_art_fixtures.py).

Usage:
    python tools/viewer/fauna_fixture_driver.py [--config test_viewer_repel]
        [--until 1500]
"""

from __future__ import annotations

import argparse
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)

from openreward.server import ThawEnvironment  # noqa: E402


def move(x: float, y: float) -> dict:
    return {"Move": {"target": {"x": x, "y": y}}}


def repel(zone: int) -> dict:
    return {"Repel": {"zone": zone}}


# tick -> [(agent, action)]; zone positions from test_viewer_repel.toml.
SCRIPT: dict[int, list[tuple[int, dict]]] = {
    40: [(0, repel(0))],
    100: [(1, repel(0))],
    150: [(0, move(-120.0, 60.0)), (1, move(180.0, 30.0))],
    560: [(1, repel(4))],
    700: [(1, move(90.0, 30.0))],
}


def current_tick(env) -> int:
    obs = env.bridge.get_all_latest()
    return min((o.get("tick", 0) for o in obs.values()), default=0)


def advance_to(env, tick: int) -> None:
    now = current_tick(env)
    if tick > now:
        env.bridge.request_advance_ticks(tick - now)
    deadline = time.monotonic() + 30.0
    while current_tick(env) < tick and time.monotonic() < deadline:
        time.sleep(0.002)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", default="test_viewer_repel")
    ap.add_argument("--until", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    env = ThawEnvironment(
        task_spec={
            "config": args.config,
            "tick_rate": 60,
            "realtime": False,
            "seed": args.seed,
            "synchronous": True,
        },
    )
    try:
        env.setup()
        for tick in sorted(SCRIPT):
            advance_to(env, tick)
            for agent, action in SCRIPT[tick]:
                env.bridge.send_action(agent, action)
        advance_to(env, args.until)
        print(f"drove {args.config} to tick {current_tick(env)}")
    finally:
        env.teardown()


if __name__ == "__main__":
    main()
