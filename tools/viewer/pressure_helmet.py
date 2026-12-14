"""Fit a molded hood and curved visor to each painted crew GLB.

Use after paint_suits.py. The rest dimensions below are meters in the rig's
Y-up coordinates. Keep the existing head joint and all animation channels.
"""

import argparse
from pathlib import Path

import numpy as np

from build_expedition_glove import Kit, X, Y, Z, enamel, steel, ink, rubber
from optimize_glb_png import pack_glb, unpack_glb
from paint_suits import UNIFORMS


def helmet(k, role):
    dye = UNIFORMS[role]
    rim = (0.05, 0.16, 0.29) if role == "cartographer" else enamel
    k.node("pressure helmet")
    center = Y * 1.676
    # Forward sections through the ceramic dome. A larger vertical radius
    # at the back narrows into the visor's continuous clamping surface.
    k.loft(
        center,
        Z,
        [
            (-0.157, 0.004),
            (-0.155, 0.04),
            (-0.138, 0.088),
            (-0.108, 0.131),
            (-0.055, 0.161),
            (0.025, 0.174),
            (0.085, 0.169),
            (0.131, 0.154),
            (0.154, 0.128),
            (0.164, 0.089),
            (0.165, 0.012),
        ],
        dye,
        "enamel",
        sides=48,
        oval=0.976,
        exponent=0.84,
    )
    # The brow tape follows the curved hood. End both stripes under
    # the raised gasket, with a contrasting hairline between them.
    for sign in [-1, 1]:
        k.curve(
            [
                center + X * (sign * 0.056) + Z * z + Y * y
                for z, y in [
                    (-0.143, 0.044),
                    (-0.132, 0.079),
                    (-0.105, 0.118),
                    (-0.055, 0.149),
                    (0.025, 0.161),
                    (0.086, 0.156),
                    (0.131, 0.141),
                    (0.146, 0.127),
                ]
            ],
            [0.004, 0.007, 0.007, 0.007, 0.007, 0.007, 0.007, 0.004],
            X,
            rim,
            "enamel",
            oval=1.6,
            exponent=0.4,
        )
    k.loft(
        center,
        Z,
        [
            (0.056, 0.146),
            (0.085, 0.17),
            (0.11, 0.171),
            (0.139, 0.161),
            (0.158, 0.149),
            (0.172, 0.14),
            (0.176, 0.126),
            (0.177, 0.112),
        ],
        rubber,
        "seal",
        sides=56,
        oval=0.795,
        exponent=0.73,
    )
    k.loft(
        center,
        Z,
        [
            (0.117, 0.164),
            (0.122, 0.17),
            (0.128, 0.171),
            (0.135, 0.169),
            (0.142, 0.163),
            (0.154, 0.154),
            (0.159, 0.151),
            (0.16, 0.144),
        ],
        steel,
        "machined rim",
        sides=56,
        oval=0.80,
        exponent=0.73,
    )
    k.loft(
        center,
        Z,
        [(0.135, 0.163), (0.138, 0.167), (0.142, 0.166), (0.146, 0.162), (0.15, 0.154)],
        rim,
        "enamel",
        sides=56,
        oval=0.8,
        exponent=0.73,
    )
    # Radial curvature keeps the reflection unbroken across the center.
    profile = [(0.158, 0.147), (0.162, 0.147)]
    for a in np.linspace(0, np.pi / 2 - 0.001, 21):
        profile.append((0.162 + 0.064 * np.sin(a), 0.146 * np.cos(a)))
    k.loft(
        center,
        Z,
        profile,
        (0.016, 0.035, 0.05),
        "smoked visor",
        oval=0.769,
        exponent=0.829,
        sides=72,
    )
    # A quarter-turn lock on each side and three recesses for the key.
    for sign in [-1, 1]:
        axis = sign * X
        ear = center + Z * 0.015
        for offset, radius, width, tone, finish in [
            (0.16, 0.079, 0.026, rubber, "seal"),
            (0.173, 0.067, 0.021, rim, "enamel"),
            (0.183, 0.054, 0.011, steel, "machined rim"),
            (0.19, 0.042, 0.012, ink, "seal"),
            (0.195, 0.032, 0.009, dye, "enamel"),
        ]:
            k.band(
                ear + axis * offset,
                axis,
                radius,
                width,
                tone,
                finish,
                guide=Y,
                sides=24,
            )
        for a in np.arange(3) * np.pi * 2 / 3:
            p = ear + axis * 0.2 + 0.020 * (np.cos(a) * Y + np.sin(a) * Z)
            k.band(p, axis, 0.004, 0.002, ink, "seal", sides=10)
        for i in range(3):
            p = center + axis * 0.153 + Y * (i - 1) * 0.015 + Z * 0.156
            k.band(p, Z, 0.005, 0.004, ink, "seal", sides=10)
    if role == "surveyor":
        k.node("survey optics")
        for i, x in enumerate((-0.383, -0.318, -0.257)):
            p = X * x + Y * 1.753
            for z, r, w, c, m in [
                (-0.011, 0.031, 0.015, ink, "seal"),
                (-0.003, 0.028, 0.008, steel, "machined rim"),
                (0.001, 0.022, 0.009, rubber, "seal"),
                (0.006, 0.018, 0.005, (0.018, 0.125, 0.16), "smoked visor"),
                (
                    0.009,
                    0.011,
                    0.004,
                    (0.044, 0.42, 0.68) if i != 2 else (0.69, 0.16, 0.024),
                    "smoked visor",
                ),
            ]:
                k.band(p + Z * z, Z, r, w, c, m, sides=24, guide=X)
        for i in range(7):
            k.band(
                X * (-0.398 + i * 0.023) + Y * 1.786 - Z * 0.201,
                Z,
                0.004,
                0.009,
                ink,
                "seal",
                sides=10,
                oval=4.1,
                guide=X,
            )


