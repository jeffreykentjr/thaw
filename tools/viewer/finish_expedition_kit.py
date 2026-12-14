"""Detail Nansen's field kit after its Blender, atlas and equipment steps.

Run with the painted November meshes in SOURCE and a separate OUTPUT folder.
All offsets are in exported Y-up coordinates. Leave the existing work triangles,
animation and sockets in place. The station keeps separate draws for the
powered glass and the buildings. Survey lamps use a separate draw on each prop.
"""

from __future__ import annotations

import argparse
from io import BytesIO
from math import pi
from pathlib import Path

import numpy as np
from PIL import Image

from optimize_glb_png import pack_glb, unpack_glb
from polar_station import station
from polar_survey import survey, SURVEY


class Scene:
    def __init__(self, source):
        self.doc, binary = unpack_glb(source.read_bytes())
        self.binary = bytearray(binary)
        self.primitives = self.doc["meshes"][0]["primitives"]

    def rebuild_structure(self, label):
        """Keep named nodes, lights and effects, replacing the static shell."""
        if len(self.doc["meshes"]) != 1 or self.doc.get("animations") or self.doc.get("skins"):
            raise ValueError(f"{label} needs one unanimated source mesh")
        self.doc["asset"]["generator"] = label
        self.primitives.clear()
        self.binary.clear()
        for field in ("images", "textures", "bufferViews", "accessors"):
            self.doc[field].clear()
        self.doc.pop("samplers", None)

    def read(self, index):
        acc = self.doc["accessors"][index]
        view = self.doc["bufferViews"][acc["bufferView"]]
        dtype = {5126: "<f4", 5123: "<u2", 5121: "u1"}[acc["componentType"]]
        width = {"VEC2": 2, "VEC3": 3, "VEC4": 4, "SCALAR": 1}[acc["type"]]
        if "byteStride" in view or "sparse" in acc:
            raise ValueError("Expected tightly packed Blender output")
        return (
            np.frombuffer(
                self.binary,
                dtype,
                count=acc["count"] * width,
                offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
            )
            .reshape(-1, width)
            .copy()
        )

    def append(self, data, kind):
        indices = kind == "indices"
        if indices and np.max(data) > 65535:
            raise ValueError("Station hardware exceeds its u16 index budget")
        array = np.asarray(data, dtype="<u2" if indices else "<f4")
        if not np.all(np.isfinite(array)):
            raise ValueError("Invalid hardware geometry")
        self.binary.extend(bytes(-len(self.binary) % 4))
        views = self.doc["bufferViews"]
        accessors = self.doc["accessors"]
        views.append(
            dict(
                buffer=0,
                byteOffset=len(self.binary),
                byteLength=array.nbytes,
                target=34963 if indices else 34962,
            )
        )
        self.binary.extend(array.tobytes())
        acc = dict(
            bufferView=len(views) - 1,
            componentType=5123 if indices else 5126,
            count=len(array),
            type="SCALAR" if indices else f"VEC{array.shape[1]}",
        )
        if kind == "POSITION":
            acc.update(min=array.min(axis=0).tolist(), max=array.max(axis=0).tolist())
        accessors.append(acc)
        return len(accessors) - 1

    def tint(self, rgb, primitive=None):
        attrs = (primitive or self.primitives[0])["attributes"]
        if "COLOR_0" in attrs:
            raise ValueError("Expected a freshly painted source without vertex colors")
        if rgb.shape != (self.doc["accessors"][attrs["POSITION"]]["count"], 3):
            raise ValueError("Color count must match the painted mesh")
        attrs["COLOR_0"] = self.append(np.clip(rgb, 0, 1), "COLOR_0")

    def save(self, path):
        self.doc["buffers"][0]["byteLength"] = len(self.binary)
        path.write_bytes(pack_glb(self.doc, bytes(self.binary)))


def material_map(scene, name, rgb):
    """Encode an original procedural field in the model's binary chunk."""
    stream = BytesIO()
    Image.fromarray(np.rint(np.clip(rgb, 0, 1) * 255).astype("uint8")).save(stream, "PNG")
    data = stream.getvalue()
    scene.binary.extend(bytes(-len(scene.binary) % 4))
    doc = scene.doc
    doc["bufferViews"].append(dict(buffer=0, byteOffset=len(scene.binary), byteLength=len(data)))
    scene.binary.extend(data)
    doc.setdefault("images", []).append(
        dict(mimeType="image/png", name=name, bufferView=len(doc["bufferViews"]) - 1)
    )
    doc.setdefault("textures", []).append(dict(source=len(doc["images"]) - 1))
    return dict(index=len(doc["textures"]) - 1, texCoord=1)


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def ore(scene):
    """Copper veins on tilted beds. Project across all six basalt boulders."""
    attrs = scene.primitives[0]["attributes"]
    x, y, z = scene.read(attrs["POSITION"]).T
    u = (x + 0.49 * z) / 26 + 0.5
    v = (y - 0.08 * x + 0.21 * z + 0.19 * np.sin(z * 1.9 + x)) / 12 + 0.57
    attrs["TEXCOORD_1"] = scene.append(np.stack([u, v], axis=-1), "TEXCOORD_1")
    yy, xx = np.mgrid[:256, :512] + 0.5
    x, y = xx / 512 * 26, yy / 256 * 12
    # Broken seams, with the warmest slivers confined to the rift core.
    shift = 0.12 * np.sin(x * 1.5) + 0.07 * np.sin(4 * x + y) + 0.041 * np.sin(x * 11 + y * 3)
    bed = y + shift + 0.4 * np.sin(x * 0.65 + y * 0.92)
    trace = np.minimum(abs(np.sin(bed * 2.12 + 1.2)), 1.42 * abs(np.sin(bed * 3.09 - 0.16 * x)))
    opening = smooth(-0.4, 0.69, np.sin(0.72 * x + y) * np.sin(2.2 * y) + 0.26 * np.sin(5 * x + y))
    rim = np.exp(-5 * trace) * (0.52 + 0.48 * opening)
    core = np.exp(-((trace / 0.13) ** 2)) * opening
    glow = rim[..., None] * [0.36, 0.12, 0.03] + core[..., None] * [0.76, 0.51, 0.18]
    rough = 0.93 - 0.51 * rim
    metal = np.stack([np.ones_like(x), rough, 0.88 * rim], axis=-1)
    mat = scene.doc["materials"][0]
    mat.update(
        emissiveTexture=material_map(scene, "Hot mineral seam", glow), emissiveFactor=[1, 1, 1]
    )
    mat["pbrMetallicRoughness"].update(
        metallicFactor=1,
        roughnessFactor=0.9,
        metallicRoughnessTexture=material_map(scene, "Copper inclusions", metal),
    )


