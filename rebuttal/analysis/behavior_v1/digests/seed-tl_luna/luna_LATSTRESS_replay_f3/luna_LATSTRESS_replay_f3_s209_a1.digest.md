## H. HEADER
t=0-1354 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s209_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=209
t=0-1354 outcome=loss survival=1354/3500 realized_gap=28.13 cv=0.49 turns: decision=89 dispatch=47 dispatch_all=47 observe=42 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1354 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.160 censored=False infra_excluded=False
t=0-1354 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1354 digest_version=1.1 est_tokens=3917 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=348 10% T=17.6/30 P=14.3/30 B=16.2/30 I=100.0
t=695 20% T=12.3/30 P=3.6/30 B=14.3/30 I=100.0
t=1048 30% T=3.8/30 P=2.4/30 B=10.4/30 I=74.6
t=906 thermal first < 25% of max (7.26/30)
t=1095 thermal first < 10% of max (2.72/30)
t=617 power first < 25% of max (6.71/30)
t=712 power first < 10% of max (2.98/30)
t=1219-1318 thermal OFFLINE 99t | at onset: A0 Z0 move:success, A1 Z0 deposit
t=801-875 power OFFLINE 74t | at onset: A0 Z0 process:started, A1 Z3 move
t=968-1033 power OFFLINE 65t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=1190-1354 power OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z0 deposit
t=801 integrity first < 100 (97.90)
t=1354 integrity floor 0.00
t=1354 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=36-711 A0.C1 Z0>Z1 17t | gather x3 node7x3 ore 15u | >Z0 18t | process x3 | deposit x3 thermal [T 14.2->16.7] | idle 611t in 11 spans (long: t=64-105,t=109-148,t=211-251,t=252-277,t=283-336,t=337-430,t=436-511,t=512-711) | turns: 11 dispatch, 9 observe, 0 clock, 0 fail
t=712-1112 A0.C2 Z0>Z3 12t | gather x1 node10 cryo 5u | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 361t in 5 spans (long: t=766-800,t=811-874,t=875-1112) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1113-1354 A0.C3 Z0>Z1 20t | gather x1 node7 ore 5u | >Z0 17t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 158t in 4 spans (long: t=1128-1176,t=1252-1317) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=0-1354 A0 SUMMARY cycles=3 slots/trip={1: 2, 3: 1} lane_mix={'thermal': 4, 'power': 1} mean_cycle=439t idle=1130t (83.5% of survival; threshold 3t of loop 50t) turns={'observe': 19, 'move_to': 6, 'gather': 5, 'process': 5, 'deposit': 5}
t=44-395 A1.C1 Z0>Z3 17t | gather x2 node10x2 cryo 10u | >Z0 19t | process x2 | deposit x2 power [P 13.6->16.1] | idle 306t in 8 spans (long: t=82-124,t=128-186,t=198-232,t=238-298,t=316-377) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=396-770 A1.C2 Z0>Z1 35t | gather x3 node8x3 xeno 15u | >Z0 21t | process x1 | deposit x1 biofilter [B 12.4->14.3] | idle 324t in 7 spans (long: t=411-452,t=456-569,t=573-616,t=695-770) | turns: 7 dispatch, 7 observe, 0 clock, 0 fail
t=771-1354 A1.C3 Z0>Z3 14t | gather x2 node10x2 cryo 20u | >Z0 32t | process x4 | deposit x2 power [P 0.0->4.2] deposit x1 biofilter [B 9.5->11.3] | idle 501t in 10 spans (long: t=782-829,t=833-905,t=909-935,t=947-983,t=994-1032,t=1053-1078,t=1100-1146,t=1147-1329) | turns: 11 dispatch, 10 observe, 0 clock, 0 fail
t=0-1354 A1 SUMMARY cycles=3 slots/trip={2: 2, 3: 1} lane_mix={'power': 4, 'biofilter': 3} mean_cycle=436t idle=1131t (83.5% of survival; threshold 3t of loop 50t) turns={'observe': 23, 'move_to': 6, 'gather': 7, 'process': 7, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=23 max=41 over 89 turns
t=0 E.2 STALE-basis dispatches: 1/47 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=34 max=34 ticks). Per-dispatch flags are in the step list.
t=801-875 E.3 integrity 100.0->86.9 over 5 steps (declining)
t=801 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 move
t=801 E.5 n_offline 0->1
t=875 E.6 power back ONLINE (offline since t=801)
t=875 E.7 n_offline 1->0
t=968-1033 E.8 integrity 86.9->74.6 over 5 steps (declining)
t=968 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=968 E.10 n_offline 0->1
t=1033 E.11 power back ONLINE (offline since t=968)
t=1033 E.12 n_offline 1->0
t=1190-1354 E.13 integrity 74.6->0.0 over 12 steps (declining)
t=1190 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z0 deposit
t=1190 E.15 n_offline 0->1
t=1219 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=1219 E.17 n_offline 1->2
t=1307 E.18 compaction #1 tokens_before=121255 summary=ok
t=1318 E.19 thermal back ONLINE (offline since t=1219)
t=1318 E.20 n_offline 2->1
t=1360 E.21 terminal_state -> terminal_loss
t=1112-1354 TERMINAL SEGMENT (last 15 decision turns):
t=1112 A0 move_to(target_zone=1) -> pending +17t [T 2.29 P 2.81 B 9.71]
t=1133 A1 observe() -> ok +20t [T 1.81 P 2.02 B 9.49]
t=1146 A1 deposit(target=0,slot=0) -> success +13t [T 1.47 P 1.47 B 11.34]
t=1160 A0 observe() -> ok +13t [T 1.16 P 0.96 B 11.19]
t=1176 A0 gather(resource_node=7) -> started +16t [T 0.75 P 0.29 B 11.01]
t=1190 A0 observe() -> ok +13t [T 0.44 P 0.00 B 10.86]
t=1201 A0 move_to(target_zone=0) -> pending +11t [T 0.15 P 0.00 B 10.73]
t=1219 A0 observe() -> ok +17t [T 0.00 P 0.00 B 10.54]
t=1241 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 10.29]
t=1259 A0 observe() -> ok +17t [T 0.00 P 0.00 B 10.10]
t=1272 A0 observe() -> ok +13t [T 0.00 P 0.00 B 9.96]
t=1317 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 9.45]
t=1329 A1 process(input_slot=2,station=0) -> started +11t [T 2.69 P 0.00 B 9.32]
t=1340 A1 observe() -> ok +10t [T 2.45 P 0.00 B 9.21]
t=1351 A1 observe() -> ok +11t [T 2.18 P 0.00 B 9.09]
t=1047-1354 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1047 A1 process(input_slot=3,station=0) -> started +14t [T 3.85 P 2.37 B 10.43]
t=1078 A1 deposit(target=0,slot=0) -> success +13t [T 3.10 P 4.15 B 10.09]
t=1094 A1 process(input_slot=1,station=0) -> started +15t [T 2.72 P 3.52 B 9.91]
t=1112 A0 move_to(target_zone=1) -> pending +17t [T 2.29 P 2.81 B 9.71]
t=1146 A1 deposit(target=0,slot=0) -> success +13t [T 1.47 P 1.47 B 11.34]
t=1176 A0 gather(resource_node=7) -> started +16t [T 0.75 P 0.29 B 11.01]
t=1201 A0 move_to(target_zone=0) -> pending +11t [T 0.15 P 0.00 B 10.73]
t=1241 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 10.29]
t=1317 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 9.45]
t=1329 A1 process(input_slot=2,station=0) -> started +11t [T 2.69 P 0.00 B 9.32]

