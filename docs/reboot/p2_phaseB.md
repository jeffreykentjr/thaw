# P2 phase B: paid results

Phase B of `p2_design.md` section 7, run 2026-09-24 and 25 under Amendments 1
to 4 of that spec. GPT-5.6 Luna on every card it could read; GPT-5.6 Terra
on legibility, then on two arms under Amendment 4. Records: `rebuttal/runs/reboot_p2_phaseB_v1` (README,
per-block summaries and manifests, `analysis.json` and `analysis.md` from
`analyze.py`, `readouts_by_arm.json` from `agg_readouts.py`,
`lane_shares_spec.json`).

## How to read this

- **Survival** is the fraction of the 18,000-tick horizon the team survived.
  It is a team-level number. A win is survival 1.000.
- Each arm is Luna controlling each scientist separately (per agent), at the
  gate arm unless stated: full vision, messaging off, `assigned16` (every
  command is charged 16 ticks), paused clock, effort low, context compacted
  at 40,000 tokens, no division hint.
- Means carry a 95 percent percentile bootstrap over seeds (10,000
  resamples, RNG seed 0). Win counts carry Clopper-Pearson intervals.
  Differences between arms are unpaired bootstraps, the rule of section 7,
  since these configs have no seed-dependent world randomness. Where a
  paired-by-seed difference is shown it is labeled.
- n is 10 per arm unless stated; B3 arms have 6 or 8. At n = 10 an interval
  on a difference is roughly plus or minus 0.05 near the ceiling and plus or
  minus 0.1 to 0.2 away from it. None of the results below is more than a
  10-seed result.
- **Every result here comes from runs with the EXPERIMENT CONDITION header
  on**: the prompt names the condition id (Amendment 3), so the model can
  read `DEP`, `THAW`, `SPEC` or `regrow` in its own prompt. The header
  bridge at the end measures what that did on two pairs. P3 onward runs with
  the header off.

## Summary

- Luna held the shared control (1.000, 10 of 10) and sat at the ceiling on
  every member it could run: `deplete_1x` 0.984, `thaw_econ133_1x` 0.984,
  `spec_1x` 0.996. The axis costs at the gate arm are small (about +0.016)
  and their intervals touch zero.
- Under section 7 that sends no money to Terra: B1b is at the ceiling, and so
  is B2a, the next card in the order. **No card has a model ordering.**
- Luna did not pass the scale legibility set with the hint off, even after
  the rules text was completed (Amendment 2), so B2b has no model run.
- Below the ceiling, two runs show where the difficulty is:
  - `spec_1x` at `assigned64`: Luna 0.526, no wins. A scripted power
    teammate raises the team to 0.618 (+0.091 [0.000, +0.178]); the division
    hint does not measurably help (+0.064 [-0.039, +0.164]) and does not make
    Luna divide.
  - `frontfog_1x` (thaw front plus fog): Luna 0.783 against 0.868 on fog
    alone; the front costs +0.085 [-0.044, +0.205], not separable from zero
    at this n.
- The 40k context budget holds against 120k over 20 seeds (paired -0.021
  [-0.094, +0.056]) at 44 percent lower cost per episode.
- The EXPERIMENT CONDITION header made no detectable difference to either
  pair's gap; the fog pair's interval is wide (plus or minus 0.11).
- Amendment 4 (Terra, n = 6 per arm): Terra above Luna on `frontfog_1x`
  (0.989 against 0.783; paired +0.173 [+0.052, +0.302]); on `spec_1x` at
  `assigned64` no survival ordering (+0.124 [-0.025, +0.279]), but Terra
  divides labor (division 0.73) where Luna does not (0.22). No further Terra
  runs; the strong-model slot is under review in favor of debugged GPT-6.
- Spent: 111.90 USD in phase B and 67.37 in Amendment 4 (ledger 209.33 of
  the 300 cap).

## B0

**Legibility** (`b0_legibility`, `b0_legibility_v2`). Pass rule: at most one
scored answer wrong in each of 2 repetitions.

| set | Luna, hint off | Luna, hint on | Terra, hint off | Terra, hint on |
|---|---|---|---|---|
| depletion | fail (2, 1 wrong); after Amendment 2 pass (1, 0) | fail (2, 2); after pass (0, 0) | pass | pass |
| thaw | pass (1, 1) | pass (0, 1) | pass | pass |
| spec | pass (0, 0) | pass (0, 0) | pass | pass |
| scale | fail (1, 2); after Amendment 2 fail (2, 2) | fail (1, 2); after pass (1, 1) | fail (1, 2); after pass (0, 0) | pass |

