"""Build role-cut pressure suits from the 2022 CC0 Quaternius astronaut.

Pass a local copy of the pinned Poly Pizza GLB after checking its SHA-256:

  curl -L --fail https://static.poly.pizza/0076345b-bbea-42d5-931c-4a5ad2050b18.glb -o /tmp/thaw-astronaut.glb
  blender -b --python tools/viewer/build_scientist_role_cuts.py -- /tmp/thaw-astronaut.glb

Source and license evidence are in thaw-viewer/assets/LICENSES.md. The pack
is reshaped into three role cuts with broad fitted color panels. Five selected
source clips and the armature remain for replay-tick animation in the viewer.
"""

from pathlib import Path
import hashlib
import json
import struct
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer" / "assets" / "mesh"
SOURCE_SHA256 = "c825fb5dc0f3c2875f8c298938c35df79e884c8117d9ff62a6b213d783957758"
SOURCE = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else None
if SOURCE is None or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
    raise SystemExit("pass the pinned CC0 astronaut GLB with the expected SHA-256")


def material(name, color, metallic=0.0, roughness=0.62):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def srgb_to_linear(value):
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def srgb_color(rgb):
    return tuple(srgb_to_linear(channel / 255.0) for channel in rgb)


def mix(rgb, other, amount):
    return tuple(round(a * (1 - amount) + b * amount) for a, b in zip(rgb, other))


