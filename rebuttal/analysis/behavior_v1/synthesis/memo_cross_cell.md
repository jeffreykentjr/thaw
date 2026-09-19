# Cross-cell synthesis memo

Sources: memo_terra.md, memo_luna.md, memo_nemotron.md, memo_scripted.md
(each built from every reading record of its subject, cross-checked against
the digests, mechanical codes and the quantitative tests H1 to H15 in
queries/quant_summary.md), the cell summaries, and rubric.md. Unit ids and
ticks are as cited in those memos; this memo cites the memo and the unit.
Coverage: all 452 reading-set units and 148 scripted digests were read;
446 of 452 records pass the hard validator (the six exceptions are two
parse failures and four records with one uncitable code each; their other
codes stand).

## 1. By model: what each controller is

terra plays a DP-shaped game in form: an explicit two-lane split held across
every compaction, four-slot trips on essentially every paused trip,
preemptive refills in the first half, act-heavy turn use. Its wins are thin
and its losses are arithmetic on the power lane after the near cryo node is
stripped by full-batch harvesting and the lane moves to the 370-tick Z4
node (long-haul lock, 13 units; memo_terra 1). Two behaviors the rubric did
not anticipate shape its outcomes: energy self-gating (agents parked to
recharge while a lane collapses, 19 units) and the terminal coast (service
stops on a runway projection and the binding lane finishes at 2 to 7 of 50,
29 units). Under the clock it dies of per-slot serialization (a four-slot
trip is about 14 latency-priced dispatches) followed by batch shrinkage to
single-slot emergency runs that deliver +3 power against a 0.039 drain;
injected and replay arms show the same mechanism at the same dose (H13).

luna holds the same plan (one agent per lane, restated verbatim at every
compaction, R10 28/28) and fails at execution: power falls under 25 percent
early, the near node depletes, the carrier is sent on the 740 to 1500-tick
Z4 cycle that exceeds power's runway, the lane empties in transit, and the
second agent idles at the outpost or banks a healthy lane (memo_luna 1;
E160lo s202/s204/s208). Its three-slot mean is bimodal, not a policy: winners
batch near four, losers 1 to 2, and the fourth slot is dropped for depletion,
an energy misbelief, or haste (H1 r 0.84 within luna). Energy exhaustion is
a luna trait (16 to 462 exhausted ticks per paused cell; terra 0 on the
economy configs). Under the LATSTRESS clock luna dies as terra does but
earlier: a third of its turns are observes and its first outage closes 139
ticks late instead of 81; the mechanics signature is deposits aimed at slots
already emptied by a completed process. Its 8 Hz wins on the 18000-tick
configs are recovered wins created by the loss of long unattended advances
and of exhaustion, not by better runway judgment. High effort buys cadence
and full batches, not judgment (R3, R4 met 0/6 at high effort).

