# P3 phase B: paid results

Phase B of `p3_design.md` section 10, run 2026-09-25 under Amendments 1 to 4
(sections 18 to 21 of that spec). GPT-5.6 Luna is the weak model and GPT-6
Luna at effort medium the strong model, picked by the roster check; GPT-6
Sol ran as a descriptive third model where Amendment 4 sent it. Records:
`rebuttal/runs/reboot_p3_phaseB_v1` (README, launch scripts, per-block
summaries, manifests and P3 readouts, `analysis.json` from `analyze.py`,
`readouts_by_arm.json` from `agg_readouts.py`, replay checks in `replay/`).
Ledger: `rebuttal/runs/reboot_p3_spend.jsonl`, 137.20 USD of the 270 USD
cap.

## How to read this

- **Survival** is the fraction of the 18,000-tick horizon the team
  survived. It is a team-level number: the three scientists share it. A win
  is survival 1.000.
- Every arm is one model controlling each of the three scientists
  separately (per agent), except the seat arms of B3, where only scientist
  0 is the model. The arm is P3's gate arm: full vision (range 60 on
  `foglev_1x`), messaging off unless stated, `assigned16` (every command is
  charged 16 ticks, the declared per-scientist K = 16 of B3b and A1),
  paused clock, context compacted at 40,000 tokens, no division hint,
  **no EXPERIMENT CONDITION line in the prompt**, wake on threat on.
  GPT-5.6 Luna ran at effort low; GPT-6 at effort medium. All ran on Mantle,
  GPT-6 in us-east-1.
- Means carry a 95 percent percentile bootstrap over seeds (10,000
  resamples, RNG seed 0). Win counts carry Clopper-Pearson intervals.
- **Differences are paired by seed** (section 8): on a fauna member each
  seed draws its own leviathan schedule, so two arms on the same seeds face
  the same leviathans. The unpaired intervals are in `analysis.json`; none
  changes sign or crosses zero differently, except where noted.
- n is 10 per arm unless stated. The B3 arms have 6 seeds, the controls of
  GPT-6 Luna 3, and Sol 3 or 5. At n = 10 an interval on a difference is
  about plus or minus 0.08 to 0.10 away from the ceiling. Nothing here is
  more than a 10-seed result.
- The members. `levm3_1x` is the three-scientist economy `scalem3_1x` with
  two leviathans per seed in zone 0, the station zone, arriving between
  ticks 2,000 and 14,000. A leviathan stays 1,800 ticks unless all three
  scientists complete a repel within 120 ticks of each other. While it
  stays, a scientist in zone 0 loses energy instead of regaining it.
  `foglev_1x` is the same world at perception range 60.

## Summary

- **Roster pick (Amendment 4).** On `levm3_1x`, seeds 1 to 3:
  - GPT-6 Sol: 1.000 (3 of 3) at 10.06 USD per episode;
  - GPT-6 Luna medium: 1.000 (3 of 3) at 0.61 USD;
  - GPT-5.6 Luna: 0.705 [0.568, 0.907] (0 of 3) at 0.73 USD.

  GPT-5.6 Luna is the weak model, the only one off the ceiling. GPT-6 Luna
  medium is the strong one: it was level with Sol on this card at 6 percent
  of Sol's cost.
- **B3b, held-station scenario: a condition-specific model contrast.**
  - GPT-6 Luna holds `levm3_1x` at 1.000 (10 of 10); GPT-5.6 Luna is at
    0.795 [0.711, 0.880] (2 of 10). Paired difference: +0.205
    [+0.120, +0.289].
  - Both hold the twin `scalem3_1x`: GPT-5.6 Luna 0.993 (n = 10), GPT-6
    Luna 1.000 (n = 3).
  - Member cost (twin minus member): GPT-5.6 Luna +0.198 [+0.111,
    +0.284], GPT-6 Luna 0.000.
- **Neither model wins through joint action.** Both mostly wait the
  leviathan out: GPT-6 Luna repelled 2 of 20 leviathans, GPT-5.6 Luna none
  of 20. What separates them is how they work around a held station.
  GPT-5.6 Luna's team spends 6,204 scientist-ticks exhausted per episode;
  GPT-6 Luna's spends 2,110.