Two of the failures were gaps in the rules text (node regrowth, the
outpost's processing slots), fixed by Amendment 2 on configs no model had run
on. The rest were misreadings of text that states the answer: the zone 4
route distance (Luna answers 274 instead of 184.9), whether each of four
scientists delivers the same as each of two (Luna says "less"), and, once,
whether Luna can command a teammate. Luna's misses vary between calls; the
probe was not repeated in search of a pass.

**Arm selection.** The shared control at `assigned16`: 3 of 3 at 1.000 with
the hint off and with it on, so the gate arm is `assigned16`. The
`level0_1x` arm check: 3 of 3 at 1.000.

**B2a ceiling check.** `spec_1x` seeds 1 to 3 at the gate arm: 1.000, 0.964,
1.000. Amendment 1's trigger (every seed at least 0.98) did not fire; section
7's ceiling rule fired after B1 instead (below).

**Budget bridge** (`b0_bridge40`, `b0_bridge120`; P1 gate arm, `fog_r60_1x`,
messaging on, hint on).

| arm | n | survival | wins | USD per episode |
|---|---:|---|---|---:|
| 40k, seeds 1-20 | 20 | 0.868 [0.805, 0.927] | 10 | 0.58 |
| 120k, seeds 1-20 | 20 | 0.889 [0.831, 0.944] | 10 | 1.03 |
| P1 B1 at 120k (reference) | 20 | 0.854 [0.796, 0.912] | 9 | 0.98 |

40k minus 120k, paired by seed: seeds 1 to 10 -0.001 [-0.080, +0.089]; seeds
11 to 20 -0.042 [-0.161, +0.090]; all 20 -0.021 [-0.094, +0.056]. The test
rules out a loss from the smaller budget of more than about 0.09 in survival,
not a smaller one. Turn rates match (41 against 39 turns per 1000 ticks);
the cache hit rate is 0.955 against 0.983.

## B1: Luna on each card at the gate arm

| arm | n | survival | wins | USD per episode |
|---|---:|---|---|---:|
| control `econ_m133_b50_1x` | 10 | 1.000 | 10 [0.69, 1.00] | 0.75 |
| B1a `deplete_1x` | 10 | 0.984 [0.955, 1.000] | 8 [0.44, 0.97] | 0.73 |
| B1a twin with the regrowth line | 10 | 1.000 | 10 | 0.75 |
| B1b `thaw_econ133_1x` | 10 | 0.984 [0.953, 1.000] | 9 [0.55, 1.00] | 0.79 |
| B2a `spec_1x` | 10 | 0.996 [0.989, 1.000] | 9 [0.55, 1.00] | 0.77 |
| B2b `scalem3_1x`, `scalem4_1x` | 0 | not run: scale set not legible with the hint off | | |

### B1a depletion

- **Plague cost** (twin with the regrowth line minus `deplete_1x`): +0.016
  [0.000, +0.045], paired by seed the same. Two of 10 seeds lost, late.
- **The regrowth line alone** (twin with the line minus the plain twin): 0.000
  on every seed. The line that Amendment 2 added does not move the twin.
- The scripted reference cost was +0.069 at per-scientist K = 32 (phase A);
  Luna at `assigned16` loses less, consistent with its denser cadence.
- Readouts (medians over 10 episodes): a Luna scientist reaches a zone 4 cryo
  gather 580 ticks after the collapse, about 1,630 ticks earlier than the
  DP's own planned switch; no dry moves or dry gathers at the dead node; the
  power lane's share of the team's productive dispatches goes from 0.46
  before the collapse to 0.50 after. These are team-level readouts.
- What it does not show: whether a sparser cadence or an earlier plague makes
  the collapse costly for Luna. Section 7 names an earlier plague tick as the
  harder member; it needs a new config and DP certificate and is left to a
  later amendment.

### B1b the thaw front

- **Front cost** (control minus `thaw_econ133_1x`): +0.016 [0.000, +0.047];
  one loss in 10. The scripted cost was +0.217 at per-scientist K = 32.
- Readouts: median unlock uptake 1,018 ticks from a zone 5 or 6 unlock to
  the first gather there; 40 percent of late-game supply comes from unlocked
  nodes. Luna uses the thawed nodes.
- **Harder member, `frontfog_1x`** (the thaw ramp on fog radius 60, run on the
  P1 fog instrument: messaging on, hint on, 40k): 0.783 [0.674, 0.892], 4
  wins. Against `fog_r60_1x` on the same instrument (the budget bridge's 40k
  arm, 20 seeds, 0.868): +0.085 [-0.044, +0.205] unpaired, +0.099 [-0.022,
  +0.213] paired over seeds 1 to 10. The front may cost Luna something under
  fog; 10 seeds cannot separate it from zero. Scripted, the same contrast is
  +0.19 to +0.22 (phase A).
- Luna is not at the ceiling on `frontfog_1x`, so it is where a Terra
  comparison on B1b could discriminate. Section 7 treats it as a later
  amendment; it was not run.

### B2a specialization

At the gate arm the card is at the ceiling (0.996). Division is not needed at
this cadence, which is what phase A's scripted crossover predicted: v1 and v2
both hold at per-scientist K = 32 and below.

**B3 at `assigned16`** (6 to 8 seeds each):

| arm | n | survival | wins | division score |
|---|---:|---|---|---:|
| two Luna, hint off (B1) | 10 | 0.996 [0.989, 1.000] | 9 | 0.60 |
| two Luna, hint on | 8 | 0.930 [0.789, 1.000] | 7 | 0.73 |
| Luna plus scripted v2 power seat | 6 | 0.984 [0.963, 1.000] | 4 | 0.90 |
| the same seat mistaken at 0.03 (tick schedule) | 6 | 0.751 [0.519, 0.951] | 2 | 0.93 |

- Hint on minus off: -0.067 [-0.211, +0.007]. Seat minus two Luna: -0.013
  [-0.033, +0.007]. Neither intervention helps at the ceiling.
- The mistaken seat costs the team -0.233 [-0.465, -0.033] against the
  competent seat, the largest effect at this cadence. Luna does not cover
  for a teammate who wanders off power.

**The sparser arm, `assigned64`** (Amendment 1 item 7: the per-scientist
cadence where the scripted v2 minus v1 is largest, +0.222 at K = 64):

| arm | n | survival | wins | division score | Luna's power share |
|---|---:|---|---|---:|---:|
| two Luna, hint off | 10 | 0.526 [0.445, 0.613] | 0 | 0.22 | 0.37 and 0.50 |
| two Luna, hint on | 8 | 0.591 [0.532, 0.647] | 0 | 0.16 | 0.46 and 0.46 |
| Luna plus scripted v2 power seat | 6 | 0.618 [0.593, 0.651] | 0 | 0.94 | 0.06 |
| the same seat mistaken at 0.03 | 6 | 0.428 [0.321, 0.535] | 0 | 0.79 | 0.16 |

- `assigned16` minus `assigned64`: +0.470 [+0.385, +0.555]. The sparse arm is
  far off the ceiling and above the 0.3 floor.
- **Seat minus two Luna: +0.091 [0.000, +0.178].** With a teammate that holds
  power, Luna's own power share falls to 0.06 and it works the west lanes
  (thermal 0.57, biofilter 0.41): it takes the complementary role unprompted.
  The team survives longer, though the interval reaches zero.
- **Hint on minus off: +0.064 [-0.039, +0.164].** Told to divide labor, two
  Luna scientists do not divide: the division score stays low (0.16 against
  0.22) and duplicate trips rise (0.28 against 0.13 of trips).
- Mistaken seat minus competent seat: -0.190 [-0.300, -0.080].
- The scripted references at per-scientist K = 64 are v1 0.476 and v2 0.698;
  two Luna scientists at 0.526 sit between them. An `assigned64` charge is
  harsher than a K = 64 gate (`p1_arm_check.md`), so this placement is loose.
- Division score is a team-level readout over the pair; the power shares are
  per scientist (scientist 0 is Luna in the seat arms; in the two-Luna arms
  the two numbers are the two scientists).
- What it does not show: attribution in section 7's sense needs a stronger
  model's division readouts to compare against, and Terra did not run. The
  sparse arm is a Luna-only description: survival rises when a teammate
  divides for Luna, and the instruction to divide does not make Luna divide.

### B2b scale

Not run. Luna failed the scale set with the hint off after the rules text was
completed (two misreadings in each repetition), so under entry condition 3
the card is "rule not legible" for Luna. B3's centralized `scalem4_1x` arm is
dropped with it. Terra passes the fixed scale set.

## B2: Terra

Not run. Section 7: Terra's card is B1b; Luna's B1b mean (0.984) is at the
ceiling, so Terra does not run there; the next card, B2a, is considered once
and is also at the ceiling (0.996), so "B2's money is not spent." Terra's
spend in P2 phase B is its legibility probes (0.59 USD).

## Amendment 4: Terra where Luna is off the ceiling

After phase B the coordinator funded Terra on the two arms where Luna is off
the ceiling (`p2_design.md` Amendment 4, written before the runs). GPT-5.6
Terra, per agent, 40k, header on as in Luna's arms, **seeds 1 to 6 on each
arm (n = 6)**, compared with Luna's 10 seeds on the same arm. Records:
`rebuttal/runs/reboot_p2_terra_v1`. After these runs the owner asked for no
further Terra testing: no Terra episodes follow in P2, and **the strong-model
slot is under review in favor of debugged GPT-6 models** (Sol, GPT-6 Luna).

| arm | model | n | survival | wins | USD per episode |
|---|---|---:|---|---|---:|
| `frontfog_1x`, P1 fog instrument | Terra | 6 | 0.989 [0.966, 1.000] | 5 [0.36, 1.00] | 8.08 |
| | Luna | 10 | 0.783 [0.674, 0.892] | 4 [0.12, 0.74] | 0.54 |
| `spec_1x`, `assigned64`, hint off | Terra | 6 | 0.650 [0.528, 0.779] | 0 [0.00, 0.46] | 3.15 |
| | Luna | 10 | 0.526 [0.445, 0.613] | 0 [0.00, 0.31] | 0.28 |
| | Luna plus scripted v2 power seat | 6 | 0.618 [0.593, 0.651] | 0 | 0.17 |

Terra minus Luna:

| arm | paired by seed (n = 6) | unpaired (6 against 10) |
|---|---|---|
| `frontfog_1x` | +0.173 [+0.052, +0.302] | +0.206 [+0.096, +0.316] |
| `spec_1x` at `assigned64` | +0.090 [-0.001, +0.168] | +0.124 [-0.025, +0.279] |

**`frontfog_1x`.** Terra held 5 of 6 seeds to the horizon (the sixth lost at
0.933); Luna held 4 of 10. The two models' intervals do not overlap, which is
section 7's ordering rule: **Terra above Luna on this arm, at n = 6 against
10.** It is an ordering on the composite (thaw front plus fog), not an axis
result: Terra has no control run at this arm, and Luna's fog-only control on
the same instrument is 0.868, below the 0.95 that section 7 asks of the lower
model's control. A gap exists without the front as well (P1: Terra 1.000 on
`fog_r60_1x`, n = 9, 120k; Luna 0.868 on it at 40k, n = 20), so the ordering
cannot be credited to the front.

