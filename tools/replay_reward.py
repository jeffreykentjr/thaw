#!/usr/bin/env python3
"""Post-hoc reward replay for dp_replay JSONL traces (LEGACY VALIDATOR).

Originally written to validate that the legacy compute_step_reward
inventory-delta path was systematically dropping events across multi-stage
observation windows in the dp_replay/heuristic agent loops at low K. That
bug is now fixed: both agents emit per-event reward at dispatch time using
openreward.reward.emit_dispatch_reward / emit_deposit_reward, mirroring
openreward.server.step()'s post-PR-174 attribution. Their `total_reward`
in summary.jsonl / RESULT_JSON is now trustworthy and K-invariant in the
win regime.

This script is preserved for analyzing OLDER per-tick JSONL traces from
runs predating the migration. It walks the trace, assembles per-agent
observations, and credits gather/process/deposit events using a count-
based detector (the trace's inventory list strips slot indices, which is
why this uses count-based detection rather than the slot-aligned
compute_step_reward).
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

GATHER_REWARD = 0.05
PROCESS_REWARD = 0.10
DEPOSIT_REWARD = 0.30

_RAW_TYPES = frozenset({"GeothermalOre", "CryoCrystal", "XenofloraSample"})
_BUFFER_FIELD_FOR_GOOD = {
    "HeatCell": "thermal",
    "FuelRod": "power",
    "FilterCompound": "biofilter",
}


def _inv_counts(inv):
    """Return (raw_counter, good_counter) keyed by item_type."""
    raw = Counter()
    good = Counter()
    for slot in inv or []:
        it = slot.get("item_type")
        if not it:
            continue
        if it in _RAW_TYPES:
            raw[it] += 1
        elif it in _BUFFER_FIELD_FOR_GOOD:
            good[it] += 1
    return raw, good


def _buffers(base_status):
    out = {}
    for field in ("thermal", "power", "biofilter"):
        sub = (base_status or {}).get(field) or {}
        out[field] = sub.get("buffer", 0.0)
    return out


def replay(trace_path: Path) -> dict:
    """Walk per-tick JSONL records, accumulate count-based reward.

    For each per-tick window (current tick vs previous tick we saw),
    detect:
      - new raws (count up):    +GATHER per item
      - new goods (count up):   +PROCESS per item
      - lost goods + buffer up: +DEPOSIT * (buffer_landed / qty_intended)

    Returns totals broken down by event type and per agent.
    """
    # Per-agent latest obs. agent_id -> dict with inv counters AND buffers.
    # Buffers are global (same in every agent's base_status), but we store
    # them per-agent so the deposit window matches the agent's obs cadence.
    last_per_agent: dict[int, dict] = {}

    totals = Counter()  # 'gather','process','deposit'
    counts = Counter()
    events = []

    with trace_path.open() as f:
        for line in f:
            r = json.loads(line)
            event_type = r.get("event")
            # Only consider records where the agent observed a fresh state.
            if event_type not in ("obs_tick", "dispatch", "terminal"):
                continue

            aid = r.get("agent_id")
            tick = r.get("tick", 0)
            ss = r.get("self_state") or {}
            inv = ss.get("inventory") or []
            bs = r.get("base_status") or {}

            curr_raw, curr_good = _inv_counts(inv)
            curr_buf = _buffers(bs)

            prev = last_per_agent.get(aid)
            if prev is not None:
                # Gather: new raws.
                for raw_type, c_curr in curr_raw.items():
                    c_prev = prev["raw"].get(raw_type, 0)
                    if c_curr > c_prev:
                        n = c_curr - c_prev
                        totals["gather"] += n * GATHER_REWARD
                        counts["gather"] += n
                        events.append({
                            "tick": tick, "agent": aid, "kind": "gather",
                            "n": n, "value": n * GATHER_REWARD,
                        })

                # Process: new goods.
                for good_type, c_curr in curr_good.items():
                    c_prev = prev["good"].get(good_type, 0)
                    if c_curr > c_prev:
                        n = c_curr - c_prev
                        totals["process"] += n * PROCESS_REWARD
                        counts["process"] += n
                        events.append({
                            "tick": tick, "agent": aid, "kind": "process",
                            "n": n, "value": n * PROCESS_REWARD,
                        })

                # Deposit: lost goods + buffer increased on the matching field.
                # Use THIS agent's prev buffer reading vs current. The window
                # equals this agent's inter-obs gap; small enough that drain
                # is small relative to a deposit landing.
                for good_type, c_prev in prev["good"].items():
                    c_curr = curr_good.get(good_type, 0)
                    if c_prev > c_curr:
                        n = c_prev - c_curr
                        field = _BUFFER_FIELD_FOR_GOOD.get(good_type)
                        if field is None:
                            continue
                        prev_field_buf = prev["buf"].get(field, 0.0)
                        curr_field_buf = curr_buf.get(field, 0.0)
                        landed = max(0.0, curr_field_buf - prev_field_buf)
                        # Quantity per slot: trace records "quantity"
                        # (kept simple: use 1 per slot; real reward uses
                        # quantity but quantity is set by deposit logic).
                        # For approximation, use n as intended.
                        intended = n
                        if intended > 0:
                            fraction = min(1.0, landed / intended)
                            rew = DEPOSIT_REWARD * fraction * n
                            totals["deposit"] += rew
                            counts["deposit"] += n
                            events.append({
                                "tick": tick, "agent": aid,
                                "kind": "deposit", "n": n,
                                "fraction": round(fraction, 3),
                                "landed": round(landed, 2),
                                "value": round(rew, 4),
                            })

            last_per_agent[aid] = {
                "tick": tick, "raw": curr_raw, "good": curr_good,
                "buf": curr_buf,
            }

    return {
        "totals": dict(totals),
        "counts": dict(counts),
        "total_reward": sum(totals.values()),
        "events_sample_first_20": events[:20],
        "events_sample_last_5": events[-5:] if events else [],
        "n_events": len(events),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", nargs="+", type=Path,
                        help="Per-tick JSONL traces to replay")
    args = parser.parse_args(argv)
    print(f"\n{'trace':<40} {'gather':>8} {'process':>8} {'deposit':>8} "
          f"{'total':>9} {'#events':>8}")
    print("-" * 90)
    for t in args.traces:
        if not t.exists():
            print(f"  {t}: missing")
            continue
        out = replay(t)
        tot = out["totals"]
        print(
            f"{t.name:<40} {tot.get('gather', 0):>8.3f} "
            f"{tot.get('process', 0):>8.3f} {tot.get('deposit', 0):>8.3f} "
            f"{out['total_reward']:>9.3f} {out['n_events']:>8d}"
        )
        print(f"  counts: {out['counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
