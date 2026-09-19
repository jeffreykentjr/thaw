# Instrument equivalence probe: chained versus stateless

Status: complete 2026-09-02. Branch of record: experimental-bugs. Evidence
directory: rebuttal/runs/instrument_equivalence_v1 (summary rows, traces,
per-tick metrics files, spend_ledger.jsonl, compare_paused.md/.json,
compare_replay.md/.json). Verdicts: B PASS, C PASS, replay latency rule PASS.

This document records the paired full-episode probe that decides whether the
cost batch's two instrument changes (stateless cache-aware conversation mode;
mechanics block moved into the system prompt) shift behavior relative to the
pilot instrument. Its verdicts resolve the conditional clause of Amendment 1
in rebuttal/reset8_2hz_rerun_preregistration.md. It decides nothing else.

## 1. Design

Cell: terra_L1 (openai.gpt-5.6-terra, level1_1x), uncapped steps, wall cap
14400 s, reset interval 8, reasoning effort low, max_output_tokens 1024, 2 Hz
replay clock for the replay arm, --llm-workers 1 per runner process. Seeds
101 to 103, outside the campaign seed set. Each arm is its own runner batch
(instrument_eq_A, _B, _C) on one shared ledger with --max-spend-usd 200 and
--pricing bedrock_list. The three paused batches ran concurrently, then the
two replay episodes.

| Arm | Conversation / cache | Mechanics block | Runs |
|---|---|---|---|
| A (pilot instrument) | chained / off | off | paused seeds 101-103; replay_f1 seed 101 |
| B | chained / off | on | paused seeds 101-103 |
| C (candidate) | stateless / explicit, reasoning by id | on | paused seeds 101-103; replay_f1 seed 101 |

## 2. Pre-stated reading rules

Fixed before any probe spend. Descriptive, since n = 3 cannot test, so the
rules are about consistent-sign shifts.

- Primary behavioral endpoints, paired by seed: survival_fraction, deposits by
  T for T in {2000, 4000, 8000, final} from the metrics file,
  decision_efficiency (dispatch turns over decision turns, clock turns counted
  separately).
- C is accepted as the campaign instrument unless C minus A shows a same-sign
  shift on all three seeds larger than 0.10 in survival_fraction, or larger
  than 25 percent relative in deposits by 4000 or 8000, or larger than 0.10
  absolute in decision_efficiency. B minus A attributes any such shift to the
  mechanics block; if B fails and C passes the block is switched off in the
  amendment.
- Replay: report latency p50/p95 per call, ticks advanced per call,
  latency_replay_total_ticks, and cost for A vs C. A p50 shift under 15
  percent is noted and carried into the amendment as a disclosed instrument
  difference; a larger shift is flagged to the owner before the amendment is
  committed.
- Instrument metrics per episode: tokens (prompt, cached, write, completion),
  cached fraction, cost at list, resets, output_cap_retries,
  observation_sections_dropped.
- Failure handling: an infra-excluded episode is retried once by the runner;
  a second failure leaves that seed unpaired and the readout says so.

Metric definitions: deposits by T are prefix sums of goods_delivered_this_tick
from the per-tick metrics file (tools/experiments/episode_metrics.py), with
the count of successful deposit trace rows as a cross-check;
decision_efficiency is dispatch turns (move_to, gather, process, deposit,
repel, valid) over decision turns (tool-choosing turns with a scientist
agent id, excluding control rows and the episode header);
clock turns (wait_for, advance_ticks) are counted separately. The comparison
is produced by tools/experiments/compare_instruments.py, which applies the
rules above as coded predicates with a minimum of three matched pairs for a
FLAG (fewer pairs, for example after a repeated infra failure, report
INSUFFICIENT_PAIRS and the seed is rerun); a zero reference value with a
nonzero arm value counts as exceeding the relative deposit thresholds.

