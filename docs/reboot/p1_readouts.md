# P1 readouts: fog and messaging behavior in the paid runs

This is the P1 closeout reading of the phase B traces (B1, B2, B3). The survival
numbers are in `p1_phaseB.md`. This file answers three questions from the traces:

1. What separates Luna's fogged losses from its wins, and what does Terra do
   differently?
2. Does messaging change behavior, even though it does not change survival?
3. Could wake on message cost Luna something?

No paid calls were made for this. Every number comes from
`rebuttal/runs/reboot_p1_readouts_v1/`:

- `p1_readouts_pooled.md` and `.json`: pooled by arm, with intervals.
- `p1_readouts_episodes.json`: one record per episode.
- `per_dir/<batch>/behavioral_readouts.{md,json}`: `behavioral_readouts.py`
  with its fog block, run on each run directory.

They were produced by `tools/experiments/p1_closeout_readouts.py`, which
reads the untracked traces in the `thaw-alt` and `thaw-integrate` checkouts and
calls the readout functions in `fog_readouts.py` and `behavioral_readouts.py`.
Intervals are percentile bootstrap over episodes (10000 resamples). Ratios
pooled across episodes (uptake, duplicates, empty visits) are bootstrapped by
episode.

## The map, briefly

`fog_r60_1x` has seven zones. The outpost is zone 0. Power is the binding lane:
its drain is 0.0082 per tick, against 0.0050 for thermal and 0.0023 for biofilter.
Power runs on CryoCrystal, which sits in two reachable zones:

- zone 3, 95 units east of the outpost, with 80 units at most;
- zone 4, 90 units past zone 3 on the same route, with 120 units at most and the
  fastest regrowth.

Zones 5 and 6 hold nodes that need thaw level 0.5, but this map never thaws, so
those nodes can never be gathered. At R = 60 a scientist at zone 3 cannot see
zone 4, so zone 4 is found only by walking toward it.

## Per-arm readouts

Arms, all on `assigned16` unless noted: Luna fogged (B1, n = 20), Luna full vision
(B1, n = 10), Terra fogged (B2, n = 9), Terra full vision (B2, n = 3), and the
Luna B3 arms (silent, wake off, scripted seat 1 competent and mistaken, and
centralized at 8 ticks per command). No episode was excluded.

### Cadence

| arm | n | survival | team gap | per-scientist gap | scientist spread | charged fraction | commands per episode |
|---|---:|---|---:|---|---:|---|---:|
| Luna fogged | 20 | 0.854 [0.796, 0.912] | 46.7 | 94.4 [90.9, 98.1] | 21.6 | 0.171 [0.166, 0.175] | 329 |
| Luna full vision | 10 | 1.000 | 43.9 | 88.7 [84.3, 94.2] | 22.8 | 0.179 [0.172, 0.185] | 402 |
| Terra fogged | 9 | 1.000 | 39.0 | 76.8 [75.7, 77.9] | 8.8 | 0.199 [0.197, 0.201] | 448 |
| Terra full vision | 3 | 1.000 | 39.4 | 77.7 [75.7, 80.2] | 6.3 | 0.200 [0.195, 0.208] | 451 |
| Luna silent | 8 | 0.900 [0.801, 0.968] | 44.6 | 88.5 [85.8, 91.9] | 11.8 | 0.177 [0.172, 0.182] | 359 |
| Luna wake off | 8 | 0.930 [0.856, 1.000] | 45.2 | 91.8 [89.0, 94.7] | 21.9 | 0.177 [0.173, 0.180] | 371 |
| Luna + scripted seat | 6 | 0.901 [0.858, 0.944] | 42.0 | 85.3 [82.4, 88.1] | 20.9 | 0.190 [0.186, 0.195] | 170 (Luna) |
| Luna + mistaken seat | 6 | 0.885 [0.834, 0.940] | 42.5 | 83.9 [80.8, 86.6] | 10.6 | 0.188 [0.184, 0.193] | 190 (Luna) |
| Luna centralized, 8 | 8 | 0.706 [0.619, 0.790] | 58.4 | 118.5 [110.1, 127.8] | 25.4 | 0.137 [0.129, 0.144] | 220 |

- **Team gap** is the summary field `realized_mean_gap`. The runner computes it
  over the team's combined sequence of charged commands, so it is a team gap.
  `p1_phaseB.md` and the B0 arm-selection entry call it a per-scientist gap.
  The per-scientist gap is about twice as large.
- **Per-scientist gap** is each scientist's mean ticks between its own charged
  commands, averaged over the two scientists.
