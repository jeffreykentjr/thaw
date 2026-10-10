"""One authored closed anatomical garment; static geometry only, no rig IO."""

import json
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

assert not bpy.data.filepath and (not bpy.data.armatures), (
    "Use factory startup; no source rig may enter Blender"
)
source, output = map(Path, sys.argv[sys.argv.index("--") + 1 :])
assert not output.exists()
data = json.loads(source.read_text())
bones = {k: Vector(v) for k, v in data["raw_inverse_bind_joint_origins"].items()}
parts = []
radial = 16
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def create(name, positions, faces, field):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(positions, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.calc_loop_triangles()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    vertices = [list(v.co) for v in mesh.vertices]
    triangles = [list(t.vertices) for t in mesh.loop_triangles]
    parts.append(
        {
            "name": name,
            "object": obj,
            "field": field,
            "tree": BVHTree.FromPolygons(vertices, triangles, all_triangles=True),
            "vertices": len(vertices),
            "triangles": len(triangles),
        }
    )
    return obj


def ring_surface(name, rings, bottom, top, field):
    positions = [list(bottom)]
    faces = []
    for center, u, v in rings:
        positions.extend(
            [
                list(
                    center
                    + u * math.cos(2 * math.pi * k / radial)
                    + v * math.sin(2 * math.pi * k / radial)
                )
                for k in range(radial)
            ]
        )
    for k in range(radial):
        faces.append((0, 1 + (k + 1) % radial, 1 + k))
    for j in range(len(rings) - 1):
        a, b = (1 + j * radial, 1 + (j + 1) * radial)
        for k in range(radial):
            n = (k + 1) % radial
            faces.append((a + k, a + n, b + n, b + k))
    tip = len(positions)
    positions.append(list(top))
    start = 1 + (len(rings) - 1) * radial
    for k in range(radial):
        faces.append((tip, start + k, start + (k + 1) % radial))
    return create(name, positions, faces, field)


def ellipsoid(name, center, radius, field):
    c = Vector(center)
    rx, ry, rz = radius
    rings = []
    for j in range(1, 12):
        phi = -math.pi / 2 + math.pi * j / 12
        rings.append(
            (
                c + Vector((0, ry * math.sin(phi), 0)),
                Vector((rx * math.cos(phi), 0, 0)),
                Vector((0, 0, rz * math.cos(phi))),
            )
        )
    return ring_surface(
        name, rings, c - Vector((0, ry, 0)), c + Vector((0, ry, 0)), field
    )


def capsule(name, a, b, ra, rb, field):
    a, b = (Vector(a), Vector(b))
    axis = (b - a).normalized()
    u = axis.cross(Vector((0, 0, 1)))
    if u.length < 0.1:
        u = axis.cross(Vector((1, 0, 0)))
    u.normalize()
    v = axis.cross(u)
    rings = []
    for j in range(1, 6):
        phi = -math.pi / 2 + math.pi / 2 * j / 5
        rings.append(
            (
                a + axis * (ra * math.sin(phi)),
                u * (ra * math.cos(phi)),
                v * (ra * math.cos(phi)),
            )
        )
    for j in range(5):
        phi = math.pi / 2 * j / 5
        rings.append(
            (
                b + axis * (rb * math.sin(phi)),
                u * (rb * math.cos(phi)),
                v * (rb * math.cos(phi)),
            )
        )
    return ring_surface(name, rings, a - axis * ra, b + axis * rb, field)


def segment_field(first, second, a, b):
    return {"kind": "segment", "bones": [first, second], "a": list(a), "b": list(b)}


profiles = data["authored_torso_profiles"]
rings = []
for y, rx, rz, zc in profiles:
    rings.append(
        (Vector((bones["Torso"].x, y, zc)), Vector((rx, 0, 0)), Vector((0, 0, rz)))
    )
torso = ring_surface(
    "closed torso garment",
    rings,
    rings[0][0],
    rings[-1][0],
    {"kind": "spine", "bones": ["Hips", "Abdomen", "Torso", "Chest", "Neck"]},
)
head_center = bones["Head"] + Vector((0, 0.08, 0.018))
ellipsoid(
    "closed helmet shell",
    head_center,
    (0.145, 0.165, 0.145),
    {"kind": "rigid", "bones": ["Head"]},
)
capsule(
    "closed collar",
    bones["Neck"] - Vector((0, 0.06, 0)),
    bones["Head"] + Vector((0, 0.015, 0)),
    0.068,
    0.062,
    segment_field("Neck", "Head", bones["Neck"], bones["Head"]),
)
hand_layers = {}
for side in ["L", "R"]:
    for name, first, second, ra, rb in [
        ("upper sleeve", "UpperArm", "LowerArm", 0.08, 0.069),
        ("forearm sleeve", "LowerArm", "Wrist", 0.069, 0.052),
        ("upper trouser", "UpperLeg", "LowerLeg", 0.093, 0.077),
        ("lower trouser", "LowerLeg", "Foot", 0.077, 0.06),
    ]:
        first += "." + side
        second += "." + side
        capsule(
            name + " " + side,
            bones[first],
            bones[second],
            ra,
            rb,
            segment_field(first, second, bones[first], bones[second]),
        )
    foot = "Foot." + side
    ellipsoid(
        "closed boot " + side,
        bones[foot] + Vector((0, 0.043, 0.074)),
        (0.075, 0.072, 0.147),
        {"kind": "rigid", "bones": [foot]},
    )
    wrist = "Wrist." + side
    finger_starts = [
        bones[f + "1." + side] for f in ["Index", "Middle", "Ring", "Pinky"]
    ]
    palm_center = sum(finger_starts, Vector()) / 4
    palm_center = (palm_center + bones[wrist]) / 2
    ellipsoid(
        "closed glove palm " + side,
        palm_center,
        (0.08, 0.049, 0.069),
        {"kind": "rigid", "bones": [wrist]},
    )
    hand_layers[side] = {
        "center": palm_center,
        "radii": Vector((0.08, 0.049, 0.069)),
        "wrist": wrist,
        "direction": 1 if palm_center.x > bones[wrist].x else -1,
    }
    for finger in ["Index", "Middle", "Ring", "Pinky", "Thumb"]:
        present = [
            finger + str(i) + "." + side
            for i in [1, 2, 3]
            if finger + str(i) + "." + side in bones
        ]
        for i in range(len(present) - 1):
            first, second = present[i : i + 2]
            r = 0.019 if finger == "Thumb" else 0.016
            capsule(
                "closed " + first,
                bones[first],
                bones[second],
                r,
                r * 0.88,
                segment_field(first, second, bones[first], bones[second]),
            )
        last = present[-1]
        previous = present[-2]
        end = bones[last] + (bones[last] - bones[previous]) * 0.75
        capsule(
            "closed " + last,
            bones[last],
            end,
            0.015,
            0.012,
            {"kind": "rigid", "bones": [last]},
        )
collection = bpy.data.collections.new("closed garment operands")
bpy.context.scene.collection.children.link(collection)
for p in parts:
    if p["object"] != torso:
        collection.objects.link(p["object"])
bpy.context.view_layer.objects.active = torso
torso.select_set(True)
modifier = torso.modifiers.new("one closed garment union", "BOOLEAN")
modifier.operation = "UNION"
modifier.operand_type = "COLLECTION"
modifier.collection = collection
modifier.solver = "EXACT"
modifier.use_self = True
modifier.use_hole_tolerant = False
schema = {
    n: dict(
        type=modifier.bl_rna.properties[n].type,
        description=modifier.bl_rna.properties[n].description,
    )
    for n in ["operation", "operand_type", "solver", "use_self", "use_hole_tolerant"]
}
result = bpy.ops.object.modifier_apply(modifier=modifier.name)
assert result == {"FINISHED"}, result
mesh = torso.data
bm = bmesh.new()
bm.from_mesh(mesh)
bm.faces.ensure_lookup_table()
cap_height = float(Vector((0, profiles[0][0], 0)).y)
cap_faces = [f for f in bm.faces if all((v.co.y == cap_height for v in f.verts))]
assert cap_faces
cap_before = {
    "faces": len(cap_faces),
    "vertices": len({v for f in cap_faces for v in f.verts}),
}
cap_result = bmesh.ops.dissolve_faces(bm, faces=cap_faces, use_verts=True)
cap_new = [f for f in bm.faces if all((v.co.y == cap_height for v in f.verts))]
assert cap_new
bmesh.ops.triangulate(bm, faces=cap_new, quad_method="BEAUTY", ngon_method="EAR_CLIP")
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
cap_record = {
    "plane_height_raw_m": cap_height,
    "before": cap_before,
    "operation": "dissolve exact planar patch internal edges; retriangulate preserved indexed boundaries with ear clipping",
    "limits": "New topology IDs; original union and canonical-weld controls retained.",
}
before_weld = [Vector(v.co) for v in mesh.vertices]
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-06)
bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=1e-06)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
mesh.calc_loop_triangles()
positions = [list(v.co) for v in mesh.vertices]
triangles = [list(t.vertices) for t in mesh.loop_triangles]
weld_record = {
    "tolerance_raw_m": 1e-06,
    "before_vertices": len(before_weld),
    "after_vertices": len(positions),
    "limits": "New canonical Boolean seam topology, with new own triangle IDs. Original union pair lists are retained unchanged.",
}
assert 0 < len(triangles) <= data["triangle_cap"], (
    len(triangles),
    data["triangle_cap"],
)
original = BVHTree.FromPolygons(
    data["positions"], data["triangles"], all_triangles=True
)
source_faces = []
barycentrics = []
distances = []
skin = []
field_details = []


