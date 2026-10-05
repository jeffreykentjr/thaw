#!/usr/bin/env python3
"""Pick actual GLB triangle centers near creator-supplied contact locations.

Coordinates are in the exported scene's Y-up space before appearance scale.
Use the emitted points as an appearance's optional ``contacts`` array, then
review an actual gathering sequence. This does not move or enlarge the asset.
"""
import argparse
import json
import struct
from pathlib import Path

import numpy as np

from glb_report import IDENTITY, local_matrix, multiply, read_glb, transform_point


def triangle_centers(path):
    doc, binary, _ = read_glb(path)

    def accessor(index):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        count = {'SCALAR': 1, 'VEC3': 3}[acc['type']]
        dtype = {5121: '<B', 5123: '<H', 5125: '<I', 5126: '<f'}[acc['componentType']]
        size = struct.calcsize(dtype) * count
        start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        stride = view.get('byteStride', size)
        return np.array([struct.unpack_from(dtype[0] + dtype[1:] * count, binary, start + i * stride)
                         for i in range(acc['count'])])

    centers = []

    def visit(index, parent):
        node = doc['nodes'][index]
        matrix = multiply(parent, local_matrix(node))
        if 'mesh' in node:
            for prim in doc['meshes'][node['mesh']]['primitives']:
                if prim.get('mode', 4) != 4:
                    continue
                pos = accessor(prim['attributes']['POSITION'])
                indices = accessor(prim['indices']).reshape(-1, 3) if 'indices' in prim else np.arange(len(pos)).reshape(-1, 3)
                for point in pos[indices].mean(axis=1):
                    centers.append(transform_point(matrix, point))
        for child in node.get('children', []):
            visit(child, matrix)

    # Runtime presentation scenes select #Scene0 even when a GLB declares
    # another default scene. Sample exactly the scene the viewer will load.
    for root in doc['scenes'][0]['nodes']:
        visit(root, IDENTITY)
    return np.array(centers)


def contacts(path, references):
    centers = triangle_centers(path)
    if len(centers) == 0:
        raise ValueError('scene has no triangle surfaces')
    picked = []
    for reference in references:
        point = centers[np.argmin(np.linalg.norm(centers - reference, axis=1))].tolist()
        if point not in picked:
            picked.append(point)
    return picked


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb', type=Path)
    parser.add_argument('--near', action='append', required=True, help='x,y,z contact reference; may repeat')
    args = parser.parse_args()
    print(json.dumps(contacts(args.glb, [[float(v) for v in p.split(',')] for p in args.near]), indent=2))
