# P1 gate arm check: what `assigned32` measures

This is a free investigation, run before any paid P1 spend, of why the fake
messaging policy that survives 0.943 of the horizon on the paused clock survives
only 0.485 on the gate arm `assigned32`, and of whether that arm can do its job.
No paid call was made. Every number below comes from the run records under
`rebuttal/runs/reboot_p1_armcheck_v1` (summaries and manifests committed), the
phase A v2 records, and the A6 batch, through
`docs/reboot/p1_probes/armcheck/summarize_armcheck.py`, whose output is
`docs/reboot/p1_probes/armcheck/summary.txt`.

## Recommendation in short

- **Do not run the gate at `assigned32`.** It is not matched to the scripted
  per-scientist K = 32 gate it was derived from. On the reference controller it
  behaves like a per-scientist gate of about K = 56 to 64, past the point where
  the full-vision team holds: the fake heuristic on FOGOPEN averages 0.60 to 0.65
  over the nine arms N = 28 to 36, and the scripted oracle at the same realized
  gap is at 0.63 to 0.64. Under the section 9 attribution rule, a model whose
  full-vision control sits there cannot give a fog result, only "an ordering at
  this cadence".
- **Use a much smaller charge**, chosen on the full-vision control before any
  fogged model run: N = 16 if Luna's FOGOPEN mean at N = 16 is at least 0.95
  over 3 seeds, else N = 8 under the same test, else stop and return to the
  owner. On the fake heuristic the realized per-scientist gap is 82 to 87 at
  N = 4 to 12, 87 to 95 at N = 12 to 20 and 100 to 110 at N = 28 to 36, against
  73 to 78 for the scripted gate at K = 32 (section 4): the smaller the charge,
  the closer the arm is to where the scripted oracle holds and fog still costs.
- **Change the comparator.** The per-scientist K = 32 scripted cell is not the
  arm's reference. Report two references beside each model: the fake heuristic
  seats at the same assigned N, as a band over N - 4 to N + 4 (the fake is
  deterministic, so one arm is one trajectory), and the scripted K-gate curve
  placed on the realized per-scientist action gap. Report every model's realized
  gap and its charged fraction of the horizon.
- **Amend `p1_design.md` section 9** as listed in section 6 before phase B.
- The A6 cost bug is fixed: fake and local rows now price at 0 under their own
  basis (section 7).

## 1. What the arm does

Read from the code on `reboot/manifesto` at `fdf43713`:

- `llm_agent.py` `AgentLoop.assigned_charge` charges exactly N ticks to a turn
  whose tool call sends a command: an action tool (`move_to`, `gather`,
  `process`, `deposit`, `repel`) or `send_message` (`COMMAND_TOOLS`). Every
  other turn is charged 0: `observe`, `get_rules`, `wait_for`, `advance_ticks`,
  a reply with no tool call, and a call the runner refuses before sending
  (malformed arguments, unknown zone, a message that fails its checks). A call
  that passes these checks and is then rejected by the sim has been charged.
- `agent_scheduler.py`: a decision taken at tick t on the observation of tick t
  lands at t + N. The command is sent on landing and takes effect on the next
  tick, and the scientist is ready again on the tick after its landing. While
  the decision is pending the scientist can do nothing, and a message cannot
  wake it (only waiting agents are woken). A pass (observe, error) makes it
  ready at t + 1; `advance_ticks(n)` and `wait_for` put it to sleep without a
  charge, and the clock tools stay available.

So each command costs its scientist N ticks of dead time, added to whatever the
command's own action takes, and the command acts on an N-tick-old observation.
The scripted per-scientist K-gate is different in both respects: a command lands
at once, and the gate only forbids the next command before K ticks have passed
since the last one, so the gate's dead time is max(0, K - action duration) and
overlaps the action. Messages in the scripted `heuristic_comms` ride the
decision turn for free; in the LLM arm each send is a command and costs N.

Section 4.5 of the design says that a constant charge per command "fixes the
command gap for every model, which is what the scripted K-gate does". It does
not: the charge adds to the gap instead of setting a floor under it, and it
makes every decision stale. That is the root of the mismatch.

In A6 at N = 32 the two scientists issued 97 and 106 commands (73 and 84
actions, 24 and 22 sends) and were charged 3104 and 3392 ticks, 37 percent of
the 8727 ticks the team survived. A quarter of the charged commands were sends.

## 2. Runs

