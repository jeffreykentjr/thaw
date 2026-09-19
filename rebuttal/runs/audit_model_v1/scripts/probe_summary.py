#!/usr/bin/env python3
"""Summarize the probe_move trace: energy while on the outbound route,
arrival tick, current_zone while on route."""
import json
import sys

d = json.load(open(sys.argv[1]))
tr = d["probe_trace"]
print("first 10 records:")
for r in tr[:10]:
    print(r)
arrival = next((r for r in tr if r["outcome"] == "success" and r["outcome_type"] == "move"), None)
print("arrival (first move success):", arrival)
on_route = [r for r in tr if r["location"] == "on_route"]
print("on_route ticks:", (on_route[0]["tick"], on_route[-1]["tick"]) if on_route else None,
      "count", len(on_route))
print("current_zone values while on_route:", sorted({r["current_zone"] for r in on_route}))
print("energy while on_route (min, max):",
      (min(r["energy"] for r in on_route), max(r["energy"] for r in on_route)) if on_route else None)
for r in tr:
    if r["tick"] % 25 == 0 or r["tick"] in (6, 7, 8, 195, 196, 197, 198):
        print(r["tick"], r["energy"], r["location"], r["current_zone"], r["pos"], r["outcome"], r["outcome_type"])
