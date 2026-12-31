"""Imported role equipment stays at authored size and preserves suit surfaces."""
import copy
import hashlib
import json
from itertools import product
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_scientist_organic_trio import preserve_surfaces, compact_existing_surveyor
from glb_report import local_matrix
from optimize_glb_png import pack_glb, unpack_glb
from check_closed_body import preserved_rig
from stage_coupled_pose import check_reference, loaded_primitive_name, phase_grid

ROOT = Path(__file__).resolve().parents[2]
PARTS = {
    "surveyor": {
        "S0 shaped telemetry rack", "S0 amber telemetry face", "S0 survey neck",
        "S0 survey head", "S0 dark sensor face", "S0 sensor lip",
        "S0 forearm field scanner", "survey optics", "pressure helmet",
    },
    "biologist": {
        "S2 sample carrier", "S2 mint carrier face", "S2 sealed vessel -1",
        "S2 sealed vessel 1", "S2 mint vessel band -1", "S2 mint vessel band 1",
        "S2 vessel boot -1", "S2 vessel boot 1", "S2 biolab shoulder shield",
        "S2 sample forearm", "pressure helmet",
    },
}


def source(role):
    return (ROOT / f"thaw-viewer/assets/mesh/thaw_scientist_{role}.glb").read_bytes()


@pytest.fixture(scope="module")
def original_pose_source_control():
    from author_closed_suit import read_array, read_suit
    path = ROOT / "thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb"
    document, binary, node, fields, indices, names = read_suit(path)
    identity = np.eye(4).T.ravel().tolist()
    reference = {"tick": 270, "primary": [{}], "station": [{}], "crew": [{
        "owner": 0, "name": loaded_primitive_name(document, node), "positions": fields["POSITION"].tolist(),
        "indices": indices.tolist(), "world_transform": identity,
        "skin": {"joint_indices": fields["JOINTS_0"].tolist(),
                 "joint_weights": fields["WEIGHTS_0"].tolist(),
                 "inverse_bindposes": read_array(document, binary,
                     document["skins"][node["skin"]]["inverseBindMatrices"]).tolist(),
                 "joints": [{"name": name, "world_transform": identity} for name in names]}}]}
    return path, reference


def test_pose_reference_accepts_complete_actual_source_arrays(original_pose_source_control):
    path, reference = original_pose_source_control
    report = check_reference(path, reference)
    assert report["owner"] == 0 and report["triangles"] == 26281
    assert reference["crew"][0]["name"] == "Mesh_0.Material_0"
    assert report["actual_palette_count"] == len(reference["crew"][0]["skin"]["joints"])


def test_loaded_primitive_identity_uses_mesh_and_material_names():
    document = {"meshes": [{"primitives": [{"material": 0}]}], "materials": [{}]}
    node = {"mesh": 0, "name": "authored parent label"}
    assert loaded_primitive_name(document, node) == "Mesh"
    document["meshes"][0]["name"] = "body mesh"
    assert loaded_primitive_name(document, node) == "body mesh"
    document["materials"][0]["name"] = "suit material"
    assert loaded_primitive_name(document, node) == "body mesh.suit material"


@pytest.mark.parametrize("defect", ["owner", "primitive_name", "topology", "palette", "bind", "weights", "matrix", "tick"])
def test_pose_reference_refuses_false_loaded_match(original_pose_source_control, defect):
    path, original = original_pose_source_control
    reference = copy.deepcopy(original)
    body = reference["crew"][0]
    if defect == "owner":
        body["owner"] = 1
    elif defect == "primitive_name":
        body["name"] = "surveyor organic pressure suit"
    elif defect == "topology":
        body["indices"][0], body["indices"][1] = body["indices"][1], body["indices"][0]
    elif defect == "palette":
        body["skin"]["joints"].reverse()
    elif defect == "bind":
        body["skin"]["inverse_bindposes"][0][12] += 0.01
    elif defect == "weights":
        body["skin"]["joint_weights"][0][0] += 0.01
    elif defect == "matrix":
        body["skin"]["joints"][0]["world_transform"][3] = 1
    else:
        reference["tick"] = 240
    with pytest.raises(ValueError):
        check_reference(path, reference)