All free, release `thaw-sim`, fake provider or scripted controllers, on the
committed FOGOPEN (`fog_open_1x`) and FOGR60 (`fog_r60_1x`).

| record | what | commit |
|---|---|---|
| `scripted` | `heuristic_mem` on FOGOPEN and FOGR60, per-scientist K in {1, 64, 80, 96}; `heuristic_comms` on FOGR60, K in {1, 48, 64, 80, 96}; seeds 1-20, jitter CV 0.5 | `42d0f641` |
| `fake_comms`, `fake_mem` | fake `heuristic-comms` (messaging on) and `heuristic-mem` (messaging off), FOGOPEN and FOGR60, paused and assigned N in {8, 16, 24, 32} | `42d0f641` |
| `fake_*_near16`, `fake_*_near32` | the same at N in 12-20 and 28-36 | `42d0f641` |
| `fake_*_fresh{28,30,32,34,36}` | the fresh-delay variant (below), paused clock | `42d0f641` |
| `fix_comms`, `fix_mem` | paused and N in {8, 12-20, 24, 28-36} after the deadline fix | `8d804c58` |
| `fix8_comms`, `fix8_mem` | N in 4-11 after the deadline fix | `efcc5528` |

The scripted K = 16, 24, 32 and 48 cells come from the phase A v2 records
(seeds 1 to 20 of 30, so every scripted row pairs on the same seeds).

Two instruments were added for this check (on `wip/p1-arm-check`):

- **Fresh-delay fake seats** (`heuristic-comms-fresh<N>`,
  `heuristic-mem-fresh<N>`). Before every command the seat lets N ticks pass
  with an uncharged `advance_ticks`, then decides again on the observation at
  that tick and sends what it decides then. Each command costs the same N ticks
  of dead time as on the assigned clock, but no decision is older than one
  tick. Comparing it with the assigned arm separates dead time from staleness.
- **Deadline fix** in the fog fake seats. A seat waits for its gather or process
  until the dispatch tick plus the duration. It counted from the decision tick,
  which on the assigned clock is N ticks early, so the seat was re-planned while
  its action still ran and, with an idle teammate, polled in 12-tick skips. It
  now counts from the tick the action took effect. Paused runs are unchanged by
  construction, and they reproduce exactly (0.943 and 0.711 on FOGR60).

**One trajectory per fake cell.** The fake seats and these maps have no
seed-dependent randomness: A6's three seeds were identical in every outcome column,
and the scripted K = 1 cells are identical on all 20 seeds (only the gate's
jitter varies a scripted run). A single fake arm is therefore one sample of a
chaotic system. Neighboring N differ by up to 0.3 (fake comms on FOGR60, fixed:
0.882 at N = 8, 0.644 at N = 12, 0.766 at N = 16). Every fake comparison below
uses bands of nine neighboring arms, and single arms are quoted only as such.
The same holds for model arms: on these maps the seed changes no outcome of a deterministic controller, so seed
pairing between models is nominal and all spread comes from model sampling.

## 3. Question 1: where the 0.458 went

A6: paused 0.943, `assigned32` 0.485, both single fake trajectories on FOGR60.

**(c) Fake fidelity.** The fake seat plays the ungated heuristic: it can decide
every tick. Its scripted twin is the per-scientist K = 1 cell (gate off):

| | fake, paused | scripted, K = 1 | scripted, K = 16 |
|---|---|---|---|
| mem, FOGOPEN | 0.897 | 0.845 | 1.000 |
| mem, FOGR60 | 0.711 | 0.837 | 0.995 |
| comms, FOGR60 | 0.943 | 0.896 | |

The fake is within the spread of single trajectories of its scripted twin
(differences of -0.13 to +0.05). The ungated heuristic is itself weaker than the
gated one: a gate of 16 ticks per scientist lifts it to the horizon. A6's
"paused matches the scripted reference" compared the fake with the K = 1 cell,
and its 0.943 was a lucky trajectory: fake mem on the same map is 0.711. The
fake is not broken, but its paused value is not a stable baseline.

On the assigned arm the fake agrees with the scripted K-gate once both are put
on the realized per-scientist action gap (achieved ticks over half the action
count). Scripted values are interpolated on the K grid at the fake band's gap:

| fake band (after the fix) | realized gap | fake | scripted at that gap |
|---|---|---|---|
| mem, FOGOPEN, N 28-36 | 100.8 | 0.602 | 0.630 |
| mem, FOGR60, N 28-36 | 109.8 | 0.528 | 0.509 |
| comms, FOGR60, N 28-36 | 107.3 | 0.548 | 0.534 |
| mem, FOGOPEN, N 12-20 | 90.1 | 0.660 | 0.707 |
| mem, FOGR60, N 12-20 | 95.2 | 0.612 | 0.608 |
| comms, FOGR60, N 12-20 | 89.8 | 0.667 | 0.696 |

So the fake on the assigned clock is where the scripted heuristic would be at
the same command gap, within 0.05. The fidelity problem is small next to the
cadence effect.

**(a) The gap is much longer than K = 32 implies.** The scripted per-scientist
gate at K = 32 has a realized gap of 77.5 on FOGR60 (73.1 on FOGOPEN). The fake
on `assigned32` has 105 to 118 (band mean 109.8 for mem, 107.3 for comms), which
the scripted gate reaches at K = 56 to 64. That is the main loss. Scripted
survival at those gaps is 0.51 to 0.53 on FOGR60, the level A6 found.

**(b) Staleness, and dead time without it.** The fresh-delay seats pay the same
N ticks per command but decide on a current observation (bands over N = 28 to
36, five arms, before the fix, which does not touch paused runs):

| | paused | fresh, N 28-36 | assigned, N 28-36 (fixed) |
|---|---|---|---|
| comms, FOGR60 | 0.943 | 0.753 (gap 87.8) | 0.548 (gap 107.3) |
| comms, FOGOPEN | 0.910 | 0.932 (gap 81.9) | 0.638 (gap 99.6) |
| mem, FOGR60 | 0.711 | 0.661 (gap 96.2) | 0.528 (gap 109.8) |
| mem, FOGOPEN | 0.897 | 0.847 (gap 88.5) | 0.602 (gap 100.8) |

Dead time alone costs 0.05 for the silent seat on both maps and up to 0.19 for
the messaging seat on FOGR60 (against a lucky paused trajectory). Deciding on a
32-tick-old observation costs another 0.13 to 0.29. The two are not additive
effects on separate axes: staleness works through the gap. A stale seat needs
more commands for the same work (after a gather, the fresh seat usually gathers
again: on FOGOPEN at N = 32 the silent fresh seat issued 2.1 gathers per move and the assigned seat 1.3,
consistent with a node that looked empty when the assigned seat decided and had
regrown by the time the fresh seat did), so its realized gap is 10 to 20 ticks
longer at the same N, and survival follows the gap.

**Sends.** A quarter of A6's charged commands were sends. Silencing the seat
does not help: at N = 28 to 36 on FOGR60 the messaging band (0.548) and the
silent band (0.528) are within the trajectory spread, so the channel's cost and
its benefit roughly cancel for this seat. Sends matter for the design mainly as
a per-model covariate: a model that talks more pays more dead time.

**The deadline bug** did not drive the loss: fixing it moved the N 28-36 bands
by -0.03 to +0.02 and the N 12-20 bands by -0.01 to -0.09.

Decomposition of A6's 0.458, using bands: about 0.19 from dead time (paused
0.943 to fresh 0.753), about 0.21 from staleness (fresh 0.753 to assigned
0.548), and 0.06 from A6's arm being at the low end of its band (0.485 against
0.548). Of the starting 0.943, about 0.05 to 0.1 is a lucky paused trajectory
rather than skill (fake mem 0.711, scripted K = 1 0.896).

## 4. Question 2: is the arm sound, and what should replace it

**The purpose.** The gate orders two models by survival on FOGR60 at one
cadence, and attributes the order to fog when the lower model's full-vision
control (FOGOPEN, same arm) holds at 0.95 or overlaps the other model's. That
needs an arm where full vision still holds and fog still costs something.

**The scripted fog-gap region.** Per scientist, seeds 1 to 20:

| K | realized gap, FOGOPEN | oracle (mem, FOGOPEN) | blind (mem, FOGR60) | oracle minus blind |
|---|---|---|---|---|
| 16 | 61.1 | 1.000 | 0.995 | +0.005 [+0.000, +0.014] |
| 24 | 68.2 | 1.000 | 0.972 | +0.028 [+0.012, +0.048] |
| 32 | 73.1 | 0.957 | 0.835 | +0.122 [+0.092, +0.153] |
| 48 | 87.4 | 0.726 | 0.609 | +0.118 [+0.099, +0.136] |
| 64 | 103.1 | 0.613 | 0.471 | +0.142 [+0.121, +0.163] |
| 80 | 121.4 | 0.525 | 0.394 | +0.131 [+0.087, +0.176] |
| 96 | 138.2 | 0.467 | 0.237 | +0.230 [+0.204, +0.250] |

