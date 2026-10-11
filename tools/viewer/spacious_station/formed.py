"""Author optional formed habitat panels and service equipment from loaded parts.

This offline NumPy recipe changes selected static meshes only. It neither
replaces the bundled station nor imports Blender. Run on the explicit raised
console station, optionally after its construction material finish.
"""
from __future__ import annotations

import argparse
import copy
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from equipment_surfaces import accessor  # noqa: E402
from glb_report import local_matrix  # noqa: E402
from optimize_glb_png import pack_glb, unpack_glb  # noqa: E402

INPUT_CAP = 8 * 1024 * 1024
OUTPUT_CAP = 16 * 1024 * 1024
TRIANGLE_CAP = 20000


def affine(node):
    """Read a finite affine frame without dropping malformed components."""
    try:
        if 'matrix' in node:
            if any(key in node for key in ('translation', 'rotation', 'scale')):
                raise ValueError('Matrix and TRS cannot describe the same frame')
            if np.asarray(node['matrix'], dtype=float).shape != (16,):
                raise ValueError('Station matrix needs sixteen components')
        else:
            for key, count in (('translation', 3), ('rotation', 4), ('scale', 3)):
                if key in node:
                    values = np.asarray(node[key], dtype=float)
                    if values.shape != (count,) or not np.all(np.isfinite(values)):
                        raise ValueError('Invalid station TRS components')
            if 'rotation' in node and not np.isclose(np.linalg.norm(node['rotation']), 1, atol=1e-7):
                raise ValueError('Station rotation needs a unit quaternion')
        matrix = np.asarray(local_matrix(node), dtype=float).reshape(4, 4).T
        if (not np.all(np.isfinite(matrix))
                or not np.array_equal(matrix[3], [0, 0, 0, 1])):
            raise ValueError('Invalid station affine matrix')
    except (TypeError, ValueError) as error:
        raise ValueError('Station parts require complete finite affine transforms') from error
    return matrix


def unit(values):
    values = np.asarray(values, dtype=float)
    length = np.linalg.norm(values, axis=-1, keepdims=True)
    if not np.all(np.isfinite(values)) or np.any(length < 1e-10):
        raise ValueError('Degenerate formed construction direction')
    return values / length


class Part:
    """Triangle corners with geometric normals and metric UV/tangent frames."""

    def __init__(self):
        self.positions = []
        self.normals = []
        self.uvs = []

    def triangle(self, points, normals=None, uv=None):
        points = np.asarray(points, dtype=float)
        face = unit(np.cross(points[1] - points[0], points[2] - points[0]))
        normals = np.repeat(face[None], 3, axis=0) if normals is None else unit(normals)
        if np.dot(face, normals.sum(axis=0)) <= 0:
            raise ValueError('Formed construction normals oppose winding')
        self.positions.extend(points)
        self.normals.extend(normals)
        self.uvs.extend([[np.nan, np.nan]] * 3 if uv is None else uv)

    def quad(self, points, normals=None, uv=None):
        for ids in ((0, 1, 2), (0, 2, 3)):
            self.triangle(np.asarray(points)[list(ids)],
                          None if normals is None else np.asarray(normals)[list(ids)],
                          None if uv is None else np.asarray(uv)[list(ids)])

    def box(self, low, high):
        lo, hi = np.asarray(low), np.asarray(high)
        if np.any(hi <= lo):
            raise ValueError('Construction box needs positive dimensions')
        for axis in range(3):
            a, b = (axis + 1) % 3, (axis + 2) % 3
            for side in (0, 1):
                p = np.repeat(lo[None], 4, axis=0).astype(float)
                p[:, axis] = (lo, hi)[side][axis]
                p[1:3, a] = hi[a]
                p[2:, b] = hi[b]
                self.quad(p if side else p[::-1])

    def arrays(self):
        positions = np.asarray(self.positions, dtype='<f4')
        normals = np.asarray(self.normals, dtype='<f4')
        triangles = positions.reshape(-1, 3, 3).astype(float)
        faces = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
        if np.any(np.linalg.norm(faces, axis=1) < 1e-8):
            raise ValueError('Collapsed formed construction triangle')
        axis = np.abs(faces).argmax(axis=1)
        uv = np.empty((len(triangles), 3, 2))
        for a, pair in enumerate(((1, 2), (2, 0), (0, 1))):
            uv[axis == a] = triangles[axis == a][:, :, pair] / (6., 3.)
        authored = np.asarray(self.uvs).reshape(-1, 3, 2)
        explicit = np.all(np.isfinite(authored), axis=(1, 2))
        uv[explicit] = authored[explicit]
        edges = triangles[:, 1:] - triangles[:, :1]
        delta = uv[:, 1:] - uv[:, :1]
        det = delta[:, 0, 0] * delta[:, 1, 1] - delta[:, 0, 1] * delta[:, 1, 0]
        t = (edges[:, 0] * delta[:, 1, 1, None] - edges[:, 1] * delta[:, 0, 1, None]) / det[:, None]
        b = (-edges[:, 0] * delta[:, 1, 0, None] + edges[:, 1] * delta[:, 0, 0, None]) / det[:, None]
        n = normals.reshape(-1, 3, 3).astype(float)
        t = np.repeat(t[:, None], 3, axis=1)
        t = unit(t - n * np.sum(n * t, axis=-1, keepdims=True))
        sign = np.where(np.sum(np.cross(n, t) * b[:, None], axis=-1) >= 0, 1., -1.)
        return positions, normals, uv.reshape(-1, 2).astype('<f4'), np.concatenate((t, sign[..., None]), axis=-1).reshape(-1, 4).astype('<f4')


