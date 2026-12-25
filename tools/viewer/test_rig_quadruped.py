"""Verify creator rigging retains accepted surfaces and emits usable skin data."""
import copy
import json
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb
from rig_quadruped import rig, rotate, multiply, two_bone

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def source():
    return (ROOT / "tools/viewer/rigs/source/thaw_grazer.glb").read_bytes()


@pytest.fixture(scope="module")
def profile():
    return json.loads((ROOT / "tools/viewer/rigs/grazer.json").read_text())


@pytest.fixture(scope="module")
def generated(source, profile):
    return unpack_glb(rig(source, profile))


def array(doc, binary, index):
    a = doc["accessors"][index]
    v = doc["bufferViews"][a["bufferView"]]
    width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    return np.frombuffer(binary, dtype={5126: "<f4", 5123: "<u2"}[a["componentType"]],
                         count=a["count"] * width, offset=v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, width)


def test_existing_surface_bytes_and_accessors_are_retained(source, generated):
    original, old = unpack_glb(source)
    doc, binary = generated
    assert binary[:len(old)] == old
    for field in ("materials", "textures", "images", "samplers"):
        assert doc.get(field) == original.get(field)
    assert doc["accessors"][:len(original["accessors"])] == original["accessors"]
    for old_primitive, new_primitive in zip(original["meshes"][0]["primitives"], doc["meshes"][0]["primitives"]):
        assert all(new_primitive["attributes"][k] == v for k, v in old_primitive["attributes"].items())
        assert new_primitive["indices"] == old_primitive["indices"]
        assert new_primitive["material"] == old_primitive["material"]


def test_skin_weights_and_inverse_bind_match_rest_skeleton(generated):
    doc, binary = generated
    skin = doc["skins"][0]
    joints = skin["joints"]
    assert len(joints) == 15
    positions = {joints[0]: np.zeros(3)}
    for index in joints:
        for child in doc["nodes"][index].get("children", []):
            positions[child] = positions[index] + doc["nodes"][child]["translation"]
    inverse = array(doc, binary, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    for index, matrix in zip(joints, inverse):
        rest = np.eye(4); rest[:3, 3] = positions[index]
        np.testing.assert_allclose(rest @ matrix, np.eye(4), atol=1e-6)
    for primitive in doc["meshes"][0]["primitives"]:
        attrs = primitive["attributes"]
        weights = array(doc, binary, attrs["WEIGHTS_0"])
        indices = array(doc, binary, attrs["JOINTS_0"])
        assert np.isfinite(weights).all() and (weights >= 0).all()
        np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-6)
        assert indices.max() < len(joints)


def test_animation_quaternions_are_finite_unit_and_loop(generated):
    doc, binary = generated
    assert [a["name"] for a in doc["animations"]] == ["Idle", "Walk", "Feed"]
    walk_varies = False
    for clip in doc["animations"]:
        for sampler in clip["samplers"]:
            times = array(doc, binary, sampler["input"])[:, 0]
            rotations = array(doc, binary, sampler["output"])
            assert np.isfinite(rotations).all()
            assert np.all(np.diff(times) > 0) and times[0] == 0 and times[-1] == 1
            np.testing.assert_allclose(np.linalg.norm(rotations, axis=1), 1, atol=1e-6)
            np.testing.assert_allclose(rotations[0], rotations[-1], atol=1e-6)
            walk_varies |= clip["name"] == "Walk" and np.ptp(rotations[:, 0]) > .05
    assert walk_varies


def test_two_bone_keeps_reachable_foot_target_and_level_hoof():
    hip, knee, foot = np.array([2., 4., 0.]), np.array([3., 1.5, .5]), np.array([3.5, .1, .9])
    for phase in np.linspace(0, 2 * np.pi, 60):
        target = foot + np.array([0., .6 + .2 * np.sin(phase), .7 * np.cos(phase)])
        upper, lower, hoof = two_bone(hip, knee, foot, target)
        actual = hip + rotate(upper, knee - hip) + rotate(multiply(upper, lower), foot - knee)
        np.testing.assert_allclose(actual, target, atol=1e-6)
        np.testing.assert_allclose(multiply(multiply(upper, lower), hoof), [0, 0, 0, 1], atol=1e-6)


@pytest.mark.parametrize("field,value", [("cycle_seconds", float("nan")), ("stride_fraction", .5),
                                           ("head", [0, 0, float("inf")]), ("front", [[0, .1, 0]] * 3),
                                           ("feed_pitch", [.5, float("nan")]), ("feed_pitch", [.8, .1])])
def test_invalid_profiles_are_refused(source, profile, field, value):
    bad = copy.deepcopy(profile); bad[field] = value
    with pytest.raises(ValueError):
        rig(source, bad)


def test_existing_animation_is_not_overwritten(source, profile):
    doc, binary = unpack_glb(source)
    doc["animations"] = [{"name": "Keep this"}]
    with pytest.raises(ValueError, match="static identity"):
        rig(pack_glb(doc, binary), profile)


def test_unreachable_foot_is_clamped_without_stretching_bones():
    hip, knee, foot = np.array([0., 3., 0.]), np.array([1., 1., 0.]), np.array([1., 0., 0.])
    target = np.array([0., -20., 5.])
    upper, lower, hoof = two_bone(hip, knee, foot, target)
    actual = hip + rotate(upper, knee - hip) + rotate(multiply(upper, lower), foot - knee)
    reach = np.linalg.norm(knee - hip) + np.linalg.norm(foot - knee) - 1e-5
    np.testing.assert_allclose(np.linalg.norm(actual - hip), reach, atol=1e-6)
    np.testing.assert_allclose(multiply(multiply(upper, lower), hoof), [0, 0, 0, 1], atol=1e-6)


