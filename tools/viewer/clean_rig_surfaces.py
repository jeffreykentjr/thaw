#!/usr/bin/env python3
"""Remove painted light variation and repair smooth normals on rig body meshes.

Positions, UVs, bone indices, weights, bind poses, and animation data stay
unchanged. Only selected body color and normal bindings receive new accessors.
Use an ignored preview and judge the result before accepting a role family.
"""
from __future__ import annotations
import argparse
import copy
from pathlib import Path
import struct
import sys

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import unpack_glb, pack_glb

ROLES = {"surveyor": (.60, .53, .025), "engineer": (.62, .10, .20),
         "biologist": (.045, .45, .31)}


def clean(data, role):
    original, old_binary = unpack_glb(data)
    document = copy.deepcopy(original)
    binary = bytearray(old_binary)
    dtypes = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}
    def read(index):
        a = document['accessors'][index]; view = document['bufferViews'][a['bufferView']]
        components = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dtype = np.dtype(dtypes[a['componentType']]); offset = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = view.get('byteStride', dtype.itemsize * components)
        return np.ndarray((a['count'], components), dtype=dtype, buffer=old_binary,
                          offset=offset, strides=(stride, dtype.itemsize)).copy()
    def append(values):
        values = np.asarray(values, dtype='<f4')
        binary.extend(b'\0' * (-len(binary) % 4)); start = len(binary); binary.extend(values.tobytes())
        view = len(document['bufferViews'])
        document['bufferViews'].append({'buffer': 0, 'byteOffset': start, 'byteLength': values.nbytes, 'target': 34962})
        index = len(document['accessors'])
        document['accessors'].append({'bufferView': view, 'componentType': 5126,
                                      'count': len(values), 'type': 'VEC3'})
        return index
    for mesh in document['meshes']:
        for primitive in mesh['primitives']:
            attributes = primitive['attributes']
            if 'COLOR_0' not in attributes or 'JOINTS_0' not in attributes: continue
            positions = read(attributes['POSITION'])
            indices = read(primitive['indices']).ravel().reshape(-1, 3)
            # Weld only coincident positions for shading. Vertices and skin
            # weights remain separate so no motion or UV seam is rewritten.
            _, inverse = np.unique(np.round(positions, 5), axis=0, return_inverse=True)
            faces = positions[indices]
            normals = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
            welded = np.zeros((inverse.max()+1, 3))
            for corner in range(3): np.add.at(welded, inverse[indices[:, corner]], normals)
            lengths = np.linalg.norm(welded, axis=1)
            welded /= np.maximum(lengths[:, None], 1e-12)
            result = welded[inverse]
            old_normals = read(attributes['NORMAL'])
            result[np.linalg.norm(result, axis=1) < .5] = old_normals[np.linalg.norm(result, axis=1) < .5]
            attributes['NORMAL'] = append(result)
            colors = read(attributes['COLOR_0'])[:, :3]
            brightness = colors.max(axis=1)
            saturation = (colors.max(axis=1) - colors.min(axis=1)) / np.maximum(brightness, .001)
            # Reuse the authored material classes, removing their baked light.
            result = np.tile((.19, .19, .18), (len(colors), 1))
            result[brightness < .10] = (.018, .025, .027)
            result[brightness > .48] = (.66, .63, .56)
            result[(saturation > .35) & (brightness > .18)] = ROLES[role]
            attributes['COLOR_0'] = append(result)
    document['buffers'][0]['byteLength'] = len(binary)
    for key in ('skins', 'animations', 'nodes', 'scenes'):
        assert document.get(key) == original.get(key)
    assert binary[:len(old_binary)] == old_binary
    return pack_glb(document, bytes(binary))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path); p.add_argument('output', type=Path)
    p.add_argument('--role', choices=ROLES, required=True)
    args = p.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(clean(args.source.read_bytes(), args.role))
    print(f'Wrote {args.output}; surface bindings changed, skin and geometry preserved.')

if __name__ == '__main__': main()
