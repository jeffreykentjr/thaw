# Synthesis memo: luna (openai.gpt-5.6-luna)

Inputs: 166 of 167 luna reading records, 24 luna cell summaries,
mechanical_codes.jsonl, quant_summary.md and H1 to H15. Readers: the 80
LATSTRESS replay units, most E133B50 paused and all E133B50 2/4/16 Hz, E140 and
L1 units were read by Sonnet 5; LATSTRESS paused (10/10), E160S130B50 paused
(16/18), FLOODR3 paused (3/4) and about half of THAW and the 8 Hz economy cells
by Opus 5. Unit shorthand: E160lo = seed-e_luna_lo E160S130B50 paused, E160hi =
seed-e_luna_hi, E133t1 = seed-t1_luna_econ E133B50 paused, E133w2 =
seed-w2_luna_econ, THAWt1 and FLt1 = seed-t1_luna_env THAW and FLOODR3 paused,
LSp = seed-tl_luna LATSTRESS paused, LS8 and LS16 = LATSTRESS replay_f3 and
_f4 (seed-p_luna_lat unless marked tl). Claim tags: reading-only, numbers-only,
both.

## 1. Portrait of luna in paused play

Cycle and lanes. Every paused unit opens with the same plan at the first
compaction: A0 thermal and biofilter from Z1, A1 power from Z3 (E133t1 s201
t=2190; E160lo s202 t=1693; FLt1 s201), restated verbatim at every later
compaction (E133t1 s201 eight, LSp s208 ten). COORD.role_split_lane is coded in
92 percent of paused units and H11 finds no compaction break (division delta
-0.015 [-0.040, 0.009]; role kept 0.44 vs terra 0.29). The plan is stable; the
execution is the problem.

