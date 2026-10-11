"""Real staged asset inputs, external GLB dependencies and path failures."""

import json
import hashlib
import io
import os
from pathlib import Path
import struct
from types import SimpleNamespace
import urllib.error
import urllib.request
from urllib.parse import parse_qs, urlencode

import pytest

from tools.viewer import presentation_input as inputs


def glb(document):
    chunk = json.dumps(document).encode()
    chunk += b' ' * (-len(chunk) % 4)
    return struct.pack('<4sIII4s', b'glTF', 2, 20 + len(chunk), len(chunk), b'JSON') + chunk


def sample(tmp_path, uri=None):
    root = tmp_path / 'authored'
    (root / 'assets/mesh').mkdir(parents=True)
    content = {'asset': {'version': '2.0'}, 'scenes': [{'nodes': []}]}
    if uri:
        content['images'] = [{'uri': uri}]
    (root / 'assets/mesh/ore.glb').write_bytes(glb(content))
    source = root / 'pack.json'
    source.write_text(json.dumps({'version': 1, 'resources': {
        'geothermal_ore': {'scene': 'mesh/ore.glb#Scene0', 'scale': 1, 'contacts': [[0, 0, 0]]}}}))
    out = tmp_path / 'run'
    out.mkdir()
    return root, source, out


def test_stage_binds_actual_native_file_browser_json_and_dependency(tmp_path):
    root, source, out = sample(tmp_path, '../textures/ore%20colour.png')
    (root / 'assets/textures').mkdir()
    texture = root / 'assets/textures/ore colour.png'
    texture.write_bytes(b'original fixture texture')
    original_pack = source.read_bytes()
    result = inputs.stage(source, out)
    assert inputs.native_arguments(result) == ['--presentation-pack', str(out / 'presentation-input/pack.json')]
    native = json.loads(result['native_pack'].read_text())
    browser = json.loads(parse_qs(urlencode(inputs.browser_query(result)))['pack'][0])
    assert native['root'] == 'assets'
    assert browser['root'] == '__thaw_presentation__/assets'
    assert native['resources'] == browser['resources'] == json.loads(source.read_text())['resources']
    assert result['artifacts']['presentation/source/textures/ore colour.png'] == texture
    assert (result['mount'] / 'assets/textures/ore colour.png').read_bytes() == texture.read_bytes()
    assert source.read_bytes() == original_pack
    assert len(result['artifacts']) == len(result['digests']) == 7


def test_no_pack_keeps_default_arguments_and_query():
    assert inputs.native_arguments(None) == []
    assert inputs.browser_query(None) == {}


def test_apron_derivative_preserves_real_source_and_has_closed_complete_floors(tmp_path):
    from tools.viewer.spacious_station import aprons
    source = Path(__file__).parent / 'spacious_station/candidate/assets/mesh/station-rear-pads.glb'
    original, binary = aprons.read_glb(source)
    document, added = aprons.add_aprons(original, binary)
    for key in ('nodes', 'meshes', 'accessors', 'bufferViews'):
        assert document[key][:len(original[key])] == original[key]
    for key in ('materials', 'images', 'textures', 'samplers'):
        assert document.get(key) == original.get(key)
    assert added[:len(binary)] == binary
    out = tmp_path / 'aprons.glb'
    aprons.write_glb(out, document, added)
    reloaded, buffer = aprons.read_glb(out)

    def values(index):
        a = reloaded['accessors'][index]
        view = reloaded['bufferViews'][a['bufferView']]
        width = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']]
        code = {5126: 'f', 5123: 'H'}[a['componentType']]
        data = struct.unpack_from('<' + code * a['count'] * width, buffer,
                                  view.get('byteOffset', 0) + a.get('byteOffset', 0))
        return [data[i:i + width] for i in range(0, len(data), width)]

    for owner, node in enumerate(reloaded['nodes'][-4:]):
        marker = next(n for n in original['nodes'] if n.get('name') == f'fx_service_approach_{owner}')
        assert node['translation'] == [marker['translation'][0], 0, marker['translation'][2] + .5]
        primitive = reloaded['meshes'][node['mesh']]['primitives'][0]
        points = values(primitive['attributes']['POSITION'])
        normals = values(primitive['attributes']['NORMAL'])
        uv = values(primitive['attributes']['TEXCOORD_0'])
        indices = [v[0] for v in values(primitive['indices'])]
        assert len(points) == len(normals) == len(uv) == 24
        assert len(indices) == 36
        bottom_area, top_area = 0., 0.
        edges = {}
        for i in range(0, len(indices), 3):
            tri = [points[j] for j in indices[i:i + 3]]
            a, b, c = tri
            ab, ac = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
            cross = (ab[1]*ac[2]-ab[2]*ac[1], ab[2]*ac[0]-ab[0]*ac[2], ab[0]*ac[1]-ab[1]*ac[0])
            normal = normals[indices[i]]
            assert sum(v*w for v, w in zip(cross, normal)) > 0
            if all(p[1] == 0 for p in tri):
                assert cross[1] < 0
                bottom_area -= cross[1] / 2
            elif all(abs(p[1] - .02) < 1e-7 for p in tri):
                assert cross[1] > 0
                top_area += cross[1] / 2
            for p, q in zip(tri, tri[1:] + tri[:1]):
                edge = tuple(sorted((p, q)))
                edges[edge] = edges.get(edge, 0) + 1
        assert bottom_area == top_area == 156
        assert set(edges.values()) == {2}
        assert reloaded['materials'][primitive['material']]['name'] == 'deck dark steel'
        assert all(len(p) == 2 and all(abs(v) <= 7 for v in p) for p in uv)
    before = out.read_bytes()
    with pytest.raises(FileExistsError):
        aprons.write_glb(out, document, added)
    assert out.read_bytes() == before


@pytest.mark.parametrize('fault', ['missing', 'duplicate', 'elevated', 'nested', 'uv', 'already',
                                 'boolean', 'float-overflow'])
def test_apron_authoring_refuses_incompatible_scene_before_output(tmp_path, fault, monkeypatch):
    from tools.viewer.spacious_station import aprons
    source = Path(__file__).parent / 'spacious_station/candidate/assets/mesh/station-rear-pads.glb'
    document, binary = aprons.read_glb(source)
    i = next(i for i, n in enumerate(document['nodes']) if n.get('name') == 'fx_service_approach_0')
    if fault == 'missing':
        document['nodes'][i]['name'] = 'absent approach'
    elif fault == 'duplicate':
        document['nodes'].append(dict(document['nodes'][i]))
    elif fault == 'elevated':
        document['nodes'][i]['translation'][1] = 1
    elif fault == 'nested':
        document['scenes'][0]['nodes'].remove(i)
    elif fault == 'uv':
        material = next(m for m in document['materials'] if m['name'] == 'deck dark steel')
        material['normalTexture'] = {'index': 0, 'texCoord': 1}
    elif fault in ('boolean', 'float-overflow'):
        document['nodes'][i]['translation'][0] = True if fault == 'boolean' else 1e100
    else:
        document['nodes'].append({'name': 'service_bay_0_flush_apron'})
    malformed = tmp_path / 'malformed.glb'
    out = tmp_path / 'aprons.glb'
    aprons.write_glb(malformed, document, binary)
    monkeypatch.setattr('sys.argv', ['aprons.py', '--source', str(malformed), '--out', str(out)])
    with pytest.raises(ValueError):
        aprons.main()
    assert not out.exists()


def test_apron_selection_refuses_conflicting_candidate_without_creating_directory(tmp_path):
    from tools.viewer.spacious_station.stage import stage
    with pytest.raises(ValueError, match='Select one'):
        stage(tmp_path / 'output', rear_service_pads=True, stable_aprons=True)
    assert not (tmp_path / 'output').exists()


