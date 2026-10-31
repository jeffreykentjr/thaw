#!/usr/bin/env python3
"""Free matched-reference screens for visible resource and route changes.

Bind outcomes and mechanism readouts to the same build/config/seed and reject
missing cells or stale scores. Passing a reference screen never admits a model
campaign. The policy interaction subtracts its benefit in the mechanic-off twin.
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

from tools.decode_metrics import read_records
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci
from tools.experiments.run_headless_calibration import cell_command, check_artifacts, run_cell, sha

SEEDS = list(range(301, 331))
K = 32
EXPERT, NAIVE = "fauna:v2", "fauna:v1"
OFF = "econ_m133_b50_1x"
CARDS = {"resource_loss": "deplete_1x", "thaw_front": "thaw_econ133_1x"}
SETTINGS = dict(minimum_interaction=.05, competent_median_min=.9,
                bootstrap_seed=7201, bootstrap_repeats=2000, scope="per_agent", jitter_cv=.5)
DESIGNS = {"initial": (K, tuple(SEEDS)), "denser": (24, tuple(range(401,431)))}


def planned_cells(design="initial"):
    k, seeds = DESIGNS[design]
    return [(config, policy, k, seed) for config in [OFF, *CARDS.values()]
            for policy in (EXPERT, NAIVE) for seed in seeds]


CELLS = planned_cells()


def evaluate(rows, *, design="initial"):
    k, seeds = DESIGNS[design]
    indexed = {(r["config"], r["controller"], r["k"], r["seed"]): r for r in rows}
    if (len(indexed) != len(rows) or set(indexed) != set(planned_cells(design))
            or any("error" in r or r.get("outcome") not in ("win", "loss")
                   or type(r.get("survival_fraction")) not in (int, float)
                   or not math.isfinite(r["survival_fraction"])
                   or not 0 <= r["survival_fraction"] <= 1 for r in rows)):
        return dict(status="incomplete", model_confirmation_admitted=False)
    report = {}
    for card, on in CARDS.items():
        on_expert = [indexed[on, EXPERT, k, s] for s in seeds]
        on_naive = [indexed[on, NAIVE, k, s] for s in seeds]
        off_expert = [indexed[OFF, EXPERT, k, s] for s in seeds]
        off_naive = [indexed[OFF, NAIVE, k, s] for s in seeds]
        differences = [(a["survival_fraction"]-b["survival_fraction"])
                       -(c["survival_fraction"]-d["survival_fraction"])
                       for a,b,c,d in zip(on_expert,on_naive,off_expert,off_naive)]
        effect = statistics.mean(differences)
        interval = bootstrap_mean_ci(differences, .05, SETTINGS["bootstrap_seed"], repeats=SETTINGS["bootstrap_repeats"])
        lower = interval[0] if interval is not None else effect
        medians = [statistics.median(r["survival_fraction"] for r in selected)
                   for selected in (on_expert, off_expert, off_naive)]
        completions = [any(r["outcome"] == "win" for r in selected)
                       for selected in (on_expert, off_expert, off_naive)]
        passed = (effect >= SETTINGS["minimum_interaction"] and lower > 0
                  and min(medians) >= SETTINGS["competent_median_min"] and all(completions))
        report[card] = dict(status="reference_gate_passed" if passed else "gated_out",
            interaction_mean=effect, interaction_interval_95=interval,
            minimum_interaction=SETTINGS["minimum_interaction"], medians_on_expert_off_expert_off_naive=medians,
            completing_traces_on_expert_off_expert_off_naive=completions,
            paired_seeds=len(seeds), model_confirmation_admitted=False,
            groups=[dict(config=config, policy=policy, n=len(seeds),
                mean_survival=statistics.mean(indexed[config,policy,k,s]["survival_fraction"] for s in seeds),
                wins=sum(indexed[config,policy,k,s]["outcome"] == "win" for s in seeds))
                for config in (on, OFF) for policy in (EXPERT, NAIVE)])
    return dict(status="reference_screen_complete", model_confirmation_admitted=False, cards=report)


def readouts(directory, row, result):
    records = [r for r in read_records(directory/"metrics.bin") if r["tick"] <= row["survival_ticks"]]
    actions = [json.loads(line) for line in (directory/"actions.jsonl").read_text().splitlines()]
    actions = [a for a in actions if a.get("record_type") is None and a["tick"] <= row["survival_ticks"]]
    def cadence(selected):
        ticks = [a["tick"] for a in selected]
        gaps = [b-a for a,b in zip(ticks,ticks[1:])]
        return dict(commands=len(ticks), noop_commands=sum(a["action_name"] == "noop" for a in selected),
                    gap_median=statistics.median(gaps) if gaps else None,
                    gap_mean=statistics.mean(gaps) if gaps else None)
    return dict(all_command_cadence=dict(team=cadence(actions), scientists={str(aid): cadence(
                    [a for a in actions if a["agent_id"] == aid]) for aid in (0,1)}),
        mechanism=dict(min_accessible_nodes=min(r["accessible_resource_nodes"] for r in records),
            min_traversable_routes=min(r["traversable_routes"] for r in records),
            first_route_change_tick=next((r["tick"] for r in records if r["traversable_routes"] != 7),None),
            first_resource_change_tick=next((r["tick"] for r in records if r["accessible_resource_nodes"] != 5),None),
            adaptation_disaster_ids=[event["disaster_id"] for event in result.get("adaptation_events",[])]))


def check(out, binary):
    declaration = json.loads((out/"declaration.json").read_text())
    design = declaration.get("design", "initial")
    if design not in DESIGNS:
        raise ValueError("unknown reference design")
    if (declaration["cells"] != [list(c) for c in planned_cells(design)] or declaration["settings"] != SETTINGS
            or declaration["cards"] != CARDS or declaration["binary_sha256"] != sha(binary)
            or declaration["configs"] != {c:sha(ROOT/"episodes"/f"{c}.toml") for c in [OFF,*CARDS.values()]}):
        raise ValueError("reference design or build differs")
    rows = [json.loads(line) for line in (out/"rows.jsonl").read_text().splitlines()]
    for row in rows:
        if "error" in row:
            continue
        directory = (out/row["artifact_directory"]).resolve()
        directory.relative_to(out.resolve())
        cell = tuple(row[key] for key in ("config","controller","k"))
        if row["scope"] != "per_agent" or row["command"] != cell_command(cell,row["seed"],directory):
            raise ValueError("reference controller differs")
        results = [json.loads(line.removeprefix("RESULT_JSON: ")) for line in (directory/"runner.log").read_text().splitlines()
                   if line.startswith("RESULT_JSON: ")]
        if len(results) != 1:
            raise ValueError("missing unique reference result")
        result = results[0]
        with (ROOT/"episodes"/f"{row['config']}.toml").open("rb") as handle:
            horizon = tomllib.load(handle)["max_ticks"]
        if (any(row[key] != result.get(key) for key in ("config","seed","outcome","survival_ticks"))
                or type(row["survival_ticks"]) is not int or not 0 <= row["survival_ticks"] <= horizon
                or row["survival_fraction"] != row["survival_ticks"]/horizon):
            raise ValueError("reference outcome differs")
        cadence, scientists = check_artifacts(directory,row,result)
        if (row["cadence"] != cadence or row["cadence_by_scientist"] != json.loads(json.dumps(scientists))
                or row["readouts"] != readouts(directory,row,result)):
            raise ValueError("reference evidence readout differs")
    report = evaluate(rows, design=design)
    if report != json.loads((out/"report.json").read_text()):
        raise ValueError("reference gates differ")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--design", choices=tuple(DESIGNS), default="initial")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--plan-only", action="store_true")
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error("workers must be positive")
    out, binary = args.out_dir.resolve(), args.sim_binary.resolve()
    cells = planned_cells(args.design)
    if args.plan_only:
        print(json.dumps(dict(cells=cells, cards=CARDS, settings=SETTINGS, design=args.design, model_calls=0),indent=2))
        return 0
    if args.check:
        if json.loads((out/"declaration.json").read_text()).get("design", "initial") != args.design:
            parser.error("--design differs from the retained reference declaration")
        report = check(out,binary)
    else:
        out.mkdir(parents=True,exist_ok=False)
        (out/"declaration.json").write_text(json.dumps(dict(cells=cells,cards=CARDS,settings=SETTINGS,design=args.design,
            binary_sha256=sha(binary),configs={c:sha(ROOT/"episodes"/f"{c}.toml") for c in [OFF,*CARDS.values()]},
            runner_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
            model_calls=0,model_confirmation_admitted=False),indent=2)+"\n")
        def run(cell):
            row = run_cell(cell[:3],cell[3],out=out,binary=binary)
            if "error" not in row:
                directory = out/row["artifact_directory"]
                result = next(json.loads(line.removeprefix("RESULT_JSON: ")) for line in (directory/"runner.log").read_text().splitlines()
                              if line.startswith("RESULT_JSON: "))
                row["readouts"] = readouts(directory,row,result)
            return row
        rows = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool, (out/"rows.jsonl").open("x") as stream:
            for future in as_completed([pool.submit(run,cell) for cell in cells]):
                row = future.result()
                rows.append(row)
                stream.write(json.dumps(row,sort_keys=True)+"\n")
                stream.flush()
                print(row["config"],row["controller"],row["seed"],row.get("survival_fraction"),row.get("error",""),flush=True)
        report = evaluate(rows, design=args.design)
        (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
    return int(report["status"] == "incomplete")


if __name__ == "__main__":
    raise SystemExit(main())
