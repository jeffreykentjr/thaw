"""Build the original Outpost-to-Moss survey infrastructure family.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_transect_family.py

The three modular GLBs use authored geometry and materials only. Dimensions
are in viewer world units. Local +X follows a route; local +Z is its shoulder.
"""

from __future__ import annotations

import math
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path,
                    default=Path(__file__).resolve().parents[2] / "thaw-viewer/assets/mesh")
OUT = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []).output
bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, rgb, metal=0.0, rough=0.7, glow=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if glow:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = glow
    return m


STEEL = material("salt-worn dark teal steel", (0.14, 0.28, 0.29), 0.58, 0.68)
EDGE = material("pale metal frame", (0.51, 0.63, 0.60), 0.55, 0.48)
DECK = material("dark non-slip deck", (0.10, 0.16, 0.18), 0.28, 0.88)
ENAMEL = material("warm enamel equipment", (0.68, 0.30, 0.11), 0.32, 0.64)
RUST = material("exposed oxidized seam", (0.43, 0.23, 0.14), 0.20, 0.91)
CANVAS = material("weathered insulated canvas", (0.57, 0.62, 0.56), 0.0, 0.93)
GLASS = material("dark photovoltaic glass", (0.065, 0.15, 0.19), 0.42, 0.24)
AMBER = material("thermal amber signal", (1.0, 0.51, 0.11), 0.0, 0.38, 3.0)
MINT = material("bio sample phosphor", (0.31, 0.86, 0.51), 0.0, 0.49, 2.0)
SNOW = material("settled frost", (0.67, 0.77, 0.74), 0.0, 0.95)


def point(x, y, z):
    return (x, z, y)  # Blender Z up; glTF export gives Bevy Y up.


def paint(obj, mat):
    obj.data.materials.append(mat)
    return obj


def box(name, xyz, size, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=point(*xyz))
    o = bpy.context.object
    o.name = name
    o.dimensions = (size[0], size[2], size[1])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    paint(o, mat)
    if bevel:
        b = o.modifiers.new("worn softened edge", "BEVEL")
        b.width = bevel
        b.segments = 1
        o.modifiers.new("face normals", "WEIGHTED_NORMAL")
    return o


def beam(name, a, b, width, mat, bevel=0.06):
    va, vb = Vector(point(*a)), Vector(point(*b))
    o = box(name, (0, 0, 0), (width, (vb - va).length, width), mat, bevel)
    o.location = (va + vb) / 2
    o.rotation_euler = (vb - va).to_track_quat("Z", "Y").to_euler()
    return o


def cylinder(name, xyz, radius, depth, mat, vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=point(*xyz))
    o = bpy.context.object
    o.name = name
    paint(o, mat)
    return o


