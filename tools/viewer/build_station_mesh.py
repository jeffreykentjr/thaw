"""Build the authored station mesh and a matching review render.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_station_mesh.py

The editable source is this script. Its steel, roof and enamel textures are
generated deterministically here and embedded in the GLB. No external assets
or image generation service are used. Set THAW_STATION_SKIP_PREVIEW=1 to skip
the Blender review render while iterating on the GLB.
"""

from pathlib import Path
import math
import os
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_canonical import canonicalize_triangle_indices, optimize_embedded_pngs

OUT = ROOT / "thaw-viewer" / "assets" / "mesh"
PREVIEW = ROOT / "docs" / "reboot" / "art_shots"
OUT.mkdir(parents=True, exist_ok=True)
PREVIEW.mkdir(parents=True, exist_ok=True)


def blender_point(p):
    """Authored dimensions use the viewer's Y-up coordinates."""
    return (p[0], p[2], p[1])

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def mat(name, rgb, metallic=0.0, roughness=0.75, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def weathered_steel():
    """Bake broad paint wear and fine scratches for the large steel surfaces."""
    size = 256
    image = bpy.data.images.new("authored steel weathering", width=size, height=size)
    pixels = [0.0] * (size * size * 4)
    for y in range(size):
        for x in range(size):
            # Two fixed spatial scales keep the patina visible at game zoom.
            coarse = math.sin(x * 0.105 + math.sin(y * 0.067) * 1.5) * math.sin(y * 0.085)
            mid = math.sin(x * 0.38 + y * 0.16) * math.sin(y * 0.29 - x * 0.11)
            grain = ((x * 73 + y * 37 + x * y * 19) % 101) / 100.0 - 0.5
            scuff = max(0.0, math.sin(y * 0.055 + x * 0.007) ** 18) * max(0.0, mid)
            tone = max(0.67, min(1.14, 0.91 + 0.105 * coarse + 0.055 * mid + 0.055 * grain + 0.09 * scuff))
            p = (y * size + x) * 4
            pixels[p:p + 4] = (0.44 * tone, 0.42 * tone, 0.35 * tone, 1.0)
    image.pixels.foreach_set(pixels)
    image.pack()
    material = mat("salt worn blue enamel", (1, 1, 1), 0.38, 0.68)
    nodes = material.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.interpolation = "Linear"
    material.node_tree.links.new(texture.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])
    return material


def windblown_snow():
    """Bake muted drift shadows into the roof so its large white area has form."""
    size = 128
    image = bpy.data.images.new("authored roof drift", width=size, height=size)
    pixels = [0.0] * (size * size * 4)
    for y in range(size):
        for x in range(size):
            drift = math.sin(x * 0.083 + y * 0.038 + math.sin(y * 0.11))
            wind = math.sin(y * 0.22 + math.sin(x * 0.07) * 0.8)
            grain = ((x * 47 + y * 83 + x * y * 7) % 71) / 70.0 - 0.5
            tone = 0.92 + 0.085 * drift + 0.035 * wind + 0.025 * grain
            p = (y * size + x) * 4
            pixels[p:p + 4] = (0.71 * tone, 0.80 * tone, 0.82 * tone, 1.0)
    image.pixels.foreach_set(pixels)
    image.pack()
    material = mat("wind etched roof snow", (1, 1, 1), 0.0, 0.94)
    nodes = material.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    material.node_tree.links.new(texture.outputs["Color"], nodes.get("Principled BSDF").inputs["Base Color"])
    return material


def worn_enamel(name, base, salt):
    """Bake broad oxidized wear into painted cladding without an external asset."""
    size = 192
    image = bpy.data.images.new(name, width=size, height=size)
    pixels = [0.0] * (size * size * 4)
    for y in range(size):
        for x in range(size):
            wash = math.sin(x * 0.031 + salt) * math.sin(y * 0.045 + salt * 0.7)
            streak = math.sin(x * 0.14 + math.sin(y * 0.025) * 2.5 + salt)
            chips = ((x * 67 + y * 43 + x * y * 11 + salt * 17) % 97) / 97.0 - 0.5
            tone = max(0.64, min(1.20, 0.94 + wash * 0.12 + streak * 0.05 + chips * 0.06))
            p = (y * size + x) * 4
            pixels[p:p + 4] = (base[0] * tone, base[1] * tone, base[2] * tone, 1.0)
    image.pixels.foreach_set(pixels)
    image.pack()
    material = mat(name, (1, 1, 1), 0.28, 0.79)
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = image
    material.node_tree.links.new(texture.outputs["Color"], material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    return material


STEEL = weathered_steel()
DEEP = mat("warm graphite", (0.13, 0.13, 0.12), 0.25, 0.68)
SNOW = windblown_snow()
COPPER = mat("weathered copper", (0.58, 0.30, 0.17), 0.65, 0.47)
RUST = mat("exposed orange oxide", (0.33, 0.16, 0.095), 0.08, 0.88)
EDGE = mat("abraded galvanized edge", (0.53, 0.64, 0.67), 0.65, 0.43)
SAND = mat("wind deposited silt", (0.42, 0.50, 0.49), 0.0, 0.96)
AMBER = mat("thermal amber", (1.0, 0.35, 0.07), 0.0, 0.35, 4.0)
CYAN = mat("cryo cyan", (0.12, 0.70, 0.95), 0.0, 0.3, 3.0)
TEAL = mat("biofilter teal", (0.13, 0.73, 0.52), 0.0, 0.42, 2.7)
GLASS = mat("dark greenhouse glass", (0.08, 0.30, 0.29), 0.36, 0.18)
SOLAR = mat("deep photovoltaic blue", (0.045, 0.16, 0.27), 0.58, 0.25)
SAFETY = mat("weathered safety ochre", (0.86, 0.43, 0.09), 0.35, 0.62)
LEAF = mat("dark cultivated foliage", (0.08, 0.36, 0.25), 0.0, 0.91)
PALE_PANEL = worn_enamel("salt worn ivory cladding", (0.65, 0.60, 0.49), 3)
OCHRE_PANEL = worn_enamel("heat worn ochre cladding", (0.61, 0.35, 0.19), 7)
WARM_PANEL = worn_enamel("sand worn bronze cladding", (0.49, 0.43, 0.34), 11)
WALL = worn_enamel("salt abraded shelter wall", (0.38, 0.37, 0.32), 23)


def assign(obj, material, name):
    obj.name = name
    obj.data.materials.append(material)
    return obj


def bevel(obj, width=0.6, segments=2):
    mod = obj.modifiers.new("machined edges", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.affect = "EDGES"
    obj.modifiers.new("weighted face normals", "WEIGHTED_NORMAL")
    return obj


def box(name, at, size, material, edge=0.3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=blender_point(at))
    obj = bpy.context.object
    obj.dimensions = blender_point(size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, material, name)
    if edge:
        bevel(obj, edge)
    return obj


def cyl(name, at, radius, depth, material, vertices=12, edge=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=blender_point(at))
    obj = assign(bpy.context.object, material, name)
    if edge:
        bevel(obj, edge)
    return obj


def dome(name, at, radius, height, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=blender_point(at))
    obj = bpy.context.object
    obj.scale = (radius, radius, height)
    return assign(obj, material, name)


def beam(name, start, end, width, material):
    a, b = Vector(blender_point(start)), Vector(blender_point(end))
    mid = (a + b) / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=mid)
    obj = bpy.context.object
    obj.dimensions = (width, width, (b - a).length)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, material, name)
    bevel(obj, 0.07)
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return obj


