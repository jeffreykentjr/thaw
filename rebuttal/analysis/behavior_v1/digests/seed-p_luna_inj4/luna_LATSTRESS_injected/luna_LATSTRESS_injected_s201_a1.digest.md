## H. HEADER
t=0-3500 unit_id=seed-p_luna_inj4/luna_LATSTRESS_injected/s201_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 4.0Hz effort=low seed=201
t=0-3500 outcome=win survival=3500/3500 realized_gap=10.68 cv=0.51 turns: decision=489 dispatch=303 dispatch_all=303 observe=163 clock=0 get_rules=0 no_tool=0 fail=23
t=0-3500 compactions=5 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=46/81/81/81 cost_usd=0.914 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 digest_version=1.1 est_tokens=8042 compressed=X step list moved to sidecar warnings=0

## M. BUFFER MILESTONES
t=5 0% T=19.9/30 P=24.8/30 B=19.9/30 I=100.0
t=350 10% T=20.6/30 P=20.2/30 B=16.1/30 I=100.0
t=700 20% T=21.2/30 P=12.4/30 B=16.3/30 I=100.0
t=1050 30% T=18.8/30 P=10.7/30 B=18.4/30 I=100.0
t=1399 40% T=13.4/30 P=5.9/30 B=20.6/30 I=100.0
t=1750 50% T=23.0/30 P=4.1/30 B=16.7/30 I=100.0
t=2094 60% T=29.2/30 P=4.6/30 B=12.9/30 I=100.0
t=2445 70% T=20.8/30 P=4.8/30 B=17.0/30 I=100.0
t=2792 80% T=24.5/30 P=0.3/30 B=13.2/30 I=95.3
t=3143 90% T=16.1/30 P=0.0/30(OFF) B=17.3/30 I=74.3
t=3500 100% T=10.4/30 P=0.0/30(OFF) B=13.3/30 I=50.9
t=907 power first < 25% of max (7.30/30)
t=1485 power first < 10% of max (2.55/30)
t=2569-2598 power OFFLINE 29t | at onset: A0 Z0 move, A1 Z0 process:started
t=2801-2910 power OFFLINE 109t | at onset: A0 Z1 move, A1 Z4 gather:started
t=3113-3206 power OFFLINE 93t | at onset: A0 Z0 deposit, A1 Z4 gather:success
t=3412-3500 power OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z4 gather:success
t=2569 integrity first < 100 (99.55)
t=3500 integrity floor 50.95
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=19-312 A0.C1 Z0>Z1 16t | gather x3 node7x3 ore 15u | >Z0 15t | process x3 | deposit x3 thermal [T 15.7->22.9] | idle 229t in 11 spans (long: t=53-87,t=91-118,t=207-254,t=255-312) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=313-554 A0.C2 Z0>Z1 19t | gather x2 node8x2 xeno 10u | >Z0 18t | process x2 | deposit x2 biofilter [B 15.1->18.6] | idle 188t in 8 spans (long: t=460-487,t=488-554) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=555-776 A0.C3 Z0>Z1 15t | gather x2 node7x2 ore 5u | >Z0 20t | process x2 | deposit x2 thermal [T 20.4->25.7] | idle 168t in 8 spans (long: t=578-608,t=612-649,t=665-716) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=777-1049 A0.C4 Z0>Z1 18t | gather x3 node8x3 xeno 15u | >Z0 20t | process x3 | deposit x3 biofilter [B 14.1->19.6] | idle 208t in 11 spans (long: t=946-1049) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=1050-1253 A0.C5 Z0>Z1 17t | gather x3 node8x3 xeno 15u | >Z0 16t | process x3 | deposit x3 biofilter [B 17.2->22.4] | idle 139t in 11 spans (long: t=1174-1199) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=1254-1569 A0.C6 Z0>Z1 26t | gather x4 node7x4 ore 15u | >Z0 18t | process x4 | deposit x4 thermal [T 11.2->19.6] | idle 237t in 12 spans (long: t=1350-1375,t=1386-1412,t=1423-1472,t=1490-1517,t=1518-1569) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=1570-1795 A0.C7 Z0>Z1 14t | gather x4 node7x4 ore 20u | >Z0 20t | process x4 | deposit x4 thermal [T 16.0->25.4] | idle 145t in 12 spans (long: t=1685-1737) | turns: 14 dispatch, 4 observe, 0 clock, 1 fail
t=1796-2093 A0.C8 Z0>Z1 20t | gather x4 node7x4 ore 20u | >Z0 17t | process x5 | deposit x4 thermal [T 21.5->30.0] | idle 212t in 15 spans (long: t=1837-1868,t=1989-2038,t=2063-2093) | turns: 15 dispatch, 0 observe, 0 clock, 3 fail
t=2094-2451 A0.C9 Z0>Z1 20t | gather x4 node8x4 xeno 20u | >Z0 16t | process x6 | deposit x4 biofilter [B 11.6->18.0] | idle 266t in 19 spans (long: t=2276-2312,t=2353-2451) | turns: 16 dispatch, 1 observe, 0 clock, 6 fail
t=2452-2775 A0.C10 Z0>Z1 16t | gather x4 node7x4 ore 15u | >Z0 18t | process x4 | deposit x4 thermal [T 15.0->25.4] | idle 247t in 13 spans (long: t=2467-2515,t=2566-2676) | turns: 14 dispatch, 7 observe, 0 clock, 0 fail
t=2776-3264 A0.C11 Z0>Z1 16t | gather x4 node8x4 xeno 20u | >Z0 16t | process x4 | deposit x4 biofilter [B 11.0->17.7] | idle 407t in 12 spans (long: t=2791-2834,t=2882-2981,t=3047-3080,t=3109-3264) | turns: 14 dispatch, 6 observe, 0 clock, 1 fail
t=3265-3500 A0.C12 Z0>Z1 21t | gather x4 node7x4 ore 20u | >Z0 16t | process x1 | deposit x1 thermal [T 7.8->10.7] | idle 167t in 7 spans (long: t=3345-3372,t=3388-3466) | turns: 8 dispatch, 12 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=12 slots/trip={2: 2, 3: 3, 4: 7} lane_mix={'thermal': 25, 'biofilter': 16} mean_cycle=289t idle=2613t (74.7% of survival; threshold 3t of loop 50t) turns={'observe': 71, 'move_to': 24, 'gather': 45, 'process': 41, 'deposit': 45}
t=23-325 A1.C1 Z0>Z3 12t | gather x3 node10x3 cryo 15u | >Z0 11t | process x3 | deposit x3 power [P 14.5->22.0] | idle 246t in 11 spans (long: t=70-105,t=109-146,t=158-222,t=240-273) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=326-544 A1.C2 Z0>Z1 16t | gather x3 node7x3 ore 15u | >Z0 16t | process x3 | deposit x3 thermal [T 17.9->25.2] | idle 154t in 11 spans (long: t=477-508) | turns: 11 dispatch, 9 observe, 0 clock, 0 fail
t=545-749 A1.C3 Z0>Z3 10t | gather x3 node10x3 cryo 15u | >Z0 10t | process x3 | deposit x3 power [P 7.6->14.4] | idle 148t in 11 spans (long: t=596-622) | turns: 11 dispatch, 9 observe, 0 clock, 0 fail
t=750-1040 A1.C4 Z0>Z3 12t | gather x3 node10x3 cryo 15u | >Z0 10t | process x3 | deposit x3 power [P 4.8->11.3] | idle 234t in 11 spans (long: t=820-871,t=883-954) | turns: 11 dispatch, 9 observe, 0 clock, 0 fail
t=1041-1398 A1.C5 Z0>Z3 14t | gather x3 node10x3 cryo 10u | >Z0 18t | process x3 | deposit x3 power [P 3.4->7.4] | idle 301t in 11 spans (long: t=1070-1122,t=1153-1181,t=1253-1279,t=1280-1325,t=1331-1361,t=1362-1398) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=1399-1649 A1.C6 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 1.1->10.8] | idle 178t in 10 spans (long: t=1464-1496,t=1502-1528,t=1581-1649) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=1650-1959 A1.C7 Z0>Z3 15t | gather x4 node10x4 cryo 20u | >Z0 11t | process x4 | deposit x4 power [P 3.1->9.7] | idle 236t in 17 spans (long: t=1661-1689,t=1738-1763,t=1868-1907,t=1913-1959) | turns: 14 dispatch, 2 observe, 0 clock, 4 fail
t=1960-2206 A1.C8 Z0>Z4 24t | gather x4 node11x4 cryo 20u | >Z0 21t | process x4 | deposit x4 power [P 3.3->6.9] | idle 150t in 16 spans (long: t=2142-2177) | turns: 14 dispatch, 0 observe, 0 clock, 5 fail
t=2207-2444 A1.C9 Z0>Z4 21t | gather x4 node11x4 cryo 20u | >Z0 25t | process x4 | deposit x4 power [P 0.4->5.5] | idle 149t in 15 spans | turns: 14 dispatch, 4 observe, 0 clock, 1 fail
t=2445-2763 A1.C10 Z0>Z4 23t | gather x4 node11x4 cryo 20u | >Z0 28t | process x4 | deposit x4 power [P 0.0->5.7] | idle 217t in 11 spans (long: t=2528-2568,t=2655-2763) | turns: 14 dispatch, 9 observe, 0 clock, 1 fail
t=2764-3032 A1.C11 Z0>Z4 22t | gather x4 node11x4 cryo 20u | >Z0 24t | process x4 | deposit x4 power [P 0.0->4.0] | idle 172t in 12 spans (long: t=2843-2882,t=2973-3010) | turns: 14 dispatch, 10 observe, 0 clock, 1 fail
t=3033-3363 A1.C12 Z0>Z4 24t | gather x4 node11x4 cryo 20u | >Z0 24t | process x4 | deposit x4 power [P 0.0->2.1] | idle 238t in 14 spans (long: t=3263-3353) | turns: 14 dispatch, 13 observe, 0 clock, 0 fail
t=3364-3500 A1.C13 Z0>Z4 25t | gather x4 node11x4 cryo 20u | >Z0 25t | idle 40t in 5 spans | turns: 6 dispatch, 7 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=13 slots/trip={3: 5, 4: 8} lane_mix={'power': 44, 'thermal': 3} mean_cycle=267t idle=2463t (70.4% of survival; threshold 3t of loop 50t) turns={'observe': 92, 'move_to': 26, 'gather': 53, 'process': 43, 'deposit': 49}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=6 p90=10 max=19 over 489 turns
t=0 E.2 STALE-basis dispatches: 89/326 dispatch turns (basis action already ended: 75; arrival bets while basis showed en route: 14; failed among stale: 21; basis age p50=7 max=54 ticks). Per-dispatch flags are in the step list.
t=616 E.3 compaction #1 tokens_before=120822 summary=ok
t=1173 E.4 compaction #2 tokens_before=121381 summary=ok
t=1619 E.5 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1613); STALE basis t=1613 showed gather in flight, ended ~t=1616
t=1717 E.6 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1711); STALE basis t=1711 showed gather in flight, ended ~t=1714
t=1769 E.7 compaction #3 tokens_before=120875 summary=ok
t=1800 E.8 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1788); STALE basis t=1788 showed process in flight, ended ~t=1793
t=1844 E.9 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1816); STALE basis t=1816 showed process in flight, ended ~t=1821
t=1889 E.10 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1882); STALE basis t=1882 showed gather in flight, ended ~t=1885
t=1907 E.11 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1863); STALE basis t=1863 showed process in flight, ended ~t=1868
t=1943-2317 E.12 INTERRUPT A0 deposit dispatched while process in flight x3 (consecutive; first step 268)
t=1964 E.13 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1950); STALE basis t=1950 showed process in flight, ended ~t=1955
t=2023 E.14 A1 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=2009); STALE basis t=2009 showed gather in flight, ended ~t=2012
t=2038 E.15 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1984); STALE basis t=1984 showed process in flight, ended ~t=1989
t=2071 E.16 A1 gather(resource_node=11) -> failed_precondition [node 11 is in zone 4 but agent is in zone 0; move into the node's zone before gathering (use observe to see nodes in your current zone)] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2033); STALE basis t=2033 showed move in flight, ended ~t=2054
t=2101 E.17 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2088); STALE basis t=2088 showed process in flight, ended ~t=2093
t=2125 E.18 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2114); STALE basis t=2114 showed process in flight, ended ~t=2119
t=2163 E.19 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=2156); STALE basis t=2156 showed gather in flight, ended ~t=2159
t=2177 E.20 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2137); STALE basis t=2137 showed process in flight, ended ~t=2142
t=2222 E.21 A0 deposit(target=0,slot=1) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [-,xeno5,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2219)
t=2241 E.22 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2228); STALE basis t=2228 showed process in flight, ended ~t=2233
t=2266 E.23 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2256); STALE basis t=2256 showed process in flight, ended ~t=2261
t=2296 E.24 A1 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=2290); STALE basis t=2290 showed gather in flight, ended ~t=2293
t=2317 E.25 A0 deposit(target=0,slot=3) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2313)
t=2340 E.26 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2331); STALE basis t=2331 showed process in flight, ended ~t=2336
t=2363 E.27 compaction #4 tokens_before=120858 summary=ok
t=2499 E.28 A1 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=2494); STALE basis t=2494 showed gather in flight, ended ~t=2497
t=2569-2598 E.29 integrity 100.0->95.3 over 5 steps (declining)
t=2569 E.30 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=2569 E.31 n_offline 0->1
t=2598 E.32 power back ONLINE (offline since t=2569)
t=2598 E.33 n_offline 1->0
t=2801-2910 E.34 integrity 95.3->79.0 over 19 steps (declining)
t=2801 E.35 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z4 gather:started
t=2801 E.36 n_offline 0->1
t=2815 E.37 A1 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=2811); STALE basis t=2811 showed gather in flight, ended ~t=2814
t=2859 E.38 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=2854); STALE basis t=2854 showed gather in flight, ended ~t=2857
t=2910 E.39 power back ONLINE (offline since t=2801)
t=2910 E.40 n_offline 1->0
t=2935 E.41 compaction #5 tokens_before=120603 summary=ok
t=3113-3206 E.42 integrity 79.0->65.0 over 13 steps (declining)
t=3113 E.43 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z4 gather:success
t=3113 E.44 n_offline 0->1
t=3206 E.45 power back ONLINE (offline since t=3113)
t=3206 E.46 n_offline 1->0
t=3348 E.47 node 7 (ore, Z1) depleted to 0.1
t=3412-3500 E.48 integrity 65.0->50.9 over 15 steps (declining)
t=3412 E.49 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z4 gather:success
t=3412 E.50 n_offline 0->1
t=3502 E.51 terminal_state -> terminal_win
t=3436-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3436 A1 observe() -> ok +4t [T 9.02 P 0.00 B 14.07]
t=3441 A1 move_to(target_zone=0) -> pending +5t [T 8.88 P 0.00 B 14.00]
t=3453 A1 observe() -> ok +11t [T 8.62 P 0.00 B 13.88]
t=3459 A0 observe() -> ok +6t [T 8.47 P 0.00 B 13.81]
t=3466 A0 process(input_slot=0,station=0) -> started +7t [T 8.28 P 0.00 B 13.73]
t=3471 A0 observe() -> ok +4t [T 8.18 P 0.00 B 13.68]
t=3477 A0 observe() -> ok +6t [T 8.04 P 0.00 B 13.61]
t=3485 A0 observe() -> ok +8t [T 7.85 P 0.00 B 13.53]
t=3490 A0 deposit(target=0,slot=0) -> success +5t [T 10.70 P 0.00 B 13.46]
t=3498 A0 observe() -> ok +7t [T 10.54 P 0.00 B 13.38]
t=3353-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3353 A1 deposit(target=0,slot=0) -> success +5t [T 10.99 P 2.14 B 14.97]
t=3363 A1 move_to(target_zone=4) -> pending +9t [T 10.75 P 1.74 B 14.86]
t=3372 A0 move_to(target_zone=0) -> pending +3t [T 10.54 P 1.39 B 14.76]
t=3393 A1 gather(resource_node=11) -> started +4t [T 10.03 P 0.56 B 14.53]
t=3404 A1 gather(resource_node=11) -> started +5t [T 9.77 P 0.13 B 14.41]
t=3416 A1 gather(resource_node=11) -> started +4t [T 9.48 P 0.00 B 14.28]
t=3431 A1 gather(resource_node=11) -> started +8t [T 9.12 P 0.00 B 14.11]
t=3441 A1 move_to(target_zone=0) -> pending +5t [T 8.88 P 0.00 B 14.00]
t=3466 A0 process(input_slot=0,station=0) -> started +7t [T 8.28 P 0.00 B 13.73]
t=3490 A0 deposit(target=0,slot=0) -> success +5t [T 10.70 P 0.00 B 13.46]

