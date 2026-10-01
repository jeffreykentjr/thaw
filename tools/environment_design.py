#!/usr/bin/env python3
"""Development-only R3 loop over G2 train samples and a free reference."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter
from typing import Any

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import map_hazard_generator as g2  # noqa: E402

SCHEMA_VERSION = 1
REFERENCE = ROOT / "tools/baselines/heuristic_agent.py"
CONTROLLER_SOURCE_GLOBS = (
    "tools/baselines/*.py", "openreward/*.py", "tools/experiments/*.py",
)


class DesignError(ValueError):
    """A sample or free reference result cannot be used for selection."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def controller_sources(root: Path = ROOT) -> list[dict[str, str]]:
    """Pin the controller and reward implementation source set."""
    paths = sorted({path for pattern in CONTROLLER_SOURCE_GLOBS
                    for path in root.glob(pattern) if path.is_file()})
    if not paths:
        raise DesignError("controller source set is empty")
    return [{"path": str(path.relative_to(root)), "sha256": _sha(path.read_bytes())}
            for path in paths]


def controller_source_set_sha256(sources: list[dict[str, str]]) -> str:
    return _sha(json.dumps(sources, sort_keys=True,
                           separators=(",", ":")).encode())


@dataclass(frozen=True)
class Dials:
    extra_routes: int = 2
    hazard_tick: int = 1200
    horizon_ticks: int = 3000

    def validate(self) -> None:
        if type(self.extra_routes) is not int or not 0 <= self.extra_routes <= 2:
            raise DesignError("extra_routes must be 0, 1 or 2")
        if type(self.horizon_ticks) is not int or not 600 <= self.horizon_ticks <= 6000:
            raise DesignError("horizon_ticks must be between 600 and 6000")
        if (type(self.hazard_tick) is not int or not 1 <= self.hazard_tick
                < self.horizon_ticks):
            raise DesignError("hazard_tick must be inside the horizon")


def sample_train(named_seed: str, dials: Dials = Dials()) -> tuple[dict, dict]:
    """Return a train-only episode and its full generation lineage."""
    dials.validate()
    config, generator_report = g2.generate("train", named_seed)
    tree_size = len(config["map"]["zones"]) - 1
    if len(config["map"]["routes"]) < tree_size + dials.extra_routes:
        raise DesignError("G2 train profile has fewer routes than the requested dial")
    config["map"]["routes"] = config["map"]["routes"][:tree_size + dials.extra_routes]
    config["max_ticks"] = dials.horizon_ticks
    config["disasters"][0]["trigger"]["tick"] = dials.hazard_tick
    check = g2.structural_check(config)
    lineage = {
        "schema_version": SCHEMA_VERSION,
        "profile": "train",
        "named_seed": named_seed,
        "dials": asdict(dials),
        "benchmark_admitted": False,
        "certification_status": "development_only",
        "generator": generator_report,
        "structural_check": check,
        "route_edges": [[route["zone_a"], route["zone_b"]]
                        for route in config["map"]["routes"]],
        "scenario_config_sha256": g2._canonical_sha({
            "schema_version": SCHEMA_VERSION, "effective_config": config}),
        "design_source_sha256": _sha(Path(__file__).read_bytes()),
    }
    return config, lineage


def _reference_command(episode: Path, seed: int) -> list[str]:
    return [
        sys.executable, str(REFERENCE), "--config", str(episode),
        "--seed", str(seed), "--tick-rate", "60", "--no-realtime",
        "--synchronous", "--max-steps", "7000", "--lane-assignment",
        "--priority", "runway", "--commit-window",
    ]