def ring(name, at, inner, outer, material, sides=32):
    """A shallow annular top plate, keeping the deck surface visible."""
    verts = []
    faces = []
    for i in range(sides):
        a = i * math.tau / sides
        for radius in (inner, outer):
            verts.append(blender_point((at[0] + radius * math.cos(a), at[1], at[2] + radius * math.sin(a))))
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return assign(obj, material, name)


def roof_sector(name, start, stop, inner, outer, material):
    """A broad, curved panel following the hab's snow-loaded roof."""
    verts = []
    faces = []
    radial_steps = 5
    angular_steps = 8
    for r_step in range(radial_steps + 1):
        radius = inner + (outer - inner) * r_step / radial_steps
        height = 12.1 + 3.2 * math.sqrt(1.0 - (radius / 9.4) ** 2) + 0.10
        for a_step in range(angular_steps + 1):
            angle = start + (stop - start) * a_step / angular_steps
            verts.append(blender_point((radius * math.cos(angle), height, radius * math.sin(angle))))
    row = angular_steps + 1
    for r_step in range(radial_steps):
        for a_step in range(angular_steps):
            i = r_step * row + a_step
            faces.append((i, i + 1, i + row + 1, i + row))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="roof paint coordinates")
    for polygon in mesh.polygons:
        for loop_index in polygon.loop_indices:
            x, _, z = verts[mesh.loops[loop_index].vertex_index]
            uv.data[loop_index].uv = (x / 20.0 + 0.5, z / 20.0 + 0.5)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return assign(obj, material, name)


# The walkable compound is a single composition, with strong height steps
# from pad to outer modules to the central hab and mast.
cyl("snow cut in landing ring", (0, 0.45, 0), 30, 0.9, DEEP, vertices=12, edge=0.25)
cyl("raised steel service deck", (0, 1.05, 0), 24, 1.3, STEEL, vertices=12, edge=0.35)
ring("outer sacrificial deck rim", (0, 1.73, 0), 22.8, 24.0, EDGE, sides=48)
ring("inner equipment plinth", (0, 1.73, 0), 10.3, 11.0, DEEP, sides=40)
cyl("hab foundation", (0, 2.4, 0), 10.8, 2.6, DEEP, vertices=10)
cyl("central habitat", (0, 7.4, 0), 10.0, 8.0, STEEL, vertices=10, edge=0.8)
cyl("hab roof gasket", (0, 11.5, 0), 10.6, 0.8, COPPER, vertices=10)
dome("snow loaded habitat roof", (0, 12.1, 0), 9.4, 3.2, SNOW)
roof_sector("wind stripped roof repair", math.radians(112), math.radians(151), 2.2, 8.85, STEEL)
roof_sector("oxidized panel edge", math.radians(151), math.radians(156), 2.8, 8.85, RUST)
roof_sector("solar side roof repair", math.radians(15), math.radians(43), 4.8, 8.75, STEEL)

# The rim and service sectors use broad marks that survive a full-map view.
for i in range(12):
    a = (i + 0.5) * math.tau / 12
    x, z = 22.7 * math.cos(a), 22.7 * math.sin(a)
    mark = box(f"deck sector seam {i:02d}", (x, 1.88, z), (0.21, 0.07, 2.5), RUST, 0)
    mark.rotation_euler.z = -a
    if i % 3 == 0:
        x, z = 19.2 * math.cos(a), 19.2 * math.sin(a)
        mark = box(f"yellow walk lane {i:02d}", (x, 1.94, z), (3.5, 0.09, 0.72), SAFETY, 0.04)
        mark.rotation_euler.z = -a

for i in range(10):
    a = i * math.tau / 10
    inner = (8.1 * math.cos(a), 12.95, 8.1 * math.sin(a))
    outer = (10.1 * math.cos(a), 11.7, 10.1 * math.sin(a))
    beam(f"hab roof snow guard {i:02d}", inner, outer, 0.32, EDGE)
    x, z = 10.33 * math.cos(a), 10.33 * math.sin(a)
    box(f"hab rust gutter {i:02d}", (x, 11.19, z), (1.5, 0.18, 0.38), RUST, 0.02).rotation_euler.z = a

for i in range(10):
    angle = i * math.tau / 10
    x, z = 9.85 * math.cos(angle), 9.85 * math.sin(angle)
    obj = box(f"hab window {i:02d}", (x, 7.8, z), (3.3, 2.0, 0.35), AMBER, 0.08)
    obj.rotation_euler.z = angle + math.pi / 2
    if i % 2 == 0:
        rib = box(f"hab outer rib {i:02d}", (x * 1.035, 7.3, z * 1.035), (0.65, 7.5, 1.0), COPPER, 0.12)
        rib.rotation_euler.z = angle
    else:
        rib = box(f"hab panel stiffener {i:02d}", (x * 1.035, 4.5, z * 1.035), (2.7, 0.23, 0.55), EDGE, 0.05)
        rib.rotation_euler.z = angle + math.pi / 2