def box(name, pos, dims, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("rounded machined edge", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("weighted normals", "WEIGHTED_NORMAL")
    return obj


def cylinder(name, a, b, radius, mat, vertices=12):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=(b - a).length,
        location=(a + b) * 0.5,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    return obj


def dome(name, pos, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=10, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def attach(obj, armature):
    # Keep equipment fixed to the armature root. These compact packs overlap
    # the back plate through all selected clips, avoiding a separate skin.
    world = obj.matrix_world.copy()
    obj.parent = armature
    obj.matrix_world = world


def reshape_suit(role):
    """Change the skinned shell's cut without moving its armature or clips."""
    widths = {
        "surveyor": (0.88, 0.87, 0.94, 0.95),
        "engineer": (1.38, 1.17, 1.15, 1.16),
        "biologist": (1.07, 1.10, 1.03, 1.06),
    }
    torso, helmet, legs, feet = widths[role]
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith("SpaceSuit_"):
            continue
        inverse = obj.matrix_world.inverted()
        for vertex in obj.data.vertices:
            p = obj.matrix_world @ vertex.co
            if obj.name == "SpaceSuit_Body":
                # The source Body mesh includes both arms. Widen only the
                # central pressure shell, tapering to unchanged arm joints.
                center = max(0.0, min(1.0, (0.65 - abs(p.x)) / 0.37))
                chest = max(0.0, min(1.0, (p.z - 1.05) / 0.28))
                p.x *= 1.0 + (torso - 1.0) * center * chest
                if role == "engineer" and chest > 0.7 and abs(p.x) < 0.38:
                    p.y *= 1.08
            elif obj.name == "SpaceSuit_Head":
                p.x *= helmet
                if role == "surveyor":
                    p.z = 1.61 + (p.z - 1.61) * 1.07
                elif role == "engineer":
                    p.z = 1.61 + (p.z - 1.61) * 0.95
            elif obj.name == "SpaceSuit_Legs":
                side = -1.0 if p.x < 0 else 1.0
                p.x = side * 0.11 + (p.x - side * 0.11) * legs
            elif obj.name == "SpaceSuit_Feet":
                side = -1.0 if p.x < 0 else 1.0
                p.x = side * 0.11 + (p.x - side * 0.11) * feet
            vertex.co = inverse @ p
        obj.data.update()


def fitted_panel(source, armature, name, selection, mat, lift=0.018, splay=0.0):
    """Copy a large source-suit surface with its skin weights intact."""
    chosen = [polygon for polygon in source.data.polygons
              if selection(source.matrix_world @ polygon.center)]
    if not chosen:
        raise RuntimeError(f"empty fitted panel: {name}")
    indices = sorted({index for polygon in chosen for index in polygon.vertices})
    remap = {old: new for new, old in enumerate(indices)}
    offset = lift / 100.0  # The pinned source uses a 100x armature transform.
    inverse = source.matrix_world.inverted()
    vertices = []
    for old in indices:
        vertex = source.data.vertices[old]
        p = source.matrix_world @ vertex.co
        if splay and abs(p.x) > 0.30:
            p.x += (1 if p.x > 0 else -1) * splay * min(1.0, (abs(p.x) - 0.30) / 0.30)
        vertices.append(inverse @ p + vertex.normal * offset)
    faces = [tuple(remap[index] for index in polygon.vertices)
             for polygon in chosen]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = source.parent
    obj.matrix_world = source.matrix_world.copy()
    for group in source.vertex_groups:
        obj.vertex_groups.new(name=group.name)
    for old, new in remap.items():
        for weight in source.data.vertices[old].groups:
            obj.vertex_groups[weight.group].add([new], weight.weight, "REPLACE")
    modifier = obj.modifiers.new("fitted skin", "ARMATURE")
    modifier.object = armature
    return obj


def role_panels(role, armature, bright, pale, deep):
    body = bpy.data.objects["SpaceSuit_Body"]
    legs = bpy.data.objects["SpaceSuit_Legs"]
    if role == "surveyor":
        fitted_panel(body, armature, "survey high-visibility chest",
                     lambda p: abs(p.x) < 0.36 and p.y < -0.055
                     and 1.16 < p.z < 1.54, bright)
        fitted_panel(legs, armature, "survey thigh fronts",
                     lambda p: p.y < -0.065 and 0.48 < p.z < 0.98, pale)
    elif role == "engineer":
        fitted_panel(body, armature, "engineer armored yoke",
                     lambda p: p.y < 0.025 and 1.29 < p.z < 1.56
                     and abs(p.x) < 0.67, bright, 0.052, 0.075)
        fitted_panel(body, armature, "engineer forearm guards",
                     lambda p: abs(p.x) > 0.56 and p.y < -0.025
                     and 1.34 < p.z < 1.55, deep, 0.025)
    else:
        fitted_panel(body, armature, "biologist central sterile bib",
                     lambda p: abs(p.x) < 0.26 and p.y < -0.055
                     and 1.13 < p.z < 1.54, pale)
        fitted_panel(body, armature, "biologist shoulder growth guards",
                     lambda p: 0.30 < abs(p.x) < 0.65 and p.y < 0.015
                     and 1.30 < p.z < 1.57, bright, 0.032, 0.025)
        fitted_panel(legs, armature, "biologist shin panels",
                     lambda p: p.y < -0.055 and 0.34 < p.z < 0.69,
                     bright)


def equipment(role, armature, accent, pale, dark):
    objects = []
    if role == "surveyor":
        objects += [
            box("survey fitted map spine", (0, 0.28, 1.24),
                (0.33, 0.20, 0.43), dark, 0.08),
            box("survey luminous back panel", (0, 0.39, 1.27),
                (0.26, 0.07, 0.28), accent, 0.035),
            cylinder("survey short aerial",
                     (-0.13, 0.31, 1.46), (-0.23, 0.32, 1.89),
                     0.018, dark),
            dome("survey range receiver", (-0.23, 0.32, 1.89),
                 (0.075, 0.06, 0.055), pale),
        ]
    elif role == "engineer":
        objects += [
            box("engineer slab pack", (0, 0.28, 1.16),
                (0.49, 0.24, 0.42), dark, 0.10),
            box("engineer power spine", (0, 0.42, 1.16),
                (0.37, 0.065, 0.28), accent, 0.06),
        ]
    else:
        objects += [
            dome("biology integrated sample pod", (0, 0.29, 1.21),
                 (0.28, 0.20, 0.29), dark),
            dome("biology sterile pod shell", (0, 0.41, 1.23),
                 (0.23, 0.11, 0.23), pale),
            box("biology specimen window", (0, 0.52, 1.24),
                (0.20, 0.045, 0.17), accent, 0.04),
        ]
    for obj in objects:
        attach(obj, armature)


def canonicalize_dome_indices(path):
    """Make Blender's unordered sphere triangles byte-stable after export.

    The exporter emits the same oriented triangles for each opaque UV sphere
    on every run, but their order varies. Triangle order has no visual effect
    for these opaque dome materials. We sort complete triples, retaining each
    triangle's winding, and leave every other GLB byte unchanged.
    """
    glb = bytearray(path.read_bytes())
    assert glb[:4] == b"glTF" and glb[16:20] == b"JSON"
    json_length = struct.unpack_from("<I", glb, 12)[0]
    scene = json.loads(glb[20:20 + json_length])
    bin_header = 20 + json_length
    assert glb[bin_header + 4:bin_header + 8] == b"BIN\x00"
    bin_start = bin_header + 8
    domes = 0
    for mesh in scene["meshes"]:
        if not mesh.get("name", "").startswith("Sphere"):
            continue
        for primitive in mesh["primitives"]:
            assert primitive.get("mode", 4) == 4
            mat = scene["materials"][primitive["material"]]
            assert mat.get("alphaMode", "OPAQUE") == "OPAQUE"
            accessor = scene["accessors"][primitive["indices"]]
            assert accessor["type"] == "SCALAR" and accessor["componentType"] == 5123
            assert accessor["count"] % 3 == 0
            view = scene["bufferViews"][accessor["bufferView"]]
            assert "byteStride" not in view
            start = bin_start + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
            count = accessor["count"]
            indices = struct.unpack_from(f"<{count}H", glb, start)
            triangles = sorted(indices[i:i + 3] for i in range(0, count, 3))
            struct.pack_into(f"<{count}H", glb, start,
                             *(index for triangle in triangles for index in triangle))
            domes += 1
    if domes not in (0, 1, 2):
        raise RuntimeError(f"unexpected dome count: {domes}")
    path.write_bytes(glb)


ROLES = {
    # The same sRGB identity colors as thaw-viewer/src/palette.rs AGENTS_ART.
    "surveyor": (247, 228, 99),
    "engineer": (255, 111, 163),
    "biologist": (124, 240, 176),
}

# AGENTS_ART is the identity source. These channel factors compensate for the
# viewer's bright daylight so the rendered pressure panels read closer to the
# same lemon, rose, and mint used by the HUD and identity rings.
SCENE_LIGHT_GRADE = {
    "surveyor": (0.90, 0.80, 0.56),
    "engineer": (0.86, 0.54, 0.68),
    "biologist": (0.72, 0.89, 0.88),
}


for role, identity in ROLES.items():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action, do_unlink=True)
    for old_material in list(bpy.data.materials):
        bpy.data.materials.remove(old_material, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(SOURCE))
    used_clips = {
        "CharacterArmature|Idle_Neutral",
        "CharacterArmature|Walk",
        "CharacterArmature|Interact",
        "CharacterArmature|Punch_Right",
        "CharacterArmature|Wave",
    }
    for action in list(bpy.data.actions):
        if action.name not in used_clips:
            bpy.data.actions.remove(action, do_unlink=True)
    if {action.name for action in bpy.data.actions} != used_clips:
        raise RuntimeError("source clip names changed; inspect before exporting")
    armature = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    bright = tuple(channel * grade for channel, grade in
                   zip(srgb_color(identity), SCENE_LIGHT_GRADE[role]))
    # A muted panel beside each exact identity color holds a strong value
    # break after the viewer's bright snowfield lighting and tone mapping.
    pale = srgb_color(mix(identity, (36, 52, 52), 0.52))
    deep = srgb_color(mix(identity, (20, 34, 36), 0.70))
    colors = {
        "SciFi_Light_Accent": bright,
        "SciFi_Light": pale,
        "SciFi_MainDark": srgb_color((17, 26, 29)),
        "SciFi_Main": deep,
        "Grey": srgb_color((20, 28, 31)),
    }
    for name, rgb in colors.items():
        m = bpy.data.materials.get(name)
        if m is not None:
            m.diffuse_color = (*rgb, 1)
            m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*rgb, 1)
    reshape_suit(role)
    accent_material = material(role + " identity panel", bright, roughness=0.56)
    pale_material = material(role + " muted pressure panel", pale, roughness=0.66)
    deep_material = material(role + " shadow panel", deep, roughness=0.69)
    dark_material = material(role + " sealed steel", srgb_color((43, 57, 59)),
                             metallic=0.18)
    role_panels(role, armature, accent_material, pale_material, deep_material)
    equipment(role, armature, accent_material, pale_material, dark_material)
    bpy.ops.object.select_all(action="DESELECT")
    armature.select_set(True)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and (
            obj.name.startswith("SpaceSuit_") or obj.parent == armature
        ):
            obj.select_set(True)
    bpy.context.view_layer.objects.active = armature
    path = OUT / f"thaw_scientist_{role}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_animations=True, export_materials="EXPORT",
    )
    canonicalize_dome_indices(path)
    print("Exported", role, path.stat().st_size)
