## H. HEADER
t=0-1659 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s219_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=219
t=0-1659 outcome=loss survival=1659/3500 realized_gap=19.56 cv=0.48 turns: decision=142 dispatch=83 dispatch_all=83 observe=59 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1659 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=16/16/16/16 cost_usd=0.238 censored=False infra_excluded=False
t=0-1659 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1659 digest_version=1.1 est_tokens=5775 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=349 10% T=14.6/30 P=14.3/30 B=20.1/30 I=100.0
t=698 20% T=12.2/30 P=6.5/30 B=16.3/30 I=100.0
t=1043 30% T=7.0/30 P=0.0/30(OFF) B=12.5/30 I=84.4
t=1390 40% T=1.6/30 P=1.0/30 B=10.7/30 I=51.5
t=1030 thermal first < 25% of max (7.28/30)
t=1212 thermal first < 10% of max (2.91/30)
t=605 power first < 25% of max (7.19/30)
t=793 power first < 10% of max (2.79/30)
t=1461-1481 thermal OFFLINE 20t | at onset: A0 Z0 process:pending, A1 Z0 move
t=1612-1659 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=872-885 power OFFLINE 13t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=965-1156 power OFFLINE 191t | at onset: A0 Z1 gather:success, A1 Z3 move
t=1245-1339 power OFFLINE 94t | at onset: A0 Z0 move, A1 Z3 gather:started
t=1424-1555 power OFFLINE 131t | at onset: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1632-1659 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z1 gather:started
t=872 integrity first < 100 (98.65)
t=1659 integrity floor 0.00
t=1659 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=42-217 A0.C1 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 17t | process x1 | deposit x1 thermal [T 15.8->18.5] | idle 130t in 6 spans (long: t=67-113,t=187-217) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=218-477 A0.C2 Z0>Z1 17t | gather x1 node8 xeno 10u | >Z0 19t | process x2 | deposit x1 biofilter [B 16.5->18.4] deposit x1 thermal [T 13.7->16.5] | idle 210t in 7 spans (long: t=329-365,t=371-396,t=397-477) | turns: 7 dispatch, 5 observe, 0 clock, 0 fail
t=478-697 A0.C3 Z0>Z1 17t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 thermal [T 10.9->13.6] | idle 177t in 5 spans (long: t=518-561,t=577-604,t=610-642,t=643-697) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=698-902 A0.C4 Z0>Z1 14t | gather x1 node7 ore | >Z0 14t | process x1 | deposit x1 thermal [T 9.7->12.5] | idle 163t in 5 spans (long: t=737-765,t=814-902) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=903-1166 A0.C5 Z0>Z1 27t | gather x1 node8 xeno 5u | >Z0 22t | process x1 | deposit x1 biofilter [B 12.2->14.1] | idle 216t in 5 spans (long: t=918-949,t=953-1007,t=1074-1166) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1167-1349 A0.C6 Z0>Z1 18t | gather x1 node7 ore 5u | >Z0 16t | process x1 | deposit x1 thermal [T 1.5->4.3] | idle 135t in 5 spans (long: t=1197-1228,t=1281-1349) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1350-1571 A0.C7 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 21t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 174t in 5 spans (long: t=1383-1412,t=1481-1571) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1572-1659 A0.C8 Z0>Z1 25t | gather x1 node7 ore | >Z0 ?t | idle 54t in 2 spans (long: t=1615-1645) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1659 A0 SUMMARY cycles=8 slots/trip={1: 7, 2: 1} lane_mix={'thermal': 7, 'biofilter': 2} mean_cycle=201t idle=1259t (75.9% of survival; threshold 3t of loop 50t) turns={'observe': 29, 'move_to': 16, 'gather': 9, 'process': 8, 'deposit': 8}
t=49-226 A1.C1 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 17t | process x1 | deposit x1 power [P 17.2->19.9] | idle 143t in 5 spans (long: t=76-139,t=171-205) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=227-376 A1.C2 Z0>Z1 17t | gather x1 node8 xeno | >Z0 18t | process x1 | deposit x1 biofilter [B 18.3->20.1] | idle 107t in 5 spans (long: t=315-348,t=349-376) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=377-526 A1.C3 Z0>Z3 20t | gather x1 node10 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 8.8->11.5] | idle 115t in 5 spans (long: t=388-413,t=495-526) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=527-711 A1.C4 Z0>Z3 16t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 4.4->7.0] | idle 150t in 5 spans (long: t=538-585,t=589-616,t=628-664,t=686-711) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=712-915 A1.C5 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 169t in 5 spans (long: t=723-752,t=756-835,t=885-915) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=916-1174 A1.C6 Z0>Z3 14t | gather x1 node10 cryo | >Z0 25t | process x1 | deposit x1 power [P 0.0->3.0] | idle 219t in 5 spans (long: t=927-1029,t=1033-1083,t=1095-1122) | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=1175-1358 A1.C7 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 145t in 5 spans (long: t=1186-1244,t=1248-1290) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1359-1584 A1.C8 Z0>Z3 10t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 186t in 5 spans (long: t=1393-1423,t=1435-1506,t=1517-1554,t=1555-1584) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1585-1659 A1.C9 Z0>Z1 27t | gather x1 node8 xeno | idle 31t in 1 spans (long: t=1600-1631) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1659 A1 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'power': 7, 'biofilter': 2} mean_cycle=178t idle=1265t (76.3% of survival; threshold 3t of loop 50t) turns={'observe': 30, 'move_to': 17, 'gather': 9, 'process': 8, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=10 p90=15 max=27 over 142 turns
t=0 E.2 STALE-basis dispatches: 16/83 dispatch turns (basis action already ended: 8; arrival bets while basis showed en route: 8; failed among stale: 0; basis age p50=27 max=53 ticks). Per-dispatch flags are in the step list.
t=872-885 E.3 integrity 100.0->96.8 over 2 steps (declining)
t=872 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=872 E.5 n_offline 0->1
t=885 E.6 power back ONLINE (offline since t=872)
t=885 E.7 n_offline 1->0
t=965-1156 E.8 integrity 96.8->67.6 over 17 steps (declining)
t=965 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 move
t=965 E.10 n_offline 0->1
t=1001 E.11 compaction #1 tokens_before=121205 summary=ok
t=1156 E.12 power back ONLINE (offline since t=965)
t=1156 E.13 n_offline 1->0
t=1245-1339 E.14 integrity 67.6->51.5 over 10 steps (declining)
t=1245 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z3 gather:started
t=1245 E.16 n_offline 0->1
t=1339 E.17 power back ONLINE (offline since t=1245)
t=1339 E.18 n_offline 1->0
t=1424-1555 E.19 integrity 51.5->20.6 over 11 steps (declining)
t=1424 E.20 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1424 E.21 n_offline 0->1
t=1461 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:pending, A1 Z0 move
t=1461 E.23 n_offline 1->2
t=1481 E.24 thermal back ONLINE (offline since t=1461)
t=1481 E.25 n_offline 2->1
t=1555 E.26 power back ONLINE (offline since t=1424)
t=1555 E.27 n_offline 1->0
t=1612-1659 E.28 integrity 20.6->0.0 over 4 steps (declining)
t=1612 E.29 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1612 E.30 n_offline 0->1
t=1632 E.31 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z1 gather:started
t=1632 E.32 n_offline 1->2
t=1666 E.33 terminal_state -> terminal_loss
t=1447-1659 TERMINAL SEGMENT (last 15 decision turns):
t=1447 A0 process(input_slot=0,station=0) -> started +13t [T 0.25 P 0.00 B 10.01]
t=1461 A0 observe() -> ok +13t [T 0.00 P 0.00 B 9.87]
t=1471 A0 observe() -> ok +10t [T 0.00 P 0.00 B 9.76]
t=1480 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 9.65]
t=1495 A1 observe() -> ok +14t [T 2.64 P 0.00 B 9.50]
t=1506 A1 process(input_slot=0,station=0) -> started +11t [T 2.35 P 0.00 B 9.36]
t=1523 A1 observe() -> ok +16t [T 1.97 P 0.00 B 9.19]
t=1538 A1 observe() -> ok +15t [T 1.61 P 0.00 B 9.02]
t=1554 A1 deposit(target=0,slot=1) -> success +16t [T 1.20 P 2.96 B 8.83]
t=1571 A0 move_to(target_zone=1) -> pending +16t [T 0.79 P 2.29 B 8.65]
t=1584 A1 move_to(target_zone=1) -> pending +12t [T 0.48 P 1.78 B 8.50]
t=1597 A0 observe() -> ok +12t [T 0.19 P 1.31 B 8.37]
t=1611 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.72 B 8.20]
t=1631 A1 gather(resource_node=8) -> started +19t STALE(arrival_bet,age=46) [T 0.00 P 0.00 B 7.98]
t=1645 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=33) [T 0.00 P 0.00 B 7.83]
t=1423-1659 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1423 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=33) [T 0.82 P 0.00 B 10.28]
t=1447 A0 process(input_slot=0,station=0) -> started +13t [T 0.25 P 0.00 B 10.01]
t=1480 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 9.65]
t=1506 A1 process(input_slot=0,station=0) -> started +11t [T 2.35 P 0.00 B 9.36]
t=1554 A1 deposit(target=0,slot=1) -> success +16t [T 1.20 P 2.96 B 8.83]
t=1571 A0 move_to(target_zone=1) -> pending +16t [T 0.79 P 2.29 B 8.65]
t=1584 A1 move_to(target_zone=1) -> pending +12t [T 0.48 P 1.78 B 8.50]
t=1611 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.72 B 8.20]
t=1631 A1 gather(resource_node=8) -> started +19t STALE(arrival_bet,age=46) [T 0.00 P 0.00 B 7.98]
t=1645 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=33) [T 0.00 P 0.00 B 7.83]

