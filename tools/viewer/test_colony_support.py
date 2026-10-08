"""Authoring contract controls, independent of Blender and terrain placement."""

import copy
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from colony_support import check_original_surfaces, check_restyle, enclosed, restore_child_transforms, validate
from restyle_family import run_asset, supported_colony_assets
from fungus_budgeted_adult import profile_samples


@pytest.mark.skipif(not os.environ.get('THAW_COLONY_AUTHORING_BASELINE'),
                    reason='real Blender controls require an explicitly supplied baseline and CPU slot')
def test_real_blender_authoring_controls(tmp_path):
    from blender_path import find_blender
    subprocess.run([find_blender(), '-b', '--factory-startup', '-t', '8', '--python-exit-code', '1', '--python',
                    str(Path(__file__).with_name('check_colony_authoring.py')), '--',
                    '--baseline', os.environ['THAW_COLONY_AUTHORING_BASELINE'], '--out', str(tmp_path)],
                   check=True, timeout=1200)


@pytest.mark.skipif(not os.environ.get('THAW_BUDGETED_ADULT_CONTROLS'),
                    reason='new adult topology controls require an explicit reserved Blender CPU slot')
def test_real_budgeted_adult_authoring_controls(tmp_path):
    from blender_path import find_blender
    subprocess.run([find_blender(), '-b', '--factory-startup', '-t', '8', '--python-exit-code', '1', '--python',
                    str(Path(__file__).with_name('check_budgeted_adult.py')), '--', '--out', str(tmp_path)],
                   check=True, timeout=1200)


def scene():
    root = 'colony_bush_0'
    identity = np.eye(4).tolist()
    ring = [[.2,0,0], [0,.2,0], [-.2,0,0], [0,-.2,0]]
    surface = [[1,0,0], [-1,0,0], [0,1,0], [0,-1,0], [0,0,1], [0,0,-1]]
    faces = [[4,0,2], [4,2,1], [4,1,3], [4,3,0],
             [5,2,0], [5,1,2], [5,3,1], [5,0,3]]
    records = [{'name':root, 'root':True, 'pods':1}]
    roles = ['stem_canopy','basal_core','socket_stem_canopy']
    roles += [f'{kind}_{i}' for kind in ('buttress','tendril','socket_buttress','socket_tendril') for i in range(5)]
    roles += ['pod_0'] + [f'nodule_{i}' for i in range(10)] + [f'foot_cup_{i}' for i in range(3)]
    for role in roles:
        parent = ('basal_core' if role.startswith(('tendril_', 'socket_tendril_')) or role == 'socket_stem_canopy'
                  else 'stem_canopy' if role.startswith(('buttress_', 'socket_buttress_')) else None)
        attached = role in ('stem_canopy','basal_core') or role.startswith(('buttress_','tendril_'))
        records.append({'name':root+'/'+role,'part':role,'parent':root+'/'+parent if parent else root,
                        'matrix':copy.deepcopy(identity),'vertices':copy.deepcopy(surface if role.startswith('socket_') else ring),
                        'faces':copy.deepcopy(faces if role.startswith('socket_') else [[0,1,2],[0,2,3]]),
                        'attachment':copy.deepcopy(ring if attached else []),
                        'support':copy.deepcopy(ring if role == 'basal_core' or role.startswith(('buttress_', 'tendril_', 'pod_', 'nodule_', 'foot_cup_')) else [])})
    return records


def part(records, role):
    return next(r for r in records if r.get('part') == role)


@pytest.mark.parametrize('missing', ['stem_canopy','basal_core','socket_stem_canopy','buttress_2','tendril_4','socket_tendril_1','foot_cup_2','nodule_9','pod_0'])
def test_missing_named_part_or_socket_refuses(missing):
    records=scene();records.remove(part(records,missing))
    with pytest.raises(ValueError, match='missing'):validate(records)


def test_duplicate_named_part_and_root_refuse():
    records=scene();records.append(copy.deepcopy(records[1]))
    with pytest.raises(ValueError, match='duplicate'):validate(records)
    records=scene();records.append(copy.deepcopy(records[0]))
    with pytest.raises(ValueError, match='duplicate'):validate(records)


def test_bush_root_cannot_inherit_another_bush_pose():
    records = scene(); records[0]['parent'] = 'other_bush'
    with pytest.raises(ValueError, match='independent'): validate(records)


def test_rest_seam_uses_actual_attachment_vertices():
    records=scene();assert validate(records)==1
    core=part(records,'basal_core')
    core['matrix'][2][3]=.05
    with pytest.raises(ValueError, match='rest seam'):validate(records)
    assert validate(records,rest=False)==1
    core['attachment'][0]=[0,0,-.3]
    with pytest.raises(ValueError, match='actual attachment'):validate(records,rest=False)