# This lit threshold is large enough to read as a human entry at map zoom.
box("entry vestibule", (-8.0, 4.4, 8.0), (7.5, 6.4, 5.5), DEEP, 0.45)
box("entry frame", (-8.0, 5.0, 10.9), (4.9, 5.8, 0.45), COPPER, 0.12)
box("warm entry door", (-8.0, 4.9, 11.2), (3.7, 4.7, 0.48), AMBER, 0.10)
box("hab nameboard", (-8.0, 7.35, 11.35), (5.5, 0.72, 0.4), SAFETY, 0.08)
box("entry warm apron", (-8.0, 1.82, 16.5), (5.5, 0.12, 4.0), COPPER, 0.08)
for x in (-10.8, -5.2):
    box("vestibule tall lantern", (x, 4.3, 11.4), (0.56, 3.6, 0.34), AMBER, 0.08)
for j in range(3):
    box(f"entry stair {j}", (-8.0, 1.4 - j * 0.28, 13.2 + j * 2.2), (5.4 + j * 1.0, 0.45, 2.2), STEEL, 0.12)
box("entry canopy", (-8.0, 8.3, 12.0), (8.5, 0.65, 6.6), COPPER, 0.20)
for j in range(5):
    box(f"entry nonslip tread {j}", (-10.5 + j * 1.25, 1.54, 16.8), (0.38, 0.05, 2.1), SAFETY, 0)
box("threshold tool rack", (-13.0, 3.6, 9.4), (1.1, 2.3, 3.4), EDGE, 0.1)
for x in (-11.5, -4.5):
    box("doorway floodlight", (x, 7.7, 14.7), (1.0, 1.1, 0.65), AMBER, 0.12)

# A thermal stack, a ribbed power bank, and a planted greenhouse can be
# distinguished without relying on the small lane lights.
box("thermal service block", (-17, 4.1, 3), (8.8, 5.5, 8.6), DEEP, 0.55)
cyl("thermal copper stack", (-17, 10.0, 3), 3.2, 12.3, COPPER, vertices=10, edge=0.22)
cyl("thermal vent throat", (-17, 16.45, 3), 2.5, 1.0, AMBER, vertices=10)
cyl("thermal flared cap", (-17, 17.0, 3), 3.6, 0.48, RUST, vertices=10)
cyl("thermal core glow", (-17, 17.18, 3), 2.35, 0.2, AMBER, vertices=10)
for j in range(3):
    a = math.radians(120 + j * 24)
    box(f"tower amber heat slot {j}", (-17 + 3.15 * math.cos(a), 12.2, 3 + 3.15 * math.sin(a)), (0.4, 4.8, 1.25), AMBER, 0.08).rotation_euler.z = a
box("thermal hot face", (-17, 5.3, 7.47), (6.4, 3.5, 0.18), RUST, 0.06)
for j in range(4):
    box(f"thermal ember grille {j}", (-19.3 + j * 1.52, 5.2, 7.66), (0.72, 2.6, 0.16), AMBER, 0.04)
for j in range(3):
    cyl(f"heat exchanger rib {j}", (-17, 6.0 + j * 2.0, 3), 4.0, 0.35, STEEL, vertices=10)
    box(f"thermal fin {j}", (-21.9, 4.3 + j * 1.4, 3.0), (1.2, 0.22, 7.2), COPPER, 0.06)
beam("thermal supply pipe", (-15.8, 3.9, -1.7), (-8.9, 3.9, -3.0), 0.63, COPPER)
beam("thermal return pipe", (-15.8, 3.1, -1.7), (-8.9, 3.1, -3.0), 0.45, RUST)

box("power bank foundation", (17, 3.1, 2), (10.7, 3.8, 8.3), DEEP, 0.45)
for j in range(4):
    box(f"cryo accumulator {j}", (13.3 + j * 2.5, 8.0, 2), (1.8, 6.2, 7.2), STEEL, 0.2)
    box(f"cryo emitter {j}", (13.3 + j * 2.5, 11.27, 2), (1.2, 0.52, 5.6), CYAN, 0.06)
    box(f"cryo spine window {j}", (13.3 + j * 2.5, 8.2, -1.76), (1.0, 3.3, 0.16), CYAN, 0.05)
    box(f"cryo grille {j}", (13.3 + j * 2.5, 4.9, 6.2), (1.2, 1.4, 0.22), DEEP, 0.05)
    box(f"power blue spine {j}", (13.3 + j * 2.5, 6.8, 6.35), (0.55, 3.2, 0.18), CYAN, 0.05)
box("power bus bar", (17, 3.9, 7.4), (10.8, 0.52, 0.55), COPPER, 0.10)
for j in range(3):
    box(f"power access hatch {j}", (13.3 + j * 3.5, 2.5, 7.2), (2.3, 0.16, 1.2), EDGE, 0.04)
beam("power trunk to hab", (11.6, 3.0, -1.6), (8.9, 3.0, -2.7), 0.55, CYAN)

cyl("greenhouse foundation", (2, 3.0, 18), 7.3, 3.1, DEEP, vertices=12)
dome("greenhouse glass canopy", (2, 5.0, 18), 7.0, 5.2, GLASS)
cyl("biofilter copper manifold", (2, 4.8, 18), 7.35, 0.5, COPPER, vertices=12)
ring("biofilter luminous skirt", (2, 5.1, 18), 6.55, 7.1, TEAL, sides=32)
cyl("biofilter upper light well", (2, 9.45, 18), 2.1, 0.72, TEAL, vertices=12)
cyl("biofilter greenhouse crown", (2, 9.9, 18), 2.55, 0.36, COPPER, vertices=12)
for j in range(8):
    angle = j * math.tau / 8
    x, z = 2 + 6.9 * math.cos(angle), 18 + 6.9 * math.sin(angle)
    beam(f"glasshouse rib {j}", (x, 4.8, z), (2, 10.1, 18), 0.22, STEEL)
    if j % 2 == 0:
        box(f"greenhouse living column {j}", (2 + 5.1 * math.cos(angle), 6.1, 18 + 5.1 * math.sin(angle)), (0.8, 3.2, 0.8), LEAF, 0.26)
box("biofilter lumen", (2, 5.1, 18), (7.0, 1.0, 1.2), TEAL, 0.2)
for j in range(3):
    box(f"filter culture bed {j}", (-1.5 + j * 3.2, 4.6, 19.8), (2.2, 0.65, 3.5), LEAF, 0.2)
    box(f"filter glowing channel {j}", (-1.5 + j * 3.2, 5.0, 21.6), (2.1, 0.2, 0.3), TEAL, 0.05)
for j in range(6):
    angle = j * math.tau / 6
    box(f"glasshouse growlight {j}", (2 + 5.5 * math.cos(angle), 4.7, 18 + 5.5 * math.sin(angle)), (1.0, 0.7, 0.6), TEAL, 0.06)

