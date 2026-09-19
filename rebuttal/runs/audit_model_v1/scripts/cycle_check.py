#!/usr/bin/env python3
"""Empirical per-action cycle lengths from a dp_replay --jsonl-log trace.

For every `terminal` record, the gap between the tick the action was
dispatched and the tick its terminal outcome was observed. Compared with
the tool constants: gather_duration + 1, process_duration + 1,
deposit 1 (+1 visibility?), move ceil(distance / speed) + 1.
"""
import json
import math
import sys
from collections import Counter, defaultdict

path = sys.argv[1]
gaps: dict[str, Counter] = defaultdict(Counter)
move_gaps: list[tuple[float, int, str]] = []
n = 0
with open(path) as fh:
    for line in fh:
        n += 1
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("event") != "terminal":
            continue
        pend = rec.get("pending") or {}
        req = pend.get("requested") or rec.get("action_dispatched")
        d = pend.get("dispatched_tick")
        t = rec.get("tick")
        lao = rec.get("last_action_outcome") or {}
        result = lao.get("result") if isinstance(lao, dict) else rec.get("action_result")
        if d is None or t is None:
            continue
        gaps[req][(int(t) - int(d), str(result))] += 1
        if req == "move":
            payload = rec.get("action_payload") or {}
            move_gaps.append((int(t) - int(d), str(result), json.dumps(payload)[:80]))
print(f"records={n}")
for req, c in gaps.items():
    print(req, sorted(c.items(), key=lambda kv: -kv[1])[:8])
print("move samples:", move_gaps[:6])
