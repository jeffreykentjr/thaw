## H. HEADER
t=0-1579 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s224_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=224
t=0-1579 outcome=loss survival=1579/3500 realized_gap=20.28 cv=0.56 turns: decision=110 dispatch=70 dispatch_all=70 observe=34 clock=0 get_rules=0 no_tool=0 fail=6
t=0-1579 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=16/16/16/16 cost_usd=0.182 censored=False infra_excluded=False
t=0-1579 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1579 digest_version=1.1 est_tokens=5134 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=342 10% T=11.8/30 P=17.5/30 B=18.2/30 I=100.0
t=700 20% T=12.2/30 P=6.4/30 B=18.3/30 I=100.0
t=1033 30% T=4.2/30 P=2.9/30 B=14.6/30 I=97.9
t=1400 40% T=3.4/30 P=1.0/30 B=10.5/30 I=23.0
t=523 thermal first < 25% of max (7.45/30)
t=1084 thermal first < 10% of max (2.98/30)
t=686 power first < 25% of max (7.00/30)
t=791 power first < 10% of max (2.87/30)
t=1241-1294 thermal OFFLINE 53t | at onset: A0 Z0 noop, A1 Z0 process:pending
t=1114-1350 power OFFLINE 236t | at onset: A0 Z0 noop, A1 Z1 gather:started
t=1439-1579 power OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 deposit:success
t=872 integrity first < 100 (98.80)
t=1579 integrity floor 0.00
t=1579 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=33-685 A0.C1 Z0>Z3 17t | gather x3 node10x3 cryo 10u | >Z0 10t | process x3 | deposit x3 power [P 16.2->18.4] | idle 596t in 11 spans (long: t=61-103,t=107-134,t=197-248,t=266-302,t=303-329,t=335-395,t=396-685) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=686-1452 A0.C2 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 (1 stalls) | deposit x2 power [P 0.2->3.8] | idle 719t in 10 spans (long: t=697-722,t=726-759,t=763-790,t=831-871,t=872-927,t=933-1009,t=1010-1057,t=1058-1254,t=1255-1452) | turns: 9 dispatch, 7 observe, 0 clock, 1 fail
t=1453-1579 A0.C3 Z0>Z3 12t | gather x3 node10x3 cryo 10u | >Z0 18t | process x1 | idle 65t in 5 spans | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-1579 A0 SUMMARY cycles=3 slots/trip={2: 1, 3: 2} lane_mix={'power': 8} mean_cycle=515t idle=1380t (87.4% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 7, 'gather': 8, 'process': 7, 'deposit': 5}
t=41-407 A1.C1 Z0>Z1 17t | gather x3 node8x3 xeno 10u | >Z0 25t | process x2 | deposit x2 biofilter [B 17.0->20.1] | idle 309t in 9 spans (long: t=71-115,t=182-212,t=218-278,t=279-317,t=323-354,t=355-407) | turns: 9 dispatch, 3 observe, 0 clock, 0 fail
t=408-699 A1.C2 Z0>Z1 21t | gather x3 node7x3 ore 20u | >Z0 22t | process x4 (1 stalls) | deposit x3 thermal [T 6.8->13.7] deposit x1 biofilter [B 16.7->18.6] | idle 218t in 15 spans (long: t=608-635,t=672-699) | turns: 13 dispatch, 6 observe, 0 clock, 2 fail
t=700-1032 A1.C3 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 0.2->3.0] | idle 294t in 6 spans (long: t=711-745,t=775-802,t=814-898,t=904-953,t=954-1032) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=1033-1464 A1.C4 Z0>Z1 25t | gather x3 node7x3 ore 15u | >Z0 15t | process x4 | deposit x3 thermal [T 0.0->5.5] deposit x1 power [P 0.0->3.0] | idle 347t in 16 spans (long: t=1048-1099,t=1197-1293,t=1439-1464) | turns: 13 dispatch, 4 observe, 0 clock, 3 fail
t=1465-1579 A1.C5 Z0>Z1 23t | gather x2 node7x2 ore | idle 55t in 2 spans (long: t=1480-1510,t=1514-1539) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1579 A1 SUMMARY cycles=5 slots/trip={2: 2, 3: 3} lane_mix={'biofilter': 3, 'thermal': 8, 'power': 2} mean_cycle=307t idle=1223t (77.5% of survival; threshold 3t of loop 50t) turns={'observe': 19, 'move_to': 9, 'gather': 14, 'process': 12, 'deposit': 14}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=21 max=36 over 110 turns
t=0 E.2 STALE-basis dispatches: 27/76 dispatch turns (basis action already ended: 23; arrival bets while basis showed en route: 4; failed among stale: 4; basis age p50=23 max=47 ticks). Per-dispatch flags are in the step list.
t=477 E.3 A1 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=467); STALE basis t=467 showed gather in flight, ended ~t=470
t=574 E.4 A1 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,xeno5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=562)
t=872 E.5 integrity 100.0->98.8 over 1 steps (declining)
t=954 E.6 integrity 98.8->97.9 over 1 steps (declining)
t=1057 E.7 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1010)
t=1114-1350 E.8 integrity 97.9->23.0 over 14 steps (declining)
t=1114 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z1 gather:started
t=1114 E.10 n_offline 0->1
t=1241 E.11 compaction #1 tokens_before=121395 summary=ok
t=1241 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z0 process:pending
t=1255 E.13 n_offline 1->2
t=1294 E.14 thermal back ONLINE (offline since t=1241)
t=1294 E.15 n_offline 2->1
t=1338 E.16 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1313); STALE basis t=1313 showed process in flight, ended ~t=1323
t=1350 E.17 power back ONLINE (offline since t=1114)
t=1350 E.18 n_offline 1->0
t=1381 E.19 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1362); STALE basis t=1362 showed process in flight, ended ~t=1367
t=1424 E.20 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1400); STALE basis t=1400 showed process in flight, ended ~t=1405
t=1439-1579 E.21 integrity 23.0->0.0 over 12 steps (declining)
t=1439 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=1439 E.23 n_offline 0->1
t=1582 E.24 terminal_state -> terminal_loss
t=1391-1579 TERMINAL SEGMENT (last 15 decision turns):
t=1391 A1 deposit(target=0,slot=0) -> success +9t [T 3.62 P 1.31 B 10.63]
t=1399 A1 process(input_slot=3,station=0) -> started +7t [T 3.43 P 0.99 B 10.54]
t=1414 A0 observe() -> ok +14t [T 3.10 P 0.44 B 10.39]
t=1424 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +10t STALE(ended,age=24) [T 2.83 P 0.01 B 10.27]
t=1438 A1 deposit(target=0,slot=0) -> success +13t [T 5.50 P 0.00 B 10.11]
t=1452 A0 move_to(target_zone=3) -> pending +13t [T 5.16 P 0.00 B 9.96]
t=1464 A1 move_to(target_zone=1) -> pending +11t [T 4.87 P 0.00 B 9.83]
t=1476 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 4.58 P 0.00 B 9.69]
t=1487 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 4.32 P 0.00 B 9.57]
t=1497 A0 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 4.08 P 0.00 B 9.46]
t=1510 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=45) [T 3.77 P 0.00 B 9.32]
t=1521 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 3.50 P 0.00 B 9.20]
t=1539 A1 gather(resource_node=7) -> started +17t STALE(ended,age=28) [T 3.07 P 0.00 B 9.00]
t=1553 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=31) [T 2.74 P 0.00 B 8.84]
t=1565 A1 observe() -> ok +11t [T 2.47 P 0.00 B 8.72]
t=1438-1579 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1438 A1 deposit(target=0,slot=0) -> success +13t [T 5.50 P 0.00 B 10.11]
t=1452 A0 move_to(target_zone=3) -> pending +13t [T 5.16 P 0.00 B 9.96]
t=1464 A1 move_to(target_zone=1) -> pending +11t [T 4.87 P 0.00 B 9.83]
t=1476 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 4.58 P 0.00 B 9.69]
t=1487 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 4.32 P 0.00 B 9.57]
t=1497 A0 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 4.08 P 0.00 B 9.46]
t=1510 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=45) [T 3.77 P 0.00 B 9.32]
t=1521 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 3.50 P 0.00 B 9.20]
t=1539 A1 gather(resource_node=7) -> started +17t STALE(ended,age=28) [T 3.07 P 0.00 B 9.00]
t=1553 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=31) [T 2.74 P 0.00 B 8.84]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:8
t=350-700 dispatch=19 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:2 A1:15
t=700-1050 dispatch=13 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=1050-1400 dispatch=15 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:1 A1:11
t=1400-1750 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:4
t=14-22 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1241 S.1 compaction #1 tokens_before=121395 checkpoint_tick=1202 summary=ok (2235 chars verbatim below)
t=1241 S.1 | Plan: maintain all three subsystem buffers by alternating parallel resource runs, prioritizing the shortest runway. Use Z3 CryoCrystal for Power/FuelRod, Z1 GeothermalOre for Thermal/HeatCell, and Z1 Xenoflora for Biofilter/FilterCompound. Return with several inventory slots filled, process at station 0, and deposit immediately.
t=1241 S.1 | 
t=1241 S.1 | Map learned:
t=1241 S.1 | - Outpost Z0.
t=1241 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, Xenoflora node 8, both always accessible, ~60–80 units remaining and regenerating.
t=1241 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, ~65–70 units remaining and regenerating.
t=1241 S.1 | - Z2 has Geothermal node 9; Z4 has Cryo node 11; Z5/Z6 resources are thaw-gated and currently inaccessible.
t=1241 S.1 | - No leviathans encountered. Nodes are not meaningfully contested when agents use the same node, but gathering noise rises temporarily.
t=1241 S.1 | 
t=1241 S.1 | Roles/current state:
t=1241 S.1 | - Agent 0 has been the CryoCrystal runner. It returned from Z3 with two CryoCrystal stacks and is currently idle at Z0; its last process action is complete/pending resolution. Inventory currently empty according to latest known state.
t=1241 S.1 | - Agent 1 is the Geothermal runner, currently at Z0 processing a full load: slots 0, 2, and 3 GeothermalOre, slot 1 CryoCrystal. It started processing slot 0, but because Power is offline, processing takes 10 ticks; latest observation at tick 1202 says 2 ticks remain.
t=1241 S.1 | 
t=1241 S.1 | Problems:
t=1241 S.1 | - Power buffer depleted first and went offline around tick 1100; integrity fell from 100 to ~83 due to one offline subsystem and power health is ~94.45.
t=1241 S.1 | - Thermal is nearly offline too: buffer ~0.15 at tick 1202, though still operational. Biofilter remains healthy (~12.7 buffer).
t=1241 S.1 | - Processing while Power offline is doubled in duration, and thermal offline would throttle regeneration, so emergency recovery is critical.
t=1241 S.1 | - Earlier attempted process on an already-processed/empty slot failed but caused no major issue.
t=1241 S.1 | 
t=1241 S.1 | Next:
t=1241 S.1 | Allow Agent 1’s current process to finish, then deposit the resulting HeatCell immediately to restore Thermal before it goes offline. Process/deposit additional Geothermal slots, then process the CryoCrystal for FuelRod and deposit to restore Power. Use Agent 0 to process any available CryoCrystal, and keep both at Z0 until buffers recover.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=22 A1 observe() -> ok +8t [T 19.47 P 24.13 B 19.76]
t=32 A0 move_to(target_zone=3) -> pending +10t [T 19.21 P 23.70 B 19.64]
t=40 A1 move_to(target_zone=1) -> pending +7t [T 19.02 P 23.39 B 19.55]
t=50 A0 observe() -> ok +9t [T 18.80 P 23.03 B 19.45]
t=57 A0 gather(resource_node=10) -> started +7t [T 18.61 P 22.72 B 19.36]
t=67 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=26) [T 18.37 P 22.32 B 19.25]
t=90 A0 observe() -> ok +22t [T 17.84 P 21.46 B 19.01]
t=103 A0 gather(resource_node=10) -> started +13t [T 17.50 P 20.91 B 18.85]
t=115 A1 gather(resource_node=8) -> started +11t STALE(ended,age=47) [T 17.22 P 20.43 B 18.72]
t=125 A0 observe() -> ok +9t [T 17.00 P 20.08 B 18.62]
t=134 A0 gather(resource_node=10) -> started +9t [T 16.76 P 19.69 B 18.51]
t=142 A1 gather(resource_node=8) -> started +7t STALE(ended,age=26) [T 16.57 P 19.37 B 18.42]
t=156 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=21) [T 16.23 P 18.82 B 18.27]
t=166 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=23) [T 15.99 P 18.43 B 18.16]
t=179 A0 observe() -> ok +12t [T 15.70 P 17.95 B 18.02]
t=191 A0 process(input_slot=0,station=0) -> started +12t [T 15.39 P 17.44 B 17.88]
t=202 A1 observe() -> ok +10t [T 15.15 P 17.05 B 17.77]
t=212 A1 process(input_slot=0,station=0) -> started +10t [T 14.89 P 16.62 B 17.65]
t=223 A0 observe() -> ok +10t [T 14.65 P 16.22 B 17.54]
t=248 A0 deposit(target=0,slot=3) -> success +25t [T 14.02 P 18.20 B 17.25]
t=260 A0 process(input_slot=1,station=0) -> started +11t [T 13.74 P 17.73 B 17.12]
t=270 A1 observe() -> ok +9t [T 13.52 P 17.37 B 17.02]
t=278 A1 deposit(target=0,slot=3) -> success +8t [T 13.30 P 17.02 B 18.92]
t=290 A0 observe() -> ok +11t [T 13.04 P 16.59 B 18.80]
t=302 A0 deposit(target=0,slot=0) -> success +12t [T 12.73 P 19.07 B 18.65]
t=317 A1 process(input_slot=1,station=0) -> started +14t [T 12.37 P 18.48 B 18.49]
t=329 A0 process(input_slot=2,station=0) -> started +11t [T 12.08 P 18.01 B 18.36]
t=342 A1 observe() -> ok +12t [T 11.79 P 17.54 B 18.22]
t=354 A1 deposit(target=0,slot=0) -> success +12t [T 11.48 P 17.03 B 20.08]
t=383 A0 observe() -> ok +28t [T 10.81 P 15.93 B 19.77]
t=395 A0 deposit(target=0,slot=0) -> success +12t [T 10.50 P 18.41 B 19.63]
t=407 A1 move_to(target_zone=1) -> pending +11t [T 10.21 P 17.94 B 19.50]
t=419 A1 observe() -> ok +11t [T 9.94 P 17.51 B 19.37]
t=429 A1 observe() -> ok +10t [T 9.70 P 17.11 B 19.26]
t=440 A1 gather(resource_node=7) -> started +11t [T 9.42 P 16.64 B 19.13]
t=454 A1 gather(resource_node=7) -> started +13t STALE(ended,age=13) [T 9.08 P 16.09 B 18.98]
t=466 A1 gather(resource_node=7) -> started +11t STALE(ended,age=11) [T 8.79 P 15.62 B 18.84]
t=477 A1 gather(resource_node=7) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 8.53 P 15.19 B 18.72]
t=500 A1 move_to(target_zone=0) -> pending +22t [T 7.98 P 14.28 B 18.47]
t=512 A1 observe() -> ok +11t [T 7.71 P 13.85 B 18.35]
t=523 A1 observe() -> ok +11t [T 7.45 P 13.41 B 18.23]
t=537 A1 process(input_slot=0,station=0) -> started +14t [T 7.09 P 12.82 B 18.06]
t=549 A1 process(input_slot=1,station=0) -> started +11t STALE(ended,age=11) [T 6.80 P 12.35 B 17.93]
t=561 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 9.51 P 11.88 B 17.80]
t=574 A1 process(input_slot=1,station=0) -> failed_precondition valid=false +12t [T 9.20 P 11.37 B 17.65]
t=586 A1 deposit(target=0,slot=1) -> success +11t [T 11.91 P 10.90 B 17.52]
t=602 A1 process(input_slot=3,station=0) -> started +15t [T 11.53 P 10.27 B 17.34]
t=624 A1 observe() -> ok +21t [T 11.02 P 9.44 B 17.11]
t=635 A1 deposit(target=0,slot=0) -> success +11t [T 13.74 P 8.97 B 16.98]
t=648 A1 process(input_slot=2,station=0) -> started +12t [T 13.42 P 8.46 B 16.84]
t=661 A1 observe() -> ok +12t [T 13.14 P 7.98 B 16.70]
t=671 A1 deposit(target=0,slot=0) -> success +10t [T 12.87 P 7.55 B 18.58]
t=685 A0 move_to(target_zone=3) -> pending +13t [T 12.54 P 7.00 B 18.43]
t=699 A1 move_to(target_zone=3) -> pending +13t [T 12.20 P 6.45 B 18.27]
t=711 A0 observe() -> ok +11t [T 11.94 P 6.02 B 18.15]
t=722 A0 gather(resource_node=10) -> started +11t [T 11.65 P 5.54 B 18.02]
t=735 A1 observe() -> ok +12t [T 11.36 P 5.07 B 17.89]
t=745 A1 gather(resource_node=10) -> started +10t [T 11.10 P 4.64 B 17.76]
t=759 A0 gather(resource_node=10) -> started +13t STALE(ended,age=36) [T 10.76 P 4.09 B 17.61]
t=771 A1 gather(resource_node=10) -> started +11t STALE(ended,age=25) [T 10.47 P 3.61 B 17.48]
t=790 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=30) [T 10.02 P 2.87 B 17.27]
t=802 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=30) [T 9.73 P 2.39 B 17.14]
t=813 A0 observe() -> ok +10t [T 9.49 P 2.00 B 17.02]
t=825 A0 process(input_slot=0,station=0) -> started +12t [T 9.18 P 1.49 B 16.88]
t=844 A1 observe() -> ok +18t [T 8.74 P 0.78 B 16.68]
t=859 A0 observe() -> ok +15t [T 8.38 P 0.19 B 16.52]
t=871 A0 deposit(target=0,slot=2) -> success +12t [T 8.07 P 2.96 B 16.37]
t=884 A1 observe() -> ok +12t [T 7.78 P 2.49 B 16.24]
t=898 A1 process(input_slot=0,station=0) -> started +14t [T 7.42 P 1.90 B 16.08]
t=927 A0 process(input_slot=1,station=0) -> started +28t [T 6.73 P 0.76 B 15.76]
t=942 A1 observe() -> ok +14t [T 6.39 P 0.21 B 15.60]
t=953 A1 deposit(target=0,slot=2) -> success +11t [T 6.10 P 2.96 B 15.47]
t=990 A0 observe() -> ok +36t [T 5.24 P 1.54 B 15.07]
t=1009 A0 deposit(target=0,slot=0) -> success +19t [T 4.76 P 3.76 B 14.85]
t=1032 A1 move_to(target_zone=1) -> pending +22t [T 4.21 P 2.85 B 14.60]
t=1057 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +24t [T 3.61 P 1.87 B 14.32]
t=1084 A1 observe() -> ok +26t [T 2.98 P 0.84 B 14.03]
t=1099 A1 gather(resource_node=7) -> started +15t [T 2.60 P 0.21 B 13.86]
t=1113 A1 gather(resource_node=7) -> started +13t STALE(ended,age=13) [T 2.26 P 0.00 B 13.70]
t=1135 A1 gather(resource_node=7) -> started +21t STALE(ended,age=21) [T 1.74 P 0.00 B 13.46]
t=1157 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 1.21 P 0.00 B 13.22]
t=1173 A1 observe() -> ok +15t [T 0.85 P 0.00 B 13.05]
t=1186 A1 process(input_slot=0,station=0) -> started +13t [T 0.51 P 0.00 B 12.90]
t=1202 A1 observe() -> ok +15t [T 0.15 P 0.00 B 12.73]
t=1254 A0 move_to(target_zone=0) -> success +13t [T 0.00 P 0.00 B 12.15]
t=1271 A1 observe() -> ok +16t [T 0.00 P 0.00 B 11.97]
t=1293 A1 deposit(target=0,slot=0) -> success +22t [T 2.98 P 0.00 B 11.71]
t=1312 A1 process(input_slot=1,station=0) -> started +18t [T 2.52 P 0.00 B 11.50]
t=1326 A0 observe() -> ok +13t [T 2.21 P 0.00 B 11.36]
t=1338 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +12t STALE(ended,age=25) [T 1.90 P 0.00 B 11.22]
t=1349 A1 deposit(target=0,slot=0) -> success +10t [T 1.63 P 2.96 B 11.10]
t=1361 A1 process(input_slot=2,station=0) -> started +11t [T 1.34 P 2.49 B 10.96]
t=1370 A0 observe() -> ok +8t [T 1.15 P 2.17 B 10.88]
t=1381 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=19) [T 0.86 P 1.70 B 10.74]
t=1391 A1 deposit(target=0,slot=0) -> success +9t [T 3.62 P 1.31 B 10.63]
t=1399 A1 process(input_slot=3,station=0) -> started +7t [T 3.43 P 0.99 B 10.54]
t=1414 A0 observe() -> ok +14t [T 3.10 P 0.44 B 10.39]
t=1424 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +10t STALE(ended,age=24) [T 2.83 P 0.01 B 10.27]
t=1438 A1 deposit(target=0,slot=0) -> success +13t [T 5.50 P 0.00 B 10.11]
t=1452 A0 move_to(target_zone=3) -> pending +13t [T 5.16 P 0.00 B 9.96]
t=1464 A1 move_to(target_zone=1) -> pending +11t [T 4.87 P 0.00 B 9.83]
t=1476 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 4.58 P 0.00 B 9.69]
t=1487 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 4.32 P 0.00 B 9.57]
t=1497 A0 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 4.08 P 0.00 B 9.46]
t=1510 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=45) [T 3.77 P 0.00 B 9.32]
t=1521 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 3.50 P 0.00 B 9.20]
t=1539 A1 gather(resource_node=7) -> started +17t STALE(ended,age=28) [T 3.07 P 0.00 B 9.00]
t=1553 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=31) [T 2.74 P 0.00 B 8.84]
t=1565 A1 observe() -> ok +11t [T 2.47 P 0.00 B 8.72]
