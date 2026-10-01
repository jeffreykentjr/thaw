#!/usr/bin/env python3
"""Copy a verified free R6 manifest and its artifacts into a portable bundle.

The bundle verifies bytes and references after relocation. It does not replay
the simulator or turn a development result into a benchmark result.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import run_manifest

SCHEMA_VERSION = 1
MANIFEST_NAME = "run_manifest.json"
INDEX_NAME = "bundle.json"


class BundleError(ValueError):
    """A bundle is incomplete, changed, or outside this provisional scope."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BundleError(message)


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _digest(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def _references(value: object):
    if isinstance(value, dict):
        if set(value) == {"path", "sha256"}:
            yield value
        else:
            for child in value.values():
                yield from _references(child)
    elif isinstance(value, list):
        for child in value:
            yield from _references(child)


def _reference_counts(manifest: dict) -> Counter[str]:
    counts: Counter[str] = Counter()
    for reference in _references(manifest):
        digest = reference["sha256"]
        _require(isinstance(reference["path"], str) and bool(reference["path"]),
                 "manifest artifact path is invalid")
        run_manifest._hash(digest, "manifest artifact")
        counts[digest] += 1
    _require(bool(counts), "manifest has no pinned artifacts")
    return counts


def _manifest(data: object) -> dict:
    _require(isinstance(data, dict) and type(data.get("schema_version")) is int
             and data["schema_version"] == run_manifest.SCHEMA_VERSION,
             "unsupported run manifest schema")
    _require(data.get("status") == "provisional_development_only_unadmitted",
             "bundle only accepts an unadmitted development manifest")
    _require(set(data) == {"schema_version", "status", "source_report", "protocol",
                            "binary", "runtime", "controller_sources", "entries",
                            "manifest_sha256"}, "run manifest shape differs")
    digest = run_manifest._hash(data["manifest_sha256"], "run manifest")
    _require(digest == run_manifest._digest({key: value for key, value in data.items()
                                             if key != "manifest_sha256"}),
             "run manifest digest mismatch")
    _reference_counts(data)
    return data


def _source_path(reference: dict, root: Path) -> Path:
    raw = Path(reference["path"])
    return (raw if raw.is_absolute() else root / raw).resolve()


def create(manifest_path: Path, out_dir: Path, root: Path) -> dict:
    """Verify the local R6 derivation, then atomically copy its byte graph."""
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    out_dir = out_dir.resolve()
    _require(not out_dir.exists(), f"bundle output already exists: {out_dir}")
    _require(out_dir.parent.is_dir(), "bundle output parent does not exist")
    data = _manifest(run_manifest.verify(manifest_path, root))
    counts = _reference_counts(data)
    stage = Path(tempfile.mkdtemp(prefix=f".{out_dir.name}.", dir=out_dir.parent))
    try:
        (stage / "artifacts").mkdir()
        manifest_bytes = manifest_path.read_bytes()
        (stage / MANIFEST_NAME).write_bytes(manifest_bytes)
        rows: dict[str, dict] = {}
        for reference in _references(data):
            digest = reference["sha256"]
            if digest in rows:
                continue
            source = _source_path(reference, root)
            _require(source.is_file() and _sha(source) == digest,
                     f"source artifact changed: {reference['path']}")
            copied = stage / "artifacts" / digest
            shutil.copy2(source, copied)
            _require(_sha(copied) == digest, f"copied artifact changed: {digest}")
            rows[digest] = {"sha256": digest, "size_bytes": copied.stat().st_size,
                            "references": counts[digest]}
        index = {"schema_version": SCHEMA_VERSION,
                 "status": "portable_development_evidence_only",
                 "run_manifest_sha256": _sha(stage / MANIFEST_NAME),
                 "artifacts": [rows[key] for key in sorted(rows)]}
        index["bundle_sha256"] = _digest(index)
        (stage / INDEX_NAME).write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")
        verify(stage)
        # Check source files a final time before publishing the copied bundle.
        run_manifest.verify(manifest_path, root)
        stage.rename(out_dir)
        return index
    except BaseException:
        shutil.rmtree(stage)
        raise


def verify(bundle_dir: Path) -> dict:
    """Verify the copied byte graph without accessing original absolute paths."""
    bundle_dir = bundle_dir.resolve()
    index_path, manifest_path = bundle_dir / INDEX_NAME, bundle_dir / MANIFEST_NAME
    _require(index_path.is_file() and not index_path.is_symlink()
             and manifest_path.is_file() and not manifest_path.is_symlink(),
             "bundle index or run manifest is missing or linked")
    index = json.loads(index_path.read_text())
    _require(isinstance(index, dict) and type(index.get("schema_version")) is int
             and index["schema_version"] == SCHEMA_VERSION,
             "unsupported bundle schema")
    _require(set(index) == {"schema_version", "status", "run_manifest_sha256",
                            "artifacts", "bundle_sha256"}
             and index["status"] == "portable_development_evidence_only",
             "bundle index shape or status differs")
    _require(run_manifest._hash(index["bundle_sha256"], "bundle") ==
             _digest({key: value for key, value in index.items()
                      if key != "bundle_sha256"}), "bundle digest mismatch")
    _require(_sha(manifest_path) == run_manifest._hash(
        index["run_manifest_sha256"], "bundle run manifest"),
        "bundle run manifest hash mismatch")
    manifest = _manifest(json.loads(manifest_path.read_text()))
    counts = _reference_counts(manifest)
    rows = index["artifacts"]
    _require(isinstance(rows, list) and len(rows) == len(counts),
             "bundle artifact inventory differs")
    artifact_dir = bundle_dir / "artifacts"
    _require(artifact_dir.is_dir() and not artifact_dir.is_symlink(),
             "bundle artifact directory is missing or linked")
    _require([row.get("sha256") for row in rows if isinstance(row, dict)] == sorted(counts),
             "bundle artifact order or digest set differs")
    _require({path.name for path in artifact_dir.iterdir()} == set(counts),
             "bundle artifact files differ from inventory")
    for row in rows:
        _require(isinstance(row, dict) and set(row) ==
                 {"sha256", "size_bytes", "references"},
                 "bundle artifact row shape differs")
        digest = run_manifest._hash(row["sha256"], "bundle artifact")
        path = artifact_dir / digest
        _require(path.is_file() and not path.is_symlink(),
                 f"bundle artifact missing or linked: {digest}")
        _require(type(row["size_bytes"]) is int and row["size_bytes"] == path.stat().st_size
                 and type(row["references"]) is int
                 and row["references"] == counts[digest],
                 f"bundle artifact metadata differs: {digest}")
        _require(_sha(path) == digest, f"bundle artifact hash mismatch: {digest}")
    return index


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--manifest", type=Path, help="verified local R6 manifest")
    parser.add_argument("--out-dir", type=Path, help="new bundle directory")
    parser.add_argument("--verify", type=Path, help="existing bundle directory")
    parser.add_argument("--repo-root", type=Path,
                        default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    try:
        if args.verify is not None:
            _require(args.manifest is None and args.out_dir is None,
                     "--verify cannot be combined with creation arguments")
            index = verify(args.verify)
        else:
            _require(args.manifest is not None and args.out_dir is not None,
                     "--manifest and --out-dir are required")
            index = create(args.manifest, args.out_dir, args.repo_root)
        print(json.dumps({"status": index["status"],
                          "bundle_sha256": index["bundle_sha256"],
                          "artifacts": len(index["artifacts"])}))
    except (BundleError, run_manifest.ManifestError, OSError, ValueError,
            TypeError, KeyError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
