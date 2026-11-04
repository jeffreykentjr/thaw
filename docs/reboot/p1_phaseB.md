# P1 phase B: paid results

This records the paid batches of `p1_design.md` section 9 as amended
(Amendment 1). The gate arm is `assigned16`: per-agent, messaging on, wake on
message, paused clock, 16 ticks charged per command. Every number comes from the
run records named here.

## B0 (2026-09-23 and 24)

- **Legibility probe.** Luna and Terra both pass, 8 of 8 in each of 2
  repetitions. Record: `rebuttal/runs/reboot_p1_B0_legibility_v1`.
- **Arm selection.** Luna on full vision at N = 16 reached the horizon on 3 of 3
  seeds, with realized team command gaps (both scientists' commands combined) of
  38 to 43 ticks. Record:
  `rebuttal/runs/reboot_p1_B0_armselect_v1`, 4.07 USD.

## B1: Luna (2026-09-24)

- Records: `rebuttal/runs/reboot_p1_B1_{r60_a,r60_b,r60_c,r60_d,open_a,open_b}`,
  six parallel seed blocks.
- Three attempts were stopped at launch and rerun. They are recorded as
  infrastructure failures and not counted.
- Cost: 32.88 USD.

| arm | seeds | mean survival | 95% interval | reached horizon | mean team gap |
|---|---|---|---|---|---|
| FOGR60 (fogged) | 20 | 0.854 | [0.796, 0.912] | 9 | 46.7 |
| FOGOPEN (full vision) | 10 | 1.000 | [1.000, 1.000] | 10 | 43.9 |

The intervals are percentile bootstrap over seeds.

The fogged Luna arm averaged about 0.15 of the horizon less survival than the
full-vision arm under the same assigned per-command charge. Their realized team
gaps also differed. The losses cluster between 0.69 and 0.81; the other seeds
reach the horizon.

Luna's fogged mean is below the 0.95 ceiling and above the 0.3 floor, so B2 (Terra)
runs under the sequential rule.

## B2: Terra

**Interim look after 5 fogged seeds.** Terra reached the horizon on all 5 (mean
1.000), at 12.81 to 13.50 USD per episode, 66.43 USD in all. Realized
team command gaps were 38 to 40 ticks. Neither stop rule applies:

- **Ceiling:** would require both models at 0.95 or above; Luna is 0.854.
- **Futility:** would require Terra within 0.03 of Luna's mean and inside Luna's
  interval; it is neither.

**Final (2026-09-24).** Terra reached the horizon on all 9 fogged seeds and all
3 full-vision seeds. B2 cost 164.10 USD (119.68 fogged, 44.42 control).

## The P1 gate

| model, arm `assigned16` | FOGR60 (fogged) | FOGOPEN (full vision) |
|---|---|---|
| Luna | 0.854 [0.796, 0.912], n = 20 | 1.000 [1.000, 1.000], n = 10 |
| Terra | 1.000 [1.000, 1.000], n = 9 | 1.000 [1.000, 1.000], n = 3 |

- **The gate passes.** The fogged intervals do not overlap: Terra is above Luna
  on the fogged condition.
- **The full-vision criterion passes.** Luna has a full-vision mean of 1.000,
  at or above 0.95, and both models reached the horizon in their full-vision
  samples. Those small controls do not by themselves establish why the fogged
  outcomes differ.
- **Conclusion.** Terra reached the horizon in all nine fogged episodes, while
  Luna reached it in nine of twenty. This is a comparison on this scenario and
  assigned charge, not a general model ranking or a causal explanation.

Scope:
- one condition (the fogged Tight economy at R = 60);
- one arm (assigned 16 ticks per command, per-agent, messaging on);
- two models at reasoning effort low.

Terra sits at the ceiling on both conditions, so this sample does not measure
Terra's fog cost. Seed pairing is nominal: the world has no seed-dependent
randomness, so seeds vary only model sampling.

P1 paid spend to this point: 201.04 USD metered, plus about 0.35 USD
unmetered for the legibility probe.

## B3: descriptive Luna arms (2026-09-24)

- Records: `rebuttal/runs/reboot_p1_B3_{silent_a,silent_b,nowake_a,nowake_b,central_v2a,central_v2b,seat_v2,seatmis_v2}`.
- The first centralized and scripted-seat launches (`central_a/b`, `seat_a/b`)
  hit two runner bugs, fixed on 2026-09-24. They recorded only provider failures
  and cost almost nothing.
- B3 cost 29.34 USD.

All arms run on FOGR60 at the gate cadence. B3 is descriptive and has no pass
rule. Intervals are percentile bootstrap over seeds.

| arm | n | mean survival | 95% interval | mean team gap |
|---|---|---|---|---|
| gate arm: per-agent, messaging, wake on (B1) | 20 | 0.854 | [0.796, 0.912] | 46.7 |
| per-agent, silent | 8 | 0.900 | [0.801, 0.968] | 44.6 |
| per-agent, messaging, wake off | 8 | 0.930 | [0.856, 1.000] | 45.2 |
| Luna seat 0 with scripted `heuristic_comms` seat 1 | 6 | 0.901 | [0.858, 0.944] | 42.0 |
| the same, seat 1 mistaken at rate 0.03 (tick schedule) | 6 | 0.885 | [0.834, 0.940] | 42.5 |
| centralized, 8 ticks per command (nominal team-rate target) | 8 | 0.706 | [0.619, 0.790] | 58.4 |

Reading:

- **Messaging.** The silent and wake-off arms have higher observed means than
  the gate arm, but their intervals overlap. These samples do not establish a
  messaging or wake-on-message effect.
- **Teammates.** The competent scripted teammate and one making mistakes at
  rate 0.03 have similar observed means. The small samples do not establish
  independence from teammate reliability.
- **Architecture.** The centralized arm had lower observed survival under fog:
  0.706 against 0.854 to 0.930 for the per-agent arms. Its realized command
  gap was also larger (58 against about 45), despite the nominal rate target.
  This descriptive comparison mixes architecture and realized cadence; it does
  not establish an architecture-only effect.

**Gap labeling (corrected 2026-09-24).** The "team gap" columns come from the
runner's `realized_mean_gap`. It is measured over the team's combined command
stream, not per scientist; earlier drafts of this file called it per-scientist.
Per-scientist gaps are about twice as large: Luna fogged 94.4 ticks, Terra fogged
76.8 (`p1_readouts.md`). For the centralized arm the two measures coincide, so
comparing its 58 with the per-agent arms' team gaps of about 45 is like for like.

## Why Luna loses under fog (P1 readouts)

Analysis of the paid runs is in `docs/reboot/p1_readouts.md`, with records in
`rebuttal/runs/reboot_p1_readouts_v1`.

- **Zone 4.** Luna's fogged losses are the episodes that never find zone 4. It
  holds the larger CryoCrystal node, 90 units past zone 3 and out of view at
  R = 60, and power is the lane that fails.
  - All 9 wins found zone 4; 10 of the 11 losses never saw it.
  - Survival is 0.981 when zone 4 was seen by tick 12000 and 0.726 when it was
    not.
- **Terra** finds zone 4 in all 9 episodes and explores faster.
- **Messaging** does not change model behavior. Sightings are acted on at the
  placebo rate, and most of Luna's messages are power alarms.
- **Wake on message** does not measurably cost Luna.

The zone 4 link is observational. A Luna arm whose prompt names every zone's
resources would test it; that arm is a candidate follow-up, not part of P1.

## A7: fake-policy reference band at N = 12 to 20 (free)

- Record: `rebuttal/runs/reboot_p1_phaseA_a7_v1`, one deterministic trajectory
  per N.
- Band means (minimum to maximum):

| map | silent | messaging |
|---|---|---|
| FOGOPEN | 0.660 (0.600 to 0.738) | 0.759 (0.644 to 0.869) |
| FOGR60 | 0.612 (0.544 to 0.690) | 0.667 (0.589 to 0.766) |

- Paired band difference, full vision minus fog: 0.047 silent, 0.092 messaging.

Both models do far better than the scripted heuristic under assigned latency:
Luna holds full vision at 1.000 where the fake reference averages 0.66 to 0.76.
The fake heuristic is a weak reference for this arm. It gives a lower bound, not
a tolerance.

## P1 summary

The gate passed, and the ordering is attributed to fog (see the gate section
above). P1 paid spend: 230.38 USD metered, plus about 0.35 USD unmetered, against
the 350 USD plan cap.