def test_phase_grid_is_source_clock_and_refuses_out_of_interval_work():
    ticks = phase_grid()
    assert ticks == [180, 195, 210, 225, 240, 255, 270, 285, 300, 315, 330, 345, 358]
    with pytest.raises(ValueError):
        phase_grid(180, 230)
    with pytest.raises(ValueError):
        phase_grid(step=1)


@pytest.mark.parametrize("field, defect", [
    ("joint_indices", "wrap"), ("indices", "wrap"),
    ("joint_indices", "negative"), ("indices", "negative"),
    ("joint_indices", "fractional"), ("indices", "fractional"),
    ("joint_indices", "nan"), ("joint_indices", "infinity"),
    ("joint_indices", "boolean"), ("indices", "boolean"),
])
def test_pose_reference_refuses_integer_aliases(original_pose_source_control, field, defect):
    path, original = original_pose_source_control
    reference = copy.deepcopy(original)
    body = reference["crew"][0]
    values = body["skin"][field][0] if field == "joint_indices" else body[field]
    if defect == "wrap":
        # The uint16 joint slot used to wrap; indices must also retain identity.
        values[0] += 65536 if field == "joint_indices" else 2**32
    else:
        values[0] = {"negative": -1, "fractional": 0.5, "nan": float("nan"),
                     "infinity": float("inf"), "boolean": True}[defect]
    with pytest.raises(ValueError):
        check_reference(path, reference)


@pytest.mark.parametrize("defect", ["rig", "clip", "equipment", "body_owner", "binary"])
def test_optional_body_preservation_refuses_other_changes(tmp_path, defect):
    original = tmp_path / "source.glb"
    original.write_bytes(source("surveyor"))
    document, binary = unpack_glb(original.read_bytes())
    binary = bytearray(binary)
    if defect == "rig":
        document["skins"][0]["joints"].reverse()
    elif defect == "clip":
        document["animations"][0]["name"] = "wrong clip"
    elif defect == "equipment":
        node = next(n for n in document["nodes"] if n.get("name", "").startswith("S0 "))
        node["translation"] = [0, 1, 0]
    elif defect == "body_owner":
        node = next(n for n in document["nodes"] if n.get("name", "").endswith("pressure suit"))
        node["name"] = "wrong body owner"
    else:
        binary[0] ^= 1
    candidate = tmp_path / "changed.glb"
    candidate.write_bytes(pack_glb(document, bytes(binary)))
    with pytest.raises(ValueError, match="changed"):
        preserved_rig(original, candidate)


def test_optional_body_preservation_accepts_only_body_array_redirection(tmp_path):
    original = tmp_path / "source.glb"
    original.write_bytes(source("surveyor"))
    document, binary = unpack_glb(original.read_bytes())
    node = next(n for n in document["nodes"] if n.get("name", "").endswith("pressure suit"))
    body = document["meshes"][node["mesh"]]["primitives"][0]
    # Redirection is allowed; the separate full raw checker owns its geometry.
    accessor = copy.deepcopy(document["accessors"][body["attributes"]["POSITION"]])
    body["attributes"]["POSITION"] = len(document["accessors"])
    document["accessors"].append(accessor)
    candidate = tmp_path / "body.glb"
    candidate.write_bytes(pack_glb(document, binary))
    assert preserved_rig(original, candidate)["preserved_rig_clips_equipment_and_document"]


def array(doc, binary, index):
    accessor = doc["accessors"][index]
    view = doc["bufferViews"][accessor["bufferView"]]
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[accessor["type"]]
    dtype = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[accessor["componentType"]])
    return np.ndarray(
        (accessor["count"], width), dtype=dtype, buffer=binary,
        offset=view.get("byteOffset", 0) + accessor.get("byteOffset", 0),
        strides=(view.get("byteStride", width * dtype.itemsize), dtype.itemsize),
    ).copy()


