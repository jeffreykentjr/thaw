#!/usr/bin/env python3
"""Readout of a token-budget compaction measurement run.

Reads every settled LLM episode in a level-matrix run directory (summary
rows plus traces) and derives, per episode and per model and arm:

- calls (model turns, compaction rows excluded), compactions, summary
  failures, tokens before compaction, summary output tokens and wall time;
- per-call prompt, cached, cache-write, and completion tokens, cached
  fraction, cache writes per call, the largest request, and whether any
  request crossed the long-context pricing tier;
- per-call and per-episode cost at the run's pricing basis (the cost is
  recomputed from the trace rows with llm_pricing, so it does not depend on
  the summary row), and cost per 1000 ticks survived;
- turn latency p50 and p95 (inference_wall_ms of turn rows);
- survival and outcome from the summary row;
- the first and last summary text of each episode as samples.

Optionally pairs each episode with a reference run (same condition ids and
seeds) and reports the paired differences and cost ratios. Bands for the
preflight predicates are proposed from the measured episodes per model:
cached fraction min minus a margin, cache writes per call max plus a
margin, and per-call cost max plus a margin.

Usage:
    compaction_readout.py RUN_DIR [--reference REF_DIR] [--out-json F] [--out-md F]
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from episode_metrics import open_text, resolve_trace  # noqa: E402
from llm_pricing import call_cost_usd  # noqa: E402
from llm_providers import CONTEXT_PRICING_TIER_TOKENS  # noqa: E402

CACHED_FRACTION_MARGIN = 0.03
WRITES_PER_CALL_MARGIN = 0.25
PER_CALL_COST_MARGIN = 0.25


def _rows(path: Path) -> list[dict]:
    out = []
    with open_text(resolve_trace(path)) as handle:
        for line in handle:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def turns_or_all(steps: list[dict]) -> list[dict]:
    return [r for r in steps if r.get("model_response") and r.get("action_name") != "compaction"]


def _pct(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round(fraction * (len(ordered) - 1)))))
    return ordered[index]


def load_summary_rows(run_dir: Path) -> list[dict]:
    rows = []
    path = run_dir / "summary.jsonl"
    if not path.is_file():
        return rows
    for line in path.read_text().splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def trace_path(run_dir: Path, row: dict) -> Path | None:
    cond = str(row.get("condition_id"))
    slug = f"{cond}_s{row.get('seed')}_a{row.get('attempt')}"
    base = run_dir
    if not (base / cond).is_dir() and (base / "llm" / cond).is_dir():
        base = base / "llm"
    candidate = resolve_trace(base / cond / "traces" / f"{slug}.jsonl")
    return candidate if candidate.is_file() else None


def episode_readout(run_dir: Path, row: dict, basis: str) -> dict:
    cond = str(row.get("condition_id"))
    record: dict = {
        "condition_id": cond,
        "seed": row.get("seed"),
        "model": row.get("model") or row.get("api_model"),
        "arm": "replay" if "replay" in cond else ("paused" if "paused" in cond else cond),
        "outcome": row.get("outcome"),
        "survival_fraction": row.get("survival_fraction"),
        "survival_ticks": row.get("survival_ticks"),
        "compaction_mode": row.get("compaction_mode"),
        "context_budget_tokens": row.get("context_budget_tokens"),
        "reset_interval": row.get("mantle_reset_interval"),
        "cost_usd_row": row.get("cost_usd"),
    }
    path = trace_path(run_dir, row)
    if path is None:
        record["trace"] = None
        return record
    record["trace"] = str(path)
    rows = _rows(path)
    header = rows[0] if rows and rows[0].get("record_type") == "episode_header" else {}
    record["system_prompt_sha256"] = header.get("system_prompt_sha256")
    record["model"] = record["model"] or header.get("api_model") or header.get("model")
    model = str(record["model"] or "")
    steps = [r for r in rows if r.get("record_type") == "step"]
    turns = [r for r in steps if r.get("model_response") and r.get("action_name") != "compaction"
             and (r.get("tokens_prompt") or 0) > 0]
    compactions = [r for r in steps if r.get("action_name") == "compaction"]
    # The turn-count reset instrument marks conversation_reset on the turn
    # row instead of writing a compaction row; count those as resets.
    resets = sum(1 for r in turns_or_all(steps) if r.get("conversation_reset"))

    def tok(r, key):
        return int(r.get(key) or 0)

    prompt = [tok(r, "tokens_prompt") for r in turns]
    cached = [tok(r, "tokens_cached") for r in turns]
    writes = [tok(r, "tokens_cache_write") for r in turns]
    completion = [tok(r, "tokens_completion") for r in turns]
    turn_costs = [call_cost_usd(model, p, c, k, w, basis=basis)
                  for p, c, k, w in zip(prompt, completion, cached, writes)]
    comp_costs = [call_cost_usd(model, tok(r, "tokens_prompt"), tok(r, "tokens_completion"),
                                tok(r, "tokens_cached"), tok(r, "tokens_cache_write"), basis=basis)
                  for r in compactions]
    all_prompt = prompt + [tok(r, "tokens_prompt") for r in compactions]
    all_cached = cached + [tok(r, "tokens_cached") for r in compactions]
    all_writes = writes + [tok(r, "tokens_cache_write") for r in compactions]
    latencies = [float(r.get("inference_wall_ms") or 0.0) for r in turns if r.get("inference_wall_ms") is not None]
    ticks = record.get("survival_ticks") or (steps[-1].get("tick_after") if steps else None)
    record.update({
        "calls": len(turns),
        "compactions": len(compactions),
        "resets": resets,
        "compaction_summary_failures": sum(1 for r in compactions if r.get("summary_failed")),
        "compaction_tokens_before_mean": (statistics.mean(int(r.get("compaction_tokens_before") or 0) for r in compactions)
                                          if compactions else None),
        "summary_output_tokens_mean": (statistics.mean(tok(r, "tokens_completion") for r in compactions)
                                       if compactions else None),
        "summary_cached_fraction_mean": (statistics.mean(tok(r, "tokens_cached") / max(1, tok(r, "tokens_prompt")) for r in compactions)
                                         if compactions else None),
        "summary_wall_ms_mean": (statistics.mean(float(r.get("inference_wall_ms") or 0.0) for r in compactions)
                                 if compactions else None),
        "prompt_tokens_mean": statistics.mean(prompt) if prompt else None,
        "prompt_tokens_max": max(all_prompt) if all_prompt else None,
        "over_pricing_tier": any(p > CONTEXT_PRICING_TIER_TOKENS for p in all_prompt),
        "cached_fraction": (sum(all_cached) / sum(all_prompt)) if sum(all_prompt) else None,
        "cache_writes_per_call": (sum(all_writes) / len(all_prompt)) if all_prompt else None,
        "completion_tokens_mean": statistics.mean(completion) if completion else None,
        "turn_cost_usd_mean": statistics.mean(turn_costs) if turn_costs else None,
        "compaction_cost_usd_total": sum(comp_costs),
        "cost_usd_trace": sum(turn_costs) + sum(comp_costs),
        "cost_per_call_usd": ((sum(turn_costs) + sum(comp_costs)) / len(turns)) if turns else None,
        "cost_per_1000_ticks_usd": (((sum(turn_costs) + sum(comp_costs)) / ticks) * 1000.0) if ticks else None,
        "latency_p50_ms": _pct(latencies, 0.5),
        "latency_p95_ms": _pct(latencies, 0.95),
        "summary_first": (compactions[0].get("summary_text") if compactions else None),
        "summary_last": (compactions[-1].get("summary_text") if len(compactions) > 1 else None),
    })
    return record


def propose_bands(records: list[dict]) -> dict:
    bands: dict = {}
    by_model: dict[str, list[dict]] = {}
    for r in records:
        if r.get("calls"):
            by_model.setdefault(str(r["model"]), []).append(r)
    for model, items in sorted(by_model.items()):
        cf = [r["cached_fraction"] for r in items if r.get("cached_fraction") is not None]
        wpc = [r["cache_writes_per_call"] for r in items if r.get("cache_writes_per_call") is not None]
        cpc = [r["cost_per_call_usd"] for r in items if r.get("cost_per_call_usd") is not None]
        bands[model] = {
            "episodes": len(items),
            "cached_fraction_min": min(cf) if cf else None,
            "cached_fraction_band_low": (min(cf) - CACHED_FRACTION_MARGIN) if cf else None,
            "cache_writes_per_call_max": max(wpc) if wpc else None,
            "cache_writes_per_call_band_high": (max(wpc) * (1 + WRITES_PER_CALL_MARGIN)) if wpc else None,
            "cost_per_call_usd_max": max(cpc) if cpc else None,
            "cost_per_call_usd_limit": (max(cpc) * (1 + PER_CALL_COST_MARGIN)) if cpc else None,
            "per_arm": {
                r["condition_id"]: {"calls": r["calls"], "cost_usd": r["cost_usd_trace"],
                                    "cost_per_call_usd": r["cost_per_call_usd"], "compactions": r["compactions"]}
                for r in items
            },
        }
    return bands


def pair_reference(records: list[dict], reference: list[dict]) -> list[dict]:
    ref_by = {(r["condition_id"], r["seed"]): r for r in reference}
    pairs = []
    for r in records:
        ref = ref_by.get((r["condition_id"], r["seed"]))
        if ref is None or not r.get("calls") or not ref.get("calls"):
            continue
        pairs.append({
            "condition_id": r["condition_id"], "seed": r["seed"],
            "survival_reference": ref["survival_fraction"], "survival_compaction": r["survival_fraction"],
            "outcome_reference": ref["outcome"], "outcome_compaction": r["outcome"],
            "calls_reference": ref["calls"], "calls_compaction": r["calls"],
            "resets_or_compactions_reference": ref["compactions"] or ref["resets"], "compactions": r["compactions"],
            "cost_reference": ref["cost_usd_trace"], "cost_compaction": r["cost_usd_trace"],
            "cost_ratio": (r["cost_usd_trace"] / ref["cost_usd_trace"]) if ref["cost_usd_trace"] else None,
            "cost_per_call_reference": ref["cost_per_call_usd"], "cost_per_call_compaction": r["cost_per_call_usd"],
            "cost_per_call_ratio": (r["cost_per_call_usd"] / ref["cost_per_call_usd"]) if ref["cost_per_call_usd"] else None,
            "cost_per_1000_ticks_reference": ref["cost_per_1000_ticks_usd"],
            "cost_per_1000_ticks_compaction": r["cost_per_1000_ticks_usd"],
            "cached_fraction_reference": ref["cached_fraction"], "cached_fraction_compaction": r["cached_fraction"],
            "latency_p50_reference": ref["latency_p50_ms"], "latency_p50_compaction": r["latency_p50_ms"],
        })
    return pairs


def _f(v, digits=3):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.{digits}f}"
    return str(v)


def render(report: dict) -> str:
    lines = [f"# Compaction readout: {report['run_dir']}", "",
             f"Pricing basis {report['pricing_basis']}. Reference: {report.get('reference_dir') or 'none'}.", "",
             "## Episodes", "",
             "| condition | seed | outcome | survival | calls | compactions | summary fail | tokens before | summary out tok | summary cached | prompt mean | prompt max | cached frac | writes/call | cost USD | cost/call | cost/1000 ticks | lat p50 | lat p95 |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in report["episodes"]:
        if not r.get("calls"):
            lines.append(f"| {r['condition_id']} | {r['seed']} | {r.get('outcome')} | {_f(r.get('survival_fraction'))} | (no trace) |||||||||||||||")
            continue
        lines.append(
            f"| {r['condition_id']} | {r['seed']} | {r['outcome']} | {_f(r['survival_fraction'])} | {r['calls']} | {r['compactions']} | "
            f"{r['compaction_summary_failures']} | {_f(r['compaction_tokens_before_mean'], 0)} | {_f(r['summary_output_tokens_mean'], 0)} | "
            f"{_f(r['summary_cached_fraction_mean'])} | {_f(r['prompt_tokens_mean'], 0)} | {r['prompt_tokens_max']} | {_f(r['cached_fraction'])} | "
            f"{_f(r['cache_writes_per_call'], 0)} | {_f(r['cost_usd_trace'], 2)} | {_f(r['cost_per_call_usd'], 5)} | "
            f"{_f(r['cost_per_1000_ticks_usd'], 3)} | {_f(r['latency_p50_ms'], 0)} | {_f(r['latency_p95_ms'], 0)} |")
    lines += ["", f"Any request over the {CONTEXT_PRICING_TIER_TOKENS} token pricing tier: "
              f"{'YES' if any(r.get('over_pricing_tier') for r in report['episodes']) else 'no'}.", ""]
    if report.get("pairs"):
        lines += ["## Paired against the reference (same condition and seed)", "",
                  "| condition | seed | survival ref -> comp | outcome ref -> comp | calls ref -> comp | resets -> compactions | cost ref -> comp (ratio) | cost/call ref -> comp (ratio) | cost/1000 ticks ref -> comp | cached frac ref -> comp | lat p50 ref -> comp |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for p in report["pairs"]:
            lines.append(
                f"| {p['condition_id']} | {p['seed']} | {_f(p['survival_reference'])} -> {_f(p['survival_compaction'])} | "
                f"{p['outcome_reference']} -> {p['outcome_compaction']} | {p['calls_reference']} -> {p['calls_compaction']} | "
                f"{p['resets_or_compactions_reference']} -> {p['compactions']} | {_f(p['cost_reference'], 2)} -> {_f(p['cost_compaction'], 2)} ({_f(p['cost_ratio'], 2)}) | "
                f"{_f(p['cost_per_call_reference'], 5)} -> {_f(p['cost_per_call_compaction'], 5)} ({_f(p['cost_per_call_ratio'], 2)}) | "
                f"{_f(p['cost_per_1000_ticks_reference'], 3)} -> {_f(p['cost_per_1000_ticks_compaction'], 3)} | "
                f"{_f(p['cached_fraction_reference'])} -> {_f(p['cached_fraction_compaction'])} | "
                f"{_f(p['latency_p50_reference'], 0)} -> {_f(p['latency_p50_compaction'], 0)} |")
        lines.append("")
    lines += ["## Proposed bands (per model, from the measured episodes)", "",
              "| model | episodes | cached frac min | band low | writes/call max | band high | cost/call max | limit |",
              "|---|---|---|---|---|---|---|---|"]
    for model, b in report["bands"].items():
        lines.append(f"| {model} | {b['episodes']} | {_f(b['cached_fraction_min'])} | {_f(b['cached_fraction_band_low'])} | "
                     f"{_f(b['cache_writes_per_call_max'], 0)} | {_f(b['cache_writes_per_call_band_high'], 0)} | "
                     f"{_f(b['cost_per_call_usd_max'], 5)} | {_f(b['cost_per_call_usd_limit'], 5)} |")
    lines += ["", f"Margins: cached fraction minus {CACHED_FRACTION_MARGIN}, writes per call plus "
              f"{int(WRITES_PER_CALL_MARGIN * 100)} percent, per-call cost plus {int(PER_CALL_COST_MARGIN * 100)} percent.", "",
              "## Summary samples", ""]
    for r in report["episodes"]:
        if r.get("summary_first"):
            lines += [f"### {r['condition_id']} seed {r['seed']}, first compaction", "", r["summary_first"].strip(), ""]
        if r.get("summary_last"):
            lines += [f"### {r['condition_id']} seed {r['seed']}, last compaction", "", r["summary_last"].strip(), ""]
    return "\n".join(lines) + "\n"


def build_report(run_dir: Path, reference_dir: Path | None, basis: str) -> dict:
    rows = load_summary_rows(run_dir)
    episodes = [episode_readout(run_dir, r, basis) for r in rows]
    report = {"run_dir": str(run_dir), "reference_dir": str(reference_dir) if reference_dir else None,
              "pricing_basis": basis, "episodes": episodes, "bands": propose_bands(episodes)}
    if reference_dir is not None:
        reference = [episode_readout(reference_dir, r, basis) for r in load_summary_rows(reference_dir)]
        report["reference_episodes"] = reference
        report["pairs"] = pair_reference(episodes, reference)
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir")
    ap.add_argument("--reference", default=None, help="reference run directory for pairing (same conditions and seeds)")
    ap.add_argument("--pricing", default="bedrock_list")
    ap.add_argument("--out-json", default=None)
    ap.add_argument("--out-md", default=None)
    args = ap.parse_args(argv)
    report = build_report(Path(args.run_dir), Path(args.reference) if args.reference else None, args.pricing)
    text = render(report)
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(report, indent=1, sort_keys=True, default=str))
    if args.out_md:
        Path(args.out_md).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
