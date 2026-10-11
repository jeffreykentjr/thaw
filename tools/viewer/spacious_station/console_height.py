"""Raise the apron station's four connected consoles and add closed supports."""

from __future__ import annotations

import argparse
import copy
import math
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.viewer.spacious_station.aprons import read_glb, write_glb  # noqa: E402

RAISE = 5.05
PARTS = ('face', 'mount_0', 'mount_1', 'rail_0', 'rail_1', 'shell')


def positions(document: dict, binary: bytes, node: dict) -> list[tuple[float, ...]]:
    """Read this authoring input's single rigid, tightly packed mesh."""
    primitives = document['meshes'][node['mesh']]['primitives']
    if len(primitives) != 1 or primitives[0].get('mode', 4) != 4:
        raise ValueError('Expected one indexed triangle primitive')
    primitive = primitives[0]
    if 'indices' not in primitive:
        raise ValueError('Expected indexed geometry')
    accessor = document['accessors'][primitive['attributes']['POSITION']]
    view = document['bufferViews'][accessor['bufferView']]
    if (accessor['componentType'] != 5126 or accessor['type'] != 'VEC3'
            or accessor.get('sparse') or accessor.get('normalized')
            or view.get('byteStride', 12) != 12 or view.get('buffer', 0) != 0):
        raise ValueError('Expected embedded tightly packed f32 positions')
    start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
    end = start + accessor['count'] * 12
    if start < view.get('byteOffset', 0) or end > min(
            len(binary), view.get('byteOffset', 0) + view['byteLength']):
        raise ValueError('Position buffer exceeds its embedded view')
    values = list(struct.iter_unpack('<fff', binary[start:end]))
    if not values or not all(math.isfinite(v) for p in values for v in p):
        raise ValueError('Expected finite populated geometry')
    return values


def bounds(document: dict, binary: bytes, node: dict) -> tuple[list, list]:
    matrix = node.get('matrix')
    if matrix is not None:
        if (len(matrix) != 16 or matrix[:12] != [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]
                or matrix[15] != 1 or any(k in node for k in ('translation', 'rotation', 'scale'))):
            raise ValueError('Expected an unrotated root console matrix')
        at = matrix[12:15]
    else:
        if any(k in node for k in ('rotation', 'scale')):
            raise ValueError('Expected unrotated apron translation')
        at = node.get('translation')
    if (at is None or len(at) != 3 or any(type(v) not in (int, float)
            or not math.isfinite(v) or abs(v) > 1e4 for v in at)):
        raise ValueError('Expected bounded finite station translation')
    points = positions(document, binary, node)
    return ([min(p[k] for p in points) + at[k] for k in range(3)],
            [max(p[k] for p in points) + at[k] for k in range(3)])


def indexed_triangles(document: dict, binary: bytes, node: dict) -> list:
    primitive = document['meshes'][node['mesh']]['primitives'][0]
    accessor = document['accessors'][primitive['indices']]
    view = document['bufferViews'][accessor['bufferView']]
    code = {5121: 'B', 5123: 'H', 5125: 'I'}.get(accessor['componentType'])
    if (code is None or accessor['type'] != 'SCALAR' or accessor.get('sparse')
            or view.get('byteStride') or view.get('buffer', 0) != 0 or accessor['count'] % 3):
        raise ValueError('Expected tightly packed triangle indices')
    start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
    end = start + accessor['count'] * struct.calcsize(code)
    if start < view.get('byteOffset', 0) or end > min(
            len(binary), view.get('byteOffset', 0) + view['byteLength']):
        raise ValueError('Index buffer exceeds its embedded view')
    indices = [i[0] for i in struct.iter_unpack('<' + code, binary[start:end])]
    points = positions(document, binary, node)
    if any(i >= len(points) for i in indices):
        raise ValueError('Triangle index exceeds position buffer')
    at = node['matrix'][12:15]
    points = [tuple(p[k] + at[k] for k in range(3)) for p in points]
    return [[points[j] for j in indices[i:i + 3]] for i in range(0, len(indices), 3)]