def panel(part, radii, theta0, theta1, phi0, phi1):
    """One closed curved plate, with smooth interior and hard perimeter walls."""
    theta = np.linspace(theta0, theta1, 4)
    phi = np.linspace(phi0, phi1, 4)
    t, p = np.meshgrid(theta, phi)
    direction = np.stack((np.cos(t) * np.cos(p), np.sin(p), np.sin(t) * np.cos(p)), axis=-1)
    edge = np.zeros((4, 4))
    edge[[0, -1], :] = 1
    edge[:, [0, -1]] = 1
    outer = direction * (radii - edge[..., None] * .14)
    inner = direction * (radii - .32)
    # Area-weighted geometric normals remain continuous inside each plate.
    normal = np.zeros_like(outer)
    for y in range(3):
        for x in range(3):
            for ids in (((y, x), (y + 1, x), (y + 1, x + 1)),
                        ((y, x), (y + 1, x + 1), (y, x + 1))):
                a, b, c = [outer[i] for i in ids]
                face = np.cross(b - a, c - a)
                for i in ids:
                    normal[i] += face
    normal = unit(normal)
    uv = np.stack((t*(radii[0]+radii[2])/12, p*radii[1]/3), axis=-1)
    for y in range(3):
        for x in range(3):
            ids = ((y, x), (y + 1, x), (y + 1, x + 1), (y, x + 1))
            part.quad([outer[i] for i in ids], [normal[i] for i in ids], [uv[i] for i in ids])
            part.quad([inner[i] for i in ids[::-1]], uv=[uv[i] for i in ids[::-1]])
    boundary = [(0, x) for x in range(4)] + [(y, 3) for y in range(1, 4)] + [(3, x) for x in range(2, -1, -1)] + [(y, 0) for y in range(2, 0, -1)]
    for i, a in enumerate(boundary):
        b = boundary[(i + 1) % len(boundary)]
        part.quad([outer[a], outer[b], inner[b], inner[a]])


def cap(part, radii, phi, count):
    theta = np.linspace(0, 2 * np.pi, count, endpoint=False)
    ring = np.stack((np.cos(theta) * np.cos(phi), np.full(count, np.sin(phi)), np.sin(theta) * np.cos(phi)), axis=-1)
    outer, inner = ring * radii, ring * (radii - .32)
    top, bottom = np.array([0, radii[1], 0]), np.array([0, radii[1] - .32, 0])
    for i in range(count):
        j = (i + 1) % count
        part.triangle([outer[j], outer[i], top])
        part.triangle([inner[i], inner[j], bottom])
        part.quad([outer[i], outer[j], inner[j], inner[i]])


