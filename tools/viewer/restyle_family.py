#!/usr/bin/env python3
"""Restyle world GLBs as families that share palette, scale and shading.

One command per manifest, run with the repository Python (it starts Blender):

    .venv/bin/python tools/viewer/restyle_family.py tools/viewer/families/pbr.json \
        --out /tmp/restyled [--only thaw_station,thaw_grazer] [--sheets DIR] [--jobs 4]

The manifest (JSON; Blender's Python has no YAML) names a palette per family
and one entry per asset. Each asset goes through these steps in Blender:

1. Import, unparent static meshes and apply their transforms, then join them
   into one object. Rigged assets keep their hierarchy and animation.
2. Decimate to the triangle budget (collapse; UV seams are kept).
3. Bevel hard edges (hard-surface families only).
4. Scale to the manifest's scale chart. Each asset names a chart class whose
   target is in scientist heights (`su`) of height, footprint or length; one
   scientist is SCIENTIST_UNITS viewer units tall. The native size is the
   target divided by the uniform scale the viewer spawns the GLB with, so
   the Rust constants stay as they are (`fixed_scale` skips this for assets
   authored against a Rust offset). Static meshes get the scale applied;
   rigged assets carry it on their root node so the clips still line up.
5. Remap albedo toward the family palette in sRGB: pull hue toward the
   nearest palette hue, clamp saturation and value, then tint. Textures are
   remapped per pixel in their stored (sRGB) encoding; flat base colors are
   converted from linear to sRGB and back.
   A family or asset `materials` table gives an authored swatch (color,
   roughness, metallic, emission) by material name instead of the remap,
   and `snow` settles a snow swatch on upward faces of flat-colored parts.
6. Normalize roughness and metallic into the family range (factors and the
   green and blue channels of metallic-roughness maps).
7. Collapse flat-colored materials into one palette atlas material: a small
   base-color atlas, a metallic-roughness atlas and an emissive atlas, with
   each face's UVs on its swatch center and nearest filtering. Textured
   materials stay separate (downscaled to the family texture cap).
8. Bake ambient occlusion with Cycles into the COLOR_0 vertex color, which
   Bevy multiplies into the base color, with optional painted `wear`
   (per-face value jitter, lightened bevel edges, grime at the base). A temporary ground plane grounds the
   contact shadow unless the asset flies.
9. Export a GLB with modifiers applied, canonicalize its triangle order and
   losslessly repack its PNGs; then render an asset_sheet.py contact sheet.

Families marked `in_place` (the rigged scientist suits, whose bone-attached
parts do not survive Blender's glTF import) skip Blender: only material
factors and COLOR_0 values are rewritten (recolor_in_place).

Blender pitfalls handled here: view_layer.update() after every transform
change, transform_apply before export, color attribute domains, and sRGB vs
linear for colors and images. Procedural shader nodes are not supported: an
input that is not a flat value or an image texture is left as imported and
reported.
"""

from __future__ import annotations

import colorsys
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_path import find_blender  # noqa: E402

BLENDER = find_blender()
# Viewer units per scientist: the suit mesh is 1.82 m tall in its GLB and the
# viewer spawns it at 7.3 * SCIENTIST_SHELL_SCALE = 7.3 * 1.4
# (iso_world.rs).
SCIENTIST_UNITS = 1.82 * 7.3 * 1.4
ATLAS_CELL = 4
ATLAS_COLS = 16


# --------------------------------------------------------------------------
# Color helpers (shared by both sides; pure Python)
# --------------------------------------------------------------------------


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> float:
    c = max(0.0, c)
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_rgb(value: str) -> tuple[float, float, float]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))


def palette_hues(palette: dict) -> list[float]:
    hues = []
    for swatch in palette["swatches"]:
        h, s, _ = colorsys.rgb_to_hsv(*hex_rgb(swatch))
        if s > 0.08:
            hues.append(h)
    return hues


def remap_srgb(rgb, palette: dict):
    """Map one sRGB color toward the palette. Mirrors _remap_pixels."""
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    hues = palette_hues(palette)
    if hues and s > 0.02:
        deltas = [((p - h + 0.5) % 1.0) - 0.5 for p in hues]
        d = min(deltas, key=abs)
        h = (h + d * palette.get("hue_pull", 0.5)) % 1.0
    s = s * palette.get("sat_gain", 1.0)
    s = min(max(s, palette["sat"][0]), palette["sat"][1])
    v = v * palette.get("value_gain", 1.0) + palette.get("value_bias", 0.0)
    v = min(max(v, palette["value"][0]), palette["value"][1])
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    tint = hex_rgb(palette["tint"]) if palette.get("tint") else None
    k = palette.get("tint_amount", 0.0)
    if tint and k:
        r, g, b = (c * (1 - k) + t * k for c, t in zip((r, g, b), tint))
    return (r, g, b)


# --------------------------------------------------------------------------
# Blender side
# --------------------------------------------------------------------------


def _remap_pixels(np, px, palette):
    """Vectorized remap_srgb over an (N, 3) float array of sRGB values."""
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    mx = px.max(axis=1)
    mn = px.min(axis=1)
    v = mx
    delta = mx - mn
    s = np.where(mx > 1e-6, delta / np.maximum(mx, 1e-6), 0.0)
    safe = np.maximum(delta, 1e-6)
    h = np.where(
        mx == r, ((g - b) / safe) % 6.0,
        np.where(mx == g, (b - r) / safe + 2.0, (r - g) / safe + 4.0),
    ) / 6.0
    h = np.where(delta > 1e-6, h, 0.0)
    hues = palette_hues(palette)
    if hues:
        deltas = np.stack([((p - h + 0.5) % 1.0) - 0.5 for p in hues], axis=1)
        pick = np.take_along_axis(deltas, np.abs(deltas).argmin(axis=1)[:, None], axis=1)[:, 0]
        h = np.where(s > 0.02, (h + pick * palette.get("hue_pull", 0.5)) % 1.0, h)
    s = np.clip(s * palette.get("sat_gain", 1.0), *palette["sat"])
    v = np.clip(v * palette.get("value_gain", 1.0) + palette.get("value_bias", 0.0),
                *palette["value"])
    i = np.floor(h * 6.0)
    f = h * 6.0 - i
    p = v * (1 - s)
    q = v * (1 - s * f)
    t = v * (1 - s * (1 - f))
    i = i.astype(int) % 6
    out = np.select(
        [i[:, None] == k for k in range(6)],
        [np.stack(c, axis=1) for c in (
            (v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))],
    )
    if palette.get("tint") and palette.get("tint_amount", 0.0):
        k = palette["tint_amount"]
        out = out * (1 - k) + np.array(hex_rgb(palette["tint"])) * k
    return np.clip(out, 0.0, 1.0)