def test_raised_console_preserves_aprons_and_geometry_and_adds_closed_textured_supports(tmp_path):
    import copy
    import math
    from tools.viewer.spacious_station import console_height as author
    source = Path(__file__).parent / 'spacious_station/candidate/assets/mesh/station-ice-six-console-aprons.glb'
    original, binary = author.read_glb(source)
    document, added = author.raise_consoles(original, binary)
    out = tmp_path / 'raised.glb'
    author.write_glb(out, document, added)
    assert out.read_bytes() == source.with_name('station-ice-raised-console-aprons.glb').read_bytes()
    for key in ('meshes', 'accessors', 'bufferViews'):
        assert document[key][:len(original[key])] == original[key]
    for key in ('materials', 'images', 'textures', 'samplers'):
        assert document.get(key) == original.get(key)
    assert added[:len(binary)] == binary
    changed = set()
    for owner in range(4):
        changed.add(f'fx_service_contact_{owner}')
        changed.update(f'service_bay_{owner}_console_{part}' for part in author.PARTS)
    assert len(changed) == 28
    for before, after in zip(original['nodes'], document['nodes']):
        expected = copy.deepcopy(before)
        if before.get('name') in changed:
            if 'matrix' in expected:
                expected['matrix'][13] += 5.05
            else:
                expected['translation'][1] = 12.55
        assert after == expected
    assert document['scenes'][0]['nodes'][:len(original['scenes'][0]['nodes'])] == original['scenes'][0]['nodes']

    def values(index):
        a = document['accessors'][index]
        view = document['bufferViews'][a['bufferView']]
        width = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1}[a['type']]
        code = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}[a['componentType']]
        data = struct.unpack_from('<' + code * a['count'] * width, added,
                                  view.get('byteOffset', 0) + a.get('byteOffset', 0))
        return [data[i:i + width] for i in range(0, len(data), width)]

    def world_points(node, points):
        matrix = node.get('matrix', [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0,
                                    *node.get('translation', [0, 0, 0]), 1])
        return [tuple(sum(matrix[c*4+k]*point[c] for c in range(3)) + matrix[12+k]
                      for k in range(3)) for point in points]

    def sub(a, b):
        return tuple(x-y for x, y in zip(a, b))

    def dot(a, b):
        return sum(x*y for x, y in zip(a, b))

    def cross_product(a, b):
        return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

    def closest_triangle(q, tri, normal):
        # Independent plane projection plus clamped edge distances.
        projection = tuple(q[k] - normal[k]*dot(sub(q, tri[0]), normal) for k in range(3))
        inside = all(dot(cross_product(sub(b, a), sub(projection, a)), normal) >= -1e-7
                     for a, b in zip(tri, tri[1:] + tri[:1]))
        if inside:
            return projection
        choices = []
        for a, b in zip(tri, tri[1:] + tri[:1]):
            edge = sub(b, a)
            t = max(0, min(1, dot(sub(q, a), edge)/dot(edge, edge)))
            choices.append(tuple(a[k] + t*edge[k] for k in range(3)))
        return min(choices, key=lambda p: math.dist(q, p))

    supports = document['nodes'][len(original['nodes']):]
    assert len(supports) == 20
    for owner in range(4):
        apron = next(n for n in original['nodes'] if n['name'] == f'service_bay_{owner}_flush_apron')
        alo, ahi = author.bounds(original, binary, apron)
        face = next(n for n in document['nodes'] if n['name'] == f'service_bay_{owner}_console_face')
        flo, fhi = author.bounds(document, added, face)
        contact = next(n['translation'] for n in document['nodes'] if n['name'] == f'fx_service_contact_{owner}')
        assert flo[1] < contact[1] < fhi[1]
        assert flo[2] - contact[2] == pytest.approx(.35, abs=1e-5)
        choices = []
        for node in document['nodes']:
            if 'mesh' not in node or not node['name'].startswith(f'service_bay_{owner}_'):
                continue
            for primitive in document['meshes'][node['mesh']]['primitives']:
                points = world_points(node, values(primitive['attributes']['POSITION']))
                indices = [v[0] for v in values(primitive['indices'])]
                for i in range(0, len(indices), 3):
                    tri = [points[j] for j in indices[i:i + 3]]
                    normal = cross_product(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
                    length = math.sqrt(dot(normal, normal))
                    if length < 1e-8:
                        continue
                    normal = tuple(v/length for v in normal)
                    if abs(normal[1]) > .4 or normal[2] >= -.5:
                        continue
                    point = closest_triangle(contact, tri, normal)
                    choices.append((math.dist(contact, point), node['name'], point))
        gap, selected, point = min(choices)
        assert selected == f'service_bay_{owner}_console_face'
        assert gap == pytest.approx(.35, abs=1e-5)
        assert point == pytest.approx([contact[0], 12.55, flo[2]], abs=1e-5)
        # The existing runtime selects the nearest outward-facing triangle.
        # Every support is farther from the marker than the unchanged .35 face gap.
        owned = [n for n in supports if n['name'].startswith(f'service_bay_{owner}_')]
        assert len(owned) == 5
        shell = next(n for n in document['nodes'] if n['name'] == f'service_bay_{owner}_console_shell')
        for node in owned:
            primitive = document['meshes'][node['mesh']]['primitives'][0]
            points = values(primitive['attributes']['POSITION'])
            normals = values(primitive['attributes']['NORMAL'])
            uv = values(primitive['attributes']['TEXCOORD_0'])
            indices = [v[0] for v in values(primitive['indices'])]
            assert len(points) == len(normals) == len(uv) == 24
            assert len(indices) == 36
            edges = {}
            for i in range(0, 36, 3):
                tri = [points[j] for j in indices[i:i + 3]]
                a, b, c = tri
                ab, ac = [b[k]-a[k] for k in range(3)], [c[k]-a[k] for k in range(3)]
                cross = (ab[1]*ac[2]-ab[2]*ac[1], ab[2]*ac[0]-ab[0]*ac[2], ab[0]*ac[1]-ab[1]*ac[0])
                assert sum(v*w for v, w in zip(cross, normals[indices[i]])) > 0
                for p, q in zip(tri, tri[1:] + tri[:1]):
                    edge = tuple(sorted((p, q)))
                    edges[edge] = edges.get(edge, 0) + 1
            assert set(edges.values()) == {2}
            for i in range(0, 24, 4):
                u = math.dist(points[i], points[i + 1]) / 2
                v = math.dist(points[i + 1], points[i + 2]) / 2
                # Baked positions near x=70 have a 7.63e-6 f32 step. Their
                # two-unit-repeat UV distances lose up to half that step.
                assert [c for point in uv[i:i + 4] for c in point] == pytest.approx(
                    [0, 0, u, 0, u, v, 0, v], abs=5e-6)
            material = document['materials'][primitive['material']]
            assert material['name'] == 'deck dark steel'
            assert 'baseColorTexture' in material['pbrMetallicRoughness']
            world = world_points(node, points)
            lo = [min(p[k] for p in world) for k in range(3)]
            hi = [max(p[k] for p in world) for k in range(3)]
            assert alo[0] < lo[0] < hi[0] < ahi[0]
            assert alo[2] < flo[2] < lo[2] < hi[2] < ahi[2]
            assert lo[1] >= ahi[1] - 1e-6
            # No support can steal the owned front-face contact.
            box_gap = math.sqrt(sum(max(lo[k]-contact[k], contact[k]-hi[k], 0)**2 for k in range(3)))
            assert box_gap > .35
            if '_upright_' in node['name']:
                assert lo[1] == pytest.approx(ahi[1], abs=1e-6)
                x, z = (lo[0]+hi[0])/2, (lo[2]+hi[2])/2
                underside = author.shell_underside(document, added, shell, x, z)
                assert hi[1] > underside
                assert hi[1] - underside == pytest.approx(.05, abs=1e-5)
            elif '_brace_' in node['name']:
                # Both actual diagonal end centers enter the closed uprights.
                matrix = node['matrix']
                for end in (min(p[0] for p in points), max(p[0] for p in points)):
                    endpoint = [matrix[12+k] + matrix[k]*end for k in range(3)]
                    hits = []
                    for post in owned:
                        if '_upright_' not in post['name']:
                            continue
                        prim = document['meshes'][post['mesh']]['primitives'][0]
                        pp = world_points(post, values(prim['attributes']['POSITION']))
                        hits.append(all(min(p[k] for p in pp)-1e-5 <= endpoint[k]
                                        <= max(p[k] for p in pp)+1e-5 for k in range(3)))
                    assert any(hits)
            else:
                assert node['name'].endswith('_header')
                underside = author.shell_underside(document, added, shell,
                                                   (lo[0]+hi[0])/2, (lo[2]+hi[2])/2)
                assert lo[1] < underside < hi[1]
                for post in owned:
                    if '_upright_' not in post['name']:
                        continue
                    prim = document['meshes'][post['mesh']]['primitives'][0]
                    pp = world_points(post, values(prim['attributes']['POSITION']))
                    assert all(lo[k] < max(p[k] for p in pp) and hi[k] > min(p[k] for p in pp)
                               for k in range(3))
    before = out.read_bytes()
    with pytest.raises(FileExistsError):
        author.write_glb(out, document, added)
    assert out.read_bytes() == before


@pytest.mark.parametrize('fault', ['missing', 'duplicate', 'nested', 'rotated', 'detached',
                                 'contact', 'approach', 'missing-apron', 'raised-apron',
                                 'uv', 'untextured', 'already', 'bad-index', 'boolean',
                                 'reversed-face', 'degenerate-face', 'face-index-range',
                                 'closer-shell'])
def test_raised_console_refuses_incompatible_owned_inputs_before_output(tmp_path, monkeypatch, fault):
    from tools.viewer.spacious_station import console_height as author
    source = Path(__file__).parent / 'spacious_station/candidate/assets/mesh/station-ice-six-console-aprons.glb'
    document, binary = author.read_glb(source)
    i = next(i for i, n in enumerate(document['nodes']) if n['name'] == 'service_bay_0_console_shell')
    node = document['nodes'][i]
    if fault == 'missing':
        node['name'] = 'missing shell'
    elif fault == 'duplicate':
        document['nodes'].append(dict(node))
    elif fault == 'nested':
        document['nodes'][0]['children'] = [i]
    elif fault == 'rotated':
        node['matrix'][0] = .5
    elif fault == 'detached':
        mount = next(n for n in document['nodes'] if n['name'] == 'service_bay_0_console_mount_0')
        mount['matrix'][12] += 30
    elif fault in ('contact', 'approach', 'boolean'):
        name = 'fx_service_approach_0' if fault == 'approach' else 'fx_service_contact_0'
        marker = next(n for n in document['nodes'] if n['name'] == name)
        marker['translation'][1] = True if fault == 'boolean' else 4
    elif fault in ('missing-apron', 'raised-apron'):
        apron = next(n for n in document['nodes'] if n['name'] == 'service_bay_0_flush_apron')
        if fault == 'missing-apron':
            apron['name'] = 'missing apron'
        else:
            apron['translation'][1] = 1
    elif fault in ('uv', 'untextured'):
        material = next(m for m in document['materials'] if m['name'] == 'deck dark steel')
        if fault == 'uv':
            material['normalTexture'] = {'index': 0, 'texCoord': 1}
        else:
            del material['pbrMetallicRoughness']['baseColorTexture']
    elif fault == 'bad-index':
        primitive = document['meshes'][node['mesh']]['primitives'][0]
        document['accessors'][primitive['indices']]['componentType'] = 5126
    elif fault in ('reversed-face', 'degenerate-face', 'face-index-range'):
        face = next(n for n in document['nodes'] if n['name'] == 'service_bay_0_console_face')
        primitive = document['meshes'][face['mesh']]['primitives'][0]
        accessor = document['accessors'][primitive['indices']]
        view = document['bufferViews'][accessor['bufferView']]
        code = {5121: 'B', 5123: 'H', 5125: 'I'}[accessor['componentType']]
        offset = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        indices = list(struct.unpack_from('<' + code * accessor['count'], binary, offset))
        if fault == 'reversed-face':
            for i in range(0, len(indices), 3):
                indices[i], indices[i + 2] = indices[i + 2], indices[i]
        elif fault == 'degenerate-face':
            indices = [0] * len(indices)
        else:
            indices[0] = document['accessors'][primitive['attributes']['POSITION']]['count']
        edited = bytearray(binary)
        struct.pack_into('<' + code * len(indices), edited, offset, *indices)
        binary = bytes(edited)
    elif fault == 'closer-shell':
        primitive = document['meshes'][node['mesh']]['primitives'][0]
        accessor = document['accessors'][primitive['attributes']['POSITION']]
        view = document['bufferViews'][accessor['bufferView']]
        offset = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        points = list(struct.iter_unpack('<fff', binary[offset:offset + accessor['count'] * 12]))
        front = min(p[2] for p in points)
        edited = bytearray(binary)
        for i, point in enumerate(points):
            if point[2] == front:
                struct.pack_into('<f', edited, offset + i * 12 + 8, point[2] - .3)
        binary = bytes(edited)
    else:
        document['nodes'].append({'name': 'service_bay_0_console_support_upright_0'})
    malformed = tmp_path / 'malformed.glb'
    out = tmp_path / 'raised.glb'
    author.write_glb(malformed, document, binary)
    monkeypatch.setattr('sys.argv', ['console_height.py', '--source', str(malformed), '--out', str(out)])
    with pytest.raises(ValueError):
        author.main()
    assert not out.exists()


@pytest.mark.parametrize('other', ['rear_service_pads', 'stable_aprons'])
def test_raised_console_selection_refuses_other_candidates_before_output(tmp_path, other):
    from tools.viewer.spacious_station.stage import stage
    with pytest.raises(ValueError, match='Select one'):
        stage(tmp_path / 'output', raised_consoles=True, **{other: True})
    assert not (tmp_path / 'output').exists()


@pytest.mark.parametrize('rear_service_pads,stable_aprons,raised_consoles',
                         [(False, False, False), (True, False, False),
                          (False, True, False), (False, False, True)])
def test_loaded_station_scene_and_physical_audio_share_real_staged_inputs(tmp_path, rear_service_pads,
                                                                       stable_aprons, raised_consoles):
    from tools.viewer.spacious_station.stage import stage
    source = stage(tmp_path / 'authored', rear_service_pads=rear_service_pads,
                   stable_aprons=stable_aprons, raised_consoles=raised_consoles)
    filename = ('station-ice-raised-console-aprons.glb' if raised_consoles else
                'station-ice-six-console-aprons.glb' if stable_aprons else
                'station-rear-pads.glb' if rear_service_pads else 'station.glb')
    run = tmp_path / 'run'
    run.mkdir()
    staged = inputs.stage(source, run)
    inputs.verify(staged)
    native = json.loads(staged['native_pack'].read_text())
    browser = json.loads(staged['browser_pack'].read_text())
    expected = {'scene': f'mesh/{filename}#Scene0', 'scale': 1.0}
    if stable_aprons or raised_consoles:
        expected['foundation'] = True
    assert native['station_layout'] == browser['station_layout'] == expected
    assert len(native['action_sounds']) == 6
    assert native['action_sounds'] == browser['action_sounds']
    assert (staged['mount'] / 'assets/mesh' / filename).read_bytes() == (
        source.parent / 'assets/mesh' / filename).read_bytes()
    (staged['mount'] / 'assets/mesh' / filename).write_bytes(b'changed actual station')
    with pytest.raises(RuntimeError, match='changed'):
        inputs.verify(staged)


@pytest.mark.parametrize('layout', [None, [], {'scene': 'x.glb#Scene0'},
    {'scene': 'x.glb#Scene0', 'scale': 1, 'footprint': [[0, 0]]},
    {'scene': '../x.glb#Scene0', 'scale': 1}, {'scene': '%2e/x.glb#Scene0', 'scale': 1},
    {'scene': 'x#alias.glb#Scene0', 'scale': 1}, {'scene': 'x.glb#Scene0', 'scale': True},
    {'scene': 'x.glb#Scene0', 'scale': 0}, {'scene': 'x.glb#Scene0', 'scale': 101}])
def test_station_layout_rejects_unbound_coordinates_paths_and_scales(layout):
    if layout is None:
        assert inputs.document(json.dumps({'version': 1, 'station_layout': layout}))['station_layout'] is None
    else:
        with pytest.raises(ValueError):
            inputs.document(json.dumps({'version': 1, 'station_layout': layout}))


@pytest.mark.parametrize('foundation', [None, 0, 1, 'true', [], {}])
def test_station_foundation_requires_explicit_boolean(foundation):
    with pytest.raises(ValueError, match='boolean'):
        inputs.document(json.dumps({'version': 1, 'station_layout': {
            'scene': 'station.glb#Scene0', 'scale': 1, 'foundation': foundation}}))


@pytest.mark.parametrize('foundation', [False, True])
def test_station_foundation_boolean_is_consumed_in_native_and_browser_staging(tmp_path, foundation):
    root, source, out = sample(tmp_path)
    (root / 'assets/station.glb').write_bytes(glb({'asset': {'version': '2.0'}, 'scenes': [{'nodes': []}]}))
    source.write_text(json.dumps({'version': 1, 'root': 'assets', 'station_layout': {
        'scene': 'station.glb#Scene0', 'scale': 1, 'foundation': foundation}}))
    staged = inputs.stage(source, out)
    for path in (staged['native_pack'], staged['browser_pack']):
        assert json.loads(path.read_text())['station_layout']['foundation'] is foundation


@pytest.mark.parametrize('field,classes', [('contact_sounds', ['crystal', 'ore']),
                                          ('action_sounds', ['process_start', 'process_work', 'process_complete', 'repel_charge', 'repel', 'leviathan_retreat'])])
def test_sounds_are_consumed_bound_and_served_for_both_routes(tmp_path, field, classes):
    from tools.viewer.web_check import serve
    root, source, out = sample(tmp_path)
    document = json.loads(source.read_text())
    document[field] = {kind: f'audio/{kind}.ogg' for kind in classes}
    (root / 'assets/audio').mkdir()
    for kind in document[field]:
        (root / f'assets/audio/{kind}.ogg').write_bytes(b'owned fixture ' + kind.encode())
    source.write_text(json.dumps(document))
    staged = inputs.stage(source, out)
    native = json.loads(staged['native_pack'].read_text())
    browser = json.loads(staged['browser_pack'].read_text())
    assert native[field] == browser[field] == document[field]
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    server, port = serve(str(bundle), staged)
    try:
        for member in document[field].values():
            original = (root / 'assets' / member).read_bytes()
            assert staged['artifacts']['presentation/staged/' + member].read_bytes() == original
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/{browser["root"]}/{member}', timeout=2) as response:
                assert response.read() == original
        changed = staged['artifacts'][f'presentation/staged/audio/{classes[0]}.ogg']
        changed.write_bytes(b'changed actual input')
        with pytest.raises(RuntimeError, match='changed'):
            inputs.verify(staged)
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize('sounds', [None, [], {'custom': 'x.ogg'}, {'ore': '../x.ogg'},
                                     {'ore': 'x.wav'}, {'ore': 'x.ogg?secret'}, {'ore': 'x.ogg#part'},
                                     {'ore': '%2e%2e/contact.ogg'}, {'ore': 'sub%2fcontact.ogg'},
                                     {'ore': 'x%25.ogg'}, {'ore': 'x\t.ogg'}, {'ore': 'x\n.ogg'},
                                     {'ore': 'x\r.ogg'}, {'ore': 'x\x7f.ogg'}, {'ore': 'x\x85.ogg'}])
def test_contact_sound_extension_rejects_malformed_fields(sounds):
    with pytest.raises(ValueError):
        inputs.document(json.dumps({'version': 1, 'contact_sounds': sounds}))


@pytest.mark.parametrize('root', ['%2e%2e', 'sub%2froot', 'assets?x', 'assets#x', 'as\tsets', 'as\x7fsets'])
def test_contact_root_keeps_literal_browser_path(root):
    with pytest.raises(ValueError, match='aliases or controls'):
        inputs.document(json.dumps({'version': 1, 'root': root, 'contact_sounds': {'ore': 'x.ogg'}}))


def test_contact_staging_rejects_missing_and_overlarge_actual_samples(tmp_path):
    root, source, out = sample(tmp_path)
    document = json.loads(source.read_text())
    document['contact_sounds'] = {'ore': 'audio/ore.ogg'}
    source.write_text(json.dumps(document))
    with pytest.raises(FileNotFoundError):
        inputs.stage(source, out)
    (root / 'assets/audio').mkdir()
    (root / 'assets/audio/ore.ogg').write_bytes(b'x' * 1048577)
    with pytest.raises(ValueError, match='1 MiB'):
        inputs.stage(source, out)


def state_sample(tmp_path):
    root, source, out, pack = station_sample(tmp_path)
    for name, uri in [('damaged', '../textures/damage.png'), ('inactive', '../textures/panel.png')]:
        (root / f'assets/mesh/{name}.glb').write_bytes(glb({
            'asset': {'version': '2.0'}, 'scenes': [{'nodes': []}],
            'images': [{'uri': uri}]}))
    (root / 'assets/textures/damage.png').write_bytes(b'damaged fixture texture')
    pack['structures'] = {'comm_relay': {
        'scene': 'mesh/ore.glb#Scene0', 'scale': .65,
        'states': {'damaged': 'mesh/damaged.glb#Scene0', 'inactive': 'mesh/inactive.glb#Scene0'}}}
    source.write_text(json.dumps(pack))
    return root, source, out, pack


def test_structure_states_bind_every_scene_dependency_and_both_consumer_routes(tmp_path):
    from tools.viewer.web_check import serve
    root, source, out, original = state_sample(tmp_path)
    staged = inputs.stage(source, out)
    native = json.loads(Path(inputs.native_arguments(staged)[1]).read_text())
    browser = json.loads(parse_qs(urlencode(inputs.browser_query(staged)))['pack'][0])
    for group in ('resources', 'structures', 'station_service'):
        assert native[group] == browser[group] == original[group]
    members = ['mesh/ore.glb', 'mesh/damaged.glb', 'mesh/inactive.glb',
               'textures/damage.png', 'textures/panel.png',
               original['station_service']['scene'].removesuffix('#Scene0')]
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    (bundle / 'index.html').write_bytes(b'unchanged bundle')
    server, port = serve(str(bundle), staged)
    try:
        for member in members:
            content = (root / 'assets' / member).read_bytes()
            for prefix in ('presentation/source/', 'presentation/staged/'):
                name = prefix + member
                assert staged['artifacts'][name].read_bytes() == content
                assert staged['digests'][name] == hashlib.sha256(content).hexdigest()
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/{browser["root"]}/{member}', timeout=2) as response:
                assert response.read() == content
        assert sorted(path.name for path in bundle.iterdir()) == ['index.html']
    finally:
        server.shutdown()
        server.server_close()


def test_structure_states_stage_real_bundled_glb_bytes_as_local_candidate_inputs(tmp_path):
    root, source, out = sample(tmp_path)
    bundled = Path(__file__).resolve().parents[2] / 'thaw-viewer/assets/mesh'
    members = ['thaw_transect_pylon.glb', 'thaw_transect_hub.glb', 'thaw_transect_crawler.glb']
    for member in members:
        (root / 'assets/mesh' / member).write_bytes((bundled / member).read_bytes())
    pack = {'version': 1, 'structures': {'comm_relay': {
        'scene': f'mesh/{members[0]}#Scene0', 'scale': 1,
        'states': {'damaged': f'mesh/{members[1]}#Scene0', 'inactive': f'mesh/{members[2]}#Scene0'}}}}
    source.write_text(json.dumps(pack))
    staged = inputs.stage(source, out)
    assert json.loads(inputs.browser_query(staged)['pack'])['structures'] == pack['structures']
    for member in members:
        assert (staged['mount'] / 'assets/mesh' / member).read_bytes() == (bundled / member).read_bytes()


@pytest.mark.parametrize('states', [None, {'damaged': 'embedded://mesh/thaw_transect_pylon.glb#Scene0'},
                                      {'damaged': None, 'inactive': 'mesh/ore.glb#Scene0'}])
def test_optional_or_embedded_structure_states_preserve_default_and_primary_input(tmp_path, states):
    _, source, out = sample(tmp_path)
    pack = json.loads(source.read_text())
    pack['structures'] = {'comm_relay': {'scene': 'mesh/ore.glb#Scene0', 'scale': 1, 'states': states}}
    source.write_text(json.dumps(pack))
    staged = inputs.stage(source, out)
    assert json.loads(staged['native_pack'].read_text())['structures'] == pack['structures']
    assert set(staged['digests']) == {'presentation/source-pack', 'presentation/native-pack',
                                      'presentation/browser-pack', 'presentation/source/mesh/ore.glb',
                                      'presentation/staged/mesh/ore.glb'}


@pytest.mark.parametrize('group', ['resources', 'fauna'])
def test_nonstructure_state_scenes_fail_before_staging(tmp_path, group):
    _, source, out = sample(tmp_path)
    source.write_text(json.dumps({'version': 1, group: {'sample': {
        'scene': 'mesh/ore.glb#Scene0', 'scale': 1, 'states': {'damaged': 'mesh/ore.glb#Scene0'}}}}))
    with pytest.raises(ValueError, match='only to structure'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


@pytest.mark.parametrize('states', [[], 'damaged', {}, {'damaged': None},
    {'damaged': None, 'inactive': None}, {'normal': 'mesh/ore.glb#Scene0'},
    {'damaged': False}, {'inactive': 3}, {'damaged': {'scene': 'mesh/ore.glb#Scene0'}},
    {'damaged': 'mesh/ore.glb#Scene1'}, {'inactive': '../ore.glb#Scene0'},
    {'damaged': '/ore.glb#Scene0'}, {'inactive': 'https://host/ore.glb#Scene0'},
    {'damaged': 'embedded://../ore.glb#Scene0'}])
def test_invalid_structure_states_fail_before_publication(tmp_path, states):
    _, source, out = sample(tmp_path)
    source.write_text(json.dumps({'version': 1, 'structures': {'comm_relay': {
        'scene': 'mesh/ore.glb#Scene0', 'scale': 1, 'states': states}}}))
    with pytest.raises(ValueError):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def test_shared_structure_states_and_dependencies_count_once_against_aggregate_bound(tmp_path, monkeypatch):
    root, source, out, pack = state_sample(tmp_path)
    pack['structures']['comm_relay']['states']['inactive'] = 'mesh/damaged.glb#Scene0'
    source.write_text(json.dumps(pack))
    members = ['mesh/ore.glb', 'mesh/damaged.glb', 'textures/damage.png', 'textures/panel.png',
               pack['station_service']['scene'].removesuffix('#Scene0')]
    total = sum((root / 'assets' / member).stat().st_size for member in members)
    monkeypatch.setattr(inputs, 'MAX_ASSET_BYTES', total)
    staged = inputs.stage(source, out)
    assert len(staged['artifacts']) == 3 + 2 * len(members)
    assert 'presentation/source/mesh/inactive.glb' not in staged['artifacts']
    second = tmp_path / 'too-small'
    second.mkdir()
    monkeypatch.setattr(inputs, 'MAX_ASSET_BYTES', total - 1)
    with pytest.raises(ValueError, match='64 MiB staging bound'):
        inputs.stage(source, second)
    assert not (second / 'presentation-input').exists()


@pytest.mark.parametrize('member', ['mesh/damaged.glb', 'mesh/inactive.glb', 'textures/damage.png'])
@pytest.mark.parametrize('location', ['source', 'staged'])
def test_structure_state_scene_and_dependency_changes_invalidate_both_routes(tmp_path, member, location):
    _, source, out, _ = state_sample(tmp_path)
    staged = inputs.stage(source, out)
    path = staged['artifacts'][f'presentation/{location}/{member}']
    path.write_bytes(path.read_bytes() + b'changed')
    with pytest.raises(RuntimeError, match='changed after staging'):
        inputs.native_arguments(staged)
    with pytest.raises(RuntimeError, match='changed after staging'):
        inputs.browser_query(staged)


@pytest.mark.parametrize('failure', ['missing', 'truncated', 'symlink-outside', 'symlink-inside'])
def test_state_scene_reuses_primary_file_and_symlink_guards(tmp_path, failure):
    root, source, out, _ = state_sample(tmp_path)
    path = root / 'assets/mesh/damaged.glb'
    content = path.read_bytes()
    path.unlink()
    if failure == 'truncated':
        path.write_bytes(content[:-1])
    elif failure.startswith('symlink'):
        other = (tmp_path / 'external.glb' if failure == 'symlink-outside'
                 else root / 'assets/mesh/actual.glb')
        other.write_bytes(content)
        path.symlink_to(other)
    with pytest.raises((ValueError, OSError)):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


@pytest.mark.parametrize('uri', ['https://host/damage.png', '../../../outside.png',
                               'damage.png?alternate=1', '%2foutside.png'])
def test_state_dependencies_reuse_external_path_guards(tmp_path, uri):
    root, source, out, _ = state_sample(tmp_path)
    (root / 'assets/mesh/damaged.glb').write_bytes(glb({
        'asset': {'version': '2.0'}, 'scenes': [], 'images': [{'uri': uri}]}))
    with pytest.raises((ValueError, OSError)):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def station_sample(tmp_path):
    root, source, out = sample(tmp_path)
    service = json.loads((Path(__file__).resolve().parents[2]
                         / 'thaw-viewer/tests/art_fixtures/station_service_pack.json').read_text())['station_service']
    panel = root / 'assets' / service['scene'].removesuffix('#Scene0')
    panel.write_bytes(glb({'asset': {'version': '2.0'}, 'scenes': [{'nodes': []}],
                          'images': [{'uri': '../textures/panel.png'}]}))
    (root / 'assets/textures').mkdir()
    (root / 'assets/textures/panel.png').write_bytes(b'panel texture fixture')
    pack = json.loads(source.read_text())
    pack['station_service'] = service
    source.write_text(json.dumps(pack))
    return root, source, out, pack


def test_station_pack_binds_both_routes_and_serves_its_assets(tmp_path):
    from tools.viewer.web_check import serve
    root, source, out, original = station_sample(tmp_path)
    staged = inputs.stage(source, out)
    native = json.loads(Path(inputs.native_arguments(staged)[1]).read_text())
    browser = json.loads(parse_qs(urlencode(inputs.browser_query(staged)))['pack'][0])
    assert native['station_service'] == browser['station_service'] == original['station_service']
    assert native['resources'] == browser['resources'] == original['resources']
    panel = original['station_service']['scene'].removesuffix('#Scene0')
    assert 'presentation/staged/' + panel in staged['digests']
    assert 'presentation/staged/textures/panel.png' in staged['digests']
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    (bundle / 'index.html').write_bytes(b'unchanged bundle')
    server, port = serve(str(bundle), staged)
    try:
        for member in (panel, 'textures/panel.png'):
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/{browser["root"]}/{member}', timeout=2) as response:
                assert response.read() == (root / 'assets' / member).read_bytes()
        assert sorted(path.name for path in bundle.iterdir()) == ['index.html']
    finally:
        server.shutdown()
        server.server_close()
    (staged['mount'] / 'assets' / panel).write_bytes(b'changed panel')
    with pytest.raises(RuntimeError, match='changed'):
        inputs.native_arguments(staged)
    with pytest.raises(RuntimeError, match='changed'):
        inputs.browser_query(staged)


@pytest.mark.parametrize('member,value', [
    ('scene', 'embedded://mesh/panel.glb#Scene0'),
    ('scene', '../panel.glb#Scene0'), ('scene', 'mesh/panel.glb#Scene1'),
    ('scale', True), ('scale', 1e40), ('scale', 101),
    ('offset', [0, 0, 0]), ('offset', [0, 0, 1e-50]),
    ('input_port', [1e40, 0, 0]), ('output_port', [0, 0]),
    ('deposit_contact', [0, 11, 0]), ('process_contact', [0, False, 0]),
    ('output_port', [-.22, 0, 0]),
    ('output_port', [-.21000001, 0, 0]),
])
def test_station_invalid_contract_fails_before_staging(tmp_path, member, value):
    _, source, out, pack = station_sample(tmp_path)
    pack['station_service'][member] = value
    source.write_text(json.dumps(pack))
    with pytest.raises(ValueError, match='Station service|Presentation paths'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


@pytest.mark.parametrize('service', [[], {}, {'unexpected': 1}])
def test_station_schema_requires_the_complete_consumer_contract(tmp_path, service):
    _, source, out = sample(tmp_path)
    pack = json.loads(source.read_text())
    pack['station_service'] = service
    source.write_text(json.dumps(pack))
    with pytest.raises(ValueError, match='Station service requires'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def test_null_service_retains_old_pack_and_f32_port_boundary(tmp_path):
    _, source, out, pack = station_sample(tmp_path)
    pack['station_service']['input_port'] = [0, 0, 0]
    pack['station_service']['output_port'] = [.01, 0, 0]
    pack['station_service']['process_contact'][1] = 10.0000001
    assert inputs.document(json.dumps(pack)) == pack
    pack['station_service'] = None
    source.write_text(json.dumps(pack))
    staged = inputs.stage(source, out)
    assert json.loads(staged['native_pack'].read_text())['station_service'] is None
    assert all('station_interface' not in name and 'panel.png' not in name for name in staged['artifacts'])


def test_station_scene_and_dependencies_share_the_existing_asset_bound(tmp_path, monkeypatch):
    root, source, out, pack = station_sample(tmp_path)
    panel = pack['station_service']['scene'].removesuffix('#Scene0')
    total = sum((root / 'assets' / member).stat().st_size
                for member in ('mesh/ore.glb', panel, 'textures/panel.png'))
    monkeypatch.setattr(inputs, 'MAX_ASSET_BYTES', total - 1)
    with pytest.raises(ValueError, match='64 MiB staging bound'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


@pytest.mark.parametrize('existing', ['directory', 'link', 'broken-link'])
def test_staging_never_overwrites_existing_output(tmp_path, existing):
    _, source, out = sample(tmp_path)
    destination = out / 'presentation-input'
    if existing == 'directory':
        destination.mkdir()
    else:
        destination.symlink_to(out if existing == 'link' else out / 'absent', target_is_directory=True)
    with pytest.raises(FileExistsError):
        inputs.stage(source, out)


@pytest.mark.parametrize('uri', ['https://host/texture.png', '/outside.png', '../../../outside.png', '%2foutside.png', 'texture.png?alternate=1', 'texture.png#alternate'])
def test_external_dependencies_reject_network_absolute_and_escape(tmp_path, uri):
    _, source, out = sample(tmp_path, uri)
    (tmp_path / 'outside.png').write_bytes(b'outside')
    with pytest.raises((ValueError, FileNotFoundError)):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def test_symlink_cannot_escape_asset_root(tmp_path):
    root, source, out = sample(tmp_path)
    scene = root / 'assets/mesh/ore.glb'
    external = tmp_path / 'external.glb'
    external.write_bytes(scene.read_bytes())
    scene.unlink()
    scene.symlink_to(external)
    with pytest.raises(ValueError, match='escapes'):
        inputs.stage(source, out)


@pytest.mark.parametrize('component', ['file', 'directory'])
def test_actual_open_rejects_changed_source_links_and_closes_directories(tmp_path, monkeypatch, component):
    root, source, out = sample(tmp_path)
    external = tmp_path / 'outside'
    external.mkdir()
    (external / 'ore.glb').write_bytes(glb({'asset': {'version': '2.0'}, 'scenes': []}))
    original_open, original_close = os.open, os.close
    opened, closed, swapped = [], [], []

    def open_at(path, flags, *args, **kwargs):
        trigger = 'ore.glb' if component == 'file' else 'mesh'
        if path == trigger and kwargs.get('dir_fd') is not None and not swapped:
            if component == 'file':
                (root / 'assets/mesh/ore.glb').unlink()
                (root / 'assets/mesh/ore.glb').symlink_to(external / 'ore.glb')
            else:
                (root / 'assets/mesh').rename(root / 'assets/old-mesh')
                (root / 'assets/mesh').symlink_to(external, target_is_directory=True)
            swapped.append(True)
        descriptor = original_open(path, flags, *args, **kwargs)
        if flags & os.O_DIRECTORY:
            opened.append(descriptor)
        return descriptor

    def close_at(descriptor):
        closed.append(descriptor)
        return original_close(descriptor)

    monkeypatch.setattr(os, 'open', open_at)
    monkeypatch.setattr(os, 'close', close_at)
    with pytest.raises(OSError):
        inputs.stage(source, out)
    assert swapped and sorted(opened) == sorted(closed)
    assert not (out / 'presentation-input').exists()


def test_asset_links_within_root_require_materialization(tmp_path):
    root, source, out = sample(tmp_path)
    scene = root / 'assets/mesh/ore.glb'
    actual = root / 'assets/mesh/actual.glb'
    scene.rename(actual)
    scene.symlink_to(actual)
    with pytest.raises(OSError):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


@pytest.mark.parametrize('value', [1e100, -1e100, 1e40, -1e40, 10 ** 1000])
def test_unrepresentable_contact_rejects_before_staging(tmp_path, value):
    _, source, out = sample(tmp_path)
    pack = json.loads(source.read_text())
    pack['resources']['geothermal_ore']['contacts'] = [[value, 0, 0]]
    source.write_text(json.dumps(pack))
    with pytest.raises(ValueError, match='finite f32'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def test_finite_f32_rounding_limit_preserves_authored_coordinates(tmp_path):
    _, source, out = sample(tmp_path)
    pack = json.loads(source.read_text())
    point = [3.4028235e38, -3.4028235e38, 1e-100]
    pack['resources']['geothermal_ore']['contacts'] = [point]
    source.write_text(json.dumps(pack))
    result = inputs.stage(source, out)
    assert json.loads(result['native_pack'].read_text())['resources']['geothermal_ore']['contacts'] == [point]


@pytest.mark.parametrize('member', ['ore.glb', 'pack.json', 'browser-pack.json'])
def test_verification_rejects_replaced_staged_file_even_with_matching_bytes(tmp_path, monkeypatch, member):
    _, source, out = sample(tmp_path)
    external = tmp_path / 'other-copy'
    original_write, swapped = Path.write_bytes, []

    def write_copy(path, content):
        written = original_write(path, content)
        if path.name == member and 'presentation-input' in path.parts and not swapped:
            original_write(external, content)
            path.unlink()
            path.symlink_to(external)
            swapped.append(True)
        return written

    monkeypatch.setattr(Path, 'write_bytes', write_copy)
    with pytest.raises(OSError):
        inputs.stage(source, out)
    assert swapped


def test_staged_growth_rejects_after_a_bounded_verification_read(tmp_path, monkeypatch):
    _, source, out = sample(tmp_path)
    original_write, original_read = Path.write_bytes, inputs.bounded_read
    observed = []

    def write_copy(path, content):
        result = original_write(path, content)
        if path.name == 'ore.glb' and 'presentation-input' in path.parts:
            with path.open('ab') as stream:
                stream.truncate(134217729)
            observed.append({'expected_bytes': len(content)})
        return result

    def read_copy(root, path, limit):
        result = original_read(root, path, limit)
        if path.name == 'ore.glb' and 'presentation-input' in path.parts:
            observed[-1].update(read_limit=limit, actual_bytes=len(result))
        return result

    monkeypatch.setattr(Path, 'write_bytes', write_copy)
    monkeypatch.setattr(inputs, 'bounded_read', read_copy)
    with pytest.raises(RuntimeError, match='changed during staging'):
        inputs.stage(source, out)
    assert observed[0]['actual_bytes'] == observed[0]['read_limit'] == observed[0]['expected_bytes'] + 1


def test_relative_output_and_changed_browser_query_file(tmp_path, monkeypatch):
    _, source, out = sample(tmp_path)
    monkeypatch.chdir(tmp_path)
    result = inputs.stage(source, Path('run'))
    assert result['mount'] == out / 'presentation-input'
    external = tmp_path / 'other-pack'
    external.write_bytes(result['browser_pack'].read_bytes())
    result['browser_pack'].unlink()
    result['browser_pack'].symlink_to(external)
    with pytest.raises(RuntimeError, match='ownership changed'):
        inputs.browser_query(result)


def test_staging_checks_bound_before_reading_whole_asset(tmp_path, monkeypatch):
    root, source, out = sample(tmp_path)
    monkeypatch.setattr(inputs, 'MAX_ASSET_BYTES', 24)
    with pytest.raises(ValueError, match='staging bound'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def test_missing_or_truncated_scene_fails_before_staging(tmp_path):
    root, source, out = sample(tmp_path)
    scene = root / 'assets/mesh/ore.glb'
    scene.write_bytes(scene.read_bytes()[:-1])
    with pytest.raises(ValueError, match='complete'):
        inputs.stage(source, out)
    assert not (out / 'presentation-input').exists()


def test_real_loopback_serves_bound_pack_assets_and_unchanged_bundle(tmp_path):
    from tools.viewer.web_check import serve
    root, source, out = sample(tmp_path, '../textures/ore%20colour.png')
    (root / 'assets/textures').mkdir()
    (root / 'assets/textures/ore colour.png').write_bytes(b'actual external texture')
    result = inputs.stage(source, out)
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    (bundle / 'index.html').write_bytes(b'unchanged viewer bundle')
    (result['mount'] / 'private.log').write_bytes(b'not a published asset')
    server, port = serve(str(bundle), result)
    try:
        base = f'http://127.0.0.1:{port}/'
        with urllib.request.urlopen(base, timeout=2) as response:
            assert response.read() == b'unchanged viewer bundle'
        pack = json.loads(parse_qs(urlencode(inputs.browser_query(result)))['pack'][0])
        asset = pack['resources']['geothermal_ore']['scene'].removesuffix('#Scene0')
        with urllib.request.urlopen(base + pack['root'] + '/' + asset, timeout=2) as response:
            assert response.read() == (root / 'assets/mesh/ore.glb').read_bytes()
        with urllib.request.urlopen(base + pack['root'] + '/textures/ore%20colour.png', timeout=2) as response:
            assert response.read() == b'actual external texture'
        for path in ('__thaw_presentation__/assets/private.log', '__thaw_presentation__/assets/%2e%2e/private.log'):
            with pytest.raises(urllib.error.HTTPError) as failure:
                urllib.request.urlopen(base + path, timeout=2)
            assert failure.value.code == 404
        assert sorted(p.name for p in bundle.iterdir()) == ['index.html']
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize('component', ['file', 'directory'])
def test_private_http_open_rejects_changed_staged_links(tmp_path, monkeypatch, component):
    from tools.viewer.web_check import serve
    _, source, out = sample(tmp_path)
    result = inputs.stage(source, out)
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    external = tmp_path / 'outside'
    external.mkdir()
    (external / 'ore.glb').write_bytes(b'unpublished fixture bytes')
    assets = result['mount'] / 'assets'
    original_open, swapped = os.open, []

    def open_at(path, flags, *args, **kwargs):
        trigger = 'ore.glb' if component == 'file' else 'mesh'
        if path == trigger and kwargs.get('dir_fd') is not None and not swapped:
            if component == 'file':
                (assets / 'mesh/ore.glb').unlink()
                (assets / 'mesh/ore.glb').symlink_to(external / 'ore.glb')
            else:
                (assets / 'mesh').rename(assets / 'old-mesh')
                (assets / 'mesh').symlink_to(external, target_is_directory=True)
            swapped.append(True)
        return original_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, 'open', open_at)
    server, port = serve(str(bundle), result)
    try:
        with pytest.raises(urllib.error.HTTPError) as raised:
            urllib.request.urlopen(f'http://127.0.0.1:{port}/{inputs.MOUNT}/assets/mesh/ore.glb', timeout=3)
        assert raised.value.code == 404 and swapped
    finally:
        server.shutdown()
        server.server_close()


def test_producer_rejects_retained_private_http_helper(tmp_path, monkeypatch):
    from tools.viewer import producer, web_check
    monkeypatch.setattr(web_check, 'presentation_input', SimpleNamespace())
    with pytest.raises(RuntimeError, match='Loaded presentation helper'):
        producer.loaded_helpers(Path(__file__).resolve().parents[2])


@pytest.mark.parametrize('candidate', [False, True])
def test_actual_native_launch_consumes_staged_pack_and_reconnect_reuses_it(tmp_path, monkeypatch, candidate):
    from tools.viewer import selfplay
    _, source, out = sample(tmp_path)
    staged = inputs.stage(source, out) if candidate else None
    driver = object.__new__(selfplay.Native)
    driver.viewer_path = out / 'viewer.log'
    driver.viewer_path.touch()
    driver.viewer_log = io.StringIO()
    driver.args = SimpleNamespace(viewer_binary=tmp_path / 'viewer', presentation_inputs=staged)
    driver.route, driver.env = 'ws://127.0.0.1/fixture?token=fixture', {}
    commands = []
    def stop_before_process(command, **kwargs):
        commands.append(command)
        raise RuntimeError('Stopped before creating a native process')
    monkeypatch.setattr(selfplay.subprocess, 'Popen', stop_before_process)
    for _ in range(2):
        with pytest.raises(RuntimeError, match='Stopped before'):
            driver.launch()
    assert commands[0] == commands[1]
    assert commands[0][:6] == [str(driver.args.viewer_binary.resolve()), '--seat', driver.route,
                               '--screenshot-size', '1280x720', '--seat-ui-probe']
    if candidate:
        assert commands[0][6:] == ['--presentation-pack', str(staged['native_pack'])]
    else:
        assert len(commands[0]) == 6


def test_actual_browser_open_consumes_json_and_private_mount(tmp_path, monkeypatch):
    from tools.viewer import selfplay
    from tools.viewer.test_cdp import Endpoint
    _, source, out = sample(tmp_path)
    staged = inputs.stage(source, out)
    bundle = tmp_path / 'bundle'
    bundle.mkdir()
    (bundle / 'index.html').write_text('unchanged fixture')
    commands = []
    def respond(row, peer):
        commands.append(row)
        peer.send({'id': row['id'], 'result': {}})
    endpoint = Endpoint(respond)
    args = SimpleNamespace(browser_size='1280x720', web_dist=bundle, chromium='fixture',
                           enable_sound=False, record_video=False, renderer='webgpu', presentation_inputs=staged)
    process = SimpleNamespace(poll=lambda: 0)
    monkeypatch.setattr(selfplay.subprocess, 'Popen', lambda *args, **kwargs: process)
    page = [{'type': 'page', 'webSocketDebuggerUrl': endpoint.address}]
    monkeypatch.setattr(selfplay.urllib.request, 'urlopen', lambda *args, **kwargs: io.BytesIO(json.dumps(page).encode()))
    # Viewport physics has its separate actual Chrome control. This test
    # executes the real launch/navigation path against an actual socket peer.
    monkeypatch.setattr(selfplay, 'prepare_viewport', lambda *args: None)
    driver = object.__new__(selfplay.Browser)
    driver.out = out
    try:
        driver.open(args, 'ws://127.0.0.1/fixture?token=fixture', out)
        navigation = next(row for row in commands if row['method'] == 'Page.navigate')
        query = parse_qs(navigation['params']['url'].split('?', 1)[1])
        consumed = json.loads(query['pack'][0])
        assert consumed == json.loads(staged['browser_pack'].read_text())
        assert query['renderer'] == ['webgpu'] and query['ui_probe'] == ['1']
        assert consumed['root'] == '__thaw_presentation__/assets'
        assert sorted(p.name for p in bundle.iterdir()) == ['index.html']
    finally:
        driver.close()
        endpoint.close()


@pytest.mark.parametrize('timing', ['before-begin', 'after-begin'])
@pytest.mark.parametrize('member', ['presentation/source-pack', 'presentation/source/mesh/ore.glb',
                                  'presentation/staged/mesh/ore.glb', 'presentation/native-pack', 'presentation/browser-pack'])
def test_actual_producer_rejects_changed_consumed_inputs(tmp_path, monkeypatch, timing, member):
    from tools.viewer import producer, selfplay
    _, source, out = sample(tmp_path)
    staged = inputs.stage(source, out)
    for name in ('sim', 'bridge', 'viewer'):
        (out / name).write_bytes(('synthetic artifact ' + name).encode())
    monkeypatch.setenv('THAW_SIM_BINARY', str(out / 'sim'))
    monkeypatch.setattr(producer.subprocess, 'check_output',
                        lambda command, **kwargs: 'source-fixture' if 'rev-parse' in command else '')
    args = SimpleNamespace(renderer='native', mission='artifact-fixture', bridge_binary=out / 'bridge',
                           viewer_binary=out / 'viewer', presentation_inputs=staged)
    root = Path(producer.__file__).parents[2]
    if timing == 'after-begin':
        record = producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
        assert set(staged['artifacts']).issubset(record['artifacts'])
    path = staged['artifacts'][member]
    path.write_bytes(path.read_bytes() + b'changed')
    if timing == 'before-begin':
        with pytest.raises(RuntimeError, match='changed after staging'):
            producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
        assert not (out / 'producer.json').exists()
    else:
        with pytest.raises(RuntimeError, match='artifact changed'):
            producer.finish(root, out, record, False)
        failed = json.loads((out / 'producer.json').read_text())
        assert failed['status'] == 'failed' and member in failed['errors'][0]


@pytest.fixture
def producer_input(tmp_path, monkeypatch):
    from tools.viewer import producer, selfplay
    root, source, out = sample(tmp_path, '../textures/ore.png')
    (root / 'assets/textures').mkdir()
    (root / 'assets/textures/ore.png').write_bytes(b'declared fixture image')
    staged = inputs.stage(source, out)
    for name in ('sim', 'bridge', 'viewer'):
        (out / name).write_bytes(('declared only ' + name).encode())
    monkeypatch.setenv('THAW_SIM_BINARY', str(out / 'sim'))
    monkeypatch.setattr(producer.subprocess, 'check_output',
                        lambda command, **kwargs: 'source-fixture' if 'rev-parse' in command else '')
    args = SimpleNamespace(renderer='native', mission='binding-fixture', bridge_binary=out / 'bridge',
                           viewer_binary=out / 'viewer', presentation_inputs=staged)
    return producer, selfplay, Path(producer.__file__).parents[2], out, args, staged


@pytest.mark.parametrize('timing', ['before-begin', 'after-begin'])
@pytest.mark.parametrize('member', ['presentation/native-pack', 'presentation/browser-pack',
                                  'presentation/staged/mesh/ore.glb',
                                  'presentation/staged/textures/ore.png'])
def test_producer_rejects_same_byte_links_at_both_capture_boundaries(producer_input, timing, member):
    producer, selfplay, root, out, args, staged = producer_input
    if timing == 'after-begin':
        record = producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
    path = staged['artifacts'][member]
    alternate = out / 'different-root' / path.name
    alternate.parent.mkdir()
    alternate.write_bytes(path.read_bytes())
    path.unlink()
    path.symlink_to(alternate)
    assert path.read_bytes() == alternate.read_bytes()
    if timing == 'before-begin':
        with pytest.raises(RuntimeError, match='ownership changed'):
            producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
        assert not (out / 'producer.json').exists()
    else:
        with pytest.raises(RuntimeError, match='ownership changed'):
            producer.finish(root, out, record, True)
        failed = json.loads((out / 'producer.json').read_text())
        assert failed['status'] == 'failed' and member in failed['errors'][0]


@pytest.mark.parametrize('timing', ['before-begin', 'after-begin'])
@pytest.mark.parametrize('field', ['native_pack', 'browser_pack', 'mount'])
def test_producer_rejects_effective_path_redirect_at_both_boundaries(producer_input, timing, field):
    producer, selfplay, root, out, args, staged = producer_input
    if timing == 'after-begin':
        record = producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
    alternate = out / 'alternate'
    if field == 'mount':
        alternate.mkdir()
    else:
        alternate.write_text(json.dumps({'version': 1, 'resources': {}}))
    staged[field] = alternate
    if timing == 'before-begin':
        with pytest.raises(RuntimeError, match='Effective presentation path differs'):
            producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
    else:
        with pytest.raises(RuntimeError, match='Effective presentation path differs'):
            producer.finish(root, out, record, True)
        assert json.loads((out / 'producer.json').read_text())['status'] == 'failed'


def test_native_launch_rejects_redirect_before_starting_process(producer_input, monkeypatch):
    _, selfplay, _, out, args, staged = producer_input
    alternate = out / 'alternate.json'
    alternate.write_bytes(staged['native_pack'].read_bytes())
    staged['native_pack'] = alternate
    driver = object.__new__(selfplay.Native)
    driver.args, driver.route, driver.env = args, 'ws://127.0.0.1/fixture', {}
    driver.viewer_path = out / 'viewer.log'
    driver.viewer_path.touch()
    driver.viewer_log = io.StringIO()
    commands = []
    monkeypatch.setattr(selfplay.subprocess, 'Popen', lambda command, **kwargs: commands.append(command))
    with pytest.raises(RuntimeError, match='Effective presentation path differs'):
        driver.launch()
    assert commands == []


def test_changed_argument_input_set_rejects_at_completion(producer_input, tmp_path):
    producer, selfplay, root, out, args, _ = producer_input
    record = producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
    other = tmp_path / 'other'
    other.mkdir()
    _, source, output = sample(other)
    args.presentation_inputs = inputs.stage(source, output)
    with pytest.raises(RuntimeError, match='Live presentation input (inventory )?differs'):
        producer.finish(root, out, record, True)
    assert json.loads((out / 'producer.json').read_text())['status'] == 'failed'


def test_capture_report_does_not_serialize_live_arguments(producer_input):
    producer, selfplay, root, out, args, staged = producer_input
    record = producer.begin(root, out, args, selfplay.LOADED_RUNNER_SHA256)
    assert record.capture_args is args
    report = json.loads((out / 'producer.json').read_text())
    assert 'capture_args' not in report
    with pytest.raises(RuntimeError, match='Live presentation input inventory differs'):
        producer.validate(root, report)
    producer.finish(root, out, record, True)
    assert json.loads((out / 'producer.json').read_text())['errors'] == []


@pytest.mark.parametrize('sounds', [None, [], {'custom': 'x.ogg'}, {'process_start': '../x.ogg'},
                                  {'repel': '/x.ogg'}, {'process_work': 'x.wav'},
                                  {'leviathan_retreat': 'x%20.ogg'}, {'repel': 8}])
def test_action_sound_extension_rejects_malformed_fields(sounds):
    with pytest.raises(ValueError):
        inputs.document(json.dumps({'version': 1, 'action_sounds': sounds}))
