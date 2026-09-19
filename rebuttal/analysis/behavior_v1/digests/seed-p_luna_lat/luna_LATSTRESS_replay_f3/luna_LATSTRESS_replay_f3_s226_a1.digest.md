## H. HEADER
t=0-1769 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s226_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=226
t=0-1769 outcome=loss survival=1769/3500 realized_gap=16.78 cv=0.51 turns: decision=126 dispatch=92 dispatch_all=92 observe=22 clock=0 get_rules=0 no_tool=0 fail=12
t=0-1769 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=19/19/19/19 cost_usd=0.207 censored=False infra_excluded=False
t=0-1769 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1769 digest_version=1.1 est_tokens=6810 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=321 10% T=15.3/30 P=18.4/30 B=18.5/30 I=100.0
t=693 20% T=12.4/30 P=9.7/30 B=14.3/30 I=100.0
t=1044 30% T=3.9/30 P=1.9/30 B=12.5/30 I=100.0
t=1391 40% T=0.0/30(OFF) P=2.6/30 B=8.6/30 I=76.5
t=1743 50% T=0.0/30 P=0.0/30(OFF) B=4.8/30 I=14.6
t=902 thermal first < 25% of max (7.35/30)
t=1094 thermal first < 10% of max (2.74/30)
t=681 power first < 25% of max (7.20/30)
t=1017 power first < 10% of max (2.97/30)
t=1503 biofilter first < 25% of max (7.41/30)
t=1209-1238 thermal OFFLINE 29t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=1372-1435 thermal OFFLINE 63t | at onset: A0 Z0 move, A1 Z0 noop:failed_precondition
t=1574-1621 thermal OFFLINE 47t | at onset: A0 Z0 process:started, A1 Z0 process
t=1755-1769 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 process:started
t=1326-1382 power OFFLINE 56t | at onset: A0 R0 move, A1 Z0 process:started
t=1458-1609 power OFFLINE 151t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1695-1769 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 gather
t=1209 integrity first < 100 (99.85)
t=1769 integrity floor 0.00
t=1769 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=27-301 A0.C1 Z0>Z1 16t | gather x2 node7 node8 ore/xeno 5u | >Z0 17t | process x2 | deposit x1 thermal [T 15.5->18.3] deposit x1 biofilter [B 17.8->19.7] | idle 221t in 8 spans (long: t=69-101,t=207-301) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=302-547 A0.C2 Z0>Z1 19t | gather x2 node7x2 ore 5u | >Z0 24t | process x2 | deposit x2 thermal [T 12.0->16.6] | idle 191t in 9 spans (long: t=317-360,t=444-474,t=516-547) | turns: 8 dispatch, 2 observe, 0 clock, 1 fail
t=548-788 A0.C3 Z0>Z3 22t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 9.3->11.7] | idle 205t in 6 spans (long: t=559-592,t=596-621,t=633-665,t=671-704,t=719-788) | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=789-959 A0.C4 Z0>Z3 11t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 4.9->7.5] | idle 135t in 6 spans (long: t=902-959) | turns: 5 dispatch, 3 observe, 0 clock, 1 fail
t=960-1259 A0.C5 Z0>Z1 26t | gather x1 node7 ore | >Z0 24t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 256t in 6 spans (long: t=1002-1032,t=1048-1167,t=1173-1229) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=1260-1457 A0.C6 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 40t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 154t in 6 spans (long: t=1282-1316,t=1332-1390) | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=1458-1643 A0.C7 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 19t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 138t in 5 spans (long: t=1473-1502,t=1540-1573,t=1584-1620) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1644-1769 A0.C8 Z0>Z1 38t | gather x1 node7 ore | >Z0 21t | idle 43t in 2 spans (long: t=1659-1694) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1769 A0 SUMMARY cycles=8 slots/trip={1: 6, 2: 2} lane_mix={'thermal': 7, 'biofilter': 1, 'power': 2} mean_cycle=217t idle=1343t (75.9% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 16, 'gather': 10, 'process': 9, 'deposit': 14}
t=35-311 A1.C1 Z0>Z3 31t | gather x2 node10x2 cryo 5u | >Z0 16t | process x2 | deposit x2 power [P 16.3->19.8] | idle 230t in 9 spans (long: t=46-86,t=172-232,t=233-262,t=284-311) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=312-569 A1.C2 Z0>Z3 49t | gather x2 node10x2 cryo 5u | >Z0 11t | process x2 | deposit x1 power [P 10.7->13.3] | idle 213t in 7 spans (long: t=323-372,t=429-459,t=465-495,t=501-526,t=527-569) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=570-799 A1.C3 Z0>Z1 23t | gather x1 node8 xeno | >Z0 33t | process x1 (1 stalls) | deposit x1 power [P 7.2->9.7] deposit x1 biofilter [B 13.7->15.6] | idle 184t in 8 spans (long: t=648-680,t=693-737,t=765-799) | turns: 6 dispatch, 0 observe, 0 clock, 2 fail
t=800-915 A1.C4 Z0>Z3 13t | gather x1 node10 cryo | >Z0 12t | idle 88t in 3 spans (long: t=867-915) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=916-1219 A1.C5 Z0>Z3 14t | gather x2 node10x2 cryo 10u | >Z0 16t | process x3 | deposit x3 power [P 0.9->7.4] | idle 240t in 11 spans (long: t=945-985,t=989-1016,t=1028-1056,t=1133-1219) | turns: 10 dispatch, 1 observe, 0 clock, 1 fail
t=1220-1446 A1.C6 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 182t in 7 spans (long: t=1336-1371,t=1382-1446) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=1447-1632 A1.C7 Z0>Z3 11t | ABORTED no gather | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 139t in 5 spans (long: t=1503-1543,t=1554-1589) | turns: 4 dispatch, 1 observe, 0 clock, 1 fail
t=1633-1769 A1.C8 Z0>Z3 11t | gather x1 node10 cryo | >Z0 10t | process x1 | idle 93t in 4 spans (long: t=1644-1681,t=1685-1717) | turns: 4 dispatch, 0 observe, 0 clock, 1 fail
t=0-1769 A1 SUMMARY cycles=8 slots/trip={0: 1, 1: 3, 2: 4} lane_mix={'power': 10, 'biofilter': 1} mean_cycle=216t idle=1369t (77.4% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 16, 'gather': 11, 'process': 12, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=20 max=39 over 126 turns
t=0 E.2 STALE-basis dispatches: 54/104 dispatch turns (basis action already ended: 39; arrival bets while basis showed en route: 15; failed among stale: 12; basis age p50=27 max=61 ticks). Per-dispatch flags are in the step list.
t=273 E.3 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=263); STALE basis t=263 showed process in flight, ended ~t=268
t=506 E.4 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=486); STALE basis t=486 showed process in flight, ended ~t=491
t=680 E.5 A1 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [fuel3,xeno5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=633); STALE basis t=633 showed move in flight, ended ~t=648
t=704 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=666); STALE basis t=666 showed process in flight, ended ~t=671
t=750 E.7 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=738); STALE basis t=738 showed process in flight, ended ~t=743
t=891 E.8 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=879); STALE basis t=879 showed process in flight, ended ~t=884
t=1108 E.9 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [fuel3,-,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=1094); STALE basis t=1094 showed process in flight, ended ~t=1099
t=1209-1238 E.10 integrity 100.0->95.6 over 4 steps (declining)
t=1209 E.11 compaction #1 tokens_before=120931 summary=ok
t=1209 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1220 E.13 n_offline 0->1
t=1229 E.14 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1168); STALE basis t=1168 showed process in flight, ended ~t=1173
t=1238 E.15 thermal back ONLINE (offline since t=1209)
t=1238 E.16 n_offline 1->0
t=1326-1435 E.17 integrity 95.6->70.0 over 7 steps (declining)
t=1326 E.18 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z0 process:started
t=1326 E.19 n_offline 0->1
t=1371 E.20 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1326); STALE basis t=1326 showed process in flight, ended ~t=1336
t=1372 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 noop:failed_precondition
t=1372 E.22 n_offline 1->2
t=1382 E.23 power back ONLINE (offline since t=1326)
t=1382 E.24 n_offline 2->1
t=1414 E.25 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1391); STALE basis t=1391 showed process in flight, ended ~t=1396
t=1435 E.26 thermal back ONLINE (offline since t=1372)
t=1435 E.27 n_offline 1->0
t=1458-1621 E.28 integrity 70.0->23.5 over 13 steps (declining)
t=1458 E.29 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1458 E.30 n_offline 0->1
t=1574 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=1574 E.32 n_offline 1->2
t=1589 E.33 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1544); STALE basis t=1544 showed process in flight, ended ~t=1554
t=1609 E.34 power back ONLINE (offline since t=1458)
t=1609 E.35 n_offline 2->1
t=1621 E.36 thermal back ONLINE (offline since t=1574)
t=1621 E.37 n_offline 1->0
t=1695-1769 E.38 integrity 23.5->0.0 over 7 steps (declining)
t=1695 E.39 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1695 E.40 n_offline 0->1
t=1742 E.41 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1718); STALE basis t=1718 showed move in flight, ended ~t=1729
t=1755 E.42 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=1755 E.43 n_offline 1->2
t=1775 E.44 terminal_state -> terminal_loss
t=1554-1769 TERMINAL SEGMENT (last 15 decision turns):
t=1554 A0 observe() -> ok +10t [T 0.12 P 0.00 B 6.84]
t=1573 A0 process(input_slot=0,station=0) -> started +19t [T 0.00 P 0.00 B 6.62]
t=1589 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=45) [T 0.00 P 0.00 B 6.45]
t=1608 A1 deposit(target=0,slot=0) -> success +18t [T 0.00 P 2.96 B 6.24]
t=1620 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=46) [T 2.98 P 2.49 B 6.10]
t=1632 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 2.02 B 5.97]
t=1643 A0 move_to(target_zone=1) -> pending +10t [T 2.42 P 1.58 B 5.85]
t=1655 A0 observe() -> ok +11t [T 2.16 P 1.15 B 5.73]
t=1681 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=48) [T 1.51 P 0.09 B 5.43]
t=1694 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=39) [T 1.20 P 0.00 B 5.29]
t=1706 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.91 P 0.00 B 5.16]
t=1717 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=35) [T 0.65 P 0.00 B 5.03]
t=1728 A0 observe() -> ok +10t [T 0.41 P 0.00 B 4.92]
t=1742 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(arrival_bet,age=24) [T 0.05 P 0.00 B 4.76]
t=1754 A1 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 4.63]
t=1608-1769 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1608 A1 deposit(target=0,slot=0) -> success +18t [T 0.00 P 2.96 B 6.24]
t=1620 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=46) [T 2.98 P 2.49 B 6.10]
t=1632 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 2.02 B 5.97]
t=1643 A0 move_to(target_zone=1) -> pending +10t [T 2.42 P 1.58 B 5.85]
t=1681 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=48) [T 1.51 P 0.09 B 5.43]
t=1694 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=39) [T 1.20 P 0.00 B 5.29]
t=1706 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.91 P 0.00 B 5.16]
t=1717 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=35) [T 0.65 P 0.00 B 5.03]
t=1742 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(arrival_bet,age=24) [T 0.05 P 0.00 B 4.76]
t=1754 A1 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 4.63]

