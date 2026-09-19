# Design of experiments: where we are

Updated 2026-09-03. Facts and parameters only. The executable specification for the full campaign, including the local-model soundness pass, the rate and effort curves, and the throughput secondary, is docs/experiments/campaign_plan_of_record.md; this file is the summary. USD figures are what the
runner will bill at Bedrock list prices with cache-aware billing on the
current instrument. Wall times are per episode at one worker.

## 1. What is fixed

Task

| Parameter | Value |
|---|---|
| Config | route_phased at canonical 1x physics; level0_1x and level1_1x |
| Horizon | 18000 ticks, endurance mode |
| Team | 2 agents |
| Map | 7 zones, 7 routes, 5 live resource nodes (3 more are thaw-gated and inert) |
| Durations | gather 15, process 30 ticks; movement 0.5 units per tick |
| Buffers | thermal 20, power 25, biofilter 20 (max 100) |
| L0 drains | thermal 0.00375, power 0.00615, biofilter 0.001725 per tick |
| L1 | same as L0 with power drain x 1.30 (0.007995) |
| Passive death | about tick 5065 if nothing is done |
| Disabled | thaw, corruption, fauna, disasters, build, repair, messaging, extraction and scenario modes |

Controllers and instrument

| Parameter | Value |
|---|---|
| Models | gpt-5.6-terra, gpt-5.6-luna (Bedrock Mantle, us-east-2), reasoning effort low, max_output_tokens 1024 |
| Conversation | stateless input with explicit prompt caching, reasoning items replayed by id, token-budget compaction at 120000 tokens (model summary plus simulator state snapshot; measured 2026-09-03, docs/experiments/compaction_readout.md); the 8-turn reset is the legacy window of the memory ablation |
| Prompt | default variant; system prompt carries the game summary, strategy hints, and the mechanics block; JSON observations up to 6000 chars |
| Arms | paused: inference time does not advance the sim. replay: measured provider latency advances the sim at 2 ticks per second |
| Tools | 9 in paused (including advance_ticks and wait_for), 7 in replay |
| Caps | no step cap; 14400 s wall cap per episode |
| Retries | 2 request retries per call; an infra-failed episode is retried once |
| Seeds | campaign 1 to 12; seed 0 is smoke only |
| Workers | 1, seed-major, so a cap stop leaves a balanced paired design |
| Prices (USD per Mtok) | terra 2.20 input, 13.20 output, 0.22 cache read, 2.75 cache write; luna 0.22, 1.32, 0.022, 0.275 |
| Cache behaviour | 85 to 86 percent of input tokens are cache reads on a full episode |

Scripted baselines (done, free)

| Parameter | Value |
|---|---|
| Controllers | heuristic at K in {1, 8, 16, 24, 32, 48, 64, 96} with jitter cv 0.5; dp_replay at K=1 as the latency-free ceiling |
| Seeds | 1 to 30 per cell |
| Coverage | L0, L1, spec, nonstat, scale4 at 1x; 2070 episodes, zero infra failures |
| Fall brackets (realized gap) | L0 72 to 103; L1 56 to 74; spec 49 to 64 (61 to 76 with lane assignment); nonstat 72 to 103; scale4 49 to 65 |

One LLM episode

| Cell | Survival ticks | Provider calls | Wall | USD |
|---|---|---|---|---|
| terra_L0 paused | 18000 (win) | about 750 | 36 min | 5.2 |
| terra_L0 replay | 18000 (win) | about 3100 | 2.4 h | 21.5 |
| terra_L1 paused | 13500 to 16000 (loss) | 500 to 700 | 11 to 35 min | 3.5 to 4.9 |
| terra_L1 replay | 9000 to 13600 (loss) | 2400 to 3300 | 1.2 to 1.5 h | 16 to 24 |
| luna_L0 paused | 6500 (loss) | about 180 | 7 min | 0.11 |
| luna_L0 replay | 8500 (loss) | about 1700 | 70 min | 1.24 |
| luna_L1 paused | 5400 (loss) | about 150 | 10 min | 0.08 |
| luna_L1 replay | 6000 (loss) | about 1500 | 55 min | 0.98 |

Replay calls are 85 to 90 percent observation polls, so a replay episode makes 4 to 7 times the paused arm's calls per tick.

The table above is the reset-8 instrument. Under token-budget compaction at 120000 (seed 0, 2026-09-03) every L1 cell survived to 18000 and cost more per call (2.5 to 2.8x, a 63k-token average prompt read from cache) and per episode:

