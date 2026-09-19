# Thaw benchmark: experimental program inventory

> CORRECTED 2026-09-14. A working inventory, readable as history; its short-loop
> numbers are on an axis the paper does not use and one cell is printed twice with
> two values. The mid model's own-latency cell at charge rate 8 appears as 0.46
> over 40 episodes at gap 13 and as 0.48 elsewhere; the ledger holds 0.468 [0.446,
> 0.490] over 39 episodes at command gap 19.0, and the gap here is the runner's
> mean rather than the merged median of the dispatch log that the paper measures
> both sides on. The conclusion drawn from it, that the mid model sits at the
> baseline, is withdrawn: its interval is clear of the curve and the paper says it
> sits below. `paper/data/ledger/` is what the paper uses.

Working record of the keeper results and the holes still to fill. Numbers are
survival fraction (survival_ticks / horizon), mean over N independent LLM
rollouts. The sim is deterministic (fauna/corruption/disasters RNG disabled), so
replication is repeated policy sampling, not seed variation; seed 0 and
provider_failure/action_budget rows are excluded from all means. sd is the
population sd over rollouts; confidence intervals are a hole (see below).

## 1. Axes studied

1. **Model-class capability** (paused = unlimited think time): does the model
   reach the horizon on a given difficulty.
2. **Reasoning effort** (within a model, paused): low vs high reasoning.
3. **Inference latency** (clock-as-adversary): survival as replayed inference
   latency advances simulated time between decisions.

## 2. Instruments and controls

- Models: **terra** = openai.gpt-5.6-terra (frontier), **luna** =
  openai.gpt-5.6-luna (weak commercial) via the Mantle gateway; **Nemotron** =
  nvidia.nemotron-super-3-120b (open weights) via native Bedrock Converse.
- Controller instrument: 120k-token stateless "compaction" conversation,
  reasoning effort low by default; one tool call per turn commands one agent.
- Binary: content-addressed `thaw-sim-d39c71f491bf` for the env and latency work.
- Scripted references: **dp_replay** (an exhaustive-DP schedule replayed in the
  real sim = the solvability witness and the roofline) and a greedy heuristic in
  two variants that must always be named: the runner-default **reactive**
  heuristic (re-targets the most critical lane at every gate boundary) and the
  **commit-window** variant heuristic_cw (does not re-dispatch an agent with
  in-flight work). The heuristic defines the "holdable" dispatch gap (largest
  realized gap with median survival >= 0.9); a holdable is a property of the
  variant AND the gate jitter (cv 0 = fixed cadence, cv 0.5 = the runner's
  default jitter), so every scripted-cadence statement below names both. The
  regenerated reference batch rebuttal/runs/behavior_heuristic_ref_v1 (local
  build of the archived binary's source, validated field for field against
  archived Linux rows) holds both variants and dp_replay at cv 0 on every keeper
  config; see docs/experiments/behavior_characterization.md section 6.

## 3. Conditions and certification ledger

| condition | knob | horizon | feasibility (do-nothing loss) | soundness witness | heuristic holdable |
|---|---|---|---|---|---|
| E133B50 | economy: drains x1.333, buffer_max 50 | 18000 | FEASIBLE (~3963, 0.22H) | exhaustive DP + dp_replay K=1 | gap ~35 at cv 0.5 (reactive, K=4 to 16 win 30/30); at cv 0 K=8 and K=16 lose (13081, 16023) |
| E160S130B50 | economy: supply-scaled | 18000 | FEASIBLE | exhaustive DP + dp_replay K=1 | gap ~29 |
| THAW | non-stationary drain ramp (+ zone-5/6 unlock) | 18000 | FEASIBLE (3963, 0.22H) | exhaustive DP; dp_replay K=1 gate 0-overrun; roofline to gap ~40 | K=8 at cv 0.5 (reactive); at cv 0 the reactive heuristic loses K=8 (11768) and K=16 |
| FLOODR3 | recurring route-3 flood + z0->z5->z3 bypass detour (dur 2200) | 18000 | FEASIBLE (4011, 0.22H) | commit-window heuristic wins K=1 & K=2, loses K=4; reactive loses K=1 (no DP: mid-transit-freeze gap) | K<=2 |
| LATSTRESS | short service loop (holdable ~8.8), non-bankable buffers, tick_compression 3 | 3500 | FEASIBLE (949, 0.27H) | exhaustive DP optimum (dp_min 17.65); dp_replay K=1 gate 0-overrun at STRICT tolerance | gap ~8.8 |