- **A1, the channel under threat: channel effects unresolved.**
  - Messaging minus silent on `foglev_1x`, paired: GPT-5.6 Luna -0.005
    [-0.073, +0.050]; GPT-6 Luna +0.044 [-0.061, +0.140].
  - With the channel on, both models repel more (GPT-6 Luna 7 of 20
    leviathans, against 2 of 20 silent). But recipients act on alerts at
    the placebo rate.
  - GPT-6 Luna is above GPT-5.6 Luna on both arms: messaging +0.239
    [+0.174, +0.287], silent +0.190 [+0.109, +0.267].
- **Sol on `foglev_1x` silent: 1.000, 5 of 5.** Paired over seeds 1 to 5,
  that is +0.155 [+0.041, +0.268] above GPT-6 Luna, the one arm where Sol
  and GPT-6 Luna differ.
- **B3 (GPT-5.6 Luna, 6 seeds each).**
  - Two scripted rally teammates make the team worse: -0.118 [-0.229,
    -0.007] against three Luna scientists.
  - Making one of them mistaken costs more: -0.099 [-0.180, -0.028].
  - Messaging on the full-vision member (+0.109 [-0.052, +0.267]) and
    turning wake on threat off (on minus off +0.053 [-0.163, +0.282]) are
    not separable from zero.
- **Spend:** 137.20 USD of the 270 USD cap. Every block of the plan ran and
  nothing was cut. The strong model cost less per episode than the weak one
  (0.49 to 0.61 USD against 0.67 to 0.93).

## The roster check (Amendment 3)

Legibility first (pass rule: at most one wrong answer in each of 2
repetitions). The joint set was run for all three models; the channel and
threat sets only for the chosen pair, in B0.

| set | GPT-6 Sol | GPT-6 Luna medium | GPT-5.6 Luna |
|---|---|---|---|
| joint (B3b) | pass (0, 0 wrong) | pass (0, 0) | pass (1, 1) |
| channel (A1) | not run | pass (1, 0) | pass (1, 1) |
| threat (B3a) | not run | pass (0, 0) | pass (0, 0) |

GPT-5.6 Luna missed the same joint question both times. A completed a repel
at tick 1,000 and B at 1,090; C starts one at 1,100. It answered that the
leviathan leaves; it does not, because C completes at 1,130, 130 ticks
after A.

Episodes, `levm3_1x`, seeds 1 to 3:

| model | per seed | mean [95% CI] | wins | USD per episode | wall per episode |
|---|---|---|---|---:|---:|
| GPT-6 Sol, medium | 1.000, 1.000, 1.000 | 1.000 | 3 [0.29, 1.00] | 10.06 | 26 min |
| GPT-6 Luna, medium | 1.000, 1.000, 1.000 | 1.000 | 3 [0.29, 1.00] | 0.61 | 33 min |
| GPT-5.6 Luna, low | 0.907, 0.640, 0.568 | 0.705 [0.568, 0.907] | 0 [0.00, 0.71] | 0.73 | 14 min |

Either GPT-6 model minus GPT-5.6 Luna, paired: +0.295 [+0.093, +0.432]. The
pick and its reason are in `p3_design.md` section 21. In short, Sol and
GPT-6 Luna cannot be told apart on this card, and GPT-6 Luna paid for
10-seed strong-model arms on every card. Sol was kept as a descriptive
third model for any arm where GPT-6 Luna fell below 0.95.

## B0

- **Controls.** `scalem3_1x` with the header off, seeds 1 to 3: GPT-5.6
  Luna 1.000 (3 of 3), GPT-6 Luna 1.000 (3 of 3). Section 8's arm rule
  (at least 0.95 keeps the arm) holds, so the gate arm stays `assigned16`.
  GPT-5.6 Luna's control went on to 10 seeds in B1 (0.993 [0.985, 1.000],
  7 of 10 at the horizon).
- **Legibility:** the table above. Both models pass all three sets.
- **Cost:** measured on every block (section "Cost per episode"); every
  arm came in under the plan's rates.

## B1 and B2: the two cards

