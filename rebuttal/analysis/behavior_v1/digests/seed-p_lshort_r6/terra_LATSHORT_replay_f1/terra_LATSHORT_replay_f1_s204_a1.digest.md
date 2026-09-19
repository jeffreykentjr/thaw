## H. HEADER
t=0-3500 unit_id=seed-p_lshort_r6/terra_LATSHORT_replay_f1/s204_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 6.0Hz effort=low seed=204
t=0-3500 outcome=win survival=3500/3500 realized_gap=12.25 cv=0.54 turns: decision=303 dispatch=278 dispatch_all=278 observe=19 clock=0 get_rules=0 no_tool=0 fail=6
t=0-3500 compactions=3 (summary capped 1, unavailable 0) deposits by 2000/4000/8000/final=43/73/73/73 cost_usd=5.553 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-3500 digest_version=1.1 est_tokens=12994 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/21 P=24.6/30 B=19.9/20 I=100.0
t=347 10% T=17.7/21 P=17.3/30 B=16.2/20 I=100.0
t=692 20% T=15.4/21 P=15.8/30 B=16.4/20 I=100.0
t=1042 30% T=13.0/21 P=14.0/30 B=19.1/20 I=100.0
t=1391 40% T=10.6/21 P=12.3/30 B=19.4/20 I=100.0
t=1738 50% T=11.3/21 P=7.6/30 B=15.6/20 I=100.0
t=2100 60% T=11.6/21 P=2.3/30 B=11.6/20 I=100.0
t=2447 70% T=15.3/21 P=0.7/30 B=15.8/20 I=100.0
t=2753 80% T=7.9/21 P=4.5/30 B=12.4/20 I=89.0
t=3140 90% T=4.8/21 P=2.3/30 B=8.1/20 I=80.2
t=3500 100% T=1.9/21 P=1.2/30 B=4.1/20 I=36.6
t=2870 thermal first < 25% of max (5.12/21)
t=3004 thermal first < 10% of max (1.90/21)
t=1212 power first < 25% of max (7.30/30)
t=1895 power first < 10% of max (1.41/30)
t=3435 biofilter first < 25% of max (4.86/20)
t=3340-3461 thermal OFFLINE 121t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=2468-2478 power OFFLINE 10t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=2579-2639 power OFFLINE 60t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z3 gather
t=2870-2920 power OFFLINE 50t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z3 move
t=3210-3293 power OFFLINE 83t | at onset: A0 Z1 gather:started, A1 R3 move
t=3450-3487 power OFFLINE 37t | at onset: A0 Z0 process:success, A1 Z0 process
t=2468 integrity first < 100 (99.40)
t=3487 integrity floor 36.57
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-278 A0.C1 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 14t | process x4 | deposit x2 thermal [T 15.2->20.1] | idle 184t in 12 spans (long: t=247-278) | turns: 12 dispatch, 2 observe, 0 clock, 0 fail
t=279-508 A0.C2 Z0>Z1 20t | gather x2 node8x2 xeno 5u | >Z0 18t | process x2 | deposit x2 thermal [T 17.2->20.3] deposit x2 biofilter [B 15.2->18.9] | idle 174t in 10 spans | turns: 10 dispatch, 2 observe, 0 clock, 0 fail
t=509-804 A0.C3 Z0>Z1 18t | gather x4 node8x4 xeno 15u | >Z0 18t | process x4 | deposit x3 biofilter [B 16.0->20.0] | idle 221t in 13 spans (long: t=735-762) | turns: 13 dispatch, 1 observe, 0 clock, 0 fail
t=805-1041 A0.C4 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 22t | process x2 | deposit x1 biofilter [B 18.0->19.9] deposit x2 thermal [T 7.6->13.2] | idle 182t in 9 spans (long: t=820-854,t=858-919) | turns: 9 dispatch, 0 observe, 0 clock, 0 fail
t=1042-1349 A0.C5 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 7.3->15.0] | idle 239t in 15 spans (long: t=1065-1101,t=1321-1349) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=1350-1687 A0.C6 Z0>Z1 17t | gather x3 node7x3 ore 10u | >Z0 14t | process x3 | deposit x3 thermal [T 6.9->13.3] | idle 273t in 11 spans (long: t=1379-1420,t=1424-1457,t=1461-1487,t=1566-1601,t=1619-1652,t=1653-1687) | turns: 11 dispatch, 1 observe, 0 clock, 0 fail
t=1688-1967 A0.C7 Z0>Z3 14t | gather x3 node10x3 cryo 10u | >Z0 14t | process x3 | deposit x3 power [P 1.4->8.2] | idle 223t in 11 spans (long: t=1724-1751,t=1835-1900) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1968-2213 A0.C8 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 1.5->10.2] | idle 178t in 14 spans (long: t=2001-2029) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2214-2512 A0.C9 Z0>Z1 20t | gather x4 node8x4 xeno 15u | >Z0 16t | process x4 | deposit x4 biofilter [B 9.2->15.8] | idle 223t in 13 spans (long: t=2405-2432,t=2447-2512) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2513-2677 A0.C10 Z0>Z3 19t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 124t in 6 spans (long: t=2546-2578,t=2639-2677) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=2678-2835 A0.C11 Z0>Z3 12t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 2.1->4.5] | idle 123t in 4 spans (long: t=2753-2835) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2836-2974 A0.C12 Z0>Z3 18t | gather x1 node10 cryo | >Z0 50t | process x1 (2 stalls) | deposit x1 power [P 1.3->3.9] | idle 102t in 7 spans (long: t=2947-2974) | turns: 6 dispatch, 0 observe, 0 clock, 2 fail
t=2975-3139 A0.C13 Z0>Z1 20t | gather x2 node7x2 ore 5u | >Z0 21t | process x2 | deposit x2 thermal [T 0.2->5.3] | idle 111t in 8 spans | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=3140-3349 A0.C14 Z0>Z1 14t | gather x2 node8x2 xeno 5u | >Z0 22t | process x1 | idle 164t in 5 spans (long: t=3155-3186,t=3240-3313,t=3319-3349) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=3350-3500 A0.C15 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 20t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 69t in 4 spans (long: t=3372-3400) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=15 slots/trip={1: 4, 2: 4, 3: 2, 4: 5} lane_mix={'thermal': 12, 'biofilter': 12, 'power': 14} mean_cycle=231t idle=2590t (74.0% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 31, 'gather': 38, 'process': 39, 'deposit': 38}
t=27-286 A1.C1 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 22t | process x4 | deposit x2 power [P 16.7->20.9] | idle 194t in 12 spans (long: t=133-160,t=257-286) | turns: 12 dispatch, 2 observe, 0 clock, 0 fail
t=287-526 A1.C2 Z0>Z3 12t | gather x2 node10x2 cryo 5u | >Z0 30t | process x2 | deposit x4 power [P 15.0->22.6] | idle 192t in 10 spans (long: t=367-418) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=527-867 A1.C3 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 14.1->22.0] | idle 273t in 14 spans (long: t=747-793,t=838-867) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=868-1092 A1.C4 Z0>Z2 52t | gather x3 node9x3 ore 10u | >Z0 12t | process x2 | deposit x2 thermal [T 12.5->16.0] | idle 179t in 9 spans (long: t=877-926,t=963-990,t=1021-1052) | turns: 9 dispatch, 0 observe, 0 clock, 0 fail
t=1093-1402 A1.C5 Z0>Z1 24t | gather x3 node8x3 xeno 15u | >Z0 18t | process x4 | deposit x3 biofilter [B 16.9->20.0] deposit x1 thermal [T 9.0->10.6] | idle 238t in 13 spans (long: t=1253-1296,t=1310-1339,t=1363-1390) | turns: 13 dispatch, 1 observe, 0 clock, 0 fail
t=1403-1701 A1.C6 Z0>Z3 18t | gather x3 node10x3 cryo 10u | >Z0 10t | process x3 | deposit x3 power [P 5.4->10.6] | idle 242t in 11 spans (long: t=1414-1439,t=1443-1474,t=1551-1580,t=1598-1623,t=1662-1701) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1702-2019 A1.C7 Z0>Z1 19t | gather x3 node7x3 ore 10u | >Z0 14t | process x3 | deposit x3 thermal [T 7.2->13.9] | idle 253t in 11 spans (long: t=1846-1918,t=1949-1975) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=2020-2337 A1.C8 Z0>Z1 25t | gather x4 node7x4 ore 15u | >Z0 15t | process x4 | deposit x4 thermal [T 9.5->18.3] | idle 242t in 14 spans (long: t=2195-2224) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2338-2531 A1.C9 Z0>Z4 20t | gather x2 node11x2 cryo 5u | >Z0 29t | process x2 | deposit x2 power [P 0.0->3.1] | idle 127t in 9 spans (long: t=2499-2531) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=2532-2665 A1.C10 Z0>Z3 11t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 3.0->5.5] | idle 94t in 5 spans (long: t=2561-2588,t=2621-2649) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2666-3062 A1.C11 Z0>Z4 24t | gather x4 node11x4 cryo 15u | >Z0 27t | process x4 | deposit x4 power [P 0.0->6.3] | idle 304t in 14 spans (long: t=2729-2823,t=2957-2984) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=3063-3500 A1.C12 Z0>Z4 10t | gather x4 node11x4 cryo 15u | >Z0 28t | process x5 | deposit x4 power [P 0.0->2.0] | idle 319t in 14 spans (long: t=3084-3110,t=3333-3359,t=3390-3420,t=3426-3486) | turns: 15 dispatch, 5 observe, 0 clock, 1 fail
t=0-3500 A1 SUMMARY cycles=12 slots/trip={1: 1, 2: 2, 3: 4, 4: 5} lane_mix={'power': 24, 'thermal': 10, 'biofilter': 3} mean_cycle=288t idle=2657t (75.9% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 24, 'gather': 37, 'process': 38, 'deposit': 39}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=9 p90=14 max=25 over 303 turns
t=0 E.2 STALE-basis dispatches: 190/284 dispatch turns (basis action already ended: 143; arrival bets while basis showed en route: 47; failed among stale: 4; basis age p50=21 max=97 ticks). Per-dispatch flags are in the step list.
t=913 E.3 compaction #1 tokens_before=120379 summary=ok
t=1312 E.4 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1289); STALE basis t=1289 showed process in flight, ended ~t=1294
t=1895 E.5 compaction #2 tokens_before=120949 summary=CAPPED (2970 chars kept)
t=2467 E.6 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2457); STALE basis t=2457 showed process in flight, ended ~t=2462
t=2468-2478 E.7 integrity 100.0->98.0 over 2 steps (declining)
t=2468 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=2468 E.9 n_offline 0->1
t=2478 E.10 power back ONLINE (offline since t=2468)
t=2478 E.11 n_offline 1->0
t=2579-2639 E.12 integrity 98.0->89.0 over 6 steps (declining)
t=2579 E.13 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z3 gather
t=2579 E.14 n_offline 0->1
t=2627 E.15 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2599); STALE basis t=2599 showed process in flight, ended ~t=2609
t=2639 E.16 power back ONLINE (offline since t=2579)
t=2639 E.17 n_offline 1->0
t=2806 E.18 compaction #3 tokens_before=120689 summary=ok
t=2870-2920 E.19 integrity 89.0->81.1 over 6 steps (declining)
t=2870 E.20 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z3 move
t=2870 E.21 n_offline 0->1
t=2877 E.22 A0 process(input_slot=0,station=0) -> failed_precondition [out of range: 22.9 > 10.0] valid=false | at R3>Z0@0.09; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2870)
t=2887 E.23 A0 process(input_slot=0,station=0) -> failed_precondition [out of range: 22.9 > 10.0] valid=false | at R3>Z0@0.76; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2878)
t=2920 E.24 power back ONLINE (offline since t=2870)
t=2920 E.25 n_offline 1->0
t=3090 E.26 integrity 81.1->80.2 over 1 steps (declining)
t=3210-3293 E.27 integrity 80.2->66.1 over 8 steps (declining)
t=3210 E.28 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 R3 move
t=3210 E.29 n_offline 0->1
t=3246 E.30 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=3235); STALE basis t=3235 showed process in flight, ended ~t=3245
t=3293 E.31 power back ONLINE (offline since t=3210)
t=3293 E.32 n_offline 1->0
t=3340-3487 E.33 integrity 66.1->36.6 over 13 steps (declining)
t=3340 E.34 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=3340 E.35 n_offline 0->1
t=3450 E.36 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=3450 E.37 n_offline 1->2
t=3461 E.38 thermal back ONLINE (offline since t=3340)
t=3461 E.39 n_offline 2->1
t=3487 E.40 power back ONLINE (offline since t=3450)
t=3487 E.41 n_offline 1->0
t=3507 E.42 terminal_state -> terminal_win
t=3368-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3368 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=18) [T 0.00 P 0.97 B 5.59]
t=3381 A1 observe() -> ok +12t [T 0.00 P 0.50 B 5.46]
t=3389 A1 deposit(target=0,slot=0) -> success +8t [T 0.00 P 2.14 B 5.36]
t=3400 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=31) [T 0.00 P 1.71 B 5.24]
t=3420 A1 process(input_slot=3,station=0) -> started +19t [T 0.00 P 0.92 B 5.02]
t=3434 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=33) [T 0.00 P 0.37 B 4.86]
t=3450 A0 observe() -> ok +15t [T 0.00 P 0.00 B 4.69]
t=3460 A0 deposit(target=0,slot=3) -> success +10t [T 2.98 P 0.00 B 4.57]
t=3473 A1 observe() -> ok +12t [T 2.69 P 0.00 B 4.44]
t=3486 A1 deposit(target=0,slot=0) -> success +13t [T 2.35 P 1.96 B 4.29]
t=3332-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3332 A1 deposit(target=0,slot=0) -> success +10t [T 0.14 P 2.39 B 5.99]
t=3349 A0 move_to(target_zone=1) -> pending +9t [T 0.00 P 1.72 B 5.80]
t=3359 A1 process(input_slot=2,station=0) -> started +9t [T 0.00 P 1.32 B 5.69]
t=3368 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=18) [T 0.00 P 0.97 B 5.59]
t=3389 A1 deposit(target=0,slot=0) -> success +8t [T 0.00 P 2.14 B 5.36]
t=3400 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=31) [T 0.00 P 1.71 B 5.24]
t=3420 A1 process(input_slot=3,station=0) -> started +19t [T 0.00 P 0.92 B 5.02]
t=3434 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=33) [T 0.00 P 0.37 B 4.86]
t=3460 A0 deposit(target=0,slot=3) -> success +10t [T 2.98 P 0.00 B 4.57]
t=3486 A1 deposit(target=0,slot=0) -> success +13t [T 2.35 P 1.96 B 4.29]

