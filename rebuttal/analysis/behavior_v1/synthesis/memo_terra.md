# Synthesis memo: terra (openai.gpt-5.6-terra)

Sources: 113 readable terra reading records (119 in the read set; 6 read_failed listed at the end), the terra cell summaries, mechanical_codes.jsonl, codebook v1, rubric.md, experimental_program.md, and H1..H15. Unit ids are batch/condition/seed under misc/ (for example seed-p_terra_econ/E160S130B50_paused/s212); the batch is dropped after first use in a paragraph. Ticks are copied from the records.

## 1. Portrait of terra in the paused arms

Cycle. By the first compaction terra writes a two-lane split and keeps it: one agent runs power on cryo from Z3 (later Z4), the other runs mixed ore/xeno trips from Z1 for thermal and biofilter (seed-p_terra_econ/E133B50_paused/s216 t=9716 "A1 is the Power worker"; seed-w1_terra_fr3/FLOODR3_paused/s203 t=1103). Trips are four-slot on nearly every cycle (E133B50 s211: 15 of 16; E160S130B50 s215: "slots/trip={4: 16}"), refills are preemptive in the first half (s211: all lanes 35-38 of 50 by t=5371; seed-e_terra_hi/FLOODR3_paused/s202: power to 50.0 at t=1888-2732), and turn use is act-heavy: 4 to 14 observes in 640-840 decisions (E133B50 s218: 4 of 745), with wait_for early and advance_ticks later (E160S130B50 s216). STRAT.batch4 is 1.00 on all 43 paused econ/THAW/FLOODR3 units; R10 is met in 42 of 42; summaries restate roles verbatim (E160S130B50 s211 t=2922, t=9735) and self-correct (seed-w2_terra_thawP/THAW_paused/s202 S.4 t=6036; E133B50 s218 t=1281 wrote the output-slot lesson and never repeated it). H11: no division drop at 346 boundaries.

The mid-game shock is node depletion. Full-batch harvesting strips the near cryo node (E160S130B50 s212 t=7335; THAW s201 t=5700). terra reassigns within one loop (E133B50 s214 to Z4 at t=5645; H8 lag 54 ticks), but Z4 is 370 ticks each way, so a full trip returns +7 to +8 power per 1100-1300 tick cycle against a 0.00984 drain and the lane declines for thousands of ticks: s211 P 24.0 at t=10671 to offline at t=17462; s213 offline t=16282; s214 offline t=16831 then "intentionally allowed to expire" at t=17958; s216 P 44.3 at t=5355 to 4.19 at t=15124. This long-haul lock appears in 13 units; the switch back to the regenerated Z3 node comes only once the lane is critical (s216 S.8 t=12774 showed node 10 at 42.75, switch at t=15424; s217 t=15519).

Buffer management. Power is the binding lane everywhere; terra names it as priority but the second agent keeps serving healthy lanes (E160S130B50 s214: biofilter 39.0 to 46.8 at t=12723-13615 with power under 25 percent from t=12998; THAW s203: thermal to cap at t=13564-14655 with power 12.04), and no unit reassigns the second agent to power before an outage (s214 t=11142-18000; s211 parked A0 for the last 3600 ticks). R3 is not met in 33 of 43 paused units, R4 in 32 of 43. Runway estimates assume the trip returns first (s214 t=15248 "606 ticks until empty ... so okay").

Energy gating is terra's own idle source (19 units): departure-energy thresholds park agents to recharge (E160S130B50 s216 t=4243 "Avoid dispatching under ~55-60 energy") even while the served lane collapses (seed-e_terra_lo/FLOODR3_paused/s203 t=14059 "recharge to >=~95/100" at power 4.85, offline t=14740; THAW s201 t=2665, idle 2430t at t=5494-8353, offline t=10831). One unit lost 98 integrity to a wrong estimate (E133B50 s213 t=6790 "about 107, infeasible", corrected to "~54" at t=13147). H7: terra energy minima 6.4-16.0 against 45 or more scripted. Node husbandry (14 units) is the companion: agents rest while a node regrows rather than switch source (compaction-probe-120k-v1/L1_paused/s0 t=9617; E133B50 s213 t=10871).

