#!/usr/bin/env python3
"""Paired comparison of two or more harness instruments on the same cells.

Each arm is a level-matrix run directory produced with one instrument
(for example chained vs stateless conversation mode) over the same
condition ids and seeds. Episodes are paired by (condition_id, seed) against
the first arm given (the reference), and every behavioral and instrument
metric is reported per arm with paired differences (arm minus reference).

The analyzer's own cell builder keys on (condition_id, seed) and would merge
two instruments into one cell, so this module builds its own pairs and only
borrows the analyzer's pure sign-flip test.

Verdict rules (the pre-stated reading rules of the instrument-equivalence
probe, docs/experiments/instrument_equivalence.md): an arm is FLAGGED when
all n paired differences on a primary endpoint share a sign and every one
exceeds the threshold; otherwise it PASSES. Thresholds: survival_fraction
0.10 absolute; deposits by 4000 and by 8000 25 percent relative to the
reference episode's value; decision_efficiency 0.10 absolute. Replay arms
additionally report the latency p50 shift and flag above 15 percent. With
n = 3 these are consistency checks, not tests; sign-flip p-values are
reported only for n >= 5.

Usage:
    compare_instruments.py --arm A=runs/eq_A --arm C=runs/eq_C \
        [--ticks 2000,4000,8000] [--out-json PATH] [--out-md PATH] \
        [--rules default|none]
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parents[1])):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import behavioral_readouts as br  # noqa: E402
from analyze_level_matrix import INFRA_OUTCOMES, sign_flip_p_value  # noqa: E402

from episode_metrics import deposits_by_tick, episode_behavior, resolve_trace  # noqa: E402

DEFAULT_TICKS = (2000, 4000, 8000)

# (metric key, display name, kind) -- kind selects formatting and the
# relative-vs-absolute difference used by the rules.
BEHAVIOR_METRICS = (
    ("survival_fraction", "survival_fraction", "abs"),
    ("survival_ticks", "survival_ticks", "count"),
    ("deposits_final", "deposits_final", "count"),
    ("decision_efficiency", "decision_efficiency", "abs"),
    ("dispatch_turns", "dispatch_turns", "count"),
    ("clock_turns", "clock_turns", "count"),
    ("observe_turns", "observe_turns", "count"),
    ("decision_turns", "decision_turns", "count"),
)
INSTRUMENT_METRICS = (
    ("calls", "calls", "count"),
    ("tokens_prompt", "tokens_prompt", "count"),
    ("tokens_cached", "tokens_cached", "count"),
    ("tokens_cache_write", "tokens_cache_write", "count"),
    ("tokens_completion", "tokens_completion", "count"),
    ("cached_fraction", "cached_fraction", "abs"),
    ("cost_usd", "cost_usd", "usd"),
    ("cost_usd_legacy_flat", "cost_usd_legacy_flat", "usd"),
    ("resets", "resets", "count"),
    ("compactions", "compactions", "count"),
    ("output_cap_retries", "output_cap_retries", "count"),
    ("latency_p50_ms", "latency_p50_ms", "count"),
    ("latency_p95_ms", "latency_p95_ms", "count"),
)
REPLAY_METRICS = (
    ("latency_replay_total_ticks", "latency_replay_total_ticks", "count"),
    ("ticks_per_call", "ticks_per_call", "abs"),
    ("latency_p50_ms", "latency_p50_ms", "count"),
)

RULES = {
    "survival_fraction": ("abs", 0.10),
    "deposits_by_4000": ("rel", 0.25),
    "deposits_by_8000": ("rel", 0.25),
    "decision_efficiency": ("abs", 0.10),
}
REPLAY_LATENCY_RULE = 0.15
# Fewer matched pairs than this cannot FLAG: the pre-stated rules speak of a
# consistent-sign shift across the probe's seed set, not across whatever
# survived an infra failure.
DEFAULT_MIN_PAIRS = 3


def parse_arm(spec: str) -> tuple[str, Path]:
    if "=" not in spec:
        raise SystemExit(f"--arm expects LABEL=RUN_DIR, got {spec!r}")
    label, path = spec.split("=", 1)
    label = label.strip()
    if not label:
        raise SystemExit(f"--arm label is empty in {spec!r}")
    return label, Path(path).expanduser()


def load_summary_rows(run_dir: Path) -> list[dict]:
    """Latest attempt per (condition_id, seed) from summary.jsonl (root or
    llm/summary.jsonl)."""
    candidates = [run_dir / "summary.jsonl", run_dir / "llm" / "summary.jsonl"]
    path = next((c for c in candidates if c.is_file()), None)
    if path is None:
        raise SystemExit(f"no summary.jsonl under {run_dir}")
    best: dict[tuple, dict] = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        key = (row.get("condition_id"), row.get("seed"))
        attempt = int(row.get("attempt") or 0)
        if key not in best or attempt > int(best[key].get("attempt") or 0):
            best[key] = row
    return [best[k] for k in sorted(best, key=lambda k: (str(k[0]), int(k[1] or 0)))]


def episode_paths(run_dir: Path, row: dict) -> tuple[Path | None, Path | None]:
    cond = str(row.get("condition_id"))
    slug = f"{cond}_s{row.get('seed')}_a{row.get('attempt')}"
    base = run_dir
    if not (base / cond).is_dir() and (base / "llm" / cond).is_dir():
        base = base / "llm"
    trace = resolve_trace(base / cond / "traces" / f"{slug}.jsonl")
    metrics = base / cond / "metrics" / f"{slug}.bin"
    return (trace if trace.is_file() else None,
            metrics if metrics.is_file() else None)


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def episode_record(run_dir: Path, row: dict, ticks) -> dict:
    """Flat metric dict for one episode: summary-row fields plus trace and
    metrics-file derived quantities."""
    trace, metrics = episode_paths(run_dir, row)
    rec = {
        "condition_id": row.get("condition_id"),
        "seed": row.get("seed"),
        "attempt": row.get("attempt"),
        "outcome": row.get("outcome"),
        "cadence_arm": row.get("cadence_arm"),
        "infra_excluded": bool(row.get("infra_excluded")),
        "censored": bool(row.get("censored")),
        "conversation_mode": row.get("conversation_mode"),
        "cache_mode": row.get("cache_mode"),
        "mechanics_in_system_prompt": row.get("mechanics_in_system_prompt"),
        "survival_fraction": _num(row.get("survival_fraction")),
        "survival_ticks": _num(row.get("survival_ticks")),
        "tokens_prompt": _num(row.get("tokens_prompt")),
        "tokens_cached": _num(row.get("tokens_cached")),
        "tokens_cache_write": _num(row.get("tokens_cache_write")),
        "tokens_completion": _num(row.get("tokens_completion")),
        "cost_usd": _num(row.get("cost_usd")),
        "cost_usd_legacy_flat": _num(row.get("cost_usd_legacy_flat")),
        "latency_replay_total_ticks": _num(row.get("latency_replay_total_ticks")),
        "trace_path": str(trace) if trace else None,
        "metrics_path": str(metrics) if metrics else None,
    }
    tp = rec["tokens_prompt"]
    tc = rec["tokens_cached"]
    rec["cached_fraction"] = (tc / tp) if tp and tc is not None else None

    for t in ticks:
        rec[f"deposits_by_{t}"] = None
    rec["deposits_final"] = None
    rec["deposits_trace_total"] = None
    if metrics is not None:
        try:
            d = deposits_by_tick(metrics, ticks)
        except Exception:
            d = {}
        for t in ticks:
            rec[f"deposits_by_{t}"] = d.get(t, d.get(str(t)))
        rec["deposits_final"] = d.get("final")

    beh_keys = (
        "decision_turns", "dispatch_turns", "clock_turns", "observe_turns",
        "decision_efficiency", "resets", "compactions", "output_cap_retries",
        "latency_p50_ms", "latency_p95_ms", "calls",
    )
    for k in beh_keys:
        rec[k] = None
    if trace is not None:
        try:
            beh = episode_behavior(trace)
        except Exception:
            beh = {}
        for k in beh_keys:
            rec[k] = _num(beh.get(k))
        steps = br.load_trace(trace)
        rec["deposits_trace_total"] = sum(
            1 for s in steps
            if s.get("action_name") == "deposit"
            and s.get("action_result") == "success"
        )
        if rec["deposits_final"] is None:
            # No metrics file: use the trace count for the final total only.
            rec["deposits_final"] = rec["deposits_trace_total"]
    calls = rec.get("calls")
    lrt = rec.get("latency_replay_total_ticks")
    rec["ticks_per_call"] = (lrt / calls) if calls and lrt is not None else None
    rec["is_replay"] = str(rec.get("cadence_arm") or "").startswith(
        ("replay", "rt")
    )
    return rec


def _is_infra_row(row: dict) -> bool:
    """An infra-excluded attempt is not a measurement; the analyzer's rule
    (analyze_level_matrix.classify) is reused so the two never diverge."""
    return row.get("infra_excluded") is True or row.get("outcome") in INFRA_OUTCOMES


def load_arm(label: str, run_dir: Path, ticks) -> dict:
    rows = load_summary_rows(run_dir)
    valid = [r for r in rows if not _is_infra_row(r)]
    infra = [r for r in rows if _is_infra_row(r)]
    episodes = [episode_record(run_dir, r, ticks) for r in valid]
    return {
        "label": label,
        "run_dir": str(run_dir),
        "episodes": {(e["condition_id"], e["seed"]): e for e in episodes},
        "infra": {
            (r.get("condition_id"), r.get("seed")): {
                "condition_id": r.get("condition_id"), "seed": r.get("seed"),
                "attempt": r.get("attempt"), "outcome": r.get("outcome"),
            }
            for r in infra
        },
    }


def _diff(a, b):
    """arm minus reference, or None when either side is missing."""
    if a is None or b is None:
        return None
    return a - b


def paired_table(reference: dict, arm: dict, metric_keys) -> dict:
    """Per-metric paired differences of arm minus reference over matched
    (condition_id, seed) pairs."""
    keys = sorted(
        set(reference["episodes"]) & set(arm["episodes"]),
        key=lambda k: (str(k[0]), int(k[1] or 0)),
    )
    infra_keys = set(reference.get("infra", {})) | set(arm.get("infra", {}))
    missing_in_arm = sorted(
        set(reference["episodes"]) - set(arm["episodes"]) - infra_keys
    )
    missing_in_ref = sorted(
        set(arm["episodes"]) - set(reference["episodes"]) - infra_keys
    )
    unpaired_infra = sorted(
        (k, label)
        for side, label in ((reference, reference["label"]), (arm, arm["label"]))
        for k in side.get("infra", {})
    )
    out = {
        "pairs": [list(k) for k in keys],
        "missing_in_arm": [list(k) for k in missing_in_arm],
        "missing_in_reference": [list(k) for k in missing_in_ref],
        # (condition_id, seed, arm label) whose latest attempt was infra-excluded
        # and therefore never enters a pair.
        "unpaired_infra": [[k[0], k[1], label] for k, label in unpaired_infra],
        "metrics": {},
    }
    for key in metric_keys:
        per_pair = []
        for k in keys:
            a = arm["episodes"][k].get(key)
            b = reference["episodes"][k].get(key)
            per_pair.append({
                "condition_id": k[0], "seed": k[1],
                "arm": a, "reference": b,
                "diff": _diff(a, b),
                "rel_diff": (
                    (a - b) / b if a is not None and b not in (None, 0) else None
                ),
            })
        diffs = [p["diff"] for p in per_pair if p["diff"] is not None]
        n = len(diffs)
        same_sign = 0
        if diffs:
            pos = sum(1 for d in diffs if d > 0)
            neg = sum(1 for d in diffs if d < 0)
            same_sign = max(pos, neg)
        out["metrics"][key] = {
            "per_pair": per_pair,
            "n": n,
            "mean_diff": statistics.mean(diffs) if diffs else None,
            "min_diff": min(diffs) if diffs else None,
            "max_diff": max(diffs) if diffs else None,
            "same_sign_count": same_sign,
            "sign_flip_p": (
                sign_flip_p_value(diffs, seed=0) if n >= 5 else "n/a"
            ),
        }
    return out


def apply_rules(table: dict, rules: dict = RULES,
                min_pairs: int = DEFAULT_MIN_PAIRS) -> dict:
    """The pre-stated reading rules as coded predicates.

    A metric FLAGs only when at least ``min_pairs`` matched pairs exist, every
    paired difference has the same sign, and every magnitude exceeds the
    threshold. With fewer pairs the metric reports INSUFFICIENT_PAIRS rather
    than a verdict the rules never stated. For relative thresholds a zero
    reference value with a nonzero arm value counts as exceeding (the ratio is
    undefined but the shift is unbounded) and is labelled as such.
    """
    checks = {}
    flagged = False
    insufficient = []
    for key, (kind, threshold) in rules.items():
        m = table["metrics"].get(key)
        if not m or m["n"] == 0:
            checks[key] = {"verdict": "no data", "n": 0}
            continue
        pairs = [p for p in m["per_pair"] if p["diff"] is not None]
        magnitudes = []
        exceeds = []
        notes = []
        for p in pairs:
            if kind == "abs":
                mag = abs(p["diff"])
                magnitudes.append(mag)
                exceeds.append(mag > threshold)
            elif p["rel_diff"] is not None:
                mag = abs(p["rel_diff"])
                magnitudes.append(mag)
                exceeds.append(mag > threshold)
            else:
                # reference is 0 (rel_diff undefined); arm nonzero is an
                # unbounded shift, arm zero is no shift (diff 0, sign 0).
                magnitudes.append("undefined ratio (ref 0)")
                exceeds.append(p["diff"] != 0)
                notes.append(f"s{p['seed']}: undefined ratio (ref 0)")
        signs = {(p["diff"] > 0) - (p["diff"] < 0) for p in pairs}
        all_same_sign = len(signs) == 1 and 0 not in signs
        all_exceed = bool(pairs) and all(exceeds)
        n = len(pairs)
        if n < min_pairs:
            verdict = f"INSUFFICIENT_PAIRS (n={n})"
            insufficient.append(n)
        elif all_same_sign and all_exceed:
            verdict = "FLAG"
        else:
            verdict = "PASS"
        flagged = flagged or verdict == "FLAG"
        checks[key] = {
            "verdict": verdict,
            "kind": kind,
            "threshold": threshold,
            "min_pairs": min_pairs,
            "n": n,
            "all_same_sign": all_same_sign,
            "all_exceed_threshold": all_exceed,
            "magnitudes": magnitudes,
            "notes": notes,
        }
    if flagged:
        overall = "FLAG"
    elif insufficient:
        overall = f"INSUFFICIENT_PAIRS (n={min(insufficient)})"
    else:
        overall = "PASS"
    return {"verdict": overall, "min_pairs": min_pairs, "checks": checks}


def replay_latency_check(reference: dict, arm: dict) -> dict | None:
    keys = [
        k for k in set(reference["episodes"]) & set(arm["episodes"])
        if reference["episodes"][k].get("is_replay")
    ]
    if not keys:
        return None
    ref = [reference["episodes"][k]["latency_p50_ms"] for k in keys]
    val = [arm["episodes"][k]["latency_p50_ms"] for k in keys]
    ref = [v for v in ref if v]
    val = [v for v in val if v]
    if not ref or not val:
        return {"verdict": "no data"}
    ref_p50 = statistics.median(ref)
    arm_p50 = statistics.median(val)
    shift = (arm_p50 - ref_p50) / ref_p50
    return {
        "reference_p50_ms": ref_p50,
        "arm_p50_ms": arm_p50,
        "shift_fraction": shift,
        "threshold": REPLAY_LATENCY_RULE,
        "verdict": "FLAG" if abs(shift) > REPLAY_LATENCY_RULE else "PASS",
        "n_pairs": len(keys),
    }


def build_report(arms: list[tuple[str, Path]], ticks, rules: str = "default",
                 min_pairs: int = DEFAULT_MIN_PAIRS) -> dict:
    ticks = tuple(int(t) for t in ticks)
    loaded = [load_arm(label, path, ticks) for label, path in arms]
    reference = loaded[0]
    deposit_keys = tuple(f"deposits_by_{t}" for t in ticks)
    behavior_keys = tuple(k for k, _, _ in BEHAVIOR_METRICS) + deposit_keys
    instrument_keys = tuple(k for k, _, _ in INSTRUMENT_METRICS)
    replay_keys = tuple(k for k, _, _ in REPLAY_METRICS)
    reference_is_replay = any(
        e.get("is_replay") for e in reference["episodes"].values()
    )
    report = {
        "reference": reference["label"],
        "reference_is_replay": reference_is_replay,
        "ticks": list(ticks),
        "rules": rules,
        "min_pairs": min_pairs,
        "arms": [
            {
                "label": a["label"],
                "run_dir": a["run_dir"],
                "episodes": [
                    a["episodes"][k] for k in sorted(
                        a["episodes"], key=lambda k: (str(k[0]), int(k[1] or 0))
                    )
                ],
                "infra_excluded": [
                    a["infra"][k] for k in sorted(
                        a["infra"], key=lambda k: (str(k[0]), int(k[1] or 0))
                    )
                ],
            }
            for a in loaded
        ],
        "comparisons": {},
    }
    for arm in loaded[1:]:
        comp = {
            "behavior": paired_table(reference, arm, behavior_keys),
            "instrument": paired_table(reference, arm, instrument_keys),
            "replay": paired_table(reference, arm, replay_keys),
        }
        if rules != "none":
            comp["verdict"] = apply_rules(comp["behavior"], min_pairs=min_pairs)
            comp["replay_latency"] = (
                replay_latency_check(reference, arm) if reference_is_replay
                else None
            )
        report["comparisons"][arm["label"]] = comp
    return report


def _fmt(v, kind="abs"):
    if v is None:
        return "-"
    if isinstance(v, str):
        return v
    if kind == "count":
        return f"{v:.0f}" if float(v).is_integer() else f"{v:.1f}"
    if kind == "usd":
        return f"{v:.4f}"
    return f"{v:.3f}"


def render_markdown(report: dict) -> str:
    lines = ["# Instrument comparison", ""]
    lines.append(f"Reference arm: {report['reference']}. Ticks: "
                 f"{', '.join(str(t) for t in report['ticks'])}. "
                 f"Rules: {report['rules']}.")
    lines.append("")
    ticks = report["ticks"]
    deposit_cols = [f"deposits_by_{t}" for t in ticks]

    lines.append("## Per-episode behavior")
    lines.append("")
    head = ["arm", "condition", "seed", "outcome", "survival_fraction",
            *deposit_cols, "deposits_final", "decision_eff", "dispatch",
            "clock", "observe"]
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "---|" * len(head))
    for arm in report["arms"]:
        for e in arm["episodes"]:
            row = [arm["label"], str(e["condition_id"]), str(e["seed"]),
                   str(e.get("outcome")), _fmt(e.get("survival_fraction")),
                   *[_fmt(e.get(c), "count") for c in deposit_cols],
                   _fmt(e.get("deposits_final"), "count"),
                   _fmt(e.get("decision_efficiency")),
                   _fmt(e.get("dispatch_turns"), "count"),
                   _fmt(e.get("clock_turns"), "count"),
                   _fmt(e.get("observe_turns"), "count")]
            lines.append("| " + " | ".join(row) + " |")
    lines.append("")

    lines.append("## Per-episode instrument")
    lines.append("")
    head = ["arm", "condition", "seed", "mode", "calls", "tokens_prompt",
            "cached_frac", "write_tok", "cost_usd", "legacy_flat", "resets",
            "cap_retries", "lat_p50_ms", "lat_p95_ms"]
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "---|" * len(head))
    for arm in report["arms"]:
        for e in arm["episodes"]:
            mode = f"{e.get('conversation_mode')}/{e.get('cache_mode')}/" \
                   f"mech={e.get('mechanics_in_system_prompt')}"
            row = [arm["label"], str(e["condition_id"]), str(e["seed"]), mode,
                   _fmt(e.get("calls"), "count"),
                   _fmt(e.get("tokens_prompt"), "count"),
                   _fmt(e.get("cached_fraction")),
                   _fmt(e.get("tokens_cache_write"), "count"),
                   _fmt(e.get("cost_usd"), "usd"),
                   _fmt(e.get("cost_usd_legacy_flat"), "usd"),
                   _fmt(e.get("resets"), "count"),
                   _fmt(e.get("output_cap_retries"), "count"),
                   _fmt(e.get("latency_p50_ms"), "count"),
                   _fmt(e.get("latency_p95_ms"), "count")]
            lines.append("| " + " | ".join(row) + " |")
    lines.append("")

    for label, comp in report["comparisons"].items():
        lines.append(f"## {label} minus {report['reference']}: paired differences")
        lines.append("")
        head = ["metric", "n", "mean_diff", "min", "max", "same_sign", "sign_flip_p",
                "per-seed diffs"]
        lines.append("| " + " | ".join(head) + " |")
        lines.append("|" + "---|" * len(head))
        for section in ("behavior", "instrument"):
            for key, m in comp[section]["metrics"].items():
                kind = "usd" if key.startswith("cost") else (
                    "count" if key not in (
                        "survival_fraction", "decision_efficiency",
                        "cached_fraction",
                    ) else "abs"
                )
                per = ", ".join(
                    f"s{p['seed']}:{_fmt(p['diff'], kind)}" for p in m["per_pair"]
                )
                lines.append("| " + " | ".join([
                    key, str(m["n"]), _fmt(m["mean_diff"], kind),
                    _fmt(m["min_diff"], kind), _fmt(m["max_diff"], kind),
                    str(m["same_sign_count"]),
                    _fmt(m["sign_flip_p"]) if not isinstance(m["sign_flip_p"], str)
                    else m["sign_flip_p"],
                    per,
                ]) + " |")
        if comp["behavior"]["missing_in_arm"] or comp["behavior"]["missing_in_reference"]:
            lines.append("")
            lines.append(
                f"Unpaired: missing in {label}: "
                f"{comp['behavior']['missing_in_arm']}; missing in "
                f"{report['reference']}: {comp['behavior']['missing_in_reference']}."
            )
        if comp["behavior"]["unpaired_infra"]:
            lines.append("")
            lines.append(
                "Unpaired (infra): "
                + "; ".join(
                    f"{c} seed {sd} in {lab}"
                    for c, sd, lab in comp["behavior"]["unpaired_infra"]
                )
                + " (latest attempt infra-excluded; not a measurement)."
            )
        lines.append("")
        rep = comp["replay"]
        if report.get("reference_is_replay") and any(
            m["n"] for m in rep["metrics"].values()
        ):
            lines.append(f"### {label}: replay arm")
            lines.append("")
            lines.append("| metric | n | mean_diff | per-seed |")
            lines.append("|---|---|---|---|")
            for key, m in rep["metrics"].items():
                per = ", ".join(
                    f"s{p['seed']}:{_fmt(p['arm'], 'count')} vs {_fmt(p['reference'], 'count')}"
                    for p in m["per_pair"]
                )
                lines.append(
                    f"| {key} | {m['n']} | {_fmt(m['mean_diff'], 'count')} | {per} |"
                )
            lines.append("")
        if "verdict" in comp:
            lines.append(f"### {label}: verdict {comp['verdict']['verdict']}")
            lines.append("")
            lines.append(
                f"Minimum pairs for a FLAG: {comp['verdict'].get('min_pairs', '-')}."
            )
            lines.append("")
            lines.append("| rule | verdict | n | all_same_sign | all_exceed | threshold | magnitudes |")
            lines.append("|---|---|---|---|---|---|---|")
            for key, c in comp["verdict"]["checks"].items():
                mags = ", ".join(
                    m if isinstance(m, str) else _fmt(m)
                    for m in c.get("magnitudes", [])
                ) if c.get("magnitudes") else "-"
                lines.append(
                    f"| {key} | {c['verdict']} | {c.get('n', 0)} | "
                    f"{c.get('all_same_sign', '-')} | "
                    f"{c.get('all_exceed_threshold', '-')} | "
                    f"{c.get('kind', '-')} {c.get('threshold', '-')} | {mags} |"
                )
            rl = comp.get("replay_latency")
            if rl:
                if rl.get("verdict") == "no data":
                    lines.append("| replay_latency_p50 | no data | - | - | - | - | - |")
                else:
                    lines.append(
                        f"| replay_latency_p50 | {rl['verdict']} | {rl['n_pairs']} | - | - | "
                        f"rel {rl['threshold']} | "
                        f"{rl['reference_p50_ms']:.0f} -> {rl['arm_p50_ms']:.0f} ms "
                        f"({rl['shift_fraction']:+.1%}) |"
                    )
            lines.append("")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--arm", action="append", required=True,
                        help="LABEL=RUN_DIR; repeat; the first is the reference")
    parser.add_argument("--ticks", default=",".join(str(t) for t in DEFAULT_TICKS),
                        help="comma-separated deposit checkpoints (ticks)")
    parser.add_argument("--rules", choices=("default", "none"), default="default")
    parser.add_argument("--min-pairs", type=int, default=DEFAULT_MIN_PAIRS,
                        help="matched pairs required before a rule can FLAG "
                             f"(default {DEFAULT_MIN_PAIRS})")
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args(argv)
    arms = [parse_arm(s) for s in args.arm]
    ticks = [int(t) for t in args.ticks.split(",") if t.strip()]
    report = build_report(arms, ticks, rules=args.rules, min_pairs=args.min_pairs)
    md = render_markdown(report)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