def shell_underside(document: dict, binary: bytes, node: dict, x: float, z: float) -> float:
    hits = []
    for a, b, c in indexed_triangles(document, binary, node):
        det = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if det <= 1e-8:  # Positive XZ determinant has a downward-facing Y normal.
            continue
        u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / det
        v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / det
        if u >= -1e-7 and v >= -1e-7 and u + v <= 1 + 1e-7:
            hits.append(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    if not hits:
        raise ValueError('Supports require actual indexed shell undersides')
    return min(hits)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def closest_triangle(p, a, b, c):
    """Use the runtime's triangle-region nearest-point calculation."""
    def along(origin, direction, weight):
        return tuple(origin[k] + direction[k] * weight for k in range(3))
    ab, ac, ap = sub(b, a), sub(c, a), sub(p, a)
    d1, d2 = dot(ab, ap), dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return a
    bp = sub(p, b)
    d3, d4 = dot(ab, bp), dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return b
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return along(a, ab, d1 / (d1 - d3))
    cp = sub(p, c)
    d5, d6 = dot(ab, cp), dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return c
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        return along(a, ac, d2 / (d2 - d6))
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        return along(b, sub(c, b), (d4 - d3) / ((d4 - d3) + (d5 - d6)))
    total = va + vb + vc
    return tuple(a[k] + ab[k] * vb / total + ac[k] * vc / total for k in range(3))


def validate_owned_face(document: dict, binary: bytes, parts: list, anchor: list, front: float):
    choices = []
    for part, node in enumerate(parts):
        for a, b, c in indexed_triangles(document, binary, node):
            ab, ac = sub(b, a), sub(c, a)
            normal = (ab[1] * ac[2] - ab[2] * ac[1],
                      ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0])
            length = math.sqrt(dot(normal, normal))
            if length <= 1e-8:
                continue
            normal = tuple(v / length for v in normal)
            if abs(normal[1]) > .4 or normal[2] >= -.5:
                continue
            target = closest_triangle(anchor, a, b, c)
            gap = math.dist(anchor, target)
            if gap < 2:
                choices.append((gap, part, target))
    # Bounds alone cannot establish a drawable front face. In particular,
    # reversing indices exposes the back face and lets the shell win at runtime.
    if not choices:
        raise ValueError('Owned face lacks a nondegenerate outward indexed contact')
    gap, part, target = min(choices)
    if (part != 0 or abs(gap - .35) > 1e-5
            or math.dist(target, [anchor[0], anchor[1], front]) > 1e-5):
        raise ValueError('Nearest outward indexed contact must remain on the owned front face')


