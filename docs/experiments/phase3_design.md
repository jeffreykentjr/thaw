# Phase 3 design: a calibrated multi-axis benchmark with DP-referenced readouts

> Historical-evidence notice (2026-08-29): this document describes the legacy
> compressed/fast campaign. Its paused LLM arm serialized long actions (#228),
> its heuristic move polling was one tick early (#229), compressed action
> overhead changed the economy (#233), the fast transform changed travel
> throughput (#232), and DP schedules were first-feasible witnesses rather than
> optima (#241). Do not use its numeric results as corrected primary evidence;
> see timing_correction.md and the authoritative 1x reruns.

Status: EXECUTED and COMPLETE 2026-08-29. All five axes are certified (scripted)
AND LLM-confirmed (Terra vs Luna), each merged after a fresh-context adversarial
red team: R0 readouts, R1 economy (#254), R2 specialization (#255), R3
non-stationarity (#256), R4 scale (#257). Per-axis results and honest scope in
phase3_r{1,2,3,4}_*.md Section "LLM confirmation (CONFIRMED)". Scorecard: R3
cleanest (Terra reassigns across depletion, airtight survival separation), R1
solid (economy axis, Terra approx heuristic / Luna collapses), R2 real but noisy
(division_score p approx 0.02, mechanism correlational only), R4
suggestive-but-confounded (under-utilization real, orchestration ceiling not
isolated -- over-provisioning + economy confounds; needs a clean 2/3/4 sweep at
matched L0). Plan of record for work after phase 2
(docs/experiments/phase2_results.md). This document supersedes the
go-forward framing of the master plan's Section 6 ladder (paper/docs/
iclr_revision_plan.md): the Section 6.3 knob menu remains a valid reference
catalog, but Section 6.1's predicted controller ordering is falsified (see
Section 0 below) and Section 6.4's tiering is replaced by the construction
rule and axis roster here. Do not plan phase-3 work off Section 6's ordering
or tiering; plan it off this document.

## 0. What changed, and why this is not a return to the strip-back plan

Two corrections to the post-phase-1 reading drive this phase.

1. The Section 6.1 ordering ("all survive -> LLMs fall on latency -> heuristic
   hangs on -> DP roofline falls last") is FALSIFIED by phases 1-2. The LLM's
   one-action-per-call serial-agent API imposes a decision-cadence floor
   (~16 ticks/decision even latency-free), so the LLM is measured off the
   bottom of the curve, where no controller holds. The predicted clean
   ordering does not occur under the API the system-under-test actually uses.

2. The zero-win result on L1-fast is NOT evidence that the environmental axis
   is exhausted. L1-fast was built by inheritance -- L0-fast's lambda_1=1.30
   and movement x3, unchanged -- and the preregistered retune rule
   ("if L1-fast is unholdable at gap ~8 for the DP, retune lambda_1 before
   data collection", phase2_design.md Section 1) never fired. The DP roofline
   holds L1-fast only to gap ~7.2 and is at 0.84 by 8.6, with the SUT at
   gap 7.3-7.9. That is a level that passes K=1 certification and fails the
   second half of its own gate at the SUT's cadence: an artifact of an
   uncalibrated construction, not an exhausted axis.

What phase 2 actually produced is a CALIBRATION DIAL: movement_speed is a
cadence knob that leaves the economy alone (passive death unchanged at
801/3000). That makes richness affordable rather than something to strip
away: every mechanic can be introduced at a cadence chosen so a competent
baseline holds it at the SUT's realized gap. The two-part gate becomes a
CONSTRUCTION PROCEDURE (Section 1), not a filter that rejects hard mechanics.

So phase 3 keeps the interesting mechanics (specialization, non-stationarity,
scale) precisely because we now have an independent way to keep them testable.
This is not the strip-to-one-clean-separation plan; it is a small number of
individually-calibrated, isolated axes, each with a behavioral readout.

## 1. The construction rule (one axis per level, never inherited)

For each new level or axis, in order, recorded as a per-level certification
record before any main-run data:

1. Add the mechanic (a config change; grounded in the Section 6.3 knob menu).
2. Certify holdable at K=1: DP constructive certificate (dp_schedule_optimizer)
   AND a real-sim replay witness (dp_replay_agent, divergence-policy gate)
   reaching S=1 with zero divergence.
3. Measure the holdable-cadence boundary: a scripted K sweep, reporting the
   realized gap at which the heuristic and the DP-replay median S first drop
   below the win threshold.
4. Calibrate the cadence dial: set the global movement multiplier so the SUT's
   measured realized gap lands inside the holdable boundary with margin.
5. Confirm economy invariance: passive do-nothing death tick unchanged from
   the pre-calibration config, proving the cadence calibration did not ease
   the economy.
6. Record the calibration (certificate dp_min, holdable boundary, chosen
   movement, passive-death tick) in the phase-3 certification log.

Hard rule, from the L1-fast lesson: each level isolates ONE new axis and is
calibrated on its own; a level's difficulty is never inherited from the level
below. A zero-win table is a signal that step 3-4 were skipped, not that the
axis has no headroom.

## 2. Cautions and couplings (the failure modes this rule must survive)

These are the L1-fast class of error, one level up. Name them in each level's
record.

- MOVEMENT-SPECIALIZATION COUPLING. Global movement is a clean cadence knob
  only under symmetric geometry. The moment geometry is used to force
  specialization (a lane's resource sits in a far cluster), travel time to
  that lane IS the specialization pressure and is also what movement scales.
  Separate them into two parameters: RELATIVE zone distances (which lane is
  far -- the specialization knob) versus a GLOBAL movement multiplier (the
  cadence knob). A specialization level that scales both with one lever will
  produce another inherited zero-win table.

- NON-STATIONARITY INFORMATION ASYMMETRY. A mid-episode world change is
  DP-certifiable (deterministic in the sim, so the planner certifies the
  holdable path across it) AND a genuine adaptation test ONLY if the SUT
  learns of the change through observation, not through its prompt. If the
  prompt states the schedule, it is a planning problem and no adaptation is
  measured. The asymmetry -- DP sees the full config, SUT discovers the change
  via the observation surface -- is a prompt/observation-surface decision, not
  only a config decision.

- SPECIALIZATION TIGHTNESS BAND. For specialization to be REQUIRED rather than
  merely permitted, the level needs a narrow band where undifferentiated play
  (both scientists chasing the same critical lane, as heuristic-v1 does) fails
  but lane-divided play holds. Ease the economy too far and undivided play
  also holds, and the axis measures nothing. Specialization levels do not get
  to be loose; they get a different tight band than the economy levels, and
  finding it is real calibration work. This makes heuristic-v2 (#219, lane
  assignment) a prerequisite, not an optional baseline: without a
  labor-dividing reference you cannot certify the optimum requires division,
  nor compute the lane-assignment-error readout.

## 3. DP-referenced behavioral readouts (the core contribution)

The novel measurement contribution is not harder numbers; it is interpretable
behavioral signals produced by the instrument. The DP schedule carries a
per-round lane/agent assignment; the controller traces record which scientist
did what when. Diffing the two yields, per episode:

- LANE-ASSIGNMENT ERROR: how far the controller's scientist-to-lane mapping
  departs from the DP's assignment.
- REASSIGNMENT LAG: ticks between a world change (a node depleting, a zone
  opening) and the controller redirecting a scientist, against the DP's
  reassignment tick as the zero reference.
- IDLE-UNIT TICKS: ticks a scientist has no productive action while a lane is
  starving (orchestration failure under the decision budget).
- DECISION EFFICIENCY: fraction of calls spent on productive dispatch versus
  observing in-flight actions.

These answer the trajectory-level-analysis request directly (they are
instrument outputs, not post-hoc labels) and give each axis a diagnostic that
explains WHY a controller falls, not just that it did. Building one of these
on the existing phase-2 traces is the cheapest, highest-leverage next step and
gates the rest of the phase (Section 6, R0).

## 4. Axis roster (risk-ordered)

Kept scope from the phase-2 reassessment, ordered by construction risk. Nothing
below is cancelled; higher-risk axes are sequenced later, not dropped.

| ID | Axis | Mechanic (Section 6.3 knob) | Certifiable | Readout | Risk |
|---|---|---|---|---|---|
| R0 | Behavioral readouts | analysis over existing DP schedules + traces | n/a | all of Section 3 | low (no new runs) |
| R1 | Economy, recalibrated | A1 asymmetric drain, retuned lambda + movement per the rule | yes (done for L0/L1 mechanism) | idle-unit, decision efficiency | low |
| R2 | Specialization | B1/B2 resource geography + requires_thaw_level gating; distinct far clusters per lane | yes (deterministic) | lane-assignment error | medium-high |
| R3 | Non-stationarity | B1 depletion (regen_rate=0, finite quantity_max) so a relied-on node runs dry at a known tick; OR a scheduled thaw gate opening a zone | yes (deterministic) | reassignment lag | medium |
| R4 | Scale (measurement axis) | B3 agents.count 2 -> 4 | yes | idle-unit ticks vs unit count | medium |
| opt | Fog of war (secondary) | B7 perception_range | yes | map coverage, revisit efficiency | medium |

Mechanism notes:

- R3 mechanism choice: prefer DEPLETION over thaw-gating for the clean axis.
  A finite node with regen_rate=0 that the controller relies on runs dry at a
  computable tick and forces a switch to a farther node -- fully decoupled and
  DP-certifiable. Thaw-gating (a zone opening as thaw advances) re-introduces
  thaw_rate>0, which couples the drain multiplier back in; usable only with a
  minimal advance that crosses the gate threshold without materially moving
  the economy, and only with economy-invariance re-confirmed.

- Fog of war tests exploration/memory, a DIFFERENT capability from supply-chain
  execution, with its own readout. It is an "the framework extends to" axis,
  kept as optional secondary rather than part of the core spine.

## 5. Cut list (regression guard)

Explicitly NOT in phase 3, to prevent drift back to the full ladder or to the
strip-back plan:

- SINGLE-AGENT CONTROL: cut. Under an orchestration spine a one-scientist
  configuration measures nothing the benchmark is about. Agent count is a
  MEASUREMENT axis (R4), not a difficulty knob.
- CORRUPTION (#60), FAUNA (#56), DISASTERS/FLOODS (#57/#59), CASCADES (#58),
  ADVERSARIAL COMMS: cut. These are exactly the DP-non-certifiable parking lot
  (Section 6.5: the DP-certifiable set equals the earnable set). Cutting them
  is the boundary already drawn, not a concession.
- Do NOT strip back to a single clean separation. The phase-2 reassessment
  established that the calibration dial removes the reason to strip (the
  zero-win table). A benchmark with a construction rule and four
  individually-calibrated, DP-referenced axes is the target, not one saturated
  level. Terra already holds L0-fast 10/10; a single-level headline is
  saturated by a current frontier model at publication and has no shelf life.

## 6. Sequence, dependencies, and what must be proven before committing scope

Risk-ordered, with gates:

- R0 (readouts on existing data). No new runs. GATE: at least one readout
  produces a legible signal that separates Terra from Luna or explains why
  Luna loses L0-fast. If it does not, the diagnostic thesis is wrong and the
  richer axes are not worth building yet -- learn that here, cheaply.
- R1 (recalibrated economy). Small scripted + LLM run redoing L1 per the
  construction rule. GATE: the economy axis discriminates cleanly at the SUT's
  cadence (a non-zero-win, non-saturated spread). This kills "the environmental
  axis is exhausted" on the record, not just in argument.
- R2 (specialization). Depends on heuristic-v2 (#219) landing first. Highest
  calibration risk (the tightness band, the movement-specialization coupling).
- R3 (non-stationarity). Depends on the R0 reassignment-lag readout existing.
  Depletion mechanism preferred.
- R4 (scale). Can run alongside R2/R3; mainly a measurement-axis reframing of
  the validated agent-count factorial.

Open questions requiring deeper proving before over-committing:

- Movement-specialization orthogonality must be validated empirically, not
  assumed (Section 2).
- The headroom claim needs more than two models; two (Terra, Luna) show
  ordering but not a capability range. Add models as available.
- Latency-aware DP (#222) would tell us whether the cadence floor is a property
  of the task or the controller; relevant to how R0's decision-efficiency
  readout is interpreted, not blocking.

## 7. Relationship to filed issues

- #219 heuristic-v2 (lane-assigning baseline): prerequisite for R2, and the
  reference for lane-assignment error.
- #222 latency-aware DP: informs interpretation, not blocking.
- #218 runner seed-policy + manifest-merge: quality-of-life for the phase-3
  runs.
- #220 fast-family generation: DONE and merged; the generator pattern extends
  to the R1-R4 configs.
