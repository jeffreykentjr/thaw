"""Retarget Universal Animation Library clips onto the scientist rig.

Blender 5.2.1, with the CC0 Universal Animation Library (Standard) GLB from
https://quaternius.itch.io/universal-animation-library unpacked locally:

  blender -b --python tools/viewer/retarget_humanoid.py -- \
      "UAL1_Standard.glb" thaw-viewer/assets/mesh/thaw_scientist_clips.glb

The target skeleton is the CharacterArmature of the pinned organic engineer
source (the 2022 CC0 Quaternius Astronaut rig shared by all three
scientists). The output holds that armature and the library clips only, no
mesh or skin: the viewer plays its clips on each scientist's skeleton by bone
name, so the three suit GLBs stay as they are and the clips download once.

Each target bone takes the source bone's world rotation change from its rest
pose. Both rigs rest in a T pose facing -Y, so no per-bone rest correction is
needed. The body moves with the pelvis, scaled by the ratio of hip heights.
The astronaut's feet hang from Root rather than from the shins, so each foot
follows the source ankle and the legs are solved as two-bone chains onto it,
bending toward the source knee. That keeps planted feet planted on the
shorter-shinned suit.
"""

import hashlib
import json
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector


ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "thaw-viewer/assets/mesh/thaw_scientist_engineer_organic.blend"
TARGET_SHA = "fe72cd1df05af99a9fc6ffafdd4b3f94dbe4e351235dec54e7664b4becd65fb9"
SOURCE_SHA = "69591853d817488edaa8fd9bf8fc1d821eaeaf789f8627b3cd23b41c4ed67997"
FPS = 30

# Output clip: (library clip, first second, last second or None for the end,
# key step in source frames, whether the clip loops). The kneeling repair is
# split into its descent, the held work and the rise, so the viewer can hold
# the work for as long as the action runs. A looping clip's last frames are
# blended into its first so the seam does not pop.
CLIPS = {
    "Run": ("Jog_Fwd_Loop", 0.0, None, 1, True),
    "Kneel_Down": ("Fixing_Kneeling", 0.0, 0.8, 1, False),
    "Kneel_Work": ("Fixing_Kneeling", 1.0, 3.8, 2, True),
    "Kneel_Up": ("Fixing_Kneeling", 4.2, 4.9, 1, False),
    "Pick_Up": ("PickUp_Table", 0.0, None, 1, False),
    "Push": ("Push_Loop", 0.0, None, 2, True),
    "Idle_Look": ("Idle_Loop", 0.0, None, 2, True),
    "Talk": ("Idle_Talking_Loop", 0.0, None, 2, True),
}
SEAM = 6
# The carry walk is the rig's own walk, so it keeps the measured stride the
# viewer's gait phase uses, with a forward lean under the back load and the
# arm swing mostly held in: each arm blends CARRY_HOLD of the way from the
# walk toward a braced hang. Directions are in the rest chest frame
# (-Y forward, +Z up, +X the suit's left).
CARRY_LEAN = 0.16
CARRY_HOLD = 0.65
CARRY_ARMS = {
    "L": (Vector((0.30, -0.05, -0.95)), Vector((0.05, -0.55, -0.83))),
    "R": (Vector((-0.30, -0.05, -0.95)), Vector((-0.05, -0.55, -0.83))),
}

BONES = {
    "pelvis": "Body",
    "spine_01": "Abdomen",
    "spine_02": "Torso",
    "spine_03": "Chest",
    "neck_01": "Neck",
    "Head": "Head",
    "foot_l": "Foot.L",
    "foot_r": "Foot.R",
}
for side, s in (("l", "L"), ("r", "R")):
    BONES.update({
        f"clavicle_{side}": f"Shoulder.{s}",
        f"upperarm_{side}": f"UpperArm.{s}",
        f"lowerarm_{side}": f"LowerArm.{s}",
        f"hand_{side}": f"Wrist.{s}",
        f"thigh_{side}": f"UpperLeg.{s}",
        f"calf_{side}": f"LowerLeg.{s}",
    })
    for finger in ("index", "middle", "ring", "pinky"):
        for i in (1, 2, 3):
            BONES[f"{finger}_0{i}_{side}"] = f"{finger.capitalize()}{i}.{s}"
    for i in (1, 2, 3):
        BONES[f"thumb_0{i}_{side}"] = f"Thumb{i}.{s}"
