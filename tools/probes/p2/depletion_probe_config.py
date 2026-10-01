#!/usr/bin/env python3
"""Write probe configs for the P2 depletion candidates (p2_design.md,
appendix). Each applies nonstat_1x's transform (the zone-3 cryo node becomes
finite: quantity_max Q, regen 0) to a base config. Output goes to
episodes/zz_probe_<name>.toml, which must be deleted after the probe and never
committed.

    .venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 100 dep_e133b50_q100

An optional fourth argument multiplies the regen_rate of the other cryo node
(zone 4, the far power source), and an optional fifth sets its quality, to
make the lane after depletion leaner (a cryo gather deposits round(5 x
quality x 0.6) power). An optional sixth argument sets its quantity_max.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[3]


def main() -> int:
    base, quantity, name = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    with (ROOT / "episodes" / f"{base}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    nodes = [
        r for r in cfg["resources"]
        if r["zone_id"] == 3 and r["resource_type"] == "cryo_crystal"
    ]
    assert len(nodes) == 1, nodes
    nodes[0]["quantity_max"] = quantity
    nodes[0]["regen_rate"] = 0.0
    far_factor = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    for r in cfg["resources"]:
        if r["zone_id"] == 4 and r["resource_type"] == "cryo_crystal":
            r["regen_rate"] *= far_factor
            if len(sys.argv) > 5:
                r["quality"] = float(sys.argv[5])
            if len(sys.argv) > 6:
                r["quantity_max"] = float(sys.argv[6])
    out = ROOT / "episodes" / f"zz_probe_{name}.toml"
    out.write_text(
        f"# P2 probe: {base} with the zone-3 cryo node finite "
        f"(quantity_max {quantity}, regen 0), far cryo regen x {far_factor}. Do not commit.\n\n"
        + toml.dumps(cfg),
        encoding="utf-8",
    )
    print(out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
