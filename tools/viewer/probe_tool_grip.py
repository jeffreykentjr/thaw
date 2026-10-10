#!/usr/bin/env python3
"""Check whether a loaded rigid tool can reach a target from its actual grip.

The radius test includes a float64 roundoff allowance. A zero adjusted bound
is inconclusive; this is not a certified interval proof. This is an offline
geometry check, not a viewer
capture, a rig attachment authoring format, or a body-clearance witness.
"""

import argparse
import json
import math
import struct
from fractions import Fraction
from pathlib import Path

import numpy as np

from glb_report import IDENTITY, local_matrix, multiply, read_glb, transform_point


EPSILON = np.finfo(float).eps
SMALLEST = np.nextafter(0.0, 1.0)


def finite(value):
    value = np.asarray(value, dtype=float)
    if not np.isfinite(value).all():
        raise ValueError('derived geometry exceeds the finite float64 range')
    return value


def norm(value):
    result = math.hypot(*value)
    if not math.isfinite(result):
        raise ValueError('derived distance exceeds the finite float64 range')
    return result


def _scene_geometry(path, *, scene_index=None, collect_nodes=False, budget=None):
    """Decode rigid surfaces once for triangle and authored-part consumers."""
    doc, binary, _ = read_glb(Path(path))
    if budget is not None and len(doc.get('nodes', [])) > budget[0]:
        raise ValueError('supported colony exceeds the node budget')
    if doc.get('animations') or doc.get('extensionsUsed') or doc.get('extensionsRequired'):
        raise ValueError('expected an unanimated rigid scene without extensions')

    def reject_extensions(value):
        if isinstance(value, dict):
            if value.get('extensions'):
                raise ValueError('extensions are not supported by this rigid-tool check')
            for child in value.values():
                reject_extensions(child)
        elif isinstance(value, list):
            for child in value:
                reject_extensions(child)

    reject_extensions(doc)

    def integer(value, label, *, positive=False):
        if type(value) is not int or value < int(positive):
            raise ValueError(f'invalid {label}')
        return value

    def entry(items, index, label):
        integer(index, label)
        if index >= len(items):
            raise ValueError(f'{label} is out of bounds')
        return items[index]

    def accessor(index, positions):
        item = entry(doc['accessors'], index, 'accessor index')
        if 'sparse' in item:
            raise ValueError('sparse accessors are not supported by this rigid-tool check')
        if item.get('normalized', False):
            raise ValueError('expected float positions and unnormalized indices')
        integer(item['componentType'], 'component type', positive=True)
        if positions:
            if item['type'] != 'VEC3' or item['componentType'] != 5126:
                raise ValueError('POSITION requires FLOAT/VEC3')
            width, code, component_size = 3, 'f', 4
        else:
            if item['type'] != 'SCALAR' or item['componentType'] not in (5121, 5123, 5125):
                raise ValueError('indices require SCALAR unsigned integers')
            width = 1
            code, component_size = {5121: ('B', 1), 5123: ('H', 2), 5125: ('I', 4)}[item['componentType']]
        view = entry(doc['bufferViews'], item['bufferView'], 'buffer view index')
        if integer(view.get('buffer', 0), 'buffer index') != 0 or len(doc['buffers']) != 1 or doc['buffers'][0].get('uri'):
            raise ValueError('expected positions in the GLB binary buffer')
        declared = integer(doc['buffers'][0]['byteLength'], 'buffer length')
        if declared > len(binary):
            raise ValueError('buffer exceeds the GLB binary chunk')
        view_offset = integer(view.get('byteOffset', 0), 'buffer view offset')
        view_length = integer(view['byteLength'], 'buffer view length')
        local_offset = integer(item.get('byteOffset', 0), 'accessor offset')
        count = integer(item['count'], 'accessor count', positive=True)
        if view_offset % 4 or local_offset % component_size:
            raise ValueError('misaligned accessor or buffer view')
        offset = view_offset + local_offset
        fmt = '<' + code * width
        size = struct.calcsize(fmt)
        stride = integer(view.get('byteStride', size), 'accessor stride', positive=True)
        if (stride < size or stride % component_size
                or ('byteStride' in view and (not positions or stride % 4 or not 4 <= stride <= 252))):
            raise ValueError('invalid accessor stride')
        if (view_offset + view_length > declared
                or local_offset + (count - 1) * stride + size > view_length):
            raise ValueError('accessor exceeds its buffer view or binary buffer')
        values = [struct.unpack_from(fmt, binary, offset + k * stride) for k in range(count)]
        return np.asarray(values)

    triangles = []
    coordinate_errors = []
    records = []
    vertex_count = 0
    triangle_count = 0
    visited = set()

    def visit(index, parent, parent_error, parent_index=None):
        nonlocal vertex_count, triangle_count
        if index in visited:
            raise ValueError('scene node is repeated or cyclic')
        visited.add(index)
        node = entry(doc['nodes'], index, 'scene node index')
        if 'skin' in node:
            raise ValueError('a skinned tool requires its actual posed joint transforms')
        if 'matrix' in node and any(key in node for key in ('translation', 'rotation', 'scale')):
            raise ValueError('matrix and TRS cannot both define a node')
        for key, width in [('translation', 3), ('rotation', 4), ('scale', 3), ('matrix', 16)]:
            if key in node:
                if not isinstance(node[key], list) or any(type(v) not in (int, float) for v in node[key]):
                    raise ValueError(f'invalid numeric node {key}')
                value = np.asarray(node[key], dtype=float)
                if value.shape != (width,) or not np.isfinite(value).all():
                    raise ValueError(f'invalid finite node {key}')
        if 'rotation' in node and not math.isclose(float(np.linalg.norm(node['rotation'])), 1.0, abs_tol=1e-5):
            raise ValueError('node rotation requires a unit quaternion')
        if 'matrix' in node and [node['matrix'][i] for i in (3, 7, 11, 15)] != [0, 0, 0, 1]:
            raise ValueError('node matrix must be affine')
        if 'matrix' in node:
            basis = np.asarray(node['matrix']).reshape(4, 4).T[:3, :3]
            lengths = np.asarray([norm(column) for column in basis.T])
            if np.any(lengths == 0) or not np.isfinite(lengths).all():
                raise ValueError('node matrix has an unresolved scale')
            axes = basis / lengths
            if not np.allclose(axes.T @ axes, np.eye(3), rtol=0, atol=1e-5):
                raise ValueError('node matrix must decompose into TRS without shear')
        local = np.asarray(local_matrix(node)).reshape(4, 4).T
        parent_array = np.asarray(parent).reshape(4, 4).T
        matrix = multiply(parent, local_matrix(node))
        matrix_array = finite(np.asarray(matrix).reshape(4, 4).T)
        # Propagate a deliberately generous operation allowance through the
        # physical affine rows. Translation cancellation must retain the
        # magnitude of its operands, even when the resulting origin is small.
        local_error = np.zeros((4, 4))
        if 'matrix' not in node:
            local_error[:3, :3] = 32 * EPSILON * np.abs(node.get('scale', [1, 1, 1]))
        with np.errstate(over='raise', invalid='raise', under='ignore'):
            try:
                matrix_error = (np.abs(parent_array) @ local_error
                                + parent_error @ np.abs(local)
                                + parent_error @ local_error
                                + 16 * EPSILON * (np.abs(parent_array) @ np.abs(local)))
            except FloatingPointError as error:
                raise ValueError('scene roundoff allowance exceeds the finite float64 range') from error
        matrix_error[3] = 0
        matrix_error[:3] += 32 * SMALLEST
        record = {'node': index, 'parent': parent_index, 'name': node.get('name'),
                  'extras': node.get('extras', {}), 'matrix': matrix_array.tolist(),
                  'vertices': [], 'faces': []} if collect_nodes else None
        if 'mesh' in node:
            mesh = entry(doc['meshes'], node['mesh'], 'mesh index')
            if 'weights' in mesh or 'weights' in node:
                raise ValueError('morph weights require the actual deformed pose')
            for primitive in mesh['primitives']:
                if primitive.get('targets'):
                    raise ValueError('morph targets require the actual deformed pose')
                if primitive.get('mode', 4) != 4:
                    raise ValueError('expected triangle primitives')
                if budget is not None:
                    position_count = integer(entry(doc['accessors'], primitive['attributes']['POSITION'],
                                                   'accessor index')['count'], 'accessor count', positive=True)
                    index_count = (integer(entry(doc['accessors'], primitive['indices'], 'accessor index')['count'],
                                           'accessor count', positive=True)
                                   if 'indices' in primitive else position_count)
                    vertex_count += position_count
                    triangle_count += (index_count + 2) // 3
                    if vertex_count > budget[1] or triangle_count > budget[2]:
                        raise ValueError('supported colony exceeds the geometry budget')
                positions = accessor(primitive['attributes']['POSITION'], True)
                if not np.isfinite(positions).all():
                    raise ValueError('expected finite position data')
                indices = (accessor(primitive['indices'], False).reshape(-1)
                           if 'indices' in primitive else np.arange(len(positions)))
                if (len(indices) % 3 or not np.all(indices == np.floor(indices))
                        or np.any(indices < 0) or np.any(indices >= len(positions))):
                    raise ValueError('invalid triangle indices')
                if record is not None:
                    start = len(record['vertices'])
                    record['vertices'].extend(positions.tolist())
                    record['faces'].extend((indices.reshape(-1, 3) + start).tolist())
                selected = positions[indices.astype(int)]
                with np.errstate(over='raise', invalid='raise', under='ignore'):
                    try:
                        vertices = finite([transform_point(matrix, p) for p in selected])
                    except FloatingPointError as error:
                        raise ValueError('rendered vertex exceeds the finite float64 range') from error
                homogeneous = np.column_stack([np.abs(selected), np.ones(len(selected))])
                with np.errstate(over='raise', invalid='raise', under='ignore'):
                    try:
                        errors = (homogeneous @ matrix_error[:3].T
                                  + 16 * EPSILON * (homogeneous @ np.abs(matrix_array[:3]).T))
                    except FloatingPointError as error:
                        raise ValueError('vertex roundoff allowance exceeds the finite float64 range') from error
                triangles.extend(vertices.reshape(-1, 3, 3))
                coordinate_errors.extend(errors.reshape(-1, 3, 3))
        if record is not None:
            records.append(record)
        for child in node.get('children', []):
            visit(child, matrix, matrix_error, index)

    scene = entry(doc['scenes'], doc.get('scene', 0) if scene_index is None else scene_index, 'scene index')
    for root in scene['nodes']:
        visit(root, IDENTITY, np.zeros((4, 4)))
    result = np.asarray(triangles)
    if not len(result) or not np.isfinite(result).all():
        raise ValueError('expected nonempty finite loaded triangles')
    return result, finite(coordinate_errors), records


