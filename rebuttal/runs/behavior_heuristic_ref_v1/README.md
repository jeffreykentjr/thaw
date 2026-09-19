# behavior_heuristic_ref_v1: scripted reference cells at fixed cadence (cv = 0)

Purpose. The keeper LLM cells were run on the archived Linux binary
thaw-sim-d39c71f491bf, which is unreachable, and the matched-cadence heuristic
reference curve of docs/experiments/experimental_program.md section 4c was
produced outside the campaign runner without archiving its logs. This batch
re-produces those heuristic episodes locally (logs plus metrics bins) so their
behavior can be compared with the LLM episodes at matched dispatch gap.

Everything here was produced by tools/experiments/behavior_scripted_ref.py on
the local binary bin/thaw-sim-local. Nothing was committed by the batch itself.

## Provenance

- Source commit of the sim: ec5dd242 (2026-09-04, "Add thaw drain-ramp and
  zone-unlock regression test"). It is the last commit touching thaw-sim,
  thaw-protocol, Cargo.toml or Cargo.lock at a35e5097 (the earliest manifest
  commit using d39c71) and at every later manifest commit, and it is still the
  sim source at the worktree head (be3c2c7). The audited a7b5e351 binary of
  6e41b030 is the older e149653 tree; d39c71 is a build of ec5dd242 (see the
  witness below: the e149653 tree does not reproduce the 4c curve, ec5dd242 does).
- Local build: cargo build --release at the worktree head, rustc 1.97.1,
  macOS Darwin 25.5.0 arm64. sha256
  9b8b13d3ec59130049f6a13be4056793955c44f007af32825a8d50b3fd1f1021, copied to
  bin/thaw-sim-local (8.5 MB; to be gitignored).
- Full record: manifest.json (cells, commands, git, platform) and witness.json.

## Validation of the local binary

1. Determinism witness (docs/experiments/determinism_witness.md), replayed
   with the exact command: survival 3500, 11923 trace rows, 429 steps, 0
   overruns at seeds 42 and 7; three seed-42 replays are byte-identical; the
   seed-42 and seed-7 traces differ only in visible_resources[].estimated_*
   (perception noise), so every field of the doc's projection (tick, agent_id,
   action, target, outcome, buffers) is seed-invariant as the doc states. The
   literal hash string d604789598a595559aa9b1a0 could not be checked: the
   hashing script was not archived and none of 44 candidate encodings of the
   stated projection reproduce it.
2. Section 4c LATSTRESS curve, all six points reproduced to the reported
   decimals: K=1 1.00, K=7 1.00, K=13 0.521 (1824), K=22 0.469 (1643),
   K=24 0.461 (1612), K=32 0.372 (1302). The e149653 tree gives K=13 -> 2099,
   so this curve discriminates the two candidate trees.
3. Archived Linux rows from rebuttal/runs/env_configs_cert_v1/
   heuristic_latency_sweep_summary.jsonl (thaw_econ133_1x, ratio heuristic,
   cv 0.5) re-run locally with identical flags: K=8 seed 1 -> 18000 win, 643
   steps, reward 82.5076, realized gap 27.9221; K=4 seed 3 -> 17364 loss, 623
   steps, 77.4461, 27.8585. Both identical to the archived rows on every
   field (the e149653 tree gives 743/93.9316 and 18000 win instead).
4. dp_replay K=1 gate witnesses win with 0 overruns on LATSTRESS, THAW,
   E133B50 and E160S130B50.

Verdict: the local build is behaviorally identical to d39c71 for scripted
policies as far as it can be tested; the trace-hash string is untestable.

## Layout

    <condition_id>/logs/<condition_id>_s<seed>_a<attempt>.log
    <condition_id>/metrics/<condition_id>_s<seed>_a<attempt>.bin
    <condition_id>/traces/           (empty; scripted controllers write no trace)
    summary.jsonl        run_level_matrix.build_summary_row rows (schema 8)
    episode_hashes.jsonl per-episode sha256 of the metrics log without the
                         wall-clock fields (records up to the terminal tick)
                         and of RESULT_JSON without the seed fields
    manifest.json, witness.json, SHA256SUMS

condition_id = <controller>_<LEVEL>_k<K>, batch_id behavior-heuristic-ref-v1.
Levels: LATSTRESS latstress_1x (3500 ticks); THAW thaw_econ133_1x; FLOODR3
flood_r3bypass_1x; E133B50 econ_m133_b50_1x; E160S130B50
econ_m160_s130_b50_1x; L0 level0_1x (18000 ticks). Seeds 1, 2, 3.

