#!/usr/bin/env python3
"""Run tools/smoke_test.py's test functions against a prebuilt thaw-sim binary.

smoke_test.start_sim launches `cargo run -- --realtime --json-mode`, which
would build and run a debug binary. This driver swaps in the release binary
named by THAW_SIM_BINARY with the same flags and the same default config
(episodes/route_phased.toml), then calls smoke_test.main() unchanged.
"""
import os
import subprocess
import sys
import time

W = "~/Documents/scratch/thaw/.worktrees/wf_bfd2b77f-219-1"
BIN = os.environ["THAW_SIM_BINARY"]
sys.path.insert(0, os.path.join(W, "tools"))
import smoke_test  # noqa: E402


def start_sim(json_mode=True):
    args = [BIN, "--realtime", "--config", os.path.join(W, "episodes", "route_phased.toml")]
    if json_mode:
        args.append("--json-mode")
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(1.0)
    return proc


smoke_test.start_sim = start_sim
print(f"smoke_driver: binary={BIN}")
sys.exit(smoke_test.main())
