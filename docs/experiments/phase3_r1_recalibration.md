# Phase 3 R1: recalibrating the economy level (L1-fast)

> Historical-evidence notice (2026-08-29): this document describes the legacy
> compressed/fast campaign. Its paused LLM arm serialized long actions (#228),
> its heuristic move polling was one tick early (#229), compressed action
> overhead changed the economy (#233), the fast transform changed travel
> throughput (#232), and DP schedules were first-feasible witnesses rather than
> optima (#241). Do not use its numeric results as corrected primary evidence;
> see timing_correction.md and the authoritative 1x reruns.

Status: calibration + certification complete 2026-08-28; LLM confirmation
follows (Section 5). Executes step R1 of docs/experiments/phase3_design.md:
redo L1 per the construction rule so the economy axis is certified holdable at
the system-under-test's cadence, then confirm it discriminates cleanly. This
is the recalibration the phase-2 L1-fast should have had (its preregistered
retune rule never fired; phase2_design.md Section 1).

## 1. The problem with the inherited L1-fast

Phase-2 L1-fast was L0-fast with power lambda 1.30, inherited unchanged. The
phase-2 result (both LLMs fail, DP holds only to realized gap ~7.2 with the
SUT at 7.3-7.9) is ambiguous: the DP roofline itself barely holds at the SUT's
cadence, so an LLM failure could mean "not capable" OR "too hard at this
cadence for anyone." The construction rule (phase3_design.md Section 1)
requires the level be certified holdable WITH MARGIN at the SUT cadence, which
1.30 was not.

## 2. Construction-rule finding: the calibration lever is lambda, not movement

The rule's default lever is movement (the cadence dial). A movement sweep on
L1 (x4/x5/x6 at lambda 1.30, scripted K sweep) showed the scripted holdable
boundary is UNCHANGED by movement: the LatencyGate fixes the realized gap at
~K regardless of movement, so a K-gated scripted controller gets no benefit
from faster movement (it finishes its action and idles to the next
K-boundary). Movement only lowers the LLM's realized gap (its dispatch is not
K-gated). Consequences:

- Raising the whole family's movement to make L1 holdable would also drop
  L0's LLM gap and risk collapsing L0's clean separation (Terra holds, Luna
  fails). We must not touch L0.
- Therefore the lever for L1 is the economy knob itself (lambda), applied at
  the shared x3 movement, so L0 is untouched and the L0-vs-L1 comparison stays
  on one movement (isolating the economy).

## 3. The lambda sweep (scripted, x3 movement, free)

Per candidate lambda: certify K=1 (DP + heuristic win), then a scripted K sweep
(heuristic and dp_replay report-mode, K in {1,4,6,8,10,12,16}, 3 seeds) to
find the holdable-cadence boundary. The SUT's paused realized gap is ~7.3-7.9.

Median survival S at the SUT-cadence band (realized gap ~8):

| lambda | passive death | heuristic S @ gap ~8 | dp_replay S @ gap ~8 | dp holds to gap |
|---|---|---|---|---|
| 1.10 | 743 | 0.94 | 1.00 | ~8.5 |
| 1.15 | 718 | 0.88 | 1.00 | ~8.5 |
| 1.20 | 695 | 0.82 | 1.00 | ~8.3 |
| 1.25 | 674 | 0.74 | 1.00 | ~8.3 |
| 1.30 (inherited) | 654 | ~0.67 | at edge (~7.2) | ~7.2 |

The DP roofline holds every candidate with margin at the SUT cadence (S=1.0 at
realized gap ~8.3, SUT at ~7.5), dropping only by gap ~10 -- so all of
1.10-1.25 are certified solvable at the SUT cadence, which 1.30 was not. The
heuristic's survival at the SUT cadence is the spread knob.

## 4. The pick: lambda 1.20, and re-certification

Chosen: FAST_LAMBDA_1 = 1.20 (tools/levels/level_configs.py). Rationale:

- The DP holds L1-1.20 with clear margin at the SUT cadence (S=1.0 at realized
  gap ~8.3 vs SUT ~7.5), so the level is CERTIFIED holdable there -- the
  property 1.30 lacked, and the point of R1.
- The greedy heuristic is meaningfully challenged at the SUT cadence (~0.82,
  versus fully holding L0), so the economy costs even the baseline something:
  a non-saturated spread (DP 1.0 > heuristic 0.82), not the all-hold or
  all-die extremes.
- It is a real 20% power escalation over L0 (a genuine economy axis), milder
  than the broken 1.30 but clearly harder than L0.

Only the FAST L1 is recalibrated; the non-fast level1_6x keeps lambda 1.30
(phase-1/2 history). Re-certification of the regenerated level1_6x_fast:

| check | result |
|---|---|
| analyzer | FEASIBLE (binding none) |
| passive do-nothing death | power offline @529, loss @695 = 0.232 x horizon |
| DP schedule | re-solved; power final buffer 19.30 (was 7.50 at 1.30, more margin) |
| DP replay witness (K=1, gate) | win, S=1.0, 0 plan divergence, 0 round overruns |
| heuristic (K=1) | win, S=1.0 |

Provenance: the phase-2 L1-fast data (rebuttal/runs/phase2_v1) used the pre-R1
lambda-1.30 config, pinned by that run's SHA256SUMS and the phase-2 commit and
archived to S3; phase2_results.md carries a note.

## 4a. The recalibrated-L1 baseline gradient (scripted, full K-sweep)

The chosen lambda 1.20 config, swept across cadence (median S, 5 seeds), gives
the reference curve the LLM cells are placed against:

| K | realized gap | heuristic | dp_replay |
|---|---:|---:|---:|
| 1 | (K=1) | 1.000 | 1.000 |
| 4 | 4.9 | 1.000 | 1.000 |
| 6 | 6.6 | 1.000 | 1.000 |
| 8 | 8.5 | 0.783 | 1.000 |
| 10 | 10.6 | 0.570 | 0.401 |
| 12 | 11.9 | 0.401 | 0.401 |
| 16 | 15.4 | 0.232 | 0.401 |

This confirms the calibration goal: the DP roofline holds L1-1.20 with margin
at the SUT cadence (S=1.0 through realized gap ~8.5, well above the SUT's
~7-8), where the inherited lambda-1.30 config held only to gap ~7.2. The
greedy heuristic is meaningfully challenged at the SUT cadence (0.78 at gap
8.5) but mostly holds -- the non-saturated spread R1 targeted. The directional
LLM (Terra 0.82, Luna 0.34) sits Terra approx heuristic / Luna far below, as
expected.

## 5. LLM confirmation (full run, CONFIRMED)

Full run complete (batch phase3_r1_v1, 2026-08-29): L1-1.20 x {terra, luna} x
{paused (10 seeds), rt_f1 rate 2.0 (5 seeds)}, 30 episodes, 0 infrastructure
failures, $177 Bedrock. Data rebuttal/runs/phase3_r1_v1/ (per-condition
summary.jsonl + traces + analysis/report.md, all synced to
s3://thaw-experiment-logs-ACCOUNT_ID). Bootstrap CIs are percentile, B=10000,
resampling seeds; cells labeled by REALIZED cadence.

| cell (realized gap) | n | median S | 95% CI | P(S=1) |
|---|---:|---:|---|---:|
| terra/L1/paused (7.4) | 10 | 0.810 | [0.810, 0.839] | 0.00 |
| terra/L1/rt_f1 (7.6) | 5 | 0.782 | [0.761, 0.789] | 0.00 |
| luna/L1/paused (8.1) | 10 | 0.422 | [0.380, 0.464] | 0.00 |
| luna/L1/rt_f1 (8.9) | 5 | 0.401 | [0.380, 0.465] | 0.00 |

Scripted references (from Section 4a). The DP roofline holds L1-1.20 to realized
gap ~8.5 (median S 1.00), so Terra's operating point (gap 7.4) is safely inside
the certified-holdable margin. For the heuristic, matched cadence matters: the
0.783 figure is at gap 8.5, but Terra's gap is ~7.5, and interpolating the
scripted curve (gap 6.6 -> 1.000, 8.5 -> 0.783) puts the greedy baseline at
~0.90 at Terra's actual gap. So at genuinely matched cadence the ordering is
DP 1.00 > heuristic ~0.90 > terra 0.81 > luna 0.42: even the strong model sits
modestly (~0.09) BELOW the greedy baseline on the economy axis, and the weak
model collapses far below it. References: L0-fast Terra 1.00 / Luna 0.52; pre-R1
L1-fast (lambda 1.30) Terra 0.73 / Luna 0.37. (Caveat: luna/rt's realized gap
8.9 is just past the DP-8.5 hold point, in the 8.5 -> 10.6 bracket where the
roofline itself transitions off 1.0; Luna fails there regardless, so it does not
affect the verdict.)

Behavioral readouts (trace-derived, latest attempt per seed;
rebuttal/runs/phase3_r1_v1/behavioral_readouts.md):

| cell | n | decision_eff | power_gather_rate | terminal_tick |
|---|---:|---:|---:|---:|
| terra/L1/paused | 10 | 0.714 | 13.16 | 2431 |
| luna/L1/paused | 10 | 0.637 | 7.11 | 1266 |
| terra/L1/rt_f1 | 5 | 0.432 | 12.67 | 2346 |
| luna/L1/rt_f1 | 5 | 0.345 | 7.48 | 1204 |

The R1 gate is MET: the economy axis discriminates cleanly at the SUT cadence.
The spread is non-saturated (DP 1.00 > heuristic ~0.90 > terra 0.81 > luna 0.42)
and the level is CERTIFIED holdable there (the DP roofline holds with margin at
Terra's gap), so the LLM shortfall is a capability result, not "too hard at this
cadence." It is a genuinely different signal from L0: where cadence-fair L0 lets
the strong model hold outright (S=1.00), the economy escalation drops even Terra
below the greedy baseline (0.81 vs ~0.90) while collapsing the weak model (0.42).
The power supply-vs-demand readout points at the mechanism: Terra services the
binding power lane at ~1.85x Luna's rate (13.16 vs 7.11 gathers per 1000 ticks)
and wastes fewer decisions (decision_eff 0.71 vs 0.64), so it holds the integrity
chain out to tick 2431 while Luna dies at 1266. (Raw power_offline_ticks are
nearly equal -- 188 vs 184 -- but as a FRACTION of episode length Terra is
offline 7.7% of 2431 ticks vs Luna 14.5% of 1266, consistent with Luna
under-supplying the lane. This is a single-lane correlational readout on
aggregate medians, not a controlled mechanism test.)

Latency: the paused-vs-rt survival contrasts are the only confirmatory tests
(Holm over the pair). Neither is significant -- terra_L1 mean(paused - rt) =
0.045 (p_raw 0.062, p_Holm 0.125), luna_L1 = 0.013 (p 0.688). SURVIVAL is
economy-bound here, not latency-bound: halving the decision cadence (paused vs
rt 2.0) does not move the outcome at this economy margin, unlike cadence-fair L0
where latency mattered. Latency does still degrade the CONTROLLER -- Terra's
decision_eff falls 0.714 -> 0.432 paused to rt -- but the economy margin absorbs
that into an unchanged survival result. (The terra contrast is borderline at
n=5 pairs; read as "survival barely moves," not a proven null.)

The directional pre-run (n<=3) had Terra 0.82 / Luna 0.34; the full run confirms
the direction and firms Luna upward to 0.42 (the directional Luna n=2 included a
provider failure that biased it low). Ordering and gate verdict unchanged.
