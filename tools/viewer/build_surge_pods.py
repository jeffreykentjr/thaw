"""Build the swollen pods that stand in a zone during a biosphere surge.

    .venv/bin/python tools/viewer/build_surge_pods.py OUTPUT.glb

Scenes 0 and 1 are clutches: dark pleated pods leaning out of a shared foot. The
middle ones have torn open over a wet throat, the rest are about to. Scene 2 is
the creep between them, low blisters on runners that also cross a road. All stay
below a scientist's thigh. The viewer (`art/surge.rs`) raises them as a surge
builds and sinks them as it fades. Tissue maps and the GLB writer come from
`build_basin_colonies.py`.
"""

import argparse
from pathlib import Path

import numpy as np
from build_basin_colonies import MIRE, PLUM, RUST, TURN, Colony
from build_leviathan import grid, mix, profile, soft, xyz
from numpy import cos, sin

BRUISE = np.array([0.150, 0.040, 0.085])
RIDGE = np.array([0.360, 0.110, 0.095])
GORE = np.array([0.300, 0.018, 0.030])
SEAM = np.array([0.560, 0.045, 0.030])
# Sulfur: no plant, flood, vent or suit in the basin has it.
SULFUR = np.array([0.80, 0.70, 0.07])


class Pods(Colony):
    """A colony with two more surfaces: lit sulfur and wet torn tissue."""

    def __init__(self):
        super().__init__("Surge clutch", 256)
        for key in ("emissiveTexture", "emissiveFactor"):
            del self.doc["materials"][0][key]
        self.doc["extensionsUsed"] = ["KHR_materials_emissive_strength"]
        self.doc["materials"] += [
            dict(
                name="Lit sulfur",
                pbrMetallicRoughness=dict(
                    baseColorFactor=[*SULFUR.tolist(), 1.0], metallicFactor=0, roughnessFactor=0.45
                ),
                emissiveFactor=SULFUR.tolist(),
                extensions={"KHR_materials_emissive_strength": {"emissiveStrength": 0.6}},
            ),
            dict(
                name="Wet throat",
                pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=0.16),
            ),
        ]
        self.layers = {1: [], 2: []}

    def on(self, material, draw):
        """Queue geometry for another surface of the current scene."""
        self.layers[material].append(draw)

    def scene(self, name):
        super().scene(name)
        mesh = self.doc["meshes"][-1]
        for material, draws in self.layers.items():
            if not draws:
                continue
            for draw in draws:
                draw()
            super().scene(f"{name}, surface {material}")
            layer = self.doc["meshes"].pop()["primitives"][0]
            self.doc["scenes"].pop()
            self.doc["nodes"].pop()
            mesh["primitives"].append(dict(layer, material=material))
            draws.clear()


def bud(s, root, lean, height, width, phase):
    """A closed fold: a narrow heel, a swollen waist and a crown that has split."""
    t, v = grid(20, 25)
    a = TURN * v
    out, up = profile(
        t,
        [
            (0.0, 0.50, -0.10),
            (0.12, 0.42, 0.06),
            (0.32, 0.86, 0.26),
            (0.50, 1.0, 0.46),
            (0.70, 0.76, 0.70),
            (0.88, 0.42, 0.90),
            (1.0, 0.30, 0.97),
        ],
    )
    pleat = cos(5 * a + phase + 1.6 * t)
    r = width * out * (1 + 0.13 * pleat * soft(t * 4))
    rim = 0.05 * height * soft((t - 0.75) * 4) * pleat
    bend = np.asarray(lean)[None, None, :] * (height * up.clip(0) ** 1.6)[..., None]
    pos = xyz(r * cos(a), r * sin(a), height * up + rim) + bend + root
    color = mix(PLUM, BRUISE, 0.5 + 0.5 * pleat)
    color = mix(color, RIDGE, soft((t - 0.45) * 1.8) * (0.55 + 0.45 * pleat))
    color = mix(color, SEAM, soft((-0.35 - pleat) * 2.2) * soft((t - 0.2) * 3))
    color = mix(color, SULFUR * 0.7, 0.8 * soft((t - 0.86) * 7))
    color = mix(color, MIRE, soft((0.22 - t) * 6))
    s.sweep(pos, color)
    tip = root + xyz(0, 0, height * 0.99) + np.asarray(lean) * height * 0.95
    size = np.array([0.32, 0.32, 0.56]) * width
    s.on(1, lambda: s.bead(tip, size, np.ones(3), count=8, sides=12))


