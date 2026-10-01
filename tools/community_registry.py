#!/usr/bin/env python3
"""Validate versioned community scenario entries and their certification edge."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.certify import CertificationError  # noqa: E402
from tools.scenario_manifest import ScenarioError, resolve  # noqa: E402

SCHEMA_VERSION = 1
FIELDS = {"id", "kind", "path", "sha256", "certification_card",
          "card_sha256", "review_owner", "status"}
ID_PATTERN = re.compile(r"[a-z][a-z0-9_]*\Z")
SHA_PATTERN = re.compile(r"[0-9a-f]{64}\Z")
OWNER_PATTERN = re.compile(r"@[A-Za-z0-9-]+\Z")


class RegistryError(ValueError):
    """A registry entry cannot pass the current contributor gate."""


def _pinned_path(root: Path, value: object, digest: object, prefix: str) -> Path:
    if not isinstance(value, str) or not value.startswith(prefix) or \
            not SHA_PATTERN.fullmatch(digest if isinstance(digest, str) else ""):
        raise RegistryError(f"{prefix} needs a repository path and SHA-256")
    relative = Path(value)
    path = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or \
            not path.is_relative_to((root / prefix).resolve()) or not path.is_file():
        raise RegistryError(f"unsafe or missing registry path: {value}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise RegistryError(f"registry hash differs: {value}")
    return path


def validate(path: Path, *, root: Path = ROOT) -> dict:
    """Check every entry against pinned files and the K1/K4 admission path."""
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or set(data) != {"schema_version", "entries"} \
            or type(data["schema_version"]) is not int \
            or data["schema_version"] != SCHEMA_VERSION \
            or not isinstance(data["entries"], list) or not data["entries"]:
        raise RegistryError("unsupported community registry schema")
    seen = set()
    reports = []
    for entry in data["entries"]:
        if not isinstance(entry, dict) or set(entry) != FIELDS:
            raise RegistryError("community entry fields differ from schema v1")
        entry_id = entry["id"]
        if not isinstance(entry_id, str) or not ID_PATTERN.fullmatch(entry_id) \
                or entry_id in seen:
            raise RegistryError(f"invalid or duplicate community id: {entry_id}")
        seen.add(entry_id)
        if entry["kind"] != "scenario":
            raise RegistryError("registry v1 supports scenario entries only")
        if not isinstance(entry["review_owner"], str) or \
                not OWNER_PATTERN.fullmatch(entry["review_owner"]):
            raise RegistryError(f"{entry_id} needs a named GitHub review owner")
        if entry["status"] not in ("development", "benchmark"):
            raise RegistryError(f"{entry_id} has unknown admission status")
        manifest = _pinned_path(root, entry["path"], entry["sha256"], "scenarios/")
        card = _pinned_path(root, entry["certification_card"],
                            entry["card_sha256"], "docs/reboot/certification/")
        result = resolve(manifest, root=root, allow_unadmitted_dev=True)
        if result["id"] != entry_id or result["card_status"] != "matched" or \
                result["sources"]["certification_card"]["path"] != str(card.relative_to(root)):
            raise RegistryError(f"{entry_id} does not resolve to its pinned card")
        if entry["status"] == "benchmark" and not result["benchmark_admitted"]:
            raise RegistryError(f"{entry_id} cannot claim benchmark admission")
        reports.append({"id": entry_id, "status": entry["status"],
                        "benchmark_admitted": result["benchmark_admitted"],
                        "scenario_sha256": result["scenario_sha256"],
                        "review_owner": entry["review_owner"]})
    return {"schema_version": SCHEMA_VERSION, "entries": reports,
            "registry_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", nargs="?", type=Path,
                        default=ROOT / "docs/reboot/community_registry_v1.json")
    args = parser.parse_args(argv)
    try:
        report = validate(args.registry)
    except (RegistryError, ScenarioError, CertificationError, OSError,
            json.JSONDecodeError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"status": "passed", **report}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
