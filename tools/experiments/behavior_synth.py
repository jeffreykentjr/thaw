"""Synthesis aggregates over reading records and mechanical codes.

Usage:
  behavior_synth.py cells --index rebuttal/analysis/behavior_v1/index/episodes.csv
      --records DIR --mechanical FILE.jsonl --out DIR [--min-n 1]
  behavior_synth.py ideas --records DIR --out FILE.jsonl
  behavior_synth.py rubric --index FILE --records DIR --out FILE.csv

cells: one markdown per cell (model x level x arm x effort) with code
frequencies (reader and mechanical), rubric verdict rates, emergent codes,
instrument concerns, and up to three exemplar narratives (a win, the
shortest-lived loss, and a median-survival unit), plus cells.csv.
ideas: every metric idea harvested from the records, deduplicated by
normalized name, with citing units.
rubric: per-unit rubric verdicts (reader) as a CSV for conformance scoring.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
from pathlib import Path


def load_records(records_dir: Path) -> dict[str, dict]:
    out = {}
    for p in records_dir.rglob("*.record.json"):
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        key = p.relative_to(records_dir).as_posix().replace(".record.json", "")
        out[key] = rec
    return out


def load_mechanical(path: Path) -> dict[str, dict]:
    out = {}
    if not path.exists():
        return out
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        out[d["unit"]] = d
    return out


def index_key(row: dict) -> str:
    parts = row["unit_id"].split("/")
    slug = parts[-1]
    cond = parts[-2]
    batch = parts[1] if len(parts) > 3 else parts[0]
    seed, att = slug[1:].split("_a")
    return f"{batch}/{cond}/{cond}_s{seed}_a{att}"


def cell_of(row: dict) -> str:
    rate = row.get("replay_rate_hz") or ""
    arm = row.get("cadence_arm") or ""
    if arm.startswith("replay") and rate:
        arm = f"replay_{float(rate):g}Hz"
    return f"{row.get('controller')}|{row.get('level')}|{arm}|{row.get('reasoning_effort') or 'na'}"


def base_code(c: str) -> str:
    return re.sub(r"\(.*\)$", "", c or "")


def norm_name(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (s or "").lower()).strip("_")


def cmd_cells(args) -> int:
    rows = [r for r in csv.DictReader(open(args.index, encoding="utf-8")) if r.get("read_set") == "True"]
    records = load_records(args.records)
    mech = load_mechanical(args.mechanical)
    args.out.mkdir(parents=True, exist_ok=True)
    cells: dict[str, list] = collections.defaultdict(list)
    for r in rows:
        k = index_key(r)
        if k not in records:
            continue
        cells[cell_of(r)].append((r, records[k], mech.get(k, {})))
    summary_rows = []
    for cell, items in sorted(cells.items()):
        n = len(items)
        if n < args.min_n:
            continue
        keeper_n = sum(1 for r, _, _ in items if r.get("keeper_cell") == "True")
        surv = [float(r["survival_fraction"]) for r, _, _ in items if r.get("survival_fraction")]
        wins = sum(1 for r, _, _ in items if r.get("outcome") == "win")
        rc = collections.Counter()
        mc = collections.Counter()
        emg = collections.Counter()
        emg_def = {}
        rub = collections.defaultdict(collections.Counter)
        concerns = collections.Counter()
        ideas = collections.Counter()
        for r, rec, m in items:
            for c in rec.get("codes", []) or []:
                rc[base_code(c.get("code", ""))] += 1
            for c in m.get("codes", []) or []:
                mc[base_code(c.get("code", ""))] += 1
            for c in rec.get("emergent_codes", []) or []:
                emg[c.get("code", "")] += 1
                emg_def.setdefault(c.get("code", ""), c.get("definition", ""))
            for o in rec.get("rubric_observations", []) or []:
                rub[o.get("dimension")][o.get("verdict")] += 1
            for s in rec.get("instrument_concerns", []) or []:
                concerns[str(s)[:140]] += 1
            for mi in rec.get("metric_ideas", []) or []:
                ideas[norm_name(mi.get("name"))] += 1
        lines = [f"# Cell {cell}", "",
                 f"Units read: {n} (keeper-cell {keeper_n}); wins {wins}/{n}; mean survival {sum(surv) / len(surv):.3f}" if surv else f"Units read: {n}", "",
                 "## Codes (reader; mechanical in parentheses; fraction of units)", "",
                 "| code | reader | mechanical |", "|---|---:|---:|"]
        for code in sorted(set(rc) | set(mc)):
            lines.append(f"| {code} | {rc[code] / n:.2f} | {mc[code] / n:.2f} |" if code in mc or code in rc else "")
        lines += ["", "## Rubric verdicts (met / not_met / not_applicable)", "", "| dimension | met | not_met | n/a |", "|---|---:|---:|---:|"]
        for dim in sorted(rub, key=lambda d: int(re.sub(r"\D", "", d) or 0)):
            c = rub[dim]
            lines.append(f"| {dim} | {c.get('met', 0)} | {c.get('not_met', 0)} | {c.get('not_applicable', 0)} |")
        lines += ["", "## Emergent codes", ""] + ([f"- {k} ({v}): {emg_def.get(k, '')}" for k, v in emg.most_common(12)] or ["- none"])
        lines += ["", "## Instrument concerns (most frequent)", ""] + ([f"- ({v}) {k}" for k, v in concerns.most_common(8)] or ["- none"])
        lines += ["", "## Metric ideas (normalized names, count)", ""] + ([f"- {k} ({v})" for k, v in ideas.most_common(15)] or ["- none"])
        # exemplars
        by_surv = sorted(items, key=lambda t: float(t[0].get("survival_fraction") or 0))
        picks = []
        w = [t for t in items if t[0].get("outcome") == "win"]
        if w:
            picks.append(("win", w[0]))
        losses = [t for t in by_surv if t[0].get("outcome") == "loss"]
        if losses:
            picks.append(("shortest loss", losses[0]))
        if len(by_surv) >= 3:
            picks.append(("median survival", by_surv[len(by_surv) // 2]))
        lines += ["", "## Exemplars", ""]
        for label, (r, rec, m) in picks:
            lines.append(f"### {label}: {r['unit_id']} (outcome {r.get('outcome')}, survival {r.get('survival_fraction')})")
            lines.append("")
            lines.append(rec.get("narrative", "") or "")
            nf = rec.get("notable_failure")
            if isinstance(nf, dict) and nf.get("what"):
                lines.append("")
                lines.append(f"Notable failure (t={nf.get('ticks')}): {nf.get('what')} Why: {nf.get('why', '')}")
            lines.append("")
        fname = re.sub(r"[^A-Za-z0-9_.-]+", "_", cell) + ".md"
        (args.out / fname).write_text("\n".join(lines) + "\n", encoding="utf-8")
        summary_rows.append({"cell": cell, "n": n, "keeper_n": keeper_n, "wins": wins,
                             "mean_survival": round(sum(surv) / len(surv), 3) if surv else None,
                             "top_codes": " ".join(f"{k}:{v}" for k, v in rc.most_common(8)),
                             "top_emergent": " ".join(f"{k}:{v}" for k, v in emg.most_common(4)),
                             "file": fname})
    with open(args.out / "cells.csv", "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(summary_rows[0].keys()) if summary_rows else ["cell"])
        w.writeheader()
        w.writerows(summary_rows)
    print(f"wrote {len(summary_rows)} cell summaries to {args.out}")
    return 0


def cmd_ideas(args) -> int:
    records = load_records(args.records)
    ideas: dict[str, dict] = {}
    for unit, rec in records.items():
        for mi in rec.get("metric_ideas", []) or []:
            k = norm_name(mi.get("name"))
            if not k:
                continue
            d = ideas.setdefault(k, {"name": k, "raw_names": set(), "definitions": [], "why": [], "units": []})
            d["raw_names"].add(mi.get("name", ""))
            if len(d["definitions"]) < 5:
                d["definitions"].append(mi.get("definition", ""))
            if len(d["why"]) < 5:
                d["why"].append(mi.get("why", ""))
            d["units"].append(unit)
    with open(args.out, "w", encoding="utf-8") as h:
        for k, d in sorted(ideas.items(), key=lambda kv: -len(kv[1]["units"])):
            d["raw_names"] = sorted(d["raw_names"])
            d["n_units"] = len(d["units"])
            h.write(json.dumps(d) + "\n")
    print(f"wrote {len(ideas)} distinct metric ideas to {args.out}")
    return 0


def cmd_rubric(args) -> int:
    rows = [r for r in csv.DictReader(open(args.index, encoding="utf-8")) if r.get("read_set") == "True"]
    records = load_records(args.records)
    dims = [f"R{i}" for i in range(1, 13)]
    with open(args.out, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(["unit_id", "cell", "controller", "level", "cadence_arm", "replay_rate_hz", "reasoning_effort", "outcome", "survival_fraction", "keeper_cell", "reader_model"] + dims + ["met_count", "applicable_count", "conformance"])
        for r in rows:
            k = index_key(r)
            rec = records.get(k)
            if not rec:
                continue
            v = {o.get("dimension"): o.get("verdict") for o in rec.get("rubric_observations", []) or []}
            met = sum(1 for d in dims if v.get(d) == "met")
            app = sum(1 for d in dims if v.get(d) in ("met", "not_met"))
            w.writerow([r["unit_id"], cell_of(r), r.get("controller"), r.get("level"), r.get("cadence_arm"), r.get("replay_rate_hz"), r.get("reasoning_effort"), r.get("outcome"), r.get("survival_fraction"), r.get("keeper_cell"), (rec.get("_reader") or {}).get("model")] + [v.get(d, "") for d in dims] + [met, app, round(met / app, 3) if app else ""])
    print(f"wrote {args.out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cells"); c.add_argument("--index", type=Path, required=True); c.add_argument("--records", type=Path, required=True); c.add_argument("--mechanical", type=Path, required=True); c.add_argument("--out", type=Path, required=True); c.add_argument("--min-n", type=int, default=1)
    i = sub.add_parser("ideas"); i.add_argument("--records", type=Path, required=True); i.add_argument("--out", type=Path, required=True)
    r = sub.add_parser("rubric"); r.add_argument("--index", type=Path, required=True); r.add_argument("--records", type=Path, required=True); r.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    return {"cells": cmd_cells, "ideas": cmd_ideas, "rubric": cmd_rubric}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
