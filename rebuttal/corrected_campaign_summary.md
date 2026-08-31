# Corrected canonical-timing campaign: consolidated findings

Baseline campaign merged through [PR #268](https://github.com/jeffreykentjr/thaw-full/pull/268).
This revision adds the post-campaign censoring and infrastructure-validity
audit; the reset-8/2 Hz rerun remains pending.

This is the canonical interpretation of the corrective work prompted by
[issues #228, #229, #232, #233, and #241](#what-was-wrong). It supersedes the
historical compressed/fast phase 1–3 results for primary claims. Those older
artifacts remain useful for reproduction, but not as the authoritative evidence
about controller capability, latency tolerance, or the L0/L1 intervention.

## Executive summary

1. **The old experiment did not isolate latency cleanly.** The paused LLM arm
   serialized long actions, the heuristic recognized movement one polling
   interval late, compressed time changed the economy, the fast transform
   changed delivery throughput, and the claimed DP “roofline” used
   first-feasible witnesses rather than optimized schedules.
2. **The corrected experiment uses one coherent contract.** Canonical 1x
   physics, synchronous non-blocking dispatch, explicit measured-latency replay
   at three base ticks per wall second, exact fixed action costs, exhaustive
   max–min schedules, realized-cadence labels, matched seeds, and immutable
   attempt logs now define the primary evidence.
3. **Every tested environment is controllably solvable.** Exhaustive DP replay
   won all 30/30 primary trials on L0, L1, specialization, non-stationarity, and
   four-agent scale. There were zero DP plan-divergence exclusions in the
   corrected scripted campaigns.
4. **Latency tolerance is a curve, not a single cutoff.** The ordinary
   two-agent heuristic remained fully holdable through realized gap 55.7 on L0
   and 41.7 on L1, then crossed median survival 0.5 in brackets
   `[72.4, 102.8]` and `[56.4, 73.5]`, respectively.
5. **Latency matters for Terra on L1; L0 is censored.** The estimable Terra L1
   paused-minus-replay survival effect was +0.163 (`p_Holm=0.016`). Terra L0
   replay hit the action cap alive in all ten seeds, so its median survival is
   identified only as `[0.693, 1.000]` and its paired effect is not point-
   estimable. Luna L1 was not significant; Luna L0 is also censored and both
   Luna replay cells breach the attempt-infrastructure validity threshold.
6. **Gate scope changes the scale conclusion.** At matched
   cadence, every LLM cell was at or below the scripted heuristic. Explicit
   lane assignment moved the specialization fall bracket from `[49.2, 63.6]`
   to `[60.9, 76.4]`. Four-agent scale fell at `[49.4, 65.0]` with one
   serialized team-wide gate, but won 240/240 through per-agent K96 when each
   agent received an independent cadence budget. The old scale result mixed
   coordination load with a shared-throughput bottleneck.

## What was wrong

| Issue | Defect | Why it invalidated the old interpretation | Corrective action |
|---|---|---|---|
| [#228](https://github.com/jeffreykentjr/thaw-full/issues/228) | The paused LLM arm blocked until long actions completed. | Paused runs allowed only one agent to be in flight, while deployed and scripted controllers were non-blocking. Paused-vs-continuous mixed latency with a different concurrency regime. | Added synchronous non-blocking dispatch plus explicit advance/wait tools; retained blocking mode only for historical reproduction. |
| [#229](https://github.com/jeffreykentjr/thaw-full/issues/229) | The heuristic's movement estimate missed the simulator's `+1` visibility tick. | Every trip paid another full polling interval, depressing survival and stretching realized cadence through missed boundaries. | Corrected movement completion timing and added regressions that prevent redispatch/poll-delay recurrence. |
| [#232](https://github.com/jeffreykentjr/thaw-full/issues/232) | The 3x movement “fast” family was introduced to compensate for blocking dispatch. | Faster travel raised delivery throughput by roughly 1.6–1.9x and loosened the L1 economy; it was not a cadence-only transform. | Made canonical 1x physics authoritative and retired fast-family results from primary claims. |
| [#233](https://github.com/jeffreykentjr/thaw-full/issues/233) | 6x/12x compression rounded durations and left fixed dispatch/deposit costs unscaled. | Compressed configurations changed action ratios and stationary overhead, so they were not scaled versions of the 1x economy. | Returned primary experiments to exact base ticks and accounted for every fixed visibility/deposit tick. |
| [#241](https://github.com/jeffreykentjr/thaw-full/issues/241) | Committed schedules stopped at the first feasible plan. | A survival witness was labeled an optimum; fragile L1 schedules understated the achievable control margin and latency robustness. | Replaced primary witnesses with exhaustive max–min schedules, explicit optimality metadata, and sound objective bounds. |

Together, these defects could not be repaired by relabeling old rows. They
changed the task, controller, economy, or claimed ceiling, so the evidence had
to be regenerated.

## Corrected experimental contract

- Physics and durations are evaluated at canonical 1x base-tick resolution.
- Paused and replay LLM arms both use non-blocking action semantics.
- Paused removes inference-time advancement; replay advances the simulator by
  measured provider latency at three base ticks per wall second.
- Scripted cells are labeled by measured dispatch gaps, never nominal K alone.
- DP is a latency-free K=1 ceiling using exhaustive max–min schedules.
- Scripted stochastic cells use 30 seeds; LLM contrasts use ten matched seeds.
- The four model-by-level paused/replay comparisons are the only confirmatory
  family and use seed-paired sign-flip tests with Holm correction.
- Provider/infrastructure failures are retried and excluded; capability
  failures remain measurements.
- Raw attempts are immutable. Derived repairs identify their source trace and
  SHA-256 rather than overwriting history.
- Paid launches share an atomic USD 1,500 cap. Condition-level concurrency is
  bounded and seeds remain paired to reduce provider-time drift.

## Evidence produced

| Stratum | Planned measurements | Seeds | Full archive |
|---|---:|---:|---|
| L0/L1 scripted | 540 | 30 per cell | 1,085 objects; 1,034,169,617 bytes |
| Specialization v1 | 270 | 30 per cell | 543 objects; 454,055,440 bytes |
| Specialization v2 | 240 | 30 per cell | 483 objects; 428,910,124 bytes |
| Non-stationarity | 270 | 30 per cell | 543 objects; 544,781,449 bytes |
| Four-agent scale | 270 | 30 per cell | 543 objects; 816,018,779 bytes |
| Per-agent L0/SCALE4 diagnostic | 480 | 30 per cell | 966 objects; 1,407,336,689 bytes |
| Terra/Luna LLM | 80 | 10 paired seeds per cell | 330 objects; 256,707,986 bytes |
| **Total** | **2,150** | — | **4,493 objects; 4,941,980,084 bytes** |

The paid campaign cost USD 1,099.02 against the USD 1,500 cap, or USD 1,113.58
including setup/smoke runs. Its raw log contains 107 attempts: 80 final
measurements plus 27 excluded provider/infrastructure attempts.

## Phase 1–2 scripted results

### Solvability ceiling

- Exhaustive DP replay won 30/30 on L0 and 30/30 on L1.
- Both levels had zero round overruns at zero replay tolerance.
- The verified exhaustive minimum buffer was 17.32 on both levels.

This establishes that the corrected environments are feasible under exact,
latency-free planned control. It does not establish that DP remains optimal
when its schedule is executed late; K>1 replay would be a different estimand.

### Heuristic cadence tolerance

| Level | Last fully holdable realized gap | Median-S=0.5 fall bracket | Interpretation |
|---|---:|---:|---|
| L0 | 55.7 | `[72.4, 102.8]` | Broad margin before the survival cliff. |
| L1 | 41.7 | `[56.4, 73.5]` | The power-binding intervention reduces usable cadence margin. |

The realized gap can differ substantially from nominal K because dispatches
that occur while every agent is busy cause boundary redraws. That is observed
scheduler behavior, not measurement noise, and is why all conclusions use the
realized axis.

## Phase 3 axis results

| Axis/controller | DP result | Heuristic median-S=0.5 bracket | What it says |
|---|---:|---:|---|
| Specialization, generic v1 | 30/30 wins | `[49.2, 63.6]` | Requiring role/lane allocation reduces tolerance relative to baseline L0. |
| Specialization, lane-assignment v2 | Same environment | `[60.9, 76.4]` | Explicit assignment recovers a meaningful portion of the lost cadence margin. It is a separate controller, not rewritten v1 data. |
| Non-stationarity | 30/30 wins | `[72.4, 102.8]` | At this grid resolution, the instantiated change schedule did not move the generic heuristic's fall bracket relative to baseline L0. |
| Four-agent scale, global gate | 30/30 wins | `[49.4, 65.0]` | One serialized team-wide dispatch channel creates a substantial scale bottleneck. |
| Four-agent scale, per-agent gates | Same environment | above tested grid (`>127.6` within-agent realized gap) | SCALE4 won 240/240; independent dispatch budgets let the larger team use its parallelism. |

The specialization comparison remains evidence that explicit assignment moves
both sides of its global-gate failure bracket by about 12–13 realized ticks.
The scale diagnostic changes the broader interpretation: additional actors do
not intrinsically impose the previously reported penalty. Under a global gate
they compete for one action channel; under independent per-agent gates SCALE4
won through the entire tested grid. Global and per-agent realized gaps measure
different quantities and must not be directly subtracted.

## Paid LLM results

### Per-cell outcomes

| Model | Level | Paused median S (95% CI) | Replay median S (95% CI) | Wins paused / replay |
|---|---|---:|---:|---:|
| Luna | L0 | 0.390 `[0.363, 0.444]` | 0.430 identified despite one censor | 0/10 / 0 observed; replay P(win) `[0, 0.10]` |
| Luna | L1 | 0.302 `[0.271, 0.334]` | 0.334 `[0.292, 0.396]` | 0/10 / 0/10 |
| Terra | L0 | 1.000 deterministic | unidentified `[0.693, 1.000]` | 10/10 / 0 observed; replay P(win) `[0, 1]` |
| Terra | L1 | 0.709 `[0.657, 0.750]` | 0.532 `[0.500, 0.584]` | 0/10 / 0/10 |

With 0/10 wins, the Wilson 95% upper bound is about 0.28. The result supports
“no wins observed under this protocol,” not “the true win probability is zero.”

### Confirmatory paired contrasts

Positive values mean paused survival exceeded replay survival.

| Contrast | Pairs | Mean paired difference | Raw p | Holm p | Result |
|---|---:|---:|---:|---:|---|
| Luna L0 | 0 | — | — | 1.000 | Not estimable: one replay observation is right-censored. |
| Luna L1 | 10 | -0.044 | 0.074 | 0.223 | No detected paused benefit; replay cell fails infra-validity threshold. |
| Terra L0 | 0 | — | — | 1.000 | Not estimable: all replay observations are right-censored. |
| Terra L1 | 10 | +0.163 | 0.004 | 0.016 | Significant paused benefit. |

The safe confirmatory conclusion is narrower: measured inference-time
advancement materially harms Terra on L1. The censored L0 contrasts and the
infrastructure-invalid Luna replay cells cannot support exact confirmatory
effects. The descriptive results still show substantial controller-quality
gaps, but do not identify a universal model-independent latency penalty.

### Matched-cadence comparison

- Terra L0 paused reaches the scripted ceiling: median S=1.0 where the
  heuristic also has median S=1.0.
- Terra L0 replay achieved at least median S=0.693 before censoring, with an
  unidentified upper bound of 1.0; it is omitted from point matched-cadence
  comparisons.
- On L1, Terra paused/replay medians are 0.709/0.532 versus heuristic matched
  estimates of about 0.858/0.896.
- Luna's L0 paused/replay medians are 0.390/0.430 versus matched heuristic
  estimates of about 0.723/0.866; on L1 they are 0.302/0.334 versus about
  0.416/0.600.

Thus latency exposure is not sufficient to explain the LLM gap. Even when the
scripted controller holds at the measured cadence, the model may still lose
substantial survival through planning, prioritization, tool use, or
coordination errors.

Paused gaps are reported in `advanced_ticks` and replay gaps in `base_ticks`.
Those raw labels should not be subtracted as though they were the same unit.
The paired outcome contrast—not a cross-unit gap subtraction—is the causal
paused/replay estimand.

## Important limitations

1. **Action-budget outcomes are right-censored.** Ten Terra L0 replay runs and
   one Luna L0 replay run reached the 1,600-step budget while still alive. The
   normalized summary recovers each exact achieved tick as a lower bound, while
   the analyzer reports identification bounds and declines point contrasts
   whenever censoring prevents exact pairing.
2. **Luna replay was operationally unstable.** L0 and L1 required 23 and 20
   attempts for ten final measurements, with 57% and 50% excluded provider/
   infrastructure attempts. Both exceed the 20% cell-validity threshold.
3. **Ten LLM seeds give coarse win-rate resolution.** They support paired
   directional tests and bootstrap intervals, but not precise rare-win rates
   or broad claims about all prompts, models, or provider conditions.
4. **Only Terra and Luna were tested.** Model effects should not be generalized
   to all frontier systems.
5. **The axes are specific interventions.** “Non-stationarity did not move the
   bracket” applies to this configured change schedule and grid, not every
   non-stationary environment.
6. **DP is a ceiling under its information and planning assumptions.** Its
   perfect performance demonstrates feasibility, not realism or deployability.
7. **Interpolated matched-cadence values are descriptive.** The observed
   brackets are primary because survival curves contain cliffs and the
   interpolation segments are 13.7–17.1 ticks wide.

## What we can now claim

- The corrected canonical 1x environments are solvable under exhaustive
  latency-free control.
- L1 reduces the cadence margin available to a generic reactive controller;
  four-agent scale does so only under a serialized team-wide dispatch budget
  in the tested protocols.
- Explicit specialization improves latency tolerance on the specialization
  axis.
- Pausing inference-time advancement improves Terra survival on L1 under the
  corrected non-blocking semantics.
- The L0 effects are not point-estimable under action-cap censoring, and the
  Luna replay cells are not confirmatory-quality under the infra threshold.
- LLM failure is not reducible to latency alone; a residual controller-quality
  gap remains at matched cadence.
- Historical compressed/fast and first-feasible-roofline claims should not be
  used as primary evidence.

## What we should not claim

- That zero observed wins proves a model can never win.
- That the Terra effect applies to Luna or other models.
- That paused and replay realized-gap numbers are directly commensurable.
- That an action-budget outcome is an observed environmental death.
- That the original Terra L0 +0.302 or Luna L0 -0.023 point contrasts remain
  valid after accounting for censoring.
- That the phase-3 results cover every form of specialization,
  non-stationarity, or scale.
- That global-gate and per-agent-gate realized gaps are the same cadence axis.
- That scripted optimality implies an implementable online controller.

## Engineering lessons

- Experimental timing semantics are part of the treatment and need regression
  tests just like reward and terminal labels.
- “Same passive death time” is insufficient evidence that a transform preserves
  an economy; travel throughput and fixed per-action overhead matter.
- Feasible plans and optimized ceilings must have different names and metadata.
- Nominal scheduler settings are not the estimand when busy-agent redraws alter
  realized cadence.
- Paid experiments need atomic aggregate spend reservations, per-attempt metric
  files, bounded workers, resume-aware retries, and seed-major ordering.
- Raw logs should remain immutable. Derived normalization must be explicit,
  checksum-backed, and reproducible.
- Compact summaries belong in Git; large traces and binary metrics belong in a
  content-verified archive.

## Reproduction and provenance

Primary compact evidence:

- [Corrected phase 1–2 overview](runs/corrected_phase12_1x_v1/README.md)
- [Combined scripted/LLM report](runs/corrected_phase12_1x_v1/llm/analysis/report.md)
- [Raw and normalized LLM provenance](runs/corrected_phase12_1x_v1/llm/normalization_report.json)
- [Corrected phase 3 overview](runs/corrected_phase3_1x_v1/README.md)
- [Per-agent scale diagnostic](runs/corrected_phase3_per_agent_scale_1x_v1/README.md)

Full immutable archives:

- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_llm_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_spec_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_spec_v2_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_nonstat_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_scale4_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/phase3/corrected-phase3-per-agent-scale-1x-v1/corrected_phase3_per_agent_scale_1x_v1/`

Each compact stratum includes a manifest, summary, analysis, and checksum index.
Paths present in a checksum index but absent from Git are intentionally
archive-only.

## Change and evidence trail

| PR | Contribution |
|---|---|
| [#259](https://github.com/jeffreykentjr/thaw-full/pull/259) | Corrected paused concurrency and heuristic move completion. |
| [#260](https://github.com/jeffreykentjr/thaw-full/pull/260) | Made canonical 1x physics and exhaustive schedules authoritative. |
| [#261](https://github.com/jeffreykentjr/thaw-full/pull/261) | Added safe concurrency, metric isolation, and long-run infrastructure. |
| [#262](https://github.com/jeffreykentjr/thaw-full/pull/262) | Added authoritative 1x phase-3 axes and schedules. |
| [#263](https://github.com/jeffreykentjr/thaw-full/pull/263) | Allowed analysis across immutable split strata. |
| [#264](https://github.com/jeffreykentjr/thaw-full/pull/264) | Corrected analysis language for measured-latency replay. |
| [#265](https://github.com/jeffreykentjr/thaw-full/pull/265) | Published 540 corrected phase 1–2 scripted measurements. |
| [#266](https://github.com/jeffreykentjr/thaw-full/pull/266) | Added the specialization lane-assignment mechanism baseline. |
| [#267](https://github.com/jeffreykentjr/thaw-full/pull/267) | Published 1,050 corrected phase-3 measurements. |
| [#268](https://github.com/jeffreykentjr/thaw-full/pull/268) | Published 80 corrected paid LLM measurements and final analysis. |
