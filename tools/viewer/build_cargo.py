"""Build what a scientist carries, one model per good, and the cache's bay.

    .venv/bin/python tools/viewer/build_cargo.py OUTPUT.glb

Goods are told apart by outline first and color second: a barrel, rods, a
pleated drum, beams, slabs, panes and a hexagonal block. Raw material rides in
an open tub with its contents showing, and the station's cache shelves the same
tubs. Models are in meters, centered, and all fill about the same space, so the
pack and the glove hold them alike.
Scene numbers match `Cargo` in `thaw-viewer/src/art/cargo.rs`.
"""

import argparse
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from build_fieldworks import BLUE, ORIGIN, PLATE, SOOT, FieldKit
from polar_station import (
    ALLOY,
    AQUA,
    BRASS,
    COAT,
    COPPER,
    GRILLE,
    IVORY,
    LENS,
    NIGHT,
    OXIDE,
    POLISHED,
    SNOW,
    STEEL,
    TEAL,
    UP,
    VERMILION,
    X,
    Z,
    casing,
)

# Meters per authoring unit.
SCALE = 0.1
CABIN, HOT, COLD, LIVING = range(3, 7)
COLD_LIGHT = (0.10, 0.52, 1.0)
LIVING_LIGHT = (0.42, 0.17, 0.95)
HOT_LIGHT = (1.0, 0.30, 0.04)
VIOLET = (0.30, 0.15, 0.56)
MOSS = (0.09, 0.19, 0.05)
CAP = (0.80, 0.22, 0.05)
ICE = (0.10, 0.36, 0.86)


class Goods(FieldKit):
    def __init__(self):
        super().__init__(size=256)
        for name, color in (("Hot light", HOT_LIGHT), ("Cold light", COLD_LIGHT), ("Living light", LIVING_LIGHT)):
            lamp = self.doc["materials"][CABIN]
            self.doc["materials"].append(
                dict(
                    lamp,
                    name=name,
                    pbrMetallicRoughness=dict(
                        lamp["pbrMetallicRoughness"], baseColorFactor=[*color, 1.0]
                    ),
                    emissiveFactor=list(color),
                )
            )
        for lamp in self.doc["materials"][CABIN:]:
            # Labels, not lamps: they keep their color in daylight.
            lamp["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": 0.8}}

    def good(self, name, builder, *args):
        def scaled(hull, lit):
            light = builder(hull, lit, *args)
            for kit in (hull, lit):
                kit.points = [np.asarray(p) * SCALE for p in kit.points]
            return light

        self.part(name, scaled)


def shard(hull, at, lean, height, radius, sides, colors, tip=0.05, slot=LENS, phase=0.0):
    """A broken prism: straight walls, then a facet to a point."""
    axis = UP + X * lean[0] + Z * lean[1]
    hull.lathe(
        np.asarray(at),
        [(0, radius), (height * 0.68, radius * 0.88), (height, radius * tip)],
        colors,
        sides,
        slot,
        phase,
        axis,
    )


