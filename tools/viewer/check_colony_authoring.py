"""Execute real Blender authoring controls, outside the installed asset bundle.

Run with Blender's --python and -- --baseline PATH --out DIRECTORY. The baseline
is the unchanged main builder; only its definitions are loaded, never exports.
This checks authoring and GLB round trips, not renderer or terrain acceptance.
"""

import argparse
import ast
import copy
import json
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_fungus_family as builder
from colony_support import blender_snapshot, check_original_surfaces, restyle_snapshot, validate
from fungus_supported_parts import finish, weld_original


def fingerprint(part, *, pore_class=False):
    """Full surfaces regardless of ordering; optionally group pod/pore faces.

    The legacy pore selector uses BMesh sphere face order, which can differ
    even between two executions of the unchanged baseline. Grouping those
    two materials retains their complete geometry, UVs and shade comparison.
    Palette values and the inherited selector are checked separately.
    """
    return sorted((('pod_surface' if pore_class and part.names[f.material_index] in ('pod', 'pore')
                    else part.names[f.material_index]), f.smooth,
                   tuple(sorted((tuple(v.co), part.shade.get(v, 1.0), tuple(loop[part.uv].uv))
                                for v, loop in zip(f.verts, f.loops)))) for f in part.bm.faces)


def refuses(records, mutate):
    records = copy.deepcopy(records)
    mutate(records)
    try:
        validate(records)
    except ValueError:
        return
    raise AssertionError('invalid actual authored geometry was accepted')


def finished_faces(objects, offset):
    faces = []
    for obj in objects:
        if obj.type != 'MESH' or str(obj.get('colony_part', '')).startswith('socket_'):
            continue
        mesh = obj.data
        for poly in mesh.polygons:
            material = mesh.materials[poly.material_index].name
            if material in ('fungus seed pod', 'fungus pod pore'):
                material = 'pod_surface'
            corners = []
            for i in poly.loop_indices:
                point = obj.matrix_world @ mesh.vertices[mesh.loops[i].vertex_index].co - offset
                corners.append(tuple(point) + tuple(mesh.uv_layers[0].data[i].uv)
                               + tuple(mesh.color_attributes.active_color.data[i].color_srgb))
            corners.sort(key=lambda row:tuple(round(x, 5) for x in row))
            faces.append((material, np.asarray(corners)))
    faces.sort(key=lambda face:(face[0], tuple(round(x, 5) for x in face[1].ravel())))
    return faces