def scene_triangles(path, *, numeric_details=False):
    """Resolve rendered rigid triangles through the declared default scene."""
    triangles, errors, _ = _scene_geometry(path)
    return (triangles, errors) if numeric_details else triangles


def scene_nodes(path, *, scene_index=0):
    """Read indexed local surfaces and world transforms of an explicit scene."""
    # Keep malformed creator input from allocating an unbounded position or
    # index table. These are decoder limits, independent of the art budget.
    if Path(path).stat().st_size > 64 * 1024 * 1024:
        raise ValueError('supported colony exceeds the 64 MiB input budget')
    return _scene_geometry(path, scene_index=scene_index, collect_nodes=True,
                           budget=(512, 200_000, 50_000))[2]


def triangle_distance(target, triangle):
    target = finite(target)
    a, b, c = finite(triangle)
    with np.errstate(over='raise', invalid='raise', divide='raise', under='ignore'):
        try:
            edges = finite(np.asarray([b - a, c - a]))
            scale = float(np.max(np.abs(edges)))
            if scale == 0:
                return norm(target - a)
            first, second = edges / scale
            query = finite((target - a) / scale)
            normal = np.cross(first, second)
            length = norm(normal)
            if length == 0:
                # A zero floating cross product alone cannot prove degeneracy.
                # Resolve that rare case exactly for the supplied float values.
                x, y = [[Fraction(float(v)) for v in edge] for edge in edges]
                exact = [x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]]
                biggest = max(map(abs, exact))
                if biggest:
                    normal = np.asarray([float(v / biggest) for v in exact])
                    length = norm(normal)
            if length:
                normal /= length
                axis = first / norm(first) if norm(first) else second / norm(second)
                across = np.cross(normal, axis)
                along_b, across_b = float(np.dot(first, axis)), float(np.dot(first, across))
                along_c, across_c = float(np.dot(second, axis)), float(np.dot(second, across))
                along_q, across_q = float(np.dot(query, axis)), float(np.dot(query, across))
                denominator = along_b * across_c - across_b * along_c
                if denominator == 0:
                    raise ValueError('triangle is nondegenerate but numerically unresolved')
                wb = (along_q * across_c - across_q * along_c) / denominator
                wc = (along_b * across_q - across_b * along_q) / denominator
                if min(1 - wb - wc, wb, wc) >= 0:
                    return norm([float(np.dot(query, normal)) * scale])
            gaps = []
            for p, q in [(a, b), (b, c), (c, a)]:
                delta = q - p
                edge_scale = float(np.max(np.abs(delta)))
                if edge_scale == 0:
                    gaps.append(norm(target - p))
                    continue
                edge = delta / edge_scale
                relative = finite((target - p) / edge_scale)
                u = float(np.clip(np.dot(relative, edge) / np.dot(edge, edge), 0, 1))
                gaps.append(norm(target - (p + u * delta)))
            return min(gaps)
        except (FloatingPointError, OverflowError) as error:
            raise ValueError('triangle query exceeds the supported float64 range') from error


