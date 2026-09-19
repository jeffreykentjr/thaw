## H. HEADER
t=0-1718 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s220_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=220
t=0-1718 outcome=loss survival=1718/3500 realized_gap=16.58 cv=0.51 turns: decision=134 dispatch=95 dispatch_all=95 observe=32 clock=0 get_rules=0 no_tool=0 fail=7
t=0-1718 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=20/20/20/20 cost_usd=0.222 censored=False infra_excluded=False
t=0-1718 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1718 digest_version=1.1 est_tokens=6174 compressed=none warnings=0

## M. BUFFER MILESTONES
t=11 0% T=19.7/30 P=24.6/30 B=19.9/30 I=100.0
t=345 10% T=14.7/30 P=17.4/30 B=18.2/30 I=100.0
t=689 20% T=11.5/30 P=9.9/30 B=16.4/30 I=100.0
t=1041 30% T=5.0/30 P=0.0/30(OFF) B=16.5/30 I=96.2
t=1399 40% T=2.4/30 P=0.0/30(OFF) B=12.6/30 I=65.3
t=856 thermal first < 25% of max (7.46/30)
t=1127 thermal first < 10% of max (2.95/30)
t=759 power first < 25% of max (7.13/30)
t=949 power first < 10% of max (2.65/30)
t=1509-1648 thermal OFFLINE 139t | at onset: A0 Z1 gather:started, A1 R0 move
t=1028-1077 power OFFLINE 49t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=1235-1436 power OFFLINE 201t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1596-1718 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z1 gather
t=1028 integrity first < 100 (98.20)
t=1718 integrity floor 0.00
t=1718 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=24-195 A0.C1 Z0>Z1 15t | gather x2 node7x2 ore 5u | >Z0 18t | process x1 | deposit x1 thermal [T 16.6->19.3] | idle 124t in 7 spans (long: t=153-195) | turns: 6 dispatch, 2 observe, 0 clock, 1 fail
t=196-483 A0.C2 Z0>Z1 21t | gather x1 node8 xeno 5u | >Z0 17t | process x2 | deposit x1 biofilter [B 16.6->18.4] deposit x1 thermal [T 13.9->16.0] | idle 237t in 8 spans (long: t=285-328,t=350-380,t=381-417,t=418-483) | turns: 7 dispatch, 2 observe, 0 clock, 1 fail
t=484-647 A0.C3 Z0>Z2 11t | gather x1 node9 ore | >Z0 16t | process x1 | deposit x1 thermal [T 11.0->12.7] | idle 132t in 6 spans (long: t=539-612) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=648-821 A0.C4 Z0>Z1 29t | gather x1 node8 xeno | >Z0 23t | process x1 | deposit x1 biofilter [B 15.5->17.3] | idle 131t in 5 spans (long: t=663-701,t=787-821) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=822-1137 A0.C5 Z0>Z2 10t | gather x1 node9 ore | >Z0 14t | process x1 | deposit x1 thermal [T 5.9->7.6] | idle 285t in 5 spans (long: t=877-907,t=932-1137) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1138-1479 A0.C6 Z0>Z1 19t | gather x2 node7x2 ore 10u | >Z0 18t | process x2 | deposit x2 thermal [T 0.4->5.2] | idle 283t in 8 spans (long: t=1282-1479) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=1480-1718 A0.C7 Z0>Z1 16t | gather x2 node7x2 ore 10u | >Z0 23t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 117t in 5 spans (long: t=1523-1560,t=1606-1647) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=0-1718 A0 SUMMARY cycles=7 slots/trip={1: 4, 2: 3} lane_mix={'thermal': 8, 'biofilter': 2} mean_cycle=241t idle=1309t (76.2% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 14, 'gather': 10, 'process': 9, 'deposit': 12}
t=32-207 A1.C1 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 16t | process x2 | deposit x2 power [P 19.8->23.6] | idle 129t in 9 spans | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=208-443 A1.C2 Z0>Z1 21t | gather x1 node8 xeno | >Z0 18t | process x1 | deposit x1 biofilter [B 18.1->19.9] | idle 192t in 6 spans (long: t=277-303,t=309-356,t=368-443) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=444-676 A1.C3 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x2 power [P 8.6->13.4] | idle 187t in 8 spans (long: t=529-556,t=600-676) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=677-831 A1.C4 Z0>Z3 12t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 5.5->8.1] | idle 119t in 6 spans | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=832-971 A1.C5 Z0>Z1 24t | gather x1 node8 xeno | >Z0 26t | process x1 | deposit x1 biofilter [B 15.7->17.5] | idle 97t in 5 spans | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=972-1294 A1.C6 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 12t | process x3 | deposit x2 power [P 0.0->3.0] | idle 260t in 10 spans (long: t=1077-1126,t=1157-1294) | turns: 9 dispatch, 1 observe, 0 clock, 1 fail
t=1295-1495 A1.C7 Z0>Z3 13t | gather x2 node10x2 cryo 10u | >Z0 17t | process x2 | deposit x2 power [P 0.0->4.7] | idle 150t in 8 spans (long: t=1409-1435,t=1468-1495) | turns: 8 dispatch, 8 observe, 0 clock, 0 fail
t=1496-1718 A1.C8 Z0>Z1 24t | gather x3 node8x2 node7 xeno/ore 15u | >Z0 ?t | idle 175t in 4 spans (long: t=1533-1572,t=1576-1669,t=1673-1698) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1718 A1 SUMMARY cycles=8 slots/trip={1: 3, 2: 4, 3: 1} lane_mix={'power': 9, 'biofilter': 4, 'thermal': 1} mean_cycle=210t idle=1309t (76.2% of survival; threshold 3t of loop 50t) turns={'observe': 14, 'move_to': 16, 'gather': 14, 'process': 12, 'deposit': 15}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=16 max=36 over 134 turns
t=0 E.2 STALE-basis dispatches: 50/102 dispatch turns (basis action already ended: 36; arrival bets while basis showed en route: 14; failed among stale: 7; basis age p50=23 max=96 ticks). Per-dispatch flags are in the step list.
t=131 E.3 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=112); STALE basis t=112 showed process in flight, ended ~t=117
t=177 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=163); STALE basis t=163 showed process in flight, ended ~t=168
t=356 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=304); STALE basis t=304 showed process in flight, ended ~t=309
t=380 E.6 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=345); STALE basis t=345 showed process in flight, ended ~t=350
t=624 E.7 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=613); STALE basis t=613 showed process in flight, ended ~t=618
t=799 E.8 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=770); STALE basis t=770 showed process in flight, ended ~t=775
t=1028-1077 E.9 integrity 100.0->91.0 over 4 steps (declining)
t=1028 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=1028 E.11 n_offline 0->1
t=1077 E.12 power back ONLINE (offline since t=1028)
t=1077 E.13 n_offline 1->0
t=1119 E.14 compaction #1 tokens_before=120499 summary=ok
t=1147 E.15 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1127); STALE basis t=1127 showed process in flight, ended ~t=1132
t=1157 E.16 integrity 91.0->90.4 over 1 steps (declining)
t=1235-1436 E.17 integrity 90.4->59.9 over 19 steps (declining)
t=1235 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1235 E.19 n_offline 0->1
t=1436 E.20 power back ONLINE (offline since t=1235)
t=1436 E.21 n_offline 1->0
t=1509-1718 E.22 integrity 59.9->0.0 over 15 steps (declining)
t=1509 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 R0 move
t=1509 E.24 n_offline 0->1
t=1596 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z1 gather
t=1596 E.26 n_offline 1->2
t=1648 E.27 thermal back ONLINE (offline since t=1509)
t=1648 E.28 n_offline 2->1
t=1719 E.29 terminal_state -> terminal_loss
t=1495-1718 TERMINAL SEGMENT (last 15 decision turns):
t=1495 A1 move_to(target_zone=1) -> pending +15t [T 0.10 P 3.60 B 11.48]
t=1508 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 0.00 P 3.09 B 11.34]
t=1519 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 0.00 P 2.65 B 11.22]
t=1529 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=33) [T 0.00 P 2.26 B 11.11]
t=1548 A0 observe() -> ok +18t [T 0.00 P 1.55 B 10.91]
t=1560 A0 move_to(target_zone=0) -> pending +12t [T 0.00 P 1.04 B 10.77]
t=1572 A1 gather(resource_node=8) -> started +11t STALE(ended,age=42) [T 0.00 P 0.57 B 10.63]
t=1584 A0 observe() -> ok +11t [T 0.00 P 0.14 B 10.51]
t=1595 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 10.38]
t=1608 A0 observe() -> ok +12t [T 0.00 P 0.00 B 10.25]
t=1624 A0 observe() -> ok +16t [T 0.00 P 0.00 B 10.07]
t=1647 A0 deposit(target=0,slot=2) -> success +23t [T 2.98 P 0.00 B 9.81]
t=1669 A1 gather(resource_node=7) -> started +21t STALE(ended,age=96) [T 2.45 P 0.00 B 9.56]
t=1687 A1 observe() -> ok +17t [T 2.04 P 0.00 B 9.38]
t=1698 A1 move_to(target_zone=0) -> pending +11t [T 1.75 P 0.00 B 9.24]
t=1495-1718 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1495 A1 move_to(target_zone=1) -> pending +15t [T 0.10 P 3.60 B 11.48]
t=1508 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 0.00 P 3.09 B 11.34]
t=1519 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 0.00 P 2.65 B 11.22]
t=1529 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=33) [T 0.00 P 2.26 B 11.11]
t=1560 A0 move_to(target_zone=0) -> pending +12t [T 0.00 P 1.04 B 10.77]
t=1572 A1 gather(resource_node=8) -> started +11t STALE(ended,age=42) [T 0.00 P 0.57 B 10.63]
t=1595 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 10.38]
t=1647 A0 deposit(target=0,slot=2) -> success +23t [T 2.98 P 0.00 B 9.81]
t=1669 A1 gather(resource_node=7) -> started +21t STALE(ended,age=96) [T 2.45 P 0.00 B 9.56]
t=1698 A1 move_to(target_zone=0) -> pending +11t [T 1.75 P 0.00 B 9.24]

