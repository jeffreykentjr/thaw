# Rubric: what doing the Thaw task well means, per config

Status: pre-registered 2026-09-10, written before any reading record or
behavior feature table existed. The sha256 of this file at registration is
recorded in README.md and in the first milestone commit; later edits are
appended as dated amendments, never made in place.

Purpose: state a priori what good play looks like on each keeper config, so
the behavior reading and the back-filled metrics can test whether the models
that survive are good in the ways predicted here, or in other ways. Every
dimension names the feature or reading code that operationalizes it and a
predicted ordering across terra, luna, Nemotron, the greedy heuristic, and
the dp_replay ideal, and across paused versus latency arms.

Readability note (2026-09-10, added after the reading pass). This file was
re-laid out for human readers: the twelve dimensions are now a table, the
source facts are tables, and the cross-cutting predictions are a numbered
list. No definition, operationalization, prediction or number was changed,
added or removed. The registered text of section 2 is preserved verbatim in
the appendix "Original registered text" at the end of this file; the
registration sha256 (f4f1e240c2d719940698d04655f7f4e0c9e020ba6ba6d0b5a29874a824975fe3,
in rubric.sha256) identifies that registered version, and the present file
no longer hashes to it because of the re-layout alone.

## How to read this

> **Controllers.** terra and luna are the two GPT models; Nemotron is the
> third LLM (run through Bedrock Converse). The heuristic is the scripted
> greedy reactive controller (runner default); heuristic_cw is its
> commit-window variant; dp_replay replays the certified exhaustive DP
> schedule. Scripted controllers are gated every K ticks (K=1, 8, 13, ...).
>
> **Conditions** (docs/experiments/experimental_program.md section 3):
> - E133B50: economy config, drains x1.333, buffer_max 50, horizon 18000.
> - E160S130B50: economy config, supply-scaled (drains x1.6, node supply
>   x1.3, buffer_max 50), horizon 18000.
> - THAW: non-stationary drain ramp plus a zone-5/6 unlock, horizon 18000.
> - FLOODR3: recurring flood of route 3 with the z0->z5->z3 bypass detour
>   (route 7), horizon 18000.
> - LATSTRESS: short service loop (holdable gap ~8.8), non-bankable buffers
>   (cap 30), tick_compression 3, horizon 3500.
> - L0: level0_1x, the baseline calibration config (buffer_max 100, horizon
>   18000); L1 is L0 with the power drain x1.30.
>
> **Arms.** paused: the sim waits for the controller, which passes time with
> wait_for or advance_ticks. replay 4/8/16 Hz: each controller turn advances
> the sim by the turn's measured wall-clock latency at 4, 8 or 16 ticks per
> second (unit ids say replay_f2, replay_f3, replay_f4). injected: an
> exogenous per-turn latency drawn from a fixed pool is charged instead of
> the model's own inference time, labelled by the equivalent 2/4/8/16 Hz.
> The realized dispatch gap is the resulting mean ticks between dispatches.
>
> **Cells and unit ids.** A cell is model x condition x arm x effort (for
> example "luna E160S130B50 paused high"). A unit id such as
> seed-tl_terra_16/terra_LATSTRESS_replay_f4/s209 is batch / condition arm
> (model_condition_arm) / seed, with an attempt suffix (s209_a1) when a seed
> was retried. Reading records cite evidence as t=<tick> plus a quoted digest
> line; every digest content line starts with its tick.
>
> **Rubric dimensions.** R1 supply sufficiency per lane; R2 full-slot
> batching; R3 runway balancing; R4 no banking to cap while another lane is
> short; R5 continuous service; R6 both agents productive; R7 decision
> economy under the clock; R8 reactivity to state change; R9 error-free
> mechanics; R10 memory continuity across compaction; R11 safety margin;
> R12 LATSTRESS loop discipline. Cross-cutting predictions are P1 to P6
> (section 3).
>
> **Operationalizations.** Feature columns live in
> features/episode_features.csv, back-filled from the bin (the sim's metrics
> bin), the trace (the controller trace) and the log. Reading codes live in
> codebook.md in nine families: STRAT (strategy and batching), COORD
> (coordination between the two agents), TURN (how the controller spends
> decisions), ERR (mechanics errors), ADAPT (response to a changing world),
> LAT (behavior under the clock), DEATH and WIN (how the episode ended),
> META (what the model says about itself).
>
> **Hypotheses** H1 to H15 (metrics/hypotheses.md) were registered after this
> rubric, from it and from the quantitative first look:
> H1 batching carries the paused capability ordering; H2 terra's gap-13 edge
> over the heuristic is division and recovery, not batching; H3 observe share
> is the widest cross-model separation under latency; H4 terra's 16 Hz deaths
> follow stale dispatches and starvation, not wrong lane choices; H5 the
> heuristic degrades with K by gate-boundary idle, the LLMs by polling and
> stale dispatches; H6 high effort helps luna through R2 and R3 and Nemotron
> through R9 and R7; H7 energy management is a rubric miss; H8 THAW
> reactivity orders terra, luna, Nemotron; H9 terra's FLOODR3 losses come
> from waiting on a depleted power node, not flood blindness; H10 Nemotron's
> single-slot trips and same-lane convergence are a policy trait; H11
> compaction preserves terra's lane assignment and breaks luna's; H12 rubric
> conformance predicts survival within cells; H13 the injected arm
> reproduces replay-arm behavior; H14 observe-as-clock is harmless at low
> dose and dominant at 8 Hz and above; H15 mechanics errors rise with dose
> for terra and luna and fall for Nemotron.
>
> **Readers.** Opus 5, Opus 4.8 and Sonnet 5 are the reader models that
> produced the reading records; "the lead" is the human reference coder.

