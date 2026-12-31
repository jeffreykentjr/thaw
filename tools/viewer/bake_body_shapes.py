#!/usr/bin/env python3
"""Bake the ground each model takes up into thaw-viewer/src/art/body_shapes.json.

    tools/viewer/bake_body_shapes.py [--check]

The viewer keeps drawn animals and people out of each other and out of the
scenery (thaw-viewer/src/art/places.rs) with discs measured from the models
here, so no size is written by hand. Run it when a model changes; --check
fails when the file no longer matches the models.

animals   kind -> [[along, across, radius], ...], the discs that cover it seen
          from above in its idle and walk clips, horns, spines and legs
          included. `along` runs the way it faces.
reaching  the same with the clip it feeds or strikes with, whose head goes
          farther out.
scenery   model#scene -> [[x, z, radius, low, high], ...], the discs that cover
          it seen from above, each with the height its lowest part hangs at, so
          an animal can still pass under a canopy, and the height it stands to,
          so a board on the ground can still be walked on.
Both are in model units, before the scale the viewer draws them at.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

import numpy as np

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from glb_report import read_glb  # noqa: E402

MESHES = TOOLS.parents[1] / 'thaw-viewer/assets/mesh'
OUT = TOOLS.parents[1] / 'thaw-viewer/src/art/body_shapes.json'
ANIMALS = {'grazer': 'thaw_grazer_striking', 'trellis_grazer': 'thaw_grazer',
           'stalker': 'thaw_stalker', 'ore_mite': 'thaw_ore_mite',
           'seed_carrier': 'thaw_seed_carrier'}
# Everything else that stands on the ground.
SKIP = ('scientist', 'cargo', 'field_', 'leviathan', 'stock')
BANDS = 4
CELLS = 44
DTYPES = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def accessor(doc: dict, data: bytes, index: int) -> np.ndarray:
    a = doc['accessors'][index]
    view = doc['bufferViews'][a['bufferView']]
    dtype, width = np.dtype(DTYPES[a['componentType']]), WIDTH[a['type']]
    start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = view.get('byteStride') or dtype.itemsize * width
    raw = np.frombuffer(data, np.uint8)
    rows = raw[start + np.arange(a['count'])[:, None] * stride
               + np.arange(dtype.itemsize * width)]
    out = rows.copy().view(dtype).reshape(a['count'], width)
    if a.get('normalized'):
        return out / np.iinfo(dtype).max
    return out


def matrix(t: np.ndarray, r: np.ndarray, s: np.ndarray) -> np.ndarray:
    x, y, z, w = r / np.linalg.norm(r)
    m = np.eye(4)
    m[:3, :3] = np.array([
        [1 - 2 * (y*y + z*z), 2 * (x*y - z*w), 2 * (x*z + y*w)],
        [2 * (x*y + z*w), 1 - 2 * (x*x + z*z), 2 * (y*z - x*w)],
        [2 * (x*z - y*w), 2 * (y*z + x*w), 1 - 2 * (x*x + y*y)]]) * s
    m[:3, 3] = t
    return m


def locals_of(doc: dict, moved: dict[int, dict[str, np.ndarray]]) -> list[np.ndarray]:
    out = []
    for i, node in enumerate(doc['nodes']):
        if 'matrix' in node:
            out.append(np.array(node['matrix']).reshape(4, 4).T)
            continue
        pose = moved.get(i, {})
        out.append(matrix(
            np.array(pose.get('translation', node.get('translation', (0, 0, 0)))),
            np.array(pose.get('rotation', node.get('rotation', (0, 0, 0, 1)))),
            np.array(pose.get('scale', node.get('scale', (1, 1, 1))))))
    return out


def triangles(doc: dict, data: bytes, scene: int,
              moved: dict[int, dict[str, np.ndarray]] | None = None) -> np.ndarray:
    """Every triangle of a scene as (n, 3, 3), skinned where it has a skin."""
    local = locals_of(doc, moved or {})
    world: dict[int, np.ndarray] = {}
    stack = [(n, np.eye(4)) for n in doc['scenes'][scene]['nodes']]
    while stack:
        n, parent = stack.pop()
        world[n] = parent @ local[n]
        stack += [(c, world[n]) for c in doc['nodes'][n].get('children', [])]
    out = [np.zeros((0, 3, 3))]
    for n, at in world.items():
        node = doc['nodes'][n]
        if 'mesh' not in node:
            continue
        for p in doc['meshes'][node['mesh']]['primitives']:
            v = accessor(doc, data, p['attributes']['POSITION']).astype(float)
            v = np.c_[v, np.ones(len(v))]
            if 'skin' in node and 'JOINTS_0' in p['attributes']:
                skin = doc['skins'][node['skin']]
                bind = accessor(doc, data, skin['inverseBindMatrices']).reshape(-1, 4, 4)
                bones = np.array([world[j] @ b.T for j, b in zip(skin['joints'], bind)])
                joints = accessor(doc, data, p['attributes']['JOINTS_0'])
                weights = accessor(doc, data, p['attributes']['WEIGHTS_0'])
                v = np.einsum('nk,nkij,nj->ni', weights, bones[joints], v)
            else:
                v = v @ at.T
            faces = (accessor(doc, data, p['indices']).ravel() if 'indices' in p
                     else np.arange(len(v)))
            out.append(v[faces.reshape(-1, 3), :3])
    return np.concatenate(out)


def pose(doc: dict, data: bytes, clip: dict, share: float) -> dict[int, dict[str, np.ndarray]]:
    moved: dict[int, dict[str, np.ndarray]] = {}
    for channel in clip['channels']:
        sampler = clip['samplers'][channel['sampler']]
        times = accessor(doc, data, sampler['input']).ravel()
        keys = accessor(doc, data, sampler['output'])
        at = times[0] + (times[-1] - times[0]) * share
        i = min(max(np.searchsorted(times, at) - 1, 0), max(len(times) - 2, 0))
        j = min(i + 1, len(times) - 1)
        t = 0.0 if i == j else (at - times[i]) / (times[j] - times[i])
        a, b = keys[i].astype(float), keys[j].astype(float)
        if channel['target']['path'] == 'rotation' and a @ b < 0:
            b = -b
        moved.setdefault(channel['target']['node'], {})[channel['target']['path']] = a + (b - a) * t
    return moved


def discs(cells: np.ndarray, low: np.ndarray, cell: float, spare: float) -> list[list[float]]:
    """The fewest discs, biggest first, that cover all but `spare` of the cells
    and hardly reach past them."""
    lo, hi = cells.min(0) - 2, cells.max(0) + 3
    grid = np.stack(np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]),
                                indexing='ij'), -1).reshape(-1, 2)
    taken = {tuple(k) for k in cells.tolist()}
    free = np.array([k for k in grid.tolist() if tuple(k) not in taken])
    # The free cells round each, to know how big a disc may grow.
    room = np.sqrt(((cells[:, None] - free[None]) ** 2).sum(-1).min(1))
    apart = np.sqrt(((cells[:, None] - cells[None]) ** 2).sum(-1))
    left = np.ones(len(cells), bool)
    out = []
    while left.sum() > spare * len(cells):
        covered = (apart <= room[:, None] + 0.3) & left
        best = int(covered.sum(1).argmax())
        out.append([*(low + (cells[best] + 0.5) * cell), (room[best] + 0.2) * cell])
        left &= ~covered[best]
    return out


def animal(path: Path, clips: int) -> list[list[float]]:
    doc, data, _ = read_glb(path)
    forward = 1.0
    for thing in [*doc.get('scenes', []), *doc['nodes'], doc.get('asset', {}), doc]:
        extras = thing.get('extras') or {}
        if isinstance(extras.get('thaw_motion'), dict):
            forward = 1.0 if extras['thaw_motion'].get('forward') == '+Z' else -1.0
    points = [triangles(doc, data, 0, pose(doc, data, clip, s)).reshape(-1, 3)
              for clip in doc['animations'][:clips] for s in np.linspace(0, 1, 9)]
    p = np.concatenate(points)
    plan = np.c_[p[:, 2] * forward, p[:, 0]]
    low = plan.min(0)
    cell = np.ptp(plan, axis=0).max() / CELLS
    cells = np.unique(np.floor((plan - low) / cell).astype(int), axis=0)
    return [[round(float(v), 3) for v in disc] for disc in discs(cells, low, cell, 0.03)]


def cover(tris: np.ndarray) -> list[list[float]]:
    """Discs over the cells the triangles take up seen from above, one set for
    each band of the height at which a cell's lowest part hangs."""
    low, high = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    tall = high[1]
    cell = max(high[0] - low[0], high[2] - low[2]) / CELLS
    # Points close enough together that no cell under a triangle is missed.
    points = []
    for tri in tris:
        n = int(np.ceil(np.ptp(tri[:, [0, 2]], axis=0).max() / (cell * 0.7))) + 1
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1))
        keep = u + v <= 1 + 1e-9
        u, v = u[keep][:, None], v[keep][:, None]
        points.append(tri[0] + u * (tri[1] - tri[0]) + v * (tri[2] - tri[0]))
    p = np.concatenate(points)
    p = p[p[:, 1] > 0.02 * tall]
    ij = np.floor((p[:, [0, 2]] - low[[0, 2]]) / cell).astype(int)
    lowest: dict[tuple[int, int], float] = {}
    highest: dict[tuple[int, int], float] = {}
    order = np.argsort(-p[:, 1])
    for (i, j), y in zip(ij[order], p[order, 1]):
        lowest[int(i), int(j)] = y
        highest.setdefault((int(i), int(j)), y)
    out = []
    for band in range(BANDS):
        cells = np.array([k for k, y in lowest.items()
                          if band <= min(y / tall * BANDS, BANDS - 1e-6) < band + 1])
        if not len(cells):
            continue
        floor = min(lowest[tuple(k)] for k in cells.tolist())
        top = max(highest[tuple(k)] for k in cells.tolist())
        out += [[*(round(float(v), 4) for v in disc), round(float(floor), 4), round(float(top), 4)]
                for disc in discs(cells, low[[0, 2]], cell, 0.01)]
    return out