def dome_dimensions(document, binary, sphere):
    primitive = document['meshes'][sphere['mesh']]['primitives'][0]
    points = accessor(document, binary, primitive['attributes']['POSITION']).astype(float)
    lo, hi = points.min(axis=0), points.max(axis=0)
    radii = np.array([max(abs(lo[0]), abs(hi[0])), hi[1], max(abs(lo[2]), abs(hi[2]))])
    circular = np.hypot(points[:, 0], points[:, 2]).max()
    if (np.any(radii < 10) or np.any(radii > 25) or abs(lo[1]) > 1e-5
            or not np.allclose(points[:, 0]**2 / circular**2 + points[:, 2]**2 / circular**2 + points[:, 1]**2 / radii[1]**2, 1, atol=1e-5)):
        raise ValueError('Expected the actual authored habitat hemisphere')
    origin = affine(sphere)[:3, 3]
    squash = radii[1] / circular

    def endpoints(values):
        # The actual un-beveled four-sided frame tubes have two square ends.
        if not np.all(np.isfinite(values)):
            raise ValueError('Habitat rib geometry must be finite')
        points = np.unique(values, axis=0)
        if len(points) != 8:
            return None
        center = points.mean(axis=0)
        axis = np.linalg.svd((points-center).T, full_matrices=False)[0][:, 0]
        along = (points-center) @ axis
        ends = [points[np.isclose(along, at, atol=1e-5, rtol=0)]
                for at in (along.min(), along.max())]
        if any(len(end) != 4 for end in ends):
            raise ValueError('Expected square ends on authored habitat ribs')
        return np.array([end.mean(axis=0)-origin for end in ends])

    def frame_fit(ends):
        if ends is None:
            raise ValueError('Expected the authored four-sided habitat frame')
        radial = np.hypot(ends[:, 0], ends[:, 2])
        height = ends[:, 1] / squash
        # build_station_kit.py seats rib centerlines 0.25 units over the shell.
        if not np.allclose(np.hypot(radial, height), circular+.25, atol=1e-4, rtol=0):
            raise ValueError('Habitat ribs are detached from the loaded hemisphere')
        return np.arctan2(height, radial)

    vertical = []
    horizontal = []
    for node in document['nodes']:
        if not node.get('name', '').startswith('habitat_Cylinder') or 'mesh' not in node:
            continue
        p = document['meshes'][node['mesh']]['primitives'][0]
        if document['materials'][p['material']].get('name') != 'trim steel':
            continue
        matrix = affine(node)
        v = accessor(document, binary, p['attributes']['POSITION']).astype(float) @ matrix[:3, :3].T + matrix[:3, 3]
        center = (v.min(axis=0) + v.max(axis=0)) / 2 - origin
        if np.ptp(v[:, 1]) < 1:
            frame_fit(endpoints(v))
            horizontal.append(center)
        else:
            vertical.append((center, endpoints(v)))
    groups = []
    for center, ends in vertical:
        angle = np.arctan2(center[2], center[0]) % (2 * np.pi)
        group = next((g for g in groups if abs(np.arctan2(np.sin(g[0]-angle), np.cos(g[0]-angle))) < .005), None)
        if group is None:
            groups.append([angle, [center[1]], [ends]])
        else:
            group[1].append(center[1])
            group[2].append(ends)
    chains = [g for g in groups if len(g[1]) > 1]
    angles = np.sort([g[0] for g in chains])
    if len(angles) < 8 or len(angles) > 16 or any(len(g[1]) != 5 for g in chains):
        raise ValueError('Expected complete five-piece meridian rib chains')
    expected = np.linspace(0, np.pi*.86/2, 6)
    for _, _, ends in chains:
        spans = sorted((np.sort(frame_fit(end)) for end in ends), key=lambda p: p[0])
        if not np.allclose(spans, np.column_stack((expected[:-1], expected[1:])), atol=1e-5, rtol=0):
            raise ValueError('Habitat meridian heights do not form the authored connected spans')
    spacing = np.diff(np.append(angles, angles[0] + 2 * np.pi))
    if not np.allclose(spacing, 2 * np.pi / len(angles), atol=1e-5):
        raise ValueError('Habitat meridian ribs are not a complete regular ring')
    rows = []
    for center in horizontal:
        row = next((r for r in rows if abs(r[0] - center[1]) < .005), None)
        if row is None:
            rows.append([center[1], 1])
        else:
            row[1] += 1
    if len(rows) != 2 or any(r[1] != 2 * len(angles) for r in rows):
        raise ValueError('Expected both complete habitat latitude rib rows')
    latitudes = np.sort(np.arcsin([r[0] / radii[1] for r in rows]))
    if not np.all(np.isfinite(latitudes)) or not .3 < latitudes[0] < latitudes[1] < 1.3:
        raise ValueError('Invalid measured latitude rib heights')
    return radii, angles, latitudes