| Cell | Survival ticks | Provider calls | Compactions | Wall | USD |
|---|---|---|---|---|---|
| terra_L1 paused | 18000 (win) | 648 | 8 | 17 min | 12.2 |
| terra_L1 replay | 18000 (win) | 6167 | 53 | 1.8 h | 107 |
| luna_L1 paused | 18000 (win) | 701 | 8 | 15 min | 1.3 |
| luna_L1 replay | 18000 (win) | 5887 | 71 | 2.4 h | 11.08 |

## 2. The committed campaign (Amendment 1)

Primary claim: terra_L1 paused minus replay survival_fraction, exact paired sign-flip test, alpha 0.05, single test.

| Item | Cells | Seeds | Episodes | USD | Wall at 1 worker |
|---|---|---|---|---|---|
| B1 primary | terra_L1 paused and replay | 1 to 12 | 24 | 255 | 25 h |
| B2 manipulation check, descriptive | terra_L0 paused and replay | 1 to 6 | 12 | 160 | 18 h |
| B3 equivalence (TOST, margin 0.10) | luna_L1 paused and replay | 1 to 12 | 24 | 13 | 13 h |
| B3 equivalence | luna_L0 paused and replay | 1 to 12 | 24 | 16 | 15 h |
| B4 futility look after seeds 1 to 6 of B1 (stop if mean diff below 0.05); also the data-quality checkpoint | | | 0 | 0 | |
| B5 injected-latency arm, paired with B1's paused episodes, tested after B1 | terra_L1 injected | 1 to 8 | 8 | 131 | 12 h |
| B6 reset ablation, descriptive | terra_L1 paused at reset 2, 4, 8 | 1 to 3 | 9 | 44 | 5 h |
| Preflight, all 8 cells | | 0 | 8 | 50 | 8 h |
| Restart margin | | | 8 | 50 | |
| Total | | | 117 | 720 | about 4 days |

The USD column is the reset-8 basis. On the compaction basis (docs/experiments/compaction_readout.md) B1 alone is about 1450 USD and B1 to B6 about 4000; the instrument and envelope decision is open (campaign_plan_of_record.md Section 9) and no paid block runs before it.

Envelope 1500 USD. Spent so far on this envelope: 382.58 (billing probe, cost smoke, equivalence probe, seed-0 preflight, effort probe, partial luna block, compaction measurement and its aborted launches); 1117.42 remaining.

Power: 1.000 at n=12 for the primary (0.998 at n=10) on the observed effect (+0.163, sd 0.070); tie-attainability risk 0.005 percent. Luna TOST at n=12: CI half-width 0.033, power above 0.999 at margin 0.10.

Pre-campaign hardening (no spend), state as of 2026-09-02:

| Item | State |
|---|---|
| Injected-latency cell with per-call draws from the replay arm (B5) | built: `--llm-injected-latency-file`, draw file from `build_injected_latency.py` |
| Per-record flush of the sim's metrics file | built |
| Prereg pinned in code: `tools/experiments/prereg.py` (instrument, task, design, analysis, prices); the runner refuses paid cells when the code diverges | built; `python tools/experiments/prereg.py` reports divergences |
| Budget-binding and power-floor checks | built (same module) |
| Analyzer: single primary, luna TOST, futility look, injected contrast, synthetic dry-run | built: `analyze_level_matrix.py --prereg amendment1` |
| Coded preflight predicates | built: `preflight_check.py <run_dir>` |
| Runner defaults on the Amendment 1 instrument (stateless, explicit, seeds 1 to 12) | done |
| Reset-interval ablation runnable (B6) | `--llm-reset-interval {2,4,8}`; a non-8 value is a recorded prereg divergence that needs `--allow-prereg-divergence` |
| Red-team round on the hardening surface | closed 2026-09-02 (91f66b6); final pass on the frozen surface 2026-09-03: GO |
| Seed-0 preflight (gate G3) | PASS 2026-09-03, rebuttal/runs/preflight_amendment1_v1, 79.70 USD, on the reset-8 instrument; to be re-run on the instrument the owner chooses |
| Token-budget compaction instrument | built and measured 2026-09-03 (rebuttal/runs/compaction_probe_120k_v1; preflight predicates PASS; bands calibrated in prereg.py); runner default |
| Local model path (Phase A) | built 2026-09-03: `--llm-provider local` runs the stateless instrument against an OpenAI-compatible Responses endpoint at zero cost; runbook docs/experiments/local_qwen_runbook.md; parity probe tools/experiments/probe_local_responses.py |

