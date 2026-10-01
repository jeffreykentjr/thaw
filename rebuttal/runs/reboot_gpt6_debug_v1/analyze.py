#!/usr/bin/env python3
"""GPT-6 debug probes: survival, cost and behavior per arm (docs/reboot/gpt6_debug.md).

Survival and cost come from the committed summary.jsonl rows (one settled row
per seed: the last attempt that is not an infrastructure failure), with the
statistics of the P2 phase B analysis: mean survival with a 95 percent
percentile bootstrap over seeds (10,000 resamples, RNG seed 0), wins with a
Clopper-Pearson interval, unpaired bootstrap differences.

With --traces ROOT the behavior counts are added from the traces, which stay
on the machine that ran them (ROOT maps a block dir to its local copy; by
default the block dirs themselves).

Usage: .venv/bin/python rebuttal/runs/reboot_gpt6_debug_v1/analyze.py [--json OUT] [--traces-old DIR]
"""

from __future__ import annotations

import argparse
import collections
import glob
import importlib.util
import json
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
B = "rebuttal/runs/reboot_gpt6_debug_v1"
BR = "rebuttal/runs/reboot_roster_bridges_v1"
PB = "rebuttal/runs/reboot_p2_phaseB_v1"

_spec = importlib.util.spec_from_file_location("p2b_analyze", ROOT / PB / "analyze.py")
p2b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p2b)

# label -> (block dirs, condition id)
ARMS = {
    # references: GPT-5.6 Luna and Terra on the P1 gate arm
    "luna56_40k_nocond": ([f"{PB}/hdr_r60_a", f"{PB}/hdr_r60_b"], "luna_FOGR60_assigned16_peragentmsgnocond"),
    "luna56_40k": ([f"{BR}/luna_b40_a", f"{BR}/luna_b40_b"], "luna_FOGR60_assigned16_peragentmsg"),
    "luna56_120k": ([f"{BR}/luna_b120_a", f"{BR}/luna_b120_b"], "luna_FOGR60_assigned16_peragentmsg"),
    "terra56_120k": ([f"rebuttal/runs/reboot_p1_B2_r60_s{i}" for i in range(1, 10)], "terra_FOGR60_assigned16_peragentmsg"),
    # before: GPT-6 Luna on Converse, reasoning stripped, 120k, header on
    "luna6_conv_low_before": ([f"{BR}/luna6_r60_{x}" for x in "abcde"], "luna6_FOGR60_assigned16_peragentmsg"),
    "luna6_conv_high_before": ([f"{BR}/luna6hi_r60_{x}" for x in "abcd"], "luna6_FOGR60_assigned16_peragentmsg"),
    # after: this batch, 40k, header off
    "luna6_conv_low_after": ([f"{B}/luna6c_lo"], "luna6_FOGR60_assigned16_peragentmsgnocond"),
    "luna6_conv_medium_after": ([f"{B}/luna6c_med_s{s}" for s in range(1, 4)], "luna6_FOGR60_assigned16_peragentmsgnocond"),
    "luna6_mantle_low": ([f"{B}/luna6m_lo"], "luna6m_FOGR60_assigned16_peragentmsgnocond"),
    "luna6_mantle_medium": ([f"{B}/luna6m_med"] + [f"{B}/luna6m_med_s{s}" for s in range(4, 9)], "luna6m_FOGR60_assigned16_peragentmsgnocond"),
    "luna6_mantle_high": ([f"{B}/luna6m_hi"], "luna6m_FOGR60_assigned16_peragentmsgnocond"),
    "sol6_mantle_low": ([f"{B}/solm_lo_a", f"{B}/solm_lo_b", f"{B}/solm_lo_c", f"{B}/solm_lo_d", f"{B}/solm_lo_e"], "solm_FOGR60_assigned16_peragentmsgnocond"),
}