def burst(s, height, width, phase):
    """A pod torn open: ragged lips thrown back from a wet throat."""
    rows, sides = 44, 81
    t, v = grid(rows, sides)
    a = TURN * v
    out, up = profile(
        t,
        [
            (0.0, 0.62, -0.10),
            (0.10, 0.52, 0.06),
            (0.24, 0.95, 0.26),
            (0.36, 1.0, 0.45),
            (0.48, 0.74, 0.68),
            (0.60, 0.98, 0.90),
            (0.68, 1.34, 0.97),
            (0.74, 1.24, 1.05),
            (0.84, 0.66, 0.84),
            (0.93, 0.40, 0.48),
            (1.0, 0.04, 0.42),
        ],
    )
    # Unequal tears run down from the lip between five lobes.
    tear = (0.5 - 0.5 * cos(5 * a + phase + 0.7 * sin(2 * a))) ** 3 * (0.75 + 0.25 * sin(a + phase))
    lip = np.exp(-(((t - 0.68) / 0.13) ** 2))
    pleat = cos(10 * a + 2 * phase + 1.6 * t)
    r = width * out * (1 + 0.07 * pleat * soft(t * 4) - 0.26 * tear * lip)
    z = height * (up - 0.34 * tear * lip + 0.05 * lip * sin(3 * a + phase))
    pos = tilt(xyz(r * cos(a), r * sin(a), z), height)
    color = mix(PLUM, BRUISE, 0.5 + 0.5 * pleat)
    color = mix(color, RIDGE, 0.7 * soft((t - 0.40) * 4))
    color = mix(color, SEAM, soft((-0.2 - pleat) * 2) * soft((t - 0.12) * 4))
    color = mix(color, SEAM, tear * soft((t - 0.3) * 4))
    color = mix(color, MIRE, soft((0.16 - t) * 8))
    split = 31
    s.sweep(pos[:split], np.broadcast_to(color, pos.shape)[:split])
    wet = mix(SULFUR * 0.8, GORE, soft((t - 0.68) * 9))
    wet = mix(wet, GORE * 0.25, soft((t - 0.84) * 6) * (0.6 + 0.4 * pleat))
    s.on(2, lambda: s.sweep(pos[split - 1 :], np.broadcast_to(wet, pos.shape)[split - 1 :], cup=True))
    # Swollen beads crowd the throat, as the spores it is throwing off.
    for k in range(6):
        turn = k * 2.39996 + phase
        far = width * 0.42 * (k / 6) ** 0.5
        at = tilt(xyz(far * cos(turn), far * sin(turn), height * (0.70 + 0.03 * k)), height)
        size = width * (0.24 - 0.018 * k)
        s.on(1, lambda at=at, size=size: s.bead(at, [size] * 3, np.ones(3), count=7, sides=10))


def tilt(pos, height):
    """Bow a pod over along +X so its mouth faces out as well as up."""
    x, y, z = np.moveaxis(np.asarray(pos, dtype=float), -1, 0)
    share = (z / height).clip(0)
    turn = 0.62 * share
    return xyz(x * cos(turn) + 0.30 * height * share**2, y, z - x * sin(turn) - 0.09 * height * share**2)


def runner(s, heading, reach, radius, bend):
    """A root that leaves the foot and dives back underground."""
    out = np.array([cos(heading), sin(heading), 0.0])
    side = np.array([-out[1], out[0], 0.0])
    s.shoot(
        out * 0.4 + xyz(0, 0, -0.1),
        out * reach * 1.15 - xyz(0, 0, 2.0),
        radius,
        side * bend + xyz(0, 0, 1.55),
        RUST * 1.3,
        count=10,
    )


def clutch(s, name, seed, count, tall):
    rng = np.random.default_rng(seed)
    burst(s, tall, tall * 0.26, rng.uniform(0, TURN))
    for k in range(1, count):
        heading = k * 2.39996 + rng.uniform(-0.3, 0.3)
        far = tall * rng.uniform(0.27, 0.38)
        out = np.array([cos(heading), sin(heading), 0.0])
        height = tall * rng.uniform(0.48, 0.86)
        width = height * rng.uniform(0.16, 0.22)
        bud(s, out * far, out * rng.uniform(0.16, 0.34), height, width, rng.uniform(0, TURN))
    for k in range(5):
        runner(s, k * TURN / 5 + rng.uniform(-0.3, 0.3), rng.uniform(4.6, 6.0), 0.42, rng.uniform(-0.8, 0.8))
    s.scene(name)


def creep(s, seed):
    """Low blisters strung along runners."""
    rng = np.random.default_rng(seed)
    for k in range(6):
        heading = k * TURN / 6 + rng.uniform(-0.35, 0.35)
        reach = rng.uniform(4.0, 6.4)
        runner(s, heading, reach, 0.34, rng.uniform(-0.9, 0.9))
        for share in (0.3, 0.62):
            at = reach * share * np.array([cos(heading), sin(heading), 0.0])
            at[:2] += rng.uniform(-0.8, 0.8, 2)
            wide = rng.uniform(0.55, 1.05)
            dome = [wide, wide * rng.uniform(0.8, 1.0), wide * 0.85]
            s.bead(at, dome, mix(BRUISE, RIDGE, rng.uniform(0.2, 0.7)), count=9, sides=14)
            tip = at + xyz(0, 0, wide * 0.72)
            s.on(1, lambda tip=tip, wide=wide: s.bead(tip, [wide * 0.34] * 3, np.ones(3), count=6, sides=9))
    s.scene("Creep")


def build():
    s = Pods()
    clutch(s, "Tall clutch", 11, 6, 7.2)
    clutch(s, "Low clutch", 29, 4, 5.2)
    creep(s, 5)
    return s


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    build().finish(args.output)


if __name__ == "__main__":
    main()
