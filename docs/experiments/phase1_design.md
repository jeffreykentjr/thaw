# Phase 1 experiment design: Level 0/1 x cadence survival campaign

> Historical-evidence notice (2026-08-29): this document describes the legacy
> compressed/fast campaign. Its paused LLM arm serialized long actions (#228),
> its heuristic move polling was one tick early (#229), compressed action
> overhead changed the economy (#233), the fast transform changed travel
> throughput (#232), and DP schedules were first-feasible witnesses rather than
> optima (#241). Do not use its numeric results as corrected primary evidence;
> see timing_correction.md and the authoritative 1x reruns.

> Pricing notice (2026-09-02): the costs and the pricing basis in this
> preregistration (2.50 / 10.00 USD per Mtok for both models, reset-2
> estimates) are the historical flat model. Current per-model list prices,
> cache-aware billing, and per-episode costs are in
> docs/experiments/cost_floor_readout.md and docs/experiments/doe_inventory.md.

Status: declared 2026-08-27. Governs the first experiment phase of the plan of
record (paper/docs/iclr_revision_plan.md, Sections 5-6, milestone 5.7).
This document is the preregistration artifact: the constants in Section 4 are
frozen before main-run data collection. Values marked TBD carry the derivation
rule that fixes them during the pilots; once fixed they are committed here
before the main run starts.

Scope of the phase: build a sound scaled-down Level 0, pass gate G0, then run
the Level 0/1 x cadence matrix across four controllers and produce the first
survival-vs-difficulty curve (survival-gradient metric, plan 5.2).

## 1. Objective

One claim shape: holding environmental pressure fixed at a level, sweep
decision cadence; report survival curves per controller. Target ordering
(plan 6.1, aspirational): all survive at L0/full cadence, LLMs fall first as
cadence tightens (latency-budget channel), the heuristic falls on the economy
(survival-economy channel). Phase-1 scope note: the DP roofline is measured
only latency-free (K=1) and serves as the ceiling and the solvability
witness; whether optimal play itself falls under latency ("DP falls last") is
NOT measured in phase 1 and is deferred to the K-aware-DP work (#207). So LLM
failures read as capability results, not a broken benchmark, but the "DP
falls last" leg of the ordering is untested for the DP arm here. See
Section 2.1.

## 2. Design of experiments

### 2.1 Factors and cells

- F1 controller (4): heuristic, dp_replay, llm-terra, llm-luna. Two strata:
  scripted (heuristic, dp_replay) and LLM (terra, luna via the Mantle
  gateway; no other models in phase 1).
- F2 environment level (2):
  - L0: constant non-escalating drain, holdable. Derived from route_phased
    with thaw zeroed (thaw_rate = 0, acceleration = 0) and the compression
    transform applied. Zeroing thaw removes the drain multiplier ramp, comm
    interference, terrain transitions, and the thaw-gated zone 5/6 resource
    nodes (5 of 8 nodes remain; re-certified in P2).
  - L1: same config with the power-lane drain_rate scaled by lambda_1 > 1
    (asymmetric, power-binding). Single scalar change; every other field
    identical to L0.
- F3 cadence (3 arms per stratum; operationalized per stratum, bridged by
  realized gap):
  - Scripted: dispatch gap K in {1, 8, 24, 48} ticks via LatencyGate, fixed
    jitter cv. K = 0 is excluded (identical to K = 1 by construction; a K = 0
    cell is deterministic-degenerate, the #191 failure).
  - LLM: {paused, RT-low, RT-high}. Paused = --synchronous --no-realtime
    (latency-free control). RT arms are continuous realtime at tick rates f1
    and f2, chosen in P1 so the realized gap (ticks per decision =
    tick_rate x measured inference latency) lands near K1 and K2.
  - All cross-stratum comparisons are made at matched REALIZED gap, labeled
    from instrumentation, never from nominal settings (#184).

DP roofline = the LATENCY-FREE optimum (resolved 2026-08-28). The DP schedule
is planned assuming per-tick dispatch; throttling it under a K > 1 gate
overruns rounds and starves the base, which measures the plan's
dispatch-inefficiency, not optimal play under latency. A genuinely
latency-aware planner is out of phase-1 scope (and risks an optimistic
feasibility error, which the soundness principle forbids). So dp_replay is
measured only at K = 1 (its native cadence) and shown as the flat ceiling; it
is NOT a point on the latency axis. This is the sanctioned "carry the K = 1
witness across K, labeled" resolution. It does NOT claim optimal play is
latency-insensitive -- DP-under-latency is unmeasured/deferred (#207), and no
K > 1 DP data is asserted. The only K > 1 DP evidence that existed (throttled
replay of the K=1 plan) showed failure from round overruns; that is set aside
as measuring the plan's dispatch-inefficiency, not optimal play, which is a
modeling choice, not a measurement of latency-insensitivity. The heuristic
carries the full K sweep (its greedy policy re-plans every dispatch and
degrades gracefully). Consequences for the analysis: the roofline is excluded
from the latency-axis fall points, and the L1 ordering claim is evaluated at
each controller's latency-free arm (matched cadence), never by pooling the
K=1 roofline against the cadence-swept heuristic.

Cells (resolved): scripted stratum = heuristic across the full K grid
(2 levels x 4 K = 8) + dp_replay at K = 1 on each level (2) = 10; LLM stratum =
2 models x 2 levels x 3 arms = 12; total 22. No cross-stratum cross (K is
meaningless for a provider-latency LLM; tick_rate is meaningless for an
instant scripted policy).

### 2.2 Replication and seeds

- Scripted stratum: seeds 1-30 per cell. Across-seed variance comes from
  harvest_noise and gate jitter. A cell where all episodes reach S = 1 is
  reported as a point value, flagged deterministic, no interval (#190).
- LLM stratum: seeds 1-10 per cell. Provider nondeterminism pools with seed
  variance; the estimand is the marginal outcome distribution.
- Seeds 1-10 are the common comparison subset and are identical across every
  cell and arm, including paused vs realtime (#192: same seed sets, same
  configs, same tick handling; arms differ only in the cadence mechanism).
- Seed 0 is smoke and selection only. It never enters any estimand
  denominator.
- LLM episodes are executed interleaved across cells so provider-side drift
  is not confounded with cell.

### 2.3 Estimands and analysis

Primary, per cell: the distribution of survival fraction
S = survival_ticks / max_ticks in (0, 1], with the point mass at S = 1
(horizon reached; right-censored win) reported explicitly. Presentation:
within-cell Kaplan-Meier survival curves over ticks. Summaries: median S and
P(S = 1). Intervals: percentile bootstrap over seeds (B = 10000) for median
S; Wilson for P(S = 1) in stochastic cells only; deterministic cells flagged
without intervals.

Secondary:
1. Fall point per controller x level: the realized-gap value at which median
   S first drops below 0.5, reported as a bracket between adjacent grid
   points (the discrete grid does not support a point estimate).
2. Latency cost per model x level: seed-paired difference in S, paused minus
   RT-high.
3. Ordering claim (descriptive, the headline figure): DP >= heuristic >= LLMs
   at L1.

Exclusions: episodes labeled provider_failure, infrastructure_failure, or
wall timeout are excluded and rerun on the same seed, at most 2 retries, all
retries logged. Capability failures (malformed tool calls, wasted calls,
deaths) are never excluded or retried; they are the measurement. A cell with
more than 20 percent unrecoverable infra exclusions is invalid and rerun
after the infra fix. Any dp_replay plan_divergence invalidates that episode
as an implementation fault and suspends the roofline claim until resolved
(#197 hard gate).

Multiplicity: estimation-first. Exactly 4 confirmatory contrasts (paused vs
RT-high, per model x level), Holm-adjusted. Everything else is labeled
exploratory.

## 3. Pilots and gate G0

- P1 latency calibration (DONE 2026-08-28, docs/experiments/p1_calibration.md):
  in-situ paused-episode calls per model; median latency ~4-6 s (not the 2.1 s
  assumed); fixed reset-interval 2, realtime tick rates 2/4 Hz, scripted K grid
  {1,8,24,48}; realized-cadence instrumentation verified. Key finding: ~275
  economy-bound calls/episode (compression-independent), so episodes are
  heavier than the ~50-call target (G0 check 5 revised).
- P2 level placement: run the static analyzer and the DP over the candidate
  L0/L1 configs in BOTH compression families (6x and 12x). Acceptance: L0
  analyzer verdict feasible and a DP constructive certificate at every K in
  the grid; L1 has a DP certificate at K = 1 but is tight, measured by DP
  margin (dp_min close to 0) since the DP binds before the analyzer and is
  the witness (rule amended 2026-08-27; see Section 4). Passive-death check:
  a no-op run dies by <= 0.30 x max_ticks at both levels (Trap A guard, relaxed from 0.25; see Section 4).
  P2 selects the lambda_1 value and recommends the compression family.
  Status: the config-placement portion of P2 ran on 2026-08-27 (Section 4);
  the K-grid DP certificates remain for the full P2 once K1/K2 exist.
- P3 smoke: seed 0, all 22 cells, one episode each, in the recommended
  family. Check outcome labels, realized cadence, wall clock, divergence.

Gate G0 (all quantitative; no main-run data before all pass):
1. dp_replay reaches S = 1 with plan_divergence = 0 in every seed-0 scripted
   cell.
2. Passive no-op death at <= 0.30 x max_ticks at both levels (relaxed from 0.25; Section 4).
3. Heuristic seed-0 S = 1 at L0, K = 1.
4. Median realized gap within 20 percent of nominal in every SCRIPTED seed-0
   cell (the LLM realized gap is not nominal-anchored -- it is set by measured
   latency -- so it is only labeled, not tolerance-checked, on the LLM arms).
5. Projected campaign cost <= the spend cap, and a paused LLM episode
   completes within the (revised) per-episode wall cap. REVISED after P1
   (2026-08-28): the original "<= 6 min / <= 150 calls" target was
   aspirational and is not achievable -- the base economy needs ~275
   servicing actions per episode (set by total drain to service; INDEPENDENT
   of tick compression, so the scale-down does not reduce it), and measured
   inference latency is ~4-6 s, so a latency-free (paused) episode runs
   ~20-25 min. This is not "insane" (the concern the gate guards against: not
   ~1000 calls), it is heavier than hoped. The campaign stays feasible: cost
   ~$3 per paused episode at reset-interval 2 (well under the spend cap), and
   wall is managed by running conditions concurrently and staging by seed.
   The wall cap is raised to 30 min per episode (Section 4). The gate now
   reads: paused episode <= 30 min, projected cost <= spend cap.
6. Terminal outcome labels verified correct on seed-0 transcripts (win /
   loss / infra separation, #181 semantics).

G0 also finalizes the compression family: prefer 6x unless 12x passes every
check with comparable DP margin, in which case 12x wins on cost and wall
clock. (P2 evidence already points at 6x: 12x is witness-blocked on replay
timing fidelity, Section 4.)

## 4. Preregistered constants

Frozen now:

| constant | value |
|---|---|
| controllers | heuristic, dp_replay, openai.gpt-5.6-terra, openai.gpt-5.6-luna |
| levels | L0, L1 (power-lane lambda scale only) |
| cadence arms per stratum | 3 (scripted K grid; LLM paused + 2 RT rates) |
| scripted K grid | {1, 8, 24, 48} (fixed P1: spans the LLM realtime realized gaps ~25-50; K=1 is the latency-free arm) |
| jitter cv (scripted) | 0.5 |
| seeds, scripted | 1-30 per cell |
| seeds, LLM | 1-10 per cell |
| common comparison subset | seeds 1-10, identical across all cells and arms |
| smoke seed | 0, never in estimand denominators |
| retry policy | infra-labeled only, max 2, same seed, logged |
| cell-invalid threshold | > 20 percent unrecoverable infra exclusions |
| realized-gap tolerance | median within 20 percent of nominal, else relabel |
| fall-point threshold | median S < 0.5, bracket between grid points |
| confirmatory contrasts | 4: paused vs RT-high per model x level, Holm |
| bootstrap | percentile, B = 10000, resample seeds |
| Wilson intervals | stochastic cells only; deterministic cells flagged, none |
| LLM decoding | reasoning effort low, max_output_tokens 256, reset interval 2 (P1: lowered from 8, see below) |
| pricing basis | 2.50 / 10.00 USD per Mtok in/out |
| spend cap | 3 x point estimate, hard-gated by the runner (est. 540 USD) |
| wall cap per LLM episode | 30 minutes (P1: raised from 6; ~275 economy-bound calls x ~5 s latency) |
| AWS profile / region | THAW_AWS_PROFILE / THAW_AWS_REGION env (machine-specific SSO profile not committed) |

Fixed by pilot P2 (run 2026-08-27; artifacts: episodes/level*.toml,
episodes/schedules/, generator tools/levels/level_configs.py):

| constant | value | evidence |
|---|---|---|
| L0 drain relaxation | LEVEL0_DRAIN_RELAX = 0.80 | the naive _Nx compression (drain x N, geometry fixed) makes the level far tighter than the base for a per-tick-serial controller: the greedy heuristic dies at ~0.73 of the horizon at BOTH 2x and 6x (a steady-state deficit, not startup), so L0 is not "comfortably holdable" (6.2). Relaxing all three drains by 0.80 after compression makes the heuristic win L0 at K=1 across seeds with dp_min ~15 of DP slack, while a passive agent still dies at 0.27 (a genuine test). This is the drain re-tune 5.3 anticipates. |
| L0 drain vector | relaxed compressed base | analyzer feasible both families; passive death 801/3000 (0.267 x horizon), inside the relaxed <=0.30 Trap-A bound (see below) |
| lambda_1 (L1 power scale) | 1.30 | re-derived on the relaxed base. Escalates the relaxed power-lane drain; drops the greedy heuristic to ~0.84 survival on L1 while the DP roofline still wins (real-sim replay witness), giving the intended spread. Prior 1.1 was for the pre-relax base. DP-feasibility certified by the replay witness, not the dp_min number. |
| L0 DP slack | dp_min 14.65 (6x), 14.85 (12x) | fresh DP solve on the relaxed L0; comfortable (was 6.04/5.40 pre-relax) |
| L1 DP slack | dp_min 0.16 (6x), 0.31 (12x) | seed-from-L0 solve; tight, as an escalation should be; replay witness wins |
| m0 (L0 slack floor) | 0.10 | the analyzer's own feasible/marginal threshold; a separate constant is redundant (verdict feasible implies slack >= 0.10) |
| passive-death (Trap A) bound | <= 0.30 x max_ticks (relaxed from 0.25) | the greedy heuristic's efficiency floor and the fixed route geometry make L0 comfortably holdable only when passive death sits at ~0.27; 0.25 and holdability are incompatible under drain-only tuning. 0.27 still clearly "dies well before horizon" -- a genuine test, not a no-op. |
| DP roofline cadence | K = 1 only (latency-free ceiling) | see Section 2.1; dp_replay is not throttled (throttling a per-tick-dispatch plan measures its inefficiency, not latency response, and risks an optimistic feasibility error). |
| replay overrun tolerance | 3 x agent_count = 6 ticks | dp_replay --overrun-tolerance-ticks; per-action serialization lag is fixed while compressed rounds shrink. Default stays 0; the raw max overrun is always reported. |
| compression family | 6x (selected) | 6x replay witnesses clean at tolerance 6 (L0 and L1 win, 0 overruns beyond tolerance). 12x is DP-feasible and holdable (heuristic wins L0_12x) but WITNESS-BLOCKED: replay overruns 21-30 ticks against ~40-tick rounds. 12x configs stay committed; it re-enters only if replay timing fidelity is fixed. |

Fixed by pilot P1 (run 2026-08-28; artifacts: docs/experiments/p1_calibration.md,
scratch step logs):

| constant | value | evidence |
|---|---|---|
| inference latency | median ~4-6 s, p90 ~8-10 s (Terra/Luna, low effort, 256 out) | in-situ paused-episode step logs; higher than the 2.1 s the draft assumed |
| f1, f2 (LLM tick rates) | 2.0, 4.0 Hz | tick_rate 4 -> realized gap ~50 sim ticks, tick_rate 2 -> ~25 (realized = tick_rate x effective per-decision latency). Labeled by realized gap (#184), so exact Hz is not load-bearing. |
| calls per episode | ~275 (economy-bound) | number of servicing actions = total drain / deposit yield; INDEPENDENT of tick compression (drain x N, horizon / N cancel), so the scale-down does not reduce it. Sets paused wall (~20-25 min) and cost (~$3 at reset-interval 2). |
| mantle reset interval | 2 | at 8, server-side conversation accumulates to ~24k billed prompt tokens/call (~13k median); at 2, ~4k median -- 3.3x fewer tokens, ~2.6x cheaper, no play-quality loss (state fully observed each turn). |
| realized-cadence instrumentation | verified | llm_agent gate dict populates realized_mean_gap / realized_cv / realized_dispatch_count / gap_unit in both paused (advanced_ticks) and realtime (sim_ticks) modes. |

Still TBD-by-pilot:

| constant | fixed by | rule |
|---|---|---|
| harvest_noise | P2 | base values unless zero-variance cells appear in P3 |
| DP schedule hashes, config hashes, prompt hash, model versions | P3 | recorded from the pilot artifacts |

Baseline-executor scaling (resolved 2026-08-28, the phase-1 heuristic-at-K1
blocker): heuristic_agent.py and dp_replay_agent.py scaled MOVE_POLL_INTERVAL
(now move_poll_interval_for, proportional to movement_speed) and the heuristic
scaled NOOP_SKIP_TICKS and switched move completion to an exact
distance/movement_speed arrival estimate, so a compressed config is not polled
at a cadence longer than its short moves. These executor fixes lifted the
heuristic from ~0.53 to ~0.73 survival; the residual gap to a win was the
level tightness, closed by LEVEL0_DRAIN_RELAX above.

## 5. Threats to validity and guards

| threat | guard |
|---|---|
| nominal vs realized cadence divergence (#184) | per-episode realized-gap instrumentation in all strata; analysis keyed to realized; 20 percent relabel rule; G0 check 4 |
| intervals over zero-variance cells (#190) | deterministic cells flagged, no interval; harvest_noise keeps stochastic cells stochastic |
| no error term / degenerate factorial (#191) | no ANOVA; per-cell bootstrap over seeds; K = 0 arm removed |
| paused vs continuous confound (#192) | identical seed sets and configs across arms; paired contrasts; seed 0 barred from estimands |
| optimistic feasibility claim | conservative-only analyzer + DP constructive certificate + executable replay with the #197 hard divergence gate |
| selection via retries | retries only on labeled infra failures, capped, logged; capability failures never retried |
| provider drift | model id, served model, timestamps recorded per call; interleaved execution order |

Soundness principle throughout (plan 5.8): pessimistic errors are safe;
only optimistic errors and silent mislabels threaten the data.

## 6. Budget envelope

- LLM: 2 models x 2 levels x 3 arms x 10 seeds = 120 episodes. Point
  estimate at ~120 calls x ~3k tokens in / 0.5k out per call: ~180 USD.
  Hard spend gate at 3x (~540 USD) via the runner's existing cap. Wall:
  <= 120 x 6 min = 12 h serial, divided by worker parallelism.
- Scripted: heuristic 6 cells + dp_replay 2 cells (K=1 roofline) = 8 cells x 30 seeds = 240 episodes; negligible cost, sub-hour.
- Pilots: ~10 percent overhead (P1 calls plus 24 seed-0 episodes).

## 7. Systems build workstreams

S1. Level config generator (high risk).
    tools/levels/level_configs.py on the tools/rebuttal/factorial_configs.py
    pattern (build + structural round-trip verify + committed TOMLs + CI
    test). Transforms from episodes/route_phased.toml: (a) zero thaw;
    (b) compression N in {6, 12}: max_ticks / N, tick_compression = 2N,
    TOML-side scaling (drains x N, durations / N with declared rounding,
    movement_speed x N, regen x N, energy regen x N, bandwidth refill x N),
    buffers unscaled -- the proven _Nx recipe; (c) L1 power-lane lambda.
    Emits episodes/level0_6x.toml, level0_12x.toml and level1 candidates.
S2. Certification and tuning (high risk).
    Per emitted config: tools/config_feasibility.py analyze ->
    tools/dp_schedule_optimizer.py --stop-on-first-feasible --trace-out ->
    tools/baselines/dp_replay_agent.py --schedule (real-sim witness, exit 0
    required). Derive m0, lambda_1 grid placement, passive-death ticks.
    Commit DP schedules next to configs. Resolve DP-under-K planner support.
    Add DP tests for the new configs (issues #88/#137).
S3. JSON observation (plan 5.5, accepted).
    Structured observation payload for LLM tool results
    (openreward/observation.py + tools/baselines/llm_agent.py); every
    numeric field derived from episode params (#186/#187 truth preserved);
    cross-surface consistency test.
S4. LLM realized-cadence instrumentation (small).
    Realized mean gap and cv from step-trace tick_before/tick_after, added
    to llm_agent RESULT_JSON to match the scripted agents' gate metadata.
S5. Campaign runner.
    tools/experiments/run_level_matrix.py on the run_frontier_band.py
    machinery (conditions x seeds, subprocess RESULT_JSON, resume, flock,
    provenance + SHA256SUMS, spend cap, outcome normalization, infra-only
    retry). Scripted arms share seed sets and grids with LLM arms.
    Provenance via tools/rebuttal/common.py runtime_provenance(tick_rate,
    tick_compression, clock_mode) and find_thaw_sim.
S6. Analysis builder.
    Survival curves and cell tables per Section 2.3, patterned on
    tools/rebuttal/analyze_evidence.py; Wilson deterministic-cell guard;
    realized-gap cell labels; exclusion accounting table in every report.

## 8. Execution order and handoff

Session 1 (current): this document; tracking issues (one per S1-S6 and one
for P1-P3+G0); S1 and S2 built and merged.
Later sessions: S3-S6, then P1-P3, gate G0, main run, analysis. Each
workstream issue carries acceptance criteria; this document is the source of
truth for constants and rules. Any deviation from a frozen constant requires
editing this document in the same PR as the change, with a stated reason.

## 9. Amendments (post-audit, 2026-08-28)

The mid-experiment trust review (docs/experiments/phase1_trust_review.md)
found the following defects in this document. The original text above is
preserved unedited for preregistration integrity; these amendments override
it. Each entry: what the doc said, what is true, evidence.

A1. Section 2.2 said "across-seed variance comes from harvest_noise and gate
jitter". WRONG on harvest_noise: it is a deterministic gather-cost
multiplier and fauna-aggro accumulator, not a random variable; no RNG
touches gather amounts or process yields. The only live RNG in the level
configs is a sub-1 percent perception perturbation no scripted policy reads,
and the LatencyGate jitter RNG is never drawn at K = 1. Scripted K = 1
cells are exactly deterministic (campaign data: 8 of 10 scripted cells had
all 30 seeds identical). Corrected seed policy (forward, phase 2): n = 1
plus a 3-seed determinism spot-check for gate-off scripted cells; n = 10
where jitter or provider variance is live. The Section 4 TBD row
"harvest_noise: base values unless zero-variance cells appear" is void for
the same reason. Evidence: trust review F3.

A2. Section 2.1's DP-roofline paragraph asserted that throttling the replay
under K > 1 "overruns rounds and starves the base" and set that evidence
aside. The mechanism claim was written without measurement. Measured
(phase1_audit_v1): the late-executed schedule HOLDS L0 at K = 8 (median
S = 1.0, 9/10 wins, rounds up to ~1200 ticks late), collapses by the LLM's
gap (~16: S = 0.470), and on L1 falls below the greedy heuristic already at
K = 8 (0.375 vs 0.531). Corrected framing: K = 1 remains the roofline
certification cell under the #197 hard gate; dp-under-K is a measurable
cadence arm run with --divergence-policy report (true outcome kept,
divergence counters as covariates) via the runner's --dp-k-grid. The
Section 4 row "DP roofline cadence: K = 1 only" is amended accordingly.
Evidence: trust review F1.

A3. Section 2.3's exclusion rule "any dp_replay plan_divergence invalidates
that episode" now applies only to roofline certification cells (K = 1). In
deliberate cadence-ablation cells, late dispatch is the phenomenon under
study; divergence is reported, not gating. Evidence: trust review F1, R7.

A4. Section 2.1's LLM arm description used placeholder symbols K1/K2 that
were never renamed after P1 fixed them: they are the realtime tick rates
f1 = 2.0 Hz and f2 = 4.0 Hz. Note the realized gaps landed at 20-45 per
episode, cell medians 22.0-25.7 (above
the scripted K8 point), and the phase-1 main run used paused + rt_f2 only.

A5. Section 4's wall cap (30 min) is a derived quantity, not a tuned one:
realtime wall = horizon / tick_rate (25 min at 2 Hz, 12.5 min at 4 Hz for
3000 ticks; tick_compression does not enter), and paused wall = servicing
calls x inference latency (~275 x ~5 s, ~23 min). The cap covers both with
headroom.

A6. Section 1 / 2.1 phrasing "zeroing thaw removes the thaw-gated zone 5/6
resource nodes" is imprecise: the nodes remain in the config, permanently
inert (requires_thaw_level 0.5 against thaw pinned at 0), and the routes to
them stay traversable, so agents can waste energy walking to dead zones.
All three resource types remain reachable; feasibility is certified by the
DP replay witness, which is why the hardening is sound. Evidence: trust
review F7, R3.

A7. Matched-cadence methodology: the scripted K grid {1,8,24,48} left the
segment realized-gap 9.5-24.7 unmeasured, and the analysis interpolated
every LLM comparison inside it. The audit filled the segment (K 12/16/20):
the curve is a cliff, and the phase-1 "LLM slightly below heuristic at
matched cadence" reading reverses to at-or-slightly-above. Forward rule
(phase 2): matched-cadence comparisons quote the measured bracket (nearest
grid points below/above the LLM's realized gap); interpolated points are
quotable only when the bracket is narrow. The analyzer emits both.
Evidence: trust review F2.

A8. Methodology rule adopted from the review (R5): no mechanism claim
enters a results document without either a measured cell behind it or a
cited per-episode log.

A9. Section 4 preregistered max_output_tokens 256. The corrected campaign uses
1024. At 256, Terra's reasoning was truncated mid-tool-call and the response
was logged as no_tool_call at the cost of a step (#250). The forward value is
1024. Evidence: #250; run_level_matrix.py MAX_OUTPUT_TOKENS.

A10. Section 4 preregistered mantle reset interval 2 (itself lowered from 8 in
P1 for cost). The corrected campaign restores it to 8. At 2, the server-side
conversation resets every two calls, collapsing effective memory to a ~2-call
window, so the run measures single-shot decisions rather than agentic play
(#272), which defeats the benchmark's purpose. The added prompt-token cost is
accepted and bounded by the spend cap. Caveat: reset-8 is restored, not
validated by a memory-cadence ablation; planning-bottleneck claims are scoped
to this one cadence until such an ablation runs. Evidence: #272;
run_level_matrix.py MANTLE_RESET_INTERVAL.

A11. Section 3's cell-invalid threshold reads "> 20 percent unrecoverable infra
exclusions" (lines 128, 203). Reports of the corrected campaign described the
two Luna replay cells as breaching a 20 percent attempt-based infrastructure
threshold. These are different rules: every Luna attempt was recovered to a
final measurement, so the unrecoverable fraction is 0 percent and neither cell
is invalid under the literal preregistered rule. The attempt-based reading is
defensible on retry-survivorship grounds but is an amendment, not the
preregistered rule, and it happens to demote exactly the two cells whose
contrasts were null. Forward rule: the preregistered unrecoverable-fraction
threshold governs cell validity; attempt counts are reported per seed as a
survivorship diagnostic (a retry storm concentrated in one or two seeds is
flagged for inspection, not automatic cell invalidation). Contrast estimability
under any residual censoring is handled by partial identification, not by
voiding the cell (#278; analyze_level_matrix.py paired_diff_bounds). Evidence:
#278; #271.

A12. Section 4's wall cap (30 minutes / 1800 s, derived in A5 for the 3000-tick
horizon) no longer applies. The corrected family has an 18000-tick horizon, so
the current cap is DEFAULT_LLM_WALL_CAP_SECONDS = 14400 s: a pure-replay episode
surviving to horizon bills 18000 / 2.0 = 9000 s of provider latency at 2 Hz,
and the cap leaves headroom over that floor for retry and timeout overhead. A
wall-censored episode is partially identified, not voided (A11, #278). Full
derivation in docs/experiments/timing_correction.md and the runner help.
Evidence: run_level_matrix.py DEFAULT_LLM_WALL_CAP_SECONDS.

## 10. Verification recipes

- Generator: python -m pytest tools/levels/test_level_configs.py -q from the
  repo root; emitted TOMLs pass python3 tools/config_feasibility.py analyze
  episodes/<name>.toml (episodes/README gate).
- Roofline witness: python3 tools/baselines/dp_replay_agent.py --config
  <name> --no-realtime --synchronous --schedule <plan.json> --seed 0 exits 0
  with plan_divergence = 0 and S = 1.
- Passive-death: no-op run per level, death tick <= 0.30 x max_ticks.
- Standing suites stay green: cargo test --workspace, per-file python suites
  as wired in CI, tools/smoke_test.py.