# Communications mast and dish mark the station silhouette from far away.
cyl("antenna mast", (-12, 11.0, -15), 0.6, 19, STEEL, vertices=8)
cyl("mast warning lantern", (-12, 21.0, -15), 1.2, 1.4, AMBER, vertices=8)
beam("mast yardarm", (-17, 15.4, -15), (-7, 15.4, -15), 0.5, STEEL)
cyl("roof dish foot", (5, 14.6, -4), 1.1, 2.5, DEEP, vertices=8)
cyl("roof dish mount", (5, 16.0, -4), 3.2, 0.45, COPPER, vertices=12)
cyl("roof dish reflector", (5, 16.5, -4), 4.0, 0.45, STEEL, vertices=16)
cyl("roof dish dark face", (5, 16.82, -4), 3.3, 0.12, SOLAR, vertices=16)
cyl("roof dish feed", (5, 18.3, -4), 0.40, 3.0, CYAN, vertices=8)
for j in range(3):
    box(f"roof heat exhaust {j}", (-5.8 + 1.7 * j, 14.6, -3.4), (1.1, 1.15, 1.9), COPPER, 0.1)
    box(f"roof exhaust dark slot {j}", (-5.8 + 1.7 * j, 15.2, -3.4), (0.83, 0.12, 1.5), DEEP, 0.02)

# Solar wings are architectural silhouettes, not decals. Thin bright grid
# seams survive the game's tilted camera at the follow scale.
for side in (-1, 1):
    sx = side * 15.5
    box(f"solar wing frame {side}", (sx, 8.1, -9), (8.8, 0.35, 13.8), STEEL, 0.16)
    box(f"solar wing field {side}", (sx, 8.35, -9), (7.8, 0.16, 12.8), SOLAR, 0.06)
    for j in range(4):
        box(f"solar grid {side} {j}", (sx - 3.2 + j * 2.15, 8.48, -9), (0.16, 0.06, 12.1), CYAN, 0.01)
    for j in range(3):
        box(f"solar cross brace {side} {j}", (sx, 8.5, -14.2 + j * 5.2), (7.7, 0.06, 0.19), EDGE, 0.01)
    beam(f"solar support {side}", (side * 10, 4.0, -6), (sx, 7.9, -9), 0.55, DEEP)

for j, x in enumerate((-3.5, 0.0, 3.5)):
    box(f"cargo crate {j}", (x, 2.0, -20), (2.7, 2.2, 2.5), SAFETY if j == 1 else DEEP, 0.18)
    box(f"cargo lid rail {j}", (x, 3.16, -20), (2.5, 0.18, 0.38), EDGE, 0.02)

# Work bays and labeled handling lanes make the compound look occupied.
for side in (-1, 1):
    x = side * 8.2
    box(f"processing skid {side}", (x, 2.2, -18.2), (5.8, 0.75, 5.0), DEEP, 0.15)
    box(f"processing shield {side}", (x, 3.5, -18.2), (4.5, 2.1, 3.8), STEEL, 0.3)
    box(f"processing face {side}", (x, 3.7, -15.95), (3.7, 1.4, 0.22), SAFETY, 0.08)
    for j in range(3):
        box(f"processing grate {side} {j}", (x - 1.2 + j * 1.2, 3.55, -15.8), (0.25, 0.88, 0.1), DEEP, 0)
    beam(f"bay coolant feed {side}", (x, 3.0, -20.7), (side * 10.6, 4.0, -14.5), 0.36, COPPER)

# Sand and oxide collect where the deck meets the heavy outer equipment.
for j, (x, z, length) in enumerate(((-18, -2, 5.0), (18, -2, 4.5), (2, 25, 4.0))):
    box(f"deposited grit {j}", (x, 1.75, z), (length, 0.08, 0.35), SAND, 0)
for j, (x, z) in enumerate(((-21, 8), (20, 9), (9, 23))):
    box(f"repair plate {j}", (x, 1.82, z), (2.6, 0.13, 1.6), RUST, 0.07)
    for k in (-0.85, 0.85):
        box(f"plate bright rivet {j} {k}", (x + k, 1.91, z), (0.18, 0.05, 0.18), EDGE, 0)

# Walkway ribs and perimeter beacons make the station a place one can
# navigate, not a single icon. The lane colors remain factual accents.
for i in range(12):
    angle = i * math.tau / 12
    x, z = 26 * math.cos(angle), 26 * math.sin(angle)
    box(f"perimeter bollard {i:02d}", (x, 1.9, z), (1.3, 2.9, 1.3), STEEL, 0.12)
    if i % 3 == 0:
        box(f"amber locator {i:02d}", (x, 3.55, z), (1.5, 0.35, 1.5), AMBER, 0.05)


def curved_panel(name, x0, x1, z0, z1, y0, y1, material):
    """One fabricated roof course between two curved cross-section points."""
    verts = [
        blender_point((x0, y0, z0)), blender_point((x1, y0, z0)),
        blender_point((x1, y1, z1)), blender_point((x0, y1, z1)),
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [(0, 3, 2, 1)])
    mesh.update()
    uv = mesh.uv_layers.new(name="weathering coordinates")
    for polygon in mesh.polygons:
        for loop_index in polygon.loop_indices:
            vertex = verts[mesh.loops[loop_index].vertex_index]
            uv.data[loop_index].uv = (vertex[0] / 28.0 + 0.5, vertex[1] / 28.0 + 0.5)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return assign(obj, material, name)


