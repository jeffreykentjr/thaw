#!/usr/bin/env python3
"""Per-scientist lane shares on spec_1x (B2a): for each arm, the median over
episodes of scientist 0's share of gathers per lane, and of scientist 1's.
In the seat arms scientist 1 is the scripted v2 power seat and scientist 0
is Luna, so scientist 0's row is the per-scientist readout of what Luna did
next to a teammate who holds power."""
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze  # noqa: E402

ARMS = ["luna_SPEC", "luna_SPEC_hint", "luna_SPEC_seat", "luna_SPEC_seatmis",
        "luna_SPEC64", "luna_SPEC64_hint", "luna_SPEC64_seat", "luna_SPEC64_seatmis",
        "terra_SPEC64"]
out = {}
for label in ARMS:
    dirs, condition, _ = analyze.ARMS[label]
    shares = {"0": {}, "1": {}}
    for d in dirs:
        p = analyze.ROOT / d / "analysis" / "behavioral_readouts.json"
        if not p.exists():
            continue
        cond = json.loads(p.read_text()).get("p2", {}).get("conditions", {}).get(condition)
        for ep in (cond or {}).get("episodes", []):
            per = (ep.get("division") or {}).get("per_agent_lane_share") or {}
            for agent in ("0", "1"):
                for lane, v in (per.get(agent) or {}).items():
                    shares[agent].setdefault(lane, []).append(v)
    out[label] = {a: {lane: round(statistics.median(v), 3) for lane, v in s.items()}
                  for a, s in shares.items()}
    print(label, "sci0", out[label]["0"], "sci1", out[label]["1"])
(HERE / "lane_shares_spec.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