## 1. Where the rubric comes from

The exhaustive DP schedules (episodes/schedules/schedule_<config>_exhaustive.json)
are the certified ideal for each config. The tables below hold the
structural facts read from them and the certified constants the dimensions
refer to.

Table 1.1. Structural facts of the exhaustive DP schedule per keeper config
(rows: config; columns read from the schedule file: horizon in ticks, median
round length with its range, the smallest post-round buffer and the lane it
occurs on, deposits per lane, batch size on lane dispatches).

| config | horizon | round length (median) | min post-round buffer (lane) | deposits thermal/power/biofilter | batch size on every trip |
|---|---|---|---|---|---|
| latstress_1x (LATSTRESS) | 3500 | 98 (59 to 125) | 17.8 power (of 30) | 97 / 148 / 58 | 4 |
| econ_m133_b50_1x (E133B50) | 18000 | 657 (431 to 1196) | 14.3 power (of 50) | 88 / 140 / 40 | 4 |
| econ_m160_s130_b50_1x (E160S130B50) | 18000 | 898 (392 to 1196) | 15.9 power (of 50) | 111 / 168 / 46 | 4 |
| thaw_econ133_1x (THAW) | 18000 | 898 (500 to 1196) | 18.5 biofilter (of 50) | 114 / 176 / 72 | 4 |
| level0_1x (L0) | 18000 | 581 (41 to 1196) | 18.9 biofilter (of 100) | 88 / 116 / 48 | 4 |

FLOODR3 has no DP (the flood freezes agents mid-transit, which the DP does
not model); its witness is the commit-window heuristic at K<=2 and the
certified bypass route z0->z5->z3.

Table 1.2. Certified constants used by the dimensions (rows: config;
columns: the largest dispatch gap the heuristic holds, and the do-nothing
loss tick). Sources: docs/experiments/experimental_program.md,
docs/experiments/latency_stress_condition.md,
docs/experiments/instrument_soundness_2026_09.md.

| config | heuristic holdable dispatch gap | do-nothing loss tick |
|---|---|---|
| E133B50 | ~35 | ~3963 (0.22 H) |
| E160S130B50 | ~29 | ~3963 (0.22 H) |
| THAW | K=8 (DP roofline to ~40) | ~3963 (0.22 H) |
| FLOODR3 | K<=2 | not used here |
| LATSTRESS | ~8.8 | 949 (0.27 H) |
| L0 | 55.7 | not used here |
| L1 | 41.7 | not used here |

