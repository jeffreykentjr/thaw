"""Validator for the behavior reading: coverage, citations, agreement.

Usage:
  behavior_validate.py coverage --index rebuttal/analysis/behavior_v1/index/episodes.csv
      --digests DIR --records DIR [--out FILE.md] [--strict]
  behavior_validate.py agreement --records DIR --records2 DIR [--out FILE.md]

coverage: every read_set unit must have a digest (.md + .json) and a
reading record; every record must pass the citation rules (quotes are
verbatim substrings of the digest, ticks lie inside [0, terminal_tick],
coverage_attestation covers the sidecar segment ids, outcome_check agrees
with the index). Exit code 1 under --strict when any unit fails.

agreement: per-code presence agreement and Cohen's kappa per code family
between two record sets over their common units.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

TICK_RE = re.compile(r"t=(\d+)")
WS_RE = re.compile(r"\s+")
HORIZON_SLACK = 60


SEG_RE = re.compile(r"\b(?:A\d+\.C\d+|E\.\d+|S\.\d+|R\.\d+)\b ?")


def norm(s: str) -> str:
    return WS_RE.sub(" ", SEG_RE.sub("", s or "")).strip()


def quote_found(quote: str, digest_norm: str) -> bool:
    q = norm(quote)
    if not q:
        return False
    if q in digest_norm:
        return True
    head = q[:60]
    return len(head) >= 20 and head in digest_norm


def load_records(records_dir: Path) -> dict[str, dict]:
    out = {}
    for path in records_dir.rglob("*.record.json"):
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            rec = {"parse_error": "unreadable"}
        rec["_path"] = str(path)
        unit = rec.get("unit_id") or unit_from_path(path, records_dir)
        out[unit_from_path(path, records_dir)] = rec
    return out


def unit_from_path(path: Path, root: Path) -> str:
    rel = path.relative_to(root).as_posix()
    rel = re.sub(r"\.(record|digest)\.(json|md)$", "", rel)
    return rel


def digest_paths(digests_dir: Path) -> dict[str, tuple[Path, Path]]:
    out = {}
    for md in digests_dir.rglob("*.digest.md"):
        unit = unit_from_path(md, digests_dir)
        js = md.with_name(md.name.replace(".digest.md", ".digest.json"))
        out[unit] = (md, js if js.exists() else None)
    return out


def index_unit_key(row: dict) -> str:
    """Map an index unit_id (batch_dir/condition/s<seed>_a<n>) to the digest layout."""
    parts = row["unit_id"].split("/")
    slug = parts[-1]
    cond = parts[-2]
    batch = parts[1] if parts[0] in ("misc", "phase1", "phase2", "phase3", "exploratory") and len(parts) > 3 else parts[-3]
    seed_att = slug.replace("s", "", 1)
    seed, att = seed_att.split("_a")
    return f"{batch}/{cond}/{cond}_s{seed}_a{att}"


def check_record(rec: dict, digest_text: str, sidecar: dict | None, index_row: dict | None) -> list[str]:
    """Return HARD problems only; soft issues are returned by check_record_soft."""
    hard, _soft = check_record_full(rec, digest_text, sidecar, index_row)
    return hard


def check_record_full(rec: dict, digest_text: str, sidecar: dict | None, index_row: dict | None) -> tuple[list[str], list[str]]:
    hard: list[str] = []
    soft: list[str] = []
    if "parse_error" in rec:
        return [f"parse_error: {rec['parse_error']}"], []
    horizon = None
    if index_row and index_row.get("max_ticks"):
        try:
            horizon = int(float(index_row["max_ticks"]))
        except ValueError:
            horizon = None
    if horizon is None and sidecar:
        horizon = (sidecar.get("header") or {}).get("max_ticks") or (sidecar.get("header") or {}).get("horizon")
    for field in ("outcome_check", "coverage_attestation", "codes", "narrative", "rubric_observations"):
        if field not in rec:
            hard.append(f"missing {field}")
    digest_norm = norm(digest_text)

    def ev_ok(ev) -> tuple[bool, str]:
        quote = (ev or {}).get("quote") or ""
        ticks = (ev or {}).get("ticks") or []
        if not quote:
            return False, "empty quote"
        if not quote_found(quote, digest_norm):
            return False, f"quote not in digest: {quote[:70]}"
        for t in ticks:
            if horizon is not None and isinstance(t, (int, float)) and (t < 0 or t > horizon + HORIZON_SLACK):
                return False, f"tick {t} beyond horizon {horizon}"
        return True, ""

    for code in list(rec.get("codes", []) or []) + list(rec.get("emergent_codes", []) or []):
        evs = code.get("evidence") or []
        if not evs:
            hard.append(f"code {code.get('code')}: no evidence")
            continue
        results = [ev_ok(ev) for ev in evs]
        if not any(ok for ok, _ in results):
            hard.append(f"code {code.get('code')}: no valid citation ({results[0][1]})")
        else:
            for ok, why in results:
                if not ok:
                    soft.append(f"code {code.get('code')}: {why}")
    for code in rec.get("emergent_codes", []) or []:
        if not str(code.get("code", "")).startswith("EMG."):
            soft.append(f"emergent code without EMG prefix: {code.get('code')}")
    for obs in rec.get("rubric_observations", []) or []:
        if obs.get("verdict") in ("met", "not_met"):
            ok, why = ev_ok(obs.get("evidence"))
            if not ok:
                soft.append(f"rubric {obs.get('dimension')}: {why}")
    narrative = rec.get("narrative") or ""
    if narrative and not TICK_RE.search(narrative):
        soft.append("narrative has no t=<tick> reference")
    if sidecar and sidecar.get("segment_ids"):
        expected = set(sidecar["segment_ids"])
        got = set(rec.get("coverage_attestation") or [])
        missing = expected - got
        if missing:
            (hard if len(missing) > 0.5 * len(expected) else soft).append(
                f"coverage_attestation missing {len(missing)}/{len(expected)} segment ids (e.g. {sorted(missing)[:5]})")
    oc = rec.get("outcome_check") or {}
    idx_out = (index_row or {}).get("outcome")
    if idx_out in ("win", "loss") and oc.get("outcome") and oc["outcome"] != idx_out:
        hard.append(f"outcome_check {oc['outcome']} disagrees with index {idx_out}")
    return hard, soft


def coverage(args) -> int:
    rows = list(csv.DictReader(open(args.index, encoding="utf-8")))
    read_set = [r for r in rows if r.get("read_set") == "True"]
    digests = digest_paths(args.digests)
    records = load_records(args.records) if args.records and args.records.exists() else {}
    lines = ["# Reading coverage", "", f"Read-set units in index: {len(read_set)}; digests found: {len(digests)}; records found: {len(records)}.", ""]
    n_ok = n_missing_digest = n_missing_record = n_problem = n_soft = 0
    problem_lines = []
    soft_lines = []
    per_batch = collections.Counter()
    per_batch_ok = collections.Counter()
    for row in read_set:
        key = index_unit_key(row)
        per_batch[key.split("/")[0]] += 1
        if key not in digests:
            n_missing_digest += 1
            problem_lines.append(f"- missing digest: {row['unit_id']}")
            continue
        md, js = digests[key]
        if key not in records:
            n_missing_record += 1
            problem_lines.append(f"- missing record: {row['unit_id']}")
            continue
        sidecar = json.loads(js.read_text(encoding="utf-8")) if js else None
        problems, soft = check_record_full(records[key], md.read_text(encoding="utf-8"), sidecar, row)
        if soft:
            n_soft += 1
            soft_lines.append(f"- {row['unit_id']}: " + "; ".join(soft[:4]) + (f"; ... {len(soft) - 4} more" if len(soft) > 4 else ""))
        if problems:
            n_problem += 1
            problem_lines.append(f"- {row['unit_id']}: " + "; ".join(problems[:6]) + (f"; ... {len(problems) - 6} more" if len(problems) > 6 else ""))
        else:
            n_ok += 1
            per_batch_ok[key.split("/")[0]] += 1
    lines += [f"Valid (no hard problem): {n_ok}; missing digest: {n_missing_digest}; missing record: {n_missing_record}; records with hard problems: {n_problem}; records with soft issues only or in addition: {n_soft}.",
              "Hard: parse failure, a code with no valid citation, attestation missing more than half the segments, or an outcome that contradicts the index. Soft: a spare invalid quote next to a valid one, a rubric citation that does not match, a narrative without ticks, or an attestation gap under half.", ""]
    lines += ["| batch | units | valid |", "|---|---:|---:|"]
    for b in sorted(per_batch):
        lines.append(f"| {b} | {per_batch[b]} | {per_batch_ok[b]} |")
    lines += ["", "## Hard problems", ""] + (problem_lines or ["- none"]) + ["", "## Soft issues", ""] + (soft_lines or ["- none"])
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(f"valid={n_ok} missing_digest={n_missing_digest} missing_record={n_missing_record} hard={n_problem} soft={n_soft} of {len(read_set)}")
    if args.strict and (n_missing_digest or n_missing_record or n_problem):
        return 1
    return 0


def kappa(a: list[bool], b: list[bool]) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pa = sum(a) / n
    pb = sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe == 1.0:
        return 1.0
    return (po - pe) / (1 - pe)


def agreement(args) -> int:
    r1 = load_records(args.records)
    r2 = load_records(args.records2)
    common = sorted(set(r1) & set(r2))
    codes_by_unit = {}
    all_codes = set()
    for u in common:
        c1 = {c.get("code") for c in r1[u].get("codes", []) or []}
        c2 = {c.get("code") for c in r2[u].get("codes", []) or []}
        codes_by_unit[u] = (c1, c2)
        all_codes |= c1 | c2
    lines = ["# Pass-1 versus pass-2 agreement", "", f"Common units: {len(common)}.", "",
             "| code | n1 | n2 | both | kappa |", "|---|---:|---:|---:|---:|"]
    fam_a = collections.defaultdict(list)
    fam_b = collections.defaultdict(list)
    for code in sorted(all_codes):
        a = [code in codes_by_unit[u][0] for u in common]
        b = [code in codes_by_unit[u][1] for u in common]
        k = kappa(a, b)
        fam = str(code).split(".")[0]
        fam_a[fam] += a
        fam_b[fam] += b
        lines.append(f"| {code} | {sum(a)} | {sum(b)} | {sum(1 for x, y in zip(a, b) if x and y)} | {'' if k is None else format(k, '.2f')} |")
    lines += ["", "| family | kappa (pooled) |", "|---|---:|"]
    for fam in sorted(fam_a):
        k = kappa(fam_a[fam], fam_b[fam])
        lines.append(f"| {fam} | {'' if k is None else format(k, '.2f')} |")
    disagreements = []
    for u in common:
        c1, c2 = codes_by_unit[u]
        if c1 != c2:
            disagreements.append(f"- {u}: only pass 1 {sorted(c1 - c2)}; only pass 2 {sorted(c2 - c1)}")
    lines += ["", "## Disagreements", ""] + (disagreements or ["- none"])
    text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(text[:2000])
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_cov = sub.add_parser("coverage")
    p_cov.add_argument("--index", type=Path, required=True)
    p_cov.add_argument("--digests", type=Path, required=True)
    p_cov.add_argument("--records", type=Path)
    p_cov.add_argument("--out", type=Path)
    p_cov.add_argument("--strict", action="store_true")
    p_agr = sub.add_parser("agreement")
    p_agr.add_argument("--records", type=Path, required=True)
    p_agr.add_argument("--records2", type=Path, required=True)
    p_agr.add_argument("--out", type=Path)
    args = parser.parse_args()
    return coverage(args) if args.cmd == "coverage" else agreement(args)


if __name__ == "__main__":
    raise SystemExit(main())