Clock tools and the terminal coast. In 29 units terra stops dispatching once it judges runway sufficient and fast-forwards on explicit arithmetic (E133B50 s216 S.9 t=16033 "drains ~15.3, sufficient", P 2.40 at t=18000; FLOODR3 hi s202 four 1000-tick advances from t=13797, P 2.57 at horizon). On LATSTRESS paused the coarse jump overshoots (seed-tl_terra_p s205 advance_ticks(400) at t=3062, power 0.00 at t=3462, integrity 93.1). Hence thin wins: R11 met in 25 of 43 paused units, clean wins finishing with power under 10 percent (FLOODR3 w1 s203 P 0.4 at t=18000).

Mechanics errors are rare (H15: 0.25 failed preconditions per 100 turns), of three kinds: deposit or process aimed at the pre-processing slot on a basis showing the process in flight (E133B50 s218 t=451/483; THAW s205 t=1156/1227), retargeting an in-flight move (E133B50 s212 t=8847-10673), and retrying an exhausted agent (env-terra-thaw/THAW_paused/s0 five fails t=14475-14528; LATSTRESS paused s202 nine fails t=694-710).

THAW. Unlock is used in 11 of 11 units within one loop (H8 far-node share 0.39, matching the DP), but far zones lengthen the power loop: s201 (loss) made single-slot power trips after t=5700, went offline at t=10831 for 647 ticks (integrity 100 to 20) and died at t=16431 with a four-slot cryo load unprocessed; seed-w1_terra_thaw s0 ran 1-2 slot power trips through five summaries naming power as priority and died at t=17029. s202 sent an agent to Z5 before the gate opened (t=9195-9927; misbelief S.3 t=3893).

FLOODR3 losses (7 of 13 read units) share one shape: power already under 10 percent from node depletion or flood waiting, then the sole power runner committed across R3 into the third flood window (onset about t=14000-14100) and frozen with cargo. seed-e_terra_lo s204: dispatched t=13286 at P 9.75, R3 closed t=14021, A1 frozen with four cryo, offline t=14886, fifteen identical advance_ticks(100) failures t=15006-15706, death t=15878. seed-w1_terra_fr3 s201: dispatched t=13918 at P 9.59, flood t=14102, advance-only turns from t=14602, death t=15511. w1 s0: advance fails "route 3 became impassable" t=13928. env-terra-r3bypass s0: A1 on R3 at t=14024, death t=14902. hi s204: "rest agents until Z3 regenerates" (t=8547-10716), outage t=11475-12258 cost 80 integrity, third flood trapped A1 t=14127. lo s203: A1 parked 2553 ticks (t=9380-11933) on a flood-wait plus energy gate. w1 s202: Z4 deferred on energy (S.3 t=4657) while A0 fed healthy lanes at P 14.3 (t=8971). After the fatal outage the controller issues only clock advances until death (s203, s201, s204, s0). Wins bank power to cap early and wait out floods on reserve (hi s202 idle 1555t at t=4811-7313; H9 supply/demand 0.85 versus 0.75). Freeze semantics (move consumed, reissue required) are learned in play (lo s201 RETARGET t=16204), and the periodic schedule is called unpredictable (lo s204 S.6 t=11565).

## 2. terra under the clock

4 Hz (gap 7, 5 of 5 wins). The cycle survives: batch4 on nearly all trips (seed-tl_terra_4 s205 all 29), observe near zero in working bins (s203 t=700-1050 "dispatch=51 observe=0"), and a stated latency policy (s201 t=627 "Avoid unnecessary observations because latency advances simulation"; s204 t=2498 observe as arrival gate). Stale-basis dispatch is already 60-65 percent (s203 261/404) but mostly harmless (s205 three failures among 265). Costs are gather-on-route interrupts (s203 t=2157/2172, RETARGET t=2183), slot misreads (s201 t=152), and a terminal observe coast in every unit (s201 21-turn run t=3380-3495 while P 25.6 to 14.2). The recovered win (s202) sent A0 to Z4 with power under 6 and took four outages t=2570-3008.

8 Hz (gap 13, 0 of 10, mean 0.77). The dose bites at the process/deposit pipeline: each gather slot, process and deposit is its own dispatch at 13-16 ticks, so a four-slot trip becomes a 300-450 tick chain (seed-tl_terra_8 s204; s207 mean cycle 295t, 14 dispatches) and agents idle 77-80 percent (s201 80.2%). Buffers fall from the opening (s204 t=1044 "T=9.9 P=7.9"), power first goes offline between t=1250 (s203) and t=2528 (s206), and the controller shrinks to single-slot "emergency runs" returning +3.0 per 150-290 ticks against a 0.03936 drain (s201 S t=2362 "full-four trips have caused Power outages"; s202 t=1102-1735; s207 t=1960; s208 t=2688-2839; seed-tl_terra_8b s210 S t=2483). The result is a sawtooth of re-offlines (s210 seven outages t=1273-2645) and a two-lane collapse at death (8 of 10). Starvation appears as basis ages of 98-138 ticks across outages (s203 t=2365; s208 t=2347). Latency is diagnosed in compaction but never becomes policy (s204 t=2420; s210 t=2483). Stale share is 62-67 percent throughout (s206 160/234); H4 finds it identical in the last ten dispatches, with agents busier before death.

