#!/usr/bin/env python3
"""Audit public G2 examples against a versioned development partition."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import map_hazard_generator as g2  # noqa: E402

DEFAULT_POLICY = ROOT / "generators/r8_public_partition_v1.json"
PUBLIC_FIXTURE_SOURCES = (
    "tools/test_map_hazard_generator.py",
    "tools/test_g3_verify_survival.py",
    "tools/test_environment_design.py",
)


class PartitionError(ValueError):
    """The policy or its declared released evidence is malformed."""


def _require(ok: bool, reason: str) -> None:
    if not ok:
        raise PartitionError(reason)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_sha(data: dict) -> str:
    return _sha(json.dumps(data, sort_keys=True, separators=(",", ":"),
                           allow_nan=False).encode())


def _file(root: Path, raw: object, label: str) -> Path:
    _require(isinstance(raw, str) and bool(raw) and not Path(raw).is_absolute(),
             f"{label} needs a repository-relative path")
    path = (root / raw).resolve()
    _require(path.is_relative_to(root) and path.is_file(),
             f"{label} must be a file inside the repository")
    return path


def _digest(value: object, label: str) -> str:
    _require(isinstance(value, str) and len(value) == 64
             and all(char in "0123456789abcdef" for char in value),
             f"{label} needs a lowercase SHA-256 digest")
    return value


def _generated(root: Path, manifest: Path, profile: str, seed: str,
               label: str) -> tuple[dict, dict, dict]:
    _require(profile in ("train", "heldout") and isinstance(seed, str)
             and bool(g2.SEED_PATTERN.fullmatch(seed)),
             f"{label} needs a valid G2 profile and named seed")
    spec, _, _ = g2.load_spec(manifest, root=root)
    config, generated = g2.generate(profile, seed, spec_path=manifest, root=root)
    # The profile fingerprint omits the manifest filename. A copied manifest
    # with the same base and profile parameters is still the same distribution.
    # G2 accepts either TOML integer or float route limits. Normalize that
    # validated numeric field so 240 and 240.0 cannot evade the reuse check.
    parameters = dict(spec["profiles"][profile])
    parameters["max_route_length"] = float(parameters["max_route_length"])
    fingerprint = _canonical_sha({
        "family": "g2_map_hazard", "schema_version": spec["schema_version"],
        "base_episode_sha256": generated["sources"]["base_episode"]["sha256"],
        "profile_parameters": parameters,
    })
    entry = {"profile": profile, "named_seed": seed,
             "manifest": str(manifest.relative_to(root)),
             "generator_config_sha256": fingerprint,
             "effective_config_sha256": generated["config_sha256"],
             "sim_seed": generated["sim_seed"]}
    return entry, config, generated


def find_overlaps(released: list[dict], heldout: list[dict]) -> list[dict]:
    """Report seed, distribution, and exact output reuse across partitions."""
    overlaps = []
    for example in released:
        for reserved in heldout:
            reasons = []
            if example["named_seed"] == reserved["named_seed"]:
                reasons.append("named_seed")
            if example["generator_config_sha256"] == reserved["generator_config_sha256"]:
                reasons.append("generator_config_sha256")
            if example["effective_config_sha256"] == reserved["effective_config_sha256"]:
                reasons.append("effective_config_sha256")
            if example["sim_seed"] == reserved["sim_seed"]:
                reasons.append("sim_seed")
            if reasons:
                overlaps.append({"released": example["named_seed"],
                                 "heldout": reserved["named_seed"],
                                 "reasons": reasons})
    return overlaps


def public_fixture_seeds(root: Path, reserved_seeds: set[str]) -> list[dict]:
    """Find exact reserved seed literals in public G2-derived test sources."""
    sources = []
    for relative in PUBLIC_FIXTURE_SOURCES:
        path = _file(root, relative, "public fixture source")
        raw = path.read_bytes()
        tree = ast.parse(raw, filename=relative)
        literals = {node.value for node in ast.walk(tree)
                    if isinstance(node, ast.Constant) and isinstance(node.value, str)}
        sources.append({"path": relative, "sha256": _sha(raw),
                        "matching_reserved_seeds": sorted(reserved_seeds & literals)})
    return sources


def audit(policy_path: Path = DEFAULT_POLICY, *, root: Path = ROOT) -> dict:
    root = root.resolve()
    policy_path = policy_path.resolve()
    _require(policy_path.is_relative_to(root), "policy must stay inside the repository")
    policy_bytes = policy_path.read_bytes()
    policy = json.loads(policy_bytes)
    _require(isinstance(policy, dict) and set(policy) == {
        "schema_version", "status", "generator_family", "released_catalog",
        "heldout_development", "benchmark_admitted", "private_heldout_evaluation_eligible"},
        "R8 policy has missing or unknown fields")
    _require(type(policy["schema_version"]) is int and policy["schema_version"] == 1
             and policy["status"] == "public_development_only"
             and policy["generator_family"] == "g2_map_hazard"
             and policy["benchmark_admitted"] is False
             and policy["private_heldout_evaluation_eligible"] is False,
             "R8 policy must be version 1 and public development only")
    catalog_ref = policy["released_catalog"]
    heldout_ref = policy["heldout_development"]
    _require(isinstance(catalog_ref, dict) and set(catalog_ref) == {"path", "sha256"},
             "released catalog needs path and sha256")
    _require(isinstance(heldout_ref, dict) and set(heldout_ref) == {
        "manifest", "manifest_sha256", "profile", "named_seeds"},
        "heldout development needs manifest, hash, profile and seeds")
    catalog_path = _file(root, catalog_ref["path"], "released catalog")
    manifest = _file(root, heldout_ref["manifest"], "heldout manifest")
    _require(_sha(catalog_path.read_bytes()) == _digest(catalog_ref["sha256"],
                                                      "released catalog"),
             "released catalog hash differs")
    _require(_sha(manifest.read_bytes()) == _digest(heldout_ref["manifest_sha256"],
                                                  "heldout manifest"),
             "heldout manifest hash differs")
    seeds = heldout_ref["named_seeds"]
    _require(heldout_ref["profile"] == "heldout" and isinstance(seeds, list)
             and bool(seeds) and all(isinstance(seed, str)
                                     and g2.SEED_PATTERN.fullmatch(seed) for seed in seeds)
             and len(seeds) == len(set(seeds)),
             "heldout development needs distinct valid named seeds")
    catalog = json.loads(catalog_path.read_text())
    _require(isinstance(catalog, dict) and type(catalog.get("schema_version")) is int
             and catalog["schema_version"] == 1
             and catalog.get("status") == "development_only"
             and catalog.get("sample_role") == "public_development_smoke"
             and catalog.get("benchmark_admitted") is False
             and catalog.get("heldout_evaluation_eligible") is False
             and isinstance(catalog.get("runs"), list) and bool(catalog["runs"]),
             "released catalog must be the unadmitted public G2 sample")
    released = []
    seen = set()
    for index, row in enumerate(catalog["runs"]):
        label = f"released row {index}"
        _require(isinstance(row, dict) and isinstance(row.get("generator_sources"), dict)
                 and isinstance(row["generator_sources"].get("manifest"), dict),
                 f"{label} needs G2 source provenance")
        source = row["generator_sources"]["manifest"]
        source_path = _file(root, source.get("path"), f"{label} manifest")
        _require(_sha(source_path.read_bytes()) == _digest(source.get("sha256"),
                                                          f"{label} manifest"),
                 f"{label} manifest hash differs")
        entry, config, generated = _generated(
            root, source_path, row.get("profile"), row.get("named_seed"), label)
        key = (entry["manifest"], entry["profile"], entry["named_seed"])
        _require(key not in seen, f"{label} duplicates a released example")
        seen.add(key)
        _require(row["generator_sources"] == generated["sources"]
                 and row.get("config_sha256") == generated["config_sha256"]
                 and row.get("sim_seed") == generated["sim_seed"]
                 and row.get("episode_toml_sha256") == _sha(toml.dumps(config).encode())
                 and row.get("route_edges") == [list(edge) for edge in generated["route_edges"]]
                 and row.get("hazard") == generated["hazard"]
                 and row.get("structural_check") == generated["check"],
                 f"{label} does not match its generated episode")
        released.append(entry)
    heldout = [_generated(root, manifest, "heldout", seed,
                          f"heldout seed {seed}")[0] for seed in seeds]
    overlaps = find_overlaps(released, heldout)
    fixture_sources = public_fixture_seeds(
        root, {entry["named_seed"] for entry in heldout})
    catalog_seeds = {entry["named_seed"] for entry in released}
    for source in fixture_sources:
        for reserved in heldout:
            if (reserved["named_seed"] in source["matching_reserved_seeds"]
                    and reserved["named_seed"] not in catalog_seeds):
                overlaps.append({"released": reserved["named_seed"],
                                 "heldout": reserved["named_seed"],
                                 "reasons": ["public_fixture_seed"],
                                 "source": source["path"]})
    return {"schema_version": 1,
            "status": "overlap" if overlaps else "public_development_partition_clear",
            "benchmark_admitted": False,
            "private_heldout_evaluation_eligible": False,
            "policy_sha256": _sha(policy_bytes),
            "released_catalog_sha256": catalog_ref["sha256"],
            "heldout_manifest_sha256": heldout_ref["manifest_sha256"],
            "released_examples": released, "heldout_development": heldout,
            "public_fixture_sources": fixture_sources,
            "overlaps": overlaps}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", type=Path, default=DEFAULT_POLICY)
    parser.add_argument("--out", type=Path, help="optional JSON audit report")
    args = parser.parse_args(argv)
    try:
        report = audit(args.policy)
    except (PartitionError, g2.GeneratorError, OSError, ValueError, TypeError,
            SyntaxError,
            KeyError, toml.TomlDecodeError) as exc:
        print(json.dumps({"status": "invalid_policy", "error": str(exc)}, sort_keys=True))
        return 2
    if args.out:
        args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "released": len(report["released_examples"]),
                      "heldout": len(report["heldout_development"]),
                      "overlaps": report["overlaps"]}, sort_keys=True))
    return 1 if report["overlaps"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
