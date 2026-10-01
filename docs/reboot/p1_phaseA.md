# P1 phase A: scripted fog and messaging results

This is the free scripted phase of `p1_design.md` section 9. Every number here
comes from the run records named below. Nothing here comes from a paid run.

## Verdicts (v2, 2026-09-23)

| check | cadence | result | verdict |
|---|---|---|---|
| A2: oracle holds, oracle gap above zero | global K = 16 | oracle median 1.000; gap +0.031 [+0.015, +0.048] | PASS |
| A2 | per-scientist K = 32 | oracle median 0.982; gap +0.114 [+0.085, +0.141] | PASS |
| A3: comms minus mem above zero | global K = 16 | -0.000 [-0.027, +0.025] | FAIL |
| A3 | per-scientist K = 32 | +0.002 [-0.026, +0.030] | FAIL |
| A4: comms minus mem on FOGOPEN inside [-0.02, 0.02] (90% interval) | both | 0 on every seed | PASS |
| A5: error survival at mistake rate 0.03, both pairs reported | both | no comms and mem difference, competent or mistaken | reported (see below) |

The oracle gap holds at both declared cadences, so the fogged Tight economy stays
the P1 map. The scripted channel does not beat silent memory at either cadence.
The first pass's A3 result was a 10-seed accident. Under the spec, card A1 records
that the scripted channel does not help on this condition, and phase B still runs.

## Setup

- Build: `reboot/manifesto` at `6b9c7177` (the tick mistake schedule added) and
  `d9f1a77e` (the summarizer), release `thaw-sim` built from that tree. The
  manifests record the binary's sha256.
- Configs: the committed `fog_open_1x` and `fog_r60_1x` (level ids FOGOPEN and
  FOGR60), with `perception_noise_range = 10000` in effect.
- All cells ran through `tools/experiments/run_level_matrix.py --family fog`, at
  seeds 1 to 30 and jitter CV 0.5: 2040 episodes, no infrastructure failures, in
  about 2 hours wall on a shared 8-core machine.
- Records, each with `summary.jsonl`, the manifests, `run_status.json`,
  `SHA256SUMS` and `analysis/behavioral_readouts.md`:

  | record | cells |
  |---|---|
  | `rebuttal/runs/reboot_p1_phaseA_calib_global_v2` | `heuristic_mem` on FOGOPEN and FOGR60, `heuristic_shared` on FOGR60, global K in {8, 12, 16, 20, 24, 32} |
  | `rebuttal/runs/reboot_p1_phaseA_calib_pa_v2` | the same three, per-scientist K in {16, 24, 32, 48} |
  | `rebuttal/runs/reboot_p1_phaseA_comms_k16_v2` | `heuristic_comms` on FOGOPEN and FOGR60, `heuristic_shared` on FOGOPEN, global K = 16 |
  | `rebuttal/runs/reboot_p1_phaseA_comms_pa32_v2` | the same, per-scientist K = 32 |
  | `rebuttal/runs/reboot_p1_phaseA_errsurv_k16_v2` | `heuristic_mem` and `heuristic_comms` mistake variants on FOGOPEN and FOGR60, global K = 16 |
  | `rebuttal/runs/reboot_p1_phaseA_errsurv_pa32_v2` | the same, per-scientist K = 32 |

- The messaging witness pairs its comms cells with the `heuristic_mem` and
  `heuristic_shared` cells of the calibration records, which are the same
  conditions at the same seeds.
- `docs/reboot/p1_probes/phaseA_v2/summarize_phaseA.py` computes every table
  below, and its output is `docs/reboot/p1_probes/phaseA_v2/summary.txt`.
  Intervals are 95 percent percentile bootstraps over seeds, 10,000 resamples
  with RNG seed 0, the same as the WP2 calibration.
- Traces, metrics logs and action logs are not in the repository.

**The build and the noise setting changed nothing.** Every cell that the first
pass or the WP2 calibration also ran gives the same survival on every shared seed,
bit for bit. That covers `heuristic_mem`, `heuristic_shared`, `heuristic_comms`
and the `_mis` cells. The fogged members now apply `perception_noise_range =
10000` (the sim test `messaging_tests.rs` covers it). At R = 60 a scientist sees
only nodes close to it, where the noise is small under either setting, and
evidently no scripted decision crosses a threshold because of it. These runs do
not show that the estimates a model reads changed; a direct look at observations
would. The v1 numbers therefore did not move. What
changed is the seed count: seeds 11 to 30 overturned the 10-seed A3 result.