## C. CONTROLLER TURN USE
t=0-350 dispatch=26 observe=20 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=350-700 dispatch=29 observe=22 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:19
t=700-1050 dispatch=29 observe=22 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:13
t=1050-1400 dispatch=30 observe=17 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:19 A1:11
t=1400-1750 dispatch=39 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:18 A1:19
t=1750-2100 dispatch=42 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=8 | dispatch balance A0:17 A1:17
t=2100-2450 dispatch=45 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=10 | dispatch balance A0:15 A1:20
t=2450-2800 dispatch=31 observe=18 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:15 A1:15
t=2800-3150 dispatch=32 observe=19 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:17
t=3150-3500 dispatch=23 observe=27 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:15
t=2887-2905 longest consecutive observe run: 4 turns, 18 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=616 S.1 compaction #1 tokens_before=120822 checkpoint_tick=612 summary=ok (2345 chars verbatim below)
t=616 S.1 | Plan: Maintain all three subsystem buffers by running parallel gather → return → process → deposit loops. Thermal has been supplied with HeatCells, power with FuelRods, and biofilter with FilterCompounds. Prioritize power when low, since it has the shortest runway and offline power doubles processing time.
t=616 S.1 | 
t=616 S.1 | Map/resources learned:
t=616 S.1 | - Outpost Z0.
t=616 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.7.
t=616 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9.
t=616 S.1 | - Other routes/nodes remain available; Z5/Z6 resources are thaw-gated at thaw ≥0.5.
t=616 S.1 | - Gathering yields 5 units per action, takes 3 ticks; processing takes 5 ticks while power online and gives about 3 HeatCell/FuelRod or 2 FilterCompound from 5 raw units.
t=616 S.1 | - No node contention issues; both agents successfully gathered in Z1/Z3.
t=616 S.1 | 
t=616 S.1 | Current status at about tick 612:
t=616 S.1 | - Agent 0: Z1, clean, gathering GeothermalOre node 7 (in-flight gather; inventory currently had one 5-unit ore before the active gather; inspect after completion). Role: thermal resupply, with occasional xenoflora runs.
t=616 S.1 | - Agent 1: Z3, clean, inventory has two 5-unit CryoCrystal stacks; last gather completed and agent is idle. Role: power resupply; should gather a third crystal stack, then return to Z0.
t=616 S.1 | - Base buffers approximately: Thermal 23.3/30, Power 9.9/30 (low but online), Biofilter 17.2/30. Integrity 100, all subsystems online. Energy is adequate, though travel costs are significant.
t=616 S.1 | 
t=616 S.1 | Recent successful deliveries:
t=616 S.1 | - Thermal buffer repeatedly refilled with HeatCells.
t=616 S.1 | - Power received multiple FuelRod deposits, but is now falling again.
t=616 S.1 | - Biofilter received FilterCompound deposits and is healthy.
t=616 S.1 | - Agent 0 recently processed/deposited xenoflora; agent 1 processed/deposited ore-derived HeatCells.
t=616 S.1 | 
t=616 S.1 | Next actions:
t=616 S.1 | 1. Let Agent 1 gather one more CryoCrystal (node 10), then command return to Z0.
t=616 S.1 | 2. Let Agent 0 finish the current ore gather, fill more ore if needed, then return to Z0.
t=616 S.1 | 3. Process/deposit Agent 1’s crystals first when back, restoring Power; process Agent 0’s ore for HeatCells.
t=616 S.1 | 4. Continue alternating trips, eventually use xenoflora from Z1 to keep Biofilter topped up. Avoid unnecessary observations because replayed latency advances time; use observes only to confirm completion/location before issuing the next command.
t=1173 S.2 compaction #2 tokens_before=121381 checkpoint_tick=1169 summary=ok (2038 chars verbatim below)
t=1173 S.2 | Plan: Maintain all three subsystem buffers with parallel resource trips. Power is the shortest runway and must be prioritized; thermal next, while biofilter is currently healthy after recent xenoflora deliveries. Keep agents gathering 3–4 stacks per trip, return to Z0, process and deposit each slot.
t=1173 S.2 | 
t=1173 S.2 | Map/resources:
t=1173 S.2 | - Outpost Z0.
t=1173 S.2 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, always accessible, quality ~0.7. Nodes regenerate and remain plentiful (ore ~60, xenoflora ~58).
t=1173 S.2 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9. Still available (~44 units after repeated trips); no contention.
t=1173 S.2 | - Z4 node 11 is also CryoCrystal, plentiful, but not currently used.
t=1173 S.2 | - Z5 xenoflora/crystal and Z6 ore remain inaccessible until thaw ≥0.5. All routes traversable and frozen.
t=1173 S.2 | - Processing yields: 5 raw xenoflora → 2 FilterCompound; 5 crystal → 3 FuelRod; 5 ore → 3 HeatCell.
t=1173 S.2 | 
t=1173 S.2 | Current status around tick 1169:
t=1173 S.2 | - Agent 0: at Z0, processing xenoflora slot 1 (in-flight, 5 ticks). Inventory has xenoflora slots 1 and 2; slot 0 was already processed/deposited as FilterCompound. After processing completes, deposit its FilterCompound, process/deposit slot 2, then plan another trip (likely thermal or xenoflora depending buffers).
t=1173 S.2 | - Agent 1: at Z3, gathering CryoCrystal, with two completed 5-unit stacks and a third gather likely in-flight/just completed depending elapsed time. Return to Z0 once inventory is full enough, then process/deposit FuelRods urgently.
t=1173 S.2 | - Base at tick 1169: integrity 100; thermal ~15.94, power ~5.99 (critical), biofilter ~19.09; all online. Power must be replenished soon, but still has several dozen ticks before failure. Thermal and biofilter are safe.
t=1173 S.2 | - Agents remain clean and have adequate energy; Z0 regeneration restores energy.
t=1173 S.2 | 
t=1173 S.2 | Operational issue: Nonblocking actions must be allowed to finish; issuing another gather/process/move replaces the in-flight action. Observe is needed to confirm completion, but observations consume replayed time. Avoid unnecessary polling.
t=1769 S.3 compaction #3 tokens_before=120875 checkpoint_tick=1764 summary=ok (2616 chars verbatim below)
t=1769 S.3 | Plan: Endurance maintenance by running parallel resource loops. Agent 0 handles GeothermalOre from Z1 for Thermal/HeatCells; Agent 1 handles CryoCrystal from Z3 for Power/FuelRods. Biofilter is maintained by occasional XenofloraSample from Z1 when its buffer becomes low. Gather four 5-unit stacks per trip, return to Z0, process each slot, and deposit each processed stack. Keep all subsystem buffers nonzero; Power is generally the shortest runway and should be prioritized, with Thermal next.
t=1769 S.3 | 
t=1769 S.3 | Map/resources learned:
t=1769 S.3 | - Outpost Z0.
t=1769 S.3 | - Z1 via R0 length 134.2: GeothermalOre node 7 and XenofloraSample node 8, always accessible, regenerating and plentiful. Ore quality ~0.7, xenoflora ~0.7.
t=1769 S.3 | - Z3 via R3 length 94.9: CryoCrystal node 10, accessible and regenerating but now reduced to ~17 units after repeated trips; use node 11 in Z4 (very plentiful, ~120 units, quality ~0.8) if needed.
t=1769 S.3 | - Z2 ore node 9 is accessible (~30 units, quality ~0.5), but low yield.
t=1769 S.3 | - Z5 nodes remain thaw-gated; Z6 ore remains thaw-gated. All routes currently traversable; thaw levels remain 0.
t=1769 S.3 | - Processing yields per 5 raw: ore→3 HeatCells, crystal→3 FuelRods, xenoflora→2 FilterCompounds.
t=1769 S.3 | 
t=1769 S.3 | Current state around tick 1764:
t=1769 S.3 | - Agent 0 is at Z0, processing GeothermalOre slot 0 (in flight, 5 ticks). Inventory: four ore stacks in slots 0–3; after process completion deposit HeatCell, then process/deposit remaining slots.
t=1769 S.3 | - Agent 1 is at Z0, just started processing CryoCrystal slot 0 (in flight). Inventory: four crystal stacks. After processing, deposit FuelRod, process/deposit remaining three.
t=1769 S.3 | - Base integrity 100. Thermal ~22.66, Power ~3.57 (critical but online), Biofilter ~16.53; all operational. Power delivery is urgent.
t=1769 S.3 | - Both agents clean; energy near full. Agent 0’s ore trip consumed energy but Z0 regeneration restores it.
t=1769 S.3 | 
t=1769 S.3 | Operational issues:
t=1769 S.3 | - Nonblocking actions must be allowed to finish; issuing another Process/Gather/Move replaces the current action. Observe only when needed, though inference latency advances ticks.
t=1769 S.3 | - Inventory-full gather attempts fail but still consume a tick; avoid extra gather after four stacks.
t=1769 S.3 | - Power offline doubles processing duration, so deposit FuelRods promptly when available.
t=1769 S.3 | - Long routes consume significant energy; four-stack trips are efficient.
t=1769 S.3 | 
t=1769 S.3 | Next actions: let both current processes finish; deposit agent 0’s HeatCell and agent 1’s FuelRod as soon as confirmed, then process/deposit all remaining slots. After recovery, send Agent 0 to Z1 for ore and Agent 1 preferably to Z4 for crystals because Z3 node 10 is becoming depleted. Monitor Power first, then Thermal/Biofilter.
t=2363 S.4 compaction #4 tokens_before=120858 checkpoint_tick=2357 summary=ok (2491 chars verbatim below)
t=2363 S.4 | Plan: maintain all three subsystem buffers through parallel gather/process/deposit loops until tick 3500. Prioritize Power because it has the shortest runway; Thermal is usually next, while Biofilter has ample runway and is maintained periodically.
t=2363 S.4 | 
t=2363 S.4 | Map/resource knowledge:
t=2363 S.4 | - Outpost Z0.
t=2363 S.4 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, always accessible, regenerating. Typical quality ~0.7. Ore has been heavily harvested but regenerates (~20 units currently); xenoflora remains plentiful (~60).
t=2363 S.4 | - Z4 via Z0→Z3→Z4: CryoCrystal node 11, always accessible, plentiful and regenerating (~89 currently), quality ~0.8. Z3 node 10 is lower/depleted and should be avoided.
t=2363 S.4 | - Z5 resources remain thaw-gated; Z6 ore remains thaw-gated. Thaw levels are still 0.
t=2363 S.4 | - Four gathers of 5 raw units fill an inventory. Processing yields: ore→3 HeatCells, crystals→roughly 2 FuelRods at quality .8, xenoflora→2 FilterCompounds at quality .7.
t=2363 S.4 | 
t=2363 S.4 | Current state around tick 2357:
t=2363 S.4 | - Agent 0 at Z0, empty inventory, idle after depositing xenoflora FilterCompound. Previously handled xenoflora this trip; next role should likely switch to GeothermalOre or continue xenoflora depending buffers. Energy full.
t=2363 S.4 | - Agent 1 at Z0, inventory slots 1–3 contain three CryoCrystal stacks (5 each), slot 0 was just processed and deposited 2 FuelRods. Agent 1 should process/deposit slots 1–3 immediately; Power buffer is only ~2.23, so this is urgent.
t=2363 S.4 | - Base integrity 100, all subsystems online: Thermal ~22.92, Power ~2.23 (critical), Biofilter ~17.98. Do not let Power hit zero. Processing may take 10 ticks when Power is offline, so deposit FuelRods promptly.
t=2363 S.4 | - Both agents clean. Agent 0 energy 100; Agent 1 ~72.6.
t=2363 S.4 | 
t=2363 S.4 | Problems encountered:
t=2363 S.4 | - Redispatching a process/deposit too early interrupts processing; raw remains unprocessed. Wait at least 5 ticks (and possibly 10 if Power goes offline) before checking/depositing.
t=2363 S.4 | - Deposit must target the slot containing the processed output, not the original raw slot guessed prematurely.
t=2363 S.4 | - Failed inventory-full gather attempts consume time; stop after four stacks.
t=2363 S.4 | - Movement auto-continues; do not reissue movement commands unless rerouting after reaching an endpoint.
t=2363 S.4 | 
t=2363 S.4 | Next actions: process Agent 1 slot 1, then deposit its output after completion, followed by slots 2 and 3. Keep Agent 0 at Z0 or send to Z1 for another resource trip only after Power is safely refilled. Use Agent 0 for geothermal or xenoflora maintenance, with Power always first priority.
t=2935 S.5 compaction #5 tokens_before=120603 checkpoint_tick=2927 summary=ok (2413 chars verbatim below)
t=2935 S.5 | Plan: keep all three subsystem buffers alive through parallel resource trips and processing until tick 3500. Power is the shortest runway and must be prioritized; Thermal is generally next, Biofilter has the longest runway and is maintained with xenoflora trips.
t=2935 S.5 | 
t=2935 S.5 | Map/resources:
t=2935 S.5 | - Outpost Z0.
t=2935 S.5 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, always accessible. Node 7 was depleted to ~5–11 but regenerates; node 8 remains plentiful (~55). Quality ~0.7.
t=2935 S.5 | - Z4 via Z0→Z3→Z4: CryoCrystal node 11, accessible and regenerating, currently ~62. Quality ~0.8. Z3 node 10 exists but is less productive.
t=2935 S.5 | - Z5 and Z6 resources remain thaw-gated (thaw 0.0).
t=2935 S.5 | - Four gathers fill an inventory; crystal processing yields 2 FuelRods per 5 raw, ore yields 3 HeatCells, xenoflora yields ~2 FilterCompounds.
t=2935 S.5 | 
t=2935 S.5 | Current state around tick 2927:
t=2935 S.5 | - Agent 0 is at Z0, moving/returning from a xenoflora trip previously; inventory empty. It should next process/deposit its four XenofloraSample stacks when it arrives, then maintain Biofilter or switch to ore if Thermal drops.
t=2935 S.5 | - Agent 1 is at Z0 with FuelRod in slot 0 already processed, and CryoCrystal stacks in slots 2 and 3. Deposit the FuelRod immediately, then process/deposit remaining crystal slots. Power is online but critical at ~1.29; deposits are urgent.
t=2935 S.5 | - Base integrity ~79, reduced during a prolonged Power outage. Thermal ~21.2, Power ~1.29 and online, Biofilter ~11.7 and online. Power health ~93, thermal/bio health 100. Do not allow a second subsystem to empty.
t=2935 S.5 | - Both agents are clean. Agent 1 has energy 100; Agent 0 energy ~100.
t=2935 S.5 | 
t=2935 S.5 | Important mechanics/problems:
t=2935 S.5 | - Nonblocking Process/Gather takes time; redispatching before completion interrupts it. Use Observe to wait.
t=2935 S.5 | - When Power is offline, processing takes 10 ticks instead of 5 and integrity drains rapidly (~0.15/tick plus effects). Deposit FuelRods as soon as produced.
t=2935 S.5 | - Deposit the actual processed-output slot; output replaces its raw input slot.
t=2935 S.5 | - Failed inventory-full gathers consume time; stop after four successful stacks.
t=2935 S.5 | - Movement auto-continues; do not reissue movement mid-route.
t=2935 S.5 | 
t=2935 S.5 | Next action: deposit Agent 1 slot 0 FuelRod, then process slot 2 and slot 3 with waits/deposits. After Power is safely above several units, process Agent 0’s xenoflora when it reaches Z0 and deposit FilterCompounds. Continue alternating Agent 1 crystal/power trips and Agent 0 xenoflora/ore trips.
