"""Rebuild the historical 2026-09-26 scientist shell pass for review.

The current rigged scientist assets are built by build_scientist_rigs.py.
This script writes to those same GLB paths, so running it replaces the current
assets with the older, unrigged presentation until they are rebuilt.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_scientist_meshes.py

The shells hold the helmet, visor, torso, and equipment. The viewer attaches
moving arms, legs, and an action tool. All geometry and materials are authored
here, with no external model or image dependency. Authored coordinates use Y
up and negative Z forward; Blender's glTF export maps that front to positive
Z in the viewer's local actor frame.
"""

from pathlib import Path
import math

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer" / "assets" / "mesh"
OUT.mkdir(parents=True, exist_ok=True)


def point(p):
    return (p[0], p[2], p[1])


def mat(name, rgb, metallic=0.0, roughness=0.67, emission=0.0):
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


SHELL = mat("porcelain pressure shell", (0.70, 0.82, 0.83), 0.12)
SHELL_LIT = mat("worn shell edge", (0.89, 0.91, 0.83), 0.08)
SHADOW = mat("graphite pressure seal", (0.055, 0.11, 0.15), 0.18)
STEEL = mat("blue tool steel", (0.23, 0.35, 0.41), 0.52)
GLASS = mat("smoked visor", (0.035, 0.15, 0.22), 0.30, 0.20)
VISOR_EDGE = mat("visor reflection", (0.43, 0.81, 0.91), 0.34, 0.16)
AMBER = mat("surveyor amber", (0.96, 0.54, 0.11), 0.24)
AMBER_LIGHT = mat("surveyor lamp", (1.0, 0.63, 0.15), emission=3.0)
CORAL = mat("engineer coral", (0.88, 0.27, 0.30), 0.22)
CORAL_LIGHT = mat("engineer lamp", (1.0, 0.23, 0.20), emission=2.7)
TEAL = mat("biologist teal", (0.11, 0.64, 0.53), 0.18)
TEAL_LIGHT = mat("biologist lamp", (0.12, 0.94, 0.74), emission=2.8)


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def assign(obj, name, material):
    obj.name = name
    obj.data.materials.append(material)
    return obj


def box(name, at, size, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=point(at))
    obj = bpy.context.object
    obj.dimensions = point(size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign(obj, name, material)
    if bevel:
        mod = obj.modifiers.new("soft machined edge", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


def orb(name, at, size, material, segments=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=8, location=point(at))
    obj = bpy.context.object
    obj.scale = point(size)
    return assign(obj, name, material)


def cylinder(name, a, b, radius, material, vertices=10):
    p, q = Vector(point(a)), Vector(point(b))
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=(q - p).length,
        location=(p + q) * 0.5,
    )
    obj = bpy.context.object
    obj.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler()
    return assign(obj, name, material)


def ring(name, at, major, minor, material):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor,
        major_segments=16, minor_segments=6, location=point(at),
    )
    obj = bpy.context.object
    obj.rotation_euler.x = math.pi / 2
    return assign(obj, name, material)


