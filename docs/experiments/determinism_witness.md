# Determinism witness (archived binary thaw-sim-d39c71f491bf)

Date: 2026-09-09. Binary: the archived, content-addressed
thaw-sim-d39c71f491bf (sha256 d39c71f491bf...). Purpose: back the claim that the
Thaw sim is deterministic, so that all reported LLM-cell variance is policy
sampling (repeated rollouts), not environment noise, and any run reproduces
bit-for-bit.

## Procedure

Replay the exhaustive LATSTRESS DP schedule
(episodes/schedules/schedule_latstress_1x_exhaustive.json) in the real sim via
tools/baselines/dp_replay_agent.py --config latstress_1x --no-realtime
--synchronous --schedule <sched> --divergence-policy gate --jsonl-log <out>.
Hash the structured per-tick trace over the fields (tick, agent_id, action,
target, outcome, buffers) only, so wall-clock timing fields are excluded.

## Result

| run | seed | survival_ticks | trace rows | trace hash (24) |
|---|---|---|---|---|
| 1 | 42 | 3500 | 11923 | d604789598a595559aa9b1a0 |
| 2 | 42 | 3500 | 11923 | d604789598a595559aa9b1a0 |
| 3 | 42 | 3500 | 11923 | d604789598a595559aa9b1a0 |
| 4 | 7  | 3500 | 11923 | d604789598a595559aa9b1a0 |

Two findings:

1. REPRODUCIBILITY: three replays at the same seed are bit-identical (same
   survival, same row count, same trace hash). A rerun reproduces exactly.
2. SEED-INVARIANCE for a fixed policy: seed 7 and seed 42 produce the identical
   trace hash. With fauna, corruption, and disasters disabled the environment
   carries no stochasticity, and the resource harvest_noise does not perturb the
   scripted trajectory on this config. Changing the sim seed does nothing to a
   fixed policy.

## Consequence for the statistics

For a FIXED policy the sim is a deterministic pure function of the config; it adds
zero environment variance. Therefore every reported LLM cell's spread across
"seeds" is repeated policy sampling from the model (Mantle sends no
temperature/seed; the distinct seed indices 201.. are independent rollouts of one
fixed world), NOT environment variation. This is why replication in this program
is N repeated rollouts, and why the scripted/DP baselines are exact constants
(no CI) against which the LLM cells are one-sample tests.
