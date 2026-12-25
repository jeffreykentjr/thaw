"""Author the grazer that strikes, in glTF space, Y up, forward along +Z.

    .venv/bin/python tools/viewer/build_striking_grazer.py OUTPUT.glb

Trellis grazers feed in a herd and leave people alone. This animal comes to
the noise of a harvest and hits. It shares the herd's skeleton, stride and
body plan from `build_trellis_grazer.py`, and differs where a player looks:
a dark oxblood shell instead of teal, a tall crest of pale quills, and two
forward lances in place of the herd's swept horns.
"""

import argparse
from pathlib import Path

import numpy as np
from numpy import sin

from build_trellis_grazer import (
    LEGS,
    STRIDE,
    TAU,
    X,
    Y,
    Surface,
    animate,
    interpolate,
    mix,
    model,
    mul,
    pack_animal,
    pigment,
    quat,
    rotate,
    skeleton,
    smooth,
    solve_leg,
)

SOOT, OXBLOOD, EMBER = pigment("1c1012"), pigment("8f2b24"), pigment("cf5530")


class Hide(Surface):
    """Move the herd's teal pigments onto a soot to oxblood ramp.

    The mapping keeps each part's own light and dark, so plate edges, worn
    rims and creases read exactly as they do on the herd animal.
    """

    def sweep(self, rings, color, joint, **kwargs):
        # The herd's feeding combs hang from the lip. This mouth has tusks.
        if not str(joint).startswith("Rake"):
            super().sweep(rings, color, joint, **kwargs)

    def grid(self, p, color, part, *args, **kwargs):
        if isinstance(color, str):
            color = pigment(color)
        color = np.clip(np.asarray(color, float), 0, 1)
        r, g, b = (color[..., i] for i in range(3))
        light = 0.25 * r + 0.6 * g + 0.15 * b
        cool = smooth(-0.02, 0.05, np.maximum(g, b) - r)
        ramp = mix(mix(SOOT, OXBLOOD, smooth(0.0, 0.13, light)), EMBER, smooth(0.13, 0.42, light))
        warm = color * np.array([1.0, 0.72, 0.60])
        if kwargs.get("swatch") == 1:
            # Plate rims: ember, so the hide stays one red mass.
            warm = mix(warm, EMBER * (0.5 + light)[..., None], 0.55)
        shade = mix(warm, ramp, cool)
        if kwargs.get("swatch") == 3:
            # The eyes sit under the lances, so their iris burns brighter.
            shade = np.clip(color * np.array([2.4, 2.0, 1.4]), 0, 1)
        super().grid(p, shade, part, *args, **kwargs)

    def bone(self, rings, colors, joint, **kwargs):
        """A loft that keeps its own pigments."""
        super_grid = Surface.grid
        shaded = np.array([pigment(c) for c in colors])
        at = np.linspace(0, len(shaded) - 1, len(rings))
        tone = np.stack([np.interp(at, range(len(shaded)), shaded[:, i]) for i in range(3)], -1)
        original, self.grid = self.grid, lambda *a, **k: super_grid(self, *a, **k)
        try:
            self.sweep(rings, tone[:, None], joint, **kwargs)
        finally:
            self.grid = original


def lances(mesh, side, suffix):
    """A thick horn from the brow that turns forward and up past the bill."""
    core = interpolate(
        [
            (1.15, 5.95, 10.2, 0.98),
            (2.25, 6.75, 9.75, 1.05),
            (3.45, 6.95, 10.4, 0.92),
            (4.05, 6.55, 12.2, 0.74),
            (3.85, 6.25, 14.4, 0.54),
            (3.25, 6.65, 16.5, 0.32),
            (2.75, 7.55, 18.2, 0.04),
        ],
        5,
    )
    core[:, 0] *= side
    step = np.arange(len(core))
    flute = 0.07 * (step % 2) * (1 - step / len(core))
    rings = np.column_stack((core[:, :3], core[:, 3] + flute, 0.92 * core[:, 3] + flute))
    mesh.bone(
        rings,
        ("3a2320", "6e4a38", "a88560", "d9bd8e", "f0dfb8", "fff4d8"),
        "Head",
        n=12,
        swatch=2,
        width=0.7,
        length=0.8,
    )
    # A short lower tusk gives the front view a second pair of points.
    mesh.bone(
        interpolate(
            [
                (side * 1.62, 4.05, 12.2, 0.36, 0.34),
                (side * 2.35, 3.75, 13.3, 0.32, 0.30),
                (side * 2.55, 4.05, 14.6, 0.21, 0.20),
                (side * 2.35, 4.85, 15.4, 0.03, 0.03),
            ],
            3,
        ),
        ("4a3028", "b3916a", "eed9ae"),
        "Head",
        n=9,
        swatch=2,
        width=0.4,
        length=0.5,
    )
    mesh.sweep(
        [
            (side * 1.38, 5.23, 9.76, 0.49, 0.31),
            (side * 2.51, 5.34, 9.01, 0.63, 0.39),
            (side * 3.22, 5.28, 8.13, 0.58, 0.36),
            (side * 3.79, 5.38, 7.34, 0.34, 0.18),
            (side * 4.16, 5.66, 6.89, 0.048, 0.075),
        ],
        "4c2a26",
        "Pinna" + suffix,
        n=11,
        ref=Y,
        swatch=2,
        width=0.38,
        length=0.6,
    )


