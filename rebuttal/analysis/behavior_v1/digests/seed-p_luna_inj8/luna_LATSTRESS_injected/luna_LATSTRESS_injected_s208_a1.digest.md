## H. HEADER
t=0-1514 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s208_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=208
t=0-1514 outcome=loss survival=1514/3500 realized_gap=21.95 cv=0.45 turns: decision=108 dispatch=64 dispatch_all=64 observe=41 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1514 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.178 censored=False infra_excluded=False
t=0-1514 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1514 digest_version=1.1 est_tokens=4821 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=344 10% T=11.7/30 P=11.5/30 B=16.2/30 I=100.0
t=692 20% T=12.4/30 P=0.8/30 B=12.4/30 I=100.0
t=1050 30% T=6.8/30 P=0.0/30(OFF) B=12.4/30 I=83.3
t=1398 40% T=1.4/30 P=0.0/30(OFF) B=8.6/30 I=42.5
t=897 thermal first < 25% of max (7.47/30)
t=1210 thermal first < 10% of max (2.96/30)
t=528 power first < 25% of max (7.22/30)
t=643 power first < 10% of max (2.69/30)
t=1507 biofilter first < 25% of max (7.36/30)
t=1466-1514 thermal OFFLINE until death/horizon | at onset: A0 Z0 noop:failed_precondition, A1 Z0 move
t=877-955 power OFFLINE 78t | at onset: A0 Z0 move:success, A1 Z0 deposit
t=1050-1294 power OFFLINE 244t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1370-1514 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 gather
t=877 integrity first < 100 (97.90)
t=1514 integrity floor 0.00
t=1514 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=43-561 A0.C1 Z0>Z1 39t | gather x3 node7x3 ore 15u | >Z0 24t | process x3 | deposit x3 thermal [T 11.2->16.3] | idle 454t in 11 spans (long: t=58-106,t=110-171,t=175-225,t=229-282,t=298-332,t=338-386,t=403-454,t=455-497,t=528-561) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=562-739 A0.C2 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 20t | idle 142t in 3 spans (long: t=603-642,t=658-739) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=740-1073 A0.C3 Z0>Z1 21t | gather x2 node8x2 xeno 15u | >Z0 29t | process x3 | deposit x2 biofilter [B 10.0->12.4] deposit x1 thermal [T 5.2->7.9] | idle 254t in 10 spans (long: t=769-800,t=919-978,t=1022-1049) | turns: 10 dispatch, 8 observe, 0 clock, 0 fail
t=1074-1303 A0.C4 Z0>Z1 28t | gather x1 node7 ore 5u | >Z0 23t | process x1 | deposit x1 thermal [T 1.9->4.6] | idle 181t in 6 spans (long: t=1089-1120,t=1124-1166,t=1182-1225,t=1268-1303) | turns: 5 dispatch, 3 observe, 0 clock, 1 fail
t=1304-1514 A0.C5 Z0>Z1 22t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 23t | process x2 | idle 119t in 8 spans | turns: 8 dispatch, 3 observe, 0 clock, 1 fail
t=0-1514 A0 SUMMARY cycles=5 slots/trip={1: 2, 2: 1, 3: 1, 4: 1} lane_mix={'thermal': 7, 'biofilter': 4} mean_cycle=293t idle=1150t (76.0% of survival; threshold 3t of loop 50t) turns={'observe': 25, 'move_to': 10, 'gather': 11, 'process': 9, 'deposit': 9}
t=52-539 A1.C1 Z0>Z3 30t | gather x3 node10x3 cryo 15u | >Z0 12t | process x1 | deposit x1 power [P 8.4->10.9] | idle 445t in 7 spans (long: t=63-143,t=147-199,t=203-246,t=250-306,t=318-354,t=360-434,t=435-539) | turns: 7 dispatch, 6 observe, 0 clock, 0 fail
t=540-1064 A1.C2 Z0>Z3 22t | gather x1 node10 cryo 15u | >Z0 10t | process x3 | deposit x3 power [P 0.8->3.0] | idle 471t in 9 spans (long: t=551-583,t=587-620,t=632-678,t=733-775,t=776-896,t=907-954,t=955-1064) | turns: 9 dispatch, 6 observe, 0 clock, 0 fail
t=1065-1316 A1.C3 Z0>Z3 21t | gather x2 node10x2 cryo 10u | >Z0 36t | process x1 | deposit x1 power [P 0.0->3.0] | idle 207t in 7 spans (long: t=1076-1101,t=1105-1139,t=1143-1189,t=1201-1242,t=1253-1280) | turns: 6 dispatch, 3 observe, 0 clock, 1 fail
t=1317-1514 A1.C4 Z0>Z3 23t | gather x2 node10x2 cryo 10u | >Z0 11t | process x1 | idle 143t in 4 spans (long: t=1328-1358,t=1390-1427,t=1439-1491) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1514 A1 SUMMARY cycles=4 slots/trip={1: 1, 2: 2, 3: 1} lane_mix={'power': 8} mean_cycle=365t idle=1266t (83.6% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 8, 'gather': 8, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=20 max=42 over 108 turns
t=0 E.2 STALE-basis dispatches: 13/67 dispatch turns (basis action already ended: 10; arrival bets while basis showed en route: 3; failed among stale: 3; basis age p50=27 max=96 ticks). Per-dispatch flags are in the step list.
t=877-955 E.3 integrity 100.0->86.3 over 7 steps (declining)
t=877 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=877 E.5 n_offline 0->1
t=955 E.6 power back ONLINE (offline since t=877)
t=955 E.7 n_offline 1->0
t=1050-1294 E.8 integrity 86.3->46.9 over 21 steps (declining)
t=1050 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1050 E.10 n_offline 0->1
t=1210 E.11 compaction #1 tokens_before=120755 summary=ok
t=1252 E.12 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1226); STALE basis t=1226 showed process in flight, ended ~t=1236
t=1280 E.13 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1243); STALE basis t=1243 showed process in flight, ended ~t=1253
t=1294 E.14 power back ONLINE (offline since t=1050)
t=1294 E.15 n_offline 1->0
t=1370-1514 E.16 integrity 46.9->0.0 over 12 steps (declining)
t=1370 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1370 E.18 n_offline 0->1
t=1465 E.19 A0 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [ore5,xeno5,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1451); STALE basis t=1451 showed process in flight, ended ~t=1461
t=1466 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 move
t=1466 E.21 n_offline 1->2
t=1517 E.22 terminal_state -> terminal_loss
t=1326-1514 TERMINAL SEGMENT (last 15 decision turns):
t=1326 A0 observe() -> ok +9t [T 3.18 P 1.70 B 9.36]
t=1339 A0 gather(resource_node=7) -> started +13t [T 2.84 P 1.15 B 9.21]
t=1347 A0 gather(resource_node=8) -> started +7t STALE(ended,age=7) [T 2.65 P 0.84 B 9.12]
t=1358 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=41) [T 2.38 P 0.40 B 9.00]
t=1369 A0 gather(resource_node=7) -> started +10t STALE(ended,age=21) [T 2.12 P 0.00 B 8.88]
t=1386 A1 gather(resource_node=10) -> started +16t STALE(ended,age=27) [T 1.71 P 0.00 B 8.69]
t=1397 A0 gather(resource_node=8) -> started +10t STALE(ended,age=27) [T 1.45 P 0.00 B 8.57]
t=1415 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 1.02 P 0.00 B 8.37]
t=1427 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=40) [T 0.73 P 0.00 B 8.24]
t=1439 A0 observe() -> ok +11t [T 0.46 P 0.00 B 8.11]
t=1450 A0 process(input_slot=0,station=0) -> started +11t [T 0.18 P 0.00 B 7.98]
t=1465 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 0.00 P 0.00 B 7.82]
t=1482 A0 process(input_slot=0,station=0) -> started +16t [T 0.00 P 0.00 B 7.63]
t=1491 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=63) [T 0.00 P 0.00 B 7.53]
t=1507 A0 observe() -> ok +15t [T 0.00 P 0.00 B 7.36]
t=1358-1514 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1358 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=41) [T 2.38 P 0.40 B 9.00]
t=1369 A0 gather(resource_node=7) -> started +10t STALE(ended,age=21) [T 2.12 P 0.00 B 8.88]
t=1386 A1 gather(resource_node=10) -> started +16t STALE(ended,age=27) [T 1.71 P 0.00 B 8.69]
t=1397 A0 gather(resource_node=8) -> started +10t STALE(ended,age=27) [T 1.45 P 0.00 B 8.57]
t=1415 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 1.02 P 0.00 B 8.37]
t=1427 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=40) [T 0.73 P 0.00 B 8.24]
t=1450 A0 process(input_slot=0,station=0) -> started +11t [T 0.18 P 0.00 B 7.98]
t=1465 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 0.00 P 0.00 B 7.82]
t=1482 A0 process(input_slot=0,station=0) -> started +16t [T 0.00 P 0.00 B 7.63]
t=1491 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=63) [T 0.00 P 0.00 B 7.53]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=350-700 dispatch=14 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:6
t=700-1050 dispatch=15 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:5
t=1050-1400 dispatch=21 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:10 A1:9
t=1400-1750 dispatch=6 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:3 A1:2
t=12-31 longest consecutive observe run: 2 turns, 19 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1210 S.1 compaction #1 tokens_before=120755 checkpoint_tick=1199 summary=ok (2037 chars verbatim below)
t=1210 S.1 | Plan: keep all three buffers online by running parallel resource loops. Agent 0 handles GeothermalOre for HeatCells and XenofloraSample for FilterCompound from Z1; Agent 1 handles CryoCrystal for FuelRods from Z3. Both return to Z0, process, and deposit. Prioritize power when its buffer is low, then thermal; biofilter has the longest runway.
t=1210 S.1 | 
t=1210 S.1 | Map learned: outpost is Z0. Z1 is reachable via R0 (134.2) and has node 7 GeothermalOre (~75 units, quality ~0.7) and node 8 XenofloraSample (~79 units, quality ~0.7), both always accessible. Z3 is reachable via R3 (94.9) and has node 10 CryoCrystal (~72–80 units, quality ~0.9), always accessible. Z2 has ore node 9 (~30, quality ~0.5), Z4 has crystal node 11 (~120, quality ~0.8), and Z5/Z6 resources are thaw-gated at 0.50; no need to use them yet. Nodes regenerate and have not been depleted or contested except briefly during gathering.
t=1210 S.1 | 
t=1210 S.1 | Progress/problems: initial buffers were Thermal ~20, Power ~25, Biofilter ~20. Gathered several three-slot loads, processed and deposited HeatCells, FuelRods, and FilterCompounds. Power eventually emptied because travel/processing cycles were too slow; it became offline, causing integrity loss and doubled processing duration. It was restored twice with FuelRods but is currently offline again. Integrity has fallen from 100 to about 61, so avoid prolonged offline cascades. Thermal is critically low (~3.2), but still online; biofilter is ~10.8 and online.
t=1210 S.1 | 
t=1210 S.1 | Current state: Agent 0 is at Z0 with 5 GeothermalOre in slot 0, idle, ready to process. Agent 1 is traveling from Z3 back to Z0 with two slots of CryoCrystal (5 each), likely arriving soon. Base: Thermal 3.22/30 online, Power 0/offline (health ~87), Biofilter 10.76/30 online, integrity ~61.
t=1210 S.1 | 
t=1210 S.1 | Next: process Agent 0’s ore immediately (offline power means 10 ticks), then deposit the HeatCell. When Agent 1 arrives, process/deposit the two crystal slots to restore Power. Thereafter prioritize thermal ore and keep biofilter supplied; avoid long fully loaded trips if a buffer is near empty.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=31 A1 observe() -> ok +19t [T 19.26 P 23.78 B 19.66]
t=42 A0 move_to(target_zone=1) -> pending +11t [T 18.97 P 23.31 B 19.53]
t=51 A1 move_to(target_zone=3) -> pending +8t [T 18.75 P 22.95 B 19.43]
t=82 A0 observe() -> ok +30t [T 18.03 P 21.77 B 19.09]
t=106 A0 gather(resource_node=7) -> started +24t [T 17.43 P 20.79 B 18.82]
t=118 A1 observe() -> ok +11t [T 17.17 P 20.36 B 18.70]
t=143 A1 gather(resource_node=10) -> started +25t [T 16.54 P 19.33 B 18.41]
t=159 A0 observe() -> ok +15t [T 16.18 P 18.74 B 18.24]
t=171 A0 gather(resource_node=7) -> started +12t [T 15.87 P 18.23 B 18.10]
t=187 A1 observe() -> ok +15t [T 15.51 P 17.64 B 17.94]
t=199 A1 gather(resource_node=10) -> started +12t [T 15.20 P 17.13 B 17.79]
t=214 A0 observe() -> ok +14t [T 14.86 P 16.58 B 17.64]
t=225 A0 gather(resource_node=7) -> started +11t [T 14.58 P 16.10 B 17.51]
t=235 A1 observe() -> ok +9t [T 14.36 P 15.75 B 17.41]
t=246 A1 gather(resource_node=10) -> started +11t [T 14.07 P 15.28 B 17.27]
t=259 A0 observe() -> ok +12t [T 13.78 P 14.81 B 17.14]
t=282 A0 move_to(target_zone=0) -> pending +23t [T 13.21 P 13.86 B 16.88]
t=292 A1 observe() -> ok +9t [T 12.99 P 13.51 B 16.78]
t=306 A1 move_to(target_zone=0) -> pending +14t [T 12.63 P 12.92 B 16.61]
t=319 A0 observe() -> ok +12t [T 12.34 P 12.44 B 16.48]
t=332 A0 process(input_slot=0,station=0) -> started +13t [T 12.01 P 11.89 B 16.32]
t=344 A1 observe() -> ok +11t [T 11.74 P 11.46 B 16.20]
t=354 A1 process(input_slot=0,station=0) -> started +10t [T 11.48 P 11.03 B 16.08]
t=366 A0 observe() -> ok +11t [T 11.22 P 10.59 B 15.96]
t=386 A0 deposit(target=0,slot=3) -> success +20t [T 13.71 P 9.77 B 15.73]
t=397 A0 process(input_slot=1,station=0) -> started +10t [T 13.45 P 9.33 B 15.61]
t=421 A1 observe() -> ok +23t [T 12.90 P 8.43 B 15.35]
t=434 A1 deposit(target=0,slot=3) -> success +13t [T 12.56 P 10.88 B 15.20]
t=446 A0 observe() -> ok +11t [T 12.30 P 10.45 B 15.08]
t=454 A0 deposit(target=0,slot=0) -> success +8t [T 15.08 P 10.09 B 14.98]
t=497 A0 process(input_slot=2,station=0) -> started +42t [T 14.05 P 8.40 B 14.50]
t=514 A0 observe() -> ok +16t [T 13.66 P 7.77 B 14.33]
t=527 A0 deposit(target=0,slot=0) -> success +13t [T 16.33 P 7.22 B 14.17]
t=539 A1 move_to(target_zone=3) -> pending +11t [T 16.04 P 6.75 B 14.04]
t=561 A0 move_to(target_zone=1) -> pending +21t [T 15.51 P 5.88 B 13.80]
t=572 A1 observe() -> ok +10t [T 15.27 P 5.49 B 13.69]
t=583 A1 gather(resource_node=10) -> started +11t [T 14.98 P 5.01 B 13.55]
t=592 A0 observe() -> ok +8t [T 14.79 P 4.70 B 13.46]
t=599 A0 gather(resource_node=7) -> started +7t [T 14.60 P 4.38 B 13.38]
t=612 A1 observe() -> ok +12t [T 14.31 P 3.91 B 13.24]
t=620 A1 move_to(target_zone=0) -> pending +8t [T 14.10 P 3.56 B 13.14]
t=631 A0 observe() -> ok +10t [T 13.86 P 3.16 B 13.03]
t=642 A0 move_to(target_zone=0) -> pending +11t [T 13.57 P 2.69 B 12.90]
t=663 A1 observe() -> ok +20t [T 13.09 P 1.90 B 12.68]
t=678 A1 process(input_slot=0,station=0) -> started +15t [T 12.70 P 1.27 B 12.50]
t=692 A1 observe() -> ok +13t [T 12.39 P 0.76 B 12.36]
t=705 A1 deposit(target=0,slot=3) -> success +13t [T 12.06 P 3.21 B 12.21]
t=727 A1 process(input_slot=1,station=0) -> started +21t [T 11.53 P 2.35 B 11.96]
t=739 A0 move_to(target_zone=1) -> pending +11t STALE(ended,age=96) [T 11.24 P 1.87 B 11.83]
t=761 A1 observe() -> ok +21t [T 10.74 P 1.05 B 11.60]
t=775 A1 deposit(target=0,slot=0) -> success +14t [T 10.38 P 3.46 B 11.43]
t=786 A0 observe() -> ok +10t [T 10.14 P 3.06 B 11.32]
t=800 A0 gather(resource_node=8) -> started +14t [T 9.78 P 2.47 B 11.16]
t=817 A0 observe() -> ok +16t [T 9.39 P 1.84 B 10.98]
t=825 A0 gather(resource_node=8) -> started +8t [T 9.18 P 1.49 B 10.88]
t=839 A0 observe() -> ok +13t [T 8.86 P 0.98 B 10.74]
t=847 A0 move_to(target_zone=0) -> pending +8t [T 8.65 P 0.62 B 10.64]
t=857 A0 observe() -> ok +9t [T 8.43 P 0.27 B 10.54]
t=877 A0 observe() -> ok +20t [T 7.95 P 0.00 B 10.32]
t=886 A0 process(input_slot=1,station=0) -> started +9t [T 7.71 P 0.00 B 10.21]
t=896 A1 process(input_slot=2,station=0) -> started +9t [T 7.47 P 0.00 B 10.10]
t=908 A0 observe() -> ok +11t [T 7.21 P 0.00 B 9.98]
t=918 A0 deposit(target=0,slot=3) -> success +10t [T 6.94 P 0.00 B 11.85]
t=935 A1 observe() -> ok +16t [T 6.56 P 0.00 B 11.68]
t=954 A1 deposit(target=0,slot=0) -> success +19t [T 6.08 P 2.96 B 11.46]
t=978 A0 process(input_slot=0,station=0) -> started +23t [T 5.50 P 2.02 B 11.19]
t=992 A0 observe() -> ok +13t [T 5.19 P 1.50 B 11.05]
t=1005 A0 deposit(target=0,slot=1) -> success +13t [T 7.86 P 0.95 B 10.89]
t=1016 A0 process(input_slot=2,station=0) -> started +10t [T 7.59 P 0.52 B 10.77]
t=1029 A0 observe() -> ok +12t [T 7.30 P 0.05 B 10.64]
t=1049 A0 deposit(target=0,slot=0) -> success +20t [T 6.80 P 0.00 B 12.41]
t=1064 A1 move_to(target_zone=3) -> pending +14t [T 6.44 P 0.00 B 12.24]
t=1073 A0 move_to(target_zone=1) -> pending +8t [T 6.22 P 0.00 B 12.14]
t=1086 A1 observe() -> ok +12t [T 5.94 P 0.00 B 12.01]
t=1101 A1 gather(resource_node=10) -> started +15t [T 5.55 P 0.00 B 11.83]
t=1110 A0 observe() -> ok +8t [T 5.36 P 0.00 B 11.75]
t=1120 A0 gather(resource_node=7) -> started +10t [T 5.10 P 0.00 B 11.62]
t=1131 A1 observe() -> ok +10t [T 4.86 P 0.00 B 11.51]
t=1139 A1 gather(resource_node=10) -> started +8t [T 4.64 P 0.00 B 11.41]
t=1155 A0 observe() -> ok +15t [T 4.28 P 0.00 B 11.25]
t=1166 A0 move_to(target_zone=0) -> pending +11t [T 3.99 P 0.00 B 11.12]
t=1180 A1 observe() -> ok +13t [T 3.68 P 0.00 B 10.97]
t=1189 A1 move_to(target_zone=0) -> pending +9t [T 3.44 P 0.00 B 10.86]
t=1199 A0 observe() -> ok +9t [T 3.22 P 0.00 B 10.76]
t=1225 A0 process(input_slot=0,station=0) -> started +15t [T 2.58 P 0.00 B 10.47]
t=1242 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=52) [T 2.17 P 0.00 B 10.28]
t=1252 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=26) [T 1.93 P 0.00 B 10.17]
t=1267 A0 deposit(target=0,slot=1) -> success +14t [T 4.57 P 0.00 B 10.00]
t=1280 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=37) [T 4.26 P 0.00 B 9.86]
t=1293 A1 deposit(target=0,slot=2) -> success +12t [T 3.94 P 2.96 B 9.71]
t=1303 A0 move_to(target_zone=1) -> pending +9t [T 3.70 P 2.57 B 9.60]
t=1316 A1 move_to(target_zone=3) -> pending +12t [T 3.39 P 2.06 B 9.46]
t=1326 A0 observe() -> ok +9t [T 3.18 P 1.70 B 9.36]
t=1339 A0 gather(resource_node=7) -> started +13t [T 2.84 P 1.15 B 9.21]
t=1347 A0 gather(resource_node=8) -> started +7t STALE(ended,age=7) [T 2.65 P 0.84 B 9.12]
t=1358 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=41) [T 2.38 P 0.40 B 9.00]
t=1369 A0 gather(resource_node=7) -> started +10t STALE(ended,age=21) [T 2.12 P 0.00 B 8.88]
t=1386 A1 gather(resource_node=10) -> started +16t STALE(ended,age=27) [T 1.71 P 0.00 B 8.69]
t=1397 A0 gather(resource_node=8) -> started +10t STALE(ended,age=27) [T 1.45 P 0.00 B 8.57]
t=1415 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 1.02 P 0.00 B 8.37]
t=1427 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=40) [T 0.73 P 0.00 B 8.24]
t=1439 A0 observe() -> ok +11t [T 0.46 P 0.00 B 8.11]
t=1450 A0 process(input_slot=0,station=0) -> started +11t [T 0.18 P 0.00 B 7.98]
t=1465 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 0.00 P 0.00 B 7.82]
t=1482 A0 process(input_slot=0,station=0) -> started +16t [T 0.00 P 0.00 B 7.63]
t=1491 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=63) [T 0.00 P 0.00 B 7.53]
t=1507 A0 observe() -> ok +15t [T 0.00 P 0.00 B 7.36]
