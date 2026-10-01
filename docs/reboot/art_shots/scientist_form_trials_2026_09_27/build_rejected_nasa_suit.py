"""Build Thaw role suits from NASA's Mark III 3D resource.

Use the official NASA GLB at
https://science.nasa.gov/3d-resources/mark-iii-spacesuit/ . It is a sculpted,
unrigged source. A Thaw rig in the source rest pose, five semantic animation
clips, recolored role materials, and equipment are generated here. No NASA
logo or mark is present in the exported asset. The NASA source is not shipped.

  blender -b --python docs/reboot/art_shots/scientist_form_trials_2026_09_27/build_rejected_nasa_suit.py -- \
      /tmp/thaw-reference-nasa-mark-iii.glb
"""
from pathlib import Path
import hashlib
import math
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / 'thaw-viewer' / 'assets' / 'mesh'
SOURCE_SHA256 = '885a4a83bd9d18f3886c8201845e384c0a9acb0cb487fb2897846d9f0438ab51'
SOURCE = Path(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else None
if SOURCE is None or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
    raise SystemExit('pass the official pinned NASA Mark III GLB')

ROLES = {
    'surveyor': (0.82, 0.43, 0.07),
    'engineer': (0.82, 0.22, 0.17),
    'biologist': (0.055, 0.55, 0.43),
}


def material(name, color, metallic=0.0, roughness=0.68):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    return mat


def thaw_position(point):
    # Official mesh is upright in Blender with its face toward +Y.
    # The Thaw viewer expects a forward-facing -Y suit about 1.85 m tall.
    return Vector(((point.x + 0.028) * 1.05,
                   -(point.y - 0.42) * 0.90 - 0.05,
                   (point.z - 0.294) * 0.92))


def source_position(point):
    return Vector((point.x / 1.05 - 0.028,
                   0.42 - (point.y + 0.05) / 0.90,
                   point.z / 0.92 + 0.294))


def create_armature():
    data = bpy.data.armatures.new('Thaw field suit bones')
    arm = bpy.data.objects.new('CharacterArmature', data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')

    def bone(name, head, tail, parent=None):
        part = data.edit_bones.new(name)
        part.head = thaw_position(Vector(head))
        part.tail = thaw_position(Vector(tail))
        if parent:
            part.parent = data.edit_bones[parent]
        return part

    bone('Root', (0, 0.43, 0.32), (0, 0.43, 0.98))
    bone('Hips', (0, 0.43, 0.98), (0, 0.42, 1.18), 'Root')
    bone('Abdomen', (0, 0.42, 1.18), (0, 0.40, 1.42), 'Hips')
    bone('Chest', (0, 0.40, 1.42), (0, 0.38, 1.76), 'Abdomen')
    bone('Head', (0, 0.39, 1.75), (0, 0.38, 2.15), 'Chest')
    for side, suffix in ((-1, 'R'), (1, 'L')):
        bone('UpperArm.' + suffix,
             (side*0.27, 0.53, 1.72), (side*0.40, 0.76, 1.49), 'Chest')
        bone('LowerArm.' + suffix,
             (side*0.40, 0.76, 1.49), (side*0.50, 1.01, 1.39), 'UpperArm.' + suffix)
        bone('Hand.' + suffix,
             (side*0.50, 1.01, 1.39), (side*0.53, 1.14, 1.30), 'LowerArm.' + suffix)
        bone('UpperLeg.' + suffix,
             (side*0.14, 0.46, 1.00), (side*0.17, 0.50, 0.72), 'Hips')
        bone('LowerLeg.' + suffix,
             (side*0.17, 0.50, 0.72), (side*0.17, 0.50, 0.48), 'UpperLeg.' + suffix)
        bone('Foot.' + suffix,
             (side*0.17, 0.50, 0.48), (side*0.17, 0.73, 0.34), 'LowerLeg.' + suffix)
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.select_set(False)
    return arm


def blend(a, b, t):
    t = max(0.0, min(1.0, t))
    return {a: 1-t, b: t}


def weights_at(point, arm_surface):
    x, y, z = source_position(point)
    side = 'L' if x >= 0 else 'R'
    if arm_surface and abs(x) > 0.15:
        t = (y - 0.58) / 0.50
        if t < 0.43:
            return blend('UpperArm.'+side, 'LowerArm.'+side,
                         (t-0.23)/0.27)
        return blend('LowerArm.'+side, 'Hand.'+side, (t-0.72)/0.22)
    if z > 1.83 and abs(x) < 0.36:
        return {'Head': 1.0}
    if z < 1.04 and abs(x) > 0.05:
        if z < 0.54:
            return {'Foot.'+side: 1.0}
        if z < 0.77:
            return blend('LowerLeg.'+side, 'UpperLeg.'+side,
                         (z-0.69)/0.10)
        return {'UpperLeg.'+side: 1.0}
    if z < 1.18:
        return {'Hips': 1.0}
    if z < 1.47:
        return blend('Abdomen', 'Chest', (z-1.35)/0.14)
    return {'Chest': 1.0}


def create_mesh(source, arm, mats):
    surface = source.data
    arm_vertices = set()
    for polygon in surface.polygons:
        if polygon.material_index == 11:
            arm_vertices.update(polygon.vertices)
    coords = [thaw_position(source.matrix_world @ vertex.co)
              for vertex in surface.vertices]
    faces = [tuple(p.vertices) for p in surface.polygons]
    mesh = bpy.data.meshes.new('sculpted pressure suit')
    mesh.from_pydata(coords, [], faces)
    mesh.update()
    for item in mats:
        mesh.materials.append(item)
    material_buckets = {
        0: 3, 1: 3, 2: 3, 3: 3, 4: 5, 5: 0, 6: 4,
        7: 2, 8: 2, 9: 1, 10: 4, 11: 1, 12: 3, 13: 0,
    }
    for dest, origin in zip(mesh.polygons, surface.polygons):
        dest.material_index = material_buckets[origin.material_index]
        dest.use_smooth = True
    obj = bpy.data.objects.new('Thaw sculpted field suit', mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = arm
    groups = {bone.name: obj.vertex_groups.new(name=bone.name)
              for bone in arm.data.bones}
    for vertex in mesh.vertices:
        for bone, weight in weights_at(vertex.co, vertex.index in arm_vertices).items():
            if weight > 0.0001:
                groups[bone].add([vertex.index], weight, 'REPLACE')
    mod = obj.modifiers.new('Skinned suit', 'ARMATURE')
    mod.object = arm
    return obj


def rigid_object(name, material, arm, bone, shape, points, radius=0.0):
    if shape == 'cylinder':
        a, b = Vector(points[0]), Vector(points[1])
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=radius,
                                            depth=(b-a).length,
                                            location=(a+b)*0.5)
        obj = bpy.context.object
        obj.rotation_euler = (b-a).to_track_quat('Z','Y').to_euler()
    else:
        bpy.ops.mesh.primitive_cube_add(size=1, location=points[0])
        obj = bpy.context.object
        obj.dimensions = points[1]
        bpy.ops.object.transform_apply(location=False, rotation=False,
                                       scale=True)
        bevel = obj.modifiers.new('equipment rounded corners','BEVEL')
        bevel.width = radius
        bevel.segments = 2
    obj.name = name
    obj.data.materials.append(material)
    world = obj.matrix_world.copy()
    obj.parent = arm
    obj.matrix_world = world
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))),1.0,'REPLACE')
    modifier = obj.modifiers.new('rigid role equipment','ARMATURE')
    modifier.object = arm
    return obj