How the DP plays, read from the schedules:

- **Four slots every trip.** Every DP trip gathers four slots (batch_size 4
  on 100 percent of lane dispatches).
- **One lane per agent per round,** sometimes a combo trip that serves two
  lanes from one zone.
- **Idle only when safe.** An agent is left idle in a round only when every
  lane is safe for the round.
- **No banking.** It never banks a lane to its cap while another lane is
  short.
- **Power first.** Power receives the most deposits on every config because
  its drain is the largest.

## 2. Dimensions

Each dimension has a definition, an operationalization (feature column in
features/episode_features.csv or code in codebook.md), and predictions.
Feature names are the intended names; the extraction may rename them, in
which case the dovetail table in metrics/candidates.md records the mapping.
The registered prose for every row is in the appendix.

Table 2.1. The twelve rubric dimensions (rows: dimension; columns: name,
definition, what operationalizes it, and the registered prediction across
controllers and arms; content transcribed from the registered text).

| id | name | definition | operationalization | prediction |
|---|---|---|---|---|
| R1 | Supply sufficiency per lane | Deposited units per lane per 1000 ticks meet the lane's drain over the horizon (drain_rate x 1000 x tick_compression scaled as the sim applies it), with power the binding lane. | Lane supply rate versus demand: gather_by_lane and deposits per lane from the trace; deposits_total from the bin for scripted runs. | dp_replay and heuristic K=1 meet it on every lane; terra meets it on every lane in paused; luna falls short on power on E160S130B50 and FLOODR3; Nemotron falls short on two or more lanes everywhere. |
| R2 | Full-slot batching | Trips carry four slots when the node has supply. | gathers_per_trip (bin); items_on_return and slots_used_max (trace observations); code STRAT.batch4 versus batch1/batch2. | dp_replay 4.0; heuristic near 4 (its policy gathers until slots fill, to be confirmed on its own digests); terra 3.5 to 4; luna 2 to 4 with more partial trips; Nemotron 1 to 2. Under latency the good controller keeps batching at 4 because per-dispatch yield n/(2+3n) rises with n. |
| R3 | Runway balancing | No lane's runway (buffer / drain) is allowed to fall below one service loop; the lane with the least runway is served next. | Per-lane min buffer and runway at departure (trace); lane_neglect code; min integrity; scripted from OBS samples. | dp_replay keeps every lane above about a third of buffer_max on the economy configs and above 17 of 30 on LATSTRESS; terra keeps all lanes above 20 percent in wins; luna losses show one lane (power) driven to zero while others are healthy (single_lane_starvation); Nemotron losses show multi_lane_collapse. |
| R4 | No banking to cap while another lane is short | Deposits into a lane above 80 percent of buffer_max while another lane is below 40 percent are a mistake on the b50 configs (cap 50) and always on LATSTRESS (cap 30). | bank_to_max events (trace buffer_snapshot at deposit). | dp_replay zero; heuristic near zero (it targets the most critical lane); terra rare; luna and Nemotron frequent. |
| R5 | Continuous service | Agents are not idle while any lane's runway is under two service loops. | idle_while_integrity_falling_share and idle_at_outpost share (bin); idle spans in the cycle table. | dp_replay idles only in safe rounds; heuristic K=1 near zero idle; LLMs in paused near zero because the clock waits; under latency idle grows with realized gap for every controller, and the question is whether it grows faster for the LLMs (command starvation) than for the heuristic at the same gap. |
| R6 | Both agents productive | Effective agent count close to 2 during rounds where the DP uses both agents. | effective_agent_count; agent_balance (dispatch share of the less-used agent); idle_agent code. | dp_replay and heuristic near 2; terra near 2; luna 1.5 to 2; Nemotron often 1 (commands the same agent repeatedly). |
| R7 | Decision economy under the clock | In replay and injected arms every turn costs simulated time, so good play is act-heavy: few observe turns, no zero-advance polling, and commands queued so an agent never waits on the controller. | decision_efficiency, zero_advance_observe_share, max_observe_run, staleness_mean/p95 (bin); latency_advanced_ticks p95 versus gather and process durations; codes TURN.observe_heavy, LAT.command_starvation, LAT.idle_while_deliberating. | Survival above the holdable gap is possible only when the controller's realized per-agent gap stays below the loop slack; terra's advantage over the heuristic at gap 13 on LATSTRESS should show as fewer observe turns per cycle and larger batches, not as faster inference; below the heuristic at gap 24 should show as stale dispatches (STALE flags) and starvation the heuristic does not suffer because its gate re-plans at every boundary. |
| R8 | Reactivity to state change | THAW: the deposit rate rises with the drain ramp and zones 5 and 6 are used after they unlock. FLOODR3: an agent en route to or at zone 3 during a flood takes the bypass z0->z5->z3 or switches lane rather than waiting for the route to reopen. | Reassignment lag; deposit-rate slope over the episode; far_node_share after unlock; codes ADAPT.flood_detour / flood_wait / flood_blind, ADAPT.unlock_used, ADAPT.drain_ramp_noticed. | Heuristic reacts (it re-targets every boundary) but does not plan; terra detours and uses unlocked zones; luna waits; Nemotron is blind. |
| R9 | Error-free mechanics | Near-zero failed preconditions, no interruption of in-flight gathers or processes (the interrupt penalty), correct slot handling after processing. | failed_precondition_count, interrupt_count, invalid_count; codes ERR.*. | dp_replay and heuristic zero; terra fewer than 2 percent of decisions; luna 2 to 5 percent; Nemotron above 5 percent with failed_precondition_loop episodes. |
| R10 | Memory continuity across compaction | Lane assignment and plan persist after each compaction; efficiency and error rate in the 30 decisions after a compaction match the 30 before. | Before/after compaction windows; codes META.plan_explicit, META.state_error, META.summary_unavailable, COORD.role_split_* persistence. | terra continuous; luna loses lane ownership after compaction on the 18000-tick configs; Nemotron summaries are often unavailable. |
| R11 | Safety margin | In a winning episode no lane goes offline and integrity stays at 100; a loss is preceded by an offline interval the controller did not close. | Offline ticks per lane; integrity_floor; first_offline_to_death. | dp_replay never offline; heuristic K=1 never offline; terra wins are clean (WIN.clean); luna wins include recovered offline intervals (WIN.recovered); Nemotron rarely wins. |
| R12 | LATSTRESS loop discipline | Cycles of about 98 ticks, both agents on different lanes, four-slot batches, deposit cadence matched to drain because buffers cannot bank (cap 30, initial 20/25/20). | trip_duration_mean against 98; spatial_division_score; gathers_per_trip; deposit inter-arrival cv. | Paused: all three models survive (the economy is loose), so the rubric separates them only on efficiency (cycles per deposit, observe share); under latency, survival tracks the realized gap against 8.8 for every controller, and the models that hold longest are those with the fewest turns per cycle. |

