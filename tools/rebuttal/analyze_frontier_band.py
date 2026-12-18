#!/usr/bin/env python3
"""Analyze a frontier-band run (C1/C2/C3): win/loss/provider-failure accounting
per the preregistration (provider_failure excluded from the win-rate denominator)
plus the measured median call gap per cell (the D1 overlay x-position on the
scripted sweep's dispatch-gap axis).

Usage: analyze_frontier_band.py --band-dir rebuttal/runs/frontier_band_v1 [--out docs/archive/2026-08-rescue/frontier_band_v1_results.md]
"""
from __future__ import annotations

import argparse
import json
import statistics as st
from collections import Counter
from pathlib import Path

# A run is VALID (contributes to the win-rate denominator) iff it produced a
# terminal win/loss with the served-model identity gate satisfied. Everything
# else (provider/infrastructure failure, validation error) is a provider_failure
# reported alongside but excluded from the denominator.
VALID_OUTCOMES = ("win", "loss")


def record_outcome(rec: dict) -> str:
    result = rec.get("result") if isinstance(rec.get("result"), dict) else {}
    oc = rec.get("primary_outcome") or result.get("outcome")
    if rec.get("result_validation_error") or rec.get("status") != "complete":
        return "provider_failure"
    if oc in VALID_OUTCOMES:
        return oc
    return "provider_failure"


def median_call_gap(condition_dir: Path) -> float | None:
    gaps: list[int] = []
    traces = condition_dir / "traces"
    for tf in sorted(traces.glob("*.jsonl")) if traces.exists() else []:
        rows = [json.loads(x) for x in tf.read_text().splitlines() if x.strip()]
        ticks = [r["tick_before"] for r in rows if r.get("tick_before") is not None]
        gaps.extend(ticks[i] - ticks[i - 1] for i in range(1, len(ticks)))
    return st.median(gaps) if gaps else None


def cell_stats(condition_dir: Path) -> dict:
    sf = condition_dir / "summary.jsonl"
    rows = [json.loads(l) for l in sf.read_text().splitlines() if l.strip()]
    outcomes = Counter(record_outcome(r) for r in rows)
    valid = outcomes["win"] + outcomes["loss"]
    survivals = [
        float((r.get("result") or {}).get("survival_ticks") or 0) for r in rows
    ]
    calls = []
    deposits = []
    traces = condition_dir / "traces"
    for tf in sorted(traces.glob("*.jsonl")) if traces.exists() else []:
        tr = [json.loads(x) for x in tf.read_text().splitlines() if x.strip()]
        calls.append(sum(1 for t in tr if t.get("inference_wall_ms") is not None))
        # A deposit is a dispatched deposit action that resolved successfully;
        # failed_precondition deposits do not add goods to the outpost.
        deposits.append(
            sum(
                1
                for t in tr
                if t.get("action_name") == "deposit"
                and t.get("dispatched")
                and t.get("action_result") == "success"
            )
        )
    return {
        "condition": condition_dir.name,
        "n": len(rows),
        "win": outcomes["win"],
        "loss": outcomes["loss"],
        "provider_failure": outcomes["provider_failure"],
        "valid": valid,
        "win_rate_valid": (outcomes["win"] / valid) if valid else None,
        "median_call_gap": median_call_gap(condition_dir),
        "mean_survival": st.mean(survivals) if survivals else None,
        "mean_deposits": st.mean(deposits) if deposits else None,
        "mean_calls": st.mean(calls) if calls else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--band-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    cells = [
        cell_stats(d)
        for d in sorted(args.band_dir.iterdir())
        if d.is_dir() and (d / "summary.jsonl").exists()
    ]
    L = [f"# Frontier band results: {args.band_dir.name}", ""]
    L.append(
        "Win-rate is over VALID runs (win|loss); provider_failure is reported but "
        "excluded from the denominator (preregistration). `median_call_gap` is the "
        "measured K-equivalent dispatch gap (ticks) for the D1 overlay -- place it "
        "on the scripted sweep's realized-cadence axis (plain heuristic wins at "
        "realized ~25-28 ticks; max viable dispatch gap ~40)."
    )
    L += [
        "",
        "| condition | n | win | loss | prov_fail | win_rate(valid) | median_call_gap | mean_survival | mean_deposits | mean_calls |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in cells:
        wr = "n/a" if c["win_rate_valid"] is None else f"{c['win_rate_valid']:.2f}"
        mg = "-" if c["median_call_gap"] is None else f"{c['median_call_gap']:.1f}"
        ms = "-" if c["mean_survival"] is None else f"{c['mean_survival']:.0f}"
        md = "-" if c["mean_deposits"] is None else f"{c['mean_deposits']:.1f}"
        mc = "-" if c["mean_calls"] is None else f"{c['mean_calls']:.0f}"
        L.append(
            f"| {c['condition']} | {c['n']} | {c['win']} | {c['loss']} | "
            f"{c['provider_failure']} | {wr} | {mg} | {ms} | {md} | {mc} |"
        )
    total_valid = sum(c["valid"] for c in cells)
    total_win = sum(c["win"] for c in cells)
    total_pf = sum(c["provider_failure"] for c in cells)
    L += [
        "",
        f"Band totals: {total_win}/{total_valid} wins over valid runs, "
        f"{total_pf} provider failures excluded.",
    ]
    text = "\n".join(L) + "\n"
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
