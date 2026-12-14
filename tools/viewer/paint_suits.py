#!/usr/bin/env python3
"""Bake the three field uniforms from each suit's bind pose.

    .venv/bin/python tools/viewer/paint_suits.py IN.glb OUT.glb --role surveyor

For the shipped white-vertex, painted GLBs, use --role and retain the UV
charts, attachments and rig. For a raw, vertex-colored export the tool can
still infer the role, repack the charts and neutralize the vertex colors.
The bind pose is Y up, arms out along X, visor facing +Z. Positions are
in meters. The base map is sRGB and the roughness/metalness map is linear.
"""

from __future__ import annotations

import argparse
import sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb  # noqa: E402

SIZE = 2048
# Linear dye and hardware colors. Leave headroom for sun on the snow.
UNIFORMS = {
    "cartographer": (0.738, 0.716, 0.63),
    "surveyor": (0.51, 0.182, 0.015),
    "engineer": (0.41, 0.051, 0.034),
    "biologist": (0.025, 0.259, 0.205),
}
SEAL = np.array([0.010, 0.014, 0.019], dtype=np.float32)
GUARD = np.array([0.045, 0.061, 0.080], dtype=np.float32)
ALLOY = np.array([0.174, 0.204, 0.219], dtype=np.float32)
STONE = np.array([0.392, 0.389, 0.337], dtype=np.float32)

TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read(document, binary, index):
    acc = document["accessors"][index]
    view = document["bufferViews"][acc["bufferView"]]
    dtype = np.dtype(TYPES[acc["componentType"]])
    width = WIDTH[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride") or dtype.itemsize * width
    if stride == dtype.itemsize * width:
        out = np.frombuffer(binary, dtype=dtype, count=acc["count"] * width, offset=start)
        out = out.reshape(acc["count"], width)
    else:
        raw = np.frombuffer(binary, dtype=np.uint8, count=stride * (acc["count"] - 1)
                            + dtype.itemsize * width, offset=start)
        rows = np.lib.stride_tricks.as_strided(
            raw, shape=(acc["count"], dtype.itemsize * width), strides=(stride, 1))
        out = np.frombuffer(rows.tobytes(), dtype=dtype).reshape(acc["count"], width)
    out = out.astype(np.float32)
    if acc.get("normalized"):
        out /= np.iinfo(dtype).max
    return out


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def band(lo, hi, x, soft=0.006):
    """1 inside [lo, hi], with a soft edge."""
    return smooth(lo - soft, lo + soft, x) * (1.0 - smooth(hi - soft, hi + soft, x))


def repack(uv, tris, size, pad=3):
    """Move each UV chart apart so no chart's texels touch another's.

    The suits' atlas packs about two thousand small charts edge to edge, so
    bilinear sampling at a chart border used to pull in a neighbor's color
    (dark hairlines across a role panel). Each chart keeps its shape and
    orientation, is scaled by one common factor and gets `pad` texels of
    gutter on every side. Returns the new UVs.
    """
    parent = np.arange(len(uv))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in tris:
        ra = find(a)
        parent[find(b)] = ra
        parent[find(c)] = ra
    roots = np.array([find(i) for i in range(len(uv))])
    _, chart = np.unique(roots, return_inverse=True)
    count = chart.max() + 1
    lo = np.full((count, 2), np.inf)
    hi = np.full((count, 2), -np.inf)
    np.minimum.at(lo, chart, uv)
    np.maximum.at(hi, chart, uv)
    extent = (hi - lo) * size
    order = np.argsort(-extent[:, 1], kind="stable")
    scale = 1.0
    while scale > 0.2:
        boxes = np.ceil(extent * scale) + 2 * pad
        origin = np.zeros((count, 2))
        x = y = row = 0.0
        fits = True
        for i in order:
            w, h = boxes[i]
            if x + w > size:
                x, y, row = 0.0, y + row, 0.0
            if y + h > size or w > size:
                fits = False
                break
            origin[i] = (x + pad, y + pad)
            x += w
            row = max(row, h)
        if fits:
            break
        scale -= 0.02
    else:
        raise ValueError("the suit's UV charts do not fit the atlas")
    return (((uv - lo[chart]) * size * scale + origin[chart]) / size).astype(np.float32)


def rasterize(uv, tris, attrs, size):
    """Interpolate per-vertex attributes over every triangle in UV space.

    Two passes: one with a little slack, so the texels just outside a
    triangle hold its own values for the bilinear filter, then an exact one,
    so no triangle's slack overwrites the inside of its neighbor.
    """
    out = np.zeros((size, size, attrs.shape[1]), dtype=np.float32)
    cover = np.zeros((size, size), dtype=bool)
    px = uv * size - 0.5
    for slack in (0.6, 0.0):
        for a, b, c in tris:
            p0, p1, p2 = px[a], px[b], px[c]
            lo = np.floor(np.minimum(np.minimum(p0, p1), p2)).astype(int) - 1
            hi = np.ceil(np.maximum(np.maximum(p0, p1), p2)).astype(int) + 1
            x0, y0 = max(lo[0], 0), max(lo[1], 0)
            x1, y1 = min(hi[0], size - 1), min(hi[1], size - 1)
            if x1 < x0 or y1 < y0:
                continue
            d = (p1[1] - p2[1]) * (p0[0] - p2[0]) + (p2[0] - p1[0]) * (p0[1] - p2[1])
            if abs(d) < 1e-9:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            w0 = ((p1[1] - p2[1]) * (xs - p2[0]) + (p2[0] - p1[0]) * (ys - p2[1])) / d
            w1 = ((p2[1] - p0[1]) * (xs - p2[0]) + (p0[0] - p2[0]) * (ys - p2[1])) / d
            w2 = 1.0 - w0 - w1
            # Slack in texels: a barycentric weight of -s / height.
            e = slack * np.array([np.linalg.norm(p2 - p1), np.linalg.norm(p0 - p2),
                                  np.linalg.norm(p1 - p0)]) / abs(d)
            inside = (w0 >= -e[0]) & (w1 >= -e[1]) & (w2 >= -e[2])
            if not inside.any():
                continue
            value = (w0[..., None] * attrs[a] + w1[..., None] * attrs[b] + w2[..., None] * attrs[c])
            region = out[y0:y1 + 1, x0:x1 + 1]
            region[inside] = value[inside]
            cover[y0:y1 + 1, x0:x1 + 1] |= inside
    return out, cover


def dilate(image, cover, passes=16):
    """Grow painted texels into the atlas gutters so mips do not bleed."""
    image = image.copy()
    cover = cover.copy()
    for _ in range(passes):
        total = np.zeros_like(image)
        count = np.zeros(cover.shape, dtype=np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            shifted = np.roll(image * cover[..., None], (dy, dx), axis=(0, 1))
            total += shifted
            count += np.roll(cover, (dy, dx), axis=(0, 1))
        fill = (~cover) & (count > 0)
        image[fill] = total[fill] / count[fill][..., None]
        cover = cover | fill
    return image


def paint(position, role):
    """Paint in meters on the bind pose so seams wrap across UV islands."""
    x, y, z = position.T
    ax = np.abs(x)
    dye = np.array(UNIFORMS[role], dtype=np.float32)
    color = np.broadcast_to(dye, position.shape).copy()
    rough = np.full_like(y, 0.88)
    metal = np.zeros_like(y)

    def coat(mask, tone, finish=0.78, alloy=0.0):
        color[:] += (np.asarray(tone, dtype=np.float32) - color) * mask[:, None]
        rough[:] += (finish - rough) * mask
        metal[:] += (alloy - metal) * mask

    def strip(t, center, width, soft=0.002):
        return band(center - width / 2, center + width / 2, t, soft)

    def repeat(t, period):
        return np.abs((t + period / 2) % period - period / 2)

    # Twill with a heavier thread every 13 mm. Subtle dye variations cross
    # the seams without following the orientation of the UV charts.
    arm = smooth(0.26, 0.30, ax) * band(1.15, 1.55, y, 0.02)
    along = y * (1 - arm) + arm * ax
    across = x * (1 - arm) + arm * y + 0.72 * z
    grain = np.sin(407*x + 581*y) * np.sin(739*z - 272*y)
    fleck = np.sin(97*x + 67*z) * np.sin(53*y - 31*x) + 0.65 * grain
    thread = np.maximum(strip(repeat(along, 0.013), 0, 0.003, 0.001),
                        strip(repeat(across, 0.013), 0, 0.003, 0.001))
    color *= (0.96 + 0.05 * fleck - 0.095 * thread)[:, None]

    # End the sleeves at a dark bellows joint. Preserve a wide band of
    # saturated cloth between the two narrow reflective cuff tapes.
    def guard(t, center, half_width, area):
        edge = np.abs(t - center)
        coat(area * smooth(half_width + 0.012, half_width + 0.006, edge), SEAL)
        coat(area * strip(edge, half_width + 0.002, 0.006), STONE)
        ribs = strip(repeat(t - center, 0.018), 0, 0.009)
        coat(area * smooth(half_width, half_width - 0.006, edge),
             GUARD * (0.6 + 0.4 * ribs[:, None]))

    guard(ax, 0.556, 0.044, arm)
    guard(y, 0.486, 0.058, np.ones_like(y))
    coat(arm * strip(ax, 0.331, 0.070), GUARD)
    coat(arm * strip(ax, 0.348, 0.021), STONE)
    coat(arm * strip(ax, 0.380, 0.006), STONE)
    coat(arm * strip(ax, 0.678, 0.015), STONE)
    coat(arm * smooth(0.716, 0.722, ax), SEAL)
    coat(arm * strip(ax, 0.743, 0.031), GUARD)
    coat(arm * strip(ax, 0.734, 0.006), ALLOY, 0.5, 0.45)
    coat(arm * band(0.774, 0.852, ax) * smooth(1.37, 1.39, y), GUARD)

    # Boot tread, toe guards, welt and keeper strap.
    toe = smooth(0.107, 0.115, z + 0.20 * (ax - 0.24))
    coat(smooth(0.198, 0.189, y), GUARD)
    coat(band(0.052, 0.174, y) * toe, SEAL)
    coat(band(0.080, 0.156, y) * (1 - toe) * strip(repeat(y, 0.024), 0, 0.012), SEAL)
    coat(strip(y, 0.170, 0.025), SEAL)
    coat(strip(y, 0.172, 0.010), dye * 0.57)
    coat(strip(y, 0.196, 0.008), STONE)
    coat(strip(y, 0.060, 0.009), ALLOY)
    coat(smooth(0.054, 0.049, y), SEAL, 0.92)
    tread = strip(repeat(z + 0.38 * np.abs(ax - 0.25), 0.038), 0, 0.024)
    coat(smooth(0.040, 0.033, y) * tread, GUARD * 0.55, 0.94)
    # Raised outer shin panel, front cargo pocket and stitched flap.
    coat(band(0.226, 0.385, y) * smooth(0.023, 0.030, z), GUARD)
    coat(strip(y, 0.245, 0.011), STONE)
    leg = ax + 0.16 * (y - 0.68)
    pocket = strip(leg, 0.156, 0.129) * band(0.607, 0.790, y) * smooth(0.04, 0.06, z)
    coat(pocket, SEAL)
    coat(pocket * strip(leg, 0.156, 0.114) * band(0.617, 0.731, y), dye * 0.66)
    coat(pocket * strip(y, 0.762, 0.038), GUARD)
    coat(pocket * strip(leg, 0.160, 0.026) * strip(y, 0.731, 0.021), STONE)

    # Harness over the pressure closure, with webbing and two latch plates.
    front = smooth(0.067, 0.091, z)
    chest = band(0.955, 1.46, y) * front
    coat(chest * strip(x, 0, 0.029), SEAL)
    coat(chest * strip(x, 0, 0.007), ALLOY)
    strap = ax - 0.095 * (y - 1.07)
    web = np.maximum(strip(strap, 0.111, 0.053) * band(0.933, 1.445, y),
                     strip(y, 0.931, 0.086))
    coat(web, SEAL)
    stitch = strip(np.abs(strap - 0.111), 0.020, 0.004) * strip(repeat(y, 0.010), 0, 0.007)
    coat(web * stitch, GUARD * 2.2)
    coat(front * strip(y, 0.931, 0.069) * strip(x, 0, 0.097), ALLOY, 0.55, 0.55)
    coat(front * strip(y, 0.931, 0.041) * strip(x, 0, 0.064), GUARD)
    coat(front * strip(y, 1.101, 0.057) * strip(strap, 0.111, 0.068), ALLOY, 0.55, 0.55)
    coat(front * strip(y, 1.101, 0.029) * strip(strap, 0.111, 0.051), SEAL)
    # Chest recorder and recessed glass display. Only the indicator emits.
    unit = chest * strip(x, 0, 0.198) * strip(y, 1.258, 0.146)
    coat(unit, SEAL)
    coat(unit * strip(x, 0, 0.172) * strip(y, 1.258, 0.121), STONE, 0.67)
    coat(unit * strip(x, 0, 0.140) * strip(y, 1.241, 0.052), SEAL, 0.39)
    led = unit * strip(y, 1.291, 0.017) * strip(x, -0.050, 0.032)
    coat(led, (0.08, 0.50, 0.50))
    coat(unit * strip(y, 1.291, 0.018) * strip(x, 0.039, 0.060), GUARD)
    # Folded backpack shell, abrasion rails, top flap and vents.
    pack = smooth(-0.114, -0.148, z) * band(1.091, 1.654, y, 0.013)
    coat(pack, GUARD)
    coat(pack * band(1.188, 1.538, y) * strip(x, 0, 0.258), SEAL)
    coat(pack * band(1.257, 1.472, y) * strip(x, 0, 0.216), dye * 0.70)
    coat(pack * band(1.299, 1.417, y) * strip(x, 0, 0.155)
         * strip(repeat(y, 0.023), 0, 0.012), SEAL)
    coat(pack * strip(ax, 0.154, 0.019), ALLOY, 0.57, 0.34)
    coat(pack * strip(y, 1.571, 0.018), STONE)
    # Flexible collar and ceramic helmet. A narrow gasket rings the lens.
    head = smooth(1.456, 1.477, y) * smooth(0.184, 0.143, ax) * (1 - pack)
    coat(head, SEAL)
    coat(head * band(1.478, 1.528, y) * strip(repeat(y, 0.014), 0, 0.007), GUARD)
    coat(head * strip(y, 1.532, 0.013), ALLOY, 0.54, 0.38)
    shell = head * smooth(1.543, 1.548, y)
    coat(shell, dye * 0.91, 0.69)
    coat(shell * strip(ax, 0.056, 0.015), STONE, 0.65)
    if role == "cartographer":
        marine = np.array([.025, .128, .28])
        marker = np.array([.85, .09, .024])
        coat(shell * strip(x, 0, .08), marine)
        coat(shell * strip(x, 0, .012), marker)
        coat(arm * band(.40, .49, ax), marine)
        coat(arm * strip(ax, .427, .012), marker)
        coat(band(.79, 1.13, y) * band(.1, .27, ax), marine)
        coat(strip(y, .88, .027) * band(.1, .27, ax), marker)
    # Helmet side seals sit behind the front arc of the visor.
    ear = np.hypot(y - 1.643, z - 0.011)
    coat(shell * smooth(0.067, 0.060, ear), SEAL)
    coat(shell * strip(ear, 0.049, 0.011), ALLOY, 0.54, 0.36)
    coat(shell * smooth(0.040, 0.034, ear), GUARD)
    coat(shell * smooth(0.023, 0.019, ear), dye, 0.65)
    az = np.arctan2(x, np.maximum(z + 0.02, 0.0001))
    el = (y - 1.662) / 0.17
    radius = ((np.abs(az) / 0.810)**4 + (np.abs(el) / 0.505)**4)**0.25
    lens = shell * smooth(0.0, 0.03, z)
    coat(lens * smooth(1.235, 1.20, radius), SEAL)
    coat(lens * strip(radius, 1.135, 0.065, 0.021), ALLOY, 0.51, 0.32)
    glass = lens * smooth(1.015, 0.978, radius)
    sky = smooth(-0.19, 0.38, el - 0.19 * az)
    tint = (SEAL * 0.32 + sky[:, None] * np.array([0.016, 0.046, 0.072], dtype=np.float32))
    coat(glass, tint, 0.33, 0.61)
    # Scuff exposed panel edges. The glass stays clean and takes its
    # highlights from the actual lighting.
    scuff = smooth(1.13, 1.56, fleck) * (1 - glass)
    color += (STONE - color) * (scuff * 0.16)[:, None]
    color *= (1 - 0.32 * strip(y, 1.464, 0.066, 0.036) * head)[:, None]
    return color, rough, metal, led


def to_srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


def png(array, colors=None):
    image = Image.fromarray((np.clip(array, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8))
    if colors:
        # No dither: error diffusion speckled the flat panels up close.
        image = image.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                               dither=Image.Dither.NONE)
    out = BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()


def repaint(data: bytes, preview: Path | None = None, role: str | None = None) -> bytes:
    document, binary = unpack_glb(data)
    binary = bytes(binary)
    body = [(mesh, prim) for mesh in document["meshes"] for prim in mesh["primitives"]
            if "COLOR_0" in prim["attributes"]]
    if len(body) != 1:
        raise ValueError(f"expected one vertex-colored suit primitive, found {len(body)}")
    _, prim = body[0]
    position = read(document, binary, prim["attributes"]["POSITION"])
    uv = read(document, binary, prim["attributes"]["TEXCOORD_0"])
    source = read(document, binary, prim["attributes"]["COLOR_0"])[:, :3]
    tris = read(document, binary, prim["indices"]).astype(np.int64).reshape(-1, 3)
    painted = np.all(source > 0.999)
    if painted and role is None:
        raise ValueError("pass --role when repainting an existing white-vertex uniform")
    if not painted:
        if role is None:
            value = source.max(axis=1)
            chroma = value - source.min(axis=1)
            vivid = (chroma / np.maximum(value, 1e-6) > 0.5) & (value > 0.3)
            if vivid.sum() < 100:
                raise ValueError("no role color found in the suit's vertex colors")
            red, green, blue = np.median(source[vivid], axis=0)
            if red > 2.5 * max(green, blue):
                role = "engineer"
            elif red < 0.5 * green:
                role = "biologist"
            else:
                role = "surveyor"
        uv = repack(uv, tris, SIZE)
    maps, cover = rasterize(uv, tris, position, SIZE)
    # Shade small batches to avoid holding dozens of full-resolution masks.
    texels = np.zeros((SIZE, SIZE, 6), dtype=np.float32)
    for start in range(0, SIZE, 128):
        rows = slice(start, start + 128)
        inside = cover[rows]
        color, rough, metal, light = paint(maps[rows][inside], role)
        texels[rows][inside] = np.column_stack((to_srgb(color), rough, metal, light))
    # The atlas leaves three texels between each island and its bounding box.
    padded = dilate(texels, cover, 5)
    base = padded[..., :3]
    orm = np.dstack((np.ones_like(padded[..., 3]), padded[..., 3:5]))
    glow = np.repeat(padded[..., 5:6], 3, axis=2)
    glow_small = np.asarray(Image.fromarray((glow * 255).astype(np.uint8)).resize(
        (SIZE // 2, SIZE // 2), Image.Resampling.BOX), dtype=np.float32) / 255.0
    orm_small = np.asarray(Image.fromarray((orm * 255).astype(np.uint8)).resize(
        (SIZE // 2, SIZE // 2), Image.Resampling.BOX), dtype=np.float32) / 255.0
    if preview:
        views = []
        pts = maps[..., :3][cover]
        cols = (base[cover] * 255).astype(np.uint8)
        scale = 620 / 1.9
        for axis, sign, depth in ((0, 1, 2), (2, -1, 0), (0, -1, 2)):
            canvas = np.full((640, 640, 3), 48, dtype=np.uint8)
            d = pts[:, depth] * (1 if (axis, sign) != (0, -1) else -1)
            order = np.argsort(d)
            px = np.clip((pts[order, axis] * sign * scale + 320).astype(int), 0, 639)
            py = np.clip((630 - pts[order, 1] * scale).astype(int), 0, 639)
            canvas[py, px] = cols[order]
            views.append(canvas)
        Image.fromarray(np.concatenate(views, axis=1)).save(preview)

    # Bind the textures; drop the vertex color the base texture replaces.
    material = document["materials"][prim["material"]]
    pbr = material.setdefault("pbrMetallicRoughness", {})
    images = document.setdefault("images", [])
    textures = document.setdefault("textures", [])
    views = document["bufferViews"]
    payloads = {}

    def image_slot(texture_ref, name):
        if texture_ref is not None:
            index = textures[texture_ref["index"]]["source"]
            images[index]["name"] = name
            return texture_ref, images[index]["bufferView"]
        views.append({"buffer": 0, "byteOffset": 0, "byteLength": 0})
        images.append({"bufferView": len(views) - 1, "mimeType": "image/png", "name": name})
        entry = {"source": len(images) - 1}
        if document.get("samplers"):
            entry["sampler"] = 0
        textures.append(entry)
        return {"index": len(textures) - 1}, len(views) - 1

    pbr["baseColorTexture"], view = image_slot(pbr.get("baseColorTexture"), "suit base")
    payloads[view] = png(base, 256)
    pbr["metallicRoughnessTexture"], view = image_slot(pbr.get("metallicRoughnessTexture"), "suit orm")
    payloads[view] = png(orm_small, 128)
    material["emissiveTexture"], view = image_slot(material.get("emissiveTexture"), "role glow")
    payloads[view] = png(glow_small, 16)
    material["emissiveFactor"] = [0.02, 0.36, 0.40]
    pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
    pbr["roughnessFactor"] = 1.0
    pbr["metallicFactor"] = 1.0
    if not painted:
        # The vertex color stays as an attribute (other tools read the suit's
        # full vertex layout) but turns white, so it no longer tints the base.
        acc = document["accessors"][prim["attributes"]["COLOR_0"]]
        if acc["componentType"] != 5126:
            raise ValueError("expected float vertex colors")
        cview = views[acc["bufferView"]]
        start = cview.get("byteOffset", 0) + acc.get("byteOffset", 0)
        width = WIDTH[acc["type"]]
        stride = cview.get("byteStride") or 4 * width
        mutable = bytearray(binary)
        white = np.ones(width, dtype="<f4").tobytes()
        for i in range(acc["count"]):
            mutable[start + i * stride:start + i * stride + 4 * width] = white
        binary = bytes(mutable)
        for key in ("min", "max"):
            if key in acc:
                acc[key] = [1.0] * width

        # The repacked UVs, in place.
        acc = document["accessors"][prim["attributes"]["TEXCOORD_0"]]
        if acc["componentType"] != 5126:
            raise ValueError("expected float UVs")
        uview = views[acc["bufferView"]]
        start = uview.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = uview.get("byteStride") or 8
        mutable = bytearray(binary)
        packed = uv.astype("<f4")
        for i in range(acc["count"]):
            mutable[start + i * stride:start + i * stride + 8] = packed[i].tobytes()
        binary = bytes(mutable)
        if "min" in acc:
            acc["min"] = packed.min(axis=0).tolist()
            acc["max"] = packed.max(axis=0).tolist()

    order = sorted(range(len(views)), key=lambda i: (views[i].get("byteOffset", 0), i))
    new = bytearray()
    for i in order:
        view = views[i]
        start = view.get("byteOffset", 0)
        chunk = payloads.get(i, binary[start:start + view["byteLength"]])
        new += b"\0" * (-len(new) % 4)
        view["byteOffset"] = len(new)
        view["byteLength"] = len(chunk)
        new += chunk
    new += b"\0" * (-len(new) % 4)
    document["buffers"][0]["byteLength"] = len(new)
    return pack_glb(document, bytes(new))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path, help="write front, side and back point renders")
    parser.add_argument("--role", choices=UNIFORMS, help="required for an already painted suit")
    args = parser.parse_args()
    out = repaint(args.source.read_bytes(), args.preview, args.role)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(out)
    print(f"wrote {args.output} ({len(out):,} bytes)")


if __name__ == "__main__":
    main()