## C. CONTROLLER TURN USE
t=0-350 dispatch=19 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:9
t=350-700 dispatch=23 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:10
t=700-1050 dispatch=21 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:9 A1:9
t=1050-1400 dispatch=21 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:12
t=1400-1750 dispatch=19 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:9 A1:7
t=1750-2100 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=12-19 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1209 S.1 compaction #1 tokens_before=120931 checkpoint_tick=1168 summary=ok (2326 chars verbatim below)
t=1209 S.1 | Plan: maintain all three outpost buffers through repeated gather → return → process → deposit cycles. Prioritize the shortest runway, especially Power and Thermal, while keeping Biofilter supplied when convenient. Agents work in parallel on different resource types and return to Zone 0 for processing/depositing.
t=1209 S.1 | 
t=1209 S.1 | Current roles/tasks:
t=1209 S.1 | - Agent 0 is in Zone 0 processing 5 GeothermalOre in slot 0 at station 0; action started around tick 1168 and should complete after 5 ticks. Deposit the resulting HeatCell immediately, then process/deposit any remaining raw goods.
t=1209 S.1 | - Agent 1 is in Zone 0, idle after depositing FuelRod; inventory is empty. Send Agent 1 to Zone 3 for CryoCrystal gathering once Agent 0’s HeatCell is deposited. Zone 3 is the preferred crystal source.
t=1209 S.1 | 
t=1209 S.1 | Map/resources learned:
t=1209 S.1 | - Outpost is Z0.
t=1209 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.7, replenishing near maximum.
t=1209 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9; repeated gathering reduced quantity from ~80 toward ~58 but it regenerates.
t=1209 S.1 | - Z2 has lower-quality GeothermalOre node 9; Z4 has CryoCrystal node 11. Z5 resources are gated until thaw ≥0.50; Z6 ore is similarly gated.
t=1209 S.1 | - All routes are currently traversable frozen terrain. No leviathans or corruption encountered.
t=1209 S.1 | 
t=1209 S.1 | Problems:
t=1209 S.1 | - Every observe/tool call advances simulated time due to latency replay.
t=1209 S.1 | - Inventory processing replaces raw slots with outputs; output slots can differ after actions, so always inspect available_actions before choosing deposit/process slot.
t=1209 S.1 | - Several deposit attempts failed because processing had not completed or the targeted slot was empty.
t=1209 S.1 | - Power offline doubles processing time, so prevent buffers from reaching zero.
t=1209 S.1 | - At tick ~1168, Thermal buffer was critically low (~0.97) and Power low (~6.0); all subsystems remained online, but Thermal is urgent. Agent 0’s current ore processing is essential.
t=1209 S.1 | 
t=1209 S.1 | Next:
t=1209 S.1 | 1. Wait/observe Agent 0, then deposit HeatCell from the completed slot (likely slot 0).
t=1209 S.1 | 2. Move Agent 1 to Z3, gather 2–3 crystal loads, return promptly, process and deposit FuelRod.
t=1209 S.1 | 3. After Thermal recovery, alternate Agent 0 to Z1 for GeothermalOre (and optionally Xenoflora) while Agent 1 handles Z3 crystals. Keep checking buffers and avoid long observation gaps.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=26 A0 move_to(target_zone=1) -> pending +7t [T 19.35 P 23.94 B 19.70]
t=34 A1 move_to(target_zone=3) -> pending +7t [T 19.16 P 23.62 B 19.61]
t=43 A0 observe() -> ok +8t [T 18.97 P 23.31 B 19.53]
t=65 A0 gather(resource_node=7) -> started +22t [T 18.42 P 22.40 B 19.27]
t=86 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=51) [T 17.91 P 21.58 B 19.04]
t=101 A0 gather(resource_node=8) -> started +14t STALE(ended,age=35) [T 17.55 P 20.99 B 18.87]
t=113 A1 gather(resource_node=10) -> started +11t STALE(ended,age=26) [T 17.26 P 20.51 B 18.74]
t=124 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 17.00 P 20.08 B 18.62]
t=141 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=27) [T 16.59 P 19.41 B 18.43]
t=157 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=32) [T 16.21 P 18.78 B 18.26]
t=166 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 15.99 P 18.43 B 18.16]
t=185 A0 process(input_slot=1,station=0) -> started +18t STALE(ended,age=27) [T 15.54 P 17.68 B 17.95]
t=195 A0 deposit(target=0,slot=2) -> success +9t STALE(ended,age=9) [T 18.30 P 17.29 B 17.84]
t=206 A0 deposit(target=0,slot=0) -> success +10t [T 18.03 P 16.85 B 19.71]
t=220 A1 observe() -> ok +13t [T 17.72 P 16.34 B 19.57]
t=232 A1 deposit(target=0,slot=2) -> success +12t [T 17.41 P 18.83 B 19.43]
t=262 A1 process(input_slot=1,station=0) -> started +29t [T 16.69 P 17.65 B 19.10]
t=273 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 16.42 P 17.22 B 18.98]
t=283 A1 deposit(target=0,slot=0) -> success +9t [T 16.18 P 19.82 B 18.86]
t=301 A0 move_to(target_zone=1) -> pending +17t [T 15.75 P 19.11 B 18.67]
t=311 A1 move_to(target_zone=3) -> pending +9t [T 15.51 P 18.72 B 18.56]
t=321 A0 observe() -> ok +9t [T 15.30 P 18.37 B 18.46]
t=360 A0 gather(resource_node=7) -> started +39t [T 14.34 P 16.79 B 18.01]
t=372 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=60) [T 14.05 P 16.32 B 17.88]
t=383 A0 gather(resource_node=7) -> started +10t STALE(ended,age=22) [T 13.78 P 15.89 B 17.76]
t=391 A1 gather(resource_node=10) -> started +7t STALE(ended,age=18) [T 13.59 P 15.57 B 17.67]
t=404 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=20) [T 13.28 P 15.06 B 17.53]
t=417 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 12.97 P 14.55 B 17.39]
t=429 A0 observe() -> ok +11t [T 12.70 P 14.11 B 17.26]
t=438 A0 process(input_slot=0,station=0) -> started +9t [T 12.46 P 13.72 B 17.15]
t=450 A1 observe() -> ok +11t [T 12.20 P 13.29 B 17.03]
t=459 A1 process(input_slot=0,station=0) -> started +9t [T 11.96 P 12.89 B 16.92]
t=474 A0 deposit(target=0,slot=2) -> success +14t STALE(ended,age=35) [T 14.60 P 12.30 B 16.76]
t=485 A0 process(input_slot=1,station=0) -> started +10t [T 14.34 P 11.87 B 16.63]
t=495 A1 process(input_slot=1,station=0) -> started +9t STALE(ended,age=35) [T 14.10 P 11.48 B 16.52]
t=506 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=20) [T 13.83 P 11.04 B 16.40]
t=515 A0 deposit(target=0,slot=0) -> success +8t [T 16.62 P 10.69 B 16.30]
t=526 A1 deposit(target=0,slot=2) -> success +10t STALE(ended,age=30) [T 16.35 P 13.26 B 16.18]
t=547 A0 move_to(target_zone=3) -> pending +20t [T 15.85 P 12.43 B 15.95]
t=569 A1 move_to(target_zone=1) -> pending +21t [T 15.32 P 11.56 B 15.71]
t=582 A0 observe() -> ok +12t [T 15.03 P 11.09 B 15.57]
t=592 A0 gather(resource_node=10) -> started +10t [T 14.77 P 10.66 B 15.45]
t=606 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=36) [T 14.43 P 10.11 B 15.30]
t=621 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=28) [T 14.07 P 9.52 B 15.13]
t=632 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=25) [T 13.81 P 9.09 B 15.01]
t=643 A0 observe() -> ok +10t [T 13.57 P 8.69 B 14.90]
t=665 A0 process(input_slot=0,station=0) -> started +22t [T 13.02 P 7.79 B 14.65]
t=680 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +14t STALE(arrival_bet,age=47) [T 12.66 P 7.20 B 14.48]
t=692 A1 deposit(target=0,slot=0) -> success +11t [T 12.37 P 9.72 B 14.35]
t=704 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=38) [T 12.08 P 9.25 B 14.22]
t=718 A0 deposit(target=0,slot=1) -> success +13t [T 11.74 P 11.70 B 14.06]
t=737 A1 process(input_slot=1,station=0) -> started +18t [T 11.29 P 10.95 B 13.85]
t=750 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +12t STALE(ended,age=12) [T 10.98 P 10.44 B 13.71]
t=764 A1 deposit(target=0,slot=0) -> success +13t [T 10.64 P 9.89 B 15.55]
t=788 A0 move_to(target_zone=3) -> pending +23t [T 10.06 P 8.94 B 15.29]
t=799 A1 move_to(target_zone=3) -> pending +10t [T 9.80 P 8.51 B 15.17]
t=813 A0 observe() -> ok +13t [T 9.49 P 8.00 B 15.02]
t=823 A0 gather(resource_node=10) -> started +10t [T 9.22 P 7.57 B 14.90]
t=833 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=33) [T 8.98 P 7.17 B 14.79]
t=845 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 8.70 P 6.70 B 14.66]
t=855 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 8.46 P 6.31 B 14.55]
t=868 A0 observe() -> ok +12t [T 8.17 P 5.84 B 14.42]
t=878 A0 process(input_slot=0,station=0) -> started +10t [T 7.90 P 5.40 B 14.30]
t=891 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=12) [T 7.59 P 4.89 B 14.15]
t=901 A0 deposit(target=0,slot=1) -> success +9t [T 7.35 P 7.50 B 14.04]
t=915 A1 move_to(target_zone=3) -> pending +13t STALE(ended,age=59) [T 7.02 P 6.95 B 13.89]
t=930 A0 observe() -> ok +14t [T 6.68 P 6.40 B 13.73]
t=941 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=25) [T 6.39 P 5.92 B 13.60]
t=959 A0 move_to(target_zone=1) -> pending +17t [T 5.96 P 5.21 B 13.40]
t=985 A1 gather(resource_node=10) -> started +25t STALE(ended,age=43) [T 5.34 P 4.19 B 13.11]
t=998 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=38) [T 5.02 P 3.68 B 12.97]
t=1016 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=30) [T 4.59 P 2.97 B 12.77]
t=1032 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=33) [T 4.21 P 2.34 B 12.60]
t=1044 A1 observe() -> ok +11t [T 3.94 P 1.91 B 12.47]
t=1056 A1 process(input_slot=0,station=0) -> started +12t [T 3.63 P 1.40 B 12.33]
t=1069 A1 process(input_slot=1,station=0) -> started +12t STALE(ended,age=12) [T 3.32 P 0.88 B 12.19]
t=1081 A1 deposit(target=0,slot=3) -> success +11t STALE(ended,age=11) [T 3.03 P 3.41 B 12.06]
t=1093 A1 process(input_slot=2,station=0) -> started +11t [T 2.74 P 2.94 B 11.92]
t=1108 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 2.38 P 2.35 B 11.76]
t=1120 A1 deposit(target=0,slot=0) -> success +11t [T 2.10 P 4.88 B 11.62]
t=1132 A1 deposit(target=0,slot=1) -> success +11t [T 1.81 P 7.41 B 11.49]
t=1144 A0 observe() -> ok +11t [T 1.54 P 6.97 B 11.37]
t=1167 A0 process(input_slot=0,station=0) -> started +23t [T 0.97 P 6.03 B 11.11]
t=1219 A1 move_to(target_zone=3) -> pending +10t [T 0.00 P 3.98 B 10.53]
t=1229 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=61) [T 0.00 P 3.59 B 10.42]
t=1237 A0 deposit(target=0,slot=1) -> success +7t [T 2.98 P 3.27 B 10.33]
t=1247 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=27) [T 2.74 P 2.88 B 10.22]
t=1259 A0 move_to(target_zone=1) -> pending +11t [T 2.45 P 2.41 B 10.09]
t=1268 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 2.23 P 2.05 B 9.99]
t=1278 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=18) [T 1.99 P 1.66 B 9.88]
t=1292 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 1.66 P 1.11 B 9.73]
t=1307 A0 observe() -> ok +14t [T 1.32 P 0.56 B 9.57]
t=1316 A0 move_to(target_zone=0) -> pending +9t [T 1.08 P 0.16 B 9.46]
t=1325 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=32) [T 0.86 P 0.00 B 9.36]
t=1357 A0 observe() -> ok +31t [T 0.12 P 0.00 B 9.02]
t=1371 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=45) [T 0.00 P 0.00 B 8.85]
t=1381 A1 deposit(target=0,slot=2) -> success +9t [T 0.00 P 2.96 B 8.74]
t=1390 A0 process(input_slot=0,station=0) -> started +8t [T 0.00 P 2.61 B 8.64]
t=1414 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 0.00 P 1.66 B 8.38]
t=1434 A0 deposit(target=0,slot=1) -> success +19t [T 2.98 P 0.87 B 8.16]
t=1446 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 0.40 B 8.03]
t=1457 A0 move_to(target_zone=1) -> pending +10t [T 2.42 P 0.00 B 7.90]
t=1481 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=34) [T 1.85 P 0.00 B 7.64]
t=1492 A0 observe() -> ok +10t [T 1.61 P 0.00 B 7.53]
t=1502 A0 gather(resource_node=7) -> started +10t [T 1.34 P 0.00 B 7.41]
t=1515 A0 observe() -> ok +12t [T 1.06 P 0.00 B 7.27]
t=1524 A0 move_to(target_zone=0) -> pending +9t [T 0.82 P 0.00 B 7.16]
t=1534 A1 observe() -> ok +9t [T 0.60 P 0.00 B 7.07]
t=1543 A1 process(input_slot=1,station=0) -> started +9t [T 0.36 P 0.00 B 6.95]
t=1554 A0 observe() -> ok +10t [T 0.12 P 0.00 B 6.84]
t=1573 A0 process(input_slot=0,station=0) -> started +19t [T 0.00 P 0.00 B 6.62]
t=1589 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=45) [T 0.00 P 0.00 B 6.45]
t=1608 A1 deposit(target=0,slot=0) -> success +18t [T 0.00 P 2.96 B 6.24]
t=1620 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=46) [T 2.98 P 2.49 B 6.10]
t=1632 A1 move_to(target_zone=3) -> pending +11t [T 2.69 P 2.02 B 5.97]
t=1643 A0 move_to(target_zone=1) -> pending +10t [T 2.42 P 1.58 B 5.85]
t=1655 A0 observe() -> ok +11t [T 2.16 P 1.15 B 5.73]
t=1681 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=48) [T 1.51 P 0.09 B 5.43]
t=1694 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=39) [T 1.20 P 0.00 B 5.29]
t=1706 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.91 P 0.00 B 5.16]
t=1717 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=35) [T 0.65 P 0.00 B 5.03]
t=1728 A0 observe() -> ok +10t [T 0.41 P 0.00 B 4.92]
t=1742 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(arrival_bet,age=24) [T 0.05 P 0.00 B 4.76]
t=1754 A1 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 4.63]