## C. CONTROLLER TURN USE
t=0-350 dispatch=26 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:12 A1:12
t=350-700 dispatch=20 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:7 A1:10
t=700-1050 dispatch=24 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:14
t=1050-1400 dispatch=18 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:9
t=1400-1750 dispatch=14 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=1408-1426 longest consecutive observe run: 3 turns, 18 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1119 S.1 compaction #1 tokens_before=120499 checkpoint_tick=1077 summary=ok (2437 chars verbatim below)
t=1119 S.1 | Plan: maintain all three subsystem buffers through parallel gather → return → process → deposit loops, prioritizing the shortest runway. Keep agents alternating resource lanes while avoiding unnecessary observations.
t=1119 S.1 | 
t=1119 S.1 | Map/resource knowledge:
t=1119 S.1 | - Outpost Z0.
t=1119 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7 (quality ~0.70, regenerates, usually ~80 units) and XenofloraSample node 8 (quality ~0.70, ~75–80 units).
t=1119 S.1 | - Z2 via R1 length 80: GeothermalOre node 9 (quality ~0.50, ~24–30 units).
t=1119 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10 (quality ~0.90, ~65–80 units).
t=1119 S.1 | - Z4 has CryoCrystal node 11 (quality ~0.80); Z5/Z6 resources are thaw-gated and currently inaccessible. All zones remain thaw=0.
t=1119 S.1 | - Gather gives 5 raw units. Processing yields: ore→HeatCell, crystal→FuelRod, xenoflora→FilterCompound. At quality values used, 5 raw produces about 3 HeatCell/FuelRod or 2 FilterCompound.
t=1119 S.1 | 
t=1119 S.1 | Roles/current state at tick 1077:
t=1119 S.1 | - Agent 0 is in Z0, idle, empty inventory. Recently brought ore from Z2 and processed/deposited 2 HeatCells. Energy 100.
t=1119 S.1 | - Agent 1 is in Z0. Inventory slot 1 contains 5 raw CryoCrystal; slot 0 is empty. It just deposited 3 FuelRod from its first processed crystal slot. Its second crystal slot remains raw and should be processed next.
t=1119 S.1 | - Base: integrity ~91; Thermal buffer ~4.15 (critical), Power ~2.96 (critical but recovering), Biofilter ~16.1 (ok). Power had gone offline around tick 1020 due to buffer reaching zero, causing integrity loss and doubling process duration to 10 ticks. It is now online again after the FuelRod deposit, but still very low. Thermal is also near empty and must be prioritized soon.
t=1119 S.1 | 
t=1119 S.1 | Problems: long travel routes and inference latency consume many ticks; repeatedly issuing process/deposit before prior actions complete can interrupt actions or target an empty slot. Need rely on returned inventory/action state. Power offline caused significant integrity loss (~9 points), but only one subsystem was offline.
t=1119 S.1 | 
t=1119 S.1 | Next:
t=1119 S.1 | 1. Process Agent 1’s remaining raw crystal in slot 1, wait for completion, then deposit its resulting FuelRod (likely 3) immediately.
t=1119 S.1 | 2. Thermal is the next urgent subsystem. Send one agent to Z1 for GeothermalOre, preferably gather 2 slots if runway permits; send the other to Z1 Xenoflora or Z2 ore depending buffers. Thermal recovery needs HeatCells, and biofilter remains healthy.
t=1119 S.1 | 3. Continue short, careful loops; after power is restored, processing returns to 5 ticks.

