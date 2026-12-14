"""Build three role suits from the original, rigged engineer garment.

Blender 5.2.1:
  blender -b -t 4 --python tools/viewer/build_scientist_organic_trio.py -- surveyor OUT.glb
  blender -b -t 4 --python tools/viewer/build_scientist_organic_trio.py -- biologist OUT.glb

The pinned engineer source owns the generated anatomy, atlas, armature and five
clips. This script changes large suit-color regions and adds role equipment
skinned to its chest, without changing the simulation or viewer projection.
"""

import hashlib
import math
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "thaw-viewer/assets/mesh/thaw_scientist_engineer_organic.blend"
SOURCE_SHA = "fe72cd1df05af99a9fc6ffafdd4b3f94dbe4e351235dec54e7664b4becd65fb9"


SURVEY_HEAD_SCALE = 0.75
SURVEY_HEAD_PIVOT = (-0.32, 1.46, -0.10)  # glTF, Y up
SURVEY_HEAD_SHIFT = (0.0, 0.0, -0.05)
SURVEY_HEAD_PARTS = {"S0 survey neck", "S0 survey head", "S0 dark sensor face", "S0 sensor lip"}
# Lower the base into the telemetry rack. Leave the upper seat horizontal
# and embedded in the sensor housing. Both ends follow the Chest joint.
NECK_FOOT_SHIFT = (.16, -.055, -.115)  # glTF, Y up
NECK_TOP = 1.70
NECK_HEIGHT = .24