def quonset_module(label, x, z, length, width, accent):
    """An insulated, framed work shelter with a real arched roof silhouette."""
    half = width / 2
    deck_y = 2.2
    roof_base = 6.7
    cladding = {"field laboratory": PALE_PANEL, "machine hall": OCHRE_PANEL, "stores and bunks": WARM_PANEL}[label]
    box(f"{label} snow skirt", (x, 0.8, z), (length + 2.8, 1.5, width + 2.0), DEEP, 0.25)
    box(f"{label} raised floor", (x, 2.0, z), (length + 1.0, 0.8, width + 0.7), STEEL, 0.18)
    box(f"{label} warm foundation seam", (x, 2.42, z), (length + 0.7, 0.18, width + 0.5), COPPER, 0.02)

    for side in (-1, 1):
        wall_z = z + side * (half - 0.22)
        box(f"{label} insulated flank {side}", (x, 4.5, wall_z), (length, 4.35, 0.45), cladding, 0.12)
        box(f"{label} lower armor {side}", (x, 3.04, z + side * half), (length + 0.2, 0.76, 0.22), DEEP, 0.05)
        box(f"{label} copper eave {side}", (x, 6.74, z + side * half), (length + 0.55, 0.28, 0.46), COPPER, 0.03)
        for j in range(3):
            wx = x - length * 0.32 + j * length * 0.32
            box(f"{label} window recess {side} {j}", (wx, 5.28, z + side * (half + 0.08)), (2.30, 1.42, 0.18), DEEP, 0.06)
            box(f"{label} amber bay {side} {j}", (wx, 5.3, z + side * (half + 0.19)), (1.84, 1.02, 0.10), accent, 0.04)
            box(f"{label} window mullion {side} {j}", (wx, 5.3, z + side * (half + 0.27)), (0.11, 1.12, 0.10), EDGE, 0.0)
            box(f"{label} window drip edge {side} {j}", (wx, 4.56, z + side * (half + 0.24)), (2.35, 0.15, 0.25), COPPER, 0.02)
        for j in range(7):
            wx = x - length * 0.44 + j * length * 0.147
            box(f"{label} wall stiffener {side} {j}", (wx, 4.5, z + side * (half + 0.08)), (0.18, 4.58, 0.25), COPPER, 0.02)

    # Explicit roof courses have an elliptical section and irregular snow
    # accumulation; framed ribs stay visible at the actual game camera scale.
    segments = 12
    courses = 6
    for course in range(courses):
        x0 = x - length / 2 + length * course / courses
        x1 = x - length / 2 + length * (course + 1) / courses
        for i in range(segments):
            a0, a1 = math.pi * i / segments, math.pi * (i + 1) / segments
            z0, z1 = z + half * math.cos(a0), z + half * math.cos(a1)
            y0, y1 = roof_base + half * 0.60 * math.sin(a0), roof_base + half * 0.60 * math.sin(a1)
            snow_patch = 3 <= i <= 8 and ((course * 7 + i * 3) % 17 in (0, 1, 2))
            shell = SNOW if snow_patch else cladding
            curved_panel(f"{label} roof course {course} {i}", x0, x1, z0, z1, y0, y1, shell)
    for j in range(7):
        bx = x - length / 2 + j * length / 6
        for i in range(segments):
            a0, a1 = math.pi * i / segments, math.pi * (i + 1) / segments
            p0 = (bx, roof_base + half * 0.60 * math.sin(a0) + 0.11, z + half * math.cos(a0))
            p1 = (bx, roof_base + half * 0.60 * math.sin(a1) + 0.11, z + half * math.cos(a1))
            beam(f"{label} structural arch {j} {i}", p0, p1, 0.19, COPPER)
        if j not in (0, 6):
            box(f"{label} rooftop clamp {j}", (bx, roof_base + half * 0.60 + 0.28, z), (0.65, 0.20, 1.35), EDGE, 0.03)

    for end in (-1, 1):
        ex = x + end * (length / 2 + 0.1)
        box(f"{label} end bulkhead {end}", (ex, 4.58, z), (0.35, 4.5, width - 0.8), cladding, 0.08)
        box(f"{label} airlock frame {end}", (ex + end * 0.18, 4.55, z), (0.28, 4.0, 3.1), EDGE, 0.05)
        box(f"{label} airlock leaf {end}", (ex + end * 0.33, 4.45, z), (0.16, 3.55, 2.45), STEEL, 0.04)
        box(f"{label} porthole {end}", (ex + end * 0.44, 5.35, z), (0.12, 0.64, 0.64), accent, 0.03)
        box(f"{label} threshold {end}", (ex + end * 1.02, 2.15, z), (2.0, 0.28, 3.5), SAFETY, 0.04)
        for side in (-1, 1):
            box(f"{label} end flood lamp {end} {side}", (ex + end * 0.27, 6.4, z + side * 1.8), (0.48, 0.48, 0.42), AMBER, 0.04)
            beam(f"{label} end hurricane brace {end} {side}", (ex + end * 0.25, 2.8, z + side * (half - 0.7)), (ex + end * 0.25, 6.2, z + side * (half - 1.3)), 0.22, COPPER)

    # Occupation details, not a second layer of arbitrary block noise.
    for j in range(3):
        vx = x - length * 0.27 + j * length * 0.26
        cyl(f"{label} roof exhaust base {j}", (vx, roof_base + half * 0.60 + 0.28, z - half * 0.34), 0.42, 0.65, DEEP, vertices=10)
        cyl(f"{label} roof exhaust cap {j}", (vx, roof_base + half * 0.60 + 0.64, z - half * 0.34), 0.62, 0.15, RUST, vertices=10)
    if label == "field laboratory":
        # Shallow skylights and a remote-sensing aerial identify the science bay.
        for j in range(3):
            sx = x - 5.2 + j * 4.6
            box(f"lab armored skylight {j}", (sx, roof_base + half * 0.60 + 0.35, z + 0.8), (2.4, 0.25, 1.25), GLASS, 0.08)
            box(f"lab skylight seal {j}", (sx, roof_base + half * 0.60 + 0.16, z + 0.8), (2.7, 0.10, 1.5), COPPER, 0.02)
        cyl("lab aerial support", (x + 6.3, 10.8, z - 2.1), 0.13, 4.0, EDGE, vertices=8)
        cyl("lab sensor drum", (x + 6.3, 13.0, z - 2.1), 0.72, 0.66, DEEP, vertices=12)
    elif label == "machine hall":
        # Intake stacks, a raised duct and a visible compressor break the roof.
        for j in range(2):
            sx = x - 4.5 + j * 7.0
            cyl(f"machine stack throat {j}", (sx, 11.0, z - 1.8), 0.9, 3.3, RUST, vertices=12)
            cyl(f"machine stack rain cap {j}", (sx, 12.9, z - 1.8), 1.3, 0.25, DEEP, vertices=12)
            box(f"machine finned exchanger {j}", (sx, 8.8, z + 3.6), (2.3, 1.8, 1.7), DEEP, 0.10)
            for k in range(4):
                box(f"machine cooling fin {j} {k}", (sx - 0.8 + k * 0.53, 8.9, z + 4.5), (0.13, 1.7, 0.21), EDGE, 0)
        beam("machine roof gas conduit", (x - 7.8, 10.2, z - 2.0), (x + 8.0, 10.2, z - 2.0), 0.28, COPPER)
    else:
        # One loading face: pallets, high-viz cases and an awning on a frame.
        box("stores loading canopy", (x + 1.5, 7.1, z + half + 2.4), (10.5, 0.38, 4.7), OCHRE_PANEL, 0.08)
        for j in range(3):
            sx = x - 2.6 + j * 3.2
            box(f"stores pallet {j}", (sx, 2.7, z + half + 3.7), (2.5, 0.34, 2.25), COPPER, 0.03)
            box(f"stores insulated case {j}", (sx, 3.58, z + half + 3.7), (2.2, 1.4, 1.9), SAFETY if j == 1 else DEEP, 0.11)
            box(f"stores case lid {j}", (sx, 4.34, z + half + 3.7), (2.28, 0.16, 1.97), EDGE, 0.02)
    return (x, z)


