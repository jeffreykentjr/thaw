# Phase 1 results (first campaign)

> Historical-evidence notice (2026-08-29): this document describes the legacy
> compressed/fast campaign. Its paused LLM arm serialized long actions (#228),
> its heuristic move polling was one tick early (#229), compressed action
> overhead changed the economy (#233), the fast transform changed travel
> throughput (#232), and DP schedules were first-feasible witnesses rather than
> optima (#241). Do not use its numeric results as corrected primary evidence;
> see timing_correction.md and the authoritative 1x reruns.

Status: draft, 2026-08-28. Governs the write-up of the first phase-1 campaign
(docs/experiments/phase1_design.md). Data: rebuttal/runs/phase1_scripted_v1/
(300 episodes, 10 cells x 30 seeds), rebuttal/runs/phase1_llm_v1/ (LLM
stratum, 80 episodes, 10 seeds), and the cadence-fair follow-up
rebuttal/runs/phase1_l0fast_v1/ (Section 7). Analysis: tools/experiments/
analyze_level_matrix.py. This document has been through two adversarial
red-team passes; the headline was reframed after the second (see Section 4).

## 1. What ran

- Family 6x (level0_6x / level1_6x, 3000 ticks). Controllers: greedy
  heuristic and DP-replay roofline (scripted), GPT-5.6 Terra and Luna (LLM,
  via the Mantle Bedrock gateway). Cadence: scripted dispatch-gap K in
  {1,8,24,48}; LLM {paused, realtime tick_rate 4}. Survival metric
  S = survival_ticks / max_ticks.
- Cost: ~$1/LLM episode (reset-interval 2); the whole LLM run is well under
  the $540 spend cap. All 80 LLM episodes are real base-deaths (outcome
  loss), zero infrastructure exclusions, zero step-cap censoring.

## 2. Gate G0 (passed)

1. dp_replay roofline S=1, no plan_divergence, both levels (30/30 each). PASS.
2. Passive no-op death at 0.267 x horizon (<= 0.30 relaxed bound). PASS.
3. Heuristic S=1 at L0/K1 (30/30). PASS.
4. Realized gap within 20% of nominal in scripted cells; heuristic K8 runs
   19-21% over from the documented LatencyGate clamp (#184) and is relabeled
   by realized gap. Handled, not a blocker. PASS.
5. LLM episodes complete well under the wall/cost caps. PASS.
6. Outcome labels verified: all LLM losses are real terminal deaths, not
   mislabeled infra. PASS.

## 3. The scripted survival gradient

Median S by cell (n=30 each):

| controller | L0 K1 | L0 K8 | L0 K24 | L0 K48 | L1 K1 | L1 K8 | L1 K24 | L1 K48 |
|---|---|---|---|---|---|---|---|---|
| heuristic | 1.00 | 0.85 | 0.27 | 0.27 | 0.84 | 0.53 | 0.22 | 0.22 |
| dp_replay (roofline, K1 only) | 1.00 | - | - | - | 1.00 | - | - | - |

- The DP roofline holds both levels (S=1): the levels are solvable, the
  benchmark is not broken.
- The heuristic holds L0 at full cadence and falls as the dispatch gap grows
  (latency-budget channel), and falls on L1 even at full cadence
  (survival-economy channel). The two channels compound.

## 4. The headline, honestly: a cadence floor, not raw incapability

The naive statement "the baselines clear the levels and the LLMs fail" is
MISLEADING, because it compares controllers at very different decision
cadences. The correct, cadence-matched picture:

- The level is holdable ONLY at a tight cadence. The heuristic wins at K=1
  (dispatch every tick, realized gap ~1) but already dips to S=0.85 by
  realized gap ~9.5 (K8) and to ~0.27 by gap ~25 (K24). So the holdable
  regime is realized gap below ~9.
- The LLM's one-action-per-call blocking-dispatch API imposes a cadence
  FLOOR. Even in the latency-free "paused" arm, each tool call advances the
  sim by a full action duration and the two scientists are operated
  sequentially, so the LLM's realized inter-dispatch gap is ~15-19 ticks --
  well above the holdable threshold. In realtime the per-episode range is
  ~20-45 (cell medians 22.0-25.7).
- At the LLM's OWN realized cadence, the scripted baselines fail too.
  Measured (trust-review audit, phase1_audit_v1, 10 seeds/cell): heuristic
  on level0_6x at K=12 (gap 13.5) -> S=0.470, K=16 (gap 16.8) -> 0.470,
  K=20 (gap 20.3) -> 0.267. The DP schedule itself, replayed late under a
  K-gate (divergence-policy report), holds L0 at K=8 (median S=1.0) but
  drops to 0.470 at the LLM's gap (~16) and to the do-nothing floor by
  K=24. So the level is measurably NOT holdable at gap ~16 by any
  controller we have, including the latency-free-optimal schedule executed
  late. (An earlier draft cited a K=16 value of 0.26 from an unversioned
  check; the committed audit data supersedes it.)
- At MATCHED realized cadence, the LLM is comparable to the heuristic --
  in fact at or slightly ABOVE it in all 8 cells (analysis
  phase1_combined_v2, measured brackets, no interpolation across
  unmeasured segments): on L0, Terra paused (gap 16.3, S=0.483) vs
  heuristic 0.470 measured at gaps 13.5-16.8; Luna paused (gap 19.2,
  S=0.343) vs heuristic bracket [0.267 at 20.3, 0.470 at 16.8]. An earlier
  draft said "slightly below" based on linear interpolation across the
  then-unmeasured 9.5-24.7 gap segment; filling that segment reversed the
  direction (docs/experiments/phase1_trust_review.md, F2).
- L1 is a harder case: the heuristic never holds L1 at ANY cadence (even
  gap ~1, S=0.844); only the DP roofline holds L1 (S=1 at K=1). So on L1 the
  LLM (S~0.26-0.34) is compared to a heuristic that also fails everywhere, and
  the sole L1-holder is the DP roofline at a cadence the LLM cannot reach.

So the honest finding is: **the frontier LLMs, operating a serial
one-action-per-call API, cannot reach the tight decision cadence at which the
level is holdable -- even with unlimited thinking time -- because they operate
the two scientists sequentially rather than pipelining them concurrently. At
the cadence they DO reach, no controller (greedy heuristic or the DP schedule
executed late) holds the level either -- measured, not inferred -- and the
LLM's per-decision quality is at or slightly above the heuristic's at matched
cadence.** The capability limitation this benchmark surfaces is concurrent
multi-agent orchestration over a serial API (design 5.5's "the participant's
job"), which keeps the LLM in the unholdable-cadence regime; it is NOT that
the LLM makes poor individual decisions.

LLM median survival (10 seeds/cell, all outcomes are real base-deaths):

| model | L0 paused | L0 rt_f2 | L1 paused | L1 rt_f2 |
|---|---|---|---|---|
| Terra | 0.483 | 0.343 | 0.335 | 0.277 |
| Luna | 0.343 | 0.331 | 0.257 | 0.238 |

Model and level order the survival as expected within the LLM stratum:
Terra > Luna, L0 > L1, paused > realtime (latency-budget channel visible on
top of the cadence floor) -- so the survival gradient is real, just entirely
inside the loss regime.

## 5. Caveats and threats (from red-team)

- "Paused" does not isolate decision quality: it is blocking dispatch with
  sequential agents, which itself sets the ~15-tick cadence floor. It tests
  throughput under blocking dispatch, not "unlimited thinking with tight
  cadence."
- No controller we have holds the level at the LLM's cadence. Originally
  this was inferred (the roofline was measured only at K=1); the trust-review
  audit measured it: the DP schedule replayed late holds L0 at K=8 (S=1.0)
  but is at 0.470 by gap ~16 and at the do-nothing floor by K=24. Whether a
  genuinely latency-aware planner could hold gap ~16 remains open (#222);
  the fixed schedule cannot.
- The JSON observation (S3) is adequate, not crippling: it surfaces
  per-subsystem buffers/health/status, the offline-drain floor, full
  available actions with node ids and resource types, inventory, and true
  action durations; the model plays a clean valid gather->process->deposit
  loop (100% valid actions) and dies from throughput below drain, not
  confusion.
- LLM seed count is 10 per cell (80 episodes; the paused + rt_f2 arms). The
  rt_f1 (mid-latency) arm was deferred (its realtime sim wall is ~25 min/
  episode at 3000 ticks); paused (latency-free anchor) + rt_f2 (high latency)
  bracket the latency axis. LLM per-cell variance is low (the model plays
  near-deterministically at low reasoning effort), so 10 seeds is adequate.

## 6. Implications for the next phase

The benchmark, as tuned, does not cleanly separate LLM decision quality from
the API cadence floor, because Level 0/1 are holdable only below a cadence the
LLM cannot reach. Two clean fixes for a fair capability test:

1. Tune levels to be holdable at the API's cadence floor (~gap 15) -- i.e.
   ease the economy so a competent controller operating one action per ~15
   ticks (even single-agent) can hold, then measure whether the LLM does.
2. Or reduce the cadence floor -- the floor is movement-dominated (moves cost
   ~28-46 ticks on this map); a faster movement_speed or a smaller map, and/or
   rewarding concurrent two-agent pipelining, would let a good controller
   reach the holdable regime.

Either makes "can the LLM hold a level that IS holdable at its cadence?" a
well-posed question. The current campaign answers the prior question -- "is
the level holdable at the LLM's cadence?" -- with: no, and neither the
heuristic nor the DP roofline holds it there either.

## 7. Follow-up: the cadence floor is real, fixable, and yields a fair capability test

Section 4's diagnosis makes a testable prediction: if the LLM failure is the
cadence floor (not decision quality), lowering the floor into the holdable
regime should let the LLM hold. Tested with the cadence-fair L0 config
(hand-written as `level0_6x_fastmove.toml` for this probe; phase 2 promoted
it to the generated `episodes/level0_6x_fast.toml`, byte-equivalent in body)
-- L0 with movement_speed x3 (3.0 -> 9.0), cutting the movement-dominated
per-action tick cost. Drain is unchanged, so do-nothing death is still
801/3000 (0.267) and the level is still discriminating; analyzer FEASIBLE.

Crucially, faster movement also raises the holdable-cadence threshold (it adds
servicing throughput), so the LLM result MUST be read against the heuristic ON
L0-FAST, not on the original L0. Heuristic holdability curve on L0-fast
(single seed per K; the K>1 points carry jitter the single seed does not
sample -- treat as a sketch pending the phase-2 sweep):

| K | realized gap | heuristic S |
|---|---|---|
| 1 | ~1 | 1.00 |
| 8 | ~9.5 | 0.99 |
| 16 | ~16 | 0.47 |
| 24 | ~25 | 0.26 |

So on L0-fast the level IS holdable at realized gap ~9.5 (the heuristic holds,
S=0.99), where on the original L0 it was not. The LLMs now operate at realized
gap ~7-8 -- inside this holdable regime. The fair, matched-cadence result:

| controller (L0-fast, gap ~7-9) | median S | reads as |
|---|---|---|
| heuristic @ gap ~9.5 | 0.99 | the level is holdable at this cadence |
| Terra (paused, gap ~7) | 1.00 (median; 3 seeds 1.0/1.0/0.99) | executes the supply chain to the horizon, like the baseline |
| Luna (paused, gap ~8) | 0.60 (median; 3 seeds 0.60/0.60/0.57; mean 0.59) | BELOW the heuristic at matched cadence -- a real residual capability gap |

Both LLM cells are n = 3 seeds: preliminary, directional evidence. The
phase-2 campaign runs the full seed set.

- The intervention lowered the LLM realized gap from ~16 to ~7-8 exactly as
  predicted, and LLM survival jumped (Luna 0.34 -> 0.60; Terra 0.48 -> holds).
- At MATCHED cadence on L0-fast, the two models now SEPARATE against a
  baseline that holds: Terra tracks the heuristic (capable of executing the
  real-time supply chain when its cadence is holdable), while Luna falls
  short of the heuristic at the same cadence -- a genuine per-decision-quality
  gap, not a cadence artifact.
- Terra HOLDS L0-fast: given an 800-step budget (a winning episode at gap ~7
  needs ~560-610 steps to reach the horizon), Terra's 3 seeds are S = 1.0 /
  1.0 / 0.987 (median 1.0) -- two clean wins to tick 3000 and one death 40
  ticks short of the horizon. Earlier 500-step runs were censored (they hit
  the step cap while still alive, not deaths).

Conclusion: the phase-1 LLM failure was first-order the API cadence floor
(confirmed by intervention); once the floor is below the holdable threshold,
the stronger model (Terra) executes the supply chain like the baseline, and
the weaker model (Luna) shows a real, cadence-independent capability gap. This
is the clean capability signal the original tuning could not produce. The
recommended next campaign runs L0/L1 tuned so the cadence floor is holdable,
across the full cadence sweep and both models with adequate seeds.

## 8. Trust-review audit (2026-08-28)

A mid-experiment red team audited this document's claims against the code
and the committed run data, answered the external DoE review, and ran 140
additional scripted episodes (dp_replay under K, heuristic cliff-fill). Full
report: docs/experiments/phase1_trust_review.md. Net effect on this
document: no conclusion of record invalidated; two supporting claims moved
from asserted to measured (dp-under-K, holdability at the LLM's cadence);
the matched-cadence comparison direction reversed in the LLMs' favor once
the interpolation gap was filled (Section 4 updated in place, with the
superseded readings noted inline); number corrections in Sections 1 and 7.
The corrected forward methodology is preregistered in
docs/experiments/phase2_design.md.
