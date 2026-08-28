# Phase 3 R0: behavioral readouts on the phase-2 traces

Status: complete, 2026-08-28 (revised after an adversarial review). Executes
step R0 of docs/experiments/phase3_design.md: compute DP-adjacent behavioral
readouts on the existing phase-2 traces (no new runs, no spend) and test the
gating question -- do the readouts produce a legible signal that separates
Terra from Luna and explains why Luna loses L0-fast? Tool:
tools/experiments/behavioral_readouts.py. Data: rebuttal/runs/phase2_v1
traces; artifacts in that run's analysis/ (behavioral_readouts.json/.md).

## The gate: PASSED

Multiple readouts separate the two models at matched cadence, and a
supply-versus-demand account of survival holds up across the 2x2 of
model x level. R0's purpose was to decide whether the diagnostic thesis has
legs before building levels around it. It does.

## Readouts (median per condition; infra-failed episodes excluded)

| condition | n | decision_eff | agent_balance | power_gather_rate | power_offline_ticks | integrity_floor | terminal_tick |
|---|---:|---:|---:|---:|---:|---:|---:|
| terra_L0_paused | 10 | 0.722 | 0.414 | 12.33 | 96 | 57 | 3000 |
| luna_L0_paused | 9 | 0.632 | 0.484 | 6.40 | 185 | 0 | 1564 |
| terra_L1_paused | 10 | 0.719 | 0.459 | 13.70 | 182 | 0 | 2187 |
| luna_L1_paused | 10 | 0.625 | 0.437 | 7.32 | 175 | 0 | 1123 |
| terra_L0_rt_f1 | 10 | 0.473 | 0.487 | 9.22 | 160 | 0 | 2440 |
| luna_L0_rt_f1 | 10 | 0.378 | 0.484 | 5.99 | 168 | 0 | 1335 |
| terra_L1_rt_f1 | 10 | 0.464 | 0.487 | 9.99 | 162 | 0 | 1532 |
| luna_L1_rt_f1 | 10 | 0.365 | 0.479 | 4.66 | 167 | 0 | 831 |

Definitions: decision_efficiency = fraction of steps that dispatch a VALID
productive action (move/gather/process/deposit; invalid dispatches excluded);
agent_balance = share of productive dispatches to the less-used scientist
(0.5 = even split); power_gather_rate = accepted gathers of the power raw
(CryoCrystal) per 1000 ticks, the supply-side servicing rate for the binding
lane; power_offline_ticks = ticks the power subsystem spent non-operational;
integrity_floor = lowest base integrity reached (0 = death). luna_L0_paused is
n=9: its seed-9 provider_failure is infra-excluded, matching the campaign's
analysis (this readout excludes any trace that never reached a terminal step).

## What the readouts say

1. THE TWO MODELS SEPARATE AT MATCHED CADENCE. On L0-fast paused, at nearly
   the same realized gap (Terra 7.22, Luna 7.71 ticks/decision), Terra is more
   efficient (median 0.722 vs 0.632; per-episode ranges 0.70-0.75 vs
   0.60-0.66, non-overlapping) and supplies the binding power lane about twice
   as fast (12.33 vs 6.40 accepted cryo gathers per 1000 ticks; ranges
   11.3-13.0 vs 5.0-7.6, non-overlapping). Both signals cleanly rank
   Terra above Luna.

2. SURVIVAL IS SUPPLY VERSUS DEMAND, and the readouts show BOTH drivers -- not
   a single "efficiency causes death" chain. The binding lane is power (its
   drain is L1's escalation and the phase-2 death cause; thermal and biofilter
   never go offline in any cell). Whether the base holds is whether the
   controller's power supply outpaces the power drain:
   - MODEL (supply, at fixed level): Terra's power_gather_rate roughly doubles
     Luna's at both levels. On L0-fast that is enough for Terra's supply to
     cover the drain -- power flickers offline only 96 ticks and integrity
     recovers to a floor of 57 (holds) -- while Luna's under-supply lets power
     stay offline 185 ticks and integrity drains to 0 (dies at tick 1564).
   - LEVEL (demand, at fixed model): L1-fast raises the power drain. Terra
     actually gathers power FASTER on L1 (13.70 vs 12.33 on L0) yet still dies
     (integrity floor 0, tick 2187), because the escalated demand exceeds even
     Terra's higher supply. So decision efficiency alone does not determine
     cross-level survival -- Terra's efficiency is ~identical on L0 and L1
     (0.722 vs 0.719) while the outcome flips. Demand is the second axis, which
     is exactly the economy channel the levels are built to vary.

