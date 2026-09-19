## H. HEADER
t=0-1478 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s206_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=206
t=0-1478 outcome=loss survival=1478/3500 realized_gap=24.96 cv=0.53 turns: decision=108 dispatch=58 dispatch_all=58 observe=50 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1478 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.177 censored=False infra_excluded=False
t=0-1478 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1478 digest_version=1.1 est_tokens=4573 compressed=none warnings=0

## M. BUFFER MILESTONES
t=17 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=349 10% T=17.6/30 P=17.3/30 B=16.1/30 I=100.0
t=700 20% T=12.2/30 P=6.4/30 B=14.3/30 I=100.0
t=1040 30% T=7.0/30 P=0.9/30 B=10.5/30 I=93.1
t=1392 40% T=0.0/30(OFF) P=1.5/30 B=8.6/30 I=33.6
t=905 thermal first < 25% of max (7.28/30)
t=1217 thermal first < 10% of max (2.79/30)
t=600 power first < 25% of max (7.38/30)
t=865 power first < 10% of max (2.95/30)
t=1338-1478 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 process:pending
t=948-987 power OFFLINE 39t | at onset: A0 Z0 move, A1 Z0 process:started
t=1075-1356 power OFFLINE 281t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1442-1478 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 deposit
t=948 integrity first < 100 (98.80)
t=1478 integrity floor 0.00
t=1478 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=32-348 A0.C1 Z0>Z1 17t | gather x3 node7x3 ore 10u | >Z0 22t | process x2 | deposit x2 thermal [T 14.6->18.4] | idle 259t in 9 spans (long: t=60-107,t=111-141,t=202-247,t=248-285,t=316-348) | turns: 9 dispatch, 6 observe, 0 clock, 0 fail
t=349-773 A0.C2 Z0>Z3 11t | gather x1 node10 cryo 10u | >Z0 10t | process x2 | deposit x1 thermal [T 13.1->15.8] deposit x1 power [P 6.9->9.4] | idle 383t in 7 spans (long: t=360-398,t=402-448,t=460-502,t=508-548,t=549-588,t=594-624,t=625-773) | turns: 7 dispatch, 5 observe, 0 clock, 0 fail
t=774-1074 A0.C3 Z0>Z1 15t | gather x1 node7 ore 5u | >Z0 14t | process x1 | deposit x1 thermal [T 4.5->7.0] | idle 258t in 5 spans (long: t=789-825,t=829-918,t=934-1010,t=1040-1074) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1075-1366 A0.C4 Z0>Z1 25t | gather x1 node8 xeno 5u | >Z0 18t | process x1 | deposit x1 biofilter [B 7.7->9.6] | idle 244t in 5 spans (long: t=1090-1127,t=1131-1226,t=1276-1302,t=1303-1366) | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=1367-1478 A0.C5 Z0>Z1 25t | gather x1 node7 ore 5u | >Z0 18t | process x1 | idle 52t in 3 spans | turns: 4 dispatch, 5 observe, 0 clock, 0 fail
t=0-1478 A0 SUMMARY cycles=5 slots/trip={1: 4, 3: 1} lane_mix={'thermal': 5, 'power': 1, 'biofilter': 1} mean_cycle=288t idle=1196t (80.9% of survival; threshold 3t of loop 50t) turns={'observe': 27, 'move_to': 10, 'gather': 7, 'process': 7, 'deposit': 6}
t=40-359 A1.C1 Z0>Z3 17t | gather x2 node10x2 cryo 10u | >Z0 11t | process x2 | deposit x2 power [P 14.8->17.8] | idle 274t in 8 spans (long: t=51-81,t=85-124,t=128-175,t=215-267,t=268-295,t=301-335) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=360-599 A1.C2 Z0>Z1 18t | gather x1 node8 xeno 5u | >Z0 20t | process x1 | deposit x1 biofilter [B 13.8->15.6] | idle 197t in 5 spans (long: t=375-421,t=425-482,t=498-527,t=533-575) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=600-788 A1.C3 Z0>Z3 12t | gather x1 node10 cryo 5u | >Z0 15t | process x1 | deposit x1 power [P 4.8->7.2] | idle 154t in 5 spans (long: t=611-652,t=656-684,t=696-724,t=730-755,t=756-788) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=789-1057 A1.C4 Z0>Z3 16t | gather x1 node10 cryo | >Z0 26t | process x1 | deposit x1 power [P 0.0->3.0] | idle 229t in 5 spans (long: t=800-864,t=890-947,t=958-986,t=987-1057) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1058-1478 A1.C5 Z0>Z3 17t | gather x1 node10 cryo 5u | >Z0 21t | process x1 | deposit x1 power [P 0.0->3.0] | idle 259t in 4 spans (long: t=1069-1099,t=1103-1244,t=1256-1328) | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=0-1478 A1 SUMMARY cycles=5 slots/trip={1: 4, 2: 1} lane_mix={'power': 5, 'biofilter': 1} mean_cycle=287t idle=1113t (75.3% of survival; threshold 3t of loop 50t) turns={'observe': 23, 'move_to': 10, 'gather': 6, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=26 over 108 turns
t=0 E.2 STALE-basis dispatches: 5/58 dispatch turns (basis action already ended: 2; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=33 max=53 ticks). Per-dispatch flags are in the step list.
t=948-987 E.3 integrity 100.0->93.1 over 4 steps (declining)
t=948 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=948 E.5 n_offline 0->1
t=987 E.6 power back ONLINE (offline since t=948)
t=987 E.7 n_offline 1->0
t=1075-1478 E.8 integrity 93.1->0.0 over 32 steps (declining)
t=1075 E.9 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1075 E.10 n_offline 0->1
t=1217 E.11 compaction #1 tokens_before=120294 summary=ok
t=1338 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:pending
t=1338 E.13 n_offline 1->2
t=1356 E.14 power back ONLINE (offline since t=1075)
t=1356 E.15 n_offline 2->1
t=1442 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=1442 E.17 n_offline 1->2
t=1482 E.18 terminal_state -> terminal_loss
t=1302-1478 TERMINAL SEGMENT (last 15 decision turns):
t=1302 A0 deposit(target=0,slot=1) -> success +10t [T 0.73 P 0.00 B 9.62]
t=1319 A1 observe() -> ok +16t [T 0.34 P 0.00 B 9.44]
t=1328 A1 process(input_slot=0,station=0) -> started +9t [T 0.10 P 0.00 B 9.33]
t=1338 A1 observe() -> ok +9t [T 0.00 P 0.00 B 9.23]
t=1347 A1 observe() -> ok +9t [T 0.00 P 0.00 B 9.13]
t=1355 A1 deposit(target=0,slot=1) -> success +8t [T 0.00 P 2.96 B 9.03]
t=1366 A0 move_to(target_zone=1) -> pending +10t [T 0.00 P 2.53 B 8.91]
t=1380 A0 observe() -> ok +13t [T 0.00 P 2.02 B 8.77]
t=1392 A0 observe() -> ok +12t [T 0.00 P 1.54 B 8.63]
t=1402 A0 gather(resource_node=7) -> started +10t [T 0.00 P 1.11 B 8.51]
t=1415 A0 observe() -> ok +12t [T 0.00 P 0.64 B 8.38]
t=1423 A0 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.28 B 8.28]
t=1442 A0 observe() -> ok +18t [T 0.00 P 0.00 B 8.08]
t=1454 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.00 B 7.94]
t=1473 A0 observe() -> ok +18t [T 0.00 P 0.00 B 7.74]
t=1226-1478 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1226 A0 move_to(target_zone=0) -> pending +9t [T 2.55 P 0.00 B 8.45]
t=1244 A1 move_to(target_zone=0) -> pending +7t [T 2.12 P 0.00 B 8.26]
t=1265 A0 process(input_slot=0,station=0) -> started +11t [T 1.62 P 0.00 B 8.02]
t=1302 A0 deposit(target=0,slot=1) -> success +10t [T 0.73 P 0.00 B 9.62]
t=1328 A1 process(input_slot=0,station=0) -> started +9t [T 0.10 P 0.00 B 9.33]
t=1355 A1 deposit(target=0,slot=1) -> success +8t [T 0.00 P 2.96 B 9.03]
t=1366 A0 move_to(target_zone=1) -> pending +10t [T 0.00 P 2.53 B 8.91]
t=1402 A0 gather(resource_node=7) -> started +10t [T 0.00 P 1.11 B 8.51]
t=1423 A0 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.28 B 8.28]
t=1454 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.00 B 7.94]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:8
t=350-700 dispatch=14 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=700-1050 dispatch=12 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:7
t=1050-1400 dispatch=11 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=1400-1750 dispatch=3 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3
t=1275-1292 longest consecutive observe run: 3 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1217 S.1 compaction #1 tokens_before=120294 checkpoint_tick=1156 summary=ok (2483 chars verbatim below)
t=1217 S.1 | Plan: Maintain all three subsystem buffers by running parallel gather → return → process → deposit loops, prioritizing power (shortest runway), then thermal, while keeping biofilter supplied. Use Zone 1 for geothermal/xenoflora and Zone 3 for cryo crystals; both routes are traversable. Outpost is Zone 0.
t=1217 S.1 | 
t=1217 S.1 | Map/resources learned:
t=1217 S.1 | - Z1 node 7 GeothermalOre, quality ~0.7, plentiful (~75–80); node 8 XenofloraSample, quality ~0.7, plentiful (~75–80).
t=1217 S.1 | - Z3 node 10 CryoCrystal, quality ~0.9, plentiful (~72–77).
t=1217 S.1 | - Z2 node 9 geothermal (~30, quality .5), Z4 node 11 crystal (~120, quality .8); Z5/Z6 resources are thaw-gated and currently inaccessible at thaw 0.
t=1217 S.1 | - Travel: Z0–Z1 route length 134.2; Z0–Z3 length 94.9. Travel consumes substantial energy but agents regenerate at base.
t=1217 S.1 | - Processing yields from 5 units: ~3 HeatCells, ~3 FuelRods, ~2 FilterCompounds.
t=1217 S.1 | 
t=1217 S.1 | Completed several initial loops:
t=1217 S.1 | - Deposited multiple HeatCells, FuelRods, and FilterCompounds.
t=1217 S.1 | - Current buffers have repeatedly been restored, but latency and travel caused power to empty temporarily.
t=1217 S.1 | - Integrity fell from 100 to ~79 due to power offline; power health is ~93 and decaying, so recovery is urgent. Thermal buffer ~4.26 and critical; biofilter ~9.24 and online/low.
t=1217 S.1 | - Power offline doubles processing duration (10 ticks), but depositing FuelRod restores it and health recovers if done before health reaches zero.
t=1217 S.1 | - Do not interrupt in-flight gather/process actions; observe to let them finish.
t=1217 S.1 | 
t=1217 S.1 | Current state:
t=1217 S.1 | - Agent 0: in Z1, idle after successfully gathering 5 XenofloraSample into slot 0. Task should be move to Z0 immediately, then process and deposit FilterCompound. It has no other inventory.
t=1217 S.1 | - Agent 1: in Z3, currently gathering CryoCrystal (in-flight; likely completes soon), with no completed inventory yet. After completion, move directly to Z0, process/deposit FuelRod. Power buffer is empty, so processing will take 10 ticks.
t=1217 S.1 | - Base at last observation tick 1156: integrity ~79; thermal buffer 4.26; power buffer 0/offline; biofilter 9.24. One subsystem offline only, so cascade remains survivable if power is restored promptly.
t=1217 S.1 | 
t=1217 S.1 | Next actions: first issue `move_to(agent 0, target_zone 0)` (gather is complete), then observe agent 1 once to confirm crystal gather completion and issue its move home. As agents arrive, process/deposit power crystal first, then xenoflora/ore as needed. After power is online, refill thermal aggressively; biofilter remains secondary but must not be neglected.

