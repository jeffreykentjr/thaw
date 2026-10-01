#!/usr/bin/env python3
"""Run a free, provisional scripted gameplay check on generated G2 maps."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import map_hazard_generator as g2  # noqa: E402
from tools.measure_ladder import LadderError, run_scripted  # noqa: E402

HEURISTIC = ROOT / "tools/baselines/heuristic_agent.py"
CONTROLLER_DIRS = (ROOT / "tools/baselines", ROOT / "openreward")
MEASUREMENT_FILES = (ROOT / "tools/check_g2_gameplay.py",
                     ROOT / "tools/measure_ladder.py",
                     ROOT / "tools/experiments/run_level_matrix.py")


class GameplayCheckError(ValueError):
    """The scripted sample cannot be measured or interpreted."""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controller_sources() -> dict[str, str]:
    """Pin the controller and its local behavior, bridge, and reward modules."""
    paths = [path for directory in CONTROLLER_DIRS for path in directory.glob("*.py")]
    paths.append(ROOT / "tools/measure_ladder.py")
    return {str(path.relative_to(ROOT)): sha256(path) for path in sorted(paths)}


def seed_names(value: str) -> list[str]:
    names = value.split(",")
    if not names or len(set(names)) != len(names) or any(
        not g2.SEED_PATTERN.fullmatch(name) for name in names
    ):
        raise GameplayCheckError("seeds must be distinct lowercase names")
    return names


def assess(rows: list[dict]) -> dict:
    """A failed reference run is a counterexample to this scripted check only."""
    if not rows or any(row.get("outcome") not in {"win", "partial", "loss"} for row in rows):
        raise GameplayCheckError("every sample needs a terminal simulator outcome")
    failed = [{"profile": row["profile"], "named_seed": row["named_seed"],
               "outcome": row["outcome"]} for row in rows if row["outcome"] != "win"]
    return {"status": "scripted_counterexample" if failed else "sample_all_win",
            "scripted_win_fraction": (len(rows) - len(failed)) / len(rows),
            "failed_reference_runs": failed,
            "claim": "development_sample_only"}


def run_sample(binary: Path, out_dir: Path, train: list[str], heldout: list[str],
               timeout_seconds: float = 300) -> dict:
    binary = binary.resolve()
    if not binary.is_file() or timeout_seconds <= 0:
        raise GameplayCheckError("existing simulator binary and positive timeout required")
    if not train or not heldout:
        raise GameplayCheckError("sample needs train and public heldout smoke seeds")
    out_dir.mkdir(parents=True, exist_ok=True)
    sources = controller_sources()
    report = {
        "schema_version": 1,
        "benchmark_admitted": False,
        "heldout_evaluation_eligible": False,
        "sample_role": "public_development_smoke",
        "controller": "heuristic_v2_lane_runway_commit_window",
        "controller_sources": sources,
        "controller_sources_sha256": hashlib.sha256(json.dumps(
            sources, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "measurement_sources": {str(path.relative_to(ROOT)): sha256(path)
                                for path in MEASUREMENT_FILES},
        "sim_binary": {"path": str(binary), "sha256": sha256(binary)},
        "runs": [],
    }
    for profile, seeds in (("train", train), ("heldout", heldout)):
        for named_seed in seeds:
            config, generated = g2.generate(profile, named_seed)
            stem = f"{profile}_{named_seed}"
            episode = out_dir / f"{stem}.toml"
            log = out_dir / f"{stem}.log"
            episode.write_bytes(toml.dumps(config).encode())
            command = [sys.executable, str(HEURISTIC), "--config", str(episode.resolve()),
                       "--seed", str(config["seed"]), "--tick-rate", "60",
                       "--no-realtime", "--synchronous", "--max-steps",
                       str(config["max_ticks"] * 4), "--lane-assignment", "--priority",
                       "runway", "--commit-window"]
            result = run_scripted(command, binary, log, timeout_seconds)
            row = {
                "profile": profile, "named_seed": named_seed,
                "sim_seed": config["seed"], "outcome": result["outcome"],
                "survival_ticks": result["survival_ticks"],
                "max_ticks": config["max_ticks"],
                "wall_seconds": result["wall_seconds"],
                "config_sha256": generated["config_sha256"],
                "episode_toml_sha256": sha256(episode),
                "generator_sources": generated["sources"],
                "structural_check": generated["check"],
                "command": command, "episode": str(episode), "log": str(log),
            }
            report["runs"].append(row)
            report["assessment"] = assess(report["runs"])
            (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
            print(f"{stem}: {row['outcome']} {row['survival_ticks']}/{row['max_ticks']}",
                  flush=True)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--train-seeds", default="public-smoke-train-01,public-smoke-train-02")
    parser.add_argument("--heldout-seeds", default="public-smoke-heldout-01,public-smoke-heldout-02")
    parser.add_argument("--timeout-seconds", type=float, default=300)
    args = parser.parse_args(argv)
    try:
        report = run_sample(args.sim_binary, args.out_dir, seed_names(args.train_seeds),
                            seed_names(args.heldout_seeds), args.timeout_seconds)
    except (GameplayCheckError, LadderError, g2.GeneratorError, OSError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"assessment": report["assessment"],
                      "report": str(args.out_dir / "report.json")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
