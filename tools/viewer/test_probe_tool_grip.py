"""Actual loaded geometry protects against false contact from nominal endpoints."""

import json
import math
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from probe_tool_grip import probe, scene_triangles


def fixture_glb(tmp_path, *, parent=None, child=None, skin=False, mode=4, mutate=None):
    positions = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (99, 99, 99)]
    binary = b''.join(struct.pack('<fff', *p) for p in positions) + struct.pack('<HHH', 0, 1, 2)
    nodes = [{'children': [1], **(parent or {})}, {'mesh': 0, **(child or {})}]
    if skin:
        nodes[1]['skin'] = 0
    doc = {
        'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
        'nodes': nodes, 'buffers': [{'byteLength': len(binary)}],
        'bufferViews': [{'buffer': 0, 'byteOffset': 0, 'byteLength': 48},
                        {'buffer': 0, 'byteOffset': 48, 'byteLength': 6}],
        'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 4, 'type': 'VEC3'},
                      {'bufferView': 1, 'componentType': 5123, 'count': 3, 'type': 'SCALAR'}],
        'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1, 'mode': mode}]}],
    }
    if mutate:
        mutate(doc)
    encoded = json.dumps(doc).encode()
    encoded += b' ' * (-len(encoded) % 4)
    binary += b'\0' * (-len(binary) % 4)
    chunks = struct.pack('<I4s', len(encoded), b'JSON') + encoded
    chunks += struct.pack('<I4s', len(binary), b'BIN\0') + binary
    path = tmp_path / 'tool.glb'
    path.write_bytes(b'glTF' + struct.pack('<II', 2, 12 + len(chunks)) + chunks)
    return path


def test_radius_rejects_every_rotation_and_ignores_unused_vertices(tmp_path):
    path = fixture_glb(tmp_path)
    a = probe(path, (0, 0, 0), (4, 0, 0))
    b = probe(path, (0, 0, 0), (4, 0, 0), (0, 0, 1, 0))
    assert a['triangles'] == 1
    assert a['loaded_radius_about_grip'] == b['loaded_radius_about_grip'] == 1
    assert 3 - 1e-12 <= a['rotation_independent_gap_lower_bound'] <= 3
    assert 3 - 1e-12 <= b['rotation_independent_gap_lower_bound'] <= 3
    assert a['inherited_wrist_triangle_gap'] == 3
    assert b['inherited_wrist_triangle_gap'] == 4
    assert a['radius_rejects_contact'] and b['radius_rejects_contact']


def test_actual_surface_contact_and_inconclusive_radius_are_distinct(tmp_path):
    path = fixture_glb(tmp_path)
    touching = probe(path, (0, 0, 0), (.25, .25, 0))
    not_touching = probe(path, (0, 0, 0), (.25, .25, .5))
    assert touching['inherited_wrist_triangle_gap'] == 0
    assert not_touching['inherited_wrist_triangle_gap'] == .5
    assert touching['rotation_independent_gap_lower_bound'] == not_touching['rotation_independent_gap_lower_bound'] == 0
    assert not touching['radius_rejects_contact'] and not not_touching['radius_rejects_contact']


def test_parent_scale_rotation_translation_and_authored_local_grip(tmp_path):
    path = fixture_glb(tmp_path, parent={'translation': [0, 0, 3], 'scale': [2, 2, 2]},
                       child={'rotation': [0, 0, math.sqrt(.5), math.sqrt(.5)]})
    triangles = scene_triangles(path)
    assert triangles.shape == (1, 3, 3)
    assert triangles[0].reshape(-1).tolist() == pytest.approx([0, 0, 3, 0, 2, 3, -2, 0, 3])
    result = probe(path, (10, 0, 0), (10, 1, 0), local_grip=(0, 0, 3))
    assert result['loaded_radius_about_grip'] == pytest.approx(2)
    assert result['inherited_wrist_triangle_gap'] == pytest.approx(0)


@pytest.mark.parametrize('kwargs', [{'skin': True}, {'mode': 5}])
def test_refuses_geometry_without_a_supported_actual_pose(tmp_path, kwargs):
    with pytest.raises(ValueError):
        scene_triangles(fixture_glb(tmp_path, **kwargs))


@pytest.mark.parametrize('kwargs', [{'rotation': (0, 0, 0, 2)}, {'target': (0, 0, math.inf)}])
def test_refuses_nonrigid_or_nonfinite_wrist_inputs(tmp_path, kwargs):
    values = dict(wrist=(0, 0, 0), target=(0, 0, 0))
    values.update(kwargs)
    with pytest.raises(ValueError):
        probe(fixture_glb(tmp_path), **values)