def field_weights(field, position):
    if field["kind"] == "rigid":
        return {field["bones"][0]: 1.0}
    if field["kind"] == "spine":
        spine = field["bones"]
        points = [bones[n] for n in spine]
        for i in range(len(points) - 1):
            if position.y <= points[i + 1].y:
                t = max(
                    0.0,
                    min(
                        1.0,
                        (position.y - points[i].y) / (points[i + 1].y - points[i].y),
                    ),
                )
                return {spine[i]: 1 - t, spine[i + 1]: t}
        return {spine[-1]: 1.0}
    a, b = (Vector(field["a"]), Vector(field["b"]))
    delta = b - a
    t = max(0.0, min(1.0, (position - a).dot(delta) / delta.length_squared))
    if field["bones"][0].startswith(
        ("UpperArm.", "LowerArm.", "UpperLeg.", "LowerLeg.")
    ):
        t = smoothstep((t - 0.65) / 0.35)
    return {field["bones"][0]: 1 - t, field["bones"][1]: t}


def smoothstep(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3 - 2 * value)


def hand_weights(point, side):
    layer = hand_layers[side]
    center = layer["center"]
    radii = layer["radii"]
    wrist = layer["wrist"]
    behind = layer["direction"] * (point.x - bones[wrist].x)
    if behind < -0.012:
        return (None, 0.0)
    normalized = Vector(
        (
            (point.x - center.x) / radii.x,
            (point.y - center.y) / radii.y,
            (point.z - center.z) / radii.z,
        )
    )
    palm_distance = (normalized.length - 1) * min(radii)
    activation = smoothstep(palm_distance / 0.02)
    ranked = []
    for finger in ["Index", "Middle", "Ring", "Pinky", "Thumb"]:
        fields = [
            p["field"]
            for p in parts
            if p["name"].startswith("closed " + finger)
            and p["name"].endswith("." + side)
        ]
        choices = []
        for field in fields:
            if field["kind"] == "segment":
                a, b = (Vector(field["a"]), Vector(field["b"]))
                delta = b - a
                t = max(0.0, min(1.0, (point - a).dot(delta) / delta.length_squared))
                distance = (point - (a + delta * t)).length
                weights = field_weights(field, point)
            else:
                joint = field["bones"][0]
                previous = finger + str(int(joint[len(finger)]) - 1) + "." + side
                a = bones[joint]
                b = a + (a - bones[previous]) * 0.75
                delta = b - a
                t = max(0.0, min(1.0, (point - a).dot(delta) / delta.length_squared))
                distance = (point - (a + delta * t)).length
                weights = {joint: 1.0}
            choices.append((distance, weights))
        ranked.append(min(choices, key=lambda item: item[0]))
    ranked.sort(key=lambda item: item[0])
    activation *= smoothstep((ranked[1][0] - ranked[0][0]) / 0.008)
    values = {wrist: 1 - activation}
    for name, amount in ranked[0][1].items():
        values[name] = values.get(name, 0) + activation * amount
    return (
        {k: v for k, v in values.items() if v > 0},
        smoothstep((behind + 0.012) / 0.024),
    )