The fog gap stays positive at every K from 24 up, but the oracle holds (median
at least 0.9) only up to K = 32, a realized gap of about 73 to 78. Beyond that
any fogged ordering sits on a collapsing full-vision curve.

**Where the assigned arm lands.** Realized per-scientist action gap of the fake
seats (after the fix), FOGOPEN and FOGR60:

| N | mem | comms |
|---|---|---|
| paused | 74, 77 | 72, 76 |
| 8 | 82, 86 | 82, 83 |
| 12-20 band | 90, 95 | 87, 90 |
| 28-36 band | 101, 110 | 100, 107 |

N = 32 gives the heuristic the gap of per-scientist K = 56 to 64. N = 12 to 20
gives K = 46 to 50, where the scripted oracle has already fallen to 0.71 to
0.76. The N = 4 to 12 band (after the fix) has realized gaps of 82 on FOGOPEN
and 84 to 87 on FOGR60 (K of about 42, scripted oracle 0.82), FOGOPEN means of 0.770 (messaging) and
0.779 (silent) with single arms from 0.64 to 0.99, and oracle minus blind of
+0.091 [+0.034, +0.155] silent and +0.016 [-0.025, +0.064] messaging. No N keeps
the ungated fake inside the region where the scripted oracle holds (a gap up to
about 78): it starts at 72 to 77 on the paused clock. The fake does not hold
0.95 on full vision at any N, paused included (0.897 and 0.910), so it can place
a model on the clock but cannot certify the ceiling. That has to come from the
model's own full-vision control, which is what the arm rule below uses.

**The gap scale differs by controller.** Luna per-agent on the paused clock
(P0 fairness batch, full vision on the same economy) had a realized gap of 83
to 99 per scientist (mean about 91) and reached the horizon on all 8 seeds. A
model that issues fewer, better commands has a longer natural gap at no cost, so
the heuristic's gap axis does not transfer to models, and neither does a K. What
does transfer is the arm's added dead time: N ticks per command. The scripted
K = 32 gate adds about 13 ticks per action to the heuristic's natural gap of
about 64 (a fifth of the time); K = 24 adds about 7 (a tenth). For Luna, with
about 91 ticks per command, N = 16 costs about the same fraction as K = 32 and
N = 8 about the same as K = 24, before staleness, which only makes the assigned
clock harsher.

**Recommendation for the arm.** Keep the assigned clock: it is the right
instrument for models, because a model's thinking time really is dead time and
its decisions really are stale, and it charges both models the same. Change N:

1. Pre-register N = 16 as the gate arm, with N = 8 as the declared fallback.
2. Before any fogged model run, run Luna on FOGOPEN at N = 16, 3 seeds (about 5
   USD at the planned 1.6 to 1.8 USD per episode, less, since the arm is short).
   If the mean is at least 0.95, the gate arm is `assigned16`. If not, run the
   same at N = 8 and use `assigned8` if it passes. If neither passes, stop and
   return to the owner: the per-agent gate cannot then show a fog effect on this
   map at any cadence that separates models.
3. The Luna FOGOPEN seeds of step 2 count toward B1's 10-seed full-vision
   control at the chosen N. Choosing N on the full-vision control does not look
   at a fogged result, so it does not bias the fog comparison.

**Is per-scientist K = 32 the right comparator?** No. It shares neither
mechanism of the arm (it overlaps the action and never acts on a stale
observation), and at the same nominal number it is roughly half as harsh. Two
references replace it, both free:

- **Same clock:** the fake heuristic seats at `assigned<N>`, reported as a
  band over N - 4 to N + 4, FOGOPEN and FOGR60, silent and messaging. This is a
  scripted controller whose commands land N ticks after its observation, run
  through the model's own code path.
- **Realized-gap axis:** the scripted per-scientist K-gate curve (FOGOPEN and
  FOGR60), with each model arm plotted at its realized per-scientist action gap,
  as the ICLR paper did. The fake bands fall on this curve within 0.05, which
  validates the axis for the heuristic; for models, the realized gap and the
  charged fraction are reported as covariates, not used to rescale survival.