def add_role_equipment(role, arm, mats):
    primary, flexible, boot, alloy, highlight, _visor = mats
    parts = []
    if role == 'surveyor':
        parts += [
            rigid_object('survey fold receiver', alloy, arm, 'Chest', 'box',
                         ((0,0.32,1.31),(0.42,0.19,0.37)),0.07),
            rigid_object('survey range mast', alloy, arm, 'Chest', 'cylinder',
                         ((-0.21,0.35,1.45),(-0.30,0.34,2.01)),0.015),
            rigid_object('survey mast sight', highlight, arm, 'Chest', 'box',
                         ((-0.30,0.34,2.01),(0.16,0.10,0.07)),0.03),
        ]
    elif role == 'engineer':
        parts += [
            rigid_object('power service backpack', alloy, arm, 'Chest', 'box',
                         ((0,0.34,1.34),(0.50,0.22,0.48)),0.10),
            rigid_object('power pair left', primary, arm, 'Chest', 'cylinder',
                         ((-0.35,0.31,1.10),(-0.41,0.31,1.10)),0.12),
            rigid_object('power pair right', primary, arm, 'Chest', 'cylinder',
                         ((0.35,0.31,1.10),(0.41,0.31,1.10)),0.12),
            rigid_object('power high crossbar', highlight, arm, 'Chest', 'box',
                         ((0,0.34,1.58),(0.70,0.12,0.11)),0.04),
        ]
    else:
        parts += [
            rigid_object('bio sterile case', alloy, arm, 'Chest', 'box',
                         ((0,0.32,1.29),(0.39,0.19,0.41)),0.08),
            rigid_object('bio left sample vessel', highlight, arm, 'Chest',
                         'cylinder',((-0.28,0.36,1.15),(-0.28,0.36,1.69)),0.09),
            rigid_object('bio right sample vessel', highlight, arm, 'Chest',
                         'cylinder',((0.28,0.36,1.15),(0.28,0.36,1.69)),0.09),
            rigid_object('bio spectrum mast', primary, arm, 'Chest', 'cylinder',
                         ((0,0.34,1.50),(0,0.34,1.91)),0.024),
        ]
    return parts