for position in positions:
    point = Vector(position)
    nearest, _, face, distance = original.find_nearest(point)
    assert nearest is not None
    a, b, c = [Vector(data["positions"][i]) for i in data["triangles"][face]]
    first, second, to = (b - a, c - a, nearest - a)
    aa, ab, bb = (first.dot(first), first.dot(second), second.dot(second))
    den = aa * bb - ab * ab
    assert den > 1e-18
    u = (bb * to.dot(first) - ab * to.dot(second)) / den
    v = (aa * to.dot(second) - ab * to.dot(first)) / den
    source_faces.append(face)
    barycentrics.append([1 - u - v, u, v])
    distances.append(distance)
    palette = {}
    amount = 0.0
    contributors = []
    for part in parts:
        _, _, _, distance = part["tree"].find_nearest(point)
        weight = max(0.0, 1 - (distance / 0.025) ** 2) ** 2
        if weight <= 0:
            continue
        values = field_weights(part["field"], point)
        contributors.append(part["name"])
        amount += weight
        for name, value in values.items():
            palette[name] = palette.get(name, 0) + weight * value
    assert amount > 0
    values = {k: v / amount for k, v in palette.items() if v > 0}
    for side in ["L", "R"]:
        if any(
            (
                name.startswith(("Wrist", "Index", "Middle", "Ring", "Pinky", "Thumb"))
                and name.endswith("." + side)
                for name in values
            )
        ):
            hand, blend = hand_weights(point, side)
            if hand is not None:
                values = {
                    name: (1 - blend) * values.get(name, 0) + blend * hand.get(name, 0)
                    for name in sorted(set(values) | set(hand))
                }
                values = {k: v for k, v in values.items() if v > 1e-12}
                total = sum(values.values())
                values = {k: v / total for k, v in values.items()}
                contributors.append(
                    "authored Wrist palm/webbing and continuous separated finger branch "
                    + side
                )
    skin.append(values)
    field_details.append(contributors)