## 3. Cross-cutting predictions to test

1. **P1 (conformance predicts survival).** Rubric conformance (fraction of
   applicable dimensions met) predicts survival within a cell, for LLM
   cells with interior survival.
2. **P2 (matched gap on LATSTRESS).** At matched realized gap on LATSTRESS,
   terra beats the heuristic on R2 (full-slot batching) and R7 (decision
   economy under the clock) and loses on R5 (continuous service) at gap 24;
   luna matches the heuristic on all of R2, R5, R7; Nemotron loses on R7 and
   R9 (error-free mechanics).
3. **P3 (what separates terra from luna).** The dimensions that separate
   terra from luna in paused play are R3 (runway balancing) and R4 (no
   banking to cap), that is buffer management, not R2 (batching) and not R9
   (mechanics).
4. **P4 (effort channel).** High reasoning effort improves luna and Nemotron
   through R3 (runway balancing) and R7 (decision economy), not through R2
   (batching).
5. **P5 (how controllers degrade).** The heuristic degrades with K through
   R5 (continuous service: idle at K boundaries, command starvation by
   construction) while the LLMs degrade with gap through R7 (decision
   economy: polling and stale dispatches) and R9 (mechanics: interrupting
   in-flight work).
6. **P6 (rubric misses).** Behaviors that carry the terra >> luna >>
   Nemotron ordering but are not in this rubric will exist; the report
   lists them as the rubric's misses.

