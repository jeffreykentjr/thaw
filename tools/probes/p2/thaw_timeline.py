#!/usr/bin/env python3
"""Replay the thaw front of an episode config in Python (P2 design probe).

Mirrors advance_thaw and tick_base (thaw-sim/src/systems/simulation.rs:223
and :4140) in float64: per-zone thaw level, the tick each thaw-gated node
unlocks, when each zone's biosphere activity and comm interference start,
and the drain multiplier over the episode. The sim runs in f32, so ticks can
differ by a few from the sim's.

    .venv/bin/python tools/probes/p2/thaw_timeline.py thaw_econ133_1x
"""

from __future__ import annotations

import math
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main() -> int:
    name = sys.argv[1]
    with (ROOT / "episodes" / f"{name}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    thaw = cfg["thaw"]
    zones = {
        z["zone_id"]: [z["position"]["x"], z["position"]["y"], z.get("initial_thaw_level", 0.0)]
        for z in cfg["map"]["zones"]
    }
    influence = {}
    for zid, (x, y, _) in zones.items():
        total = 0.0
        for c in thaw["thaw_centers"]:
            d = max(math.hypot(x - c["position"]["x"], y - c["position"]["y"]), 1.0)
            total += c["intensity"] / (1.0 + d * 0.01)
        influence[zid] = total
    level = {zid: v[2] for zid, v in zones.items()}
    gates = [
        (r["zone_id"], r["resource_type"], r["requires_thaw_level"])
        for r in cfg["resources"] if r["requires_thaw_level"] > 0
    ]
    unlocked = {}
    marks = {}
    drain = {}
    horizon = int(cfg["max_ticks"])
    for tick in range(horizon):
        rate = thaw["thaw_rate"] + thaw["acceleration"] * tick
        for zid in level:
            level[zid] = min(1.0, level[zid] + influence[zid] * rate)
            for mark in (0.3, 0.5, 0.7, 1.0):
                if level[zid] >= mark and (zid, mark) not in marks:
                    marks[(zid, mark)] = tick
        for g in gates:
            if g not in unlocked and level[g[0]] >= g[2]:
                unlocked[g] = tick
        if tick % 1000 == 0 or tick == horizon - 1:
            drain[tick] = 1.0 + 0.5 * sum(level.values()) / len(level)
    print(f"{name}: thaw_rate {thaw['thaw_rate']:.3g}, acceleration {thaw['acceleration']:.3g}")
    print("zone influence and the tick each thaw mark is crossed (0.3 thawing, "
          "0.5 gate, 0.7 thawed and biosphere on, 1.0 full interference):")
    for zid in sorted(zones):
        crossings = ", ".join(
            f"{m}: {marks.get((zid, m), '-')}" for m in (0.3, 0.5, 0.7, 1.0)
        )
        print(f"  zone {zid}: influence {influence[zid]:.3f}; {crossings}; final {level[zid]:.3f}")
    print("thaw-gated nodes:")
    for g in gates:
        print(f"  zone {g[0]} {g[1]} requires {g[2]}: unlocks at tick {unlocked.get(g, 'never')}")
    print("drain multiplier (1 + 0.5 * mean zone thaw):")
    print("  " + ", ".join(f"{t}: {v:.3f}" for t, v in sorted(drain.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
