#!/usr/bin/env python3
"""Write probe configs for the P2 matched-load scale ladder (p2_design.md,
appendix). From a two-scientist base, member N sets agents.count = N and
multiplies every subsystem drain and every node's quantity_max and regen_rate
by N / 2, so the load per scientist stays the base's. Output goes to
episodes/zz_probe_<name>.toml, which must be deleted after the probe and never
committed.

    .venv/bin/python tools/probes/p2/scale_probe_config.py econ_m133_b50_1x 4 scale4_e133b50

With a fourth argument "full", every subsystem's initial_buffer and
buffer_max and the outpost's processing_slots are scaled by N / 2 as well, so
the runway in ticks and the processing capacity per scientist also match the
base.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[3]
LANES = ("thermal", "power", "biofilter")


def main() -> int:
    base, n, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    full = len(sys.argv) > 4 and sys.argv[4] == "full"
    with (ROOT / "episodes" / f"{base}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    factor = n / 2.0
    cfg["agents"]["count"] = n
    for lane in LANES:
        cfg["outpost"][lane]["drain_rate"] *= factor
    if full:
        for lane in LANES:
            cfg["outpost"][lane]["initial_buffer"] *= factor
            cfg["outpost"][lane]["buffer_max"] *= factor
        cfg["outpost"]["processing_slots"] = round(
            cfg["outpost"]["processing_slots"] * factor
        )
    for node in cfg["resources"]:
        node["quantity_max"] *= factor
        node["regen_rate"] *= factor
    out = ROOT / "episodes" / f"zz_probe_{name}.toml"
    out.write_text(
        f"# P2 probe: {base} with {n} scientists, drains and node supply x "
        f"{factor}{' with buffers and processing slots' if full else ''}. Do not commit.\n\n" + toml.dumps(cfg),
        encoding="utf-8",
    )
    print(out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