@pytest.mark.parametrize("role", PARTS)
@pytest.mark.parametrize("defect", [
    "name", "mesh_transform", "joint_order", "bind_data", "clip_time",
    "clip_pose", "mesh_name", "primitive_count", "missing_normal", "weights",
    "joint_index", "topology", "vertex_count", "body_position",
])
def test_contract_change_refused_before_output(tmp_path, role, defect):
    original = tmp_path / "original.glb"
    original.write_bytes(source(role))
    doc, raw = unpack_glb(source(role))
    binary = bytearray(raw)
    node = next(n for n in doc["nodes"] if n.get("name", "").startswith(("S0 ", "S2 ")))
    primitive = doc["meshes"][node["mesh"]]["primitives"][0]

    def change(index):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        dtype = np.dtype({5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[accessor["componentType"]])
        value = np.ndarray((1,), dtype=dtype, buffer=binary,
                           offset=view.get("byteOffset", 0) + accessor.get("byteOffset", 0))
        value[0] += 1

    if defect == "name":
        node["name"] = "missing attachment"
    elif defect == "mesh_transform":
        node["scale"] = [2, 2, 2]
    elif defect == "joint_order":
        doc["skins"][0]["joints"].reverse()
    elif defect == "bind_data":
        change(doc["skins"][0]["inverseBindMatrices"])
    elif defect == "clip_time":
        change(doc["animations"][0]["samplers"][0]["input"])
    elif defect == "clip_pose":
        change(doc["animations"][0]["samplers"][0]["output"])
    elif defect == "mesh_name":
        doc["meshes"][node["mesh"]]["name"] = "unmatched"
    elif defect == "primitive_count":
        doc["meshes"][node["mesh"]]["primitives"].append(copy.deepcopy(primitive))
    elif defect == "missing_normal":
        del primitive["attributes"]["NORMAL"]
    elif defect == "weights":
        change(primitive["attributes"]["WEIGHTS_0"])
    elif defect == "joint_index":
        change(primitive["attributes"]["JOINTS_0"])
    elif defect == "topology":
        change(primitive["indices"])
    elif defect == "vertex_count":
        doc["accessors"][primitive["attributes"]["POSITION"]]["count"] += 1
    elif defect == "body_position":
        body = next(n for n in doc["nodes"] if n.get("name", "").endswith("pressure suit"))
        change(doc["meshes"][body["mesh"]]["primitives"][0]["attributes"]["POSITION"])
    bad = tmp_path / "bad.glb"
    bad.write_bytes(pack_glb(doc, bytes(binary)))
    output = tmp_path / "must-not-exist.glb"
    with pytest.raises(ValueError, match="surface preservation"):
        preserve_surfaces(bad, original, output)
    assert not output.exists()


def add_attribute(doc, binary, primitive, name, value):
    count = doc["accessors"][primitive["attributes"]["POSITION"]]["count"]
    values = np.tile(np.array(value, dtype="<f4"), (count, 1))
    binary.extend(b"\0" * (-len(binary) % 4))
    start = len(binary)
    binary.extend(values.tobytes())
    view = len(doc["bufferViews"])
    doc["bufferViews"].append({"buffer": 0, "byteOffset": start, "byteLength": values.nbytes, "target": 34962})
    index = len(doc["accessors"])
    doc["accessors"].append({"bufferView": view, "componentType": 5126, "type": "VEC4", "count": count})
    primitive["attributes"][name] = index
    doc["buffers"][0]["byteLength"] = len(binary)


def test_corrected_tangent_direction_and_handedness_copied(tmp_path):
    old, old_binary = unpack_glb(source("biologist"))
    new, new_binary = unpack_glb(source("biologist"))
    old_binary, new_binary = bytearray(old_binary), bytearray(new_binary)
    node = next(n for n in old["nodes"] if n.get("name", "").startswith("S2 "))
    index = node["mesh"]
    add_attribute(old, old_binary, old["meshes"][index]["primitives"][0], "TANGENT", [1, 0, 0, 1])
    add_attribute(new, new_binary, new["meshes"][index]["primitives"][0], "TANGENT", [0, 1, 0, -1])
    original = tmp_path / "old.glb"
    original.write_bytes(pack_glb(old, bytes(old_binary)))
    generated = tmp_path / "new.glb"
    generated.write_bytes(pack_glb(new, bytes(new_binary)))
    output = tmp_path / "result.glb"
    preserve_surfaces(generated, original, output)
    doc, binary = unpack_glb(output.read_bytes())
    actual = array(doc, binary, doc["meshes"][index]["primitives"][0]["attributes"]["TANGENT"])
    np.testing.assert_array_equal(actual, np.tile([0, 1, 0, -1], (len(actual), 1)))
    assert doc["materials"] == old["materials"] and binary[:len(old_binary)] == old_binary


@pytest.mark.parametrize("role", PARTS)
def test_preservation_keeps_body_and_tuned_surface_bytes(tmp_path, role):
    original = tmp_path / "original.glb"
    original.write_bytes(source(role))
    output = tmp_path / "candidate.glb"
    preserve_surfaces(original, original, output)
    before, old_binary = unpack_glb(original.read_bytes())
    after, binary = unpack_glb(output.read_bytes())
    assert binary[:len(old_binary)] == old_binary
    for field in ("nodes", "skins", "animations", "scenes", "materials", "textures", "images", "samplers"):
        assert before.get(field) == after.get(field)
    body = next(n for n in before["nodes"] if n.get("name", "").endswith("pressure suit"))
    assert before["meshes"][body["mesh"]] == after["meshes"][body["mesh"]]


def interpolate_rotation(a, b, t):
    dot = a @ b
    if dot < 0:
        b, dot = -b, -dot
    if dot > .9995:
        q = a + t * (b - a)
    else:
        angle = np.arccos(np.clip(dot, -1, 1))
        q = (np.sin((1 - t) * angle) * a + np.sin(t * angle) * b) / np.sin(angle)
    return q / np.linalg.norm(q)


def world_matrices(doc, binary, clip=None, at=0):
    nodes = copy.deepcopy(doc["nodes"])
    if clip is not None:
        for channel in clip["channels"]:
            sampler = clip["samplers"][channel["sampler"]]
            times = array(doc, binary, sampler["input"])[:, 0]
            values = array(doc, binary, sampler["output"])
            interpolation = sampler.get("interpolation", "LINEAR")
            assert interpolation in {"LINEAR", "STEP"}
            hi = min(max(np.searchsorted(times, at, side="right"), 1), len(times) - 1)
            lo = hi - 1
            alpha = np.clip((at - times[lo]) / (times[hi] - times[lo]), 0, 1)
            path = channel["target"]["path"]
            if interpolation == "STEP":
                value = values[lo]
            elif path == "rotation":
                value = interpolate_rotation(values[lo], values[hi], alpha)
            else:
                value = values[lo] * (1 - alpha) + values[hi] * alpha
            nodes[channel["target"]["node"]][path] = value.tolist()
    parents = {child: i for i, node in enumerate(nodes) for child in node.get("children", [])}
    cache = {}

    def world(i):
        if i not in cache:
            local = np.array(local_matrix(nodes[i])).reshape(4, 4).T
            cache[i] = world(parents[i]) @ local if i in parents else local
        return cache[i]

    return [world(i) for i in range(len(nodes))]


def test_survey_neck_reaches_both_the_pack_and_the_sensor():
    # The clip test below checks all three pieces stay on the same joint.
    doc, binary = unpack_glb(source("surveyor"))

    def vertices(name):
        node, = (n for n in doc["nodes"] if n.get("name") == name)
        primitive, = doc["meshes"][node["mesh"]]["primitives"]
        return array(doc, binary, primitive["attributes"]["POSITION"])

    neck = vertices("S0 survey neck")
    for name, bevel in (("S0 shaped telemetry rack", .07), ("S0 survey head", .045)):
        points = vertices(name)
        low, high = points.min(axis=0), points.max(axis=0)
        # Inside a rounded box, even allowing for the bevels at each corner.
        core = np.clip(neck, low + bevel, high - bevel)
        assert np.linalg.norm(neck - core, axis=1).min() < bevel - .005, name


@pytest.mark.parametrize("role", PARTS)
def test_named_equipment_uses_authored_meters_in_rest_and_five_clips(role):
    doc, binary = unpack_glb(source(role))
    named = {n["name"] for n in doc["nodes"] if "mesh" in n}
    assert named == PARTS[role] | {f"{role} organic pressure suit"}
    assert {a["name"] for a in doc["animations"]} == {
        "CharacterArmature|Idle_Neutral", "CharacterArmature|Interact",
        "CharacterArmature|Punch_Right", "CharacterArmature|Walk", "CharacterArmature|Wave",
    }
    # Authored box dimensions in world meters, converted from Blender Z-up.
    if role == "biologist":
        representative = "S2 biolab shoulder shield"
        low, high = [.195, 1.405, -.145], [.445, 1.555, .115]
    else:
        representative = "S0 shaped telemetry rack"
        low, high = [-.21, 1.03, -.37], [.21, 1.47, -.17]
    corners = np.array(list(product(*zip(low, high))))
    cases = [(None, 0)]
    for clip in doc["animations"]:
        end = max(float(array(doc, binary, s["input"])[-1, 0]) for s in clip["samplers"])
        cases.extend((clip, t) for t in np.linspace(0, end, 5))
    for clip, time in cases:
        world = world_matrices(doc, binary, clip, time)
        for node in doc["nodes"]:
            if node.get("name") not in PARTS[role]:
                continue
            skin = doc["skins"][node["skin"]]
            inverse = array(doc, binary, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
            joint = np.array([world[j] @ bind for j, bind in zip(skin["joints"], inverse, strict=True)])
            expected_bone = "LowerArm.R" if "forearm" in node["name"] else "Chest"
            if node["name"] == "pressure helmet":
                expected_bone = "Head"
            expected = next(i for i, j in enumerate(skin["joints"]) if doc["nodes"][j]["name"] == expected_bone)
            for primitive in doc["meshes"][node["mesh"]]["primitives"]:
                attrs = primitive["attributes"]
                positions = array(doc, binary, attrs["POSITION"])
                ids = array(doc, binary, attrs["JOINTS_0"]).astype(int)
                weights = array(doc, binary, attrs["WEIGHTS_0"])
                assert (ids[weights > 0] == expected).all()
                assert (weights.max(axis=1) == 1).all()
                np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-6)
                posed = np.einsum("nvab,nb,nv->na", joint[ids], np.c_[positions, np.ones(len(positions))], weights)[:, :3]
                assert np.isfinite(posed).all()
                if node["name"] == representative:
                    expected_corners = (joint[expected] @ np.c_[corners, np.ones(8)].T).T[:, :3]
                    assert (posed >= expected_corners.min(axis=0) - 2e-6).all()
                    assert (posed <= expected_corners.max(axis=0) + 2e-6).all()
                    if clip is None:
                        np.testing.assert_allclose(posed.min(axis=0), low, atol=2e-6)
                        np.testing.assert_allclose(posed.max(axis=0), high, atol=2e-6)
def test_exact_surface_rejects_shared_edge_backfold():
    from embedded_surface import inspect_intersections

    points = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, .25, 0]]
    result = inspect_intersections(points, [[0, 1, 2], [1, 0, 3]])
    assert result["coplanar_positive_area_overlap_pair_ids"] == [[0, 1]]