# These separate occupied buildings give the compound the inhabited silhouette
# in the concept image. Their footprints remain outside the center access pad.
quonset_module("field laboratory", -34, 15, 19, 10, AMBER)
quonset_module("machine hall", 34, 15, 21, 11, CYAN)
quonset_module("stores and bunks", 2, -34, 20, 10, AMBER)

for label, start, end in (
    ("lab", (-24, 2.25, 14), (-10, 2.25, 9)),
    ("machine", (24, 2.25, 12), (11, 2.25, 6)),
    ("stores", (2, 2.25, -24), (2, 2.25, -12)),
):
    a, b = Vector(blender_point(start)), Vector(blender_point(end))
    mid = (a + b) / 2
    bridge = box(f"{label} grated service bridge", (mid.x, mid.z, mid.y), (4.2, 0.55, (a - b).length + 2.0), DEEP, 0.09)
    bridge.rotation_euler.z = math.atan2(b.y - a.y, b.x - a.x) - math.pi / 2
    for side in (-1, 1):
        beam(f"{label} pipe run {side}", (start[0], 3.2, start[2] + side * 2.1), (end[0], 3.2, end[2] + side * 2.1), 0.25, COPPER if side < 0 else EDGE)


# A loading crane and suspended hook signal active transport work. The jib is
# braced, not a single anonymous post, and its cable is curved by gravity.
crane_x, crane_z = 32, -28
box("crane concrete pier", (crane_x, 1.9, crane_z), (5.5, 3.8, 5.5), DEEP, 0.22)
for side in (-1, 1):
    beam(f"crane inclined support {side}", (crane_x + side * 1.7, 3.0, crane_z), (crane_x, 18.0, crane_z), 0.78, SAFETY)
beam("crane main jib", (crane_x, 18.0, crane_z), (crane_x - 17.5, 18.0, crane_z + 2.5), 0.88, COPPER)
beam("crane upper tension arm", (crane_x, 21.0, crane_z), (crane_x - 17.5, 18.0, crane_z + 2.5), 0.28, EDGE)
beam("crane diagonal brace", (crane_x, 18.0, crane_z), (crane_x - 8.8, 21.0, crane_z + 1.25), 0.24, EDGE)
box("crane cap beacon", (crane_x, 21.5, crane_z), (1.3, 0.8, 1.3), AMBER, 0.06)
beam("crane lowering cable", (crane_x - 17.5, 18.0, crane_z + 2.5), (crane_x - 17.5, 7.8, crane_z + 2.5), 0.11, DEEP)
cyl("crane pulley", (crane_x - 17.5, 8.0, crane_z + 2.5), 0.75, 0.38, SAFETY, vertices=12)
beam("crane cargo sling", (crane_x - 17.5, 7.5, crane_z + 2.5), (crane_x - 17.5, 5.5, crane_z + 2.5), 0.16, EDGE)
box("suspended equipment crate", (crane_x - 17.5, 4.6, crane_z + 2.5), (3.6, 2.8, 3.3), SAFETY, 0.16)
for side in (-1, 1):
    box(f"crate graphite brace {side}", (crane_x - 17.5, 4.6, crane_z + 2.5 + side * 1.73), (3.7, 0.18, 0.14), DEEP, 0)

# Galvanized utility tanks, paired fuel drums, and low cable trays add an
# intermediate detail scale between buildings and tiny panel marks.
for side in (-1, 1):
    x = side * 29
    z = -19
    cyl(f"fuel tank {side}", (x, 4.2, z), 2.0, 5.5, STEEL, vertices=16, edge=0.1)
    cyl(f"tank collar {side}", (x, 7.0, z), 2.15, 0.28, COPPER, vertices=16)
    cyl(f"tank dark inspection hatch {side}", (x, 7.22, z), 0.95, 0.11, DEEP, vertices=12)
    for j in range(3):
        cyl(f"tank ring {side} {j}", (x, 2.4 + j * 1.6, z), 2.08, 0.14, EDGE, vertices=16)
    beam(f"tank service feed {side}", (x, 3.0, z + 2.0), (side * 20.0, 3.0, -12.0), 0.3, COPPER)


def round_pipe(name, start, end, radius, finish, sides=12):
    """A pipe run with a round cross-section and an inspectable named span."""
    a, b = Vector(blender_point(start)), Vector(blender_point(end))
    mid = (a + b) / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=radius, depth=(b - a).length, location=mid)
    obj = assign(bpy.context.object, finish, name)
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return obj


# These are three connected machine systems, sized for the actual follow
# camera. The thermal circuit faces the snow margin, the armored electrical
# gantry terminates at the power bank, and the filter loop stands beside the
# cultivation canopy. Their service footprints leave the route mouths open.
# Broad iron and oxidized copper forms carry the station's mass; colored
# status light is confined to a few instrument faces.
box("thermal recuperator plinth", (-29.5, 2.0, -10.7), (8.0, 1.3, 7.2), DEEP, 0.22)
box("thermal insulated core", (-29.5, 7.5, -10.7), (5.4, 9.2, 4.6), COPPER, 0.38)
for z in (-13.0, -8.4):
    box(f"thermal radiator manifold {z}", (-29.5, 7.6, z), (6.1, 7.4, 0.42), RUST, 0.12)
    for x in (-31.6, -30.2, -28.8, -27.4):
        box(f"thermal radiator fin {x} {z}", (x, 7.5, z - 0.25), (0.60, 7.8, 0.38), EDGE, 0.09)
