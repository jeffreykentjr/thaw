#!/usr/bin/env python3
"""Write probe configs for the P3 leviathan design probe (p3_design.md,
section 3). No sim change: zone 3 starts fully thawed (initial_thaw_level 1.0,
thaw rate 0), which puts its biosphere activity at 1.0 and every other zone's
at 0, so the natural leviathan roll can fire only in zone 3. The roll uses the
fauna stream, so the arrival ticks differ by seed. The twin keeps the thawed
zone and sets the spawn chance to 0, so the small drain rise from one thawed
zone (x 1.071) is in both arms. Output goes to episodes/zz_probe_<name>.toml,
which must be deleted after the probe and never committed.

    .venv/bin/python tools/probes/p3/lev_probe_config.py scalem3_1x 0.0005 2400 p3lev_s3_d2400
    .venv/bin/python tools/probes/p3/lev_probe_config.py scalem3_1x 0 0 p3lev_s3_twin
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[3]
LEV_ZONE = 3


def main() -> int:
    base, chance, departure, name = (
        sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4],
    )
    # Optional fifth argument "stalker": thaw the zone and switch on stalkers
    # there instead (biosphere threshold 0.5, so the spawn chance is 0.005 per
    # tick while a scientist has been stationary for 60 ticks in the zone).
    kind = sys.argv[5] if len(sys.argv) > 5 else "leviathan"
    with (ROOT / "episodes" / f"{base}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    assert cfg["thaw"]["thaw_rate"] == 0.0 and cfg["thaw"]["acceleration"] == 0.0
    for zone in cfg["map"]["zones"]:
        if int(zone["zone_id"]) == LEV_ZONE:
            zone["initial_thaw_level"] = 1.0
    fauna = cfg["fauna"]
    if kind == "stalker":
        fauna["stalker_biosphere_threshold"] = 0.5
        fauna["stalker_stationary_threshold"] = 60
        detail = "stalkers on (threshold 0.5, stationary 60)"
    else:
        fauna["leviathan_biosphere_threshold"] = 0.99
        fauna["leviathan_spawn_chance_per_tick"] = chance
        if departure > 0:
            fauna["leviathan_departure_ticks"] = departure
        detail = f"leviathan chance {chance} per tick, departure {departure}"
    out = ROOT / "episodes" / f"zz_probe_{name}.toml"
    out.write_text(
        f"# P3 probe: {base} with zone {LEV_ZONE} thawed and {detail}. "
        "Do not commit.\n\n" + toml.dumps(cfg),
        encoding="utf-8",
    )
    print(out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
