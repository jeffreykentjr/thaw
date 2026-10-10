"""Check closed indexed surfaces with exact predicates on binary coordinates.

Every pair uses a float AABB broad phase and exact integer/Fraction triangle
predicates. Shared indexed vertices and edges are the only allowed contact;
shared-index neighbors still undergo coplanar interior-overlap checks.
This certifies a static triangle surface, not skin, support, motion or art.
"""

from fractions import Fraction
import numpy as np


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def orient(a, b, c, axes):
    x, y = axes
    return (b[x] - a[x]) * (c[y] - a[y]) - (b[y] - a[y]) * (c[x] - a[x])


def allowed(point, den, shared, vertices):
    for i in shared:
        if all(point[k] == vertices[i][k] * den for k in range(3)):
            return True
    if len(shared) == 2:
        a, b = [vertices[i] for i in shared]
        delta = sub(b, a)
        offset = tuple(point[k] - a[k] * den for k in range(3))
        if (
            cross(delta, offset) == (0, 0, 0)
            and 0 <= dot(delta, offset) <= dot(delta, delta) * den
        ):
            return True
    return False


def inspect_intersections(positions, faces):
    positions = np.asarray(positions, dtype=float)
    faces = np.asarray(faces, dtype=int)
    ratios = [float(x).as_integer_ratio() for x in positions.ravel()]
    scale = max(den for _, den in ratios)
    ints = [
        tuple(n * (scale // den) for n, den in ratios[i : i + 3])
        for i in range(0, len(ratios), 3)
    ]
    triangles = [[ints[i] for i in face] for face in faces]
    normals = [cross(sub(t[1], t[0]), sub(t[2], t[0])) for t in triangles]
    degenerate = [i for i, n in enumerate(normals) if n == (0, 0, 0)]
    assert not degenerate, degenerate
    xyz = positions[faces]
    low = xyz.min(1)
    high = xyz.max(1)
    overlaps = []
    contacts = []
    strict = []
    tested = 0
    for i, a in enumerate(triangles):
        candidates = np.flatnonzero(
            (low <= high[i]).all(1)
            & (high >= low[i]).all(1)
            & (np.arange(len(faces)) > i)
        )
        for j0 in candidates:
            j = int(j0)
            b = triangles[j]
            na, nb = normals[i], normals[j]
            sa = [dot(nb, sub(v, b[0])) for v in a]
            sb = [dot(na, sub(v, a[0])) for v in b]
            if min(sa) > 0 or max(sa) < 0 or min(sb) > 0 or max(sb) < 0:
                continue
            tested += 1
            shared = set(map(int, faces[i])) & set(map(int, faces[j]))
            coplanar = all(v == 0 for v in sa + sb)
            if coplanar:
                drop = max(range(3), key=lambda k: abs(na[k]))
                axes = [k for k in range(3) if k != drop]
                positive = True
                for first, second in [(a, b), (b, a)]:
                    orientation = orient(*first, axes)
                    sign = 1 if orientation > 0 else -1
                    for k in range(3):
                        if (
                            max(
                                sign * orient(first[k], first[(k + 1) % 3], v, axes)
                                for v in second
                            )
                            <= 0
                        ):
                            positive = False
                            break
                    if not positive:
                        break
                if positive:
                    overlaps.append([i, j])
                    continue
            unexpected = False
            interior = False
            for first, second, n, signs in [(a, b, nb, sa), (b, a, na, sb)]:
                drop = max(range(3), key=lambda k: abs(n[k]))
                axes = [k for k in range(3) if k != drop]
                face_sign = 1 if orient(*second, axes) > 0 else -1
                for k in range(3):
                    start, end = first[k], first[(k + 1) % 3]
                    s0, s1 = signs[k], signs[(k + 1) % 3]
                    if s0 * s1 > 0:
                        continue
                    if s0 == s1 == 0:
                        # Clip this coplanar segment against the exact face halfplanes.
                        lower, upper = Fraction(0), Fraction(1)
                        for edge in range(3):
                            c0 = face_sign * orient(
                                second[edge], second[(edge + 1) % 3], start, axes
                            )
                            c1 = face_sign * orient(
                                second[edge], second[(edge + 1) % 3], end, axes
                            )
                            if c0 < 0 and c1 < 0:
                                lower, upper = Fraction(1), Fraction(0)
                                break
                            if c0 < 0:
                                lower = max(lower, Fraction(c0, c0 - c1))
                            elif c1 < 0:
                                upper = min(upper, Fraction(c0, c0 - c1))
                        if lower > upper:
                            continue
                        for t in [lower, upper]:
                            den = t.denominator
                            num = t.numerator
                            point = tuple(
                                start[q] * (den - num) + end[q] * num for q in range(3)
                            )
                            if not allowed(point, den, shared, ints):
                                unexpected = True
                    else:
                        den = s0 - s1
                        num = s0
                        if den < 0:
                            den = -den
                            num = -num
                        point = tuple(
                            start[q] * (den - num) + end[q] * num for q in range(3)
                        )
                        values = []
                        for edge in range(3):
                            x = tuple(v * den for v in second[edge])
                            y = tuple(v * den for v in second[(edge + 1) % 3])
                            values.append(face_sign * orient(x, y, point, axes))
                        if min(values) < 0:
                            continue
                        if not allowed(point, den, shared, ints):
                            unexpected = True
                            interior |= 0 < num < den and min(values) > 0
            if unexpected:
                contacts.append([i, j])
                if interior:
                    strict.append([i, j])
    result = {
        "vertices": len(positions),
        "triangles": len(faces),
        "exact_binary_position_denominator": scale,
        "nondegenerate": not degenerate,
        "exact_plane_candidate_pairs": tested,
        "coplanar_positive_area_overlap_pair_ids": overlaps,
        "unexpected_contact_pair_ids": contacts,
        "strict_noncoplanar_interior_pair_ids": strict,
        "limits": "Exact integer/Fraction predicates on authored raw positions, including shared-index neighbors. Indexed shared vertices/edges are the only allowed contact; any other contact retained. Triangle surface embedding only; no skin, support, motion, rendering or art approval.",
    }
    return result