| arm | model | n | survival | wins | USD per episode |
|---|---|---:|---|---|---:|
| twin `scalem3_1x` | GPT-5.6 Luna | 10 | 0.993 [0.985, 1.000] | 7 [0.35, 0.93] | 1.08 |
| | GPT-6 Luna | 3 | 1.000 | 3 [0.29, 1.00] | 0.65 |
| B3b member `levm3_1x` | GPT-5.6 Luna | 10 | 0.795 [0.711, 0.880] | 2 [0.03, 0.56] | 0.83 |
| | GPT-6 Luna | 10 | 1.000 | 10 [0.69, 1.00] | 0.59 |
| | GPT-6 Sol | 3 | 1.000 | 3 [0.29, 1.00] | 10.06 |
| A1 `foglev_1x`, messaging | GPT-5.6 Luna | 10 | 0.723 [0.697, 0.757] | 0 [0.00, 0.31] | 0.70 |
| | GPT-6 Luna | 10 | 0.962 [0.897, 1.000] | 8 [0.44, 0.97] | 0.55 |
| A1 `foglev_1x`, silent | GPT-5.6 Luna | 10 | 0.727 [0.680, 0.797] | 1 [0.00, 0.45] | 0.64 |
| | GPT-6 Luna | 10 | 0.917 [0.839, 0.983] | 5 [0.19, 0.81] | 0.44 |
| | GPT-6 Sol | 5 | 1.000 | 5 [0.48, 1.00] | 8.68 |

B2 ran under Amendment 4's sequential rule. For each card: the strong
model's control, then its member to 5 seeds, then an interim look.
- `levm3_1x` at 5 seeds: strong 1.000 against weak 0.766. Neither the
  ceiling rule (both models at least 0.95) nor the futility rule (strong
  within 0.03 of weak) fired, so the member went to 10 seeds.
- `foglev_1x` at 5 seeds: strong 0.923 with messaging and 0.845 silent,
  against weak 0.723 and 0.727. The same result, so both arms went to 10.
- The strong model's `levm3_1x` seeds 1 to 3 are the roster check's, on the
  same instrument.

### B3b, joint action (`levm3_1x`)

- **Member cost (field 6), paired by seed:** GPT-5.6 Luna +0.198
  [+0.111, +0.284] (n = 10); GPT-6 Luna 0.000 (n = 3 control seeds, all at
  1.000).
- **Ordering:** GPT-6 Luna minus GPT-5.6 Luna on the member, +0.205
  [+0.120, +0.289], paired, n = 10. The two models' intervals do not
  overlap: 1.000 against [0.711, 0.880].
- **Scope:** the lower model's control mean is 0.993, at least 0.95, so the
  comparison met the original section 10 rule. It identifies a contrast in
  this leviathan scenario, not a causal joint-action ability: both models
  mostly wait out the creature and cope with a held station.

What the readouts say (team-level, means per episode over 10 episodes;
`readouts_by_arm.json`):

| | GPT-5.6 Luna | GPT-6 Luna | GPT-6 Sol (n = 3) |
|---|---:|---:|---:|
| leviathans repelled | 0 of 20 | 2 of 20 | 1 of 6 |
| ticks the station was held | 3,591 | 3,296 | 3,031 |
| repel starts per leviathan (team) | 0.60 | 1.00 | 0.67 |
| repel completions that expired unused | 3.4 | 2.6 | 0.3 |
| energy lost standing in the held zone | 74 | 93 | 42 |
| scientist-ticks exhausted | 6,204 | 2,110 | 0 |
| dry trips toward the held zone | 7.3 | 3.8 | 3.7 |

This card does not show a model doing the joint action. The strong models
win by waiting the leviathan out, and so, mostly, does GPT-5.6 Luna: it
repels even less. What differs is the economy around a held station.
GPT-5.6 Luna's scientists run out of energy: 6,204 scientist-ticks
exhausted per episode, against 2,110 for GPT-6 Luna and none for Sol.
Station time is where energy regenerates, and the leviathan drains it
instead.

In the scripted calibration, rallying beat waiting on this member (R minus
W +0.161 [+0.094, +0.240], `p3_calibration.md`). The waiting team there
(W, 0.661) did worse than the models here. So "wait it out" as the models
play it is not W's rule: they keep working the outer zones and time their
returns. The card measures leviathan handling as a whole, not joint action.

### A1, the channel under threat (`foglev_1x`)

- **Messaging minus silent, paired by seed (n = 10):** GPT-5.6 Luna -0.005
  [-0.073, +0.050]; GPT-6 Luna +0.044 [-0.061, +0.140]. Neither interval
  is above zero, so A1 gets no arm-level discrimination for either model.
  The scripted comms team beat the silent rally team by +0.174 [+0.104,
  +0.245] on this member.
- **Ordering across models:** GPT-6 Luna minus GPT-5.6 Luna, messaging
  +0.239 [+0.174, +0.287], silent +0.190 [+0.109, +0.267]. Sol minus GPT-6
  Luna on the silent arm, paired over seeds 1 to 5: +0.155 [+0.041,
  +0.268]. Sol minus GPT-5.6 Luna there: +0.316 [+0.303, +0.327].
