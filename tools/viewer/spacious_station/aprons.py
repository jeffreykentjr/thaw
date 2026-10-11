"""Add four closed, datum-level floors to an explicit station GLB input."""

from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path
import struct


def read_glb(path: Path) -> tuple[dict, bytes]:
    with path.open('rb') as stream:
        data = stream.read(32 * 1024 * 1024 + 1)
    if len(data) > 32 * 1024 * 1024:
        raise ValueError('Station input exceeds 32 MiB')
    if len(data) < 28 or struct.unpack_from('<4sII', data) != (b'glTF', 2, len(data)):
        raise ValueError('Expected a complete GLB 2.0 input')
    count, kind = struct.unpack_from('<I4s', data, 12)
    if kind != b'JSON':
        raise ValueError('Missing JSON chunk')
    document = json.loads(data[20:20 + count])
    start = 20 + count
    count, kind = struct.unpack_from('<I4s', data, start)
    if kind != b'BIN\0' or start + 8 + count != len(data):
        raise ValueError('Expected one complete embedded binary chunk')
    if len(document['buffers']) != 1 or 'uri' in document['buffers'][0]:
        raise ValueError('Expected one embedded buffer')
    return document, data[start + 8:]


def add_aprons(source: dict, original: bytes) -> tuple[dict, bytes]:
    document = copy.deepcopy(source)
    if len(document['scenes']) != 1 or document.get('scene', 0) != 0:
        raise ValueError('Expected one selected station scene')
    roots = document['scenes'][0]['nodes']
    if any(n.get('name', '').endswith('_flush_apron') for n in document['nodes']):
        raise ValueError('Station already contains apron floors')
    material = next((i for i, m in enumerate(document['materials'])
                     if m.get('name') == 'deck dark steel'), None)
    if material is None:
        raise ValueError('Missing existing floor material')
    selected = document['materials'][material]
    textures = [v for k, v in selected.get('pbrMetallicRoughness', {}).items()
                if k.endswith('Texture')]
    textures += [selected[k] for k in ('normalTexture', 'occlusionTexture', 'emissiveTexture')
                 if k in selected]
    if any(t.get('texCoord', 0) != 0 or 'extensions' in t for t in textures):
        raise ValueError('Floor material requires an unsupported UV chart')
    approaches = []
    for owner in range(4):
        matches = [(i, n) for i, n in enumerate(document['nodes'])
                   if n.get('name') == f'fx_service_approach_{owner}']
        if len(matches) != 1:
            raise ValueError('Each owned approach must be unique')
        i, node = matches[0]
        at = node.get('translation')
        if (i not in roots or any(k in node for k in ('matrix', 'rotation', 'scale'))
                or at is None or len(at) != 3
                or not all(type(v) in (int, float) and abs(v) <= 3.4028234663852886e38
                           and math.isfinite(v) for v in at)
                or abs(at[1]) > 1e-6):
            raise ValueError('Expected a root-level datum approach')
        approaches.append(at)
    if any(math.dist(a, b) < 24 for i, a in enumerate(approaches)
           for b in approaches[i + 1:]):
        raise ValueError('Aprons require distinct separated approaches')
    binary = bytearray(original)

    def accessor(values, width, kind, component=5126):
        while len(binary) % 4:
            binary.append(0)
        offset = len(binary)
        code = 'f' if component == 5126 else 'H'
        binary.extend(struct.pack('<' + code * len(values), *values))
        view = len(document['bufferViews'])
        document['bufferViews'].append({'buffer': 0, 'byteOffset': offset,
                                      'byteLength': len(binary) - offset})
        index = len(document['accessors'])
        entry = {'bufferView': view, 'componentType': component,
                 'count': len(values) // width, 'type': kind}
        if kind == 'VEC3':
            entry['min'] = [min(values[k::width]) for k in range(width)]
            entry['max'] = [max(values[k::width]) for k in range(width)]
        document['accessors'].append(entry)
        return index

    # Each independent face has its own normal and UV chart. Bottom is at
    # the scene datum, not at the top or an elevated hardware shelf.
    faces = [
        ((0, 1, 0), [(-6, .02, -6.5), (-6, .02, 6.5), (6, .02, 6.5), (6, .02, -6.5)]),
        ((0, -1, 0), [(-6, 0, -6.5), (6, 0, -6.5), (6, 0, 6.5), (-6, 0, 6.5)]),
        ((-1, 0, 0), [(-6, 0, -6.5), (-6, 0, 6.5), (-6, .02, 6.5), (-6, .02, -6.5)]),
        ((1, 0, 0), [(6, 0, 6.5), (6, 0, -6.5), (6, .02, -6.5), (6, .02, 6.5)]),
        ((0, 0, -1), [(6, 0, -6.5), (-6, 0, -6.5), (-6, .02, -6.5), (6, .02, -6.5)]),
        ((0, 0, 1), [(-6, 0, 6.5), (6, 0, 6.5), (6, .02, 6.5), (-6, .02, 6.5)]),
    ]
    positions, normals, uv, indices = [], [], [], []
    for normal, points in faces:
        base = len(positions) // 3
        positions.extend(v for p in points for v in p)
        normals.extend(v for _ in points for v in normal)
        u, v = math.dist(points[0], points[1]) / 2, math.dist(points[1], points[2]) / 2
        uv.extend([0, 0, u, 0, u, v, 0, v])
        indices.extend(base + i for i in (0, 1, 2, 0, 2, 3))
    primitive = {'attributes': {'POSITION': accessor(positions, 3, 'VEC3'),
                               'NORMAL': accessor(normals, 3, 'VEC3'),
                               'TEXCOORD_0': accessor(uv, 2, 'VEC2')},
                 'indices': accessor(indices, 1, 'SCALAR', 5123), 'material': material, 'mode': 4}
    for owner, (x, _, z) in enumerate(approaches):
        name = f'service_bay_{owner}_flush_apron'
        mesh = len(document['meshes'])
        document['meshes'].append({'name': name, 'primitives': [copy.deepcopy(primitive)]})
        node = len(document['nodes'])
        document['nodes'].append({'name': name, 'mesh': mesh, 'translation': [x, 0, z + .5]})
        roots.append(node)
    document['buffers'][0]['byteLength'] = len(binary)
    return document, bytes(binary)


def write_glb(path: Path, document: dict, binary: bytes) -> None:
    text = json.dumps(document, separators=(',', ':'), allow_nan=False).encode()
    text += b' ' * (-len(text) % 4)
    binary += b'\0' * (-len(binary) % 4)
    result = (struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(binary))
              + struct.pack('<I4s', len(text), b'JSON') + text
              + struct.pack('<I4s', len(binary), b'BIN\0') + binary)
    with path.open('xb') as f:
        f.write(result)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    write_glb(args.out, *add_aprons(*read_glb(args.source)))


if __name__ == '__main__':
    main()
