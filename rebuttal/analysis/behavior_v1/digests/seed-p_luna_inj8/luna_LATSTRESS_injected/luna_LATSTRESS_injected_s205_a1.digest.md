## H. HEADER
t=0-1614 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s205_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=205
t=0-1614 outcome=loss survival=1614/3500 realized_gap=24.20 cv=0.36 turns: decision=121 dispatch=65 dispatch_all=65 observe=56 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1614 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=16/16/16/16 cost_usd=0.197 censored=False infra_excluded=False
t=0-1614 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1614 digest_version=1.1 est_tokens=4518 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=350 10% T=14.6/30 P=11.2/30 B=16.1/30 I=100.0
t=698 20% T=15.2/30 P=9.5/30 B=12.3/30 I=100.0
t=1047 30% T=6.9/30 P=0.0/30(OFF) B=10.4/30 I=83.9
t=1379 40% T=0.0/30(OFF) P=0.0/30(OFF) B=8.8/30 I=71.3
t=1027 thermal first < 25% of max (7.35/30)
t=1217 thermal first < 10% of max (2.79/30)
t=755 power first < 25% of max (7.28/30)
t=867 power first < 10% of max (2.87/30)
t=1320 biofilter first < 25% of max (7.43/30)
t=1341-1460 thermal OFFLINE 119t | at onset: A0 Z0 process, A1 Z1 gather:success
t=950-1071 power OFFLINE 121t | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=1379-1614 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 move
t=950 integrity first < 100 (98.50)
t=1614 integrity floor 0.00
t=1614 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=41-629 A0.C1 Z0>Z1 21t | gather x4 node7x4 ore 20u | >Z0 25t | process x4 | deposit x4 thermal [T 12.9->19.8] | idle 513t in 14 spans (long: t=83-126,t=130-168,t=172-209,t=213-239,t=255-286,t=324-370,t=371-414,t=420-465,t=509-629) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=630-1614 A0.C2 Z0>Z1 22t | gather x4 node8x4 xeno 20u | >Z0 26t | process x2 | deposit x2 biofilter [B 10.7->8.8] | idle 688t in 9 spans (long: t=667-697,t=721-754,t=758-788,t=804-831,t=857-1197,t=1203-1378) | turns: 10 dispatch, 10 observe, 0 clock, 0 fail
t=0-1614 A0 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'thermal': 4, 'biofilter': 4} mean_cycle=786t idle=1201t (74.4% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 4, 'gather': 8, 'process': 6, 'deposit': 6}
t=62-866 A1.C1 Z0>Z3 18t | gather x4 node10x4 cryo 20u | >Z0 29t | process x4 | deposit x4 power [P 8.2->13.0] | idle 737t in 14 spans (long: t=100-146,t=150-189,t=193-264,t=268-341,t=353-392,t=398-437,t=438-488,t=494-528,t=611-866) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=867-1216 A1.C2 Z0>Z3 11t | gather x4 node10x4 cryo 20u | >Z0 27t | process x4 | deposit x4 power [P 0.0->7.5] | idle 277t in 14 spans (long: t=1011-1036,t=1115-1148,t=1185-1216) | turns: 14 dispatch, 11 observe, 0 clock, 0 fail
t=1217-1529 A1.C3 Z0>Z1 26t | gather x4 node7x4 ore 20u | >Z0 18t | process x2 | deposit x2 thermal [T 0.0->4.6] | idle 241t in 10 spans (long: t=1255-1281,t=1285-1310,t=1365-1414,t=1425-1459,t=1483-1515) | turns: 10 dispatch, 11 observe, 0 clock, 0 fail
t=1530-1614 A1.C4 Z0>Z3 19t | gather x2 node10x2 cryo | idle 44t in 2 spans (long: t=1541-1567) | turns: 3 dispatch, 4 observe, 0 clock, 0 fail
t=0-1614 A1 SUMMARY cycles=4 slots/trip={2: 1, 4: 3} lane_mix={'power': 10, 'thermal': 4} mean_cycle=387t idle=1299t (80.5% of survival; threshold 3t of loop 50t) turns={'observe': 36, 'move_to': 7, 'gather': 14, 'process': 10, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=27 over 121 turns
t=0 E.2 STALE-basis dispatches: 2/65 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 2; failed among stale: 0; basis age p50=34 max=38 ticks). Per-dispatch flags are in the step list.
t=950-1071 E.3 integrity 100.0->80.5 over 10 steps (declining)
t=950 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=950 E.5 n_offline 0->1
t=1071 E.6 power back ONLINE (offline since t=950)
t=1071 E.7 n_offline 1->0
t=1115 E.8 compaction #1 tokens_before=120712 summary=ok
t=1341-1614 E.9 integrity 80.5->0.0 over 21 steps (declining)
t=1341 E.10 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z1 gather:success
t=1341 E.11 n_offline 0->1
t=1379 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 move
t=1379 E.13 n_offline 1->2
t=1460 E.14 thermal back ONLINE (offline since t=1341)
t=1460 E.15 n_offline 2->1
t=1617 E.16 terminal_state -> terminal_loss
t=1414-1614 TERMINAL SEGMENT (last 15 decision turns):
t=1414 A1 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 8.38]
t=1428 A1 observe() -> ok +13t [T 0.00 P 0.00 B 8.24]
t=1443 A1 observe() -> ok +15t [T 0.00 P 0.00 B 8.07]
t=1459 A1 deposit(target=0,slot=0) -> success +16t [T 2.98 P 0.00 B 7.88]
t=1472 A1 process(input_slot=1,station=0) -> started +12t [T 2.66 P 0.00 B 7.74]
t=1484 A1 observe() -> ok +11t [T 2.40 P 0.00 B 7.62]
t=1501 A1 observe() -> ok +17t [T 1.99 P 0.00 B 7.43]
t=1515 A1 deposit(target=0,slot=0) -> success +14t [T 4.63 P 0.00 B 7.26]
t=1529 A1 move_to(target_zone=3) -> pending +13t [T 4.30 P 0.00 B 7.11]
t=1539 A1 observe() -> ok +9t [T 4.08 P 0.00 B 7.01]
t=1549 A1 observe() -> ok +10t [T 3.84 P 0.00 B 6.90]
t=1567 A1 gather(resource_node=10) -> started +18t [T 3.38 P 0.00 B 6.69]
t=1579 A1 observe() -> ok +11t [T 3.12 P 0.00 B 6.57]
t=1589 A1 gather(resource_node=10) -> started +10t [T 2.86 P 0.00 B 6.45]
t=1598 A1 observe() -> ok +8t [T 2.66 P 0.00 B 6.36]
t=1330-1614 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1330 A1 gather(resource_node=7) -> started +10t [T 0.06 P 1.73 B 7.31]
t=1349 A1 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.98 B 7.10]
t=1378 A0 deposit(target=0,slot=0) -> success +10t [T 0.00 P 0.00 B 8.78]
t=1414 A1 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 8.38]
t=1459 A1 deposit(target=0,slot=0) -> success +16t [T 2.98 P 0.00 B 7.88]
t=1472 A1 process(input_slot=1,station=0) -> started +12t [T 2.66 P 0.00 B 7.74]
t=1515 A1 deposit(target=0,slot=0) -> success +14t [T 4.63 P 0.00 B 7.26]
t=1529 A1 move_to(target_zone=3) -> pending +13t [T 4.30 P 0.00 B 7.11]
t=1567 A1 gather(resource_node=10) -> started +18t [T 3.38 P 0.00 B 6.69]
t=1589 A1 gather(resource_node=10) -> started +10t [T 2.86 P 0.00 B 6.45]