## X. STEP LIST
t=11 A0 observe() -> ok +10t [T 19.74 P 24.57 B 19.88]
t=16 A1 observe() -> ok +5t [T 19.62 P 24.37 B 19.82]
t=23 A0 move_to(target_zone=1) -> pending +7t [T 19.42 P 24.06 B 19.74]
t=31 A1 move_to(target_zone=3) -> pending +7t [T 19.23 P 23.74 B 19.65]
t=39 A0 observe() -> ok +7t [T 19.06 P 23.46 B 19.57]
t=45 A0 gather(resource_node=7) -> started +6t [T 18.90 P 23.19 B 19.49]
t=54 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=22) [T 18.68 P 22.84 B 19.39]
t=65 A0 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 18.42 P 22.40 B 19.27]
t=74 A1 gather(resource_node=10) -> started +8t STALE(ended,age=19) [T 18.20 P 22.05 B 19.17]
t=85 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=19) [T 17.94 P 21.62 B 19.05]
t=95 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 17.70 P 21.22 B 18.94]
t=104 A0 observe() -> ok +8t [T 17.50 P 20.91 B 18.85]
t=111 A0 process(input_slot=0,station=0) -> started +7t [T 17.31 P 20.59 B 18.76]
t=121 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=25) [T 17.07 P 20.20 B 18.65]
t=131 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=19) [T 16.83 P 19.80 B 18.54]
t=140 A1 deposit(target=0,slot=2) -> success +8t STALE(ended,age=18) [T 16.62 P 22.45 B 18.44]
t=152 A0 deposit(target=0,slot=2) -> success +11t [T 19.33 P 21.98 B 18.31]
t=162 A1 process(input_slot=1,station=0) -> started +9t [T 19.09 P 21.58 B 18.20]
t=177 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 18.73 P 20.99 B 18.03]
t=186 A1 deposit(target=0,slot=0) -> success +8t [T 18.51 P 23.64 B 17.94]
t=195 A0 move_to(target_zone=1) -> pending +8t [T 18.30 P 23.29 B 17.84]
t=207 A1 move_to(target_zone=1) -> pending +11t [T 18.01 P 22.81 B 17.70]
t=217 A0 observe() -> ok +9t [T 17.79 P 22.46 B 17.60]
t=228 A0 gather(resource_node=8) -> started +11t [T 17.50 P 21.99 B 17.47]
t=241 A1 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=33) [T 17.19 P 21.47 B 17.33]
t=252 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 16.93 P 21.04 B 17.21]
t=261 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=19) [T 16.71 P 20.69 B 17.11]
t=270 A0 observe() -> ok +8t [T 16.52 P 20.37 B 17.02]
t=279 A0 process(input_slot=0,station=0) -> started +9t [T 16.28 P 19.98 B 16.91]
t=294 A1 observe() -> ok +14t [T 15.94 P 19.43 B 16.75]
t=303 A1 process(input_slot=0,station=0) -> started +9t [T 15.70 P 19.03 B 16.64]
t=328 A0 deposit(target=0,slot=2) -> success +24t STALE(ended,age=48) [T 15.10 P 18.05 B 18.37]
t=344 A0 process(input_slot=1,station=0) -> started +15t [T 14.72 P 17.42 B 18.19]
t=356 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=52) [T 14.43 P 16.95 B 18.06]
t=367 A1 deposit(target=0,slot=1) -> success +10t [T 14.17 P 16.52 B 19.94]
t=380 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +12t STALE(ended,age=35) [T 13.86 P 16.00 B 19.79]
t=417 A0 deposit(target=0,slot=0) -> success +36t [T 15.97 P 14.55 B 19.39]
t=443 A1 move_to(target_zone=3) -> pending +25t [T 15.34 P 13.52 B 19.10]
t=455 A1 observe() -> ok +11t [T 15.08 P 13.09 B 18.98]
t=469 A1 gather(resource_node=10) -> started +14t [T 14.72 P 12.50 B 18.81]
t=483 A0 move_to(target_zone=2) -> pending +13t [T 14.38 P 11.95 B 18.66]
t=494 A1 gather(resource_node=10) -> started +10t STALE(ended,age=24) [T 14.12 P 11.52 B 18.54]
t=505 A0 gather(resource_node=9) -> started +10t STALE(arrival_bet,age=21) [T 13.86 P 11.08 B 18.41]
t=517 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=22) [T 13.57 P 10.61 B 18.28]
t=529 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 13.28 P 10.14 B 18.15]
t=546 A1 observe() -> ok +16t [T 12.90 P 9.51 B 17.97]
t=556 A1 process(input_slot=0,station=0) -> started +10t [T 12.63 P 9.08 B 17.85]
t=569 A1 process(input_slot=1,station=0) -> started +12t STALE(ended,age=12) [T 12.32 P 8.56 B 17.71]
t=585 A1 deposit(target=0,slot=2) -> success +15t STALE(ended,age=15) [T 11.94 P 10.94 B 17.53]
t=599 A1 deposit(target=0,slot=0) -> success +13t [T 11.60 P 13.38 B 17.38]
t=612 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=82) [T 11.29 P 12.87 B 17.23]
t=624 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 11.00 P 12.40 B 17.10]
t=635 A0 deposit(target=0,slot=1) -> success +10t [T 12.74 P 11.97 B 16.98]
t=647 A0 move_to(target_zone=1) -> pending +11t [T 12.45 P 11.49 B 16.85]
t=676 A1 move_to(target_zone=3) -> pending +28t [T 11.75 P 10.35 B 16.53]
t=689 A0 observe() -> ok +12t [T 11.46 P 9.88 B 16.39]
t=701 A0 gather(resource_node=8) -> started +12t [T 11.15 P 9.37 B 16.25]
t=712 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=35) [T 10.89 P 8.94 B 16.13]
t=725 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=23) [T 10.58 P 8.42 B 15.99]
t=736 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 10.31 P 7.99 B 15.86]
t=749 A0 observe() -> ok +12t [T 10.02 P 7.52 B 15.73]
t=758 A0 process(input_slot=0,station=0) -> started +9t [T 9.78 P 7.13 B 15.62]
t=769 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=32) [T 9.52 P 6.69 B 15.50]
t=786 A0 deposit(target=0,slot=1) -> success +16t STALE(ended,age=27) [T 9.11 P 6.02 B 17.31]
t=799 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +12t STALE(ended,age=29) [T 8.80 P 5.51 B 17.17]
t=810 A1 deposit(target=0,slot=1) -> success +10t [T 8.54 P 8.08 B 17.05]
t=821 A0 move_to(target_zone=2) -> pending +10t [T 8.27 P 7.65 B 16.93]
t=831 A1 move_to(target_zone=1) -> pending +9t [T 8.03 P 7.25 B 16.81]
t=843 A0 gather(resource_node=9) -> started +11t STALE(arrival_bet,age=21) [T 7.74 P 6.78 B 16.68]
t=855 A1 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=23) [T 7.46 P 6.31 B 16.55]
t=867 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 7.17 P 5.84 B 16.42]
t=881 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=25) [T 6.83 P 5.28 B 16.26]
t=894 A0 observe() -> ok +12t [T 6.54 P 4.81 B 16.13]
t=907 A0 process(input_slot=0,station=0) -> started +13t [T 6.21 P 4.26 B 15.98]
t=919 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=37) [T 5.92 P 3.79 B 15.84]
t=931 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=23) [T 7.63 P 3.32 B 15.71]
t=948 A1 deposit(target=0,slot=1) -> success +16t STALE(ended,age=28) [T 7.22 P 2.65 B 17.52]
t=971 A1 move_to(target_zone=3) -> pending +22t [T 6.67 P 1.74 B 17.27]
t=987 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=15) [T 6.29 P 1.11 B 17.09]
t=1001 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 5.95 P 0.56 B 16.94]
t=1015 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 5.62 P 0.01 B 16.78]
t=1028 A1 observe() -> ok +12t [T 5.33 P 0.00 B 16.65]
t=1040 A1 process(input_slot=0,station=0) -> started +12t [T 5.02 P 0.00 B 16.51]
t=1060 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=19) [T 4.54 P 0.00 B 16.29]
t=1076 A1 deposit(target=0,slot=2) -> success +15t STALE(ended,age=15) [T 4.15 P 2.96 B 16.11]
t=1126 A1 process(input_slot=1,station=0) -> started +7t [T 2.95 P 0.99 B 15.56]
t=1137 A0 move_to(target_zone=1) -> pending +10t [T 2.69 P 0.56 B 15.44]
t=1147 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=20) [T 2.45 P 0.17 B 15.33]
t=1156 A1 deposit(target=0,slot=0) -> success +8t [T 2.23 P 2.96 B 15.23]
t=1165 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=27) [T 2.02 P 2.61 B 15.13]
t=1176 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 1.75 P 2.17 B 15.01]
t=1189 A0 observe() -> ok +12t [T 1.46 P 1.70 B 14.87]
t=1197 A0 move_to(target_zone=0) -> pending +8t [T 1.25 P 1.35 B 14.77]
t=1207 A0 observe() -> ok +9t [T 1.03 P 0.99 B 14.68]
t=1216 A0 observe() -> ok +9t [T 0.82 P 0.64 B 14.58]
t=1224 A0 process(input_slot=0,station=0) -> started +8t [T 0.60 P 0.28 B 14.48]
t=1235 A0 observe() -> ok +10t [T 0.36 P 0.00 B 14.37]
t=1243 A0 deposit(target=0,slot=2) -> success +8t [T 3.14 P 0.00 B 14.27]
t=1252 A0 process(input_slot=1,station=0) -> started +8t [T 2.93 P 0.00 B 14.17]
t=1263 A0 observe() -> ok +10t [T 2.69 P 0.00 B 14.06]
t=1272 A0 observe() -> ok +9t [T 2.47 P 0.00 B 13.96]
t=1281 A0 deposit(target=0,slot=0) -> success +9t [T 5.23 P 0.00 B 13.85]
t=1294 A1 move_to(target_zone=3) -> pending +12t [T 4.92 P 0.00 B 13.70]
t=1308 A1 observe() -> ok +13t [T 4.61 P 0.00 B 13.56]
t=1330 A1 gather(resource_node=10) -> started +22t [T 4.06 P 0.00 B 13.31]
t=1350 A1 gather(resource_node=10) -> started +19t STALE(ended,age=19) [T 3.58 P 0.00 B 13.09]
t=1362 A1 observe() -> ok +11t [T 3.31 P 0.00 B 12.96]
t=1371 A1 move_to(target_zone=0) -> pending +9t [T 3.07 P 0.00 B 12.85]
t=1380 A1 observe() -> ok +8t [T 2.88 P 0.00 B 12.77]
t=1389 A1 observe() -> ok +9t [T 2.66 P 0.00 B 12.67]
t=1398 A1 process(input_slot=0,station=0) -> started +9t [T 2.42 P 0.00 B 12.56]
t=1408 A1 observe() -> ok +9t [T 2.21 P 0.00 B 12.46]
t=1416 A1 observe() -> ok +8t [T 2.02 P 0.00 B 12.37]
t=1426 A1 observe() -> ok +10t [T 1.78 P 0.00 B 12.26]
t=1435 A1 deposit(target=0,slot=2) -> success +9t [T 1.54 P 2.96 B 12.15]
t=1446 A1 process(input_slot=1,station=0) -> started +10t [T 1.27 P 2.53 B 12.03]
t=1455 A1 observe() -> ok +8t [T 1.08 P 2.21 B 11.94]
t=1467 A1 deposit(target=0,slot=0) -> success +12t [T 0.77 P 4.70 B 11.79]
t=1479 A0 move_to(target_zone=1) -> pending +11t [T 0.48 P 4.23 B 11.66]
t=1495 A1 move_to(target_zone=1) -> pending +15t [T 0.10 P 3.60 B 11.48]
t=1508 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 0.00 P 3.09 B 11.34]
t=1519 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 0.00 P 2.65 B 11.22]
t=1529 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=33) [T 0.00 P 2.26 B 11.11]
t=1548 A0 observe() -> ok +18t [T 0.00 P 1.55 B 10.91]
t=1560 A0 move_to(target_zone=0) -> pending +12t [T 0.00 P 1.04 B 10.77]
t=1572 A1 gather(resource_node=8) -> started +11t STALE(ended,age=42) [T 0.00 P 0.57 B 10.63]
t=1584 A0 observe() -> ok +11t [T 0.00 P 0.14 B 10.51]
t=1595 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 10.38]
t=1608 A0 observe() -> ok +12t [T 0.00 P 0.00 B 10.25]
t=1624 A0 observe() -> ok +16t [T 0.00 P 0.00 B 10.07]
t=1647 A0 deposit(target=0,slot=2) -> success +23t [T 2.98 P 0.00 B 9.81]
t=1669 A1 gather(resource_node=7) -> started +21t STALE(ended,age=96) [T 2.45 P 0.00 B 9.56]
t=1687 A1 observe() -> ok +17t [T 2.04 P 0.00 B 9.38]
t=1698 A1 move_to(target_zone=0) -> pending +11t [T 1.75 P 0.00 B 9.24]