## Calibration and A2

Survival fraction by cadence, means over 30 seeds (medians in brackets where the
D8-v3 walk uses them):

| global K | oracle (mem, FOGOPEN) | blind (mem, FOGR60) | shared (FOGR60) | oracle minus blind | shared minus blind |
|---|---|---|---|---|---|
| 8 | 1.000 | 1.000 | 1.000 | 0 on every seed | 0 on every seed |
| 12 | 1.000 | 1.000 | 1.000 | 0 on every seed | 0 on every seed |
| 16 | 1.000 (1.000) | 0.969 (1.000) | 0.998 | +0.031 [+0.015, +0.048] | +0.029 [+0.012, +0.047] |
| 20 | 0.976 (1.000) | 0.875 (0.888) | 0.955 | +0.101 [+0.076, +0.126] | +0.080 [+0.053, +0.108] |
| 24 | 0.914 (0.932) | 0.734 (0.685) | 0.875 | +0.180 [+0.148, +0.210] | +0.142 [+0.115, +0.166] |
| 32 | 0.689 (0.685) | 0.550 (0.557) | 0.723 | +0.139 [+0.125, +0.154] | +0.173 [+0.154, +0.193] |

| per-scientist K | oracle | blind | shared | oracle minus blind | shared minus blind |
|---|---|---|---|---|---|
| 16 | 1.000 (1.000) | 0.997 (1.000) | 1.000 | +0.003 [+0.000, +0.009] | +0.003 [+0.000, +0.009] |
| 24 | 1.000 (1.000) | 0.969 (0.997) | 0.991 | +0.030 [+0.015, +0.047] | +0.022 [+0.003, +0.042] |
| 32 | 0.954 (0.982) | 0.840 (0.832) | 0.897 | +0.114 [+0.085, +0.141] | +0.057 [+0.038, +0.076] |
| 48 | 0.737 (0.723) | 0.611 (0.610) | 0.714 | +0.126 [+0.110, +0.142] | +0.103 [+0.088, +0.118] |

D8-v3 tolerances, in command-gap ticks on the nominal K axis, with 95 percent
seed-bootstrap intervals (`tools/paper/compute_tolerance.py`, used read-only).
Every bootstrap replicate is defined:

| controller | global | per scientist |
|---|---|---|
| oracle | 25.03 [23.80, 25.51] | 37.08 [35.33, 38.33] |
| blind | 19.58 [18.45, 20.08] | 28.71 [27.99, 30.26] |
| shared | 22.86 [22.45, 23.75] | 31.66 [31.20, 33.14] |

**A2 passes at both cadences.** At global K = 16 the oracle wins on all 30 seeds
and the gap's interval is above zero. At per-scientist K = 32 the oracle's median
is 0.982, at or above the 0.9 line, and the gap is +0.114 [+0.085, +0.141]. Fog
costs the blind team about 5.5 ticks of tolerance on the global gate and about
8.4 on the per-scientist gate. The WP2 tables are unchanged, and step 4 of
section 3.6 stands.

`fog_readouts.py` reports a smaller tolerance shift: 1.8 ticks global and 2.7 per
scientist. It interpolates on the realized median command gap, where the table
above uses the nominal K, so the two numbers measure on different axes. The
card should name the axis it quotes.

## A3 and A4: the messaging witness

| cell | global K = 16 | per-scientist K = 32 |
|---|---|---|
| oracle (`heuristic_mem`, FOGOPEN) | 1.000 | 0.954 [0.935, 0.971] |
| `heuristic_shared`, FOGR60 | 0.998 [0.996, 1.000] | 0.897 [0.889, 0.905] |
| `heuristic_comms`, FOGR60 | 0.969 [0.950, 0.987] | 0.842 [0.822, 0.861] |
| `heuristic_mem`, FOGR60 | 0.969 [0.952, 0.985] | 0.840 [0.824, 0.857] |

| seed-paired difference | K = 16 | K = 32 per scientist |
|---|---|---|
| comms minus mem, FOGR60 (A3) | -0.000 [-0.027, +0.025] | +0.002 [-0.026, +0.030] |
| shared minus comms, FOGR60 | +0.029 [+0.011, +0.049] | +0.055 [+0.035, +0.076] |
| comms oracle gap (FOGOPEN minus FOGR60) | +0.031 [+0.013, +0.050] | +0.112 [+0.084, +0.140] |
| comms minus mem, FOGOPEN (A4), 90% interval | 0 on every seed | 0 on every seed |

