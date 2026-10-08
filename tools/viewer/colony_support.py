"""Validate authored colony parts and their actual convex socket surfaces.

This authoring contract does not fit parts to terrain or approve rendering.
Snapshots contain complete meshes, matrices and explicit attachment vertices.
"""

from __future__ import annotations

import numpy as np
import copy
from itertools import product


def restore_child_transforms(original, exported):
    """Retain exact authored child transforms after a supported material pass.

    Blender exports child transforms by subtracting scaled parent world matrices.
    Float cancellation can open a previously closed seam. Roots retain the chart
    transform; children must already match within 2e-6 serialization error before
    their original glTF local transform fields are restored. Geometry is untouched.
    """
    def nodes(document):
        rows = document['nodes']
        result = {n['name']:n for n in rows}
        if len(result) != len(rows):
            raise ValueError('duplicate supported export object')
        parents = {}
        for node in rows:
            for index in node.get('children', []):
                name = rows[index]['name']
                if name in parents:
                    raise ValueError('duplicate supported export parent')
                parents[name] = node['name']
        return result, parents
    def matrix(node):
        if 'matrix' in node:
            if any(k in node for k in ('translation', 'rotation', 'scale')):
                raise ValueError('ambiguous supported export transform')
            result = np.asarray(node['matrix'], dtype=float).reshape(4,4,order='F')
        else:
            x,y,z,w = node.get('rotation', [0,0,0,1])
            if abs(x*x+y*y+z*z+w*w-1) > 1e-6:
                raise ValueError('invalid supported export rotation')
            rotation = np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                                 [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                                 [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
            result = np.eye(4)
            result[:3,:3] = rotation @ np.diag(node.get('scale', [1,1,1]))
            result[:3,3] = node.get('translation', [0,0,0])
        if (not np.isfinite(result).all() or abs(np.linalg.det(result)) < 1e-12
                or not np.allclose(result[3], [0,0,0,1], atol=1e-12, rtol=0)):
            raise ValueError('invalid supported export transform')
        return result
    source, source_parents = nodes(original)
    current, current_parents = nodes(exported)
    if source.keys() != current.keys() or source_parents != current_parents:
        raise ValueError('supported export changed objects or hierarchy')
    result = copy.deepcopy(exported)
    output, _ = nodes(result)
    for name, node in source.items():
        if node.get('extras', {}) != current[name].get('extras', {}):
            raise ValueError('supported export changed authored extras')
        if name not in source_parents:
            continue
        if not np.allclose(matrix(node), matrix(current[name]), atol=2e-6, rtol=0):
            raise ValueError('supported export changed a child transform')
        for field in ('matrix', 'translation', 'rotation', 'scale'):
            output[name].pop(field, None)
            if field in node:
                output[name][field] = copy.deepcopy(node[field])
    return result


def check_original_surfaces(original, current, tolerance=1e-6):
    """Match complete finished faces without depending on Blender ordering.

    Corner rows are XYZ, UV and RGBA. Spatial buckets select candidates only;
    acceptance still requires the fixed coordinate tolerance, exact attributes
    and a one-to-one match for every face and corner.
    """
    if len(original) != len(current):
        raise ValueError('finished face topology changed')
    cell = tolerance * 100
    buckets = {}
    for index, (material, corners) in enumerate(current):
        key = tuple(np.floor(corners[:, :3].mean(axis=0)/cell).astype(int))
        buckets.setdefault((material, len(corners), key), []).append(index)
    used = set()
    for material, source in original:
        key = np.floor(source[:, :3].mean(axis=0)/cell).astype(int)
        matched = None
        for delta in product((-1, 0, 1), repeat=3):
            near = tuple(key + delta)
            for index in buckets.get((material, len(source), near), []):
                if index in used:
                    continue
                target = current[index][1]
                distances = np.linalg.norm(source[:, None, :3]-target[None, :, :3], axis=2)
                attributes = np.all(source[:, None, 3:] == target[None, :, 3:], axis=2)
                compatible = (distances <= tolerance) & attributes
                # Authored face corners are distinct; reject ambiguous matches.
                if np.all(compatible.sum(axis=0) == 1) and np.all(compatible.sum(axis=1) == 1):
                    matched = index
                    break
            if matched is not None:
                break
        if matched is None:
            raise ValueError('finished surface geometry, UV, shade or material changed')
        used.add(matched)


def points(record):
    vertices = np.asarray(record['vertices'], dtype=float)
    matrix = np.asarray(record['matrix'], dtype=float)
    if (vertices.ndim != 2 or vertices.shape[1] != 3 or not len(vertices)
            or matrix.shape != (4, 4) or not np.isfinite(vertices).all()
            or not np.isfinite(matrix).all() or abs(np.linalg.det(matrix)) < 1e-12
            or not np.allclose(matrix[3], [0, 0, 0, 1], atol=1e-12, rtol=0)):
        raise ValueError('invalid colony geometry or transform')
    return vertices @ matrix[:3, :3].T + matrix[:3, 3]


def surface_vertices(record):
    vertices = np.asarray(record['vertices'], dtype=float)
    indices = set()
    for face in record['faces']:
        if (len(face) < 3 or len(set(face)) != len(face)
                or any(type(i) is not int or i < 0 or i >= len(vertices) for i in face)):
            raise ValueError('invalid authored face')
        indices.update(face)
    if not indices:
        raise ValueError('missing authored surface')
    return vertices[sorted(indices)]


def actual_attachment(record, key):
    local = np.asarray(record.get(key, []), dtype=float)
    vertices = surface_vertices(record)
    if (local.ndim != 2 or local.shape[1] != 3 or not len(local)
            or not np.isfinite(local).all()
            or any(np.min(np.linalg.norm(vertices-point, axis=1)) > 1e-6 for point in local)):
        raise ValueError('missing actual attachment vertices')
    matrix = np.asarray(record['matrix'], dtype=float)
    return local @ matrix[:3, :3].T + matrix[:3, 3]


def enclosed(socket, attachment, tolerance=1e-6):
    """Check every attachment against the actual closed convex mesh planes."""
    vertices = points(socket)
    center = vertices.mean(axis=0)
    edges = {}
    planes = []
    for face in socket['faces']:
        if len(face) < 3 or len(set(face)) != len(face):
            raise ValueError('invalid socket face')
        if any(type(i) is not int or i < 0 or i >= len(vertices) for i in face):
            raise ValueError('invalid socket index')
        for a, b in zip(face, face[1:] + face[:1]):
            edge = tuple(sorted((a, b)))
            edges[edge] = edges.get(edge, 0) + 1
        a, b, c = vertices[face[:3]]
        normal = np.cross(b-a, c-a)
        length = np.linalg.norm(normal)
        if length < 1e-12:
            raise ValueError('degenerate socket face')
        normal /= length
        if np.dot(normal, a-center) < 0:
            normal = -normal
        if np.max((vertices-a) @ normal) > tolerance:
            raise ValueError('socket is not convex')
        planes.append((a, normal))
    if not edges or any(n != 2 for n in edges.values()):
        raise ValueError('socket is not a closed authored surface')
    return all(np.max((attachment-a) @ normal) <= tolerance for a, normal in planes)


def validate(records, *, rest=True):
    """Refuse missing/duplicate parts, broken hierarchy and detached seams."""
    by_name = {}
    for record in records:
        name = record['name']
        if name in by_name:
            raise ValueError('duplicate colony object')
        by_name[name] = record
    roots = [r for r in records if r.get('root')]
    if not roots:
        raise ValueError('missing colony bush root')
    for root in roots:
        if root.get('parent') is not None:
            raise ValueError('colony bush roots must remain independent')
        if type(root.get('pods')) is not int or not 0 <= root['pods'] <= 2:
            raise ValueError('invalid authored pod count')
        prefix = root['name'] + '/'
        parts = {}
        for record in records:
            if not record['name'].startswith(prefix):
                continue
            role = record.get('part')
            if not role or role in parts or record['name'] != prefix + role:
                raise ValueError('missing or duplicate named colony part')
            parts[role] = record
            points(record)
            surface_vertices(record)
        expected = {'stem_canopy', 'basal_core', 'socket_stem_canopy'}
        expected.update(f'{kind}_{i}' for kind in ('buttress', 'tendril') for i in range(5))
        expected.update(f'socket_{kind}_{i}' for kind in ('buttress', 'tendril') for i in range(5))
        expected.update(f'pod_{i}' for i in range(root['pods']))
        expected.update(f'nodule_{i}' for i in range(10))
        expected.update(f'foot_cup_{i}' for i in range(3))
        if set(parts) != expected:
            raise ValueError('missing or unexpected authored colony part')
        for role, record in parts.items():
            parent = record['parent']
            expected_parent = (prefix+'basal_core' if role.startswith(('tendril_', 'socket_tendril_'))
                               or role == 'socket_stem_canopy' else
                               prefix+'stem_canopy' if role.startswith(('buttress_', 'socket_buttress_'))
                               else root['name'])
            if parent != expected_parent:
                raise ValueError('colony attachment hierarchy changed')
        for role in ['stem_canopy', 'basal_core'] + [f'{k}_{i}' for k in ('buttress', 'tendril') for i in range(5)]:
            record = parts[role]
            attachment = actual_attachment(record, 'attachment')
            socket_role = 'socket_stem_canopy' if role in ('stem_canopy', 'basal_core') else 'socket_'+role
            if not enclosed(parts[socket_role], attachment):
                raise ValueError('colony attachment escapes its socket')
        for role, record in parts.items():
            if role == 'basal_core' or role.startswith(('buttress_', 'tendril_', 'pod_', 'nodule_', 'foot_cup_')):
                actual_attachment(record, 'support')
        def seam(role):
            matrix = np.asarray(parts[role]['matrix'], dtype=float)
            return np.asarray(parts[role]['attachment']) @ matrix[:3,:3].T + matrix[:3,3]
        upper = seam('stem_canopy')
        lower = seam('basal_core')
        # At rest both sides use exactly the same generated first-ring vertices.
        # A posed core is checked by sockets above, without requiring coincidence.
        if rest and (upper.shape != lower.shape or not np.allclose(upper, lower, atol=1e-6, rtol=0)):
            raise ValueError('colony rest seam is not closed')
    assigned = {r['name'] for r in roots} | {r['name'] for r in records if any(r['name'].startswith(root['name']+'/') for root in roots)}
    if set(by_name) != assigned:
        raise ValueError('unowned colony object')
    return len(roots)


def blender_snapshot(objects):
    """Read actual mesh vertices and transforms, without coordinate cutoffs."""
    records = []
    for obj in objects:
        if obj.get('colony_root'):
            records.append({'name':obj.name, 'root':True, 'pods':int(obj['colony_pods']),
                            'parent':obj.parent.name if obj.parent else None})
        elif obj.get('colony_part'):
            records.append({'name':obj.name, 'part':obj['colony_part'],
                            'parent':obj.parent.name if obj.parent else None,
                            'vertices':[list(v.co) for v in obj.data.vertices],
                            'faces':[list(p.vertices) for p in obj.data.polygons],
                            'matrix':[list(row) for row in obj.matrix_world],
                            'attachment':np.asarray(list(obj.get('colony_attachment', [])), dtype=float).reshape(-1,3).tolist(),
                            'support':np.asarray(list(obj.get('colony_support', [])), dtype=float).reshape(-1,3).tolist()})
        else:
            raise ValueError('unowned object in supported colony scene')
    return records


def restyle_snapshot(objects):
    """Capture the authoring data a material/scale pass must preserve."""
    return {obj.name:{'parent':obj.parent.name if obj.parent else None,
                      'matrix':[list(row) for row in obj.matrix_world],
                      'vertices':[list(v.co) for v in obj.data.vertices] if obj.type == 'MESH' else [],
                      'uv':[list(v.uv) for v in obj.data.uv_layers[0].data] if obj.type == 'MESH' and obj.data.uv_layers else []}
            for obj in objects}


def check_restyle(before, after, factor):
    if set(before) != set(after) or not np.isfinite(factor) or factor <= 0:
        raise ValueError('supported restyle changed objects or scale')
    scaling = np.diag([factor, factor, factor, 1])
    for name, original in before.items():
        current = after[name]
        if (original['parent'] != current['parent']
                or not np.array_equal(original['vertices'], current['vertices'])
                or not np.array_equal(original['uv'], current['uv'])
                or not np.allclose(scaling @ np.asarray(original['matrix']), current['matrix'], atol=1e-6, rtol=1e-6)):
            raise ValueError('supported restyle changed hierarchy, geometry, UVs or world transforms')
