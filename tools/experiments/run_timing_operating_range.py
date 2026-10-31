#!/usr/bin/env python3
"""Free diagnostic of command opportunities, never model admission or ranking.

The declaration protects comparison of the same scripted policy, world, seeds
and measured command gaps under shared and separate budgets. It detects missing
cells, changed settings and outcomes, and stale cadence readouts.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.experiments.behavior_metrics import dispatch_features_trace
from tools.experiments.run_headless_calibration import check_artifacts, cell_command, run_cell, sha

CONFIG = "econ_m133_b50_1x"
POLICY = "fauna:v1"
SEEDS = list(range(201, 207))
INTERVALS = [8, 16, 24, 32, 48, 64, 96, 128]
SCOPES = ["global", "per_agent"]
CELLS = [(scope, k, seed) for scope in SCOPES for k in INTERVALS for seed in SEEDS]


def dispatches(directory, row):
    actions = [json.loads(line) for line in (directory / "actions.jsonl").read_text().splitlines()]
    # Use recorded command ticks and the same dispatch set as hosted sources.
    # Exclude the retained terminal-delivery tail from scored cadence.
    steps = [dict(action_name=a["action_name"], agent_id=a["agent_id"], tick_before=a["tick"])
             for a in actions if a.get("record_type") is None and a["tick"] <= row["survival_ticks"]]
    team, scientists = dispatch_features_trace(steps, None)
    def command_gaps(selected):
        ticks = [a["tick_before"] for a in selected]
        gaps = [b-a for a, b in zip(ticks, ticks[1:])]
        return dict(commands=len(ticks), gaps=len(gaps),
                    gap_mean=statistics.mean(gaps) if gaps else None,
                    gap_median=statistics.median(gaps) if gaps else None,
                    noop_commands=sum(a["action_name"] == "noop" for a in selected))
    all_commands = dict(team=command_gaps(steps), scientists={str(aid): command_gaps(
        [a for a in steps if a["agent_id"] == aid]) for aid in sorted({a["agent_id"] for a in steps})})
    return dict(team=team, scientists=json.loads(json.dumps(scientists)), all_commands=all_commands)


def summarize(rows):
    indexed = {(r["scope"], r["k"], r["seed"]): r for r in rows}
    if (len(indexed) != len(rows) or set(indexed) != set(CELLS)
            or any("error" in r or r.get("outcome") not in ("win", "loss")
                   or type(r.get("survival_fraction")) not in (int, float)
                   or not math.isfinite(r["survival_fraction"])
                   or not 0 <= r["survival_fraction"] <= 1 for r in rows)):
        return dict(status="incomplete", model_confirmation_admitted=False, cells=len(rows))
    groups = []
    for scope in SCOPES:
        for k in INTERVALS:
            selected = [indexed[scope, k, seed] for seed in SEEDS]
            fractions = [r["survival_fraction"] for r in selected]
            gaps = [r["dispatch_cadence"]["team"]["realized_gap_median"] for r in selected]
            all_gaps = [r["dispatch_cadence"]["all_commands"]["team"]["gap_median"] for r in selected]
            groups.append(dict(scope=scope, nominal_interval=k, n=len(selected),
                survival_mean=statistics.mean(fractions), survival_median=statistics.median(fractions),
                survival_range=[min(fractions), max(fractions)],
                wins=sum(r["outcome"] == "win" for r in selected),
                productive_action_gap_median=statistics.median([v for v in gaps if v is not None])
                    if any(v is not None for v in gaps) else None,
                all_command_gap_median=statistics.median([v for v in all_gaps if v is not None])
                    if any(v is not None for v in all_gaps) else None,
                commands=sum(r["dispatch_cadence"]["all_commands"]["team"]["commands"] for r in selected),
                noop_commands=sum(r["dispatch_cadence"]["all_commands"]["team"]["noop_commands"] for r in selected)))
    contrasts = []
    for kind, factor in (("same_nominal_interval", 1), ("same_nominal_team_opportunities", 2)):
        for k in INTERVALS:
            if k * factor not in INTERVALS:
                continue
            differences = [indexed["per_agent", k*factor, seed]["survival_fraction"]
                           - indexed["global", k, seed]["survival_fraction"] for seed in SEEDS]
            contrasts.append(dict(kind=kind, global_interval=k, per_scientist_interval=k*factor,
                paired_seeds=SEEDS, per_scientist_minus_shared_survival=differences,
                mean_difference=statistics.mean(differences)))
    return dict(status="diagnostic_complete", model_confirmation_admitted=False,
        model_calls=0, tokens=0, cost_usd=0, groups=groups, contrasts=contrasts,
        limits=["Six development seeds per condition, not a confirmation precision target.",
                "One scripted decision policy under different budget scopes, not a model architecture comparison.",
                "Equal nominal opportunities do not guarantee equal realized command gaps."])


def check(out, binary, *, rebuild=False):
    if rebuild and any((out/name).exists() for name in ("rows.initial.jsonl", "report.initial.json")):
        raise ValueError("initial readouts already retained; refusing another rebuild")
    declaration = json.loads((out / "declaration.json").read_text())
    if (declaration["cells"] != [list(c) for c in CELLS]
            or declaration["config"] != CONFIG or declaration["policy"] != POLICY
            or declaration["binary_sha256"] != sha(binary)
            or declaration["config_sha256"] != sha(ROOT / "episodes" / f"{CONFIG}.toml")):
        raise ValueError("operating-range settings or build differ")
    rows = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines()]
    with (ROOT / "episodes" / f"{CONFIG}.toml").open("rb") as handle:
        horizon = tomllib.load(handle)["max_ticks"]
    for row in rows:
        if "error" in row:
            continue
        directory = (out / row["artifact_directory"]).resolve()
        directory.relative_to(out.resolve())
        if (row.get("config") != CONFIG or row.get("controller") != POLICY
                or row.get("command") != cell_command((CONFIG, POLICY, row["k"]), row["seed"],
                                                       directory, scope=row["scope"])):
            raise ValueError("operating-range command differs")
        results = [json.loads(line.removeprefix("RESULT_JSON: ")) for line in (directory / "runner.log").read_text().splitlines()
                   if line.startswith("RESULT_JSON: ")]
        if len(results) != 1:
            raise ValueError("operating-range result is missing or ambiguous")
        result = results[0]
        if (any(result.get(key) != row.get(key) for key in ("config", "seed", "outcome", "survival_ticks"))
                or row["outcome"] not in ("win", "loss")
                or type(row.get("survival_ticks")) is not int or not 0 <= row["survival_ticks"] <= horizon
                or row["survival_fraction"] != row["survival_ticks"] / horizon):
            raise ValueError("operating-range outcome differs")
        cadence, scientists = check_artifacts(directory, row, result)
        actual = dispatches(directory, row)
        stored = row["dispatch_cadence"]
        if (row["cadence"] != cadence or row["cadence_by_scientist"] != json.loads(json.dumps(scientists))
                or any(stored.get(key) != actual[key] for key in ("team", "scientists"))
                or (not rebuild and stored != actual)):
            raise ValueError("operating-range cadence differs")
        if rebuild:
            row["dispatch_cadence"] = actual
    report = summarize(rows)
    if rebuild:
        for current, preserved in (("rows.jsonl", "rows.initial.jsonl"), ("report.json", "report.initial.json")):
            with (out/preserved).open("xb") as handle:
                handle.write((out/current).read_bytes())
        (out/"rows.jsonl").write_text("".join(json.dumps(r, sort_keys=True)+"\n" for r in rows))
        (out/"report.json").write_text(json.dumps(report, indent=2)+"\n")
    elif report != json.loads((out / "report.json").read_text()):
        raise ValueError("operating-range report differs")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=6)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--rebuild-readouts", action="store_true")
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error("workers must be positive")
    out, binary = args.out_dir.resolve(), args.sim_binary.resolve()
    if args.plan_only:
        print(json.dumps(dict(cells=CELLS, model_calls=0, cost_usd=0), indent=2))
        return 0
    if args.check or args.rebuild_readouts:
        report = check(out, binary, rebuild=args.rebuild_readouts)
    else:
        out.mkdir(parents=True, exist_ok=False)
        (out / "declaration.json").write_text(json.dumps(dict(cells=CELLS, config=CONFIG, policy=POLICY,
            binary_sha256=sha(binary), config_sha256=sha(ROOT / "episodes" / f"{CONFIG}.toml"),
            runner_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            model_calls=0, model_confirmation_admitted=False), indent=2) + "\n")
        def run(spec):
            scope, k, seed = spec
            row = run_cell((CONFIG, POLICY, k), seed, out=out, binary=binary, scope=scope)
            if "error" not in row:
                row["dispatch_cadence"] = dispatches(out / row["artifact_directory"], row)
            return row
        rows = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool, (out / "rows.jsonl").open("x") as stream:
            for future in as_completed([pool.submit(run, spec) for spec in CELLS]):
                row = future.result()
                rows.append(row)
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                print(row["scope"], row["k"], row["seed"], row.get("survival_fraction"), row.get("error", ""), flush=True)
        report = summarize(rows)
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return int(report["status"] == "incomplete")


if __name__ == "__main__":
    raise SystemExit(main())