**A3 fails at both cadences.** The channel recovers none of the fog gap, while
free shared memory recovers all of it at K = 16 and half of it at per-scientist
K = 32. At the gate cadence the effect differs by seed range:

| seeds | comms minus mem, per-scientist K = 32 |
|---|---|
| 1 to 10 (the first pass) | +0.069 [+0.035, +0.100] |
| 11 to 30 | -0.032 [-0.061, -0.003] |
| 1 to 30 | +0.002 [-0.026, +0.030] |

Both 10-seed and 20-seed intervals exclude zero, in opposite directions. The
channel changes each trajectory enough that the seed outcomes are close to a coin
flip, and a 10-seed bootstrap does not show that. The phase B pilot should keep
this in mind when it sizes seeds.

**A4 passes.** Under full vision comms and mem give the same survival on every
seed at both cadences. The same holds for every mistake variant on FOGOPEN.
`heuristic_shared` on FOGOPEN also equals the oracle on every seed.

**Mechanism.** From the fog readouts, medians over episodes:

| cell | duplicate-trip rate | message uptake | placebo uptake | revisit efficiency |
|---|---|---|---|---|
| mem, K = 16 | 0.050 | | | 0.900 |
| comms, K = 16 | 0.000 | 0.562 | 0.552 | 0.900 |
| mem, per-scientist K = 32 | 0.065 | | | 0.869 |
| comms, per-scientist K = 32 | 0.000 | 0.524 | 0.505 | 0.871 |
| shared, per-scientist K = 32 | 0.000 | | | 0.938 |

The first pass's mechanism holds: claims remove duplicate trips, and sightings do
not redirect moves, because uptake sits at the placebo rate. The new finding is
that removing duplicate trips does not buy survival here. Revisit efficiency is
unchanged. What shared memory has and the channel lacks is early map knowledge:
shared memory covers 0.71 to 0.86 of the zones by tick 1000, comms covers
0.57, and a lone memory 0.29 to 0.43. Sightings arrive, but the receiving scientist's
exploration rule does not use them to skip zones.

## A5: error survival

Scientist 1 errs with the seeded-mistake teammate at rate 0.03 and at rate 0.1,
under two schedules:

- **turn** (the first pass, and still the default): one draw per decision turn.
- **tick** (new, `heuristic_agent --mistake-schedule tick`): the mistake times
  are fixed per seed before the episode, as a per-tick Bernoulli process with
  hazard rate / 64, drawn from their own stream. Each mistake is taken at
  scientist 1's next decision turn.

The 64 is `FOG_MISTAKE_TURN_TICKS` in the runner. It is the measured mean
interval between scientist 1's turns for competent mem and comms at both gate
cadences, which range from 52 to 76 ticks. With the tick schedule, mem and comms
at a seed face the same mistake times even after their trajectories diverge.

Survival means; the difference is seed paired:

| cadence, level | variant | mem | comms | comms minus mem |
|---|---|---|---|---|
| K = 16, FOGR60 | competent | 0.969 | 0.969 | -0.000 [-0.027, +0.025] |
| | 0.03 turn | 0.816 | 0.809 | -0.007 [-0.034, +0.018] |
| | 0.03 tick | 0.686 | 0.703 | +0.017 [-0.061, +0.097] |
| | 0.1 turn | 0.438 | 0.383 | -0.055 [-0.093, -0.023] |
| | 0.1 tick | 0.377 | 0.368 | -0.009 [-0.034, +0.017] |
| per-scientist K = 32, FOGR60 | competent | 0.840 | 0.842 | +0.002 [-0.026, +0.030] |
| | 0.03 turn | 0.718 | 0.691 | -0.027 [-0.081, +0.014] |
| | 0.03 tick | 0.611 | 0.599 | -0.012 [-0.068, +0.043] |
| | 0.1 turn | 0.426 | 0.367 | -0.059 [-0.095, -0.029] |
| | 0.1 tick | 0.354 | 0.347 | -0.007 [-0.033, +0.018] |

On FOGOPEN, mem and comms are equal on every seed in every variant. At rate 0.03
the mistakes cost 0.12 to 0.16 of the horizon under the turn schedule and 0.22 to
0.28 under the tick schedule, so 0.03 is a usable operating point, where 0.1
collapses every team to between 0.31 and 0.44.