Preflight (gate G3, about 50 USD; THAW_AWS_PROFILE=bedrock, the long-lived IAM profile): `run_level_matrix.py --out-dir <dir> --family 1x --conditions all --seeds 0 --include-smoke-seed --llm-workers 1 --max-spend-usd 200 --spend-ledger <ledger> --preflight-report`, then `preflight_check.py <dir>` to re-evaluate. The run record must show `cap_hit: false` in run_status.json and all eight rows (the plan_complete predicate FAILs otherwise). Verdicts: PASS, FAIL (any predicate), or INCONCLUSIVE (no episode evidence); FAIL restarts preflight after the fix. The runner refuses a paid launch whose flags or constants diverge from the prereg unless `--allow-prereg-divergence` is given, and reserves per condition from the prereg's cost table (terra_L1 paused 4.85, replay and injected 23.60 USD, probe-observed).

Open decisions

| Decision | Options | Current |
|---|---|---|
| B2 size | n = 6, n = 4, drop | 6 |
| Luna equivalence margin | 0.10 or 0.163 primary | 0.10 |
| Workers | 1 or 2 | 1 |
| Throughput endpoint (deposits by tick) as a registered secondary | yes or no; T in 3000 to 4000 | not registered |

## Decisions recorded 2026-09-03

| Item | Decision |
|---|---|
| M1 phase-3 axes at 1x with LLMs | approved |
| M6 additional model or effort | approved and widened to an effort curve (spec below) |
| Latency-rate curve (M5 as listed) | the narrow {1, 2, 3} spec is rejected; a proper curve is wanted and needs a plan-of-record spec (below, pending owner confirmation) |
| M2 economy gradient, M4 reset extension, M7 shorter economy, M8 replay wait tool | rejected; future work |
| M3 throughput endpoint | pending; no new runs, a prereg decision only (see below) |
| Sequencing | after the seed-0 preflight, run the full roadmap on a local Qwen model served by LM Studio (Linux Strix Halo machine) to establish implementation soundness at zero provider cost, then stack the commercial models on the tables and curves of interest |

Effort curve (spec). Reasoning effort in {low, medium, high} for terra (luna if it supports the levels), both arms on terra_L1, 10 seeds per level (low shared with B1). Endpoints: survival and deposits by tick. Effort raises reasoning tokens, output cost, and per-call latency, so in the replay arm it also raises the dose per call; the paused arm isolates the capability effect and the replay arm gives the combined effect. Telemetry already in every row: reasoning_effort, reasoning tokens (trace), latency p50/p95, tokens and cost. Effort changes the cache prefix, so no cross-level sharing. Cost at terra: medium about 1.5 to 2x and high about 3x the low per-episode figures (to be measured on a 10-call probe first); on local Qwen, zero.

Latency-rate curve (spec, to confirm). The replay rate r converts wall seconds of inference into base ticks (2 is the standard). A dose-response over r in {0.5, 1, 2, 4} plus paused (r = 0) on terra_L1, 10 seeds per rate (2 shared with B1). Per-episode cost scales about inversely with r (1 Hz about 2x the 2 Hz figure, 4 Hz about 0.5x); terra_L1 replay at today's latency is about 23 USD at 2 Hz, so {0.5, 1, 4} at n = 10 is roughly 1450 USD on terra, or zero on local Qwen. All points share the 7-tool replay surface, so the curve measures latency dose without the paused-versus-replay tool-surface difference.

## Decisions recorded 2026-09-04

| Item | Decision | Reason |
|---|---|---|
| M2 economy gradient | reversed: approved as the difficulty recalibration, built as an all-lane drain gradient on level0_1x (m in {1.20, 1.28, 1.333, 1.40}, plus buffer_max 50 variants at 1.20 and 1.333; runner family econ, labels E120, E128, E133, E140, E120B50, E133B50), not the power-only lambda set listed under M2 below; design and acceptance criteria in docs/experiments/economy_gradient_calibration.md; scripted sweeps free; GPT probes capped at 400 USD on seeds 0, 201, 202 | under the compaction instrument every L1 cell at seed 0 wins on both models and both arms (docs/experiments/compaction_readout.md), and the aborted pre-#285 launch had already won terra L1 paused with 107 deposits against 44 under reset-8, so the flip is the memory window and L1 no longer discriminates for a controller with memory; the LLMs realize dispatch gaps of 22 to 41 ticks, inside the band the greedy heuristic holds on L1 (to 41.7), while route_phased (level0_1x drains times 4/3 plus thaw) was a 0/80 floor, so the target economy lies between the two |

