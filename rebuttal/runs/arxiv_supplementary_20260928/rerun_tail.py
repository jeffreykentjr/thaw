#!/usr/bin/env python3
"""Second worker pool for the rate-limit reruns, started once the alert
experiment finished and freed capacity: it runs rerun_throttled.py's queue
from the end, three blocks at a time. A block the other pool has already
started is left to it (the spend ledger refuses a paid attempt that another
live process holds), so no episode runs twice."""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor

import rerun_throttled as rt

TAIL = ["e2_spec16", "e2_frontfog", "e2_thaw", "e5_fogm4msg_b", "e5_q4_n_b", "e5_q4_m_b"]

if __name__ == "__main__":
    jobs = {j[1]: j for j in rt.JOBS}
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(rt.run, [jobs[n] for n in TAIL]))
    rt.log("tail done")
    sys.exit(0)