def housing(part, lo, hi):
    """A sloped sealed receiver hood with a flat mounting plane."""
    # Dimensions come from the loaded receiver's upper face.
    y0, y1, z0, z1 = lo[1], hi[1], lo[2], hi[2]
    profile = np.array([[y0, z0], [y0, z1], [y0 + (y1-y0)*.78, z1],
                        [y1, z0 + (z1-z0)*.68], [y1, z0 + (z1-z0)*.2],
                        [y0 + (y1-y0)*.82, z0]])
    left = np.column_stack((np.full(6, lo[0]), profile))
    right = np.column_stack((np.full(6, hi[0]), profile))
    for i in range(6):
        j = (i + 1) % 6
        part.quad([right[i], right[j], left[j], left[i]])
    for i in range(1, 5):
        part.triangle([left[0], left[i], left[i + 1]])
        part.triangle([right[0], right[i + 1], right[i]])


def coupling(part, x, y, z, outside, inside, depth, sides=12):
    """Closed annular pressure rim; no fake opening over the housing."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = []
    for radius, at in ((outside, z), (inside, z), (outside, z-depth), (inside, z-depth)):
        rings.append(np.column_stack((x + radius * np.cos(a), y + radius * np.sin(a), np.full(sides, at))))
    outer, inner, rear, bore = rings
    for i in range(sides):
        j = (i + 1) % sides
        part.quad([outer[i], outer[j], inner[j], inner[i]])
        part.quad([rear[j], rear[i], bore[i], bore[j]])
        part.quad([outer[j], outer[i], rear[i], rear[j]])
        part.quad([inner[i], inner[j], bore[j], bore[i]])


def disk(part, x, y, z, radius, depth, sides=12):
    """A closed captive dust cover explicitly seals the pressure coupling."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    front = np.column_stack((x + radius*np.cos(a), y + radius*np.sin(a), np.full(sides, z)))
    back = front - [0, 0, depth]
    for i in range(sides):
        j = (i + 1) % sides
        part.triangle([front[i], front[j], [x, y, z]])
        part.triangle([back[j], back[i], [x, y, z-depth]])
        part.quad([front[j], front[i], back[i], back[j]])