# Hips sits between Body and the spine and carries no separate motion.
FOLLOW = {"Hips": "pelvis"}
LEGS = (("L", "thigh_l", "calf_l", "foot_l"), ("R", "thigh_r", "calf_r", "foot_r"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rot(m):
    return m.to_3x3().normalized().to_quaternion()


def world_rest(arm):
    return {b.name: arm.matrix_world @ b.matrix_local for b in arm.data.bones}


def world_pose(arm):
    return {p.name: arm.matrix_world @ p.matrix for p in arm.pose.bones}


def two_bone(hip, target, pole, upper, lower):
    """Knee position for a chain of `upper` and `lower` from `hip` to `target`."""
    axis = target - hip
    reach = min(axis.length, (upper + lower) * 0.9995)
    reach = max(reach, abs(upper - lower) + 1e-5)
    axis = axis.normalized()
    bend = pole - axis * pole.dot(axis)
    if bend.length < 1e-6:
        bend = Vector((0, -1, 0)) - axis * axis.y
    bend = bend.normalized()
    along = (upper * upper - lower * lower + reach * reach) / (2 * reach)
    height = math.sqrt(max(upper * upper - along * along, 0.0))
    return hip + axis * along + bend * height


def aim(q, direction):
    """Rotate world rotation `q` so the bone's +Y axis points along `direction`."""
    current = q @ Vector((0, 1, 0))
    return current.rotation_difference(direction.normalized()) @ q


def retarget(src, tgt, clip, first, last):
    """Target pose bases per source frame for `clip` between the given seconds."""
    action = bpy.data.actions[clip]
    src.animation_data.action = action
    start, end = action.frame_range
    frames = range(int(round(start + first * FPS)),
                   int(round(end if last is None else start + last * FPS)) + 1)
    src_rest = world_rest(src)
    tgt_rest = world_rest(tgt)
    tw = tgt.matrix_world
    tw_q = rot(tw)
    ratio = tgt_rest["Hips"].translation.z / src_rest["pelvis"].translation.z
    lengths = {}
    for s, thigh, calf, foot in LEGS:
        hip = tgt_rest[f"UpperLeg.{s}"].translation
        knee = tgt_rest[f"LowerLeg.{s}"].translation
        ankle = tgt_rest[f"Foot.{s}"].translation
        lengths[s] = ((knee - hip).length, (ankle - knee).length)
    order = [b.name for b in tgt.data.bones]  # Blender lists parents first.
    poses = []
    for frame in frames:
        bpy.context.scene.frame_set(frame)
        sp = world_pose(src)
        desired = {}  # world rotation and world head position per bone
        for sb, tb in list(BONES.items()) + [(v, k) for k, v in FOLLOW.items()]:
            delta = rot(sp[sb]) @ rot(src_rest[sb]).inverted()
            desired[tb] = [delta @ rot(tgt_rest[tb]), None]
        body_shift = (sp["pelvis"].translation - src_rest["pelvis"].translation) * ratio
        desired["Body"][1] = tgt_rest["Body"].translation + body_shift
        for s, thigh, calf, foot in LEGS:
            delta = rot(sp[foot]) @ rot(src_rest[foot]).inverted()
            offset = tgt_rest[f"Foot.{s}"].translation - src_rest[foot].translation * ratio
            desired[f"Foot.{s}"][1] = sp[foot].translation * ratio + delta @ offset
        pose = {}  # armature-space pose matrices
        bases = {}
        for bone_name in order:
            bone = tgt.data.bones[bone_name]
            if bone.parent is None:
                chain = bone.matrix_local.copy()
            else:
                chain = pose[bone.parent.name] @ bone.parent.matrix_local.inverted() @ bone.matrix_local
            want = desired.get(bone_name)
            if bone_name.startswith(("UpperLeg.", "LowerLeg.")):
                s = bone_name[-1]
                thigh, calf, foot = next(l[1:] for l in LEGS if l[0] == s)
                hip = tw @ (pose["Body"] @ tgt.data.bones["Body"].matrix_local.inverted()
                            @ tgt.data.bones[f"UpperLeg.{s}"].matrix_local).translation
                ankle = desired[f"Foot.{s}"][1]
                pole = sp[calf].translation - sp[thigh].translation
                knee = two_bone(hip, ankle, pole, *lengths[s])
                if bone_name.startswith("UpperLeg"):
                    want = [aim(want[0], knee - hip), None]
                else:
                    want = [aim(want[0], ankle - knee), None]
            if want is None:
                pose[bone_name] = chain
            else:
                q_arm = tw_q.inverted() @ want[0]
                head = chain.translation if want[1] is None else tw.inverted() @ want[1]
                pose[bone_name] = Matrix.Translation(head) @ q_arm.to_matrix().to_4x4()
            bases[bone_name] = chain.inverted() @ pose[bone_name]
        poses.append(bases)
    return poses


def blend_seam(poses):
    """Ease a looping clip's last frames into its first pose."""
    count = min(SEAM, len(poses) // 3)
    for k in range(count):
        w = (k + 1) / (count + 1)
        frame = poses[len(poses) - 1 - count + k]
        start = poses[0]
        for bone, basis in frame.items():
            a_loc, a_rot, a_scale = basis.decompose()
            b_loc, b_rot, b_scale = start[bone].decompose()
            q = a_rot.slerp(b_rot, w)
            frame[bone] = Matrix.LocRotScale(a_loc.lerp(b_loc, w), q, a_scale.lerp(b_scale, w))
    poses[-1] = {bone: m.copy() for bone, m in poses[0].items()}
    return poses


def posed(tgt, bases):
    """Armature-space pose matrices from per-bone bases."""
    pose = {}
    for bone in tgt.data.bones:
        if bone.parent is None:
            chain = bone.matrix_local
        else:
            chain = pose[bone.parent.name] @ bone.parent.matrix_local.inverted() @ bone.matrix_local
        pose[bone.name] = chain @ bases[bone.name]
    return pose


def set_rotation(tgt, bases, name, posed_rotation):
    """Give bone `name` the armature-space rotation `posed_rotation`."""
    bone = tgt.data.bones[name]
    pose = posed(tgt, bases)
    chain = pose[bone.parent.name] @ bone.parent.matrix_local.inverted() @ bone.matrix_local
    loc, _, scale = bases[name].decompose()
    bases[name] = Matrix.LocRotScale(loc, rot(chain).inverted() @ posed_rotation, scale)


def carry_walk(tgt):
    """Pose bases for the rig's walk with a back-load lean and strap grip."""
    walk = bpy.data.actions["CharacterArmature|Walk"]
    tgt.animation_data.action = walk
    if walk.slots:
        tgt.animation_data.action_slot = walk.slots[0]
    start, end = (int(v) for v in walk.frame_range)
    bones = tgt.data.bones
    to_arm = rot(tgt.matrix_world).inverted()
    lean = Quaternion(to_arm @ Vector((1, 0, 0)), -CARRY_LEAN)
    poses = []
    for frame in range(start, end + 1):
        bpy.context.scene.frame_set(frame)
        bases = {pb.name: pb.matrix_basis.copy() for pb in tgt.pose.bones}
        abdomen = posed(tgt, bases)["Abdomen"]
        set_rotation(tgt, bases, "Abdomen", lean @ rot(abdomen))
        # Each arm bone's rest direction turns onto the authored direction
        # in the rest chest frame, then rides on the posed chest.
        swung = {name: bases[name].copy() for name in bases}
        for s, directions in CARRY_ARMS.items():
            for name, direction in zip((f"UpperArm.{s}", f"LowerArm.{s}"), directions):
                chest = posed(tgt, bases)["Chest"]
                carry = rot(chest) @ rot(bones["Chest"].matrix_local).inverted()
                rest = rot(bones[name].matrix_local)
                swing = (rest @ Vector((0, 1, 0))).rotation_difference(
                    (to_arm @ direction).normalized())
                set_rotation(tgt, bases, name, carry @ swing @ rest)
                loc, held, scale = bases[name].decompose()
                walked = swung[name].to_quaternion()
                bases[name] = Matrix.LocRotScale(loc, walked.slerp(held, CARRY_HOLD), scale)
        poses.append(bases)
    tgt.animation_data.action = None
    return poses, 24


def key(tgt, name, poses, step, fps):
    """Write `poses` into a new action on `tgt`, one key per `step` frames."""
    action = bpy.data.actions.new(name)
    tgt.animation_data.action = action
    picked = list(range(0, len(poses), step))
    if picked[-1] != len(poses) - 1:
        picked.append(len(poses) - 1)
    for index in picked:
        frame = index * FPS / fps
        for bone, basis in poses[index].items():
            pb = tgt.pose.bones[bone]
            pb.rotation_mode = "QUATERNION"
            pb.matrix_basis = basis
            pb.keyframe_insert("location", frame=frame)
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("scale", frame=frame)
    # Linear keys export as LINEAR samplers at exactly the keyed frames.
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for point in curve.keyframe_points:
                        point.interpolation = "LINEAR"
    tgt.animation_data.action = None
    return action


def foot_sweep(tgt, poses):
    """Fore-aft range of the left foot over a cycle, in world units."""
    ys = []
    for bases in poses:
        m = tgt.data.bones["Foot.L"].matrix_local @ bases["Foot.L"]
        ys.append((tgt.matrix_world @ m.translation).y)
    return max(ys) - min(ys), ys.index(min(ys)) / max(len(ys) - 1, 1)


def read_glb(path):
    data = Path(path).read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + size]), data[20 + size + 8:]


def moving_channels(path):
    """(bone, path) pairs some clip in the GLB moves away from rest."""
    doc, blob = read_glb(path)
    rest = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]}
    found = set()
    for animation in doc.get("animations", []):
        for channel in animation["channels"]:
            node = doc["nodes"][channel["target"]["node"]]
            kind = channel["target"]["path"]
            accessor = doc["accessors"][animation["samplers"][channel["sampler"]]["output"]]
            view = doc["bufferViews"][accessor["bufferView"]]
            width = {"VEC3": 3, "VEC4": 4}[accessor["type"]]
            start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
            base = node.get(kind, rest[kind])
            for i in range(accessor["count"]):
                value = struct.unpack_from(f"<{width}f", blob, start + i * 4 * width)
                if max(abs(a - b) for a, b in zip(value, base)) > 1e-4:
                    found.add((node["name"], kind))
                    break
    return found