def tub(hull, lit, contents):
    """An open transport tub. The rim carries the color of what is inside."""
    rims = {
        "ore": VERMILION,
        "crystal": TEAL,
        "xenoflora": VIOLET,
        "moon_ice": SNOW,
        "obsidian": BRASS,
        "silica": IVORY,
        "sealed": ALLOY,
    }
    rim = rims[contents]
    casing(
        hull,
        ORIGIN,
        [
            (-1.75, 2.35, 2.05, 0.35, NIGHT),
            (-1.55, 2.60, 2.30, 0.40, STEEL),
            (0.10, 2.84, 2.54, 0.42, rim),
            (0.42, 3.02, 2.72, 0.44, rim),
            (0.50, 2.90, 2.60, 0.42, NIGHT),
            (0.44, 2.56, 2.26, 0.36, NIGHT),
            (-0.10, 2.44, 2.14, 0.34, NIGHT),
        ],
        slot=COAT,
    )
    for side in (-1, 1):
        # Ribs and a grab handle on each broad face.
        for x in (-0.86, 0.0, 0.86):
            hull.box(X * x + Z * side * 1.24 - UP * 0.75, (0.17, 1.25, 0.14), NIGHT)
        hull.pipe(
            X * -0.55 + Z * side * 1.46 + UP * 0.22,
            X * 0.55 + Z * side * 1.46 + UP * 0.22,
            0.09,
            ALLOY,
            n=6,
            caps=True,
        )
    rng = np.random.default_rng(sum(map(ord, contents)))
    if contents == "sealed":
        casing(
            hull,
            ORIGIN,
            [
                (0.44, 2.7, 2.4, 0.4, ALLOY),
                (0.72, 2.7, 2.4, 0.4, STEEL),
                (0.95, 2.2, 1.9, 0.34, STEEL),
            ],
        )
        return CABIN
    for k in range(9):
        turn = k * 2.39996
        far = 0.92 * (k / 9) ** 0.5
        at = np.array([far * cos(turn) * 1.08, -0.15, far * sin(turn) * 0.92])
        lean = (0.34 * cos(turn) * far, 0.34 * sin(turn) * far)
        size = rng.uniform(0.8, 1.15) * (1.15 - 0.35 * far)
        phase = rng.uniform(0, tau)
        if contents == "ore":
            at = at * (0.84, 1, 0.84)
            hull.lathe(
                at + UP * 0.1,
                [(0, 0.34), (0.30 * size, 0.56 * size), (0.72 * size, 0.46 * size), (0.98 * size, 0.16)],
                [SOOT, COPPER if k % 3 == 0 else (0.15, 0.075, 0.05), SOOT],
                6,
                COAT,
                phase,
                UP + X * lean[0] * 2 + Z * lean[1] * 2,
            )
            if k % 2 == 0:
                lit.box(at + UP * (0.62 * size), (0.10, 0.12, 0.86 * size), HOT_LIGHT, phase, 0.5)
        elif contents == "crystal":
            shard(hull, at, lean, 2.0 * size, 0.34 * size, 6, [TEAL, AQUA], phase=phase)
        elif contents == "moon_ice":
            shard(hull, at, lean, 1.45 * size, 0.56 * size, 4, [ICE, SNOW], 0.55, phase=phase)
        elif contents == "obsidian":
            # A few broad black lumps with one long glassy face each.
            if k < 4:
                spot = np.array([0.52 * cos(turn), 0.0, 0.40 * sin(turn)])
                broad = rng.uniform(0.88, 1.08)
                hull.lathe(
                    spot,
                    [(0, 0.50), (0.50 * broad, 0.74 * broad), (1.00 * broad, 0.50), (1.20 * broad, 0.20)],
                    [NIGHT, (0.012, 0.014, 0.022), (0.07, 0.08, 0.11)],
                    5,
                    LENS,
                    phase,
                    UP + X * 0.3 * cos(turn) + Z * 0.3 * sin(turn),
                )
        elif contents == "silica":
            hull.box(
                at + UP * 0.75 * size,
                (0.22, 1.5 * size, 0.95 * size),
                PLATE if k % 2 else IVORY,
                phase,
                0.3 * lean[0],
                LENS,
            )
        else:
            # Cut fungus: a stalk under a rolled cap.
            stem = 0.75 * size
            hull.lathe(
                at,
                [(0, 0.16), (stem, 0.13), (stem + 0.05, 0.60 * size), (stem + 0.26, 0.52 * size), (stem + 0.44, 0.10)],
                [MOSS, CAP, CAP, (0.92, 0.42, 0.14)],
                9,
                COAT,
                phase,
                UP + X * lean[0] + Z * lean[1],
            )
    return HOT


