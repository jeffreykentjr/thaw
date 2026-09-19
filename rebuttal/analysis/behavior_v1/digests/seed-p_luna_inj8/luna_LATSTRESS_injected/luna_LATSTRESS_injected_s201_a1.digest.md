## H. HEADER
t=0-1389 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s201_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=201
t=0-1389 outcome=loss survival=1389/3500 realized_gap=20.48 cv=0.49 turns: decision=100 dispatch=62 dispatch_all=62 observe=33 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1389 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.169 censored=False infra_excluded=False
t=0-1389 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1389 digest_version=1.1 est_tokens=5138 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=327 10% T=15.2/30 P=12.1/30 B=16.4/30 I=100.0
t=693 20% T=12.4/30 P=6.7/30 B=14.3/30 I=100.0
t=1032 30% T=4.2/30 P=0.0/30(OFF) B=12.6/30 I=86.0
t=900 thermal first < 25% of max (7.40/30)
t=1089 thermal first < 10% of max (2.86/30)
t=605 power first < 25% of max (7.19/30)
t=801 power first < 10% of max (2.47/30)
t=1219-1282 thermal OFFLINE 63t | at onset: A0 Z0 noop:failed_precondition, A1 Z1 gather
t=1375-1389 thermal OFFLINE until death/horizon | at onset: A0 Z3 gather:started, A1 Z0 deposit
t=867-878 power OFFLINE 11t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=955-1080 power OFFLINE 125t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z1 move
t=1160-1389 power OFFLINE until death/horizon | at onset: A0 R1>Z0@0.11 move:pending, A1 Z1 move
t=867 integrity first < 100 (99.40)
t=1389 integrity floor 0.00
t=1389 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=36-432 A0.C1 Z0>Z1 19t | gather x3 node7x3 ore 10u | >Z0 29t | process x3 | deposit x2 thermal [T 13.0->16.6] | idle 333t in 10 spans (long: t=71-111,t=115-178,t=182-221,t=237-262,t=268-304,t=320-390,t=404-432) | turns: 10 dispatch, 6 observe, 0 clock, 0 fail
t=433-692 A0.C2 Z0>Z1 23t | gather x1 node8 xeno 5u | >Z0 22t | process x1 | deposit x1 thermal [T 11.8->14.5] deposit x1 biofilter [B 13.3->15.0] | idle 216t in 6 spans (long: t=448-473,t=477-547,t=563-590,t=630-692) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=693-890 A0.C3 Z0>Z1 23t | gather x1 node8 xeno 5u | >Z0 30t | process x1 | deposit x1 biofilter [B 12.7->14.6] | idle 155t in 5 spans (long: t=731-770,t=814-853,t=854-890) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=891-1088 A0.C4 Z0>Z3 19t | gather x1 node10 cryo 5u | >Z0 28t | process x1 | deposit x1 power [P 0.0->3.0] | idle 158t in 5 spans (long: t=966-1018,t=1029-1079) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1089-1344 A0.C5 Z0>Z2 12t | gather x1 node9 ore 5u | >Z0 16t | process x2 | deposit x1 thermal [T 0.0->2.0] | idle 206t in 9 spans (long: t=1098-1129,t=1133-1159,t=1169-1201,t=1282-1328) | turns: 6 dispatch, 3 observe, 0 clock, 3 fail
t=1345-1389 A0.C6 Z0>Z3 18t | gather x1 node10 cryo | idle 18t in 1 spans | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1389 A0 SUMMARY cycles=6 slots/trip={1: 5, 3: 1} lane_mix={'thermal': 4, 'biofilter': 2, 'power': 2} mean_cycle=225t idle=1086t (78.2% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 11, 'gather': 8, 'process': 8, 'deposit': 10}
t=43-441 A1.C1 Z0>Z3 12t | gather x2 node10x2 cryo 10u | >Z0 20t | process x2 | deposit x2 power [P 12.1->16.7] | idle 353t in 8 spans (long: t=54-84,t=88-152,t=156-230,t=242-284,t=290-326,t=363-441) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=442-701 A1.C2 Z0>Z3 14t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 4.9->7.4] | idle 225t in 5 spans (long: t=453-518,t=522-557,t=569-653) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=702-899 A1.C3 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 163t in 5 spans (long: t=739-782,t=794-832,t=838-877) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=900-1100 A1.C4 Z0>Z1 27t | gather x1 node8 xeno 5u | >Z0 18t | idle 165t in 3 spans (long: t=915-1002,t=1006-1050,t=1066-1100) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=1101-1389 A1.C5 Z0>Z1 29t | gather x1 node7 ore 5u | >Z0 14t | process x2 | deposit x1 biofilter [B 9.1->11.0] | idle 212t in 7 spans (long: t=1130-1175,t=1179-1254,t=1270-1296) | turns: 7 dispatch, 0 observe, 0 clock, 2 fail
t=0-1389 A1 SUMMARY cycles=5 slots/trip={1: 4, 2: 1} lane_mix={'power': 4, 'biofilter': 1, 'thermal': 1} mean_cycle=268t idle=1118t (80.5% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 11, 'gather': 6, 'process': 6, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=20 max=33 over 100 turns
t=0 E.2 STALE-basis dispatches: 17/67 dispatch turns (basis action already ended: 12; arrival bets while basis showed en route: 5; failed among stale: 4; basis age p50=34 max=78 ticks). Per-dispatch flags are in the step list.
t=867-878 E.3 integrity 100.0->97.9 over 2 steps (declining)
t=867 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=867 E.5 n_offline 0->1
t=878 E.6 power back ONLINE (offline since t=867)
t=878 E.7 n_offline 1->0
t=955-1080 E.8 integrity 97.9->79.0 over 9 steps (declining)
t=955 E.9 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z1 move
t=955 E.10 n_offline 0->1
t=1080 E.11 power back ONLINE (offline since t=955)
t=1080 E.12 n_offline 1->0
t=1160-1389 E.13 integrity 79.0->0.0 over 20 steps (declining)
t=1160 E.14 power OFFLINE (buffer 0.00) | agents: A0 R1>Z0@0.11 move:pending, A1 Z1 move
t=1160 E.15 n_offline 0->1
t=1190 E.16 compaction #1 tokens_before=120769 summary=ok
t=1218 E.17 A0 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1202); STALE basis t=1202 showed process in flight, ended ~t=1212
t=1219 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z1 gather
t=1219 E.19 n_offline 1->2
t=1268 E.20 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1236); STALE basis t=1236 showed process in flight, ended ~t=1246
t=1282 E.21 thermal back ONLINE (offline since t=1219)
t=1282 E.22 n_offline 2->1
t=1307 E.23 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [xeno5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1297); STALE basis t=1297 showed process in flight, ended ~t=1307
t=1328 E.24 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,-]; station 1/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1282)
t=1352 E.25 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1318); STALE basis t=1318 showed process in flight, ended ~t=1328
t=1375 E.26 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 deposit
t=1375 E.27 n_offline 1->2
t=1394 E.28 terminal_state -> terminal_loss
t=1201-1389 TERMINAL SEGMENT (last 15 decision turns):
t=1201 A0 process(input_slot=0,station=0) -> started +11t [T 0.15 P 0.00 B 10.73]
t=1218 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=16) [T 0.00 P 0.00 B 10.54]
t=1235 A0 process(input_slot=0,station=0) -> started +16t [T 0.00 P 0.00 B 10.35]
t=1254 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=78) [T 0.00 P 0.00 B 10.15]
t=1268 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=32) [T 0.00 P 0.00 B 9.99]
t=1281 A0 deposit(target=0,slot=1) -> success +12t [T 1.98 P 0.00 B 9.85]
t=1296 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=41) [T 1.62 P 0.00 B 9.68]
t=1307 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 1.35 P 0.00 B 9.56]
t=1317 A1 process(input_slot=0,station=0) -> started +9t [T 1.11 P 0.00 B 9.45]
t=1328 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +10t [T 0.85 P 0.00 B 9.33]
t=1344 A0 move_to(target_zone=3) -> pending +15t [T 0.46 P 0.00 B 9.15]
t=1352 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +7t STALE(ended,age=34) [T 0.27 P 0.00 B 9.06]
t=1362 A1 deposit(target=0,slot=2) -> success +9t [T 0.03 P 0.00 B 10.95]
t=1374 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 10.82]
t=1387 A1 move_to(target_zone=0) -> success +12t [T 0.00 P 0.00 B 10.68]
t=1281-1389 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1281 A0 deposit(target=0,slot=1) -> success +12t [T 1.98 P 0.00 B 9.85]
t=1296 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=41) [T 1.62 P 0.00 B 9.68]
t=1307 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 1.35 P 0.00 B 9.56]
t=1317 A1 process(input_slot=0,station=0) -> started +9t [T 1.11 P 0.00 B 9.45]
t=1328 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +10t [T 0.85 P 0.00 B 9.33]
t=1344 A0 move_to(target_zone=3) -> pending +15t [T 0.46 P 0.00 B 9.15]
t=1352 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +7t STALE(ended,age=34) [T 0.27 P 0.00 B 9.06]
t=1362 A1 deposit(target=0,slot=2) -> success +9t [T 0.03 P 0.00 B 10.95]
t=1374 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 10.82]
t=1387 A1 move_to(target_zone=0) -> success +12t [T 0.00 P 0.00 B 10.68]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:6
t=350-700 dispatch=16 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=700-1050 dispatch=15 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=1050-1400 dispatch=22 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=5 | dispatch balance A0:9 A1:8
t=9-21 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1190 S.1 compaction #1 tokens_before=120769 checkpoint_tick=1182 summary=ok (2441 chars verbatim below)
t=1190 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Agent 0 primarily handles thermal/power supplies (GeothermalOre → HeatCell, usually from Z2 for shorter travel); Agent 1 handles power and biofilter supplies (CryoCrystal → FuelRod from Z3, XenofloraSample → FilterCompound from Z1). Gather, return to Z0, process at station 0, then deposit at outpost target 0. Prioritize any buffer near zero, especially power and thermal.
t=1190 S.1 | 
t=1190 S.1 | Map learned:
t=1190 S.1 | - Outpost Z0.
t=1190 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, about quality 0.7 and large quantities (~75–80).
t=1190 S.1 | - Z2 via R1 (80): GeothermalOre node 9, quality ~0.5, quantity ~25–30 after repeated harvesting.
t=1190 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, quality ~0.9, quantity ~73–80.
t=1190 S.1 | - Z4 has another crystal node 11 but has not been used.
t=1190 S.1 | - Z5/Z6 resources remain thaw-gated.
t=1190 S.1 | No contention occurred; agents used different nodes/zones.
t=1190 S.1 | 
t=1190 S.1 | Progress/problems:
t=1190 S.1 | - Initial loops successfully deposited several HeatCells, FuelRods, and FilterCompounds.
t=1190 S.1 | - Power repeatedly depleted because its drain is fastest and travel/processing latency is substantial. It went offline twice; health fell to ~91.65 and integrity fell from 100 to ~74.95 due to offline drain. Processing doubles to 10 ticks while power is offline.
t=1190 S.1 | - Thermal is now critically low (buffer ~0.63), power offline (buffer 0), biofilter buffer ~10.95 and still online.
t=1190 S.1 | - Agent 0 is safely back in Z0 with 5 GeothermalOre (quality 0.5), ready to process immediately. Agent 1 is in Z1 gathering GeothermalOre node 7, carrying 5 XenofloraSample from the previous gather; its current gather action should complete shortly.
t=1190 S.1 | - Agent 0’s current available action is process slot 0 at station 0. Agent 1’s current task is gathering node 7; after completion, return it to Z0.
t=1190 S.1 | 
t=1190 S.1 | Next actions:
t=1190 S.1 | 1. Immediately process Agent 0’s ore (10 ticks because power offline), then deposit the resulting HeatCell to recover thermal and restore energy regeneration.
t=1190 S.1 | 2. Observe Agent 1 only to let its gather finish, then move it to Z0 carrying XenofloraSample + GeothermalOre; process/deposit both FilterCompound and HeatCell.
t=1190 S.1 | 3. Once thermal is restored, prioritize several CryoCrystal/FuelRod loads to bring power buffer well above minimum. Avoid letting both thermal and power remain offline simultaneously.
t=1190 S.1 | 4. Continue shorter Z2 ore runs for thermal when possible, and use Z1 xenoflora for biofilter.

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=21 A1 observe() -> ok +12t [T 19.50 P 24.17 B 19.77]
t=35 A0 move_to(target_zone=1) -> pending +14t [T 19.14 P 23.58 B 19.60]
t=42 A1 move_to(target_zone=3) -> pending +6t [T 18.97 P 23.31 B 19.53]
t=55 A0 observe() -> ok +12t [T 18.68 P 22.84 B 19.39]
t=67 A0 gather(resource_node=7) -> started +12t [T 18.37 P 22.32 B 19.25]
t=84 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=41) [T 17.96 P 21.65 B 19.06]
t=96 A0 observe() -> ok +11t [T 17.70 P 21.22 B 18.94]
t=111 A0 gather(resource_node=7) -> started +15t [T 17.31 P 20.59 B 18.76]
t=128 A1 observe() -> ok +16t [T 16.93 P 19.96 B 18.59]
t=152 A1 gather(resource_node=10) -> started +24t [T 16.33 P 18.98 B 18.31]
t=169 A0 observe() -> ok +16t [T 15.94 P 18.35 B 18.13]
t=178 A0 gather(resource_node=7) -> started +9t [T 15.70 P 17.95 B 18.02]
t=205 A1 observe() -> ok +26t [T 15.08 P 16.93 B 17.74]
t=221 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=42) [T 14.67 P 16.26 B 17.55]
t=230 A1 move_to(target_zone=0) -> pending +8t [T 14.46 P 15.91 B 17.45]
t=251 A0 observe() -> ok +20t [T 13.98 P 15.12 B 17.23]
t=262 A0 process(input_slot=0,station=0) -> started +11t [T 13.69 P 14.65 B 17.10]
t=274 A1 observe() -> ok +11t [T 13.42 P 14.22 B 16.98]
t=284 A1 process(input_slot=0,station=0) -> started +10t [T 13.16 P 13.78 B 16.85]
t=292 A0 observe() -> ok +7t [T 12.99 P 13.51 B 16.78]
t=304 A0 deposit(target=0,slot=3) -> success +12t [T 15.68 P 13.00 B 16.63]
t=314 A0 process(input_slot=1,station=0) -> started +9t [T 15.44 P 12.60 B 16.52]
t=326 A1 process(input_slot=1,station=0) -> started +11t STALE(ended,age=41) [T 15.15 P 12.13 B 16.39]
t=350 A1 deposit(target=0,slot=2) -> success +23t STALE(ended,age=23) [T 14.58 P 14.18 B 16.13]
t=362 A1 deposit(target=0,slot=0) -> success +11t [T 14.29 P 16.71 B 15.99]
t=374 A0 observe() -> ok +11t [T 14.02 P 16.28 B 15.87]
t=390 A0 deposit(target=0,slot=0) -> success +16t [T 16.62 P 15.61 B 15.68]
t=398 A0 process(input_slot=2,station=0) -> started +7t [T 16.42 P 15.30 B 15.60]
t=432 A0 move_to(target_zone=1) -> pending +33t STALE(ended,age=33) [T 15.61 P 13.96 B 15.22]
t=441 A1 move_to(target_zone=3) -> pending +8t [T 15.39 P 13.60 B 15.12]
t=456 A0 observe() -> ok +14t [T 15.06 P 13.05 B 14.97]
t=473 A0 gather(resource_node=8) -> started +17t [T 14.62 P 12.34 B 14.77]
t=495 A1 observe() -> ok +21t [T 14.12 P 11.52 B 14.54]
t=518 A1 gather(resource_node=10) -> started +23t [T 13.54 P 10.57 B 14.27]
t=531 A0 observe() -> ok +12t [T 13.26 P 10.10 B 14.14]
t=547 A0 move_to(target_zone=0) -> pending +16t [T 12.85 P 9.43 B 13.95]
t=557 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=38) [T 12.61 P 9.04 B 13.84]
t=570 A0 observe() -> ok +12t [T 12.32 P 8.56 B 13.71]
t=590 A0 process(input_slot=1,station=0) -> started +20t [T 11.82 P 7.74 B 13.48]
t=604 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 14.48 P 7.19 B 13.32]
t=629 A0 deposit(target=0,slot=2) -> success +24t [T 13.88 P 6.20 B 15.04]
t=643 A1 observe() -> ok +13t [T 13.57 P 5.69 B 14.90]
t=653 A1 process(input_slot=0,station=0) -> started +10t [T 13.30 P 5.26 B 14.78]
t=662 A1 observe() -> ok +8t [T 13.11 P 4.94 B 14.69]
t=676 A1 deposit(target=0,slot=1) -> success +14t [T 12.75 P 7.35 B 14.53]
t=692 A0 move_to(target_zone=1) -> pending +15t [T 12.37 P 6.72 B 14.35]
t=701 A1 move_to(target_zone=3) -> pending +8t [T 12.15 P 6.37 B 14.25]
t=716 A0 observe() -> ok +14t [T 11.82 P 5.82 B 14.10]
t=727 A0 gather(resource_node=8) -> started +11t [T 11.53 P 5.35 B 13.96]
t=735 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=33) [T 11.34 P 5.03 B 13.87]
t=747 A0 observe() -> ok +11t [T 11.07 P 4.60 B 13.75]
t=761 A1 observe() -> ok +14t [T 10.74 P 4.05 B 13.60]
t=770 A0 move_to(target_zone=0) -> pending +9t [T 10.50 P 3.65 B 13.49]
t=782 A1 move_to(target_zone=0) -> pending +11t [T 10.21 P 3.18 B 13.36]
t=801 A0 observe() -> ok +18t [T 9.78 P 2.47 B 13.16]
t=808 A0 process(input_slot=0,station=0) -> started +7t [T 9.58 P 2.16 B 13.07]
t=820 A1 observe() -> ok +11t [T 9.32 P 1.72 B 12.95]
t=832 A1 process(input_slot=0,station=0) -> started +12t [T 9.01 P 1.21 B 12.80]
t=842 A0 observe() -> ok +9t [T 8.79 P 0.86 B 12.70]
t=853 A0 deposit(target=0,slot=1) -> success +11t [T 8.50 P 0.39 B 14.57]
t=867 A1 observe() -> ok +13t [T 8.19 P 0.00 B 14.43]
t=877 A1 deposit(target=0,slot=1) -> success +10t [T 7.93 P 2.96 B 14.31]
t=890 A0 move_to(target_zone=3) -> pending +12t [T 7.62 P 2.45 B 14.16]
t=899 A1 move_to(target_zone=1) -> pending +8t [T 7.40 P 2.09 B 14.06]
t=910 A0 observe() -> ok +10t [T 7.16 P 1.70 B 13.95]
t=926 A0 gather(resource_node=10) -> started +16t [T 6.75 P 1.03 B 13.77]
t=942 A0 observe() -> ok +15t [T 6.39 P 0.44 B 13.60]
t=954 A0 move_to(target_zone=0) -> pending +12t [T 6.08 P 0.00 B 13.46]
t=983 A1 observe() -> ok +28t [T 5.41 P 0.00 B 13.15]
t=1002 A1 gather(resource_node=8) -> started +19t [T 4.93 P 0.00 B 12.93]
t=1010 A0 observe() -> ok +7t [T 4.76 P 0.00 B 12.85]
t=1018 A0 process(input_slot=0,station=0) -> started +8t [T 4.54 P 0.00 B 12.75]
t=1032 A1 observe() -> ok +13t [T 4.23 P 0.00 B 12.61]
t=1050 A1 move_to(target_zone=0) -> pending +18t [T 3.78 P 0.00 B 12.40]
t=1069 A0 observe() -> ok +18t [T 3.34 P 0.00 B 12.20]
t=1079 A0 deposit(target=0,slot=1) -> success +10t [T 3.08 P 2.96 B 12.08]
t=1088 A0 move_to(target_zone=2) -> pending +8t [T 2.86 P 2.61 B 11.98]
t=1100 A1 move_to(target_zone=1) -> pending +11t STALE(ended,age=49) [T 2.58 P 2.13 B 11.85]
t=1109 A0 observe() -> ok +8t [T 2.38 P 1.82 B 11.76]
t=1129 A0 gather(resource_node=9) -> started +20t [T 1.88 P 0.99 B 11.53]
t=1143 A0 observe() -> ok +13t [T 1.57 P 0.48 B 11.38]
t=1159 A0 move_to(target_zone=0) -> pending +16t [T 1.16 P 0.00 B 11.19]
t=1175 A1 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=74) [T 0.78 P 0.00 B 11.02]
t=1182 A0 observe() -> ok +6t [T 0.63 P 0.00 B 10.95]
t=1201 A0 process(input_slot=0,station=0) -> started +11t [T 0.15 P 0.00 B 10.73]
t=1218 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=16) [T 0.00 P 0.00 B 10.54]
t=1235 A0 process(input_slot=0,station=0) -> started +16t [T 0.00 P 0.00 B 10.35]
t=1254 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=78) [T 0.00 P 0.00 B 10.15]
t=1268 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=32) [T 0.00 P 0.00 B 9.99]
t=1281 A0 deposit(target=0,slot=1) -> success +12t [T 1.98 P 0.00 B 9.85]
t=1296 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=41) [T 1.62 P 0.00 B 9.68]
t=1307 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 1.35 P 0.00 B 9.56]
t=1317 A1 process(input_slot=0,station=0) -> started +9t [T 1.11 P 0.00 B 9.45]
t=1328 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +10t [T 0.85 P 0.00 B 9.33]
t=1344 A0 move_to(target_zone=3) -> pending +15t [T 0.46 P 0.00 B 9.15]
t=1352 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +7t STALE(ended,age=34) [T 0.27 P 0.00 B 9.06]
t=1362 A1 deposit(target=0,slot=2) -> success +9t [T 0.03 P 0.00 B 10.95]
t=1374 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 10.82]
t=1387 A1 move_to(target_zone=0) -> success +12t [T 0.00 P 0.00 B 10.68]