def _wear_factors(np, me, matrix, wear):
    """Per-corner painted wear for flat-colored hard surface, as a multiplier.

    Every face gets a small deterministic value jitter, so large panels read
    as painted plates rather than one flat primitive; narrow faces (bevels and
    trims, shortest edge under `edge_width`) are lightened like chipped paint
    on a worn edge; and faces near the base darken with grime. Folded into
    COLOR_0 with the AO, so it costs no texture.
    """
    zs = [(matrix @ v.co).z for v in me.vertices]
    base = min(zs)
    face = np.ones(len(me.polygons))
    for i, poly in enumerate(me.polygons):
        c = matrix @ poly.center
        h = math.sin(c.x * 12.9898 + c.y * 78.233 + c.z * 37.719) * 43758.5453
        jitter = (h - math.floor(h)) * 2.0 - 1.0
        f = 1.0 + jitter * wear.get("jitter", 0.06)
        verts = [matrix @ me.vertices[k].co for k in poly.vertices]
        edges = [(verts[k] - verts[(k + 1) % len(verts)]).length for k in range(len(verts))]
        if min(edges) < wear.get("edge_width", 0.8) and max(edges) > 3 * min(edges):
            f *= 1.0 + wear.get("edge_lighten", 0.12)
        rise = c.z - base
        grime_h = wear.get("grime_height", 3.0)
        if rise < grime_h:
            f *= 1.0 - wear.get("grime", 0.15) * (1.0 - rise / grime_h)
        face[i] = f
    loop_face = np.empty(len(me.loops), dtype=np.int64)
    for poly in me.polygons:
        loop_face[poly.loop_start:poly.loop_start + poly.loop_total] = poly.index
    return face[loop_face]