def test_exact_surface_finds_sub_epsilon_interior_crossing():
    from embedded_surface import inspect_intersections

    depth = 2**-40
    points = [[-1, -1, 0], [1, -1, 0], [0, 1, 0],
              [0, 0, -depth], [0, .5, depth], [.25, 0, depth]]
    result = inspect_intersections(points, [[0, 1, 2], [3, 4, 5]])
    assert result["strict_noncoplanar_interior_pair_ids"] == [[0, 1]]


def test_exact_surface_keeps_nonindexed_touch_separate():
    from embedded_surface import inspect_intersections

    points = [[0, 0, 0], [1, 0, 0], [0, 1, 0],
              [0, 0, 0], [-1, 0, 0], [0, -1, 0]]
    result = inspect_intersections(points, [[0, 1, 2], [3, 4, 5]])
    assert result["unexpected_contact_pair_ids"] == [[0, 1]]
    assert result["coplanar_positive_area_overlap_pair_ids"] == []


def test_closed_surface_requires_full_oriented_vertex_links():
    from author_closed_suit import require_closed_embedded_surface

    points = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    faces = np.array([[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]])
    result = require_closed_embedded_surface(points, faces)
    assert result["unexpected_contact_pair_ids"] == []
    with pytest.raises(ValueError, match="two-face"):
        require_closed_embedded_surface(points, faces[:-1])
    reversed_face = faces.copy()
    reversed_face[0] = reversed_face[0, ::-1]
    with pytest.raises(ValueError, match="oriented"):
        require_closed_embedded_surface(points, reversed_face)
    # Two otherwise closed bodies touching at one indexed vertex have a
    # disconnected vertex link, even though every edge has two faces.
    more_points = np.r_[points, -points[1:]]
    more_faces = np.r_[faces, np.array([[0, 5, 4], [0, 4, 6], [4, 5, 6], [5, 0, 6]])]
    with pytest.raises(ValueError, match="vertex links"):
        require_closed_embedded_surface(more_points, more_faces)