def test_unused_vertex_cannot_fabricate_an_attachment():
    records = scene(); core = part(records, 'basal_core')
    core['vertices'].append([0, 0, .1]); core['attachment'] = [[0, 0, .1]]
    with pytest.raises(ValueError, match='actual attachment'): validate(records)


def test_independent_growth_requires_its_actual_authored_support():
    records = scene(); part(records, 'foot_cup_1')['support'] = [[0, 0, .1]]
    with pytest.raises(ValueError, match='actual attachment'): validate(records)


@pytest.mark.parametrize('rotation', [.1, .7, math.pi/2])
def test_rotated_socket_uses_actual_convex_geometry(rotation):
    records=scene();c,s=math.cos(rotation),math.sin(rotation)
    transform=np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1]])
    part(records,'basal_core')['matrix']=transform.tolist()
    part(records,'socket_stem_canopy')['matrix']=transform.tolist()
    assert validate(records,rest=False)==1
    # Translation breaks overlap even though names and parenting remain intact.
    part(records,'stem_canopy')['matrix'][0][3]=2
    with pytest.raises(ValueError, match='escapes'):validate(records,rest=False)


def test_nonuniform_parent_transform_preserves_plane_test_and_seam():
    records=scene();transform=np.diag([2,3,4,1]);transform[:3,3]=[12,-9,7]
    for r in records[1:]:r['matrix']=transform.tolist()
    assert validate(records)==1
    part(records,'buttress_0')['matrix'][0][3]+=8
    with pytest.raises(ValueError,match='escapes'):validate(records)


@pytest.mark.parametrize('bad', ['open','nonconvex','empty','nonfinite','singular','wrong_parent'])
def test_invalid_actual_socket_or_hierarchy_refuses(bad):
    records=scene();socket=part(records,'socket_stem_canopy')
    if bad=='open':socket['faces'].pop()
    if bad=='nonconvex':socket['vertices'][0]=[0,0,0]
    if bad=='empty':socket['vertices']=[]
    if bad=='nonfinite':socket['vertices'][0][0]=float('nan')
    if bad=='singular':socket['matrix'][0][0]=0
    if bad=='wrong_parent':socket['parent']='colony_bush_0/stem_canopy'
    with pytest.raises(ValueError):validate(records)


def test_containment_refuses_a_point_in_the_bounds_but_outside_the_surface():
    socket=part(scene(),'socket_stem_canopy')
    assert enclosed(socket,np.array([[.2,.2,.2]]))
    assert not enclosed(socket,np.array([[.9,.9,0]]))


def state():
    return {'root':{'parent':None,'matrix':np.eye(4).tolist(),'vertices':[],'uv':[]},
            'child':{'parent':'root','matrix':[[1,0,0,3],[0,1,0,0],[0,0,1,1],[0,0,0,1]],
                     'vertices':[[.1,.2,.3]],'uv':[[.25,.5]]}}


def test_material_pass_preserves_parent_transforms_and_source_uvs():
    original=state();current=copy.deepcopy(original);scaling=np.diag([3,3,3,1])
    for r in current.values():r['matrix']=(scaling@np.asarray(r['matrix'])).tolist()
    check_restyle(original,current,3)
    assert original==state()


def transform_documents():
    original = {'nodes':[{'name':'root', 'children':[1], 'extras':{'colony_root':True}},
                         {'name':'child', 'translation':[.1,.2,.3], 'extras':{'colony_part':'basal_core'}}]}
    exported = copy.deepcopy(original)
    exported['nodes'][0].update(scale=[1.7,1.7,1.7], translation=[-9,0,9])
    exported['nodes'][1]['translation'][1] += 5e-7
    return original, exported


def test_material_export_restores_authored_child_transform_without_changing_roots_or_inputs():
    original, exported = transform_documents()
    before = copy.deepcopy(exported)
    restored = restore_child_transforms(original, exported)
    assert restored['nodes'][0] == exported['nodes'][0]
    assert restored['nodes'][1] == original['nodes'][1]
    assert exported == before and original == transform_documents()[0]


@pytest.mark.parametrize('bad', ['duplicate','missing','parent','extras','translation','scale','rotation','nonfinite'])
def test_material_export_refuses_changes_beyond_transform_serialization(bad):
    original, exported = transform_documents()
    if bad == 'duplicate':exported['nodes'].append(copy.deepcopy(exported['nodes'][1]))
    if bad == 'missing':exported['nodes'][1]['name'] = 'missing'
    if bad == 'parent':exported['nodes'][0].pop('children')
    if bad == 'extras':exported['nodes'][1]['extras']['colony_part'] = 'other'
    if bad == 'translation':exported['nodes'][1]['translation'][0] += .0001
    if bad == 'scale':exported['nodes'][1]['scale'] = [2,1,1]
    if bad == 'rotation':exported['nodes'][1]['rotation'] = [0,0,1,0]
    if bad == 'nonfinite':exported['nodes'][1]['translation'][0] = float('nan')
    before = copy.deepcopy(exported)
    with pytest.raises(ValueError):restore_child_transforms(original, exported)
    # JSON preserves the NaN token here; this checks no partial mutation.
    assert json.dumps(exported) == json.dumps(before)


