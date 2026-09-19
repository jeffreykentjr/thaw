## H. HEADER
t=0-1335 unit_id=seed-laf/terra_L0_replay_f3/s201_a1 model=openai.gpt-5.6-terra condition=terra_L0_replay_f3 config=level0_6x_fast arm=replay 8.0Hz effort=low seed=201
t=0-1335 outcome=loss survival=1335/3000 realized_gap=15.06 cv=0.49 turns: decision=91 dispatch=83 dispatch_all=83 observe=4 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1335 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=20/20/20/20 cost_usd=1.601 censored=False infra_excluded=False
t=0-1335 tick_compression=12.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/100@0.024 P:25/100@0.039360000000000006 B:20/100@0.011040000000000001
t=0-1335 digest_version=1.1 est_tokens=5164 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/100 P=24.5/100 B=19.9/100 I=100.0
t=294 10% T=18.9/100 P=19.4/100 B=16.8/100 I=100.0
t=596 20% T=17.7/100 P=13.5/100 B=15.4/100 I=100.0
t=900 30% T=10.4/100 P=7.6/100 B=18.1/100 I=100.0
t=1153 40% T=7.3/100 P=0.0/100(OFF) B=21.3/100 I=63.4
t=12 thermal first < 25% of max (19.71/100)
t=932 thermal first < 10% of max (9.63/100)
t=12 power first < 25% of max (24.53/100)
t=700 power first < 10% of max (9.45/100)
t=12 biofilter first < 25% of max (19.87/100)
t=1100-1254 power OFFLINE 154t | at onset: A0 Z0 deposit:success, A1 Z3 gather
t=1335 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1100 integrity first < 100 (95.20)
t=1335 integrity floor 0.00
t=1335 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=29-373 A0.C1 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 20t | process x4 | deposit x4 thermal [T 14.8->23.3] | idle 269t in 14 spans (long: t=228-254,t=326-363) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=374-731 A0.C2 Z0>Z1 22t | gather x4 node8x4 xeno 20u | >Z0 15t | process x3 | deposit x3 biofilter [B 13.6->18.1] | idle 288t in 13 spans (long: t=399-434,t=438-464,t=468-498,t=615-654,t=685-713) | turns: 12 dispatch, 0 observe, 0 clock, 1 fail
t=732-914 A0.C3 Z0>Z3 16t | gather x2 node10x2 cryo 10u | >Z0 17t | process x2 | deposit x2 power [P 3.2->7.6] | idle 136t in 9 spans | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=915-1335 A0.C4 Z0>Z1 17t | gather x3 node7x3 ore 15u | >Z0 15t | process x2 | deposit x2 thermal [T 6.1->7.3] | idle 301t in 8 spans (long: t=950-976,t=980-1029,t=1100-1242) | turns: 9 dispatch, 0 observe, 0 clock, 0 fail
t=0-1335 A0 SUMMARY cycles=4 slots/trip={2: 1, 3: 1, 4: 2} lane_mix={'thermal': 7, 'biofilter': 4, 'power': 2} mean_cycle=326t idle=994t (74.5% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 8, 'gather': 14, 'process': 11, 'deposit': 12}
t=40-423 A1.C1 Z0>Z3 20t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 16.0->20.9] | idle 315t in 15 spans (long: t=189-216,t=243-268,t=299-335,t=349-382) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=424-623 A1.C2 Z0>Z1 25t | gather x4 node8x4 xeno 15u | >Z0 26t | idle 152t in 6 spans (long: t=452-481,t=485-511,t=515-553,t=557-583) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=624-1011 A1.C3 Z0>Z3 ?t | ABORTED no gather | >Z0 14t | process x4 | deposit x4 biofilter [B 17.9->23.0] | idle 321t in 9 spans (long: t=673-699,t=705-747,t=748-777,t=783-826,t=832-931,t=932-960,t=961-993) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=1012-1265 A1.C4 Z0>Z3 18t | gather x1 node10 cryo | >Z0 20t | process x2 | deposit x1 power [P 0.0->3.0] | idle 202t in 7 spans (long: t=1023-1060,t=1064-1114,t=1153-1229) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=1266-1335 A1.C5 Z0>Z3 12t | gather x1 node10 cryo | >Z0 19t | process x1 | idle 30t in 3 spans | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1335 A1 SUMMARY cycles=5 slots/trip={0: 1, 1: 2, 4: 2} lane_mix={'power': 6, 'biofilter': 4} mean_cycle=258t idle=1020t (76.4% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 10, 'gather': 10, 'process': 11, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=17 max=19 over 91 turns
t=0 E.2 STALE-basis dispatches: 59/87 dispatch turns (basis action already ended: 45; arrival bets while basis showed en route: 14; failed among stale: 4; basis age p50=28 max=104 ticks). Per-dispatch flags are in the step list.
t=335 E.3 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=294); STALE basis t=294 showed process in flight, ended ~t=299
t=523 E.4 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=499); STALE basis t=499 showed gather in flight, ended ~t=502
t=640 E.5 INTERRUPT A1 move_to retargeted while moving (est arrival t=649)
t=858 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=843); STALE basis t=843 showed process in flight, ended ~t=848
t=1100-1254 E.7 integrity 100.0->3.4 over 8 steps (declining)
t=1100 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 gather
t=1100 E.9 n_offline 0->1
t=1152 E.10 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1135); STALE basis t=1135 showed process in flight, ended ~t=1145
t=1222 E.11 compaction #1 tokens_before=120245 summary=ok
t=1254 E.12 power back ONLINE (offline since t=1100)
t=1254 E.13 n_offline 1->0
t=1335 E.14 integrity 3.4->0.0 over 1 steps (declining)
t=1335 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1344 E.16 terminal_state -> terminal_loss
t=1045-1335 TERMINAL SEGMENT (last 15 decision turns):
t=1045 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 6.90 P 1.83 B 22.45]
t=1060 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=48) [T 6.54 P 1.24 B 22.29]
t=1079 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=33) [T 6.08 P 0.49 B 22.08]
t=1099 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 8.60 P 0.00 B 21.86]
t=1114 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=53) [T 8.24 P 0.00 B 21.69]
t=1134 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=19) [T 7.76 P 0.00 B 21.47]
t=1152 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 7.33 P 0.00 B 21.27]
t=1229 A1 process(input_slot=0,station=0) -> started +7t [T 5.48 P 0.00 B 20.42]
t=1242 A0 process(input_slot=1,station=0) -> started +12t [T 5.17 P 0.00 B 20.28]
t=1253 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=23) [T 4.90 P 2.96 B 20.16]
t=1265 A1 move_to(target_zone=3) -> pending +11t [T 4.62 P 2.49 B 20.02]
t=1277 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 7.33 P 2.02 B 19.89]
t=1292 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=26) [T 6.97 P 1.43 B 19.73]
t=1304 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 6.68 P 0.95 B 19.59]
t=1323 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 6.22 P 0.21 B 19.38]
t=1134-1335 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1134 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=19) [T 7.76 P 0.00 B 21.47]
t=1152 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 7.33 P 0.00 B 21.27]
t=1229 A1 process(input_slot=0,station=0) -> started +7t [T 5.48 P 0.00 B 20.42]
t=1242 A0 process(input_slot=1,station=0) -> started +12t [T 5.17 P 0.00 B 20.28]
t=1253 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=23) [T 4.90 P 2.96 B 20.16]
t=1265 A1 move_to(target_zone=3) -> pending +11t [T 4.62 P 2.49 B 20.02]
t=1277 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 7.33 P 2.02 B 19.89]
t=1292 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=26) [T 6.97 P 1.43 B 19.73]
t=1304 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 6.68 P 0.95 B 19.59]
t=1323 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 6.22 P 0.21 B 19.38]