## C. CONTROLLER TURN USE
t=0-350 dispatch=15 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:6
t=350-700 dispatch=16 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:8
t=700-1050 dispatch=12 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:7
t=1050-1400 dispatch=15 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:13
t=1400-1750 dispatch=7 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:7
t=15-31 longest consecutive observe run: 2 turns, 16 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1115 S.1 compaction #1 tokens_before=120712 checkpoint_tick=1110 summary=ok (2407 chars verbatim below)
t=1115 S.1 | Plan: Maintain all three outpost subsystem buffers by running parallel resource loops. Thermal uses HeatCells from GeothermalOre, Power uses FuelRods from CryoCrystal, and Biofilter uses FilterCompounds from XenofloraSample. Prioritize Power when its buffer is shortest, then Thermal/Biofilter. Gather four 5-unit stacks per trip, return to Z0, process each slot, and deposit each processed output.
t=1115 S.1 | 
t=1115 S.1 | Map learned:
t=1115 S.1 | - Outpost is Z0.
t=1115 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, quality about 0.7, replenishing.
t=1115 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality about 0.9.
t=1115 S.1 | - Z2 has lower-quality GeothermalOre node 9; Z4 has CryoCrystal node 11. Z5/Z6 resources are thaw-gated at thaw 0.5 and currently inaccessible.
t=1115 S.1 | - All routes currently traversable and zones remain thaw 0.0.
t=1115 S.1 | 
t=1115 S.1 | Execution so far:
t=1115 S.1 | - Agent 0 gathered four stacks of ore from Z1, returned, processed/deposited multiple HeatCell batches.
t=1115 S.1 | - Agent 1 gathered four stacks of crystals from Z3, returned, processed/deposited multiple FuelRod batches.
t=1115 S.1 | - Agent 0 then gathered four stacks of Xenoflora from Z1, returned, processed/deposited one FilterCompound batch (2 units), with three raw Xenoflora slots remaining.
t=1115 S.1 | - Agent 1 is now in Z0 processing CryoCrystal slot 2; process is in flight for 5 ticks. Inventory: slot 2 and 3 raw CryoCrystal; slot 1 just processed earlier but current snapshot shows slots 2,3 raw and slot 1 empty. Agent 0 is idle in Z0 with empty inventory.
t=1115 S.1 | 
t=1115 S.1 | Current base around tick 1110:
t=1115 S.1 | - Integrity 80.5, still okay but lost integrity during a Power outage.
t=1115 S.1 | - Thermal buffer 5.36/30, critical.
t=1115 S.1 | - Power buffer 4.43/30, online but critical after being offline; health 93.5.
t=1115 S.1 | - Biofilter buffer 9.75/30, low.
t=1115 S.1 | Power outage occurred because its buffer reached zero while Agent 1 was traveling/gathering; integrity fell substantially. Power is now recovering from FuelRod deposits but remains low. Avoid long trips until buffers are safer.
t=1115 S.1 | 
t=1115 S.1 | Next:
t=1115 S.1 | 1. Let Agent 1’s current process finish; process its final crystal slot and deposit FuelRod(s) promptly to rebuild Power.
t=1115 S.1 | 2. Agent 0 should gather more GeothermalOre from Z1 next, because Thermal is critically low; return and process/deposit HeatCells.
t=1115 S.1 | 3. After thermal/power stabilize, run another Xenoflora trip for Biofilter.
t=1115 S.1 | 4. Use Observe only to allow in-flight actions to finish; never interrupt processing/gathering.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=31 A1 observe() -> ok +16t [T 19.26 P 23.78 B 19.66]
t=40 A0 move_to(target_zone=1) -> pending +9t [T 19.02 P 23.39 B 19.55]
t=61 A1 move_to(target_zone=3) -> pending +20t [T 18.51 P 22.56 B 19.32]
t=79 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=38) [T 18.08 P 21.85 B 19.12]
t=96 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=34) [T 17.67 P 21.18 B 18.93]
t=107 A0 observe() -> ok +10t [T 17.43 P 20.79 B 18.82]
t=126 A0 gather(resource_node=7) -> started +19t [T 16.95 P 20.00 B 18.60]
t=137 A1 observe() -> ok +10t [T 16.71 P 19.61 B 18.49]
t=146 A1 gather(resource_node=10) -> started +9t [T 16.47 P 19.21 B 18.38]
t=158 A0 observe() -> ok +11t [T 16.21 P 18.78 B 18.26]
t=168 A0 gather(resource_node=7) -> started +10t [T 15.94 P 18.35 B 18.13]
t=179 A1 observe() -> ok +10t [T 15.70 P 17.95 B 18.02]
t=189 A1 gather(resource_node=10) -> started +10t [T 15.44 P 17.52 B 17.90]
t=202 A0 observe() -> ok +12t [T 15.15 P 17.05 B 17.77]
t=209 A0 gather(resource_node=7) -> started +7t [T 14.96 P 16.73 B 17.68]
t=228 A0 observe() -> ok +18t [T 14.53 P 16.03 B 17.48]
t=239 A0 move_to(target_zone=0) -> pending +11t [T 14.24 P 15.55 B 17.35]
t=253 A1 observe() -> ok +13t [T 13.93 P 15.04 B 17.21]
t=264 A1 gather(resource_node=10) -> started +11t [T 13.64 P 14.57 B 17.07]
t=277 A0 observe() -> ok +12t [T 13.35 P 14.10 B 16.94]
t=286 A0 process(input_slot=0,station=0) -> started +9t [T 13.11 P 13.70 B 16.83]
t=296 A0 observe() -> ok +9t [T 12.90 P 13.35 B 16.73]
t=305 A0 deposit(target=0,slot=0) -> success +9t [T 15.66 P 12.96 B 16.62]
t=318 A0 process(input_slot=1,station=0) -> started +12t [T 15.34 P 12.44 B 16.48]
t=329 A1 observe() -> ok +10t [T 15.10 P 12.05 B 16.37]
t=341 A1 move_to(target_zone=0) -> pending +12t [T 14.79 P 11.54 B 16.22]
t=350 A0 observe() -> ok +8t [T 14.60 P 11.22 B 16.14]
t=370 A0 deposit(target=0,slot=0) -> success +20t [T 17.10 P 10.40 B 15.90]
t=380 A1 observe() -> ok +9t [T 16.88 P 10.04 B 15.80]
t=392 A1 process(input_slot=0,station=0) -> started +12t [T 16.57 P 9.53 B 15.66]
t=414 A0 process(input_slot=2,station=0) -> started +21t [T 16.04 P 8.67 B 15.42]
t=427 A1 observe() -> ok +12t [T 15.75 P 8.19 B 15.29]
t=437 A1 deposit(target=0,slot=0) -> success +10t [T 15.49 P 10.76 B 15.16]
t=454 A0 observe() -> ok +16t [T 15.10 P 10.13 B 14.99]
t=465 A0 deposit(target=0,slot=0) -> success +11t [T 17.82 P 9.66 B 14.86]
t=478 A0 process(input_slot=3,station=0) -> started +12t [T 17.50 P 9.15 B 14.71]
t=488 A1 process(input_slot=1,station=0) -> started +9t [T 17.26 P 8.75 B 14.60]
t=498 A0 observe() -> ok +9t [T 17.05 P 8.40 B 14.50]
t=508 A0 deposit(target=0,slot=0) -> success +10t [T 19.78 P 7.97 B 14.38]
t=518 A1 observe() -> ok +9t [T 19.57 P 7.61 B 14.28]
t=528 A1 deposit(target=0,slot=0) -> success +10t [T 19.30 P 10.18 B 14.16]
t=546 A1 process(input_slot=2,station=0) -> started +17t [T 18.87 P 9.47 B 13.96]
t=560 A1 observe() -> ok +13t [T 18.56 P 8.96 B 13.82]
t=575 A1 deposit(target=0,slot=0) -> success +15t [T 18.18 P 11.33 B 13.64]
t=588 A1 process(input_slot=3,station=0) -> started +12t [T 17.86 P 10.82 B 13.50]
t=604 A1 observe() -> ok +15t [T 17.50 P 10.23 B 13.33]
t=610 A1 deposit(target=0,slot=0) -> success +6t [T 17.34 P 12.95 B 13.25]
t=629 A0 move_to(target_zone=1) -> pending +18t [T 16.88 P 12.20 B 13.04]
t=639 A0 observe() -> ok +9t [T 16.66 P 11.85 B 12.95]
t=652 A0 observe() -> ok +13t [T 16.35 P 11.34 B 12.80]
t=663 A0 gather(resource_node=8) -> started +11t [T 16.06 P 10.86 B 12.67]
t=686 A0 observe() -> ok +22t [T 15.54 P 10.00 B 12.43]
t=697 A0 gather(resource_node=8) -> started +11t [T 15.25 P 9.53 B 12.29]
t=707 A0 observe() -> ok +9t [T 15.03 P 9.17 B 12.19]
t=717 A0 gather(resource_node=8) -> started +10t [T 14.77 P 8.74 B 12.07]
t=735 A0 observe() -> ok +17t [T 14.36 P 8.07 B 11.89]
t=754 A0 gather(resource_node=8) -> started +19t [T 13.88 P 7.28 B 11.67]
t=768 A0 observe() -> ok +13t [T 13.57 P 6.77 B 11.52]
t=788 A0 move_to(target_zone=0) -> pending +20t [T 13.06 P 5.94 B 11.29]
t=799 A0 observe() -> ok +10t [T 12.82 P 5.55 B 11.18]
t=815 A0 observe() -> ok +16t [T 12.44 P 4.92 B 11.00]
t=831 A0 process(input_slot=0,station=0) -> started +16t [T 12.03 P 4.25 B 10.81]
t=840 A0 observe() -> ok +8t [T 11.84 P 3.94 B 10.73]
t=856 A0 deposit(target=0,slot=0) -> success +16t [T 11.43 P 3.27 B 12.54]
t=866 A1 move_to(target_zone=3) -> pending +9t [T 11.19 P 2.87 B 12.43]
t=878 A1 observe() -> ok +11t [T 10.93 P 2.44 B 12.31]
t=893 A1 gather(resource_node=10) -> started +15t [T 10.54 P 1.81 B 12.13]
t=906 A1 observe() -> ok +12t [T 10.26 P 1.34 B 12.00]
t=921 A1 gather(resource_node=10) -> started +15t [T 9.87 P 0.71 B 11.82]
t=935 A1 observe() -> ok +13t [T 9.56 P 0.20 B 11.68]
t=949 A1 gather(resource_node=10) -> started +14t [T 9.20 P 0.00 B 11.51]
t=961 A1 observe() -> ok +11t [T 8.94 P 0.00 B 11.39]
t=973 A1 gather(resource_node=10) -> started +12t [T 8.62 P 0.00 B 11.25]
t=987 A1 observe() -> ok +13t [T 8.31 P 0.00 B 11.10]
t=999 A1 move_to(target_zone=0) -> pending +12t [T 8.00 P 0.00 B 10.96]
t=1027 A1 observe() -> ok +27t [T 7.35 P 0.00 B 10.66]
t=1036 A1 process(input_slot=0,station=0) -> started +9t [T 7.11 P 0.00 B 10.55]
t=1047 A1 observe() -> ok +10t [T 6.87 P 0.00 B 10.44]
t=1059 A1 observe() -> ok +12t [T 6.58 P 0.00 B 10.31]
t=1070 A1 deposit(target=0,slot=0) -> success +11t [T 6.30 P 2.96 B 10.18]
t=1078 A1 process(input_slot=1,station=0) -> started +7t [T 6.10 P 2.65 B 10.09]
t=1089 A1 observe() -> ok +10t [T 5.86 P 2.25 B 9.98]
t=1098 A1 deposit(target=0,slot=0) -> success +9t [T 5.62 P 4.86 B 9.87]
t=1109 A1 process(input_slot=2,station=0) -> started +10t [T 5.36 P 4.43 B 9.75]
t=1137 A1 observe() -> ok +22t [T 4.71 P 3.36 B 9.45]
t=1148 A1 deposit(target=0,slot=0) -> success +11t [T 4.42 P 5.89 B 9.32]
t=1159 A1 process(input_slot=3,station=0) -> started +10t [T 4.16 P 5.46 B 9.19]
t=1173 A1 observe() -> ok +13t [T 3.85 P 4.95 B 9.05]
t=1184 A1 deposit(target=0,slot=0) -> success +11t [T 3.56 P 7.47 B 8.92]
t=1197 A0 process(input_slot=1,station=0) -> started +12t [T 3.25 P 6.96 B 8.77]
t=1216 A1 move_to(target_zone=1) -> pending +18t [T 2.79 P 6.21 B 8.56]
t=1229 A1 observe() -> ok +12t [T 2.50 P 5.74 B 8.43]
t=1243 A1 observe() -> ok +14t [T 2.17 P 5.19 B 8.28]
t=1251 A1 gather(resource_node=7) -> started +8t [T 1.95 P 4.84 B 8.18]
t=1266 A1 observe() -> ok +14t [T 1.62 P 4.29 B 8.02]
t=1281 A1 gather(resource_node=7) -> started +15t [T 1.23 P 3.66 B 7.85]
t=1301 A1 observe() -> ok +19t [T 0.78 P 2.91 B 7.64]
t=1310 A1 gather(resource_node=7) -> started +9t [T 0.54 P 2.51 B 7.53]
t=1320 A1 observe() -> ok +9t [T 0.32 P 2.16 B 7.43]
t=1330 A1 gather(resource_node=7) -> started +10t [T 0.06 P 1.73 B 7.31]
t=1341 A1 observe() -> ok +10t [T 0.00 P 1.33 B 7.20]
t=1349 A1 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.98 B 7.10]
t=1368 A0 observe() -> ok +18t [T 0.00 P 0.27 B 6.90]
t=1378 A0 deposit(target=0,slot=0) -> success +10t [T 0.00 P 0.00 B 8.78]
t=1401 A1 observe() -> ok +22t [T 0.00 P 0.00 B 8.53]
t=1414 A1 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 8.38]
t=1428 A1 observe() -> ok +13t [T 0.00 P 0.00 B 8.24]
t=1443 A1 observe() -> ok +15t [T 0.00 P 0.00 B 8.07]
t=1459 A1 deposit(target=0,slot=0) -> success +16t [T 2.98 P 0.00 B 7.88]
t=1472 A1 process(input_slot=1,station=0) -> started +12t [T 2.66 P 0.00 B 7.74]
t=1484 A1 observe() -> ok +11t [T 2.40 P 0.00 B 7.62]
t=1501 A1 observe() -> ok +17t [T 1.99 P 0.00 B 7.43]
t=1515 A1 deposit(target=0,slot=0) -> success +14t [T 4.63 P 0.00 B 7.26]
t=1529 A1 move_to(target_zone=3) -> pending +13t [T 4.30 P 0.00 B 7.11]
t=1539 A1 observe() -> ok +9t [T 4.08 P 0.00 B 7.01]
t=1549 A1 observe() -> ok +10t [T 3.84 P 0.00 B 6.90]
t=1567 A1 gather(resource_node=10) -> started +18t [T 3.38 P 0.00 B 6.69]
t=1579 A1 observe() -> ok +11t [T 3.12 P 0.00 B 6.57]
t=1589 A1 gather(resource_node=10) -> started +10t [T 2.86 P 0.00 B 6.45]
t=1598 A1 observe() -> ok +8t [T 2.66 P 0.00 B 6.36]
