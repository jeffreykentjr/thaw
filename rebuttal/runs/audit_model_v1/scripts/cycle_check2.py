#!/usr/bin/env python3
"""Dispatch-to-next-dispatch gaps per agent from a dp_replay --jsonl-log.

Deposit is not a blocking action in dp_replay so it has no terminal record;
the gap from a deposit dispatch to the same agent's next dispatch is the
empirical deposit cycle length. Same for process and gather as a cross
check of cycle_check.py.
"""
import json
import sys
from collections import Counter, defaultdict

path = sys.argv[1]
last: dict[int, tuple[int, str]] = {}
gaps: dict[str, Counter] = defaultdict(Counter)
with open(path) as fh:
    for line in fh:
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("event") != "dispatch":
            continue
        aid = rec.get("agent_id")
        tick = int(rec.get("tick"))
        act = rec.get("action_dispatched")
        if aid in last:
            ptick, pact = last[aid]
            gaps[pact][(tick - ptick, act)] += 1
        last[aid] = (tick, act)
for act, c in gaps.items():
    print(act, "->", sorted(c.items(), key=lambda kv: -kv[1])[:8])
