#!/usr/bin/env python3
"""Run a fixed public generated supply sample and matched passive controls."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import g3_verify_supply as supply  # noqa: E402

# Public development seeds. These are never held-out evaluation inputs.
SEEDS = ("sample-04", "local-nav-01", "local-nav-02", "supply-train-01",
         "supply-train-02", "supply-train-03", "supply-train-04",
         "supply-train-05")


def failure_reason(attempt: dict, actual: dict) -> str | None:
    if actual["delivered"]:
        return None
    stage_reasons = {"gather": "no verified GeothermalOre gather",
                     "process": "no verified HeatCell process",
                     "deposit": "no verified two-HeatCell outpost deposit"}
    missing = next((stage for stage in stage_reasons
                    if actual[f"{stage}_tick"] is None), "deposit")
    details = [attempt["reason"]] if attempt["reason"] else []
    raw = attempt.get("raw_type")
    required = supply.load_spec()["raw"]
    if raw is not None and raw != required:
        details.append(f"selected {raw} instead of {required}")
    details.append(stage_reasons[missing])
    return "; ".join(details)


def run_sample(binary: Path, out_dir: Path,
               compare_target_aware: bool = False,
               compare_spawn_gather: bool = False) -> dict:
    binary = binary.resolve()
    if not binary.is_file():
        raise supply.SupplyVerificationError("simulator binary is missing")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    compare_target_aware = compare_target_aware or compare_spawn_gather
    spec = supply.load_spec()
    desired_good = spec["good"] if compare_target_aware else None
    for seed in SEEDS:
        seed_dir = out_dir / seed
        config, _ = supply.build_task(seed)
        task_rejection = supply.task_admission_rejection(config, spec)
        claim, attempt = supply.record_reference_attempt(seed, binary,
                                                         seed_dir / "reference")
        reference = supply.verify(claim, binary, seed_dir / "reference_verified")
        passive_claim = {**claim, "actions": [
            {"tick": 1, "seat": seat, "action": "Noop"}
            for seat in range(config["agents"]["count"])]}
        control = supply.verify(passive_claim, binary, seed_dir / "noop_verified")
        if reference["reason"] not in {"authoritative_delivery",
                                       "authoritative_non_delivery"}:
            raise supply.SupplyVerificationError(
                f"{seed}: reference preflight failed: {reference['reason']}")
        if control["reason"] not in {"authoritative_delivery",
                                     "authoritative_non_delivery"}:
            raise supply.SupplyVerificationError(
                f"{seed}: control preflight failed: {control['reason']}")
        result = reference["actual_result"]
        row = {"named_seed": seed,
               "task_admission": "rejected" if task_rejection else "not_ruled_out",
               "task_rejection_reason": task_rejection,
               "reference_status": reference["status"],
               "completion_tick": result["deposit_tick"],
               "failure_reason": failure_reason(attempt, result),
               "policy_stop_tick": attempt["stop_tick"],
               "reference_terminal_outcome": result["terminal_outcome"],
               "control_status": control["status"],
               "control_completion_tick": control["actual_result"]["deposit_tick"],
               "control_terminal_outcome": control["actual_result"]["terminal_outcome"]}
        if compare_target_aware:
            target_claim, target_attempt = supply.record_reference_attempt(
                seed, binary, seed_dir / "targeted", desired_good=desired_good)
            target = supply.verify(target_claim, binary, seed_dir / "targeted_verified")
            if target["reason"] not in {"authoritative_delivery",
                                        "authoritative_non_delivery"}:
                raise supply.SupplyVerificationError(
                    f"{seed}: targeted preflight failed: {target['reason']}")
            target_result = target["actual_result"]
            row.update(targeted_status=target["status"],
                       targeted_completion_tick=target_result["deposit_tick"],
                       targeted_failure_reason=failure_reason(target_attempt, target_result),
                       targeted_raw_type=target_attempt["raw_type"])
        if compare_spawn_gather:
            spawn_claim, spawn_attempt = supply.record_reference_attempt(
                seed, binary, seed_dir / "spawn", desired_good=desired_good,
                gather_at_spawn=True)
            spawn = supply.verify(spawn_claim, binary, seed_dir / "spawn_verified")
            if spawn["reason"] not in {"authoritative_delivery",
                                       "authoritative_non_delivery"}:
                raise supply.SupplyVerificationError(
                    f"{seed}: spawn preflight failed: {spawn['reason']}")
            spawn_result = spawn["actual_result"]
            row.update(spawn_status=spawn["status"],
                       spawn_completion_tick=spawn_result["deposit_tick"],
                       spawn_failure_reason=failure_reason(spawn_attempt, spawn_result),
                       spawn_raw_type=spawn_attempt["raw_type"])
        rows.append(row)
        detail = (f"tick {row['completion_tick']}" if row["completion_tick"] is not None
                  else row["failure_reason"])
        line = f"reference {row['reference_status']} ({detail})"
        if compare_target_aware:
            target_detail = (f"tick {row['targeted_completion_tick']}"
                             if row["targeted_completion_tick"] is not None
                             else row["targeted_failure_reason"])
            line += f"; target-aware {row['targeted_status']} ({target_detail})"
        if compare_spawn_gather:
            spawn_detail = (f"tick {row['spawn_completion_tick']}"
                            if row["spawn_completion_tick"] is not None
                            else row["spawn_failure_reason"])
            line += f"; spawn-gather {row['spawn_status']} ({spawn_detail})"
        admission = (f"task rejected ({task_rejection})" if task_rejection
                     else "task not ruled out")
        print(f"{seed}: {admission}; {line}; "
              f"Noop {row['control_status']}", flush=True)
    report = {"sample_role": "public_development_only",
              "benchmark_admitted": False,
              "summary": {"seeds": len(rows),
                          "tasks_rejected_at_admission": sum(
                              row["task_admission"] == "rejected" for row in rows),
                          "reference_accepted": sum(row["reference_status"] == "accepted"
                                                    for row in rows),
                          "reference_rejected": sum(row["reference_status"] == "rejected"
                                                    for row in rows),
                          "controls_rejected": sum(row["control_status"] == "rejected"
                                                   for row in rows)},
              "runs": rows}
    if compare_target_aware:
        report["summary"].update(
            targeted_accepted=sum(row["targeted_status"] == "accepted" for row in rows),
            targeted_rejected=sum(row["targeted_status"] == "rejected" for row in rows))
    if compare_spawn_gather:
        report["summary"].update(
            spawn_accepted=sum(row["spawn_status"] == "accepted" for row in rows),
            spawn_rejected=sum(row["spawn_status"] == "rejected" for row in rows))
    output = ("spawn_comparison.json" if compare_spawn_gather else
              "comparison.json" if compare_target_aware else "sample.json")
    (out_dir / output).write_text(json.dumps(report, indent=2) + "\n")
    summary = [f"{report['summary']['tasks_rejected_at_admission']}/{len(rows)} "
               "tasks rejected at admission",
               f"{report['summary']['reference_accepted']}/{len(rows)} reference accepted"]
    if compare_target_aware:
        summary.append(f"{report['summary']['targeted_accepted']}/{len(rows)} "
                       "target-aware accepted")
    if compare_spawn_gather:
        summary.append(f"{report['summary']['spawn_accepted']}/{len(rows)} "
                       "spawn-gather accepted")
    summary.append(f"{report['summary']['controls_rejected']}/{len(rows)} Noop rejected")
    print("sample: " + "; ".join(summary), flush=True)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--compare-target-aware", action="store_true")
    parser.add_argument("--compare-spawn-gather", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = run_sample(args.sim_binary, args.out_dir,
                            compare_target_aware=args.compare_target_aware,
                            compare_spawn_gather=args.compare_spawn_gather)
    except (supply.SupplyVerificationError, OSError, KeyError, TypeError,
            ValueError) as exc:
        parser.exit(2, f"supply sample failed: {exc}\n")
    return 0 if report["summary"]["controls_rejected"] == len(SEEDS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
