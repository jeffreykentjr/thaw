"""Corpus index for the behavior analysis of archived Thaw episodes.

Builds one canonical episode table from the S3 mirror under
rebuttal/analysis/behavior_v1/corpus (manifests, summary rows, run status)
plus the bucket listing snapshot, classifies every episode (era, model,
condition, arm, rate, effort, keeper cell), records which bulk artifacts
(trace, log, metrics bin) exist for it, and writes the inconsistency and
coverage reports.

Usage:
  behavior_corpus.py index --corpus DIR --listing FILE --out DIR
      [--keeper-cis rebuttal/runs/stats_v1/keeper_cell_cis.txt]
  behavior_corpus.py sync-plan --listing FILE --selection keeper_all

The index is built from manifests and summary rows, never from key layout
alone, because the bucket carries three layouts (phase/run, phase/batch/run,
corrected/run).
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

KEEPER_BINARY_PREFIX = "d39c71f491bf"
# Local rebuild of the same source (ec5dd242), validated field for field
# against archived Linux rows and the section 4c curve; used for the
# 2026-09-10 scripted reference batch and the Nemotron re-runs after the
# harness fixes (docs/experiments/harness_fixes_2026_09_10.md).
KEEPER_BINARY_PREFIXES = (KEEPER_BINARY_PREFIX, "9b8b13d3ec59")
INFRA_OUTCOMES = {"provider_failure", "infrastructure_failure", "action_budget_exhausted"}
BULK_DIRS = ("logs", "traces", "metrics")
SLUG_RE = re.compile(r"^(?P<cond>.+)_s(?P<seed>\d+)_a(?P<attempt>\d+)\.(?P<ext>log|jsonl|jsonl\.gz|bin)$")
LISTING_RE = re.compile(r"^(\S+)\s+(\S+)\s+(\d+)\s+(.+)$")
LANE_CONFIG_PREFIX = {
    "4ce3d8": "E133B50", "f683b1": "E160S130B50", "b74f13": "THAW",
    "0d2619": "FLOODR3", "525446": "LATSTRESS", "1c123a": "L0",
}
SELECTIONS = {
    "keeper_all": re.compile(r"^thaw-experiments/misc/(seed-|env-|econ-probe|converse-probe|compaction-probe|nemofix-)"),
    "scripted_ref": re.compile(r"^thaw-experiments/(misc/econ-screen-v1/.*E133B50|misc/econ-cert|corrected/phase12_scripted_1x_v1)"),
    "corrected_llm": re.compile(r"^thaw-experiments/corrected/phase12_llm_1x_v1"),
}
PROBE_BATCH_PREFIXES = (
    "econ-probe", "env-", "converse-probe", "compaction-probe", "preflight",
    "audit", "quickstart", "local-", "econ-fake", "cost-floor",
)


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                rows.append({"_parse_error": line[:80]})
    return rows


def parse_listing(path: Path) -> dict[str, dict]:
    """Return key -> {size, date} from an `aws s3 ls --recursive` dump."""
    out = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            match = LISTING_RE.match(line.rstrip("\n"))
            if not match:
                continue
            date, _time, size, key = match.groups()
            out[key] = {"size": int(size), "date": date}
    return out


def bulk_index(listing: dict[str, dict]) -> dict[tuple, dict]:
    """Map (batch_dir, condition_id, seed, attempt) -> {kind: (key, size)}."""
    out: dict[tuple, dict] = collections.defaultdict(dict)
    for key, meta in listing.items():
        parts = key.split("/")
        if len(parts) < 4 or parts[-2] not in BULK_DIRS:
            continue
        match = SLUG_RE.match(parts[-1])
        if not match:
            continue
        kind = parts[-2]
        cond_dir = parts[-3]
        batch_dir = "/".join(parts[1:-3])
        unit = (batch_dir, cond_dir, int(match["seed"]), int(match["attempt"]))
        out[unit][kind] = (key, meta["size"])
        out[unit].setdefault("_slug_cond", match["cond"])
    return out


def discover_batches(corpus: Path) -> list[dict]:
    """Every directory holding a manifest.json or summary.jsonl."""
    seen = {}
    for path in list(corpus.rglob("manifest.json")) + list(corpus.rglob("summary.jsonl")):
        rel = path.parent.relative_to(corpus).as_posix()
        seen.setdefault(rel, {"batch_dir": rel, "manifest": None, "summary": None})
        if path.name == "manifest.json":
            seen[rel]["manifest"] = path
        else:
            seen[rel]["summary"] = path
    batches = []
    for rel, entry in sorted(seen.items()):
        manifest = json.load(open(entry["manifest"])) if entry["manifest"] else {}
        status_path = corpus / rel / "run_status.json"
        status = json.load(open(status_path)) if status_path.exists() else {}
        rows = read_jsonl(entry["summary"]) if entry["summary"] else []
        runtime = manifest.get("runtime") or {}
        git = manifest.get("git") or {}
        batches.append({
            "batch_dir": rel,
            "phase": rel.split("/")[0],
            "batch_id": manifest.get("batch_id") or (rows[0].get("batch_id") if rows else None) or rel.split("/")[-1],
            "has_manifest": bool(entry["manifest"]),
            "has_summary": bool(entry["summary"]),
            "n_rows": len(rows),
            "created": manifest.get("created"),
            "family": manifest.get("family"),
            "git_commit": (git.get("commit") or "")[:12],
            "simulator_sha12": (runtime.get("simulator_sha256") or "")[:12],
            "simulator_path": runtime.get("simulator_path"),
            "platform": runtime.get("platform"),
            "controllers_llm": json.dumps((manifest.get("controllers") or {}).get("llm") or {}, sort_keys=True),
            "llm_replay_rates": json.dumps((manifest.get("cadence_grid") or {}).get("llm_replay_rates")),
            "jitter_cv": (manifest.get("cadence_grid") or {}).get("jitter_cv"),
            "llm_instrument": json.dumps(manifest.get("llm_instrument") or {}, sort_keys=True),
            "s3_destination": manifest.get("s3_destination"),
            "run_completed": status.get("completed"),
            "cap_hit": status.get("cap_hit"),
            "spend_usd": status.get("cumulative_spend_usd"),
            "_manifest": manifest,
            "_rows": rows,
        })
    return batches


def classify_era(batch: dict, row: dict) -> str:
    batch_id = (batch["batch_id"] or "").lower()
    if batch["simulator_sha12"].startswith(KEEPER_BINARY_PREFIXES):
        return "keeper"
    if batch["phase"] == "corrected" or batch_id.startswith("corrected"):
        return "corrected"
    if any(batch_id.startswith(p) for p in PROBE_BATCH_PREFIXES):
        return "probe"
    if batch["phase"] in ("phase1", "phase2", "phase3", "exploratory"):
        return "prefix"
    return "other"


def resolve_model(batch: dict, row: dict) -> str | None:
    served = row.get("served_model")
    if served:
        return served
    controllers = json.loads(batch["controllers_llm"] or "{}")
    controller = row.get("controller")
    if controller in controllers:
        return controllers[controller]
    instrument = json.loads(batch["llm_instrument"] or "{}")
    if row.get("stratum") == "llm" and instrument.get("converse_model"):
        return instrument["converse_model"]
    return None


def resolve_rate(batch: dict, row: dict) -> float | None:
    rate = row.get("latency_replay_rate")
    if rate:
        return float(rate)
    arm = row.get("cadence_arm") or ""
    match = re.match(r"(?:replay|rt)_f(\d+)$", arm)
    if match:
        rates = json.loads(batch["llm_replay_rates"] or "null")
        idx = int(match.group(1)) - 1
        if rates and 0 <= idx < len(rates):
            return float(rates[idx])
    nominal = row.get("cadence_nominal") or {}
    if isinstance(nominal, dict) and nominal.get("tick_rate"):
        return float(nominal["tick_rate"])
    return None


def resolve_level(row: dict) -> str | None:
    level = row.get("level")
    if level:
        return level
    sha = (row.get("config_sha256") or "")[:6]
    if sha in LANE_CONFIG_PREFIX:
        return LANE_CONFIG_PREFIX[sha]
    cond = row.get("condition_id") or ""
    parts = cond.split("_")
    return parts[1] if len(parts) >= 3 else None


def classify_row(batch: dict, row: dict, bulk: dict[tuple, dict]) -> dict:
    seed = row.get("seed")
    attempt = row.get("attempt") or 1
    cond = row.get("condition_id")
    unit = (batch["batch_dir"], cond, seed, attempt)
    files = bulk.get(unit, {})
    era = classify_era(batch, row)
    outcome = row.get("outcome")
    stratum = row.get("stratum") or ("scripted" if row.get("controller") in ("heuristic", "dp_replay", "heuristic_v2") else "llm")
    keeper_cell = (
        era == "keeper" and stratum == "llm" and (seed or 0) != 0
        and outcome not in INFRA_OUTCOMES and not row.get("infra_excluded")
    )
    out = {
        "unit_id": f"{batch['batch_dir']}/{cond}/s{seed}_a{attempt}",
        "batch_dir": batch["batch_dir"],
        "batch_id": batch["batch_id"],
        "phase": batch["phase"],
        "era": era,
        "tier": "keeper" if keeper_cell else ("keeper_extra" if era == "keeper" else era),
        "created": batch["created"],
        "simulator_sha12": batch["simulator_sha12"],
        "git_commit": batch["git_commit"],
        "run_completed": batch["run_completed"],
        "condition_id": cond,
        "controller": row.get("controller"),
        "stratum": stratum,
        "model": resolve_model(batch, row),
        "endpoint": json.loads(batch["llm_instrument"] or "{}").get("endpoint"),
        "level": resolve_level(row),
        "config": row.get("config"),
        "config_sha6": (row.get("config_sha256") or "")[:6],
        "cadence_arm": row.get("cadence_arm"),
        "cadence_mode": row.get("cadence_mode") or row.get("clock_mode"),
        "replay_rate_hz": resolve_rate(batch, row) if stratum == "llm" else None,
        "interval_k": (row.get("cadence_nominal") or {}).get("k") if isinstance(row.get("cadence_nominal"), dict) else None,
        "jitter_cv": batch["jitter_cv"] if stratum == "scripted" else None,
        "injected": (row.get("cadence_arm") == "injected") or bool(row.get("injected_latency_sha256")),
        "injected_pool_sha12": (row.get("injected_latency_sha256") or "")[:12] or None,
        "reasoning_effort": row.get("reasoning_effort"),
        "seed": seed,
        "attempt": attempt,
        "run_id": row.get("run_id"),
        "outcome": outcome,
        "termination_class": row.get("termination_class"),
        "censored": row.get("censored"),
        "infra_excluded": row.get("infra_excluded"),
        "survival_fraction": row.get("survival_fraction"),
        "survival_ticks": row.get("survival_ticks"),
        "max_ticks": row.get("max_ticks"),
        "realized_mean_gap": row.get("realized_mean_gap"),
        "realized_cv": row.get("realized_cv"),
        "realized_dispatch_count": row.get("realized_dispatch_count"),
        "deposits_total": row.get("deposits_total"),
        "decision_turns": row.get("decision_turns"),
        "compaction_count": row.get("compaction_count"),
        "cost_usd": row.get("cost_usd"),
        "wall_seconds": row.get("wall_seconds"),
        "schema_version": row.get("schema_version"),
        "keeper_cell": keeper_cell,
        "read_set": stratum == "llm" and bool(SELECTIONS["keeper_all"].match("thaw-experiments/" + batch["batch_dir"])) and "traces" in files,
        "keeper_cell_key": (f"{cond}|{row.get('reasoning_effort')}" + ("|fixed" if str(batch["batch_id"]).startswith("nemofix") else "")) if keeper_cell else None,
        "harness": "fixed_2026_09_10" if str(batch["batch_id"]).startswith("nemofix") else "archived",
        "has_trace": "traces" in files,
        "has_log": "logs" in files,
        "has_bin": "metrics" in files,
        "s3_trace_key": files.get("traces", (None, None))[0],
        "s3_log_key": files.get("logs", (None, None))[0],
        "s3_bin_key": files.get("metrics", (None, None))[0],
        "trace_bytes": files.get("traces", (None, None))[1],
        "log_bytes": files.get("logs", (None, None))[1],
        "bin_bytes": files.get("metrics", (None, None))[1],
    }
    return out


def orphan_units(batches: list[dict], episodes: list[dict], bulk: dict[tuple, dict]) -> list[dict]:
    """Trace files with no summary row: still reading units, tagged tier orphan."""
    known = {(e["batch_dir"], e["condition_id"], e["seed"], e["attempt"]) for e in episodes}
    by_dir = {b["batch_dir"]: b for b in batches}
    out = []
    for unit, files in bulk.items():
        if unit in known or "traces" not in files:
            continue
        batch_dir, cond, seed, attempt = unit
        batch = by_dir.get(batch_dir)
        if batch is None:
            continue
        controller = cond.split("_")[0]
        row = {"condition_id": cond, "seed": seed, "attempt": attempt, "controller": controller,
               "stratum": "llm", "outcome": None, "cadence_arm": cond.split("_")[-1] if cond.count("_") >= 2 else None}
        ep = classify_row(batch, row, bulk)
        ep["tier"] = "orphan"
        ep["keeper_cell"] = False
        out.append(ep)
    return out


def mark_latest(episodes: list[dict]) -> None:
    best: dict[tuple, int] = {}
    for ep in episodes:
        key = (ep["batch_dir"], ep["condition_id"], ep["seed"])
        best[key] = max(best.get(key, 0), ep["attempt"] or 0)
    for ep in episodes:
        key = (ep["batch_dir"], ep["condition_id"], ep["seed"])
        ep["is_latest_attempt"] = (ep["attempt"] or 0) == best[key]


def parse_keeper_cis(path: Path) -> dict[tuple, dict]:
    cells = {}
    if not path.exists():
        return cells
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or line.startswith("cell") or not line.strip():
            continue
        parts = line.split()
        cells[(parts[0], parts[1])] = {"n": int(parts[2]), "mean": float(parts[3])}
    return cells


def keeper_cell_table(episodes: list[dict]) -> dict[tuple, dict]:
    cells: dict[tuple, list] = collections.defaultdict(list)
    for ep in episodes:
        if ep["keeper_cell"] and ep["is_latest_attempt"]:
            cells[(ep["condition_id"] + ("_fixed" if ep.get("harness") == "fixed_2026_09_10" else ""), ep["reasoning_effort"])].append(ep)
    out = {}
    for key, eps in cells.items():
        vals = [e["survival_fraction"] for e in eps if e["survival_fraction"] is not None]
        out[key] = {"n": len(vals), "mean": sum(vals) / len(vals) if vals else None,
                    "batches": sorted({e["batch_dir"].split("/")[1] for e in eps})}
    return out


def inconsistencies(batches: list[dict], episodes: list[dict], bulk: dict[tuple, dict], listing: dict) -> list[str]:
    notes = []
    for b in batches:
        if not b["has_summary"]:
            notes.append(f"batch without summary.jsonl: {b['batch_dir']}")
        if not b["has_manifest"]:
            notes.append(f"summary without manifest.json: {b['batch_dir']}")
        if b["has_manifest"] and not b["simulator_sha12"]:
            notes.append(f"manifest without runtime.simulator_sha256 (pre-provenance runner): {b['batch_dir']}")
        if b["run_completed"] is False and b["cap_hit"]:
            notes.append(f"batch stopped at spend cap (run_status.completed=false, cap_hit=true): {b['batch_dir']}")
        elif b["run_completed"] is False:
            notes.append(f"batch in progress (run_status.completed=false, cap_hit=false): {b['batch_dir']}")
    known = {(e["batch_dir"], e["condition_id"], e["seed"], e["attempt"]) for e in episodes}
    orphans = [u for u in bulk if u not in known]
    for u in sorted(orphans)[:400]:
        kinds = sorted(k for k in bulk[u] if not k.startswith("_"))
        notes.append(f"bulk files without summary row: {u[0]}/{u[1]} s{u[2]}_a{u[3]} {kinds}")
    if len(orphans) > 400:
        notes.append(f"... {len(orphans) - 400} more orphan bulk units")
    for e in episodes:
        if e["stratum"] == "llm" and not e["has_trace"]:
            notes.append(f"LLM row without trace: {e['unit_id']} outcome={e['outcome']}")
        if not e["has_bin"]:
            notes.append(f"row without metrics bin: {e['unit_id']} stratum={e['stratum']}")
        if (e["attempt"] or 1) > 1:
            notes.append(f"attempt>1: {e['unit_id']} outcome={e['outcome']}")
        if e["stratum"] == "llm" and e["model"] is None:
            notes.append(f"LLM row with unresolved model: {e['unit_id']} controller={e['controller']}")
        arm = e["cadence_arm"] or ""
        m = re.match(r"replay_f(\d+)$", arm)
        if m and e["replay_rate_hz"] and e["era"] == "keeper":
            expected = {1: 2.0, 2: 4.0, 3: 8.0, 4: 16.0}[int(m.group(1))]
            if abs(expected - e["replay_rate_hz"]) > 1e-6:
                notes.append(f"arm/rate mismatch: {e['unit_id']} arm={arm} rate={e['replay_rate_hz']}")
    run_ids = collections.defaultdict(set)
    for e in episodes:
        if e["run_id"]:
            run_ids[e["run_id"]].add(e["batch_dir"])
    dups = {r: b for r, b in run_ids.items() if len(b) > 1}
    for r, b in sorted(dups.items())[:50]:
        notes.append(f"run_id in multiple batch dirs: {r} -> {sorted(b)}")
    if len(dups) > 50:
        notes.append(f"... {len(dups) - 50} more duplicated run_ids")
    layouts = collections.Counter()
    for key in listing:
        parts = key.split("/")
        if len(parts) >= 4 and parts[-2] in BULK_DIRS:
            layouts[len(parts)] += 1
    notes.append("bulk key depths (segments) observed: " + ", ".join(f"{d}: {n}" for d, n in sorted(layouts.items())))
    return notes


def write_csv(path: Path, rows: list[dict], drop_private: bool = True) -> None:
    if not rows:
        path.write_text("")
        return
    fields = [k for k in rows[0].keys() if not (drop_private and k.startswith("_"))]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k) for k in fields})


def build_index(corpus: Path, listing_path: Path, out: Path, keeper_cis_path: Path | None) -> dict:
    listing = parse_listing(listing_path)
    bulk = bulk_index(listing)
    batches = discover_batches(corpus)
    episodes = []
    for batch in batches:
        for row in batch["_rows"]:
            if "_parse_error" in row:
                continue
            episodes.append(classify_row(batch, row, bulk))
    episodes.extend(orphan_units(batches, episodes, bulk))
    mark_latest(episodes)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "batches.csv", batches)
    write_csv(out / "episodes.csv", episodes)
    files_rows = [{"key": k, "size": v["size"], "upload_date": v["date"]} for k, v in sorted(listing.items())]
    write_csv(out / "files.csv", files_rows)
    notes = inconsistencies(batches, episodes, bulk, listing)
    grouped: dict[str, list[str]] = collections.defaultdict(list)
    for note in notes:
        grouped[note.split(":", 1)[0]].append(note)
    text = ["# Corpus inconsistencies", "", "Generated by tools/experiments/behavior_corpus.py. Each category lists its count and up to 12 examples; the full list is in inconsistencies.jsonl.", ""]
    for cat, items in sorted(grouped.items(), key=lambda kv: -len(kv[1])):
        text.append(f"## {cat} ({len(items)})")
        text.append("")
        text += [f"- {n}" for n in items[:12]]
        if len(items) > 12:
            text.append(f"- ... {len(items) - 12} more")
        text.append("")
    (out / "inconsistencies.md").write_text("\n".join(text))
    with open(out / "inconsistencies.jsonl", "w", encoding="utf-8") as handle:
        for note in notes:
            handle.write(json.dumps({"note": note}) + "\n")
    cells = keeper_cell_table(episodes)
    reference = parse_keeper_cis(keeper_cis_path) if keeper_cis_path else {}
    lines = ["# Coverage", "", f"Batches: {len(batches)}; episode rows: {len(episodes)}; "
             f"LLM rows: {sum(1 for e in episodes if e['stratum'] == 'llm')}; "
             f"scripted rows: {sum(1 for e in episodes if e['stratum'] == 'scripted')}.", ""]
    by_era = collections.Counter((e["era"], e["stratum"]) for e in episodes)
    lines.append("## Rows by era and stratum")
    lines.append("")
    lines.append("| era | stratum | rows | with trace | with bin | with log |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for (era, stratum), n in sorted(by_era.items()):
        sub = [e for e in episodes if e["era"] == era and e["stratum"] == stratum]
        lines.append(f"| {era} | {stratum} | {n} | {sum(e['has_trace'] for e in sub)} | "
                     f"{sum(e['has_bin'] for e in sub)} | {sum(e['has_log'] for e in sub)} |")
    lines += ["", "## Keeper cells versus rebuttal/runs/stats_v1/keeper_cell_cis.txt", "",
              "| cell | effort | N index | mean index | N ref | mean ref | match | batches |", "|---|---|---:|---:|---:|---:|---|---|"]
    mismatches = 0
    for key in sorted(set(cells) | set(reference)):
        got = cells.get(key, {})
        ref = reference.get(key, {})
        ok = bool(got) and bool(ref) and got["n"] == ref["n"] and abs((got.get("mean") or 0) - ref["mean"]) < 0.006
        if ref and not ok:
            mismatches += 1
        lines.append(f"| {key[0]} | {key[1]} | {got.get('n', '')} | "
                     f"{'' if got.get('mean') is None else format(got['mean'], '.2f')} | {ref.get('n', '')} | "
                     f"{'' if not ref else format(ref['mean'], '.2f')} | {'yes' if ok else ('n/a' if not ref else 'NO')} | "
                     f"{' '.join(got.get('batches', []))} |")
    lines += ["", f"Reference cells not reproduced: {mismatches}.",
              "Cells present in the index but absent from the reference are newer (injected, terra economy re-baseline, powered luna/Nemotron) or not keeper-tabled.", ""]
    keeper_units = [e for e in episodes if e["era"] == "keeper" and e["stratum"] == "llm"]
    read_set = [e for e in episodes if e["read_set"]]
    lines += ["## Keeper-era LLM reading set", "",
              f"Reading set (LLM units with a trace in the keeper_all selection): {len(read_set)} units in "
              f"{len({e['batch_dir'] for e in read_set})} batches; by era: "
              + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(e['era'] for e in read_set).items())) + ".", "",
              f"Units: {len(keeper_units)} (keeper cells {sum(e['keeper_cell'] for e in keeper_units)}, "
              f"seed 0 / infra / extra {sum(not e['keeper_cell'] for e in keeper_units)}); "
              f"with trace {sum(e['has_trace'] for e in keeper_units)}, with bin {sum(e['has_bin'] for e in keeper_units)}.", ""]
    (out / "coverage.md").write_text("\n".join(lines))
    return {"batches": len(batches), "episodes": len(episodes), "keeper_units": len(keeper_units),
            "keeper_cells": len(cells), "ref_mismatches": mismatches, "notes": len(notes)}


def sync_plan(listing_path: Path, selection: str) -> None:
    listing = parse_listing(listing_path)
    pattern = SELECTIONS[selection]
    prefixes = collections.Counter()
    total = 0
    for key, meta in listing.items():
        if pattern.match(key):
            prefixes["/".join(key.split("/")[:3])] += meta["size"]
            total += meta["size"]
    for prefix, size in sorted(prefixes.items()):
        print(f"aws s3 sync s3://thaw-experiment-logs-ACCOUNT_ID/{prefix} <corpus>/{prefix.split('/', 1)[1]}  # {size / 1e6:.1f} MB")
    print(f"# total {total / 1e9:.2f} GB in {len(prefixes)} prefixes")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_index = sub.add_parser("index")
    p_index.add_argument("--corpus", type=Path, required=True)
    p_index.add_argument("--listing", type=Path, required=True)
    p_index.add_argument("--out", type=Path, required=True)
    p_index.add_argument("--keeper-cis", type=Path, default=REPO_ROOT / "rebuttal/runs/stats_v1/keeper_cell_cis.txt")
    p_sync = sub.add_parser("sync-plan")
    p_sync.add_argument("--listing", type=Path, required=True)
    p_sync.add_argument("--selection", choices=sorted(SELECTIONS), required=True)
    args = parser.parse_args()
    if args.cmd == "index":
        summary = build_index(args.corpus, args.listing, args.out, args.keeper_cis)
        print(json.dumps(summary))
    else:
        sync_plan(args.listing, args.selection)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