## C. CONTROLLER TURN USE
t=0-350 dispatch=16 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=350-700 dispatch=10 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:8
t=700-1050 dispatch=12 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:7
t=1050-1400 dispatch=9 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=13-20 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1307 S.1 compaction #1 tokens_before=121255 checkpoint_tick=1272 summary=ok (2091 chars verbatim below)
t=1307 S.1 | Plan: maintain all three subsystem buffers by running parallel gather → return → process → deposit loops. Thermal is the most urgent subsystem, followed by power; biofilter has been healthier but also needs periodic xenoflora deliveries.
t=1307 S.1 | 
t=1307 S.1 | Roles:
t=1307 S.1 | - Agent 0: primarily geothermal ore for HeatCells, currently at outpost with 5 GeothermalOre in slot 1 and no action in flight. Needs to deposit the already processed HeatCell in agent 0’s prior state? Current snapshot shows agent 0 inventory: slot 1 HeatCell x3, ready to deposit immediately.
t=1307 S.1 | - Agent 1: primarily CryoCrystal for FuelRods and XenofloraSample for FilterCompounds. Currently at outpost, idle, with two XenofloraSample slots (5 each); agent 1 has no HeatCell/FuelRod currently.
t=1307 S.1 | 
t=1307 S.1 | Current base at tick ~1272: integrity 32.6, thermal buffer 0/offline (health ~96.8), power buffer 0/offline (health ~87.1), biofilter buffer ~10/online. Two offline subsystems cause severe integrity cascade (0.6/tick plus cold damage). Immediate priority is deposit Agent 0’s HeatCell x3 to restore thermal before integrity reaches zero. Then process/deposit available resources rapidly, especially power-restoring FuelRods.
t=1307 S.1 | 
t=1307 S.1 | Map/resource knowledge:
t=1307 S.1 | - Z1: GeothermalOre node 7 (about 76 units, quality ~0.7) and XenofloraSample node 8 (about 80, quality ~0.7), both always accessible.
t=1307 S.1 | - Z3: CryoCrystal node 10 (about 77, quality ~0.9), always accessible.
t=1307 S.1 | - Z2: GeothermalOre node 9 (~30, quality ~0.5).
t=1307 S.1 | - Z4: CryoCrystal node 11 (~120, quality ~0.8).
t=1307 S.1 | - Z5/Z6 resources are thaw-gated at thaw ≥0.5 and are currently inaccessible.
t=1307 S.1 | - Routes are all traversable frozen; Z0–Z1 and Z0–Z3 were used successfully.
t=1307 S.1 | 
t=1307 S.1 | Processing yields observed: 5 ore at quality .7 → 3 HeatCells; 5 crystal at quality .9 → 3 FuelRods; 5 xenoflora at quality .7 → 2 FilterCompounds. Power offline doubles processing to 10 ticks, causing major delays.
t=1307 S.1 | 
t=1307 S.1 | Next: immediately deposit Agent 0’s HeatCell slot 1. Then use Agent 1’s xenoflora to process/deposit FilterCompound if useful, while sending an agent to gather ore/crystal. Avoid long observations; latency consumes many ticks.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=20 A1 observe() -> ok +7t [T 19.52 P 24.21 B 19.78]
t=35 A0 move_to(target_zone=1) -> pending +15t [T 19.14 P 23.58 B 19.60]
t=43 A1 move_to(target_zone=3) -> pending +7t [T 18.94 P 23.27 B 19.51]
t=53 A0 observe() -> ok +9t [T 18.73 P 22.91 B 19.41]
t=60 A0 gather(resource_node=7) -> started +7t [T 18.54 P 22.60 B 19.33]
t=78 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=34) [T 18.10 P 21.89 B 19.13]
t=88 A0 observe() -> ok +9t [T 17.89 P 21.54 B 19.03]
t=105 A0 gather(resource_node=7) -> started +17t [T 17.46 P 20.83 B 18.83]
t=116 A1 observe() -> ok +10t [T 17.22 P 20.43 B 18.72]
t=124 A1 gather(resource_node=10) -> started +8t [T 17.00 P 20.08 B 18.62]
t=137 A0 observe() -> ok +12t [T 16.71 P 19.61 B 18.49]
t=148 A0 gather(resource_node=7) -> started +11t [T 16.42 P 19.14 B 18.36]
t=160 A0 observe() -> ok +11t [T 16.16 P 18.70 B 18.23]
t=168 A0 move_to(target_zone=0) -> pending +8t [T 15.94 P 18.35 B 18.13]
t=178 A1 observe() -> ok +9t [T 15.73 P 17.99 B 18.03]
t=186 A1 move_to(target_zone=0) -> pending +8t [T 15.51 P 17.64 B 17.94]
t=195 A0 observe() -> ok +8t [T 15.32 P 17.32 B 17.85]
t=205 A0 process(input_slot=0,station=0) -> started +10t [T 15.06 P 16.89 B 17.73]
t=218 A1 observe() -> ok +12t [T 14.77 P 16.42 B 17.59]
t=232 A1 process(input_slot=0,station=0) -> started +14t [T 14.41 P 15.83 B 17.43]
t=243 A0 observe() -> ok +10t [T 14.17 P 15.44 B 17.32]
t=251 A0 deposit(target=0,slot=3) -> success +8t [T 16.95 P 15.08 B 17.22]
t=277 A0 process(input_slot=1,station=0) -> started +25t [T 16.33 P 14.06 B 16.93]
t=289 A1 observe() -> ok +11t [T 16.06 P 13.62 B 16.81]
t=298 A1 deposit(target=0,slot=2) -> success +9t [T 15.82 P 16.23 B 16.70]
t=310 A1 process(input_slot=1,station=0) -> started +11t [T 15.54 P 15.76 B 16.57]
t=323 A0 observe() -> ok +12t [T 15.25 P 15.29 B 16.43]
t=336 A0 deposit(target=0,slot=0) -> success +13t [T 17.91 P 14.74 B 16.28]
t=348 A1 observe() -> ok +11t [T 17.65 P 14.30 B 16.16]
t=377 A1 deposit(target=0,slot=0) -> success +29t [T 16.93 P 16.12 B 15.83]
t=395 A1 move_to(target_zone=1) -> pending +17t [T 16.50 P 15.41 B 15.63]
t=407 A0 observe() -> ok +11t [T 16.23 P 14.98 B 15.51]
t=430 A0 process(input_slot=2,station=0) -> started +23t [T 15.66 P 14.04 B 15.24]
t=442 A1 observe() -> ok +11t [T 15.39 P 13.60 B 15.12]
t=452 A1 gather(resource_node=8) -> started +10t [T 15.13 P 13.17 B 15.00]
t=484 A0 observe() -> ok +31t [T 14.38 P 11.95 B 14.66]
t=511 A0 deposit(target=0,slot=0) -> success +27t [T 16.71 P 10.85 B 14.35]
t=553 A1 observe() -> ok +41t [T 15.73 P 9.23 B 13.90]
t=569 A1 gather(resource_node=8) -> started +16t [T 15.32 P 8.56 B 13.71]
t=592 A1 observe() -> ok +22t [T 14.79 P 7.70 B 13.46]
t=616 A1 gather(resource_node=8) -> started +24t [T 14.19 P 6.71 B 13.19]
t=630 A1 observe() -> ok +13t [T 13.88 P 6.20 B 13.04]
t=638 A1 move_to(target_zone=0) -> pending +8t [T 13.66 P 5.85 B 12.95]
t=650 A1 observe() -> ok +11t [T 13.40 P 5.42 B 12.82]
t=660 A1 observe() -> ok +10t [T 13.16 P 5.02 B 12.71]
t=671 A1 process(input_slot=0,station=0) -> started +11t [T 12.87 P 4.55 B 12.58]
t=684 A1 observe() -> ok +12t [T 12.58 P 4.08 B 12.45]
t=694 A1 deposit(target=0,slot=3) -> success +10t [T 12.32 P 3.64 B 14.33]
t=711 A0 move_to(target_zone=3) -> pending +16t [T 11.91 P 2.98 B 14.14]
t=724 A0 observe() -> ok +12t [T 11.62 P 2.50 B 14.01]
t=734 A0 gather(resource_node=10) -> started +10t [T 11.36 P 2.07 B 13.89]
t=745 A0 observe() -> ok +10t [T 11.12 P 1.68 B 13.78]
t=754 A0 move_to(target_zone=0) -> pending +9t [T 10.88 P 1.28 B 13.67]
t=770 A1 move_to(target_zone=3) -> pending +15t [T 10.50 P 0.65 B 13.49]
t=785 A0 observe() -> ok +14t [T 10.16 P 0.10 B 13.33]
t=800 A0 process(input_slot=0,station=0) -> started +15t [T 9.78 P 0.00 B 13.16]
t=815 A1 observe() -> ok +14t [T 9.44 P 0.00 B 13.00]
t=829 A1 gather(resource_node=10) -> started +14t [T 9.08 P 0.00 B 12.84]
t=849 A0 observe() -> ok +19t [T 8.62 P 0.00 B 12.63]
t=874 A0 deposit(target=0,slot=1) -> success +25t [T 8.00 P 2.96 B 12.34]
t=892 A1 observe() -> ok +17t [T 7.59 P 2.29 B 12.15]
t=905 A1 gather(resource_node=10) -> started +13t [T 7.26 P 1.74 B 12.00]
t=923 A1 observe() -> ok +17t [T 6.85 P 1.07 B 11.81]
t=935 A1 move_to(target_zone=0) -> pending +12t [T 6.54 P 0.56 B 11.67]
t=968 A1 observe() -> ok +32t [T 5.77 P 0.00 B 11.31]
t=983 A1 process(input_slot=0,station=0) -> started +15t [T 5.38 P 0.00 B 11.14]
t=1002 A1 observe() -> ok +18t [T 4.95 P 0.00 B 10.94]
t=1016 A1 observe() -> ok +14t [T 4.62 P 0.00 B 10.78]
t=1032 A1 deposit(target=0,slot=0) -> success +16t [T 4.21 P 2.96 B 10.60]
t=1047 A1 process(input_slot=3,station=0) -> started +14t [T 3.85 P 2.37 B 10.43]
t=1065 A1 observe() -> ok +17t [T 3.44 P 1.70 B 10.24]
t=1078 A1 deposit(target=0,slot=0) -> success +13t [T 3.10 P 4.15 B 10.09]
t=1094 A1 process(input_slot=1,station=0) -> started +15t [T 2.72 P 3.52 B 9.91]
t=1112 A0 move_to(target_zone=1) -> pending +17t [T 2.29 P 2.81 B 9.71]
t=1133 A1 observe() -> ok +20t [T 1.81 P 2.02 B 9.49]
t=1146 A1 deposit(target=0,slot=0) -> success +13t [T 1.47 P 1.47 B 11.34]
t=1160 A0 observe() -> ok +13t [T 1.16 P 0.96 B 11.19]
t=1176 A0 gather(resource_node=7) -> started +16t [T 0.75 P 0.29 B 11.01]
t=1190 A0 observe() -> ok +13t [T 0.44 P 0.00 B 10.86]
t=1201 A0 move_to(target_zone=0) -> pending +11t [T 0.15 P 0.00 B 10.73]
t=1219 A0 observe() -> ok +17t [T 0.00 P 0.00 B 10.54]
t=1241 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 10.29]
t=1259 A0 observe() -> ok +17t [T 0.00 P 0.00 B 10.10]
t=1272 A0 observe() -> ok +13t [T 0.00 P 0.00 B 9.96]
t=1317 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 9.45]
t=1329 A1 process(input_slot=2,station=0) -> started +11t [T 2.69 P 0.00 B 9.32]
t=1340 A1 observe() -> ok +10t [T 2.45 P 0.00 B 9.21]
t=1351 A1 observe() -> ok +11t [T 2.18 P 0.00 B 9.09]