## C. CONTROLLER TURN USE
t=0-350 dispatch=21 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=350-700 dispatch=18 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:10
t=700-1050 dispatch=15 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=1050-1400 dispatch=18 observe=15 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:10
t=1400-1750 dispatch=11 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=1132-1147 longest consecutive observe run: 3 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1001 S.1 compaction #1 tokens_before=121205 checkpoint_tick=965 summary=ok (2353 chars verbatim below)
t=1001 S.1 | Plan: maintain all three outpost buffers by running parallel resource loops. Agent 0 primarily handles Thermal (GeothermalOre → HeatCell) and Biofilter (XenofloraSample → FilterCompound) from Z1. Agent 1 handles Power (CryoCrystal → FuelRod) from Z3. Gather one 5-unit slot per trip, return to Z0, process, then deposit. Power is the shortest runway and must be prioritized whenever possible.
t=1001 S.1 | 
t=1001 S.1 | Map/resources learned:
t=1001 S.1 | - Outpost Z0.
t=1001 S.1 | - Z1 via R0 (134.2 frozen): GeothermalOre node 7, XenofloraSample node 8; both always accessible, roughly 70–80 units remaining and regenerating.
t=1001 S.1 | - Z3 via R3 (94.9 frozen): CryoCrystal node 10; always accessible, roughly 73–77 units remaining and regenerating.
t=1001 S.1 | - Other accessible backup nodes: Z2 GeothermalOre node 9, Z4 CryoCrystal node 11. Z5/Z6 resources are thaw-gated at thaw ≥0.50 and currently inaccessible.
t=1001 S.1 | - No contention problems encountered; agents used separate zones.
t=1001 S.1 | 
t=1001 S.1 | Current state at tick ~965:
t=1001 S.1 | - Agent 0 is in Z1, clean, energy ~80, inventory slot 0 has 5 XenofloraSample (quality 0.7), other slots empty. Last gather completed successfully. Intended next action: move to Z0, then process and deposit FilterCompound. Power is already offline, so processing will take 10 ticks.
t=1001 S.1 | - Agent 1 is in Z3 on a move command heading to Z0, clean, energy ~86, gathering/return loop; currently inventory status should be checked after arrival (most recently gathering CryoCrystal).
t=1001 S.1 | - Base integrity ~96.1. Thermal buffer ~8.84, Biofilter ~13.35, Power buffer 0 and offline (health ~98.7); n_offline=1. Integrity drains 0.15/tick while power is offline. Power failure has doubled processing duration. Thermal and biofilter are low but online.
t=1001 S.1 | 
t=1001 S.1 | Problems: inference latency advances many ticks; repeated observes consumed significant time. Initial trips were slow and caused Power to become critical/offline before recovery. Avoid unnecessary observations and immediately issue commands when an agent arrives. One offline subsystem is survivable, but prevent a second offline subsystem.
t=1001 S.1 | 
t=1001 S.1 | Next: issue `move_to(agent 0, target_zone 0)` immediately. In parallel, let Agent 1 finish its committed return; once in Z0 process its CryoCrystal (10 ticks while power offline), then deposit FuelRod to restore Power. After Power is online, process Agent 0’s Xenoflora and deposit FilterCompound, then resume regular parallel loops.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=33 A1 observe() -> ok +20t [T 19.21 P 23.70 B 19.64]
t=41 A0 move_to(target_zone=1) -> pending +8t [T 18.99 P 23.35 B 19.54]
t=48 A1 move_to(target_zone=3) -> pending +6t [T 18.82 P 23.07 B 19.46]
t=56 A0 observe() -> ok +7t [T 18.66 P 22.80 B 19.38]
t=63 A0 gather(resource_node=7) -> started +7t [T 18.46 P 22.48 B 19.29]
t=72 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=23) [T 18.25 P 22.13 B 19.19]
t=86 A0 observe() -> ok +13t [T 17.94 P 21.62 B 19.05]
t=113 A0 gather(resource_node=7) -> started +27t [T 17.26 P 20.51 B 18.74]
t=123 A1 observe() -> ok +9t [T 17.05 P 20.16 B 18.64]
t=130 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=16) [T 16.86 P 19.84 B 18.55]
t=139 A1 move_to(target_zone=0) -> pending +8t [T 16.64 P 19.49 B 18.45]
t=148 A0 observe() -> ok +8t [T 16.45 P 19.17 B 18.37]
t=156 A0 process(input_slot=0,station=0) -> started +8t [T 16.23 P 18.82 B 18.27]
t=165 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=25) [T 16.02 P 18.47 B 18.17]
t=174 A0 observe() -> ok +8t [T 15.82 P 18.15 B 18.08]
t=186 A0 deposit(target=0,slot=2) -> success +12t [T 18.51 P 17.64 B 17.94]
t=197 A1 observe() -> ok +10t [T 18.27 P 17.25 B 17.83]
t=205 A1 deposit(target=0,slot=1) -> success +8t [T 18.06 P 19.89 B 17.73]
t=217 A0 move_to(target_zone=1) -> pending +11t [T 17.77 P 19.42 B 17.59]
t=226 A1 move_to(target_zone=1) -> pending +8t [T 17.55 P 19.07 B 17.49]
t=235 A0 observe() -> ok +8t [T 17.36 P 18.75 B 17.41]
t=243 A0 gather(resource_node=8) -> started +8t [T 17.14 P 18.40 B 17.31]
t=254 A1 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=27) [T 16.88 P 17.96 B 17.18]
t=264 A0 observe() -> ok +9t [T 16.66 P 17.61 B 17.09]
t=271 A0 move_to(target_zone=0) -> pending +7t [T 16.47 P 17.29 B 17.00]
t=281 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=26) [T 16.23 P 16.90 B 16.89]
t=291 A0 observe() -> ok +9t [T 16.02 P 16.55 B 16.79]
t=299 A0 process(input_slot=0,station=0) -> started +8t [T 15.80 P 16.19 B 16.69]
t=309 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=27) [T 15.56 P 15.80 B 16.58]
t=320 A0 observe() -> ok +10t [T 15.32 P 15.40 B 16.47]
t=328 A0 deposit(target=0,slot=2) -> success +8t [T 15.10 P 15.05 B 18.37]
t=339 A1 observe() -> ok +10t [T 14.86 P 14.66 B 18.26]
t=348 A1 deposit(target=0,slot=1) -> success +9t [T 14.62 P 14.26 B 20.15]
t=365 A0 process(input_slot=1,station=0) -> started +16t [T 14.22 P 13.59 B 19.96]
t=376 A1 move_to(target_zone=3) -> pending +10t [T 13.95 P 13.16 B 19.84]
t=386 A0 observe() -> ok +9t [T 13.74 P 12.81 B 19.74]
t=396 A0 deposit(target=0,slot=0) -> success +10t [T 16.47 P 12.37 B 19.62]
t=405 A1 observe() -> ok +8t [T 16.28 P 12.06 B 19.53]
t=413 A1 gather(resource_node=10) -> started +8t [T 16.06 P 11.70 B 19.43]
t=426 A1 observe() -> ok +12t [T 15.78 P 11.23 B 19.30]
t=434 A1 move_to(target_zone=0) -> pending +8t [T 15.56 P 10.88 B 19.20]
t=444 A1 observe() -> ok +9t [T 15.34 P 10.52 B 19.10]
t=454 A1 observe() -> ok +10t [T 15.10 P 10.13 B 18.99]
t=465 A1 process(input_slot=0,station=0) -> started +11t [T 14.82 P 9.66 B 18.86]
t=477 A0 move_to(target_zone=1) -> pending +11t [T 14.53 P 9.19 B 18.72]
t=487 A1 observe() -> ok +9t [T 14.31 P 8.83 B 18.62]
t=494 A1 deposit(target=0,slot=1) -> success +7t [T 14.12 P 11.52 B 18.54]
t=505 A0 observe() -> ok +10t [T 13.88 P 11.12 B 18.42]
t=514 A0 gather(resource_node=7) -> started +9t [T 13.64 P 10.73 B 18.31]
t=526 A1 move_to(target_zone=3) -> pending +11t [T 13.35 P 10.26 B 18.18]
t=543 A0 observe() -> ok +16t [T 12.97 P 9.63 B 18.01]
t=561 A0 move_to(target_zone=0) -> pending +18t [T 12.51 P 8.88 B 17.80]
t=574 A1 observe() -> ok +12t [T 12.22 P 8.41 B 17.66]
t=585 A1 gather(resource_node=10) -> started +11t [T 11.94 P 7.94 B 17.53]
t=595 A0 observe() -> ok +9t [T 11.72 P 7.58 B 17.43]
t=604 A0 process(input_slot=0,station=0) -> started +9t [T 11.48 P 7.19 B 17.32]
t=616 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=30) [T 11.19 P 6.71 B 17.19]
t=630 A0 observe() -> ok +13t [T 10.88 P 6.20 B 17.04]
t=642 A0 deposit(target=0,slot=1) -> success +12t [T 13.57 P 5.69 B 16.90]
t=654 A1 observe() -> ok +11t [T 13.30 P 5.26 B 16.78]
t=664 A1 process(input_slot=0,station=0) -> started +10t [T 13.04 P 4.83 B 16.66]
t=675 A1 observe() -> ok +10t [T 12.80 P 4.43 B 16.55]
t=685 A1 deposit(target=0,slot=1) -> success +10t [T 12.54 P 7.00 B 16.43]
t=697 A0 move_to(target_zone=1) -> pending +11t [T 12.25 P 6.53 B 16.29]
t=711 A1 move_to(target_zone=3) -> pending +13t [T 11.91 P 5.98 B 16.14]
t=723 A0 observe() -> ok +11t [T 11.65 P 5.54 B 16.02]
t=733 A0 gather(resource_node=7) -> started +10t [T 11.38 P 5.11 B 15.90]
t=743 A1 observe() -> ok +9t [T 11.17 P 4.76 B 15.80]
t=752 A1 gather(resource_node=10) -> started +9t [T 10.93 P 4.36 B 15.69]
t=765 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=31) [T 10.62 P 3.85 B 15.54]
t=780 A0 observe() -> ok +14t [T 10.28 P 3.30 B 15.39]
t=792 A0 process(input_slot=0,station=0) -> started +12t [T 9.97 P 2.79 B 15.25]
t=803 A0 observe() -> ok +10t [T 9.73 P 2.39 B 15.14]
t=813 A0 deposit(target=0,slot=1) -> success +10t [T 12.46 P 1.96 B 15.01]
t=825 A1 observe() -> ok +11t [T 12.20 P 1.53 B 14.89]
t=835 A1 move_to(target_zone=0) -> pending +10t [T 11.94 P 1.10 B 14.77]
t=847 A1 observe() -> ok +11t [T 11.67 P 0.66 B 14.65]
t=858 A1 process(input_slot=0,station=0) -> started +11t [T 11.38 P 0.19 B 14.52]
t=872 A1 observe() -> ok +13t [T 11.07 P 0.00 B 14.37]
t=884 A1 deposit(target=0,slot=1) -> success +12t [T 10.76 P 2.96 B 14.23]
t=902 A0 move_to(target_zone=1) -> pending +17t [T 10.33 P 2.25 B 14.03]
t=915 A1 move_to(target_zone=3) -> pending +12t [T 10.02 P 1.74 B 13.89]
t=930 A0 observe() -> ok +14t [T 9.68 P 1.19 B 13.73]
t=949 A0 gather(resource_node=8) -> started +19t [T 9.20 P 0.40 B 13.51]
t=965 A0 observe() -> ok +15t [T 8.84 P 0.00 B 13.35]
t=1007 A0 move_to(target_zone=0) -> pending +6t [T 7.81 P 0.00 B 12.87]
t=1020 A1 observe() -> ok +12t [T 7.52 P 0.00 B 12.74]
t=1029 A1 gather(resource_node=10) -> started +9t [T 7.28 P 0.00 B 12.63]
t=1042 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=34) [T 6.97 P 0.00 B 12.49]
t=1052 A0 observe() -> ok +9t [T 6.75 P 0.00 B 12.39]
t=1065 A0 observe() -> ok +13t [T 6.44 P 0.00 B 12.24]
t=1073 A0 deposit(target=0,slot=1) -> success +8t [T 6.22 P 0.00 B 14.14]
t=1083 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=53) [T 5.98 P 0.00 B 14.03]
t=1093 A1 observe() -> ok +9t [T 5.77 P 0.00 B 13.93]
t=1109 A1 observe() -> ok +16t [T 5.38 P 0.00 B 13.76]
t=1122 A1 process(input_slot=0,station=0) -> started +13t [T 5.05 P 0.00 B 13.60]
t=1132 A1 observe() -> ok +9t [T 4.83 P 0.00 B 13.50]
t=1139 A1 observe() -> ok +7t [T 4.66 P 0.00 B 13.43]
t=1147 A1 observe() -> ok +8t [T 4.47 P 0.00 B 13.34]
t=1155 A1 deposit(target=0,slot=1) -> success +8t [T 4.26 P 2.96 B 13.24]
t=1166 A0 move_to(target_zone=1) -> pending +10t [T 3.99 P 2.53 B 13.12]
t=1174 A1 move_to(target_zone=3) -> pending +7t [T 3.80 P 2.21 B 13.03]
t=1185 A0 observe() -> ok +10t [T 3.56 P 1.82 B 12.92]
t=1193 A0 gather(resource_node=7) -> started +8t [T 3.34 P 1.46 B 12.82]
t=1203 A1 observe() -> ok +9t [T 3.13 P 1.11 B 12.72]
t=1212 A0 observe() -> ok +9t [T 2.91 P 0.76 B 12.62]
t=1228 A0 move_to(target_zone=0) -> pending +16t [T 2.50 P 0.09 B 12.43]
t=1244 A1 gather(resource_node=10) -> started +15t [T 2.12 P 0.00 B 12.26]
t=1256 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=27) [T 1.83 P 0.00 B 12.12]
t=1269 A1 observe() -> ok +12t [T 1.54 P 0.00 B 11.99]
t=1280 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=23) [T 4.26 P 0.00 B 11.86]
t=1290 A1 move_to(target_zone=0) -> pending +9t [T 4.02 P 0.00 B 11.75]
t=1301 A1 observe() -> ok +10t [T 3.78 P 0.00 B 11.64]
t=1309 A1 process(input_slot=0,station=0) -> started +8t [T 3.56 P 0.00 B 11.54]
t=1320 A1 observe() -> ok +10t [T 3.32 P 0.00 B 11.43]
t=1329 A1 observe() -> ok +9t [T 3.10 P 0.00 B 11.33]
t=1338 A1 deposit(target=0,slot=1) -> success +9t [T 2.86 P 2.96 B 11.22]
t=1349 A0 move_to(target_zone=1) -> pending +10t [T 2.60 P 2.53 B 11.10]
t=1358 A1 move_to(target_zone=3) -> pending +8t [T 2.38 P 2.17 B 11.00]
t=1369 A0 observe() -> ok +10t [T 2.14 P 1.78 B 10.89]
t=1379 A0 gather(resource_node=7) -> started +10t [T 1.88 P 1.35 B 10.77]
t=1389 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=30) [T 1.64 P 0.95 B 10.65]
t=1403 A0 observe() -> ok +13t [T 1.33 P 0.44 B 10.51]
t=1412 A0 move_to(target_zone=0) -> pending +9t [T 1.09 P 0.05 B 10.40]
t=1423 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=33) [T 0.82 P 0.00 B 10.28]
t=1434 A0 observe() -> ok +10t [T 0.58 P 0.00 B 10.17]
t=1447 A0 process(input_slot=0,station=0) -> started +13t [T 0.25 P 0.00 B 10.01]
t=1461 A0 observe() -> ok +13t [T 0.00 P 0.00 B 9.87]
t=1471 A0 observe() -> ok +10t [T 0.00 P 0.00 B 9.76]
t=1480 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 9.65]
t=1495 A1 observe() -> ok +14t [T 2.64 P 0.00 B 9.50]
t=1506 A1 process(input_slot=0,station=0) -> started +11t [T 2.35 P 0.00 B 9.36]
t=1523 A1 observe() -> ok +16t [T 1.97 P 0.00 B 9.19]
t=1538 A1 observe() -> ok +15t [T 1.61 P 0.00 B 9.02]
t=1554 A1 deposit(target=0,slot=1) -> success +16t [T 1.20 P 2.96 B 8.83]
t=1571 A0 move_to(target_zone=1) -> pending +16t [T 0.79 P 2.29 B 8.65]
t=1584 A1 move_to(target_zone=1) -> pending +12t [T 0.48 P 1.78 B 8.50]
t=1597 A0 observe() -> ok +12t [T 0.19 P 1.31 B 8.37]
t=1611 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.72 B 8.20]
t=1631 A1 gather(resource_node=8) -> started +19t STALE(arrival_bet,age=46) [T 0.00 P 0.00 B 7.98]
t=1645 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=33) [T 0.00 P 0.00 B 7.83]