def heat_cell(hull, lit):
    """A fat pressure barrel with a glowing waist."""
    hull.lathe(
        UP * -1.75,
        [
            (0, 1.0), (0.12, 1.22), (0.85, 1.22), (0.95, 1.06), (2.35, 1.06),
            (2.45, 1.22), (3.15, 1.22), (3.32, 0.95), (3.40, 0.42),
        ],
        [NIGHT, VERMILION, STEEL, NIGHT, STEEL, VERMILION, IVORY, STEEL],
        14,
    )
    lit.lathe(UP * -0.72, [(0, 1.09), (1.22, 1.09)], [HOT_LIGHT], 14, caps=False)
    for k in range(7):
        a = k * tau / 7
        out = X * cos(a) + Z * sin(a)
        hull.box(out * 1.14 - UP * 0.10, (0.20, 1.5, 0.20), NIGHT, -a)
    hull.pipe(X * -0.5 + UP * 1.75, X * 0.5 + UP * 1.75, 0.13, IVORY, n=7, caps=True)
    return HOT


def fuel_rod(hull, lit):
    """Three long rods in two clamps, lit at the necks."""
    for k in range(3):
        a = k * tau / 3 + pi / 2
        at = X * cos(a) * 0.68 + Z * sin(a) * 0.68
        hull.lathe(
            at - UP * 1.95,
            [(0, 0.26), (0.18, 0.44), (2.75, 0.44), (2.82, 0.30), (3.25, 0.30), (3.32, 0.44), (3.75, 0.44), (3.95, 0.20)],
            [BRASS, PLATE, STEEL, NIGHT, STEEL, BRASS, BRASS],
            10,
            POLISHED,
        )
        lit.lathe(at + UP * 0.86, [(0, 0.34), (0.44, 0.34)], [COLD_LIGHT], 10, caps=False)
        lit.lathe(at - UP * 1.05, [(0, 0.46), (0.30, 0.46)], [COLD_LIGHT], 10, caps=False)
    for y in (-1.45, 0.15):
        hull.lathe(UP * y, [(0, 1.18), (0.05, 1.26), (0.36, 1.26), (0.41, 1.18)], [NIGHT, BLUE, NIGHT], 9)
    return COLD


def filter_compound(hull, lit):
    """A wide pleated drum between two caps."""
    n = 40
    angles = np.arange(n) * tau / n
    reach = np.where(np.arange(n) % 2, 1.02, 1.30)
    ring = np.outer(np.cos(angles) * reach, X) - np.outer(np.sin(angles) * reach, Z)
    hull.sweep([ring - UP * 1.05, ring + UP * 1.05], [VIOLET])
    for y in (-1.45, 1.0):
        hull.lathe(UP * y, [(0, 1.32), (0.06, 1.44), (0.38, 1.44), (0.45, 1.30)], [NIGHT, IVORY, NIGHT], 16)
    lit.lathe(UP * 1.44, [(0, 0.62), (0.08, 0.62), (0.13, 0.40)], [LIVING_LIGHT] * 2, 12)
    lit.lathe(UP * -0.13, [(0, 1.33), (0.26, 1.33)], [LIVING_LIGHT], 16, caps=False)
    return LIVING


def building_material(hull, lit):
    """Strapped I-beams, longer than anything else on a pack."""
    for x, z in ((-0.72, -0.5), (0.72, -0.5), (0.0, 0.58)):
        at = X * x + Z * z
        long = 3.9 if z > 0 else 3.5
        for side in (-1, 1):
            hull.box(at + Z * side * 0.42, (1.14, long, 0.17), ALLOY, slot=POLISHED)
        hull.box(at, (0.20, long, 0.74), STEEL)
    for y in (-1.15, 1.15):
        casing(hull, UP * y, [(-0.24, 2.75, 2.4, 0.3, OXIDE), (0.24, 2.75, 2.4, 0.3, OXIDE)], COAT)
    return CABIN


def ceramic(hull, lit):
    """Fired slabs, thick and pale, corded together."""
    for k in range(5):
        y = -1.45 + 0.68 * k
        shift = 0.10 * sin(k * 2.7)
        casing(
            hull,
            UP * y + X * shift - Z * shift * 0.6,
            [
                (-0.29, 2.5, 2.2, 0.16, IVORY),
                (-0.22, 2.64, 2.34, 0.2, SNOW if k % 2 else IVORY),
                (0.22, 2.64, 2.34, 0.2, IVORY),
                (0.29, 2.5, 2.2, 0.16, IVORY),
            ],
            COAT,
        )
    for x in (-0.62, 0.62):
        hull.box(X * x - UP * 0.09, (0.22, 3.37, 2.47), OXIDE)
    return CABIN