- **Scientist spread** is the difference between the two scientists' gaps.
- **Charged fraction** is assigned-latency ticks per controller over the ticks
  survived: two controllers per-agent, one centralized.
- Commands include sends, which are charged 16 ticks like any other command.

### Fog

| arm | coverage at 1000 | at 2000 | at 4000 | zone 3 first seen | zone 4 found by 12000 | zone 4 first seen | empty visits | duplicate rate |
|---|---|---:|---:|---:|---:|---|---|---|
| Luna fogged | 0.507 [0.479, 0.536] | 0.664 | 0.743 | 1078 | 10 of 20 | 6981 (10 never) | 0.118 [0.096, 0.138] | 0.084 [0.059, 0.109] |
| Terra fogged | 0.556 [0.508, 0.603] | 0.794 | 0.841 | 975 | 9 of 9 | 5370 | 0.089 [0.071, 0.107] | 0.064 [0.032, 0.097] |
| Luna silent | 0.429 | 0.571 | 0.589 | 1432 | 5 of 8 | 8760 (3 never) | 0.117 [0.096, 0.140] | 0.107 [0.064, 0.151] |
| Luna wake off | 0.482 [0.446, 0.536] | 0.661 | 0.714 | 1094 | 6 of 8 | 5992 (2 never) | 0.094 [0.076, 0.116] | 0.097 [0.066, 0.136] |
| Luna + scripted seat | 0.571 | 0.857 | 0.857 | 1118 | 0 of 6 | 13226 (5 never) | 0.083 [0.060, 0.107] | 0.024 [0.010, 0.040] |
| Luna + mistaken seat | 0.595 | 0.762 | 0.857 | 688 | 4 of 6 | 7260 (2 never) | 0.202 [0.150, 0.257] | 0.036 [0.012, 0.060] |
| Luna centralized | 0.554 | 0.643 | 0.679 | 1013 | 1 of 8 | 2083 (7 never) | 0.067 [0.040, 0.094] | 0.000 |

Coverage is the share of the seven zones seen by the team. Under full vision
every zone is seen at tick 1, and both models then gather at zone 4 in every
episode, first at a mean of tick 3855 (Luna) and 5271 (Terra).

- **Empty visits** are `fog_readouts.dry_arrivals`: move decisions to a
  non-outpost zone whose track reaches the zone, with no accepted gather
  there before the scientist leaves. Most empty visits are to zones 5 and 6:
  52 of 77 in the Luna gate arm, 23 of 30 for Terra. Both models spend 2 to 3
  trips per episode on nodes they can see but cannot gather.
- **The first version of this record could not use `dry_arrivals` or
  `revisit_efficiency`.** They read 0.000 to 0.004 and 0.99 to 1.00 in every
  arm, by construction:
  - The sim's metrics log keeps a scientist's last `action_type` until its next
    command lands, so a scientist that arrives, looks and leaves never showed
    a stop, and the readouts never counted the visit as an arrival.
  - On an LLM trace a move counted as a trip for a gather only when the next
    decision was a gather.

  `fog_readouts.py` now takes the arrival from positions: a trip arrives when
  the track reaches its target zone, and a stay counts for revisit efficiency
  when the scientist holds still in it. A trip with no known wanted type counts
  as wanting any type. The empty-visit counts come from that code, and they are
  the same counts the first version computed separately in
  `p1_closeout_readouts.py`. Dry arrivals now equal empty visits in every arm.
  Revisit efficiency now reads 0.80 (mistaken seat) to 0.93 (centralized): 0.88
  [0.86, 0.90] for Luna fogged, 0.91 [0.89, 0.93] for Terra fogged, and 0.99
  and 1.00 under full vision.
- **Sighting to gather.** The median across the episode medians is 247 ticks
  for Luna fogged and 146 for Terra. Under full vision the readout measures the
  time to a node's first gather from tick 1, so it is not comparable.
- **Bandwidth** is never binding: 1 to 3 percent of available units used, and
  no tick at zero budget in any arm.

### Lanes