cyl("thermal exhaust collar", (-29.5, 12.7, -10.7), 2.7, 0.48, RUST, vertices=16)
cyl("thermal dark exhaust mouth", (-29.5, 13.0, -10.7), 1.9, 0.14, DEEP, vertices=16)
round_pipe("thermal recuperator riser", (-25.5, 5.3, -10.7), (-21.0, 5.3, -7.0), 0.62, COPPER)
round_pipe("thermal recuperator return", (-21.0, 5.3, -7.0), (-16.1, 7.0, -3.1), 0.62, COPPER)
for x in (-32.7, -26.3):
    box(f"thermal service step {x}", (x, 1.65, -6.1), (2.3, 0.38, 2.0), SAFETY, 0.06)

# One overhead cable bridge is easier to parse than many little floor cables.
# It skirts the outer edge of the deck and lands at the accumulator bus.
for x in (12.5, 20.0, 27.5, 35.0):
    box(f"power gantry pier {x}", (x, 1.65, -8.8), (2.6, 0.7, 2.7), DEEP, 0.13)
    for side in (-1, 1):
        beam(f"power gantry leg {x} {side}", (x + side * 0.9, 2.0, -8.8), (x + side * 0.9, 8.2, -8.8), 0.35, STEEL)
    box(f"power gantry crosshead {x}", (x, 8.35, -8.8), (3.0, 0.48, 3.5), COPPER, 0.09)
for z in (-9.55, -8.05):
    box(f"power covered cable tray {z}", (23.7, 8.4, z), (27.0, 0.63, 0.95), DEEP, 0.12)
    box(f"power tray copper safety rail {z}", (23.7, 8.78, z), (27.1, 0.10, 0.95), COPPER, 0.02)
    for x in (15.1, 23.7, 32.3):
        box(f"power tray inspection stripe {x} {z}", (x, 8.85, z), (0.31, 0.08, 0.83), SAFETY, 0)
round_pipe("power riser from bank", (17.0, 4.3, -1.8), (17.0, 8.5, -8.5), 0.54, COPPER)
box("power distribution terminal", (35.6, 4.25, -8.8), (3.8, 5.4, 3.3), STEEL, 0.25)
box("power terminal dark service face", (35.6, 4.6, -6.94), (2.7, 3.5, 0.15), DEEP, 0.07)
box("power terminal live bus", (35.6, 5.4, -6.83), (1.9, 0.53, 0.08), CYAN, 0.03)

# The biofilter reads as a working fluid plant rather than a decorative dome:
# two outboard cultures, an elevated return manifold and a visible tank yard.
for x in (-7.7, 11.7):
    cyl(f"biofilter culture vessel {x}", (x, 5.6, 25.6), 2.75, 8.1, STEEL, vertices=18, edge=0.11)
    cyl(f"biofilter culture crown {x}", (x, 9.9, 25.6), 3.0, 0.52, COPPER, vertices=18)
    cyl(f"biofilter dark service lid {x}", (x, 10.25, 25.6), 2.3, 0.13, DEEP, vertices=18)
    box(f"biofilter culture footing {x}", (x, 1.71, 25.6), (6.5, 0.55, 6.3), DEEP, 0.16)
    for side in (-1, 1):
        box(f"biofilter vertical gauge {x} {side}", (x + side * 2.73, 5.8, 25.6), (0.20, 4.9, 0.65), TEAL, 0.05)
    round_pipe(f"biofilter culture return {x}", (x, 8.9, 25.6), (x, 11.2, 21.7), 0.43, COPPER)
round_pipe("biofilter raised return", (-7.7, 11.2, 21.7), (11.7, 11.2, 21.7), 0.47, COPPER)
for x in (-4.4, 2.0, 8.4):
    box(f"biofilter line support {x}", (x, 9.8, 21.7), (0.32, 2.5, 0.32), EDGE, 0.04)
    cyl(f"biofilter sample port {x}", (x, 11.7, 21.7), 0.63, 0.27, TEAL, vertices=10)

# The stores module gets one unmistakable handling area. The container stack
# and canopy occupy the warehouse side of the deck, off the central arrival
# line. A dark repair scar under the crane makes that service state legible.
box("stores heavy loading pad", (-17.1, 1.64, -34.7), (14.0, 0.46, 11.0), DEEP, 0.17)
for x in (-21.2, -16.6, -12.0):
    box(f"stores loading container {x}", (x, 3.25, -35.1), (3.6, 2.55, 6.3), STEEL if x < -16 else OCHRE_PANEL, 0.28)
    for z in (-37.6, -35.1, -32.6):
        box(f"stores container transverse rib {x} {z}", (x, 3.3, z), (3.8, 2.8, 0.20), COPPER, 0.04)
    box(f"stores loading case latch {x}", (x, 4.61, -35.1), (2.8, 0.15, 0.52), SAFETY, 0.03)
for x in (-24.3, -9.9):
    box(f"stores service flood mast {x}", (x, 5.6, -34.7), (0.45, 7.4, 0.45), EDGE, 0.05)
    box(f"stores service flood head {x}", (x, 9.45, -34.7), (1.75, 0.6, 1.6), AMBER, 0.07)
box("crane worn loading track", (21.6, 1.61, -29.0), (15.0, 0.14, 2.1), RUST, 0.06)


