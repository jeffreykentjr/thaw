## H. HEADER
t=0-1413 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s236_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=236
t=0-1413 outcome=loss survival=1413/3500 realized_gap=24.05 cv=0.42 turns: decision=91 dispatch=57 dispatch_all=57 observe=33 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1413 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.160 censored=False infra_excluded=False
t=0-1413 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1413 digest_version=1.1 est_tokens=4273 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=349 10% T=11.6/30 P=17.3/30 B=18.1/30 I=100.0
t=691 20% T=7.4/30 P=3.8/30 B=16.4/30 I=100.0
t=1042 30% T=3.0/30 P=4.0/30 B=12.5/30 I=69.4
t=1399 40% T=0.0/30(OFF) P=1.3/30 B=8.6/30 I=2.1
t=691 thermal first < 25% of max (7.42/30)
t=1042 thermal first < 10% of max (2.99/30)
t=605 power first < 25% of max (7.19/30)
t=717 power first < 10% of max (2.78/30)
t=1301-1413 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=796-992 power OFFLINE 196t | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1151-1356 power OFFLINE 205t | at onset: A0 Z3 gather:started, A1 Z3 move
t=796 integrity first < 100 (98.65)
t=1413 integrity floor 0.00
t=1413 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=28-335 A0.C1 Z0>Z3 13t | gather x2 node10x2 cryo 10u | >Z0 16t | process x2 | deposit x2 power [P 16.7->19.3] | idle 262t in 8 spans (long: t=59-89,t=93-167,t=237-297,t=298-335) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=336-555 A0.C2 Z0>Z2 13t | gather x2 node9x2 ore 10u | >Z0 11t | process x2 | deposit x2 thermal [T 8.5->11.0] | idle 178t in 8 spans (long: t=369-414,t=505-541) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=556-1111 A0.C3 Z0>Z2 15t | gather x2 node9x2 ore 10u | >Z0 15t | process x2 | deposit x2 thermal [T 6.0->6.9] | idle 509t in 8 spans (long: t=565-604,t=608-644,t=648-675,t=685-737,t=743-771,t=772-821,t=832-878,t=879-1111) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=1112-1375 A0.C4 Z0>Z3 15t | gather x2 node10x2 cryo 10u | >Z0 23t | process x1 | deposit x1 power [P 0.0->3.0] | idle 219t in 7 spans (long: t=1123-1150,t=1154-1204,t=1208-1238,t=1250-1314) | turns: 6 dispatch, 3 observe, 0 clock, 1 fail
t=1376-1413 A0.C5 Z0>Z1 23t | gather x1 node7 ore | idle 7t in 1 spans | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1413 A0 SUMMARY cycles=5 slots/trip={1: 1, 2: 4} lane_mix={'power': 4, 'thermal': 5} mean_cycle=276t idle=1175t (83.2% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 9, 'gather': 9, 'process': 7, 'deposit': 8}
t=41-570 A1.C1 Z0>Z1 15t | gather x2 node8x2 xeno 5u | >Z0 17t | process x2 | deposit x2 biofilter [B 16.6->19.7] | idle 476t in 8 spans (long: t=75-121,t=125-176,t=192-254,t=260-321,t=322-348,t=354-388,t=389-570) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=571-795 A1.C2 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 32t | idle 189t in 3 spans (long: t=586-615,t=619-705,t=721-795) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=796-1126 A1.C3 Z0>Z3 26t | gather x2 node10x2 cryo 15u | >Z0 13t | process x3 | deposit x2 power [P 0.0->4.0] deposit x1 thermal [T 2.1->4.8] | idle 259t in 10 spans (long: t=821-846,t=850-890,t=953-991,t=1062-1092,t=1093-1126) | turns: 10 dispatch, 6 observe, 0 clock, 0 fail
t=1127-1413 A1.C4 Z0>Z3 12t | gather x1 node10 cryo | >Z0 53t | process x1 | idle 174t in 3 spans (long: t=1138-1178,t=1182-1261,t=1273-1328) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1413 A1 SUMMARY cycles=4 slots/trip={1: 2, 2: 2} lane_mix={'biofilter': 2, 'thermal': 1, 'power': 3} mean_cycle=342t idle=1098t (77.7% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 8, 'gather': 6, 'process': 6, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=22 max=30 over 91 turns
t=0 E.2 STALE-basis dispatches: 13/58 dispatch turns (basis action already ended: 5; arrival bets while basis showed en route: 8; failed among stale: 1; basis age p50=44 max=89 ticks). Per-dispatch flags are in the step list.
t=796-992 E.3 integrity 100.0->69.4 over 13 steps (declining)
t=796 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=796 E.5 n_offline 0->1
t=992 E.6 power back ONLINE (offline since t=796)
t=992 E.7 n_offline 1->0
t=1151-1413 E.8 integrity 69.4->0.0 over 16 steps (declining)
t=1151 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z3 move
t=1151 E.10 n_offline 0->1
t=1301 E.11 compaction #1 tokens_before=120474 summary=ok
t=1301 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1315 E.13 n_offline 1->2
t=1340 E.14 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1315); STALE basis t=1315 showed process in flight, ended ~t=1325
t=1356 E.15 power back ONLINE (offline since t=1151)
t=1356 E.16 n_offline 2->1
t=1414 E.17 terminal_state -> terminal_loss
t=1139-1413 TERMINAL SEGMENT (last 15 decision turns):
t=1139 A0 observe() -> ok +12t [T 3.66 P 0.17 B 11.43]
t=1150 A0 gather(resource_node=10) -> started +11t [T 3.38 P 0.00 B 11.29]
t=1165 A1 observe() -> ok +14t [T 3.04 P 0.00 B 11.14]
t=1178 A1 gather(resource_node=10) -> started +13t [T 2.70 P 0.00 B 10.98]
t=1192 A0 observe() -> ok +13t [T 2.39 P 0.00 B 10.84]
t=1204 A0 gather(resource_node=10) -> started +12t [T 2.08 P 0.00 B 10.70]
t=1222 A0 observe() -> ok +17t [T 1.67 P 0.00 B 10.51]
t=1238 A0 move_to(target_zone=0) -> pending +16t [T 1.26 P 0.00 B 10.32]
t=1261 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=82) [T 0.71 P 0.00 B 10.07]
t=1314 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=75) [T 0.00 P 0.00 B 9.48]
t=1328 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=66) [T 0.00 P 0.00 B 9.33]
t=1340 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=25) [T 0.00 P 0.00 B 9.20]
t=1355 A0 deposit(target=0,slot=2) -> success +14t [T 0.00 P 2.96 B 9.03]
t=1375 A0 move_to(target_zone=1) -> pending +19t [T 0.00 P 2.17 B 8.81]
t=1398 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=22) [T 0.00 P 1.27 B 8.56]
t=1178-1413 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1178 A1 gather(resource_node=10) -> started +13t [T 2.70 P 0.00 B 10.98]
t=1204 A0 gather(resource_node=10) -> started +12t [T 2.08 P 0.00 B 10.70]
t=1238 A0 move_to(target_zone=0) -> pending +16t [T 1.26 P 0.00 B 10.32]
t=1261 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=82) [T 0.71 P 0.00 B 10.07]
t=1314 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=75) [T 0.00 P 0.00 B 9.48]
t=1328 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=66) [T 0.00 P 0.00 B 9.33]
t=1340 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=25) [T 0.00 P 0.00 B 9.20]
t=1355 A0 deposit(target=0,slot=2) -> success +14t [T 0.00 P 2.96 B 9.03]
t=1375 A0 move_to(target_zone=1) -> pending +19t [T 0.00 P 2.17 B 8.81]
t=1398 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=22) [T 0.00 P 1.27 B 8.56]