## X. STEP LIST
t=17 A0 observe() -> ok +16t [T 19.59 P 24.33 B 19.81]
t=23 A1 observe() -> ok +6t [T 19.45 P 24.09 B 19.75]
t=31 A0 move_to(target_zone=1) -> pending +8t [T 19.23 P 23.74 B 19.65]
t=39 A1 move_to(target_zone=3) -> pending +7t [T 19.04 P 23.43 B 19.56]
t=49 A0 observe() -> ok +9t [T 18.82 P 23.07 B 19.46]
t=56 A0 gather(resource_node=7) -> started +7t [T 18.63 P 22.76 B 19.37]
t=81 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=41) [T 18.03 P 21.77 B 19.09]
t=94 A0 observe() -> ok +12t [T 17.74 P 21.30 B 18.96]
t=107 A0 gather(resource_node=7) -> started +13t [T 17.41 P 20.75 B 18.81]
t=115 A1 observe() -> ok +7t [T 17.24 P 20.47 B 18.73]
t=124 A1 gather(resource_node=10) -> started +9t [T 17.00 P 20.08 B 18.62]
t=133 A0 observe() -> ok +8t [T 16.81 P 19.77 B 18.53]
t=141 A0 gather(resource_node=7) -> started +8t [T 16.59 P 19.41 B 18.43]
t=155 A1 observe() -> ok +13t [T 16.28 P 18.90 B 18.29]
t=164 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 16.04 P 18.51 B 18.18]
t=175 A1 move_to(target_zone=0) -> pending +10t [T 15.78 P 18.07 B 18.06]
t=187 A0 observe() -> ok +11t [T 15.51 P 17.64 B 17.94]
t=196 A0 process(input_slot=0,station=0) -> started +9t [T 15.27 P 17.25 B 17.83]
t=209 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=33) [T 14.96 P 16.73 B 17.68]
t=224 A0 observe() -> ok +14t [T 14.62 P 16.18 B 17.53]
t=247 A0 deposit(target=0,slot=3) -> success +23t [T 17.05 P 15.24 B 17.26]
t=258 A1 observe() -> ok +10t [T 16.81 P 14.85 B 17.15]
t=267 A1 deposit(target=0,slot=2) -> success +9t [T 16.57 P 17.45 B 17.04]
t=285 A0 process(input_slot=1,station=0) -> started +17t [T 16.14 P 16.74 B 16.84]
t=295 A1 process(input_slot=1,station=0) -> started +9t [T 15.90 P 16.35 B 16.73]
t=306 A0 observe() -> ok +10t [T 15.66 P 15.96 B 16.62]
t=315 A0 deposit(target=0,slot=0) -> success +9t [T 18.42 P 15.56 B 16.51]
t=326 A1 observe() -> ok +10t [T 18.18 P 15.17 B 16.40]
t=335 A1 deposit(target=0,slot=0) -> success +9t [T 17.94 P 17.78 B 16.29]
t=348 A0 move_to(target_zone=3) -> pending +12t [T 17.62 P 17.26 B 16.15]
t=359 A1 move_to(target_zone=1) -> pending +10t [T 17.36 P 16.83 B 16.03]
t=378 A0 observe() -> ok +18t [T 16.93 P 16.12 B 15.83]
t=398 A0 gather(resource_node=10) -> started +20t [T 16.42 P 15.30 B 15.60]
t=410 A1 observe() -> ok +11t [T 16.16 P 14.86 B 15.47]
t=421 A1 gather(resource_node=8) -> started +11t [T 15.87 P 14.39 B 15.34]
t=434 A0 observe() -> ok +12t [T 15.58 P 13.92 B 15.21]
t=448 A0 move_to(target_zone=0) -> pending +14t [T 15.22 P 13.33 B 15.04]
t=459 A1 observe() -> ok +10t [T 14.98 P 12.93 B 14.93]
t=482 A1 move_to(target_zone=0) -> pending +23t [T 14.41 P 11.99 B 14.67]
t=502 A0 process(input_slot=2,station=0) -> started +19t STALE(arrival_bet,age=53) [T 13.93 P 11.20 B 14.45]
t=517 A1 observe() -> ok +14t [T 13.59 P 10.65 B 14.29]
t=527 A1 process(input_slot=0,station=0) -> started +10t [T 13.33 P 10.22 B 14.17]
t=538 A0 observe() -> ok +10t [T 13.09 P 9.82 B 14.06]
t=548 A0 deposit(target=0,slot=1) -> success +10t [T 15.82 P 9.39 B 13.94]
t=565 A1 observe() -> ok +16t [T 15.44 P 8.76 B 13.76]
t=575 A1 deposit(target=0,slot=1) -> success +10t [T 15.18 P 8.33 B 15.64]
t=588 A0 process(input_slot=0,station=0) -> started +12t [T 14.86 P 7.82 B 15.50]
t=599 A1 move_to(target_zone=3) -> pending +10t [T 14.60 P 7.38 B 15.38]
t=612 A0 observe() -> ok +12t [T 14.31 P 6.91 B 15.24]
t=624 A0 deposit(target=0,slot=1) -> success +12t [T 14.00 P 9.40 B 15.10]
t=639 A1 observe() -> ok +14t [T 13.66 P 8.85 B 14.95]
t=652 A1 gather(resource_node=10) -> started +13t [T 13.33 P 8.30 B 14.79]
t=668 A1 observe() -> ok +15t [T 12.97 P 7.71 B 14.63]
t=684 A1 move_to(target_zone=0) -> pending +16t [T 12.56 P 7.04 B 14.44]
t=700 A0 observe() -> ok +15t [T 12.20 P 6.45 B 14.27]
t=712 A1 observe() -> ok +12t [T 11.91 P 5.98 B 14.14]
t=724 A1 process(input_slot=0,station=0) -> started +12t [T 11.60 P 5.46 B 14.00]
t=741 A1 observe() -> ok +16t [T 11.22 P 4.83 B 13.82]
t=755 A1 deposit(target=0,slot=1) -> success +14t [T 10.86 P 7.24 B 13.65]
t=773 A0 move_to(target_zone=1) -> pending +17t [T 10.42 P 6.54 B 13.46]
t=788 A1 move_to(target_zone=3) -> pending +14t [T 10.06 P 5.94 B 13.29]
t=805 A0 observe() -> ok +16t [T 9.68 P 5.32 B 13.11]
t=825 A0 gather(resource_node=7) -> started +20t [T 9.18 P 4.49 B 12.88]
t=844 A1 observe() -> ok +18t [T 8.74 P 3.78 B 12.68]
t=864 A1 gather(resource_node=10) -> started +20t [T 8.24 P 2.95 B 12.45]
t=878 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 7.90 P 2.40 B 12.30]
t=905 A0 observe() -> ok +26t [T 7.28 P 1.38 B 12.01]
t=918 A0 move_to(target_zone=0) -> pending +13t [T 6.94 P 0.83 B 11.85]
t=933 A1 observe() -> ok +14t [T 6.61 P 0.28 B 11.70]
t=947 A1 process(input_slot=0,station=0) -> started +14t [T 6.25 P 0.00 B 11.53]
t=961 A1 observe() -> ok +13t [T 5.94 P 0.00 B 11.39]
t=973 A1 observe() -> ok +12t [T 5.65 P 0.00 B 11.26]
t=986 A1 deposit(target=0,slot=1) -> success +13t [T 5.31 P 2.96 B 11.10]
t=999 A0 observe() -> ok +12t [T 5.02 P 2.49 B 10.97]
t=1010 A0 process(input_slot=0,station=0) -> started +11t [T 4.74 P 2.02 B 10.84]
t=1022 A0 observe() -> ok +11t [T 4.47 P 1.58 B 10.72]
t=1039 A0 deposit(target=0,slot=1) -> success +17t [T 7.04 P 0.87 B 10.52]
t=1057 A1 move_to(target_zone=3) -> pending +17t [T 6.61 P 0.17 B 10.32]
t=1074 A0 move_to(target_zone=1) -> pending +16t [T 6.20 P 0.00 B 10.13]
t=1088 A1 observe() -> ok +13t [T 5.89 P 0.00 B 9.99]
t=1099 A1 gather(resource_node=10) -> started +11t [T 5.60 P 0.00 B 9.86]
t=1115 A0 observe() -> ok +15t [T 5.24 P 0.00 B 9.69]
t=1127 A0 gather(resource_node=8) -> started +12t [T 4.93 P 0.00 B 9.55]
t=1143 A1 observe() -> ok +15t [T 4.57 P 0.00 B 9.38]
t=1156 A0 observe() -> ok +13t [T 4.26 P 0.00 B 9.24]
t=1226 A0 move_to(target_zone=0) -> pending +9t [T 2.55 P 0.00 B 8.45]
t=1237 A1 observe() -> ok +10t [T 2.31 P 0.00 B 8.34]
t=1244 A1 move_to(target_zone=0) -> pending +7t [T 2.12 P 0.00 B 8.26]
t=1254 A0 observe() -> ok +9t [T 1.90 P 0.00 B 8.16]
t=1265 A0 process(input_slot=0,station=0) -> started +11t [T 1.62 P 0.00 B 8.02]
t=1275 A0 observe() -> ok +9t [T 1.40 P 0.00 B 7.92]
t=1283 A0 observe() -> ok +8t [T 1.21 P 0.00 B 7.84]
t=1292 A0 observe() -> ok +9t [T 0.99 P 0.00 B 7.74]
t=1302 A0 deposit(target=0,slot=1) -> success +10t [T 0.73 P 0.00 B 9.62]
t=1319 A1 observe() -> ok +16t [T 0.34 P 0.00 B 9.44]
t=1328 A1 process(input_slot=0,station=0) -> started +9t [T 0.10 P 0.00 B 9.33]
t=1338 A1 observe() -> ok +9t [T 0.00 P 0.00 B 9.23]
t=1347 A1 observe() -> ok +9t [T 0.00 P 0.00 B 9.13]
t=1355 A1 deposit(target=0,slot=1) -> success +8t [T 0.00 P 2.96 B 9.03]
t=1366 A0 move_to(target_zone=1) -> pending +10t [T 0.00 P 2.53 B 8.91]
t=1380 A0 observe() -> ok +13t [T 0.00 P 2.02 B 8.77]
t=1392 A0 observe() -> ok +12t [T 0.00 P 1.54 B 8.63]
t=1402 A0 gather(resource_node=7) -> started +10t [T 0.00 P 1.11 B 8.51]
t=1415 A0 observe() -> ok +12t [T 0.00 P 0.64 B 8.38]
t=1423 A0 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.28 B 8.28]
t=1442 A0 observe() -> ok +18t [T 0.00 P 0.00 B 8.08]
t=1454 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.00 B 7.94]
t=1473 A0 observe() -> ok +18t [T 0.00 P 0.00 B 7.74]