Nemotron loses almost everywhere (1 win in 159 read units) by throughput
arithmetic: one 5-unit slot per 500 to 900-tick round trip against a
0.0082 power drain, so buffers slide from tick one even in error-free units.
Its reasoning ranks lanes by runway correctly and then returns the agent to
the outpost after one gather; where it computes the per-trip deficit the
next dispatch does not change (memo_nemotron 1). Both agents converge on
one lane; whole lanes go unserved; energy misbeliefs ("gathering needs no
energy", "exhausted is a display bug") produce retry loops; a family of
tool-surface failures (agent -1 calls, malformed arguments, no-tool storms,
inert gathers read as success) inflates its failure counts. At high effort
the plan batches four slots until the first compaction, then reverts to one
(2.56 to 1.27 slots per trip before/after, 12 units); every archived
compaction summary was "Summary unavailable." (a harness defect), but the
fixed-harness re-run reproduces the decay with working summaries, so it is
model behavior (memo_nemotron.md section 9). Under the clock it acts less rather than
differently (dispatches per ktick 141 to 23 to 14), observe share pins at
0.5, and 30 to 64-turn observe runs narrating route progress are the
proximate killer on the 1x replay configs.

The scripted controllers are not one thing. The runner-default reactive
heuristic runs both agents in lockstep on the same trip, banks thermal to 48
of 50 while power sits at 9 in round one, never visits zone 4 or 6 (far-node
share 0.000 in 60 cells), and at K=1 loses on the four harder 18000-tick
configs by a one-slot power treadmill after the near node depletes. The
commit-window variant (the capability matrix's K=1 = 1.00 rows) wins at K=1
through a 20-tick versus 16-tick re-dispatch slip that keeps the trajectory
off the depletion knife edge, and is identical to the reactive variant at
every K of 8 or more; its FLOODR3 win ends with integrity 1.07 (memo_scripted
1, 6). With K the heuristic degrades by idle at gate boundaries with correct
lane choice (0/40 off-critical gathers at K=13) and both agents in one zone,
so the first outage is fatal. Fixed cadence phase-locks it: at cv 0 it loses
K=8 and K=16 on the 18000-tick configs where the archived cv 0.5 runs win
30/30. The DP ideal idles 25 to 67 percent by design, splits lanes, uses the
far nodes, and holds buffer floors near 18.

## 2. By dose: what the clock does to whom

On LATSTRESS the mechanism is one arithmetic for every controller: a cycle
needs about fourteen dispatches per agent, each dispatch costs the realized
gap, and above the certified holdable (8.8) no controller completes a trip
inside power's runway. The controllers differ in what they lose first. At
gap 13 the lockstep heuristic loses coverage (both agents at Z3 when power
dies, one fatal dip) and terra, batching worse (2.6 versus 4.0), wins by
splitting agents and closing seven outages per episode at an 81-tick lag
(memo_scripted 4; H2). At gap 24 units per dispatch bind, four-slot
discipline out-delivers terra (9.9 versus 7.8 deposits per ktick), and
division buys nothing. So "terra above the heuristic at gap 13, below at gap
24" is a change of binding constraint, not a capability that appears and
disappears; the same mechanism in the injected arm (H13) says it is the
latency, not the tool surface. luna at its dispatch gap of 19 sits at the
heuristic (0.46 versus 0.49) with observe share 0.35; Nemotron at gap 31.5
sits below (0.30 versus 0.38) with observe share 0.51 and single-slot trips.

Two instrument facts belong with this. The program's 4c gap axis is the
per-turn latency advance (median of latency_advanced_ticks over all turns,
observes included), not the dispatch-to-dispatch gap: terra 12, luna 12,
Nemotron 19 at 8 Hz on that axis; 13, 19, 31.5 on the dispatch axis. The
claims survive on either axis but the matched-gap frame must name its axis
(quant_summary, gap-axis resolution). And on the 18000-tick configs the
heuristic's realized gap at K=8 is already 34 to 46 because nothing is
dispatched while both agents are mid-action, so the 8 Hz LLM cells (gap 25
to 27) have no gap-matched scripted point (memo_scripted 6).

On the 18000-tick configs the clock does not kill terra or luna at 8 Hz: the
500 to 900-tick service loop absorbs a 12-tick advance per turn, observe
replaces wait_for, and luna does better than paused (E133B50 1.00 versus
0.89, THAW 0.94 versus 0.79, FLOODR3 0.93 versus 0.63, n 2 to 4) because the
paused arm's long unattended advances and energy exhaustion disappear
(memo_luna 2; H7). Nemotron dies there of observe runs. Mechanics errors rise
with dose for terra and luna (terra failed preconditions 0.25 to 5.27 per 100
turns, r 0.79 with gap) and fall for Nemotron because it stops acting (H15).
Stale-basis dispatch is chronic for terra (60 to 67 percent at 8 and 16 Hz,
the same in the terminal segment) and mostly harmless, so ERR.stale_dispatch
as defined discriminates nothing (H4).

## 3. By condition

Economy (E133B50, E160S130B50). One loss mechanism for the two GPT models:
power lane supply after near-node depletion, with the second agent left on
healthy lanes. terra survives it by re-crewing or timing; luna does not.
Nemotron never reaches the mid-game.

THAW. terra uses the unlocked zones within one loop (11/11; reassign lag 54
ticks), luna late (311; 2/7 use unlocks), Nemotron never (H8). Far zones
lengthen the power loop and cost terra's one THAW loss; luna's THAW losses are
the economy mechanism.

FLOODR3. Correction after the raw-trace pass (queries/raw/raw_summary.md
Q8): the z0-z5-z3 bypass (route 7) is traversed in 19 of 28 FLOODR3 units
(terra 12 of 14), mostly inside flood windows; the zone-5 dwell feature read
transit as absence. Detours do not decide outcomes: floods are survived by
banking power before the first flood window and waiting on reserve. terra's
seven losses are one shape: power under 10 percent from depletion or flood
waiting, the sole power runner committed across route 3 into the third flood
window and frozen with cargo, then an advance-only terminal segment (memo_terra
1). The periodic schedule is never modeled by any model. Readers coded
ADAPT.flood_detour on 0.69 of terra FLOODR3 units against a feature value of
0.000: the feature was wrong, the readers were right (raw Q8).

LATSTRESS paused. Loose economy, so terra and luna survive; the reading says
by clock-gaming rather than loop discipline (R12 met 0/10 for luna; 151-tick
cycles against the DP's 98; long advances draw power to 2 to 7 of 30; one win
by six ticks). Nemotron survives 1 of 6 keeper units. Under the clock, above.

## 4. By effort

terra on FLOODR3: no behavioral signature at n 4 versus 7 (0.94 versus
0.92; same loss shapes). luna on E160S130B50: +0.25 survival through cadence
and full batches (gathers per trip 3.0 to 3.9, dispatch gap 50 to 37), with
the same long-haul mistake, the same banking, and worse energy (H6). Nemotron
on E133B50: +0.14 through fewer interrupts (8.2 to 0.08 per 100 dispatches),
fewer observes and less exhaustion; batching improves only before the first
compaction because the summaries are unavailable and the plan is lost. So
effort helps models with headroom (4b holds), and the channel is different
per model: cadence and batching for luna, mechanics and decision economy for
Nemotron. P4 predicted R3 and R7; the records say R2 and R9.

## 5. Wins versus losses, and the rubric

Within cells, the survival lever is batching for the GPT models (terra 8 Hz
r 0.87; luna r 0.84) and activity for luna under the clock (the longest 16 Hz
survivors act more and fail more preconditions, so a met R9 marks passivity).
Between cells, rubric conformance separates the models (between-cell r 0.80)
far more than it separates episodes (within-cell r 0.18; H12): the rubric is
a model-class instrument, not an episode predictor. Dimension by dimension:

- Held as predicted: R2 orders the models (terra 3.5 to 3.7, luna 2.9 to
  3.0, Nemotron 1.0 to 1.7 gathers per trip) though with overlapping CIs on
  two of four configs; R7 separates the models under the clock (observe share
  0.08 / 0.35 / 0.51 at 8 Hz); R8 orders THAW reactivity exactly; R9 holds in
  paused play; R10 holds wherever compaction happens (H11 refuted the
  compaction-break prediction); R11 and R1 track the losses.
- Failed as predicted: R5 (continuous service) is met by no LLM unit in any
  arm, because the clock is spent on waits, energy recharge and node
  husbandry; R6 is met by almost everyone and by the DP least (the ideal
  idles agents on purpose); R4 does not separate terra from luna (0.30
  versus 0.37); R12 is met by nobody; R3 fails for terra almost everywhere
  because terra wins with power at 2 to 7 of 50.
- Rubric misses (P6): energy management (all three models run agents toward
  exhaustion; the heuristic and DP never below 45), the terminal coast, node
  over-harvest and long-haul lane lock, and the per-dispatch cost of a trip
  under latency. These carry more of the outcome variance than R3 and R4.
- Predictions: P1 weak (within-cell r 0.18); P2 wrong as written (terra's
  gap-13 edge is division and recovery, not batching or observe economy; at
  gap 24 the heuristic's batching wins); P3 half right (R3 separates terra
  from luna, R4 does not; R9 and R2 do under the clock); P4 wrong on channel;
  P5 half right (the heuristic degrades by gate-boundary idle as predicted;
  the LLMs degrade by stale and failed dispatches, not by polling, except
  Nemotron); P6 confirmed.

## 6. Instrument soundness (what the reading says about the measurement)

What the instrument captures faithfully: the trace plus bin reproduce
survival, deposits, offline intervals, integrity and observed zone exactly
(verification.md; qa_digests.md); the digests carry every compaction summary
byte for byte and every failure; the readers' cited ticks check out.

What the instrument does that the models did not:
- Nemotron's censored units: 13 of 159 read units end in provider failure or
  output-cap truncation with lanes healthy and are scored as losses in the
  read set (the keeper cells exclude provider failures but not output-cap
  truncations); its 100 percent summary failures (a harness defect, since fixed and re-run
  with no change to the cells) removed its plan text at each compaction; its Converse effort semantics (low = reasoning off)
  make the cross-provider effort contrast a different experiment; its 31.5-tick
  dose at nominal 8 Hz (no caching, slower inference) is heavier than the GPT
  models' 13.
- Two luna LATSTRESS replay units (seed-p_luna_lat s217, s240) are single-turn
  latency spikes of 827 and 935 ticks, uncensored, cost USD 0.002; they should
  be infra-excluded.
- Inert gathers return ok; agent -1 calls are accepted and logged as failures;
  "exhausted" is returned at positive energy with no threshold surfaced;
  advance_ticks fails during floods. These inflate Nemotron's error counts.
- The capability matrix's heuristic K=1 = 1.00 rows are the commit-window
  variant; the runner default loses at K=1 on four configs; the THAW K=8
  holdable is a cv 0.5 fact. Any "heuristic at K" statement must name the
  variant and the jitter.
- The 4c gap axis is the per-turn advance; the dispatch gap is larger for
  observe-heavy controllers.
What the digest and reader did that the data did not: ERR.stale_dispatch fires
on paused units through arrival bets and long legs (readers 0.89 of paused
econ units, mechanical 0.00 to 0.12); COORD.idle_agent and LAT codes were
applied to paused arms where idle is a wait_for choice; the zone-5 dwell feature
under-read the detours the readers coded; the X step list moved to the
sidecar hid per-dispatch STALE flags from readers of long units. Cross-reader
agreement over 45 double-read units is moderate (pooled kappa 0.34 to 0.82
by family, lowest on the threshold families now assigned mechanically), and
Opus assigns 17 to 20 codes per unit against Sonnet's 11 to 13, so TURN and
idle prevalences are reader-sensitive; the mechanical codes are the record
for those families.

Verdict: the trace/bin pair is a sound instrument for behavior on the
survival task, with the four caveats above (censoring, effort semantics,
tool-surface leniency, scripted-reference labelling) to be stated wherever
the keeper numbers are used. The digest-plus-reader layer is sound for
mechanism and narrative and unreliable for threshold codes, which the
mechanical layer replaces.

## 7. Can capability be intuited from behavior alone?

Yes, on three behaviors that carry the terra > luna > Nemotron ordering
without looking at survival: slots per trip (batching), whether the second
agent is re-crewed to the binding lane before an outage, and observe economy
under the clock. A fourth, energy discipline, separates the GPT models from
Nemotron and terra from luna. The DP-shaped form of terra's play (split,
four-slot, preemptive) is visible in the first two compaction summaries of
any paused unit. What behavior does not show is the margin: terra's thin wins
and luna's losses share the same mid-game mistake (the long haul), and the
difference is re-crewing and timing, which needs the M buffer table, not the
narrative.

## 8. Claims for the report (with the memos that carry the citations)

1. One paused loss mechanism for the GPT models, two levers: power-lane
   supply after near-node depletion; terra re-crews and times, luna does not
   (memo_terra 1, memo_luna 1; H9, H1).
2. Under the LATSTRESS clock the loss is dispatch arithmetic for everyone;
   controllers differ in what binds first: coverage at gap 13 (terra wins by
   division), units per dispatch at gap 24 (the four-slot heuristic wins)
   (memo_scripted 4; H2, H13).
3. Batching is the within-cell survival lever for the GPT models and the
   cross-model ordering statistic; the rubric's R2 was right about the
   ordering and wrong about the mechanism at matched gap (H1, H2).
4. Energy self-management, the terminal coast, and node over-harvest are the
   rubric's misses and account for terra's thin wins and several losses
   (memo_terra 1, memo_luna 1; H7).
5. Nemotron's deficit is a per-lane reasoning defect (ranks lanes, never
   computes yield per trip) compounded by instrument effects (summary
   failures, censoring, tool-surface leniency, heavier dose); the capability
   ordering is robust to those effects but its size is not (memo_nemotron).
6. The scripted reference must be named by variant and jitter; the
   capability matrix's heuristic row and the THAW holdable rest on the
   commit-window variant and cv 0.5 respectively (memo_scripted 1, 2, 6).
7. Reasoning effort helps models with headroom through model-specific
   channels: cadence and batches (luna), mechanics and observe economy
   (Nemotron), nothing for terra at the ceiling (H6; memos).
8. The instrument is sound for the survival task with stated caveats; the
   reader layer is sound for mechanism and replaced by mechanical codes for
   thresholds (section 6).
