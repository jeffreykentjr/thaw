#!/usr/bin/env python3
"""Paint the scientist suits in place: role panels, joints, visor and trim.

Run with the repository Python (NumPy and Pillow; no Blender):

    .venv/bin/python tools/viewer/paint_suits.py IN.glb OUT.glb [--preview P.png]

The rigged suit GLBs keep their geometry, skin, clips, UVs and attached
parts. Only the body material changes: its per-vertex color, whose role
regions followed the mesh's ragged triangles, is replaced by three textures
painted in the suit's own UV atlas from the bind-pose position of every
texel:

- base color (2k, charts repacked with gutters): the role color on the helmet shell, torso, upper arms,
  forearms, thighs and shins; off-white joints (neck ring, shoulders' cuffs,
  elbows, wrists, waist, knees) and pack; graphite gloves and soles; a black
  visor in an off-white frame with one sky glint; a chest unit; dark piping
  where a panel meets a joint; a faint rib in the fabric;
- occlusion-roughness-metallic: fabric, hard joints, rubber, and a glossy
  metallic visor, so the suit is not one roughness;
- emissive mask: the role panels, for the faint role-hue glow the look adds.

The role color is the suit's own: the median of the saturated vertex colors
already in the file, so the tuned hue and saturation carry over. The source
vertex color's value survives as a soft crease shade. Bind pose: Y up, the
suit 1.83 tall, arms out along X, the visor toward +Z.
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
OFF_WHITE = (0.80, 0.77, 0.70)      # linear; about #E8E4DA
GRAPHITE = (0.020, 0.021, 0.024)
BOOT = (0.11, 0.115, 0.125)
VISOR = (0.006, 0.007, 0.009)
GLINT = (0.92, 0.96, 1.0)
STRAP = (0.045, 0.047, 0.052)
PAD = (0.07, 0.072, 0.08)
ALLOY = (0.55, 0.56, 0.56)
# A role whose source color is a pure red paints as the art bible's pink
# (about #E08A98 once lit), linear.
PINK = (0.73, 0.15, 0.23)
PIPING = 0.58                        # value multiplier in a seam line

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


def paint(position, shade, role):
    """Base color (linear), roughness, metallic and the role mask per texel."""
    x, y, z = position[..., 0], position[..., 1], position[..., 2]
    ax = np.abs(x)
    arm = smooth(0.27, 0.29, ax) * band(1.12, 1.56, y, 0.02)
    body = 1.0 - arm
    head = smooth(1.515, 1.53, y) * body
    # Role panels.
    legs = (band(0.135, 0.425, y) + band(0.535, 0.865, y)) * body
    # The torso panel runs up over the shoulders to the neck. A panel edge
    # at shoulder height crossed the near-level shoulder tops, where a
    # height contour wanders, and drew ragged white and dark fragments.
    neck = 1.0 - smooth(0.10, 0.125, np.sqrt(x * x + z * z))
    torso = band(0.975, 1.60, y) * body * (1.0 - head) * (1.0 - neck * smooth(1.46, 1.475, y))
    sleeves = (band(0.35, 0.515, ax) + band(0.605, 0.775, ax)) * arm
    panel = np.clip(legs + torso + sleeves + head, 0.0, 1.0)
    # The pack's flat back face stays hard off-white, with one role stripe.
    # The threshold sits well behind the torso: nearer, the uneven back of
    # the suit crossed it and drew ragged white fragments.
    pack = smooth(-0.195, -0.215, z) * band(1.0, 1.5, y, 0.01) * (1.0 - smooth(0.24, 0.26, ax))
    stripe = band(1.34, 1.385, y, 0.004)
    panel = panel * (1.0 - pack) + pack * stripe
    # Fabric rib: along the limb it runs across.
    along = np.where(arm > 0.5, ax, y)
    rib = 1.0 + 0.045 * np.sin(along * (2.0 * np.pi / 0.032))
    color = np.empty(position.shape, dtype=np.float32)
    for k in range(3):
        color[..., k] = OFF_WHITE[k] * (1.0 - panel) + role[k] * panel * rib
    rough = 0.5 + 0.1 * panel
    metal = np.zeros_like(x)
    # Piping: a dark line where each panel meets its joint.
    line = np.zeros_like(x)
    for edge in (0.135, 0.425, 0.535, 0.865, 0.975):
        line = np.maximum(line, np.exp(-((y - edge) / 0.0045) ** 2) * body * (1.0 - head))
    for edge in (0.35, 0.515, 0.605, 0.775):
        line = np.maximum(line, np.exp(-((ax - edge) / 0.0045) ** 2) * arm)
    line = np.maximum(line, np.exp(-((y - 1.52) / 0.006) ** 2) * body * neck)
    # Joint pads: a darker center line round each knee and elbow.
    line = np.maximum(line, 0.6 * np.exp(-((y - 0.48) / 0.004) ** 2) * body)
    line = np.maximum(line, 0.6 * np.exp(-((ax - 0.56) / 0.004) ** 2) * arm)
    color *= (1.0 - (1.0 - PIPING) * line)[..., None]
    # Gloves, soles and boots.
    glove = smooth(0.80, 0.815, ax) * arm
    sole = 1.0 - smooth(0.035, 0.05, y)
    boot = (1.0 - smooth(0.115, 0.13, y)) * (1.0 - sole)
    for mask, tone, r in ((boot, BOOT, 0.8), (glove, GRAPHITE, 0.75), (sole, GRAPHITE, 0.9)):
        color = color * (1.0 - mask[..., None]) + np.array(tone, dtype=np.float32) * mask[..., None]
        rough = rough * (1.0 - mask) + r * mask
        panel = panel * (1.0 - mask)
    # Harness: two graphite straps over the shoulders, front and back, and a
    # belt with a pale buckle and two pouches.
    strap = band(0.082, 0.128, ax, 0.003) * band(0.99, 1.43, y, 0.004) * body * (1.0 - head) * (1.0 - pack)
    belt = band(0.905, 0.972, y, 0.003) * body
    web = np.clip(strap + belt, 0.0, 1.0)
    weave = 0.82 + 0.18 * (np.sin(y * 900.0) * np.sin(ax * 900.0) > 0.0)
    for k in range(3):
        color[..., k] = color[..., k] * (1.0 - web) + STRAP[k] * weave * web
    stitch = web * (np.maximum(np.exp(-((ax - 0.089) / 0.0025) ** 2), np.exp(-((ax - 0.121) / 0.0025) ** 2)) * strap
                    + np.maximum(np.exp(-((y - 0.913) / 0.0025) ** 2), np.exp(-((y - 0.964) / 0.0025) ** 2)) * belt)
    stitch = stitch * (np.sin((y + ax) * 1400.0) > -0.2)
    color = color * (1.0 - 0.8 * stitch[..., None]) + np.array(OFF_WHITE, dtype=np.float32) * 0.8 * stitch[..., None]
    rough = rough * (1.0 - web) + 0.85 * web
    panel = panel * (1.0 - web)
    front = smooth(0.06, 0.09, z) * body
    buckle = band(-0.035, 0.035, x, 0.002) * band(0.90, 0.977, y, 0.002) * front
    hole = band(-0.018, 0.018, x, 0.002) * band(0.922, 0.955, y, 0.002) * front
    color = color * (1.0 - buckle[..., None]) + np.array(ALLOY, dtype=np.float32) * buckle[..., None]
    color = color * (1.0 - hole[..., None]) + np.array(GRAPHITE, dtype=np.float32) * hole[..., None]
    rough = rough * (1.0 - buckle) + 0.32 * buckle
    metal = metal * (1.0 - buckle) + 0.9 * buckle * (1.0 - hole)
    panel = panel * (1.0 - buckle)
    # Knee and elbow pads: graphite caps with a pale rim and three ridges.
    knee = band(0.435, 0.53, y, 0.004) * smooth(0.0, 0.03, z) * body
    elbow = band(0.525, 0.60, ax, 0.004) * smooth(0.0, -0.03, z) * arm
    for mask, along_pad, lo_pad in ((knee, y, 0.435), (elbow, ax, 0.525)):
        ridge = 0.75 + 0.25 * (np.sin((along_pad - lo_pad) * (2.0 * np.pi / 0.022)) > 0.0)
        tone = np.array(PAD, dtype=np.float32) * ridge[..., None]
        color = color * (1.0 - mask[..., None]) + tone * mask[..., None]
        rough = rough * (1.0 - mask) + 0.7 * mask
        panel = panel * (1.0 - mask)
    # Thigh pockets: a stitched outline with a flap line, on the front.
    pocket = band(0.055, 0.15, ax, 0.002) * band(0.60, 0.76, y, 0.002) * smooth(0.02, 0.05, z) * body
    inner = band(0.062, 0.143, ax, 0.002) * band(0.607, 0.753, y, 0.002)
    flap = np.exp(-((y - 0.715) / 0.004) ** 2)
    outline = pocket * np.clip((1.0 - inner) + flap, 0.0, 1.0)
    color *= (1.0 - 0.55 * outline)[..., None]
    # Chest unit: an off-white box with a dark frame, a screen and three
    # status marks, large enough to read at the follow camera.
    unit = band(-0.10, 0.10, x, 0.004) * band(1.185, 1.33, y, 0.004) * front
    frame = unit * (1.0 - band(-0.084, 0.084, x, 0.003) * band(1.20, 1.315, y, 0.003))
    color = color * (1.0 - unit[..., None]) + np.array(OFF_WHITE, dtype=np.float32) * unit[..., None]
    color *= (1.0 - 0.8 * frame)[..., None]
    for cx, tone in ((-0.05, (1.0, 0.45, 0.10)), (0.0, (0.28, 0.76, 1.0)), (0.05, (0.22, 0.87, 0.48))):
        mark = band(cx - 0.016, cx + 0.016, x, 0.002) * band(1.272, 1.30, y, 0.002) * front
        color = color * (1.0 - mark[..., None]) + np.array(tone, dtype=np.float32) * mark[..., None]
    screen = band(-0.068, 0.068, x, 0.003) * band(1.212, 1.256, y, 0.003) * front
    color = color * (1.0 - screen[..., None]) + np.array(GRAPHITE, dtype=np.float32) * screen[..., None]
    rough = rough * (1.0 - screen) + 0.12 * screen
    rough = rough * (1.0 - unit * (1.0 - screen)) + 0.4 * unit * (1.0 - screen)
    panel = panel * (1.0 - unit)
    # Visor: a rounded window on the front of the helmet, in a pale frame.
    cy = 1.665
    az = np.arctan2(x, np.maximum(z + 0.02, 1e-4))
    el = (y - cy) / 0.17
    shape = (np.abs(az) / 0.80) ** 4 + (np.abs(el + 0.03) / 0.50) ** 4
    facing = smooth(0.0, 0.03, z) * head
    visor = (1.0 - smooth(0.9, 1.0, shape)) * facing
    rim = (1.0 - smooth(1.35, 1.5, shape)) * facing * (1.0 - visor)
    color = color * (1.0 - rim[..., None]) + np.array(OFF_WHITE, dtype=np.float32) * rim[..., None]
    color = color * (1.0 - visor[..., None]) + np.array(VISOR, dtype=np.float32) * visor[..., None]
    rough = rough * (1.0 - visor) + 0.08 * visor
    metal = metal * (1.0 - visor) + 1.0 * visor
    # One sky glint, upper left of the visor, a slanted streak.
    gx, gy = (az + 0.34) / 0.27, (el - 0.17 - 0.25 * (az + 0.34)) / 0.12
    glint = (1.0 - smooth(0.6, 1.0, gx * gx + gy * gy)) * visor
    color = color * (1.0 - glint[..., None]) + np.array(GLINT, dtype=np.float32) * glint[..., None]
    rough = rough * (1.0 - glint) + 0.3 * glint
    metal = metal * (1.0 - glint)
    panel = panel * (1.0 - np.clip(visor + rim, 0.0, 1.0))
    # The source's vertex value is per vertex and coarse: as a shade it drew
    # torn triangles across the panels, so only a trace of it stays.
    crease = 0.95 + 0.05 * np.clip(shade / 0.7, 0.0, 1.0)
    color *= (crease * (1.0 - visor) + visor)[..., None]
    return np.clip(color, 0.0, 1.0), np.clip(rough, 0.04, 1.0), metal, np.clip(panel, 0.0, 1.0)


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


def repaint(data: bytes, preview: Path | None = None) -> bytes:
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
    value = source.max(axis=1)
    chroma = value - source.min(axis=1)
    vivid = (chroma / np.maximum(value, 1e-6) > 0.5) & (value > 0.3)
    if vivid.sum() < 100:
        raise ValueError("no role color found in the suit's vertex colors")
    role = np.median(source[vivid], axis=0)
    if role[0] > 2.5 * max(role[1], role[2]):
        role = np.array(PINK, dtype=np.float32)
    if value.min() > 0.999:
        raise ValueError("this suit is already painted; start from the vertex-colored source")
    uv = repack(uv, tris, SIZE)
    attrs = np.concatenate([position, value[:, None]], axis=1)
    maps, cover = rasterize(uv, tris, attrs, SIZE)
    color, rough, metal, panel = paint(maps[..., :3], maps[..., 3], role)
    base = dilate(to_srgb(color), cover)
    orm = dilate(np.stack([np.ones_like(rough), rough, metal], axis=-1), cover)
    glow = dilate(np.repeat(panel[..., None], 3, axis=2), cover, 4)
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
    pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
    pbr["roughnessFactor"] = 1.0
    pbr["metallicFactor"] = 1.0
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
    args = parser.parse_args()
    out = repaint(args.source.read_bytes(), args.preview)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(out)
    print(f"wrote {args.output} ({len(out):,} bytes)")


if __name__ == "__main__":
    main()