| arm | CryoCrystal gathers per 1000 ticks | at zone 3, per episode | at zone 4, per episode | power offline ticks | first lane offline |
|---|---|---:|---:|---:|---|
| Luna fogged | 2.59 [2.42, 2.77] | 28.8 | 11.9 | 792 | power in 15 of 20 |
| Luna full vision | 3.20 [3.08, 3.32] | 26.7 | 30.9 | 0 | none |
| Terra fogged | 3.30 [3.22, 3.36] | 28.1 | 31.3 | 0 | none |
| Terra full vision | 3.35 [3.33, 3.39] | 28.0 | 32.3 | 0 | none |
| Luna silent | 2.84 [2.56, 3.08] | 30.5 | 16.2 | 436 | power in 5 of 8 |
| Luna wake off | 2.87 [2.56, 3.15] | 27.8 | 21.1 | 280 | power in 2 of 8 |
| Luna + scripted seat | 3.29 [3.15, 3.43] | 51.8 | 1.7 | 1057 | power in 6 of 6 |
| Luna + mistaken seat | 3.01 [2.82, 3.19] | 41.5 | 6.5 | 792 | power 5, thermal 1 |
| Luna centralized | 2.04 [1.84, 2.26] | 23.6 | 2.9 | 1287 | power in 8 of 8 |

Thermal and biofilter go offline only in the mistaken-seat arm. Power is the
first lane offline in every loss, except one mistaken-seat episode where thermal
went first.

### Messaging

| arm | messages per episode | by kind, per episode | delivered | sightings taken up | claims taken up |
|---|---|---|---|---|---|
| Luna fogged | 9.7 [7.6, 11.7] | note 8.0, sighting 0.9, claim 0.7 | all | 1 of 18 (placebo 0.077) | 14 of 14 (placebo 1.000) |
| Luna full vision | 3.8 [1.9, 6.0] | claim 2.6, note 1.2 | 3.7 (0.1 out of range) | none rendered | 20 of 26 (placebo 0.916) |
| Terra fogged | 14.3 [8.2, 20.4] | note 7.1, claim 5.2, sighting 2.0 | 14.1 (0.2 out of range) | 0 of 17 (placebo 0.062) | 47 of 47 (placebo 0.890) |
| Terra full vision | 5.0 [1.0, 10.0] | claim 2.7, note 2.3 | all | none rendered | 6 of 8 (placebo 0.571) |
| Luna wake off | 6.6 [4.0, 9.2] | note 5.4, sighting 1.2 | all | 0 of 10 (placebo 0.000) | none rendered |
| Luna + scripted seat | 39.0 [37.7, 40.3] | claim 20.8, sighting 14.5, note 3.7 | all | 1 of 87 (placebo 0.007) | 124 of 125 (placebo 0.971) |
| Luna + mistaken seat | 46.7 [40.7, 52.2] | sighting 24.5, claim 16.3, note 5.8 | all | 4 of 147 (placebo 0.022) | 98 of 98 (placebo 0.962) |

Uptake follows `p1_design.md` section 6. A sighting is taken up when the
recipient's first move within 120 ticks goes to the sighted zone. A claim is
taken up when the recipient makes no move toward that zone and type in the same
window.

The claim placebo sits near 1.0 because a recipient rarely heads for any one
zone within 120 ticks. So claim uptake cannot show an effect on these runs, and
the sighting rows are the informative ones.

What the models say:
- **Luna.** Of 196 send turns in the gate arm, 163 are notes, and 157 of the notes are
  about power: status reports, and pleas like "Power critical 7.9. Do you have
  FuelRods to deposit now?". 82 of the 196 turns went out with the power buffer below
  10.
- **Terra.** Of 97 send turns (some carry two messages), 47 are claims, which mostly split the lanes early.
  Only 2 went out with power below 10.

### Wakes

| arm | wakes per episode | ticks cut per episode | waiting in | scientist was | first turn after the wake | charged | replaced an action in flight |
|---|---|---:|---|---|---|---:|---:|
| Luna fogged | 7.5 [5.9, 9.2] | 1117 | wait_for 78, advance_ticks 73 | moving 69, idle 55, processing 15, gathering 12 | waited again 107, move 33, send 10, deposit 1 | 44 of 151 | 3 |
| Luna full vision | 2.5 [1.1, 4.2] | 654 | wait_for 18, advance_ticks 7 | moving 18, idle 4, other 3 | waited again 19, move 3, send 3 | 6 of 25 | 1 |
| Terra fogged | 7.3 [3.7, 11.0] | 1541 | wait_for 47, advance_ticks 19 | moving 49, processing 10, idle 5, gathering 2 | waited again 51, move 9, send 6 | 15 of 66 | 7 |
| Luna + scripted seat | 28.8 [27.7, 30.0] | 7976 | wait_for 131, advance_ticks 42 | moving 118, idle 25, other 30 | waited again 163, move 7, other 3 | 9 of 173 | 3 |
| Luna + mistaken seat | 37.3 [32.5, 41.8] | 11259 | wait_for 183, advance_ticks 41 | moving 161, idle 28, other 35 | waited again 207, move 12, other 5 | 17 of 224 | 4 |