- **Fog cost with the channel on** (full-vision member minus fogged
  messaging, paired): GPT-5.6 Luna +0.073 [-0.012, +0.164]; GPT-6 Luna
  +0.038 [0.000, +0.103].

Readouts (team-level means per episode):

| | GPT-5.6 Luna, msg | GPT-5.6 Luna, silent | GPT-6 Luna, msg | GPT-6 Luna, silent | Sol, silent (n = 5) |
|---|---:|---:|---:|---:|---:|
| leviathans repelled | 3 of 19 | 1 of 19 | 7 of 20 | 2 of 20 | 0 of 10 |
| repel starts per leviathan (team) | 2.58 | 0.95 | 2.95 | 1.15 | 0.90 |
| repel completions that expired unused | 13.5 | 4.7 | 9.3 | 5.3 | 2.2 |
| energy lost waiting in the held zone | 216 | 96 | 190 | 102 | 64 |
| scientist-ticks exhausted | 6,589 | 6,042 | 3,745 | 2,967 | 1,344 |
| alert and rally receipts | 1.9 | | 6.9 | | |
| uptake within 120 ticks | 0.00 | | 0.09 | | |
| placebo uptake | 0.11 | | 0.09 | | |

- **Per scientist.** With messaging on, each GPT-6 Luna scientist starts a
  repel on 15 to 18 of the 20 leviathans; silent, on 5 to 9. For GPT-5.6
  Luna the counts are 13 to 16 of 19 with messaging and 5 to 7 silent. The
  channel does get scientists to the station to repel.
- **Team.** The team rarely lands three completions inside the window, and
  the extra repels waste energy (more expired completions, more energy lost
  waiting). The two effects cancel in survival.
- **Uptake.** A receipt is followed by a move toward the named zone no more
  often than a random tick is (GPT-6 Luna 0.09 against 0.09; GPT-5.6 Luna
  0.00 against 0.11). This is P1's finding again, now for alerts and
  rallies: a model reads the channel, but it does not change the next
  command in a way this readout can see.
- **Sol**, silent, held every seed with no repel and the least time
  exhausted of any arm.

## B3: attribution arms (GPT-5.6 Luna, `levm3_1x`, 6 seeds each)

| arm | n | survival | wins | minus its comparator, paired |
|---|---:|---|---|---|
| three Luna scientists (B1) | 10 | 0.795 [0.711, 0.880] | 2 | |
| messaging on | 6 | 0.890 [0.824, 0.956] | 2 [0.04, 0.78] | +0.109 [-0.052, +0.267] vs B1 |
| wake on threat off | 6 | 0.728 [0.574, 0.868] | 1 [0.00, 0.64] | on minus off +0.053 [-0.163, +0.282] |
| Luna seat 0 with two scripted rally seats | 6 | 0.663 [0.583, 0.725] | 0 [0.00, 0.46] | -0.118 [-0.229, -0.007] vs B1 |
| the same, seat 2 mistaken at 0.03 (tick schedule) | 6 | 0.564 [0.449, 0.668] | 0 [0.00, 0.46] | -0.099 [-0.180, -0.028] vs competent seats |

- **Rally seats.**
  - Teammates that rally on sight lower the team's survival: they
    repelled 2 of 12 leviathans (1 of 10 with the mistaken seat).
  - Per scientist, the Luna seat started a repel on 5 of 12 leviathans and
    the rally seats on 6 or 7. The seats leave their work for a rendezvous
    that the Luna seat rarely keeps.
  - With every scientist rallying the team does well (scripted R 0.822,
    `p3_calibration.md`). With two of three it does worse than three Luna
    scientists who ignore each other.
  - This is the deaf-teammate case of section 6.1 with a model as the deaf
    one. Joint action needs every scientist, and a teammate that does not
    come makes rallying a loss.
- **The mistaken seat** costs a further 0.099, the largest paired effect in
  B3, as a mistaken teammate did in P2.
- **Messaging on at full vision** moves survival up by about 0.1, but the
  interval crosses zero at n = 6. With messaging, 1 of 12 leviathans was
  repelled.
- **Wake on threat off:** no measurable change at n = 6. The interval is
  wide (plus or minus 0.22).

## Cost per episode, measured

