#!/usr/bin/env python3
"""Paint a flat-colored authored GLB: bake wear, grime, snow and AO to textures.

Run with the repository Python (it starts Blender, Cycles on the CPU):

    .venv/bin/python tools/viewer/paint_surfaces.py RAW.glb OUT.glb \
        --recipe tools/viewer/materials/station_paint.json

The raw GLB comes from a builder (`build_station_kit.py`, the transect family,
the fungus family) and carries named flat materials. The recipe gives each
material name a paint description. The output is one mesh with one painted
material (a base-color atlas and an occlusion-roughness-metallic atlas), plus
any materials the recipe keeps separate for the viewer to drive at runtime
(the station's `station_windows`), plus the source's `fx_*` anchors and lights.

What gets painted, all from geometry, with no image source:

- `facet`, `island`, `mottle`: value variation per flat face, per connected
  part and as a broad low-frequency field, so one swatch is never one tone.
- `cavity`: ambient occlusion darkens creases toward `cavity_color`. The same
  occlusion goes to the ORM red channel for the viewer's ambient term.
- `grime`: dust and dirt rising from the ground to `grime_height`.
- `streak`: vertical run-off streaks toward `streak_color`.
- `patina`: broad blotches of a second color (oxide on rust, tarnish on brass).
- `edge`: worn, lighter edges where two faces meet at an angle.
- `snow`: settled snow on upward faces with a noisy drift edge; `snow_patch`
  below 1 breaks flat roofs into drifts instead of one sheet; `snow_cavity`
  catches snow in creases that face up at all.
- `gills`: radial lines round each part (fungus cups), `gills_count` a turn.
- `gradient`, `gradient2`: a second and third color along each part, over
  `gradient_span` of its length. With `"source_uv": true` in the recipe the
  part frame is the builder's own chart (u round a lathed surface, v along
  it); without it, the angle round the part's vertical axis and its height.
- `pigment`: how much of the builder's vertex color (a value mask for ribs
  and veins) multiplies into the base color.
- roughness follows the paint: grime and snow are rough, worn metal edges are
  polished, and `rough_var` breaks up the rest.

Base color holds occlusion only as painted cavity dirt, never directional
light. Units are the source's (ten per meter for the station kit).
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent

DEFAULTS = {
    "color": "#808080", "rough": 0.7, "metal": 0.0,
    "facet": 0.0, "island": 0.0, "mottle": 0.04, "mottle_scale": 0.06,
    "cavity": 0.45, "cavity_color": "#2E2620",
    "grime": 0.0, "grime_color": "#7A6244", "grime_height": 4.0,
    "streak": 0.0, "streak_color": "#4A4038", "streak_scale": 0.7,
    "patina": 0.0, "patina_color": "#808080", "patina_scale": 0.12,
    "edge": 0.0, "edge_color": None,
    "snow": 0.0, "snow_patch": 1.0, "snow_cavity": 0.0, "snow_from": 0.5,
    "gills": 0.0, "gills_count": 36.0, "gills_color": "#5A2A18",
    "gradient": 0.0, "gradient_color": "#FFFFFF", "gradient_span": [0.0, 1.0],
    "gradient2": 0.0, "gradient2_color": "#000000", "gradient2_span": [0.0, 1.0],
    "pigment": 0.0,
    "rough_var": 0.06, "emission": 0.0,
}


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_linear(value: str):
    value = value.lstrip("#")
    return tuple(srgb_to_linear(int(value[i:i + 2], 16) / 255) for i in (0, 2, 4))


# --------------------------------------------------------------------------
# Blender side
# --------------------------------------------------------------------------


class Graph:
    """A terse builder for the shader nodes of one material."""

    def __init__(self, material):
        material.use_nodes = True
        self.nodes = material.node_tree.nodes
        self.links = material.node_tree.links
        self.nodes.clear()

    def new(self, kind, **props):
        node = self.nodes.new(kind)
        for key, value in props.items():
            setattr(node, key, value)
        return node

    def feed(self, socket, value):
        if hasattr(value, "is_output"):
            self.links.new(value, socket)
            return
        try:
            width = len(socket.default_value)
        except TypeError:
            width = 0
        if isinstance(value, (tuple, list)):
            value = tuple(value)
            socket.default_value = (value + (1.0,) * (width - len(value)))[:width] if width else value[0]
        else:
            socket.default_value = ((value,) * 3 + (1.0,))[:width] if width else value

    def math(self, op, a, b=0.0, clamp=False):
        node = self.new("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.feed(node.inputs[0], a)
        self.feed(node.inputs[1], b)
        return node.outputs[0]

    def mix(self, fac, a, b):
        node = self.new("ShaderNodeMix", data_type="RGBA", clamp_factor=True)
        self.feed(node.inputs["Factor"], fac)
        self.feed(node.inputs["A"], a)
        self.feed(node.inputs["B"], b)
        return node.outputs["Result"]

    def scale_color(self, color, factor):
        node = self.new("ShaderNodeVectorMath", operation="SCALE")
        self.feed(node.inputs[0], color)
        self.feed(node.inputs["Scale"], factor)
        return node.outputs["Vector"]

    def smooth(self, x, lo, hi):
        node = self.new("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", clamp=True)
        self.feed(node.inputs["Value"], x)
        node.inputs["From Min"].default_value = lo
        node.inputs["From Max"].default_value = hi
        return node.outputs["Result"]

    def vec(self, op, a, b=None):
        node = self.new("ShaderNodeVectorMath", operation=op)
        self.feed(node.inputs[0], a)
        if b is not None:
            self.feed(node.inputs[1], b)
        return node.outputs["Value" if op in ("DOT_PRODUCT", "LENGTH") else "Vector"]

    def noise(self, vector, scale, detail=2.0, offset=0.0):
        node = self.new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value = scale
        node.inputs["Detail"].default_value = detail
        if offset:
            vector = self.vec("ADD", vector, (offset, offset * 1.7, offset * 0.3))
        self.links.new(vector, node.inputs["Vector"])
        return node.outputs[0]

    def xyz(self, vector):
        node = self.new("ShaderNodeSeparateXYZ")
        self.links.new(vector, node.inputs[0])
        return node.outputs


def paint_material(material, recipe, job, part_attr):
    """Build the paint graph; returns the color, roughness, metallic,
    occlusion and emission sockets (or constants)."""
    g = Graph(material)
    r = recipe
    geo = g.new("ShaderNodeNewGeometry")
    position, normal, true_normal = geo.outputs["Position"], geo.outputs["Normal"], geo.outputs["True Normal"]
    px, py, pz = g.xyz(position)
    nz = g.xyz(normal)[2]
    ao_node = g.new("ShaderNodeAmbientOcclusion", samples=job["ao_samples"])
    ao_node.inputs["Distance"].default_value = r.get("ao_distance", job["ao_distance"])
    ao = ao_node.outputs["AO"]
    cavity = g.math("SUBTRACT", 1.0, ao, clamp=True)
    low = g.noise(position, r["mottle_scale"] * job["noise_scale"], 3.0)
    mid = g.noise(position, 0.45 * job["noise_scale"], 3.0, 13.0)
    high = g.noise(position, 2.2 * job["noise_scale"], 2.0, 29.0)
    base = hex_linear(r["color"])

    # Value variation: per flat face, per connected part, and broad mottling.
    value = g.math("ADD", 1.0 - r["mottle"], g.math("MULTIPLY", low, 2.0 * r["mottle"]))
    if r["facet"]:
        white = g.new("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        g.links.new(g.scale_color(true_normal, 41.0), white.inputs["Vector"])
        value = g.math("ADD", value, g.math(
            "MULTIPLY", g.math("SUBTRACT", white.outputs["Value"], 0.5), 2.0 * r["facet"]))
    if r["island"]:
        value = g.math("ADD", value, g.math(
            "MULTIPLY", g.math("SUBTRACT", geo.outputs["Random Per Island"], 0.5), 2.0 * r["island"]))
    color = g.scale_color(base, value)
    rough = g.math("ADD", r["rough"] - r["rough_var"], g.math("MULTIPLY", mid, 2.0 * r["rough_var"]))
    metal = r["metal"]

    if r["pigment"] and job.get("pigment_attr"):
        tint = g.new("ShaderNodeVertexColor", layer_name=job["pigment_attr"])
        shade = g.xyz(tint.outputs["Color"])[0]
        color = g.scale_color(color, g.math("ADD", 1.0 - r["pigment"], g.math("MULTIPLY", shade, r["pigment"])))
    along = angle = None
    if r["gradient"] or r["gradient2"] or r["gills"]:
        if job.get("source_uv"):
            chart = g.new("ShaderNodeUVMap", uv_map="SourceUV")
            u, along, _ = g.xyz(chart.outputs["UV"])
            angle = g.math("MULTIPLY", u, math.tau)
        else:
            # Per-part frame baked by the painter: xy offset from the part's
            # vertical axis, and height 0 to 1 within the part.
            attr = g.new("ShaderNodeAttribute", attribute_name=part_attr)
            part = g.xyz(attr.outputs["Vector"])
            along = part[2]
            angle = g.math("ARCTAN2", part[1], part[0])
    for key in ("gradient", "gradient2"):
        if r[key]:
            lo, hi = r[f"{key}_span"]
            fac = g.math("MULTIPLY", g.smooth(along, lo, hi), r[key])
            color = g.mix(fac, color, g.scale_color(hex_linear(r[f"{key}_color"]), value))
    if r["gills"]:
        wobble = g.math("MULTIPLY", g.math("SUBTRACT", mid, 0.5), 0.5)
        wave = g.math("SINE", g.math("ADD", g.math("MULTIPLY", angle, r["gills_count"]), wobble))
        line = g.smooth(wave, 0.35, 0.95)
        color = g.mix(g.math("MULTIPLY", line, r["gills"]), color, hex_linear(r["gills_color"]))
        rough = g.math("ADD", rough, g.math("MULTIPLY", line, 0.08))
    if r["patina"]:
        blot = g.noise(position, r["patina_scale"] * job["noise_scale"], 4.0, 51.0)
        fac = g.math("MULTIPLY", g.smooth(blot, 0.48, 0.72), r["patina"])
        color = g.mix(fac, color, hex_linear(r["patina_color"]))
        rough = g.math("ADD", rough, g.math("MULTIPLY", fac, 0.15))
        if metal:
            metal = g.math("MULTIPLY", metal, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", fac, 0.5)))
    if r["streak"]:
        squash = g.new("ShaderNodeVectorMath", operation="MULTIPLY")
        g.links.new(position, squash.inputs[0])
        squash.inputs[1].default_value = (1.0, 1.0, 0.07)
        run = g.noise(squash.outputs["Vector"], r["streak_scale"] * job["noise_scale"], 3.0, 7.0)
        # Run-off shows on walls, not on tops.
        wall = g.math("SUBTRACT", 1.0, g.smooth(nz, 0.5, 0.9))
        fac = g.math("MULTIPLY", g.math("MULTIPLY", g.smooth(run, 0.45, 0.72), wall), r["streak"])
        color = g.mix(fac, color, hex_linear(r["streak_color"]))
        rough = g.math("ADD", rough, g.math("MULTIPLY", fac, 0.12))
    if r["cavity"]:
        fac = g.math("MULTIPLY", g.smooth(cavity, 0.08, 0.75), r["cavity"])
        color = g.mix(fac, color, hex_linear(r["cavity_color"]))
        rough = g.math("ADD", rough, g.math("MULTIPLY", fac, 0.2))
    if r["grime"]:
        reach = g.math("ADD", r["grime_height"] * 0.35, g.math("MULTIPLY", mid, r["grime_height"] * 1.3))
        rise = g.math("SUBTRACT", 1.0, g.smooth(g.math("DIVIDE", pz, reach), 0.0, 1.0))
        fac = g.math("MULTIPLY", rise, r["grime"])
        color = g.mix(fac, color, hex_linear(r["grime_color"]))
        rough = g.math("ADD", rough, g.math("MULTIPLY", fac, 0.25))
        if metal:
            metal = g.math("MULTIPLY", metal, g.math("SUBTRACT", 1.0, g.math("MULTIPLY", fac, 0.8)))
    if r["edge"]:
        bevel = g.new("ShaderNodeBevel", samples=6)
        bevel.inputs["Radius"].default_value = r.get("edge_radius", job["edge_radius"])
        turn = g.math("SUBTRACT", 1.0, g.vec("DOT_PRODUCT", bevel.outputs["Normal"], true_normal))
        chip = g.math("ADD", 0.55, g.math("MULTIPLY", high, 0.9))
        fac = g.math("MULTIPLY", g.math("MULTIPLY", g.smooth(turn, 0.02, 0.22), chip), r["edge"], clamp=True)
        worn = hex_linear(r["edge_color"]) if r["edge_color"] else tuple(c + (1 - c) * 0.55 for c in base)
        color = g.mix(fac, color, worn)
        if r["metal"] > 0.5:
            rough = g.math("SUBTRACT", rough, g.math("MULTIPLY", fac, 0.18))
    snow = None
    if r["snow"]:
        lifted = g.math("ADD", nz, g.math("MULTIPLY", g.math("SUBTRACT", mid, 0.5), 0.45))
        snow = g.smooth(lifted, r["snow_from"], r["snow_from"] + 0.28)
        if r["snow_patch"] < 1.0:
            # Drifts: broad noise, pushed up where a wall or a rib shelters.
            field = g.math("ADD", g.noise(position, 0.11 * job["noise_scale"], 3.0, 77.0),
                           g.math("MULTIPLY", cavity, 0.9))
            cut = 0.5 + (0.5 - r["snow_patch"]) * 0.5
            snow = g.math("MULTIPLY", snow, g.smooth(field, cut - 0.04, cut + 0.07))
        snow = g.math("MULTIPLY", snow, r["snow"])
    if r["snow_cavity"]:
        caught = g.math("MULTIPLY", g.smooth(nz, 0.0, 0.45),
                        g.smooth(g.math("ADD", cavity, g.math("MULTIPLY", g.math("SUBTRACT", high, 0.5), 0.3)),
                                 0.22, 0.5))
        caught = g.math("MULTIPLY", caught, r["snow_cavity"])
        snow = caught if snow is None else g.math("MAXIMUM", snow, caught)
    if snow is not None:
        sparkle = g.math("ADD", 0.94, g.math("MULTIPLY", high, 0.1))
        color = g.mix(snow, color, g.scale_color(hex_linear(job["snow_color"]), sparkle))
        rough = g.mix(snow, rough, 0.68)
        if metal:
            metal = g.math("MULTIPLY", metal, g.math("SUBTRACT", 1.0, snow, clamp=True))
    emission = tuple(c * r["emission"] for c in base) if r["emission"] else (0.0, 0.0, 0.0)
    return {"BaseColor": color, "Roughness": rough, "Metallic": metal, "Occlusion": ao,
            "Emission": emission, "graph": g}


def blender_main(job):
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=job["source"])
    view = bpy.context.view_layer
    view.update()
    meshes = [o for o in scene.objects if o.type == "MESH"]
    if any(o.type == "ARMATURE" for o in scene.objects):
        raise ValueError("rigged assets are not painted here")

    def select_only(objs, active=None):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        view.objects.active = active or objs[0]

    for o in meshes:
        if o.data.users > 1:
            o.data = o.data.copy()
    select_only(meshes)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = view.objects.active
    obj.name = job["name"]
    for o in list(scene.objects):
        if o.type == "EMPTY" and not o.children and not o.name.startswith("fx_"):
            bpy.data.objects.remove(o)
    scale = job.get("scale", 1.0)
    if job.get("match_height"):
        zs = [(obj.matrix_world @ v.co).z for v in obj.data.vertices]
        scale = job["match_height"] / (max(zs) - min(zs))
        print(f"scale {scale:.5f} to match height {job['match_height']:.4f}", flush=True)
    if scale != 1.0:
        for o in scene.objects:
            if o.parent is None:
                o.location *= scale
                if o is obj:
                    o.scale *= scale
        view.update()
        select_only([obj])
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    me = obj.data

    # The importer marks every face smooth and keeps flat shading in the
    # corner normals. Read it back before those normals are cleared.
    corner = np.empty(len(me.loops) * 3, dtype=np.float32)
    me.corner_normals.foreach_get("vector", corner)
    corner = corner.reshape(-1, 3)
    for poly in me.polygons:
        n = np.array(poly.normal)
        loops = corner[poly.loop_start:poly.loop_start + poly.loop_total]
        poly.use_smooth = bool((loops @ n).min() < 0.9995)
    # Reconnect the surface the exporter split, so parts are islands again.
    smooth = [p.use_smooth for p in me.polygons]
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bm.faces.ensure_lookup_table()
    # Per-part frame for gills and gradients: connected components.
    layer = bm.loops.layers.float_vector.new(job["part_attr"])
    seen = set()
    for seed in bm.faces:
        if seed.index in seen:
            continue
        stack, faces = [seed], []
        seen.add(seed.index)
        while stack:
            f = stack.pop()
            faces.append(f)
            for e in f.edges:
                for other in e.link_faces:
                    if other.index not in seen:
                        seen.add(other.index)
                        stack.append(other)
        verts = {v for f in faces for v in f.verts}
        zs = [v.co.z for v in verts]
        z0, z1 = min(zs), max(zs)
        # The axis is the centroid of the part's lowest fifth (a stalk or a
        # cup's throat), so radial lines converge where the part attaches.
        foot = [v.co for v in verts if v.co.z <= z0 + (z1 - z0) * 0.2] or [v.co for v in verts]
        ax = sum((c.x for c in foot)) / len(foot)
        ay = sum((c.y for c in foot)) / len(foot)
        for f in faces:
            for loop in f.loops:
                c = loop.vert.co
                loop[layer] = (c.x - ax, c.y - ay, (c.z - z0) / max(z1 - z0, 1e-6))
    if job["cull_hidden"]:
        # Drop faces nothing can see (buried in another part, or facing the
        # ground): they would take atlas area and triangles for nothing.
        from mathutils.bvhtree import BVHTree
        tree = BVHTree.FromBMesh(bm)
        floor = min(v.co.z for v in bm.verts) + 0.05
        hidden = []
        for f in bm.faces:
            n = f.normal
            t = n.orthogonal().normalized()
            b = n.cross(t)
            dirs = [n]
            for tilt, count in ((math.radians(38), 6), (math.radians(72), 8)):
                for k in range(count):
                    a = math.tau * k / count + tilt
                    dirs.append((n * math.cos(tilt) + (t * math.cos(a) + b * math.sin(a)) * math.sin(tilt)))
            center = f.calc_center_median()
            points = [center] + [center.lerp(v.co, 0.7) for v in f.verts]
            seen_out = False
            for point in points:
                origin = point + n * 0.03
                for d in dirs:
                    if d.z < -0.02 and (origin.z - floor) / -d.z < job["ground_reach"]:
                        continue  # meets the ground at once: nothing looks up from there
                    if tree.ray_cast(origin, d)[0] is None:
                        seen_out = True
                        break
                if seen_out:
                    break
            if not seen_out:
                hidden.append(f)
        print(f"culled {len(hidden)} hidden faces of {len(bm.faces)}", flush=True)
        smooth = [f.smooth for f in bm.faces if f not in set(hidden)]
        bmesh.ops.delete(bm, geom=hidden, context="FACES")
    bm.to_mesh(me)
    bm.free()
    if len(me.polygons) != len(smooth):
        smooth = None
    select_only([obj])
    if me.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if smooth:
        me.polygons.foreach_set("use_smooth", smooth)
    me.set_sharp_from_angle(angle=math.radians(job["sharp_angle"]))
    job["pigment_attr"] = me.color_attributes[0].name if me.color_attributes else None
    budget = job.get("tri_budget")
    me.calc_loop_triangles()
    if budget and len(me.loop_triangles) > budget:
        decimate = obj.modifiers.new("Triangle budget", "DECIMATE")
        decimate.ratio = budget / len(me.loop_triangles)
        bpy.ops.object.modifier_apply(modifier=decimate.name)
        me = obj.data

    recipes = job["materials"]
    kept = {name: spec for name, spec in recipes.items() if spec.get("keep")}
    missing = [m.name for m in me.materials if m and m.name not in recipes]
    if missing:
        raise ValueError(f"recipe has no entry for materials: {sorted(missing)}")

    # Kept materials leave the bake as their own object and come back after.
    kept_obj = None
    kept_slots = [i for i, m in enumerate(me.materials) if m and m.name in kept]
    if kept_slots:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="DESELECT")
        bpy.ops.object.mode_set(mode="OBJECT")
        for p in me.polygons:
            p.select = p.material_index in kept_slots
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.separate(type="SELECTED")
        bpy.ops.object.mode_set(mode="OBJECT")
        kept_obj = next(o for o in bpy.context.selected_objects if o is not obj)
        select_only([obj])

    # Charts: smart projection at one texel density, packed with a pixel margin.
    size = job["size"]
    if job.get("source_uv"):
        if not me.uv_layers:
            raise ValueError("source_uv needs the builder's charts")
        while len(me.uv_layers) > 1:
            me.uv_layers.remove(me.uv_layers[-1])
        me.uv_layers[0].name = "SourceUV"
    else:
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
    paint_uv = me.uv_layers.new(name="UVMap")
    me.uv_layers.active = paint_uv
    paint_uv.active_render = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(job["chart_angle"]),
                             island_margin=job["margin"] / size, margin_method="FRACTION",
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=job["margin"] / size, margin_method="FRACTION", rotate=True,
                            shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = job["samples"]
    scene.cycles.use_denoising = False
    # Fill the gutters well past the packing margin: an empty texel has no
    # roughness, and a far mip level that reaches one would shine like glass.
    scene.render.bake.margin = max(job["margin"], size // 32)
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_clear = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = job["threads"]

    if job.get("ground", True):
        # A ground plane so occlusion darkens the foot of every part.
        lo = min(v.co.z for v in me.vertices)
        bpy.ops.mesh.primitive_plane_add(size=4000.0, location=(0, 0, lo - 0.02))
        ground = bpy.context.active_object
        select_only([obj])
    else:
        ground = None

    painted = []
    for slot, material in enumerate(me.materials):
        if not material or material.name in kept:
            continue
        recipe = {**DEFAULTS, **job.get("defaults", {}), **recipes[material.name]}
        sockets = paint_material(material, recipe, job, job["part_attr"])
        g = sockets["graph"]
        sockets["output"] = g.new("ShaderNodeOutputMaterial")
        sockets["emit"] = g.new("ShaderNodeEmission")
        g.links.new(sockets["emit"].outputs[0], sockets["output"].inputs["Surface"])
        sockets["target"] = g.new("ShaderNodeTexImage")
        g.nodes.active = sockets["target"]
        painted.append(sockets)

    channels = {}
    for kind in ("BaseColor", "Roughness", "Metallic", "Occlusion", "Emission"):
        if kind == "Emission" and not any(any(s["Emission"]) for s in painted):
            continue
        image = bpy.data.images.new(kind, width=size, height=size, alpha=False, float_buffer=True)
        image.colorspace_settings.name = "Non-Color"
        for s in painted:
            g = s["graph"]
            for link in list(s["emit"].inputs["Color"].links):
                g.links.remove(link)
            g.feed(s["emit"].inputs["Color"],
                   s[kind] if hasattr(s[kind], "is_output") or isinstance(s[kind], tuple)
                   else (s[kind],) * 3)
            s["target"].image = image
        select_only([obj])
        bpy.ops.object.bake(type="EMIT")
        px = np.empty(size * size * 4, dtype=np.float32)
        image.pixels.foreach_get(px)
        channels[kind] = px.reshape(size, size, 4)[..., :3].copy()
        print(f"baked {kind}", flush=True)
    if ground:
        bpy.data.objects.remove(ground)

    def to_srgb(a):
        a = np.clip(a, 0.0, 1.0)
        return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)

    def image_from(name, rgb, srgb):
        image = bpy.data.images.new(name, width=size, height=size, alpha=False)
        image.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
        out = np.ones((size, size, 4), dtype=np.float32)
        # Blender stores byte images in their display encoding.
        out[..., :3] = to_srgb(rgb) if srgb else np.clip(rgb, 0.0, 1.0)
        image.pixels.foreach_set(out.ravel())
        image.pack()
        return image

    occlusion = channels["Occlusion"][..., 0]
    floor = job["occlusion_floor"]
    orm = np.stack([floor + (1.0 - floor) * occlusion,
                    channels["Roughness"][..., 0], channels["Metallic"][..., 0]], axis=-1)
    base_image = image_from(f"{job['name']} base", channels["BaseColor"], True)
    orm_image = image_from(f"{job['name']} orm", orm, False)

    final = bpy.data.materials.new(job["material_name"])
    final.use_nodes = True
    final.use_backface_culling = not job["double_sided"]
    nodes, links = final.node_tree.nodes, final.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = base_image
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    packed = nodes.new("ShaderNodeTexImage")
    packed.image = orm_image
    split = nodes.new("ShaderNodeSeparateColor")
    links.new(packed.outputs["Color"], split.inputs["Color"])
    links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
    links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])
    if "Emission" in channels:
        glow = nodes.new("ShaderNodeTexImage")
        glow.image = image_from(f"{job['name']} emissive", channels["Emission"] / job["emission_strength"], True)
        links.new(glow.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = job["emission_strength"]
    for attr in list(me.color_attributes):
        me.color_attributes.remove(attr)
    me.materials.clear()
    me.materials.append(final)
    for p in me.polygons:
        p.material_index = 0
    me.attributes.remove(me.attributes[job["part_attr"]])
    if job.get("source_uv"):
        me.uv_layers.remove(me.uv_layers["SourceUV"])

    if kept_obj:
        km = kept_obj.data
        if job["part_attr"] in km.attributes:
            km.attributes.remove(km.attributes[job["part_attr"]])
        while km.uv_layers:
            km.uv_layers.remove(km.uv_layers[0])
        uv = km.uv_layers.new(name="UVMap")
        # Each connected piece (a window, a lamp) gets the unit square across
        # its widest face, so a glow texture has a core and a rim.
        bm = bmesh.new()
        bm.from_mesh(km)
        layer = bm.loops.layers.uv.verify()
        seen = set()
        for seed in bm.faces:
            if seed.index in seen:
                continue
            stack, faces = [seed], []
            seen.add(seed.index)
            while stack:
                f = stack.pop()
                faces.append(f)
                for e in f.edges:
                    for other in e.link_faces:
                        if other.index not in seen:
                            seen.add(other.index)
                            stack.append(other)
            side = [f for f in faces if abs(f.normal.z) < 0.9] or faces
            front = max(side, key=lambda f: f.calc_area()).normal
            across = Vector((0, 0, 1)).cross(front)
            if across.length < 1e-4:
                across = Vector((1, 0, 0))
            across.normalize()
            up = front.cross(across).normalized()
            us = [v.co.dot(across) for f in faces for v in f.verts]
            vs = [v.co.dot(up) for f in faces for v in f.verts]
            u0, v0 = min(us), min(vs)
            du, dv = max(max(us) - u0, 1e-6), max(max(vs) - v0, 1e-6)
            for f in faces:
                for loop in f.loops:
                    loop[layer].uv = ((loop.vert.co.dot(across) - u0) / du,
                                      (loop.vert.co.dot(up) - v0) / dv)
        bm.to_mesh(km)
        bm.free()
        glow_size = 64
        v, u = (np.mgrid[:glow_size, :glow_size].astype(np.float32) + 0.5) / glow_size
        d = np.maximum(np.abs(u - 0.5), np.abs(v - 0.5)) * 2.0
        core = 1.0 - np.clip((d - 0.25) / 0.7, 0.0, 1.0) ** 1.5
        select_only([kept_obj])
        bpy.ops.object.material_slot_remove_unused()
        for material in km.materials:
            spec = kept[material.name]
            material.name = spec.get("name", material.name)
            material.use_nodes = True
            mn, ml = material.node_tree.nodes, material.node_tree.links
            b = next(n for n in mn if n.type == "BSDF_PRINCIPLED")
            rgb = hex_linear(spec["color"])
            b.inputs["Base Color"].default_value = (*rgb, 1.0)
            b.inputs["Roughness"].default_value = spec.get("rough", 0.4)
            b.inputs["Metallic"].default_value = spec.get("metal", 0.0)
            if spec.get("emission"):
                rim = spec.get("rim", 0.4)
                hot = np.array(hex_linear(spec.get("core_color", "#FFF4D8")), dtype=np.float32)
                edge = np.array(hex_linear(spec.get("rim_color", "#FFA850")), dtype=np.float32)
                glow_rgb = (edge[None, None] * (1 - core[..., None]) + hot[None, None] * core[..., None]) \
                    * (rim + (1 - rim) * core[..., None])
                image = bpy.data.images.new(f"{material.name} glow", width=glow_size,
                                            height=glow_size, alpha=False)
                out = np.ones((glow_size, glow_size, 4), dtype=np.float32)
                out[..., :3] = to_srgb(glow_rgb)
                image.pixels.foreach_set(out.ravel())
                image.pack()
                gt = mn.new("ShaderNodeTexImage")
                gt.image = image
                gt.extension = "EXTEND"
                ml.new(gt.outputs["Color"], b.inputs["Emission Color"])
                b.inputs["Emission Strength"].default_value = spec["emission"]
        select_only([obj, kept_obj], obj)
        bpy.ops.object.join()
        me = obj.data

    view.update()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=job["output"], export_format="GLB", export_yup=True, export_apply=True,
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_vertex_color="NONE", export_animations=False, export_skins=False,
        export_morph=False, export_lights=True, export_cameras=False,
        export_image_format="AUTO")
    me.calc_loop_triangles()
    print(f"painted {len(me.loop_triangles)} triangles", flush=True)


# --------------------------------------------------------------------------
# Driver (repository Python)
# --------------------------------------------------------------------------


def finish(path: Path, job: dict) -> None:
    """Bind occlusion, restore light range, and shrink the embedded PNGs."""
    from PIL import Image

    sys.path.insert(0, str(HERE))
    from glb_canonical import canonicalize_triangle_indices
    from optimize_glb_png import pack_glb, unpack_glb

    canonicalize_triangle_indices(path)
    document, binary = unpack_glb(path.read_bytes())
    replace = {}
    for material in document["materials"]:
        if material.get("name") != job["material_name"]:
            continue
        pbr = material["pbrMetallicRoughness"]
        material["occlusionTexture"] = {"index": pbr["metallicRoughnessTexture"]["index"]}
        for key, colors, target in (("baseColorTexture", job["base_colors"], job["size"]),
                                    ("metallicRoughnessTexture", job["orm_colors"], job["orm_size"])):
            index = document["textures"][pbr[key]["index"]]["source"]
            view = document["bufferViews"][document["images"][index]["bufferView"]]
            start = view.get("byteOffset", 0)
            image = Image.open(BytesIO(binary[start:start + view["byteLength"]])).convert("RGB")
            if image.width != target:
                image = image.resize((target, target), Image.Resampling.LANCZOS)
            if colors:
                image = image.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                       dither=Image.Dither.FLOYDSTEINBERG if job["dither"]
                                       else Image.Dither.NONE)
            out = BytesIO()
            image.save(out, format="PNG", optimize=True)
            replace[document["images"][index]["bufferView"]] = out.getvalue()
    for sampler in document.get("samplers", []):
        sampler["magFilter"], sampler["minFilter"] = 9729, 9987
    if job.get("light_range"):
        for light in document.get("extensions", {}).get("KHR_lights_punctual", {}).get("lights", []):
            light["range"] = job["light_range"]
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


def main() -> None:
    if "--blender-job" in sys.argv:
        blender_main(json.loads(Path(sys.argv[sys.argv.index("--blender-job") + 1]).read_text()))
        return
    sys.path.insert(0, str(HERE))
    from blender_path import find_blender

    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--recipe", type=Path, required=True)
    parser.add_argument("--size", type=int, help="override the recipe's base atlas size")
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--tri-budget", type=int, help="override the recipe's triangle budget")
    parser.add_argument("--match-height", type=Path,
                        help="scale to the height of this shipped GLB (keeps the scale chart)")
    args = parser.parse_args()
    recipe = json.loads(args.recipe.read_text())
    job = {
        "name": args.output.stem, "material_name": f"{args.output.stem} painted",
        "size": 2048, "orm_size": 1024, "margin": 6, "samples": 24, "ao_samples": 16,
        "ao_distance": 8.0, "edge_radius": 0.5, "noise_scale": 1.0, "chart_angle": 66.0,
        "sharp_angle": 40.0, "occlusion_floor": 0.25, "snow_color": "#E6EDF4",
        "base_colors": 256, "orm_colors": 256, "dither": True, "emission_strength": 1.0,
        "part_attr": "paint_part", "cull_hidden": True, "ground_reach": 6.0, "double_sided": False,
        **{k: v for k, v in recipe.items() if not k.startswith("_")},
        "source": str(args.source.resolve()), "output": str(args.output.resolve()),
        "threads": args.threads,
    }
    if args.tri_budget:
        job["tri_budget"] = args.tri_budget
    if args.match_height:
        from optimize_glb_png import unpack_glb
        document, _ = unpack_glb(args.match_height.read_bytes())
        spans = [document["accessors"][p["attributes"]["POSITION"]]
                 for m in document["meshes"] for p in m["primitives"]]
        job["match_height"] = max(a["max"][1] for a in spans) - min(a["min"][1] for a in spans)
    if args.size:
        job["size"] = args.size
        job["orm_size"] = min(job["orm_size"], args.size)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        job_file = Path(tmp) / "job.json"
        job_file.write_text(json.dumps(job))
        subprocess.run([find_blender(), "-b", "--python-exit-code", "1", "--python",
                        str(Path(__file__).resolve()), "--",
                        "--blender-job", str(job_file)], check=True)
    finish(args.output, job)
    print(f"wrote {args.output} ({args.output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