- **Ticks cut** is the sum over wakes of the waiting ticks left in the call the
  wake interrupted.
- **Scientist was** is the scientist's action in the sim's metrics log at the
  wake tick. "Idle" means no action.
- **Replaced an action in flight** means the post-wake command landed while the
  scientist was still moving, gathering or processing.

## (1) What separates Luna's fogged losses from its wins

**Finding zone 4.** Survival by whether the team had seen zone 4 by tick 12000.
Tick 12000 is earlier than any loss's end, so every episode is scored on the
same window.

| arm | zone 4 found: n, survival | not found: n, survival |
|---|---|---|
| Luna fogged (gate) | 10, 0.981 | 10, 0.726 |
| Luna silent | 5, 1.000 | 3, 0.733 |
| Luna wake off | 6, 1.000 | 2, 0.719 |
| Luna centralized | 1, 0.929 | 7, 0.674 |
| Luna + scripted seat | 0, - | 6, 0.901 |
| Luna + mistaken seat | 4, 0.903 | 2, 0.848 |
| Terra fogged | 9, 1.000 | 0, - |

In the gate arm, every one of the 9 wins found zone 4, and 10 of the 11 losses
never saw it. The eleventh loss (seed 19, survival 0.814) found it at tick
10682, after power had already started to fail. In the three arms where both
seats are Luna (n = 36), all 20 wins found zone 4 and 15 of 16 losses did not.

Wins against losses in the gate arm (wins minus losses, 95% interval):

- CryoCrystal gathers at zone 4: 25.1 against 1.2 per episode, +23.9
  [+20.2, +27.1]. Gathers at zone 3 do not differ: 28.3 against 29.1, -0.8
  [-3.1, +1.5].
- Power gather rate: +0.68 [+0.51, +0.86] per 1000 ticks. Thermal and biofilter
  rates do not differ.
- Power offline: 352 against 1153 ticks, -800 [-1063, -515]. Power is the first
  lane offline in all 11 losses.
- Coverage by tick does not differ: +0.001 [-0.059, +0.062] at 1000 and +0.006
  [-0.107, +0.121] at 4000. Losses see as many zones as wins, but in the wrong
  direction: they walk to the locked zones 5 and 6 (2.8 against 2.3 trips per
  episode) and not past zone 3.
- Zone 3 is found at the same time (1068 against 1087) and harvested at the same
  rate. The difference is whether a scientist walks on from zone 3 to zone 4.
- The per-scientist gap, charged fraction and duplicate rate do not differ.
- Losses send more messages (11.5 against 7.4) and get more wakes (9.1 against
  5.7), both with intervals clear of zero. The messages are power emergencies,
  so this follows the loss rather than causing it.

The mechanism is one lane starving for one piece of undiscovered map. Zone 3's
regrowth alone cannot hold power over 18000 ticks. A team that does not find
zone 4 runs power down to zero at about tick 11800 and loses at 0.69 to 0.77 of
the horizon, which is where `p1_phaseB.md` found the losses clustered.

With full vision, Luna reaches zone 4 in all 10 episodes (31 gathers there per
episode) and holds. The fog cost at matched cadence is therefore almost entirely
a discovery failure: in half the episodes Luna never explores one route segment,
and the game does not forgive it.

The scripted-seat arms are the exception that shows the margin. The
`heuristic_comms` seat almost never goes to zone 4, but it harvests zone 3 hard
(52 gathers per episode against 29). That team loses late, at 0.90, instead of
at 0.73.

**What Terra does differently.** Terra fogged against Luna fogged:

- **Terra finds zone 4 in all 9 episodes**, against 10 of 20 for Luna. It
  gathers 31.3 CryoCrystal there per episode (+19.4 [+13.7, +25.0]), as many as
  under full vision (32.3). Its power gather rate, 3.30, equals its full-vision
  rate.
- **It explores faster**: coverage +0.129 [+0.063, +0.191] at tick 2000 and
  +0.098 [+0.022, +0.173] at 4000. Terra also walks into the locked zones (2.7
  trips per episode). Its exploration is broader, and it does not skip the zone
  4 segment.
- **It commands more often and more evenly.** Its per-scientist gap is 76.8
  against 94.4, with 448 commands per episode against 329, so its charged
  fraction is higher (0.199 against 0.171). The spread between its two
  scientists is 8.8 ticks against Luna's 21.6. Paying more of the same assigned
  latency does not hurt it.
- **It uses the channel to split lanes**, not to report crises: 5.2 claims per
  episode against 0.7, and 2 of 97 send turns made at low power against 82 of 196.