def _blender_main(job: dict) -> None:
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector

    asset = job["asset"]
    family = job["family"]
    palette = family["palette"]
    report = {"name": asset["name"], "warnings": []}
    warn = report["warnings"].append

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=job["source"])
    view_layer = bpy.context.view_layer
    view_layer.update()
    # The importer's bone display shapes are hidden meshes; drop them.
    for o in list(scene.objects):
        if o.type == "MESH" and not o.visible_get():
            bpy.data.objects.remove(o)
    view_layer.update()
    objects = list(scene.objects)
    meshes = [o for o in objects if o.type == "MESH"]
    rigged = any(o.type == "ARMATURE" for o in objects) or bool(bpy.data.actions)
    report["rigged"] = rigged
    supported = asset.get('supported_parts', False)
    if type(supported) is not bool:
        raise ValueError('supported_parts must be a boolean')
    if supported:
        if rigged:
            raise ValueError('supported colony parts must be static')
        from colony_support import blender_snapshot, validate, restyle_snapshot, check_restyle
        validate(blender_snapshot(objects))
        support_before = restyle_snapshot(objects)
        for obj in meshes:
            if obj.data.users > 1:
                obj.data = obj.data.copy()
        report['supported_parts'] = True

    def select_only(objs, active=None):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        view_layer.objects.active = active or (objs[0] if objs else None)

    def tri_count(objs):
        depsgraph = bpy.context.evaluated_depsgraph_get()
        total = 0
        for o in objs:
            ev = o.evaluated_get(depsgraph)
            m = ev.to_mesh()
            m.calc_loop_triangles()
            total += len(m.loop_triangles)
            ev.to_mesh_clear()
        return total

    def world_bounds(objs):
        depsgraph = bpy.context.evaluated_depsgraph_get()
        pts = []
        for o in objs:
            ev = o.evaluated_get(depsgraph)
            m = ev.to_mesh()
            co = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            mw = np.array(o.matrix_world)
            pts.append(co @ mw[:3, :3].T + mw[:3, 3])
            ev.to_mesh_clear()
        pts = np.concatenate(pts)
        return pts.min(axis=0), pts.max(axis=0)

    report["source_triangles"] = tri_count(meshes)

    # 1. Static: unparent, apply transforms, join into one mesh object.
    if not rigged and not supported:
        # The exporter shares one mesh between identical parts (instances);
        # applying a transform to shared data would move only one copy.
        for o in meshes:
            if o.data.users > 1:
                o.data = o.data.copy()
        select_only(meshes)
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        view_layer.update()
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        view_layer.update()
        if len(meshes) > 1:
            select_only(meshes, meshes[0])
            bpy.ops.object.join()
            view_layer.update()
        meshes = [view_layer.objects.active]
        for o in list(scene.objects):
            # fx_* empties are effect anchors the viewer looks up by name.
            if o.type == "EMPTY" and not o.children and not o.name.startswith("fx_"):
                bpy.data.objects.remove(o)
        view_layer.update()

    # 2. Decimate to the triangle budget.
    budget = asset.get("tri_budget", family.get("tri_budget"))
    tris = tri_count(meshes)
    if budget and tris > budget:
        if supported:
            raise ValueError('supported parts exceed the unchanged triangle budget; refusing seam decimation')
        ratio = budget / tris
        for o in meshes:
            if o.data.shape_keys:
                warn(f"{o.name}: shape keys block decimation")
                continue
            mod = o.modifiers.new("restyle_decimate", "DECIMATE")
            mod.decimate_type = "COLLAPSE"
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            select_only([o])
            bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        view_layer.update()

    # 3. Bevel hard edges.
    bevel = asset.get("bevel", family.get("bevel"))
    if bevel and supported:
        raise ValueError('supported parts refuse geometry-changing bevels')
    if bevel and not rigged:
        for o in meshes:
            mod = o.modifiers.new("restyle_bevel", "BEVEL")
            mod.width = bevel["width"]
            mod.segments = bevel.get("segments", 1)
            mod.limit_method = "ANGLE"
            mod.angle_limit = math.radians(bevel.get("angle", 35))
            mod.harden_normals = False
            select_only([o])
            bpy.ops.object.modifier_apply(modifier=mod.name)
        view_layer.update()

    # 4. Scale to the chart.
    lo, hi = world_bounds(meshes)
    size = hi - lo
    game_scale = asset.get("game_scale", 1.0)
    chart = job["chart"]
    measure = chart.get("measure", "height")
    axis_size = {
        "height": size[2],
        "footprint": max(size[0], size[1]),
        "length": max(size[0], size[1]),
    }[measure]
    target_units = chart["su"] * SCIENTIST_UNITS
    factor = target_units / game_scale / max(axis_size, 1e-6)
    if asset.get("fixed_scale"):
        # Authored against a Rust contract (a seam or socket offset): report
        # the chart deviation instead of moving the contract point.
        if abs(factor - 1.0) > 0.1:
            warn(f"fixed scale is {1 / factor:.2f}x the chart target")
        factor = 1.0
    report["scale_factor"] = round(factor, 4)
    if abs(factor - 1.0) > 1e-3:
        if rigged or supported:
            roots = [o for o in objects if o.parent is None]
            for o in roots:
                o.location = o.location * factor
                o.scale = o.scale * factor
        else:
            for o in list(scene.objects):
                if o.type == "MESH":
                    o.data.transform(Matrix.Scale(factor, 4))
                    o.data.update()
                else:
                    o.location = o.location * factor
                    if o.type == "LIGHT":
                        # Keep the lit area the same relative to the asset.
                        o.data.energy *= factor * factor
        view_layer.update()
    lo, hi = world_bounds(meshes)
    report["bounds_units"] = [round(float(x) * game_scale, 2) for x in (hi - lo)]
    report["height_su"] = round(float(hi[2] - lo[2]) * game_scale / SCIENTIST_UNITS, 3)

    # 5-7. Materials.
    rough_lo, rough_hi = family.get("roughness", [0.35, 0.95])
    metal_hi = family.get("metallic_max", 0.3)
    tex_cap = asset.get("texture_size", family.get("texture_size", 512))
    flat = {}
    overrides = dict(family.get("materials", {}))
    overrides.update(asset.get("materials", {}))

    def flat_spec(spec):
        emission = spec.get("emission", 0.0)
        return {
            "rgb": hex_rgb(spec["color"]),
            "rough": spec.get("roughness", (rough_lo + rough_hi) / 2),
            "metal": spec.get("metallic", 0.0),
            "emit": hex_rgb(spec.get("emit", spec["color"])) if emission else (0.0, 0.0, 0.0),
            "emission": emission,
        }
    textured = set()

    def input_source(socket):
        if not socket.is_linked:
            return None
        return socket.links[0].from_node

    def upstream_image(node, depth=0):
        if node is None or depth > 4:
            return None
        if node.type == "TEX_IMAGE":
            return node
        for inp in node.inputs:
            if inp.is_linked:
                found = upstream_image(inp.links[0].from_node, depth + 1)
                if found:
                    return found
        return None

    # Slot order, not a set: the atlas cells follow it, so a rebuild lays
    # the palette out the same way every time.
    materials = list(dict.fromkeys(
        s.material for o in meshes for s in o.material_slots if s.material))
    for mat in materials:
        if family.get("backface_culling") is not None:
            mat.use_backface_culling = family["backface_culling"]
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            warn(f"{mat.name}: no Principled BSDF, left as imported")
            continue
        base = bsdf.inputs["Base Color"]
        rough = bsdf.inputs["Roughness"]
        metal = bsdf.inputs["Metallic"]
        image_node = upstream_image(input_source(base))
        if image_node is not None and image_node.image is not None:
            textured.add(mat)
            img = image_node.image
            if max(img.size) > tex_cap:
                k = tex_cap / max(img.size)
                img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k)))
            px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(-1, 4)
            if img.colorspace_settings.name not in ("sRGB",):
                warn(f"{img.name}: base color image in {img.colorspace_settings.name}")
            px[:, :3] = _remap_pixels(np, px[:, :3].astype(np.float64), palette)
            img.pixels.foreach_set(px.ravel())
            img.update()
            img.pack()
            # Metallic-roughness map: G roughness, B metallic, stored linear.
            mr = upstream_image(input_source(rough))
            if mr is not None and mr.image is not None:
                mimg = mr.image
                if max(mimg.size) > tex_cap:
                    k = tex_cap / max(mimg.size)
                    mimg.scale(max(1, int(mimg.size[0] * k)), max(1, int(mimg.size[1] * k)))
                mpx = np.empty(mimg.size[0] * mimg.size[1] * 4, dtype=np.float32)
                mimg.pixels.foreach_get(mpx)
                mpx = mpx.reshape(-1, 4)
                g = mpx[:, 1]
                lo_g, hi_g = np.percentile(g, 2), np.percentile(g, 98)
                mpx[:, 1] = rough_lo + (np.clip(g, lo_g, hi_g) - lo_g) / max(hi_g - lo_g, 1e-3) * (
                    rough_hi - rough_lo)
                mpx[:, 2] = np.minimum(mpx[:, 2], metal_hi)
                mimg.pixels.foreach_set(mpx.ravel())
                mimg.update()
                mimg.pack()
            if mr is not None and family.get("drop_mr_texture"):
                # Roughness detail does not read at game size; a flat
                # factor halves the texture payload.
                for sock in (rough, metal):
                    if sock.is_linked:
                        mat.node_tree.links.remove(sock.links[0])
                rough.default_value = (rough_lo + rough_hi) / 2
                metal.default_value = 0.0
            elif not rough.is_linked:
                rough.default_value = min(max(rough.default_value, rough_lo), rough_hi)
            if not metal.is_linked:
                metal.default_value = min(metal.default_value, metal_hi)
            # Normal maps cost bytes and blur at game size; drop them.
            nrm = bsdf.inputs["Normal"]
            if nrm.is_linked and family.get("drop_normal_maps", True):
                mat.node_tree.links.remove(nrm.links[0])
            continue
        factor_socket = base
        src = input_source(base)
        if src is not None and src.type == "MIX" and src.blend_type == "MULTIPLY":
            # The importer's COLOR_0 x baseColorFactor pattern. The vertex
            # color is kept (and multiplied by AO below); remap the factor.
            a, b = src.inputs[6], src.inputs[7]
            flat_in = [i for i in (a, b) if not i.is_linked]
            vc_in = [i for i in (a, b) if i.is_linked and i.links[0].from_node.type == "VERTEX_COLOR"]
            if len(flat_in) == 1 and len(vc_in) == 1:
                factor_socket = flat_in[0]
        if factor_socket.is_linked or (factor_socket is base and base.is_linked):
            warn(f"{mat.name}: procedural base color, left as imported")
            continue
        lin = tuple(factor_socket.default_value)[:3]
        srgb = remap_srgb(tuple(linear_to_srgb(c) for c in lin), palette)
        emission = 0.0
        emit_rgb = (0.0, 0.0, 0.0)
        em_in = bsdf.inputs.get("Emission Strength")
        if em_in is not None and em_in.default_value > 0 and not bsdf.inputs["Emission Color"].is_linked:
            ec = tuple(bsdf.inputs["Emission Color"].default_value)[:3]
            if max(ec) > 0:
                emission = em_in.default_value
                emit_rgb = tuple(linear_to_srgb(c) for c in ec)
        flat[mat] = {
            "rgb": srgb,
            "rough": min(max(rough.default_value if not rough.is_linked else 0.7, rough_lo), rough_hi),
            "metal": min(metal.default_value if not metal.is_linked else 0.0, metal_hi),
            "emit": emit_rgb,
            "emission": emission,
        }
        # An authored swatch for this material name replaces the remap.
        spec = overrides.get(mat.name)
        if spec is not None:
            flat[mat] = flat_spec(spec)
            if "separate_name" in spec:
                # A material the viewer drives at runtime stays out of the
                # atlas under a stable name, with its swatch set directly.
                e = flat.pop(mat)
                mat.name = spec["separate_name"]
                base.default_value = (*(srgb_to_linear(c) for c in e["rgb"]), 1.0)
                rough.default_value = e["rough"]
                metal.default_value = e["metal"]
                if e["emission"]:
                    bsdf.inputs["Emission Color"].default_value = (
                        *(srgb_to_linear(c) for c in e["emit"]), 1.0)
                    bsdf.inputs["Emission Strength"].default_value = e["emission"]

    # Snow settles on upward flat faces (a deterministic per-face draw, so
    # rebuilds are identical); lit, dark and glazed parts stay clear.
    snow = asset.get("snow", family.get("snow"))
    if snow and flat and not rigged:
        snow_mat = bpy.data.materials.new("snow")
        flat[snow_mat] = flat_spec(snow)
        exclude = set(snow.get("exclude", []))
        lo_n, hi_n = snow.get("normal", [0.45, 0.8])
        for o in meshes:
            slots = [sl.material for sl in o.material_slots]
            o.data.materials.append(snow_mat)
            snow_index = len(o.data.materials) - 1
            for poly in o.data.polygons:
                m = slots[poly.material_index] if poly.material_index < len(slots) else None
                if m not in flat or m.name in exclude or flat[m]["emission"] > 0:
                    continue
                t = (poly.normal.z - lo_n) / (hi_n - lo_n)
                if t <= 0:
                    continue
                if t >= 1.0:
                    poly.material_index = snow_index
                    continue
                # Hash a coarse cell, not the face, so partial snow falls in
                # drifts rather than a pie of alternating facets.
                cell = snow.get("cell", 0.0)
                c = poly.center
                if cell:
                    c = Vector((math.floor(c.x / cell), math.floor(c.y / cell), math.floor(c.z / cell)))
                h = math.sin(c.x * 12.9898 + c.y * 78.233 + c.z * 37.719) * 43758.5453
                if (h - math.floor(h)) < t * snow.get("coverage", 0.85):
                    poly.material_index = snow_index

    atlas_mat = None
    if flat and family.get("atlas", True):
        entries = list(flat.items())
        rows = math.ceil(len(entries) / ATLAS_COLS)
        width = ATLAS_COLS * ATLAS_CELL
        height = max(1, rows) * ATLAS_CELL
        # Power-of-two height keeps WebGL2 happy with any sampler.
        height = 1 << (height - 1).bit_length()
        base_px = np.ones((height, width, 4), dtype=np.float32)
        mr_px = np.ones((height, width, 4), dtype=np.float32)
        em_px = np.zeros((height, width, 4), dtype=np.float32)
        em_px[:, :, 3] = 1.0
        max_em = max((e["emission"] for _, e in entries), default=0.0)
        uv_of = {}
        for i, (mat, e) in enumerate(entries):
            cx, cy = i % ATLAS_COLS, i // ATLAS_COLS
            ys = slice(cy * ATLAS_CELL, (cy + 1) * ATLAS_CELL)
            xs = slice(cx * ATLAS_CELL, (cx + 1) * ATLAS_CELL)
            base_px[ys, xs, :3] = e["rgb"]
            mr_px[ys, xs, 0] = 0.0
            mr_px[ys, xs, 1] = e["rough"]
            mr_px[ys, xs, 2] = e["metal"]
            if max_em > 0 and e["emission"] > 0:
                em_px[ys, xs, :3] = [c * e["emission"] / max_em for c in e["emit"]]
            # Blender image rows run bottom to top, like UV v.
            uv_of[mat] = ((cx + 0.5) * ATLAS_CELL / width, (cy + 0.5) * ATLAS_CELL / height)

        def make_image(name, px, colorspace):
            img = bpy.data.images.new(name, width, height, alpha=False)
            img.colorspace_settings.name = colorspace
            img.pixels.foreach_set(px.ravel())
            img.file_format = "PNG"
            img.update()
            img.pack()
            return img

        fam = job["family_name"]
        atlas_mat = bpy.data.materials.new(f"{fam} palette")
        atlas_mat.use_nodes = True
        # Closed shells only: a single-sided material halves the fill cost.
        atlas_mat.use_backface_culling = family.get("backface_culling", True)
        nt = atlas_mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

        def tex(img):
            node = nt.nodes.new("ShaderNodeTexImage")
            node.image = img
            node.interpolation = "Closest"
            if supported:
                uv_map = nt.nodes.new('ShaderNodeUVMap')
                uv_map.uv_map = 'PaletteUV'
                nt.links.new(uv_map.outputs['UV'], node.inputs['Vector'])
            return node

        base_node = tex(make_image(f"{fam} base", base_px, "sRGB"))
        nt.links.new(base_node.outputs["Color"], bsdf.inputs["Base Color"])
        mr_node = tex(make_image(f"{fam} mr", mr_px, "Non-Color"))
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(mr_node.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
        if max_em > 0:
            em_node = tex(make_image(f"{fam} emissive", em_px, "sRGB"))
            nt.links.new(em_node.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = max_em
        # Point every flat face at its swatch.
        for o in meshes:
            me = o.data
            if not me.uv_layers:
                me.uv_layers.new(name="UVMap")
            uv = (me.uv_layers.new(name='PaletteUV').data if supported else me.uv_layers[0].data)
            slot_mats = [s.material for s in o.material_slots]
            keep = [m for m in slot_mats if m is not None and m not in flat]
            new_index = {}
            for poly in me.polygons:
                m = slot_mats[poly.material_index] if poly.material_index < len(slot_mats) else None
                if m in uv_of:
                    u, v = uv_of[m]
                    for li in poly.loop_indices:
                        uv[li].uv = (u, v)
            # Rebuild slots: atlas first, then textured materials.
            order = [atlas_mat] + keep
            for poly in me.polygons:
                m = slot_mats[poly.material_index] if poly.material_index < len(slot_mats) else None
                new_index[poly.index] = 0 if (m in flat or m is None) else 1 + keep.index(m)
            me.materials.clear()
            for m in order:
                me.materials.append(m)
            for poly in me.polygons:
                poly.material_index = new_index[poly.index]
            while not supported and len(me.uv_layers) > 1:
                me.uv_layers.remove(me.uv_layers[1])
        view_layer.update()
    report["materials"] = sorted(
        {s.material.name for o in meshes for s in o.material_slots if s.material})
    if len(report["materials"]) > 1:
        warn(f"{len(report['materials'])} materials after restyle")

    # 8. AO into COLOR_0.
    ao = asset.get("ao", family.get("ao", {"strength": 0.8}))
    if ao:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = ao.get("samples", 48)
        if supported:
            assert scene.cycles.device == 'CPU'
            print(f'Supported colony AO device={scene.cycles.device} samples={scene.cycles.samples}', flush=True)
        scene.render.bake.target = "VERTEX_COLORS"
        world = bpy.data.worlds.new("ao") if scene.world is None else scene.world
        scene.world = world
        world.light_settings.distance = ao.get("distance", 0.0) or float(max(hi - lo)) * 0.25
        ground = None
        if not asset.get("flying", False):
            lo, hi = world_bounds(meshes)
            pad = float(max(hi - lo))
            gm = bpy.data.meshes.new("ao ground")
            z = float(lo[2])
            gm.from_pydata([(lo[0] - pad, lo[1] - pad, z), (hi[0] + pad, lo[1] - pad, z),
                            (hi[0] + pad, hi[1] + pad, z), (lo[0] - pad, hi[1] + pad, z)],
                           [], [(0, 1, 2, 3)])
            ground = bpy.data.objects.new("ao ground", gm)
            scene.collection.objects.link(ground)
        # Existing COLOR_0 (authored corner colors) gets multiplied, not lost.
        for o in meshes:
            me = o.data
            prior = me.color_attributes.active_color
            prior_values = None
            if prior is not None:
                prior_values = np.empty(len(prior.data) * 4, dtype=np.float32)
                prior.data.foreach_get("color", prior_values)
                prior_domain = prior.domain
                me.color_attributes.remove(prior)
            attr = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
            me.color_attributes.active_color = attr
            me.attributes.active_color = attr
            select_only([o])
            if not o.material_slots:
                o.data.materials.append(bpy.data.materials.new("ao"))
            bpy.ops.object.bake(type="AO")
            vals = np.empty(len(attr.data) * 4, dtype=np.float32)
            attr.data.foreach_get("color", vals)
            vals = vals.reshape(-1, 4)
            occl = vals[:, 0]
            strength = ao.get("strength", 0.8)
            floor = ao.get("floor", 0.35)
            shade = np.maximum(1.0 - strength * (1.0 - occl ** ao.get("gamma", 1.0)), floor)
            if prior_values is not None:
                pv = prior_values.reshape(-1, 4)
                if prior_domain == "POINT":
                    loops = np.empty(len(me.loops), dtype=np.int64)
                    me.loops.foreach_get("vertex_index", loops)
                    pv = pv[loops]
                rgb = pv[:, :3] * shade[:, None]
            else:
                rgb = np.repeat(shade[:, None], 3, axis=1)
            wear = asset.get("wear", family.get("wear"))
            if wear and not rigged:
                rgb = rgb * _wear_factors(np, me, o.matrix_world, wear)[:, None]
            vals[:, :3] = rgb
            vals[:, 3] = 1.0
            attr.data.foreach_set("color", vals.ravel())
        if ground is not None:
            bpy.data.objects.remove(ground)
        # Show the vertex color in Blender too: base color x COLOR_0.
        for mat in {s.material for o in meshes for s in o.material_slots if s.material}:
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                continue
            vc = next((n for n in nt.nodes if n.type == "VERTEX_COLOR"), None)
            if vc is not None:
                vc.layer_name = "Color"
                continue
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Color"
            base = bsdf.inputs["Base Color"]
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            if base.is_linked:
                nt.links.new(base.links[0].from_socket, mix.inputs[6])
            else:
                mix.inputs[6].default_value = base.default_value
            nt.links.new(vc.outputs["Color"], mix.inputs[7])
            nt.links.new(mix.outputs[2], base)

    # 9. Export.
    if supported:
        view_layer.update()
        validate(blender_snapshot(list(scene.objects)))
        check_restyle(support_before, restyle_snapshot(list(scene.objects)),
                      factor if abs(factor-1.0) > 1e-3 else 1.0)
    for o in meshes:
        for poly in o.data.polygons:
            poly.use_smooth = poly.use_smooth if not family.get("flat_shading") else False
    view_layer.update()
    out = Path(job["output"])
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=str(out),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_vertex_color="ACTIVE",
        export_all_vertex_colors=False,
        export_animations=rigged,
        export_skins=rigged,
        export_morph=False,
        export_lights=True,
        export_cameras=False,
        export_image_format="AUTO",
        export_extras=supported,
    )
    report["triangles"] = tri_count(meshes)
    Path(job["report"]).write_text(json.dumps(report, indent=2))


# --------------------------------------------------------------------------
# Driver (repository Python)
# --------------------------------------------------------------------------


def quantize_glb_pngs(path: Path, colors: int) -> None:
    """Quantize embedded color PNGs to an indexed palette (lossy).

    Non-color maps (metallic-roughness) are left alone; palette atlases are
    already tiny. Buffer views are rewritten in order with 4-byte alignment.
    """
    from io import BytesIO

    from PIL import Image
    from optimize_glb_png import pack_glb, unpack_glb

    document, binary = unpack_glb(path.read_bytes())
    color_images = set()
    for mat in document.get("materials", []):
        for key in ("baseColorTexture",):
            tex = mat.get("pbrMetallicRoughness", {}).get(key)
            if tex is not None:
                color_images.add(document["textures"][tex["index"]]["source"])
        if "emissiveTexture" in mat:
            color_images.add(document["textures"][mat["emissiveTexture"]["index"]]["source"])
    replace = {}
    for index in color_images:
        image = document["images"][index]
        if image.get("mimeType") != "image/png" or "bufferView" not in image:
            continue
        view = document["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        src = Image.open(BytesIO(binary[start:start + view["byteLength"]])).convert("RGB")
        if src.width * src.height <= 64 * 64:
            continue
        out = BytesIO()
        src.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                     dither=Image.Dither.NONE).save(out, format="PNG", optimize=True)
        replace[image["bufferView"]] = out.getvalue()
    if not replace:
        return
    order = sorted(range(len(document["bufferViews"])),
                   key=lambda i: document["bufferViews"][i].get("byteOffset", 0))
    new = bytearray()
    for i in order:
        view = document["bufferViews"][i]
        start = view.get("byteOffset", 0)
        data = replace.get(i, binary[start:start + view["byteLength"]])
        new += b"\0" * (-len(new) % 4)
        view["byteOffset"] = len(new)
        view["byteLength"] = len(data)
        new += data
    document["buffers"][0]["byteLength"] = len(new)
    path.write_bytes(pack_glb(document, bytes(new)))


def _circular(a: float, b: float) -> float:
    return ((b - a + 0.5) % 1.0) - 0.5


def recolor_in_place(data: bytes, asset: dict, family: dict) -> tuple[bytes, dict]:
    """Recolor a rigged GLB without a Blender round trip (pure Python).

    Only material factors and COLOR_0 values change; the skeleton, skins,
    clips, UVs and every buffer offset stay byte-identical. Vertex colors on
    the role hue are pushed toward the role color and made the brightest,
    most saturated tones on the model; the rest become warm neutrals with a
    value cap below the role floor. Material factors take the family
    `materials` swatches, matched by the end of the material name.
    """
    from optimize_glb_png import pack_glb, unpack_glb

    document, binary = unpack_glb(data)
    binary = bytearray(binary)
    suit = family["suit"]
    role_rgb = hex_rgb(asset["role_color"])
    role_h, _, _ = colorsys.rgb_to_hsv(*role_rgb)
    source_h = asset.get("role_source_hue", role_h)
    report = {"name": asset["name"], "warnings": [], "rigged": True, "materials": []}
    for mat in document.get("materials", []):
        name = mat.get("name", "")
        pbr = mat.setdefault("pbrMetallicRoughness", {})
        spec = next((v for k, v in family.get("materials", {}).items() if name.endswith(k)), None)
        if spec is not None:
            rgb = role_rgb if spec.get("color") == "role" else hex_rgb(spec["color"])
            pbr["baseColorFactor"] = [srgb_to_linear(c) for c in rgb] + [1.0]
            pbr["roughnessFactor"] = spec.get("roughness", pbr.get("roughnessFactor", 0.6))
            pbr["metallicFactor"] = spec.get("metallic", pbr.get("metallicFactor", 0.0))
        report["materials"].append(name)
    formats = {5126: ("f", 1.0), 5123: ("H", 65535.0), 5121: ("B", 255.0)}
    role_vertices = 0
    total = 0
    role_prims = []
    # Per-suit overrides: each role hue carries its own lit value and chroma.
    role_value = asset.get("role_value", suit["role_value"])
    role_sat = asset.get("role_sat", suit["role_sat"])
    seen = set()
    for mesh in document.get("meshes", []):
        for prim in mesh["primitives"]:
            index = prim["attributes"].get("COLOR_0")
            if index is None or index in seen:
                continue
            seen.add(index)
            acc = document["accessors"][index]
            view = document["bufferViews"][acc["bufferView"]]
            code, scale = formats[acc["componentType"]]
            width = {"VEC3": 3, "VEC4": 4}[acc["type"]]
            size = struct.calcsize(code)
            stride = view.get("byteStride", size * width)
            base = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
            # Optional limb regions (mesh-local, Y up): neutral vertices
            # inside one are painted in the role color too, so the arms and
            # legs carry it and only the joints between regions stay pale.
            regions = asset.get("role_regions", [])
            pacc = document["accessors"][prim["attributes"]["POSITION"]]
            pview = document["bufferViews"][pacc["bufferView"]]
            pbase = pview.get("byteOffset", 0) + pacc.get("byteOffset", 0)
            pstride = pview.get("byteStride", 12)
            mask = bytearray(acc["count"])
            role_prims.append((prim, mask))
            for i in range(acc["count"]):
                at = base + i * stride
                lin = [struct.unpack_from("<" + code, binary, at + k * size)[0] / scale
                       for k in range(3)]
                h, s, v = colorsys.rgb_to_hsv(*(linear_to_srgb(c) for c in lin))
                in_limb = False
                if regions:
                    px, py, _ = struct.unpack_from("<3f", binary, pbase + i * pstride)
                    in_limb = any(r["y"][0] <= py <= r["y"][1] and abs(px) >= r.get("min_abs_x", 0.0)
                                  for r in regions)
                if in_limb and not (s > suit["role_min_sat"]
                                    and abs(_circular(h, source_h)) < suit["role_hue_band"]):
                    role_vertices += 1
                    mask[i] = 1
                    rh, rs, rv = colorsys.rgb_to_hsv(*role_rgb)
                    # Keep the source shading: its value scales the role value.
                    h = rh
                    s = min(max(rs, role_sat[0]), role_sat[1])
                    v = min(max(rv * (0.55 + 0.45 * min(v / 0.75, 1.0)), 0.3), role_value[1])
                elif s > suit["role_min_sat"] and abs(_circular(h, source_h)) < suit["role_hue_band"]:
                    mask[i] = 1
                    role_vertices += 1
                    h = (h + _circular(h, role_h) * asset.get("role_hue_pull", suit["role_hue_pull"])) % 1.0
                    s = min(max(s * 1.15, role_sat[0]), role_sat[1])
                    v = min(max(v * 1.12 + 0.05, role_value[0]), role_value[1])
                else:
                    nh, _, _ = colorsys.rgb_to_hsv(*hex_rgb(suit["neutral"]))
                    h = nh
                    s = min(s, suit["neutral_sat_max"])
                    # Dark source texels (visor, harness, seams) go near black;
                    # the rest become off-white joints.
                    if v < suit.get("dark_cut", 0.0):
                        v = v * suit.get("dark_gain", 1.0)
                    else:
                        v = v * suit.get("neutral_gain", 1.0)
                    v = min(max(v, suit["neutral_value"][0]), suit["neutral_value"][1])
                total += 1
                out = [srgb_to_linear(c) for c in colorsys.hsv_to_rgb(h, s, v)]
                for k in range(3):
                    value = out[k] * scale
                    if code != "f":
                        value = int(round(min(max(value, 0), scale)))
                    struct.pack_into("<" + code, binary, at + k * size, value)
    report["role_share"] = round(role_vertices / max(total, 1), 3)
    glow = asset.get("role_emissive", suit.get("role_emissive", 0.0))
    if glow:
        binary = _role_glow(document, binary, role_prims, role_rgb, glow)
    return pack_glb(document, bytes(binary)), report


def _role_glow(document, binary, role_prims, role_rgb, glow):
    """A faint unlit role-color glow on the role panels.

    The warm key pulls lit panel hue toward the ochre ground; an emissive
    term adds light in the role's own hue whatever the key does. The panel
    mask is rasterized into UV space from the per-vertex role mask and
    embedded as the emissive texture; separate role-enamel parts get a flat
    emissive factor. `glow` is the emissive level (well under the bloom
    threshold).
    """
    from io import BytesIO

    from PIL import Image, ImageDraw

    size = 512
    lin = [srgb_to_linear(c) for c in role_rgb]
    for mat in document.get("materials", []):
        if mat.get("name", "").endswith("role enamel"):
            mat["emissiveFactor"] = [c * glow for c in lin]
    for prim, mask in role_prims:
        uv_acc = document["accessors"][prim["attributes"]["TEXCOORD_0"]]
        uv_view = document["bufferViews"][uv_acc["bufferView"]]
        ub = uv_view.get("byteOffset", 0) + uv_acc.get("byteOffset", 0)
        us = uv_view.get("byteStride", 8)
        uvs = [struct.unpack_from("<2f", binary, ub + i * us) for i in range(uv_acc["count"])]
        ind = document["accessors"][prim["indices"]]
        iv = document["bufferViews"][ind["bufferView"]]
        code = {5121: "B", 5123: "H", 5125: "I"}[ind["componentType"]]
        isz = struct.calcsize(code)
        ib = iv.get("byteOffset", 0) + ind.get("byteOffset", 0)
        idx = struct.unpack_from(f"<{ind['count']}{code}", binary, ib)
        img = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(img)
        for t in range(0, len(idx), 3):
            a, b, c = idx[t:t + 3]
            if mask[a] + mask[b] + mask[c] >= 2:
                draw.polygon([(uvs[k][0] * size, uvs[k][1] * size) for k in (a, b, c)], fill=255)
        rgb = Image.merge("RGB", [img, img, img])
        out = BytesIO()
        rgb.save(out, format="PNG", optimize=True)
        data = out.getvalue()
        binary = bytearray(binary)
        binary += b"\0" * (-len(binary) % 4)
        views = document.setdefault("bufferViews", [])
        views.append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)})
        binary += data
        images = document.setdefault("images", [])
        images.append({"bufferView": len(views) - 1, "mimeType": "image/png", "name": "role glow"})
        textures = document.setdefault("textures", [])
        textures.append({"source": len(images) - 1, "sampler": 0} if document.get("samplers")
                        else {"source": len(images) - 1})
        mat = document["materials"][prim["material"]]
        mat["emissiveTexture"] = {"index": len(textures) - 1}
        mat["emissiveFactor"] = [c * glow for c in lin]
    document["buffers"][0]["byteLength"] = len(binary)
    return binary


