## H. HEADER
t=0-1408 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s235_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=235
t=0-1408 outcome=loss survival=1408/3500 realized_gap=21.29 cv=0.51 turns: decision=85 dispatch=63 dispatch_all=63 observe=22 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1408 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.155 censored=False infra_excluded=False
t=0-1408 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1408 digest_version=1.1 est_tokens=4411 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=350 10% T=14.6/30 P=14.2/30 B=16.1/30 I=100.0
t=695 20% T=12.3/30 P=6.6/30 B=16.3/30 I=100.0
t=1049 30% T=5.8/30 P=0.0/30(OFF) B=12.4/30 I=83.6
t=1362 40% T=0.0/30(OFF) P=0.0/30(OFF) B=9.0/30 I=27.5
t=987 thermal first < 25% of max (7.31/30)
t=1174 thermal first < 10% of max (2.82/30)
t=695 power first < 25% of max (6.64/30)
t=800 power first < 10% of max (2.51/30)
t=1300-1408 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=944-1071 power OFFLINE 127t | at onset: A0 Z3 gather:started, A1 Z3 move
t=1282-1408 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=944 integrity first < 100 (99.40)
t=1408 integrity floor 0.00
t=1408 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=29-236 A0.C1 Z0>Z1 21t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 thermal [T 15.7->18.3] | idle 165t in 5 spans (long: t=62-106,t=145-194,t=195-236) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=237-480 A0.C2 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 24t | process x2 | deposit x1 thermal [T 14.6->17.1] | idle 191t in 7 spans (long: t=371-480) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=481-694 A0.C3 Z0>Z1 21t | gather x1 node8 xeno | >Z0 20t | process x1 | deposit x1 thermal [T 11.7->14.5] deposit x1 biofilter [B 13.3->15.2] | idle 170t in 6 spans (long: t=496-527,t=531-563,t=614-694) | turns: 6 dispatch, 1 observe, 0 clock, 0 fail
t=695-906 A0.C4 Z0>Z2 18t | gather x1 node9 ore | >Z0 11t | process x1 | deposit x1 thermal [T 8.0->9.7] | idle 181t in 5 spans (long: t=750-781,t=787-888) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=907-1191 A0.C5 Z0>Z3 15t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 245t in 5 spans (long: t=918-943,t=947-986,t=998-1030,t=1041-1070,t=1071-1191) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1192-1408 A0.C6 Z0>Z1 19t | gather x1 node7 ore | >Z0 18t | process x1 | idle 121t in 3 spans (long: t=1233-1281,t=1297-1348) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1408 A0 SUMMARY cycles=6 slots/trip={1: 5, 2: 1} lane_mix={'thermal': 5, 'biofilter': 1, 'power': 1} mean_cycle=229t idle=1073t (76.2% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 12, 'gather': 7, 'process': 7, 'deposit': 6}
t=36-226 A1.C1 Z0>Z3 14t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 17.0->19.7] | idle 156t in 5 spans (long: t=47-72,t=76-119,t=131-158,t=164-211) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=227-501 A1.C2 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x2 power [P 11.3->16.1] | idle 229t in 8 spans (long: t=278-309,t=321-409,t=456-501) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=502-672 A1.C3 Z0>Z1 26t | gather x1 node8 xeno | >Z0 20t | process x1 | deposit x1 biofilter [B 14.9->16.7] | idle 128t in 5 spans (long: t=517-548,t=589-635) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=673-921 A1.C4 Z0>Z3 22t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 1.4->4.1] | idle 214t in 5 spans (long: t=684-712,t=716-751,t=763-813,t=837-921) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=922-1210 A1.C5 Z0>Z3 22t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.1->3.0] | idle 254t in 5 spans (long: t=933-967,t=971-1000,t=1012-1126,t=1132-1173,t=1174-1210) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1211-1408 A1.C6 Z0>Z1 19t | gather x1 node7 ore | >Z0 26t | idle 69t in 2 spans (long: t=1249-1299) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1408 A1 SUMMARY cycles=6 slots/trip={1: 5, 2: 1} lane_mix={'power': 5, 'biofilter': 1, 'thermal': 1} mean_cycle=228t idle=1050t (74.6% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 12, 'gather': 7, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=14 p90=24 max=40 over 85 turns
t=0 E.2 STALE-basis dispatches: 30/63 dispatch turns (basis action already ended: 18; arrival bets while basis showed en route: 12; failed among stale: 0; basis age p50=34 max=99 ticks). Per-dispatch flags are in the step list.
t=944-1071 E.3 integrity 100.0->80.5 over 8 steps (declining)
t=944 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z3 move
t=944 E.5 n_offline 0->1
t=1071 E.6 power back ONLINE (offline since t=944)
t=1071 E.7 n_offline 1->0
t=1174 E.8 integrity 80.5->76.4 over 1 steps (declining)
t=1282-1408 E.9 integrity 76.4->0.0 over 7 steps (declining)
t=1282 E.10 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=1282 E.11 n_offline 0->1
t=1300 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1300 E.13 n_offline 1->2
t=1406 E.14 compaction #1 tokens_before=120384 summary=ok
t=1415 E.15 terminal_state -> terminal_loss
t=1049-1408 TERMINAL SEGMENT (last 15 decision turns):
t=1049 A0 observe() -> ok +18t [T 5.82 P 0.00 B 12.42]
t=1070 A0 deposit(target=0,slot=1) -> success +21t [T 5.30 P 2.96 B 12.18]
t=1111 A1 observe() -> ok +40t [T 4.34 P 1.39 B 11.73]
t=1126 A1 process(input_slot=0,station=0) -> started +15t [T 3.95 P 0.76 B 11.56]
t=1144 A1 observe() -> ok +17t [T 3.54 P 0.09 B 11.37]
t=1173 A1 deposit(target=0,slot=1) -> success +29t [T 2.82 P 2.96 B 11.04]
t=1191 A0 move_to(target_zone=1) -> pending +17t [T 2.39 P 2.25 B 10.84]
t=1210 A1 move_to(target_zone=1) -> pending +18t [T 1.94 P 1.50 B 10.63]
t=1229 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=37) [T 1.48 P 0.76 B 10.42]
t=1245 A1 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=34) [T 1.10 P 0.13 B 10.24]
t=1281 A0 move_to(target_zone=0) -> pending +35t STALE(ended,age=51) [T 0.23 P 0.00 B 9.85]
t=1299 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=53) [T 0.00 P 0.00 B 9.65]
t=1326 A0 observe() -> ok +26t [T 0.00 P 0.00 B 9.36]
t=1348 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 9.11]
t=1362 A0 observe() -> ok +13t [T 0.00 P 0.00 B 8.96]
t=1070-1408 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1070 A0 deposit(target=0,slot=1) -> success +21t [T 5.30 P 2.96 B 12.18]
t=1126 A1 process(input_slot=0,station=0) -> started +15t [T 3.95 P 0.76 B 11.56]
t=1173 A1 deposit(target=0,slot=1) -> success +29t [T 2.82 P 2.96 B 11.04]
t=1191 A0 move_to(target_zone=1) -> pending +17t [T 2.39 P 2.25 B 10.84]
t=1210 A1 move_to(target_zone=1) -> pending +18t [T 1.94 P 1.50 B 10.63]
t=1229 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=37) [T 1.48 P 0.76 B 10.42]
t=1245 A1 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=34) [T 1.10 P 0.13 B 10.24]
t=1281 A0 move_to(target_zone=0) -> pending +35t STALE(ended,age=51) [T 0.23 P 0.00 B 9.85]
t=1299 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=53) [T 0.00 P 0.00 B 9.65]
t=1348 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 9.11]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:9
t=350-700 dispatch=18 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:10
t=700-1050 dispatch=15 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=1050-1400 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=15-21 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1406 S.1 compaction #1 tokens_before=120384 summary=ok (2135 chars verbatim below)
t=1406 S.1 | Plan: maintain all three outpost buffers by running parallel resource loops. Agent 0 primarily gathers GeothermalOre for HeatCells (thermal); Agent 1 gathers CryoCrystal for FuelRods (power). Xenoflora for biofilter has also been gathered successfully from Z1. Return to Z0, process raw at station 0, then deposit processed slots.
t=1406 S.1 | 
t=1406 S.1 | Map/resources learned:
t=1406 S.1 | - Z0 outpost, no resources.
t=1406 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, Xenoflora node 8, both always accessible, ~70–80 units and quality ~0.7.
t=1406 S.1 | - Z2 via R1 (80): GeothermalOre node 9, quality ~0.5, ~30 units.
t=1406 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, quality ~0.9, ~70–80 units.
t=1406 S.1 | - Z4 CryoCrystal node 11, quality ~0.8, but farther through Z3.
t=1406 S.1 | - Z5 resources gated until thaw >=0.5; Z6 GeothermalOre gated similarly. Current thaw remains 0.
t=1406 S.1 | - Gathering yields 5 raw units per 3 ticks; processing yield: ore→HeatCell, crystal→FuelRod, xenoflora→FilterCompound. Power offline doubles processing to 10 ticks.
t=1406 S.1 | 
t=1406 S.1 | Successful prior deposits raised buffers, but the long latency/travel loops caused a cascade. Current state at approximately tick 1362:
t=1406 S.1 | - Integrity 27.48 and falling rapidly due to two offline subsystems.
t=1406 S.1 | - Thermal buffer 0, health 96.45, offline.
t=1406 S.1 | - Power buffer 0, health 86.50, offline.
t=1406 S.1 | - Biofilter buffer 8.96, online.
t=1406 S.1 | - Agent 0 is in Z0 processing 5 GeothermalOre from Z1, with 3 ticks remaining; this must finish, then deposit HeatCell immediately.
t=1406 S.1 | - Agent 1 is in Z0, idle/moving complete, carrying 5 GeothermalOre from Z1 (should process after Agent 0, but integrity may not permit).
t=1406 S.1 | - Current raw node quantities are still plentiful (Z1 ore ~72, xenoflora ~80; Z3 crystal ~77).
t=1406 S.1 | 
t=1406 S.1 | Critical problem: I prioritized travel and did not recover before thermal and power emptied. Two offline subsystems cause 0.6 integrity drain/tick plus health decay; integrity is now near failure. Do not travel again. Finish Agent 0’s in-flight process, deposit HeatCell immediately to restore thermal. Then process/deposit Agent 1’s ore if possible, or any available crystal if already carried. Power recovery is next priority; after one subsystem is restored, rapidly restore the other.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=21 A1 observe() -> ok +6t [T 19.50 P 24.17 B 19.77]
t=28 A0 move_to(target_zone=1) -> pending +7t [T 19.30 P 23.86 B 19.68]
t=35 A1 move_to(target_zone=3) -> pending +6t [T 19.14 P 23.58 B 19.60]
t=50 A0 observe() -> ok +14t [T 18.80 P 23.03 B 19.45]
t=58 A0 gather(resource_node=7) -> started +8t [T 18.58 P 22.68 B 19.35]
t=72 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=36) [T 18.25 P 22.13 B 19.19]
t=81 A0 observe() -> ok +8t [T 18.06 P 21.81 B 19.11]
t=106 A0 move_to(target_zone=0) -> pending +25t [T 17.43 P 20.79 B 18.82]
t=119 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=46) [T 17.12 P 20.28 B 18.68]
t=131 A0 observe() -> ok +11t [T 16.86 P 19.84 B 18.55]
t=139 A0 process(input_slot=0,station=0) -> started +8t [T 16.64 P 19.49 B 18.45]
t=148 A1 observe() -> ok +8t [T 16.45 P 19.17 B 18.37]
t=158 A1 process(input_slot=0,station=0) -> started +10t [T 16.18 P 18.74 B 18.24]
t=179 A0 observe() -> ok +20t [T 15.70 P 17.95 B 18.02]
t=194 A0 deposit(target=0,slot=1) -> success +15t [T 18.32 P 17.32 B 17.85]
t=203 A1 observe() -> ok +8t [T 18.13 P 17.01 B 17.76]
t=211 A1 deposit(target=0,slot=1) -> success +8t [T 17.91 P 19.66 B 17.66]
t=226 A1 move_to(target_zone=3) -> pending +14t [T 17.55 P 19.07 B 17.49]
t=236 A0 move_to(target_zone=1) -> pending +9t [T 17.31 P 18.67 B 17.38]
t=250 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=23) [T 16.98 P 18.12 B 17.23]
t=262 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 16.69 P 17.65 B 17.10]
t=274 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 16.40 P 17.18 B 16.96]
t=286 A0 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 16.11 P 16.70 B 16.83]
t=297 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 15.85 P 16.27 B 16.71]
t=309 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=34) [T 15.56 P 15.80 B 16.58]
t=322 A0 observe() -> ok +12t [T 15.27 P 15.33 B 16.45]
t=336 A0 process(input_slot=0,station=0) -> started +14t [T 14.91 P 14.74 B 16.28]
t=349 A0 process(input_slot=1,station=0) -> started +12t STALE(ended,age=12) [T 14.60 P 14.22 B 16.14]
t=370 A0 deposit(target=0,slot=2) -> success +20t STALE(ended,age=20) [T 17.10 P 13.40 B 15.90]
t=409 A1 process(input_slot=0,station=0) -> started +38t STALE(arrival_bet,age=99) [T 16.16 P 11.86 B 15.47]
t=424 A1 process(input_slot=1,station=0) -> started +14t STALE(ended,age=14) [T 15.80 P 11.27 B 15.31]
t=435 A1 deposit(target=0,slot=2) -> success +10t STALE(ended,age=10) [T 15.54 P 13.84 B 15.19]
t=455 A1 deposit(target=0,slot=0) -> success +19t [T 15.06 P 16.05 B 14.97]
t=480 A0 move_to(target_zone=1) -> pending +24t [T 14.46 P 15.07 B 14.69]
t=501 A1 move_to(target_zone=1) -> pending +20t [T 13.95 P 14.24 B 14.46]
t=527 A0 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=46) [T 13.33 P 13.22 B 14.17]
t=548 A1 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=46) [T 12.82 P 12.39 B 13.94]
t=563 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=35) [T 12.46 P 11.80 B 13.77]
t=573 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=24) [T 12.22 P 11.41 B 13.66]
t=584 A0 observe() -> ok +10t [T 11.98 P 11.01 B 13.55]
t=593 A0 process(input_slot=1,station=0) -> started +9t [T 11.74 P 10.62 B 13.44]
t=604 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 14.48 P 10.19 B 13.32]
t=613 A0 deposit(target=0,slot=2) -> success +8t [T 14.26 P 9.83 B 15.22]
t=626 A1 observe() -> ok +12t [T 13.98 P 9.36 B 15.09]
t=635 A1 process(input_slot=0,station=0) -> started +9t [T 13.74 P 8.97 B 14.98]
t=647 A1 observe() -> ok +11t [T 13.47 P 8.53 B 14.86]
t=658 A1 deposit(target=0,slot=1) -> success +11t [T 13.18 P 8.06 B 16.72]
t=672 A1 move_to(target_zone=3) -> pending +13t [T 12.85 P 7.51 B 16.57]
t=694 A0 move_to(target_zone=2) -> pending +21t [T 12.32 P 6.64 B 16.33]
t=712 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=39) [T 11.89 P 5.94 B 16.13]
t=725 A0 gather(resource_node=9) -> started +12t STALE(arrival_bet,age=30) [T 11.58 P 5.42 B 15.99]
t=740 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 11.22 P 4.83 B 15.82]
t=751 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=38) [T 10.95 P 4.40 B 15.70]
t=762 A0 observe() -> ok +10t [T 10.71 P 4.01 B 15.59]
t=781 A0 process(input_slot=0,station=0) -> started +19t [T 10.23 P 3.22 B 15.37]
t=800 A1 observe() -> ok +18t [T 9.80 P 2.51 B 15.17]
t=813 A1 process(input_slot=0,station=0) -> started +13t [T 9.46 P 1.96 B 15.01]
t=827 A1 observe() -> ok +13t [T 9.15 P 1.45 B 14.87]
t=836 A1 deposit(target=0,slot=1) -> success +9t [T 8.91 P 4.06 B 14.76]
t=875 A0 observe() -> ok +38t [T 8.00 P 2.56 B 14.34]
t=888 A0 deposit(target=0,slot=1) -> success +13t [T 9.66 P 2.01 B 14.19]
t=906 A0 move_to(target_zone=3) -> pending +17t [T 9.23 P 1.30 B 13.99]
t=921 A1 move_to(target_zone=3) -> pending +14t [T 8.87 P 0.71 B 13.82]
t=943 A0 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=36) [T 8.34 P 0.00 B 13.58]
t=967 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=45) [T 7.77 P 0.00 B 13.31]
t=986 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=42) [T 7.31 P 0.00 B 13.10]
t=1000 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=32) [T 6.98 P 0.00 B 12.95]
t=1016 A0 observe() -> ok +15t [T 6.62 P 0.00 B 12.78]
t=1030 A0 process(input_slot=0,station=0) -> started +14t [T 6.26 P 0.00 B 12.62]
t=1049 A0 observe() -> ok +18t [T 5.82 P 0.00 B 12.42]
t=1070 A0 deposit(target=0,slot=1) -> success +21t [T 5.30 P 2.96 B 12.18]
t=1111 A1 observe() -> ok +40t [T 4.34 P 1.39 B 11.73]
t=1126 A1 process(input_slot=0,station=0) -> started +15t [T 3.95 P 0.76 B 11.56]
t=1144 A1 observe() -> ok +17t [T 3.54 P 0.09 B 11.37]
t=1173 A1 deposit(target=0,slot=1) -> success +29t [T 2.82 P 2.96 B 11.04]
t=1191 A0 move_to(target_zone=1) -> pending +17t [T 2.39 P 2.25 B 10.84]
t=1210 A1 move_to(target_zone=1) -> pending +18t [T 1.94 P 1.50 B 10.63]
t=1229 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=37) [T 1.48 P 0.76 B 10.42]
t=1245 A1 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=34) [T 1.10 P 0.13 B 10.24]
t=1281 A0 move_to(target_zone=0) -> pending +35t STALE(ended,age=51) [T 0.23 P 0.00 B 9.85]
t=1299 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=53) [T 0.00 P 0.00 B 9.65]
t=1326 A0 observe() -> ok +26t [T 0.00 P 0.00 B 9.36]
t=1348 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 9.11]
t=1362 A0 observe() -> ok +13t [T 0.00 P 0.00 B 8.96]
