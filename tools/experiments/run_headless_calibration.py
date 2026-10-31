#!/usr/bin/env python3
"""Free, bounded reference calibration on existing headless research scenarios.

Retain commands, metrics and actions for audit. A failed practical-effect or
holding-policy gate is a negative calibration result, not permission for a
model campaign. This command never invokes a model provider.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shlex
import statistics
import struct
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.experiments.analyze_level_matrix import bootstrap_mean_ci
from tools.experiments.behavior_metrics import cadence_features_bin, read_bin
from tools.decode_metrics import read_records
from openreward.server import (
    MoveParams, GatherParams, ProcessParams, DepositParams, RepelParams, QuarantineParams,
)
from tools.probes.p3.run_calib import controller_flags as fauna_flags
from tools.probes.p4.run_calib import controller_flags as corruption_flags

SEEDS = list(range(101, 131))
SETTINGS = {"scope": "per_agent", "jitter_cv": .5, "expert_median_min": .9,
            "bootstrap_seed": 7101, "bootstrap_repeats": 2000, "round": 1,
            "model_calls": 0, "cost_usd": 0}
PARAMETERS = {"move_to": MoveParams, "gather": GatherParams, "process": ProcessParams,
              "deposit": DepositParams, "repel": RepelParams, "quarantine": QuarantineParams}


# Every effect is expert minus naive survival. The second timing policy changes
# only the command gap; all other paired policies use one common budget.
SUITES = {
    "timing": {"cells": [("econ_m133_b50_1x", "fauna:v1", 16),
                           ("econ_m133_b50_1x", "fauna:v1", 64)],
               "expert": 0, "naive": 1, "minimum_effect": .10},
    "joint_action": {"cells": [("levm3_1x", "fauna:R", 16),
                                 ("levm3_1x", "fauna:W", 16),
                                 ("scalem3_1x", "fauna:v1", 16)],
                     "expert": 0, "naive": 1, "minimum_effect": .03},
    "communication": {"cells": [("foglev_1x", "fauna:Rc", 16),
                                  ("foglev_1x", "fauna:Rm", 16),
                                  ("foglev_1x", "fauna:Wm", 16),
                                  ("foglev_1x", "fauna:Rs", 16),
                                  ("fogm3_1x", "fauna:Rc", 16),
                                  ("fogm3_1x", "fauna:Rm", 16)],
                      "expert": 0, "naive": 1, "minimum_effect": .03},
    "stalkers": {"cells": [("stkm2_1x", "fauna:T", 32),
                             ("stkm2_1x", "fauna:v2", 32),
                             ("econ_m133_b50_1x", "fauna:v2", 32)],
                 "expert": 0, "naive": 1, "minimum_effect": .03},
    "unreliable_teammate": {"cells": [("corrm3quiet_1x", "corruption:D2", 24),
                                       ("corrm3quiet_1x", "corruption:B", 24),
                                       ("corrm3quiet_1x", "corruption:O", 24),
                                       ("corrm3quietnull_1x", "corruption:D2", 24),
                                       ("corrm3quietnull_1x", "corruption:B", 24)],
                            "expert": 0, "naive": 1, "minimum_effect": .05},
}


def flags(policy):
    family, name = policy.split(":", 1)
    return fauna_flags(name) if family == "fauna" else corruption_flags(name)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cell_command(cell, seed, directory, *, scope="per_agent"):
    if scope not in ("global", "per_agent"):
        raise ValueError("command scope must be global or per_agent")
    config, policy, k = cell
    return [sys.executable, str(ROOT / "tools/baselines/heuristic_agent.py"),
        "--config", config, "--seed", str(seed), "--synchronous", "--no-realtime",
        "--max-steps", "40000", "--action-interval-ticks", str(k),
        "--action-interval-jitter-cv", "0.5", "--action-interval-scope", scope,
        "--action-log", str(directory / "actions.jsonl"), *flags(policy)]


def check_artifacts(directory, row, result):
    """Bind useful action/metrics evidence to this episode and recompute cadence."""
    config, seed, k = row["config"], row["seed"], row["k"]
    with (ROOT / "episodes" / f"{config}.toml").open("rb") as handle:
        agent_count = tomllib.load(handle)["agents"]["count"]
    if type(row.get("returncode")) is not int or row["returncode"] != 0:
        raise ValueError("recorded controller did not exit successfully")
    records = [json.loads(line) for line in (directory / "actions.jsonl").read_text().splitlines()]
    actions, auxiliary = [], []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("malformed action record")
        if "record_type" not in record:
            actions.append(record)
        elif (record["record_type"] == "action"
                and record.get("action_name") in {"send_message", "read_inbox"}
                and isinstance(record.get("message_receipts" if record["action_name"] == "send_message"
                                              else "inbox_rendered"), list)
                and type(record.get("tick")) is int
                and type(record.get("agent_id")) is int):
            auxiliary.append(record)
        else:
            raise ValueError("unsupported auxiliary action record")
    if not actions or len(actions) != result.get("steps"):
        raise ValueError("missing or inconsistent action records")
    previous_tick = 0
    for step, action in enumerate(actions, 1):
        if (not isinstance(action, dict) or action.get("config") != config
                or action.get("seed") != seed or action.get("step") != step
                or type(action.get("tick")) is not int
                or action["tick"] < max(1, previous_tick)
                or type(action.get("agent_id")) is not int or action["agent_id"] < 0
                or action.get("action_name") not in {*PARAMETERS, "noop"}
                or action.get("synchronous") is not True
                or action.get("action_interval_ticks") != k
                or action.get("action_interval_jitter_cv") != .5):
            raise ValueError("action records differ from declared episode")
        if action["action_name"] == "noop":
            if action.get("params") not in (None, {}):
                raise ValueError("noop has unexpected action parameters")
        else:
            params = PARAMETERS[action["action_name"]].model_validate(action.get("params"), strict=True)
            if params.agent_id != action["agent_id"]:
                raise ValueError("action parameters name a different scientist")
        previous_tick = action["tick"]
    gate = result.get("gate") or {}
    if (row.get("scope") not in ("global", "per_agent") or result.get("synchronous") is not True
            or result.get("action_interval_ticks") != k
            or result.get("action_interval_jitter_cv") != .5
            or gate.get("scope") != row["scope"] or gate.get("nominal_interval_k") != k
            or gate.get("nominal_jitter_cv") != .5 or gate.get("jitter_seed") != seed
            or row.get("realized_mean_gap") != gate.get("realized_mean_gap")):
        raise ValueError("controller metadata differs from declared interface or budget")
    metrics = directory / "metrics.bin"
    size, frames = metrics.stat().st_size, 0
    with metrics.open("rb") as stream:
        while stream.tell() < size:
            header = stream.read(4)
            if len(header) != 4:
                raise ValueError("truncated metrics frame")
            length = struct.unpack("<I", header)[0]
            if not length or stream.tell() + length > size:
                raise ValueError("truncated or empty metrics frame")
            stream.seek(length, 1)
            frames += 1
    arrays = read_bin(metrics)
    valid_records = 0
    for record in read_records(metrics):
        agents = record.get("per_agent")
        if (type(record.get("tick")) is not int or not isinstance(agents, list)
                or len(agents) != agent_count
                or any(not isinstance(agent, dict) or type(agent.get("agent_id")) is not int
                       or agent.get("action_type") not in {"move", "noop", "gather", "process", "deposit",
                                                           "repel", "quarantine", "send_message"}
                       for agent in agents)
                or sorted(agent["agent_id"] for agent in agents) != list(range(agent_count))):
            raise ValueError("metrics lack complete scientist action records")
        valid_records += 1
    if (arrays is None or frames < row["survival_ticks"]
            or valid_records != frames
            or arrays["tick"].tolist() != list(range(1, frames + 1))
            or not len(arrays["agent_ids"])
            or any(action["agent_id"] not in arrays["agent_ids"]
                   or not 1 <= action["tick"] <= frames for action in [*actions, *auxiliary])):
        raise ValueError("metrics do not cover the recorded episode")
    # Metrics can continue during terminal score delivery. Preserve that tail
    # in the archive, but measure behavior only through the scored episode.
    scored = {"agent_ids": arrays["agent_ids"],
              "tick": arrays["tick"][:row["survival_ticks"]],
              "action": arrays["action"][:, :row["survival_ticks"]]}
    cadence, scientists = cadence_features_bin(scored)
    cadence["post_score_dispatches"] = sum(action["tick"] > row["survival_ticks"] for action in actions)
    cadence["post_score_metric_ticks"] = frames - row["survival_ticks"]
    cadence["auxiliary_message_records"] = len(auxiliary)
    return cadence, scientists


def run_cell(cell, seed, *, out, binary, scope="per_agent"):
    config, policy, k = cell
    slug = f"{config}_{policy.replace(':', '-')}_k{k}_s{seed}"
    if scope != "per_agent":
        slug += "_" + scope
    directory = out / "artifacts" / slug
    directory.mkdir(parents=True, exist_ok=False)
    command = cell_command(cell, seed, directory, scope=scope)
    env = dict(os.environ, THAW_SIM_BINARY=str(binary),
               THAW_METRICS_PATH=str(directory / "metrics.bin"),
               THAW_SIM_EXTRA_ARGS=shlex.join([
                   "--fauna-log", str(directory / "fauna.jsonl"),
                   "--corruption-log", str(directory / "corruption.jsonl")]))
    env.pop("THAW_METRICS_DIR", None)
    row = {"config": config, "controller": policy, "scope": scope,
           "k": k, "seed": seed, "command": command,
           "artifact_directory": str(directory.relative_to(out)), "cost_usd": 0.0}
    try:
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                text=True, timeout=300)
        (directory / "runner.log").write_text(result.stdout + result.stderr)
        row["returncode"] = result.returncode
        matches = [json.loads(line.removeprefix("RESULT_JSON: ")) for line in result.stdout.splitlines()
                   if line.startswith("RESULT_JSON: ")]
        if result.returncode or len(matches) != 1:
            raise ValueError("controller failed or did not produce one result")
        response = matches[0]
        with (ROOT / "episodes" / f"{config}.toml").open("rb") as handle:
            horizon = tomllib.load(handle)["max_ticks"]
        survival = response.get("survival_ticks")
        if response.get("outcome") not in ("win", "loss") or type(survival) is not int:
            raise ValueError(f"nonterminal reference outcome: {response.get('outcome')}")
        if not 0 <= survival <= horizon:
            raise ValueError("reference survival is outside its configured horizon")
        row.update(outcome=response["outcome"], survival_ticks=survival,
                   survival_fraction=survival / horizon,
                   realized_mean_gap=(response.get("gate") or {}).get("realized_mean_gap"))
        cadence, per_agent = check_artifacts(directory, row, response)
        row.update(cadence=cadence, cadence_by_scientist=per_agent)
    except (subprocess.TimeoutExpired, OSError, ValueError) as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
    return row


def evaluate(suite, rows, seeds):
    spec = SUITES[suite]
    indexed = {(row["config"], row["controller"], row["k"], row["seed"]): row for row in rows}
    if len(indexed) != len(rows):
        return {"status": "incomplete", "reason": "duplicate reference episodes"}
    cells = []
    for config, policy, k in spec["cells"]:
        selected = [indexed.get((config, policy, k, seed)) for seed in seeds]
        if any(row is None or "error" in row or row.get("outcome") not in ("win", "loss")
               or type(row.get("survival_fraction")) not in (int, float)
               or not 0 <= row["survival_fraction"] <= 1 for row in selected):
            return {"status": "incomplete", "reason": "missing or invalid reference episodes"}
        cells.append(selected)
    expert, naive = cells[spec["expert"]], cells[spec["naive"]]
    differences = [a["survival_fraction"] - b["survival_fraction"] for a, b in zip(expert, naive)]
    effect = statistics.mean(differences)
    interval = bootstrap_mean_ci(differences, .05, 7101, repeats=2000)
    lower = interval[0] if interval is not None else effect
    median = statistics.median(row["survival_fraction"] for row in expert)
    completion = any(row["outcome"] == "win" for row in expert)
    passed = effect >= spec["minimum_effect"] and lower > 0 and median >= .9 and completion
    return {"status": "reference_gate_passed" if passed else "gated_out",
        "minimum_effect": spec["minimum_effect"], "paired_seeds": len(seeds),
        "expert_minus_naive_mean": effect, "paired_interval_95": interval,
        "expert_median": median, "legal_completion_observed": completion,
        "model_confirmation_admitted": False,
        "remaining": "matched-control, identifiability and operating-range checks before model admission"}


def check_record(out, binary, *, rebuild=False):
    """Recompute gates and reject a false build/config or edited outcome match."""
    if rebuild and any((out / name).exists() for name in ("rows.initial.jsonl", "report.initial.json")):
        raise ValueError("initial readouts are already preserved; refusing another rebuild")
    declaration = json.loads((out / "declaration.json").read_text())
    if any(declaration.get(key) != value for key, value in SETTINGS.items()):
        raise ValueError("predeclared calibration settings changed")
    if (declaration["seeds"] != SEEDS or not declaration["suites"]
            or set(declaration["suites"]) - set(SUITES)):
        raise ValueError("predeclared calibration seeds or suites changed")
    expected_cells = sorted({(*cell, seed) for name in declaration["suites"]
                             for cell in SUITES[name]["cells"] for seed in SEEDS})
    if declaration["cells"] != [list(cell) for cell in expected_cells]:
        raise ValueError("predeclared calibration cells changed")
    if set(declaration["configs"]) != {cell[0] for cell in expected_cells}:
        raise ValueError("predeclared config coverage changed")
    if declaration["binary_sha256"] != sha(binary):
        raise ValueError("calibration simulator differs from the recorded binary")
    for config, digest in declaration["configs"].items():
        if sha(ROOT / "episodes" / f"{config}.toml") != digest:
            raise ValueError(f"calibration config changed: {config}")
    expected_specs = json.loads(json.dumps({name: SUITES[name] for name in declaration["suites"]}))
    if declaration["suites"] != expected_specs:
        raise ValueError("predeclared calibration rules changed after the run")
    rows = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines() if line.strip()]
    keys = [(row["config"], row["controller"], row["k"], row["seed"]) for row in rows]
    if len(keys) != len(set(keys)) or set(keys) != {tuple(cell) for cell in declaration["cells"]}:
        raise ValueError("calibration rows do not match the declared cells")
    for row in rows:
        if row.get("scope") != declaration["scope"]:
            raise ValueError("calibration scope differs from its declaration")
        if "error" in row and (not rebuild or row.get("returncode") != 0):
            continue
        directory = (out / row["artifact_directory"]).resolve()
        directory.relative_to(out.resolve())
        if row.get("command") != cell_command((row["config"], row["controller"], row["k"]), row["seed"], directory):
            raise ValueError("recorded command differs from declared controller")
        text = (directory / "runner.log").read_text()
        results = [json.loads(line.removeprefix("RESULT_JSON: ")) for line in text.splitlines()
                   if line.startswith("RESULT_JSON: ")]
        if len(results) != 1:
            raise ValueError("missing unique recorded controller result")
        result = results[0]
        with (ROOT / "episodes" / f"{row['config']}.toml").open("rb") as handle:
            horizon = tomllib.load(handle)["max_ticks"]
        if (result.get("config") != row["config"] or result.get("seed") != row["seed"]
                or result.get("outcome") != row.get("outcome")
                or result.get("survival_ticks") != row.get("survival_ticks")
                or row.get("survival_fraction") != row["survival_ticks"] / horizon):
            raise ValueError("calibration row differs from the recorded controller result")
        for artifact in ("actions.jsonl", "metrics.bin"):
            if not (directory / artifact).is_file():
                raise ValueError(f"missing calibration artifact: {artifact}")
        cadence, per_agent = check_artifacts(directory, row, result)
        scientists = json.loads(json.dumps(per_agent))
        if rebuild:
            if "error" in row:
                row["initial_validation_error"] = row.pop("error")
            row.update(cadence=cadence, cadence_by_scientist=scientists)
        elif row.get("cadence") != cadence or row.get("cadence_by_scientist") != scientists:
            raise ValueError("recorded cadence differs from simulator metrics")
    report = {name: evaluate(name, rows, declaration["seeds"]) for name in declaration["suites"]}
    if rebuild:
        for current, preserved in (("rows.jsonl", "rows.initial.jsonl"), ("report.json", "report.initial.json")):
            with (out / preserved).open("xb") as handle:
                handle.write((out / current).read_bytes())
        (out / "rows.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    elif report != json.loads((out / "report.json").read_text()):
        raise ValueError("calibration report differs from recomputed gates")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--suites", nargs="+", choices=sorted(SUITES), default=list(SUITES))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--plan-only", action="store_true")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true",
                        help="verify an existing record without running controllers")
    modes.add_argument("--rebuild-readouts", action="store_true",
                       help="recompute retained evidence after an analysis repair, preserving initial readouts")
    parser.add_argument("--require-reference-pass", action="store_true",
                        help="exit nonzero for a gated-out reference; never grants model admission")
    args = parser.parse_args(argv)
    if args.check or args.rebuild_readouts:
        report = check_record(args.out_dir.resolve(), args.sim_binary.resolve(), rebuild=args.rebuild_readouts)
        print(json.dumps(report, indent=2))
        selected = [report[name] for name in args.suites if name in report]
        if len(selected) != len(args.suites):
            parser.error("requested suites are absent from the calibration record")
        return int(any(row["status"] != "reference_gate_passed" if args.require_reference_pass
                       else row["status"] == "incomplete" for row in selected))
    seeds = SEEDS
    cells = sorted({(*cell, seed) for suite in args.suites for cell in SUITES[suite]["cells"] for seed in seeds})
    if args.workers < 1:
        parser.error("workers must be positive")
    if args.plan_only:
        print(json.dumps({"suites": args.suites, "cells": cells, "cost_usd": 0}, indent=2))
        return 0
    out = args.out_dir.resolve()
    binary = args.sim_binary.resolve()
    out.mkdir(parents=True, exist_ok=False)
    declaration = {"seeds": seeds, "suites": {name: SUITES[name] for name in args.suites},
        "binary_sha256": sha(binary), "configs": {name: sha(ROOT / "episodes" / f"{name}.toml")
            for name in sorted({cell[0] for cell in cells})}, "cells": cells,
        **SETTINGS,
        "runner_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()}
    (out / "declaration.json").write_text(json.dumps(declaration, indent=2) + "\n")
    rows = []
    with (out / "rows.jsonl").open("x") as stream, ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_cell, cell[:3], cell[3], out=out, binary=binary) for cell in cells]
        for future in as_completed(futures):
            row = future.result()
            rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            stream.flush()
            print(row["config"], row["controller"], row["k"], row["seed"],
                  row.get("survival_fraction"), row.get("error", ""), flush=True)
    report = {suite: evaluate(suite, rows, seeds) for suite in args.suites}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return int(any(row["status"] != "reference_gate_passed" if args.require_reference_pass
                   else row["status"] == "incomplete" for row in report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
