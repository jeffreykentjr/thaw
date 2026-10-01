#!/usr/bin/env python3
"""P1 design probe: write candidate fog-map configs for the probes.

Throwaway. WP2 of docs/reboot/p1_design.md replaces it with
tools/levels/fog_configs.py. Writes episodes/zz_probe_<tag>_r<R>.toml, which
must never be committed; delete them after a probe.

  map_probe.py copy <base> <tag> <R>...
      copy episodes/<base>.toml and set agents.perception_range
  map_probe.py fog_a <base> <speed> <tag> <R>...
      keep <base>'s economy, replace map and resources with the fog_a layout,
      set params.movement_speed and agents.perception_range

The probes in the spec used:
  copy econ_m133_b50_1x e133b50 10000 100 60
  fog_a econ_m133_b50_1x 0.5 fog_a 10000 60
  fog_a econ_m120_b50_1x 0.5 fogam120 10000 60
  fog_a econ_m133_b50_1x 0.6 fogav6 10000 60
"""
import copy
import math
import sys
import tomllib
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[3]

RI = 90.0
FOG_A = {
    "zones": {
        0: (0.0, 0.0),
        1: (-RI, 0.0), 2: (0.0, RI), 3: (RI, 0.0), 4: (0.0, -RI),
        5: (-165.0, 55.0), 6: (-165.0, -55.0),
        7: (55.0, 165.0), 8: (165.0, 55.0),
        9: (165.0, -55.0), 10: (-55.0, -165.0),
    },
    "routes": [(0, 1), (0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (2, 7), (3, 8), (3, 9), (4, 10)],
    # (zone, type, quantity_max, quality, regen_rate, harvest_noise): the five
    # nodes of econ_m133_b50_1x that are accessible without thaw.
    "nodes": [
        (6, "geothermal_ore", 80.0, 0.7, 0.003, 2.0),
        (4, "geothermal_ore", 30.0, 0.5, 0.0015, 2.5),
        (5, "xenoflora_sample", 80.0, 0.7, 0.0036, 1.5),
        (8, "cryo_crystal", 80.0, 0.9, 0.0036, 1.0),
        (3, "cryo_crystal", 120.0, 0.8, 0.004, 1.0),
    ],
}


def load(name):
    return tomllib.loads((ROOT / "episodes" / f"{name}.toml").read_text())


def fog_a(base):
    cfg = copy.deepcopy(base)
    cfg["map"] = {
        "zones": [
            {"zone_id": z, "initial_terrain": "frozen", "initial_thaw_level": 0.0,
             "position": {"x": x, "y": y}}
            for z, (x, y) in sorted(FOG_A["zones"].items())
        ],
        "routes": [
            {"route_id": i, "zone_a": a, "zone_b": b, "initial_traversable": True,
             "base_traversal_cost": 1.0, "initial_terrain": "frozen"}
            for i, (a, b) in enumerate(FOG_A["routes"])
        ],
    }
    cfg["resources"] = [
        {"zone_id": z, "resource_type": t, "quantity_max": q, "quality": ql,
         "regen_rate": rg, "requires_thaw_level": 0.0, "harvest_noise": hn}
        for (z, t, q, ql, rg, hn) in FOG_A["nodes"]
    ]
    return cfg


def write(cfg, tag, ranges, speed=None):
    for r in ranges:
        c = copy.deepcopy(cfg)
        c["agents"]["perception_range"] = float(r)
        if speed is not None:
            c["params"]["movement_speed"] = speed
        out = ROOT / "episodes" / f"zz_probe_{tag}_r{int(float(r))}.toml"
        out.write_text("# P1 probe config. Do not commit.\n" + toml.dumps(c))
        print(out)


def main(argv):
    if argv[0] == "copy":
        base, tag, ranges = argv[1], argv[2], argv[3:]
        write(load(base), tag, ranges)
    elif argv[0] == "fog_a":
        base, speed, tag, ranges = argv[1], float(argv[2]), argv[3], argv[4:]
        cfg = fog_a(load(base))
        write(cfg, tag, ranges, speed)
        zp = FOG_A["zones"]
        for a, b in FOG_A["routes"]:
            print("route", a, b, round(math.dist(zp[a], zp[b]), 1))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