def author(data):
    if len(data) > INPUT_CAP:
        raise ValueError('Formed station input exceeds its budget')
    source, old = unpack_glb(data)
    if (len(source.get('buffers', [])) != 1 or 'uri' in source['buffers'][0]
            or source.get('skins') or source.get('animations')
            or len(source.get('scenes', [])) != 1):
        raise ValueError('Expected one embedded rigid station scene')
    document, binary = copy.deepcopy(source), bytearray(old)
    roots = source['scenes'][source.get('scene', 0)]['nodes']
    if len(roots) != len(set(roots)) or set(roots) != set(range(len(source['nodes']))):
        raise ValueError('Expected uniquely owned root station parts')
    nodes = {}
    owned_meshes = set()
    for node in source['nodes']:
        affine(node)
        if node.get('name') in nodes or node.get('children'):
            raise ValueError('Expected unique root part names')
        nodes[node.get('name')] = node
        if 'mesh' in node:
            if node['mesh'] in owned_meshes:
                raise ValueError('Shared station meshes are unsupported')
            owned_meshes.add(node['mesh'])
    targets = ['habitat_Sphere'] + [f'service_bay_{i}_{part}' for i in range(4) for part in ('Cube.001', 'Cube.007')]
    if any(name not in nodes for name in targets):
        raise ValueError('Missing actual habitat or service equipment owner')
    for name in targets:
        matrix = affine(nodes[name])
        if not np.allclose(matrix[:3, :3], np.eye(3), atol=1e-7):
            raise ValueError('Target parts require their authored translation frames')
        mesh = source['meshes'][nodes[name]['mesh']]
        if len(mesh['primitives']) != 1 or mesh.get('name', '').startswith('formed '):
            raise ValueError('Expected original single-primitive construction parts')
    materials = {m.get('name'): i for i, m in enumerate(source['materials'])}
    if not {'hab dome teal', 'hut shell ivory', 'trim steel', 'door charcoal'} <= materials.keys():
        raise ValueError('Missing existing construction materials')

    def append(values, type_name, component=5126):
        values = np.asarray(values, dtype='<f4' if component == 5126 else '<u4')
        binary.extend(b'\0' * (-len(binary) % 4))
        start = len(binary)
        binary.extend(values.tobytes())
        view = len(document['bufferViews'])
        document['bufferViews'].append(dict(buffer=0, byteOffset=start, byteLength=values.nbytes))
        item = dict(bufferView=view, componentType=component, count=len(values), type=type_name)
        if type_name == 'VEC3':
            item.update(min=values.min(axis=0).tolist(), max=values.max(axis=0).tolist())
        index = len(document['accessors'])
        document['accessors'].append(item)
        return index

    def primitive(part, material):
        p, n, uv, t = part.arrays()
        return dict(attributes={'POSITION': append(p, 'VEC3'), 'NORMAL': append(n, 'VEC3'),
                                'TEXCOORD_0': append(uv, 'VEC2'), 'TANGENT': append(t, 'VEC4')},
                    indices=append(np.arange(len(p)), 'SCALAR', 5125), material=materials[material], mode=4)

    def original(name):
        p = source['meshes'][nodes[name]['mesh']]['primitives'][0]
        if (p.get('mode', 4) != 4 or p.get('targets') or p.get('extensions')
                or not {'POSITION', 'NORMAL'} <= p['attributes'].keys()
                or set(p['attributes']) - {'POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT'}):
            raise ValueError('Expected ordinary construction triangles')
        expected = 'hut shell ivory' if name.endswith('Cube.001') else 'hab dome teal'
        if source['materials'][p['material']].get('name') != expected:
            raise ValueError('Target construction role does not match its material')
        positions = accessor(source, old, p['attributes']['POSITION']).astype(float)
        normals = accessor(source, old, p['attributes']['NORMAL']).astype(float)
        ids = accessor(source, old, p['indices']).ravel()
        if (ids.dtype.kind not in 'ui' or len(ids) % 3 or len(ids) == 0 or np.any(ids >= len(positions))
                or not np.all(np.isfinite(positions))
                or not np.allclose(np.linalg.norm(normals, axis=1), 1, atol=1e-5)):
            raise ValueError('Invalid indexed construction geometry')
        return p, positions, normals, ids

    def replace(name, parts):
        mesh = document['meshes'][nodes[name]['mesh']]
        mesh['name'] = 'formed ' + source['meshes'][nodes[name]['mesh']].get('name', name)
        mesh['primitives'] = parts

    original('habitat_Sphere')
    radii, angles, latitudes = dome_dimensions(source, old, nodes['habitat_Sphere'])
    top = 1.35
    if not latitudes[-1] < top - .03:
        raise ValueError('Latitude ribs leave no formed crown transition')
    dome = Part()
    boundaries = np.r_[0., latitudes, top]
    for i, theta in enumerate(angles):
        next_theta = angles[(i+1) % len(angles)] + (2*np.pi if i == len(angles)-1 else 0)
        for low, high in zip(boundaries[:-1], boundaries[1:]):
            panel(dome, radii, theta+.008, next_theta-.008, low+.006, high-.006)
    cap(dome, radii, top-.008, len(angles)*3)
    replace('habitat_Sphere', [primitive(dome, 'hab dome teal')])

    for owner in range(4):
        name = f'service_bay_{owner}_Cube.001'
        p, positions, normals, ids = original(name)
        if not np.allclose(positions.max(axis=0)-positions.min(axis=0), [11, 9, 5], atol=1e-5) or not np.allclose(positions.min(axis=0)+positions.max(axis=0), 0, atol=1e-5):
            raise ValueError('Cabinet needs its original centered authored housing')
        triangles = positions[ids].reshape(-1, 3, 3)
        n = normals[ids].reshape(-1, 3, 3)
        removed = np.zeros(len(triangles), dtype=bool)
        cream, dark, metal = Part(), Part(), Part()
        for direction, right, up, inner, depth in (
                ([0, 0, 1], [1, 0, 0], [0, 1, 0], [3.8, 3.2], .28),
                ([-1, 0, 0], [0, 0, 1], [0, 1, 0], [1.4, 1.5], .4)):
            direction, right, up = map(np.asarray, (direction, right, up))
            mask = np.all(np.sum(n*direction, axis=-1) > .99999, axis=1)
            points = np.unique(triangles[mask].reshape(-1, 3), axis=0)
            if mask.sum() != 2 or len(points) != 4:
                raise ValueError('Cabinet needs its original rectangular maintenance face')
            plane = float(points[0] @ direction)
            a, b = points @ right, points @ up
            if not np.allclose(points @ direction, plane) or np.any(np.asarray(inner) >= [np.ptp(a)/2, np.ptp(b)/2]):
                raise ValueError('Maintenance inset exceeds the loaded cabinet face')
            def rectangle(width, height, at):
                return np.array([right*x+up*y+direction*at for x,y in ((-width,-height),(width,-height),(width,height),(-width,height))])
            outer = rectangle(np.ptp(a)/2, np.ptp(b)/2, plane)
            if not np.array_equal(points, np.unique(outer, axis=0)):
                raise ValueError('Maintenance perimeter must match the centered authored rectangle')
            rim = rectangle(*inner, plane)
            inset = rectangle(inner[0]-.22, inner[1]-.22, plane-depth)
            for j in range(4):
                k = (j+1) % 4
                cream.quad([outer[j], outer[k], rim[k], rim[j]])
                dark.quad([rim[j], rim[k], inset[k], inset[j]])
            (cream if direction[2] else dark).quad(inset)
            removed |= mask
        # Original corners, bevels, front ports and full underside remain exact.
        retained = copy.deepcopy(p)
        retained['indices'] = append(ids.reshape(-1, 3)[~removed].ravel(), 'SCALAR', 5125)
        for y in (-.95, 0, .95):
            metal.box([-5.36, y-.10, -1.4], [-5.22, y+.10, 1.4])
        for y in (-1.8, 1.8):
            metal.box([-3.68, y-.38, 2.27], [-3.38, y+.38, 2.48])
        metal.box([2.35, -.65, 2.26], [2.65, .65, 2.48])
        metal.box([2.10, -.12, 2.38], [2.62, .12, 2.50])
        replace(name, [retained, primitive(cream, 'hut shell ivory'), primitive(dark, 'door charcoal'), primitive(metal, 'trim steel')])
        name = f'service_bay_{owner}_Cube.007'
        original_receiver, points, _, _ = original(name)
        lo, hi = points.min(axis=0), points.max(axis=0)
        if not np.allclose(hi-lo, [4, 2, 1], atol=1e-5) or not np.allclose(lo+hi, 0, atol=1e-5):
            raise ValueError('Receiver needs its original centered authored block')
        receiver, fittings, covers = Part(), Part(), Part()
        hood_low, hood_high = lo.copy(), hi.copy()
        hood_low[1], hood_high[1] = hi[1]-.18, hi[1]+.45
        housing(receiver, hood_low, hood_high)
        for x in (-.95, .95):
            coupling(fittings, x, -.15, hi[2]+.16, .48, .34, .18)
            disk(covers, x, -.15, hi[2]+.10, .342, .05)
        replace(name, [copy.deepcopy(original_receiver), primitive(receiver, 'hab dome teal'), primitive(fittings, 'trim steel'), primitive(covers, 'door charcoal')])

    triangles = sum(document['accessors'][p['indices']]['count']//3 for mesh in document['meshes'] for p in mesh['primitives'])
    if triangles > TRIANGLE_CAP:
        raise ValueError('Formed station triangle budget exceeded')
    document['buffers'][0]['byteLength'] = len(binary)
    result = pack_glb(document, bytes(binary))
    if len(result) > OUTPUT_CAP:
        raise ValueError('Formed station output exceeds its budget')
    assert document['nodes'] == source['nodes'] and document['scenes'] == source['scenes']
    assert binary[:len(old)] == old
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Output already exists')
    with args.source.open('rb') as stream:
        data = stream.read(INPUT_CAP+1)
    result = author(data)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('xb') as stream:
        stream.write(result)
    print(f'Wrote optional formed station: {args.out} ({len(result)} bytes)')


if __name__ == '__main__':
    main()