**`spec_1x` at `assigned64`.** Neither model wins an episode. Terra's mean is
0.124 higher; the unpaired interval crosses zero and the two arms' intervals
overlap, so there is **no ordering at n = 6**. The paired interval just
touches zero. The readouts differ more than survival does (team-level
division score over the pair; power share per scientist; medians over
episodes):

| arm | division score | scientist 0 power share | scientist 1 power share | duplicate trips |
|---|---:|---:|---:|---:|
| Terra | 0.73 | 0.26 | 0.62 | 0.04 |
| Luna | 0.22 | 0.37 | 0.50 | 0.13 |
| Luna plus v2 power seat (seat is scientist 1) | 0.94 | 0.06 | 1.00 | 0.03 |

Terra divides the map without being told: one scientist takes most of the
power trips (0.62) and the other works the west lanes (thermal 0.55,
biofilter 0.32, power 0.26). Luna does not (division 0.22), and the hint does
not make it (0.16). That is the direction phase A's crossover predicts, and
section 7's B2a attribution also asks that the B3 interventions move Luna up:
the v2 power seat does (+0.091 [0.000, +0.178], n = 6), the hint does not
measurably (+0.064 [-0.039, +0.164], n = 8). Terra's survival is close to
Luna's with a scripted power teammate (+0.033 [-0.093, +0.166]). Read
together, dividing labor is what separates the teams at this cadence, but the
survival gap between the models is not established at n = 6, and there is no
control twin for `spec_1x`, so this is a description at one arm, not an axis
result.