def faceted(name, vertices, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([point(*v) for v in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    paint(obj, mat)
    return obj


def rail(name, x0, x1, z, y=1.35):
    beam(name, (x0, y, z), (x1, y, z), 0.11, EDGE)
    for x in (x0, (x0+x1)/2, x1):
        beam(f"{name} upright", (x, 0.25, z), (x, y, z), 0.08, EDGE)


def hazard(name, x, z, width=1.2):
    box(name, (x, 0.20, z), (width, 0.05, 0.16), ENAMEL)
    box(f"{name} reflector", (x, 0.255, z), (width * 0.46, 0.025, 0.07), AMBER)


def foundation(width, depth, name):
    box(f"{name} buried foundation", (0, -0.30, 0), (width, 0.75, depth), DECK, 0.17)
    for x in (-width/2 + 0.55, width/2 - 0.55):
        for z in (-depth/2 + 0.55, depth/2 - 0.55):
            cylinder(f"{name} ice screw", (x, -0.5, z), 0.23, 0.72, RUST)
            cylinder(f"{name} screw cap", (x, 0.12, z), 0.31, 0.13, EDGE)
    for x in range(-int(width/2)+1, int(width/2), 2):
        hazard(f"{name} deck edge {x}", x, -depth/2+0.08)


def hub():
    foundation(15.0, 11.0, "survey relay")
    # A low inhabited module connects to the large listening dish and a
    # double-wing power canopy. The asymmetry survives the full-map zoom.
    box("pressure hab body", (-2.65, 2.15, 0.8), (7.2, 4.1, 5.8), STEEL, 0.52)
    box("raised insulated roof", (-2.65, 4.32, 0.8), (7.7, 0.32, 6.2), SNOW, 0.18)
    for x in (-5.7, 0.35):
        box("outer pressure rib", (x, 2.05, 0.8), (0.19, 4.1, 5.96), EDGE, 0.07)
    box("bright portal surround", (0.94, 1.75, -0.85), (0.34, 3.05, 2.15), ENAMEL, 0.10)
    box("dark recessed airlock", (1.13, 1.66, -0.85), (0.06, 2.54, 1.55), DECK)
    box("airlock window", (1.17, 2.28, -0.85), (0.04, 0.45, 0.86), GLASS)
    for z in (-1.65, -0.1):
        box("portal light", (1.21, 3.10, z), (0.10, 0.16, 0.13), AMBER)
    for x in (-4.9, -2.3):
        box("long illuminated window", (x, 2.35, -2.13), (1.55, 0.74, 0.07), AMBER, 0.06)
        box("window frame", (x, 2.35, -2.16), (1.72, 0.89, 0.04), EDGE)
    # A tall offset dish, with fork support and visible solid mast silhouette.
    for z in (2.75, 4.2):
        beam("dish fork", (2.8, 0.0, z), (3.4, 8.4, z), 0.30, EDGE)
    beam("dish transom", (3.4, 8.4, 2.75), (3.4, 8.4, 4.2), 0.20, EDGE)
    cylinder("dish gold bearing", (3.55, 8.5, 3.48), 0.70, 0.42, ENAMEL)
    # Large octagonal shallow receiver: radiating bevels show its function.
    cylinder("receiver dark bowl", (3.75, 8.8, 3.48), 2.95, 0.25, GLASS, 16)
    cylinder("receiver raised rim", (3.75, 8.97, 3.48), 3.04, 0.12, EDGE, 16)
    cylinder("receiver center", (3.75, 9.12, 3.48), 0.38, 0.16, AMBER)
    for i in range(8):
        a = i * math.tau / 8
        beam("receiver spoke", (3.75, 9.10, 3.48), (3.75+2.8*math.cos(a), 9.09, 3.48+2.8*math.sin(a)), 0.10, ENAMEL)
    # Two broad panels with a proper rib grid and snow cap.
    for z in (-4.4, 3.65):
        for x in (2.2, 6.0):
            beam("panel stanchion", (x, 0.1, z), (x, 3.6, z), 0.18, EDGE)
        box("photovoltaic wing", (4.1, 3.66, z), (5.5, 0.20, 2.55), GLASS, 0.07)
        for x in (2.4, 3.75, 5.1, 6.45):
            box("panel circuit rib", (x, 3.79, z), (0.07, 0.035, 2.60), EDGE)
        box("panel ice cap", (4.1, 3.81, z-1.27), (5.5, 0.10, 0.22), SNOW)
    rail("hub route handrail", -6.7, 0.2, -5.28)
    for x in (2.0, 4.5, 6.8):
        hazard("hub route amber marker", x, -5.24)


def crawler():
    """Parked expedition laboratory, a large silhouette beside the road."""
    # A track-equipped machine reads as transport even in the overview.
    box("crawler undercarriage", (0, 1.35, 0), (20.2, 1.20, 8.6), DECK, 0.35)
    for side in (-1, 1):
        z = side * 4.10
        box("continuous rubber track", (-0.3, 0.72, z), (18.0, 1.30, 1.50), DECK, 0.50)
        box("track outer armor", (-0.3, 1.17, z + side * 0.81), (17.2, 0.68, 0.19), STEEL, 0.12)
        for x in (-7.15, -3.6, -0.05, 3.5, 7.05):
            wheel = cylinder("track bogie", (x, 0.63, z + side * 0.88), 0.54, 0.30, EDGE, 12)
            wheel.rotation_euler[0] = math.pi / 2
            hub = cylinder("bogie hub", (x, 0.63, z + side * 1.08), 0.19, 0.34, ENAMEL, 10)
            hub.rotation_euler[0] = math.pi / 2
        for x in (-7.9, -4.4, -0.9, 2.6, 6.1):
            box("track tread chevron", (x, 0.11, z), (0.28, 0.12, 1.62), RUST)
    box("main laboratory chassis", (-2.05, 3.14, 0), (12.7, 3.45, 7.12), STEEL, 0.45)
    box("snow loaded lab roof", (-2.05, 5.06, 0), (13.05, 0.31, 7.28), SNOW, 0.16)
    for x in (-7.75, -4.05, -0.35, 3.35):
        box("chassis structural rib", (x, 3.1, -3.64), (0.23, 3.60, 0.23), EDGE, 0.06)
        box("chassis service hatch", (x+1.05, 3.13, -3.65), (1.36, 1.20, 0.08), ENAMEL, 0.08)
    # An angular driving pod makes the front/back clear without UI labels.
    cab = [
        (4.15, 1.88, -3.25), (9.75, 1.88, -3.25), (8.65, 6.33, -3.25), (4.45, 6.33, -3.25),
        (4.15, 1.88, 3.25), (9.75, 1.88, 3.25), (8.65, 6.33, 3.25), (4.45, 6.33, 3.25),
    ]
    faceted("canted forward pressure cab", cab,
            [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(1,5,6,2),(0,3,7,4)], ENAMEL)
    # Insets on the sloped front are broad enough to read at follow scale.
    faceted("large driver glazing", [
        (9.51, 2.92, -2.63), (9.51, 2.92, 2.63),
        (8.79, 5.83, 2.63), (8.79, 5.83, -2.63),
    ], [(0,1,2,3)], GLASS)
    beam("windshield mullion", (9.52, 2.91, 0), (8.80, 5.84, 0), 0.12, EDGE)
    box("cab snow cap", (6.52, 6.50, 0), (4.55, 0.22, 6.75), SNOW, 0.13)
    for z in (-3.40, 3.40):
        box("rear cab warning lantern", (9.52, 2.95, z), (0.17, 0.70, 0.18), AMBER)
        box("cab side observation port", (6.15, 4.40, z), (2.30, 0.85, 0.10), GLASS, 0.08)
    # Cargo rack and boom add upward counterweight to the wide tracks.
    for x in (-7.05, -3.95, -0.85):
        box("field assay locker", (x, 5.77, 0), (2.65, 1.20, 5.15), CANVAS, 0.16)
        box("locker top grip", (x, 6.47, 0), (2.45, 0.12, 5.0), EDGE)
    for z in (-2.7, 2.7):
        beam("crane tower leg", (-4.90, 5.2, z), (-4.45, 10.3, z), 0.28, EDGE)
    beam("crane tower bar", (-4.45, 10.3, -2.7), (-4.45, 10.3, 2.7), 0.24, ENAMEL)
    beam("folded sampling boom", (-4.5, 10.1, 0), (-9.8, 8.7, 0), 0.44, ENAMEL)
    beam("boom hydraulic piston", (-4.9, 6.6, 0), (-8.6, 8.8, 0), 0.18, EDGE)
    beam("cable and hook", (-9.8, 8.7, 0), (-9.8, 5.8, 0), 0.10, DECK)
    box("sample grapple", (-9.8, 5.64, 0), (1.1, 0.44, 1.45), EDGE, 0.09)
    for x in (-7.4, -2.1, 3.3, 8.8):
        box("crawler reflective hazard", (x, 2.05, -4.0), (1.1, 0.20, 0.06), AMBER)


def pylon():
    foundation(8.6, 6.6, "waymark")
    # A strong A-frame reading as a major route landmark at overview scale.
    for side in (-1, 1):
        beam("A-frame leg", (-2.3, 0, side*2.15), (0, 12.8, side*0.9), 0.40, EDGE)
        beam("A-frame brace", (2.3, 0, side*2.15), (0, 12.8, side*0.9), 0.34, STEEL)
        beam("cross strut", (-1.2, 5.5, side*1.65), (1.2, 5.5, side*1.65), 0.15, ENAMEL)
    beam("upper truss", (0, 11.4, -1.0), (0, 11.4, 1.0), 0.28, ENAMEL)
    box("vertical luminous sign", (0, 8.2, -0.92), (1.17, 4.0, 0.32), AMBER, 0.14)
    box("sign guard", (0, 8.2, -1.10), (1.42, 4.25, 0.10), EDGE)
    cylinder("pylon beacon base", (0, 13.35, 0), 0.88, 0.52, ENAMEL)
    cylinder("pylon beacon", (0, 13.84, 0), 0.52, 0.55, AMBER)
    cylinder("pylon beacon cage", (0, 14.21, 0), 0.84, 0.16, EDGE)
    # An occupied control hut and a maintenance winch give the waymark a
    # grounded service function, rather than an isolated thin tower.
    box("sensor hut hull", (2.15, 1.73, 1.15), (3.05, 3.15, 2.85), STEEL, 0.29)
    box("sensor hut frost roof", (2.15, 3.40, 1.15), (3.45, 0.24, 3.16), SNOW, 0.11)
    box("sensor hut warm control window", (2.15, 2.16, -0.35), (1.68, 0.78, 0.10), AMBER, 0.08)
    box("sensor hut window frame", (2.15, 2.16, -0.41), (1.94, 1.02, 0.06), EDGE)
    box("winch housing", (-2.46, 0.91, 0.63), (2.55, 1.64, 2.54), ENAMEL, 0.20)
    cylinder("coiled utility cable", (-2.47, 1.82, 0.63), 0.73, 0.30, DECK)
    cylinder("winch orange hub", (-2.47, 2.01, 0.63), 0.23, 0.11, AMBER)
    for z in (-1.25, 1.12):
        beam("hut support", (2.2, 0.0, z), (2.2, 3.56, z), 0.15, EDGE)
    for x in (-3.5, 3.5):
        box("route bumper", (x, 0.56, -2.65), (0.54, 1.0, 0.45), ENAMEL, 0.08)
        box("bumper cap", (x, 1.15, -2.65), (0.67, 0.18, 0.55), AMBER)


def sampler():
    foundation(12.5, 9.7, "frontier sampler")
    # A big canted shield distinguishes this frontier machine from the hub.
    box("containment tank", (-2.2, 2.4, 1.1), (5.5, 3.55, 5.5), STEEL, 0.58)
    box("tank snow crown", (-2.2, 4.37, 1.1), (5.9, 0.23, 5.8), SNOW, 0.17)
    for x in (-4.55, -1.7, 0.2):
        box("tank articulated rib", (x, 2.5, -1.68), (0.21, 3.6, 0.2), EDGE, 0.05)
    box("sealed specimen window", (-2.2, 2.6, -1.77), (3.65, 1.33, 0.07), MINT, 0.12)
    box("thick observation frame", (-2.2, 2.6, -1.84), (4.0, 1.64, 0.10), ENAMEL, 0.08)
    # Gantry and down-reaching claw tell the sampling story in silhouette.
    for z in (-3.2, 3.15):
        beam("sampler tall gantry", (2.65, 0.0, z), (2.65, 9.4, z), 0.36, EDGE)
    beam("sampler gantry top", (2.65, 9.4, -3.2), (2.65, 9.4, 3.15), 0.32, ENAMEL)
    beam("reach arm", (2.65, 9.2, -0.1), (5.45, 7.7, -0.1), 0.43, STEEL)
    beam("claw boom", (5.45, 7.7, -0.1), (5.2, 2.1, -0.1), 0.27, ENAMEL)
    for z in (-0.85, 0.70):
        beam("sample claw", (5.2, 2.1, -0.1), (5.8, 0.55, z), 0.18, EDGE)
    cylinder("specimen light", (5.1, 3.3, -0.1), 0.58, 0.45, MINT)
    box("sealed assay bench", (2.82, 1.12, 1.78), (4.1, 2.06, 2.68), ENAMEL, 0.24)
    box("assay glass tray", (2.82, 2.24, 1.78), (3.70, 0.13, 2.32), GLASS, 0.06)
    for x in (1.55, 2.82, 4.10):
        box("assay phosphor", (x, 2.33, 1.78), (0.55, 0.05, 1.40), MINT)
    box("folded insulated canopy", (2.85, 5.03, 2.38), (4.4, 0.25, 2.1), CANVAS, 0.12)
    for x in (0.95, 4.68):
        beam("canopy bearer", (x, 2.15, 2.9), (x, 5.02, 2.9), 0.14, EDGE)
    # Uneven protected culture vessels, not a row of repeated stalks.
    for i, (x, z, h) in enumerate(((1.1,-3.5,1.9), (3.7,-3.7,2.6), (-0.5,-3.7,1.3))):
        cylinder(f"culture well {i}", (x, 0.42, z), 0.62, 0.54, RUST, 9)
        beam(f"culture branch {i}", (x, 0.55, z), (x + 0.2*i-0.2, h, z+0.2), 0.15, MINT)
        cylinder(f"culture fruit {i}", (x + 0.2*i-0.2, h, z+0.2), 0.43+0.08*i, 0.28, MINT, 7)
    rail("sampler route handrail", -5.6, 0.45, -4.56)


OUT.mkdir(parents=True, exist_ok=True)
for name, build in (("hub", hub), ("crawler", crawler), ("pylon", pylon), ("sampler", sampler)):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    build()
    # A family is instanced several times along the trail. Collapse the many
    # authored details to one draw primitive per material before export.
    for obj in list(bpy.context.scene.objects):
        bpy.context.view_layer.objects.active = obj
        for modifier in list(obj.modifiers):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
    for mat in (STEEL, EDGE, DECK, ENAMEL, RUST, CANVAS, GLASS, AMBER, MINT, SNOW):
        same = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.materials[0] == mat]
        if not same:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for obj in same:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = same[0]
        bpy.ops.object.join()
        same[0].name = f"{name} / {mat.name}"
    path = OUT / f"thaw_transect_{name}.glb"
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_image_format="AUTO")
    triangles = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"Wrote {path} with {triangles} faces")