def create_clips(arm):
    arm.animation_data_create()
    bones = arm.pose.bones
    for part in bones:
        part.rotation_mode = 'XYZ'
    # Each clip is a stable loop with the viewer's existing semantic names.
    # These are deliberately compact movements for a bulky pressure garment.
    neutral = {'UpperArm.L': (-0.27, 0, 0),
               'UpperArm.R': (-0.27, 0, 0)}
    motion = {
        'Idle_Neutral': [(1, {}), (20, {'Chest': (0.015, 0, 0)}), (40, {})],
        'Walk': [(1, {'UpperLeg.L': (0.53,0,0), 'UpperLeg.R':(-0.53,0,0),
                       'LowerLeg.R':(-0.18,0,0),
                       'UpperArm.L': (-0.37,0,0), 'UpperArm.R':(-0.17,0,0)}),
                 (9, {'UpperLeg.L':(-0.53,0,0), 'UpperLeg.R':(0.53,0,0),
                       'LowerLeg.L':(-0.18,0,0),
                       'UpperArm.L':(-0.17,0,0), 'UpperArm.R':(-0.37,0,0)}),
                 (17, {'UpperLeg.L':(0.53,0,0), 'UpperLeg.R':(-0.53,0,0),
                        'LowerLeg.R':(-0.18,0,0),
                        'UpperArm.L':(-0.37,0,0), 'UpperArm.R':(-0.17,0,0)})],
        'Interact': [(1, {}), (12, {'Chest':(0.12,0,0),
                                   'LowerArm.L':(0,0,-0.45),
                                   'LowerArm.R':(0,0,0.45)}),
                     (28,{})],
        'Punch_Right': [(1,{}), (9,{'Chest':(0,0.12,0),
                                   'UpperArm.R':(-0.10,0,0.28),
                                   'LowerArm.R':(0,0,0.48)}), (20,{})],
        'Wave': [(1,{}), (12,{'UpperArm.L':(-0.20,0,-0.40),
                             'LowerArm.L':(0,0,-0.50)}),
                 (20,{'UpperArm.L':(-0.20,0,-0.40),
                      'LowerArm.L':(0,0,-0.25)}), (38,{})],
    }
    for clip, keys in motion.items():
        action = bpy.data.actions.new('CharacterArmature|' + clip)
        arm.animation_data.action = action
        for frame, values in keys:
            for name, bone in bones.items():
                bone.rotation_euler = values.get(name, neutral.get(name, (0,0,0)))
                bone.keyframe_insert(data_path='rotation_euler', frame=frame,
                                     group=name)
        arm.animation_data.action = None
        track = arm.animation_data.nla_tracks.new()
        track.name = 'CharacterArmature|' + clip
        strip = track.strips.new(clip, 1, action)
        strip.action_frame_end = keys[-1][0]
    # Keep the idle strip active for Blender previews. The exporter retains
    # all five strips; the viewer chooses a clip by its stable index.
    for track in arm.animation_data.nla_tracks:
        track.mute = 'Idle_Neutral' not in track.name


def build(role, primary):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for item in list(bpy.data.actions):
        bpy.data.actions.remove(item, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(SOURCE))
    source = bpy.data.objects['Mark III Spacesuit']
    for item in list(bpy.data.objects):
        if item is not source:
            bpy.data.objects.remove(item, do_unlink=True)
    arm = create_armature()
    mats = [
        material(role+' pressure hull', primary, 0.09, 0.58),
        material('graphite woven bellows', (0.30,0.33,0.31), 0.0, 0.88),
        material('charcoal rugged boots', (0.09,0.12,0.13), 0.12, 0.75),
        material('sealed alloy fittings', (0.17,0.21,0.22), 0.55, 0.40),
        material(role+' role trim', tuple(min(1.0,c*1.30) for c in primary),
                 0.06, 0.50),
        material('smoked visor glass', (0.045,0.075,0.085),0.55,0.20),
    ]
    obj = create_mesh(source, arm, mats)
    bpy.data.objects.remove(source, do_unlink=True)
    equipment = add_role_equipment(role, arm, mats)
    create_clips(arm)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    obj.select_set(True)
    for part in equipment:
        part.select_set(True)
    bpy.context.view_layer.objects.active = arm
    path = OUT / f'thaw_scientist_{role}.glb'
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
                              use_selection=True, export_animations=True,
                              export_materials='EXPORT')
    print('EXPORTED', role, path.stat().st_size)


for role, primary in ROLES.items():
    build(role, primary)
