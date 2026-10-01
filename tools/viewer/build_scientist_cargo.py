"""Build the small, authored cargo modules attached to a scientist's life pack.

Run with Blender 5: blender -b --python tools/viewer/build_scientist_cargo.py
The geometry and materials are original to Thaw. No external assets are used.
"""

from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer/assets/mesh"


def material(name, color, metallic=0.0):
    value = bpy.data.materials.new(name)
    value.diffuse_color = (*color, 1)
    value.use_nodes = True
    shader = value.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.82 if metallic == 0 else 0.56
    return value


def box(name, center, size, surface, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(surface)
    edge = obj.modifiers.new("formed edge", "BEVEL")
    edge.width = bevel
    edge.segments = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=edge.name)
    obj.data.uv_layers.new(name="UVMap")
    return obj


def cylinder(name, center, radius, height, surface):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=radius, depth=height, location=center
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(surface)
    edge = obj.modifiers.new("formed edge", "BEVEL")
    edge.width = 0.025
    edge.segments = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=edge.name)
    return obj


def export(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=str(OUT / name),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_animations=False,
    )


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
OUT.mkdir(parents=True, exist_ok=True)
canvas = material("weatherproof graphite canvas", (0.19, 0.23, 0.23))
webbing = material("woven strap", (0.065, 0.083, 0.085))
shell = material("ceramic coated vessel", (0.15, 0.19, 0.20))
metal = material("brushed titanium clasp", (0.34, 0.37, 0.35), 0.42)

# A little taper from the rounded lower corners and a continuous webbing path
# make the side pouch read as field equipment rather than a plain box.
box("formed canvas pouch", (0, 0, 0), (0.27, 0.26, 0.38), canvas, 0.075)
box("outer webbing", (0, 0.136, 0), (0.075, 0.025, 0.33), webbing, 0.017)
box("quick release", (0, 0.156, 0.105), (0.085, 0.022, 0.055), metal, 0.013)
box("upper lip", (0, 0.015, 0.18), (0.255, 0.245, 0.042), shell, 0.018)
export("thaw_cargo_pannier.glb")

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
cylinder("sealed specimen vessel", (0, 0, 0), 0.115, 0.29, shell)
cylinder("upper pressure cap", (0, 0, 0.155), 0.122, 0.045, metal)
cylinder("lower pressure cap", (0, 0, -0.155), 0.122, 0.045, metal)
box("retaining webbing", (0, 0.114, 0), (0.080, 0.020, 0.24), webbing, 0.012)
box("pressure latch", (0, 0.132, 0.06), (0.08, 0.018, 0.05), metal, 0.01)
export("thaw_cargo_vessel.glb")