How the verdicts resolve Amendment 1 (mirrored from its conditional clause):
pricing basis, schema 6, cache telemetry, and client reuse are
unconditional; only conversation mode, cache mode, and the mechanics block
depend on the verdicts. C PASS and B PASS: stateless / explicit with the
block on (arm C). C PASS and B FLAG: stateless / explicit with the block off,
an unprobed combination that needs a two-seed re-probe (seeds 104 and 105,
terra_L1 paused, against arm A) before in-force. C FLAG and B PASS: chained
/ off with the block on (arm B). C FLAG and B FLAG: chained / off with the
block off (arm A, the pilot instrument). A replay-arm latency p50 shift above
15 percent is an owner decision in every case. A futility stop of the
campaign's terra_L1 cell also stops the injected-latency arm and the reset
ablation (Amendment 1, B4).

## 3. Results

All figures are from rebuttal/runs/instrument_equivalence_v1/compare_paused.md
and compare_replay.md (tools/experiments/compare_instruments.py, reference
arm A, ticks 2000/4000/8000, default rules, minimum three pairs). Summary rows
in the run directory are schema 5 (the runner that produced them predates
schema 6); behavior metrics were computed from the traces and the per-tick
metrics files. Every episode ended in a natural loss; no infra exclusions,
no output-cap retries, no unpaired seeds.

### 3.1 Per-arm episode metrics (paused, terra_L1)

| Arm | Seed | Outcome | survival_fraction | deposits by 2000 | by 4000 | by 8000 | final | decision_efficiency | dispatch | clock turns | observe |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 101 | loss | 0.785 | 8 | 16 | 35 | 73 | 0.533 | 329 | 251 | 34 |
| A | 102 | loss | 0.764 | 16 | 34 | 54 | 78 | 0.555 | 346 | 246 | 31 |
| A | 103 | loss | 0.778 | 14 | 37 | 62 | 84 | 0.531 | 360 | 273 | 42 |
| B | 101 | loss | 0.820 | 12 | 38 | 64 | 87 | 0.543 | 370 | 265 | 45 |
| B | 102 | loss | 0.841 | 17 | 36 | 62 | 95 | 0.549 | 402 | 282 | 46 |
| B | 103 | loss | 0.848 | 7 | 17 | 52 | 83 | 0.538 | 364 | 272 | 35 |
| C | 101 | loss | 0.757 | 7 | 18 | 47 | 76 | 0.545 | 329 | 243 | 31 |
| C | 102 | loss | 0.750 | 10 | 17 | 33 | 52 | 0.528 | 261 | 212 | 20 |
| C | 103 | loss | 0.889 | 10 | 28 | 61 | 85 | 0.546 | 370 | 268 | 37 |

### 3.2 Paired differences versus A (arm minus A)

| Contrast | Metric | Seed 101 | Seed 102 | Seed 103 | Mean | Same-sign count | Rule threshold | Verdict |
|---|---|---:|---:|---:|---:|---:|---|---|
| B minus A | survival_fraction | +0.035 | +0.076 | +0.070 | +0.060 | 3 | abs 0.10 | PASS (none exceed) |
| B minus A | deposits by 4000 | +22 | +2 | -20 | +1.3 | 2 | rel 0.25 | PASS |
| B minus A | deposits by 8000 | +29 | +8 | -10 | +9.0 | 2 | rel 0.25 | PASS |
| B minus A | decision_efficiency | +0.009 | -0.006 | +0.007 | +0.003 | 2 | abs 0.10 | PASS |
| B minus A | deposits final | +14 | +17 | -1 | +10.0 | 2 | (reported) | |
| C minus A | survival_fraction | -0.028 | -0.014 | +0.111 | +0.023 | 2 | abs 0.10 | PASS |
| C minus A | deposits by 4000 | +2 | -17 | -9 | -8.0 | 2 | rel 0.25 | PASS |
| C minus A | deposits by 8000 | +12 | -21 | -1 | -3.3 | 2 | rel 0.25 | PASS |
| C minus A | decision_efficiency | +0.011 | -0.027 | +0.015 | -0.000 | 2 | abs 0.10 | PASS |
| C minus A | deposits final | +3 | -26 | +1 | -7.3 | 2 | (reported) | |

Relative magnitudes for the deposit rules (per seed): B minus A by 4000
1.375 / 0.059 / 0.541, by 8000 0.829 / 0.148 / 0.161; C minus A by 4000
0.125 / 0.500 / 0.243, by 8000 0.343 / 0.389 / 0.016. Sign-flip p is not
applicable below five pairs.