def crystal(scene):
    """Colder roots, strong refraction faces and fine growth lamellae."""
    attrs = scene.primitives[0]["attributes"]
    x, y, z = scene.read(attrs["POSITION"]).T
    nx, ny, nz = scene.read(attrs["NORMAL"]).T
    tip = smooth(0.32, 0.9, ny) * smooth(2.4, 7.5, y)
    refraction = 0.5 + 0.5 * np.sin(10 * nx + 3 * ny - 7 * nz)
    shade = 0.43 * refraction + 0.57 * smooth(0, 12, y)
    color = [0.11, 0.42, 0.76] + shade[:, None] * [0.48, 0.5, 0.24]
    color = color + (1 - color) * tip[:, None]
    scene.tint(color)
    # Preserve the existing seam's emission, letting the blue bases go deeper.
    mat = scene.doc["materials"][0]
    mat["emissiveFactor"] = [0.51, 0.74, 0.95]
    mat["pbrMetallicRoughness"]["roughnessFactor"] = 0.87
    # Offset the growth planes at the boundaries between prisms. Fracture
    # layers come and go inside the trunk instead of ringing the whole rock.
    u = (x + 0.32 * z + 0.2 * nx) / 54 + 0.5
    v = (y + 0.32 * x - 0.09 * z + 2.3 * nz) / 39 + 0.29
    attrs["TEXCOORD_1"] = scene.append(np.stack([u, v], axis=-1), "TEXCOORD_1")
    yy, xx = np.mgrid[:512, :512] + 0.5
    step = yy / 39 + 0.48 * np.sin(xx / 29) + 0.18 * np.sin(xx / 17 + yy / 63)
    line = np.exp(-((np.abs(np.sin(step * pi)) / 0.24) ** 2))
    shard = smooth(-0.2, 0.82, np.cos(xx / 14 + yy / 19))
    # An absorption band and a clearer gap where each crystal grew slowly.
    value = 0.99 - (0.61 * line + 0.26 * np.sin(step * pi) ** 2) * shard
    mat["occlusionTexture"] = material_map(
        scene, "Growth lamellae", np.repeat(value[..., None], 3, 2)
    )


def flora(scene):
    """Dark stalk collars, red throats, and sunlit golden edges."""
    attrs = scene.primitives[0]["attributes"]
    x, y, z = scene.read(attrs["POSITION"]).T
    ny = scene.read(attrs["NORMAL"])[:, 1]
    rib = 0.5 + 0.5 * np.cos(14 * np.arctan2(z, x) + y * 0.52)
    throat = smooth(6, 16, y) * (0.58 + 0.42 * ny)
    value = 0.72 + 0.28 * smooth(1, 12, y)
    color = [1, 0.61, 0.55] + throat[:, None] * [0, 0.36, 0.34]
    color *= (value * (0.82 + 0.18 * rib))[:, None]
    scene.tint(color)
    mat = scene.doc["materials"][0]["pbrMetallicRoughness"]
    mat["roughnessFactor"] = 0.8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--station",
        action="store_true",
        help="Rebuild only the buildings and survey line from the installed meshes.",
    )
    args = parser.parse_args()
    if args.output.resolve() == args.source.resolve():
        parser.error("Keep unmodified painted meshes in a separate source folder")
    args.output.mkdir(parents=True, exist_ok=True)
    filename = "thaw_station.glb"
    scene = Scene(args.source / filename)
    station(scene, material_map)
    scene.save(args.output / filename)
    print(filename, (args.output / filename).stat().st_size)
    for name in SURVEY:
        filename = f"thaw_{name}.glb"
        scene = Scene(args.source / filename)
        survey(scene, name, material_map)
        scene.save(args.output / filename)
        print(filename, (args.output / filename).stat().st_size)
    if args.station:
        return
    for name, finish in [
        ("cryo_outcrop", crystal),
        ("crystal_cluster", crystal),
        ("geothermal_site", ore),
        ("moss_colony", flora),
    ]:
        filename = f"thaw_{name}.glb"
        scene = Scene(args.source / filename)
        finish(scene)
        scene.save(args.output / filename)
        print(filename, (args.output / filename).stat().st_size)


if __name__ == "__main__":
    main()
