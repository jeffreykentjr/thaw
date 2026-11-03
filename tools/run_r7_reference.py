#!/usr/bin/env python3
"""Run the provisional ladder with a pinned free scripted reference policy."""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.measure_ladder import DEFAULT_REGISTRY, LadderError, measure  # noqa: E402
from tools.experiments.run_level_matrix import (  # noqa: E402
    RESULT_RE, parse_result, survival_ticks_of,
)

REFERENCE = ROOT / "scenarios/ladder_reference_v1.json"
SEED = 42
CLASSIC = "classic_candidate"
POLICY_SOURCES = (
    "tools/baselines/heuristic_agent.py",
    "tools/baselines/heuristic_common.py",
    "tools/baselines/_latency_gate.py",
    "tools/baselines/_dispatch_reward.py",
    "tools/baselines/_episode_log.py",
    "tools/baselines/fog_memory.py",
    "tools/baselines/fauna_policy.py",
    "tools/baselines/corruption_policy.py",
    "openreward/__init__.py",
    "openreward/server.py",
    "openreward/sim_manager.py",
    "openreward/zmq_bridge.py",
    "openreward/observation.py",
    "openreward/reward.py",
    "openreward/tasks.py",
    "openreward/corruption_text.py",
    "openreward/fauna_text.py",
    "tools/measure_ladder.py",
    "tools/scenario_manifest.py",
    "tools/certify.py",
    "scenarios/ladder_v1.json",
    "tools/run_r7_reference.py",
)
PARSER_SOURCE = "tools/experiments/run_level_matrix.py::result_parser"
# Wrapper, bridge and model-prompt changes are checked separately. Keep
# their historical hashes in the provisional reference record, but compare
# policy and scenario sources with the archived rows. The admission guard is
# exercised separately by scenario manifest tests.
UNPINNED_REFERENCE_SOURCES = (
    "openreward/server.py",
    "openreward/sim_manager.py",
    "openreward/zmq_bridge.py",
    "openreward/observation.py",
    "openreward/fauna_text.py",
    "tools/certify.py",
    "tools/run_r7_reference.py",
)
PINNED_SOURCES = tuple(
    path for path in POLICY_SOURCES
    if path not in ("tools/scenario_manifest.py", *UNPINNED_REFERENCE_SOURCES)
) + (PARSER_SOURCE,)
VARIANT = {"priority": "runway", "commit_window": True,
           "lane_assignment": True}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_hashes() -> dict[str, str]:
    hashes = {path: _sha((ROOT / path).read_bytes()) for path in POLICY_SOURCES}
    # Pin exactly the parser code used by B1 and this runner. The campaign
    # file also contains unrelated cost and model paths that change often.
    parser_source = (inspect.getsource(parse_result)
                     + inspect.getsource(survival_ticks_of)
                     + RESULT_RE.pattern).encode()
    hashes[PARSER_SOURCE] = _sha(parser_source)
    return hashes


def portable_run(tier_id: str, run: dict) -> dict:
    """Keep stable terminal fields and provenance; exclude wall time and paths."""
    result, error = parse_result(Path(run["log"]).read_text())
    if error or not isinstance(result, dict):
        raise LadderError(f"invalid reference result for {tier_id}: {error}")
    if (result.get("agent") != "heuristic" or result.get("seed") != run["seed"]
            or result.get("variant") != VARIANT or result.get("synchronous") is not True
            or result.get("outcome") != run["outcome"]
            or result.get("survival_ticks") != run["survival_ticks"]):
        raise LadderError(f"reference result disagrees with measurement for {tier_id}")
    steps = result.get("steps")
    reward = result.get("total_reward")
    if type(steps) is not int or steps <= 0 or type(reward) not in (int, float):
        raise LadderError(f"reference result lacks stable steps/reward for {tier_id}")
    payload = {
        "tier": tier_id,
        "seed": run["seed"],
        "config_sha256": run["config_sha256"],
        "scenario_sha256": run["scenario_sha256"],
        "outcome": run["outcome"],
        "survival_ticks": run["survival_ticks"],
        "steps": steps,
        "total_reward": reward,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                           allow_nan=False).encode()
    return {**payload, "result_sha256": _sha(canonical)}


def compare_reference(record: dict, expected: dict) -> None:
    if expected.get("schema_version") != 1 or expected.get("seed") != SEED:
        raise LadderError("reference fixture has an unsupported schema or seed")
    for path in PINNED_SOURCES:
        if record["source_sha256"].get(path) != expected.get("source_sha256", {}).get(path):
            raise LadderError(f"reference policy or registry source changed: {path}")
    indexed = {run["tier"]: run for run in expected.get("runs", [])}
    for run in record["runs"]:
        if indexed.get(run["tier"]) != run:
            raise LadderError(f"reference regression at {run['tier']}")


def run(binary: Path, out_dir: Path, *, ci_sentinel: bool = False,
        check_reference: bool = True) -> dict:
    selected = {CLASSIC} if ci_sentinel else None
    measured = measure(DEFAULT_REGISTRY, [SEED], binary, out_dir / "measurement",
                       timeout_seconds=900, selected=selected)
    record = {
        "schema_version": 1,
        "status": "provisional_scripted_reference",
        "seed": SEED,
        "controller": measured["controller"],
        "source_sha256": source_hashes(),
        "binary_sha256": measured["binary"]["sha256"],
        "runs": [portable_run(tier["id"], one)
                 for tier in measured["tiers"] for one in tier["runs"]],
    }
    if check_reference:
        compare_reference(record, json.loads(REFERENCE.read_text()))
    record["reference_check"] = "matched" if check_reference else "skipped"
    (out_dir / "reference_report.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--ci-sentinel", action="store_true",
                        help="run only the cheap Classic candidate and check its reference")
    parser.add_argument("--no-reference-check", action="store_true",
                        help="measure a changed build without comparing the pinned results")
    args = parser.parse_args(argv)
    try:
        record = run(args.sim_binary, args.out_dir, ci_sentinel=args.ci_sentinel,
                     check_reference=not args.no_reference_check)
    except (LadderError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps({"status": record["status"], "tiers": len(record["runs"]),
                      "report": str(args.out_dir / "reference_report.json")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
