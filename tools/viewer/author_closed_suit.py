#!/usr/bin/env python3
"""Install an explicitly authored optional suit surface without exporting its rig.

The closed garment geometry has new triangle identities. UV and vertex color
projection are provisional; they do not establish material or art quality.
The original GLB, named clips, bind palette and attachments stay unchanged.
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path

import numpy as np

from optimize_glb_png import pack_glb, unpack_glb
from embedded_surface import inspect_intersections


def require(condition, message):
    if not condition:
        raise ValueError(f"closed suit: {message}")


def read_array(document, binary, index):
    accessor = document["accessors"][index]
    require(
        "sparse" not in accessor and not accessor.get("normalized", False),
        "dense unnormalized source arrays required",
    )
    view = document["bufferViews"][accessor["bufferView"]]
    require(view.get("buffer", 0) == 0, "one embedded buffer required")
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[accessor["type"]]
    dtype = np.dtype(
        {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[accessor["componentType"]]
    )
    result = np.ndarray(
        (accessor["count"], width),
        dtype=dtype,
        buffer=binary,
        offset=view.get("byteOffset", 0) + accessor.get("byteOffset", 0),
        strides=(view.get("byteStride", width * dtype.itemsize), dtype.itemsize),
    ).copy()
    require(np.isfinite(result).all(), "finite source arrays required")
    return result


def read_suit(source):
    document, binary = unpack_glb(Path(source).read_bytes())
    require(
        len(document.get("buffers", [])) == 1 and not document["buffers"][0].get("uri"),
        "one embedded source buffer required",
    )
    nodes = [
        n
        for n in document["nodes"]
        if n.get("name", "").endswith("organic pressure suit")
    ]
    require(
        len(nodes) == 1 and len(document.get("animations", [])) == 5,
        "one complete organic suit and the original five clips required",
    )
    node = nodes[0]
    parts = document["meshes"][node["mesh"]]["primitives"]
    require(
        len(parts) == 1 and parts[0].get("mode", 4) == 4,
        "one complete triangle surface required",
    )
    part = parts[0]
    require(
        set(part["attributes"])
        == {"POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0", "JOINTS_0", "WEIGHTS_0"},
        "original complete surface fields required",
    )
    fields = {
        name: read_array(document, binary, index)
        for name, index in part["attributes"].items()
    }
    indices = read_array(document, binary, part["indices"]).ravel().astype(int)
    require(
        len(indices) > 0
        and len(indices) % 3 == 0
        and np.all((indices >= 0) & (indices < len(fields["POSITION"])))
        and all(len(v) == len(fields["POSITION"]) for v in fields.values()),
        "complete source triangles and surface fields required",
    )
    skin = document["skins"][node["skin"]]
    names = [document["nodes"][i]["name"] for i in skin["joints"]]
    require(
        len(set(names)) == len(names) and len(names) <= 65535,
        "unique compatible original joint palette required",
    )
    require(
        np.all(fields["JOINTS_0"] < len(names))
        and np.all(fields["WEIGHTS_0"] >= 0)
        and np.allclose(fields["WEIGHTS_0"].sum(1), 1, rtol=0, atol=3e-7),
        "valid original skin required",
    )
    return document, binary, node, fields, indices, names


def inspect_skin_deformation(rest, triangles, vertex_blends):
    """Compare raw-rest winding with average affine transport at every face.

    A vertex blend is an affine matrix, not the spatial skin Jacobian. The
    edge decomposition includes the term caused by changing vertex weights.
    Reference-normal folds and exact surface intersections are separate facts.
    """
    rest = np.asarray(rest, dtype=float)
    triangles = np.asarray(triangles)
    blends = np.asarray(vertex_blends, dtype=float)
    require(
        rest.ndim == 2 and rest.shape[1] == 3 and len(rest) > 0
        and triangles.ndim == 2 and triangles.shape[1] == 3 and len(triangles) > 0
        and np.issubdtype(triangles.dtype, np.integer)
        and np.all((triangles >= 0) & (triangles < len(rest)))
        and blends.shape == (len(rest), 4, 4)
        and np.isfinite(rest).all() and np.isfinite(blends).all()
        and np.allclose(blends[:, 3], [0, 0, 0, 1], rtol=0, atol=3e-7),
        "finite raw-rest triangles and affine vertex blends required",
    )
    raw = rest[triangles]
    require(
        np.all(np.linalg.norm(np.cross(raw[:, 1] - raw[:, 0], raw[:, 2] - raw[:, 0]), axis=1) > 0),
        "nondegenerate raw-rest triangles required",
    )
    points = np.einsum("nij,nj->ni", blends, np.c_[rest, np.ones(len(rest))])[:, :3]
    posed = points[triangles]
    actual_normal = np.cross(posed[:, 1] - posed[:, 0], posed[:, 2] - posed[:, 0])
    average = blends[triangles].mean(axis=1)[:, :3, :3]
    transported = [np.einsum("nij,nj->ni", average, raw[:, i] - raw[:, 0]) for i in (1, 2)]
    reference_normal = np.cross(*transported)
    actual_area = np.linalg.norm(actual_normal, axis=1)
    reference_area = np.linalg.norm(reference_normal, axis=1)
    folds = np.flatnonzero(np.einsum("ni,ni->n", actual_normal, reference_normal) < 0)
    collapsed = np.flatnonzero(actual_area == 0).tolist()
    edge_error, weight_terms = 0., []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        ia, ib = triangles[:, a], triangles[:, b]
        mean = (blends[ia] + blends[ib]) * .5
        affine = np.einsum("nij,nj->ni", mean[:, :3, :3], rest[ib] - rest[ia])
        weight = np.einsum(
            "nij,nj->ni", blends[ib] - blends[ia],
            np.c_[(rest[ib] + rest[ia]) * .5, np.ones(len(triangles))],
        )[:, :3]
        edge_error = max(edge_error, float(np.linalg.norm(points[ib] - points[ia] - affine - weight, axis=1).max()))
        weight_terms.append(np.linalg.norm(weight, axis=1))
    return {
        "vertices": len(rest), "triangles": len(triangles),
        "reference_normal_fold_triangle_ids": folds.tolist(),
        "collapsed_posed_triangle_ids": collapsed,
        "collapsed_average_affine_reference_triangle_ids": np.flatnonzero(reference_area == 0).tolist(),
        "nonpositive_vertex_blend_determinant_ids": np.flatnonzero(np.linalg.det(blends[:, :3, :3]) <= 0).tolist(),
        "maximum_edge_decomposition_error_world_units": edge_error,
        "maximum_edge_weight_change_term_world_units": float(np.max(weight_terms)),
        "surface_intersections": None if collapsed else inspect_intersections(points, triangles),
        "surface_intersections_unavailable_reason": "Collapsed posed faces prevent the complete nondegenerate-triangle query; no faces were dropped." if collapsed else None,
        "limits": "Raw GLB rest positions reskinned in f64. Fold winding is compared with the average affine transport of each rest face; it is not an intersection test or full spatial skin Jacobian. Exact surface predicates are reported separately. Soles, hardware, continuous motion, installed renderers and art approval are not established.",
    }


def diagnose_suit_pose(source, loaded_reference, bone_world):
    """Use one loaded kit's raw surface, palette and inverse binds.

    bone_world contains explicit world matrices in glTF column order, not
    model-local transforms, skin matrices or already-posed vertex arrays.
    The reference must name this source and its complete loaded suit indices.
    The caller remains responsible for the supplied pose's physical provenance.
    """
    require(
        isinstance(loaded_reference, dict)
        and Path(loaded_reference.get("actual_loaded_source_path", "")).resolve() == Path(source).resolve(),
        "pose reference must name the consumed source kit",
    )
    document, binary, node, fields, indices, names = read_suit(source)
    loaded = [m for m in loaded_reference.get("meshes", []) if m.get("mesh") == node["name"]]
    require(
        len(loaded) == 1 and loaded[0].get("source_indices") == indices.tolist(),
        "complete loaded suit topology must match the raw source",
    )
    require(isinstance(bone_world, dict) and all(name in bone_world for name in names), "complete named world bone palette required")
    frames = np.asarray([bone_world[name] for name in names], dtype=float)
    require(frames.shape == (len(names), 16) and np.isfinite(frames).all(), "finite column-order world bone matrices required")
    frames = frames.reshape(-1, 4, 4).transpose(0, 2, 1)
    skin = document["skins"][node["skin"]]
    binds = read_array(document, binary, skin["inverseBindMatrices"])
    require(binds.shape == (len(names), 16), "complete source inverse-bind palette required")
    binds = binds.reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
    require(
        np.allclose(frames[:, 3], [0, 0, 0, 1], rtol=0, atol=1e-12)
        and np.allclose(binds[:, 3], [0, 0, 0, 1], rtol=0, atol=1e-12),
        "affine world frames and source inverse binds required",
    )
    blends = np.einsum("nvab,nv->nab", (frames @ binds)[fields["JOINTS_0"]], fields["WEIGHTS_0"])
    return inspect_skin_deformation(fields["POSITION"], indices.reshape(-1, 3), blends)


def closest_triangle_barycentric(point, triangle):
    """Closest point on the actual source triangle in f64, including its edges."""
    point, triangle = np.asarray(point, dtype=float), np.asarray(triangle, dtype=float)
    require(
        point.shape == (3,)
        and triangle.shape == (3, 3)
        and np.isfinite(point).all()
        and np.isfinite(triangle).all(),
        "finite projection coordinates required",
    )
    a, b, c = triangle
    ab, ac = b - a, c - a
    require(
        np.linalg.norm(np.cross(ab, ac)) > 0,
        "nondegenerate projection triangle required",
    )
    ap = point - a
    d1, d2 = np.dot(ab, ap), np.dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return np.array([1.0, 0.0, 0.0])
    bp = point - b
    d3, d4 = np.dot(ab, bp), np.dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return np.array([0.0, 1.0, 0.0])
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1 / (d1 - d3)
        return np.array([1 - v, v, 0.0])
    cp = point - c
    d5, d6 = np.dot(ab, cp), np.dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return np.array([0.0, 0.0, 1.0])
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2 / (d2 - d6)
        return np.array([1 - w, 0.0, w])
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        return np.array([0.0, 1 - w, w])
    denominator = va + vb + vc
    require(denominator > 0, "resolved f64 face projection required")
    v, w = vb / denominator, vc / denominator
    return np.array([1 - v - w, v, w])


def extract_closed_surface(source, output):
    """Read the actual bind origins and raw surface; the rig stays outside Blender."""
    document, binary, node, fields, indices, names = read_suit(source)
    required = {"Root", "Hips", "Abdomen", "Torso", "Chest", "Neck", "Head"}
    for side in ("L", "R"):
        required.update(
            name + "." + side
            for name in (
                "UpperArm",
                "LowerArm",
                "Wrist",
                "UpperLeg",
                "LowerLeg",
                "Foot",
            )
        )
        required.update(
            f"{finger}{i}.{side}"
            for finger in ("Index", "Middle", "Ring", "Pinky", "Thumb")
            for i in (1, 2, 3)
        )
    require(required <= set(names), "known complete anatomical joint palette required")
    require(
        1.7 < np.ptp(fields["POSITION"][:, 1]) < 2,
        "original raw-meter scientist dimensions required",
    )
    skin = document["skins"][node["skin"]]
    binds = (
        read_array(document, binary, skin["inverseBindMatrices"])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    origins = {
        name: np.linalg.inv(bind.astype(float))[:3, 3].tolist()
        for name, bind in zip(names, binds)
    }
    hips, abdomen, chest, neck = [
        origins[name] for name in ("Hips", "Abdomen", "Chest", "Neck")
    ]
    profiles = [
        [hips[1] - 0.065, 0.133, 0.098, hips[2]],
        [hips[1] + 0.055, 0.192, 0.132, hips[2]],
        [abdomen[1] + 0.075, 0.155, 0.125, abdomen[2]],
        [chest[1] - 0.040, 0.215, 0.155, chest[2]],
        [chest[1] + 0.045, 0.200, 0.140, chest[2]],
        [neck[1] - 0.035, 0.075, 0.070, neck[2]],
    ]
    require(
        all(b[0] > a[0] for a, b in zip(profiles, profiles[1:])),
        "compatible upright anatomical bind origins required",
    )
    data = dict(
        source_asset=str(Path(source).resolve()),
        source_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),
        raw_position_units="meters",
        triangle_cap=len(indices) // 3,
        positions=fields["POSITION"].tolist(),
        triangles=indices.reshape(-1, 3).tolist(),
        raw_inverse_bind_joint_origins=origins,
        authored_torso_profiles=profiles,
    )
    with Path(output).open("x") as handle:
        json.dump(data, handle)


def project_source_fields(source, geometry, output):
    """Correct provisional UV/color coordinates on the same selected source faces."""
    _, _, _, fields, indices, _ = read_suit(source)
    data = json.loads(Path(geometry).read_text())
    require(
        data["source_sha256"] == hashlib.sha256(Path(source).read_bytes()).hexdigest(),
        "projection must use the original geometry source",
    )
    faces = np.asarray(data["source_triangles"])
    require(
        faces.shape == (len(data["positions"]),)
        and np.issubdtype(faces.dtype, np.integer)
        and np.all((faces >= 0) & (faces < len(indices) // 3)),
        "actual selected source triangles required",
    )
    original = fields["POSITION"][indices.reshape(-1, 3)[faces]]
    data["source_barycentrics"] = [
        closest_triangle_barycentric(point, triangle).tolist()
        for point, triangle in zip(data["positions"], original)
    ]
    data["projection_revision"] = (
        "f64 closest point on the same actual BVH-selected source triangle"
    )
    with Path(output).open("x") as handle:
        json.dump(data, handle)


def require_closed_embedded_surface(positions, triangles):
    """Reject open, folded or nonlocal-touching static candidate surfaces."""
    area = np.linalg.norm(
        np.cross(
            positions[triangles[:, 1]] - positions[triangles[:, 0]],
            positions[triangles[:, 2]] - positions[triangles[:, 0]],
        ),
        axis=1,
    )
    require(np.all(area > 0), "nondegenerate rest triangles required")
    edges, links = {}, [dict() for _ in positions]
    for face in triangles:
        for a, b in zip(face, np.roll(face, -1)):
            edges.setdefault(tuple(sorted((int(a), int(b)))), []).append(
                1 if a < b else -1
            )
        for vertex, a, b in [
            (face[0], face[1], face[2]),
            (face[1], face[2], face[0]),
            (face[2], face[0], face[1]),
        ]:
            links[vertex].setdefault(int(a), []).append(int(b))
            links[vertex].setdefault(int(b), []).append(int(a))
    require(
        all(len(values) == 2 and sum(values) == 0 for values in edges.values()),
        "closed consistently oriented two-face edges required",
    )
    for neighbors in links:
        seen, pending = set(), [next(iter(neighbors))] if neighbors else []
        while pending:
            vertex = pending.pop()
            if vertex not in seen:
                seen.add(vertex)
                pending.extend(neighbors[vertex])
        require(
            bool(neighbors)
            and len(seen) == len(neighbors)
            and all(len(values) == 2 for values in neighbors.values()),
            "connected circular vertex links required",
        )
    reached, pending = set(), [0]
    while pending:
        vertex = pending.pop()
        if vertex not in reached:
            reached.add(vertex)
            pending.extend(links[vertex])
    require(len(reached) == len(positions), "one closed connected body required")
    embedded = inspect_intersections(positions, triangles)
    require(
        not embedded["coplanar_positive_area_overlap_pair_ids"]
        and not embedded["unexpected_contact_pair_ids"],
        "rest surface must have no interior overlap or nonlocal contact",
    )
    return embedded


def apply_closed_surface(source, geometry, output, max_source_deviation_m):
    require(not Path(output).exists(), "output already exists")
    require(
        np.isfinite(max_source_deviation_m) and 0 < max_source_deviation_m <= 0.25,
        "explicit bounded raw-meter silhouette limit required",
    )
    document, raw, node, fields, original_indices, names = read_suit(source)
    data = json.loads(Path(geometry).read_text())
    require(
        data["source_sha256"] == hashlib.sha256(Path(source).read_bytes()).hexdigest(),
        "authored geometry must match the actual original GLB",
    )
    require(
        data["raw_position_units"] == "meters"
        and data["algorithm"] == "authored closed garment Exact Boolean union",
        "explicit closed anatomical garment geometry required",
    )
    positions = np.asarray(data["positions"], dtype="<f4")
    normals = np.asarray(data["normals"], dtype=float)
    triangles = np.asarray(data["triangles"])
    projection = np.asarray(data["source_triangles"])
    bary = np.asarray(data["source_barycentrics"], dtype=float)
    require(
        positions.ndim == 2
        and positions.shape[1] == 3
        and len(positions) > 0
        and normals.shape == positions.shape
        and np.isfinite(positions).all()
        and np.isfinite(normals).all(),
        "finite complete new geometry required",
    )
    require(
        triangles.ndim == 2
        and triangles.shape[1] == 3
        and np.issubdtype(triangles.dtype, np.integer)
        and 0 < len(triangles) <= len(original_indices) // 3
        and np.all((triangles >= 0) & (triangles < len(positions))),
        "valid new topology within the original triangle cap required",
    )
    embedded = require_closed_embedded_surface(positions, triangles)
    require(
        projection.shape == (len(positions),)
        and np.issubdtype(projection.dtype, np.integer)
        and np.all((projection >= 0) & (projection < len(original_indices) // 3))
        and bary.shape == (len(positions), 3)
        and np.isfinite(bary).all()
        and np.all(bary >= -1e-5)
        and np.allclose(bary.sum(1), 1, rtol=0, atol=1e-5),
        "valid source UV/color projection required",
    )
    bary = np.maximum(bary, 0)
    bary /= bary.sum(1)[:, None]
    old_ids = original_indices.reshape(-1, 3)[projection]
    projected = np.einsum("nv,nvk->nk", bary, fields["POSITION"][old_ids])
    deviation = np.linalg.norm(positions - projected, axis=1)
    require(
        np.all(deviation <= max_source_deviation_m),
        "authored morphology exceeds the declared silhouette bound",
    )
    length = np.linalg.norm(normals, axis=1)
    require(np.all(length > 1e-8), "nonzero authored normals required")
    weights = np.zeros((len(positions), 4), dtype="<f4")
    joints = np.zeros((len(positions), 4), dtype="<u2")
    palette = data["anatomical_skin_fields"]
    require(len(palette) == len(positions), "one anatomical field per vertex required")
    for i, values in enumerate(palette):
        require(
            0 < len(values) <= 4 and set(values) <= set(names),
            "known anatomical joints without four-influence truncation required",
        )
        ordered = sorted(values, key=names.index)
        amounts = np.asarray([values[name] for name in ordered], dtype=float)
        require(
            np.isfinite(amounts).all()
            and np.all(amounts > 0)
            and abs(amounts.sum() - 1) <= 1e-10,
            "normalized positive anatomical fields required",
        )
        joints[i, : len(values)] = [names.index(name) for name in ordered]
        weights[i, : len(values)] = amounts
    require(
        np.allclose(weights.sum(1), 1, rtol=0, atol=3e-7),
        "f32 skin quantization must preserve normalized fields",
    )
    revised = {
        "POSITION": positions,
        "NORMAL": (normals / length[:, None]).astype("<f4"),
        "JOINTS_0": joints,
        "WEIGHTS_0": weights,
    }
    for name in ("TEXCOORD_0", "COLOR_0"):
        revised[name] = np.einsum("nv,nvk->nk", bary, fields[name][old_ids]).astype(
            "<f4"
        )
    result, binary = copy.deepcopy(document), bytearray(raw)

    def append(value, target=34962):
        value = np.ascontiguousarray(value)
        binary.extend(b"\0" * (-len(binary) % 4))
        start = len(binary)
        binary.extend(value.tobytes())
        view = len(result["bufferViews"])
        result["bufferViews"].append(
            dict(buffer=0, byteOffset=start, byteLength=value.nbytes, target=target)
        )
        index = len(result["accessors"])
        accessor = dict(
            bufferView=view,
            componentType={"f": 5126, "u": 5123 if value.dtype.itemsize == 2 else 5125}[
                value.dtype.kind
            ],
            type={1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4"}[value.shape[1]],
            count=len(value),
        )
        if value.shape[1] == 3:
            accessor.update(min=value.min(0).tolist(), max=value.max(0).tolist())
        result["accessors"].append(accessor)
        return index

    part = result["meshes"][node["mesh"]]["primitives"][0]
    part["attributes"] = {name: append(value) for name, value in revised.items()}
    part["indices"] = append(triangles.reshape(-1, 1).astype("<u4"), 34963)
    result["buffers"][0]["byteLength"] = len(binary)
    with Path(output).open("xb") as handle:
        handle.write(pack_glb(result, bytes(binary)))
    return {
        "vertices": len(positions),
        "triangles": len(triangles),
        "candidate_to_source_max_distance_raw_m": float(deviation.max()),
        "source_to_candidate_max_distance_raw_m": data[
            "source_to_candidate_max_distance_m"
        ],
        "maximum_anatomical_influences": max(map(len, palette)),
        "discarded_four_influence_mass": 0,
        "rest_surface_pair_predicates": "exact binary-coordinate triangles including coplanar overlap and nonlocal contact",
        "rest_surface_contact_pairs": len(embedded["unexpected_contact_pair_ids"]),
        "limits": "New optional morphology and topology. Appended suit surface only; original rig, clips and attachments retained. UV/color are provisional. Actual decoder, posed body, soles, tool, rack and art need independent checks.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    extract = commands.add_parser("extract")
    extract.add_argument("source", type=Path)
    extract.add_argument("output", type=Path)
    for name in ("project", "apply"):
        command = commands.add_parser(name)
        command.add_argument("source", type=Path)
        command.add_argument("geometry", type=Path)
        command.add_argument("output", type=Path)
        if name == "apply":
            command.add_argument("--max-source-deviation-m", type=float, required=True)
    args = parser.parse_args()
    if args.command == "extract":
        extract_closed_surface(args.source, args.output)
    elif args.command == "project":
        project_source_fields(args.source, args.geometry, args.output)
    else:
        print(
            json.dumps(
                apply_closed_surface(
                    args.source, args.geometry, args.output, args.max_source_deviation_m
                )
            )
        )