candidate = BVHTree.FromPolygons(positions, triangles, all_triangles=True)
old_distances = [candidate.find_nearest(Vector(v))[3] for v in data["positions"]]
record = dict(
    raw_inverse_bind_joint_origins=data["raw_inverse_bind_joint_origins"],
    limb_skin_transition="rigid proximal shaft, smooth distal joint transition over final 35 percent of actual bind segment",
    canonical_planar_cap_retriangulation=cap_record,
    canonical_boolean_seam_weld=weld_record,
    hand_layer_assignment="Wrist-bound palm/webbing, continuous compact activation outside palm and zero branch activation at finger Voronoi ties",
    source_asset=data["source_asset"],
    source_sha256=data["source_sha256"],
    raw_position_units="meters",
    algorithm="authored closed garment Exact Boolean union",
    blender_version=bpy.app.version_string,
    boolean_installed_schema=schema,
    triangle_cap=data["triangle_cap"],
    positions=positions,
    normals=[list(v.normal) for v in mesh.vertices],
    triangles=triangles,
    source_triangles=source_faces,
    source_barycentrics=barycentrics,
    anatomical_skin_fields=skin,
    anatomical_field_contributors=field_details,
    authored_parts=[
        {
            "name": p["name"],
            "field": p["field"],
            "vertices": p["vertices"],
            "triangles": p["triangles"],
        }
        for p in parts
    ],
    authored_torso_profiles=profiles,
    candidate_to_source_max_distance_m=max(distances),
    source_to_candidate_max_distance_m=max(old_distances),
    skin_blend_support_radius_raw_m=0.025,
    limits="New explicitly authored closed garment morphology. Original fragmented surfaces used only for provisional UV/color projection, not a Boolean solid. Source silhouette changes, topological/embedded-rest proof and anatomy skin compatibility still require independent tests. No rig, original five actions or attachments imported/exported/changed; no pose or art approval.",
)
with output.open("x") as f:
    json.dump(record, f)
print(
    json.dumps(
        {
            "vertices": len(positions),
            "triangles": len(triangles),
            "closed_primitive_count": len(parts),
            "candidate_to_source_max_distance_m": max(distances),
            "source_to_candidate_max_distance_m": max(old_distances),
            "maximum_anatomical_field_joint_count": max(map(len, skin)),
        }
    ),
    flush=True,
)
