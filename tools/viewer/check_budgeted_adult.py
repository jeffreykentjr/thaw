"""Check the optional newly authored adult, with real Blender geometry.

Run with Blender --python and -- --out DIRECTORY. This does not accept an
installed asset or claim identical legacy cup topology or terrain fitting.
"""

import argparse
import copy
import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_fungus_family as builder
from check_colony_authoring import fingerprint, refuses
from colony_support import blender_snapshot, restyle_snapshot, validate
from fungus_budgeted_adult import make_part
from fungus_supported_parts import finish


def capture_cups(part):
    """Track actual newly created cup faces, rather than a spatial cutoff."""
    original = part.lathe
    cups = set()

    def lathe(*args, **kwargs):
        before = set(part.bm.faces)
        result = original(*args, **kwargs)
        cups.update(set(part.bm.faces) - before)
        return result

    part.lathe = lathe
    return cups


def unchanged_faces(part, cups):
    # The legacy pod/pore selector can vary with BMesh enumeration. The existing
    # checker compares those materials as one full surface, including UV/shade.
    original_faces = part.bm.faces
    class Surface:
        pass
    surface = Surface()
    surface.bm = Surface()
    surface.bm.faces = [f for f in original_faces if f not in cups]
    surface.names, surface.shade, surface.uv = part.names, part.shade, part.uv
    return fingerprint(surface, pore_class=True)


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    materials = builder.reset()
    results = []
    for index, recipe in enumerate(builder.DECORATIVE_RECIPES['adult']):
        seed, height, cups, pods, spread, offset = recipe
        legacy = builder.Part(materials, supported=True)
        candidate = make_part(materials, index)
        legacy_cups, candidate_cups = capture_cups(legacy), capture_cups(candidate)
        old_rng, new_rng = random.Random(seed), random.Random(seed)
        builder.bush(legacy, old_rng, height, cups, pods=pods, spread=spread)
        builder.bush(candidate, new_rng, height, cups, pods=pods, spread=spread)
        assert old_rng.getstate() == new_rng.getstate(), 'adult layout random draws changed'
        assert unchanged_faces(legacy, legacy_cups) == unchanged_faces(candidate, candidate_cups), \
            'upper trunk, supports, pods or nodules changed'
        assert len(candidate_cups) < len(legacy_cups), 'new authored cup topology was not constructed'
        assert legacy.pivots == candidate.pivots, 'authored adult origins changed'
        # Report complete body bounds without treating a bounding box as a
        # substitute for the required comparative full-shape images.
        old = np.asarray([tuple(v.co) for v in legacy.bm.verts])
        new = np.asarray([tuple(v.co) for v in candidate.bm.verts])
        results.append({'bush':index, 'seed':seed, 'height':height, 'cups':cups,
                        'pods':pods, 'spread':spread, 'offset':offset,
                        'legacy_bounds':[old.min(0).tolist(), old.max(0).tolist()],
                        'candidate_bounds':[new.min(0).tolist(), new.max(0).tolist()],
                        'legacy_cup_faces':len(legacy_cups), 'candidate_cup_faces':len(candidate_cups)})
        legacy.bm.free()
        finish(candidate, f'colony_bush_{index}', Vector(offset), pods)
    bpy.context.view_layer.update()
    objects = list(bpy.context.scene.objects)
    records = blender_snapshot(objects)
    assert validate(records) == 3
    assert len(objects) == 115, 'adult lost a complete authored part'
    for obj in objects:
        if obj.type != 'MESH':
            continue
        mesh = obj.data
        assert all(math.isfinite(c) for v in mesh.vertices for c in v.co), 'nonfinite body surface'
        assert all(p.area > 1e-12 and math.isfinite(p.area) for p in mesh.polygons), 'degenerate body face'
        assert all(abs(v.normal.length-1) < 1e-4 for v in mesh.vertices), 'invalid authored shading normal'
        uv = [tuple(loop.uv) for loop in mesh.uv_layers['SurfaceUV'].data]
        assert all(math.isfinite(c) for point in uv for c in point), 'nonfinite source UV'
        if obj.get('colony_part') == 'stem_canopy' or str(obj.get('colony_part', '')).startswith('foot_cup_'):
            assert len(set(uv)) > 20, 'cup lost its spatial source UV'
    refuses(records, lambda rs:rs.remove(next(r for r in rs if r.get('part') == 'foot_cup_2')))
    refuses(records, lambda rs:rs.append(copy.deepcopy(rs[0])))
    refuses(records, lambda rs:next(r for r in rs if r.get('part') == 'socket_stem_canopy')['faces'].pop())
    meshes = {o.name:[tuple(v.co) for v in o.data.vertices] for o in objects if o.type == 'MESH'}
    upper = bpy.data.objects['colony_bush_0/stem_canopy']
    before = upper.matrix_world.copy()
    core = bpy.data.objects['colony_bush_0/basal_core']
    for axis in ('x', 'y'):
        for angle in (-20, 20):
            setattr(core.rotation_euler, axis, math.radians(angle))
            bpy.context.view_layer.update()
            assert validate(blender_snapshot(objects), rest=False) == 3
            assert upper.matrix_world == before, 'core pose leans the upright canopy'
            assert all(meshes[o.name] == [tuple(v.co) for v in o.data.vertices]
                       for o in objects if o.type == 'MESH'), 'pose mutated authored rest coordinates'
        setattr(core.rotation_euler, axis, 0)
    root = bpy.data.objects['colony_bush_0']
    root.location += Vector((12, -7, 3))
    root.rotation_euler.z = .37
    root.scale = (1.2, .8, 1.1)
    bpy.context.view_layer.update()
    assert validate(blender_snapshot(objects)) == 3
    root.location = builder.DECORATIVE_RECIPES['adult'][0][-1]
    root.rotation_euler.z = 0
    root.scale = (1, 1, 1)
    cores = [bpy.data.objects[f'colony_bush_{i}/basal_core'].data for i in range(3)]
    assert len({m.as_pointer() for m in cores}) == 3, 'bushes share mutable geometry'
    saved, other = cores[0].vertices[0].co.copy(), cores[1].vertices[0].co.copy()
    cores[0].vertices[0].co.x += 1
    assert cores[1].vertices[0].co == other
    cores[0].vertices[0].co = saved
    bpy.context.view_layer.update()
    snapshot = restyle_snapshot(objects)
    path = out / 'thaw_fungus_adult_raw.glb'
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', export_yup=True,
                              export_apply=True, export_extras=True, export_vertex_color='ACTIVE')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=True)
    assert validate(blender_snapshot(list(bpy.context.scene.objects))) == 3
    for obj in bpy.context.scene.objects:
        original = snapshot[obj.name]
        assert np.allclose(original['matrix'], np.asarray(obj.matrix_world), atol=2e-6, rtol=1e-6)
        if obj.type == 'MESH':
            vertices = np.asarray(original['vertices'])
            assert all(np.min(np.linalg.norm(vertices-np.asarray(v.co), axis=1)) <= 2e-6
                       for v in obj.data.vertices), 'export changed local authored geometry'
    triangles = sum(len(p.vertices)-2 for o in bpy.context.scene.objects if o.type == 'MESH' for p in o.data.polygons)
    budget = json.loads((builder.ROOT/'tools/viewer/families/pbr.json').read_text())['families']['fungus']['tri_budget']
    assert budget == 14000 and triangles <= budget, f'adult {triangles} exceeds unchanged budget {budget}'
    (out/'adult-controls.json').write_text(json.dumps({'bushes':results, 'triangles':triangles, 'budget':budget,
                                                     'objects':len(bpy.context.scene.objects),
                                                     'limits':'new topology; authoring only; no installed terrain or asset acceptance'}, indent=2)+'\n')
    print('BUDGETED ADULT AUTHORING PASS', triangles, 'triangles')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.out.resolve().is_relative_to(builder.ROOT/'thaw-viewer/assets'):
        raise ValueError('candidate authoring must stay outside bundled assets')
    run(args.out)
