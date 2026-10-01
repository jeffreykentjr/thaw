#!/usr/bin/env python3
"""Build and verify a local, provisional manifest for a B2 evaluation report."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

SCHEMA_VERSION = 1
HEX = set("0123456789abcdef")


class ManifestError(ValueError):
    """A report, manifest, or pinned local artifact is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ManifestError(message)


def _sha(path: Path) -> str:
    _require(path.is_file(), f"missing artifact: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _digest(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def _hash(value: object, name: str) -> str:
    _require(isinstance(value, str) and len(value) == 64 and set(value) <= HEX,
             f"{name} needs a SHA-256 hex digest")
    return value


def _source(source: object, root: Path, name: str) -> dict:
    _require(isinstance(source, dict) and set(source) == {"path", "sha256"},
             f"{name} needs path and sha256")
    raw = source["path"]
    _require(isinstance(raw, str) and bool(raw), f"{name} needs a path")
    path = (root / raw).resolve()
    _require(path.is_relative_to(root), f"{name} escapes repository")
    _require(_sha(path) == _hash(source["sha256"], name), f"{name} hash mismatch")
    return {"path": raw, "sha256": source["sha256"]}


def _local(path_value: object, expected: object, name: str) -> dict:
    _require(isinstance(path_value, str) and bool(path_value), f"{name} needs a path")
    path = Path(path_value).resolve()
    _require(_sha(path) == _hash(expected, name), f"{name} hash mismatch")
    return {"path": str(path), "sha256": expected}


def _scenario_sources(value: object, root: Path) -> dict:
    _require(isinstance(value, dict) and set(value) == {
        "manifests", "episode", "certification_card", "content_registry"},
        "scenario needs declared source groups")
    manifests = value["manifests"]
    _require(isinstance(manifests, list) and bool(manifests),
             "scenario needs manifest sources")
    for source in manifests:
        _source(source, root, "scenario manifest")
    _source(value["episode"], root, "scenario episode")
    _source(value["content_registry"], root, "content registry")
    if value["certification_card"] is not None:
        _source(value["certification_card"], root, "certification card")
    return value


def _cost(run: dict, declared: str) -> dict:
    usage = run.get("seat_usage")
    total = run.get("cost_usd")
    basis = run.get("pricing_basis")
    _require(declared == "free_local_scripted" and usage is None
             and total is None and basis is None,
             "metered cost needs a separate declared condition and schema")
    return {"condition": declared, "reported_cost_usd": None,
            "pricing_basis": None, "seat_usage": None}


def build(report_path: Path, root: Path) -> dict:
    """Reload source data and local artifacts, then derive a deterministic manifest."""
    report_path, root = report_path.resolve(), root.resolve()
    report = json.loads(report_path.read_text())
    _require(isinstance(report, dict) and type(report.get("schema_version")) is int
             and report["schema_version"] == 1,
             "B2 report requires schema_version 1")
    _require(report.get("status") == "development_only_unadmitted"
             and report.get("split") == "held_out_development",
             "only unadmitted B2 development reports are supported")
    protocol = _source(report.get("protocol"), root, "protocol")
    population = _source(report.get("partner_population"), root, "partner population")
    binary = report.get("binary")
    _require(isinstance(binary, dict), "report needs binary provenance")
    binary = _local(binary.get("path"), binary.get("sha256"), "sim binary")
    controller = report.get("controller")
    _require(isinstance(controller, dict) and controller.get("id") == "heuristic_v2_scripted",
             "first R6 slice needs the B2 scripted controller")
    entrypoint = _source(controller.get("entrypoint"), root, "controller entrypoint")
    python_version = controller.get("python_version")
    _require(isinstance(python_version, str) and bool(python_version),
             "controller needs Python version")
    sources = controller.get("source_files")
    _require(isinstance(sources, list) and bool(sources), "controller needs source files")
    for source in sources:
        _source(source, root, "controller source")
    axes = report.get("axes")
    _require(isinstance(axes, dict) and axes.get("interface") == "structured"
             and axes.get("clock") == "manual_step_60hz"
             and axes.get("team_architecture") == "scripted_centralized"
             and axes.get("cost") == "free_local_scripted",
             "unsupported B2 interface, clock, architecture, or cost condition")
    seeds = report.get("seeds")
    _require(isinstance(seeds, list) and bool(seeds)
             and all(type(seed) is int and seed >= 0 for seed in seeds)
             and len(seeds) == len(set(seeds)), "invalid seed axis")
    _require(axes.get("seed") == seeds, "seed axis differs from report")
    scenarios, partners = axes.get("scenario"), axes.get("partner")
    _require(isinstance(scenarios, list) and bool(scenarios)
             and len(scenarios) == len(set(scenarios)), "invalid scenario axis")
    _require(isinstance(partners, list) and bool(partners)
             and len(partners) == len(set(partners)), "invalid partner axis")
    cells = report.get("cells")
    _require(isinstance(cells, list) and len(cells) == len(scenarios) * len(partners),
             "B2 report has incomplete cells")
    entries = []
    seen = set()
    for cell in cells:
        _require(isinstance(cell, dict), "invalid B2 cell")
        scenario, partner = cell.get("scenario"), cell.get("partner")
        _require(scenario in scenarios and partner in partners,
                 "cell is outside declared axes")
        _require(isinstance(cell.get("runs"), list) and len(cell["runs"]) == len(seeds),
                 "cell has incomplete runs")
        for run in cell["runs"]:
            _require(isinstance(run, dict), "invalid B2 run")
            seed = run.get("seed")
            key = (scenario, partner, seed)
            _require(seed in seeds and key not in seen, "duplicate or undeclared B2 run")
            seen.add(key)
            _require(run.get("benchmark_admitted") is False,
                     "R6 development run must be unadmitted")
            _require(run.get("outcome") in ("win", "partial", "loss"),
                     "invalid terminal outcome")
            ticks = run.get("survival_ticks")
            _require(type(ticks) is int and ticks >= 0, "invalid survival ticks")
            config = _local(run.get("config"), run.get("materialized_config_sha256"),
                            "materialized config")
            log_path = run.get("log")
            _require(isinstance(log_path, str), "run needs a log")
            log = {"path": str(Path(log_path).resolve()), "sha256": _sha(Path(log_path))}
            config_hash = _hash(run.get("config_sha256"), "resolved config")
            scenario_hash = _hash(run.get("scenario_sha256"), "scenario")
            source_list = _scenario_sources(run.get("sources"), root)
            params = cell.get("partner_parameters")
            _require(isinstance(params, dict) and params.get("id") == partner,
                     "partner parameters do not match member")
            command = run.get("command")
            _require(isinstance(command, list) and bool(command)
                     and all(isinstance(part, str) and bool(part) for part in command),
                     "run needs an executable command")
            modifiers = run.get("ordered_modifiers")
            _require(isinstance(modifiers, list), "run needs ordered modifiers")
            entries.append({
                "model_controller": {"kind": "scripted", "model": None,
                                     "controller_id": controller["id"],
                                     "entrypoint": entrypoint},
                "team_architecture": axes["team_architecture"],
                "interface": axes["interface"], "clock": axes["clock"],
                "scenario_config": {"id": scenario, "seed": seed,
                                    "scenario_sha256": scenario_hash,
                                    "config_sha256": config_hash,
                                    "materialized_config": config,
                                    "sources": source_list,
                                    "ordered_modifiers": modifiers},
                "partner": {"population": population, "id": partner,
                            "parameters": params},
                "cost": _cost(run, axes["cost"]),
                "result": {"outcome": run["outcome"], "survival_ticks": ticks},
                "command": command,
                "log": log,
            })
    entries.sort(key=lambda item: (item["scenario_config"]["id"],
                                   item["partner"]["id"], item["scenario_config"]["seed"]))
    manifest = {"schema_version": SCHEMA_VERSION,
                "status": "provisional_development_only_unadmitted",
                "source_report": {"path": str(report_path), "sha256": _sha(report_path)},
                "protocol": protocol, "binary": binary,
                "runtime": {"python_version": python_version},
                "controller_sources": sources,
                "entries": entries}
    manifest["manifest_sha256"] = _digest(manifest)
    return manifest


def verify(manifest_path: Path, root: Path) -> dict:
    """Verify schema, every referenced file, and exact derivation from the report."""
    data = json.loads(manifest_path.read_text())
    _require(isinstance(data, dict) and type(data.get("schema_version")) is int
             and data["schema_version"] == SCHEMA_VERSION,
             "unsupported run manifest schema")
    _require(set(data) == {"schema_version", "status", "source_report", "protocol",
                            "binary", "runtime", "controller_sources", "entries",
                            "manifest_sha256"},
             "run manifest has missing or unknown fields")
    digest = data["manifest_sha256"]
    _require(_hash(digest, "manifest") == _digest({key: value for key, value in data.items()
                                                   if key != "manifest_sha256"}),
             "run manifest digest mismatch")
    source = data["source_report"]
    _require(isinstance(source, dict) and set(source) == {"path", "sha256"},
             "source report needs path and hash")
    _require(_sha(Path(source["path"])) == _hash(source["sha256"], "source report"),
             "source report hash mismatch")
    _require(isinstance(data["entries"], list), "manifest entries must be a list")
    for entry in data["entries"]:
        _require(isinstance(entry, dict), "manifest entry must be an object")
        _local(entry["log"]["path"], entry["log"]["sha256"], "log")
        config = entry["scenario_config"]["materialized_config"]
        _local(config["path"], config["sha256"], "materialized config")
    _require(build(Path(source["path"]), root) == data,
             "manifest differs from reloaded B2 report")
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="B2 report.json to convert")
    parser.add_argument("--out", type=Path, help="manifest output path")
    parser.add_argument("--verify", type=Path, help="verify and reload a manifest")
    parser.add_argument("--repo-root", type=Path,
                        default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    try:
        if args.verify:
            _require(args.report is None and args.out is None,
                     "--verify cannot be combined with --report or --out")
            manifest = verify(args.verify, args.repo_root)
        else:
            _require(args.report is not None and args.out is not None,
                     "--report and --out are required")
            manifest = build(args.report, args.repo_root)
            args.out.write_text(json.dumps(manifest, indent=2, sort_keys=True,
                                           allow_nan=False) + "\n")
        print(json.dumps({"status": manifest["status"],
                          "manifest_sha256": manifest["manifest_sha256"],
                          "entries": len(manifest["entries"])}))
    except (ManifestError, OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
