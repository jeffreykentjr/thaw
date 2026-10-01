"""Author a continuous, skinned pressure garment on the pinned CC0 astronaut.

This bounded S1 visual prototype replaces the segmented source body with a
continuous jacket and sleeves, and repaints the source's valid skinned legs.
The original skeleton, helmet, fingers, boots, and five viewer animation clips
remain. Construction happens
in world metres; skin weights are projected from the source surface before
conversion back to the source armature's coordinates.

  blender -b -t 4 --python tools/viewer/build_scientist_hero.py -- /tmp/thaw-astronaut.glb
"""

from pathlib import Path
import hashlib
import math
import sys

import bpy
from mathutils import Quaternion, Vector
from mathutils.kdtree import KDTree


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer/assets/mesh"
SOURCE_SHA256 = "c825fb5dc0f3c2875f8c298938c35df79e884c8117d9ff62a6b213d783957758"
SOURCE = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else None
if SOURCE is None or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
    raise SystemExit("pass the pinned 2022 CC0 astronaut GLB")


def material(name, rgb, roughness=0.78, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metallic
    return mat


def painted_material(name):
    mat = material(name, (1, 1, 1))
    node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    node.layer_name = "SuitColor"
    mat.node_tree.links.new(node.outputs["Color"],
                            mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def solid(name, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def ellipse_z(rings, sides=24):
    """rings: (height, x center, y center, x radius, y radius)."""
    vertices = []
    for z, cx, cy, rx, ry in rings:
        for k in range(sides):
            angle = math.tau * k / sides
            vertices.append((cx + rx * math.cos(angle),
                             cy + ry * math.sin(angle), z))
    faces = []
    for i in range(len(rings) - 1):
        for k in range(sides):
            n = (k + 1) % sides
            faces.append((i * sides + k, i * sides + n,
                          (i + 1) * sides + n, (i + 1) * sides + k))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(rings) - 1) * sides + k for k in range(sides)))
    return vertices, faces


def ellipse_x(rings, side, sides=20):
    """rings: (absolute x, y center, z center, y radius, z radius)."""
    vertices = []
    for x, cy, cz, ry, rz in rings:
        for k in range(sides):
            angle = math.tau * k / sides
            vertices.append((side * x, cy + ry * math.cos(angle),
                             cz + rz * math.sin(angle)))
    faces = []
    for i in range(len(rings) - 1):
        for k in range(sides):
            n = (k + 1) % sides
            quad = (i * sides + k, i * sides + n,
                    (i + 1) * sides + n, (i + 1) * sides + k)
            faces.append(quad if side > 0 else tuple(reversed(quad)))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(rings) - 1) * sides + k for k in range(sides)))
    return vertices, faces


def joined_solids(name, parts):
    vertices, faces = [], []
    for new_vertices, new_faces in parts:
        offset = len(vertices)
        vertices.extend(new_vertices)
        faces.extend(tuple(index + offset for index in face) for face in new_faces)
    return solid(name, vertices, faces)


def front_plate(name, outline, body_rings, stand_off):
    """A shallow curved x/z shell that hugs the skinned torso front."""
    def front_y(x, z):
        lower, upper = body_rings[0], body_rings[-1]
        for a, b in zip(body_rings, body_rings[1:]):
            if a[0] <= z <= b[0]:
                lower, upper = a, b
                break
        t = max(0, min(1, (z - lower[0]) / (upper[0] - lower[0])))
        cy = lower[2] * (1 - t) + upper[2] * t
        rx = lower[3] * (1 - t) + upper[3] * t
        ry = lower[4] * (1 - t) + upper[4] * t
        return cy - ry * math.sqrt(max(.02, 1 - (x / rx) ** 2))
    front = [(x, front_y(x, z) - stand_off, z) for x, z in outline]
    back = [(x, front_y(x, z) + .005, z) for x, z in outline]
    n = len(outline)
    cx = sum(x for x, _z in outline) / n
    cz = sum(z for _x, z in outline) / n
    front_center = (cx, front_y(cx, cz) - stand_off, cz)
    # A perimeter-only ngon lies behind the convex torso at its center even
    # when its edge vertices stand off. The center fan follows the garment's
    # actual curvature and prevents a hollow-looking instrument panel.
    faces = [(2 * n, i, (i + 1) % n) for i in range(n)]
    faces.append(tuple(reversed(range(n, 2 * n))))
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n)
              for i in range(n)]
    return solid(name, front + back + [front_center], faces)