## C. CONTROLLER TURN USE
t=0-300 dispatch=22 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:11
t=300-600 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:9
t=600-900 dispatch=20 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:7
t=900-1200 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:7
t=1200-1500 dispatch=8 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:6
t=12-20 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1222 S.1 compaction #1 tokens_before=120245 checkpoint_tick=1153 summary=ok (2854 chars verbatim below)
t=1222 S.1 | We must urgently restore **Power**. Current tick ~1153, base integrity 63.4. Thermal and Biofilter online; Power buffer 0, health ~87.8, causing 0.6/tick integrity drain and 10-tick processing duration. Do not waste calls.
t=1222 S.1 | 
t=1222 S.1 | Current agents:
t=1222 S.1 | - **Agent 0:** At outpost Z0, energy 100. Inventory: slot1 GeothermalOre x5 q0.7; slot2 GeothermalOre x5 q0.7; slot3 Xenoflora x5 q0.7. It previously deposited one thermal batch, so thermal buffer is ~7.33. Role: should process/deposit thermal ore as needed, or assist power once crystals arrive.
t=1222 S.1 | - **Agent 1:** At outpost Z0, energy ~97.5. Inventory slot0 CryoCrystal x5 q0.9. A process was started at tick 1135 while power offline (10 ticks), but I sent Deposit at tick1153; it reports `interrupted_prior` process after 18 ticks and inventory remains raw CryoCrystal. Thus it must NOW process slot0 again; wait long enough before doing anything else. Once finished, output likely may appear in a different available slot (processing outputs have sometimes relocated to the lowest empty slot). Observe/check depositable slots before depositing. Deposit FuelRod immediately to recover Power. One x5 q0.9 crystal yields 3 FuelRod.
t=1222 S.1 | 
t=1222 S.1 | Critical mechanics/timing lesson:
t=1222 S.1 | - Tool-call latency advances ~14–20 ticks, so issuing a new action too soon can interrupt an in-flight action even if its nominal duration is 10 ticks. For Power-off process, call `process`, then next call should generally find it done—but inspect the returned inventory / available deposit slots, don’t assume output stays in input slot. Do not issue invalid deposit because it can interrupt.
t=1222 S.1 | - Prior failed deposits occurred because processed output was placed in an empty lowest slot instead of the input slot. Use `available_actions.can_deposit.depositable_inventory_slots`.
t=1222 S.1 | 
t=1222 S.1 | Map/resources:
t=1222 S.1 | - Z1 has GeothermalOre node7 and Xenoflora node8, always accessible, q~64 and q~56, quality ~0.7. Route Z0-Z1 takes ~15 ticks. 
t=1222 S.1 | - Z3 CryoCrystal node10, always accessible, q~68, quality ~0.9. Route Z0-Z3 ~11 ticks.
t=1222 S.1 | - Z2 low-quality ore q~30/q0.5. Z4 crystals q~120/q0.8 but farther. Z5/Z6 gated thaw>=.5 (thaw still 0).
t=1222 S.1 | - Gather x5 takes 3 ticks; node is contested while gathering, agents must alternate.
t=1222 S.1 | - Ore x5 q.7 -> 3 HeatCell. Xenoflora x5 q.7 -> 2 FilterCompound. Crystal x5 q.9 -> 3 FuelRod.
t=1222 S.1 | 
t=1222 S.1 | Plan after immediate Power recovery:
t=1222 S.1 | 1. Agent1 process/deposit crystal; Power comes online.
t=1222 S.1 | 2. Agent1 should return to Z3 for a full crystal load, ideally 4 slots, then return/process/deposit. Keep Power at safer buffer.
t=1222 S.1 | 3. Agent0 process/deposit its 2 ore slots (and xenoflora as space permits) to keep Thermal above danger; then run ore loads Z1.
t=1222 S.1 | 4. Biofilter is currently ~21 and has lots of xenoflora stock/availability, so lower priority.
t=1222 S.1 | 5. Avoid sending agents with full unrelated raw inventories to resource zones; this previously wasted a trip.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=20 A1 observe() -> ok +8t [T 19.52 P 24.21 B 19.78]
t=28 A0 move_to(target_zone=1) -> pending +8t [T 19.30 P 23.86 B 19.68]
t=39 A1 move_to(target_zone=3) -> pending +10t [T 19.04 P 23.43 B 19.56]
t=49 A0 observe() -> ok +9t [T 18.82 P 23.07 B 19.46]
t=59 A0 gather(resource_node=7) -> started +10t [T 18.56 P 22.64 B 19.34]
t=68 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=28) [T 18.34 P 22.28 B 19.24]
t=80 A0 gather(resource_node=7) -> started +11t STALE(ended,age=20) [T 18.06 P 21.81 B 19.11]
t=88 A1 gather(resource_node=10) -> started +7t STALE(ended,age=19) [T 17.86 P 21.50 B 19.02]
t=100 A0 gather(resource_node=7) -> started +11t STALE(ended,age=19) [T 17.58 P 21.02 B 18.88]
t=109 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 17.36 P 20.67 B 18.79]
t=120 A0 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 17.10 P 20.24 B 18.66]
t=130 A1 gather(resource_node=10) -> started +9t STALE(ended,age=20) [T 16.86 P 19.84 B 18.55]
t=141 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=20) [T 16.59 P 19.41 B 18.43]
t=151 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 16.35 P 19.02 B 18.32]
t=162 A0 observe() -> ok +10t [T 16.11 P 18.62 B 18.21]
t=172 A0 process(input_slot=0,station=0) -> started +10t [T 15.85 P 18.19 B 18.09]
t=183 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=31) [T 15.58 P 17.76 B 17.97]
t=198 A0 process(input_slot=1,station=0) -> started +14t STALE(ended,age=25) [T 15.22 P 17.17 B 17.80]
t=216 A1 process(input_slot=1,station=0) -> started +17t STALE(ended,age=32) [T 14.79 P 16.46 B 17.60]
t=227 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=28) [T 17.53 P 16.03 B 17.48]
t=242 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=25) [T 17.17 P 18.44 B 17.32]
t=254 A0 process(input_slot=2,station=0) -> started +11t [T 16.88 P 17.96 B 17.18]
t=268 A1 deposit(target=0,slot=1) -> success +13t [T 16.54 P 20.41 B 17.03]
t=280 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=25) [T 19.26 P 19.94 B 16.90]
t=293 A1 process(input_slot=2,station=0) -> started +12t [T 18.94 P 19.43 B 16.75]
t=305 A0 deposit(target=0,slot=0) -> success +11t [T 21.66 P 18.96 B 16.62]
t=320 A0 process(input_slot=3,station=0) -> started +14t [T 21.30 P 18.37 B 16.46]
t=335 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +14t STALE(ended,age=41) [T 20.94 P 17.78 B 16.29]
t=348 A1 deposit(target=0,slot=0) -> success +12t [T 20.62 P 20.26 B 16.15]
t=363 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=42) [T 23.26 P 19.67 B 15.98]
t=373 A0 move_to(target_zone=1) -> pending +9t [T 23.02 P 19.28 B 15.87]
t=382 A1 process(input_slot=3,station=0) -> started +8t [T 22.81 P 18.93 B 15.77]
t=395 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=21) [T 22.50 P 18.41 B 15.63]
t=409 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 22.16 P 20.86 B 15.47]
t=423 A1 move_to(target_zone=1) -> pending +13t [T 21.82 P 20.31 B 15.32]
t=434 A0 gather(resource_node=8) -> started +10t STALE(ended,age=38) [T 21.56 P 19.88 B 15.20]
t=448 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=24) [T 21.22 P 19.33 B 15.04]
t=464 A0 gather(resource_node=8) -> started +15t STALE(ended,age=29) [T 20.84 P 18.70 B 14.87]
t=481 A1 gather(resource_node=8) -> started +16t STALE(ended,age=32) [T 20.43 P 18.03 B 14.68]
t=498 A0 gather(resource_node=8) -> started +16t STALE(ended,age=33) [T 20.02 P 17.36 B 14.49]
t=511 A1 gather(resource_node=8) -> started +12t STALE(ended,age=29) [T 19.71 P 16.85 B 14.35]
t=523 A0 gather(resource_node=8) -> failed_precondition valid=false +11t STALE(ended,age=24) [T 19.42 P 16.38 B 14.22]
t=538 A0 move_to(target_zone=0) -> pending +14t [T 19.06 P 15.78 B 14.05]
t=553 A1 gather(resource_node=8) -> started +14t STALE(ended,age=41) [T 18.70 P 15.19 B 13.88]
t=570 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=31) [T 18.30 P 14.53 B 13.70]
t=583 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 17.98 P 14.01 B 13.55]
t=595 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 17.70 P 13.54 B 15.42]
t=609 A0 process(input_slot=1,station=0) -> started +13t [T 17.36 P 12.99 B 15.27]
t=623 A1 move_to(target_zone=3) -> pending +13t STALE(ended,age=39) [T 17.02 P 12.44 B 15.11]
t=640 A1 move_to(target_zone=0) -> pending +16t [T 16.62 P 11.77 B 14.92]
t=654 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=44) [T 16.28 P 11.22 B 16.77]
t=667 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 15.97 P 10.71 B 16.63]
t=679 A0 process(input_slot=2,station=0) -> started +11t [T 15.68 P 10.24 B 16.49]
t=699 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=31) [T 15.20 P 9.45 B 16.27]
t=713 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=33) [T 14.86 P 8.90 B 18.12]
t=731 A0 move_to(target_zone=3) -> pending +17t [T 14.43 P 8.19 B 17.92]
t=747 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=47) [T 14.05 P 7.56 B 19.74]
t=763 A0 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=31) [T 13.66 P 6.93 B 19.57]
t=777 A1 process(input_slot=2,station=0) -> started +13t [T 13.33 P 6.38 B 19.41]
t=791 A0 gather(resource_node=10) -> started +13t STALE(ended,age=27) [T 12.99 P 5.83 B 19.26]
t=809 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 12.56 P 5.12 B 19.06]
t=826 A1 process(input_slot=3,station=0) -> started +16t STALE(ended,age=48) [T 12.15 P 4.45 B 18.87]
t=842 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=32) [T 11.77 P 3.82 B 18.69]
t=858 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 11.38 P 3.19 B 18.52]
t=871 A0 deposit(target=0,slot=2) -> success +12t [T 11.07 P 5.68 B 18.37]
t=885 A0 process(input_slot=1,station=0) -> started +13t [T 10.74 P 5.13 B 18.22]
t=899 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 10.40 P 7.58 B 18.06]
t=914 A0 move_to(target_zone=1) -> pending +14t [T 10.04 P 6.99 B 17.90]
t=931 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=104) [T 9.63 P 6.32 B 19.71]
t=946 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=31) [T 9.27 P 5.73 B 19.55]
t=960 A1 deposit(target=0,slot=1) -> success +13t [T 8.94 P 5.17 B 21.39]
t=976 A0 gather(resource_node=7) -> started +15t STALE(ended,age=29) [T 8.55 P 4.55 B 21.21]
t=993 A1 deposit(target=0,slot=2) -> success +16t [T 8.14 P 3.88 B 23.03]
t=1011 A1 move_to(target_zone=3) -> pending +17t [T 7.71 P 3.17 B 22.83]
t=1029 A0 gather(resource_node=7) -> started +17t STALE(ended,age=52) [T 7.28 P 2.46 B 22.63]
t=1045 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 6.90 P 1.83 B 22.45]
t=1060 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=48) [T 6.54 P 1.24 B 22.29]
t=1079 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=33) [T 6.08 P 0.49 B 22.08]
t=1099 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 8.60 P 0.00 B 21.86]
t=1114 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=53) [T 8.24 P 0.00 B 21.69]
t=1134 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=19) [T 7.76 P 0.00 B 21.47]
t=1152 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 7.33 P 0.00 B 21.27]
t=1229 A1 process(input_slot=0,station=0) -> started +7t [T 5.48 P 0.00 B 20.42]
t=1242 A0 process(input_slot=1,station=0) -> started +12t [T 5.17 P 0.00 B 20.28]
t=1253 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=23) [T 4.90 P 2.96 B 20.16]
t=1265 A1 move_to(target_zone=3) -> pending +11t [T 4.62 P 2.49 B 20.02]
t=1277 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 7.33 P 2.02 B 19.89]
t=1292 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=26) [T 6.97 P 1.43 B 19.73]
t=1304 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 6.68 P 0.95 B 19.59]
t=1323 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 6.22 P 0.21 B 19.38]