def brace_sensor(source, output):
    """Fit the compact, painted neck without changing the joints or UVs."""
    import numpy as np
    from optimize_glb_png import pack_glb, unpack_glb
    from paint_suits import read

    doc, original = unpack_glb(Path(source).read_bytes())
    node, = (n for n in doc["nodes"] if n.get("name") == "S0 survey neck")
    primitive, = doc["meshes"][node["mesh"]]["primitives"]
    binary = bytearray(original)
    matrix = np.eye(3)
    matrix[:, 1] -= np.asarray(NECK_FOOT_SHIFT) / NECK_HEIGHT
    for field in ("POSITION", "NORMAL"):
        index = primitive["attributes"][field]
        values = read(doc, original, index)
        if field == "POSITION":
            if not np.allclose([values[:, 1].min(), values[:, 1].max()],
                               [NECK_TOP - NECK_HEIGHT, NECK_TOP]):
                raise ValueError("expected the unbraced compact survey neck")
            pivot = np.array([0., NECK_TOP, 0.])
            values = (values - pivot) @ matrix.T + pivot
        else:
            values = values @ np.linalg.inv(matrix)
            values /= np.linalg.norm(values, axis=1, keepdims=True)
        values = values.astype("<f4")
        binary.extend(b"\0" * (-len(binary) % 4))
        view = len(doc["bufferViews"])
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(binary),
                                   "byteLength": values.nbytes, "target": 34962})
        binary.extend(values.tobytes())
        accessor = dict(doc["accessors"][index], bufferView=view, byteOffset=0,
                        min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
        primitive["attributes"][field] = len(doc["accessors"])
        doc["accessors"].append(accessor)
    doc["buffers"][0]["byteLength"] = len(binary)
    Path(output).write_bytes(pack_glb(doc, bytes(binary)))


def compact_existing_surveyor(source, output):
    """Resize the original painted sensor without rebaking its suit or UVs.

    This migration refuses an already compact sensor. Ordinary new exports
    use the same dimensions in surveyor_equipment below.
    """
    import copy
    import numpy as np
    from optimize_glb_png import pack_glb, unpack_glb
    from paint_suits import read

    document, original = unpack_glb(Path(source).read_bytes())
    nodes = [n for n in document["nodes"] if n.get("name") in SURVEY_HEAD_PARTS]
    if {n["name"] for n in nodes} != SURVEY_HEAD_PARTS or len(nodes) != 4:
        raise ValueError("expected the four original survey sensor parts")
    if any("skin" not in n or any(k in n for k in ("matrix", "translation", "rotation", "scale")) for n in nodes):
        raise ValueError("expected sensor vertices in the suit's bind space")
    for node in nodes:
        for primitive in document["meshes"][node["mesh"]]["primitives"]:
            if primitive.get("targets"):
                raise ValueError("morphing sensor geometry needs a separate migration")
            accessor = document["accessors"][primitive["attributes"]["POSITION"]]
            if ("sparse" in accessor or accessor["componentType"] != 5126
                    or accessor["type"] != "VEC3" or accessor.get("normalized")):
                raise ValueError("expected dense float32 sensor positions")
    head = next(n for n in nodes if n["name"] == "S0 survey head")
    head_primitive = document["meshes"][head["mesh"]]["primitives"][0]
    positions = read(document, original, head_primitive["attributes"]["POSITION"])
    if not 1.90 < float(positions[:, 1].max()) < 1.98:
        raise ValueError("sensor is already compact or has different source dimensions")
    meshes = {node["mesh"] for node in nodes}
    if len(meshes) != 4 or any(node not in nodes and node.get("mesh") in meshes
                               for node in document["nodes"]):
        raise ValueError("sensor meshes are shared with another part")
    binary = bytearray(original)
    for node in nodes:
        for primitive in document["meshes"][node["mesh"]]["primitives"]:
            index = primitive["attributes"]["POSITION"]
            values = read(document, original, index)
            values = ((values - SURVEY_HEAD_PIVOT) * SURVEY_HEAD_SCALE
                      + SURVEY_HEAD_PIVOT + np.asarray(SURVEY_HEAD_SHIFT)).astype("<f4")
            binary.extend(b"\0" * (-len(binary) % 4))
            start = len(binary)
            binary.extend(values.tobytes())
            view = len(document["bufferViews"])
            document["bufferViews"].append({"buffer": 0, "byteOffset": start,
                                           "byteLength": values.nbytes, "target": 34962})
            accessor = copy.deepcopy(document["accessors"][index])
            accessor.update(bufferView=view, byteOffset=0,
                            min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
            primitive["attributes"]["POSITION"] = len(document["accessors"])
            document["accessors"].append(accessor)
    document["buffers"][0]["byteLength"] = len(binary)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(pack_glb(document, bytes(binary)))


def preserve_surfaces(generated, surface_source, output):
    """Replace attachment geometry while retaining the tuned suit pack.

    Run this stage with the repository Python, after Blender exports a raw
    role. Refuse a different rig, body, topology or weighting before writing.
    """
    import copy
    import numpy as np
    from optimize_glb_png import pack_glb, unpack_glb

    old, old_binary = unpack_glb(Path(surface_source).read_bytes())
    new, new_binary = unpack_glb(Path(generated).read_bytes())

    def require(ok, contract):
        if not ok:
            raise ValueError(f"surface preservation: {contract} changed")

    def array(doc, binary, index):
        a = doc["accessors"][index]
        require("sparse" not in a, "dense accessor")
        v = doc["bufferViews"][a["bufferView"]]
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        dtype = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
        return np.ndarray(
            (a["count"], width), dtype=dtype, buffer=binary,
            offset=v.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(v.get("byteStride", width * dtype.itemsize), dtype.itemsize),
        ).copy()

    def same_data(old_index, new_index, contract):
        require(np.array_equal(array(old, old_binary, old_index),
                               array(new, new_binary, new_index)), contract)

    for key in ("nodes", "skins", "animations", "scenes", "scene"):
        require(old.get(key) == new.get(key), key)
    require(len(old["meshes"]) == len(new["meshes"]), "mesh count")
    for skin in old["skins"]:
        index = skin["inverseBindMatrices"]
        same_data(index, index, "inverse bind matrices")
    for animation in old["animations"]:
        for sampler in animation["samplers"]:
            for key in ("input", "output"):
                index = sampler[key]
                same_data(index, index, f"{animation['name']} {key}")

    document = copy.deepcopy(old)
    binary = bytearray(old_binary)
    changed = []
    for node in old["nodes"]:
        if "mesh" not in node:
            continue
        name = node.get("name", "")
        body = name.endswith("organic pressure suit")
        require(body or name.startswith(("S0 ", "S2 ")) or name in {"pressure helmet", "survey optics"},
                f"named attachment {name}")
        require("skin" in node, f"{name} skin")
        index = node["mesh"]
        before, after = old["meshes"][index], new["meshes"][index]
        require(before.get("name") == after.get("name"), f"{name} mesh name")
        require(len(before["primitives"]) == len(after["primitives"]), f"{name} primitive count")
        for i, (a, b) in enumerate(zip(before["primitives"], after["primitives"], strict=True)):
            attrs = a["attributes"]
            require(attrs.keys() == b["attributes"].keys(), f"{name} attribute names")
            require(a.get("mode", 4) == b.get("mode", 4), f"{name} primitive mode")
            require(old["materials"][a["material"]]["name"] ==
                    new["materials"][b["material"]]["name"], f"{name} material binding")
            same_data(a["indices"], b["indices"], f"{name} index topology")
            for attribute, old_index in attrs.items():
                new_index = b["attributes"][attribute]
                for field in ("count", "type", "componentType", "normalized"):
                    require(old["accessors"][old_index].get(field) ==
                            new["accessors"][new_index].get(field), f"{name} {attribute} {field}")
                if attribute in ("JOINTS_0", "WEIGHTS_0") or (body and attribute != "COLOR_0"):
                    same_data(old_index, new_index, f"{name} {attribute}")
                if body or attribute not in ("POSITION", "NORMAL", "TANGENT"):
                    continue
                values = array(new, new_binary, new_index)
                require(np.isfinite(values).all(), f"{name} {attribute} finite values")
                binary.extend(b"\0" * (-len(binary) % 4))
                start = len(binary)
                binary.extend(values.tobytes())
                view = len(document["bufferViews"])
                document["bufferViews"].append({
                    "buffer": 0, "byteOffset": start, "byteLength": values.nbytes,
                    "target": 34962,
                })
                accessor = copy.deepcopy(new["accessors"][new_index])
                accessor["bufferView"] = view
                accessor.pop("byteOffset", None)
                target = len(document["accessors"])
                document["accessors"].append(accessor)
                document["meshes"][index]["primitives"][i]["attributes"][attribute] = target
        if not body:
            changed.append(name)
    require(bool(changed), "attachment set")
    document["buffers"][0]["byteLength"] = len(binary)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(pack_glb(document, bytes(binary)))
    print(f"Preserved suit surfaces; corrected {len(changed)} attachments: {output}")


def material(name, color, metallic=0.0, roughness=0.62):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return m


def bind(obj, mat, bone="Chest"):
    rig = bpy.data.objects["CharacterArmature"]
    obj.data.materials.append(mat)
    # Imported rigs can carry unit conversion and axis transforms. Equipment
    # is authored in world meters; parenting must preserve that rest pose.
    bpy.context.view_layer.update()
    world = obj.matrix_world.copy()
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted()
    obj.matrix_world = world
    group = obj.vertex_groups.new(name=bone)
    group.add(list(range(len(obj.data.vertices))), 1, "REPLACE")
    skin = obj.modifiers.new("pressure-suit attachment", "ARMATURE")
    skin.object = rig
    return obj


def box(name, center, size, mat, bone="Chest", radius=0.025, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    if rot:
        o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if radius:
        mod = o.modifiers.new("formed edges", "BEVEL")
        mod.width = radius
        mod.segments = 2
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for face in o.data.polygons:
        face.use_smooth = True
    return bind(o, mat, bone)


def cylinder(name, center, radius, depth, mat, bone="Chest", vertices=16, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=center)
    o = bpy.context.object
    o.name = name
    if rot:
        o.rotation_euler = rot
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mod = o.modifiers.new("rounded pressure rim", "BEVEL")
    mod.width = min(radius * 0.24, depth * 0.15)
    mod.segments = 2
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for face in o.data.polygons:
        face.use_smooth = True
    return bind(o, mat, bone)


def recolor(suit, role):
    attr = suit.data.color_attributes["RoleColor"]
    if role == "surveyor":
        accent = Vector((0.78, 0.48, 0.035))
        pale = Vector((0.64, 0.43, 0.075))
    else:
        accent = Vector((0.055, 0.49, 0.31))
        pale = Vector((0.085, 0.49, 0.35))
    for datum in attr.data:
        col = Vector(datum.color[:3])
        # The original suit has shaded rose armor, warm ceramic and graphite.
        # Preserve atlas shading and graphite; remap only the broad colored
        # cloth/ceramic fields. Values are linear like the source attribute.
        warm = max(0.0, col.x - col.y)
        bright = max(col)
        if warm > 0.19 and bright > 0.24:
            shade = min(1.23, max(0.55, bright / 0.52))
            out = accent * shade
        elif warm > 0.042 and bright > 0.26:
            shade = min(1.24, max(0.55, bright / 0.53))
            out = pale * shade
        else:
            out = col
        datum.color = (*[min(1.0, max(0.0, v)) for v in out], 1)


def wrist_reader(name, accent, ceramic, metal, dark):
    # The rest arm extends sideways. Center the cuff on the cross section
    # of the painted sleeve at x=-.52 rather than placing it in a work pose.
    bone = "LowerArm.R"
    parts = []
    for x, radius, width, surface in [
        (-.517, .093, .144, dark),
        (-.568, .096, .016, metal),
        (-.466, .098, .018, accent),
    ]:
        parts.append(cylinder(name, (x, -.058 + (x+.517)*.22, 1.405),
                              radius, width, surface, bone, 24, (0, math.pi/2, .217)))
    for y, width, depth, height, surface in [
        (-.134, .153, .040, .125, dark),
        (-.155, .142, .025, .110, ceramic),
        (-.169, .125, .012, .091, metal),
        (-.176, .110, .012, .080, dark),
    ]:
        parts.append(box(name, (-.501, y, 1.410), (width, depth, height), surface,
                         bone, .009, (0, 0, .217)))
    for i in range(4):
        x = -.536 + i*.022
        parts.append(box(name, (x, -.1825 + .22*(x+.501), 1.410),
                         (.012, .004, .019+i*.010), accent if i==3 else ceramic,
                         bone, .002, (0, 0, .217)))
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()


def surveyor_equipment(accent, ceramic, metal, dark):
    # A broad offset survey head and hard lower rack survive the 900 px
    # follow camera. Both grow from the suit's existing life-support pack.
    box("S0 shaped telemetry rack", (0.0, 0.27, 1.25), (0.42, 0.20, 0.44), dark, radius=.07)
    box("S0 amber telemetry face", (0.0, 0.385, 1.29), (0.32, 0.025, 0.31), accent, radius=.025)
    # Keep the sensor below the helmet crown, mounted behind the shoulder.
    # Scale the complete assembly about its foot so the neck remains joined.
    pivot = Vector((SURVEY_HEAD_PIVOT[0], -SURVEY_HEAD_PIVOT[2], SURVEY_HEAD_PIVOT[1]))
    shift = Vector((SURVEY_HEAD_SHIFT[0], -SURVEY_HEAD_SHIFT[2], SURVEY_HEAD_SHIFT[1]))
    scale = SURVEY_HEAD_SCALE
    for name, at, size, mat, radius in (
        ("S0 survey neck", (-0.32, 0.10, 1.62), (0.12, 0.16, 0.32), ceramic, .035),
        ("S0 survey head", (-0.33, 0.05, 1.84), (0.37, 0.23, 0.20), accent, .06),
        ("S0 dark sensor face", (-0.33, -0.079, 1.84), (0.27, 0.025, 0.115), dark, .025),
        ("S0 sensor lip", (-0.33, -0.097, 1.80), (0.29, 0.018, 0.025), metal, .005),
    ):
        at = pivot + (Vector(at) - pivot) * scale + shift
        mount = box(name, at, tuple(v * scale for v in size), mat, radius=radius * scale)
        if name == "S0 survey neck":
            x, y, z = NECK_FOOT_SHIFT
            for vertex in mount.data.vertices:
                fraction = (NECK_TOP - at.z - vertex.co.z) / NECK_HEIGHT
                vertex.co += Vector((x, -z, y)) * fraction
            mount.data.update()
    wrist_reader("S0 forearm field scanner", accent, ceramic, metal, dark)


def biologist_equipment(accent, ceramic, metal, dark):
    # Two large offset vessels give the biologist a split back silhouette.
    box("S2 sample carrier", (0.03, .31, 1.24), (.47, .21, .43), dark, radius=.07)
    box("S2 mint carrier face", (0.03, .43, 1.26), (.37, .025, .29), accent, radius=.035)
    for sign, z, radius in [(-1, 1.48, .105), (1, 1.38, .13)]:
        x = sign * .36
        cylinder(f"S2 sealed vessel {sign}", (x, .26, z), radius, .43,
                 ceramic, vertices=18)
        cylinder(f"S2 mint vessel band {sign}", (x, .26, z+.14), radius+.012, .075,
                 accent, vertices=18)
        cylinder(f"S2 vessel boot {sign}", (x, .26, z-.20), radius+.025, .09,
                 metal, vertices=18)
    box("S2 biolab shoulder shield", (.32, .015, 1.48), (.25, .26, .15),
        accent, radius=.06)
    wrist_reader("S2 sample forearm", accent, ceramic, metal, dark)


def cartographer_equipment(accent, ceramic, metal, dark):
    # Wegener carries the route drum vertically in two saddles on the back
    # frame. The sight above it shares the staff's axis.
    vermilion = material("survey witness marks", (.86, .101, .021), .03, .50)
    glass = material("polarized sight", (.009, .085, .132), .48, .19)
    box("S3 gasketed chart case", (0, .26, 1.23), (.41, .21, .50), dark, radius=.065)
    box("S3 field atlas", (-.044, .364, 1.25), (.285, .068, .42), accent, radius=.037)
    for direction in [-1, 1]:
        box("S3 case clamp", (-.042, .394, 1.25+direction*.14), (.30, .025, .031),
            ceramic, radius=.009)
    # The drum's index wheel faces the crew behind the surveyor.
    outward = (math.pi/2, 0, 0)
    for i, (y, r, mat) in enumerate([
        (.396, .116, dark), (.41, .104, metal), (.416, .089, ceramic),
        (.42, .074, accent), (.425, .029, dark), (.43, .017, vermilion)
    ]):
        cylinder(f"S3 wheel {i}", (-.046, y, 1.25), r, .016, mat, vertices=32, rot=outward)
    for i in range(12):
        a = math.tau * i / 12
        box(f"S3 wheel division {i}",
            (-.046 + .06*math.sin(a), .43, 1.25 + .06*math.cos(a)),
            (.009, .007, .021 if i % 3 == 0 else .012), ceramic, radius=.002, rot=(0, a, 0))
    for z in (1.085, 1.38):
        box("S3 drum saddle", (.178, .29, z), (.2, .158, .065), dark, radius=.019)
    for label, z, r, h, mat in [
        ("boot", 1.032, .082, .064, dark), ("tube", 1.235, .071, .40, ceramic),
        ("grip", 1.245, .076, .198, accent), ("lower lock", 1.122, .078, .032, vermilion),
        ("upper lock", 1.37, .078, .032, metal), ("socket", 1.438, .083, .083, dark),
        ("staff", 1.53, .043, .163, metal), ("seat", 1.602, .074, .064, vermilion),
        ("level", 1.641, .106, .052, dark), ("hood", 1.703, .103, .101, ceramic),
        ("seal", 1.741, .105, .026, metal), ("lid", 1.759, .095, .024, accent)
    ]:
        cylinder("S3 " + label, (.225, .278, z), r, h, mat, vertices=24)
    for i in range(4):
        a = math.tau * i / 4
        for j, (offset, r, mat) in enumerate([(.095,.043,dark),(.107,.031,glass)]):
            cylinder(f"S3 sight {i} {j}",
                (.225 + offset*math.sin(a), .278 - offset*math.cos(a), 1.697),
                r, .015, mat, rot=(math.pi/2, 0, a))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--brace-sensor":
        if len(sys.argv) != 4:
            raise SystemExit("expected --brace-sensor COMPACT.glb OUT.glb")
        brace_sensor(*sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--compact-existing-surveyor":
        if len(sys.argv) != 4:
            raise SystemExit("expected --compact-existing-surveyor IN.glb OUT.glb")
        compact_existing_surveyor(*sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--preserve-surfaces":
        if len(sys.argv) != 5:
            raise SystemExit("expected --preserve-surfaces RAW.glb TUNED.glb OUT.glb")
        preserve_surfaces(*sys.argv[2:])
        return
    global bpy, Vector
    import bpy
    from mathutils import Vector

    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if len(args) != 2 or args[0] not in {"surveyor", "biologist", "cartographer"}:
        raise SystemExit("expected surveyor|biologist|cartographer OUT.glb")
    role, output = args[0], Path(args[1]).resolve()
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA:
        raise SystemExit("organic engineer source changed")
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    rig = bpy.data.objects["CharacterArmature"]
    suit = bpy.data.objects["S1 generated suit skinned trial"]
    suit.name = f"{role} organic pressure suit"
    recolor(suit, role)
    # Only the ORM map is sampled in the final material; color is from the
    # per-corner role attribute. Its source 1024 px resolution is far beyond
    # the play camera's suit footprint.
    orm = bpy.data.images.get("Image_1")
    if orm is not None and tuple(orm.size) == (1024, 1024):
        orm.scale(512, 512)
    # The source preserves far more surface samples than an ordinary 900 px
    # actor can display. Reduce the suit uniformly while keeping its UVs,
    # corner colors and donor-rig weights for moving playback.
    bpy.context.view_layer.objects.active = suit
    simplify = suit.modifiers.new("play-camera mesh reduction", "DECIMATE")
    simplify.ratio = 0.62
    bpy.ops.object.modifier_move_up(modifier=simplify.name)
    bpy.ops.object.modifier_apply(modifier=simplify.name)
    if role == "surveyor":
        accent_rgb = (.78, .49, .035)
    elif role == "cartographer":
        accent_rgb = (.035, .20, .46)
    else:
        accent_rgb = (.05, .51, .31)
    accent = material(f"{role} role enamel", accent_rgb, .06, .48)
    ceramic = material(f"{role} ceramic", (.55, .54, .42) if role=="surveyor" else (.39, .55, .46))
    metal = material(f"{role} weathered alloy", (.20, .24, .24), .54, .43)
    dark = material(f"{role} armored graphite", (.075, .092, .10), .12, .67)
    if role == "surveyor":
        surveyor_equipment(accent, ceramic, metal, dark)
    elif role == "cartographer":
        cartographer_equipment(accent, ceramic, metal, dark)
    else:
        biologist_equipment(accent, ceramic, metal, dark)
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB",
                              use_selection=True, export_animations=True,
                              export_materials="EXPORT")
    print(f"Exported {role}: {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