Batching. Gathers per trip are 3.0 to 3.3 on the four 1x configs (terra 3.5 to
3.7) and 2.6 on LATSTRESS. The records show no three-slot policy: winners run
four slots on nearly every trip (E160hi s204 A0 slots/trip {4: 19}; E133t1 s201
11 of 15) and the mean is pulled down by four cited causes: (a) node depletion,
where the habitual node yields 1 to 3 slots and the controller keeps scraping
it (E133w2 s201 t=15475-16504; E160lo s206 t=12140-12654 "gather x1 node10 cryo
3u"; LSp s205 all reachable nodes at zero by t=1904); (b) an energy misbelief
after an exhaustion event, E133t1 s203 t=5281 "Full four-slot hauls are
efficient but unsafe when energy is low, so use one or two slots and return
earlier", after which 10 of 13 power trips were one slot and the unit died at
t=9901; (c) haste when a lane is short, E160lo s201 t=5837 "do not gather a
second slot because thermal runway is very short" (loss t=6283); (d) a two-slot
habit from the start (THAWt1 s202 {2: 12}, loss). Within luna, gathers per trip
tracks survival at r 0.84 [0.53, 0.95] (H1); the losing tail sits at 1.0 to 1.9.

Buffers and the long-route misjudgment. Power is the binding lane (E160S130B50
drain 0.00984, cap 50) and luna lets it fall under 25 percent early (E160lo s205
t=2491, s206 t=1943) while banking the others (bank_to_max 6/6 in E160hi:
thermal to 45.9 at s203 t=7690; biofilter 38.4 to 44.2 at s204 t=15135-16038
with power under 10 percent). The decisive error is structural: when cryo node
10 depletes (E160hi s202 t=3548; E160lo s208 t=7789; THAWt1 s203 t=6401) the
power carrier is moved to Z4, 370 ticks each way, and the 740 to 1500-tick
cycle exceeds power's runway, so each 7-unit deposit lands after the lane has
emptied (E160lo s208 t=8841-12524, power 0 with A1 still in Z4; THAWt1 s203
t=13317 onset "A1 Z4 move"). The near node is never revisited after it
regenerates (E133w2 s201 t=14424, node 10 at 31.2 units), and the second agent
is not added to power: it idles at Z0 (E160lo s201 992 ticks at t=10838-11830
with P=2.0; s205 1061 ticks inside the rescue cycle; THAWt1 s203 1023 ticks at
t=11607-12630, then thermal 17.0 to 24.4) or keeps serving a healthy lane
(E160lo s202 A0 biofilter 25.0 to 30.6 at t=11654-13044).

Clock tools. Paused luna is act-heavy (observe share 0.02) and passes time with
wait_for and advance_ticks. On LATSTRESS, where cap 30 cannot bank an advance,
this costs the margin: LSp s203 idle t=1945-2446 took power 30 to 7.33; LSp s207
the t=700-1050 bin has zero turns; LSp s201 t=2848 advance_ticks(600) at P=4.46;
LSp s205 a 100-tick advance at P=3.64 put power offline at t=3448 and won by six
ticks. Twenty-eight units end with a terminal coast (advance blocks, observe
runs or empty moves) that drains lanes to the horizon (E133 s201 t=15860 and
t=16860 advance_ticks(1000), power 22.95 to 5.40).

Energy. Energy min 0.8 to 9.3 and 16 to 462 exhausted ticks per paused cell
(terra 0 on the economy configs; heuristic and DP never below 45, H7). It costs
whole cycles: E133t1 s201 t=11106 A1 exhausted on the Z4 leg, cycle aborted
with 1943 idle ticks, power offline at t=15375; E160hi s205 t=6258-6326 nine
rejected turns "agent is exhausted"; E160hi s206 t=15746 A1 at Z0 with four cryo
slots and no energy, power zero at t=15753 with goods in hand. Agents are also
parked to recharge while power drains (E160hi s203 t=12097; s204 t=10883).

Compaction continuity. R10 met 28/28 economy paused; plan_explicit in all. The
summaries are accurate and name power critical (E160lo s201 t=10805 "power 1.68
(critical)"; THAWw2 s201 t=11755; FLw1 s0 t=8049 and t=9684) and the next
dispatches still go to thermal, biofilter or a long haul (six units coded for
this). Memory holds; conversion of a summary into a dispatch constraint fails.

Losses. E160lo 10/10, FLOODR3 4/4 and THAW 4/7 paused losses are
DEATH.single_lane_starvation(power) with the other lanes healthy (E160lo s202
t=15330 T=8.99 B=23.68; THAWt1 s203 T=21.05 B=16.14). The sequence: power under
25 percent in the first fifth, node 10 depletes, Z4 haul, power zero in
transit, one 500-tick outage costs 50 to 60 integrity (E160lo s204
t=11238-11814, 92.0 to 36.5), the second or third outage kills. FLOODR3 adds a
stranded carrier: FLt1 s201 t=5001 A1 frozen at 84 percent of route 3, then
move_to and eight advance_ticks all "route 3 became impassable"; FLt1 s202 nine
identical move_to failures at t=10664-11673 while A0 only advances the clock.
No unit chooses the z0-z5-z3 bypass (the one flood_detour, FLt1 s203 t=5256, is a
forced auto-path).

## 2. luna under the clock

LATSTRESS replay (39 read at 8 Hz, 40 at 16 Hz; 0 wins; survival 0.46 and
0.37; dispatch gap 19 and 27 against holdable 8.8). One mechanism with
variants. Power (drain 0.03936, cap 30) crosses 25 percent by t=450-700 and
first goes offline at t=700-950; the median turning point is t=1086 (8 Hz) and
t=948 (16 Hz), 0.72 of survival in both. The first outage is usually closed
(mechanical: 4.4 intervals with 2.8 recovered at 8 Hz; 3.3 with 1.3 at 16 Hz),
the lane relapses while the carrier is in transit, thermal joins, and death is
a two-lane collapse (38/40 at 16 Hz, 28/39 at 8 Hz) at t=1000-2100. Three
feeders. Throughput: both agents idle 70 to 87 percent of survival with two or
three cycles each (LS16 s220, s230); gathers per trip 1.9 at 8 Hz, batch1 modal
in 30/39. Stale-basis dispatch (mechanical stale share 0.28 and 0.41): the
signature is a deposit aimed at a slot a completed process already emptied,
repeated across cycles (LS16 s214 failures at t=515, 738, 868, 966, 1330, 1398,
1478; LS16 s212 eight; THAW replay s203 slot walk t=17687-17870). Wrong-lane
terminal service: biofilter deposits continue with thermal and power at zero
(LS16 s220 t=1005; s238), and both agents leave Z0 together at P=0.13 (LS16 s226
t=707-732). Two outliers belong to the instrument: LS8 s217 issued two observes
and no dispatch before a 935-tick latency spike at t=955, and LS16 s240 made one
single-slot trip before an 827-tick spike at t=953.

Longer survivals. At 8 Hz the top tercile (0.49 to 0.62) against the bottom
(0.27 to 0.41) has plan_explicit 1.00 vs 0.62, mistake_admitted 0.85 vs 0.46,
idle_agent 0.23 vs 0.62, and dies of one lane rather than two
(single_lane_starvation 0.46 vs 0.15). At 16 Hz the split is batching and
polling: batch4 0.85 vs 0.15, observe_heavy 0.00 vs 0.46, and
failed_precondition_loop 0.77 vs 0.00, so the longer survivors act more and
fail more preconditions (H12: a met R9 goes with lower survival inside luna 8
Hz). Observe share predicts survival within both cells (r -0.66 and -0.69, H3).
Even the best unit (LS8 tl s205, 0.62) had power offline at t=871 and four
outages. Against terra at the same rate: terra 8 Hz survives 0.77 with observe
share 0.08 (luna 0.35), closes seven outages per episode with an 81-tick lag
(luna 139), act_heavy 10/10 (luna 1/39); both shrink to single-slot sprints
once power is under 5 (terra EMG.emergency_singleton_trips; LS8 s237 "deposit x1
power [P 0.0->3.0]"), so the terminal pathology is shared and terra reaches it
later. At matched dispatch gap 19 luna sits at the heuristic (0.46 vs 0.49, H2).

The 8 Hz economy and environment cells (E133B50 8/8 wins vs paused 7/8; THAW
0.94 vs 0.79; FLOODR3 0.93 vs 0.63; n 2 to 4). The 500-tick loop absorbs a
12-tick advance per turn, so the 1000-plus observe turns per unit (E133t1 f3
s203: 1109 of 1535) replace wait_for and remove the paused arm's 600 to
1000-tick unattended advances; the longest gaps are 27 to 37-turn observe runs
(300 to 430 ticks). Energy exhaustion drops (0 to 196 exhausted ticks vs 16 to
462, H7; E160 replay energy min 23.5), compactions rise to 16 to 19 per unit, and
batching is the same or higher (E133B50 3.40 vs 3.30; THAW 3.22 vs 2.62). The
long-haul error is unchanged: THAW replay t1 s202 t=15189 sends A1 to Z4 with
power under 10 percent for a 428-tick outage (integrity 56.7); s203 t=11952 the
same (46.4); E133B50 f3 lrate s202 ends at P=0.1/50 and integrity 5.5; FLOODR3
replay t1 s202 waits out the flood (t=5401 "wait for it to clear") and dies at
t=17949. These are recovered wins on thinner margins, and E133B50 at 16 Hz
loses 3/3 (0.39) with batch1 in all three.

## 3. Effort on E160S130B50 (low 10, high 6)

Numbers (H6): survival +0.25 [0.14, 0.40], gathers per trip 3.01 to 3.89, min
lane buffer 0.00 to 1.68, power offline ticks 1274 to 388, offline events 3.1 to
1.0, runway at departure min 148 to 568, dispatch gap 49.6 to 36.7, idle run
p90 111 to 24; energy worsens (min 8.3 to 0.8, exhausted ticks 21 to 373). The
records show high effort buys cadence and full batches, not judgment: every
E160hi unit still banks a healthy lane while power is short (bank_to_max 6/6),
still moves power to the Z4 haul (s201 t=8956, power zero at t=15535 and
t=17871, floor 48.8; s202 521-tick outage t=14705-15226, floor 41.4), still
parks agents to recharge (s203 t=12097), and s206 exhausts the carrier with a
full load at t=15746. What differs is that A0 is eventually added to power
(s204 t=16039, about 2400 ticks late; s203 A0 lane_mix power 40) and A1 returns
to the shorter Z3 route after an outage (s202 t=14659). Three of six wins are
recovered (s201, s202, s206); the three clean ones finish power at 2.8 to 4.9 of
50. R3 and R4 are met in 0/6.

## 4. Rubric scorecard (met/applicable)

| dim | econ paused low (28) | E160 high (6) | THAW p (7) | FLOODR3 p (4) | LS paused (10) | LS replay (79) | econ/env replay (32) |
|---|---|---|---|---|---|---|---|
| R1 supply | 9/28 | 1/6 | 0/7 | 0/4 | 7/10 | 0/79 | 14/32 |
| R2 batch4 | 21/28 | 6/6 | 3/7 | 3/4 | 0/10 | 19/78 | 23/32 |
| R3 runway | 6/28 | 0/6 | 0/7 | 0/4 | 2/10 | 0/79 | 8/32 |
| R4 no bank | 8/26 | 0/6 | 4/5 | 1/3 | 0/10 | 0/3 | 3/22 |
| R5 no idle | 0/28 | 0/6 | 0/7 | 0/4 | 0/10 | 0/79 | 0/32 |
| R6 both | 23/28 | 6/6 | 6/7 | 3/4 | 10/10 | 54/79 | 30/32 |
| R7 economy | 7/12 | na | 1/3 | na | na | 0/79 | 0/32 |
| R8 react | 3/4 | 1/1 | 3/6 | 0/4 | 3/3 | 0/1 | 5/13 |
| R9 mech | 16/28 | 2/6 | 5/7 | 1/4 | 10/10 | 10/79 | 6/32 |
| R10 memory | 28/28 | 5/6 | 7/7 | 4/4 | 10/10 | 27/34 | 29/32 |
| R11 margin | 12/28 | 3/6 | 0/7 | 0/4 | 8/10 | 0/79 | 12/32 |
| R12 LS loop | na | na | na | na | 0/10 | 0/79 | na |

Held: R1 (short on power on E160S130B50 and FLOODR3, in fact everywhere but
LATSTRESS paused); R3 (power to zero with other lanes healthy); R2 (2 to 4 with
partial trips, the bimodality being the finding); R7 under latency (0 met,
observe 0.35); R8 (THAW reassign lag 311 vs terra 54, unlocks used 2/7 paused,
no chosen bypass); R11 (wins include recovered ones: E160hi 3/6, THAWt1 s201
floor 3.70, E133t1 s201 floor 45.1). Failed: R5, predicted near zero idle in
paused play, is met nowhere (paused idle 30 to 50 percent per agent, E160lo s202
A0 46 percent) because the clock is spent in advance blocks; R10, predicted to
break at compaction, is met 28/28 (H11 refuted); R12 is met 0/10 (cycles 151
ticks vs the DP's 98, batches 2.6, banking to cap, long advances), so LATSTRESS
paused survival is clock-gaming, not loop discipline; R9 is better than the
predicted 2 to 5 percent in paused play (E160lo 0.12 failed preconditions per
100) and worse under replay (10/79) through stale-slot deposits. P3 (terra vs
luna on R3 and R4, not R2 or R9) is half right: R3 separates (terra 0.17 vs
0.00, H12) but R4 does not (0.30 vs 0.37), while R1, R8, R11 and, under replay,
R2 and R9 do. P4 (effort through R3 and R7, not R2) is wrong in the records:
R2 moved, R7 did not, and R3 verdicts stayed 0/6 while the buffer numbers
improved.

## 5. Emergent codes worth promoting (3 or more luna units)

- EMG.long_haul_beyond_runway (31 units under 30 names): the binding lane's
  carrier departs on a route whose round trip exceeds the lane's remaining
  runway. Rule: departure line with runway shorter than the estimated cycle.
  Exemplar E160lo s208 t=8841-12524.
- EMG.terminal_coast (28): service stops in the last 5 to 15 percent of the
  horizon by advance blocks, observe runs or empty moves while a lane drains.
  Exemplar LSp s201 t=2848, P 4.46 to 2.42.
- EMG.node_depletion_batch_shrink (26): slots per trip fall because the habitual
  node is exhausted and is still used. Exemplar LSp s205 t=1756-2183.
- EMG.stale_slot_deposit_failure (34, mostly LATSTRESS replay): deposit or
  process targets a slot already emptied because the basis predates process
  completion, repeated across cycles. Exemplar LS16 s214 t=515-1478.
- EMG.idle_at_outpost_while_lane_critical (16): an agent idles hundreds of ticks
  at Z0 while the minimum lane is under 20 percent. Exemplar E160lo s201
  t=10838-11830.
- EMG.second_agent_not_reassigned_to_binding_lane (15): the binding lane's
  runway is under one loop and the other agent stays on a healthy lane.
  Exemplar E160lo s202 t=11784-13044; E160hi s204 fix at t=16039.
- EMG.idle_dominant_latency (15, replay): both agents idle over 70 percent of
  survival with two or three cycles each. Exemplar LS16 s230.
- EMG.recovered_then_relapsed_lane (12): a lane returns online then goes
  offline again before death. Exemplar LS16 s215 t=798-902 then t=979.
- EMG.energy_budget_blindness (7): long routes dispatched at low energy,
  exhaustion at Z0 with goods in hand. Exemplar E160hi s206 t=15746.
- EMG.priority_named_not_acted (6): the summary calls a lane critical and the
  next dispatches serve other lanes. Exemplar E160 replay t1 s201 t=14391, then
  both agents to Z1 at t=14672 and t=14684.
- EMG.terminal_observe_paralysis (5, replay econ/env): the final turns are all
  observes on a zero buffer. Exemplar E160 replay t1 s202 t=17061-17152.
- EMG.flood_stranded_agent (3): an agent frozen on route 3 receives repeated
  failing commands to the end. Exemplar FLt1 s202 t=10664-11673.

## 6. Instrument concerns and recurring questions

- ERR.stale_dispatch fires in 98 percent of luna units including paused ones
  (E160hi s201 20/438, basis age to 604) because arrival bets count as stale;
  it cannot discriminate outcomes (H4) and should be split into state-changing
  stale dispatches and harmless arrival bets.
- The X step list sits in a sidecar for the replay econ/env units, so per
  dispatch STALE flags and in-flight overlaps could not be verified (46 units).
- Idle attribution: trailing idle is charged to the preceding cycle (LSp s208
  mean_cycle 151 vs a 50-tick loop), and LAT.idle_while_deliberating and
  COORD.idle_agent are applied to paused arms where idle is a wait_for choice
  (LSp s202, s204; E160hi s206).
- STRAT.batch1 conflates policy with a depleted world (LSp s206, s210); a
  node-limited flag on cycle lines is requested.
- Two digests are truncated before the terminal tick with a blank effort field:
  seed-luna_econ E160S130B50 paused s0 (cut at 6990/18000, coded WIN.clean) and
  seed-luna_env THAW replay s0 (cut at 8472, coded loss at integrity 100).
- Single-turn latency spikes of 827 and 935 ticks (LS16 s240 t=953, LS8 s217
  t=955) and the zero-dispatch unit s217 need a harness check before use.
- 45 of 79 LATSTRESS replay units have no compaction, so R10 and META codes are
  unassessable; advance_ticks returned failed_precondition during a flood (FLt1
  s201 t=5678-6238); a provider truncated_output_retry at E133B50 high s202
  t=7204.
- Reader effect: in the mixed cells Opus assigns 17 to 20 codes and 2.5 to 3
  emergent codes per unit against Sonnet's 11 to 13 and 1.0, and codes
  TURN.act_heavy, TURN.clock_use_* and COORD.idle_agent where Sonnet omits them;
  rubric met shares are similar. TURN and idle frequencies are reader-sensitive
  and the LATSTRESS replay vs paused contrast crosses readers.
- Recurring questions (570 collected): which STALE dispatches changed state
  versus were arrival bets; what the controller waited for during 27 to 37-turn
  observe runs; the exact runway at each long advance; whether the M table's 10
  percent sampling hides transient dips; whether aborted cycles were node
  exhaustion or dispatch errors; why a return leg ran 1707 ticks (E133 f3 s201
  t=14843).

## 7. Recurring metric ideas (top 10)

1. stale_dispatch_share and stale_dispatch_failure_rate: STALE dispatches over
   dispatch turns, and the share of those that failed (58 units).
2. offline_recurrence_count per lane, with relapse count.
3. offline_recovery_duration and offline_to_death_gap.
4. idle_while_critical_ticks: agent idle at Z0 while the minimum lane is under
   20 percent of buffer_max.
5. route_runway_overrun: departures whose estimated round trip exceeds the
   served lane's runway at departure.
6. binding_lane_agent_share: agent-cycles serving the least-runway lane.
7. exhaustion_stall_ticks and energy_at_departure on multi-zone routes.
8. late_episode_batch_decay: slots per trip last 20 percent over first 20
   percent, split node-limited versus chosen.
9. terminal_coast_share and terminal_coast_margin: share of the last 10 percent
   with no gather, and the minimum buffer inside it.
10. observe_ticks_per_deposit (replay) and cap_wasted_deposit_units.

## 8. Claims

1. Luna's paused losses are one mechanism: power starved by a single carrier on
   an over-long route after the near node depletes while the second agent idles
   or banks a healthy lane (both; E160lo 10/10 single_lane_starvation(power),
   power offline ticks 1274; s202, s204, s208; THAWt1 s203). Terra makes the
   same route choice but re-crews or times the deposit (terra E160 s0 closes
   power at 1.02/50; terra loses this way in 1 of 8).
2. The three-slot mean is bimodal, not a habit: winners batch 3.4 to 3.9, losers
   1.0 to 1.9, and the fourth slot is skipped for depletion, energy or haste
   (both; H1 r 0.84; E133t1 s203 t=5281; E160lo s201 t=5837).
3. Compaction does not break luna's plan; the plan is right and unexecuted
   (both; H11; R10 28/28; six priority-named-not-acted units).
4. Under the LATSTRESS clock luna dies of the same throughput arithmetic as
   terra but earlier, because a third of its turns are observes and its first
   outage closes 139 ticks late instead of 81; stale-slot deposit failures are
   the mechanics signature (both; H2, H3; LS16 s214).
5. Luna's 8 Hz wins on the 18000-tick configs are recovered wins produced by
   the loss of long unattended advances and of energy exhaustion, not by better
   runway judgment; the Z4 haul persists (reading-only with H7 energy numbers;
   THAW replay s202 t=15189, s203 t=11952).
6. High effort buys cadence and batch size, not judgment: 6/6 wins, R3 and R4
   0/6, three of six recovered, energy worse (both; H6; E160hi s201, s202, s206).
7. LATSTRESS paused survival is clock-gaming: R12 0/10, batches 2.6, long
   advances draw power to 2 to 7 of 30, one win by six ticks (reading-only plus
   H1; LSp s201, s203, s205, s207).
8. Energy exhaustion is a luna trait: 16 to 462 exhausted ticks paused where
   terra has 0 on the economy configs and the DP never drops below 45; it costs
   whole cycles and outages (both; H7; E133t1 s201 t=11106; E160hi s206).
9. Luna is more role-stable across compactions than terra (+0.15 role kept) and
   less adaptive: it never returns to a regenerated near node and uses the THAW
   unlocks in 2/7 paused units against terra's 11/11 (both; H11, H8; E133w2 s201
   t=14424).
10. Under latency the units that last longest are the ones that act: at 16 Hz
    the top tercile has batch4 0.85 and failed_precondition_loop 0.77 against
    0.15 and 0.00 in the bottom tercile, so a met R9 marks passivity, not skill
    (both; H12; LS16 s212, s214).

## Skipped units

- misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/s211_a1
  (_reader.status read_failed; survival 0.65, the cell's longest, unread).

No parse_error records. Nineteen read_with_problems records (18 Sonnet, 1 Opus)
were used; the two truncated-digest units in section 6 were used with that
caveat.