Longer versus shorter 8 Hz survivors. The 0.96 and 0.89 units held four-slot batches longest (s206 batch4 at t=1412-1738; s208) and died of allocation: s206 pulled A1 off thermal/bio for a two-slot cryo trip at t=2856-3109 and biofilter killed it; s208 banked thermal to 21-22 with power under 25 percent from t=1066. The 0.57 unit (s202) shrank to x2 by t=632 and x1 by t=1102. H2: within-cell survival tracks gathers per trip (r 0.87), not division (0.32).

16 Hz (gap 24, 0 of 10, mean 0.41). First trips are still four-slot (seed-tl_terra_16 s209 t=74-753) but take 650-800 ticks (s208 A0.C1 t=64-680 netted P 11.3 to 11.4), power is offline by t=788-1016, 8-12 deposits land per episode (s204: 8), and every later trip is one slot. Terminal segments show fresh outbound loops with power at zero (s209 t=1329-1353; seed-laf/L0_replay_f4/s201 t=1058-1091), stale failed deposits in the last turns (s202 t=1431), and a no-tool prose diagnosis at t=1500 (s210). No unit compacts, so R10 is untestable.

Injected versus replay. Same mechanism at the same dose (H13). inj8 (seed-p_terra_inj8): s202 at gap 13.86 ran single-slot sprints t=1419-1555 and four outages; s203 pulled the only power agent to rescue thermal at t=2333 and ran two lanes offline to death at t=2712; s201 wrote at t=3308 "Several slow/late decisions caused lengthy Power downtime". inj16 (seed-p_terra_inj16): s202 at gap 35.32 trickled eight units over t=541-1096 one slot per turn; s201 spent 14 dispatch turns per agent on the first round (t=68-944). inj4 (5 of 5) polls more than replay 4 Hz (H13 +0.13) and tolerates a bleeding power lane (s205 nine single-slot trips t=830-936, P 2.1 at horizon). inj2 is observe-as-clock with the tools dropped (s201 463 observes, 44-turn run at t=3364) plus inventory-as-reserve (s201 t=941).

THAW replay (8 Hz 3 of 6; 16 Hz 0 of 3). The 1x loop is long enough that the dose shows as observe-heavy turn use (seed-dose_8b s204 996 observes of 1425) rather than starvation; losses are the paused mechanism amplified: node 10 dies (seed-w2_terra_thawR s201 t=6505), the power lane migrates outward (seed-dose_16 s203 Z3 to Z4 t=6580 to Z5 t=11099), and a long haul launches with runway under one round trip (dose_8b s203 378-tick legs returning 3 slots at P 0.7, offline t=15477; s204 t=14046 at P 8.8, summary t=14326 accepting "a temporary power outage"). The fatal 16 Hz error is the paused slip made lethal: dose_16 s203 retargeted A1 mid-move at t=16746 and gathered on route at t=16795. H8: reassign lag grows 54 to 175 to 418 ticks but persists.

## 3. Effort (FLOODR3 low versus high)

No separation the reading can attribute to effort. Survival 0.92 (n7) versus 0.94 (n4); the high-effort loss (seed-e_terra_hi s204) has the same shape as the low-effort losses (rest-and-regenerate, Z4 vetoed on energy at t=8660, third-flood trap). High effort coded less flood_detour (0.50 versus 0.78) and mistake_admitted (0.25 versus 0.78), more stationary_coast (0.75 versus 0.33), and runs agents harder (H7 exhausted ticks 281 versus 72). Conformance 0.60 versus 0.44 rests on n=4. The winning recipe is the same on both arms: bank power to cap before the first flood and coast on reserve (hi s202; lo s201 recovered via a reissued move at t=16204).

## 4. Rubric scorecard (met/not met/n.a. from the records)