def test_feeding_lowers_the_head_without_rotating_the_shell_or_feet(generated):
    doc, binary = generated
    clip = next(c for c in doc['animations'] if c['name'] == 'Feed')
    head = next(channel for channel in clip['channels'] if doc['nodes'][channel['target']['node']]['name'] == 'Head')
    rotations = array(doc, binary, clip['samplers'][head['sampler']]['output'])
    # Positive Z is model forward. A visible bend must lower its snout,
    # while the independently weighted shell and planted feet stay at rest.
    tips = np.array([rotate(q, np.array([0., 0., 6.])) for q in rotations])
    assert tips[:, 1].max() < -2.5
    assert np.ptp(tips[:, 1]) > .5
    for channel in clip['channels']:
        name = doc['nodes'][channel['target']['node']]['name']
        if name.startswith(('Upper', 'Lower', 'Foot')):
            values = array(doc, binary, clip['samplers'][channel['sampler']]['output'])
            np.testing.assert_allclose(values, np.tile([0., 0., 0., 1.], (len(values), 1)), atol=1e-6)


def quadruped(front):
    return dict(RL=0, FL=front, RR=.5, FR=(.5 + front) % 1)


@pytest.mark.parametrize("kind,work,legs,stance,lift", [
    ("grazer", "Feed", quadruped(.25), .60, 1.),
    ("grazer_striking", "Attack", quadruped(.25), .60, 1.),
    ("stalker", "Attack", quadruped(.575), .575, 1.),
    ("seed_carrier", "Feed", quadruped(.25), .70, 1.2),
    ("ore_mite", "Feed", dict(FL=0, MR=0, RL=0, FR=.5, ML=.5, RR=.5), .62, .8),
])
def test_bundled_animals_plant_their_feet(kind, work, legs, stance, lift):
    """Measure the shipped skin in model units after its rig and clips load."""
    doc, binary = unpack_glb((ROOT / f"thaw-viewer/assets/mesh/thaw_{kind}.glb").read_bytes())
    mesh = doc["meshes"][0]
    skin = doc["skins"][0]
    nodes = doc["nodes"]
    parent = {child: i for i, node in enumerate(nodes) for child in node.get("children", [])}
    motion = mesh["extras"]["thaw_motion"]
    assert motion["forward"] == "+Z" and motion["walk_stride"] > 0
    clips = {clip["name"]: clip for clip in doc["animations"]}
    attrs = mesh["primitives"][0]["attributes"]
    position = array(doc, binary, attrs["POSITION"])
    weights = array(doc, binary, attrs["WEIGHTS_0"])
    joints = array(doc, binary, attrs["JOINTS_0"])
    inverse = array(doc, binary, skin["inverseBindMatrices"]).reshape(-1, 4, 4)
    np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-6)
    assert np.all(weights >= 0) and joints.max() < len(skin["joints"])

    for mode in ("Idle", "Walk", work):
        clip = clips[mode]
        times = array(doc, binary, clip["samplers"][0]["input"])[:, 0]
        phase = times.astype(float) / times[-1]
        keys = {}
        for channel in clip["channels"]:
            target = channel["target"]
            sampler = clip["samplers"][channel["sampler"]]
            np.testing.assert_array_equal(times, array(doc, binary, sampler["input"])[:, 0])
            values = array(doc, binary, sampler["output"])
            assert np.isfinite(values).all()
            np.testing.assert_allclose(values[0], values[-1], atol=1e-6)
            keys[target["node"], target["path"]] = values

        def rigid_part(name, mask):
            # Follow an actual contact patch through the exported joint tree.
            node = next(i for i, n in enumerate(nodes) if n["name"] == name)
            joint = skin["joints"].index(node)
            points = position[mask & (joints[:, 0] == joint) & (weights[:, 0] == 1)]
            assert len(points)
            path = points @ inverse[joint, :3, :3] + inverse[joint, 3, :3]
            while node is not None:
                q = keys[node, "rotation"][:, None, :]
                shift = keys.get((node, "translation"), nodes[node]["translation"])
                path = path + 2 * np.cross(q[..., :3], np.cross(q[..., :3], path) + q[..., 3:] * path)
                path += np.asarray(shift)[..., None, :]
                node = parent.get(node)
            return path

        for leg, offset in legs.items():
            soles = rigid_part("Foot" + leg, position[:, 1] < .001)
            assert soles[..., 1].min() > -.0001
            if mode == "Walk":
                # When the viewer advances by one stride, the same patch
                # must stay fixed from contact to toe-off, even over a loop.
                elapsed = np.mod(phase - offset, 1)
                soles[..., 2] += motion["walk_stride"] * elapsed[:, None]
                assert soles[..., 1].min(axis=1).max() > lift
                soles = soles[elapsed <= stance + .00001]
            assert np.abs(soles[..., 1]).max() < .0001
            assert np.ptp(soles, axis=0).max() < .0001
        if mode == "Feed" and kind == "grazer":
            for side in ("L", "R"):
                comb = rigid_part("Rake" + side, position[:, 1] < 3.5)
                assert 0 <= comb[..., 1].min() < .05
                assert comb[..., 1].min(axis=1).max() > .6