def test_bundled_instrument_has_a_real_grip_radius():
    path = Path(__file__).resolve().parents[2] / 'thaw-viewer/assets/mesh/thaw_field_instrument.glb'
    result = probe(path, (0, 0, 0), (3.17429095, 0, 0))
    # The outer shoes surround the sample contact. Keep the actual cup
    # inside the commissioned reach even as the gauge geometry changes.
    tip = probe(path, (0, 0, 0), (-.3, .42, -1.9))
    assert tip['inherited_wrist_triangle_gap'] < .005
    assert result['loaded_radius_about_grip'] == pytest.approx(2.00789719)
    assert result['rotation_independent_gap_lower_bound'] == pytest.approx(1.16639376)
    assert result['radius_rejects_contact']


def test_matrix_hierarchy_uses_actual_loaded_coordinates(tmp_path):
    matrix = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 2, 0, 0, 1]
    result = probe(fixture_glb(tmp_path, child={'matrix': matrix}), (0, 0, 0), (3, 0, 0))
    assert result['loaded_radius_about_grip'] == 3
    assert result['inherited_wrist_triangle_gap'] == 0


@pytest.mark.parametrize('mutate', [
    lambda d: d['accessors'][0].update(componentType=5123),
    lambda d: d['accessors'][1].update(componentType=5126),
    lambda d: d['accessors'][0].update(componentType=5126.0),
    lambda d: d['accessors'][0].update(byteOffset=2),
    lambda d: d['accessors'][0].update(count=5),
    lambda d: d['accessors'][0].update(count=0),
    lambda d: d['bufferViews'][0].update(byteLength=47),
    lambda d: d['bufferViews'][0].update(byteStride=8),
    lambda d: d['bufferViews'][1].update(byteStride=4),
    lambda d: d['buffers'][0].update(byteLength=57),
    lambda d: d['nodes'][1].update(rotation=[0, 0, 0, 2]),
    lambda d: d['nodes'][1].update(translation=[0, 0, math.inf]),
    lambda d: d['nodes'][1].update(scale=['1', '1', '1']),
    lambda d: d['nodes'][1].update(matrix=[1]*16),
    lambda d: d['nodes'][1].update(matrix=[1, 0, 0, 0, .5, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
    lambda d: d.update(extensionsUsed=['KHR_draco_mesh_compression']),
    lambda d: d['meshes'][0]['primitives'][0].update(targets=[{'POSITION': 0}]),
    lambda d: d.update(animations=[{}]),
    lambda d: d['nodes'][1].update(children=[0]),
])
def test_refuses_geometry_the_static_glb_consumer_cannot_resolve(tmp_path, mutate):
    with pytest.raises(ValueError):
        scene_triangles(fixture_glb(tmp_path, mutate=mutate))


def test_valid_interleaved_positions_keep_the_triangle_bound(tmp_path):
    # The literal stride-16 buffer decodes positions (0,0,0), (0,0,0),
    # (0,99,99), rather than the contiguous positions in the source fixture.
    path = fixture_glb(tmp_path, mutate=lambda d: (
        d['accessors'][0].update(count=3),
        d['bufferViews'][0].update(byteStride=16),
    ))
    result = probe(path, (0, 0, 0), (200, 0, 0))
    assert result['triangles'] == 1
    assert result['loaded_radius_about_grip'] == pytest.approx(math.sqrt(99**2 * 2))
    assert result['radius_rejects_contact']


def test_exact_quarter_turn_contact_cannot_be_rejected_by_roundoff(tmp_path):
    quaternion = (0, 0, math.sqrt(.5), math.sqrt(.5))
    target = (-2.220446049250313e-16, 1.0000000000000002, 0)
    result = probe(fixture_glb(tmp_path), (0, 0, 0), target, quaternion)
    assert result['inherited_wrist_triangle_gap'] == 0
    assert result['radius_numeric_uncertainty'] > 0
    assert result['rotation_independent_gap_lower_bound'] == 0
    assert not result['radius_rejects_contact']


@pytest.mark.parametrize('scale', [1e-7, 1e-100, 1e100])
def test_nonzero_face_contact_and_plane_gap_are_independent_of_scale(tmp_path, scale):
    path = fixture_glb(tmp_path, child={'scale': [scale]*3})
    contact = probe(path, (0, 0, 0), (.25*scale, .25*scale, 0))
    outside = probe(path, (0, 0, 0), (.25*scale, .25*scale, .5*scale))
    assert contact['inherited_wrist_triangle_gap'] == 0
    assert not contact['radius_rejects_contact']
    assert outside['inherited_wrist_triangle_gap'] == pytest.approx(.5*scale, rel=1e-12, abs=0)
    assert outside['rotation_independent_gap_lower_bound'] == 0
    assert not outside['radius_rejects_contact']


def test_genuinely_collapsed_triangle_uses_its_actual_edges(tmp_path):
    path = fixture_glb(tmp_path, child={'scale': [2, 0, 0]})
    touching = probe(path, (0, 0, 0), (1, 0, 0))
    outside = probe(path, (0, 0, 0), (1, .5, 0))
    assert touching['inherited_wrist_triangle_gap'] == 0
    assert outside['inherited_wrist_triangle_gap'] == .5
    assert not outside['radius_rejects_contact']


def test_large_shared_origin_makes_small_radius_residual_inconclusive(tmp_path):
    path = fixture_glb(tmp_path)
    result = probe(path, (1e16, 0, 0), (1e16, 2, 0))
    assert result['inherited_wrist_triangle_gap'] == 1
    assert result['radius_numeric_uncertainty'] > 1
    assert result['rotation_independent_gap_lower_bound'] == 0
    assert not result['radius_rejects_contact']


def test_scene_origin_cancellation_retains_its_numeric_uncertainty(tmp_path):
    path = fixture_glb(tmp_path, parent={'translation': [1e16, 0, 0]},
                       child={'translation': [-1e16, 0, 0]})
    result = probe(path, (0, 0, 0), (2, 0, 0))
    assert result['radius_numeric_uncertainty'] > 1
    assert result['rotation_independent_gap_lower_bound'] == 0
    assert not result['radius_rejects_contact']


@pytest.mark.parametrize('target', [(4, 0, 0), (0, 0, 3)])
def test_clear_separation_still_rejects_under_the_reported_allowance(tmp_path, target):
    result = probe(fixture_glb(tmp_path), (0, 0, 0), target)
    expected = math.hypot(*target) - 1
    assert 0 < expected - result['radius_numeric_uncertainty'] <= result['rotation_independent_gap_lower_bound'] <= expected
    assert result['radius_rejects_contact']


@pytest.mark.parametrize('options', [
    {'parent': {'scale': [2]*3}, 'child': {'scale': [1e308]*3}},
    {'parent': {'translation': [1e308, 0, 0]}, 'child': {'translation': [1e308, 0, 0]}},
])
def test_refuses_unrepresentable_derived_geometry_without_false_contact(tmp_path, options):
    with pytest.raises(ValueError):
        probe(fixture_glb(tmp_path, **options), (0, 0, 0), (0, 0, 0))


@pytest.mark.parametrize('scale', [1e-200, 1e200])
def test_finite_affine_scale_can_resolve_true_face_contact(tmp_path, scale):
    matrix = [scale, 0, 0, 0, 0, scale, 0, 0, 0, 0, scale, 0, 0, 0, 0, 1]
    result = probe(fixture_glb(tmp_path, child={'matrix': matrix}), (0, 0, 0), (.25*scale, .25*scale, 0))
    assert result['loaded_radius_about_grip'] == scale
    assert result['inherited_wrist_triangle_gap'] == 0
    assert not result['radius_rejects_contact']


def test_unused_vertices_do_not_create_a_derived_render_overflow(tmp_path):
    result = probe(fixture_glb(tmp_path, child={'scale': [1e308]*3}), (0, 0, 0), (0, 0, 0))
    assert result['loaded_radius_about_grip'] == 1e308
    assert result['inherited_wrist_triangle_gap'] == 0
    assert not result['radius_rejects_contact']


def test_actual_cli_serializes_a_positive_adjusted_rejection(tmp_path):
    result = subprocess.run(
        [sys.executable, str(Path(__file__).with_name('probe_tool_grip.py')),
         str(fixture_glb(tmp_path)), '--wrist', '0', '0', '0', '--target', '4', '0', '0'],
        capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 0, result.stderr
    parsed = json.loads(result.stdout)
    assert parsed['radius_rejects_contact'] is True
    assert 0 < parsed['rotation_independent_gap_lower_bound'] <= 3