Reading:

- **At rate 0.03, neither schedule shows a difference between comms and mem.**
  There is no ordering to flip. The channel does not help with a competent
  teammate and does not hurt with a mistaken one. A5's report for card A1 is that
  the scripted channel's value does not depend on teammate reliability, because
  it has no value to lose on this condition.
- **The first pass's "the channel hurts with a mistaken teammate" is an artifact of
  the turn schedule.** At rate 0.1 the turn schedule gives -0.055 and -0.059, both
  intervals below zero. With the mistake times fixed, the difference is -0.009
  and -0.007, with intervals across zero. Under the turn schedule, comms and mem
  at one seed draw different mistakes at different times once they diverge. The
  mistake counts per 1000 ticks match (0.82 against 0.86), so the bias does not
  come from comms facing more mistakes. What makes the turn schedule's draws
  worse for comms is not identified. The tick schedule removes it.
- **The tick schedule is harsher than its nominal rate.** A mistaken move is a
  long trip, so a mistaken scientist takes fewer turns than the 64-tick nominal.
  Measured from the action logs, the realized rate per turn is 0.037 to 0.045 at
  nominal 0.03 and 0.17 to 0.21 at nominal 0.1. Per 1000 ticks the tick schedule
  gives 0.42 to 0.45 mistakes at 0.03, against 0.31 to 0.35 for the turn schedule.
  Comparisons across schedules should therefore use mistakes per 1000 ticks, not
  the nominal rate.

## Other findings

- At global K = 32 shared memory beats full vision: oracle minus shared is
  -0.034 [-0.055, -0.014]. Why is not established; one candidate is that full
  vision sends both scientists after the same visible targets. The full-vision
  heuristic is therefore not an upper bound for every controller at every
  cadence. Only the gate cadences matter for P1, and there
  the oracle is on top.
- The fogged blind team's curve starts falling between K = 16 and K = 20 on the
  global gate, and between 24 and 32 per scientist. The gate cadences sit at the
  start of the fall, where the gap is small (global) or moderate (per scientist).

## Decisions for the coordinator

1. A3 fails, so card A1 records that the scripted channel does not help on the
   fogged Tight economy. The status board's WP3 line ("comms recovers half the
   fog gap at per-scientist K = 32") is from the 10-seed pass and should be
   corrected.
2. Whether to keep `FOG_MISTAKE_TURN_TICKS = 64`, or recalibrate so the tick
   schedule's realized rate matches the turn schedule's (about 90 ticks). The
   comms-mem comparison does not depend on it.
3. For the LLM error-survival pairing, the tick schedule is the fair one, because
   an LLM seat and a scripted seat diverge from the first turn. WP4's mixed-seat
   runner should use it.

## Earlier passes

- v1 of this record used `rebuttal/runs/reboot_p1_phaseA_comms_k16_v1` and
  `..._comms_pa32_v1` (seeds 1 to 10, configs from `wip/p1-wp2` before the merge).
  It reported A3 passing at per-scientist K = 32 (+0.069 [+0.035, +0.100]) and the
  channel hurting with a mistaken teammate at rate 0.1. Its survival values are
  reproduced exactly by v2. Seeds 11 to 30 reverse the first result, and the
  second disappears once the mistake times are fixed.
- The WP2 calibration (`docs/reboot/p1_probes/calib/`, pre-WP1 sim) is also
  reproduced exactly, and its tables and tolerances above are unchanged.

## Still to run

- The legibility probe, which gates the paid phase.
- A6, the fake-policy comms parity check, which needs WP4.

## Coordinator decisions on v2 (2026-09-23)

- A3 failed. Card A1 records that on the fogged Tight economy the scripted
  channel removes duplicate trips but buys no survival. Phase B runs as specified:
  the gate tests fog ordering at matched cadence, and messaging is not on trial.
- The earlier summaries saying "messaging recovers half the fog gap" and "the
  channel hurts with a mistaken teammate" are withdrawn. The status board is
  corrected.
- Mixed LLM and scripted seats use the tick mistake schedule
  (`--mistake-schedule tick`), because those seats diverge from the first turn.
- `FOG_MISTAKE_TURN_TICKS` stays at 64. Comparisons across schedules are made in
  mistakes per 1000 ticks, not by the nominal rate.
- Tolerance shifts are quoted on the nominal K axis, which is the gate's axis.
  `fog_readouts.py`'s realized-gap figures are labeled as such wherever they
  appear.