def quills(mesh):
    """A raised crest down the spine, tallest over the shoulder."""
    for index, (z, crown, tall) in enumerate(
        (
            (6.4, 8.3, 2.7),
            (4.7, 9.1, 4.1),
            (2.9, 8.9, 4.7),
            (1.1, 8.4, 4.4),
            (-0.8, 8.1, 3.9),
            (-2.7, 7.7, 3.2),
            (-4.5, 7.3, 2.5),
            (-6.3, 6.8, 1.8),
        )
    ):
        for side in (-1, 1):
            lean = side * (0.30 + 0.05 * (index % 3))
            root = np.array([side * 0.55, crown - 0.5, z + 0.2 * side])
            rings = [
                (*(root + [0, 0, 0]), 0.42, 0.50),
                (*(root + [lean * 0.45, tall * 0.35, -0.25]), 0.38, 0.46),
                (*(root + [lean * 1.4, tall * 0.72, -0.85]), 0.24, 0.30),
                (*(root + [lean * 2.6, tall, -1.75]), 0.03, 0.04),
            ]
            mesh.bone(
                interpolate(rings, 3),
                ("5d1f18", "b5482a", "e89a78", "ffd9c8"),
                "Neck" if z > 5.5 else "Body",
                n=8,
                swatch=2,
                width=0.3,
                length=0.5,
            )


def pose(bones, clip, t):
    """The herd's idle and walk, and a hooking thrust with planted feet."""
    if clip != "Attack":
        return animate(bones, clip, t)
    a = t * TAU
    # Wind back and low, drive through, then settle. The sole contacts and
    # the root stay put, so the strike never slides the animal.
    wind = smooth(0.0, 0.24, t) * (1 - smooth(0.30, 0.44, t))
    drive = smooth(0.30, 0.44, t) * (1 - smooth(0.52, 0.90, t))
    still = np.zeros_like(t)
    delta = np.column_stack((0.05 * sin(a), -0.30 * wind - 0.05 * drive, -0.62 * wind + 0.72 * drive))
    root = quat(X, 0.055 * wind - 0.045 * drive)
    _, rot = animate(bones, "Idle", t)
    rot["Body"] = root
    rot["Neck"] = mul(quat(X, 0.34 * wind - 0.22 * drive), quat(Y, 0.10 * sin(a) * (wind + drive)))
    rot["Head"] = quat(X, 0.30 * wind - 0.44 * drive)
    rot["Jaw"] = quat(X, 0.04 + 0.20 * drive)
    origin = bones["Body"][1]
    for label, _, front, _ in LEGS:
        hip = origin + delta + rotate(root, bones["Upper" + label][1] - origin)
        ankle = np.repeat(bones["Foot" + label][1][None], len(t), axis=0)
        rot.update(solve_leg(bones, label, front, hip, ankle, still, still, root))
    return origin + delta, rot


def body(bones):
    mesh = model(bones, Hide, lances)
    quills(mesh)
    return mesh


def export():
    bones = skeleton()
    return pack_animal(
        "Striking grazer",
        "Grazer skin",
        bones,
        body(bones),
        pose,
        STRIDE,
        (("Idle", 2.85), ("Walk", 1.0), ("Attack", 1.1)),
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(export())


if __name__ == "__main__":
    main()
