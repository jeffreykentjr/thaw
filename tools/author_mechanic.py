#!/usr/bin/env python3
"""Validate a mechanic authoring descriptor against the current K2/K3/K1 path."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.certify import CertificationError, certify, load_card  # noqa: E402

REQUIRED_FIELDS = {"schema_version", "mechanic_id", "content_registry"}
OPTIONAL_FIELDS = {"event_id", "condition_id", "certification_card"}


class AuthoringError(ValueError):
    """The descriptor or a linked contract cannot be validated."""


def _source_path(value: str, label: str) -> Path:
    if not isinstance(value, str) or not value:
        raise AuthoringError(f"{label} needs a repository-relative path")
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise AuthoringError(f"{label} is missing or outside the repository: {value}")
    return path


def load_descriptor(path: Path) -> dict:
    data = json.loads(path.read_text())
    if (not isinstance(data, dict) or not REQUIRED_FIELDS <= set(data)
            or set(data) - REQUIRED_FIELDS - OPTIONAL_FIELDS):
        raise AuthoringError("descriptor needs exactly the required fields and optional links: "
                             + ", ".join(sorted(REQUIRED_FIELDS | OPTIONAL_FIELDS)))
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise AuthoringError("descriptor schema_version must be 1")
    for key in ("mechanic_id", "event_id", "condition_id"):
        if key in data and (not isinstance(data[key], str) or not data[key]):
            raise AuthoringError(f"descriptor {key} needs a nonempty string")
    if "condition_id" in data and "event_id" not in data:
        raise AuthoringError("descriptor condition_id requires event_id")
    return data


def _registry_links(data: dict, registry_path: Path) -> None:
    registry = tomllib.loads(registry_path.read_text())
    if "event_id" in data:
        events = [event for event in registry.get("events", [])
                  if event.get("id") == data["event_id"]]
        if len(events) != 1:
            raise AuthoringError(f"content event {data['event_id']!r} is missing or duplicated")
        if events[0].get("mechanic") != data["mechanic_id"]:
            raise AuthoringError(f"content event {data['event_id']!r} does not link to "
                                 f"mechanic {data['mechanic_id']!r}")
    if "condition_id" in data:
        conditions = [condition for condition in registry.get("conditions", [])
                      if condition.get("id") == data["condition_id"]]
        if len(conditions) != 1:
            raise AuthoringError(f"content condition {data['condition_id']!r} is missing or duplicated")
        if conditions[0].get("requires_event") != data["event_id"]:
            raise AuthoringError(f"content condition {data['condition_id']!r} does not require "
                                 f"event {data['event_id']!r}")


def validate(path: Path, binary: Path, *, archived_only: bool = False) -> dict:
    data = load_descriptor(path)
    registry_path = _source_path(data["content_registry"], "content_registry")
    card_path = (_source_path(data["certification_card"], "certification_card")
                 if "certification_card" in data else None)
    if not binary.is_file():
        raise AuthoringError(f"sim binary is missing: {binary}")
    binary = binary.resolve()
    check = subprocess.run([str(binary), "--check-content-registry", str(registry_path)],
                           cwd=ROOT, text=True, capture_output=True, timeout=30,
                           check=False)
    if check.returncode:
        raise AuthoringError("K3 registry rejected candidate: " + check.stderr.strip())
    summary = json.loads(check.stdout)
    if summary.get("schema_version") != 1:
        raise AuthoringError("K3 registry summary has an unsupported version")
    if data["mechanic_id"] not in summary.get("compiled_mechanics", []):
        raise AuthoringError(f"mechanic {data['mechanic_id']!r} has no compiled K2 declaration")
    _registry_links(data, registry_path)
    certified = None
    if card_path is not None:
        card = load_card(card_path)
        if card["mechanic_id"] != data["mechanic_id"]:
            raise AuthoringError("K1 card mechanic_id differs from descriptor")
        if not card["id"]:
            raise AuthoringError("K1 card needs a certification id")
        certified = certify(card, sim_binary=None if archived_only else binary)
    return {
        "schema_version": 1,
        "status": "validated",
        "mechanic_id": data["mechanic_id"],
        "event_id": data.get("event_id"),
        "condition_id": data.get("condition_id"),
        "k2_declaration": "checked_by_binary",
        "k3_registry": summary,
        "k1_certification": certified or {"status": "not_provided",
                                           "mechanic_certified": False,
                                           "benchmark_admitted": False},
        "sources": {
            "descriptor_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "registry_sha256": hashlib.sha256(registry_path.read_bytes()).hexdigest(),
            **({"card_sha256": hashlib.sha256(card_path.read_bytes()).hexdigest()}
               if card_path is not None else {}),
            "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        },
        "access_enforcement": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--descriptor", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--archived-only", action="store_true",
                        help="recheck archived K1 gates without running the witness")
    args = parser.parse_args(argv)
    try:
        report = validate(args.descriptor, args.sim_binary,
                          archived_only=args.archived_only)
    except (AuthoringError, CertificationError, OSError, ValueError,
            json.JSONDecodeError, tomllib.TOMLDecodeError,
            subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