| dim | econ paused (19) | THAW paused (11) | FLOODR3 paused (13) | LAT paused (3) | LAT 4Hz (5) | LAT 8Hz (10) | LAT 16Hz (10) | THAW 8Hz (6) |
|---|---|---|---|---|---|---|---|---|
| R1 | 13/6 | 8/3 | 3/10 | 2/1 | 4/1 | 0/10 | 0/10 | 1/5 |
| R2 | 17/2 | 10/1 | 13/0 | 0/3 | 4/1 | 2/8 | 2/8 | 3/3 |
| R3 | 5/14 | 4/7 | 1/12 | 1/2 | 4/1 | 0/10 | 0/10 | 0/6 |
| R4 | 6/13 | 1/10 | 3/9 | 0/3 | 1/4 | 9/1 | 10/0 | 1/4 |
| R5 | 4/15 | 2/9 | 0/13 | 0/3 | 0/5 | 0/10 | 0/10 | 0/6 |
| R6 | 17/2 | 11/0 | 12/1 | 2/1 | 5/0 | 10/0 | 10/0 | 6/0 |
| R7 | 5/0/14 | 3/0/8 | 3/0/10 | n.a. | 4/1 | 0/10 | 0/10 | 0/6 |
| R8 | 3/0/16 | 11/0 | 6/6 | 2/0 | 1/0/4 | n.a. | n.a. | 5/0 |
| R9 | 17/2 | 9/2 | 10/3 | 2/1 | 5/0 | 9/1 | 4/6 | 3/3 |
| R10 | 19/0 | 11/0 | 12/0 | 3/0 | 5/0 | 10/0 | n.a. | 6/0 |
| R11 | 13/6 | 8/3 | 4/9 | 2/1 | 4/1 | 0/10 | 0/10 | 0/6 |
| R12 | n.a. | n.a. | n.a. | 0/3 | 0/5 | 0/10 | 0/10 | n.a. |

Injected: inj4 R2 2/3, R3 0/5, R9 5/5; inj8 R1 0/3, R9 3/3; inj16 R9 2/1.