3. THE FAILURE IS NOT IDLING A SCIENTIST. agent_balance is ~0.41-0.49
   everywhere: both models keep both scientists productively busy. Luna does
   not lose by driving one unit and idling the other; it loses by supplying
   the binding lane at half the rate from both. This is a real negative result
   -- it rules out the most obvious orchestration-failure hypothesis and
   points at per-decision quality (throughput per call), not concurrency.

4. REALTIME IS VISIBLE AS A BEHAVIORAL SIGNAL. Moving from paused to realtime
   (tick_rate 2.0) drops both decision efficiency (Terra 0.72 -> 0.47, Luna
   0.63 -> 0.38) and power supply (Terra 12.33 -> 9.22, Luna 6.40 -> 5.99):
   under a running clock the controller burns more calls observing in-flight
   actions and services the binding lane less. This is the latency channel of
   the survival metric shown as a mechanism, not just a lower survival number.

## Methodological notes (defects caught by verification)

R0 verifies surprising numbers against the raw traces before reporting; a
first pass and an adversarial review together caught four real issues, all
fixed with regression tests:

- SENTINEL AGENT ID. Some dispatch steps carry agent_id -1 (a non-scientist
  dispatch). Taking the minimum dispatch count over all agent-id keys picked
  up that count-of-1 sentinel and crashed agent_balance toward 0, producing a
  false "Terra collapses to single-agent on L1". Fixed: balance is computed
  over the real scientists (ids >= 0) only.
- INFRA EPISODE INCLUDED. luna_L0_paused seed 9 is a provider_failure whose
  latest attempt is a 2-step, tick-0 degenerate trace. The first pass counted
  it as a real episode (n=10, a phantom 0.0 efficiency), disagreeing with the
  campaign's n=9. Fixed: episodes whose trace never reaches a terminal step
  are excluded, and n reconciles with the analysis.
- INVALID DISPATCH counted as productive. decision_efficiency now excludes
  action_valid=false steps, so it measures valid servicing, not malformed
  calls.
- REALTIME GATHER ATTRIBUTION. Realtime gathers report "started" (async
  dispatch), not "success"; a success-only filter reported a false 0.0 power
  supply for every realtime cell. Fixed: accepted results (success/started/
  pending/ok) all count. Gathers targeted by node id rather than resource_type
  (~5%) are unattributed, a small roughly-model-uniform undercount.

The original overclaim -- that wasted decisions CAUSE the death -- was
corrected to the supply-versus-demand account above, which the cross-level
rows support rather than refute.

## Implications for phase 3

- The diagnostic thesis is validated: instrument-produced behavioral readouts
  separate models at matched cadence AND decompose survival into a supply
  signal (model quality) and a demand signal (level), which is the
  trajectory-level analysis the paper needs, produced by the tool rather than
  by post-hoc labeling.
- decision_efficiency, power_gather_rate, and integrity_floor / offline_ticks
  are the workhorse readouts and need only the trace, so they generalize to
  every level.
- The DP-reference readouts still to build -- lane-assignment error (against
  the DP schedule's per-round assignment) and reassignment lag (against a
  world-change event) -- come online with the specialization (R2) and
  non-stationarity (R3) levels, where they have something to reference. R0's
  per-lane gather rate is the trace-only precursor of the lane-assignment
  readout.
- Next per the risk order: R1, recalibrate the economy level (redo L1 per the
  construction rule) so the DP and heuristic hold with margin above the SUT's
  cadence, and confirm the economy axis discriminates cleanly -- with these
  readouts (especially power supply vs demand) attached.