UNPAIRED = [
    ("GPT-6 Luna Mantle low minus GPT-5.6 Luna 40k header off", "luna6_mantle_low", "luna56_40k_nocond"),
    ("GPT-6 Luna Mantle medium minus GPT-5.6 Luna 40k header off", "luna6_mantle_medium", "luna56_40k_nocond"),
    ("GPT-6 Luna Converse low after minus GPT-5.6 Luna 40k header off", "luna6_conv_low_after", "luna56_40k_nocond"),
    ("GPT-6 Luna Mantle low minus Converse low before", "luna6_mantle_low", "luna6_conv_low_before"),
    ("GPT-6 Luna Converse low after minus before", "luna6_conv_low_after", "luna6_conv_low_before"),
    ("GPT-6 Luna Mantle medium minus Mantle low", "luna6_mantle_medium", "luna6_mantle_low"),
    ("GPT-6 Luna Converse medium after minus Mantle medium", "luna6_conv_medium_after", "luna6_mantle_medium"),
    ("GPT-6 Luna Converse medium after minus GPT-5.6 Luna 40k header off", "luna6_conv_medium_after", "luna56_40k_nocond"),
    ("GPT-6 Luna Mantle high minus GPT-5.6 Luna 40k header off", "luna6_mantle_high", "luna56_40k_nocond"),
    ("GPT-6 Luna Mantle high minus Converse high before", "luna6_mantle_high", "luna6_conv_high_before"),
    ("GPT-6 Sol Mantle low minus GPT-5.6 Luna 40k header off", "sol6_mantle_low", "luna56_40k_nocond"),
    ("GPT-6 Sol Mantle low minus GPT-5.6 Terra 120k", "sol6_mantle_low", "terra56_120k"),
]

RAW = {"GeothermalOre", "CryoCrystal", "XenofloraSample"}
MODEL_TOOLS = {"observe", "move_to", "gather", "process", "deposit", "wait_for",
               "advance_ticks", "send_message", "repel", "get_rules"}


def behavior(trace_paths):
    """Per-turn behavior counts over the model turns of the given traces."""
    m = collections.Counter()
    for p in trace_paths:
        steps = []
        for line in open(p):
            d = json.loads(line)
            if d.get("record_type") == "step" and d.get("action_name") in MODEL_TOOLS:
                steps.append(d)
        for agent in sorted({d.get("agent_id") for d in steps}):
            prev = None
            gathers = 0
            zone_seen = None
            for d in (s for s in steps if s.get("agent_id") == agent):
                a = d["action_name"]
                m["turns"] += 1
                m["act_" + a] += 1
                if (d.get("tokens_completion") or 0) > 30:
                    m["reasoned_turns"] += 1
                m["reasoning_tokens"] += d.get("reasoning_tokens") or 0
                m["output_tokens"] += d.get("tokens_completion") or 0
                if prev is not None:
                    ag = prev["agent"]
                    loc = ag["location"]
                    zone = loc.get("zone_id") if loc.get("kind") == "in_zone" else None
                    filled = sum(1 for s in ag["inventory"] if s["item"])
                    raw = sum(1 for s in ag["inventory"] if s["item"] in RAW)
                    if ag["energy"] <= 0.5:
                        m["turns_at_zero_energy"] += 1
                    if a == "move_to" and zone is not None:
                        try:
                            tgt = json.loads(d.get("tool_args_json") or "{}").get("target_zone")
                        except ValueError:
                            tgt = None
                        if zone != 0 and tgt == 0:
                            m["trips_home"] += 1
                            m["slots_home"] += filled
                            m["trips_home_partial"] += filled < 4
                        if zone != 0 and gathers == 0 and tgt != zone:
                            m["left_zone_without_gathering"] += 1
                        if zone == 0 and tgt != 0:
                            m["trips_out"] += 1
                            m["left_base_with_raw"] += raw > 0
                            m["left_base_energy_below_40"] += ag["energy"] < 40
                    if zone != zone_seen:
                        zone_seen, gathers = zone, 0
                if a == "gather" and d.get("action_result") == "started":
                    gathers += 1
                try:
                    obs = json.loads(d.get("tool_result_content") or "")
                except ValueError:
                    obs = None
                if isinstance(obs, dict) and "agent" in obs:
                    prev = obs
    t = max(1, m["turns"])
    th = max(1, m["trips_home"])
    to = max(1, m["trips_out"])
    return {
        "model_turns": m["turns"],
        "reasoned_turn_share": m["reasoned_turns"] / t,
        "reasoning_tokens_per_turn": m["reasoning_tokens"] / t,
        "output_tokens_per_turn": m["output_tokens"] / t,
        "slots_filled_heading_home": m["slots_home"] / th,
        "partial_trip_share": m["trips_home_partial"] / th,
        "trips_home": m["trips_home"],
        "left_zone_without_gathering_per_trip": m["left_zone_without_gathering"] / th,
        "left_base_with_raw_share": m["left_base_with_raw"] / to,
        "left_base_energy_below_40_share": m["left_base_energy_below_40"] / to,
        "zero_energy_turn_share": m["turns_at_zero_energy"] / t,
        "advance_ticks_share": m["act_advance_ticks"] / t,
        "observe_share": m["act_observe"] / t,
        "move_to_share": m["act_move_to"] / t,
    }


