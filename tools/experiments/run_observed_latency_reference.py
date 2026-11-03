#!/usr/bin/env python3
"""Free operating-range diagnostic using frozen, audited hosted delay sources.

Protect the claim that a scripted reference holds at a stated sampled clock:
bind each source pool, independent sampler seed, actual draw, command and replay.
This does not admit a benchmark, estimate model quality or spend model dollars.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.baselines.decision_timing import validate_clock_input
from tools.baselines.llm_pricing import call_cost_usd
from tools.experiments.episode_metrics import dispatch_actions_for_trace
from tools.experiments.clock_source_probe import cells, load_source_plan
from tools.experiments.clock_source_probe import validate_sdk_receipts, validate_clock_schedule
from tools.experiments.build_injected_latency import build_pool
from tools.experiments.run_headless_calibration import sha

CONFIG = "econ_m133_b50_1x"
SEEDS = tuple(range(501, 507))
RATES = (8, 16, 32)
POLICY = "heuristic"
MAX_STEPS = 20000
REPLAY_FIELDS = ("end","checks","references","commands","results_compared",
                 "command_mismatch_count","landing_mismatch_count","passed")


def read(path):
    return json.loads(path.read_text())


def planned_cells():
    return [dict(**cell, rate=rate, seed=seed, sampler_seed=seed+1000)
            for cell in cells() for rate in RATES for seed in SEEDS]


def command(cell, directory, pool):
    return [sys.executable, str(ROOT/"tools/baselines/llm_agent.py"),
        "--provider", "fake", "--model", cell["model"], "--config", cell.get("config", CONFIG),
        "--seed", str(cell["seed"]), "--synchronous", "--no-realtime",
        "--sync-tool-mode", "nonblocking", "--architecture", cell["architecture"],
        "--fake-policy", cell.get("policy", POLICY), "--fake-latency-ms", "0", "--condition-header", "off",
        "--max-steps", str(cell.get("max_steps", MAX_STEPS)), "--max-steps-scope", "team",
        "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
        "--mantle-context-budget", "120000", "--mantle-summary-max-output-tokens", "4000",
        "--max-output-tokens", "1024", "--reasoning-effort", "medium",
        "--latency-replay-rate", str(cell["rate"]), "--sample-model-latency-only",
        "--injected-latency-file", str(pool), "--injected-latency-seed", str(cell["sampler_seed"]),
        "--final-snapshot", "on", "--step-log", str(directory/"trace.jsonl"),
        "--condition-id", directory.name, "--run-id", "free-observed-delay/"+directory.name] + (
            ["--world-details"] if cell.get("world_details",False) else [])


def validate_draws(records, cell, pool):
    header = records[0]
    expected = dict(context_budget_tokens=120000,dispatch_mode="nonblocking",max_steps=cell.get("max_steps", MAX_STEPS),
        max_steps_scope="team",clock_mode="injected_latency",cache_mode="explicit",
        conversation_mode="stateless",summary_max_output_tokens=4000,max_output_tokens=1024,
        injected_latency_n=pool["n"],latency_replay_rate=cell["rate"])
    agent_count = cell.get("agent_count", 2)
    if (type(agent_count) is not int or agent_count < 1
            or header.get("agent_count", 2) != agent_count
            or header.get("architecture") != cell["architecture"] or header.get("seed") != cell["seed"]
            or header.get("config") != cell.get("config", CONFIG) or header.get("provider", "fake") != "fake"
            or header.get("api_model") != cell["model"]
            or header.get("injected_latency_seed") != cell["sampler_seed"]
            or header.get("injected_latency_sha256") != pool["values_sha256"]
            or any(header.get(k) != v for k,v in expected.items())):
        raise ValueError("sampled reference instrument differs")
    seats = [-1] if cell["architecture"] == "centralized" else list(range(agent_count))
    samplers = {seat:random.Random(cell["sampler_seed"] if seat == -1
                else f"{cell['sampler_seed']}:{seat}") for seat in seats}
    carries = dict.fromkeys(seats,0.0)
    count = 0
    for row in records[1:]:
        if row.get("clock_billed") is not None and type(row["clock_billed"]) is not bool:
            raise ValueError("sampled reference billing flag is not boolean")
        if row.get("clock_billed") is not True:
            continue
        seat = -1 if cell["architecture"] == "centralized" else row["agent_id"]
        clock = row["clock_input"]
        ticks = validate_clock_input(clock)
        if (clock.get("sampled") is not True or clock["rate_hz"] != cell["rate"]
                or clock["carry_before"] != carries[seat]
                or row.get("provider") != "fake"
                or clock["applied_ms"] != samplers[seat].choice(pool["values_ms"])
                or type(row.get("latency_advanced_ticks")) is not int
                or row.get("latency_advanced_ticks") != ticks):
            raise ValueError("sampled reference draw, carry or billed ticks differ")
        carries[seat] = clock["carry_after"]
        count += 1
    if not count:
        raise ValueError("sampled reference has no billed windows")
    return count


def cadence(records, survival, agent_count=2):
    actions = dispatch_actions_for_trace(records)
    commands = [r for r in records if r.get("dispatched") is True
                and r.get("action_name") in actions | {"noop"}
                and r["tick_before"] <= survival]
    def group(rows):
        ticks = [r["tick_before"] for r in rows]
        gaps = [b-a for a,b in zip(ticks,ticks[1:])]
        if any(g < 0 for g in gaps):
            raise ValueError("reference commands are out of order")
        return dict(commands=len(rows), noop_commands=sum(r["action_name"] == "noop" for r in rows),
                    command_gap_median=statistics.median(gaps) if gaps else None)
    return dict(team=group(commands), scientists={str(a):group([r for r in commands if r["agent_id"] == a])
                                                for a in range(agent_count)})


def checked(cmd, env, log):
    result = subprocess.run(cmd,cwd=ROOT,env=env,text=True,capture_output=True,timeout=300)
    log.write_text(result.stdout+result.stderr)
    if result.returncode:
        raise ValueError(f"free reference command failed: {result.returncode}; "
                         f"command={cmd!r}; output={(result.stdout + result.stderr)[-3000:]}")
    return result.stdout



def source_identities_match(actual, recorded):
    """Compare validated sources and a bijective mapping of their roots."""
    if set(actual) != set(recorded):
        return False
    forward, reverse = {}, {}
    for key in actual:
        old, new = recorded[key], actual[key]
        if ({k: v for k, v in new.items() if k != 'source_batch'} !=
                {k: v for k, v in old.items() if k != 'source_batch'}):
            return False
        old_root, new_root = old.get('source_batch'), new.get('source_batch')
        if not isinstance(old_root, str) or not isinstance(new_root, str):
            return False
        if ((old_root in forward and forward[old_root] != new_root)
                or (new_root in reverse and reverse[new_root] != old_root)):
            return False
        forward[old_root], reverse[new_root] = new_root, old_root
    return True


def command_matches_relocated(recorded, expected):
    """Compare the original command while permitting only its local roots to move."""
    if (not isinstance(recorded, list) or len(recorded) != len(expected) or len(recorded) < 2
            or not all(isinstance(item, str) for item in recorded)
            or not Path(recorded[0]).is_absolute() or not Path(recorded[0]).name.startswith('python')
            or not Path(recorded[1]).is_absolute()
            or Path(recorded[1]).parts[-3:] != ('tools', 'baselines', 'llm_agent.py')):
        return False
    relocatable = {'--injected-latency-file': 2, '--step-log': 3}
    roots = {}
    for index in range(2, len(expected)):
        previous = expected[index - 1]
        if previous in relocatable:
            count = relocatable[previous]
            path = Path(recorded[index])
            if not path.is_absolute() or path.parts[-count:] != Path(expected[index]).parts[-count:]:
                return False
            roots[previous] = path.parents[count - 1]
        elif recorded[index] != expected[index]:
            return False
    return set(roots) == set(relocatable) and len(set(roots.values())) == 1


def inspect_cell(directory, cell, pool_path):
    results = [json.loads(l.removeprefix("RESULT_JSON: ")) for l in (directory/"runner.log").read_text().splitlines()
               if l.startswith("RESULT_JSON: ")]
    if len(results) != 1:
        raise ValueError("missing or ambiguous reference result")
    result = results[0]
    records = [json.loads(l) for l in (directory/"trace.jsonl").read_text().splitlines()]
    draws = validate_draws(records,cell,read(pool_path))
    config = cell.get("config", CONFIG)
    from openreward.sim_manager import episode_config_candidates
    config_path = next((Path(p) for p in episode_config_candidates(config, ROOT) if Path(p).is_file()), None)
    if config_path is None:
        raise ValueError("reference episode config is missing")
    with config_path.open("rb") as handle:
        horizon = tomllib.load(handle)["max_ticks"]
    scenario = cell.get("scenario", False)
    if type(scenario) is not bool:
        raise ValueError("reference scenario flag must be boolean")
    terminal_outcomes = ("win", "loss", "partial") if scenario else ("win", "loss")
    if (result["config"] != config or result["seed"] != cell["seed"]
            or result.get("architecture") != cell["architecture"]
            or result.get("max_steps_scope") != "team" or result.get("clock_mode") != "injected_latency"
            or type(result.get("survival_ticks")) is not int or not 0 <= result["survival_ticks"] <= horizon
            or result.get("outcome") not in (*terminal_outcomes,"max_steps_reached","action_budget_exhausted","wall_budget_exhausted")
            or (result["outcome"] == "win" and result["survival_ticks"] != horizon)
            or result["clock_diagnostics"]["charges_match"] is not True
            or result["clock_diagnostics"]["precise_inputs_match"] is not True
            or result["clock_diagnostics"].get("invalid_rows") != 0
            or result["clock_diagnostics"].get("missing_clock_inputs") != 0
            or result["clock_diagnostics"].get("precise_input_rows") != draws):
        raise ValueError("reference result or clock accounting differs")
    last = records[-1]
    censored = result["outcome"] not in terminal_outcomes
    if censored:
        snapshot = result.get("final_snapshot")
        if (not isinstance(snapshot,dict) or snapshot != last.get("final_snapshot")
                or snapshot.get("tick") != result["survival_ticks"]
                or last.get("action_name") != "final_state" or last.get("tick_after") != result["survival_ticks"]):
            raise ValueError("capped reference lacks consistent final snapshot and achieved tick")
    elif (result.get("mode") != ("scenario" if scenario else "endurance") or last.get("action_name") != "terminal_state"
            or last.get("tick_after") != result["survival_ticks"]
            or last.get("action_result") != "terminal_"+result["outcome"]):
        raise ValueError("terminal reference lacks its complete score reference")
    return dict(outcome=result["outcome"],survival_ticks=result["survival_ticks"],
                survival_fraction=result["survival_ticks"]/horizon,
                censored=censored,
                billed_windows=draws,cadence=cadence(records,result["survival_ticks"], cell.get("agent_count", 2)))


def replay_command(directory, binary, output):
    return [sys.executable,str(ROOT/"tools/seat/replay_session.py"),
        str(directory/"trace.jsonl"),"--result",str(directory/"runner.log"),
        "--metrics",str(directory/"metrics.bin"),"--sim-binary",str(binary),"--out",str(output)]


def validate_replay(replay, observed):
    required = {"metrics","snapshot"} if observed["censored"] else {"metrics","score"}
    if (replay.get("passed") is not True or replay.get("results_compared") is not True
            or replay.get("command_mismatch_count") != 0 or replay.get("landing_mismatch_count") != 0
            or replay.get("end") != dict(kind="stopped" if observed["censored"] else "terminal",
                                         tick=observed["survival_ticks"])
            or not required.issubset(replay.get("references",[]))
            or any(replay.get("checks",{}).get(k,{}).get("match") is not True for k in required)):
        raise ValueError("reference replay lacks exact commands, scored horizon or required world references")


def run_cell(cell, out, binary):
    name = f"{cell['condition']}_hz{cell['rate']}_s{cell['seed']}"
    directory = out/"artifacts"/name
    directory.mkdir(parents=True,exist_ok=False)
    pool_path = out/"sources"/(cell["condition"]+".json")
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory/"metrics.bin"))
    for key in ("THAW_SIM_EXTRA_ARGS","THAW_METRICS_DIR"):
        env.pop(key,None)
    cmd = command(cell,directory,pool_path)
    row = dict(**cell,command=cmd,artifact_directory=str(directory.relative_to(out)),
               model_calls=0,cost_usd=0,tokens_are_synthetic=True)
    try:
        checked(cmd,env,directory/"runner.log")
        observed = inspect_cell(directory,cell,pool_path)
        checked(replay_command(directory,binary,directory/"replay.json"),env,directory/"replay.log")
        replay = read(directory/"replay.json")
        validate_replay(replay,observed)
        row.update(**observed,replay_passed=True)
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
    return row


def source_responses(rows):
    responses = [r for r in rows if r.get("model_response") is True]
    billed = [r for r in rows if r.get("clock_billed") is True]
    if (not billed or len(responses) != len(billed)
            or any(r.get("model_response") is not True or r.get("provider") != "mantle"
                   or r.get("sdk_request_issued") is not True for r in billed)
            or any(r.get("clock_billed") is not True for r in responses)):
        raise ValueError("every source window must have one issued successful hosted response")
    return responses


def source_outcome(summary, result):
    outcome = result.get("outcome")
    normalized = "action_budget_exhausted" if outcome == "max_steps_reached" else outcome
    censored = outcome not in ("win","loss")
    if (outcome not in ("win","loss","max_steps_reached","action_budget_exhausted",
                        "seat_model_budget_exhausted","wall_budget_exhausted")
            or type(result.get("survival_ticks")) is not int
            or type(summary.get("survival_ticks")) is not int
            or summary["survival_ticks"] != result["survival_ticks"]
            or summary.get("outcome") != normalized or summary.get("censored") is not censored):
        raise ValueError("source outcome, censoring or prefix tick differs from its raw result")
    return dict(outcome=outcome,survival_ticks=result["survival_ticks"],censored=censored)


def validate_source(directory, cell, plan, pool, replay_path, binary):
    traces = list(directory.rglob("traces/*.jsonl"))
    if len(traces) != 1:
        raise ValueError("source must retain one raw first-attempt trace")
    trace = traces[0]
    log = trace.parent.parent/"logs"/(trace.stem+".log")
    rows = [json.loads(l) for l in trace.read_text().splitlines()]
    summaries = [json.loads(l) for l in (directory/"summary.jsonl").read_text().splitlines()]
    results = [json.loads(l.removeprefix("RESULT_JSON: ")) for l in log.read_text().splitlines()
               if l.startswith("RESULT_JSON: ")]
    if len(summaries) != 1 or len(results) != 1:
        raise ValueError("source first attempt is missing or ambiguous")
    header,summary,result = rows[0],summaries[0],results[0]
    observed = source_outcome(summary,result)
    responses = source_responses(rows)
    if (len(responses) != pool["n"]
            or len(responses) != result["clock_diagnostics"].get("precise_input_rows")):
        raise ValueError("source SDK responses and clock-window denominators differ")
    expected = dict(config=CONFIG,seed=plan.seed,architecture=cell["architecture"],api_model=cell["model"],
        config_sha256=sha(ROOT/"episodes"/(CONFIG+".toml")),dispatch_mode="nonblocking",
        clock_mode="latency_replay",latency_replay_rate=8,context_budget_tokens=120000,
        max_steps=4000,max_steps_scope="team",conversation_mode="stateless",cache_mode="explicit",
        max_output_tokens=1024,summary_max_output_tokens=4000,reasoning_effort="medium",
        capture_sdk_requests=True,settle_request_usage=True,request_allowance_usd=15)
    if (any(header.get(k) != v for k,v in expected.items())
            or summary.get("attempt") != 1 or summary.get("infra_excluded") is not False
            or summary.get("request_allowance_accounting_verified") is not True
            or result.get("architecture") != cell["architecture"] or result.get("seed") != plan.seed
            or result.get("config") != CONFIG
            or any(r.get("provider") != "mantle" for r in rows if r.get("model_response"))):
        raise ValueError("source raw provider, instrument or accounting differs")
    validate_sdk_receipts(rows,result["request_allowance"],cell["model"],cell["architecture"],plan.allowance_usd)
    validate_clock_schedule(rows,result,cell["architecture"])
    fields = ("tokens_prompt","tokens_completion","tokens_cached","tokens_cache_write")
    totals = [sum(r.get(k,0) for r in responses) for k in fields]
    cost = call_cost_usd(cell["model"],*totals)
    if (any(summary.get(k) != v or result.get(k) != v for k,v in zip(fields,totals))
            or summary.get("pricing_basis") != "bedrock_list"
            or type(summary.get("cost_usd")) not in (int,float) or not math.isfinite(summary["cost_usd"])
            or not math.isclose(summary["cost_usd"],cost,rel_tol=0,abs_tol=1e-10)):
        raise ValueError("source team cost or token denominator differs from its receipts")
    rebuilt = build_pool(directory,cell["condition"],[plan.seed],model=cell["model"],billed_windows=True)
    for key in ("kind","model","source_traces","seeds","row_filter","source_architecture", "n","stats","values_ms","values_sha256"):
        if pool[key] != rebuilt[key]:
            raise ValueError("source pool differs from its actual measured windows")
    saved = read(replay_path)
    validate_replay(saved,observed)
    with tempfile.TemporaryDirectory(prefix="thaw-source-replay-") as temporary:
        output = Path(temporary)/"replay.json"
        cmd = [sys.executable,str(ROOT/"tools/seat/replay_session.py"),str(trace),"--result",str(log),
               "--sim-binary",str(binary),"--out",str(output)]
        checked(cmd,dict(os.environ,THAW_SIM_BINARY=str(binary)),output.with_suffix(".log"))
        fresh = read(output)
        validate_replay(fresh,observed)
        if any(saved.get(k) != fresh.get(k) for k in REPLAY_FIELDS):
            raise ValueError("saved source replay differs from fresh verification")


def prepare_sources(batches, out, binary):
    """Consume completed sources or explicit reviewed revalidation, never a failed attempt implicitly."""
    from tools.experiments.clock_source_probe import source_cells
    (out/"sources").mkdir(parents=True)
    identities = {}
    for source in batches:
        report = read(source/"report.json")
        plan = load_source_plan(source)
        if (report.get("provider") != "mantle" or report.get("model_confirmation_admitted") is not False
                or plan.name not in ("context-repair","sol-coverage")
                or report["simulator_sha256"] != sha(binary)):
            raise ValueError("source design, simulator or admission differs")
        if report["status"] == "passed":
            if plan.name != "sol-coverage":
                raise ValueError("this diagnostic requires the separately declared Sol source seed")
            expected = source_cells(plan)
            if [(r["condition"],r["status"]) for r in report["cells"]] != [(c["condition"],"passed") for c in expected]:
                raise ValueError("completed source batch has different cells")
            selected = [dict(**c,pool=c["condition"]+"/latency_pool.json",
                pool_sha256=r["readout"]["pool_sha256"]) for c,r in zip(expected,report["cells"])]
        elif report["status"] == "stopped":
            if plan.name != "context-repair":
                raise ValueError("only the reviewed Luna revalidation fills these sources")
            catalog = read(source/"revalidation/accepted_sources.json")
            if (catalog.get("source_only") is not True or catalog.get("model_confirmation_admitted") is not False
                    or catalog["original_report_sha256"] != sha(source/"report.json")
                    or catalog["original_batch_status"] != "stopped"
                    or catalog["simulator_sha256"] != sha(binary)
                    or [r["condition"] for r in catalog["sources"]] != [r["condition"] for r in report["cells"]]):
                raise ValueError("stopped source batch lacks matching explicit revalidation")
            selected = catalog["sources"]
            for accepted,original in zip(selected,report["cells"]):
                if (accepted.get("source_only") is not True or accepted.get("model_confirmation_admitted") is not False
                        or accepted.get("accepted_for_latency_sampling") is not True
                        or accepted["original_attempt_status"] != original["status"]):
                    raise ValueError("failed source cannot implicitly become a sampling source")
                for relative,digest in accepted["artifact_sha256"].items():
                    artifact=(source/relative).resolve();artifact.relative_to(source)
                    if sha(artifact) != digest:
                        raise ValueError("revalidated source bytes differ")
        else:
            raise ValueError("source campaign is still live or unverified")
        for selected_cell in selected:
            cell = next(c for c in cells() if c["condition"] == selected_cell["condition"])
            if (any(selected_cell.get(k) != v for k,v in cell.items()) or cell["condition"] in identities
                    or (cell["controller"] == "luna6m") != (plan.name == "context-repair")):
                raise ValueError("source identity differs or is duplicated")
            directory = source/cell["condition"]
            pool_path = (source/selected_cell["pool"]).resolve();pool_path.relative_to(source)
            pool = read(pool_path);manifest = read(directory/"manifest.json")
            expected_sha = (selected_cell["artifact_sha256"][selected_cell["pool"]]
                            if "artifact_sha256" in selected_cell else selected_cell["pool_sha256"])
            if (sha(pool_path) != expected_sha or pool["model"] != cell["model"]
                    or manifest.get("llm_instrument",{}).get("provider") != "mantle"
                    or pool["source_architecture"] != cell["architecture"] or pool["seeds"] != [plan.seed]
                    or manifest["runtime"]["simulator_sha256"] != sha(binary)
                    or pool["source_run_git_sha"] != manifest["git"]["commit"]):
                raise ValueError("source pool identity differs from its accepted readout")
            replay = source/selected_cell["replay"] if "replay" in selected_cell else directory/"source_replay.json"
            if "artifact_sha256" in selected_cell:
                traces = list(directory.rglob("traces/*.jsonl"))
                if len(traces) != 1 or selected_cell["trace"] != str(traces[0].relative_to(source)):
                    raise ValueError("revalidated source names another raw trace")
                required = {str(p.relative_to(source)) for p in (traces[0],
                    traces[0].parent.parent/"logs"/(traces[0].stem+".log"),directory/"summary.jsonl",
                    directory/"manifest.json",pool_path,replay)}
                if set(selected_cell["artifact_sha256"]) != required:
                    raise ValueError("revalidated source omits an artifact binding")
            validate_source(directory,cell,plan,pool,replay,binary)
            shutil.copyfile(pool_path,out/"sources"/(cell["condition"]+".json"))
            summaries = [json.loads(l) for l in (directory/"summary.jsonl").read_text().splitlines()]
            if len(summaries) != 1:
                raise ValueError("source summary is missing or ambiguous")
            identities[cell["condition"]] = dict(pool_sha256=sha(pool_path),
                source_batch=str(source),source_runner_commit=manifest["git"]["commit"],source_seed=plan.seed,
                source_team_cost_usd=summaries[0]["cost_usd"],original_batch_status=report["status"],
                source_censored=summaries[0]["censored"],source_outcome=summaries[0]["outcome"],
                source_survival_ticks=summaries[0]["survival_ticks"],source_billed_windows=pool["n"])
    if set(identities) != {c["condition"] for c in cells()}:
        raise ValueError("all four model/architecture sources are required before the free sweep")
    return identities


def summarize(rows):
    keys = [(r["condition"],r["rate"],r["seed"]) for r in rows]
    expected = {(r["condition"],r["rate"],r["seed"]) for r in planned_cells()}
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("sampled reference cells are missing, duplicated or different")
    failed = sum("error" in r for r in rows)
    groups = []
    def median_present(values):
        selected = [v for v in values if v is not None]
        return statistics.median(selected) if selected else None
    if not failed:
        for cell in cells():
            for rate in RATES:
                selected = [r for r in rows if r["condition"] == cell["condition"] and r["rate"] == rate]
                groups.append(dict(condition=cell["condition"],rate=rate,n=len(selected),
                    median_survival=statistics.median(r["survival_fraction"] for r in selected),
                    mean_survival_lower_bound=statistics.mean(r["survival_fraction"] for r in selected),
                    wins=sum(r["outcome"] == "win" for r in selected),
                    censored=sum(r["censored"] for r in selected),
                    median_team_command_gap=median_present(r["cadence"]["team"]["command_gap_median"]
                        for r in selected),
                    commands=sum(r["cadence"]["team"]["commands"] for r in selected)))
    return dict(status="complete" if not failed else "incomplete",episodes=len(rows),failed=failed,
                model_calls=0,cost_usd=0,model_confirmation_admitted=False,groups=groups)


def check(out, binary):
    declaration = read(out/"declaration.json")
    if (declaration["cells"] != planned_cells() or declaration["config"] != CONFIG
            or declaration["policy"] != POLICY or declaration["binary_sha256"] != sha(binary)
            or declaration["config_sha256"] != sha(ROOT/"episodes"/(CONFIG+".toml"))
            or declaration["model_calls"] != 0 or declaration["cost_usd"] != 0
            or declaration["model_confirmation_admitted"] is not False):
        raise ValueError("sampled reference design differs")
    if set(declaration["source_pools"]) != {c["condition"] for c in cells()}:
        raise ValueError("sampled reference sources are missing or different")
    for condition,identity in declaration["source_pools"].items():
        if sha(out/"sources"/(condition+".json")) != identity["pool_sha256"]:
            raise ValueError("frozen sampled source differs")
    with tempfile.TemporaryDirectory(prefix="thaw-reference-source-check-") as temporary:
        batches = sorted({Path(v["source_batch"]) for v in declaration["source_pools"].values()})
        if prepare_sources(batches,Path(temporary),binary) != declaration["source_pools"]:
            raise ValueError("recorded reference sources differ from revalidated raw inputs")
    rows = [json.loads(l) for l in (out/"rows.jsonl").read_text().splitlines()]
    result = summarize(rows)
    if result["status"] != "complete":
        raise ValueError("incomplete diagnostic cannot be verified as complete")
    with tempfile.TemporaryDirectory(prefix="thaw-reference-replay-") as temporary:
        for index,row in enumerate(rows):
            cell = next(c for c in planned_cells() if all(c[k] == row[k] for k in c))
            directory = (out/row["artifact_directory"]).resolve(); directory.relative_to(out)
            pool = out/"sources"/(cell["condition"]+".json")
            if (row.get("command") != command(cell,directory,pool) or row.get("model_calls") != 0
                    or row.get("cost_usd") != 0 or row.get("tokens_are_synthetic") is not True
                    or row.get("replay_passed") is not True
                    or any(row.get(k) != v for k,v in inspect_cell(directory,cell,pool).items())):
                raise ValueError("sampled reference readout differs from raw evidence")
            observed = inspect_cell(directory,cell,pool)
            saved = read(directory/"replay.json")
            validate_replay(saved,observed)
            output = Path(temporary)/f"{index}.json"
            env = dict(os.environ,THAW_SIM_BINARY=str(binary))
            checked(replay_command(directory,binary,output),env,output.with_suffix(".log"))
            fresh = read(output)
            validate_replay(fresh,observed)
            if any(saved.get(k) != fresh.get(k) for k in REPLAY_FIELDS):
                raise ValueError("saved reference replay differs from fresh verification")
    if result != read(out/"report.json"):
        raise ValueError("sampled reference report differs")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-batch",type=Path,action="append",required=True)
    parser.add_argument("--out-dir",type=Path,required=True)
    parser.add_argument("--sim-binary",type=Path,required=True)
    parser.add_argument("--workers",type=int,default=2)
    parser.add_argument("--plan-only",action="store_true")
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args(argv)
    if args.plan_only:
        print(json.dumps(dict(config=CONFIG,policy=POLICY,cells=planned_cells(),model_calls=0),indent=2))
        return 0
    out,binary = args.out_dir.resolve(),args.sim_binary.resolve()
    if args.check:
        print(json.dumps(check(out,binary),indent=2))
        return 0
    # Validate sources in a temporary sibling before publishing the run directory.
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix="thaw-reference-sources-") as temporary:
        staging = Path(temporary)
        identities = prepare_sources([p.resolve() for p in args.source_batch],staging,binary)
        out.mkdir(parents=True,exist_ok=False)
        shutil.copytree(staging/"sources",out/"sources")
    declaration = dict(config=CONFIG,policy=POLICY,cells=planned_cells(),source_pools=identities,
        binary_sha256=sha(binary),config_sha256=sha(ROOT/"episodes"/(CONFIG+".toml")),
        runner_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        model_calls=0,cost_usd=0,model_confirmation_admitted=False,
        limits=["Six development seeds, one oracle-fed scripted reference on a full-vision world.",
                "Independent draws from single source episodes, not chronological context or queue replay.",
                "Different controller scheduling, not a model architecture comparison or task admission."])
    (out/"declaration.json").write_text(json.dumps(declaration,indent=2)+"\n")
    rows = []
    with (out/"rows.jsonl").open("x") as stream, ThreadPoolExecutor(max_workers=args.workers) as workers:
        for future in as_completed([workers.submit(run_cell,c,out,binary) for c in planned_cells()]):
            row = future.result(); rows.append(row)
            stream.write(json.dumps(row,sort_keys=True)+"\n"); stream.flush()
            print(row["condition"],row["rate"],row["seed"],row.get("outcome"),row.get("error",""),flush=True)
    (out/"report.json").write_text(json.dumps(summarize(rows),indent=2)+"\n")
    return int(any("error" in r for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