def test_source_projection_resolves_face_edge_and_vertex():
    from author_closed_suit import closest_triangle_barycentric

    triangle = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
    np.testing.assert_allclose(closest_triangle_barycentric([.2, .3, 1], triangle), [.5, .2, .3])
    np.testing.assert_allclose(closest_triangle_barycentric([.5, -.001, 0], triangle), [.5, .5, 0])
    np.testing.assert_allclose(closest_triangle_barycentric([-1, -1, 0], triangle), [1, 0, 0])


def _closed_suit_input(tmp_path):
    from author_closed_suit import read_suit, closest_triangle_barycentric

    source = Path(__file__).resolve().parents[2]/"thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb"
    doc, raw, node, fields, indices, names = read_suit(source)
    first = fields["POSITION"][indices[0]].astype(float)
    positions = first + np.array([[0, 0, 0], [.002, 0, 0], [0, .002, 0], [0, 0, .002]])
    triangle = fields["POSITION"][indices[:3]]
    data = dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                raw_position_units="meters", algorithm="authored closed garment Exact Boolean union",
                positions=positions.tolist(), normals=[[0, 0, 1]]*4,
                triangles=[[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]],
                source_triangles=[0]*4,
                source_barycentrics=[closest_triangle_barycentric(point, triangle).tolist()
                                     for point in positions],
                anatomical_skin_fields=[{"Hips": 1.} for _ in positions],
                source_to_candidate_max_distance_m=1.)
    geometry = tmp_path/"geometry.json"
    geometry.write_text(json.dumps(data))
    return source, geometry, data, doc, raw, node