### 3.3 Instrument metrics (paused)

| Arm | Seed | Calls | Prompt tok | Cached frac | Write tok | Cost USD (list) | Cost USD (legacy flat) | Resets | Output cap retries | Latency p50 ms | p95 ms | Wall s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 101 | 617 | 11972520 | 0.790 | 2508901 | 9.58 | 30.39 | 77 | 0 | 1374.6 | 6255.4 | 1999 |
| A | 102 | 623 | 12079360 | 0.790 | 2532331 | 9.66 | 30.65 | 77 | 0 | 1162.7 | 3143.9 | 1038 |
| A | 103 | 678 | 13140396 | 0.790 | 2754323 | 10.50 | 33.33 | 84 | 0 | 1102.7 | 2917.7 | 1054 |
| B | 101 | 682 | 13325425 | 0.789 | 2805929 | 10.70 | 33.82 | 85 | 0 | 1299.2 | 5720.3 | 2079 |
| B | 102 | 732 | 14294065 | 0.790 | 3002718 | 11.43 | 36.26 | 91 | 0 | 1151.3 | 2943.8 | 1155 |
| B | 103 | 677 | 13223494 | 0.790 | 2773679 | 10.56 | 33.53 | 84 | 0 | 1165.6 | 2759.3 | 1050 |
| C | 101 | 604 | 6571349 | 0.861 | 910810 | 4.28 | 16.83 | 75 | 0 | 1287.4 | 5973.6 | 1895 |
| C | 102 | 494 | 5343701 | 0.861 | 739658 | 3.47 | 13.68 | 61 | 0 | 997.8 | 2719.5 | 674 |
| C | 103 | 678 | 7405173 | 0.861 | 1029531 | 4.85 | 18.98 | 84 | 0 | 1018.9 | 3042.7 | 1081 |

C minus A per seed: cost -5.30 / -6.19 / -5.65 USD; cached fraction +0.071 /
+0.071 / +0.070; latency p50 -87.2 / -164.9 / -83.8 ms; prompt tokens
-5.40M / -6.74M / -5.74M. B minus A: cost +1.12 / +1.77 / +0.06 USD; cached
fraction unchanged (-0.001); latency p50 -75.4 / -11.4 / +62.9 ms.

### 3.4 Replay arm (terra_L1_replay_f1, seed 101, 2 Hz)

| Arm | Outcome | survival_fraction | Calls | Latency p50 ms | p95 ms | Ticks per call | latency_replay_total_ticks | deposits by 4000 | by 8000 | final | decision_efficiency | Cost USD (list) | Wall s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | loss | 0.500 | 2406 | 1352.9 | 3473.4 | 3.6 | 8651 | 11 | 24 | 26 | 0.123 | 37.56 | 4371 |
| C | loss | 0.604 | 3295 | 1186.9 | 3110.2 | 3.2 | 10477 | 9 | 25 | 33 | 0.106 | 23.60 | 5298 |

C minus A: survival +0.104, calls +889 (+37 percent), latency p50 -166 ms
(-12.3 percent), p95 -363 ms, ticks per call -0.4, cost -13.96 USD, cached
fraction +0.070, resets 411 vs 300. Both arms made zero clock-tool calls
(the replay arm has no clock tools); observe calls 2884 vs 2051.

### 3.5 Verdicts

| Contrast | Rule | Result |
|---|---|---|
| B minus A (paused, n = 3) | survival_fraction, deposits by 4000 and 8000, decision_efficiency | PASS on all four (survival same-sign on all three seeds but no magnitude exceeds 0.10; the others mixed sign) |
| C minus A (paused, n = 3) | same | PASS on all four (all mixed sign) |
| C vs A replay (n = 1) | behavior rules | INSUFFICIENT_PAIRS (n = 1), by design; reported descriptively (survival +0.104 on the one seed) |
| C vs A replay | latency p50 shift under 15 percent | PASS: 1353 to 1187 ms, -12.3 percent |

