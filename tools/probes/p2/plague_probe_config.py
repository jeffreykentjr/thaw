#!/usr/bin/env python3
"""Write probe configs for the P2 plague depletion member (p2_design.md,
section 4.1). The base config gains one deterministic `at_tick` plague on the
zone-3 cryo node: at tick T the sim zeroes its quantity and regen rate
(`tick_disasters`, thaw-sim/src/systems/simulation.rs), so the near power
source is gone from T on. Output goes to episodes/zz_probe_<name>.toml, which
must be deleted after the probe and never committed.

    .venv/bin/python tools/probes/p2/plague_probe_config.py econ_m133_b50_1x 6000 plague_t6000
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[3]


def main() -> int:
    base, tick, name = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    with (ROOT / "episodes" / f"{base}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    assert not cfg.get("disasters"), "base already has disasters"
    cfg["disasters"] = [{
        "id": 0,
        "trigger": {"type": "at_tick", "tick": tick},
        "effect": {
            "type": "plague",
            "resource_type": "cryo_crystal",
            "zones": [3],
            "convert_to_xenoflora": False,
        },
    }]
    out = ROOT / "episodes" / f"zz_probe_{name}.toml"
    out.write_text(
        f"# P2 probe: {base} with an at_tick plague on the zone-3 cryo node at "
        f"tick {tick}. Do not commit.\n\n" + toml.dumps(cfg),
        encoding="utf-8",
    )
    print(out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
