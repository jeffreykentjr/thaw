## H. HEADER
t=0-6283 unit_id=seed-e_luna_lo/luna_E160S130B50_paused/s201_a1 model=openai.gpt-5.6-luna condition=luna_E160S130B50_paused config=econ_m160_s130_b50_1x arm=paused effort=low seed=201
t=0-6283 outcome=loss survival=6283/18000 realized_gap=64.34 cv=1.50 turns: decision=176 dispatch=98 dispatch_all=98 observe=9 clock=69 get_rules=0 no_tool=1 fail=0
t=0-6283 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/16/22/22 cost_usd=0.318 censored=False infra_excluded=False
t=0-6283 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-6283 digest_version=1.1 est_tokens=6524 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1785 10% T=15.3/50 P=16.4/50 B=19.1/50 I=100.0
t=3376 20% T=11.7/50 P=9.8/50 B=18.7/50 I=100.0
t=5255 30% T=6.5/50 P=0.0/50(OFF) B=17.5/50 I=72.3
t=2436 thermal first < 25% of max (11.38/50)
t=5198 thermal first < 10% of max (3.81/50)
t=2738 power first < 25% of max (10.06/50)
t=3980 power first < 10% of max (3.84/50)
t=4489-4610 power OFFLINE 121t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=5237-5566 power OFFLINE 329t | at onset: A0 Z0 process:success, A1 Z3 gather
t=6122-6283 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z3 move
t=4489 integrity first < 100 (88.00)
t=6283 integrity floor 0.00
t=6283 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-686 A0.C1 Z0>Z1 269t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 16.3->21.9] | idle 32t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=687-1386 A0.C2 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 269t | process x2 | deposit x2 biofilter [B 16.4->20.4] | idle 64t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=1387-2166 A0.C3 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 16.1->19.1] | idle 350t in 1 spans (long: t=1816-2166) | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=2167-3073 A0.C4 Z0>Z1 269t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 9.4->15.2] | idle 271t in 1 spans (long: t=2802-3073) | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=3074-3710 A0.C5 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 269t | process x2 | deposit x2 biofilter [B 17.9->21.8] | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=3711-4642 A0.C6 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 6.2->9.2] | idle 344t in 1 spans (long: t=4298-4642) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=4643-5566 A0.C7 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 3.6->6.6] | idle 328t in 1 spans (long: t=5238-5566) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=5567-6283 A0.C8 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 0.6->3.5] | idle 58t in 1 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=0-6283 A0 SUMMARY cycles=8 slots/trip={1: 4, 2: 4} lane_mix={'thermal': 7, 'biofilter': 4, 'power': 1} mean_cycle=784t idle=1447t (23.0% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 16, 'wait_for': 42, 'gather': 12, 'process': 12, 'deposit': 12}
t=3-687 A1.C1 Z0>Z3 268t | gather x2 node10x2 cryo 10u | >Z0 268t | process x1 | deposit x1 power [P 18.6->21.6] | idle 222t in 3 spans | turns: 6 dispatch, 1 observe, 3 clock, 0 fail
t=688-1387 A1.C2 Z0>Z3 268t | gather x1 node10 cryo 10u | >Z0 252t | process x2 | deposit x2 power [P 14.7->20.4] | idle 237t in 2 spans | turns: 7 dispatch, 2 observe, 3 clock, 0 fail
t=1388-2167 A1.C3 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 269t | process x2 | deposit x2 biofilter [B 18.1->22.0] | idle 143t in 1 spans | turns: 8 dispatch, 1 observe, 6 clock, 0 fail
t=2168-3074 A1.C4 Z0>Z3 268t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 7.1->12.8] | idle 428t in 2 spans (long: t=2453-2802) | turns: 8 dispatch, 1 observe, 5 clock, 0 fail
t=3075-4643 A1.C5 Z0>Z3 268t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 0.0->5.7] | idle 1060t in 3 spans (long: t=3265-3709,t=3741-4298) | turns: 8 dispatch, 2 observe, 4 clock, 0 fail
t=4644-5853 A1.C6 Z0>Z3 268t | gather x2 node10x2 cryo 10u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 734t in 4 spans (long: t=4945-5238,t=5566-5853) | turns: 6 dispatch, 0 observe, 5 clock, 0 fail
t=5854-6283 A1.C7 Z0>Z3 268t | gather x1 node10 cryo 5u | >Z0 ?t | idle 182t in 2 spans | turns: 3 dispatch, 0 observe, 1 clock, 0 fail
t=0-6283 A1 SUMMARY cycles=7 slots/trip={1: 2, 2: 5} lane_mix={'power': 10, 'biofilter': 2} mean_cycle=896t idle=3006t (47.8% of survival; threshold 25t of loop 500t) turns={'observe': 8, 'move_to': 14, 'gather': 12, 'wait_for': 27, 'process': 10, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 3/98 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 2; failed among stale: 0; basis age p50=269 max=269 ticks). Per-dispatch flags are in the step list.
t=688 E.2 no_tool_call x1 (model replied without a tool call; first step 28)
t=2452 E.3 compaction #1 tokens_before=120832 summary=ok
t=4489-4609 E.4 integrity 100.0->76.0 over 3 steps (declining)
t=4489 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=4489 E.6 n_offline 0->1
t=4610 E.7 power back ONLINE (offline since t=4489)
t=4610 E.8 n_offline 1->0
t=5237-5238 E.9 integrity 76.0->74.0 over 2 steps (declining)
t=5237 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z3 gather
t=5237 E.11 n_offline 0->1
t=5239-5565 E.12 integrity 74.0->41.3 over 6 steps (declining)
t=5566 E.13 power back ONLINE (offline since t=5237)
t=5566 E.14 n_offline 1->0
t=5837 E.15 compaction #2 tokens_before=121372 summary=ok
t=6122-6283 E.16 integrity 41.3->0.0 over 8 steps (declining)
t=6122 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z3 move
t=6122 E.18 n_offline 0->1
t=6283 E.19 terminal_state -> terminal_loss
t=5565-6283 TERMINAL SEGMENT (last 15 decision turns):
t=5565 A1 deposit(target=0,slot=2) -> success [T 4.60 P 2.99 B 16.64]
t=5566 A0 move_to(target_zone=1) -> pending [T 4.60 P 2.98 B 16.64]
t=5567 A0 wait_for() -> success [T 2.98 P 0.33 B 15.89]
t=5836 A0 gather(resource_node=7) -> started [T 2.98 P 0.32 B 15.89]
t=5837 A0 wait_for(max_ticks=30) -> success [T 2.89 P 0.18 B 15.85]
t=5852 A0 move_to(target_zone=0) -> pending [T 2.88 P 0.17 B 15.85]
t=5853 A1 move_to(target_zone=3) -> pending [T 2.88 P 0.16 B 15.84]
t=5854 A0 wait_for(max_ticks=400) -> success [T 1.27 P 0.00 B 15.10]
t=6122 A0 process(input_slot=0,station=0) -> started [T 1.26 P 0.00 B 15.10]
t=6123 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 1.26 P 0.00 B 15.10]
t=6124 A0 wait_for(max_ticks=100) -> pending [T 0.66 P 0.00 B 14.82]
t=6224 A0 wait_for(max_ticks=20) -> success [T 0.55 P 0.00 B 14.78]
t=6241 A0 deposit(target=0,slot=1) -> success [T 3.55 P 0.00 B 14.77]
t=6242 A1 move_to(target_zone=0) -> pending STALE(ended,age=118) [T 3.54 P 0.00 B 14.77]
t=6243 A1 wait_for(max_ticks=50) -> finished [T 3.30 P 0.00 B 14.66]
t=5445-6283 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5445 A1 process(input_slot=0,station=0) -> started [T 5.32 P 0.00 B 16.97]
t=5565 A1 deposit(target=0,slot=2) -> success [T 4.60 P 2.99 B 16.64]
t=5566 A0 move_to(target_zone=1) -> pending [T 4.60 P 2.98 B 16.64]
t=5836 A0 gather(resource_node=7) -> started [T 2.98 P 0.32 B 15.89]
t=5852 A0 move_to(target_zone=0) -> pending [T 2.88 P 0.17 B 15.85]
t=5853 A1 move_to(target_zone=3) -> pending [T 2.88 P 0.16 B 15.84]
t=6122 A0 process(input_slot=0,station=0) -> started [T 1.26 P 0.00 B 15.10]
t=6123 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 1.26 P 0.00 B 15.10]
t=6241 A0 deposit(target=0,slot=1) -> success [T 3.55 P 0.00 B 14.77]
t=6242 A1 move_to(target_zone=0) -> pending STALE(ended,age=118) [T 3.54 P 0.00 B 14.77]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=35 observe=6 wait_for=24 advance_ticks=0 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:20 A1:15
t=1800-3600 dispatch=28 observe=1 wait_for=20 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:15
t=3600-5400 dispatch=25 observe=2 wait_for=18 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:11
t=5400-7200 dispatch=10 observe=0 wait_for=7 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2452 S.1 compaction #1 tokens_before=120832 checkpoint_tick=2452 summary=ok (2140 chars verbatim below)
t=2452 S.1 | Plan: Maintain all three outpost subsystem buffers by running parallel resource loops. Thermal uses GeothermalOre → HeatCell, power uses CryoCrystal → FuelRod, biofilter uses XenofloraSample → FilterCompound. Gather 1–2 five-unit slots per trip, return to Zone 0, process each raw slot (30 ticks while power online), then deposit the processed slot. Prioritize thermal/power because their buffers drain fastest; biofilter is replenished whenever an agent runs Xenoflora.
t=2452 S.1 | 
t=2452 S.1 | Map learned:
t=2452 S.1 | - Outpost is Z0.
t=2452 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and Xenoflora node 8, both accessible at thaw 0.
t=2452 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, accessible at thaw 0.
t=2452 S.1 | - Other always-accessible options: Z2 ore node 9, Z4 crystal node 11.
t=2452 S.1 | - Z5 resources are thaw-gated at 0.50; Z6 ore is also thaw-gated.
t=2452 S.1 | - Resources regenerate, so nodes remain plentiful; no serious depletion or contention occurred.
t=2452 S.1 | 
t=2452 S.1 | Current state at tick 2452:
t=2452 S.1 | - Agent 0: Z1, energy ~58.8, currently idle after successfully gathering 5 GeothermalOre in slot 0. Thermal buffer ~11.29, power ~12.87, biofilter ~21.23; all online and integrity 100. Agent 0 should gather one more ore slot, then return Z0, process/deposit HeatCells. Do not overfill if runway becomes tight.
t=2452 S.1 | - Agent 1: Z3, energy ~51.7, currently gathering CryoCrystal node 10 (action in progress, started tick 2438). Its inventory was empty when started. After completion, gather one more crystal if energy permits, then return Z0 to process/deposit FuelRods.
t=2452 S.1 | 
t=2452 S.1 | Previous loops successfully deposited:
t=2452 S.1 | - Several HeatCells, FuelRods, and FilterCompounds.
t=2452 S.1 | - Buffers have stayed positive; no subsystem went offline and integrity remains 100.
t=2452 S.1 | - Processing yields from 5 units at qualities ~0.7 (ore/xenoflora) or ~0.9 (crystal) are generally 3, 2, and 3 goods respectively.
t=2452 S.1 | - Agents regenerate energy in Z0 during processing/idle. Movement is expensive (~268 ticks round trip to Z1, ~190 to Z3), so use parallel trips and process at base.
t=2452 S.1 | - In paused nonblocking mode, long actions continue automatically; use `wait_for` to resolve an in-flight action, and command the other agent meanwhile. Observation does not advance time.
t=5837 S.2 compaction #2 tokens_before=121372 checkpoint_tick=5837 summary=ok (2158 chars verbatim below)
t=5837 S.2 | Plan: Maintain all three outpost subsystems through parallel resource loops. Thermal uses GeothermalOre → HeatCell, power uses CryoCrystal → FuelRod, and biofilter uses XenofloraSample → FilterCompound. Gather one or two five-unit inventory slots per trip, return to Z0, process, and deposit. Power and thermal are the urgent priorities; biofilter has remained comfortable.
t=5837 S.2 | 
t=5837 S.2 | Map/resource knowledge: Outpost is Z0. Z1 via R0 length 134.2 has always-accessible GeothermalOre node 7 and XenofloraSample node 8. Z3 via R3 length 94.9 has always-accessible CryoCrystal node 10. Z2 node 9 is low-quality ore; Z4 node 11 is crystal. Z5 resources and Z6 ore require thaw ≥0.50, but thaw remains 0.00. Nodes regenerate and have stayed plentiful; no contention or permanent depletion.
t=5837 S.2 | 
t=5837 S.2 | Problems: Long travel consumes substantial energy and drains buffers while agents are away. Power went offline twice because its buffer reached zero, causing integrity loss and doubling processing time to 60 ticks. Integrity fell from 100 to about 41, then recovered only operationally—not integrity—so avoid further offline periods. Thermal is currently critically low, and power is online but near empty. Biofilter remains online with ~16 buffer. Agents remain clean.
t=5837 S.2 | 
t=5837 S.2 | Current state at tick 5837:
t=5837 S.2 | - Agent 0: Z1, energy ~65.3, just started gathering GeothermalOre node 7 (15-tick action), inventory empty at start. After completion, return to Z0 immediately with one ore slot; do not gather a second slot because thermal runway is very short.
t=5837 S.2 | - Agent 1: Z0, energy ~68.5, idle and fully empty inventory. It should remain at base/regenerate or be assigned a future crystal run once power is stabilized.
t=5837 S.2 | 
t=5837 S.2 | Base: integrity ~41.3; thermal buffer ~2.98 (critical, online); power ~0.32 (critical, online); biofilter ~15.89 (low, online). Agent 0’s ore trip is urgent: wait for gather, move home, process while power is still online if possible, deposit HeatCell immediately. Then use Agent 1 for a crystal run, preferably only one slot if the power runway cannot cover travel plus processing. After power recovery, alternate short thermal/power trips and periodically replenish biofilter.

