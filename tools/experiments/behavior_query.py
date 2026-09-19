"""Hypothesis queries over the behavior feature table.

Usage:
  behavior_query.py contrast --metric COL [--metric COL ...] --by KEY[,KEY]
      [--where COL=VAL ...] [--keeper-only] [--out FILE.md]
  behavior_query.py select --where COL=VAL ... --sort COL [--desc] [--n 10]
  behavior_query.py corr --metric COL --target survival_fraction_summary --by KEY [--where ...]

Keys: controller, level, arm (cadence_arm with replay rate), effort, outcome,
era, stratum, cell (controller|level|arm|effort). Filters accept COL=VAL,
COL!=VAL, COL>=NUM, COL<=NUM. Contrast prints per-group n, mean, median,
percentile-bootstrap 95 percent CI (2000 resamples, seeded) and, for two-group
contrasts, the difference with a bootstrap CI.
"""

from __future__ import annotations

import argparse
import csv
import random
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FEATURES = REPO_ROOT / "rebuttal/analysis/behavior_v1/features/episode_features.csv"
INDEX = REPO_ROOT / "rebuttal/analysis/behavior_v1/index/episodes.csv"


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load(features: Path, index: Path) -> list[dict]:
    idx = {}
    for r in csv.DictReader(open(index, encoding="utf-8")):
        parts = r["unit_id"].split("/")
        slug = parts[-1]
        cond = parts[-2]
        seed, att = slug[1:].split("_a")
        idx[(cond, int(seed), int(att))] = r
    rows = []
    for r in csv.DictReader(open(features, encoding="utf-8")):
        cond = r.get("condition_id_summary") or ""
        m = re.search(r"_s(\d+)_a(\d+)$", r.get("slug", ""))
        key = (cond, int(m.group(1)), int(m.group(2))) if m else None
        ir = idx.get(key, {}) if key else {}
        r["controller"] = r.get("controller_summary") or ir.get("controller")
        r["level"] = r.get("level_summary") or ir.get("level")
        rate = ir.get("replay_rate_hz") or r.get("latency_replay_rate_summary")
        arm = r.get("cadence_arm_summary") or ir.get("cadence_arm") or ""
        if arm.startswith("replay") and fnum(rate):
            arm = f"replay_{fnum(rate):g}Hz"
        r["arm"] = arm
        r["effort"] = r.get("reasoning_effort_summary") or ir.get("reasoning_effort") or "na"
        r["outcome"] = r.get("outcome_summary") or ir.get("outcome")
        r["era_"] = ir.get("era") or r.get("era")
        r["stratum"] = "scripted" if (r.get("controller") or "").startswith(("heuristic", "dp_replay")) else "llm"
        r["keeper_cell"] = ir.get("keeper_cell", "False")
        r["k"] = ir.get("interval_k") or ""
        r["cell"] = f"{r['controller']}|{r['level']}|{r['arm']}|{r['effort']}"
        rows.append(r)
    return rows


def apply_where(rows, wheres):
    out = rows
    for w in wheres or []:
        m = re.match(r"^([A-Za-z0-9_]+)(>=|<=|!=|=)(.*)$", w)
        if not m:
            raise SystemExit(f"bad filter {w}")
        col, op, val = m.groups()
        def keep(r, col=col, op=op, val=val):
            v = r.get(col)
            if op == "=":
                return str(v) == val
            if op == "!=":
                return str(v) != val
            x, y = fnum(v), fnum(val)
            if x is None or y is None:
                return False
            return x >= y if op == ">=" else x <= y
        out = [r for r in out if keep(r)]
    return out


def boot_ci(vals, reps=2000, seed=12345):
    if not vals:
        return (None, None)
    rng = random.Random(seed)
    n = len(vals)
    means = []
    for _ in range(reps):
        s = [vals[rng.randrange(n)] for _ in range(n)]
        means.append(sum(s) / n)
    means.sort()
    return means[int(0.025 * reps)], means[int(0.975 * reps) - 1]


def boot_diff(a, b, reps=2000, seed=777):
    rng = random.Random(seed)
    diffs = []
    for _ in range(reps):
        sa = [a[rng.randrange(len(a))] for _ in range(len(a))]
        sb = [b[rng.randrange(len(b))] for _ in range(len(b))]
        diffs.append(sum(sa) / len(sa) - sum(sb) / len(sb))
    diffs.sort()
    return diffs[int(0.025 * reps)], diffs[int(0.975 * reps) - 1]


