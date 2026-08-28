# Phase 3 R1: recalibrating the economy level (L1-fast)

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

## 5. LLM confirmation

DIRECTIONAL result (n=3 seeds per condition, paused) -- the full 10-seed run
was blocked mid-campaign by an expired AWS SSO token (Bedrock bearer-token
minting needs a live SSO login; the config and pipeline are unaffected). The
direction is unambiguous; the full 10-seed confirmation is a follow-up once
the SSO token is refreshed (rebuttal/runs/phase3_r1_smoke).

Recalibrated L1 (lambda 1.20), paused, vs the scripted baselines and the phase-2
references:

| controller | median S at SUT cadence | power_gather_rate | reads as |
|---|---|---|---|
| DP roofline (K=1..8) | 1.00 | n/a | holds with margin -- certified solvable |
| heuristic (gap ~8) | ~0.82 | n/a | economy challenges the greedy baseline |
| Terra paused (n=3) | 0.82 (0.80/0.82/0.84) | 13.9 | ~matches the heuristic; economy costs it ~18% |
| Luna paused (n=2, 1 provider_failure) | 0.34 (0.34/0.34) | 4.9 | collapses -- supply far below demand |

References: L0-fast Terra 1.00 (holds) / Luna 0.52; pre-R1 L1-fast (lambda 1.30)
Terra 0.73 / Luna 0.37.

The R1 gate is met directionally: the economy axis discriminates cleanly at the
SUT cadence -- a non-saturated spread (DP 1.00 > heuristic approx Terra 0.82 >
Luna 0.34), with the level CERTIFIED holdable there (the DP roofline holds), so
the LLM shortfall is a capability result, not "too hard at this cadence." And
it is a genuinely different signal from L0: where the cadence-fair L0 lets the
strong model hold outright, the economy escalation costs even Terra ~18%
(dropping it to the greedy baseline's level) while collapsing the weak model.
The power-supply-vs-demand readout gives the mechanism: Terra supplies the
binding lane at ~2.8x Luna's rate (13.9 vs 4.9 per 1000 ticks), and the
recalibrated demand sits between the two, so the strong model nearly holds and
the weak one starves.

Follow-up (pending SSO refresh): the full L1 x {terra, luna} x {paused, rt} x
10 seeds run (batch phase3_r1_v1), to firm the medians and add the latency arm.