def test_closed_suit_appends_surface_without_rig_roundtrip(tmp_path):
    from author_closed_suit import apply_closed_surface

    source, geometry, _, old, raw, node = _closed_suit_input(tmp_path)
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    output = tmp_path/"candidate.glb"
    report = apply_closed_surface(source, geometry, output, .01)
    new, new_raw = unpack_glb(output.read_bytes())
    assert new_raw[:len(raw)] == raw
    restored = copy.deepcopy(new)
    restored["meshes"][node["mesh"]] = old["meshes"][node["mesh"]]
    for key in ("accessors", "bufferViews", "buffers"):
        restored[key] = old[key]
    assert restored == old
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original_hash
    assert report["discarded_four_influence_mass"] == 0
    assert report["rest_surface_contact_pairs"] == 0
    candidate_hash = hashlib.sha256(output.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="output already exists"):
        apply_closed_surface(source, geometry, output, .01)
    assert hashlib.sha256(output.read_bytes()).hexdigest() == candidate_hash


@pytest.mark.parametrize("defect", ["source", "influences", "silhouette", "open"])
def test_closed_suit_rejects_incompatible_inputs_before_output(tmp_path, defect):
    from author_closed_suit import apply_closed_surface

    source, geometry, data, _, _, _ = _closed_suit_input(tmp_path)
    bound = .01
    if defect == "source":
        data["source_sha256"] = "incorrect"
    elif defect == "influences":
        data["anatomical_skin_fields"][0] = {name: .2 for name in
                                             ["Hips", "Abdomen", "Torso", "Chest", "Neck"]}
    elif defect == "silhouette":
        bound = .0001
    elif defect == "open":
        data["triangles"].pop()
    geometry.write_text(json.dumps(data))
    output = tmp_path/"rejected.glb"
    with pytest.raises(ValueError):
        apply_closed_surface(source, geometry, output, bound)
    assert not output.exists()


def test_constant_affine_skin_preserves_surface_winding_and_edges():
    from author_closed_suit import inspect_skin_deformation

    points = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
    faces = np.array([[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]])
    affine = np.diag([2., 3., 4., 1.])
    affine[:3, 3] = [10, 20, 30]
    result = inspect_skin_deformation(points, faces, np.tile(affine, (4, 1, 1)))
    assert result["vertices"] == 4 and result["triangles"] == 4
    assert result["reference_normal_fold_triangle_ids"] == []
    assert result["surface_intersections"]["unexpected_contact_pair_ids"] == []
    assert result["maximum_edge_weight_change_term_world_units"] == 0
    assert result["maximum_edge_decomposition_error_world_units"] == 0


