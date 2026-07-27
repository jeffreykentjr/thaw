#!/usr/bin/env python3
"""Losslessly package a complete factorial batch for source control."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BATCH = ROOT / "rebuttal" / "runs" / "factorial_v1"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_batch_artifact(path_value: str, batch: Path) -> Path:
    """Rebind a persisted absolute path to the supplied batch directory."""
    path = Path(path_value)
    matching = [
        index for index, part in enumerate(path.parts) if part == batch.name
    ]
    if matching:
        candidate = batch.joinpath(*path.parts[matching[-1] + 1 :])
    elif path.is_absolute():
        raise RuntimeError(
            f"absolute artifact path lacks batch anchor {batch.name}: {path}"
        )
    else:
        candidate = batch / path
    resolved = candidate.resolve()
    if not resolved.is_relative_to(batch.resolve()):
        raise RuntimeError(f"artifact escapes batch root: {path}")
    return resolved


def write_text_atomic(path: Path, payload: str) -> None:
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, prefix=f".{path.name}.", delete=False
    ) as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
        temporary = Path(handle.name)
    temporary.replace(path)


def write_json(path: Path, value: object) -> None:
    write_text_atomic(
        path, json.dumps(value, indent=2, sort_keys=True) + "\n"
    )


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text())
    if not isinstance(value, dict):
        raise RuntimeError(f"expected JSON object: {path}")
    return value


def compress_verified(path: Path, expected_hash: str) -> tuple[Path, str]:
    if sha256(path) != expected_hash:
        raise RuntimeError(f"uncompressed hash mismatch: {path}")
    compressed = Path(f"{path}.gz")
    payload = path.read_bytes()
    compressed_payload = gzip.compress(payload, compresslevel=9, mtime=0)
    with tempfile.NamedTemporaryFile(
        "wb",
        dir=compressed.parent,
        prefix=f".{compressed.name}.",
        delete=False,
    ) as handle:
        handle.write(compressed_payload)
        handle.flush()
        os.fsync(handle.fileno())
        temporary = Path(handle.name)
    temporary.replace(compressed)
    if gzip.decompress(compressed.read_bytes()) != payload:
        raise RuntimeError(f"gzip round-trip mismatch: {path}")
    return compressed, sha256(compressed)


def package(batch: Path) -> dict:
    batch = batch.resolve()
    manifest_path = batch / "manifest.json"
    summary_path = batch / "summary.jsonl"
    manifest = read_json(manifest_path)
    if (
        manifest.get("batch_id") != "factorial-v1"
        or manifest.get("status") != "complete"
        or manifest.get("valid_observation_count") != 480
    ):
        raise RuntimeError("factorial batch is not complete")
    rows = [
        json.loads(line)
        for line in summary_path.read_text().splitlines()
        if line.strip()
    ]
    if len(rows) != 480:
        raise RuntimeError(f"expected 480 attempts, found {len(rows)}")

    updated_rows = []
    originals = []
    for row in rows:
        updated = dict(row)
        updated["paths"] = dict(row["paths"])
        updated["artifact_sha256"] = dict(row["artifact_sha256"])
        updated["artifact_uncompressed_sha256"] = dict(
            row["artifact_sha256"]
        )
        updated["artifact_encoding"] = {}
        for name in ("actions", "log"):
            original = Path(row["paths"][name])
            compressed, compressed_hash = compress_verified(
                original, row["artifact_sha256"][name]
            )
            originals.append(original)
            updated["paths"][name] = str(compressed)
            updated["artifact_sha256"][name] = compressed_hash
            updated["artifact_encoding"][name] = "gzip"
        updated_rows.append(updated)

    by_key = {
        (row["condition_id"], row["seed"], row["attempt"]): row
        for row in updated_rows
    }
    if len(by_key) != 480:
        raise RuntimeError("duplicate packaged attempt identity")
    for key, row in by_key.items():
        condition, seed, attempt = key
        journal = (
            batch
            / "attempts"
            / f"{condition}_seed-{seed}_attempt-{attempt}.json"
        )
        prior = read_json(journal)
        if prior["run_id"] != row["run_id"]:
            raise RuntimeError(f"journal identity mismatch: {journal}")
        write_json(journal, row)

    write_text_atomic(
        summary_path,
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in updated_rows),
    )
    manifest["packaging"] = {
        "encoding": "gzip",
        "packaged_attempt_count": 480,
        "uncompressed_hash_field": "artifact_uncompressed_sha256",
        "packager": str(Path(__file__).resolve().relative_to(ROOT)),
    }
    write_json(manifest_path, manifest)

    for row in updated_rows:
        for name in ("actions", "log"):
            compressed = Path(row["paths"][name])
            if sha256(compressed) != row["artifact_sha256"][name]:
                raise RuntimeError(f"compressed hash mismatch: {compressed}")
            payload_hash = hashlib.sha256(
                gzip.decompress(compressed.read_bytes())
            ).hexdigest()
            if payload_hash != row["artifact_uncompressed_sha256"][name]:
                raise RuntimeError(f"round-trip hash mismatch: {compressed}")
    for original in originals:
        original.unlink()
    return manifest["packaging"]


def verify_packaged(batch: Path) -> dict:
    batch = batch.resolve()
    manifest = read_json(batch / "manifest.json")
    packaging = manifest.get("packaging")
    if (
        manifest.get("status") != "complete"
        or manifest.get("valid_observation_count") != 480
        or not isinstance(packaging, dict)
        or packaging.get("encoding") != "gzip"
    ):
        raise RuntimeError("factorial batch is not packaged and complete")
    rows = [
        json.loads(line)
        for line in (batch / "summary.jsonl").read_text().splitlines()
        if line.strip()
    ]
    if len(rows) != 480:
        raise RuntimeError(f"expected 480 packaged attempts, found {len(rows)}")
    checked = 0
    for row in rows:
        journal = (
            batch
            / "attempts"
            / (
                f"{row['condition_id']}_seed-{row['seed']}_"
                f"attempt-{row['attempt']}.json"
            )
        )
        if read_json(journal) != row:
            raise RuntimeError(f"journal/summary mismatch: {journal}")
        for name in ("actions", "log"):
            path = resolve_batch_artifact(row["paths"][name], batch)
            if path.suffix != ".gz" or row["artifact_encoding"][name] != "gzip":
                raise RuntimeError(f"invalid packaged path: {path}")
            if sha256(path) != row["artifact_sha256"][name]:
                raise RuntimeError(f"compressed hash mismatch: {path}")
            uncompressed = hashlib.sha256(
                gzip.decompress(path.read_bytes())
            ).hexdigest()
            if uncompressed != row["artifact_uncompressed_sha256"][name]:
                raise RuntimeError(f"uncompressed hash mismatch: {path}")
            checked += 1
    analysis = batch / "analysis.json"
    if sha256(analysis) != manifest["analysis_sha256"]:
        raise RuntimeError("factorial analysis hash mismatch")
    return {"attempts": len(rows), "artifacts": checked}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=Path, default=DEFAULT_BATCH)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = (
        verify_packaged(args.batch)
        if args.verify
        else package(args.batch)
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