def wedge(name, vertices, material):
    """A thick six-vertex wedge for a visible equipment silhouette."""
    verts = [point(v) for v in vertices]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
             (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return assign(obj, name, material)


def common(role_color):
    # A tapered pressure vest, recessed waist, and bright frame read as a
    # worn human suit even when the visor is only a few pixels high.
    wedge("tapered pressure vest", [
        (-0.93, 3.14, -0.69), (0.93, 3.14, -0.69),
        (1.43, 6.81, -0.85), (-1.43, 6.81, -0.85),
        (-0.93, 3.14, 0.77), (0.93, 3.14, 0.77),
        (1.43, 6.81, 0.92), (-1.43, 6.81, 0.92),
    ], role_color)
    wedge("recessed chest panel", [
        (-0.98, 4.45, -0.90), (0.98, 4.45, -0.90),
        (1.19, 6.41, -0.98), (-1.19, 6.41, -0.98),
        (-0.98, 4.45, -0.76), (0.98, 4.45, -0.76),
        (1.19, 6.41, -0.82), (-1.19, 6.41, -0.82),
    ], role_color)
    box("upper chest harness", (0, 6.23, -0.99), (2.43, 0.43, 0.31), STEEL, 0.12)
    box("sternum plate", (0, 5.16, -1.05), (1.02, 1.43, 0.23), SHELL_LIT, 0.17)
    box("vented waist joint", (0, 3.35, -0.13), (1.77, 0.72, 1.28), SHADOW, 0.16)
    cylinder("helmet seal", (0, 7.20, 0), (0, 7.65, 0), 1.48, SHADOW, 12)
    ring("pressure collar edge", (0, 7.50, 0), 1.46, 0.13, STEEL)
    box("waist utility ring", (0, 3.08, 0), (2.36, 0.42, 1.73), SHADOW, 0.12)
    for side in (-1, 1):
        orb(f"shoulder joint {side}", (side * 1.55, 6.18, 0),
            (0.62, 0.61, 0.69), SHADOW)
        wedge(f"rib shield {side}", [
            (side * 0.85, 4.09, -0.95), (side * 1.25, 4.09, -0.95),
            (side * 1.42, 5.72, -1.02), (side * 0.82, 5.72, -1.02),
            (side * 0.85, 4.09, -0.79), (side * 1.25, 4.09, -0.79),
            (side * 1.42, 5.72, -0.85), (side * 0.82, 5.72, -0.85),
        ], STEEL)
        box(f"belt clasp {side}", (side * 0.91, 3.17, -0.80),
            (0.54, 0.38, 0.23), STEEL, 0.06)
        cylinder(f"lumbar roll {side}",
                 (side * 0.58, 3.73, 0.79), (side * 0.58, 4.70, 0.82),
                 0.31, SHADOW, 8)


def humanize():
    """Lengthen the legs' space and reduce the shell's head and torso mass.

    This transforms the authored pieces before their material groups are
    joined. Broad role equipment keeps its width for the map silhouette.
    """
    bpy.context.view_layer.update()
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            continue
        name = obj.name.lower()
        if any(key in name for key in (
            "pack", "antenna", "specimen", "shoulder guard", "shoulder sail",
            "winch", "vessel", "hose", "mapper",
        )):
            width = 0.96
        elif any(key in name for key in (
            "helmet", "visor", "brow", "faceplate", "respirator", "headlamp",
            "hood crown",
        )):
            width = 0.68
        else:
            width = 0.83
        world = obj.matrix_world.copy()
        for vertex in obj.data.vertices:
            p = world @ vertex.co
            y = p.z
            if y < 3.2:
                p.z = y * 1.40
            elif y < 7.3:
                p.z = 4.48 + (y - 3.2) * 0.76
            else:
                p.z = 7.596 + (y - 7.3) * 0.75
            p.x *= width
            p.y *= width
            vertex.co = p
        obj.matrix_world.identity()
        obj.data.update()


def surveyor():
    """S0: narrow field coat, panoramic visor, offset sensor mast."""
    common(AMBER)
    orb("surveyor helmet", (0, 8.53, 0), (1.22, 1.19, 1.09), AMBER, 12)
    box("wide panoramic visor", (0, 8.57, -1.25), (2.76, 0.94, 0.42), GLASS, 0.23)
    box("visor reflection", (-0.46, 8.82, -1.51), (1.20, 0.12, 0.07), VISOR_EDGE, 0.05)
    box("amber brow visor", (0, 9.25, -1.30), (2.78, 0.35, 0.62), AMBER, 0.12)
    box("forehead lamp", (0, 9.40, -1.67), (0.70, 0.27, 0.13), AMBER_LIGHT, 0.08)
    box("field mapper pack", (0, 5.18, 1.39), (2.23, 3.16, 1.17), STEEL, 0.25)
    box("map pack luminous border", (0, 5.31, 2.06), (1.57, 2.18, 0.14), AMBER, 0.08)
    box("map pack dark face", (0, 5.31, 2.16), (1.32, 1.86, 0.08), SHADOW, 0.06)
    # The single offset mast and folded survey wing make S0 identifiable
    # from front or rear without a forest of thin antenna pixels.
    cylinder("offset surveying mast", (-0.89, 6.16, 1.69),
             (-0.99, 10.53, 1.81), 0.13, SHADOW, 8)
    orb("amber mast tip", (-0.99, 10.53, 1.81), (0.29, 0.25, 0.29), AMBER_LIGHT)
    wedge("folded survey wing", [
        (0.85, 6.35, 1.80), (3.38, 7.25, 1.79),
        (3.20, 7.61, 1.89), (0.85, 7.12, 1.81),
        (0.85, 6.35, 2.06), (3.38, 7.25, 2.06),
        (3.20, 7.61, 2.14), (0.85, 7.12, 2.06),
    ], AMBER)
    for side in (-1, 1):
        box(f"amber shoulder panel {side}", (side * 1.55, 6.49, -0.18),
            (0.72, 0.46, 0.91), AMBER, 0.10)
        box(f"survey leg strap {side}", (side * 0.83, 3.05, -0.86),
            (0.51, 0.35, 0.21), AMBER, 0.05)
    box("map display rim", (0, 5.00, -1.19), (1.58, 0.94, 0.20), AMBER, 0.08)
    box("map display", (0, 5.00, -1.30), (1.34, 0.70, 0.06), AMBER_LIGHT, 0.05)


def engineer():
    """S1: low domed hardhat, asymmetrical armor, industrial pack."""
    common(CORAL)
    orb("engineer helmet", (0, 8.38, 0), (1.28, 1.10, 1.17), CORAL, 12)
    orb("single dark faceplate", (0, 8.46, -1.32), (1.12, 0.67, 0.35), GLASS)
    box("engineer visor glint", (0.26, 8.66, -1.57), (0.74, 0.10, 0.05), VISOR_EDGE, 0.05)
    ring("engineer helmet guard", (0, 8.96, 0), 1.20, 0.16, CORAL)
    cylinder("headlamp cage", (-0.85, 9.32, -1.00),
             (-0.85, 9.32, -1.52), 0.30, STEEL)
    orb("headlamp", (-0.85, 9.32, -1.57), (0.25, 0.25, 0.11), CORAL_LIGHT)
    box("broad rear power pack", (0, 5.10, 1.51), (2.70, 3.71, 1.42), SHADOW, 0.25)
    box("red pack cover", (0, 5.50, 2.25), (2.22, 2.50, 0.22), CORAL, 0.13)
    for row in range(3):
        box(f"pack exhaust vent {row}", (0, 4.47 + row * 0.57, 2.39),
            (1.36, 0.18, 0.07), STEEL, 0.04)
    box("engineer breast plate", (0, 5.53, -1.18), (2.25, 0.57, 0.20), CORAL, 0.10)
    for side in (-1, 1):
        box(f"heavy shoulder guard {side}", (side * 1.80, 6.40, 0.06),
            (1.17, 0.86, 1.65), CORAL, 0.20)
        box(f"shoulder guard steel ridge {side}", (side * 1.79, 6.82, -0.12),
            (0.89, 0.12, 1.27), SHELL_LIT, 0.05)
        cylinder(f"pressure hose {side}", (side * 1.2, 6.58, 1.00),
                 (side * 1.67, 4.35, 1.95), 0.18, SHADOW)
    cylinder("side winch drum", (2.03, 4.84, 1.22), (3.05, 4.84, 1.22),
             0.93, STEEL, 12)
    cylinder("side winch outer axle", (2.90, 4.84, 1.22),
             (3.20, 4.84, 1.22), 0.40, CORAL, 10)
    box("winch marker", (3.23, 4.84, 1.22), (0.12, 0.78, 0.31),
        CORAL_LIGHT, 0.05)


def biologist():
    """S2: tall hood, beak respirator, crescent specimen rack."""
    common(TEAL)
    orb("biologist high helmet", (0, 8.76, 0.04), (1.11, 1.36, 1.05), TEAL, 12)
    wedge("beaked respirator", [
        (-0.86, 8.60, -1.02), (0.86, 8.60, -1.02),
        (0.48, 7.85, -2.15), (-0.48, 7.85, -2.15),
        (-0.86, 8.60, -0.68), (0.86, 8.60, -0.68),
        (0.48, 7.85, -1.80), (-0.48, 7.85, -1.80),
    ], GLASS)
    box("vertical visor slit", (0, 9.04, -1.22), (0.60, 1.15, 0.18), TEAL_LIGHT, 0.10)
    box("visored hood brow", (0, 9.69, -0.83), (1.61, 0.22, 0.78), TEAL, 0.08)
    cylinder("hood crown", (0, 9.85, 0.08), (0, 10.88, 0.24),
             0.55, TEAL, 8)
    box("thin specimen rack", (0, 4.85, 1.38), (1.94, 3.45, 0.79), STEEL, 0.16)
    box("rack teal spine", (0, 5.18, 1.83), (0.41, 2.42, 0.14), TEAL, 0.07)
    box("biologist chest harness", (0, 5.57, -1.18), (2.03, 0.37, 0.16), TEAL, 0.07)
    for side in (-1, 1):
        cylinder(f"specimen vessel {side}", (side * 1.20, 4.65, 1.72),
                 (side * 1.20, 6.55, 1.72), 0.49, TEAL, 12)
        orb(f"glowing specimen cap {side}", (side * 1.20, 6.55, 1.72),
            (0.50, 0.22, 0.50), TEAL_LIGHT)
        wedge(f"shoulder sail {side}", [
            (side * 1.34, 6.42, 0.32), (side * 2.43, 7.61, 0.62),
            (side * 2.18, 5.81, 0.49), (side * 1.39, 5.91, 0.32),
            (side * 1.34, 6.42, 0.59), (side * 2.43, 7.61, 0.89),
            (side * 2.18, 5.81, 0.76), (side * 1.39, 5.91, 0.59),
        ], TEAL)
        box(f"specimen rank light {side}", (side * 1.20, 5.35, 2.12),
            (0.22, 0.52, 0.11), TEAL_LIGHT, 0.06)


def export(name):
    # Joining by material keeps the WebGL2 draw-call count small while the
    # actor's moving limbs remain independent viewer entities.
    groups = {}
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            groups.setdefault(obj.data.materials[0].name, []).append(obj)
    for objects in groups.values():
        bpy.ops.object.select_all(action="DESELECT")
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        if len(objects) > 1:
            bpy.ops.object.join()
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=str(OUT / f"thaw_scientist_{name}.glb"),
        export_format="GLB", use_selection=True, export_apply=True,
        export_materials="EXPORT",
    )
    print(f"Exported {name}: {len(groups)} material meshes")