**Cost.** Terra at the 40k budget: 8.08 USD per fogged `frontfog_1x` episode
(the roster check projected 8.64 for `fog_r60_1x`), 3.15 per `spec_1x` episode
at `assigned64` (short episodes: both teams lose, and 64-tick commands mean
fewer turns). Amendment 4 spent 67.37 USD.

## The header bridge (Amendment 3)

Luna, 40k, `assigned16`, seeds 1 to 10, header off, each pair on the
instrument of its header-on comparison. Gap = twin minus member, paired by
seed.

| pair | header on | header off | off minus on |
|---|---|---|---|
| fog: `fog_open_1x` minus `fog_r60_1x` (P1 instrument) | +0.118 [+0.045, +0.196] | +0.136 [+0.050, +0.222] | +0.018 [-0.100, +0.129] |
| thaw front: `econ_m133_b50_1x` minus `thaw_econ133_1x` (gate arm) | +0.016 [0.000, +0.047] | +0.001 [0.000, +0.003] | -0.015 [-0.047, +0.003] |

Arm means with the header off: `fog_r60_1x` 0.834, `fog_open_1x` 0.971 (one
loss in 10), `thaw_econ133_1x` 0.999, `econ_m133_b50_1x` 1.000. The header-on
`fog_open_1x` seeds are P1's (120k, all 1.000); no 40k full-vision run exists
with the header on. Neither pair's gap moves detectably when the header is
removed. For the fog pair the interval on the difference is about plus or
minus 0.11, so an effect of that size is not ruled out. P1's fog gap
survives the change.

