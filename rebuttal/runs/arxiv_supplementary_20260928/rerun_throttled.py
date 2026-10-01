#!/usr/bin/env python3
"""Rerun the episodes that ended on Bedrock rate limits on 2026-09-28.

The provider now waits out a 429 instead of ending the episode. Each block is
relaunched with --max-attempts 8, which gives every seed whose four attempts
all failed four more; seeds that finished are settled and skipped. At most
five blocks run at once, across this campaign and the four-scientist runs.
"""
from __future__ import annotations

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
E5 = Path("~/code/thaw-4sci/rebuttal/runs/arxiv_supp_v1/e5/launch_block_e5.sh")
LOG = HERE / "campaign.log"
MAX_PARALLEL = 5
MORE = ["--max-attempts", "8"]
F16 = ["--llm-assigned-latency-ticks", "16", "--llm-summary-max-output-tokens", "4000"]
F24 = ["--llm-assigned-latency-ticks", "24", "--llm-summary-max-output-tokens", "4000"]
NH = ["--llm-division-hint", "off"]
MSG = ["--messaging", "on"]
VICTIM = ["--llm-scripted-seat", "victim:heuristic"]
CQ = F24 + NH + VICTIM

L = str(HERE / "launch_block.sh")
E = str(E5)
JOBS = [
    # four-scientist runs
    (E, "e5_sm4_a", "scalem", "luna6m_SM4_assigned16_peragentnohintnocond", "1-5", "0.3", F16 + NH),
    (E, "e5_lev4_a", "fauna", "luna6m_LEV4_assigned16_peragentnohintnocond", "1-5", "0.3", F16 + NH),
    (E, "e5_fl4msg_a", "fauna", "luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond", "1-5", "0.3", F16 + NH + MSG),
    (E, "e5_fl4sil_a", "fauna", "luna6m_FOGLEV4_assigned16_peragentnohintnocond", "1-5", "0.3", F16 + NH),
    (E, "e5_q4_m_a", "corruption", "luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic", "1-5", "0.35", CQ),
    (E, "e5_q4_n_a", "corruption", "luna6m_CORRQ4NULL_assigned24_peragentnohintnocond_seatvictimheuristic", "1-5", "0.35", CQ),
    (E, "e5_fogm4msg_a", "fauna", "luna6m_FOGM4_assigned16_peragentmsgnohintnocond", "1-5", "0.3", F16 + NH + MSG),
    # summary-length test
    *[(L, f"e4_q_m_s{s}", "corruption", "luna6m_CORRQ_assigned24_peragentnohintnocond_seatvictimheuristic", str(s), "0.35", CQ) for s in (2, 10)],
    *[(L, f"e4_q_n_s{s}", "corruption", "luna6m_CORRQNULL_assigned24_peragentnohintnocond_seatvictimheuristic", str(s), "0.35", CQ) for s in range(1, 7)],
    # GPT-6 Luna across every task modifier
    (L, "e2_fogopen_a", "fog", "luna6m_FOGOPEN_assigned16_peragentmsgnocond", "1-5", "0.3", F16 + MSG),
    (L, "e2_fogopen_b", "fog", "luna6m_FOGOPEN_assigned16_peragentmsgnocond", "6-10", "0.3", F16 + MSG),
    (L, "e2_ctl", "deplete", "luna6m_E133B50_assigned16_peragentnohintnocond", "1-10", "0.3", F16 + NH),
    (L, "e2_dep", "deplete", "luna6m_DEP_assigned16_peragentnohintnocond", "1-10", "0.3", F16 + NH),
    (L, "e2_s3", "fauna", "luna6m_S3_assigned16_peragentnohintnocond", "4-10", "0.3", F16 + NH),
    (L, "e2_spec64", "spec", "luna6m_SPEC_assigned64_peragentnohintnocond", "1-10", "0.3",
     ["--llm-assigned-latency-ticks", "64", "--llm-summary-max-output-tokens", "4000"] + NH),
    # the second half of each four-scientist cell
    (E, "e5_sm4_b", "scalem", "luna6m_SM4_assigned16_peragentnohintnocond", "6-10", "0.3", F16 + NH),
    (E, "e5_lev4_b", "fauna", "luna6m_LEV4_assigned16_peragentnohintnocond", "6-10", "0.3", F16 + NH),
    (E, "e5_fl4msg_b", "fauna", "luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond", "6-10", "0.3", F16 + NH + MSG),
    (E, "e5_fl4sil_b", "fauna", "luna6m_FOGLEV4_assigned16_peragentnohintnocond", "6-10", "0.3", F16 + NH),
    (E, "e5_q4_m_b", "corruption", "luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic", "6-10", "0.35", CQ),
    (E, "e5_q4_n_b", "corruption", "luna6m_CORRQ4NULL_assigned24_peragentnohintnocond_seatvictimheuristic", "6-10", "0.35", CQ),
    (E, "e5_fogm4msg_b", "fauna", "luna6m_FOGM4_assigned16_peragentmsgnohintnocond", "6-10", "0.3", F16 + NH + MSG),
    # blocks the first campaign pass was still running at relaunch time
    (L, "e2_thaw", "thawfront", "luna6m_THAW_assigned16_peragentnohintnocond", "1-10", "0.3", F16 + NH),
    (L, "e2_frontfog", "thawfront", "luna6m_FRONTFOG_assigned16_peragentmsgnocond", "1-10", "0.3", F16 + MSG),
    (L, "e2_spec16", "spec", "luna6m_SPEC_assigned16_peragentnohintnocond", "1-10", "0.3", F16 + NH),
]


def log(msg: str) -> None:
    line = f"{datetime.now(UTC).isoformat(timespec='seconds')} rerun {msg}"
    print(line, flush=True)
    with LOG.open("a") as fh:
        fh.write(line + "\n")


def run(job: tuple) -> int:
    script, name, family, cond, seeds, est, flags = job
    log(f"start {name}")
    rc = subprocess.call([script, name, family, cond, seeds, est, *flags, *MORE])
    log(f"end {name} rc={rc}")
    return rc


def main() -> int:
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL) as pool:
        list(pool.map(run, JOBS))
    log("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