def probe(path, wrist, target, rotation=(0, 0, 0, 1), local_grip=(0, 0, 0)):
    wrist, target, local_grip = [np.asarray(v, dtype=float) for v in (wrist, target, local_grip)]
    quaternion = np.asarray(rotation, dtype=float)
    if any(v.shape != (3,) or not np.isfinite(v).all() for v in (wrist, target, local_grip)):
        raise ValueError('expected finite three-component grip and target points')
    if (quaternion.shape != (4,) or not np.isfinite(quaternion).all()
            or not math.isclose(float(np.linalg.norm(quaternion)), 1.0, abs_tol=1e-5)):
        raise ValueError('expected a unit wrist quaternion; scale is unchanged')
    quaternion /= np.linalg.norm(quaternion)
    loaded, scene_error = scene_triangles(path, numeric_details=True)
    with np.errstate(over='raise', invalid='raise', under='ignore'):
        try:
            triangles = finite(loaded - local_grip)
            relative_target = finite(target - wrist)
        except FloatingPointError as error:
            raise ValueError('relative coordinates exceed the finite float64 range') from error
    radius = max(norm(point) for point in triangles.reshape(-1, 3))
    distance = norm(relative_target)
    # Work near the wrist origin rather than adding a huge world translation
    # to every vertex. Input subtraction can still lose information, so the
    # decision allowance explicitly includes both original world coordinates.
    matrix = local_matrix({'rotation': quaternion.tolist()})
    with np.errstate(over='raise', invalid='raise', under='ignore'):
        try:
            transformed = finite([[transform_point(matrix, point) for point in triangle]
                                  for triangle in triangles])
        except FloatingPointError as error:
            raise ValueError('wrist rotation exceeds the finite float64 range') from error
    scene_allowance = max(norm(point) for point in scene_error.reshape(-1, 3))
    magnitude = max(radius, distance, norm(target), norm(wrist), norm(local_grip),
                    max(norm(point) for point in loaded.reshape(-1, 3)))
    allowance = float(scene_allowance + 128 * EPSILON * magnitude + 128 * SMALLEST)
    if not math.isfinite(allowance):
        raise ValueError('roundoff allowance exceeds the finite float64 range')
    adjusted_gap = float(max(0.0, distance - radius - allowance))
    return {
        'triangles': len(triangles),
        'loaded_radius_about_grip': radius,
        'wrist_to_target_distance': distance,
        'radius_numeric_uncertainty': allowance,
        'rotation_independent_gap_lower_bound': adjusted_gap,
        'inherited_wrist_triangle_gap': min(triangle_distance(relative_target, triangle)
                                           for triangle in transformed),
        'radius_rejects_contact': adjusted_gap > 0,
        'limit': 'Float64 estimate with a conservative roundoff allowance, not a certified interval proof. '
                 'A zero adjusted radius bound is inconclusive. Large-origin cancellation can dominate the allowance. '
                 'Requires actual grip and wrist inputs. '
                 'Rigid loaded geometry only; no GPU, body-clearance or art acceptance.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset', type=Path)
    parser.add_argument('--wrist', type=float, nargs=3, required=True)
    parser.add_argument('--target', type=float, nargs=3, required=True)
    parser.add_argument('--rotation', type=float, nargs=4, default=(0, 0, 0, 1))
    parser.add_argument('--local-grip', type=float, nargs=3, default=(0, 0, 0))
    args = parser.parse_args()
    try:
        result = probe(args.asset, args.wrist, args.target, args.rotation, args.local_grip)
    except (ValueError, TypeError, KeyError, IndexError, OSError, struct.error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