def bake() -> dict:
    animals, reaching = ({kind: animal(MESHES / f'{name}.glb', clips)
                          for kind, name in ANIMALS.items()} for clips in (2, 3))
    scenery = {}
    for path in sorted(MESHES.glob('*.glb')):
        if path.stem in ANIMALS.values() or any(s in path.stem for s in SKIP):
            continue
        doc, data, _ = read_glb(path)
        for scene in range(len(doc['scenes'])):
            scenery[f'{path.stem}#{scene}'] = cover(triangles(doc, data, scene))
    return {'animals': animals, 'reaching': reaching, 'scenery': scenery}


def text(shapes: dict) -> str:
    lines = []
    for part, models in shapes.items():
        rows = ',\n'.join(f'    {json.dumps(k)}: {json.dumps(v, separators=(",", ":"))}'
                          for k, v in models.items())
        lines.append(f'  {json.dumps(part)}: {{\n{rows}\n  }}')
    return '{\n' + ',\n'.join(lines) + '\n}\n'


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='compare, write nothing')
    args = parser.parse_args(argv)
    fresh = text(bake())
    if args.check:
        same = OUT.exists() and OUT.read_text() == fresh
        print('BODY_SHAPES_OK' if same else 'BODY_SHAPES_STALE run tools/viewer/bake_body_shapes.py')
        return 0 if same else 1
    OUT.write_text(fresh)
    print(f'wrote {OUT}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
