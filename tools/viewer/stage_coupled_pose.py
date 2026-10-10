"""Stage an original calibration and one optional recorded body phase fixture."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np

from author_closed_suit import read_array, read_suit, require
from check_closed_body import preserved_rig


def loaded_primitive_name(document, node):
    """Match Bevy's mesh/material primitive Name, rather than its parent node."""
    mesh_index = node["mesh"]
    mesh = document["meshes"][mesh_index]
    require(len(mesh["primitives"]) == 1, "one actual body primitive required")
    material_index = mesh["primitives"][0].get("material")
    mesh_name = mesh.get("name", "Mesh")
    material = document["materials"][material_index] if material_index is not None else {}
    return mesh_name + "." + material["name"] if "name" in material else mesh_name


def check_reference(source, reference):
    """Refuse a reference from another owner, kit, topology or skin palette."""
    document, binary, node, fields, indices, names = read_suit(source)
    require(reference.get("tick") == 270, "actual work tick 270 reference required")
    require(len(reference.get("primary", [])) == 1 and reference.get("station"),
            "complete primary and station reference required")
    selected = [m for m in reference.get("crew", [])
                if m.get("owner") == 0 and
                m.get("name") == loaded_primitive_name(document, node)]
    require(len(selected) == 1, "one actual owner0 source body primitive required")
    body = selected[0]
    skin = body.get("skin", {})
    for actual, expected, label in (
        (body.get("positions"), fields["POSITION"], "positions"),
        (body.get("indices"), indices, "indices"),
        (skin.get("joint_indices"), fields["JOINTS_0"], "joint slots"),
        (skin.get("joint_weights"), fields["WEIGHTS_0"], "weights"),
        (skin.get("inverse_bindposes"), read_array(document, binary,
             document["skins"][node["skin"]]["inverseBindMatrices"]), "inverse binds"),
    ):
        values = np.asarray(actual)
        require(values.shape == expected.shape, f"actual source reference {label} mismatch")
        if np.issubdtype(expected.dtype, np.integer):
            require(np.issubdtype(values.dtype, np.integer), f"actual reference {label} must be integer")
            require(not any(isinstance(value, (bool, np.bool_))
                            for value in np.asarray(actual, dtype=object).flat),
                    f"actual reference {label} must be integer")
            bounds = np.iinfo(expected.dtype)
            require((values >= bounds.min).all() and (values <= bounds.max).all(),
                    f"actual reference {label} outside source integer range")
        require(np.issubdtype(values.dtype, np.number) and np.isfinite(values).all(),
                f"actual reference {label} must be finite")
        # Integer identity must be checked before a narrowing cast can wrap.
        if not np.issubdtype(expected.dtype, np.integer):
            values = values.astype(expected.dtype)
        require(np.array_equal(values, expected),
                f"actual source reference {label} mismatch")
    joints = skin.get("joints", [])
    require([j.get("name") for j in joints] == names, "actual complete palette names/order required")
    for transform in [body.get("world_transform"), *[j.get("world_transform") for j in joints]]:
        matrix = np.asarray(transform, dtype=float)
        require(matrix.shape == (16,) and np.isfinite(matrix).all(),
                "complete finite column-major actual world matrices required")
        require(np.array_equal(matrix[[3, 7, 11, 15]], [0, 0, 0, 1]),
                "actual affine column-major world matrix required")
    return {"owner": 0, "vertices": len(fields["POSITION"]),
            "triangles": len(indices) // 3, "actual_palette_count": len(names)}


def phase_grid(first=180, last=358, step=15):
    require(isinstance(first, int) and isinstance(last, int) and isinstance(step, int)
            and 0 <= first < last and step > 0, "finite increasing source tick interval required")
    result = sorted(set([*range(first, last + 1, step), last, 240, 270]))
    require(len(result) <= 24 and all(first <= t <= last for t in result),
            "at most 24 complete source-clock phases within admitted interval required")
    return result


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def stage(root, source, candidate, record, pack_path, reference_path, out):
    root, source, candidate, record, pack_path, reference_path, out = [
        Path(p).resolve() for p in (root, source, candidate, record, pack_path, reference_path, out)]
    require(not out.exists(), "fresh stage directory required")
    require(source.read_bytes() == (root / "thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb").read_bytes(),
            "actual current bundled source body required")
    preservation = preserved_rig(source, candidate)
    require(source.read_bytes() != candidate.read_bytes(), "one different optional body required")
    candidate_fields = read_suit(candidate)
    require(len(candidate_fields[4]) // 3 <= 8000, "optional body must fit the admitted 8,000-face cap")
    require(reference_path.stat().st_size <= 64 * 1024 * 1024,
            "complete captured reference capped at 64 MiB")
    reference = json.loads(reference_path.read_text())
    control = check_reference(source, reference)
    pack = json.loads(pack_path.read_text())
    require(pack.get("version") == 1 and pack.get("station_layout", {}).get("scene") ==
            "mesh/station-front-console-six.glb#Scene0" and
            pack["station_layout"].get("scale") == 1,
            "actual six-console source layout at scale 1 required")
    asset_root = Path(pack.get("root", "assets"))
    require(not asset_root.is_absolute() and ".." not in asset_root.parts,
            "literal relative source pack root required")
    station = pack_path.parent / asset_root / "mesh/station-front-console-six.glb"
    require(station.read_bytes() == (root / "tools/viewer/spacious_station/candidate/assets/mesh/station-front-console-six.glb").read_bytes(),
            "actual current six-console source bytes required")
    clips = root / "thaw-viewer/assets/mesh/thaw_scientist_clips.glb"
    inputs = {str(p): digest(p) for p in (source, candidate, record, pack_path, reference_path, station, clips)}
    require(not pack.get("contact_sounds") and not pack.get("action_sounds")
            and not pack.get("resources") and not pack.get("fauna") and not pack.get("structures"),
            "bounded fixture admits the standalone station pack only")
    out.mkdir()
    (out / "assets/mesh").mkdir(parents=True)
    shutil.copyfile(station, out / "assets/mesh/station-front-console-six.glb")
    pack["root"] = "assets"
    pack["station_layout"]["foundation"] = True
    (out / "pack.json").write_text(json.dumps(pack, indent=2) + "\n")
    for mode, body, ticks in (("original", source, [270]), ("candidate", candidate, phase_grid())):
        override = out / f"override-{mode}"
        (override / "mesh").mkdir(parents=True)
        shutil.copyfile(body, override / "mesh/thaw_scientist_surveyor.glb")
        data = {"mode": mode, "record": str(record), "pack": str(out / "pack.json"),
                "override_root": str(override), "reference": str(reference_path),
                "calibration": str(out / "runtime-original/original-calibration.json") if mode == "candidate" else None,
                "output": str(out / f"runtime-{mode}"), "ticks": ticks}
        (out / f"{mode}-input.json").write_text(json.dumps(data, indent=2) + "\n")
    report = {"prepared_only": True, "reference_control": control, "preservation": preservation,
              "inputs": inputs, "limits": "No native load/query/render or repeated raw embedding query. Actual original calibration must pass before candidate phases; separate finite execution admission required."}
    (out / "preparation.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "source", "candidate", "record", "pack", "reference", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(stage(args.root, args.source, args.candidate, args.record,
                           args.pack, args.reference, args.out), indent=2))


if __name__ == "__main__":
    main()
