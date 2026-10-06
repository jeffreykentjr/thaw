#!/usr/bin/env python3
"""Bake local Blender materials onto static GLBs without image APIs.

Run with the repository Python. Blender does the UV unwrap and Cycles bake;
the output has one shared base-color, tangent-normal, and packed ORM atlas.
Rigged meshes are refused rather than silently changing skins or animations.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from statistics import median


PROFILES = {
    "mineral": {"roughness": .32, "metallic": .0, "detail": 12., "bump": .025},
    "ice": {"roughness": .23, "metallic": .0, "detail": 8., "bump": .012},
    "fungus": {"roughness": .72, "metallic": .0, "detail": 18., "bump": .018},
    "rock": {"roughness": .82, "metallic": .0, "detail": 7., "bump": .05},
    "fabric": {"roughness": .83, "metallic": .0, "detail": 90., "bump": .008},
    "ceramic": {"roughness": .43, "metallic": .0, "detail": 25., "bump": .004},
    "metal": {"roughness": .38, "metallic": .85, "detail": 35., "bump": .006},
    "rubber": {"roughness": .92, "metallic": .0, "detail": 45., "bump": .012},
    "glass": {"roughness": .12, "metallic": .0, "detail": 12., "bump": .002},
}


def bake(job):
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=job["source"])
    if any(obj.type == "ARMATURE" for obj in bpy.context.scene.objects):
        raise ValueError("rigged assets require preserved-skin baking; static unwrap is refused")
    objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not objects:
        raise ValueError("source contains no meshes")
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        # Preserve imported world placement when removing scene parents.
        matrix = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = matrix
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    metric = None
    if job.get("metric_uv"):
        if not obj.data.uv_layers or job.get("uv_layout") != "source":
            raise ValueError("metric crystal fields require authored source UV charts")
        metric = obj.data.uv_layers.new(name="CrystalMetric", do_init=True)
        obj.data.uv_layers.active_index = 0
        obj.data.uv_layers[0].active_render = True
    pigment = job.get("pigment_attribute")
    if pigment and pigment not in obj.data.color_attributes:
        raise ValueError(f"source does not contain pigment attribute {pigment}")
    if job.get("reference") or job.get("height_units") is not None:
        from mathutils import Vector
        def height(objects):
            z = [(o.matrix_world @ Vector(p)).z for o in objects for p in o.bound_box]
            return max(z) - min(z)
        if job.get("reference"):
            before = set(bpy.context.scene.objects)
            bpy.ops.import_scene.gltf(filepath=job["reference"])
            references = [o for o in bpy.context.scene.objects if o not in before and o.type == "MESH"]
            target_height = height(references)
            for reference in list(bpy.context.scene.objects):
                if reference not in before:
                    bpy.data.objects.remove(reference, do_unlink=True)
        else:
            target_height = job["height_units"]
        ratio = target_height / height([obj])
        if metric is not None:
            for loop in metric.data:
                loop.uv *= ratio
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        obj.scale *= ratio
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    # GLB primitives split vertices at material boundaries and normal seams.
    # Reconnect the static surface before unwrapping so a cup or stalk gets
    # continuous islands rather than one undersized island per triangle.
    import bmesh
    geometry = bmesh.new()
    geometry.from_mesh(obj.data)
    bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=.0001)
    geometry.to_mesh(obj.data)
    geometry.free()
    if job.get("bevel_meters", 0) > 0:
        bevel = obj.modifiers.new("Physical edges", "BEVEL")
        bevel.width = job["bevel_meters"] * 10.0
        bevel.segments = job.get("bevel_segments", 3)
        bevel.limit_method = "ANGLE"
        bevel.angle_limit = .35
        bpy.ops.object.modifier_apply(modifier=bevel.name)
        for face in obj.data.polygons:
            face.use_smooth = True
        weighted = obj.modifiers.new("Facet normals", "WEIGHTED_NORMAL")
        weighted.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier=weighted.name)
    budget = job.get("tri_budget")
    triangles = sum(len(face.vertices) - 2 for face in obj.data.polygons)
    if budget and triangles > budget:
        decimate = obj.modifiers.new("Triangle budget", "DECIMATE")
        decimate.ratio = budget / triangles
        decimate.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=decimate.name)
    source_uv = job.get("uv_layout") == "source"
    if source_uv and not obj.data.uv_layers:
        raise ValueError("source UV layout requires a source UV map")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT" if source_uv else "SELECT")
    unmapped = 0
    if source_uv:
        bpy.ops.object.mode_set(mode="OBJECT")
        uv = obj.data.uv_layers.active.data
        for face in obj.data.polygons:
            points = [uv[index].uv.copy() for index in face.loop_indices]
            edges = [(points[i] - points[0], points[i + 1] - points[0])
                     for i in range(1, len(points) - 1)]
            area = sum(abs(a.x * b.y - a.y * b.x) for a, b in edges)
            face.select = area < 1e-10
            unmapped += face.select
        bpy.ops.object.mode_set(mode="EDIT")
    # A relative island margin grows with chart size and can spend most of a
    # dense cluster's atlas on empty space. Reserve actual pixels instead.
    if not source_uv or unmapped:
        bpy.ops.uv.smart_project(angle_limit=1.15,
                                 island_margin=job["uv_margin_pixels"] / job["size"],
                                 margin_method="FRACTION")
    if source_uv:
        # Preserve the authored continuous cup/stalk charts. Only unmapped
        # faces above were projected; pack all islands at equal texel density.
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=job["uv_margin_pixels"] / job["size"],
                                margin_method="FRACTION", rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.data.uv_layers.active.name = "MaterialUV"
    if job.get("tangents"):
        # Pack polygon charts before triangulation so chart scale does not
        # depend on the bevel's diagonal split.
        triangulate = obj.modifiers.new("Tangent triangles", "TRIANGULATE")
        triangulate.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier=triangulate.name)
        # A bevel can duplicate UV corners on a real triangle. Give only
        # collapsed charts a planar island at the existing physical density.
        from mathutils import Vector
        uv = obj.data.uv_layers.active.data
        densities, collapsed = [], []
        for face in obj.data.polygons:
            a, b, c = (uv[i].uv for i in face.loop_indices)
            ab, ac = b - a, c - a
            area = abs(ab.x * ac.y - ab.y * ac.x) / 2
            if area < 1e-10:
                collapsed.append(face)
            elif face.area > 1e-10:
                densities.append(area / face.area)
        density = median(densities) ** .5
        for index, face in enumerate(collapsed):
            points = [obj.data.vertices[i].co for i in face.vertices]
            origin = points[0]
            x = (points[1] - origin).normalized()
            y = (points[1] - origin).cross(points[2] - origin).normalized().cross(x)
            if y.length < .99:
                raise ValueError("tangent triangle has degenerate physical geometry")
            for loop, point in zip(face.loop_indices, points):
                uv[loop].uv = Vector((2 + index * 2 + (point - origin).dot(x) * density,
                                     2 + (point - origin).dot(y) * density))
        if collapsed:
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.select_all(action="SELECT")
            bpy.ops.uv.pack_islands(margin=job["uv_margin_pixels"] / job["size"],
                                    margin_method="FRACTION", rotate=True)
            bpy.ops.object.mode_set(mode="OBJECT")
            print(f"Recharted {len(collapsed)} collapsed tangent triangles", flush=True)
    obj.data.calc_loop_triangles()
    uv = obj.data.uv_layers.active.data
    areas = []
    for triangle in obj.data.loop_triangles:
        a, b, c = (uv[index].uv for index in triangle.loops)
        u, v = b - a, c - a
        areas.append(abs(u.x * v.y - u.y * v.x) * job["size"] ** 2 / 2)
    if not areas:
        raise ValueError("source contains no triangles after mesh preparation")
    small = sum(area < 1 for area in areas)
    print(f"UV atlas: {len(areas)} triangles, median {median(areas):.2f} square pixels, "
          f"{small}/{len(areas)} below one square pixel", flush=True)
    if small > len(areas) * .1:
        print("Warning: many UV triangles have less than one pixel of coverage; "
              "inspect seams at the play camera, simplify the cluster, split its atlas, "
              "or increase texture size before adding detail.", flush=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.render.bake.margin = job["uv_margin_pixels"] // 2
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_clear = True
    size = job["size"]
    images = {}
    for name in ("BaseColor", "Normal", "Roughness", "Emission"):
        im = bpy.data.images.new(name, width=size, height=size, alpha=False)
        im.colorspace_settings.name = "sRGB" if name in ("BaseColor", "Emission") else "Non-Color"
        images[name] = im
    overrides = job.get("materials", {})
    materials = [m for m in obj.data.materials if m]
    for mat in materials:
        # Constructors use named flat swatches. Existing spatial base textures
        # cannot be sampled after replacing their UVs and must use source UVs.
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        old = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if any(n.type == "TEX_IMAGE" for n in nodes):
            raise ValueError(f"{mat.name}: use an untextured authored source before UV baking")
        color = job["swatches"].get(mat.name, list(mat.diffuse_color))
        p = PROFILES[overrides.get(mat.name, job["profile"])]
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
        bsdf.inputs["Metallic"].default_value = p["metallic"]
        emissive = job["emissions"].get(mat.name, [0., 0., 0.])
        bsdf.inputs["Emission Color"].default_value = tuple(c / job["emission_strength"] for c in emissive) + (1.,)
        coord = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = p["detail"] / 10.0
        noise.inputs["Detail"].default_value = 2.
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        surface = noise.outputs["Fac"]
        selected = overrides.get(mat.name, job["profile"])
        if selected in ("fungus", "fabric"):
            grain = nodes.new("ShaderNodeTexWave")
            grain.wave_type = "BANDS"
            grain.bands_direction = "X"
            grain.inputs["Scale"].default_value = 2. if selected == "fungus" else 9.
            grain.inputs["Distortion"].default_value = 2. if selected == "fungus" else .1
            links.new(coord.outputs["Object"], grain.inputs["Vector"])
            surface = grain.outputs["Color"]
        ramp = nodes.new("ShaderNodeValToRGB")
        low = 1. if selected in ("mineral", "ice") else .99 if selected == "fungus" else .92
        ramp.color_ramp.elements[0].color = tuple(c * low for c in color[:3]) + (1.,)
        high = 1. if selected in ("mineral", "ice") else 1.01 if selected == "fungus" else 1.04
        ramp.color_ramp.elements[1].color = tuple(min(c * high, 1.) for c in color[:3]) + (1.,)
        links.new(surface, ramp.inputs["Fac"])
        albedo = ramp.outputs["Color"]
        if pigment:
            vertex_color = nodes.new("ShaderNodeVertexColor")
            vertex_color.layer_name = pigment
            multiply = nodes.new("ShaderNodeMixRGB")
            multiply.blend_type = "MULTIPLY"
            multiply.inputs[0].default_value = 1.0
            links.new(albedo, multiply.inputs[1])
            links.new(vertex_color.outputs["Color"], multiply.inputs[2])
            albedo = multiply.outputs["Color"]
        links.new(albedo, bsdf.inputs["Base Color"])
        rough = nodes.new("ShaderNodeMapRange")
        rough.inputs["To Min"].default_value = max(.04, p["roughness"] - .06)
        rough.inputs["To Max"].default_value = min(1., p["roughness"] + .06)
        links.new(noise.outputs["Fac"], rough.inputs["Value"])
        links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = (.02 if selected in ("mineral", "ice")
                                                else .08 if selected == "fungus" else .6)
        bump.inputs["Distance"].default_value = p["bump"] * 10.0
        links.new(surface, bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        if mat.name in (job.get("crystal_fields") or {}).get("materials", []):
            if metric is None:
                raise ValueError("crystal fields require metric source charts")
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from crystal_material import nodes_for_fields
            chart = nodes.new("ShaderNodeUVMap")
            chart.uv_map = "CrystalMetric"
            albedo, roughness, normal = nodes_for_fields(nodes, links, chart.outputs["UV"], color,
                                                        job["crystal_fields"]["fields"])
            links.new(albedo, bsdf.inputs["Base Color"])
            links.new(roughness, bsdf.inputs["Roughness"])
            links.new(normal, bsdf.inputs["Normal"])
        mat["bake_profile"] = overrides.get(mat.name, job["profile"])
    field_materials = (job.get("crystal_fields") or {}).get("materials", [])
    if job.get("crystal_fields") and not any(mat.name in field_materials for mat in materials):
        raise ValueError("crystal fields recipe matches no source material")
    for kind, image in images.items():
        links_saved = []
        for mat in materials:
            nodes, links = mat.node_tree.nodes, mat.node_tree.links
            target = nodes.new("ShaderNodeTexImage")
            target.image = image
            nodes.active = target
            if kind != "Normal":
                bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
                output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
                emission = nodes.new("ShaderNodeEmission")
                if kind == "Emission":
                    emission.inputs["Color"].default_value = bsdf.inputs["Emission Color"].default_value
                else:
                    source = bsdf.inputs["Base Color" if kind == "BaseColor" else "Roughness"].links[0].from_socket
                    links.new(source, emission.inputs["Color"])
                links.new(emission.outputs[0], output.inputs["Surface"])
                links_saved.append((mat, output, bsdf, emission))
        bpy.ops.object.bake(type="NORMAL" if kind == "Normal" else "EMIT")
        for mat, output, bsdf, emission in links_saved:
            mat.node_tree.links.new(bsdf.outputs[0], output.inputs["Surface"])
            mat.node_tree.nodes.remove(emission)
    # ORM uses white occlusion: no lighting is baked into the albedo and no
    # vertex AO is multiplied a second time. Roughness is G, metallic is B.
    # Metallic is baked separately because one atlas can contain several surfaces.
    metal_image = bpy.data.images.new("Metallic", width=size, height=size, alpha=False)
    metal_image.colorspace_settings.name = "Non-Color"
    for mat in materials:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        target = nodes.new("ShaderNodeTexImage")
        target.image = metal_image
        nodes.active = target
        emission = nodes.new("ShaderNodeEmission")
        p = PROFILES[mat["bake_profile"]]
        emission.inputs["Color"].default_value = (p["metallic"],) * 3 + (1.,)
        output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        links.new(emission.outputs[0], output.inputs["Surface"])
    bpy.ops.object.bake(type="EMIT")
    rough_pixels = list(images["Roughness"].pixels[:])
    metal_pixels = list(metal_image.pixels[:])
    orm = bpy.data.images.new("ORM", width=size, height=size, alpha=False)
    orm.colorspace_settings.name = "Non-Color"
    orm.pixels.foreach_set([v for i in range(0, len(rough_pixels), 4)
                           for v in (1., rough_pixels[i], metal_pixels[i], 1.)])
    baked = bpy.data.materials.new("BakedSurface")
    baked.use_nodes = True
    nodes, links = baked.node_tree.nodes, baked.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    base = nodes.new("ShaderNodeTexImage")
    base.image = images["BaseColor"]
    links.new(base.outputs["Color"], bsdf.inputs["Base Color"])
    normal = nodes.new("ShaderNodeTexImage")
    normal.image = images["Normal"]
    normal_map = nodes.new("ShaderNodeNormalMap")
    links.new(normal.outputs["Color"], normal_map.inputs["Color"])
    links.new(normal_map.outputs["Normal"], bsdf.inputs["Normal"])
    packed = nodes.new("ShaderNodeTexImage")
    packed.image = orm
    separate = nodes.new("ShaderNodeSeparateColor")
    links.new(packed.outputs["Color"], separate.inputs["Color"])
    links.new(separate.outputs["Green"], bsdf.inputs["Roughness"])
    links.new(separate.outputs["Blue"], bsdf.inputs["Metallic"])
    emissive = nodes.new("ShaderNodeTexImage")
    emissive.image = images["Emission"]
    links.new(emissive.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = job["emission_strength"]
    obj.data.materials.clear()
    obj.data.materials.append(baked)
    for face in obj.data.polygons:
        face.material_index = 0
    for attr in list(obj.data.color_attributes):
        obj.data.color_attributes.remove(attr)
    if job.get("metric_uv"):
        obj.data.uv_layers.remove(obj.data.uv_layers["CrystalMetric"])
    for im in (images["BaseColor"], images["Normal"], images["Emission"], orm):
        im.pack()
    bpy.ops.export_scene.gltf(filepath=job["output"], export_format="GLB", use_selection=True,
                              export_tangents=job.get("tangents", False))


def main():
    if "--blender-job" in sys.argv:
        bake(json.loads(sys.argv[sys.argv.index("--blender-job") + 1]))
        return
    from blender_path import find_blender
    from optimize_glb_png import unpack_glb, pack_glb
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--profile", choices=PROFILES, required=True)
    parser.add_argument("--size", type=int, choices=(256, 512, 1024), default=512)
    parser.add_argument("--uv-margin-pixels", type=int, default=4,
                        help="Gap between UV islands in atlas pixels (4 by default)")
    parser.add_argument("--tri-budget", type=int,
                        help="Optional static triangle budget applied before unwrapping")
    parser.add_argument("--uv-layout", choices=("generated", "source"), default="generated",
                        help="Generate charts, or retain source charts and project unmapped faces")
    parser.add_argument("--materials", type=Path, help="JSON material-name to profile overrides")
    parser.add_argument("--swatches", type=Path, help="JSON material-name to linear RGBA palette overrides")
    parser.add_argument("--emission-fraction", type=float, default=0,
                        help="Match an accepted living material's low internal emission, zero by default")
    parser.add_argument("--pigment-attribute", help="Explicit source vertex pigment to bake; never an AO or light mask")
    sizing = parser.add_mutually_exclusive_group()
    sizing.add_argument("--match-size", type=Path, help="Match a reference GLB's height before beveling")
    sizing.add_argument("--height-units", type=float,
                        help="Fixed height in asset units before beveling; independent of prior outputs")
    parser.add_argument("--bevel-meters", type=float, default=0,
                        help="Optional physical edge width, assuming ten asset units per meter")
    parser.add_argument("--bevel-segments", type=int, default=3,
                        help="Segments across physical edges; one gives a planar chamfer")
    parser.add_argument("--metric-uv", action="store_true",
                        help="Preserve source UV coordinates in asset units for physical crystal fields")
    parser.add_argument("--crystal-fields", type=Path,
                        help="JSON named material selection and axial crystal growth recipe")
    parser.add_argument("--tangents", action="store_true",
                        help="Export explicit tangent frames for the baked normal map")
    args = parser.parse_args()
    if args.height_units is not None and (not math.isfinite(args.height_units) or args.height_units <= 0):
        parser.error("height must be finite and positive in asset units")
    if args.crystal_fields and not args.metric_uv:
        parser.error("crystal fields require metric source UVs")
    if args.bevel_segments < 1:
        parser.error("bevel segments must be positive")
    if not 2 <= args.uv_margin_pixels <= 16:
        parser.error("UV margin must be between 2 and 16 pixels")
    if args.tri_budget is not None and args.tri_budget < 1:
        parser.error("triangle budget must be positive")
    if not 0 <= args.bevel_meters <= .05:
        parser.error("bevel width must be between zero and .05 meters")
    if not 0 <= args.emission_fraction <= .2:
        parser.error("emission fraction must be between zero and .2")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    job = {"source": str(args.source.resolve()), "output": str(args.output.resolve()),
           "profile": args.profile, "size": args.size, "bevel_meters": args.bevel_meters,
           "bevel_segments": args.bevel_segments, "tangents": args.tangents,
           "metric_uv": args.metric_uv,
           "crystal_fields": json.loads(args.crystal_fields.read_text()) if args.crystal_fields else None,
           "pigment_attribute": args.pigment_attribute,
           "uv_layout": args.uv_layout,
           "uv_margin_pixels": args.uv_margin_pixels, "tri_budget": args.tri_budget,
           "materials": json.loads(args.materials.read_text()) if args.materials else {}}
    if args.match_size:
        job["reference"] = str(args.match_size.resolve())
    if args.height_units is not None:
        job["height_units"] = args.height_units
    document, binary = unpack_glb(args.source.read_bytes())
    job["swatches"] = {m.get("name", ""): m.get("pbrMetallicRoughness", {})
                       .get("baseColorFactor", [1., 1., 1., 1.])
                       for m in document.get("materials", [])}
    if args.swatches:
        colors = json.loads(args.swatches.read_text())
        if any(len(c) != 4 or any(not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in c)
               for c in colors.values()):
            parser.error("swatches must contain four linear color channels between zero and one")
        job["swatches"].update(colors)
    job["emissions"] = {m.get("name", ""): [c * m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.)
                        for c in m.get("emissiveFactor", [0., 0., 0.])] for m in document.get("materials", [])}
    if args.emission_fraction:
        for name, color in job["swatches"].items():
            job["emissions"][name] = [max(existing, c * args.emission_fraction)
                                      for existing, c in zip(job["emissions"].get(name, [0., 0., 0.]), color[:3])]
    job["emission_strength"] = max(1., max((max(rgb) for rgb in job["emissions"].values()), default=0.))
    with tempfile.TemporaryDirectory(prefix="thaw-pigment-") as temporary:
        if args.pigment_attribute and args.pigment_attribute.startswith("COLOR_"):
            # Blender's importer can drop unused extra glTF color sets. Select
            # the author's explicit pigment set as COLOR_0 before importing.
            for mesh in document.get("meshes", []):
                for primitive in mesh["primitives"]:
                    attrs = primitive["attributes"]
                    if args.pigment_attribute not in attrs:
                        parser.error(f"source primitive lacks {args.pigment_attribute}")
                    color = attrs[args.pigment_attribute]
                    for key in list(attrs):
                        if key.startswith("COLOR_"):
                            del attrs[key]
                    attrs["COLOR_0"] = color
            source = Path(temporary) / "pigment.glb"
            source.write_bytes(pack_glb(document, binary))
            job["source"] = str(source)
            job["pigment_attribute"] = "Color"
        subprocess.run([find_blender(), "-b", "--factory-startup", "-t", "4", "--python-exit-code", "1",
                        "--python", str(Path(__file__).resolve()), "--", "--blender-job", json.dumps(job)], check=True)
    if args.tangents:
        from crystal_material import validate_baked_frames
        validate_baked_frames(args.output.read_bytes())


if __name__ == "__main__":
    main()