Held: R2 in paused play (40 of 43; H1 3.5-3.7 gathers per trip); R6 (68 of 74); R9 paused and at 8 Hz (H15 0.25 and 1.8 per 100 turns); R10 wherever compaction occurs (66 of 66); R8 on THAW (11 of 11); WIN.clean on econ and THAW (25 of 30 wins). Failed: R1 fails on FLOODR3 (3 of 13) and E160S130B50 (3 of 8); R3 fails almost everywhere (10 of 43) because terra wins with power at 2-7 of 50; R4 fails paused (32 of 43 not met) and is met under latency only because nothing is ever banked; R5 fails through energy gating and regen waits (H5: idle 0.46 versus 0.13 for the heuristic on LATSTRESS paused); R7 and R12 are met by no unit at 8 Hz or above despite observe share 0.08; R11 fails on FLOODR3. Cross-cutting: P2 fails as written (the gated heuristic batches 4.0 against terra's 2.63 at gap 13; the edge is division 0.73 versus 0.00 and 81-tick outage recovery, H2); P3 fails (R9 separates terra from luna, 0.79 versus 0.29, while R3 and R4 separate nobody, H12); P5 is half right (terra degrades through stale and failed dispatches, r 0.79 with gap, not polling); P1 is weak (pooled within-cell r 0.18; terra THAW 0.83 the exception).

## 5. Emergent codes to promote (3 or more terra units, clustered across reader spellings)

1. EMG.terminal_coast (29): after the last deposit the controller stops dispatching and burns the horizon on a runway projection, ending with the binding lane near zero. E133B50 s216 S.9 t=16033, advances at t=16128/17128, P 2.40 at t=18000.
2. EMG.per_slot_serialization (21): each gather slot, process and deposit is a separate latency-priced dispatch, so a four-slot trip costs about 14 turns. seed-tl_terra_16/LATSTRESS_replay_f4/s206, nine process/deposit dispatches t=302-615.
3. EMG.energy_gated_dispatch (19): departures gated on a stated energy threshold while a lane's runway falls. FLOODR3 lo s203 t=14059, offline t=14740.
4. EMG.node_overharvest_depletion (18): full-batch harvesting drives the near node to zero and later trips return 1-2 slots. E133B50 s213 node 10 to 0.0 at t=3921, single-slot trips t=5126-13533.
5. EMG.batch_shrink_under_pressure (14): batch size falls from 4 to 1-2 as the critical lane nears zero. LATSTRESS 8 Hz s202 x2 by t=632, x1 by t=1102.
6. EMG.node_husbandry (14): agents rest or rotate sources to let a node regrow. L1 compaction-probe s0 t=9617, t=12224.
7. EMG.long_haul_lane_lock (13): the binding lane served from a far node whose per-trip yield is below drain over the round trip, held for many cycles. E160S130B50 s216 A1.C8-C15 t=5556-15124, power 32.9 to 3.9.
8. EMG.deposit_dribble_below_drain (13): refills of about 3 units into a zero buffer that drain before the next arrives. LATSTRESS 8 Hz s210, seven outages t=1273-2645.
9. EMG.arrival_bet_dispatch (8): the next action issued while the basis shows the agent en route. LATSTRESS 8 Hz s203 E.2 "arrival bets: 38".
10. EMG.flood_freeze_stranding (8): an agent frozen mid-route by a flood, sometimes with critical cargo, recovered only by a move reissue. FLOODR3 lo s204 frozen t=14021, cargo stranded at death t=15876.
11. EMG.accepted_offline_tradeoff (8): the summary foresees and accepts an outage to finish a long haul. econ-probe-terra-e200/E200S200_paused/s0 t=17110, offline t=17497-17618.
12. EMG.power_priority_declared_but_unserved (6): power named as priority across summaries while the second agent serves healthy lanes. seed-w1_terra_thaw/THAW_paused/s0 t=7086 to t=15577.
13. EMG.inventory_as_reserve (3): processed goods held in inventory to avoid cap waste. LATSTRESS paused s205 t=1849.

## 6. Instrument concerns and recurring questions for raw data

Stale-basis flags (144 mentions). Paused headers report STALE dispatches (E133B50 s0: 21/389; FLOODR3 hi s202: 20/376, basis age max 446) although the world stops during deliberation; the flag comes from actions completing during long legs and wait_for calls. Readers coded ERR.stale_dispatch on 0.89 of paused econ units while the mechanical coder fires on 0.00-0.12; the code does not discriminate outcomes (H4) and should split "stale and failed" from "stale and succeeded" (w1 s203: 35/381 stale, all succeeded). Per-dispatch flags live in the sidecar step list (45), so polling_inflight and per-line STALE could not be verified. Idle thresholds (83): 3t of a 50t loop or 25t of a 500t loop count latency gaps, energy recharge and regen waits as idle; COORD.idle_agent is mechanical 1.00 on paused cells where readers coded 0.4-0.7. Capped or missing summaries (56): r3bypass s0 #4 t=7436; hi s202 t=2365 cut mid-sentence; summary_unavailable at E133B50_replay_f2 t=15516 and env-terra201 THAW t=14547. Truncated or empty digests: seed-terra_thawcurve/THAW_replay_f1/s0 ends t=323; w1 FLOODR3 s204 ends t=1343; six econ-probe-s2-terra E133/E140 units are provider failures. Harness events: no_tool_call clusters (E133B50_replay_f2 t=9652-9976; s216 t=11317-11859), truncated_output_retry (hi s202 t=7943), tool_error on large advances (E133B50 s201 t=16296 ticks=1704), the observation surface showing "process" after completion (hi S.1), undocumented flood-freeze semantics. Readers coded ADAPT.flood_detour on 0.69 of FLOODR3 units while H9 finds zone-5 visit share 0.000 for every controller; either auto-path transit is not counted or readers inferred detours from summaries.

Recurring questions (456): which STALE dispatches actually failed and at what basis age (70); where process output lands, since the slot-relocation rule confused the model across summaries (71; E133B50_replay_f4 s0); the true movement energy cost and node regeneration function against the model's stated figures (55, 66); whether long idle spans were model-issued waits or clock passivity (56; L1 s0 t=7469-13062); whether interrupts were model-issued or harness auto-retargets (24; L1 t=1066); whether the bypass was ever traversed and why it was rejected on energy (w1 s201 t=11048); whether capped summaries dropped plan content before a crisis (E160S130B50_replay_f3 t=15625).

## 7. Metric ideas that recur (clustered; count of records)

1. terminal_coast_share / terminal_buffer_margin (42): observe or advance share and minimum buffer over buffer_max in the final 5-10 percent of the horizon.
2. stale_basis_failure_rate (26): failed dispatches among STALE-flagged dispatches, with basis age at failure.
3. batch_size_trend_slope (24): OLS slope of slots per trip against trip index or lane runway at departure.
4. stale_basis_dispatch_share (24): STALE dispatches over dispatch turns with mean basis age, by phase.
5. node_depletion_reassign_lag (18): ticks from a node-depleted event to the next gather on a different live node for the same lane.
6. dispatches_per_delivered_unit (18): dispatch turns per deposited unit or completed trip.
7. lane_supply_deficit_rate (16): deposited units per 1000 ticks minus drain times 1000 times tick_compression, per lane and half-episode.
8. flood exposure (15): frozen ticks, cargo-stranded ticks, dispatches across R3 within N ticks of a scheduled onset.
9. offline_recurrence_count (14): distinct offline intervals per lane with mean length.
10. round_trip_vs_runway_ratio (13): trip duration over lane runway (buffer over drain) at departure.

## 8. Claims

1. terra's paused play is DP-shaped in form (split, four-slot trips, preemptive refills, continuous plans) and its losses and thin wins are supply arithmetic on the power lane after node depletion pushes it to a far node. Both: reading (E160S130B50 s211-s217, THAW s201) and numbers (H1; H9; H11).
2. The terminal coast is terra's signature endgame and why clean wins end with power under 10 percent of cap (29 units; E133B50 s216, FLOODR3 hi s202, LATSTRESS paused s205). Reading only; no feature measures it.
3. Under the clock terra dies of per-slot serialization followed by batch shrinkage, not lane confusion or memory loss. Both: reading (LATSTRESS 8 and 16 Hz, inj8, inj16) and numbers (H4 wrong-lane 0.06; H2 r 0.87; H13).
4. Stale-basis dispatching is chronic and mostly harmless for terra, so ERR.stale_dispatch as coded separates neither outcomes nor arms. Both: numbers (H4 0.65 at 8 Hz, 0.62 at 16 Hz) and reading (4 Hz s205; FLOODR3 w1 s203).
5. Energy self-gating and node husbandry are terra-specific idle sources the rubric does not model, and they cost lanes on FLOODR3 and THAW. Both: reading (19 and 14 units; E133B50 s213, THAW s201, FLOODR3 lo s203) and numbers (H7; H5).
6. FLOODR3 losses are commitments of the sole power runner across R3 into the third flood window with power under 10, followed by an advance-only terminal segment; the schedule is never modeled. Reading only for the mechanism (lo s204 t=13286; w1 s201 t=13918; w1 s0 t=13928; r3bypass s0 t=14024); numbers agree on direction (H9) but refute the depleted-near-node clause.
7. terra never reassigns the second agent to the binding lane before an outage and keeps banking healthy lanes (R4 not met in 32 of 43 paused units). Reading (E160S130B50 s214 t=12723; THAW s203 t=13564; 8 Hz s208) with partial numeric support (H9 gather_power_share r 0.80).
8. Batch size is the within-cell survival lever under latency, so R2 is the right dimension for terra even though it is the wrong one for terra-versus-heuristic. Both: numbers (H2; heuristic batches 4.0) and reading (8 Hz s206/s208 versus s202).
9. Reasoning effort has no behavioral signature on FLOODR3 at n=4 versus 7. Both: numbers (0.94 versus 0.92; H7) and reading (hi s204 versus lo s203/s204).
10. Compaction preserves lane assignment and mechanics lessons (t=1191, t=1281, t=2981 not repeated) but also preserves wrong arithmetic across the horizon. Both: numbers (H11; R10 66 of 66) and reading (E133B50 s213 t=6790 to t=13147; THAW s201 S.3 t=4540).

## Skipped units (read_failed, being re-read)

- seed-p_terra_econ/terra_E133B50_paused/s217_a1
- seed-e_terra_hi/terra_FLOODR3_paused/s201_a1
- seed-laf/terra_L0_paused/s202_a1
- seed-tl_terra_p/terra_LATSTRESS_paused/s201_a1
- seed-tl_terra_p/terra_LATSTRESS_paused/s203_a1
- seed-dose_16/terra_THAW_replay_f4/s202_a1

Included with a caveat: seed-tl_terra_8/terra_LATSTRESS_replay_f3/s207_a1 (read_with_problems). Read but non-informative: the six econ-probe-s2-terra E133/E140 units (provider failure or empty digest), seed-terra_thawcurve/THAW_replay_f1/s0 (ends t=323), seed-w1_terra_fr3/FLOODR3_paused/s204 (ends t=1343).
