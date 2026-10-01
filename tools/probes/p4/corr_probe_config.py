#!/usr/bin/env python3
"""Write probe configs for the P4 corruption design probe (p4_design.md,
section 3). No sim change. Zone 3 (the near CryoCrystal node) starts fully
thawed (initial_thaw_level 1.0, thaw rate 0), so its biosphere activity is
1.0 and every other zone's is 0. With a nonzero corruption.base_rate, a
scientist accrues exposure only while it stands in zone 3 and decays it
elsewhere, so a scientist that works zone 3 becomes corrupted mid-episode.
The twin keeps the thawed zone with base_rate 0, so the drain rise from one
thawed zone (x 1.071) is in both arms. Output goes to
episodes/zz_probe_<name>.toml, which must be deleted after the probe and
never committed.

    .venv/bin/python tools/probes/p4/corr_probe_config.py scalem3_1x p4c_s3_twin 0
    .venv/bin/python tools/probes/p4/corr_probe_config.py scalem3_1x p4c_s3_on 0.0005 2.0 0.00025
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[3]
CORR_ZONE = 3


def main() -> int:
    base, name, base_rate = sys.argv[1], sys.argv[2], float(sys.argv[3])
    onset = float(sys.argv[4]) if len(sys.argv) > 4 else 999.0
    assim = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    with (ROOT / "episodes" / f"{base}.toml").open("rb") as handle:
        cfg = tomllib.load(handle)
    assert cfg["thaw"]["thaw_rate"] == 0.0 and cfg["thaw"]["acceleration"] == 0.0
    for zone in cfg["map"]["zones"]:
        if int(zone["zone_id"]) == CORR_ZONE:
            zone["initial_thaw_level"] = 1.0
    corr = cfg["corruption"]
    # trust_inference's threshold and ceilings (episodes/old/trust_inference.toml)
    corr["exposure_threshold"] = 0.15
    corr["base_rate"] = base_rate
    corr["onset_threshold"] = onset if base_rate > 0 else 999.0
    corr["assimilation_rate"] = assim
    corr["mimic_ceiling"] = 0.3
    corr["sabotage_ceiling"] = 0.7
    out = ROOT / "episodes" / f"zz_probe_{name}.toml"
    out.write_text(
        f"# P4 probe: {base} with zone {CORR_ZONE} thawed, corruption base_rate "
        f"{base_rate}, onset {onset}, assimilation {assim}. Do not commit.\n\n"
        + toml.dumps(cfg),
        encoding="utf-8",
    )
    print(out.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