## C. CONTROLLER TURN USE
t=0-350 dispatch=31 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:15
t=350-700 dispatch=30 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:15
t=700-1050 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=1050-1400 dispatch=32 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:15 A1:16
t=1400-1750 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:13
t=1750-2100 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:13
t=2100-2450 dispatch=36 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:22 A1:14
t=2450-2800 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:10 A1:12
t=2800-3150 dispatch=31 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:15 A1:14
t=3150-3500 dispatch=22 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:12
t=9-13 longest consecutive observe run: 2 turns, 4 ticks
t=2877-2887 longest same-args repeated-failure run: A0 process(input_slot=0,station=0) x2

## S. COMPACTION SUMMARIES
t=913 S.1 compaction #1 tokens_before=120379 checkpoint_tick=868 summary=ok (2755 chars verbatim below)
t=913 S.1 | We are in endurance survival, tick ~868/3500. No subsystem has gone offline; integrity remains 100. Thaw has stayed 0 so far, but all initial always-accessible resources remain usable. Main operational loop is gather 4 raw slots where possible, return to Z0, process in parallel at station 0 (two slots), and deposit processed goods.
t=913 S.1 | 
t=913 S.1 | Current base at tick 868:
t=913 S.1 | - Thermal buffer 11.17/21, health 100, online — now the most urgent.
t=913 S.1 | - Power 20.84/30, health 100, online.
t=913 S.1 | - Biofilter 19.04/20, health 100, online.
t=913 S.1 | Thermal drain 0.024/tick, power 0.03936, bio 0.01104; drains rise over episode. Keep all online, especially avoid two simultaneous offline.
t=913 S.1 | 
t=913 S.1 | Agents:
t=913 S.1 | - Agent 0 is in Z1, energy ~79.9, currently harvesting GeothermalOre node 7 (first gather already completed; inventory likely has one 5-unit ore slot). It has one old FilterCompound still in slot 3, so only 3 ore slots available unless it returns/deposits it. Role: thermal recovery. Finish up to 3 ore gathers (each 3 ticks), return Z0, process ore into HeatCells (5 ore at q0.7 yields 3), and deposit promptly. Thermal buffer only ~11, so do not delay return excessively.
t=913 S.1 | - Agent 1 is traveling Z0->Z2 on route R1, energy ~98.7, empty inventory. Role: supplemental thermal recovery using Z2 GeothermalOre node 9 (quality ~0.5 yields only ~2 HeatCells per 5 ore); gather up to 4 then return/process/deposit. It was sent to Z2 because simultaneous harvesting node 7 in Z1 is impossible/undesirable. Could instead redirect to Z1 after it reaches Z2, but Z2 is fine as backup.
t=913 S.1 | 
t=913 S.1 | Map/nodes:
t=913 S.1 | - Z1 (R0, ~15 ticks each way): node 7 GeothermalOre q~69.65, q~0.70; node 8 Xenoflora q~62.19, q~0.70. Best early thermal/bio lane.
t=913 S.1 | - Z2 (R1, ~9 ticks each way): node 9 GeothermalOre q~30, q~0.50, inferior output.
t=913 S.1 | - Z3 (R3, ~11 ticks): node 10 CryoCrystal q~47.4, q~0.9; best power lane.
t=913 S.1 | - Z4 crystal q~120, q~0.8, farther via Z3.
t=913 S.1 | - Z5/Z6 thaw-gated >=0.5 and currently inaccessible. Z6 ore quality ~1 when unlocked.
t=913 S.1 | Node quantities regen and have been partly depleted by prior cycles. Repeated harvest creates noise but no fauna events yet. No corruption observed; both clean.
t=913 S.1 | 
t=913 S.1 | Earlier cycles successfully stocked/used multiple full batches:
t=913 S.1 | - Xenoflora at Z1 processed to FilterCompound: 5 q0.7 -> 2 units.
t=913 S.1 | - Crystal at Z3 processed to FuelRod: 5 q0.9 -> 3 units.
t=913 S.1 | - Ore at Z1 processed to HeatCell: 5 q0.7 -> 3 units.
t=913 S.1 | Do not forget processing output must be deposited manually. Station is ID 0, outpost target ID 0.
t=913 S.1 | 
t=913 S.1 | Next: prioritize Agent 0’s thermal delivery. Have Agent 1 gather supplemental Z2 ore. Once thermal restored near cap, switch Agent 0 back to bio at Z1 and Agent 1 to power at Z3, based on buffer/runway. Use nonblocking actions; observe only to check arrival/completion without interrupting.
t=1895 S.2 compaction #2 tokens_before=120949 checkpoint_tick=1841 summary=capped (2970 chars verbatim below)
t=1895 S.2 | Tick ~1841/3500. Integrity still 100; all subsystems online. Thaw remains 0.0 everywhere, so only always-accessible Z1 ore/xenoflora, Z2 ore, Z3/Z4 crystal lanes are usable. No fauna, leviathans, or corruption events so far.
t=1895 S.2 | 
t=1895 S.2 | Current base:
t=1895 S.2 | - Thermal 8.82/21, online, low. Drain 0.024/tick (rises across episode).
t=1895 S.2 | - Power 3.54/30, online but critical. This is immediate priority; avoid it hitting zero because processing doubles and cascade begins.
t=1895 S.2 | - Biofilter 14.46/20, online and adequately safe.
t=1895 S.2 | - Integrity 100.
t=1895 S.2 | 
t=1895 S.2 | Current agents:
t=1895 S.2 | - Agent 0: in Z0, energy ~97, currently processing CryoCrystal slot 0 (started tick 1830; normal 5 ticks; should already/soon be complete). Inventory before process: 3x CryoCrystal 5 units q~0.9 in slots 0,1,2. Processing yield is 3 FuelRods per slot. Once processing completes, output likely occupies an available empty slot (often slot3 or slot0 depending on input). Deposit it immediately to recover power, then process/deposit remaining two crystal slots one at a time. Role: emergency power recovery.
t=1895 S.2 | - Agent 1: in Z0, energy ~70, currently processing GeothermalOre slot 0 (started tick 1841). Inventory: 3x ore 5 units q~0.7, yields 3 HeatCells each. Role: thermal recovery; once its first process completes, process remaining ore sequentially and deposit HeatCells promptly. Do not send it out until it clears this load or thermal is restored.
t=1895 S.2 | 
t=1895 S.2 | Critical next actions:
t=1895 S.2 | 1. Check/handle Agent 0’s completed FuelRod output and deposit it instantly. Power is ~3.5 only (~90 ticks nominal), but one deposit adds 3 and more crystal stock is on hand.
t=1895 S.2 | 2. Continue A0 process/deposit all 3 crystal loads to power buffer ~12+.
t=1895 S.2 | 3. In parallel complete A1’s 3 ore process/deposit cycle to thermal ~17.
t=1895 S.2 | 4. Then send one agent to Z1 Xenoflora to restock bio (3-4 samples; q~0.7 gives 2 FilterCompound each), and later power/thermal cycles based on runway. Power should generally remain highest priority because it drains fastest.
t=1895 S.2 | 
t=1895 S.2 | Map/resources:
t=1895 S.2 | - Z1 via R0: Geothermal node 7, q currently about 52/80, quality ~0.7; Xenoflora node 8 ~68/80, q~0.7. Route ~15 ticks each way. Node 7 has been repeatedly harvested but regenerates; still usable.
t=1895 S.2 | - Z2 via R1: ore ~23/30 q~0.5, short ~9 ticks but poor output (2 HeatCells). Backup only.
t=1895 S.2 | - Z3 via R3: Cryo node 10 ~18.5/80 q~0.9. Repeated harvest depleted it heavily but it regenerates; 3 slots remain feasible intermittently. Route ~11 ticks each way. Z4 has crystal ~120 q~0.8 but farther, and may become preferable if Z3 gets too low.
t=1895 S.2 | - Z5/6 remain inaccessible due thaw>=0.5 gate. Z6 ore will be excellent q~1 when unlocked.
t=1895 S.2 | 
t=1895 S.2 | Operational notes:
t=1895 S.2 | - Calls have unusually large replay latency (often 8–25 ticks), so issue actions decisively and avoid redundant polling.
t=1895 S.2 | - Gather 3 ticks, process 5 ticks, inventories 4 slots. Processing output placement can shift: always inspect/depositable slots or observe if uncertain. Depositing an incorrect empty slot fails harmlessly but wastes time.
t=1895 S.2 | - Current
t=2806 S.3 compaction #3 tokens_before=120689 checkpoint_tick=2753 summary=ok (2687 chars verbatim below)
t=2806 S.3 | Tick 2753/3500. Integrity 89.05 after two recent short power-off events; all subsystems currently online but Power is critically low again. No fauna/corruption/thaw events. Thaw is still 0.0 everywhere, so only Z1/Z2 ore, Z1 xenoflora, Z3/Z4 crystal accessible.
t=2806 S.3 | 
t=2806 S.3 | Current base:
t=2806 S.3 | - Thermal 7.93/21, online, low; needs ore soon.
t=2806 S.3 | - Power 4.47/30, online, critical; absolute priority. Health 96.35 after outages.
t=2806 S.3 | - Biofilter 12.39/20, safe.
t=2806 S.3 | - Integrity 89.05.
t=2806 S.3 | 
t=2806 S.3 | Current agents:
t=2806 S.3 | - Agent 0: Z0, energy 100, empty inventory, idle after successfully processing/depositing one Z3 crystal load for +3 FuelRod at tick 2753. Role should now switch to thermal recovery (Z1 ore, quality ~0.7, yields 3 HeatCells/slot) OR emergency power support if A1 cannot return promptly.
t=2806 S.3 | - Agent 1: Z4, energy ~72.5, in a crystal gathering sequence. It has at least 2 gathered CryoCrystal slots (5 units, q~0.8; yields only 2 FuelRod each), probably its second gather is complete/near complete. It needs to fill all 4 slots then return to Z0 via Z4-Z3-Z0 (about 21 travel ticks) and process/deposit sequentially. This will provide ~8 power, but transit plus processing is long, so do not rely solely on it to prevent another outage.
t=2806 S.3 | 
t=2806 S.3 | Map/resource facts:
t=2806 S.3 | - Z1 node 7 GeothermalOre ~48.6/80, q~0.7, regen .018; Z1 node 8 Xenoflora ~67.9/80, q~0.7, regen .0216.
t=2806 S.3 | - Z2 ore ~30/30 q~0.5 (only 2 HeatCells/slot).
t=2806 S.3 | - Z3 node 10 CryoCrystal is severely depleted (~3.2/80), q~0.9, regen .0216. It can yield one 5-unit slot roughly intermittently; use only emergency single-slot trips.
t=2806 S.3 | - Z4 node 11 crystal ~109/120, q~0.8, regen .024, plentiful. Four slots yield 8 FuelRods total.
t=2806 S.3 | - Z5/Z6 inaccessible thaw-gated despite episode being well underway.
t=2806 S.3 | 
t=2806 S.3 | Critical operational lesson:
t=2806 S.3 | Power drain is fast (~0.039/tick) and tool replay latency is huge (8–20 ticks). We repeatedly let Power hit zero while agents traveled, causing doubled 10-tick processing and integrity loss. Always deposit processed FuelRod in its actual output slot: when processing raw in slot 0 with empty inventory, output often appears in slot 1; inspect `can_deposit` when possible. Failed deposit guesses cost valuable ticks.
t=2806 S.3 | 
t=2806 S.3 | Next plan:
t=2806 S.3 | 1. Have A1 finish remaining Z4 crystal gathers (up to 4), then return ASAP; process/deposit FuelRods immediately at Z0.
t=2806 S.3 | 2. Send A0 to Z1 for 3–4 ore slots, return and process/deposit thermal; Thermal is only ~330 ticks runway but is declining.
t=2806 S.3 | 3. Monitor Power; if it drops toward ~2 while A1 is far, A0 should instead make an emergency Z3 single-slot crystal trip only if Z3 regenerated to >=5, but Z4 is the sustainable power lane.
t=2806 S.3 | 4. Keep Bio ignored until below ~7–8; a full Z1 xenoflora trip adds ~8 FilterCompound.

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=13 A1 observe() -> ok +4t [T 19.69 P 24.49 B 19.86]
t=20 A0 move_to(target_zone=1) -> pending +7t [T 19.50 P 24.17 B 19.77]
t=26 A1 move_to(target_zone=3) -> pending +5t [T 19.35 P 23.94 B 19.70]
t=33 A0 observe() -> ok +6t [T 19.21 P 23.70 B 19.64]
t=41 A1 observe() -> ok +8t [T 19.02 P 23.39 B 19.55]
t=47 A0 gather(resource_node=7) -> started +6t STALE(arrival_bet,age=14) [T 18.85 P 23.11 B 19.47]
t=53 A1 gather(resource_node=10) -> started +5t [T 18.70 P 22.87 B 19.40]
t=62 A0 gather(resource_node=7) -> started +8t STALE(ended,age=14) [T 18.49 P 22.52 B 19.30]
t=69 A1 gather(resource_node=10) -> started +6t STALE(ended,age=15) [T 18.32 P 22.24 B 19.23]
t=78 A0 gather(resource_node=7) -> started +8t STALE(ended,age=15) [T 18.10 P 21.89 B 19.13]
t=91 A1 gather(resource_node=10) -> started +12t STALE(ended,age=21) [T 17.79 P 21.38 B 18.98]
t=98 A0 gather(resource_node=7) -> started +6t STALE(ended,age=19) [T 17.62 P 21.10 B 18.91]
t=105 A1 gather(resource_node=10) -> started +6t STALE(ended,age=13) [T 17.46 P 20.83 B 18.83]
t=114 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=15) [T 17.24 P 20.47 B 18.73]
t=121 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=15) [T 17.07 P 20.20 B 18.65]
t=129 A1 observe() -> ok +7t [T 16.90 P 19.92 B 18.58]
t=144 A0 observe() -> ok +15t [T 16.54 P 19.33 B 18.41]
t=152 A0 process(input_slot=0,station=0) -> started +8t [T 16.33 P 18.98 B 18.31]
t=160 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=31) [T 16.14 P 18.66 B 18.22]
t=170 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=17) [T 15.90 P 18.27 B 18.11]
t=178 A1 process(input_slot=1,station=0) -> started +7t STALE(ended,age=17) [T 15.70 P 17.95 B 18.02]
t=189 A0 process(input_slot=2,station=0) -> started +10t STALE(ended,age=18) [T 15.44 P 17.52 B 17.90]
t=199 A1 process(input_slot=2,station=0) -> started +9t STALE(ended,age=20) [T 15.20 P 17.13 B 17.79]
t=209 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 17.96 P 16.73 B 17.68]
t=218 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 17.74 P 19.38 B 17.58]
t=226 A0 process(input_slot=3,station=0) -> started +7t [T 17.55 P 19.07 B 17.49]
t=234 A1 process(input_slot=3,station=0) -> started +7t [T 17.36 P 18.75 B 17.41]
t=246 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=19) [T 20.07 P 18.28 B 17.27]
t=256 A1 deposit(target=0,slot=1) -> success +9t STALE(ended,age=21) [T 19.83 P 20.88 B 17.16]
t=278 A0 move_to(target_zone=1) -> pending +21t [T 19.30 P 20.02 B 16.92]
t=286 A1 move_to(target_zone=3) -> pending +7t [T 19.11 P 19.70 B 16.83]
t=299 A0 observe() -> ok +12t [T 18.82 P 19.23 B 16.70]
t=307 A0 gather(resource_node=8) -> started +8t [T 18.61 P 18.88 B 16.60]
t=317 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=30) [T 18.37 P 18.48 B 16.49]
t=326 A0 gather(resource_node=8) -> started +8t STALE(ended,age=18) [T 18.15 P 18.13 B 16.39]
t=337 A1 gather(resource_node=10) -> started +10t STALE(ended,age=19) [T 17.89 P 17.70 B 16.27]
t=346 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=19) [T 17.67 P 17.34 B 16.17]
t=355 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=17) [T 17.46 P 16.99 B 16.07]
t=365 A0 observe() -> ok +9t [T 17.24 P 16.63 B 15.97]
t=385 A0 deposit(target=0,slot=0) -> success +20t [T 19.74 P 15.81 B 15.74]
t=406 A0 process(input_slot=1,station=0) -> started +20t [T 19.23 P 14.98 B 15.51]
t=418 A1 deposit(target=0,slot=0) -> success +11t STALE(arrival_bet,age=62) [T 18.94 P 17.51 B 15.37]
t=428 A0 process(input_slot=3,station=0) -> started +9t STALE(ended,age=21) [T 18.70 P 17.11 B 15.26]
t=437 A1 process(input_slot=1,station=0) -> started +8t [T 18.49 P 16.76 B 15.16]
t=446 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 18.27 P 16.41 B 17.07]
t=456 A1 process(input_slot=3,station=0) -> started +9t STALE(ended,age=18) [T 18.03 P 16.01 B 16.95]
t=465 A0 deposit(target=0,slot=1) -> success +8t [T 17.82 P 15.66 B 18.86]
t=476 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=19) [T 17.55 P 18.23 B 18.73]
t=488 A0 deposit(target=0,slot=2) -> success +11t [T 20.26 P 17.75 B 18.60]
t=498 A1 deposit(target=0,slot=1) -> success +9t [T 20.02 P 20.36 B 18.49]
t=508 A0 move_to(target_zone=1) -> pending +9t [T 19.78 P 19.97 B 18.38]
t=518 A1 deposit(target=0,slot=2) -> success +9t [T 19.54 P 22.57 B 18.27]
t=526 A1 move_to(target_zone=3) -> pending +7t [T 19.35 P 22.26 B 18.18]
t=539 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=30) [T 19.04 P 21.75 B 18.04]
t=549 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=22) [T 18.80 P 21.35 B 17.93]
t=561 A0 gather(resource_node=8) -> started +11t STALE(ended,age=21) [T 18.51 P 20.88 B 17.80]
t=571 A1 gather(resource_node=10) -> started +9t STALE(ended,age=21) [T 18.27 P 20.49 B 17.69]
t=581 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 18.03 P 20.09 B 17.57]
t=591 A1 gather(resource_node=10) -> started +9t STALE(ended,age=19) [T 17.79 P 19.70 B 17.46]
t=602 A0 gather(resource_node=8) -> started +10t STALE(ended,age=20) [T 17.53 P 19.27 B 17.34]
t=612 A1 gather(resource_node=10) -> started +9t STALE(ended,age=20) [T 17.29 P 18.87 B 17.23]
t=623 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=20) [T 17.02 P 18.44 B 17.11]
t=632 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=19) [T 16.81 P 18.09 B 17.01]
t=642 A0 observe() -> ok +9t [T 16.59 P 17.73 B 16.91]
t=650 A0 process(input_slot=0,station=0) -> started +8t [T 16.38 P 17.38 B 16.81]
t=659 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=26) [T 16.16 P 17.02 B 16.71]
t=668 A0 process(input_slot=1,station=0) -> started +8t STALE(ended,age=17) [T 15.94 P 16.67 B 16.61]
t=680 A1 process(input_slot=1,station=0) -> started +11t STALE(ended,age=20) [T 15.66 P 16.20 B 16.48]
t=691 A0 process(input_slot=2,station=0) -> started +10t STALE(ended,age=22) [T 15.39 P 15.76 B 16.36]
t=702 A1 process(input_slot=2,station=0) -> started +10t STALE(ended,age=21) [T 15.13 P 15.33 B 16.24]
t=713 A0 process(input_slot=3,station=0) -> started +10t STALE(ended,age=21) [T 14.86 P 14.90 B 16.12]
t=723 A1 process(input_slot=3,station=0) -> started +9t STALE(ended,age=20) [T 14.62 P 14.50 B 16.01]
t=734 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 14.36 P 14.07 B 17.89]
t=746 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 14.07 P 16.60 B 17.75]
t=762 A0 deposit(target=0,slot=1) -> success +15t [T 13.69 P 15.97 B 19.58]
t=781 A0 deposit(target=0,slot=2) -> success +18t [T 13.23 P 15.22 B 19.99]
t=793 A1 deposit(target=0,slot=1) -> success +11t [T 12.94 P 17.75 B 19.86]
t=804 A0 move_to(target_zone=1) -> pending +10t [T 12.68 P 17.32 B 19.74]
t=818 A1 deposit(target=0,slot=2) -> success +13t [T 12.34 P 19.76 B 19.58]
t=837 A1 deposit(target=0,slot=3) -> success +18t [T 11.89 P 22.02 B 19.37]
t=854 A0 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=49) [T 11.48 P 21.35 B 19.18]
t=867 A1 move_to(target_zone=2) -> pending +12t [T 11.17 P 20.84 B 19.04]
t=919 A0 gather(resource_node=7) -> started +6t STALE(ended,age=64) [T 9.92 P 18.79 B 18.47]
t=926 A1 gather(resource_node=9) -> started +6t STALE(arrival_bet,age=58) [T 9.75 P 18.51 B 18.39]
t=937 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=17) [T 9.49 P 18.08 B 18.27]
t=943 A1 gather(resource_node=9) -> started +5t STALE(ended,age=16) [T 9.34 P 17.84 B 18.20]
t=959 A1 gather(resource_node=9) -> started +15t STALE(ended,age=15) [T 8.96 P 17.21 B 18.02]
t=967 A0 deposit(target=0,slot=3) -> success +7t STALE(arrival_bet,age=29) [T 8.77 P 16.90 B 19.94]
t=974 A0 process(input_slot=0,station=0) -> started +6t [T 8.60 P 16.62 B 19.86]
t=990 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 8.22 P 15.99 B 19.68]
t=1002 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=27) [T 7.93 P 15.52 B 19.55]
t=1015 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 7.62 P 15.01 B 19.41]
t=1024 A0 deposit(target=0,slot=2) -> success +8t STALE(ended,age=21) [T 10.40 P 14.66 B 19.31]
t=1032 A0 deposit(target=0,slot=0) -> success +7t [T 13.21 P 14.34 B 19.22]
t=1041 A0 move_to(target_zone=3) -> pending +8t [T 12.99 P 13.99 B 19.12]
t=1052 A1 process(input_slot=1,station=0) -> started +10t STALE(ended,age=36) [T 12.73 P 13.55 B 19.00]
t=1061 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=19) [T 12.51 P 13.20 B 18.90]
t=1071 A1 deposit(target=0,slot=3) -> success +9t STALE(ended,age=18) [T 14.27 P 12.81 B 18.79]
t=1081 A1 deposit(target=0,slot=0) -> success +9t [T 16.03 P 12.41 B 18.68]
t=1092 A1 move_to(target_zone=1) -> pending +10t [T 15.77 P 11.98 B 18.56]
t=1101 A0 gather(resource_node=10) -> started +8t STALE(ended,age=39) [T 15.55 P 11.63 B 18.46]
t=1116 A1 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=23) [T 15.19 P 11.03 B 18.29]
t=1127 A0 gather(resource_node=10) -> started +10t STALE(ended,age=25) [T 14.93 P 10.60 B 18.17]
t=1137 A1 gather(resource_node=8) -> started +9t STALE(ended,age=20) [T 14.69 P 10.21 B 18.06]
t=1149 A0 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 14.40 P 9.74 B 17.93]
t=1158 A1 gather(resource_node=8) -> started +8t STALE(ended,age=20) [T 14.18 P 9.38 B 17.83]
t=1166 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=16) [T 13.99 P 9.07 B 17.74]
t=1175 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=16) [T 13.78 P 8.71 B 17.64]
t=1186 A0 observe() -> ok +10t [T 13.54 P 8.32 B 17.53]
t=1193 A0 process(input_slot=0,station=0) -> started +7t [T 13.34 P 8.00 B 17.44]
t=1203 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=27) [T 13.10 P 7.61 B 17.33]
t=1211 A0 process(input_slot=1,station=0) -> started +7t STALE(ended,age=17) [T 12.91 P 7.30 B 17.24]
t=1222 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 12.65 P 9.86 B 17.12]
t=1233 A1 process(input_slot=1,station=0) -> started +10t STALE(ended,age=29) [T 12.38 P 9.43 B 17.00]
t=1243 A0 process(input_slot=2,station=0) -> started +9t [T 12.14 P 9.04 B 16.89]
t=1252 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 11.93 P 8.68 B 18.79]
t=1268 A0 deposit(target=0,slot=1) -> success +15t STALE(ended,age=24) [T 11.54 P 11.05 B 18.61]
t=1280 A0 deposit(target=0,slot=0) -> success +11t [T 11.26 P 13.58 B 18.48]
t=1288 A0 process(input_slot=3,station=0) -> started +7t [T 11.06 P 13.26 B 18.39]
t=1296 A1 deposit(target=0,slot=1) -> success +7t [T 10.87 P 12.95 B 19.99]
t=1304 A1 process(input_slot=3,station=0) -> started +7t [T 10.68 P 12.64 B 19.90]
t=1312 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +7t STALE(ended,age=23) [T 10.49 P 12.32 B 19.81]
t=1320 A0 deposit(target=0,slot=0) -> success +7t [T 10.30 P 15.01 B 19.72]
t=1330 A1 observe() -> ok +9t [T 10.08 P 14.65 B 19.62]
t=1339 A1 deposit(target=0,slot=0) -> success +9t [T 9.84 P 14.26 B 19.99]
t=1349 A0 move_to(target_zone=1) -> pending +9t [T 9.60 P 13.86 B 19.88]
t=1357 A1 process(input_slot=2,station=0) -> started +7t [T 9.41 P 13.55 B 19.79]
t=1367 A0 observe() -> ok +9t [T 9.19 P 13.19 B 19.69]
t=1375 A0 gather(resource_node=7) -> started +8t [T 8.98 P 12.84 B 19.59]
t=1390 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=32) [T 10.62 P 12.25 B 19.43]
t=1402 A1 move_to(target_zone=3) -> pending +11t [T 10.33 P 11.78 B 19.29]
t=1420 A0 gather(resource_node=7) -> started +17t STALE(ended,age=44) [T 9.90 P 11.07 B 19.09]
t=1439 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=36) [T 9.44 P 10.32 B 18.88]
t=1457 A0 gather(resource_node=7) -> started +17t STALE(ended,age=36) [T 9.01 P 9.61 B 18.69]
t=1474 A1 gather(resource_node=10) -> started +16t STALE(ended,age=34) [T 8.60 P 8.94 B 18.50]
t=1487 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 8.29 P 8.43 B 18.36]
t=1501 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 7.95 P 7.88 B 18.20]
t=1516 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=28) [T 7.59 P 7.29 B 18.03]
t=1525 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=23) [T 7.38 P 6.94 B 17.94]
t=1535 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=18) [T 7.14 P 6.54 B 17.83]
t=1545 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 6.90 P 6.15 B 17.71]
t=1565 A0 deposit(target=0,slot=3) -> success +19t STALE(ended,age=29) [T 9.42 P 5.36 B 17.49]
t=1580 A1 deposit(target=0,slot=3) -> success +14t STALE(ended,age=34) [T 9.06 P 7.77 B 17.33]
t=1592 A1 process(input_slot=1,station=0) -> started +11t [T 8.77 P 7.30 B 17.20]
t=1601 A0 deposit(target=0,slot=0) -> success +8t [T 11.55 P 6.95 B 17.10]
t=1613 A0 process(input_slot=2,station=0) -> started +11t [T 11.26 P 6.47 B 16.96]
t=1623 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=30) [T 11.02 P 9.08 B 16.85]
t=1638 A1 process(input_slot=2,station=0) -> started +14t [T 10.66 P 8.49 B 16.69]
t=1652 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=38) [T 13.33 P 7.94 B 16.53]
t=1661 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=22) [T 13.11 P 10.58 B 16.43]
t=1687 A0 move_to(target_zone=3) -> pending +25t [T 12.49 P 9.56 B 16.15]
t=1701 A1 move_to(target_zone=1) -> pending +13t [T 12.15 P 9.01 B 15.99]
t=1720 A0 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=32) [T 11.70 P 8.26 B 15.78]
t=1737 A1 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=35) [T 11.29 P 7.59 B 15.60]
t=1751 A0 gather(resource_node=10) -> started +13t STALE(ended,age=30) [T 10.95 P 7.04 B 15.44]
t=1761 A1 gather(resource_node=7) -> started +9t STALE(ended,age=23) [T 10.71 P 6.65 B 15.33]
t=1776 A0 gather(resource_node=10) -> started +14t STALE(ended,age=24) [T 10.35 P 6.06 B 15.16]
t=1789 A1 gather(resource_node=7) -> started +12t STALE(ended,age=27) [T 10.04 P 5.55 B 15.02]
t=1801 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 9.75 P 5.07 B 14.89]
t=1815 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=25) [T 9.42 P 4.52 B 14.73]
t=1829 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=27) [T 9.08 P 3.97 B 14.58]
t=1840 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 8.82 P 3.54 B 14.46]
t=1900 A0 deposit(target=0,slot=3) -> success +5t STALE(ended,age=70) [T 7.38 P 4.18 B 13.80]
t=1908 A0 process(input_slot=1,station=0) -> started +7t [T 7.18 P 3.86 B 13.71]
t=1918 A1 deposit(target=0,slot=3) -> success +9t STALE(ended,age=77) [T 9.94 P 3.47 B 13.60]
t=1928 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 9.70 P 6.07 B 13.49]
t=1937 A0 process(input_slot=2,station=0) -> started +8t [T 9.49 P 5.72 B 13.39]
t=1943 A1 process(input_slot=1,station=0) -> started +5t [T 9.34 P 5.48 B 13.32]
t=1950 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=12) [T 9.18 P 8.21 B 13.24]
t=1967 A0 move_to(target_zone=3) -> pending +16t [T 8.77 P 7.54 B 13.06]
t=1975 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=31) [T 11.58 P 7.22 B 12.97]
t=1982 A1 process(input_slot=2,station=0) -> started +6t [T 11.41 P 6.95 B 12.89]
t=1997 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 11.05 P 6.36 B 12.72]
t=2005 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=22) [T 13.86 P 6.04 B 12.64]
t=2019 A1 move_to(target_zone=1) -> pending +13t [T 13.52 P 5.49 B 12.48]
t=2029 A0 gather(resource_node=10) -> started +9t STALE(ended,age=31) [T 13.28 P 5.10 B 12.37]
t=2044 A0 gather(resource_node=10) -> started +14t STALE(ended,age=14) [T 12.92 P 4.51 B 12.21]
t=2059 A1 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=39) [T 12.56 P 3.92 B 12.04]
t=2069 A0 gather(resource_node=10) -> started +9t STALE(ended,age=24) [T 12.32 P 3.52 B 11.93]
t=2080 A1 gather(resource_node=7) -> started +10t STALE(ended,age=20) [T 12.06 P 3.09 B 11.81]
t=2090 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 11.82 P 2.70 B 11.70]
t=2099 A1 gather(resource_node=7) -> started +8t STALE(ended,age=18) [T 11.60 P 2.34 B 11.60]
t=2108 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=17) [T 11.38 P 1.99 B 11.50]
t=2121 A1 gather(resource_node=7) -> started +12t STALE(ended,age=21) [T 11.07 P 1.48 B 11.36]
t=2130 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=21) [T 10.86 P 4.12 B 11.26]
t=2139 A0 process(input_slot=1,station=0) -> started +8t [T 10.64 P 3.77 B 11.16]
t=2146 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=24) [T 10.47 P 3.49 B 11.08]
t=2153 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 10.30 P 6.22 B 11.00]
t=2161 A0 process(input_slot=2,station=0) -> started +7t [T 10.11 P 5.90 B 10.91]
t=2169 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=22) [T 9.92 P 5.59 B 10.83]
t=2177 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 9.73 P 8.27 B 10.74]
t=2185 A0 process(input_slot=3,station=0) -> started +7t [T 9.54 P 7.96 B 10.65]
t=2194 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=24) [T 12.32 P 7.60 B 10.55]
t=2204 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 12.08 P 10.21 B 10.44]
t=2213 A0 move_to(target_zone=1) -> pending +8t [T 11.86 P 9.86 B 10.34]
t=2224 A1 process(input_slot=1,station=0) -> started +10t [T 11.60 P 9.42 B 10.22]
t=2233 A0 gather(resource_node=8) -> started +8t STALE(arrival_bet,age=19) [T 11.38 P 9.07 B 10.12]
t=2242 A0 gather(resource_node=8) -> started +8t STALE(ended,age=8) [T 11.17 P 8.72 B 10.02]
t=2250 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=25) [T 13.98 P 8.40 B 9.93]
t=2259 A0 gather(resource_node=8) -> started +8t STALE(ended,age=16) [T 13.76 P 8.05 B 9.83]
t=2269 A1 process(input_slot=2,station=0) -> started +9t [T 13.52 P 7.65 B 9.72]
t=2277 A0 gather(resource_node=8) -> started +7t STALE(ended,age=17) [T 13.33 P 7.34 B 9.63]
t=2286 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=16) [T 16.11 P 6.98 B 9.53]
t=2294 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=16) [T 15.92 P 6.67 B 9.45]
t=2302 A1 process(input_slot=3,station=0) -> started +7t [T 15.73 P 6.35 B 9.36]
t=2310 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=15) [T 15.54 P 6.04 B 9.27]
t=2318 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 18.34 P 5.72 B 9.18]
t=2326 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 18.15 P 5.41 B 11.09]
t=2337 A1 move_to(target_zone=4) -> pending +10t [T 17.89 P 4.98 B 10.97]
t=2346 A0 process(input_slot=1,station=0) -> started +8t [T 17.67 P 4.62 B 10.87]
t=2357 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 17.41 P 4.19 B 12.75]
t=2372 A1 gather(resource_node=11) -> started +14t STALE(arrival_bet,age=34) [T 17.05 P 3.60 B 12.58]
t=2381 A0 process(input_slot=2,station=0) -> started +8t [T 16.83 P 3.24 B 12.49]
t=2392 A1 gather(resource_node=11) -> started +10t STALE(ended,age=19) [T 16.57 P 2.81 B 12.36]
t=2404 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 16.28 P 2.34 B 14.23]
t=2417 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 15.97 P 1.83 B 14.09]
t=2432 A0 process(input_slot=3,station=0) -> started +14t [T 15.61 P 1.24 B 13.92]
t=2446 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 15.27 P 0.69 B 15.77]
t=2456 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=38) [T 15.03 P 0.29 B 15.66]
t=2467 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 14.77 P 0.00 B 15.54]
t=2477 A1 deposit(target=0,slot=2) -> success +9t [T 14.53 P 1.96 B 15.43]
t=2488 A1 process(input_slot=1,station=0) -> started +10t [T 14.26 P 1.53 B 15.30]
t=2498 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 14.02 P 3.13 B 15.19]
t=2512 A0 move_to(target_zone=3) -> pending +13t [T 13.69 P 2.58 B 15.04]
t=2531 A1 move_to(target_zone=3) -> pending +18t [T 13.23 P 1.84 B 14.83]
t=2542 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=29) [T 12.97 P 1.40 B 14.71]
t=2557 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=25) [T 12.61 P 0.81 B 14.54]
t=2578 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=35) [T 12.10 P 0.00 B 14.31]
t=2588 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=30) [T 11.86 P 0.00 B 14.20]
t=2598 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 11.62 P 0.00 B 14.09]
t=2610 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=21) [T 11.34 P 0.00 B 13.96]
t=2627 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=28) [T 10.93 P 0.00 B 13.77]
t=2638 A0 deposit(target=0,slot=1) -> success +10t [T 10.66 P 2.96 B 13.65]
t=2649 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=38) [T 10.40 P 5.53 B 13.53]
t=2665 A1 move_to(target_zone=4) -> pending +15t [T 10.02 P 4.90 B 13.35]
t=2677 A0 move_to(target_zone=3) -> pending +11t [T 9.73 P 4.43 B 13.22]
t=2689 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=11) [T 9.44 P 3.95 B 13.09]
t=2700 A1 gather(resource_node=11) -> started +10t STALE(arrival_bet,age=34) [T 9.18 P 3.52 B 12.96]
t=2710 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 8.94 P 3.13 B 12.85]
t=2725 A1 gather(resource_node=11) -> started +14t STALE(ended,age=24) [T 8.58 P 2.54 B 12.69]
t=2737 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=26) [T 8.29 P 2.06 B 12.56]
t=2752 A0 deposit(target=0,slot=1) -> success +14t STALE(ended,age=14) [T 7.93 P 4.47 B 12.39]
t=2823 A1 gather(resource_node=11) -> started +17t STALE(ended,age=97) [T 6.22 P 1.68 B 11.61]
t=2835 A0 move_to(target_zone=3) -> pending +11t [T 5.94 P 1.21 B 11.47]
t=2843 A1 gather(resource_node=11) -> started +7t STALE(ended,age=19) [T 5.74 P 0.89 B 11.39]
t=2853 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=17) [T 5.50 P 0.50 B 11.27]
t=2860 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=16) [T 5.34 P 0.22 B 11.20]
t=2869 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=15) [T 5.12 P 0.00 B 11.10]
t=2877 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +7t [T 4.93 P 0.00 B 11.01]
t=2887 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +9t [T 4.69 P 0.00 B 10.90]
t=2896 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=35) [T 4.47 P 0.00 B 10.80]
t=2907 A0 move_to(target_zone=0) -> pending +10t [T 4.21 P 0.00 B 10.68]
t=2919 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 3.92 P 1.96 B 10.55]
t=2929 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=21) [T 3.68 P 1.57 B 10.44]
t=2936 A1 process(input_slot=1,station=0) -> started +6t [T 3.51 P 1.29 B 10.36]
t=2946 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=16) [T 3.27 P 3.90 B 10.25]
t=2956 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 3.03 P 5.50 B 10.14]
t=2974 A0 move_to(target_zone=1) -> pending +17t [T 2.60 P 4.80 B 9.94]
t=2984 A1 process(input_slot=2,station=0) -> started +9t [T 2.36 P 4.40 B 9.83]
t=2994 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 2.12 P 6.01 B 9.72]
t=3003 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=28) [T 1.90 P 5.65 B 9.62]
t=3013 A1 process(input_slot=3,station=0) -> started +9t [T 1.66 P 5.26 B 9.51]
t=3027 A0 gather(resource_node=7) -> started +13t STALE(ended,age=23) [T 1.33 P 4.71 B 9.35]
t=3037 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 1.09 P 6.32 B 9.24]
t=3051 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 0.75 P 5.77 B 9.09]
t=3062 A1 move_to(target_zone=4) -> pending +10t [T 0.49 P 5.33 B 8.97]
t=3072 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=20) [T 0.25 P 4.94 B 8.86]
t=3089 A0 deposit(target=0,slot=2) -> success +16t STALE(ended,age=16) [T 2.98 P 4.27 B 8.67]
t=3101 A0 process(input_slot=1,station=0) -> started +11t [T 2.69 P 3.80 B 8.54]
t=3110 A1 gather(resource_node=11) -> started +8t STALE(arrival_bet,age=47) [T 2.47 P 3.44 B 8.44]
t=3119 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 5.26 P 3.09 B 8.34]
t=3128 A1 gather(resource_node=11) -> started +8t STALE(ended,age=17) [T 5.04 P 2.73 B 8.24]
t=3139 A0 move_to(target_zone=1) -> pending +10t [T 4.78 P 2.30 B 8.12]
t=3153 A1 gather(resource_node=11) -> started +13t STALE(ended,age=24) [T 4.44 P 1.75 B 7.96]
t=3171 A1 gather(resource_node=11) -> started +17t STALE(ended,age=17) [T 4.01 P 1.04 B 7.76]
t=3186 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=46) [T 3.65 P 0.45 B 7.60]
t=3196 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=24) [T 3.41 P 0.06 B 7.49]
t=3209 A0 gather(resource_node=8) -> started +12t STALE(ended,age=22) [T 3.10 P 0.00 B 7.34]
t=3224 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 2.74 P 0.00 B 7.18]
t=3234 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=37) [T 2.50 P 0.00 B 7.07]
t=3246 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 2.21 P 0.00 B 6.94]
t=3261 A1 process(input_slot=0,station=0) -> started +14t [T 1.85 P 0.00 B 6.77]
t=3275 A1 observe() -> ok +13t [T 1.54 P 0.00 B 6.63]
t=3285 A1 observe() -> ok +10t [T 1.30 P 0.00 B 6.52]
t=3292 A1 deposit(target=0,slot=0) -> success +7t [T 1.10 P 1.96 B 6.43]
t=3304 A1 process(input_slot=1,station=0) -> started +11t [T 0.82 P 1.49 B 6.30]
t=3313 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=88) [T 0.60 P 1.13 B 6.20]
t=3322 A1 observe() -> ok +8t [T 0.41 P 0.82 B 6.11]
t=3332 A1 deposit(target=0,slot=0) -> success +10t [T 0.14 P 2.39 B 5.99]
t=3340 A0 observe() -> ok +7t [T 0.00 P 2.11 B 5.91]
t=3349 A0 move_to(target_zone=1) -> pending +9t [T 0.00 P 1.72 B 5.80]
t=3359 A1 process(input_slot=2,station=0) -> started +9t [T 0.00 P 1.32 B 5.69]
t=3368 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=18) [T 0.00 P 0.97 B 5.59]
t=3381 A1 observe() -> ok +12t [T 0.00 P 0.50 B 5.46]
t=3389 A1 deposit(target=0,slot=0) -> success +8t [T 0.00 P 2.14 B 5.36]
t=3400 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=31) [T 0.00 P 1.71 B 5.24]
t=3420 A1 process(input_slot=3,station=0) -> started +19t [T 0.00 P 0.92 B 5.02]
t=3434 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=33) [T 0.00 P 0.37 B 4.86]
t=3450 A0 observe() -> ok +15t [T 0.00 P 0.00 B 4.69]
t=3460 A0 deposit(target=0,slot=3) -> success +10t [T 2.98 P 0.00 B 4.57]
t=3473 A1 observe() -> ok +12t [T 2.69 P 0.00 B 4.44]
t=3486 A1 deposit(target=0,slot=0) -> success +13t [T 2.35 P 1.96 B 4.29]