def field_box(name, center, size, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        mod = obj.modifiers.new("machined soft edge", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        apply_modifier(obj, mod.name)
    return obj


def apply_modifier(obj, name):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=name)


def skin_cache(donor):
    world = donor.matrix_world
    tree = KDTree(len(donor.data.vertices))
    names = {group.index: group.name for group in donor.vertex_groups}
    weights = []
    for vertex in donor.data.vertices:
        tree.insert(world @ vertex.co, vertex.index)
        weights.append({names[group.group]: group.weight for group in vertex.groups})
    tree.balance()
    return tree, weights


def transferred_weights(tree, donor_weights, position):
    out = {}
    for _point, index, distance in tree.find_n(position, 12):
        influence = 1 / (distance * distance + .00035)
        for bone, weight in donor_weights[index].items():
            out[bone] = out.get(bone, 0) + influence * weight
    ranked = sorted(out.items(), key=lambda item: -item[1])[:4]
    total = sum(weight for _, weight in ranked)
    return {bone: weight / total for bone, weight in ranked}


def bind(obj, donor, rig, donor_cache, colors, choose_color,
         paint_color=None):
    tree, source_weights = donor_cache
    world_positions = [vertex.co.copy() for vertex in obj.data.vertices]
    weights = [transferred_weights(tree, source_weights, p)
               for p in world_positions]
    for mat in colors:
        obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.material_index = choose_color(poly.center)
        poly.use_smooth = True
    if paint_color is not None:
        layer = obj.data.color_attributes.new(name="SuitColor", type="BYTE_COLOR",
                                              domain="CORNER")
        for loop in obj.data.loops:
            rgb = paint_color(world_positions[loop.vertex_index])
            layer.data[loop.index].color = (*rgb, 1)
    inverse = donor.matrix_world.inverted()
    for vertex, world_position in zip(obj.data.vertices, world_positions):
        vertex.co = inverse @ world_position
    groups = {}
    for index, influences in enumerate(weights):
        for bone, amount in influences.items():
            if bone not in groups:
                groups[bone] = obj.vertex_groups.new(name=bone)
            groups[bone].add([index], amount, "REPLACE")
    obj.parent = donor.parent
    obj.matrix_world = donor.matrix_world.copy()
    modifier = obj.modifiers.new("continuous pressure garment skin", "ARMATURE")
    modifier.object = rig


def bind_to_bone(obj, donor, rig, bone, materials):
    for mat in materials:
        obj.data.materials.append(mat)
    inverse = donor.matrix_world.inverted()
    for vertex in obj.data.vertices:
        vertex.co = inverse @ vertex.co
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    obj.parent = donor.parent
    obj.matrix_world = donor.matrix_world.copy()
    modifier = obj.modifiers.new(f"{bone} rigid field tool", "ARMATURE")
    modifier.object = rig


def make_hero(donor_body, donor_legs, rig):
    coral = material("S1 rose waxed canvas", (.52, .047, .17))
    warm = material("S1 warm ceramic pressure shell", (.46, .48, .39), .68, .08)
    graphite = material("S1 charcoal joint fabric", (.036, .045, .048))
    fabric = material("S1 deep slate pressure fabric", (.115, .145, .148))
    metal = material("S1 weathered alloy", (.10, .13, .13), .55, .30)
    painted = painted_material("S1 woven pressure garment colors")
    colors = [coral, warm, graphite, metal]
    def blend(a, b, amount):
        return tuple(x * (1 - amount) + y * amount for x, y in zip(a, b))
    def smoothstep(low, high, value):
        t = max(0., min(1., (value - low) / (high - low)))
        return t * t * (3 - 2 * t)
    # The visible body tapers sharply into the belt. The first cut's belly
    # and hip circumference became a single inflated cylinder in the camera.
    torso_rings = [
        (.86, 0, -.040, .145, .103),
        (.92, 0, -.040, .159, .112),
        (1.02, 0, -.037, .173, .118),
        (1.10, 0, -.025, .187, .126),
        (1.19, 0, -.030, .201, .135),
        (1.30, 0, -.032, .218, .143),
        (1.40, 0, -.035, .227, .139),
        (1.48, 0, -.035, .193, .115),
        (1.53, 0, -.035, .130, .095),
    ]
    torso = ellipse_z(torso_rings, 24)
    sleeves = []
    for side in (-1, 1):
        sleeves.append(ellipse_x([
            (.18, -.047, 1.428, .066, .070),
            (.23, -.050, 1.428, .070, .074),
            (.29, -.056, 1.43, .075, .078),
            (.35, -.059, 1.43, .072, .073),
            (.41, -.060, 1.43, .058, .060),
            (.46, -.062, 1.43, .058, .060),
            (.51, -.067, 1.43, .061, .061),
            (.57, -.072, 1.43, .056, .057),
        ], side))
    garment = joined_solids("S1 continuous field suit", [torso] + sleeves)
    mod = garment.modifiers.new("weld torso and moving sleeves", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = .005
    apply_modifier(garment, mod.name)
    mod = garment.modifiers.new("soft garment contours", "SMOOTH")
    mod.factor = .15
    mod.iterations = 2
    apply_modifier(garment, mod.name)
    mod = garment.modifiers.new("game garment topology", "DECIMATE")
    mod.ratio = .085
    apply_modifier(garment, mod.name)
    body_cache = skin_cache(donor_body)
    def body_color(p):
        x, y, z = p
        if .385 < abs(x) < .455 and z > 1.32:
            return 2
        if z < .97:
            return 2
        if abs(x) > .34:
            return 0 if y < -.042 else 1
        if z > 1.45:
            return 1
        if y < -.105 and abs(x) < .235 and z > 1.09:
            return 0
        if y > .13:
            return 3
        return 1
    def garment_paint(p):
        x, y, z = p
        color = fabric.diffuse_color[:3]
        collar = smoothstep(1.460, 1.50, z) * \
                 (1 - smoothstep(.12, .17, abs(x)))
        color = blend(color, warm.diffuse_color[:3], collar)
        sleeve = smoothstep(.28, .35, abs(x)) * \
                 (1 - smoothstep(.45, .51, abs(x))) * \
                 (1 - smoothstep(-.06, .06, y))
        color = blend(color, coral.diffuse_color[:3], sleeve)
        elbow = smoothstep(.39, .41, abs(x)) * \
                (1 - smoothstep(.445, .47, abs(x)))
        waist = 1 - smoothstep(.94, 1.02, z)
        color = blend(color, graphite.diffuse_color[:3], max(elbow, waist))
        return color
    bind(garment, donor_body, rig, body_cache, [painted],
         lambda _p: 0, garment_paint)
    # A shaped chest yoke and separate ceramic cap make a recognizable
    # engineered pressure garment at the ordinary follow-camera distance.
    back_yoke = front_plate("S1 chest yoke seal", [
        (-.139, 1.150), (.139, 1.150), (.182, 1.335),
        (.142, 1.443), (-.142, 1.443), (-.182, 1.335),
    ], torso_rings, .015)
    bind(back_yoke, donor_body, rig, body_cache, [graphite], lambda _p: 0)
    armor = front_plate("S1 vermilion chest armor", [
        (-.123, 1.166), (.123, 1.166), (.163, 1.335),
        (.128, 1.424), (-.128, 1.424), (-.163, 1.335),
    ], torso_rings, .023)
    bind(armor, donor_body, rig, body_cache, [coral], lambda _p: 0)
    harness = front_plate("S1 load-bearing harness strap", [
        (.056, 1.145), (.084, 1.145), (-.118, 1.423),
        (-.151, 1.423),
    ], torso_rings, .034)
    bind(harness, donor_body, rig, body_cache, [metal], lambda _p: 0)
    fastener = front_plate("S1 harness quick-release", [
        (-.032, 1.289), (.012, 1.289), (.022, 1.333),
        (-.023, 1.333),
    ], torso_rings, .044)
    bind(fastener, donor_body, rig, body_cache, [warm], lambda _p: 0)
    status_port = front_plate("S1 pressure status port", [
        (.091, 1.361), (.126, 1.361), (.126, 1.396),
        (.091, 1.396),
    ], torso_rings, .036)
    bind(status_port, donor_body, rig, body_cache, [metal], lambda _p: 0)
    for side in (-1, 1):
        cap = solid(f"S1 {side:+d} shoulder shell", *ellipse_x([
            (.228, -.053, 1.432, .066, .067),
            (.270, -.056, 1.432, .069, .070),
            (.337, -.059, 1.432, .068, .068),
            (.377, -.062, 1.432, .062, .062),
        ], side, 10))
        bind(cap, donor_body, rig, body_cache, [warm], lambda _p: 0)
        for face in cap.data.polygons:
            face.use_smooth = False
        glove = solid(f"S1 {side:+d} pressure gauntlet", *ellipse_x([
            (.545, -.074, 1.43, .067, .066),
            (.585, -.077, 1.43, .076, .071),
            (.657, -.079, 1.43, .069, .066),
            (.715, -.081, 1.43, .056, .055),
        ], side, 12))
        bind(glove, donor_body, rig, body_cache, [graphite], lambda _p: 0)
        cuff = solid(f"S1 {side:+d} gauntlet cuff", *ellipse_x([
            (.536, -.073, 1.43, .070, .070),
            (.562, -.074, 1.43, .073, .073),
        ], side, 12))
        bind(cuff, donor_body, rig, body_cache, [coral], lambda _p: 0)
    # Retain the source's valid animated leg mesh and unify its finish with
    # the new garment. Voxelizing these thin, open source panels reduced them
    # to near-zero-area slivers; Bevy correctly drew no visible trousers.
    def trouser_paint(p):
        x, y, z = p
        color = warm.diffuse_color[:3]
        front = 1 - smoothstep(-.04, .005, y)
        thigh = smoothstep(.59, .65, z)
        color = blend(color, coral.diffuse_color[:3], front * thigh)
        knee = smoothstep(.48, .51, z) * (1 - smoothstep(.57, .60, z))
        boot_seal = 1 - smoothstep(.29, .33, z)
        return blend(color, graphite.diffuse_color[:3], max(knee, boot_seal))
    donor_legs.data.materials.clear()
    donor_legs.data.materials.append(painted)
    for face in donor_legs.data.polygons:
        face.material_index = 0
        face.use_smooth = True
    leg_color = donor_legs.data.color_attributes.new(
        name="SuitColor", type="BYTE_COLOR", domain="CORNER")
    for loop in donor_legs.data.loops:
        point = donor_legs.matrix_world @ donor_legs.data.vertices[loop.vertex_index].co
        leg_color.data[loop.index].color = (*trouser_paint(point), 1)
    # A compact hard service module replaces the first cut's red egg-shaped
    # bag. These parts follow the chest as rigid equipment.
    pack_parts = [
        ("S1 hard life-support core", (0, .235, 1.265), (.315, .165, .370), .018, graphite),
        ("S1 rear access panel", (0, .328, 1.255), (.240, .024, .270), .006, coral),
        ("S1 top instrument rail", (0, .225, 1.465), (.300, .145, .052), .012, metal),
        ("S1 pack left latch", (-.174, .232, 1.230), (.038, .110, .240), .006, warm),
        ("S1 pack right latch", (.174, .232, 1.230), (.038, .110, .240), .006, warm),
    ]
    for name, center, size, bevel, finish in pack_parts:
        part = field_box(name, center, size, bevel)
        bind_to_bone(part, donor_body, rig, "Chest", [finish])
    # The engineer's handheld probe gives this role a tool silhouette at
    # 50-90 pixels. The whole probe follows the wrist, rather than receiving
    # mismatched nearest-surface weights along its shaft.
    probe = solid("S1 repair probe", *ellipse_z([
        (1.18, -.77, -.084, .018, .018),
        (1.23, -.77, -.084, .027, .027),
        (1.53, -.77, -.084, .027, .027),
        (1.56, -.77, -.084, .035, .035),
        (1.64, -.77, -.084, .035, .035),
        (1.68, -.77, -.084, .020, .020),
    ], 10))
    for face in probe.data.polygons:
        face.material_index = 1 if face.center.z > 1.54 else 0
    bind_to_bone(probe, donor_body, rig, "Wrist.R", [metal, coral])


def open_shoulders_in_clips():
    """Give the pressure suit arm clearance at play scale in each saved clip."""
    angles = {
        "Idle_Neutral": 28, "Walk": 30, "Interact": 23,
        "Punch_Right": 10, "Wave": 12,
    }
    for action in bpy.data.actions:
        clip = action.name.split("|")[-1]
        degrees = angles.get(clip)
        if degrees is None:
            continue
        rotation = Quaternion((1, 0, 0), math.radians(degrees))
        for bone in ("UpperArm.L", "UpperArm.R"):
            path = f'pose.bones["{bone}"].rotation_quaternion'
            for layer in action.layers:
                for strip in layer.strips:
                    for slot in action.slots:
                        bag = strip.channelbag(slot)
                        if bag is None:
                            continue
                        curves = {curve.array_index: curve for curve in bag.fcurves
                                  if curve.data_path == path}
                        if set(curves) != {0, 1, 2, 3}:
                            continue
                        points = [list(curves[index].keyframe_points)
                                  for index in range(4)]
                        frames = [[round(point.co.x, 5) for point in group]
                                  for group in points]
                        if any(frame_list != frames[0] for frame_list in frames[1:]):
                            raise RuntimeError(f"unequal quaternion keys in {clip} {bone}")
                        for keys in zip(*points):
                            source = Quaternion(tuple(key.co.y for key in keys))
                            target = rotation @ source
                            target.normalize()
                            for index, point in enumerate(keys):
                                offset = target[index] - point.co.y
                                point.co.y += offset
                                point.handle_left.y += offset
                                point.handle_right.y += offset
                        break


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
selected = {
    "CharacterArmature|Idle_Neutral", "CharacterArmature|Walk",
    "CharacterArmature|Interact", "CharacterArmature|Punch_Right",
    "CharacterArmature|Wave",
}
for action in list(bpy.data.actions):
    if action.name not in selected:
        bpy.data.actions.remove(action, do_unlink=True)
if {action.name for action in bpy.data.actions} != selected:
    raise RuntimeError("pinned source animation names changed")
open_shoulders_in_clips()
rig = bpy.data.objects["CharacterArmature"]
body = bpy.data.objects["SpaceSuit_Body"]
legs = bpy.data.objects["SpaceSuit_Legs"]
make_hero(body, legs, rig)
# The new garments cover the source body and legs. Keep the articulated
# fingertips past each cuff, and remove hidden source triangles to avoid
# drawing two complete people on top of each other.
import bmesh
mesh = bmesh.new()
mesh.from_mesh(body.data)
world = body.matrix_world
covered = [vertex for vertex in mesh.verts
           if abs((world @ vertex.co).x) < .70]
bmesh.ops.delete(mesh, geom=covered, context="VERTS")
mesh.to_mesh(body.data)
mesh.free()
# Retain source hands and fingertip weights as a dark pressure inner layer.
for name in ("SciFi_Light_Accent", "SciFi_Light", "SciFi_Main", "SciFi_MainDark"):
    mat = bpy.data.materials.get(name)
    if mat:
        color = (.036, .045, .048) if name in ("SciFi_Main", "SciFi_MainDark") else (.08, .10, .10)
        mat.diffuse_color = (*color, 1)
        mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)
# The head and boots need the same broad palette as the new garment. These
# source materials are shared, so give them independent new slots.
helmet = bpy.data.objects["SpaceSuit_Head"]
boots = bpy.data.objects["SpaceSuit_Feet"]
shell = material("S1 helmet and boot ceramic", (.46, .48, .39), .68, .08)
stripe = material("S1 helmet stripe and boots", (.52, .047, .17))
visor = material("S1 smoked glass", (.026, .050, .058), .28, .28)
boot = material("S1 insulated field boot", (.045, .060, .063), .75, .05)
for obj in (helmet, boots):
    for index in range(len(obj.data.materials)):
        old_name = obj.data.materials[index].name
        if old_name == "Grey":
            obj.data.materials[index] = visor
        elif old_name == "SciFi_Light_Accent":
            obj.data.materials[index] = stripe if obj == boots else shell
        else:
            obj.data.materials[index] = boot if obj == boots else stripe
blend = OUT / "thaw_scientist_engineer_hero.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
for obj in bpy.data.objects:
    if obj.type == "MESH" and (obj.name.startswith("SpaceSuit_") or
                               obj.name.startswith("S1 ")):
        obj.select_set(True)
bpy.context.view_layer.objects.active = rig
out = OUT / "thaw_scientist_engineer.glb"
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB",
                          use_selection=True, export_animations=True,
                          export_materials="EXPORT")
print("Exported", out, out.stat().st_size)
