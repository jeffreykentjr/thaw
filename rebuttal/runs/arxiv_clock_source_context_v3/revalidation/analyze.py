#!/usr/bin/env python3
"""Audit separate latency revalidation without rewriting the stopped batch.

This record protects the source-pool and spend claims. It does not estimate
task performance or promote any mechanic to model confirmation.
"""
from __future__ import annotations

import argparse
import json
import hashlib
from decimal import Decimal
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from tools.baselines.llm_pricing import call_cost_usd, price_for
from tools.experiments.behavior_metrics import dispatch_features_trace, DISPATCH_ACTIONS
from tools.experiments.build_injected_latency import build_pool
from tools.experiments.clock_source_probe import (
    cells, controller_seat, load_source_plan, validate_clock_schedule, validate_sdk_receipts,
)
from tools.experiments.run_level_matrix import (
    _ledger_state, ledger_committed_spend_usd, parse_result, read_ledger_rows,
)

HERE = Path(__file__).resolve().parent.parent
COUNTS = ("tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write")
PLAN = load_source_plan(HERE)
BATCH_PREFIX = PLAN.batch_id + ":"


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
        seat["exact_modeled_cost_usd"] = str(exact_cost(cell["model"], seat))
    validate_clock_schedule(records, result, cell["architecture"])
    validate_sdk_receipts(records, result["request_allowance"], cell["model"],
                          cell["architecture"], PLAN.allowance_usd)
    exact = exact_cost(cell["model"], totals)
    all_commands = [row for row in steps if row.get("dispatched") is True
                    and row.get("action_name") in DISPATCH_ACTIONS | {"noop"}]
    def cadence(selected):
        ticks = [r["tick_before"] for r in selected]
        gaps = [b-a for a,b in zip(ticks,ticks[1:])]
        return dict(commands=len(selected), noop_commands=sum(r["action_name"] == "noop" for r in selected),
                    median_gap=statistics.median(gaps) if gaps else None)
    command_cadence = dict(team=cadence(all_commands), scientists={str(aid):cadence(
        [r for r in all_commands if r["agent_id"] == aid]) for aid in range(header["agent_count"])})
    sdk_ms = [r["sdk_request_timing"]["elapsed_ns"]/1e6 for r in responses]
    billed_minus_sdk_ms = [r["clock_input"]["measured_ms"]-r["sdk_request_timing"]["elapsed_ns"]/1e6
                          for r in responses]
    compactions = [row for row in responses if row.get("action_name") == "compaction"]
    regular = [row for row in billed if row.get("action_name") != "compaction"]
    catalog = json.loads((HERE/"revalidation/accepted_sources.json").read_text())
    accepted = next(s for s in catalog["sources"] if s["condition"] == cell["condition"])
    if (any(accepted.get(k) != v for k,v in cell.items())
            or accepted.get("trace") != str(trace.relative_to(HERE))
            or accepted.get("source_only") is not True
            or accepted.get("model_confirmation_admitted") is not False
            or accepted["original_attempt_status"] != entry["status"]
            or accepted["accepted_for_latency_sampling"] is not True):
        raise ValueError("original status or explicit source revalidation differs")
    pool = None
    if accepted["accepted_for_latency_sampling"]:
        pool = json.loads((HERE/accepted["pool"]).read_text())
        rebuilt = build_pool(directory, cell["condition"], [PLAN.seed], model=cell["model"], billed_windows=True)
        for field in ("schema_version", "kind", "model", "source_condition_id", "source_traces",
                      "seeds", "row_filter", "source_architecture", "n", "stats", "values_ms", "values_sha256"):
            if pool[field] != rebuilt[field]:
                raise ValueError(f"frozen source pool differs: {field}")
        if pool["source_run_git_sha"] != manifest["git"]["commit"]:
            raise ValueError("pool and source manifest identify different runner revisions")
        replay = json.loads((HERE/accepted["replay"]).read_text())
        if (not replay["passed"] or (summary["censored"]
                and replay["checks"].get("snapshot", {}).get("match") is not True)):
            raise ValueError("accepted censored source lacks exact final-state replay")
        if pool["n"] != len(billed):
            raise ValueError("frozen pool omits billed windows")
    required = {str(p.relative_to(HERE)) for p in (trace,
        trace.parent.parent/"logs"/(trace.stem+".log"),directory/"summary.jsonl",directory/"manifest.json")}
    required.update((accepted["pool"],accepted["replay"]))
    if set(accepted["artifact_sha256"]) != required:
        raise ValueError("source revalidation omits required artifact bindings")
    for relative,digest in accepted["artifact_sha256"].items():
        path = (HERE/relative).resolve(); path.relative_to(HERE)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("revalidated source artifact differs")
    regular_ms = [row["clock_input"]["measured_ms"] for row in regular]
    all_ms = [row["clock_input"]["measured_ms"] for row in billed]
    return dict(model=cell["model"], architecture=cell["architecture"], condition=cell["condition"],
                status=entry["status"], outcome=summary["outcome"], right_censored=summary["censored"],
                accounting_verified=summary.get("request_allowance_accounting_verified") is True,
                source_only=True, model_confirmation_admitted=False,
                stopped_at_tick=result.get("survival_ticks"), horizon_ticks=summary["max_ticks"],
                responses=len(responses), billed_windows=len(billed), summary_responses=len(compactions),
                observation_responses=sum(r.get("action_name") == "observe" for r in responses),
                paid_undispatched_responses=sum(r.get("dispatched") is False and r.get("action_name") != "compaction"
                                              for r in responses),
                first_to_last_sdk_span_ms=(max(r["sdk_request_timing"]["end_ns"] for r in responses)
                    - min(r["sdk_request_timing"]["start_ns"] for r in responses))/1e6,
                tokens=totals, known_modeled_cost_usd=cost, exact_modeled_cost_usd=str(exact),
                per_controller=per_controller, command_cadence=command_cadence,
                observed_decomposition=dict(sdk_ms=quantiles(sdk_ms),
                    billed_minus_sdk_ms=quantiles(billed_minus_sdk_ms),
                    provider_queue_ms=None, network_ms=None, hidden_reasoning_ms=None,
                    note="SDK spans include unknown provider/network/reasoning components; the remainder is not a provider decomposition."),
                latency_ms=dict(all_p50=statistics.median(all_ms) if all_ms else None,
                                all_p95=percentile(all_ms, .95),
                                regular_p50=statistics.median(regular_ms) if regular_ms else None,
                                regular_p95=percentile(regular_ms, .95),
                                summaries=[row["clock_input"]["measured_ms"] for row in compactions]),
                productive_dispatches=dispatch["dispatch_rows"], median_productive_action_gap=dispatch["realized_gap_median"],
                per_scientist_cadence={str(key): value for key, value in per_scientist.items()},
                prompt_tokens_min=min((row.get("tokens_prompt", 0) for row in responses), default=None),
                prompt_tokens_max=max((row.get("tokens_prompt", 0) for row in responses), default=None),
                request_allowances=result.get("request_allowance"),
                gross_reserved_upper_usd=sum(a["cumulative_reserved_upper_usd"] for a in result["request_allowance"].values()),
                peak_committed_by_controller={seat:max(r["request_allowance"]["committed_upper_usd"] for r in responses
                    if controller_seat(cell["architecture"],r)==seat) for seat in result["request_allowance"]},
                runner_commit=manifest["git"]["commit"], simulator_sha256=manifest["runtime"]["simulator_sha256"],
                frozen_pool=bool(pool), frozen_pool_values_sha256=pool["values_sha256"] if pool else None)