The model-versus-model comparison is unchanged in kind: both models pay the
same N per command, which is what "matched cadence" can mean between two
models. A model that sends more commands (sends included) spends more of the
episode charged; report `latency_replay_total_ticks` over the horizon per arm.

## 5. What the gate would likely have shown at `assigned32`

If Luna's commands cost what the heuristic's do, its FOGOPEN control would sit
near 0.6, and the attribution rule would return "an ordering at this cadence,
not a fog result" whatever the fogged means were. Luna's fogged mean could fall
below 0.3 and trigger the floor rule's early Terra look. The Terra spend (100 to
180 USD) would buy a latency ordering, which the reboot's latency program
measures more cheaply.

## 6. Amendments to `p1_design.md` section 9

1. **9.1.** Replace the derivation "per-scientist K = 32, so charge 32" with:
   the assigned clock adds N ticks of dead time to every command and makes every
   decision N ticks stale, while the K-gate sets a floor that overlaps the
   action; at N = 32 the heuristic's realized gap equals per-scientist K = 56 to
   64. The arm is chosen by the full-vision rule of section 4 (N = 16, fallback
   8). Correct the sentence in section 4.5 that says a constant charge fixes the
   command gap like the K-gate.
2. **Phase A.** A2 at per-scientist K = 32 certifies the scripted fog gap, not
   the arm. Add A7: the fake seats at the chosen N, band N - 4 to N + 4, silent
   and messaging, FOGOPEN and FOGR60, with the band means and the paired band
   difference reported (free, 36 fake episodes). A6's parity check should
   compare the fake with the scripted K = 1 cell and quote bands, since one
   fake arm is one trajectory.
3. **Matched scripted references.** Replace "`heuristic_*` at
   `per_agent_k32`" with the two references of section 4.
4. **Decision rules.** Keep the pass, attribution, ceiling, kill and floor rules.
   Add: every model arm reports its realized per-scientist action gap, its
   charged ticks over the horizon, and its send count, on FOGR60 and FOGOPEN; and
   the attribution rule's full-vision test uses the controls at the arm actually
   run. Add the arm-selection stop of section 4 step 2.
5. **Seeds.** State that the fogged Tight economy has no seed-dependent world
   randomness, so model seeds vary only model sampling and seed pairing across
   models is nominal. The bootstrap over seeds stands.
6. **B3's descriptive arms** (`assigned32` silent, `assigned16` centralized)
   move to the chosen N; the centralized arm charges N / 2 per command if it is
   to match the per-agent arm's team rate, and should be checked the same way.
7. **Costs.** A shorter charge lengthens episodes toward the paused count. Plan
   the gate arm at the paused per-episode cost times 1.15 for sends, not times
   1.2 for the charge.

## 7. Question 3: the cost bug

`run_level_matrix.py` priced fake-provider rows at the Bedrock list price of
the controller label: the A6 paused rows carried `cost_usd` 11.81 and
`pricing_basis` `bedrock_list`, and `run_status.json` recorded 45.68 USD of
"spend" for a free batch. `resolve_pricing` special-cased only the local
provider. Fixed in `19aa2f75`:

- `llm_pricing.py` has a `fake` basis priced at zero, like `local`, and
  `ZERO_COST_BASES`.
- The fake provider always resolves to the `fake` basis. Its `cost_usd` and
  `cost_usd_legacy_flat` are 0 (its token counts are synthetic), and its
  reservation floor is 0. `--pricing` other than `fake` with the fake provider,
  or `--pricing fake` with a real one, is a parser error.
- Local rows are unchanged: `cost_usd` 0 under `local`, legacy flat figure kept.
  Real-provider pricing is unchanged.
- Tests in `test_llm_pricing.py` and `test_run_level_matrix.py`, using the A6
  token counts. Every fake row in this batch reads `cost_usd` 0.0 under `fake`.

The A6 record itself was not rewritten; its cost columns should be read as 0.

## 8. Caveats

- The fake is one controller family. That the assigned clock is harsher than
  the K-gate follows from the mechanism and holds for any controller that waits
  for its action before deciding. How much harsher it is for a model depends on
  its command count and on whether it plans past its in-flight action, which
  only step 2's Luna runs can show.
- The realized gap is endogenous: a team that dies early or idles at the outpost
  changes it. It is a covariate, not a control.
- The scripted rows use 20 of the 30 phase A seeds so that the new cells pair
  with them; the 30-seed phase A numbers differ in the third decimal.
- The fresh-delay bands have five arms, the assigned bands nine.