def prune(path, references):
    """Keep only the channels some clip moves. The viewer leaves a channel no
    playing clip writes at its last value, so a channel stays if any clip of
    the suits or of this file moves it, and every clip here writes it."""
    keep = moving_channels(path)
    for reference in references:
        keep |= moving_channels(reference)
    doc, blob = read_glb(path)
    accessors, views, out = [], [], bytearray()

    shared = {}

    def copy(index):
        accessor = dict(doc["accessors"][index])
        view = doc["bufferViews"][accessor.pop("bufferView")]
        start = view.get("byteOffset", 0) + accessor.pop("byteOffset", 0)
        # Channels keyed at the same times share one time accessor.
        signature = (json.dumps(accessor, sort_keys=True), blob[start:start + view["byteLength"]])
        if signature in shared:
            return shared[signature]
        while len(out) % 4:
            out.append(0)
        views.append({"buffer": 0, "byteOffset": len(out), "byteLength": view["byteLength"]})
        out.extend(blob[start:start + view["byteLength"]])
        accessor["bufferView"] = len(views) - 1
        accessors.append(accessor)
        shared[signature] = len(accessors) - 1
        return len(accessors) - 1

    # The skin names the joints, which lets importers rebuild the armature.
    for skin in doc.get("skins", []):
        if "inverseBindMatrices" in skin:
            skin["inverseBindMatrices"] = copy(skin["inverseBindMatrices"])
    for animation in doc["animations"]:
        channels, samplers = [], []
        for channel in animation["channels"]:
            target = channel["target"]
            if (doc["nodes"][target["node"]]["name"], target["path"]) not in keep:
                continue
            sampler = dict(animation["samplers"][channel["sampler"]])
            sampler["input"] = copy(sampler["input"])
            sampler["output"] = copy(sampler["output"])
            samplers.append(sampler)
            channels.append({"sampler": len(samplers) - 1, "target": target})
        animation["channels"], animation["samplers"] = channels, samplers
    while len(out) % 4:
        out.append(0)
    doc["accessors"], doc["bufferViews"] = accessors, views
    doc["buffers"] = [{"byteLength": len(out)}]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    glb = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(text) + 8 + len(out))
    glb += struct.pack("<I4s", len(text), b"JSON") + text
    glb += struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)
    Path(path).write_bytes(glb)
    return len(keep)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(args) != 2:
        raise SystemExit("expected UAL1_Standard.glb OUTPUT.glb after --")
    source, output = Path(args[0]).resolve(), Path(args[1]).resolve()
    if sha(TARGET) != TARGET_SHA:
        raise SystemExit("organic engineer source changed")
    if sha(source) != SOURCE_SHA:
        raise SystemExit("pass the pinned Universal Animation Library Standard GLB")
    bpy.ops.wm.open_mainfile(filepath=str(TARGET))
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0
    tgt = bpy.data.objects["CharacterArmature"]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(source))
    imported = [o for o in bpy.data.objects if o not in before]
    src = next(o for o in imported if o.type == "ARMATURE")
    src.animation_data_create()
    tgt.animation_data_create()
    made = {}
    for name, (clip, first, last, step, loops) in CLIPS.items():
        poses = retarget(src, tgt, clip, first, last)
        if loops:
            poses = blend_seam(poses)
        made[name] = (poses, step, FPS)
        print("retargeted", name, "from", clip, len(poses), "frames")
    walk_poses, walk_fps = carry_walk(tgt)
    made["Carry_Walk"] = (walk_poses, 1, walk_fps)
    walk_sweep = foot_sweep(tgt, walk_poses)
    for name in ("Run", "Carry_Walk"):
        sweep, phase = foot_sweep(tgt, made[name][0])
        print(f"stride {name}: sweep ratio to walk {sweep / walk_sweep[0]:.3f}, "
              f"left foot forthmost at phase {phase:.3f} (walk {walk_sweep[1]:.3f})")
    for name, (poses, step, fps) in made.items():
        key(tgt, name, poses, step, fps)
    keep = set(made)
    for obj in imported:
        bpy.data.objects.remove(obj, do_unlink=True)
    for obj in list(bpy.data.objects):
        if obj is not tgt:
            bpy.data.objects.remove(obj, do_unlink=True)
    for action in list(bpy.data.actions):
        if action.name not in keep:
            bpy.data.actions.remove(action, do_unlink=True)
    tgt.animation_data.action = None
    bpy.ops.object.select_all(action="DESELECT")
    tgt.select_set(True)
    bpy.context.view_layer.objects.active = tgt
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(output), export_format="GLB", use_selection=True,
        export_animations=True, export_animation_mode="ACTIONS",
        export_force_sampling=False, export_materials="NONE",
    )
    suits = [ROOT / f"thaw-viewer/assets/mesh/thaw_scientist_{role}.glb"
             for role in ("surveyor", "engineer", "biologist")]
    kept = prune(output, suits)
    print(f"Exported {output} ({output.stat().st_size} bytes, {kept} channels)")


if __name__ == "__main__":
    main()