def run_asset(manifest: dict, asset: dict, out_dir: Path, sheets: Path | None) -> dict:
    from glb_canonical import canonicalize_triangle_indices, optimize_embedded_pngs

    if type(asset.get('supported_parts', False)) is not bool:
        raise ValueError('supported_parts must be a boolean')
    family_name = asset["family"]
    family = dict(manifest["families"][family_name])
    palette_name = family.get("palette", manifest.get("default_palette"))
    family["palette"] = manifest["palettes"][palette_name]
    output = out_dir / asset.get("output", f"mesh/{asset['name']}.glb")
    if family.get("in_place"):
        if asset.get('supported_parts'):
            raise ValueError('supported colony parts require the hierarchy-preserving Blender pass')
        source = asset["source"]
        data = (subprocess.run(["git", "-C", str(ROOT), "show", source[4:]], check=True,
                               capture_output=True).stdout if source.startswith("git:")
                else (ROOT / source).read_bytes())
        result, report = recolor_in_place(data, asset, family)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(result)
        report.update(source_triangles=0, triangles=0, height_su=1.0, scale_factor=1.0,
                      bytes=output.stat().st_size)
        return report
    with tempfile.TemporaryDirectory(prefix="restyle_") as tmp:
        if asset["source"].startswith("git:"):
            # git:REV:PATH reads the pristine source from a commit.
            source = Path(tmp) / "source.glb"
            source.write_bytes(subprocess.run(
                ["git", "-C", str(ROOT), "show", asset["source"][4:]],
                check=True, capture_output=True).stdout)
        else:
            source = (ROOT / asset["source"]).resolve()
        if asset.get('supported_parts'):
            from probe_colony_support import exported_snapshot
            exported_snapshot(source)
        report_path = Path(tmp) / "report.json"
        job = {
            "asset": asset,
            "family": family,
            "family_name": family_name,
            "chart": manifest["scale_chart"][asset["chart"]],
            "source": str(source),
            "output": str(output),
            "report": str(report_path),
        }
        result = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "-t", "4", "--python",
             str(Path(__file__).resolve()), "--", "--job", json.dumps(job)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 or not report_path.exists():
            sys.stderr.write(result.stdout[-6000:] + result.stderr[-3000:])
            raise RuntimeError(f"restyle failed for {asset['name']}")
        report = json.loads(report_path.read_text())
        ao = asset.get('ao', family.get('ao', {'strength':0.8}))
        if asset.get('supported_parts') and ao:
            device_lines = [line for line in result.stdout.splitlines() if line.startswith('Supported colony AO device=')]
            if device_lines != [f'Supported colony AO device=CPU samples={ao.get("samples", 48)}']:
                raise RuntimeError('missing supported colony CPU bake witness')
            print(device_lines[0], flush=True)
        if asset.get('supported_parts'):
            from colony_support import restore_child_transforms
            from optimize_glb_png import pack_glb, unpack_glb
            original, _ = unpack_glb(source.read_bytes())
            exported, binary = unpack_glb(output.read_bytes())
            output.write_bytes(pack_glb(restore_child_transforms(original, exported), binary))
    if not report["rigged"]:
        canonicalize_triangle_indices(output)
    os.environ.setdefault("THAW_ASSET_PYTHON", sys.executable)
    if "light_range" in asset:
        # Blender's glTF import drops KHR_lights_punctual range; restore it.
        from optimize_glb_png import pack_glb, unpack_glb

        document, binary = unpack_glb(output.read_bytes())
        for light in document.get("extensions", {}).get("KHR_lights_punctual", {}).get(
                "lights", []):
            light["range"] = asset["light_range"]
        output.write_bytes(pack_glb(document, binary))
    colors = asset.get("png_colors", family.get("png_colors"))
    if colors:
        quantize_glb_pngs(output, colors)
    optimize_embedded_pngs(output)
    if asset.get('supported_parts'):
        exported_snapshot(output)
    report["bytes"] = output.stat().st_size
    if sheets is not None:
        from asset_sheet import sheet

        sheet(output, sheets, asset.get("game_scale", 1.0), asset["name"])
    return report


