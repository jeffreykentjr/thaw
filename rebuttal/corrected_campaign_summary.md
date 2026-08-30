# Corrected canonical-timing campaign: consolidated findings

Status: complete and merged through [PR #268](https://github.com/jeffreykentjr/thaw-full/pull/268).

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
5. **Latency matters for Terra, but it is not the whole story.** Across ten
   matched seeds, paused-minus-replay survival was +0.302 on L0
   (`p_Holm=0.008`) and +0.163 on L1 (`p_Holm=0.012`). Luna's point effects ran
   in the opposite direction and were not significant. Controller quality and
   action policy therefore interact with latency; there is no universal
   model-independent “latency penalty.”
6. **Planning and coordination remain material bottlenecks.** At matched
   cadence, every LLM cell was at or below the scripted heuristic. Explicit
   lane assignment moved the specialization fall bracket from `[49.2, 63.6]`
   to `[60.9, 76.4]`, while four-agent scale reduced the generic heuristic's
   tolerance to `[49.4, 65.0]`. Better coordination recovers real margin, but
   does not eliminate the scale penalty.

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
| Terra/Luna LLM | 80 | 10 paired seeds per cell | 330 objects; 256,707,986 bytes |
| **Total** | **1,670** | — | **3,527 objects; 3,534,643,395 bytes** |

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
| Four-agent scale | 30/30 wins | `[49.4, 65.0]` | Scaling from two to four agents creates a substantial coordination/cadence penalty despite exact solvability. |

The strongest phase-3 mechanism result is the specialization comparison:
explicit lane assignment moves both sides of the failure bracket by about
12–13 realized ticks. The scale result points the same way from another angle:
additional parallel actors create coordination load that a generic reactive
policy does not absorb for free.

## Paid LLM results

### Per-cell outcomes

| Model | Level | Paused median S (95% CI) | Replay median S (95% CI) | Wins paused / replay |
|---|---|---:|---:|---:|
| Luna | L0 | 0.390 `[0.363, 0.444]` | 0.430 `[0.363, 0.471]` | 0/10 / 0/10 |
| Luna | L1 | 0.302 `[0.271, 0.334]` | 0.334 `[0.292, 0.396]` | 0/10 / 0/10 |
| Terra | L0 | 1.000 deterministic | 0.693 `[0.685, 0.705]` | 10/10 / 0/10 |
| Terra | L1 | 0.709 `[0.657, 0.750]` | 0.532 `[0.500, 0.584]` | 0/10 / 0/10 |

With 0/10 wins, the Wilson 95% upper bound is about 0.28. The result supports
“no wins observed under this protocol,” not “the true win probability is zero.”

### Confirmatory paired contrasts

Positive values mean paused survival exceeded replay survival.

| Contrast | Pairs | Mean paired difference | Raw p | Holm p | Result |
|---|---:|---:|---:|---:|---|
| Luna L0 | 10 | -0.023 | 0.504 | 0.504 | No detected paused benefit. |
| Luna L1 | 10 | -0.044 | 0.074 | 0.148 | No detected paused benefit. |
| Terra L0 | 10 | +0.302 | 0.002 | 0.008 | Significant paused benefit. |
| Terra L1 | 10 | +0.163 | 0.004 | 0.012 | Significant paused benefit. |

The safe conclusion is model-specific: measured inference-time advancement
materially harms Terra in this task, while Luna's performance is dominated by
other behavior at the tested sample size. The results reject both simplistic
extremes—“latency explains everything” and “latency never matters.”

### Matched-cadence comparison

- Terra L0 paused reaches the scripted ceiling: median S=1.0 where the
  heuristic also has median S=1.0.
- Terra L0 replay has median S=0.693 in a cadence region where the heuristic
  remains at 1.0.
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

1. **Action-budget censoring is treated pessimistically.** Ten Terra L0 replay
   runs and one Luna L0 replay run reached the 1,600-step budget while still
   alive. Their immutable RESULT_JSON rows omitted survival; the normalized
   summary recovers the exact final trace tick and counts that achieved S as a
   capability failure. This is conservative, but Terra L0's replay median and
   paired effect are partly step-cap-limited rather than natural-death
   measurements.
2. **Ten LLM seeds give coarse win-rate resolution.** They support paired
   directional tests and bootstrap intervals, but not precise rare-win rates
   or broad claims about all prompts, models, or provider conditions.
3. **Only Terra and Luna were tested.** Model effects should not be generalized
   to all frontier systems.
4. **The axes are specific interventions.** “Non-stationarity did not move the
   bracket” applies to this configured change schedule and grid, not every
   non-stationary environment.
5. **DP is a ceiling under its information and planning assumptions.** Its
   perfect performance demonstrates feasibility, not realism or deployability.
6. **Interpolated matched-cadence values are descriptive.** The observed
   brackets are primary because survival curves contain cliffs and the
   interpolation segments are 13.7–17.1 ticks wide.

## What we can now claim

- The corrected canonical 1x environments are solvable under exhaustive
  latency-free control.
- L1 and four-agent scale reduce the cadence margin available to a generic
  reactive controller.
- Explicit specialization improves latency tolerance on the specialization
  axis.
- Pausing inference-time advancement improves Terra survival on both levels
  under the corrected non-blocking semantics.
- The same benefit is not detected for Luna.
- LLM failure is not reducible to latency alone; a residual controller-quality
  gap remains at matched cadence.
- Historical compressed/fast and first-feasible-roofline claims should not be
  used as primary evidence.

## What we should not claim

- That zero observed wins proves a model can never win.
- That the Terra effect applies to Luna or other models.
- That paused and replay realized-gap numbers are directly commensurable.
- That an action-budget outcome is an observed environmental death.
- That the phase-3 results cover every form of specialization,
  non-stationarity, or scale.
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

Full immutable archives:

- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase12_llm_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_spec_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_spec_v2_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_nonstat_scripted_1x_v1/`
- `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/corrected/phase3_scale4_scripted_1x_v1/`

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