def fit(source, output, role):
    doc, blob = unpack_glb(source.read_bytes())
    k = Kit()
    helmet(k, role)
    k.doc = doc
    k.binary = bytearray(blob)
    (rig,) = [n for n in doc["nodes"] if n.get("name") == "CharacterArmature"]
    (skin,) = doc["skins"]
    joint_names = [doc["nodes"][i]["name"] for i in skin["joints"]]
    finishes = {
        "smoked visor": (0.64, 0.18),
        "seal": (0.0, 0.68),
        "enamel": (0.08, 0.39),
        "machined rim": (0.72, 0.31),
    }
    for name, (metal, rough) in finishes.items():
        k.names[name] = len(doc["materials"])
        doc["materials"].append(
            dict(
                name=name,
                pbrMetallicRoughness=dict(metallicFactor=metal, roughnessFactor=rough),
            )
        )
    for owner in k.joints:
        if any(n.get("name") == owner for n in doc["nodes"]):
            raise ValueError(
                f"Already fitted {owner}. Supply the original painted suit."
            )
        joint = joint_names.index("Head" if owner == "pressure helmet" else "Chest")
        pieces = []
        for (node, material), blocks in k.groups.items():
            if node != owner:
                continue
            vertices, normals, colors, _, indices = zip(*blocks, strict=True)
            count = sum(map(len, vertices))
            offsets = np.cumsum([0] + list(map(len, vertices[:-1])))
            triangles = np.concatenate(
                [ids + offset for ids, offset in zip(indices, offsets, strict=True)]
            )
            joints = np.tile(np.array([joint, 0, 0, 0], dtype="<u2"), (count, 1))
            j = len(doc["accessors"])
            doc["accessors"].append(
                dict(
                    bufferView=k.view(joints.tobytes()),
                    componentType=5123,
                    count=count,
                    type="VEC4",
                )
            )
            attrs = dict(
                POSITION=k.accessor(np.vstack(vertices), "POSITION"),
                NORMAL=k.accessor(np.vstack(normals), "NORMAL"),
                COLOR_0=k.accessor(np.vstack(colors), "COLOR_0"),
                JOINTS_0=j,
                WEIGHTS_0=k.accessor(np.tile([1.0, 0, 0, 0], (count, 1)), "WEIGHTS_0"),
            )
            pieces.append(
                dict(
                    attributes=attrs,
                    indices=k.accessor(triangles, "indices"),
                    material=k.names[material],
                )
            )
        rig["children"].append(len(doc["nodes"]))
        doc["nodes"].append(dict(name=owner, mesh=len(doc["meshes"]), skin=0))
        doc["meshes"].append(dict(name=owner, primitives=pieces))
    doc["buffers"][0]["byteLength"] = len(k.binary)
    output.write_bytes(pack_glb(doc, bytes(k.binary)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--role", choices=UNIFORMS, required=True)
    args = parser.parse_args()
    fit(args.source, args.output, args.role)