## R. MODEL REASONING
t=688 R.28 CTRL thinking (pinned, verbatim)
t=688 R.28 | Agents have been dispatched in parallel to gather resources:
t=688 R.28 | 
t=688 R.28 | - Agent 0 → Zone 1 for Xenoflora Samples
t=688 R.28 | - Agent 1 → Zone 3 for Cryo Crystals
t=688 R.28 | 
t=688 R.28 | The outpost currently has all subsystems online, with buffers replenished for thermal and power.

## X. STEP LIST
t=0 A0 observe() -> ok [T 19.99 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 19.99 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=2 A1 move_to(target_zone=3) -> pending [T 19.98 P 24.97 B 19.99]
t=3 A0 wait_for(max_ticks=400) -> success [T 18.37 P 22.33 B 19.25]
t=271 A0 gather(resource_node=7) -> started [T 18.37 P 22.32 B 19.25]
t=272 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 18.36 P 22.31 B 19.25]
t=273 A0 wait_for(max_ticks=20) -> success [T 18.28 P 22.18 B 19.21]
t=287 A1 wait_for(max_ticks=20) -> success [T 18.27 P 22.17 B 19.21]
t=288 A0 gather(resource_node=7) -> started [T 18.27 P 22.16 B 19.20]
t=289 A0 wait_for(max_ticks=20) -> success [T 18.18 P 22.01 B 19.16]
t=304 A1 gather(resource_node=10) -> started [T 18.17 P 22.00 B 19.16]
t=305 A1 wait_for(max_ticks=20) -> success [T 18.08 P 21.85 B 19.12]
t=320 A0 move_to(target_zone=0) -> pending [T 18.07 P 21.84 B 19.11]
t=321 A1 move_to(target_zone=0) -> pending [T 18.07 P 21.83 B 19.11]
t=322 A0 wait_for(max_ticks=300) -> success [T 16.46 P 19.19 B 18.37]
t=590 A0 process(input_slot=0,station=0) -> started [T 16.45 P 19.18 B 18.37]
t=591 A0 wait_for(max_ticks=40) -> success [T 16.27 P 18.89 B 18.29]
t=621 A0 deposit(target=0,slot=2) -> success [T 19.27 P 18.88 B 18.28]
t=622 A1 observe() -> ok [T 19.27 P 18.88 B 18.28]
t=622 A1 process(input_slot=0,station=0) -> started [T 19.26 P 18.87 B 18.28]
t=623 A1 wait_for(max_ticks=40) -> success [T 19.08 P 18.57 B 18.20]
t=653 A1 deposit(target=0,slot=2) -> success [T 19.08 P 21.56 B 18.20]
t=654 A0 process(input_slot=1,station=0) -> started [T 19.07 P 21.55 B 18.19]
t=655 A0 wait_for(max_ticks=40) -> success [T 18.89 P 21.26 B 18.11]
t=685 A0 deposit(target=0,slot=0) -> success [T 21.88 P 21.25 B 18.11]
t=686 A0 move_to(target_zone=1) -> pending [T 21.88 P 21.24 B 18.10]
t=687 A1 move_to(target_zone=3) -> pending [T 21.87 P 21.23 B 18.10]
t=688 CTRL thinking() -> no_tool_call valid=false [T 21.87 P 21.23 B 18.10]
t=688 A0 wait_for(max_ticks=300) -> success [T 20.26 P 18.59 B 17.36]
t=956 A0 gather(resource_node=8) -> started [T 20.26 P 18.58 B 17.36]
t=957 A0 wait_for(max_ticks=20) -> success [T 20.17 P 18.44 B 17.32]
t=972 A0 gather(resource_node=8) -> started [T 20.16 P 18.43 B 17.31]
t=973 A0 wait_for(max_ticks=20) -> success [T 20.07 P 18.28 B 17.27]
t=988 A0 move_to(target_zone=0) -> pending [T 20.07 P 18.27 B 17.27]
t=989 A1 observe() -> ok [T 20.07 P 18.27 B 17.27]
t=989 A1 gather(resource_node=10) -> started [T 20.06 P 18.26 B 17.27]
t=990 A1 wait_for(max_ticks=20) -> success [T 19.97 P 18.11 B 17.23]
t=1005 A1 move_to(target_zone=0) -> pending [T 19.96 P 18.10 B 17.22]
t=1006 A0 wait_for(max_ticks=300) -> success [T 18.45 P 15.62 B 16.53]
t=1258 A0 process(input_slot=0,station=0) -> started [T 18.45 P 15.61 B 16.53]
t=1259 A0 wait_for(max_ticks=40) -> success [T 18.27 P 15.32 B 16.44]
t=1289 A0 deposit(target=0,slot=2) -> success [T 18.26 P 15.31 B 18.44]
t=1290 A0 process(input_slot=1,station=0) -> started [T 18.25 P 15.30 B 18.44]
t=1291 A0 wait_for(max_ticks=40) -> success [T 18.07 P 15.00 B 18.35]
t=1321 A0 deposit(target=0,slot=0) -> success [T 18.07 P 14.99 B 20.35]
t=1322 A1 observe() -> ok [T 18.07 P 14.99 B 20.35]
t=1322 A1 process(input_slot=0,station=0) -> started [T 18.06 P 14.98 B 20.35]
t=1323 A1 wait_for(max_ticks=40) -> success [T 17.88 P 14.69 B 20.27]
t=1353 A1 deposit(target=0,slot=2) -> success [T 17.88 P 17.68 B 20.26]
t=1354 A1 process(input_slot=1,station=0) -> started [T 17.87 P 17.67 B 20.26]
t=1355 A1 wait_for(max_ticks=40) -> success [T 17.69 P 17.37 B 20.18]
t=1385 A1 deposit(target=0,slot=0) -> success [T 17.68 P 20.36 B 20.17]
t=1386 A0 move_to(target_zone=3) -> pending [T 17.68 P 20.35 B 20.17]
t=1387 A1 move_to(target_zone=1) -> pending [T 17.67 P 20.34 B 20.17]
t=1388 A0 wait_for(max_ticks=300) -> success [T 16.54 P 18.48 B 19.65]
t=1577 A0 gather(resource_node=10) -> started [T 16.53 P 18.47 B 19.64]
t=1578 A0 wait_for(max_ticks=20) -> success [T 16.44 P 18.32 B 19.60]
t=1593 A0 move_to(target_zone=0) -> pending [T 16.44 P 18.32 B 19.60]
t=1594 A1 observe() -> ok [T 16.44 P 18.32 B 19.60]
t=1594 A1 wait_for(max_ticks=100) -> success [T 16.06 P 17.70 B 19.43]
t=1657 A1 gather(resource_node=8) -> started [T 16.05 P 17.69 B 19.42]
t=1658 A0 wait_for(max_ticks=100) -> pending [T 15.45 P 16.70 B 19.15]
t=1758 A0 wait_for(max_ticks=50) -> success [T 15.30 P 16.45 B 19.08]
t=1784 A0 process(input_slot=0,station=0) -> started [T 15.29 P 16.44 B 19.07]
t=1785 A0 wait_for(max_ticks=40) -> success [T 15.11 P 16.14 B 18.99]
t=1815 A0 deposit(target=0,slot=1) -> success [T 15.10 P 19.13 B 18.99]
t=1816 A1 wait_for(max_ticks=20) -> success [T 15.10 P 19.13 B 18.99]
t=1816 A1 gather(resource_node=8) -> started [T 15.10 P 19.12 B 18.99]
t=1817 A1 wait_for(max_ticks=20) -> success [T 15.01 P 18.97 B 18.94]
t=1832 A1 move_to(target_zone=0) -> pending [T 15.00 P 18.96 B 18.94]
t=1833 A1 wait_for(max_ticks=300) -> success [T 13.39 P 16.32 B 18.20]
t=2102 A1 process(input_slot=0,station=0) -> started [T 13.38 P 16.31 B 18.20]
t=2103 A1 wait_for(max_ticks=40) -> success [T 13.20 P 16.01 B 18.11]
t=2133 A1 deposit(target=0,slot=2) -> success [T 13.20 P 16.00 B 20.11]
t=2134 A1 process(input_slot=1,station=0) -> started [T 13.19 P 15.99 B 20.11]
t=2135 A1 wait_for(max_ticks=40) -> success [T 13.01 P 15.70 B 20.02]
t=2165 A1 deposit(target=0,slot=0) -> success [T 13.00 P 15.69 B 22.02]
t=2166 A0 move_to(target_zone=1) -> pending [T 13.00 P 15.68 B 22.02]
t=2167 A1 move_to(target_zone=3) -> pending [T 12.99 P 15.67 B 22.02]
t=2168 A0 wait_for(max_ticks=300) -> success [T 11.38 P 13.03 B 21.28]
t=2436 A0 gather(resource_node=7) -> started [T 11.38 P 13.02 B 21.27]
t=2437 A1 wait_for(max_ticks=100) -> success [T 11.38 P 13.02 B 21.27]
t=2437 A1 gather(resource_node=10) -> started [T 11.37 P 13.01 B 21.27]
t=2438 A0 wait_for(max_ticks=20) -> success [T 11.29 P 12.87 B 21.23]
t=2452 A0 gather(resource_node=7) -> started [T 11.28 P 12.86 B 21.23]
t=2453 A0 wait_for() -> success [T 11.19 P 12.71 B 21.19]
t=2468 A0 move_to(target_zone=0) -> pending [T 11.19 P 12.71 B 21.19]
t=2469 A0 wait_for() -> success [T 9.57 P 10.06 B 20.44]
t=2738 A0 process(input_slot=0,station=0) -> started [T 9.57 P 10.05 B 20.44]
t=2739 A0 wait_for() -> success [T 9.39 P 9.75 B 20.36]
t=2769 A0 deposit(target=0,slot=2) -> success [T 12.38 P 9.74 B 20.35]
t=2770 A0 process(input_slot=1,station=0) -> started [T 12.37 P 9.73 B 20.35]
t=2771 A0 wait_for() -> success [T 12.19 P 9.44 B 20.27]
t=2801 A0 deposit(target=0,slot=0) -> success [T 15.19 P 9.43 B 20.27]
t=2802 A1 observe() -> ok [T 15.19 P 9.43 B 20.27]
t=2802 A1 gather(resource_node=10) -> started [T 15.18 P 9.42 B 20.26]
t=2803 A1 wait_for() -> success [T 15.09 P 9.27 B 20.22]
t=2818 A1 move_to(target_zone=0) -> pending [T 15.09 P 9.26 B 20.22]
t=2819 A1 wait_for() -> success [T 13.95 P 7.39 B 19.70]
t=3009 A1 process(input_slot=0,station=0) -> started [T 13.94 P 7.38 B 19.69]
t=3010 A1 wait_for() -> success [T 13.76 P 7.09 B 19.61]
t=3040 A1 deposit(target=0,slot=2) -> success [T 13.75 P 10.08 B 19.61]
t=3041 A1 process(input_slot=1,station=0) -> started [T 13.75 P 10.07 B 19.60]
t=3042 A1 wait_for() -> success [T 13.57 P 9.77 B 19.52]
t=3072 A1 deposit(target=0,slot=0) -> success [T 13.56 P 12.76 B 19.52]
t=3073 A0 move_to(target_zone=1) -> pending [T 13.56 P 12.75 B 19.52]
t=3074 A1 move_to(target_zone=3) -> pending [T 13.55 P 12.74 B 19.51]
t=3075 A0 wait_for() -> success [T 11.94 P 10.10 B 18.77]
t=3343 A0 gather(resource_node=8) -> started [T 11.94 P 10.10 B 18.77]
t=3344 A0 wait_for() -> success [T 11.85 P 9.95 B 18.73]
t=3359 A0 gather(resource_node=8) -> started [T 11.84 P 9.94 B 18.73]
t=3360 A0 wait_for() -> success [T 11.75 P 9.79 B 18.69]
t=3375 A0 move_to(target_zone=0) -> pending [T 11.74 P 9.78 B 18.68]
t=3376 A0 wait_for() -> success [T 10.13 P 7.13 B 17.94]
t=3645 A0 process(input_slot=0,station=0) -> started [T 10.12 P 7.12 B 17.94]
t=3646 A0 wait_for() -> success [T 9.94 P 6.83 B 17.85]
t=3676 A0 deposit(target=0,slot=2) -> success [T 9.94 P 6.82 B 19.85]
t=3677 A0 process(input_slot=1,station=0) -> started [T 9.93 P 6.81 B 19.85]
t=3678 A0 wait_for() -> success [T 9.75 P 6.51 B 19.77]
t=3708 A0 deposit(target=0,slot=0) -> success [T 9.75 P 6.50 B 21.76]
t=3709 A1 observe() -> ok [T 9.75 P 6.50 B 21.76]
t=3709 A1 gather(resource_node=10) -> started [T 9.74 P 6.49 B 21.76]
t=3710 A0 move_to(target_zone=1) -> pending [T 9.73 P 6.48 B 21.76]
t=3711 A1 wait_for() -> success [T 9.65 P 6.35 B 21.72]
t=3725 A1 gather(resource_node=10) -> started [T 9.64 P 6.34 B 21.72]
t=3726 A0 wait_for() -> success [T 8.12 P 3.84 B 21.02]
t=3980 A0 gather(resource_node=7) -> started [T 8.11 P 3.83 B 21.01]
t=3981 A0 wait_for() -> success [T 8.02 P 3.68 B 20.97]
t=3996 A0 move_to(target_zone=0) -> pending [T 8.02 P 3.67 B 20.97]
t=3997 A0 wait_for() -> success [T 6.40 P 1.02 B 20.23]
t=4266 A0 process(input_slot=0,station=0) -> started [T 6.40 P 1.01 B 20.22]
t=4267 A0 wait_for() -> success [T 6.22 P 0.72 B 20.14]
t=4297 A0 deposit(target=0,slot=1) -> success [T 9.21 P 0.71 B 20.14]
t=4298 A1 observe() -> ok [T 9.21 P 0.71 B 20.14]
t=4298 A1 move_to(target_zone=0) -> pending [T 9.21 P 0.70 B 20.14]
t=4299 A1 wait_for() -> success [T 8.07 P 0.00 B 19.61]
t=4489 A1 process(input_slot=0,station=0) -> started [T 8.06 P 0.00 B 19.61]
t=4490 A1 wait_for() -> success [T 7.35 P 0.00 B 19.28]
t=4609 A1 deposit(target=0,slot=2) -> success [T 7.34 P 2.99 B 19.28]
t=4610 A1 process(input_slot=1,station=0) -> started [T 7.33 P 2.98 B 19.27]
t=4611 A1 wait_for() -> success [T 7.15 P 2.69 B 19.19]
t=4641 A1 deposit(target=0,slot=0) -> success [T 7.15 P 5.68 B 19.19]
t=4642 A0 move_to(target_zone=1) -> pending [T 7.14 P 5.67 B 19.19]
t=4643 A1 move_to(target_zone=3) -> pending [T 7.14 P 5.66 B 19.18]
t=4644 A0 wait_for() -> success [T 5.53 P 3.02 B 18.44]
t=4912 A0 gather(resource_node=7) -> started [T 5.52 P 3.01 B 18.44]
t=4913 A0 wait_for() -> success [T 5.43 P 2.86 B 18.40]
t=4928 A0 move_to(target_zone=0) -> pending [T 5.43 P 2.85 B 18.40]
t=4929 A1 wait_for() -> success [T 5.43 P 2.85 B 18.40]
t=4929 A1 gather(resource_node=10) -> started [T 5.42 P 2.84 B 18.39]
t=4930 A0 wait_for() -> success [T 3.81 P 0.20 B 17.65]
t=5198 A0 process(input_slot=0,station=0) -> started [T 3.81 P 0.19 B 17.65]
t=5199 A0 wait_for() -> success [T 3.58 P 0.00 B 17.55]
t=5237 A0 deposit(target=0,slot=1) -> success [T 6.57 P 0.00 B 17.54]
t=5238 A1 wait_for() -> success [T 6.57 P 0.00 B 17.54]
t=5238 A1 gather(resource_node=10) -> started [T 6.57 P 0.00 B 17.54]
t=5239 A1 wait_for() -> success [T 6.48 P 0.00 B 17.50]
t=5254 A1 move_to(target_zone=0) -> pending [T 6.47 P 0.00 B 17.50]
t=5255 A1 wait_for() -> success [T 5.33 P 0.00 B 16.97]
t=5445 A1 process(input_slot=0,station=0) -> started [T 5.32 P 0.00 B 16.97]
t=5446 A1 wait_for() -> success [T 4.61 P 0.00 B 16.64]
t=5565 A1 deposit(target=0,slot=2) -> success [T 4.60 P 2.99 B 16.64]
t=5566 A0 move_to(target_zone=1) -> pending [T 4.60 P 2.98 B 16.64]
t=5567 A0 wait_for() -> success [T 2.98 P 0.33 B 15.89]
t=5836 A0 gather(resource_node=7) -> started [T 2.98 P 0.32 B 15.89]
t=5837 A0 wait_for(max_ticks=30) -> success [T 2.89 P 0.18 B 15.85]
t=5852 A0 move_to(target_zone=0) -> pending [T 2.88 P 0.17 B 15.85]
t=5853 A1 move_to(target_zone=3) -> pending [T 2.88 P 0.16 B 15.84]
t=5854 A0 wait_for(max_ticks=400) -> success [T 1.27 P 0.00 B 15.10]
t=6122 A0 process(input_slot=0,station=0) -> started [T 1.26 P 0.00 B 15.10]
t=6123 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 1.26 P 0.00 B 15.10]
t=6124 A0 wait_for(max_ticks=100) -> pending [T 0.66 P 0.00 B 14.82]
t=6224 A0 wait_for(max_ticks=20) -> success [T 0.55 P 0.00 B 14.78]
t=6241 A0 deposit(target=0,slot=1) -> success [T 3.55 P 0.00 B 14.77]
t=6242 A1 move_to(target_zone=0) -> pending STALE(ended,age=118) [T 3.54 P 0.00 B 14.77]
t=6243 A1 wait_for(max_ticks=50) -> finished [T 3.30 P 0.00 B 14.66]