def glass(hull, lit):
    """Clear panes on edge in a padded frame."""
    for k in range(5):
        hull.box(
            X * (-0.96 + 0.48 * k) + UP * 0.12, (0.15, 3.1, 2.05), AQUA if k % 2 else (0.52, 0.90, 0.88), slot=LENS
        )
    for y in (-1.6, 1.72):
        for side in (-1, 1):
            hull.box(UP * y + Z * side * 0.95, (2.8, 0.34, 0.42), NIGHT)
    for x in (-1, 1):
        for z in (-1, 1):
            hull.pipe(X * x * 1.28 + Z * z * 0.95 - UP * 1.7, X * x * 1.28 + Z * z * 0.95 + UP * 1.8, 0.12, ALLOY, n=6)
    return CABIN


def frostglass(hull, lit):
    """One hexagonal block that keeps the layers of its ice."""
    profile, colors = [], []
    pale, deep = (0.93, 0.96, 0.98), (0.62, 0.80, 0.95)
    for k in range(8):
        profile.append((0.42 * k, 1.16 - 0.035 * k + 0.05 * (k % 2)))
        colors.append(deep if k % 3 == 1 else pale)
    profile += [(3.45, 0.55)]
    hull.lathe(UP * -1.55, profile, colors, 6, LENS)
    hull.lathe(UP * -1.8, [(0, 1.25), (0.06, 1.38), (0.36, 1.38), (0.42, 1.22)], [NIGHT, BRASS, NIGHT], 6)
    for k in range(3):
        a = k * tau / 3 + pi / 6
        out = X * cos(a) + Z * sin(a)
        hull.pipe(out * 1.25 - UP * 1.6, out * 0.98 + UP * 1.62, 0.10, BRASS, n=6, caps=True)
    hull.lathe(UP * 1.42, [(0, 1.06), (0.05, 1.12), (0.20, 1.12), (0.25, 1.02)], [BRASS] * 3, 6)
    return CABIN


def bay(hull, lit):
    """One stand of the station's cache, in viewer units, with its floor at zero
    and its front toward +Z. Two steps of two tubs, so a camera above sees all."""
    for z, y in ((1.75, 1.0), (-1.75, 3.6)):
        hull.box(UP * y + Z * z, (8.4, 0.24, 3.3), STEEL, slot=GRILLE)
        for edge in (-1, 1):
            hull.box(UP * y + Z * (z + edge * 1.66), (8.8, 0.56, 0.26), OXIDE)
        for x in (-1, 1):
            hull.box(UP * y + X * x * 4.28 + Z * z, (0.26, 0.56, 3.4), OXIDE)
            for edge in (-1, 1):
                foot = X * x * 4.05 + Z * (z + edge * 1.4)
                hull.box(foot + UP * (y / 2 - 4.5), (0.40, y + 9.0, 0.40), OXIDE)
    return CABIN


def build():
    kit = Goods()
    kit.good("Sealed tub", tub, "sealed")
    kit.good("Ore tub", tub, "ore")
    kit.good("Crystal tub", tub, "crystal")
    kit.good("Xenoflora tub", tub, "xenoflora")
    kit.good("Moon ice tub", tub, "moon_ice")
    kit.good("Obsidian tub", tub, "obsidian")
    kit.good("Silica tub", tub, "silica")
    kit.good("Heat cell", heat_cell)
    kit.good("Fuel rod", fuel_rod)
    kit.good("Filter compound", filter_compound)
    kit.good("Building material", building_material)
    kit.good("Ceramic", ceramic)
    kit.good("Glass", glass)
    kit.good("Frostglass", frostglass)
    kit.part("Cache bay", bay)
    return kit


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    build().save(args.output)


if __name__ == "__main__":
    main()