def exact_cost(model, counts):
    p = price_for(model)
    prices = [Decimal(str(v)) for v in (p.input_per_mtok,p.output_per_mtok,
                                       p.cache_read_per_mtok,p.cache_write_per_mtok)]
    prompt,output,cached,written = (counts[key] for key in COUNTS)
    return (prices[0]*(prompt-cached-written)+prices[1]*output
            +prices[2]*cached+prices[3]*written)/Decimal(1000000)


def quantiles(values):
    return dict(n=len(values), minimum=min(values) if values else None,
                p50=statistics.median(values) if values else None,
                p95=percentile(values,.95), maximum=max(values) if values else None,
                sum=sum(values))


def analyze():
    report = json.loads((HERE / "report.json").read_text())
    if report["status"] == "running":
        raise ValueError("the live batch cannot be reported as a completed source campaign")
    declared = cells()
    if ([r["condition"] for r in report["cells"]] != [c["condition"] for c in declared[:len(report["cells"])]]
            or len(report["cells"]) > len(declared)
            or report.get("model_confirmation_admitted") is not False
            or report["source_plan"] != json.loads((HERE/"source_plan.json").read_text())):
        raise ValueError("source declaration, attempt order or admission differs")
    catalog = json.loads((HERE/"revalidation/accepted_sources.json").read_text())
    # This record revalidates with the independently reviewed terminal repair,
    # not an arbitrary revision substituted into its provenance label.
    if (catalog.get("validator_commit") != "147819b62489f8b29a11362c294c16ca709755d4"
            or catalog.get("source_only") is not True
            or catalog.get("simulator_sha256") != report["simulator_sha256"]
            or catalog.get("model_confirmation_admitted") is not False
            or catalog["original_batch_status"] != report["status"]
            or [s["condition"] for s in catalog["sources"]] != [e["condition"] for e in report["cells"]]
            or catalog["original_report_sha256"] != hashlib.sha256((HERE/"report.json").read_bytes()).hexdigest()
            or catalog["spend_snapshot_sha256"] != hashlib.sha256((HERE/"spend_snapshot.jsonl").read_bytes()).hexdigest()):
        raise ValueError("separate revalidation differs from original launch and spend records")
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
    exact_total = sum((Decimal(r["exact_modeled_cost_usd"]) for r in records),Decimal(0))
    approved_used = Decimal("0.7314784235")+exact_total+Decimal(str(reserved))
    if approved_used > Decimal(100) or Decimal(str(peak)) > Decimal(PLAN.ceiling_usd):
        raise ValueError("source work exceeds the fixed owner allocation")
    return dict(exact_modeled_cost_usd=str(exact_total),
                grant_used_including_earlier_sources_and_unresolved_usd=str(approved_used),
                grant_remaining_usd=str(Decimal(100)-approved_used),
                purpose="latency-source coverage, not task confirmation", status=report["status"],
                requested_cells=4, launched_cells=len(records), revalidated_sources=len(records), passed_sources=sum(row["status"] == "passed" for row in records),
                failed_sources=sum(row["status"] != "passed" for row in records), not_launched=4-len(records),
                known_modeled_cost_usd=known_cost, settled_model_cost_usd=settled,
                unresolved_reserved_usd=reserved, batch_committed_usd=settled+reserved,
                ledger_committed_usd=ledger_committed_spend_usd(ledger),
                peak_ledger_committed_usd=peak,
                approved_additional_usd=100, conversation_allowance_usd=PLAN.allowance_usd,
                fixed_ledger_ceiling_usd=PLAN.ceiling_usd, seed=PLAN.seed,
                model_confirmation_admitted=False, cells=records,
                limits=["One seed per model and architecture; sources may be allowance-censored.",
                        "No estimate of task performance, architecture advantage or episode-wide latency distribution.",
                        "Hosted queueing, network and hidden reasoning durations remain unattributed.",
                        "Terminal score/metrics can end before the physical control-step tail; terminal PUB is not an authoritative full snapshot.",
                        "Raw decision timing may include an enclosing compaction request and must not be summed across summary and decision rows.",
                        "Captured SDK bodies and normalized replies are not transport captures or invoice reconciliation."])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = analyze()
    path = HERE / "revalidation/analysis.json"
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