Fog does not change Terra's behavior in any readout that matters for survival.
It changes Luna's in exactly one.

## (2) Does messaging change behavior?

On the models, mostly no.

- **Uptake is at the placebo rate.**
  - Sightings: Luna 1 of 18 (placebo 0.077), Terra 0 of 17 (placebo 0.062),
    and Luna with a scripted seat 1 of 87 and 4 of 147 (placebo 0.007 and
    0.022). A sighting almost never redirects the recipient's next move.
  - Claims read 1.000 against placebos of 0.89 to 1.00, which cannot show an
    effect on this map.
  - Terra's pooled uptake above placebo, +0.065 [+0.014, +0.176], comes
    entirely from claims and is within the claim placebo's noise.

  This matches the scripted witness in phase A, where uptake also sat at the
  placebo rate.
- **Duplicate trips.**
  - Luna gate arm 0.084 [0.059, 0.109], silent 0.107 [0.064, 0.151], wake off
    0.097 [0.066, 0.136]. Silent minus gate is +0.026 [-0.024, +0.075]: no
    detectable effect.
  - The scripted seat's claims do cut duplicates: 0.024 [0.010, 0.040] against
    0.084, -0.061 [-0.091, -0.030]. So the channel can prevent duplicate trips
    when a sender claims systematically. The Luna pairs do not.
- **Discovery.** Messaging does not spread the one discovery that matters.
  - In the gate arm, zone 4 was found by only one scientist in 4 of the 10
    episodes that found it. The finder sent a zone 4 sighting in 2 of those
    10, and the teammate followed within 120 ticks once (seed 4).
  - Silent Luna finds zone 4 at about the gate arm's rate: 5 of 8 against 10
    of 20.
  - Silent coverage is lower (-0.154 [-0.214, -0.089] at tick 4000), but the
    missing zones are the locked zones 5 and 6.
- **What does change.** The channel carries Luna's alarms, and the alarms wake
  the teammate. Messages and wakes both rise in the losing episodes because the
  losing team is in a power crisis. That is behavior, but not coordination that
  changes an outcome.

## (3) Could wake on message cost Luna?

Unlikely. The difference in survival between the gate arm (0.854) and wake off
(0.930) is accounted for by which episodes found zone 4, and the wake's own cost
is small.

- **What the wakes interrupt.**
  - Luna fogged gets 7.5 wakes per episode (151 over 20 episodes).
  - The woken scientist was usually moving (69) or idle in `advance_ticks`
    (55), and less often processing (15) or gathering (12).
  - In 107 of 151 wakes (71 percent), the model's next turn was to wait again.
    Under the paused clock that costs one model call and no sim time.
  - 44 wakes were followed by a charged command: 33 moves, 10 sends and 1
    deposit. That is about 35 charged ticks per episode against about 15000
    ticks survived by each scientist.
  - Only 3 of the 151 wakes led to a command that replaced an action still in
    flight.
  - Many wakes from `advance_ticks` land on an idle scientist and let it act
    sooner, which helps rather than hurts.
- **Cadence is unchanged.**
  - Per-scientist gap: wake on 94.4, wake off 91.8.
  - Charged fraction: 0.171 against 0.177. Model turns per episode: 603
    against 663.
- **Survival conditional on finding zone 4 is the same.** With zone 4 found:
  0.981 wake on (n = 10) and 1.000 wake off (n = 6). Without it: 0.726 and
  0.719. The arm means differ because 6 of 8 wake-off episodes found zone 4,
  against 10 of 20 in the gate arm. With samples this small, that difference in
  the rate of finding zone 4 fits chance (+0.25, interval spanning zero).
- **Wakes do track losses.** They follow the power alarms, so a losing team gets
  more of them (9.1 against 5.7 per episode). This is a consequence of the
  crisis, not its cause.

The one unmeasured cost is wall time and spend: each wake is a model call. At
7.5 per episode on about 600 turns, that is about 1 percent.

## Limits

- The win and loss comparisons are observational. Seeds vary only model sampling,
  so the zone 4 split is the model's own choice. Nothing here proves that
  directing Luna to zone 4 would save it. A cheap check would be a Luna fogged
  arm whose prompt names every zone's resource type. That test is not in the P1
  plan.
- The arms are small (n = 3 to 20), and the B3 arms have 6 to 8 episodes.
- Empty visits count arrivals at the zone center only (within 0.25 units). A
  scientist that turns back before reaching the zone is not counted.
- `realized_mean_gap` is a team gap. The per-scientist figures above come from
  the traces.
