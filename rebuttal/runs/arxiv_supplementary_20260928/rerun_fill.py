#!/usr/bin/env python3
"""Final pass for the supplementary runs, 2026-09-29.

Between about 03:33 and 03:46 UTC the AWS SSO session could not be refreshed
inside the runners, and every attempt in that window failed at its first
model call, which used up the remaining attempts of several seeds. The
session is now kept fresh by a periodic refresh. This pass relaunches every
block with --max-attempts 12, so each seed without a completed episode gets
four more attempts; completed seeds are skipped. The four-scientist ledger
cap moves from 60 to 75 USD, within the 210 USD supplementary total the owner
approved (spend at relaunch: modifiers 49.28 of 110, four scientists 50.94,
alert experiment 35.66 of 40).
"""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor

import rerun_throttled as rt

rt.MORE = ["--max-attempts", "12"]
FOUR_CAP = ["--max-spend-usd", "75"]

if __name__ == "__main__":
    jobs = []
    for script, name, family, cond, seeds, est, flags in rt.JOBS:
        extra = FOUR_CAP if script == rt.E else []
        jobs.append((script, name, family, cond, seeds, est, flags + extra))
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(rt.run, jobs))
    rt.log("fill done")
    sys.exit(0)
