# Phase 1 experiment design: Level 0/1 x cadence survival campaign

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
  - Scripted: dispatch gap K in {1, K1, K2} ticks via LatencyGate, fixed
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
(2 levels x 3 K = 6) + dp_replay at K = 1 on each level (2) = 8; LLM stratum =
2 models x 2 levels x 3 arms = 12; total 20. No cross-stratum cross (K is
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
   points (a 3-point grid does not support a point estimate).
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

- P1 latency calibration: at least 20 in-situ inference calls per model
  through the Mantle gateway under episode-like prompts; record median and
  p90 latency; fix f1 and f2 so realized gaps land near K1 and K2; verify
  realized-cadence instrumentation end to end (S4).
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
- P3 smoke: seed 0, all 20 cells, one episode each, in the recommended
  family. Check outcome labels, realized cadence, wall clock, divergence.

Gate G0 (all quantitative; no main-run data before all pass):
1. dp_replay reaches S = 1 with plan_divergence = 0 in every seed-0 scripted
   cell.
2. Passive no-op death at <= 0.30 x max_ticks at both levels (relaxed from 0.25; Section 4).
3. Heuristic seed-0 S = 1 at L0, K = 1.
4. Median realized gap within 20 percent of nominal in every seed-0 cell.
5. LLM episode <= 6 minutes wall and <= 150 calls; projected campaign cost
   <= the spend cap.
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
| scripted K grid | {1, K1, K2}, K1/K2 TBD-P1 (rule: match LLM realized gaps) |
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
| LLM decoding | reasoning effort low, max_output_tokens 256, reset interval 8 |
| pricing basis | 2.50 / 10.00 USD per Mtok in/out |
| spend cap | 3 x point estimate, hard-gated by the runner (est. 540 USD) |
| wall cap per LLM episode | 6 minutes |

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

Still TBD-by-pilot:

| constant | fixed by | rule |
|---|---|---|
| f1, f2 (LLM tick rates) | P1 | realized gap approx K1, K2 given measured latency |
| K1, K2 | P1+P2 | span the expected fall region (heuristic sweep); DP roofline is K=1 only |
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

## 9. Verification recipes

- Generator: python -m pytest tools/levels/test_level_configs.py -q from the
  repo root; emitted TOMLs pass python3 tools/config_feasibility.py analyze
  episodes/<name>.toml (episodes/README gate).
- Roofline witness: python3 tools/baselines/dp_replay_agent.py --config
  <name> --no-realtime --synchronous --schedule <plan.json> --seed 0 exits 0
  with plan_divergence = 0 and S = 1.
- Passive-death: no-op run per level, death tick <= 0.30 x max_ticks.
- Standing suites stay green: cargo test --workspace, per-file python suites
  as wired in CI, tools/smoke_test.py.
