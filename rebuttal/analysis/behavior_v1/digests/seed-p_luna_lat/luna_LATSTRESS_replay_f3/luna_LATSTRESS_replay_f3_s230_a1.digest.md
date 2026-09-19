## H. HEADER
t=0-1440 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s230_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=230
t=0-1440 outcome=loss survival=1440/3500 realized_gap=21.47 cv=0.62 turns: decision=102 dispatch=63 dispatch_all=63 observe=37 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1440 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.170 censored=False infra_excluded=False
t=0-1440 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1440 digest_version=1.1 est_tokens=4944 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=349 10% T=17.6/30 P=17.3/30 B=16.1/30 I=100.0
t=688 20% T=9.5/30 P=6.9/30 B=14.4/30 I=100.0
t=1046 30% T=3.9/30 P=0.0/30(OFF) B=12.5/30 I=84.1
t=1395 40% T=1.1/30 P=0.5/30 B=8.6/30 I=4.8
t=773 thermal first < 25% of max (7.45/30)
t=1084 thermal first < 10% of max (2.98/30)
t=674 power first < 25% of max (7.47/30)
t=797 power first < 10% of max (2.63/30)
t=1221-1315 thermal OFFLINE 94t | at onset: A0 Z1 move:success, A1 Z3 move
t=1440 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=953-1096 power OFFLINE 143t | at onset: A0 Z3 gather:started, A1 Z3 move
t=1221-1333 power OFFLINE 112t | at onset: A0 Z1 move:success, A1 Z3 move
t=1421-1440 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=953 integrity first < 100 (98.05)
t=1440 integrity floor 0.00
t=1440 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=29-348 A0.C1 Z0>Z1 22t | gather x2 node7x2 ore 10u | >Z0 16t | process x2 | deposit x2 thermal [T 14.7->18.4] | idle 266t in 8 spans (long: t=90-127,t=143-179,t=185-228,t=229-269,t=275-316,t=317-348) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=349-605 A0.C2 Z0>Z1 19t | gather x2 node8x2 xeno 10u | >Z0 14t | process x1 | deposit x1 biofilter [B 14.0->15.8] | idle 210t in 6 spans (long: t=380-407,t=411-437,t=453-488,t=494-558,t=559-605) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=606-910 A0.C3 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 14t | process x2 | deposit x1 thermal [T 6.9->9.6] deposit x1 biofilter [B 12.2->14.1] | idle 255t in 7 spans (long: t=644-673,t=689-747,t=753-807,t=808-872) | turns: 7 dispatch, 4 observe, 0 clock, 0 fail
t=911-1108 A0.C4 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 158t in 5 spans (long: t=922-952,t=956-996,t=1008-1045,t=1056-1095) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1109-1343 A0.C5 Z0>Z1 37t | gather x1 node7 ore | >Z0 19t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 186t in 6 spans (long: t=1124-1235,t=1315-1343) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=1344-1440 A0.C6 Z0>Z1 19t | gather x1 node7 ore | >Z0 26t | idle 31t in 2 spans | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1440 A0 SUMMARY cycles=6 slots/trip={1: 4, 2: 2} lane_mix={'thermal': 5, 'biofilter': 2, 'power': 1} mean_cycle=234t idle=1106t (76.8% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 12, 'gather': 8, 'process': 7, 'deposit': 8}
t=36-358 A1.C1 Z0>Z3 15t | gather x2 node10x2 cryo 10u | >Z0 10t | process x2 | deposit x2 power [P 15.2->17.7] | idle 277t in 8 spans (long: t=47-76,t=80-107,t=111-161,t=173-200,t=206-257,t=287-338) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=359-618 A1.C2 Z0>Z3 18t | gather x1 node10 cryo 5u | >Z0 15t | process x1 | deposit x1 power [P 8.5->11.0] | idle 225t in 5 spans (long: t=370-395,t=399-463,t=475-520,t=526-583,t=584-618) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=619-924 A1.C3 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 1.7->4.2] | idle 271t in 5 spans (long: t=630-661,t=665-720,t=732-772,t=778-833,t=834-924) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=925-1145 A1.C4 Z0>Z3 14t | gather x1 node10 cryo | >Z0 18t | idle 193t in 3 spans (long: t=936-966,t=970-1007,t=1019-1145) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=1146-1362 A1.C5 Z0>Z3 22t | gather x1 node10 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 176t in 6 spans (long: t=1157-1257,t=1298-1324,t=1333-1362) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1363-1440 A1.C6 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 18t | idle 24t in 2 spans | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1440 A1 SUMMARY cycles=6 slots/trip={1: 5, 2: 1} lane_mix={'power': 7} mean_cycle=233t idle=1166t (81.0% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 12, 'gather': 7, 'process': 5, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=19 max=38 over 102 turns
t=0 E.2 STALE-basis dispatches: 17/65 dispatch turns (basis action already ended: 11; arrival bets while basis showed en route: 6; failed among stale: 2; basis age p50=28 max=111 ticks). Per-dispatch flags are in the step list.
t=953-1096 E.3 integrity 100.0->76.7 over 11 steps (declining)
t=953 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z3 move
t=953 E.5 n_offline 0->1
t=1096 E.6 power back ONLINE (offline since t=953)
t=1096 E.7 n_offline 1->0
t=1221-1333 E.8 integrity 76.7->4.8 over 11 steps (declining)
t=1221 E.9 compaction #1 tokens_before=120087 summary=ok
t=1221 E.10 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1221 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1236 E.12 n_offline 0->2
t=1304 E.13 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1277); STALE basis t=1277 showed process in flight, ended ~t=1287
t=1315 E.14 thermal back ONLINE (offline since t=1221)
t=1315 E.15 n_offline 2->1
t=1324 E.16 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1288); STALE basis t=1288 showed process in flight, ended ~t=1298
t=1333 E.17 power back ONLINE (offline since t=1221)
t=1333 E.18 n_offline 1->0
t=1421-1440 E.19 integrity 4.8->0.0 over 2 steps (declining)
t=1421 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1421 E.21 n_offline 0->1
t=1440 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1441 E.23 terminal_state -> terminal_loss
t=1257-1440 TERMINAL SEGMENT (last 15 decision turns):
t=1257 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=111) [T 0.00 P 0.00 B 10.11]
t=1266 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 0.00 P 0.00 B 10.01]
t=1276 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 9.90]
t=1287 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=20) [T 0.00 P 0.00 B 9.78]
t=1304 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=27) [T 0.00 P 0.00 B 9.59]
t=1314 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 9.48]
t=1324 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=36) [T 2.74 P 0.00 B 9.37]
t=1332 A1 deposit(target=0,slot=2) -> success +7t [T 2.54 P 2.96 B 9.28]
t=1343 A0 move_to(target_zone=1) -> pending +10t [T 2.28 P 2.53 B 9.16]
t=1362 A1 move_to(target_zone=3) -> pending +18t [T 1.82 P 1.78 B 8.95]
t=1372 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=28) [T 1.58 P 1.39 B 8.84]
t=1382 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 1.34 P 0.99 B 8.73]
t=1394 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 1.06 P 0.52 B 8.60]
t=1402 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=19) [T 0.86 P 0.21 B 8.51]
t=1421 A0 observe() -> ok +18t [T 0.43 P 0.00 B 8.31]
t=1304-1440 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1304 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=27) [T 0.00 P 0.00 B 9.59]
t=1314 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 9.48]
t=1324 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=36) [T 2.74 P 0.00 B 9.37]
t=1332 A1 deposit(target=0,slot=2) -> success +7t [T 2.54 P 2.96 B 9.28]
t=1343 A0 move_to(target_zone=1) -> pending +10t [T 2.28 P 2.53 B 9.16]
t=1362 A1 move_to(target_zone=3) -> pending +18t [T 1.82 P 1.78 B 8.95]
t=1372 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=28) [T 1.58 P 1.39 B 8.84]
t=1382 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 1.34 P 0.99 B 8.73]
t=1394 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 1.06 P 0.52 B 8.60]
t=1402 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=19) [T 0.86 P 0.21 B 8.51]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=350-700 dispatch=15 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=700-1050 dispatch=14 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:6
t=1050-1400 dispatch=18 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:9 A1:7
t=1400-1750 dispatch=1 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=1060-1084 longest consecutive observe run: 3 turns, 24 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1221 S.1 compaction #1 tokens_before=120087 checkpoint_tick=1168 summary=ok (2324 chars verbatim below)
t=1221 S.1 | Plan: maintain all three outpost buffers by running parallel gather → return → process → deposit loops. Agent 0 primarily handles GeothermalOre for HeatCells (thermal) and occasional XenofloraSample for FilterCompound (biofilter). Agent 1 handles CryoCrystal for FuelRods (power). Prioritize power/thermal when their buffers are lowest, while keeping biofilter from reaching zero.
t=1221 S.1 | 
t=1221 S.1 | Map/resources learned:
t=1221 S.1 | - Outpost Z0, processing station and deposits at Z0.
t=1221 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7, Xenoflora node 8, both always accessible, quality ~0.7, quantities ~75–80.
t=1221 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10, always accessible, quality ~0.9, quantity ~70–80.
t=1221 S.1 | - Z2 has lower-quality GeothermalOre node 9; Z4 has CryoCrystal node 11; thaw-gated Z5/Z6 resources remain inaccessible at thaw 0.
t=1221 S.1 | - Gathering yields 5 units per 3 ticks; two gathers per trip have been used. Processing normally takes 5 ticks, but doubles to 10 while power is offline. Outputs from 5 units: ore ≈3 HeatCells, crystal ≈3 FuelRods, xenoflora ≈2 FilterCompounds.
t=1221 S.1 | 
t=1221 S.1 | Progress:
t=1221 S.1 | - Several early cycles successfully deposited HeatCells, FuelRods, and FilterCompounds.
t=1221 S.1 | - Current base at tick ~1168: integrity 76.75; thermal buffer 0.97 (online but critical), power buffer 0.13 (online but critical), biofilter 11.11 (low but online). No subsystem is currently offline, but both thermal and power are moments from empty.
t=1221 S.1 | - Agent 0 is in Z1, idle and ready to gather; current inventory empty.
t=1221 S.1 | - Agent 1 is traveling from Z0 toward Z3 with one CryoCrystal in inventory (from the most recent gather cycle); it should return to Z0 after reaching Z3 only if needed, but its current commanded target is Z3.
t=1221 S.1 | - Previous issue: long replayed observation latency caused power/thermal buffers to drain and power went offline temporarily, causing integrity loss and doubled processing time. Avoid unnecessary observes and act promptly.
t=1221 S.1 | 
t=1221 S.1 | Next actions:
t=1221 S.1 | 1. Agent 0 immediately gather GeothermalOre node 7 (preferably twice if time permits), then return Z0.
t=1221 S.1 | 2. Agent 1 should complete/continue its route to Z3, gather CryoCrystal node 10 (at least once, ideally twice), then return Z0.
t=1221 S.1 | 3. Process and deposit HeatCells/FuelRods immediately on return; restore power first if offline/near zero, then thermal. Biofilter can follow once thermal/power stabilized.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=21 A1 observe() -> ok +7t [T 19.50 P 24.17 B 19.77]
t=28 A0 move_to(target_zone=1) -> pending +7t [T 19.30 P 23.86 B 19.68]
t=35 A1 move_to(target_zone=3) -> pending +6t [T 19.14 P 23.58 B 19.60]
t=42 A0 observe() -> ok +6t [T 18.99 P 23.35 B 19.54]
t=51 A0 observe() -> ok +9t [T 18.78 P 22.99 B 19.44]
t=58 A0 gather(resource_node=7) -> started +7t [T 18.58 P 22.68 B 19.35]
t=68 A1 observe() -> ok +9t [T 18.37 P 22.32 B 19.25]
t=76 A1 gather(resource_node=10) -> started +8t [T 18.15 P 21.97 B 19.15]
t=86 A0 gather(resource_node=7) -> started +9t STALE(ended,age=27) [T 17.91 P 21.58 B 19.04]
t=107 A1 gather(resource_node=10) -> started +20t STALE(ended,age=30) [T 17.41 P 20.75 B 18.81]
t=118 A0 observe() -> ok +10t [T 17.17 P 20.36 B 18.70]
t=127 A0 move_to(target_zone=0) -> pending +9t [T 16.93 P 19.96 B 18.59]
t=144 A1 observe() -> ok +16t [T 16.54 P 19.33 B 18.41]
t=161 A1 move_to(target_zone=0) -> pending +17t [T 16.11 P 18.62 B 18.21]
t=172 A0 observe() -> ok +10t [T 15.87 P 18.23 B 18.10]
t=179 A0 process(input_slot=0,station=0) -> started +7t [T 15.68 P 17.92 B 18.01]
t=191 A1 observe() -> ok +11t [T 15.42 P 17.48 B 17.89]
t=200 A1 process(input_slot=0,station=0) -> started +9t [T 15.18 P 17.09 B 17.78]
t=219 A0 observe() -> ok +18t [T 14.74 P 16.38 B 17.58]
t=228 A0 deposit(target=0,slot=2) -> success +9t [T 17.50 P 15.99 B 17.47]
t=248 A1 observe() -> ok +19t [T 17.05 P 15.24 B 17.26]
t=257 A1 deposit(target=0,slot=2) -> success +9t [T 16.81 P 17.85 B 17.15]
t=269 A0 process(input_slot=1,station=0) -> started +11t [T 16.52 P 17.37 B 17.02]
t=281 A1 process(input_slot=1,station=0) -> started +11t [T 16.23 P 16.90 B 16.89]
t=292 A0 observe() -> ok +10t [T 15.99 P 16.51 B 16.78]
t=316 A0 deposit(target=0,slot=0) -> success +24t [T 18.39 P 15.52 B 16.50]
t=328 A1 observe() -> ok +11t [T 18.13 P 15.09 B 16.38]
t=338 A1 deposit(target=0,slot=0) -> success +10t [T 17.86 P 17.66 B 16.26]
t=348 A0 move_to(target_zone=1) -> pending +9t [T 17.62 P 17.26 B 16.15]
t=358 A1 move_to(target_zone=3) -> pending +9t [T 17.38 P 16.87 B 16.04]
t=368 A0 observe() -> ok +9t [T 17.17 P 16.52 B 15.94]
t=376 A0 gather(resource_node=8) -> started +8t [T 16.95 P 16.16 B 15.84]
t=387 A1 observe() -> ok +10t [T 16.71 P 15.77 B 15.73]
t=395 A1 gather(resource_node=10) -> started +8t [T 16.50 P 15.41 B 15.63]
t=407 A0 gather(resource_node=8) -> started +11t STALE(ended,age=30) [T 16.21 P 14.94 B 15.50]
t=423 A0 observe() -> ok +15t [T 15.85 P 14.35 B 15.33]
t=437 A0 move_to(target_zone=0) -> pending +14t [T 15.49 P 13.76 B 15.16]
t=452 A1 observe() -> ok +14t [T 15.15 P 13.21 B 15.01]
t=463 A1 move_to(target_zone=0) -> pending +11t [T 14.86 P 12.74 B 14.88]
t=479 A0 observe() -> ok +15t [T 14.50 P 12.15 B 14.71]
t=488 A0 process(input_slot=0,station=0) -> started +9t [T 14.26 P 11.75 B 14.60]
t=506 A1 observe() -> ok +17t [T 13.86 P 11.08 B 14.41]
t=520 A1 process(input_slot=0,station=0) -> started +14t [T 13.50 P 10.49 B 14.25]
t=546 A0 observe() -> ok +25t [T 12.90 P 9.51 B 13.97]
t=558 A0 deposit(target=0,slot=2) -> success +12t [T 12.58 P 9.00 B 15.83]
t=572 A1 observe() -> ok +13t [T 12.27 P 8.49 B 15.69]
t=583 A1 deposit(target=0,slot=1) -> success +11t [T 11.98 P 11.01 B 15.55]
t=605 A0 move_to(target_zone=1) -> pending +21t [T 11.46 P 10.15 B 15.31]
t=618 A1 move_to(target_zone=3) -> pending +12t [T 11.14 P 9.64 B 15.17]
t=630 A0 observe() -> ok +11t [T 10.88 P 9.20 B 15.04]
t=640 A0 gather(resource_node=7) -> started +10t [T 10.62 P 8.77 B 14.92]
t=651 A1 observe() -> ok +10t [T 10.38 P 8.38 B 14.81]
t=661 A1 gather(resource_node=10) -> started +10t [T 10.11 P 7.94 B 14.69]
t=673 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=32) [T 9.82 P 7.47 B 14.56]
t=688 A1 observe() -> ok +14t [T 9.49 P 6.92 B 14.40]
t=720 A1 move_to(target_zone=0) -> pending +32t [T 8.70 P 5.62 B 14.04]
t=734 A0 observe() -> ok +13t [T 8.38 P 5.11 B 13.90]
t=747 A0 process(input_slot=0,station=0) -> started +13t [T 8.05 P 4.56 B 13.74]
t=761 A1 observe() -> ok +13t [T 7.74 P 4.05 B 13.60]
t=772 A1 process(input_slot=0,station=0) -> started +11t [T 7.45 P 3.57 B 13.47]
t=797 A0 observe() -> ok +24t [T 6.87 P 2.63 B 13.20]
t=807 A0 deposit(target=0,slot=2) -> success +10t [T 9.61 P 2.20 B 13.08]
t=820 A1 observe() -> ok +12t [T 9.32 P 1.72 B 12.95]
t=833 A1 deposit(target=0,slot=1) -> success +13t [T 8.98 P 4.17 B 12.79]
t=872 A0 process(input_slot=1,station=0) -> started +38t [T 8.05 P 2.64 B 12.36]
t=888 A0 observe() -> ok +15t [T 7.69 P 2.05 B 12.20]
t=898 A0 deposit(target=0,slot=0) -> success +10t [T 7.42 P 1.62 B 14.08]
t=910 A0 move_to(target_zone=3) -> pending +11t [T 7.14 P 1.14 B 13.94]
t=924 A1 move_to(target_zone=3) -> pending +13t [T 6.80 P 0.59 B 13.79]
t=939 A0 observe() -> ok +14t [T 6.46 P 0.04 B 13.63]
t=952 A0 gather(resource_node=10) -> started +13t [T 6.13 P 0.00 B 13.48]
t=966 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=41) [T 5.79 P 0.00 B 13.32]
t=985 A0 observe() -> ok +18t [T 5.36 P 0.00 B 13.13]
t=996 A0 move_to(target_zone=0) -> pending +11t [T 5.07 P 0.00 B 12.99]
t=1007 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=40) [T 4.81 P 0.00 B 12.87]
t=1026 A0 observe() -> ok +18t [T 4.38 P 0.00 B 12.67]
t=1045 A0 process(input_slot=0,station=0) -> started +19t [T 3.90 P 0.00 B 12.45]
t=1060 A0 observe() -> ok +14t [T 3.56 P 0.00 B 12.30]
t=1073 A1 observe() -> ok +13t [T 3.25 P 0.00 B 12.15]
t=1084 A0 observe() -> ok +11t [T 2.98 P 0.00 B 12.03]
t=1095 A0 deposit(target=0,slot=1) -> success +11t [T 2.70 P 2.96 B 11.90]
t=1108 A0 move_to(target_zone=1) -> pending +12t [T 2.38 P 2.45 B 11.76]
t=1145 A1 move_to(target_zone=3) -> pending +36t [T 1.50 P 0.99 B 11.35]
t=1168 A0 observe() -> ok +22t [T 0.97 P 0.13 B 11.11]
t=1235 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.00 B 10.35]
t=1247 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.00 B 10.22]
t=1257 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=111) [T 0.00 P 0.00 B 10.11]
t=1266 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 0.00 P 0.00 B 10.01]
t=1276 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 9.90]
t=1287 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=20) [T 0.00 P 0.00 B 9.78]
t=1304 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=27) [T 0.00 P 0.00 B 9.59]
t=1314 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 9.48]
t=1324 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=36) [T 2.74 P 0.00 B 9.37]
t=1332 A1 deposit(target=0,slot=2) -> success +7t [T 2.54 P 2.96 B 9.28]
t=1343 A0 move_to(target_zone=1) -> pending +10t [T 2.28 P 2.53 B 9.16]
t=1362 A1 move_to(target_zone=3) -> pending +18t [T 1.82 P 1.78 B 8.95]
t=1372 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=28) [T 1.58 P 1.39 B 8.84]
t=1382 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 1.34 P 0.99 B 8.73]
t=1394 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 1.06 P 0.52 B 8.60]
t=1402 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=19) [T 0.86 P 0.21 B 8.51]
t=1421 A0 observe() -> ok +18t [T 0.43 P 0.00 B 8.31]