def supported_colony_assets(manifest: dict, source_dir: Path) -> list[dict]:
    """Use the existing decorative recipes, changing only source and opt-in."""
    names = {f'thaw_trellis_moss_{kind}':kind for kind in ('adult', 'juvenile', 'spent')}
    assets = [dict(a, supported_parts=True,
                   source=str(source_dir.resolve() / f'thaw_fungus_{names[a["name"]]}_raw.glb'))
              for a in manifest['assets'] if a['name'] in names]
    if len(assets) != 3 or {a['name'] for a in assets} != set(names):
        raise ValueError('supported colony authoring requires all three existing decorative recipes')
    return assets


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True,
                        help="output root; GLBs land in OUT/mesh/, ready for --asset-override")
    parser.add_argument("--only", help="comma-separated asset names")
    parser.add_argument("--sheets", type=Path, help="write contact sheets here")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument('--supported-colony-source', type=Path,
                        help='opt in to authored decorative colony parts from this raw source directory')
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    assets = manifest["assets"]
    if args.supported_colony_source is not None:
        if args.out.resolve().is_relative_to(ROOT / 'thaw-viewer' / 'assets'):
            raise ValueError('candidate authoring must not overwrite bundled assets')
        assets = supported_colony_assets(manifest, args.supported_colony_source)
    if args.only:
        wanted = set(args.only.split(","))
        if args.supported_colony_source is not None and not wanted <= {a['name'] for a in assets}:
            raise ValueError('supported colony selection must name existing decorative assets')
        assets = [a for a in assets if a["name"] in wanted]
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = {a["name"]: pool.submit(run_asset, manifest, a, args.out, args.sheets)
                   for a in assets}
    failed = False
    for name, fut in futures.items():
        try:
            r = fut.result()
        except Exception as e:  # report every asset before failing
            print(f"{name}: FAILED {e}")
            failed = True
            continue
        warn = f" warnings: {'; '.join(r['warnings'])}" if r["warnings"] else ""
        print(f"{name}: {r['source_triangles']:,} -> {r['triangles']:,} tris, "
              f"{r['height_su']} su tall, x{r['scale_factor']}, "
              f"{len(r['materials'])} material(s), {r['bytes'] / 1024:.0f} KiB{warn}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    if "--job" in sys.argv:
        _blender_main(json.loads(sys.argv[sys.argv.index("--job") + 1]))
    else:
        main()