Controllers:
- heuristic: the runner's scripted flags (v1, --priority ratio, reactive),
  --action-interval-ticks K --action-interval-jitter-cv 0.0
  --action-interval-scope global --synchronous --no-realtime --max-steps 40000.
- dp_replay: exhaustive schedule, --overrun-tolerance-ticks 0,
  --divergence-policy gate, K=1, jitter 0.0.
- heuristic_cw (extension, not in the requested cell list): heuristic plus
  --commit-window, the "best variant" behind the capability-matrix K=1 rows.

## Results (survival ticks; identical across the three seeds unless noted)

| level | controller | K=1 | K=4 | K=7 | K=8 | K=13 | K=16 | K=22 | K=24 | K=32 | K=64 | K=96 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LATSTRESS (3500) | heuristic | 3500 | 3500 | 3500 | 3371 | 1824 | | 1643 | 1612 | 1302 | | |
| LATSTRESS | dp_replay | 3500 | | | | | | | | | | |
| THAW (18000) | heuristic | 11833 | | | 11768 | | 13398 | | | 9873 | | |
| THAW | heuristic_cw | 18000 | | | 11768 | | 13405 | | | 10621 | | |
| THAW | dp_replay | 18000 | | | | | | | | | | |
| FLOODR3 | heuristic | 12463 | | | 12810 | | 12585 | | | 6976 | | |
| FLOODR3 | heuristic_cw | 18000 | | | 12810 | | 12585 | | | 6976 | | |
| E133B50 | heuristic | 13714 | | | 13081 | | 16023 | | | 12390 | 6844 | |
| E133B50 | heuristic_cw | 18000 | | | 13081 | | 16181 | | | 11366 | 6844 | |
| E133B50 | dp_replay | 18000 | | | | | | | | | | |
| E160S130B50 | heuristic | 13017 | | | 12848 | | 13176 | | | 6756 (*) | 5980 | |
| E160S130B50 | heuristic_cw | 18000 | | | 12848 | | 13176 | | | 6756 | 5980 | |
| E160S130B50 | dp_replay | 18000 | | | | | | | | | | |
| L0 | heuristic | 18000 | | | 18000 | | | | 18000 | | | 8968 |

(*) heuristic_E160S130B50_k32 seed 1 attempt 1 gives 6755: its tick-1 move
was ingested one tick late (a startup race of the synchronous handshake, not
the seed; seeds 2/3 and attempt 2 of seed 1 give 6756 with identical hashes).
Both attempts are kept; use attempt 2.

Agreement with the documented references:
- Section 4c LATSTRESS curve: reproduced at all six gaps (above).
- Capability matrix "heuristic (K=1) = 1.00": reproduced by heuristic_cw at
  K=1 on THAW, FLOODR3, E133B50, E160S130B50 (18000 each). The runner-default
  reactive v1 heuristic LOSES K=1 on all four (11833 / 12463 / 13714 / 13017),
  consistent with the ledger's "reactive loses K=1" for FLOODR3; the 4a rows
  are the commit-window variant.
- Ledger "THAW heuristic holdable to K=8": holds under the runner's jittered
  cadence (cv 0.5; K=8 seed 1 wins 18000, reproduced exactly from the archived
  Linux row) but NOT at cv=0 (K=8 -> 11768). Fixed cadence phase-locks the
  reactive controller on the 18000-tick configs; jitter breaks the lock.
- L0 heuristic K=1/8/24 win, K=96 loses, consistent with the runner's
  K=48 win / K=64 loss pilot.

Matched-gap caveat. realized_mean_gap in summary.jsonl is the mean sim-tick
gap between real dispatches. On LATSTRESS it tracks K (5.2, 7.7, 8.7, 13.5,
22.6, 24.0, 32.0); on the 18000-tick configs it is far above K (K=8 -> 34 to
46 ticks) because the heuristic has nothing to dispatch while both agents are
mid-action. Compare LLM cells on realized gap, not on K.

Wall time. 157 episodes; batch wall 43 s (LATSTRESS) + 401 s (18000-tick
levels) + 249 s (commit-window extension) with 6 parallel workers; summed
episode wall about 67 minutes.