def raise_consoles(source: dict, original: bytes) -> tuple[dict, bytes]:
    document = copy.deepcopy(source)
    if len(document['scenes']) != 1 or document.get('scene', 0) != 0:
        raise ValueError('Expected one selected station scene')
    roots = document['scenes'][0]['nodes']
    if any('_console_support_' in n.get('name', '') for n in document['nodes']):
        raise ValueError('Station already contains raised-console supports')

    def owned(name):
        matches = [(i, n) for i, n in enumerate(document['nodes']) if n.get('name') == name]
        if len(matches) != 1:
            raise ValueError('Each owned console, locator and apron must be unique')
        i, node = matches[0]
        if (roots.count(i) != 1 or node.get('children') or 'skin' in node
                or any(i in n.get('children', []) for n in document['nodes'])):
            raise ValueError('Expected independently rooted rigid owned geometry')
        return node

    def marker(name, height):
        node = owned(name)
        at = node.get('translation')
        if (at is None or len(at) != 3 or any(k in node for k in
                ('matrix', 'rotation', 'scale', 'mesh')) or any(type(v) not in (int, float)
                or not math.isfinite(v) or abs(v) > 1e4 for v in at)
                or abs(at[1] - height) > 1e-6):
            raise ValueError('Expected original approach or contact translation')
        return node

    material = next((i for i, m in enumerate(document['materials'])
                     if m.get('name') == 'deck dark steel'), None)
    if material is None:
        raise ValueError('Missing textured structural material')
    selected = document['materials'][material]
    pbr = selected.get('pbrMetallicRoughness', {})
    if 'baseColorTexture' not in pbr:
        raise ValueError('Structural material must retain its texture')
    textures = [v for k, v in pbr.items() if k.endswith('Texture')]
    textures += [selected[k] for k in ('normalTexture', 'occlusionTexture', 'emissiveTexture')
                 if k in selected]
    if any(t.get('texCoord', 0) != 0 or 'extensions' in t for t in textures):
        raise ValueError('Structural material requires an unsupported UV chart')

    supports = []
    for owner in range(4):
        approach = marker(f'fx_service_approach_{owner}', 0)['translation']
        contact = marker(f'fx_service_contact_{owner}', 7.5)
        anchor = contact['translation']
        apron = owned(f'service_bay_{owner}_flush_apron')
        alo, ahi = bounds(document, original, apron)
        if (abs(alo[1]) > 1e-6 or abs(ahi[1] - .02) > 1e-6
                or abs(ahi[0] - alo[0] - 12) > 1e-5
                or abs(ahi[2] - alo[2] - 13) > 1e-5
                or abs(anchor[0] - approach[0]) > 1e-6
                or abs(anchor[2] - approach[2] - 6) > 1e-6):
            raise ValueError('Expected existing datum apron and owned exterior approach')
        parts = [owned(f'service_bay_{owner}_console_{part}') for part in PARTS]
        if any('matrix' not in n for n in parts):
            raise ValueError('Expected original six-part console matrices')
        extents = [bounds(document, original, n) for n in parts]
        connected = {0}
        while True:
            reached = connected | {i for i, (lo, hi) in enumerate(extents)
                                   if any(all(lo[k] <= extents[j][1][k] + 1e-5
                                              and hi[k] >= extents[j][0][k] - 1e-5
                                              for k in range(3)) for j in connected)}
            if reached == connected:
                break
            connected = reached
        if len(connected) != len(parts):
            raise ValueError('Expected the connected original six-part assembly')
        flo, fhi = extents[0]
        slo, shi = extents[-1]
        if (not flo[0] < anchor[0] < fhi[0] or not flo[1] < anchor[1] < fhi[1]
                or abs(flo[2] - anchor[2] - .35) > 1e-5
                or not slo[0] < anchor[0] - 2.2 < anchor[0] + 2.2 < shi[0]):
            raise ValueError('Contact must select the original owned console face')
        validate_owned_face(document, original, parts, anchor, flo[2])
        z = flo[2] + .45
        if not (alo[0] < anchor[0] - 2.35 and anchor[0] + 2.35 < ahi[0]
                and alo[2] < z - .15 and z + .15 < ahi[2]
                and slo[2] < z - .15 and z + .15 < shi[2]):
            raise ValueError('Supports must fit both real apron and shell footprint')
        undersides = [shell_underside(document, original, parts[-1], anchor[0] + dx, z)
                      for dx in (-2.2, 0, 2.2)]
        if max(undersides) - min(undersides) > 1e-5:
            raise ValueError('Expected a common indexed shell support plane')
        for n in parts:
            n['matrix'][13] += RAISE
        anchor[1] += RAISE
        supports.append((owner, anchor[0], z, ahi[1], min(undersides) + RAISE))

    binary = bytearray(original)

    def accessor(values, width, kind, component=5126):
        binary.extend(b'\0' * (-len(binary) % 4))
        offset = len(binary)
        binary.extend(struct.pack('<' + ('f' if component == 5126 else 'H') * len(values), *values))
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

    def box(name, lo, hi, matrix=None):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        faces = [
            ((0, 1, 0), [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]),
            ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]),
            ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]),
            ((1, 0, 0), [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)]),
            ((0, 0, -1), [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)]),
            ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]),
        ]
        points, normals, uv, indices = [], [], [], []
        for normal, vertices in faces:
            base = len(points) // 3
            points.extend(v for p in vertices for v in p)
            normals.extend(v for _ in vertices for v in normal)
            u, v = math.dist(vertices[0], vertices[1]) / 2, math.dist(vertices[1], vertices[2]) / 2
            uv.extend([0, 0, u, 0, u, v, 0, v])
            indices.extend(base + i for i in (0, 1, 2, 0, 2, 3))
        primitive = {'attributes': {'POSITION': accessor(points, 3, 'VEC3'),
                                   'NORMAL': accessor(normals, 3, 'VEC3'),
                                   'TEXCOORD_0': accessor(uv, 2, 'VEC2')},
                     'indices': accessor(indices, 1, 'SCALAR', 5123),
                     'material': material, 'mode': 4}
        mesh = len(document['meshes'])
        document['meshes'].append({'name': name, 'primitives': [primitive]})
        node = {'name': name, 'mesh': mesh}
        if matrix is not None:
            node['matrix'] = matrix
        roots.append(len(document['nodes']))
        document['nodes'].append(node)

    for owner, x, z, bottom, underside in supports:
        prefix = f'service_bay_{owner}_console_support_'
        for side, offset in enumerate((-2.2, 2.2)):
            box(prefix + f'upright_{side}', [x + offset - .15, bottom, z - .15],
                [x + offset + .15, underside + .05, z + .15])
        box(prefix + 'header', [x - 2.35, underside - .12, z - .15],
            [x + 2.35, underside + .05, z + .15])
        # The diagonals overlap the uprights at both ends. Their closed
        # prisms share the structural material and independent metric UVs.
        for side, sign in enumerate((-1, 1)):
            dx, dy = sign * 4.4, underside - .6 - bottom
            length = math.hypot(dx, dy)
            ux, uy = dx / length, dy / length
            matrix = [ux, uy, 0, 0, -uy, ux, 0, 0, 0, 0, 1, 0,
                      x, (bottom + .3 + underside - .3) / 2, z, 1]
            box(prefix + f'brace_{side}', [-length / 2, -.1, -.1],
                [length / 2, .1, .1], matrix)
    document['buffers'][0]['byteLength'] = len(binary)
    return document, bytes(binary)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    write_glb(args.out, *raise_consoles(*read_glb(args.source)))


if __name__ == '__main__':
    main()