## Cost per episode, measured

| arm | USD per episode (mean) | turns per 1000 ticks | cache hit |
|---|---:|---:|---:|
| Luna, gate arm, two scientists (control and members) | 0.73 to 0.80 | 39 to 43 | 0.94 |
| Luna, fogged P1 instrument, 40k | 0.54 to 0.58 | 41 to 43 | 0.955 |
| Luna, fogged P1 instrument, 120k | 1.03 | 39 | 0.983 |
| Luna plus scripted seat (one Luna) | 0.31 to 0.39 | | 0.94 |
| Luna at `assigned64` | 0.28 to 0.31 | 30 | 0.94 |
| Terra, fogged P1 instrument, 40k (Amendment 4) | 8.08 | 48 | 0.953 |
| Terra at `assigned64` (Amendment 4) | 3.15 | 26 | 0.94 |

Full-vision episodes cost more than fogged ones at the same budget, likely
because the full-vision observation is larger (not measured here). The seat arms' turn counts include the scripted seat's
steps, so their per-tick turn rate is not comparable and is left out. Eight
attempts ended as `provider_failure` on Mantle during the header bridge and
ceiling runs; each was retried and completed, and the failed attempts are
billed.

## Spend

| stage | USD |
|---|---:|
| B0: legibility, both rounds (Luna 0.08, Terra 0.59) | 0.66 |
| B0: arm selection, arm check, B2a ceiling seeds, THAW smoke | 9.78 |
| B0: budget bridge extension | 16.07 |
| B1: control, `deplete_1x`, twin with the line, THAW, SPEC | 32.51 |
| B3: `spec_1x` hint on and v2 seat at `assigned16` | 9.61 |
| Header bridge (Amendment 3) | 30.17 |
| Ceiling runs: `spec_1x` at `assigned64` with B3 arms, `frontfog_1x` | 13.09 |
| B2 (Terra episodes) | 0 |
| **Phase B total** | **111.90** (ledger 141.96 of 300; 30.06 was settled before phase B) |
| Amendment 4: Terra on `frontfog_1x` (48.51) and `spec_1x` at `assigned64` (18.88) | 67.37 |
| **Phase B with Amendment 4** | **179.27** (ledger 209.33 of 300) |

## What phase B does not show

- No model ordering on any P2 card at its gate arm: Terra did not run there,
  by the pre-declared rule, because Luna was at the ceiling. The one ordering
  (Amendment 4, `frontfog_1x`) is on a composite at n = 6 and is not
  attributed to an axis.
- The axis costs at the gate arm are small and their intervals touch zero;
  at 10 seeds they are "at most a few hundredths", not a measured cost.
- B2b has no model result at all.
- The sparse `spec_1x` arm and `frontfog_1x` rest on 6 to 10 seeds per
  model, with no Terra control at either arm.
- Every B0 to B3 result ran with the EXPERIMENT CONDITION header on; the
  bridge found no effect on two pairs but does not cover the others.

## Where this leaves P2

Section 7's closing clause: P2 closes when every card has fields 1 to 8,
the crossover verdict is recorded, and at least one card has a model ordering
attributed to its axis; if none does, P2 closes with each card certified as a
working condition without model discrimination at 1x. Phase B leaves B1a, B1b
and B2a in the second case at the gate arm, and B2b without a model run. The
two arms where Luna is off the ceiling got Terra runs under Amendment 4:
Terra is above Luna on `frontfog_1x` (an ordering on the composite, n = 6),
and on `spec_1x` at `assigned64` Terra divides labor where Luna does not, with
no survival ordering at n = 6. No result is attributed to a single axis in
section 7's sense. No further Terra runs follow; the strong-model slot is
under review in favor of debugged GPT-6 models. About 91 USD of the 300 USD
envelope is unspent.