def evaluate_candidate(named_seed: str, dials: Dials, *, sim_binary: Path,
                       binary_build_id: str) -> dict[str, Any]:
    """Run the existing free heuristic and return a provisional objective."""
    config, lineage = sample_train(named_seed, dials)
    binary = sim_binary.resolve()
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise DesignError("sim_binary must be an executable file")
    if not binary_build_id.strip():
        raise DesignError("binary_build_id must name the binary build")
    sources = controller_sources()
    with tempfile.TemporaryDirectory(prefix="thaw-r3-") as directory:
        episode = Path(directory) / "episode.toml"
        episode_bytes = toml.dumps(config).encode()
        episode.write_bytes(episode_bytes)
        command = _reference_command(episode, config["seed"])
        env = os.environ.copy()
        env["THAW_SIM_BINARY"] = str(binary)
        started = perf_counter()
        try:
            completed = subprocess.run(command, cwd=ROOT, env=env,
                                       capture_output=True, text=True,
                                       timeout=120, check=False)
        except subprocess.TimeoutExpired as exc:
            raise DesignError("free reference timed out after 120 seconds") from exc
        wall_seconds = perf_counter() - started
        if completed.returncode != 0:
            raise DesignError(f"free reference failed: {completed.stderr[-2000:]}")
        results = [line.removeprefix("RESULT_JSON: ")
                   for line in completed.stdout.splitlines()
                   if line.startswith("RESULT_JSON: ")]
        if len(results) != 1:
            raise DesignError("free reference returned no unique RESULT_JSON")
        result = json.loads(results[0])
    survival = result.get("survival_ticks")
    reward = result.get("total_reward")
    if (type(survival) is not int or not 0 <= survival <= dials.horizon_ticks
            or type(reward) not in (int, float) or not math.isfinite(reward)
            or result.get("outcome") not in
            {"win", "loss", "partial"}):
        raise DesignError("free reference did not finish with a valid outcome")
    return {
        **lineage,
        "episode_toml_sha256": _sha(episode_bytes),
        "binary": {"path": str(binary), "sha256": _sha(binary.read_bytes()),
                   "build_id": binary_build_id},
        "controller": {"path": str(REFERENCE.relative_to(ROOT)),
                       "sha256": _sha(REFERENCE.read_bytes()),
                       "sources": sources,
                       "source_set_sha256": controller_source_set_sha256(sources),
                       "arguments": ["<materialized-episode>" if arg == str(episode)
                                     else arg for arg in command[2:]]},
        "runtime": {"python_version": sys.version.split()[0],
                    "requirements": [
                        {"path": name, "sha256": _sha((ROOT / name).read_bytes())}
                        for name in ("requirements.txt", "requirements-dev.txt")
                        if (ROOT / name).is_file()]},
        "reference": {"outcome": result["outcome"], "survival_ticks": survival,
                      "survival_fraction": survival / dials.horizon_ticks,
                      "total_reward": reward, "steps": result["steps"],
                      "reward_attribution": result["reward_attribution"]},
        "objective": {"name": "minimize_reference_total_reward_v1",
                      "value": -float(reward)},
        "wall_seconds": round(wall_seconds, 3),
        "monetary_cost_usd": 0.0,
    }


def select_curriculum(named_seeds: list[str], dials: Dials, *, sim_binary: Path,
                      binary_build_id: str) -> dict:
    """Choose the lowest free-reference reward among at most four train seeds."""
    if not 1 <= len(named_seeds) <= 4 or len(set(named_seeds)) != len(named_seeds):
        raise DesignError("curriculum needs one to four distinct named seeds")
    candidates = [evaluate_candidate(seed, dials, sim_binary=sim_binary,
                                     binary_build_id=binary_build_id)
                  for seed in named_seeds]
    selected = min(candidates, key=lambda item: (
        item["reference"]["total_reward"], item["named_seed"]))
    return {
        "schema_version": SCHEMA_VERSION,
        "benchmark_admitted": False,
        "certification_status": "development_only",
        "selection_rule": "lowest free heuristic total_reward; lexical seed tie break",
        "profile": "train",
        "dials": asdict(dials),
        "candidate_seeds": named_seeds,
        "candidates": candidates,
        "selected_seed": selected["named_seed"],
        "selected_objective": selected["objective"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", required=True,
                        help="comma-separated train seed names, at most four")
    parser.add_argument("--extra-routes", type=int, default=2)
    parser.add_argument("--hazard-tick", type=int, default=1200)
    parser.add_argument("--horizon-ticks", type=int, default=3000)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--binary-build-id", required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        dials = Dials(args.extra_routes, args.hazard_tick, args.horizon_ticks)
        report = select_curriculum(args.seeds.split(","), dials,
                                   sim_binary=args.sim_binary,
                                   binary_build_id=args.binary_build_id)
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    except (DesignError, g2.GeneratorError, OSError, KeyError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"selected_seed": report["selected_seed"],
                      "report": str(args.report), "benchmark_admitted": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
