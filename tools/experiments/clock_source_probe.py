#!/usr/bin/env python3
"""Plan or run four serial latency-source cells, stopping at the first failed gate.

The default prints commands. Execution with the fake provider is free. Hosted
execution also requires a previously recorded owner approval. These are source
samples, potentially allowance-censored, never task confirmation results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.baselines.llm_pricing import call_cost_usd
from tools.baselines.llm_providers import model_ids_match
from tools.experiments.build_injected_latency import build_pool
from tools.experiments.run_level_matrix import parse_result

CEILING_USD = "80.994841685"
ALLOWANCE_USD = 5
SEED = 8001
EXHAUSTED = "conservative request allowance exhausted before provider call"


def cells():
    return [dict(controller=controller, model=f"openai.gpt-6-{model}", architecture=architecture,
                 condition=f"{controller}_E133B50_replay_f1_{suffix}")
            for controller, model in (("luna6m", "luna"), ("solm", "sol"))
            for architecture, suffix in (("centralized", "nocond"), ("per-agent", "peragentnocond"))]


def matrix_command(cell, out, binary, provider):
    command = [sys.executable, str(ROOT / "tools/experiments/run_level_matrix.py"),
        "--out-dir", str(out), "--batch-id", "arxiv-clock-source-v1" if provider == "mantle" else "arxiv-clock-source-free",
        "--family", "econ", "--llm-controllers", cell["controller"],
        "--conditions", cell["condition"], "--architecture", cell["architecture"],
        "--messaging", "off", "--seeds", str(SEED), "--llm-replay-rates", "8",
        "--llm-provider", provider, "--llm-reasoning-effort", "medium",
        "--llm-context-budget", "120000", "--llm-summary-max-output-tokens", "4000",
        "--llm-max-output-tokens", "1024", "--llm-conversation-mode", "stateless",
        "--llm-cache-mode", "explicit", "--llm-condition-header", "off",
        "--llm-sample-model-latency-only", "--llm-max-steps", "4000" if provider == "mantle" else "8",
        "--llm-max-steps-scope", "team", "--llm-wall-cap-seconds", "14400",
        "--llm-request-allowance-usd", str(ALLOWANCE_USD),
        "--llm-workers", "1", "--max-attempts", "1", "--registration", "none",
        "--episode-cost-estimate-usd", "10" if cell["architecture"] == "centralized" else "20",
        "--max-spend-usd", CEILING_USD, "--spend-ledger",
        str(ROOT / "rebuttal/runs/reboot_spend.jsonl") if provider == "mantle" else str(out / "free_spend.jsonl"),
        "--sim-binary", str(binary)]
    if provider == "fake":
        command += ["--fake-latency-ms", "20"]
    return command


def checked(command, log, env):
    completed = subprocess.run(command, cwd=ROOT, env=env, text=True, capture_output=True)
    log.write_text(completed.stdout + completed.stderr)
    if completed.returncode:
        raise ValueError(f"command exited {completed.returncode}: {log}")
    return completed.stdout


def controller_seat(architecture, row):
    # A central row names its tool's scientist, rather than controller -1.
    return "-1" if architecture == "centralized" else str(row["agent_id"])


def validate_clock_schedule(rows, result, architecture):
    """Recompute continuity and totals rather than trusting a saved PASS flag."""
    keys = ("-1",) if architecture == "centralized" else ("0", "1")
    carries = dict.fromkeys(keys, 0.0)
    ticks = dict.fromkeys(keys, 0)
    for row in rows:
        if row.get("clock_billed") is not True:
            continue
        seat = controller_seat(architecture, row)
        clock = row["clock_input"]  # Its individual arithmetic was checked by build_pool.
        if (seat not in carries or clock["rate_hz"] != 8
                or not math.isclose(clock["carry_before"], carries[seat], rel_tol=0, abs_tol=1e-12)):
            raise ValueError("source clock rate or per-controller carry differs")
        carries[seat] = clock["carry_after"]
        ticks[seat] += row["latency_advanced_ticks"]
    diagnostics = result["clock_diagnostics"]
    if (ticks != diagnostics.get("reported_ticks_by_agent")
            or ticks != diagnostics.get("recorded_ticks_by_agent")
            or sum(ticks.values()) != result.get("latency_replay_total_ticks")):
        raise ValueError("source clock totals do not reconcile")


def validate_cell(directory, cell, binary, provider, *, run=checked):
    """Reject a cell before freezing its pool or allowing another model launch."""
    summary = [json.loads(line) for line in (directory / "summary.jsonl").read_text().splitlines() if line.strip()]
    if len(summary) != 1 or summary[0].get("attempt") != 1:
        raise ValueError("source needs exactly one recorded attempt")
    summary = summary[0]
    traces = list((directory / cell["condition"] / "traces").glob("*.jsonl"))
    if len(traces) != 1:
        raise ValueError("source needs exactly one trace")
    trace = traces[0]
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line.strip()]
    header = rows[0]
    log = trace.parent.parent / "logs" / (trace.stem + ".log")
    result, error = parse_result(log.read_text())
    if error:
        raise ValueError(error)
    for record in (header, result, summary):
        for field, expected in (("config", "econ_m133_b50_1x"), ("seed", SEED),
                                ("architecture", cell["architecture"]), ("condition_id", cell["condition"]),
                                ("clock_mode", "latency_replay"), ("context_budget_tokens", 120000),
                                ("latency_replay_rate", 8),
                                ("max_output_tokens", 1024), ("summary_max_output_tokens", 4000),
                                ("conversation_mode", "stateless"), ("cache_mode", "explicit")):
            if record.get(field) != expected:
                raise ValueError(f"source settings differ: {field}")
    if not model_ids_match(cell["model"], header.get("api_model")):
        raise ValueError("requested model differs")
    # The central runner uses max_steps_reached; the matrix records that same
    # stop as action_budget_exhausted. Preserve both spellings in the readout.
    outcome = ("action_budget_exhausted" if result.get("outcome") == "max_steps_reached"
               else result.get("outcome"))
    if (outcome not in ("win", "loss", "action_budget_exhausted", "seat_model_budget_exhausted", "wall_budget_exhausted")
            or summary.get("outcome") != outcome or summary.get("infra_excluded") is not False
            or summary.get("request_allowance_accounting_verified") is not True
            or result.get("compaction_summary_failures") != 0):
        raise ValueError("source ended with a provider, summary or infrastructure failure")
    diagnostics = result.get("clock_diagnostics") or {}
    if (diagnostics.get("charges_match") is not True or diagnostics.get("precise_inputs_match") is not True
            or diagnostics.get("invalid_rows") != 0 or diagnostics.get("missing_clock_inputs") != 0):
        raise ValueError("source clock accounting failed")
    # This also rejects failed requests, truncated outputs and wrong summary
    # models even if a terminal outcome superseded their error classification.
    pool = build_pool(directory, cell["condition"], [SEED], model=header["api_model"], billed_windows=True)
    if pool["n"] != diagnostics.get("precise_input_rows"):
        raise ValueError("source billed-window count differs")
    validate_clock_schedule(rows, result, cell["architecture"])
    allowances = result.get("request_allowance") or {}
    expected_seats = 1 if cell["architecture"] == "centralized" else 2
    if len(allowances) != expected_seats:
        raise ValueError("source is missing a controller allowance")
    total_reserved = 0.0
    for seat in allowances.values():
        reserved = seat.get("cumulative_reserved_upper_usd")
        if (seat.get("allowance_usd") != ALLOWANCE_USD or type(reserved) not in (int, float)
                or not math.isfinite(reserved) or not 0 <= reserved <= ALLOWANCE_USD
                or seat.get("halted") not in (None, EXHAUSTED)):
            raise ValueError("source allowance was exceeded or rejected a response")
        total_reserved += reserved
    tokens = dict.fromkeys(("tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write"), 0)
    requests = {seat: [] for seat in allowances}
    for row in rows:
        if not row.get("model_response"):
            continue
        if not model_ids_match(cell["model"], row.get("served_model")):
            raise ValueError("a source response has an absent or different served model")
        for key in tokens:
            value = row.get(key, 0)
            if type(value) is not int or value < 0:
                raise ValueError("source token counts must be nonnegative integers")
            tokens[key] += value
        if row.get("tokens_cached", 0) + row.get("tokens_cache_write", 0) > row.get("tokens_prompt", 0):
            raise ValueError("source cache counts exceed prompt tokens")
        seat = controller_seat(cell["architecture"], row)
        if seat not in requests:
            raise ValueError("response belongs to an unknown controller allowance")
        reservation = row.get("request_allowance") or {}
        requests[seat].append(reservation)
        if (row.get("tokens_prompt", 0) > reservation.get("input_token_upper_bound", -1)
                or row.get("tokens_completion", 0) > reservation.get("output_token_limit", -1)):
            raise ValueError("response exceeded its prepaid token bound")
    for seat, reservations in requests.items():
        if ([r.get("request_index") for r in reservations] != list(range(1, len(reservations) + 1))
                or allowances[seat].get("request_attempts") != len(reservations)
                or not math.isclose(sum(r.get("reserved_upper_usd", 0) for r in reservations),
                                    allowances[seat]["cumulative_reserved_upper_usd"], abs_tol=1e-10)):
            raise ValueError("source SDK attempts or reservations do not reconcile")
    for key, value in tokens.items():
        if result.get(key) != value or summary.get(key) != value:
            raise ValueError(f"source usage does not reconcile: {key}")
    cost = call_cost_usd(cell["model"], *tokens.values(), basis="fake" if provider == "fake" else "bedrock_list")
    if (summary.get("pricing_basis") != ("fake" if provider == "fake" else "bedrock_list")
            or not math.isclose(summary.get("cost_usd", -1), cost, abs_tol=1e-8)
            or cost > total_reserved + 1e-10):
        raise ValueError("source team cost does not reconcile with its allowance")
    replay_path = directory / "source_replay.json"
    env = dict(os.environ, THAW_SIM_BINARY=str(binary))
    run([sys.executable, str(ROOT / "tools/seat/replay_session.py"), str(trace),
         "--result", str(log), "--sim-binary", str(binary), "--out", str(replay_path)],
        directory / "source_replay.log", env)
    replay = json.loads(replay_path.read_text())
    if (replay.get("passed") is not True
            or (replay.get("end", {}).get("kind") == "stopped"
                and replay.get("checks", {}).get("snapshot", {}).get("match") is not True)):
        raise ValueError("source action schedule or final snapshot did not replay")
    pool.pop("_per_seed")
    pool_path = directory / "latency_pool.json"
    with pool_path.open("x") as handle:
        handle.write(json.dumps(pool, indent=2) + "\n")
    return dict(condition=cell["condition"], outcome=outcome, runner_outcome=result["outcome"], source_only=True,
                model_confirmation_admitted=False, tokens=tokens, team_cost_usd=cost,
                reserved_upper_usd=total_reserved, billed_windows=pool["n"],
                pool_sha256=hashlib.sha256(pool_path.read_bytes()).hexdigest(), replay=replay)


def execute(out, binary, provider, *, approval_record=None, run=checked, validate=validate_cell):
    approval_text = approval_record.read_text() if approval_record else ""
    if provider == "mantle" and not approval_text.strip():
        raise ValueError("hosted execution requires the recorded owner approval")
    out.mkdir(parents=True, exist_ok=False)
    if approval_text:
        (out / "README.md").write_text("# Latency-source owner approval\n\n" + approval_text.rstrip() + "\n")
    report = dict(provider=provider, source_only=True, model_confirmation_admitted=False,
                  approval_record=str(approval_record) if approval_record else None,
                  simulator_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                  ledger_ceiling_usd=CEILING_USD, cells=[], status="running")
    env = dict(os.environ, THAW_SIM_BINARY=str(binary))
    try:
        for cell in cells():
            directory = out / cell["condition"]
            command = matrix_command(cell, directory, binary, provider)
            entry = dict(condition=cell["condition"], command=command, status="running")
            report["cells"].append(entry)
            (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
            run(command, out / (cell["condition"] + ".log"), env)
            entry["readout"] = validate(directory, cell, binary, provider)
            entry["status"] = "passed"
            (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        report["status"] = "passed"
    except BaseException as exc:
        if report["cells"]:
            report["cells"][-1]["status"] = "failed"
        report["status"] = "stopped"
        report["error"] = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--provider", choices=("fake", "mantle"), default="fake")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approval-record", type=Path)
    args = parser.parse_args(argv)
    out, binary = args.out_dir.resolve(), args.sim_binary.resolve()
    if not args.execute:
        print(json.dumps(dict(source_only=True, commands=[matrix_command(cell, out / cell["condition"], binary, args.provider)
                                                         + ["--plan-only"] for cell in cells()]), indent=2))
        return 0
    execute(out, binary, args.provider, approval_record=args.approval_record)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