## 4. Results (keepers)

### 4a. Capability matrix (paused survival, low effort)

| condition | dp_replay (K=1) | heuristic_cw (K=1) | reactive heuristic (K=1) | terra | luna | Nemotron (archived harness) | Nemotron (fixed harness, 2026-09-10) |
|---|---|---|---|---|---|---|---|
| E133B50 | 1.00 | 1.00 | 0.76 | 1.00 (n8) | 0.89 (n4) | 0.38 (n9) | 0.36 (n9) |
| E160S130B50 | 1.00 | 1.00 | 0.72 | 0.97 (n7) | 0.75 (n10) | 0.27 (n8) | 0.26 (n9) |
| THAW | 1.00 | 1.00 | 0.66 | 0.99 (n7) | 0.79 (n4) | 0.36 (n5) | 0.40 (n5) |
| FLOODR3 | no DP (mid-transit freeze) | 1.00 (integrity 1.07 at horizon, power offline from t=16404) | 0.69 | 0.94 (n4) | 0.63 (n3) | 0.41 (n4) | 0.32 (n5) |
| LATSTRESS (paused) | 1.00 | 1.00 | 1.00 (integrity 7.6 at horizon) | 1.00 (n5) | 1.00 (n10) | 0.79 (n6) | 0.72 (n6) |

The solvability witness is **dp_replay at K=1** (the certified schedule replayed
in the sim): it reaches the horizon with integrity 100 on every DP-certified
condition, so the LLM shortfalls below it are capability gaps on a solvable
task. The scripted heuristic is a reactive baseline, not a witness, and the
earlier "heuristic (K=1) = 1.00" column was the commit-window variant: the
runner-default reactive heuristic loses at K=1 on the four harder 18000-tick
configs by a one-slot power treadmill after the near cryo node depletes, and
the commit-window K=1 wins rest on a re-dispatch timing difference (every 20
ticks versus 16) that keeps a single deterministic trajectory off that
depletion knife edge (docs/experiments/instrument_soundness_2026_09.md check F;
behavior_characterization.md section 5.1). K=1 is one trajectory that flips
on a one-tick timing change and is excluded from the reference curves for
that reason; the FLOODR3 commit-window win finishes with integrity 1.07.
Ordering among the LLMs is uniform: **terra >> luna >> Nemotron** on every
condition. Nemotron's archived paused cells were affected by a harness defect (every
Converse compaction summary failed, so the model lost its plan at each
compaction; docs/experiments/harness_fixes_2026_09_10.md). They were re-run on
the fixed harness at the same cell sizes (batches nemofix-*, rightmost
column): no cell moves by more than 0.09 and the directions are mixed, so
the defect did not corrupt the ordering or the deficits; the fixed-harness
column is the one to quote from now on, and the behavior reading confirms
that Nemotron's losses are decided before its first compaction
(behavior_characterization.md section 6.5).
terra
saturates the economy and the paused environment ceilings; luna is interior on
the economy and environment conditions; Nemotron is low across the board.
terra economy paused is now re-baselined on the archived binary d39c71
(E133B50 1.00 at n=8, E160S130B50 0.97 at n=7); the earlier n<=2 older-binary
anchor is retired, closing the cross-binary hole. The loose-economy LATSTRESS is
easy paused for all three by design (it is a pure latency probe).

### 4b. Reasoning effort (low vs high, paused, on each model's interior condition)

| model / condition | low | high | effect |
|---|---|---|---|
| terra / FLOODR3 | 0.94 (n4) | 0.94 (n4) | flat (at ceiling) |
| luna / E160S130B50 | 0.75 (n10) | 1.00 (n6) | +0.25 |
| Nemotron / E133B50 (archived harness) | 0.38 (n9) | 0.53 (n7) | +0.15 |
| Nemotron / E133B50 (fixed harness) | 0.36 (n9) | 0.54 (n7) | +0.18 |

Reasoning effort helps models with headroom, monotonically, and is flat once
near the ceiling. The Nemotron contrast survives the compaction-summary fix
(the archived high-effort units lost their plan at every compaction; the fixed
harness keeps it and the effect is unchanged). (This corrects an earlier single-rollout claim that high
effort hurt the open model.)