def trace_files(dirs, condition, rows, trace_root):
    """The trace of each settled row, under trace_root when given."""
    out = {}
    for d in dirs:
        base = Path(trace_root) / Path(d).name if trace_root and d.startswith(BR) else ROOT / d
        for seed, r in rows.items():
            name = f"{condition}_s{seed}_a{r.get('attempt', 1)}.jsonl"
            for p in glob.glob(str(base / condition / "traces" / name)):
                out.setdefault(seed, p)  # one trace per seed (a seed can be rerun in two dirs)
    return [out[s] for s in sorted(out)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    ap.add_argument("--traces-old", default=None,
                    help="local copy of reboot_roster_bridges_v1 with its traces")
    args = ap.parse_args()
    stats = {}
    rows_by_arm = {}
    for label, (dirs, cond) in ARMS.items():
        rows = p2b.load_rows(dirs, cond, None)
        if not rows:
            continue
        rows_by_arm[label] = rows
        s = p2b.arm_stats(rows)
        files = trace_files(dirs, cond, rows, args.traces_old)
        if files:
            s["behavior"] = behavior(files)
            s["behavior_episodes"] = len(files)
        stats[label] = s
    print("| arm | n | mean survival [95% CI] | wins [CP 95%] | USD per episode | turns per 1000 ticks | cache hit | wall min |")
    print("|---|---|---|---|---|---|---|---|")
    for label, s in stats.items():
        ci = s["ci95"]
        w = s["wins_cp95"]
        print(f"| {label} | {s['n']} | {s['mean']:.3f} [{ci[0]:.3f}, {ci[1]:.3f}] | "
              f"{s['wins']} [{w[0]:.2f}, {w[1]:.2f}] | {s['cost_mean_usd']:.2f} | "
              f"{s['turns_per_ktick']:.1f} | {s['cache_hit'] or 0:.3f} | {s['wall_min_median']:.0f} |")
    print()
    comps = []
    for name, a, b in UNPAIRED:
        if a in stats and b in stats:
            diff = stats[a]["mean"] - stats[b]["mean"]
            ci = p2b.boot_diff(stats[a]["survival"], stats[b]["survival"])
            comps.append({"name": name, "diff": diff, "ci95": ci})
            print(f"- {name}: {diff:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]")
    print()
    keys = ["reasoned_turn_share", "reasoning_tokens_per_turn", "output_tokens_per_turn",
            "slots_filled_heading_home", "partial_trip_share",
            "left_zone_without_gathering_per_trip", "left_base_with_raw_share",
            "left_base_energy_below_40_share", "zero_energy_turn_share",
            "advance_ticks_share", "observe_share", "move_to_share"]
    print("| arm | episodes | " + " | ".join(keys) + " |")
    print("|---|---|" + "---|" * len(keys))
    for label, s in stats.items():
        b = s.get("behavior")
        if b:
            print(f"| {label} | {s['behavior_episodes']} | " + " | ".join(f"{b[k]:.2f}" for k in keys) + " |")
    if args.json:
        args.json.write_text(json.dumps({"arms": stats, "comparisons": comps}, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