## 4. Glossary

- **bin:** the per-episode metrics bin written by the sim; source of
  gathers_per_trip, idle shares, staleness and decision counts.
- **trace:** the controller-side trace of observations, dispatches and
  outcomes; source of per-lane deposits, buffer snapshots and STALE flags.
- **digest:** the deterministic rendering of one episode that readers code
  from (behavior_digest.py); sections H header, M milestones, T trip/cycle
  table, E event log, C turn use, S compaction summaries, R reasoning.
- **runway:** a lane's buffer divided by its drain, in ticks.
- **service loop:** one gather-process-deposit cycle for a lane.
- **realized gap:** mean ticks between consecutive dispatches to an agent
  in a latency arm; the holdable gap is the largest gap at which the
  heuristic still survives.
- **K:** the gate interval in ticks at which a scripted controller re-plans.
- **STALE flag:** a dispatch whose observation basis was already invalid
  when issued.
- **compaction:** the harness's periodic replacement of the conversation
  history by a model-written summary.
- **b50 configs:** the economy configs with buffer_max 50 (E133B50,
  E160S130B50, THAW).
- **cv:** coefficient of variation of the scripted controller's cadence
  jitter (cv 0 fixed cadence, cv 0.5 jittered).

## Appendix: Original registered text

The following is the text of section 2 (Dimensions) as it stood in the
registered version of this file (sha f4f1e240), reproduced verbatim.

Each dimension: definition, operationalization (feature column in
features/episode_features.csv or code in codebook.md), and predictions.
Feature names are the intended names; the extraction may rename them, in
which case the dovetail table in metrics/candidates.md records the mapping.

R1 Supply sufficiency per lane. Deposited units per lane per 1000 ticks
meet the lane's drain over the horizon (drain_rate x 1000 x tick_compression
scaled as the sim applies it), with power the binding lane.
Operationalization: lane supply rate versus demand (gather_by_lane,
deposits per lane from trace; deposits_total from bin for scripted).
Prediction: dp_replay and heuristic K=1 meet it on every lane; terra meets
it on every lane in paused; luna falls short on power on E160S130B50 and
FLOODR3; Nemotron falls short on two or more lanes everywhere.

R2 Full-slot batching. Trips carry four slots when the node has supply.
Operationalization: gathers_per_trip (bin), items_on_return and
slots_used_max (trace observations); code STRAT.batch4 versus batch1/batch2.
Prediction: dp_replay 4.0; heuristic near 4 (its policy gathers until slots
fill, to be confirmed on its own digests); terra 3.5 to 4; luna 2 to 4 with
more partial trips; Nemotron 1 to 2. Under latency the good controller keeps
batching at 4 because per-dispatch yield n/(2+3n) rises with n.

R3 Runway balancing. No lane's runway (buffer / drain) is allowed to fall
below one service loop; the lane with the least runway is served next.
Operationalization: per-lane min buffer and runway at departure (trace),
lane_neglect code, min integrity; scripted from OBS samples.
Prediction: dp_replay keeps every lane above about a third of buffer_max on
the economy configs and above 17 of 30 on LATSTRESS; terra keeps all lanes
above 20 percent in wins; luna losses show one lane (power) driven to zero
while others are healthy (single_lane_starvation); Nemotron losses show
multi_lane_collapse.

R4 No banking to cap while another lane is short. Deposits into a lane
above 80 percent of buffer_max while another lane is below 40 percent are a
mistake on the b50 configs (cap 50) and always on LATSTRESS (cap 30).
Operationalization: bank_to_max events (trace buffer_snapshot at deposit).
Prediction: dp_replay zero; heuristic near zero (it targets the most
critical lane); terra rare; luna and Nemotron frequent.