### 4c. Latency dose-response (LATSTRESS), survival vs realized dispatch gap

The cadence a controller actually experiences is the **realized dispatch gap**
(median sim ticks advanced per decision). Axis note: the "realized gap" column
below is the median per-turn latency advance over ALL decision turns (observes
included, trace field latency_advanced_ticks); the dispatch-to-dispatch gap is
larger for observe-heavy controllers (8 Hz: terra 13, luna 19, Nemotron 31.5;
16 Hz: terra 24, luna 27, Nemotron 45; behavior_v1 feature
realized_gap_median_trace). The claims below hold on either axis (luna at
heuristic@19 = 0.49 versus its 0.46; Nemotron at heuristic@31.5 = 0.37 versus
its 0.31), but any matched-gap statement must name the axis. The reference
heuristic here is the reactive variant at cv 0 (fixed cadence), where the
LATSTRESS holdable is ~8.8; on the 18000-tick configs the heuristic's realized
gap at K=8 is already 34 to 46 because nothing is dispatched while both agents
are mid-action, so the 8 Hz LLM cells on those configs (realized gap 25 to 27)
have no gap-matched scripted point and are compared at nominal K only. At a fixed replay rate this gap is
MODEL-DEPENDENT -- slower inference = larger gap -- so the comparison is at
MATCHED realized gap: each LLM cell against the greedy heuristic gated to the
SAME imposed tick gap (K, cv=0 = a fixed cadence; the heuristic is deterministic
so this is exact). Reference heuristic curve (survival vs imposed gap): gap 1 ->
1.00, 7 -> 1.00, 13 -> 0.52, 22 -> 0.47, 24 -> 0.46, 32 -> 0.37; the cliff sits at
the certified holdable (~8.8).

| model | rate | realized gap | LLM survival | heuristic @ gap |
|---|---|---|---|---|
| terra | paused | ~1 | 1.00 (n5) | 1.00 |
| terra | 4 Hz | 7 | 1.00 (n5) | 1.00 |
| terra | 8 Hz | 13 | 0.77 (n10) | 0.52 |
| terra | 16 Hz | 23.5 | 0.41 (n10) | 0.46 |
| luna | 8 Hz | 13 | 0.46 (n40) | 0.52 |
| luna | 16 Hz | 23 | 0.37 (n40) | 0.47 |
| Nemotron | 8 Hz | 22 | 0.31 (n35) | 0.47 |
| Nemotron | 16 Hz | 32 | 0.29 (n35) | 0.37 |

Keeper claims: (1) latency is fatal exactly where the realized gap crosses the
certified holdable (~8.8): heuristic and LLMs alike hold below it and fall above.
(2) At MATCHED cadence, terra EXCEEDS the scripted baseline under moderate latency
(0.77 vs 0.52 at gap 13) and falls modestly but SIGNIFICANTLY below it under heavy latency (0.41 [boot
95% 0.40,0.43] vs 0.46 at gap ~24 -- a real deficit, not a match); luna sits AT the baseline (0.48 [0.43,0.53] straddles 0.52 at gap 13); Nemotron
falls BELOW it even at its own heavier cadence (0.31 [0.30,0.32] vs 0.47 at gap
22). All CI-separations are percentile-bootstrap 95% (rebuttal/runs/stats_v1/). So a frontier model
degrades like/better than a competent scripted controller under the clock, the
weaker models worse. (3) Model ordering at MATCHED gap 13: terra 0.77 > luna 0.48
(Nemotron does not reach gap 13 -- it is slower). Nominal-Hz comparisons across
models are confounded by inference speed: Nemotron's "8 Hz" is a heavier dose
(gap 22) than terra/luna's (gap 13); always compare at matched realized gap.
Stats: win-rate = Wilson 95%; interior means = percentile-bootstrap 95% (the
scripted/DP baseline is deterministic, so LLM-vs-baseline are one-sample tests
against an exact constant); full per-cell table in rebuttal/runs/stats_v1/. Scope:
this holds in the fast-tempo / tight-control-loop regime. On the slow THAW
condition (holdable ~35) latency bites only WEAKLY and GRADUALLY, and this is now
powered (terra THAW paused n=7, 8Hz n=8, 16Hz n=10): 0.99 paused -> 0.94 @8Hz
(realized gap ~16; the paused-vs-8Hz drop is 0.05 with a 90% bootstrap CI
[-0.01,0.11] -- a small effect, NOT a certified equivalence, and NOT the clean
null the earlier n=3 pass reported) -> 0.75 @16Hz (gap ~32, near the holdable;
drop 0.24, CI [0.19,0.29], a clear degradation). Same model, same clock: on
LATSTRESS (holdable ~9) terra COLLAPSES (0.41 @ gap ~23) where on THAW it only
sags (0.75). The latency effect is graded by how far the realized gap sits ABOVE
the certified holdable, exactly as the mechanism predicts -- not a binary
bites/doesn't-bite.