for name, build in (("surveyor", surveyor), ("engineer", engineer),
                    ("biologist", biologist)):
    clear()
    build()
    humanize()
    export(name)


def preview():
    """Render the exported meshes in one frame for silhouette review."""
    clear()
    for x, name in ((-8, "surveyor"), (0, "engineer"), (8, "biologist")):
        before = set(bpy.context.scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(OUT / f"thaw_scientist_{name}.glb"))
        imported = [o for o in bpy.context.scene.objects if o not in before]
        roots = [o for o in imported if o.parent is None]
        for root in roots:
            root.location.x += x
        for side in (-1, 1):
            cylinder(f"preview {name} arm {side}",
                     (x + side * 1.35, 6.78, 0),
                     (x + side * 1.43, 3.82, 0), 0.34, SHELL)
            orb(f"preview {name} glove {side}",
                (x + side * 1.43, 3.72, 0), (0.40, 0.36, 0.42), SHADOW)
            cylinder(f"preview {name} leg {side}",
                     (x + side * 0.66, 4.30, 0),
                     (x + side * 0.66, 0.80, 0), 0.37, SHELL)
            box(f"preview {name} boot {side}",
                (x + side * 0.66, 0.46, -0.27),
                (0.83, 0.60, 1.19), SHADOW, 0.05)
    floor = mat("preview ice", (0.19, 0.27, 0.32), 0.16)
    box("floor", (0, -0.36, 0), (29, 0.7, 16), floor)
    bpy.ops.object.light_add(type="AREA", location=(1, -13, 24))
    light = bpy.context.object
    light.data.energy = 3600
    light.data.shape = "DISK"
    light.data.size = 15
    bpy.ops.object.camera_add(location=(18, -29, 21))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0, 0, 5)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 31
    bpy.context.scene.camera = camera
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.world.color = (0.26, 0.35, 0.42)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(ROOT / "docs" / "reboot" / "art_shots" / "thaw_scientists_preview.png")
    bpy.ops.render.render(write_still=True)


preview()