def contrast(rows, metrics, by, out_lines):
    keys = by.split(",")
    groups = {}
    for r in rows:
        g = "|".join(str(r.get(k)) for k in keys)
        groups.setdefault(g, []).append(r)
    for metric in metrics:
        out_lines.append(f"\n### {metric} by {by}\n")
        out_lines.append("| group | n | mean | median | ci95 |")
        out_lines.append("|---|---:|---:|---:|---|")
        stats = {}
        for g, rs in sorted(groups.items()):
            vals = [fnum(r.get(metric)) for r in rs]
            vals = [v for v in vals if v is not None]
            if not vals:
                continue
            vals_sorted = sorted(vals)
            lo, hi = boot_ci(vals)
            stats[g] = vals
            out_lines.append(f"| {g} | {len(vals)} | {sum(vals) / len(vals):.3f} | {vals_sorted[len(vals) // 2]:.3f} | [{lo:.3f}, {hi:.3f}] |")
        if len(stats) == 2:
            (ga, a), (gb, b) = list(stats.items())
            lo, hi = boot_diff(a, b)
            out_lines.append(f"\ndifference {ga} minus {gb}: {sum(a) / len(a) - sum(b) / len(b):.3f} [{lo:.3f}, {hi:.3f}]")


def corr(rows, metric, target, by, out_lines):
    keys = by.split(",") if by else ["all"]
    groups = {}
    for r in rows:
        g = "|".join(str(r.get(k)) for k in keys) if by else "all"
        groups.setdefault(g, []).append(r)
    out_lines.append(f"\n### corr({metric}, {target}) by {by or 'all'}\n")
    out_lines.append("| group | n | pearson r | slope |")
    out_lines.append("|---|---:|---:|---:|")
    for g, rs in sorted(groups.items()):
        pairs = [(fnum(r.get(metric)), fnum(r.get(target))) for r in rs]
        pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
        if len(pairs) < 3:
            continue
        n = len(pairs)
        mx = sum(x for x, _ in pairs) / n
        my = sum(y for _, y in pairs) / n
        sxx = sum((x - mx) ** 2 for x, _ in pairs)
        syy = sum((y - my) ** 2 for _, y in pairs)
        sxy = sum((x - mx) * (y - my) for x, y in pairs)
        if sxx == 0 or syy == 0:
            continue
        out_lines.append(f"| {g} | {n} | {sxy / (sxx * syy) ** 0.5:.3f} | {sxy / sxx:.4f} |")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--features", type=Path, default=FEATURES)
    ap.add_argument("--index", type=Path, default=INDEX)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("contrast"); c.add_argument("--metric", action="append", required=True); c.add_argument("--by", required=True); c.add_argument("--where", action="append"); c.add_argument("--keeper-only", action="store_true"); c.add_argument("--out", type=Path)
    s = sub.add_parser("select"); s.add_argument("--where", action="append"); s.add_argument("--sort", required=True); s.add_argument("--desc", action="store_true"); s.add_argument("--n", type=int, default=10); s.add_argument("--cols", default="episode_key,outcome,survival_fraction_summary")
    k = sub.add_parser("corr"); k.add_argument("--metric", required=True); k.add_argument("--target", default="survival_fraction_summary"); k.add_argument("--by", default=""); k.add_argument("--where", action="append"); k.add_argument("--out", type=Path)
    args = ap.parse_args()
    rows = load(args.features, args.index)
    rows = apply_where(rows, args.where)
    if getattr(args, "keeper_only", False):
        rows = [r for r in rows if r.get("keeper_cell") == "True"]
    out_lines = []
    if args.cmd == "contrast":
        contrast(rows, args.metric, args.by, out_lines)
    elif args.cmd == "corr":
        corr(rows, args.metric, args.target, args.by, out_lines)
    else:
        rows = [r for r in rows if fnum(r.get(args.sort)) is not None]
        rows.sort(key=lambda r: fnum(r.get(args.sort)), reverse=args.desc)
        cols = args.cols.split(",")
        out_lines.append("| " + " | ".join(cols + [args.sort]) + " |")
        out_lines.append("|" + "---|" * (len(cols) + 1))
        for r in rows[: args.n]:
            out_lines.append("| " + " | ".join(str(r.get(c)) for c in cols + [args.sort]) + " |")
    text = "\n".join(out_lines) + "\n"
    print(text)
    if getattr(args, "out", None):
        args.out.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