The pre-stated criteria are met. Under the conditional clause of Amendment 1
(C PASS, B PASS), Part A takes effect with the stateless / explicit
conversation mode, reasoning replay by id, and the mechanics block on (arm
C). The replay latency shift is under the 15 percent rule and is carried as
the disclosed instrument difference in Section 3.6.

### 3.6 Disclosures

- B minus A survival is same-sign on all three seeds (+0.035, +0.076,
  +0.070; mean +0.060), below the 0.10 threshold. The mechanics block in the
  system prompt may help slightly under the chained mode. The same block is
  present in arm C, whose survival differences against A are mixed in sign
  (-0.028, -0.014, +0.111), so the pattern is not evidenced under the
  stateless mode. Deposits and decision efficiency show no consistent
  direction for either arm.
- The stateless instrument's per-call latency is 8 to 12 percent lower than
  the pilot instrument's: paused p50 -84 to -165 ms on every seed, replay p50
  -12.3 percent on the one replay seed. In the replay arm this latency is
  the treatment, so each call under the stateless instrument advances the
  sim by about 12 percent fewer ticks (3.2 vs 3.6 ticks per call). Under the
  pre-stated rule this is carried as a disclosed instrument difference: the
  campaign's replay arm measures the stateless instrument's own latency,
  which is the deployed-semantics quantity, not the pilot instrument's.
- Replay evidence is one seed per instrument. The +0.104 survival difference
  on that seed is consistent with the lighter dose and is not a verdict.
- The three paused arms ran concurrently on one machine against the same
  provider, and the replay pair ran concurrently with them. The p95 latency
  tails (up to 6.3 s on seed 101, the first episode launched in each arm)
  reflect that load; p50 values are comparable across arms because all arms
  shared it.
- C's replay episode made 37 percent more calls than A's (3295 vs 2406)
  because it survived longer (10880 vs 9005 ticks) and each call advanced
  fewer ticks. Its cost was still 37 percent lower (23.60 vs 37.56 USD).

## 4. Cost and wall time

Settled spend from rebuttal/runs/instrument_equivalence_v1/spend_ledger.jsonl
(11 rows, no open reservations), Bedrock list, cache-aware. Recorded in
docs/experiments/spend_ledger.md.

| Batch | Episodes | Settled USD | Wall per episode |
|---|---:|---:|---|
| A paused (seeds 101-103) | 3 | 29.74 | 1999 / 1038 / 1054 s |
| B paused (seeds 101-103) | 3 | 32.69 | 2079 / 1155 / 1050 s |
| C paused (seeds 101-103) | 3 | 12.61 | 1895 / 674 / 1081 s |
| A replay (seed 101) | 1 | 37.56 | 4371 s |
| C replay (seed 101) | 1 | 23.60 | 5298 s |
| Total | 11 | 136.20 | |

The first paused episode of each arm ran about twice as long as the later
ones (five concurrent episodes at launch; three afterward). The C paused
episodes cost 0.41 to 0.46 of the A episodes on the same seeds; C replay cost
0.63 of A replay on seed 101 despite 37 percent more calls.

## 5. Limitations

- n = 3 seeds per arm: the rules detect only consistent-sign shifts of stated
  size; smaller or inconsistent effects are not excluded.
- One replay seed per instrument: the latency delta is a single-episode
  reading, and provider latency varies day to day (cost_reduction_options.md
  Section 2).
- Luna is not probed; its instrument switch rests on the terra evidence and
  on the probe-level checks in cost_floor_readout.md Section 2.
- The three paused arms ran concurrently against the same provider, so
  per-call latency in the paused arms reflects that load; paused-arm behavior
  does not depend on latency, but the instrument latency table should be read
  with that in mind.
- The probe compares arms that all carry the cost batch's client reuse and
  per-model pricing; those are not behavioral changes and are not isolated.
- The latency disclosure in Section 3.6 rests on three paused seeds and one
  replay seed; the campaign's replay arm will measure the stateless
  instrument's latency on every episode and the per-day p50/p95 tables in
  the campaign record supersede this reading.
- Summary rows for the probe are schema 5; the deposits and behavior
  columns exist only in the compare outputs, not in the rows.