### 4d. Exogenous injected-latency dose-response (LATSTRESS, terra). IDENTIFIED.

The SS4c replay curve is observational: the realized gap is the rollout's OWN
realtime inference latency times the rate (endogenous x-axis), and the
paused->replay step also drops the clock tools (bundled tool/prompt change). The
injected arm removes both. Each turn draws an EXOGENOUS latency from a fixed,
content-addressed pool (terra's own 8 Hz per-call latencies, n=1321, p50 1477 ms,
seeded by the episode seed) and the clock tools are dropped at EVERY dose -- so
the dose is assigned, not self-measured, and the tool change is held constant
across the curve. Pre-registered (rebuttal/latstress_injected_latency_prereg.md)
before these data existed. Binary d39c71.

terra dose-response (terra's own pool):

| exogenous gap | replay rate | terra survival | n | observational SS4c |
|---|---|---|---|---|
| ~2.9 | 2 Hz | 1.00 | 2 | (tool-control anchor) |
| ~5.9 | 4 Hz | 1.00 | 5 | 1.00 @ gap 7 |
| ~11.7 | 8 Hz | 0.77 | 10 | 0.77 @ gap 13 |
| ~23.5 | 16 Hz | 0.41 | 10 | 0.41 @ gap 23.5 |

Cross-model at MATCHED exogenous gap (each model injected with its own pool, so a
given rate lands each model at its own gap; compared at matched realized gap):

| model | gap ~5-6 | gap ~11 | gap ~22-24 |
|---|---|---|---|
| terra | 1.00 (n5) | 0.77 (n10) | 0.41 (n10) |
| luna | 1.00 (n5) | 0.49 (n10) | 0.38 (n10) |
| Nemotron | 0.52 (n7) | 0.39 (n10) | 0.32 (n10) |

Keeper claims: (1) the collapse REPRODUCES on the identified axis (terra 0.77 /
0.41 at gaps 11.7 / 23.5, vs the observational 0.77 / 0.41) -- the latency effect
is causal, not an artifact of the endogenous x-axis or the dropped clock tools.
(2) The tool-confound control (H3): at the near-zero exogenous dose (gap ~2.9) WITH
the clock tools already dropped, terra still survives 1.00 -- dropping the tools
alone, without latency, does not cause the collapse. (3) The cliff sits at the
certified holdable (~8.8): survival is 1.00 below it (gaps 2.9, 5.9) and falls
above it (11.7, 23.5), matching the heuristic/DP prediction fixed before any LLM
ran. (4) CAPABILITY ORDERING holds on the identified axis at matched gap: at gap
~11 terra 0.77 >> luna 0.49 > Nemotron 0.39, all at N=10 -- a stronger model
resists exogenous latency better, and Nemotron is already interior even at gap ~5
(0.52) where terra/luna still saturate. (The Nemotron injected cells inherit the
4a Converse compaction-summary caveat -- the terra>>luna>Nemotron ORDERING is
robust to it, but Nemotron's exact injected levels are not and are being re-run.)
The terra-vs-luna result -- the clean within-provider contrast -- is the flagship
latency result, powered and causal.

Held-out falsification (H4): latshort_1x is a second short-loop config certified
to a LOWER holdable (6 vs LATSTRESS's 9; same gold-standard cert -- FEASIBLE,
exhaustive DP verified_min 12.3, dp_replay K=1 gate 0-overrun strict). Result, at
MATCHED realized dispatch gap (terra, replay arm):

| realized gap | latshort (holdable 6) | LATSTRESS (holdable 9) |
|---|---|---|
| ~1 (paused) | 1.00 (n3) | 1.00 |
| ~7 | 1.00 (n3) | 1.00 (n5) |
| ~10 | 1.00 (n5) | -- |
| ~13 | 0.62 (n5) | 0.77 (n10) |
| ~23 | -- | 0.41 (n10) |

PARTIAL confirmation, reported honestly. The DIRECTION holds: at matched realized
gap ~13 the lower-holdable config is harder (0.62 vs 0.77), so config difficulty
tracks the certificate as predicted -- this is NOT condition-shopping. But the
sharp "cliff at the holdable (6)" does NOT hold for the LLM: terra still survives
gap ~10 at 1.00, above the scripted holdable. Read honestly, the greedy-heuristic
holdable is a CONSERVATIVE LOWER BOUND on the LLM's cliff (the LLM is more
latency-robust than the greedy controller); it predicts the ORDERING across
configs, not the LLM's exact cliff location.

## 4e. Behavior characterization

A complete qualitative reading of every keeper-era LLM episode plus a
feature back-fill and a pre-registered rubric is recorded in
docs/experiments/behavior_characterization.md (evidence under
rebuttal/analysis/behavior_v1/). Headline mechanisms: the GPT models lose the
paused economy and environment cells by power-lane supply after the near
cryo node depletes (terra re-crews the second agent, luna does not); under the
LATSTRESS clock the loss is dispatch arithmetic for every controller, terra
beats the reactive heuristic at gap 13 by dividing the agents and recovering
outages rather than by batching, and the four-slot heuristic out-delivers
terra at gap 24; batching carries the capability ordering; energy discipline,
the terminal coast and node over-harvest are behaviors the rubric missed.

## 5. Holes to fill

Powering:
- **Interior latency now powered**: luna/Nemotron LATSTRESS 8/16 Hz at N=40 / N=35
  (luna 0.46 / 0.37, Nemotron 0.31 / 0.29). Remaining thin cells: Nemotron paused
  LATSTRESS n=6 (cost-limited); a few economy/env Nemotron/luna cells n=3-8.
- **terra economy re-baseline: DONE** on the archived binary d39c71 (E133B50 1.00
  n=8, E160 0.97 n=7); the older-binary anchor is retired. (E200S200 saturation
  anchor still single-binary; low priority.)
- **Confidence intervals: DONE** for the keeper cells (Wilson win-rate +
  percentile-bootstrap mean, rebuttal/runs/stats_v1/); extend to the new injected
  and economy cells.
- **Injected dose-response, held-out config, and THAW slow-condition: DONE**
  (4c/4d). Injected N=10 matched-gap cross-model panel. Held-out latshort_1x
  cliff-move: PARTIAL (direction confirmed at matched gap ~13, but the LLM's cliff
  sits above the scripted holdable -- the heuristic holdable is a conservative
  lower bound). THAW powered to a graded WEAK effect (paused-vs-8Hz not certified
  equivalent at 0.05 but small; 16Hz a clear 0.24 drop) -- corrects the earlier
  clean-null claim.

Confounds / controls:
- **Cross-provider comparability**: terra/luna go through Mantle, Nemotron through
  Converse; effort=low is reasoning-graded on Mantle but reasoning-OFF on
  Converse. Cross-model (terra vs Nemotron) comparisons are suggestive; the
  within-provider contrasts (terra-vs-luna, paused-vs-latency at fixed config) are
  clean. Needs stating, or a matched control.
- **Latency-arm tool confound: ADDRESSED** by the exogenous injected arm (4d): it
  drops the clock tools at every dose and the near-zero-dose anchor (gap ~2.9)
  still survives 1.00, so latency is isolated from the tool change. The
  observational replay curve keeps the caveat; the injected curve is the
  identified result. Endogenous-x-axis confound also removed (dose assigned from a
  fixed pool, not self-measured).
- **Determinism: WITNESSED** (docs/experiments/determinism_witness.md): the sim is
  a bit-identical, seed-invariant pure function for a fixed policy, so all
  LLM-cell variance is policy sampling and the scripted/DP baselines are exact
  constants.

Scope / coverage:
- **Latency curve**: 4 points (2 Hz omitted -- 2/4 Hz both survive). More
  intermediate realized-gap points would smooth the dose-response.
- **Effort**: one interior condition per model, one low-vs-high contrast (terra
  only on FLOODR3). effort x latency is deliberately out of scope.
- **FLOODR3 is paused-only**: its latency effect is within noise; keep it as a
  paused-capability ceiling, not a latency condition.