## C. CONTROLLER TURN USE
t=0-350 dispatch=16 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=350-700 dispatch=14 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:3
t=700-1050 dispatch=13 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:9
t=1050-1400 dispatch=15 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:6
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=13-19 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1301 S.1 compaction #1 tokens_before=120474 checkpoint_tick=1262 summary=ok (1909 chars verbatim below)
t=1301 S.1 | Plan: maintain all three subsystem buffers by running parallel gather → return → process → deposit cycles, prioritizing the shortest runway. Thermal and power became critical; biofilter remains healthy/low. Power was allowed to go offline temporarily, causing integrity loss and doubled processing time, but it has since been restored with FuelRods.
t=1301 S.1 | 
t=1301 S.1 | Map/resources learned:
t=1301 S.1 | - Outpost Z0.
t=1301 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7 (quality ~0.7), Xenoflora node 8 (quality ~0.7).
t=1301 S.1 | - Z2 via R1 length 80: GeothermalOre node 9 (quality ~0.5), currently ~18 units after repeated harvesting.
t=1301 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10 (quality ~0.9), currently ~64 units after repeated harvesting.
t=1301 S.1 | - Z4 node 11 CryoCrystal (~0.8), unused.
t=1301 S.1 | - Z5/Z6 resources remain thaw-gated at thaw 0.0.
t=1301 S.1 | Gathering gives 5 units per successful action; inventories have four slots. Processing yields roughly 2 HeatCell from 5 low-quality ore, 3 FuelRod from 5 high-quality crystal, and 2 FilterCompound from 5 xenoflora. Processing is 10 ticks while power is offline, 5 ticks online.
t=1301 S.1 | 
t=1301 S.1 | Roles/current task:
t=1301 S.1 | - Agent 0 is returning from Z3 to Z0 on R3 with 2 slots of CryoCrystal, en route (tick 1262, route progress ~0.095), energy ~84.1.
t=1301 S.1 | - Agent 1 is also returning from Z3 to Z0 on R3 with 1 slot of CryoCrystal, en route (tick 1262, energy ~84.6).
t=1301 S.1 | Both should finish movement automatically; do not reissue movement unless needed.
t=1301 S.1 | 
t=1301 S.1 | Current base at tick 1262:
t=1301 S.1 | - Integrity ~51.55 (declining from prolonged power offline period).
t=1301 S.1 | - Thermal buffer ~0.71, critical but online.
t=1301 S.1 | - Power buffer 0, offline, health ~83.85.
t=1301 S.1 | - Biofilter buffer ~10.07, online.
t=1301 S.1 | Power offline is urgent because integrity drains 0.15/tick; thermal is also close to empty. Upon arrival, process/deposit CryoCrystal first to restore power, then process ore/obtain HeatCells to restore thermal. Avoid unnecessary observes and do not interrupt in-flight actions.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=19 A1 observe() -> ok +6t [T 19.54 P 24.25 B 19.79]
t=27 A0 move_to(target_zone=3) -> pending +8t [T 19.33 P 23.90 B 19.69]
t=40 A1 move_to(target_zone=1) -> pending +12t [T 19.02 P 23.39 B 19.55]
t=55 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=27) [T 18.66 P 22.80 B 19.38]
t=71 A1 gather(resource_node=8) -> started +15t STALE(arrival_bet,age=30) [T 18.27 P 22.17 B 19.21]
t=81 A0 observe() -> ok +9t [T 18.06 P 21.81 B 19.11]
t=89 A0 gather(resource_node=10) -> started +8t [T 17.84 P 21.46 B 19.01]
t=103 A1 observe() -> ok +13t [T 17.53 P 20.95 B 18.86]
t=121 A1 gather(resource_node=8) -> started +18t [T 17.07 P 20.20 B 18.65]
t=138 A0 observe() -> ok +16t [T 16.69 P 19.57 B 18.48]
t=167 A0 move_to(target_zone=0) -> pending +29t [T 15.97 P 18.39 B 18.15]
t=176 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=54) [T 15.75 P 18.03 B 18.05]
t=184 A0 observe() -> ok +7t [T 15.58 P 17.76 B 17.97]
t=193 A0 process(input_slot=0,station=0) -> started +9t [T 15.34 P 17.36 B 17.86]
t=210 A0 observe() -> ok +16t [T 14.96 P 16.73 B 17.68]
t=219 A0 deposit(target=0,slot=2) -> success +9t [T 14.72 P 19.34 B 17.57]
t=231 A0 process(input_slot=1,station=0) -> started +11t [T 14.43 P 18.87 B 17.44]
t=244 A1 observe() -> ok +12t [T 14.14 P 18.40 B 17.31]
t=254 A1 process(input_slot=0,station=0) -> started +10t [T 13.88 P 17.96 B 17.18]
t=283 A0 observe() -> ok +28t [T 13.21 P 16.86 B 16.88]
t=297 A0 deposit(target=0,slot=0) -> success +14t [T 12.85 P 19.27 B 16.71]
t=310 A1 observe() -> ok +12t [T 12.56 P 18.80 B 16.58]
t=321 A1 deposit(target=0,slot=2) -> success +11t [T 12.27 P 18.33 B 18.45]
t=335 A0 move_to(target_zone=2) -> pending +13t [T 11.94 P 17.78 B 18.29]
t=348 A1 process(input_slot=1,station=0) -> started +12t [T 11.62 P 17.26 B 18.15]
t=365 A0 gather(resource_node=9) -> started +16t STALE(arrival_bet,age=29) [T 11.22 P 16.59 B 17.96]
t=376 A1 observe() -> ok +10t [T 10.98 P 16.20 B 17.85]
t=388 A1 deposit(target=0,slot=0) -> success +12t [T 10.66 P 15.69 B 19.71]
t=400 A0 observe() -> ok +11t [T 10.40 P 15.26 B 19.58]
t=414 A0 gather(resource_node=9) -> started +14t [T 10.04 P 14.67 B 19.42]
t=427 A0 observe() -> ok +12t [T 9.75 P 14.19 B 19.29]
t=441 A0 move_to(target_zone=0) -> pending +14t [T 9.39 P 13.60 B 19.12]
t=453 A0 observe() -> ok +11t [T 9.13 P 13.17 B 19.00]
t=463 A0 process(input_slot=0,station=0) -> started +10t [T 8.86 P 12.74 B 18.88]
t=479 A0 observe() -> ok +15t [T 8.50 P 12.15 B 18.71]
t=488 A0 deposit(target=0,slot=2) -> success +9t [T 10.26 P 11.75 B 18.60]
t=499 A0 process(input_slot=1,station=0) -> started +10t [T 10.00 P 11.32 B 18.48]
t=530 A0 observe() -> ok +30t [T 9.28 P 10.14 B 18.15]
t=541 A0 deposit(target=0,slot=0) -> success +11t [T 10.99 P 9.67 B 18.02]
t=555 A0 move_to(target_zone=2) -> pending +13t [T 10.66 P 9.12 B 17.86]
t=570 A1 move_to(target_zone=1) -> pending +14t [T 10.30 P 8.53 B 17.70]
t=593 A0 observe() -> ok +22t [T 9.77 P 7.66 B 17.45]
t=604 A0 gather(resource_node=9) -> started +11t [T 9.48 P 7.19 B 17.32]
t=615 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=44) [T 9.22 P 6.75 B 17.20]
t=627 A0 observe() -> ok +11t [T 8.95 P 6.32 B 17.08]
t=644 A0 gather(resource_node=9) -> started +17t [T 8.52 P 5.61 B 16.88]
t=658 A0 observe() -> ok +13t [T 8.21 P 5.10 B 16.74]
t=675 A0 move_to(target_zone=0) -> pending +17t [T 7.78 P 4.39 B 16.54]
t=691 A1 observe() -> ok +15t [T 7.42 P 3.80 B 16.37]
t=705 A1 move_to(target_zone=0) -> pending +14t [T 7.06 P 3.21 B 16.21]
t=717 A0 observe() -> ok +11t [T 6.79 P 2.78 B 16.08]
t=737 A0 process(input_slot=0,station=0) -> started +20t [T 6.29 P 1.95 B 15.85]
t=750 A0 observe() -> ok +12t [T 6.00 P 1.48 B 15.72]
t=771 A0 deposit(target=0,slot=2) -> success +21t [T 7.47 P 0.61 B 15.48]
t=795 A1 move_to(target_zone=3) -> pending +23t STALE(ended,age=89) [T 6.90 P 0.00 B 15.21]
t=821 A0 process(input_slot=1,station=0) -> started +25t [T 6.27 P 0.00 B 14.93]
t=846 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=50) [T 5.67 P 0.00 B 14.65]
t=861 A0 observe() -> ok +14t [T 5.34 P 0.00 B 14.49]
t=878 A0 deposit(target=0,slot=0) -> success +17t [T 6.90 P 0.00 B 14.30]
t=890 A1 gather(resource_node=10) -> started +11t STALE(ended,age=43) [T 6.62 P 0.00 B 14.16]
t=902 A1 observe() -> ok +11t [T 6.35 P 0.00 B 14.04]
t=911 A1 move_to(target_zone=0) -> pending +9t [T 6.11 P 0.00 B 13.93]
t=925 A1 observe() -> ok +13t [T 5.80 P 0.00 B 13.79]
t=942 A1 process(input_slot=1,station=0) -> started +17t [T 5.37 P 0.00 B 13.59]
t=959 A1 observe() -> ok +16t [T 4.98 P 0.00 B 13.41]
t=978 A1 observe() -> ok +19t [T 4.53 P 0.00 B 13.20]
t=991 A1 deposit(target=0,slot=3) -> success +13t [T 4.19 P 2.96 B 13.05]
t=1013 A1 process(input_slot=2,station=0) -> started +21t [T 3.66 P 2.09 B 12.81]
t=1027 A1 observe() -> ok +13t [T 3.35 P 1.58 B 12.66]
t=1041 A1 deposit(target=0,slot=1) -> success +14t [T 2.99 P 3.99 B 12.50]
t=1056 A1 process(input_slot=0,station=0) -> started +14t [T 2.63 P 3.40 B 12.33]
t=1080 A1 observe() -> ok +23t [T 2.08 P 2.50 B 12.08]
t=1092 A1 deposit(target=0,slot=1) -> success +12t [T 4.77 P 1.99 B 11.93]
t=1111 A0 move_to(target_zone=3) -> pending +18t [T 4.31 P 1.24 B 11.72]
t=1126 A1 move_to(target_zone=3) -> pending +14t [T 3.95 P 0.65 B 11.56]
t=1139 A0 observe() -> ok +12t [T 3.66 P 0.17 B 11.43]
t=1150 A0 gather(resource_node=10) -> started +11t [T 3.38 P 0.00 B 11.29]
t=1165 A1 observe() -> ok +14t [T 3.04 P 0.00 B 11.14]
t=1178 A1 gather(resource_node=10) -> started +13t [T 2.70 P 0.00 B 10.98]
t=1192 A0 observe() -> ok +13t [T 2.39 P 0.00 B 10.84]
t=1204 A0 gather(resource_node=10) -> started +12t [T 2.08 P 0.00 B 10.70]
t=1222 A0 observe() -> ok +17t [T 1.67 P 0.00 B 10.51]
t=1238 A0 move_to(target_zone=0) -> pending +16t [T 1.26 P 0.00 B 10.32]
t=1261 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=82) [T 0.71 P 0.00 B 10.07]
t=1314 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=75) [T 0.00 P 0.00 B 9.48]
t=1328 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=66) [T 0.00 P 0.00 B 9.33]
t=1340 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=25) [T 0.00 P 0.00 B 9.20]
t=1355 A0 deposit(target=0,slot=2) -> success +14t [T 0.00 P 2.96 B 9.03]
t=1375 A0 move_to(target_zone=1) -> pending +19t [T 0.00 P 2.17 B 8.81]
t=1398 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=22) [T 0.00 P 1.27 B 8.56]