def test_positive_vertex_blends_can_fold_without_a_surface_crossing():
    from author_closed_suit import inspect_skin_deformation

    points = [[0, 0, 0], [1, 0, 0], [0, 1, 0]]
    blends = np.tile(np.eye(4), (3, 1, 1))
    blends[1, 0, 3] = -2
    result = inspect_skin_deformation(points, [[0, 1, 2]], blends)
    assert result["nonpositive_vertex_blend_determinant_ids"] == []
    assert result["reference_normal_fold_triangle_ids"] == [0]
    assert result["surface_intersections"]["unexpected_contact_pair_ids"] == []
    assert result["maximum_edge_weight_change_term_world_units"] == 2
    assert result["maximum_edge_decomposition_error_world_units"] == 0


def test_skin_deformation_retains_collapsed_face_denominator():
    from author_closed_suit import inspect_skin_deformation

    blends = np.tile(np.eye(4), (3, 1, 1))
    blends[1, 0, 3] = -1
    result = inspect_skin_deformation([[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]], blends)
    assert result["triangles"] == 1
    assert result["collapsed_posed_triangle_ids"] == [0]
    assert result["reference_normal_fold_triangle_ids"] == []
    assert result["surface_intersections"] is None
    assert result["surface_intersections_unavailable_reason"]


@pytest.mark.parametrize("defect", ["source", "indices", "missing_bone", "matrix"])
def test_pose_diagnosis_refuses_mixed_loaded_inputs(tmp_path, defect):
    from author_closed_suit import apply_closed_surface, read_suit, read_array, diagnose_suit_pose

    original, geometry, _, _, _, _ = _closed_suit_input(tmp_path)
    source = tmp_path / "candidate.glb"
    apply_closed_surface(original, geometry, source, .01)
    doc, raw, node, _, indices, names = read_suit(source)
    binds = read_array(doc, raw, doc["skins"][node["skin"]]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    frames = {name: np.linalg.inv(bind).T.ravel().tolist() for name, bind in zip(names, binds)}
    reference = {"actual_loaded_source_path": str(source), "meshes": [{"mesh": node["name"], "source_indices": indices.tolist()}]}
    valid = diagnose_suit_pose(source, reference, frames)
    assert valid["triangles"] == 4 and valid["reference_normal_fold_triangle_ids"] == []
    if defect == "source":
        reference["actual_loaded_source_path"] = str(original)
    elif defect == "indices":
        reference["meshes"][0]["source_indices"].pop()
    elif defect == "missing_bone":
        frames.pop(names[0])
    else:
        frames[names[0]] = [0] * 16
    with pytest.raises(ValueError):
        diagnose_suit_pose(source, reference, frames)


def _original_sensor_fixture(tmp_path):
    # A small original-size sensor and body isolate the migration from the
    # already compact asset shipped by the repository.
    names = ["S0 survey neck", "S0 survey head", "S0 dark sensor face", "S0 sensor lip", "surveyor organic pressure suit"]
    document = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": 24}],
                "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 24}],
                "accessors": [{"bufferView": 0, "componentType": 5126, "count": 2,
                               "type": "VEC3", "min": [-.515, 1.74, -.165], "max": [-.145, 1.94, .065]}],
                "materials": [{"name": "tuned paint", "pbrMetallicRoughness": {"metallicFactor": .5}}],
                "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "material": 0}]} for _ in names],
                "nodes": [{"name": name, "mesh": i, "skin": 0} for i, name in enumerate(names)] + [{"name": "Chest"}],
                "skins": [{"joints": [5]}], "scenes": [{"nodes": list(range(6))}], "scene": 0}
    binary = np.array([[-.515, 1.74, -.165], [-.145, 1.94, .065]], dtype="<f4").tobytes()
    original = tmp_path / "original.glb"
    original.write_bytes(pack_glb(document, binary))
    return original, document, binary


def test_compact_sensor_keeps_the_suit_and_painted_binding_bytes(tmp_path):
    original, document, binary = _original_sensor_fixture(tmp_path)
    output = tmp_path / "compact.glb"
    compact_existing_surveyor(original, output)
    after, data = unpack_glb(output.read_bytes())
    assert data[:len(binary)] == binary
    for field in ("nodes", "skins", "materials", "scenes", "scene"):
        assert after[field] == document[field]
    body = after["meshes"][4]["primitives"][0]
    assert body == document["meshes"][4]["primitives"][0]
    head = after["meshes"][1]["primitives"][0]
    positions = array(after, data, head["attributes"]["POSITION"])
    assert positions[:, 1].max() == pytest.approx(1.82)
    assert np.ptp(positions[:, 0]) == pytest.approx(.2775)
    assert head["material"] == 0
    refused = tmp_path / "must-not-exist.glb"
    with pytest.raises(ValueError, match="already compact"):
        compact_existing_surveyor(output, refused)
    assert not refused.exists()
    after["nodes"] = after["nodes"][1:]
    output.write_bytes(pack_glb(after, data))
    with pytest.raises(ValueError, match="four original"):
        compact_existing_surveyor(output, refused)
    assert not refused.exists()