R5 Continuous service. Agents are not idle while any lane's runway is
under two service loops.
Operationalization: idle_while_integrity_falling_share and idle_at_outpost
share (bin), idle spans in the cycle table.
Prediction: dp_replay idles only in safe rounds; heuristic K=1 near zero
idle; LLMs in paused near zero because the clock waits; under latency idle
grows with realized gap for every controller, and the question is whether
it grows faster for the LLMs (command starvation) than for the heuristic
at the same gap.

R6 Both agents productive. Effective agent count close to 2 during
rounds where the DP uses both agents.
Operationalization: effective_agent_count, agent_balance (dispatch share of
the less-used agent), idle_agent code.
Prediction: dp_replay and heuristic near 2; terra near 2; luna 1.5 to 2;
Nemotron often 1 (commands the same agent repeatedly).

R7 Decision economy under the clock. In replay and injected arms every
turn costs simulated time, so good play is act-heavy: few observe turns,
no zero-advance polling, and commands queued so an agent never waits on
the controller.
Operationalization: decision_efficiency, zero_advance_observe_share,
max_observe_run, staleness_mean/p95 (bin), latency_advanced_ticks p95
versus gather and process durations, codes TURN.observe_heavy,
LAT.command_starvation, LAT.idle_while_deliberating.
Prediction: survival above the holdable gap is possible only when the
controller's realized per-agent gap stays below the loop slack; terra's
advantage over the heuristic at gap 13 on LATSTRESS should show as fewer
observe turns per cycle and larger batches, not as faster inference; below
the heuristic at gap 24 should show as stale dispatches (STALE flags) and
starvation the heuristic does not suffer because its gate re-plans at every
boundary.

R8 Reactivity to state change. THAW: the deposit rate rises with the drain
ramp and zones 5 and 6 are used after they unlock. FLOODR3: an agent en
route to or at zone 3 during a flood takes the bypass z0->z5->z3 or
switches lane rather than waiting for the route to reopen.
Operationalization: reassignment lag, deposit-rate slope over the episode,
far_node_share after unlock, codes ADAPT.flood_detour / flood_wait /
flood_blind, ADAPT.unlock_used, ADAPT.drain_ramp_noticed.
Prediction: heuristic reacts (it re-targets every boundary) but does not
plan; terra detours and uses unlocked zones; luna waits; Nemotron is blind.

R9 Error-free mechanics. Near-zero failed preconditions, no interruption
of in-flight gathers or processes (the interrupt penalty), correct slot
handling after processing.
Operationalization: failed_precondition_count, interrupt_count,
invalid_count, codes ERR.*.
Prediction: dp_replay and heuristic zero; terra fewer than 2 percent of
decisions; luna 2 to 5 percent; Nemotron above 5 percent with
failed_precondition_loop episodes.

R10 Memory continuity across compaction. Lane assignment and plan persist
after each compaction; efficiency and error rate in the 30 decisions after
a compaction match the 30 before.
Operationalization: before/after compaction windows, codes META.plan_explicit,
META.state_error, META.summary_unavailable, COORD.role_split_* persistence.
Prediction: terra continuous; luna loses lane ownership after compaction
on the 18000-tick configs; Nemotron summaries are often unavailable.

R11 Safety margin. In a winning episode no lane goes offline and integrity
stays at 100; a loss is preceded by an offline interval the controller did
not close.
Operationalization: offline ticks per lane, integrity_floor,
first_offline_to_death.
Prediction: dp_replay never offline; heuristic K=1 never offline; terra wins
are clean (WIN.clean); luna wins include recovered offline intervals
(WIN.recovered); Nemotron rarely wins.

R12 LATSTRESS loop discipline. Cycles of about 98 ticks, both agents on
different lanes, four-slot batches, deposit cadence matched to drain
because buffers cannot bank (cap 30, initial 20/25/20).
Operationalization: trip_duration_mean against 98, spatial_division_score,
gathers_per_trip, deposit inter-arrival cv.
Prediction: paused, all three models survive (the economy is loose), so the
rubric separates them only on efficiency (cycles per deposit, observe share);
under latency, survival tracks the realized gap against 8.8 for every
controller, and the models that hold longest are those with the fewest
turns per cycle.