Per-turn figures over every settled episode of the arm type (seat arms
excluded; tokens are each model's own):

| model | arms | episodes | turns per episode | prompt per turn | cache hit | cache write per turn | output per turn | USD per turn | USD per episode |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.6 Luna, low | full vision | 32 | 860 | 26,538 | 0.937 | 1,669 | 53 | 0.00108 | 0.93 |
| GPT-5.6 Luna, low | fogged | 20 | 754 | 24,914 | 0.956 | 1,095 | 47 | 0.00089 | 0.67 |
| GPT-6 Luna, medium | full vision | 13 | 1,084 | 26,576 | 0.936 | 1,710 | 94 | 0.00056 | 0.61 |
| GPT-6 Luna, medium | fogged | 20 | 999 | 25,399 | 0.951 | 1,247 | 104 | 0.00049 | 0.49 |
| GPT-6 Sol, medium | full vision | 3 | 940 | 26,492 | 0.936 | 1,693 | 53 | 0.01070 | 10.06 |
| GPT-6 Sol, medium | fogged | 5 | 949 | 25,088 | 0.951 | 1,225 | 48 | 0.00915 | 8.68 |

- **Three scientists.** A three-scientist episode at 40k costs about 1.5
  times a two-scientist one. Section 10 planned 2.2 USD per episode at
  GPT-5.6 Luna's rates and 23 at Terra's. GPT-5.6 Luna came in at 0.67 to
  1.08 USD, and Sol at 8.68 to 10.06, about 40 percent of that plan.
- **Losing episodes are shorter and cheaper.** GPT-5.6 Luna's member
  episodes (0.83 USD) cost less than its twin (1.08) for that reason.
- **GPT-6 Luna at medium.** It takes about 25 percent more turns than
  GPT-5.6 Luna: its teams survive longer, and it acts more often per tick.
  At about half the cost per turn it is the cheapest model per episode.
  Its output per turn is twice GPT-5.6 Luna's, which is its reasoning.
- **The cost is the cached context.** The prompt runs about 25,000 tokens
  per turn at the 40k budget. The cache hit rate is 0.94 on full-vision
  maps and 0.95 fogged: the larger full-vision observation writes more to
  the cache each turn.
- **Rates.** GPT-6 is priced at OpenAI's published list times the 1.1
  regional uplift (`model_roster.md`). Cost Explorer was not checked for
  this batch.
- **The seat arms** cost 0.22 to 0.23 USD per episode, one model scientist
  of three.

## Spend

| stage | USD |
|---|---:|
| Roster check (9 episodes on `levm3_1x`) | 34.21 |
| Legibility (all sets, both repetitions) | 0.15 |
| B0 controls (6 episodes) | 5.29 |
| B1, GPT-5.6 Luna (34 episodes) | 26.98 |
| B2, GPT-6 Luna medium (27 episodes) | 13.99 |
| B3, GPT-5.6 Luna (24 episodes) | 13.17 |
| Sol on `foglev_1x` silent (5 episodes) | 43.42 |
| **Total** | **137.20** of the 270 USD cap (300 USD envelope) |

- **Attempts.** There were no provider failures and no retries: every
  attempt settled on its first try. No reservation is open.
- **Fake checks.** The fake-provider checks ran on a scratch ledger at
  USD 0.
- **Unspent.** 132.80 USD of the cap and 162.80 of the envelope are
  unspent.

## What this does not show

- **B3b does not show joint action.** It orders the models on leviathan
  handling as a whole. None of the three models repels by rallying more
  than occasionally. The strong models win by managing energy around a
  held station, and the seat arms show that a partial rally is a loss.
  Showing a model do the joint action would need a member where waiting
  costs more than GPT-6 Luna can absorb. Section 10's ceiling rule names
  it: departure one rung up (3,600) or three leviathans. Neither config
  exists yet.
- **A1 gives no arm-level channel result.** The channel changes repel
  behavior but not survival, and uptake is at placebo. At n = 10 an effect
  under about 0.1 is not ruled out for either model.
- **Sol against GPT-6 Luna.** The +0.155 is 5 seeds on one fogged arm.
  Elsewhere the two tie at the ceiling. Sol has no twin or control run.
- **GPT-6 Luna's control** is 3 seeds (1.000). The attribution rests on
  GPT-5.6 Luna's control, as the rule asks, not on the strong model's.
- **B3 arms** are 6 seeds each and descriptive. They ran only for the weak
  model.
- **B3a** (stalkers) had no gate run, as `p3_calibration.md` certified. Its
  legibility set passed for both models.
- **Team-level readouts.** Survival and most readouts are team-level. The
  per-scientist counts (repel starts, the seat's behavior) are counts over
  leviathans, not per-scientist outcomes.

## Caveats on the instrument

- **Commit.** Every block from B0 on ran at `264183e3`. That is
  `0bc1a94b` of `reboot/manifesto` plus this batch's runner change: team
  seats and `--llm-wake-on-threat off`, with tests. Later commits on this
  branch touch only records and docs.
  - The roster check launched at `0bc1a94b` itself.
  - Its later seeds loaded the edited `llm_agent.py`. The edit only matters
    for a scripted seat with a mistake rate, which no roster cell has.
  - `reboot/manifesto` was not merged into this branch while runs were
    going, so all of P3 phase B ran on one instrument.
- **Teammate observations can be one tick stale.** On the paused clock,
  the runner at this commit (like every run before it) waits for
  teammates' observations of a tick with a 10 ms wall-clock poll. Under
  heavy CPU load a scientist can occasionally act on a teammate's view one
  tick stale, and a run can then stop being exactly reproducible.
  - The fix (`wip/ci-settle`) lands after these runs.
  - These blocks are bound by the API, not the CPU, so the effect should be
    negligible, but it was not measured.
  - Three seed-1 traces were replayed with `tools/seat/replay_session.py`
    (GPT-5.6 Luna, GPT-6 Luna and Sol on `levm3_1x`, 490 to 574 commands
    each). All three replay exactly: outcome, survival ticks, score hash
    and metrics hash (`replay/*.json`).
- **Rates.** The GPT-6 costs use the published-list rate times 1.1, not a
  Cost Explorer reading.
- **Effort differs between the models.** GPT-5.6 Luna ran at effort low and
  GPT-6 at effort medium (never low, by the owner's rule). The ordering is
  between the models at those settings.

## Where this leaves P3

Section 10's closing clause asks for five things; each stands as follows:
- B3b has a condition-specific model contrast at n = 10, without an
  established joint-action attribution.
- B3a has its fallback.
- The A1 amendment is recorded: the estimated channel effects are unresolved.
- The empirical witness holds from phase A.
- Two models passed a legibility set.

P3 can close on this record. The next harder B3b member (departure 3,600,
or three leviathans) is where a joint-action result would have to come
from.

## Resume

Nothing in the plan is deferred: every block ran to completion, and no
runner or waiter is left. What another machine would need to extend this
batch:

- **Records.** Summaries, manifests and readouts are committed under
  `rebuttal/runs/reboot_p3_phaseB_v1`. Traces and logs are in S3 under the
  archive label `mac1-p3-phaseB` (`docs/reboot/run_archive.md`).
- **Ledger.** `rebuttal/runs/reboot_p3_spend.jsonl`: 112 settled
  reservations, 137.20 USD, none open. Pass `--max-spend-usd 270` again.
- **Seeds done.** Per condition, in `analysis.json`:
  - GPT-5.6 Luna: `levm3_1x`, `scalem3_1x` and both `foglev_1x` arms,
    seeds 1 to 10; B3 arms, seeds 1 to 6.
  - GPT-6 Luna: `levm3_1x` and both `foglev_1x` arms, seeds 1 to 10;
    `scalem3_1x`, seeds 1 to 3.
  - Sol: `levm3_1x`, seeds 1 to 3; `foglev_1x` silent, seeds 1 to 5.
- **Instrument.** Check out `264183e3` (or rebase and record the change,
  since `reboot/manifesto` has since changed the paused-clock wait). Build
  the release sim and run `launch_block.sh` from the batch dir, for
  example:

  ```
  cd rebuttal/runs/reboot_p3_phaseB_v1
  ./launch_block.sh b2_s3_s410 luna6m medium luna6m_S3_assigned16_peragentnohintnocond 4-10 0.3
  ./launch_block.sh sol_flmsg solm medium solm_FOGLEV_assigned16_peragentmsgnohintnocond 1-5 3.5 --messaging on
  ```

  Then run `prune.py`, `analyze.py` and `agg_readouts.py`, and commit with
  `records.py`.
- **Optional extensions** (not in the plan):
  - GPT-6 Luna's control to 10 seeds (about 4.5 USD);
  - Sol on `foglev_1x` messaging for Sol's own channel contrast (about
    45 USD);
  - the harder B3b member, which needs a new config and a phase A check
    before any paid run.