@pytest.mark.parametrize("unsupported", ["sparse", "morph"])
def test_compaction_refuses_untransformed_sensor_overrides(tmp_path, unsupported):
    original, document, binary = _original_sensor_fixture(tmp_path)
    if unsupported == "sparse":
        # A valid redundant override leaves the original rendered geometry
        # unchanged, but must not survive unscaled on the smaller sensor.
        document["bufferViews"].extend([
            {"buffer": 0, "byteOffset": len(binary), "byteLength": 1},
            {"buffer": 0, "byteOffset": len(binary) + 4, "byteLength": 12},
        ])
        binary += b"\0\0\0\0" + binary[:12]
        document["buffers"][0]["byteLength"] = len(binary)
        document["accessors"][0]["sparse"] = {
            "count": 1, "indices": {"bufferView": 1, "componentType": 5121},
            "values": {"bufferView": 2},
        }
    else:
        document["meshes"][1]["primitives"][0]["targets"] = [{"POSITION": 0}]
        document["meshes"][1]["weights"] = [0.0]
    original.write_bytes(pack_glb(document, binary))
    output = tmp_path / "must-not-exist.glb"
    with pytest.raises(ValueError, match="dense|morphing"):
        compact_existing_surveyor(original, output)
    assert not output.exists()


def test_field_glove_closes_as_a_right_hand_around_the_sampler():
    data = (ROOT / "thaw-viewer/assets/mesh/thaw_field_forearm.glb").read_bytes()
    doc, _ = unpack_glb(data)
    pivots = {node["name"]: np.array(node["translation"])
              for node in doc["nodes"] if "translation" in node}
    # The index sits nearest the head. With the thumb pointing that way,
    # each proximal finger curls in the positive sense around the shaft.
    # `GRIP_AXIS` in ego.rs: the shaft under the fingers.
    axis = np.array([-0.013974, 0.995978, -0.088502])
    assert np.dot(pivots["finger 3"] - pivots["finger 0"], axis) > 0.5
    for i in range(4):
        base = pivots[f"finger {i}"]
        bend = pivots[f"finger {i} tip"]
        assert np.dot(np.cross(base, bend), axis) > 0.02
        assert np.dot(np.cross(pivots["opposing thumb"], base), axis) > 0.02


@pytest.mark.parametrize("role", PARTS)
def test_wrist_reader_is_seated_on_the_lower_arm(role):
    """A correctly weighted reader can still float below the sleeve."""
    doc, binary = unpack_glb(source(role))
    suit, = (n for n in doc["nodes"] if n.get("name", "").endswith("organic pressure suit"))
    reader, = (n for n in doc["nodes"] if "forearm" in n.get("name", ""))
    body = doc["meshes"][suit["mesh"]]["primitives"][0]["attributes"]
    sleeve = array(doc, binary, body["POSITION"])
    pieces = doc["meshes"][reader["mesh"]]["primitives"]
    device = np.vstack([array(doc, binary, p["attributes"]["POSITION"]) for p in pieces])
    # Along the forearm as it is bound, whichever way the arm hangs there.
    skin = doc["skins"][suit["skin"]]
    names = [doc["nodes"][i]["name"] for i in skin["joints"]]
    binds = array(doc, binary, skin["inverseBindMatrices"]).reshape(-1, 4, 4)
    elbow, wrist = (np.linalg.inv(binds[names.index(n)].T)[:3, 3]
                    for n in ("LowerArm.R", "Wrist.R"))
    down = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    middle = (device @ down).min() / 2 + (device @ down).max() / 2
    sleeve = sleeve[np.abs(sleeve @ down - middle) < .095]
    # Sample across the cuff to catch either end pulling free.
    for x in (-.055, .055):
        end = device[np.abs(device @ down - middle - x) < .025]
        distance = np.linalg.norm(end[:, None] - sleeve[None], axis=-1)
        assert distance.min() < .012