def run(baseline, out):
    tree = ast.parse(baseline.read_text())
    definitions = ast.Module(body=[n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef))], type_ignores=[])
    legacy = {'__file__':str(baseline), '__name__':'legacy_colony_builder'}
    exec(compile(definitions, str(baseline), 'exec'), legacy)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    inherited_pore_variation = []
    for kind, recipes in builder.DECORATIVE_RECIPES.items():
        def palette(materials):
            return {key:{name:tuple(value.default_value) if hasattr(value.default_value, '__len__') else value.default_value
                         for name, value in material.node_tree.nodes['Principled BSDF'].inputs.items()
                         if name in ('Base Color', 'Roughness', 'Metallic')}
                    for key, material in materials.items()}
        baseline_palette = palette(legacy['reset']())
        materials = builder.reset()
        assert baseline_palette == palette(materials), 'original material palette changed'
        for index, (seed, height, cups, pods, spread, offset) in enumerate(recipes):
            old = legacy['Part'](materials)
            repeated = legacy['Part'](materials)
            new = builder.Part(materials, supported=True)
            old_rng, repeat_rng, new_rng = random.Random(seed), random.Random(seed), random.Random(seed)
            legacy['bush'](old, old_rng, height, cups, spent=kind == 'spent', pods=pods, spread=spread)
            legacy['bush'](repeated, repeat_rng, height, cups, spent=kind == 'spent', pods=pods, spread=spread)
            builder.bush(new, new_rng, height, cups, spent=kind == 'spent', pods=pods, spread=spread)
            assert fingerprint(old, pore_class=True) == fingerprint(repeated, pore_class=True)
            assert fingerprint(old, pore_class=True) == fingerprint(new, pore_class=True), 'original geometry, UVs or shade changed'
            variation = fingerprint(old) != fingerprint(repeated)
            if fingerprint(old) != fingerprint(new):
                assert variation, 'material assignment changed without a baseline variation witness'
            inherited_pore_variation.append({'kind':kind, 'seed':seed, 'baseline_repeat_differs':variation})
            assert old_rng.getstate() == repeat_rng.getstate() == new_rng.getstate(), 'original random draws changed'
            old_obj = old.finish('legacy_body')
            bpy.context.view_layer.update()
            expected_finished = finished_faces([old_obj], Vector())
            old_mesh = old_obj.data
            bpy.data.objects.remove(old_obj, do_unlink=True)
            bpy.data.meshes.remove(old_mesh)
            repeated.bm.free()
            weld_original(new)
            expected = {(tuple(v.co), tuple(loop[new.uv].uv)) for f in new.bm.faces
                        if new.sections[f] == 'stem_canopy' for v, loop in zip(f.verts, f.loops)}
            root = finish(new, f'colony_bush_{index}', Vector(offset), pods)
            upper = bpy.data.objects[root.name+'/stem_canopy']
            actual = {(tuple(upper.data.vertices[l.vertex_index].co), tuple(upper.data.uv_layers[0].data[l.index].uv))
                      for l in upper.data.loops}
            assert expected == actual, 'upper body rest coordinates or UVs changed'
            actual_finished = finished_faces([o for o in bpy.context.scene.objects if o.name.startswith(root.name+'/')], Vector(offset))
            try:
                check_original_surfaces(expected_finished, actual_finished)
            except ValueError:
                difference = {'kind':kind, 'seed':seed,
                              'baseline':[(m, c.tolist()) for m, c in expected_finished],
                              'candidate':[(m, c.tolist()) for m, c in actual_finished]}
                (out/'finished-difference.json').write_text(json.dumps(difference)+'\n')
                raise
        bpy.context.view_layer.update()
        records = blender_snapshot(list(bpy.context.scene.objects))
        assert validate(records) == len(recipes)
        refuses(records, lambda rs: rs.remove(next(r for r in rs if r.get('part') == 'basal_core')))
        refuses(records, lambda rs: rs.append(copy.deepcopy(rs[0])))
        refuses(records, lambda rs: next(r for r in rs if r.get('part') == 'socket_stem_canopy')['faces'].pop())
        root = bpy.data.objects['colony_bush_0']
        core = bpy.data.objects[root.name+'/basal_core']
        upper = bpy.data.objects[root.name+'/stem_canopy']
        before = upper.matrix_world.copy()
        original_meshes = {o.name:[tuple(v.co) for v in o.data.vertices] for o in bpy.context.scene.objects if o.type == 'MESH'}
        for angle in (-20, 20):
            core.rotation_euler.y = math.radians(angle)
            bpy.context.view_layer.update()
            assert validate(blender_snapshot(list(bpy.context.scene.objects)), rest=False) == len(recipes)
            assert upper.matrix_world == before, 'core articulation leans upper body'
            assert all(original_meshes[o.name] == [tuple(v.co) for v in o.data.vertices]
                       for o in bpy.context.scene.objects if o.type == 'MESH'), 'pose mutated rest geometry'
        core.rotation_euler.y = 0
        root.location += Vector((12, -7, 3))
        root.rotation_euler.z = .37
        root.scale = (1.2, .8, 1.1)
        bpy.context.view_layer.update()
        assert validate(blender_snapshot(list(bpy.context.scene.objects))) == len(recipes)
        root.location = recipes[0][-1]
        root.rotation_euler.z = 0
        root.scale = (1, 1, 1)
        if len(recipes) > 1:
            meshes = [bpy.data.objects[f'colony_bush_{i}/basal_core'].data for i in range(len(recipes))]
            assert len({m.as_pointer() for m in meshes}) == len(meshes), 'bush meshes share mutable data'
            other = meshes[1].vertices[0].co.copy()
            saved = meshes[0].vertices[0].co.copy()
            meshes[0].vertices[0].co.x += 1
            assert meshes[1].vertices[0].co == other, 'one instance changed another'
            meshes[0].vertices[0].co = saved
        bpy.context.view_layer.update()
        before_roundtrip = restyle_snapshot(list(bpy.context.scene.objects))
        path = out / f'thaw_fungus_{kind}_raw.glb'
        bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', export_yup=True,
                                  export_apply=True, export_extras=True, export_vertex_color='ACTIVE')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=True)
        assert validate(blender_snapshot(list(bpy.context.scene.objects))) == len(recipes), 'GLB lost authored contract'
        for obj in bpy.context.scene.objects:
            original = before_roundtrip[obj.name]
            assert np.allclose(original['matrix'], np.asarray(obj.matrix_world), atol=2e-6, rtol=1e-6)
            if obj.type == 'MESH':
                # Export may split or reorder vertices at UV/material seams.
                source = np.asarray(original['vertices'])
                assert all(np.min(np.linalg.norm(source-np.asarray(v.co), axis=1)) <= 2e-6 for v in obj.data.vertices)
        tris = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')
        results.append({'kind':kind, 'bushes':len(recipes), 'objects':len(bpy.context.scene.objects), 'triangles':tris,
                        'bytes':path.stat().st_size})
    # The default path remains numerically identical, including the gather bush.
    for seed, height, cups, pods, spread in [(31,7,4,2,1.5), (57,3.2,3,1,.9), (83,2.8,3,1,.9), (19,3.6,3,1,.9)]:
        materials = builder.reset()
        old, new = legacy['Part'](materials), builder.Part(materials)
        a, b = random.Random(seed), random.Random(seed)
        legacy['bush'](old,a,height,cups,pods=pods,spread=spread,spent=seed==83)
        builder.bush(new,b,height,cups,pods=pods,spread=spread,spent=seed==83)
        assert fingerprint(old, pore_class=True) == fingerprint(new, pore_class=True) and a.getstate() == b.getstate()
        old_obj, new_obj = old.finish('legacy'), new.finish('current')
        assert sorted(tuple(v.co) for v in old_obj.data.vertices) == sorted(tuple(v.co) for v in new_obj.data.vertices)
        def mesh_surfaces(obj):
            return sorted(tuple(sorted((tuple(obj.data.vertices[obj.data.loops[i].vertex_index].co),
                                        tuple(obj.data.uv_layers[0].data[i].uv)) for i in p.loop_indices))
                          for p in obj.data.polygons)
        assert mesh_surfaces(old_obj) == mesh_surfaces(new_obj)
    (out/'authoring-controls.json').write_text(json.dumps({'results':results, 'default_unchanged':True,
                                                          'inherited_pore_variation':inherited_pore_variation,
                                                          'limits':'authoring only; no installed terrain or rendering'}, indent=2)+'\n')
    print('AUTHORING CONTROLS PASS', json.dumps(results))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.out.resolve().is_relative_to(builder.ROOT/'thaw-viewer'/'assets'):
        raise ValueError('authoring controls must not overwrite bundled assets')
    run(args.baseline, args.out)
