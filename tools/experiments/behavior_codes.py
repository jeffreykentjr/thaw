"""Mechanical behavior codes: threshold codes assigned deterministically.

The codebook (rebuttal/analysis/behavior_v1/codebook.md) contains codes whose
evidence rule is a numeric threshold on quantities the digest states
explicitly (observe share, idle share, slots per trip, stale share, offline
intervals, summary availability). Readers apply such thresholds unevenly, so
this module assigns them from features/episode_features.csv and the digest
text, per unit, and writes readings/mechanical_codes.jsonl. Judgment codes
(strategy intent, adaptation quality, META.*) stay with the reader.

Usage:
  behavior_codes.py --features FILE.csv --digests DIR --out FILE.jsonl
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import re
from pathlib import Path


def fnum(row: dict, key: str):
    v = row.get(key)
    if v in (None, ""):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def digest_facts(md: Path) -> dict:
    text = md.read_text(encoding="utf-8") if md.exists() else ""
    facts = {"killing_lanes": [], "offline_intervals": 0, "offline_recovered": 0, "summary_unavailable": 0,
             "summary_capped": 0, "arm": None, "batch_modes": [], "stale_share": None}
    for line in text.splitlines():
        m = re.search(r"DEATH killing lane\(s\): (.+)$", line)
        if m:
            facts["killing_lanes"] = [x.strip() for x in m.group(1).split(",") if x.strip() and x.strip() != "none"]
        if " OFFLINE " in line and line.startswith("t=") and "## " not in line and "E." not in line.split()[1:2]:
            if re.search(r"OFFLINE \d+t \|", line):
                facts["offline_intervals"] += 1
                facts["offline_recovered"] += 1
            elif "OFFLINE until death/horizon" in line:
                facts["offline_intervals"] += 1
        if "summary=UNAVAILABLE" in line or "summary=unavailable" in line:
            facts["summary_unavailable"] += 1
        if "summary=capped" in line:
            facts["summary_capped"] += 1
        m = re.search(r"arm=(\S+)", line)
        if m and facts["arm"] is None:
            facts["arm"] = m.group(1)
        m = re.search(r"slots/trip=(\{[^}]*\})", line)
        if m:
            try:
                d = ast.literal_eval(m.group(1))
                for slots, count in d.items():
                    if int(slots) > 0:
                        facts["batch_modes"] += [int(slots)] * int(count)
            except (ValueError, SyntaxError):
                pass
        m = re.search(r"STALE-basis dispatches: (\d+)/(\d+) dispatch turns", line)
        if m and int(m.group(2)) > 0:
            facts["stale_share"] = int(m.group(1)) / int(m.group(2))
    return facts


def assign(row: dict, facts: dict) -> list[dict]:
    codes = []
    def add(code, value, rule):
        codes.append({"code": code, "value": value, "rule": rule})
    dec = fnum(row, "decision_turns_trace") or fnum(row, "decision_turns_summary")
    obs = fnum(row, "observe_turns_trace")
    if dec and obs is not None:
        share = obs / dec
        if share > 0.35:
            add("TURN.observe_heavy", round(share, 3), "observe/decision > 0.35")
        elif share < 0.10:
            add("TURN.act_heavy", round(share, 3), "observe/decision < 0.10")
    mo = fnum(row, "max_observe_run_trace")
    if mo is not None and mo >= 6:
        add("TURN.observe_loop", mo, "max consecutive observes >= 6")
    wf = fnum(row, "wait_for_count_trace")
    if wf and wf > 0 and (facts.get("arm") or "").startswith("paused"):
        add("TURN.clock_use_wait_for", wf, "wait_for count > 0 in paused arm")
    av = fnum(row, "advance_ticks_count_trace")
    if av and av > 0 and (facts.get("arm") or "").startswith("paused"):
        add("TURN.clock_use_advance", av, "advance_ticks count > 0 in paused arm")
    idle = fnum(row, "population_idle_share_bin")
    if idle is not None and idle > 0.25:
        add("LAT.idle_while_deliberating", round(idle, 3), "population idle share > 0.25")
    for a in ("agent0", "agent1"):
        s = fnum(row, f"{a}_share_noop_bin")
        if s is not None and s > 0.30:
            add("COORD.idle_agent", {a: round(s, 3)}, "agent noop share > 0.30")
            break
    modes = facts.get("batch_modes") or []
    gpt = fnum(row, "gathers_per_trip_bin")
    mode = max(set(modes), key=modes.count) if modes else (round(gpt) if gpt is not None else None)
    if mode is not None:
        if mode <= 2:
            add("STRAT.batch1", mode, "modal slots per trip <= 2")
        elif mode == 3:
            add("STRAT.batch2", mode, "modal slots per trip == 3")
        else:
            add("STRAT.batch4", mode, "modal slots per trip >= 4")
    ds = fnum(row, "division_score_trace")
    if ds is not None:
        if ds >= 0.7:
            add("COORD.role_split_lane", round(ds, 3), "division score >= 0.7")
        elif ds <= 0.3:
            add("COORD.symmetric", round(ds, 3), "division score <= 0.3")
    stale = facts.get("stale_share")
    if stale is not None and stale >= 0.10:
        add("ERR.stale_dispatch", round(stale, 3), "stale-basis dispatch share >= 0.10")
    fp = fnum(row, "failed_precondition_count_trace")
    if fp is not None and fp >= 3:
        add("ERR.failed_precondition_any3", fp, "failed preconditions >= 3 (loop status needs the reader)")
    ic = fnum(row, "interrupt_count_trace")
    if ic is not None and ic >= 1:
        add("ERR.interrupt_inflight", ic, "in-flight interruptions >= 1")
    for a in ("agent0", "agent1"):
        e = fnum(row, f"{a}_energy_min_bin")
        if e is not None and e <= 0.0:
            add("ERR.energy_stall", {a: e}, "energy reached 0")
            break
    outcome = row.get("outcome_summary")
    lanes = facts.get("killing_lanes") or []
    if outcome == "loss":
        if len(lanes) >= 2:
            add("DEATH.multi_lane_collapse", lanes, "two or more lanes offline at death")
        elif len(lanes) == 1:
            add(f"DEATH.single_lane_starvation({lanes[0]})", lanes, "one lane offline at death")
        if facts.get("offline_recovered", 0) > 0:
            add("WIN.recovered_then_lost", facts["offline_recovered"], "offline intervals were closed before the fatal one")
    elif outcome == "win":
        if facts.get("offline_intervals", 0) == 0:
            add("WIN.clean", 0, "no offline interval")
        else:
            add("WIN.recovered", facts["offline_intervals"], "offline interval(s) closed before horizon")
    if facts.get("summary_unavailable", 0) > 0:
        add("META.summary_unavailable", facts["summary_unavailable"], "compaction summary unavailable")
    if facts.get("summary_capped", 0) > 0:
        add("META.summary_capped", facts["summary_capped"], "compaction summary cut off by the output cap")
    ifl = fnum(row, "integrity_floor_bin")
    st = fnum(row, "survival_ticks_summary")
    return codes


def unit_key(row: dict) -> str:
    batch = row.get("batch_rel", "").split("/")[1] if row.get("batch_rel", "").count("/") >= 1 else row.get("batch_rel", "")
    if row.get("batch_rel", "").startswith("corrected/"):
        batch = row["batch_rel"].split("/")[1]
    cond = row.get("condition_id_summary") or row.get("slug", "").rsplit("_s", 1)[0]
    return f"{batch}/{cond}/{row.get('slug')}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--features", type=Path, required=True)
    ap.add_argument("--digests", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    n = 0
    with open(args.out, "w", encoding="utf-8") as out:
        for row in csv.DictReader(open(args.features, encoding="utf-8")):
            if row.get("stratum_summary", row.get("stratum")) not in ("llm", "", None) and row.get("controller_summary") in ("heuristic", "dp_replay", "heuristic_v2", "heuristic_cw"):
                continue
            key = unit_key(row)
            md = args.digests / f"{key}.digest.md"
            facts = digest_facts(md)
            codes = assign(row, facts)
            out.write(json.dumps({"unit": key, "digest_found": md.exists(), "codes": codes, "facts": facts}) + "\n")
            n += 1
    print(f"wrote {n} units to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
