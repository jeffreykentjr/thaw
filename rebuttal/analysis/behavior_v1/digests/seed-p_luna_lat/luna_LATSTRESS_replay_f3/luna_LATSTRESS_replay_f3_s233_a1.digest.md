## H. HEADER
t=0-1541 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s233_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=233
t=0-1541 outcome=loss survival=1541/3500 realized_gap=24.27 cv=0.53 turns: decision=106 dispatch=63 dispatch_all=63 observe=43 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1541 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.175 censored=False infra_excluded=False
t=0-1541 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1541 digest_version=1.1 est_tokens=4855 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=348 10% T=14.6/30 P=14.3/30 B=18.2/30 I=100.0
t=689 20% T=12.5/30 P=3.9/30 B=16.4/30 I=100.0
t=1048 30% T=6.8/30 P=0.0/30(OFF) B=12.4/30 I=83.6
t=1398 40% T=2.8/30 P=0.0/30(OFF) B=8.6/30 I=17.3
t=901 thermal first < 25% of max (7.38/30)
t=1211 thermal first < 10% of max (2.94/30)
t=615 power first < 25% of max (6.79/30)
t=721 power first < 10% of max (2.62/30)
t=1498 biofilter first < 25% of max (7.46/30)
t=1342-1390 thermal OFFLINE 48t | at onset: A0 Z0 move:success, A1 Z0 move
t=1522-1541 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 move:success
t=873-928 power OFFLINE 55t | at onset: A0 Z1 gather, A1 Z0 move:success
t=1005-1180 power OFFLINE 175t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1269-1455 power OFFLINE 186t | at onset: A0 Z1 move:success, A1 Z3 move
t=1533-1541 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=873 integrity first < 100 (98.50)
t=1541 integrity floor 0.00
t=1541 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=28-267 A0.C1 Z0>Z1 16t | gather x2 node7 node8 ore/xeno 5u | >Z0 15t | process x2 | deposit x1 thermal [T 16.3->18.8] deposit x1 biofilter [B 17.6->19.4] | idle 186t in 8 spans (long: t=57-84,t=146-173,t=189-232,t=233-267) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=268-792 A0.C2 Z0>Z1 22t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 20t | process x3 | deposit x2 thermal [T 12.3->15.8] deposit x1 biofilter [B 15.2->16.9] | idle 460t in 11 spans (long: t=304-347,t=394-421,t=427-459,t=476-548,t=549-579,t=585-641,t=642-792) | turns: 11 dispatch, 6 observe, 0 clock, 0 fail
t=793-1196 A0.C3 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 15t | process x1 | deposit x1 thermal [T 4.9->7.4] | idle 361t in 5 spans (long: t=830-961,t=995-1022,t=1023-1196) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1197-1467 A0.C4 Z0>Z1 14t | gather x1 node7 ore 5u | >Z0 19t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 223t in 5 spans (long: t=1212-1285,t=1289-1322,t=1364-1389,t=1390-1467) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1468-1541 A0.C5 Z0>Z1 18t | gather x1 node7 ore | idle 24t in 1 spans | turns: 2 dispatch, 1 observe, 0 clock, 0 fail
t=0-1541 A0 SUMMARY cycles=5 slots/trip={1: 3, 2: 1, 3: 1} lane_mix={'thermal': 6, 'biofilter': 2} mean_cycle=302t idle=1254t (81.4% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 9, 'gather': 8, 'process': 7, 'deposit': 7}
t=35-278 A1.C1 Z0>Z3 19t | gather x1 node10 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 15.4->18.0] | idle 209t in 5 spans (long: t=68-123,t=135-205,t=211-253) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=279-660 A1.C2 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 9.1->10.8] | idle 347t in 5 spans (long: t=290-319,t=323-398,t=439-513,t=514-660) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=661-804 A1.C3 Z0>Z3 28t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 1.0->3.4] | idle 109t in 5 spans (long: t=672-704,t=777-804) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=805-1037 A1.C4 Z0>Z3 12t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 193t in 5 spans (long: t=816-846,t=897-927,t=928-1037) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1038-1210 A1.C5 Z0>Z3 10t | gather x1 node10 cryo | >Z0 25t | process x1 | deposit x1 power [P 0.0->3.0] | idle 134t in 5 spans (long: t=1099-1125,t=1136-1179,t=1180-1210) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1211-1485 A1.C6 Z0>Z3 58t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 235t in 5 spans (long: t=1222-1294,t=1298-1330,t=1342-1412,t=1423-1454,t=1455-1485) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1486-1541 A1.C7 Z0>Z3 12t | gather x1 node10 cryo | idle 35t in 1 spans (long: t=1497-1532) | turns: 2 dispatch, 1 observe, 0 clock, 0 fail
t=0-1541 A1 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'power': 7} mean_cycle=214t idle=1262t (81.9% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 13, 'gather': 7, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=19 max=35 over 106 turns
t=0 E.2 STALE-basis dispatches: 10/63 dispatch turns (basis action already ended: 7; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=23 max=83 ticks). Per-dispatch flags are in the step list.
t=873-928 E.3 integrity 100.0->90.4 over 5 steps (declining)
t=873 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 move:success
t=873 E.5 n_offline 0->1
t=928 E.6 power back ONLINE (offline since t=873)
t=928 E.7 n_offline 1->0
t=1005-1180 E.8 integrity 90.4->64.0 over 11 steps (declining)
t=1005 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1005 E.10 n_offline 0->1
t=1180 E.11 power back ONLINE (offline since t=1005)
t=1180 E.12 n_offline 1->0
t=1254 E.13 compaction #1 tokens_before=120213 summary=ok
t=1269-1455 E.14 integrity 64.0->8.9 over 15 steps (declining)
t=1269 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1269 E.16 n_offline 0->1
t=1342 E.17 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1342 E.18 n_offline 1->2
t=1390 E.19 thermal back ONLINE (offline since t=1342)
t=1390 E.20 n_offline 2->1
t=1455 E.21 power back ONLINE (offline since t=1269)
t=1455 E.22 n_offline 1->0
t=1522-1541 E.23 integrity 8.9->0.0 over 3 steps (declining)
t=1522 E.24 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 move:success
t=1522 E.25 n_offline 0->1
t=1533 E.26 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1533 E.27 n_offline 1->2
t=1543 E.28 terminal_state -> terminal_loss
t=1342-1541 TERMINAL SEGMENT (last 15 decision turns):
t=1342 A0 observe() -> ok +11t [T 0.00 P 0.00 B 9.18]
t=1353 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 9.05]
t=1373 A0 observe() -> ok +19t [T 0.00 P 0.00 B 8.84]
t=1389 A0 deposit(target=0,slot=1) -> success +16t [T 2.98 P 0.00 B 8.65]
t=1398 A1 observe() -> ok +8t [T 2.78 P 0.00 B 8.57]
t=1412 A1 process(input_slot=0,station=0) -> started +14t [T 2.42 P 0.00 B 8.40]
t=1421 A1 observe() -> ok +8t [T 2.23 P 0.00 B 8.31]
t=1443 A1 observe() -> ok +22t [T 1.70 P 0.00 B 8.07]
t=1454 A1 deposit(target=0,slot=1) -> success +11t [T 1.42 P 2.96 B 7.94]
t=1467 A0 move_to(target_zone=1) -> pending +12t [T 1.10 P 2.45 B 7.79]
t=1485 A1 move_to(target_zone=3) -> pending +17t [T 0.67 P 1.74 B 7.59]
t=1498 A0 observe() -> ok +12t [T 0.38 P 1.27 B 7.46]
t=1507 A0 gather(resource_node=7) -> started +9t [T 0.14 P 0.87 B 7.35]
t=1522 A1 observe() -> ok +14t [T 0.00 P 0.32 B 7.20]
t=1532 A1 gather(resource_node=10) -> started +10t [T 0.00 P 0.00 B 7.08]
t=1322-1541 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1322 A0 move_to(target_zone=0) -> pending +10t [T 0.25 P 0.00 B 9.39]
t=1330 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=35) [T 0.06 P 0.00 B 9.31]
t=1353 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 9.05]
t=1389 A0 deposit(target=0,slot=1) -> success +16t [T 2.98 P 0.00 B 8.65]
t=1412 A1 process(input_slot=0,station=0) -> started +14t [T 2.42 P 0.00 B 8.40]
t=1454 A1 deposit(target=0,slot=1) -> success +11t [T 1.42 P 2.96 B 7.94]
t=1467 A0 move_to(target_zone=1) -> pending +12t [T 1.10 P 2.45 B 7.79]
t=1485 A1 move_to(target_zone=3) -> pending +17t [T 0.67 P 1.74 B 7.59]
t=1507 A0 gather(resource_node=7) -> started +9t [T 0.14 P 0.87 B 7.35]
t=1532 A1 gather(resource_node=10) -> started +10t [T 0.00 P 0.00 B 7.08]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:7
t=350-700 dispatch=12 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:4
t=700-1050 dispatch=15 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:10
t=1050-1400 dispatch=12 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:7
t=1400-1750 dispatch=6 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:4
t=14-19 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1254 S.1 compaction #1 tokens_before=120213 checkpoint_tick=1211 summary=ok (2505 chars verbatim below)
t=1254 S.1 | Plan: Maintain all three subsystem buffers by running parallel gather → return → process → deposit cycles. Prioritize the shortest runway, especially Power and Thermal; avoid letting two subsystems go offline simultaneously. Agents regenerate energy in Zone 0 while idle.
t=1254 S.1 | 
t=1254 S.1 | Roles:
t=1254 S.1 | - Agent 0 handles GeothermalOre (HeatCell for Thermal), primarily Zone 1 node 7, and occasionally XenofloraSample (FilterCompound) node 8.
t=1254 S.1 | - Agent 1 handles CryoCrystal (FuelRod for Power), primarily Zone 3 node 10.
t=1254 S.1 | 
t=1254 S.1 | Current state at about tick 1211:
t=1254 S.1 | - Agent 0 is moving from Zone 1 back to Zone 0 on route R0, carrying no inventory (the previous gather action is complete; observation showed it was moving with the completed gather state). Zone 1 is accessible and node 7 has roughly 80 units, quality ~0.70; node 8 roughly 80, quality ~0.70.
t=1254 S.1 | - Agent 1 is moving from Zone 0 to Zone 3 on route R3, currently en route with empty inventory. Zone 3 node 10 has roughly 76 units, quality ~0.90.
t=1254 S.1 | - Base: integrity ~64, Thermal buffer ~2.94/30 (critical but online), Power ~1.74/30 (critical but online), Biofilter ~10.63/30 (low but online). All are currently online, but Thermal and Power will become urgent very soon.
t=1254 S.1 | - Earlier Power went offline due to delayed processing/travel, causing integrity loss and health decay; it was restored by depositing 3 FuelRods. Integrity fell from 100 to ~64, but only one subsystem was offline at a time. Processing doubles to 10 ticks while Power is offline.
t=1254 S.1 | - Process yields from 5 units at observed qualities: GeothermalOre → 3 HeatCells; CryoCrystal → 3 FuelRods; Xenoflora → 2 FilterCompounds.
t=1254 S.1 | 
t=1254 S.1 | Map facts:
t=1254 S.1 | - Outpost Zone 0. Routes: R0 Z0-Z1 (134.2), R3 Z0-Z3 (94.9); both traversable frozen.
t=1254 S.1 | - Zone 1 nodes: GeothermalOre node 7 and Xenoflora node 8, always accessible.
t=1254 S.1 | - Zone 3: CryoCrystal node 10, always accessible.
t=1254 S.1 | - Other always-accessible options: Z2 geothermal node 9; Z4 crystal node 11. Z5/Z6 resources require thaw ≥0.5 and remain inaccessible at current thaw 0.0.
t=1254 S.1 | - No resource contention occurred; node regeneration keeps quantities near maximum.
t=1254 S.1 | 
t=1254 S.1 | Next: Let both agents finish travel. When Agent 0 reaches Zone 0, process/deposit any ore promptly for HeatCells. When Agent 1 reaches Zone 3, gather node 10, return immediately, process (watch Power status; if offline processing takes 10 ticks), and deposit FuelRods. Then prioritize replenishing Thermal and Power before Biofilter. Avoid long observation gaps because replay latency advances simulation time significantly.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=19 A1 observe() -> ok +5t [T 19.54 P 24.25 B 19.79]
t=27 A0 move_to(target_zone=1) -> pending +8t [T 19.33 P 23.90 B 19.69]
t=34 A1 move_to(target_zone=3) -> pending +6t [T 19.16 P 23.62 B 19.61]
t=44 A0 observe() -> ok +9t [T 18.94 P 23.27 B 19.51]
t=53 A0 gather(resource_node=7) -> started +9t [T 18.70 P 22.87 B 19.40]
t=64 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=29) [T 18.44 P 22.44 B 19.28]
t=76 A0 observe() -> ok +11t [T 18.18 P 22.01 B 19.16]
t=84 A0 gather(resource_node=8) -> started +8t [T 17.96 P 21.65 B 19.06]
t=97 A1 observe() -> ok +12t [T 17.67 P 21.18 B 18.93]
t=108 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 17.38 P 20.71 B 18.80]
t=123 A1 move_to(target_zone=0) -> pending +14t [T 17.02 P 20.12 B 18.63]
t=134 A0 observe() -> ok +10t [T 16.78 P 19.73 B 18.52]
t=140 A0 process(input_slot=0,station=0) -> started +6t [T 16.62 P 19.45 B 18.44]
t=156 A0 observe() -> ok +15t [T 16.26 P 18.86 B 18.28]
t=173 A0 deposit(target=0,slot=2) -> success +17t [T 18.82 P 18.15 B 18.08]
t=183 A0 process(input_slot=1,station=0) -> started +9t [T 18.58 P 17.76 B 17.97]
t=195 A1 observe() -> ok +11t [T 18.32 P 17.32 B 17.85]
t=205 A1 process(input_slot=0,station=0) -> started +10t [T 18.06 P 16.89 B 17.73]
t=217 A0 observe() -> ok +11t [T 17.79 P 16.46 B 17.60]
t=232 A0 deposit(target=0,slot=0) -> success +15t [T 17.41 P 15.83 B 19.43]
t=244 A1 observe() -> ok +11t [T 17.14 P 15.40 B 19.31]
t=253 A1 deposit(target=0,slot=1) -> success +9t [T 16.90 P 18.00 B 19.20]
t=267 A0 move_to(target_zone=1) -> pending +13t [T 16.57 P 17.45 B 19.04]
t=278 A1 move_to(target_zone=3) -> pending +10t [T 16.30 P 17.02 B 18.92]
t=290 A0 observe() -> ok +11t [T 16.04 P 16.59 B 18.80]
t=300 A0 gather(resource_node=7) -> started +10t [T 15.78 P 16.15 B 18.68]
t=310 A1 observe() -> ok +9t [T 15.56 P 15.80 B 18.58]
t=319 A1 gather(resource_node=10) -> started +9t [T 15.32 P 15.40 B 18.47]
t=332 A0 observe() -> ok +12t [T 15.03 P 14.93 B 18.33]
t=347 A0 gather(resource_node=7) -> started +15t [T 14.65 P 14.30 B 18.16]
t=365 A0 gather(resource_node=8) -> started +17t STALE(ended,age=17) [T 14.22 P 13.59 B 17.96]
t=378 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 13.90 P 13.08 B 17.82]
t=390 A1 observe() -> ok +11t [T 13.64 P 12.65 B 17.69]
t=398 A1 move_to(target_zone=0) -> pending +8t [T 13.42 P 12.30 B 17.60]
t=410 A0 observe() -> ok +11t [T 13.16 P 11.86 B 17.47]
t=421 A0 process(input_slot=0,station=0) -> started +11t [T 12.87 P 11.39 B 17.34]
t=433 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=34) [T 12.58 P 10.92 B 17.21]
t=447 A0 observe() -> ok +13t [T 12.27 P 10.41 B 17.07]
t=459 A0 deposit(target=0,slot=3) -> success +12t [T 14.96 P 9.89 B 16.92]
t=470 A0 process(input_slot=1,station=0) -> started +10t [T 14.70 P 9.46 B 16.80]
t=481 A1 observe() -> ok +10t [T 14.46 P 9.07 B 16.69]
t=513 A1 deposit(target=0,slot=1) -> success +32t [T 13.66 P 10.77 B 16.33]
t=533 A0 observe() -> ok +19t [T 13.21 P 10.02 B 16.12]
t=548 A0 deposit(target=0,slot=0) -> success +15t [T 15.82 P 9.39 B 15.94]
t=579 A0 process(input_slot=2,station=0) -> started +30t [T 15.08 P 8.17 B 15.60]
t=615 A0 observe() -> ok +35t [T 14.24 P 6.79 B 15.21]
t=641 A0 deposit(target=0,slot=0) -> success +26t [T 13.59 P 5.73 B 16.91]
t=660 A1 move_to(target_zone=3) -> pending +18t [T 13.14 P 4.98 B 16.70]
t=689 A1 observe() -> ok +28t [T 12.46 P 3.88 B 16.39]
t=704 A1 gather(resource_node=10) -> started +15t [T 12.08 P 3.25 B 16.22]
t=720 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 11.70 P 2.62 B 16.04]
t=735 A1 observe() -> ok +14t [T 11.36 P 2.07 B 15.89]
t=748 A1 process(input_slot=0,station=0) -> started +13t [T 11.02 P 1.52 B 15.73]
t=762 A1 observe() -> ok +13t [T 10.71 P 1.01 B 15.59]
t=776 A1 deposit(target=0,slot=1) -> success +14t [T 10.35 P 3.42 B 15.42]
t=792 A0 move_to(target_zone=1) -> pending +15t [T 9.97 P 2.79 B 15.25]
t=804 A1 move_to(target_zone=3) -> pending +11t [T 9.68 P 2.32 B 15.11]
t=817 A0 observe() -> ok +12t [T 9.39 P 1.84 B 14.98]
t=826 A0 gather(resource_node=7) -> started +9t [T 9.15 P 1.45 B 14.87]
t=836 A1 observe() -> ok +9t [T 8.94 P 1.10 B 14.77]
t=846 A1 gather(resource_node=10) -> started +10t [T 8.67 P 0.66 B 14.65]
t=858 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 8.38 P 0.19 B 14.52]
t=873 A1 observe() -> ok +14t [T 8.05 P 0.00 B 14.36]
t=886 A1 process(input_slot=0,station=0) -> started +13t [T 7.71 P 0.00 B 14.21]
t=901 A1 observe() -> ok +14t [T 7.38 P 0.00 B 14.05]
t=915 A1 observe() -> ok +14t [T 7.04 P 0.00 B 13.90]
t=927 A1 deposit(target=0,slot=1) -> success +12t [T 6.73 P 2.96 B 13.76]
t=946 A0 observe() -> ok +18t [T 6.30 P 2.25 B 13.56]
t=961 A0 move_to(target_zone=0) -> pending +15t [T 5.91 P 1.62 B 13.38]
t=977 A0 observe() -> ok +15t [T 5.55 P 1.03 B 13.21]
t=989 A0 process(input_slot=0,station=0) -> started +12t [T 5.24 P 0.52 B 13.07]
t=1005 A0 observe() -> ok +15t [T 4.88 P 0.00 B 12.91]
t=1022 A0 deposit(target=0,slot=1) -> success +17t [T 7.45 P 0.00 B 12.71]
t=1037 A1 move_to(target_zone=3) -> pending +14t [T 7.09 P 0.00 B 12.54]
t=1048 A1 observe() -> ok +10t [T 6.85 P 0.00 B 12.43]
t=1063 A1 gather(resource_node=10) -> started +15t [T 6.46 P 0.00 B 12.25]
t=1087 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 5.89 P 0.00 B 11.99]
t=1113 A1 observe() -> ok +25t [T 5.29 P 0.00 B 11.71]
t=1125 A1 process(input_slot=0,station=0) -> started +12t [T 4.98 P 0.00 B 11.57]
t=1142 A1 observe() -> ok +16t [T 4.59 P 0.00 B 11.39]
t=1164 A1 observe() -> ok +22t [T 4.06 P 0.00 B 11.15]
t=1179 A1 deposit(target=0,slot=1) -> success +15t [T 3.68 P 2.96 B 10.97]
t=1196 A0 move_to(target_zone=1) -> pending +16t [T 3.27 P 2.29 B 10.79]
t=1210 A1 move_to(target_zone=3) -> pending +13t [T 2.94 P 1.74 B 10.63]
t=1269 A0 observe() -> ok +15t [T 1.54 P 0.00 B 9.99]
t=1285 A0 gather(resource_node=7) -> started +16t [T 1.14 P 0.00 B 9.80]
t=1294 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=83) [T 0.92 P 0.00 B 9.70]
t=1312 A0 observe() -> ok +17t [T 0.51 P 0.00 B 9.52]
t=1322 A0 move_to(target_zone=0) -> pending +10t [T 0.25 P 0.00 B 9.39]
t=1330 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=35) [T 0.06 P 0.00 B 9.31]
t=1342 A0 observe() -> ok +11t [T 0.00 P 0.00 B 9.18]
t=1353 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 9.05]
t=1373 A0 observe() -> ok +19t [T 0.00 P 0.00 B 8.84]
t=1389 A0 deposit(target=0,slot=1) -> success +16t [T 2.98 P 0.00 B 8.65]
t=1398 A1 observe() -> ok +8t [T 2.78 P 0.00 B 8.57]
t=1412 A1 process(input_slot=0,station=0) -> started +14t [T 2.42 P 0.00 B 8.40]
t=1421 A1 observe() -> ok +8t [T 2.23 P 0.00 B 8.31]
t=1443 A1 observe() -> ok +22t [T 1.70 P 0.00 B 8.07]
t=1454 A1 deposit(target=0,slot=1) -> success +11t [T 1.42 P 2.96 B 7.94]
t=1467 A0 move_to(target_zone=1) -> pending +12t [T 1.10 P 2.45 B 7.79]
t=1485 A1 move_to(target_zone=3) -> pending +17t [T 0.67 P 1.74 B 7.59]
t=1498 A0 observe() -> ok +12t [T 0.38 P 1.27 B 7.46]
t=1507 A0 gather(resource_node=7) -> started +9t [T 0.14 P 0.87 B 7.35]
t=1522 A1 observe() -> ok +14t [T 0.00 P 0.32 B 7.20]
t=1532 A1 gather(resource_node=10) -> started +10t [T 0.00 P 0.00 B 7.08]
