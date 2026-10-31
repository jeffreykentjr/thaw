#!/usr/bin/env python3
"""Audit the finite latency-source pilot, including censored and failed cells.

This record protects the source-pool and spend claims. It does not estimate
task performance or promote any mechanic to model confirmation.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.baselines.llm_pricing import call_cost_usd
from tools.experiments.behavior_metrics import dispatch_features_trace
from tools.experiments.build_injected_latency import build_pool
from tools.experiments.clock_source_probe import cells, controller_seat
from tools.experiments.run_level_matrix import (
    _ledger_state, ledger_committed_spend_usd, parse_result, read_ledger_rows,
)

HERE = Path(__file__).resolve().parent
COUNTS = ("tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write")
BATCH_PREFIX = "arxiv-clock-source-v1:"


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def percentile(values, proportion):
    return sorted(values)[max(0, math.ceil(proportion * len(values)) - 1)] if values else None


def audit_cell(entry):
    cell = next(c for c in cells() if c["condition"] == entry["condition"])
    directory = HERE / cell["condition"]
    summaries = rows(directory / "summary.jsonl")
    if len(summaries) != 1 or summaries[0]["attempt"] != 1:
        raise ValueError("the source record must retain exactly its declared first attempt")
    summary = summaries[0]
    traces = list((directory / cell["condition"] / "traces").glob("*.jsonl"))
    if len(traces) != 1:
        raise ValueError("missing or duplicate first-attempt source trace")
    trace = traces[0]
    records = rows(trace)
    header, steps = records[0], records[1:]
    responses = [row for row in steps if row.get("model_response")]
    billed = [row for row in steps if row.get("clock_billed") is True]
    totals = {key: sum(row.get(key, 0) or 0 for row in responses) for key in COUNTS}
    result, error = parse_result((trace.parent.parent / "logs" / (trace.stem + ".log")).read_text())
    if error:
        raise ValueError(error)
    for key, value in totals.items():
        if summary.get(key) != value or result.get(key) != value:
            raise ValueError(f"source token mismatch: {key}")
    cost = call_cost_usd(cell["model"], *totals.values())
    if not math.isclose(cost, summary["cost_usd"], abs_tol=1e-10):
        raise ValueError("known token cost differs from the attempt summary")
    manifest = json.loads((directory / "manifest.json").read_text())
    dispatch, per_scientist = dispatch_features_trace(steps, None)
    per_controller = {}
    for row in responses:
        seat = controller_seat(cell["architecture"], row)
        totals_seat = per_controller.setdefault(seat, dict.fromkeys(COUNTS, 0))
        for key in COUNTS:
            totals_seat[key] += row.get(key, 0) or 0
    for seat in per_controller.values():
        seat["modeled_cost_usd"] = call_cost_usd(cell["model"], *(seat[key] for key in COUNTS))
    compactions = [row for row in responses if row.get("action_name") == "compaction"]
    regular = [row for row in billed if row.get("action_name") != "compaction"]
    pool = None
    if entry["status"] == "passed":
        pool = json.loads((directory / "latency_pool.json").read_text())
        rebuilt = build_pool(directory, cell["condition"], [8001], model=cell["model"], billed_windows=True)
        for field in ("schema_version", "kind", "model", "source_condition_id", "source_traces",
                      "seeds", "row_filter", "source_architecture", "n", "stats", "values_ms", "values_sha256"):
            if pool[field] != rebuilt[field]:
                raise ValueError(f"frozen source pool differs: {field}")
        if pool["source_run_git_sha"] != manifest["git"]["commit"]:
            raise ValueError("pool and source manifest identify different runner revisions")
        replay = json.loads((directory / "source_replay.json").read_text())
        if (not replay["passed"] or (summary["censored"]
                and replay["checks"].get("snapshot", {}).get("match") is not True)):
            raise ValueError("accepted censored source lacks exact final-state replay")
        if pool["n"] != len(billed):
            raise ValueError("frozen pool omits billed windows")
    regular_ms = [row["clock_input"]["measured_ms"] for row in regular]
    all_ms = [row["clock_input"]["measured_ms"] for row in billed]
    return dict(model=cell["model"], architecture=cell["architecture"], condition=cell["condition"],
                status=entry["status"], outcome=summary["outcome"], right_censored=summary["censored"],
                accounting_verified=summary.get("request_allowance_accounting_verified") is True,
                source_only=True, model_confirmation_admitted=False,
                stopped_at_tick=result.get("survival_ticks"), horizon_ticks=summary["max_ticks"],
                responses=len(responses), billed_windows=len(billed), summary_responses=len(compactions),
                tokens=totals, known_modeled_cost_usd=cost, per_controller=per_controller,
                latency_ms=dict(all_p50=statistics.median(all_ms) if all_ms else None,
                                all_p95=percentile(all_ms, .95),
                                regular_p50=statistics.median(regular_ms) if regular_ms else None,
                                regular_p95=percentile(regular_ms, .95),
                                summaries=[row["clock_input"]["measured_ms"] for row in compactions]),
                dispatches=dispatch["dispatch_rows"], median_team_command_gap=dispatch["realized_gap_median"],
                per_scientist_cadence={str(key): value for key, value in per_scientist.items()},
                prompt_tokens_min=min((row.get("tokens_prompt", 0) for row in responses), default=None),
                prompt_tokens_max=max((row.get("tokens_prompt", 0) for row in responses), default=None),
                request_allowances=result.get("request_allowance"),
                runner_commit=manifest["git"]["commit"], simulator_sha256=manifest["runtime"]["simulator_sha256"],
                frozen_pool=bool(pool), frozen_pool_values_sha256=pool["values_sha256"] if pool else None)


def analyze():
    report = json.loads((HERE / "report.json").read_text())
    if report["status"] == "running":
        raise ValueError("the live batch cannot be reported as a completed source pilot")
    records = [audit_cell(entry) for entry in report["cells"]]
    ledger = read_ledger_rows(HERE / "spend_snapshot.jsonl")
    state = _ledger_state(ledger)
    current = {key: value for key, value in state.items() if key.startswith(BATCH_PREFIX)}
    settled = sum(row.get("actual_usd", 0) for row in current.values() if row["status"] == "settled")
    reserved = sum(row.get("reserved_usd", 0) for row in current.values() if row["status"] != "settled")
    if len(current) != len(records):
        raise ValueError("the retained attempts and ledger launch keys differ")
    known_cost = sum(row["known_modeled_cost_usd"] for row in records)
    if all(row["accounting_verified"] for row in records) and not math.isclose(known_cost, settled, abs_tol=1e-10):
        raise ValueError("known source cost and settled ledger entries differ")
    peak = max(ledger_committed_spend_usd(ledger[:index+1])
               for index, row in enumerate(ledger) if row["key"].startswith(BATCH_PREFIX))
    return dict(purpose="latency-source pilot, not task confirmation", status=report["status"],
                requested_cells=4, launched_cells=len(records), passed_sources=sum(row["status"] == "passed" for row in records),
                failed_sources=sum(row["status"] != "passed" for row in records), not_launched=4-len(records),
                known_modeled_cost_usd=known_cost, settled_model_cost_usd=settled,
                unresolved_reserved_usd=reserved, batch_committed_usd=settled+reserved,
                ledger_committed_usd=ledger_committed_spend_usd(ledger),
                peak_ledger_committed_usd=peak,
                approved_additional_usd=100, initial_pilot_envelope_usd=60,
                model_confirmation_admitted=False, cells=records,
                limits=["One seed per model and architecture; sources may be allowance-censored.",
                        "No estimate of task performance, architecture advantage or episode-wide latency distribution.",
                        "Hosted queueing, network and hidden reasoning durations remain unattributed.",
                        "A summary clock uses its originally recorded 0.1 ms-rounded duration.",
                        "The summary response ID is retained as summary_response_id on the following decision row; "
                        "the summary control row can repeat the following decision's response ID."])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = analyze()
    path = HERE / "analysis.json"
    if args.check:
        if result != json.loads(path.read_text()):
            raise SystemExit("source analysis differs from retained artifacts")
        print("Source analysis matches retained traces, pools and ledger snapshot")
    else:
        with path.open("x") as handle:
            handle.write(json.dumps(result, indent=2) + "\n")
        print(json.dumps({key: value for key, value in result.items() if key != "cells"}, indent=2))


if __name__ == "__main__":
    main()