def station_shelter():
    """Two working-module shelters built from a buried battered toe upward.

    Their earth toes merge with the native ground; the surface color and
    routes remain in the terrain mesh. The asymmetrical gaps leave the camp
    open to Moss, Rime and Cinder instead of making a game-like fence.
    """
    def run(label, start, end, height, front):
        ax, az = start
        bx, bz = end
        dx, dz = bx - ax, bz - az
        length = math.hypot(dx, dz)
        tx, tz = dx / length, dz / length
        nx, nz = -tz, tx
        center_x, center_z = (ax + bx) / 2, (az + bz) / 2

        # Four battered sides give the gravel embankment a sloped silhouette.
        def corner(x, z, side, spread, y):
            return blender_point((x + nx * side * spread, y, z + nz * side * spread))
        top = [corner(ax, az, -1, 1.8, 0.85), corner(bx, bz, -1, 1.8, 0.85),
               corner(bx, bz, 1, 1.8, 0.85), corner(ax, az, 1, 1.8, 0.85)]
        bottom = [corner(ax - tx, az - tz, -1, 3.0, -1.35),
                  corner(bx + tx, bz + tz, -1, 3.0, -1.35),
                  corner(bx + tx, bz + tz, 1, 3.0, -1.35),
                  corner(ax - tx, az - tz, 1, 3.0, -1.35)]
        mesh = bpy.data.meshes.new(f"{label} buried battered toe")
        mesh.from_pydata(top + bottom, [],
                         [(0, 1, 2, 3), (1, 0, 4, 5), (2, 1, 5, 6),
                          (3, 2, 6, 7), (0, 3, 7, 4)])
        mesh.update()
        obj = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.collection.objects.link(obj)
        assign(obj, WALL, mesh.name)

        along_x = abs(dx) > abs(dz)
        width = length / 4
        for i in range(4):
            t = (i + 0.5) / 4
            x, z = ax + dx * t, az + dz * t
            panel_height = height * (0.91 + 0.06 * ((i * 3 + len(label)) % 3))
            size = (width - 0.20, panel_height, 0.85) if along_x else (0.85, panel_height, width - 0.20)
            box(f"{label} weathered panel {i}", (x, 1.04 + panel_height / 2, z),
                size, PALE_PANEL if i == 1 else WARM_PANEL, 0.10)
            cap_size = (width - 0.10, 0.26, 1.25) if along_x else (1.25, 0.26, width - 0.10)
            box(f"{label} galvanized coping {i}", (x, 1.15 + panel_height, z),
                cap_size, STEEL, 0.06)
            # Repeated corrugation is structural, while the paint wear is
            # deliberately nonuniform between adjacent prefabricated plates.
            for j in (-1, 0, 1):
                rx, rz = x + tx * j * width * 0.23, z + tz * j * width * 0.23
                rx += front[0] * 0.49
                rz += front[1] * 0.49
                rib_size = (0.20, panel_height - 0.36, 0.18) if along_x else (0.18, panel_height - 0.36, 0.20)
                box(f"{label} galvanized rib {i} {j}",
                    (rx, 1.04 + panel_height / 2, rz), rib_size, STEEL, 0.025)
            if i in (0, 3):
                fx, fz = x + front[0] * 2.9, z + front[1] * 2.9
                beam(f"{label} corner brace {i}", (fx, 0.75, fz),
                     (x + front[0] * 0.5, 1.0 + panel_height, z + front[1] * 0.5),
                     0.35, COPPER)
        box(f"{label} buried cable trunk", (center_x, 0.80, center_z),
            (length - 2.0, 0.18, 1.1) if along_x else (1.1, 0.18, length - 2.0),
            RUST, 0.06)

    run("lab snow shelter", (-51.0, 30.0), (-23.0, 30.0), 3.9, (0.0, -1.0))
    # This short turn ends above the Cinder bank. A longer toe projected into
    # the flooded gap at the follow camera and was rejected in the game view.
    run("lab return", (-51.0, 22.0), (-51.0, 30.0), 3.3, (1.0, 0.0))
    run("machine snow shelter", (23.0, 31.0), (51.0, 31.0), 4.3, (0.0, -1.0))
    run("machine return", (51.0, 16.0), (51.0, 31.0), 3.7, (-1.0, 0.0))

    # The landing side stays open. Existing loading masts and the power-bank
    # light cover the occupied apron without a bare freestanding boundary pole.


station_shelter()

# Apply bevels before export for reproducibility in glTF viewers.
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    bpy.context.view_layer.objects.active = obj
    for modifier in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=modifier.name)

# Blender's GLB exporter otherwise leaves texture coordinates of joined
# untextured primitives unspecified. Explicit world-planar UVs make byte-for-
# byte rebuilds stable and carry the same weathering scale across modules.
bpy.context.view_layer.update()
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    uv = obj.data.uv_layers.active or obj.data.uv_layers.new(name="station paint coordinates")
    for loop_index, loop in enumerate(obj.data.loops):
        p = obj.matrix_world @ obj.data.vertices[loop.vertex_index].co
        uv.data[loop_index].uv = (p.x / 64.0 + 0.5, (p.y + 0.35 * p.z) / 64.0 + 0.5)

# Join same-material pieces before glTF export. The station has authored parts
# but should not issue one GPU draw call for every bolt and roof course.
for material in (STEEL, DEEP, SNOW, COPPER, RUST, EDGE, SAND, AMBER, CYAN, TEAL, GLASS, SOLAR, SAFETY, LEAF, PALE_PANEL, OCHRE_PANEL, WARM_PANEL, WALL):
    group = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] == material]
    if len(group) < 2:
        continue
    bpy.ops.object.select_all(action="DESELECT")
    for obj in group:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = group[0]
    bpy.ops.object.join()
    group[0].name = f"{material.name} assembled structure"

mesh_objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for obj in mesh_objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = mesh_objects[0]
bpy.ops.export_scene.gltf(
    filepath=str(OUT / "thaw_station.glb"),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_materials="EXPORT",
)
canonicalize_triangle_indices(OUT / "thaw_station.glb")
optimize_embedded_pngs(OUT / "thaw_station.glb")

# Fixed orthographic review render from the same azimuth as the viewer.
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.object.camera_add(location=blender_point((-78, 64, 78)))
camera = bpy.context.object
camera.rotation_euler = (Vector(blender_point((0, 5, 0))) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 93
bpy.context.scene.camera = camera
bpy.ops.object.light_add(type="AREA", location=blender_point((-35, 65, 20)))
lamp = bpy.context.object
lamp.data.energy = 6500
lamp.data.shape = "DISK"
lamp.data.size = 45
lamp.rotation_euler = (Vector((0, 0, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.world.use_nodes = True
background = bpy.context.scene.world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (0.39, 0.55, 0.70, 1.0)
background.inputs["Strength"].default_value = 1.0
bpy.ops.object.light_add(type="SUN", location=blender_point((0, 40, -30)))
sun = bpy.context.object
sun.rotation_euler = (0.25, -0.65, -0.5)
sun.data.energy = 2.0
bpy.context.scene.render.engine = "BLENDER_EEVEE"
bpy.context.scene.render.resolution_x = 1024
bpy.context.scene.render.resolution_y = 1024
bpy.context.scene.render.resolution_percentage = 100
bpy.context.scene.render.film_transparent = True
bpy.context.scene.render.filepath = str(PREVIEW / "thaw_station_preview.png")
if os.getenv("THAW_STATION_SKIP_PREVIEW") != "1":
    bpy.ops.render.render(write_still=True)
print(f"Station mesh and review render: {OUT}")