The other owner decisions of the same date (local Qwen as the paper's primary model, the compaction instrument accepted as fixed, the instrument soundness audit) are recorded verbatim at the top of docs/experiments/campaign_plan_of_record.md; the registration is drafted as Amendment 3 of rebuttal/reset8_2hz_rerun_preregistration.md and is not in force.

## 3. Menu of additional axes

None committed. Each is sized at a publishable n on the current instrument.

M1. Phase-3 axes with LLMs at 1x (configs exist: spec_1x, nonstat_1x, scale4_1x; scripted baselines done)

| Axis | Change | Cells | n | Episodes | USD | Wall | Needs first |
|---|---|---|---|---|---|---|---|
| Specialization | 3-lane map, lanes split left and right | terra, luna x paused, replay on spec_1x; L0 cells from B2 and B3 as control | 10 | 40 | 280 | 45 h | preregistered division-of-labor endpoint; lane-assignment heuristic exists as a baseline |
| Non-stationarity | near cryo node depletes mid-episode | same on nonstat_1x | 10 | 40 | 280 | 45 h | preregistered depletion-response endpoint |
| Scale | 4 agents, economy unchanged | same on scale4_1x | 10 | 40 | about 420 | 60 h | per-agent cadence readout; larger prompts and observations |
| All three | | | | 120 | about 980 | 150 h | |

M2. Economy gradient: power drain lambda in {1.20, 1.40, 1.50} added to the 1.30 of L1; terra paused and replay, 10 seeds each; 60 episodes; about 640 USD; 65 h. Needs the free scripted K sweep per lambda first and a preregistered gradient claim.

M3. Throughput endpoint: deposits by tick T as a claim. No new runs; every summary row already carries deposits at 2000, 4000, 8000 ticks. Needs a preregistered T (3000 to 4000 is fully observed) and a gatekeeping order with survival. Makes terra_L0 an informative cell instead of a ceiling.

M4. Reset interval {2, 4, 8, 16} on both arms: terra_L1, 6 seeds per interval; 36 episodes; about 385 USD; 40 h. Needs B6 first.

M5. Replay rate {1, 2, 3} ticks per second: terra_L1 replay, 10 seeds per new rate; 20 episodes; about 330 USD; 35 h. A 1 Hz episode costs and lasts about twice a 2 Hz one.

M6. Another model or effort: terra at medium effort (about 130 USD for 20 episodes if call counts hold; more reasoning tokens raise cost and latency), or gpt-5.6-sol (5.50 and 33.00 USD per Mtok; about 550 USD for n=10 on L1). Needs a 10-call latency probe first; effort changes the cache prefix.

M7. Shorter economy: 9000-tick family with buffers halved. Halves cost per episode; a different task. Pilot of terra_L1 both arms x 3 seeds about 65 USD; full four-contrast family about 250 USD. Needs a validator branch, regenerated scripted baselines, and a new prereg.

M8. Replay wait tool: restore a capped wait to the replay arm so both arms expose 9 tools. Replay calls fall toward 1.5 to 2x paused. Validation about 35 USD. Changes the estimand; needs a new prereg.

## 4. Analyses to produce on the campaign data

| Analysis | Status | Cost |
|---|---|---|
| Confirmatory contrast, luna TOST, bounds under censoring | analyzer exists; run on B1 to B3 | 0 |
| Survival versus throughput (deposits by tick) | metrics plumbed into every row; needs the M3 decision to become a claim | 0 |
| Matched-cadence comparison, LLM versus scripted at realized gap | scripted brackets done; needs campaign gaps | 0 |
| Trajectory and reward audit | must be redone on campaign traces: taxonomy re-fit to JSON observations, new blind sample, second rater | rater time |
| Behavioral readouts (decision efficiency, division of labor, offline ticks) | tool fixed; run on campaign traces | 0 |
| Latency overlay figure | regenerate from the 2 Hz campaign | 0 |
| Causal test | B5 replaces the printed injection test | in B5 |
| Provider latency by day and model | from campaign traces; luna's day-to-day variation is a disclosed dose risk | 0 |
| Cost and token accounting | reconcile tool exists | 0 |

## 5. Not in the paper going forward

| Item | Reason |
|---|---|
| Compressed and fast families (6x, 12x, 6x_fast) and every result on them, including the phase-3 LLM confirmations | different task |
| 3 Hz replay stratum | step-cap censoring; replaced by the 2 Hz campaign |
| Frontier band at 16 to 40 Hz, paused control, latency injection, guided adapter | older instrument; replaced by the campaign and B5 |
| Archived Qwen table, RL policies | older physics and instrument |
| K x cv 888-run sweep and the 2-versus-4 factorial at old physics | superseded by the 30-seed 1x sweeps; cv and factorial not regenerated |
| Holm-of-4 family; terra_L0 as a confirmatory cell | single primary now |
| Mechanics the sim has but the experiments disable | listed in Section 1; the paper's Disabled Mechanics section must match |
