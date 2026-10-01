#!/usr/bin/env python3
"""Run a versioned, free, development-only scripted evaluation grid."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.measure_ladder import HEURISTIC, run_scripted  # noqa: E402
from tools.scenario_manifest import materialize, resolve  # noqa: E402

DEFAULT_PROTOCOL = ROOT / "scenarios/evaluation_heldout_dev_v1.json"
ID = re.compile(r"[a-z][a-z0-9_]*\Z")


class ProtocolError(ValueError):
    """The evaluation contract or an episode result is invalid."""


def _file(value: str, label: str) -> Path:
    if not isinstance(value, str) or not value:
        raise ProtocolError(f"{label} needs a repository-relative file path")
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise ProtocolError(f"{label} must name a file inside the repository")
    return path


def _source(path: Path) -> dict:
    return {"path": str(path.relative_to(ROOT)),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def _id(value: object, label: str) -> str:
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ProtocolError(f"{label} needs a filename-safe id")
    return value


def load_protocol(path: Path) -> tuple[dict, dict, Path]:
    path = path.resolve()
    if not path.is_relative_to(ROOT):
        raise ProtocolError("protocol must stay inside the repository")
    data = json.loads(path.read_text())
    if (not isinstance(data, dict) or set(data) != {
            "schema_version", "id", "split", "seeds", "partner_population", "scenarios"}
            or type(data["schema_version"]) is not int
            or data["schema_version"] != 1
            or data["split"] != "held_out_development"):
        raise ProtocolError("protocol requires schema_version 1 and held_out_development")
    _id(data["id"], "protocol")
    seeds = data["seeds"]
    if (not isinstance(seeds, list) or len(seeds) < 2
            or any(type(seed) is not int or seed < 0 for seed in seeds)
            or len(set(seeds)) != len(seeds)):
        raise ProtocolError("protocol needs at least two distinct nonnegative seeds")
    scenarios = data["scenarios"]
    if not isinstance(scenarios, list) or not scenarios:
        raise ProtocolError("protocol needs scenarios")
    scenario_ids = set()
    for scenario in scenarios:
        if not isinstance(scenario, dict) or set(scenario) != {"id", "manifest"}:
            raise ProtocolError("scenario needs id and manifest")
        name = _id(scenario["id"], "scenario")
        if name in scenario_ids:
            raise ProtocolError("scenario ids must be unique")
        scenario_ids.add(name)
        _file(scenario["manifest"], "scenario manifest")
    population_path = _file(data["partner_population"], "partner population")
    population = json.loads(population_path.read_text())
    if (not isinstance(population, dict) or set(population) != {
            "schema_version", "id", "kind", "members"}
            or type(population["schema_version"]) is not int
            or population["schema_version"] != 1
            or population["kind"] != "scripted_teammate_intervention"):
        raise ProtocolError("partner population requires versioned scripted members")
    _id(population["id"], "partner population")
    members = population["members"]
    if not isinstance(members, list) or not members:
        raise ProtocolError("partner population needs members")
    member_ids = set()
    for member in members:
        if not isinstance(member, dict) or set(member) != {
                "id", "mistake_agent", "mistake_rate"}:
            raise ProtocolError("partner member needs id, mistake_agent, mistake_rate")
        name = _id(member["id"], "partner member")
        if name in member_ids:
            raise ProtocolError("partner ids must be unique")
        member_ids.add(name)
        if type(member["mistake_agent"]) is not int or member["mistake_agent"] < 1:
            raise ProtocolError("partner mistake_agent must be a teammate seat")
        rate = member["mistake_rate"]
        if type(rate) not in (int, float) or not math.isfinite(rate) or not 0 <= rate <= 1:
            raise ProtocolError("partner mistake_rate must be within [0, 1]")
    return data, population, population_path


def wilson95(wins: int, count: int) -> list[float]:
    z = 1.959963984540054
    rate = wins / count
    denominator = 1 + z * z / count
    center = (rate + z * z / (2 * count)) / denominator
    half = z * math.sqrt(rate * (1 - rate) / count + z * z / (4 * count * count)) / denominator
    return [round(max(0.0, center - half), 6), round(min(1.0, center + half), 6)]


def bootstrap_mean95(values: list[float]) -> list[float]:
    rng = random.Random(0)
    count = len(values)
    draws = sorted(sum(rng.choice(values) for _ in values) / count for _ in range(5000))
    return [round(draws[124], 3), round(draws[4874], 3)]


def summarize(runs: list[dict]) -> dict:
    wins = sum(run["outcome"] == "win" for run in runs)
    survival = [run["survival_ticks"] for run in runs]
    return {"n": len(runs), "scripted_wins": wins,
            "scripted_win_fraction_proxy": round(wins / len(runs), 6),
            "scripted_win_fraction_wilson95": wilson95(wins, len(runs)),
            "survival_ticks_mean": round(sum(survival) / len(survival), 3),
            "survival_ticks_mean_bootstrap95": bootstrap_mean95(survival)}


def controller_sources() -> list[dict]:
    paths = subprocess.check_output(
        ["git", "ls-files", "--", "tools/baselines/*.py", "openreward/*.py",
         "tools/experiments/*.py"],
        cwd=ROOT, text=True).splitlines()
    paths.extend(("tools/evaluate_protocol.py", "tools/measure_ladder.py",
                  "tools/scenario_manifest.py"))
    return [_source(ROOT / path) for path in sorted(set(paths))]


def evaluate(protocol_path: Path, binary: Path, out_dir: Path,
             timeout_seconds: float = 900) -> dict:
    if timeout_seconds <= 0:
        raise ProtocolError("timeout must be positive")
    protocol, population, population_path = load_protocol(protocol_path)
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise ProtocolError("sim binary must be executable")
    binary = binary.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    sources = controller_sources()
    report = {
        "schema_version": 1, "status": "development_only_unadmitted",
        "claim_scope": "scripted path check; no difficulty or model claim",
        "protocol": _source(protocol_path.resolve()),
        "partner_population": _source(population_path),
        "split": protocol["split"], "seeds": protocol["seeds"],
        "binary": {"path": str(binary), "sha256": hashlib.sha256(binary.read_bytes()).hexdigest()},
        "controller": {"id": "heuristic_v2_scripted", "entrypoint": _source(HEURISTIC),
                       "python_version": sys.version.split()[0], "source_files": sources},
        "axes": {"scenario": [item["id"] for item in protocol["scenarios"]],
                 "partner": [item["id"] for item in population["members"]],
                 "seed": protocol["seeds"], "interface": "structured",
                 "clock": "manual_step_60hz", "team_architecture": "scripted_centralized",
                 "cost": "free_local_scripted"},
        "cells": [],
    }
    for scenario in protocol["scenarios"]:
        for member in population["members"]:
            cell = {"scenario": scenario["id"], "partner": member["id"],
                    "partner_parameters": member, "runs": []}
            for seed in protocol["seeds"]:
                resolved = resolve(_file(scenario["manifest"], "scenario manifest"),
                                   allow_unadmitted_dev=True, seed_override=seed)
                if resolved["benchmark_admitted"]:
                    raise ProtocolError("development protocol cannot contain admitted scenarios")
                seat_count = resolved["config"]["agents"]["count"]
                if member["mistake_agent"] >= seat_count:
                    raise ProtocolError("partner seat does not exist in scenario")
                stem = f"{scenario['id']}_{member['id']}_s{seed}"
                config_path = out_dir / f"{stem}.toml"
                log_path = out_dir / f"{stem}.log"
                materialize(resolved, config_path)
                command = [sys.executable, str(HEURISTIC), "--config", str(config_path.resolve()),
                           "--seed", str(seed), "--tick-rate", "60", "--no-realtime",
                           "--synchronous", "--max-steps", str(resolved["config"]["max_ticks"] * 4),
                           "--lane-assignment", "--priority", "runway", "--commit-window",
                           "--mistake-agent", str(member["mistake_agent"]),
                           "--mistake-rate", str(member["mistake_rate"])]
                result = run_scripted(command, binary, log_path, timeout_seconds)
                result.update({"seed": seed, "config_sha256": resolved["config_sha256"],
                               "scenario_sha256": resolved["scenario_sha256"],
                               "sources": resolved["sources"], "ordered_modifiers": resolved["ordered_modifiers"],
                               "config": str(config_path),
                               "materialized_config_sha256": hashlib.sha256(
                                   config_path.read_bytes()).hexdigest(),
                               "command": command,
                               "benchmark_admitted": False})
                cell["runs"].append(result)
                print(f"{stem}: {result['outcome']} {result['survival_ticks']} ticks", flush=True)
            cell["summary"] = summarize(cell["runs"])
            report["cells"].append(cell)
            (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=DEFAULT_PROTOCOL)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=900)
    args = parser.parse_args(argv)
    try:
        report = evaluate(args.protocol, args.sim_binary, args.out_dir, args.timeout_seconds)
    except (ProtocolError, OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"status": report["status"], "report": str(args.out_dir / "report.json")},
                     sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