@pytest.mark.parametrize('bad', ['parent','flatten','mesh','uv','wrong_scale'])
def test_restyle_refuses_geometry_or_hierarchy_changes(bad):
    original=state();current=copy.deepcopy(original)
    if bad=='parent':current['child']['parent']=None
    if bad=='flatten':del current['root']
    if bad=='mesh':current['child']['vertices'][0][0]+=.01
    if bad=='uv':current['child']['uv'][0][0]+=.01
    with pytest.raises(ValueError):check_restyle(original,current,2 if bad=='wrong_scale' else 1)


def test_candidate_recipes_retain_actual_palette_scale_and_budget(tmp_path):
    manifest = json.loads(Path(__file__).with_name('families').joinpath('pbr.json').read_text())
    original = copy.deepcopy(manifest)
    assets = supported_colony_assets(manifest, tmp_path)
    for asset in assets:
        baseline = next(a for a in original['assets'] if a['name'] == asset['name'])
        assert {k:v for k,v in asset.items() if k not in ('source', 'supported_parts')} == {k:v for k,v in baseline.items() if k != 'source'}
        assert asset['supported_parts'] is True
        assert Path(asset['source']).parent == tmp_path.resolve()
    assert manifest == original
    assert manifest['families']['fungus']['tri_budget'] == 14000
    assert all(a['chart'] != 'fungus_colony' for a in assets)


@pytest.mark.parametrize('bad', ['missing', 'duplicate'])
def test_candidate_recipes_refuse_incomplete_or_duplicate_forms(tmp_path, bad):
    manifest = {'assets':[{'name':f'thaw_trellis_moss_{kind}'} for kind in ('adult','juvenile','spent')]}
    if bad == 'missing':manifest['assets'].pop()
    else:manifest['assets'].append(copy.deepcopy(manifest['assets'][0]))
    with pytest.raises(ValueError):supported_colony_assets(manifest, tmp_path)


def test_supported_parts_refuse_recolor_path_without_hierarchy_check(tmp_path):
    manifest = {'families':{'fungus':{'in_place':True,'palette':'flora'}},'palettes':{'flora':{}}}
    asset = {'name':'candidate','family':'fungus','source':'missing.glb','supported_parts':True}
    with pytest.raises(ValueError, match='hierarchy-preserving'):run_asset(manifest, asset, tmp_path, None)
    asset['supported_parts'] = 'true'
    with pytest.raises(ValueError, match='boolean'):run_asset(manifest, asset, tmp_path, None)


def surfaces():
    corners = np.array([[.00000499,0,0,0,0,1,1,1,1], [.1,0,0,1,0,.5,.5,.5,1], [0,.1,0,0,1,1,1,1,1]])
    return [('stalk', corners), ('stalk', corners+np.array([0,0,.1,0,0,0,0,0,0]))]


def test_finished_surfaces_match_faces_and_corners_independently_of_order():
    original = surfaces(); current = copy.deepcopy(original)[::-1]
    current[0] = (current[0][0], current[0][1][::-1])
    current[1][1][0,0] += .00000002
    check_original_surfaces(original, current)


@pytest.mark.parametrize('bad', ['position', 'uv', 'shade', 'material', 'duplicate'])
def test_finished_surface_comparison_refuses_real_changes(bad):
    original = surfaces(); current = copy.deepcopy(original)
    if bad == 'position':current[0][1][0,0] += .000004
    if bad == 'uv':current[0][1][0,3] += .001
    if bad == 'shade':current[0][1][0,5] += .01
    if bad == 'material':current[0] = ('rim', current[0][1])
    if bad == 'duplicate':current[1] = copy.deepcopy(current[0])
    with pytest.raises(ValueError):check_original_surfaces(original, current)


@pytest.mark.parametrize('primary,foot', [(True,False),(False,False),(True,True),(False,True)])
def test_adult_profile_retains_anatomical_endpoints_and_complete_beveled_rim(primary, foot):
    outer = profile_samples(15, primary=primary, foot=foot)
    inner = profile_samples(12, primary=primary, foot=foot)
    assert outer[0] == 0 and outer[-1] == 14 and 6 in outer
    assert inner[:3] == (0,1,2) and inner[-1] == 11
    assert tuple(sorted(set(outer))) == outer
    assert tuple(sorted(set(inner))) == inner


@pytest.mark.parametrize('ring_count', [0, 6, 11, 13, 14, 16])
def test_adult_profile_refuses_unknown_anatomy_instead_of_truncating(ring_count):
    with pytest.raises(ValueError, match='complete authored'):profile_samples(ring_count, primary=True, foot=False)
