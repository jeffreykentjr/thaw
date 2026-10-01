# R3 first environment-design hook

Status: development-only implementation, 2026-09-27. This hook consumes only
the G2 `train` profile. It cannot sample held-out profiles. It selects among
one to four named train seeds with the existing free heuristic reference.
No generated task is benchmark admitted.

The bounded dials are `extra_routes` (0 to 2), `hazard_tick` (inside the
horizon), and `horizon_ticks` (600 to 6000). The G2 spanning-tree edges are
retained when shortcut routes are removed. G2's structural reachability check
runs again after each dial change. These are candidate difficulty dials; their
effect on model or human difficulty has not been measured.

One free command runs a two-candidate curriculum step:

```sh
.venv/bin/python tools/environment_design.py \
  --seeds local-a,local-b --extra-routes 1 --hazard-tick 120 \
  --horizon-ticks 600 --sim-binary target/release/thaw-sim \
  --binary-build-id <commit-or-build-id> --report /tmp/thaw-r3-report.json
```

The report contains the G2 generator lineage and source hashes, the resolved
R3 config hash, emitted episode TOML hash, simulator binary path, SHA-256 and
caller-declared build ID, controller source-set and requirements hashes,
Python version and arguments, exact reference
outcome and reward, wall time, and zero monetary cost. The selection rule is
the lowest free heuristic `total_reward`, with a lexical seed tie break. The
reported objective is its negative. This is a development proxy, not a
calibrated difficulty score or evidence of solvability across seeds.

In a local two-seed smoke run on the pinned `3359ee1a` release binary, both
600-tick episodes won. The reference rewards were 8.0 and 8.4994; the loop
selected the first seed. The reference run took 1.857 and 1.784 seconds per
candidate on this machine. This pair does not establish a performance
distribution. Future R3 work needs certified generator dials, a larger
multi-seed reference panel and an actual curriculum evaluation.

```sh
THAW_SIM_BINARY=target/debug/thaw-sim \
  .venv/bin/python -m pytest -q tools/test_environment_design.py
```
