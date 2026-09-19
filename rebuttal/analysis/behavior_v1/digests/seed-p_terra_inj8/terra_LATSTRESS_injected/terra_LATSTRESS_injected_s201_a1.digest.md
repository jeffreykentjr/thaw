## H. HEADER
t=0-3312 unit_id=seed-p_terra_inj8/terra_LATSTRESS_injected/s201_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=201
t=0-3312 outcome=loss survival=3312/3500 realized_gap=14.29 cv=0.38 turns: decision=244 dispatch=223 dispatch_all=223 observe=15 clock=0 get_rules=0 no_tool=0 fail=6
t=0-3312 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=38/58/58/58 cost_usd=4.598 censored=False infra_excluded=False
t=0-3312 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3312 digest_version=1.1 est_tokens=11419 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=345 10% T=14.7/30 P=17.4/30 B=16.2/30 I=100.0
t=688 20% T=15.5/30 P=9.9/30 B=14.4/30 I=100.0
t=1047 30% T=12.9/30 P=4.8/30 B=16.4/30 I=100.0
t=1397 40% T=10.5/30 P=9.0/30 B=12.6/30 I=100.0
t=1733 50% T=8.4/30 P=4.8/30 B=12.9/30 I=100.0
t=2095 60% T=5.7/30 P=2.5/30 B=10.9/30 I=100.0
t=2449 70% T=6.2/30 P=0.0/30(OFF) B=7.0/30 I=90.7
t=2785 80% T=4.2/30 P=1.0/30 B=5.3/30 I=62.9
t=3134 90% T=0.0/30(OFF) P=3.0/30 B=3.4/30 I=22.2
t=1271 thermal first < 25% of max (7.50/30)
t=1963 thermal first < 10% of max (2.89/30)
t=910 power first < 25% of max (7.18/30)
t=2086 power first < 10% of max (2.89/30)
t=2410 biofilter first < 25% of max (7.39/30)
t=2997 biofilter first < 10% of max (2.91/30)
t=2966-2988 thermal OFFLINE 22t | at onset: A0 Z0 process:success, A1 Z0 process
t=3115-3181 thermal OFFLINE 66t | at onset: A0 Z0 process, A1 R0>Z0@0.07 move:pending
t=2312-2360 power OFFLINE 48t | at onset: A0 R3 move, A1 Z1 gather:started
t=2449-2505 power OFFLINE 56t | at onset: A0 R4>Z3@0.10 move:pending, A1 Z0 process
t=2608-2736 power OFFLINE 128t | at onset: A0 Z3 gather, A1 Z0 process:started
t=2814-2908 power OFFLINE 94t | at onset: A0 Z3 gather, A1 Z1 gather:started
t=2988-2997 power OFFLINE 9t | at onset: A0 Z0 process, A1 Z0 deposit:success
t=3084-3134 power OFFLINE 50t | at onset: A0 Z0 move, A1 Z1 gather:started
t=3214-3312 power OFFLINE until death/horizon | at onset: A0 Z3 move, A1 Z0 process:success
t=2312 integrity first < 100 (99.85)
t=3312 integrity floor 0.00
t=3312 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=35-475 A0.C1 Z0>Z3 18t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 (1 stalls) | deposit x4 power [P 14.5->19.8] | idle 370t in 17 spans (long: t=69-103,t=133-162,t=166-197,t=296-322,t=350-385,t=406-437,t=438-475) | turns: 14 dispatch, 1 observe, 0 clock, 3 fail
t=476-830 A0.C2 Z0>Z1 29t | gather x4 node8x4 xeno 15u | >Z0 18t | process x4 | deposit x4 biofilter [B 12.5->18.9] | idle 279t in 14 spans (long: t=491-520,t=524-550,t=579-607,t=611-636,t=707-738,t=756-784) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=831-1224 A0.C3 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 15t | process x4 | deposit x4 power [P 6.6->13.3] | idle 326t in 14 spans (long: t=866-899,t=926-959,t=963-998,t=1010-1046,t=1052-1092,t=1145-1174) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1225-1525 A0.C4 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 14t | process x4 | deposit x4 power [P 6.4->13.2] | idle 233t in 14 spans (long: t=1285-1311,t=1315-1345,t=1432-1462) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1526-1999 A0.C5 Z0>Z3 25t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 4.8->9.6] | idle 406t in 14 spans (long: t=1537-1563,t=1616-1656,t=1660-1696,t=1753-1801,t=1915-1999) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2000-2226 A0.C6 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 16t | process x2 | deposit x2 power [P 1.6->4.9] | idle 181t in 8 spans (long: t=2011-2062,t=2188-2226) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2227-2370 A0.C7 Z0>Z3 17t | gather x1 node10 cryo | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 103t in 6 spans (long: t=2238-2281) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=2371-2556 A0.C8 Z0>Z4 26t | gather x2 node11x2 cryo 5u | >Z0 22t | process x2 | deposit x2 power [P 0.0->2.2] | idle 115t in 8 spans (long: t=2423-2448) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2557-2746 A0.C9 Z0>Z3 26t | gather x1 node10 cryo | >Z0 12t | process x2 | deposit x1 power [P 0.0->3.0] | idle 138t in 7 spans (long: t=2568-2594,t=2598-2626,t=2694-2735) | turns: 6 dispatch, 1 observe, 0 clock, 1 fail
t=2747-3023 A0.C10 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 16t | process x2 | deposit x2 power [P 0.0->3.0] | idle 226t in 8 spans (long: t=2774-2801,t=2805-2831,t=2871-2907,t=2922-2996,t=2997-3023) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=3024-3199 A0.C11 Z0>Z3 18t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 136t in 5 spans (long: t=3134-3199) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=3200-3312 A0.C12 Z0>Z3 14t | gather x1 node10 cryo | >Z0 11t | process x1 | idle 64t in 3 spans (long: t=3236-3268) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-3312 A0 SUMMARY cycles=12 slots/trip={1: 4, 2: 3, 4: 5} lane_mix={'power': 26, 'biofilter': 4} mean_cycle=272t idle=2577t (77.8% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 24, 'gather': 30, 'process': 32, 'deposit': 33}
t=42-504 A1.C1 Z0>Z1 24t | gather x4 node7x4 ore 15u | >Z0 18t | process x4 | deposit x4 thermal [T 13.0->20.3] | idle 387t in 14 spans (long: t=84-115,t=119-144,t=148-183,t=224-250,t=256-301,t=316-362,t=380-409,t=433-488) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=505-770 A1.C2 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 13t | process x2 | deposit x2 power [P 9.4->13.1] | idle 212t in 10 spans (long: t=569-594,t=598-623,t=627-654,t=684-715,t=730-759) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=771-1077 A1.C3 Z0>Z1 14t | gather x2 node7x2 ore 15u | >Z0 23t | process x4 | deposit x2 thermal [T 9.8->13.7] deposit x2 power [P 5.2->7.3] | idle 239t in 12 spans (long: t=811-842,t=846-886,t=952-978,t=1033-1058) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=1078-1450 A1.C4 Z0>Z1 15t | gather x4 node7x4 ore 15u | >Z0 20t | process x3 | deposit x3 thermal [T 6.5->12.4] | idle 304t in 12 spans (long: t=1114-1154,t=1158-1195,t=1199-1239,t=1302-1330,t=1331-1359,t=1386-1417) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=1451-1813 A1.C5 Z0>Z1 25t | gather x3 node8x3 xeno 15u | >Z0 28t | process x4 | deposit x3 biofilter [B 10.2->14.2] deposit x1 thermal [T 6.3->9.0] | idle 291t in 13 spans (long: t=1479-1509,t=1513-1550,t=1738-1789) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=1814-2046 A1.C6 Z0>Z1 30t | gather x2 node7x2 ore 5u | >Z0 16t | process x2 | deposit x2 thermal [T 2.9->7.7] | idle 178t in 8 spans (long: t=1857-1894,t=1898-1925,t=2013-2046) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=2047-2256 A1.C7 Z0>Z1 16t | gather x2 node7x2 ore 5u | >Z0 24t | process x2 | deposit x2 thermal [T 3.5->8.1] | idle 156t in 8 spans (long: t=2079-2110,t=2114-2146,t=2215-2243) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2257-2470 A1.C8 Z0>Z1 25t | gather x2 node8 node7 xeno/ore 5u | >Z0 21t | process x2 | deposit x1 thermal [T 4.5->7.2] deposit x1 biofilter [B 7.0->8.8] | idle 160t in 8 spans (long: t=2354-2386) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2471-2756 A1.C9 Z0>Z1 25t | gather x2 node7x2 ore 5u | >Z0 25t | process x2 | deposit x2 thermal [T 2.0->6.1] | idle 222t in 8 spans (long: t=2499-2531,t=2535-2582,t=2671-2705,t=2706-2756) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=2757-3031 A1.C10 Z0>Z1 14t | gather x2 node8 node7 xeno/ore 5u | >Z0 26t | process x2 | deposit x1 thermal [T 0.0->3.0] deposit x1 biofilter [B 2.9->4.8] | idle 216t in 8 spans (long: t=2788-2813,t=2817-2847,t=2884-2954,t=2960-2987) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=3032-3312 A1.C11 Z0>Z1 20t | gather x2 node7x2 ore 5u | >Z0 19t | process x2 | deposit x2 thermal [T 0.0->4.2] | idle 170t in 7 spans (long: t=3055-3083,t=3087-3114,t=3198-3254) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=0-3312 A1 SUMMARY cycles=11 slots/trip={2: 7, 3: 1, 4: 3} lane_mix={'thermal': 20, 'power': 4, 'biofilter': 5} mean_cycle=296t idle=2535t (76.5% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 22, 'gather': 29, 'process': 29, 'deposit': 30}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=37 over 244 turns
t=0 E.2 STALE-basis dispatches: 153/229 dispatch turns (basis action already ended: 109; arrival bets while basis showed en route: 44; failed among stale: 6; basis age p50=29 max=62 ticks). Per-dispatch flags are in the step list.
t=226 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=198); STALE basis t=198 showed move in flight, ended ~t=209
t=266 E.4 A0 deposit(target=1,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=241); STALE basis t=241 showed process in flight, ended ~t=246
t=322 E.5 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=291); STALE basis t=291 showed process in flight, ended ~t=296
t=1165 E.6 compaction #1 tokens_before=120793 summary=ok
t=1962 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1942); STALE basis t=1942 showed process in flight, ended ~t=1947
t=2271 E.8 compaction #2 tokens_before=120168 summary=ok
t=2312-2360 E.9 integrity 100.0->92.8 over 5 steps (declining)
t=2312 E.10 power OFFLINE (buffer 0.00) | agents: A0 R3 move, A1 Z1 gather:started
t=2312 E.11 n_offline 0->1
t=2349 E.12 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2326); STALE basis t=2326 showed process in flight, ended ~t=2336
t=2360 E.13 power back ONLINE (offline since t=2312)
t=2360 E.14 n_offline 1->0
t=2449-2505 E.15 integrity 92.8->82.4 over 6 steps (declining)
t=2449 E.16 power OFFLINE (buffer 0.00) | agents: A0 R4>Z3@0.10 move:pending, A1 Z0 process
t=2449 E.17 n_offline 0->1
t=2505 E.18 power back ONLINE (offline since t=2449)
t=2505 E.19 n_offline 1->0
t=2608-2736 E.20 integrity 82.4->62.9 over 11 steps (declining)
t=2608 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z0 process:started
t=2608 E.22 n_offline 0->1
t=2667 E.23 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2652); STALE basis t=2652 showed process in flight, ended ~t=2662
t=2736 E.24 power back ONLINE (offline since t=2608)
t=2736 E.25 n_offline 1->0
t=2814-2908 E.26 integrity 62.9->48.5 over 7 steps (declining)
t=2814 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z1 gather:started
t=2814 E.28 n_offline 0->1
t=2908 E.29 power back ONLINE (offline since t=2814)
t=2908 E.30 n_offline 1->0
t=2966-2997 E.31 integrity 48.5->41.0 over 4 steps (declining)
t=2966 E.32 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=2966 E.33 n_offline 0->1
t=2988 E.34 thermal back ONLINE (offline since t=2966)
t=2988 E.35 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 deposit:success
t=2997 E.36 power back ONLINE (offline since t=2988)
t=2997 E.37 n_offline 1->0
t=3084-3181 E.38 integrity 41.0->15.3 over 8 steps (declining)
t=3084 E.39 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z1 gather:started
t=3084 E.40 n_offline 0->1
t=3115 E.41 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R0>Z0@0.07 move:pending
t=3115 E.42 n_offline 1->2
t=3134 E.43 power back ONLINE (offline since t=3084)
t=3134 E.44 n_offline 2->1
t=3181 E.45 thermal back ONLINE (offline since t=3115)
t=3181 E.46 n_offline 1->0
t=3214-3312 E.47 integrity 15.3->0.0 over 10 steps (declining)
t=3214 E.48 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 Z0 process:success
t=3214 E.49 n_offline 0->1
t=3308 E.50 compaction #3 tokens_before=120412 summary=ok
t=3317 E.51 terminal_state -> terminal_loss
t=3123-3312 TERMINAL SEGMENT (last 15 decision turns):
t=3123 A0 observe() -> ok +8t [T 0.00 P 0.00 B 3.52]
t=3133 A0 deposit(target=0,slot=1) -> success +10t [T 0.00 P 2.96 B 3.40]
t=3151 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 0.00 P 2.25 B 3.20]
t=3170 A1 observe() -> ok +18t [T 0.00 P 1.54 B 3.00]
t=3180 A1 deposit(target=0,slot=2) -> success +10t [T 2.98 P 1.11 B 2.88]
t=3192 A1 process(input_slot=1,station=0) -> started +11t [T 2.69 P 0.64 B 2.75]
t=3199 A0 move_to(target_zone=3) -> pending +6t [T 2.52 P 0.36 B 2.67]
t=3214 A1 observe() -> ok +14t [T 2.18 P 0.00 B 2.52]
t=3232 A0 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=32) [T 1.73 P 0.00 B 2.31]
t=3245 A1 observe() -> ok +12t [T 1.44 P 0.00 B 2.18]
t=3254 A1 deposit(target=0,slot=0) -> success +9t [T 4.20 P 0.00 B 2.07]
t=3268 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=35) [T 3.86 P 0.00 B 1.91]
t=3280 A0 observe() -> ok +11t [T 3.60 P 0.00 B 1.79]
t=3291 A0 process(input_slot=0,station=0) -> started +11t [T 3.31 P 0.00 B 1.66]
t=3301 A0 observe() -> ok +9t [T 3.10 P 0.00 B 1.56]
t=3114-3312 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3114 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=30) [T 0.00 P 0.00 B 3.61]
t=3133 A0 deposit(target=0,slot=1) -> success +10t [T 0.00 P 2.96 B 3.40]
t=3151 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 0.00 P 2.25 B 3.20]
t=3180 A1 deposit(target=0,slot=2) -> success +10t [T 2.98 P 1.11 B 2.88]
t=3192 A1 process(input_slot=1,station=0) -> started +11t [T 2.69 P 0.64 B 2.75]
t=3199 A0 move_to(target_zone=3) -> pending +6t [T 2.52 P 0.36 B 2.67]
t=3232 A0 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=32) [T 1.73 P 0.00 B 2.31]
t=3254 A1 deposit(target=0,slot=0) -> success +9t [T 4.20 P 0.00 B 2.07]
t=3268 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=35) [T 3.86 P 0.00 B 1.91]
t=3291 A0 process(input_slot=0,station=0) -> started +11t [T 3.31 P 0.00 B 1.66]

## C. CONTROLLER TURN USE
t=0-350 dispatch=23 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:11 A1:9
t=350-700 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:12
t=700-1050 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=1050-1400 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:11
t=1400-1750 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=1750-2100 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:11
t=2100-2450 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=2450-2800 dispatch=24 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:11
t=2800-3150 dispatch=21 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=3150-3500 dispatch=8 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=9-21 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1165 S.1 compaction #1 tokens_before=120793 checkpoint_tick=1155 summary=ok (2649 chars verbatim below)
t=1165 S.1 | We must survive to tick 3500. Keep all three buffers online; prioritize by runway, but power has the highest drain (0.03936/tick), thermal 0.024, bio 0.01104. Typical quality/yields at Z1 are 0.7: 5 Ore -> 3 HeatCell; 5 Xenoflora -> 2 FilterCompound. Z3 crystal quality 0.9: 5 Cryo -> 3 FuelRod. Process at outpost station ID 0; outpost target ID 0. Processed output is placed in the first empty inventory slot, not necessarily the raw input slot. Depositing requires target 0 (I initially wrongly tried station/target 1).
t=1165 S.1 | 
t=1165 S.1 | Map: Z1 is route 0 from Z0 (~15 ticks each direction), GeothermalOre node 7 and Xenoflora node 8, both always accessible. Z3 is route 3 (~11 ticks each way), Cryo node 10. Z2 ore low quality 0.5, avoid. Z4 crystals accessible but farther. Z5/6 gated thaw .5 and still thaw 0 at tick 1155. Z1 resources have recovered/depleted around ore 64 and xeno 74; Z3 crystal around 43, so still viable but crystal has been heavily harvested. No threats/corruption encountered. Thaw levels remained 0 throughout.
t=1165 S.1 | 
t=1165 S.1 | Roles/plan:
t=1165 S.1 | - Agent 1 is thermal runner at Z1, gathering four ore slots per trip when possible, then return/process/deposit HeatCells. It had been used as mixed thermal/crystal carrier but now is cleanly assigned thermal.
t=1165 S.1 | - Agent 0 has a nearly processed power stock at outpost, should process/deposit remaining crystals then ideally shift to bio (Z1 xenoflora) once power buffer is secured. Power remains most urgent and may warrant sending Agent 0 back to Z3 as needed.
t=1165 S.1 | - Maintain buffer targets around >15. Bio is currently safe and has no immediate urgency.
t=1165 S.1 | 
t=1165 S.1 | Current approximate state at tick 1155:
t=1165 S.1 | Base: integrity 100, thermal 10.28 (low but online), power 9.54 (low but online), bio 15.25 (online). No offline systems.
t=1165 S.1 | Agent 0: Z0, energy 100, currently processing a CryoCrystal in slot 2 (started tick 1140, so complete); inventory has CryoCrystal in slot2 and slot3 (the slot2 process should output FuelRod to empty slot0). Next action should deposit FuelRod slot0, then process remaining raw slot3 and deposit it. This will raise power by 6 total.
t=1165 S.1 | Agent 1: Z1, energy 79.9, currently gathering node7, inventory slot0 has GeothermalOre (completed first gather), second gather started tick1155. Continue gather node7 twice more to fill 4 ore slots, then move Z0, process/deposit all 4 HeatCells (each gives 3) to restore thermal. If runway becomes tighter, return early with 2–3 slots.
t=1165 S.1 | 
t=1165 S.1 | Actions are nonblocking and latency advances significant ticks. Don’t observe unnecessarily. Gather takes 3 ticks; process 5 ticks while power online (10 if power offline). Movement commands auto-continue; don’t interrupt routes.
t=2271 S.2 compaction #2 tokens_before=120168 checkpoint_tick=2257 summary=ok (2378 chars verbatim below)
t=2271 S.2 | We must survive to tick 3500; current tick 2257. Keep buffers online. Drains: power 0.03936/tick (highest urgency), thermal 0.024, bio 0.01104. Quality/yields: Z1 ore/xeno quality ~0.7, so 5 Ore → 3 HeatCells, 5 Xeno → 2 FilterCompound; Z3 Cryo quality ~0.9, 5 Cryo → 3 FuelRods. Processing station=0, deposit target=0. Output can appear in first empty slot (not necessarily raw input; always inspect/action result slots). Processing 5 ticks online, 10 while power offline. 
t=2271 S.2 | 
t=2271 S.2 | Map:
t=2271 S.2 | - Z1 (15 ticks each way from Z0): ore node7, xeno node8, both accessible. Current estimated quantities around ore 49.1, xeno 79.9; sufficient/recovering.
t=2271 S.2 | - Z3 (11 ticks each way): crystal node10; heavily depleted but recoverable, recently ~17.3. Z4 crystal node11 is abundant ~120 but farther, should shift Agent0 there if Z3 gets too low.
t=2271 S.2 | - Z2 low-quality ore avoid. Z5/6 permanently thaw 0 so inaccessible. No threats, corruption, or thaw changes observed.
t=2271 S.2 | 
t=2271 S.2 | Current base at tick 2257:
t=2271 S.2 | - integrity 100
t=2271 S.2 | - Thermal 7.83 online
t=2271 S.2 | - Power 2.16 online/critical
t=2271 S.2 | - Bio 9.08 online
t=2271 S.2 | All three online, but power is immediate danger.
t=2271 S.2 | 
t=2271 S.2 | Current agents:
t=2271 S.2 | - Agent0: at Z3, energy 86.24, empty inventory, idle after travel. Role = power runner. MUST immediately gather node10, preferably 2 slots only then return Z0 due power ~2.16 (will likely go offline before return; okay but process will take 10 ticks). Process/deposit immediately on arrival. If Z3 depleted/insufficient, use Z4 node11 next.
t=2271 S.2 | - Agent1: on route Z0→Z1 (route0), energy 98.7, empty. Role currently bio runner. On arriving Z1, gather 4 xeno slots (or 3 if runway tight), return, process/deposit. Bio 9 has huge runway, but this restores reserve. Then shift to thermal ore as thermal falls.
t=2271 S.2 | 
t=2271 S.2 | Recent operational issue: power regularly approaches/briefly may go offline because trips are longer than its tiny buffer. Do not panic: refill before health hits zero; integrity floor is manageable with only one offline. Prioritize getting Agent0’s next Cryo home; once stock deposited, buffer will recover. If power offline, processing commands take 10 ticks; do not interrupt them. Thermal needs Agent1’s future ore runs after bio restock.
t=2271 S.2 | 
t=2271 S.2 | Use no unnecessary observes because latency advances lots of ticks. Gather takes 3 ticks and commands only one gather; issue repeat gathers after completion. Movement auto continues; don’t reissue while on route.
t=3308 S.3 compaction #3 tokens_before=120412 summary=ok (2066 chars verbatim below)
t=3308 S.3 | Current tick 3301 / goal 3500. Episode is near loss: integrity 1.50; only Power is offline, causing 0.15/tick integrity loss. Thermal buffer 3.096 online, bio 1.558 online. Power buffer 0, health 74.55. Power must be restored immediately, but likely too late.
t=3308 S.3 | 
t=3308 S.3 | Agent 0 is at Z0, energy 92.3, processing one CryoCrystal (5 qty, q0.9) in slot 0. Process is in flight with 6 ticks remaining (started t3292 while Power offline, so 10-tick duration). Do NOT interrupt it. It will yield 3 FuelRods, likely into an empty slot. Need deposit immediately upon completion to restore Power. With integrity loss, only ~10 ticks remain, so observe/action latency may make recovery impossible. Agent 1 is idle at Z0, energy 100, empty, last action deposit.
t=3308 S.3 | 
t=3308 S.3 | Plan was A0 power runner and A1 thermal/bio runner:
t=3308 S.3 | - A0 repeatedly traveled Z0↔Z3 (11 ticks each direction) gathering Cryo node10. Node10 has been heavily depleted but regenerates; currently ~9.84 quantity, q~0.90, sufficient for one 5-unit gather yielding 3 FuelRods.
t=3308 S.3 | - A1 traveled Z0↔Z1 (15 ticks each direction), gathering Ore node7 and occasionally Xeno node8. Ore q currently ~37.87, xeno ~79.61, both q~0.7. Ore yields 3 HeatCells; xeno yields 2 FilterCompounds.
t=3308 S.3 | - Z4 node11 is abundant (~120, q~0.8), but farther (Z0→Z3→Z4) and was used once. Z2 ore low-quality; Z5/6 inaccessible forever due thaw=0.
t=3308 S.3 | 
t=3308 S.3 | Critical mechanic/operational issue: process tool calls are nonblocking, and issuing any action to that same agent interrupts processing. Use Observe to check completion without interruption. Processing different agents can happen concurrently. At power offline, duration doubles to 10. Several slow/late decisions caused lengthy Power downtime, integrity collapsed from 100 to 1.5. Output often appears in first empty slot, not input: inspect with Observe before deposit.
t=3308 S.3 | 
t=3308 S.3 | Most recent exact status: A0 processing raw Cryo slot0; available process slots [0], no deposit yet. Wait/Observe A0 only if needed, then deposit FuelRod at Z0 target0 correct output slot. A1 has no inventory and cannot help restore power.

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=21 A1 observe() -> ok +12t [T 19.50 P 24.17 B 19.77]
t=34 A0 move_to(target_zone=3) -> pending +13t [T 19.16 P 23.62 B 19.61]
t=41 A1 move_to(target_zone=1) -> pending +6t [T 18.99 P 23.35 B 19.54]
t=53 A0 observe() -> ok +11t [T 18.73 P 22.91 B 19.41]
t=65 A0 gather(resource_node=10) -> started +12t [T 18.42 P 22.40 B 19.27]
t=80 A1 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=38) [T 18.06 P 21.81 B 19.11]
t=103 A0 gather(resource_node=10) -> started +22t STALE(ended,age=37) [T 17.50 P 20.91 B 18.85]
t=115 A1 gather(resource_node=7) -> started +11t STALE(ended,age=34) [T 17.22 P 20.43 B 18.72]
t=129 A0 gather(resource_node=10) -> started +13t STALE(ended,age=25) [T 16.88 P 19.88 B 18.56]
t=144 A1 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 16.52 P 19.29 B 18.40]
t=162 A0 gather(resource_node=10) -> started +17t STALE(ended,age=32) [T 16.09 P 18.58 B 18.20]
t=183 A1 gather(resource_node=7) -> started +20t STALE(ended,age=38) [T 15.58 P 17.76 B 17.97]
t=197 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=34) [T 15.25 P 17.21 B 17.81]
t=208 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=24) [T 14.98 P 16.77 B 17.69]
t=226 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +17t STALE(arrival_bet,age=28) [T 14.55 P 16.07 B 17.49]
t=240 A0 process(input_slot=0,station=0) -> started +13t [T 14.22 P 15.51 B 17.34]
t=250 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=41) [T 13.98 P 15.12 B 17.23]
t=266 A0 deposit(target=1,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=25) [T 13.59 P 14.49 B 17.05]
t=278 A0 deposit(target=0,slot=0) -> success +11t [T 13.30 P 17.02 B 16.92]
t=290 A0 process(input_slot=1,station=0) -> started +11t [T 13.02 P 16.55 B 16.79]
t=301 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=50) [T 15.75 P 16.11 B 16.67]
t=310 A1 process(input_slot=1,station=0) -> started +8t [T 15.54 P 15.76 B 16.57]
t=322 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +11t STALE(ended,age=31) [T 15.25 P 15.29 B 16.43]
t=332 A0 deposit(target=0,slot=0) -> success +9t [T 15.01 P 17.89 B 16.32]
t=344 A0 process(input_slot=2,station=0) -> started +11t [T 14.72 P 17.42 B 16.19]
t=362 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=51) [T 17.29 P 16.71 B 15.99]
t=374 A1 process(input_slot=2,station=0) -> started +11t [T 17.00 P 16.24 B 15.86]
t=385 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=40) [T 16.74 P 18.81 B 15.74]
t=400 A0 process(input_slot=3,station=0) -> started +14t [T 16.38 P 18.22 B 15.57]
t=409 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=34) [T 19.16 P 17.86 B 15.47]
t=427 A1 process(input_slot=3,station=0) -> started +17t [T 18.73 P 17.15 B 15.27]
t=437 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=36) [T 18.49 P 19.76 B 15.16]
t=475 A0 move_to(target_zone=1) -> pending +37t [T 17.58 P 18.26 B 14.75]
t=488 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=60) [T 20.26 P 17.75 B 14.60]
t=504 A1 move_to(target_zone=3) -> pending +15t [T 19.88 P 17.12 B 14.42]
t=520 A0 gather(resource_node=8) -> started +15t STALE(arrival_bet,age=44) [T 19.50 P 16.49 B 14.25]
t=538 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=33) [T 19.06 P 15.78 B 14.05]
t=550 A0 gather(resource_node=8) -> started +11t STALE(ended,age=29) [T 18.78 P 15.31 B 13.92]
t=565 A1 gather(resource_node=10) -> started +14t STALE(ended,age=26) [T 18.42 P 14.72 B 13.75]
t=575 A0 gather(resource_node=8) -> started +9t STALE(ended,age=24) [T 18.18 P 14.33 B 13.64]
t=594 A1 gather(resource_node=10) -> started +18t STALE(ended,age=28) [T 17.72 P 13.58 B 13.43]
t=607 A0 gather(resource_node=8) -> started +12t STALE(ended,age=31) [T 17.41 P 13.07 B 13.29]
t=623 A1 gather(resource_node=10) -> started +15t STALE(ended,age=28) [T 17.02 P 12.44 B 13.11]
t=636 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=28) [T 16.71 P 11.93 B 12.97]
t=654 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=30) [T 16.28 P 11.22 B 12.77]
t=667 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=30) [T 15.97 P 10.71 B 12.63]
t=678 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=23) [T 15.70 P 10.27 B 12.50]
t=687 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 15.49 P 9.92 B 14.40]
t=701 A0 process(input_slot=1,station=0) -> started +13t [T 15.15 P 9.37 B 14.25]
t=715 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=36) [T 14.82 P 11.82 B 14.10]
t=724 A1 process(input_slot=1,station=0) -> started +8t [T 14.60 P 11.46 B 14.00]
t=738 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=36) [T 14.26 P 10.91 B 15.84]
t=750 A0 process(input_slot=2,station=0) -> started +11t [T 13.98 P 10.44 B 15.71]
t=759 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=34) [T 13.76 P 13.09 B 15.61]
t=770 A1 move_to(target_zone=1) -> pending +10t [T 13.50 P 12.65 B 15.49]
t=784 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=33) [T 13.16 P 12.10 B 17.33]
t=795 A0 process(input_slot=3,station=0) -> started +10t [T 12.90 P 11.67 B 17.21]
t=807 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=36) [T 12.61 P 11.20 B 17.08]
t=822 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=26) [T 12.25 P 10.61 B 18.91]
t=830 A0 move_to(target_zone=3) -> pending +7t [T 12.06 P 10.29 B 18.83]
t=842 A1 gather(resource_node=7) -> started +11t STALE(ended,age=34) [T 11.77 P 9.82 B 18.69]
t=862 A0 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=31) [T 11.29 P 9.03 B 18.47]
t=886 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=43) [T 10.71 P 8.09 B 18.21]
t=899 A0 gather(resource_node=10) -> started +12t STALE(ended,age=36) [T 10.40 P 7.58 B 18.06]
t=909 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=22) [T 10.16 P 7.18 B 17.95]
t=922 A0 gather(resource_node=10) -> started +12t STALE(ended,age=22) [T 9.85 P 6.67 B 17.81]
t=935 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 12.54 P 6.16 B 17.67]
t=946 A1 process(input_slot=2,station=0) -> started +10t [T 12.27 P 5.73 B 17.55]
t=959 A0 gather(resource_node=10) -> started +12t STALE(ended,age=36) [T 11.96 P 5.21 B 17.40]
t=978 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=31) [T 11.50 P 7.47 B 17.19]
t=986 A1 process(input_slot=1,station=0) -> started +7t [T 11.31 P 7.15 B 17.10]
t=998 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=38) [T 11.02 P 6.68 B 16.97]
t=1013 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=26) [T 13.66 P 6.09 B 16.81]
t=1027 A1 process(input_slot=3,station=0) -> started +13t [T 13.33 P 5.54 B 16.65]
t=1046 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=47) [T 12.87 P 4.79 B 16.44]
t=1058 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=30) [T 12.58 P 7.32 B 16.31]
t=1077 A1 move_to(target_zone=1) -> pending +18t [T 12.13 P 6.57 B 16.10]
t=1092 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=45) [T 11.77 P 8.98 B 15.93]
t=1100 A0 process(input_slot=1,station=0) -> started +7t [T 11.58 P 8.66 B 15.85]
t=1110 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=32) [T 11.34 P 8.27 B 15.73]
t=1123 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=22) [T 11.02 P 10.76 B 15.59]
t=1139 A0 process(input_slot=2,station=0) -> started +15t [T 10.64 P 10.13 B 15.41]
t=1154 A1 gather(resource_node=7) -> started +14t STALE(ended,age=43) [T 10.28 P 9.54 B 15.25]
t=1174 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=34) [T 9.80 P 11.75 B 15.03]
t=1186 A0 process(input_slot=3,station=0) -> started +11t [T 9.51 P 11.28 B 14.90]
t=1195 A1 gather(resource_node=7) -> started +8t STALE(ended,age=40) [T 9.30 P 10.93 B 14.80]
t=1211 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=24) [T 8.91 P 13.30 B 14.62]
t=1224 A0 move_to(target_zone=3) -> pending +12t [T 8.60 P 12.78 B 14.48]
t=1239 A1 gather(resource_node=7) -> started +14t STALE(ended,age=43) [T 8.24 P 12.19 B 14.31]
t=1254 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 7.88 P 11.60 B 14.15]
t=1261 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=21) [T 7.71 P 11.33 B 14.07]
t=1270 A0 gather(resource_node=10) -> started +8t STALE(ended,age=15) [T 7.50 P 10.97 B 13.97]
t=1281 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 7.23 P 10.54 B 13.85]
t=1296 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=34) [T 6.87 P 9.95 B 13.68]
t=1311 A0 gather(resource_node=10) -> started +14t STALE(ended,age=29) [T 6.51 P 9.36 B 13.52]
t=1330 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=33) [T 9.06 P 8.61 B 13.31]
t=1345 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=33) [T 8.70 P 8.02 B 13.14]
t=1359 A1 process(input_slot=1,station=0) -> started +13t [T 8.36 P 7.47 B 12.99]
t=1372 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 8.05 P 6.96 B 12.84]
t=1385 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 10.74 P 6.45 B 12.70]
t=1396 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=23) [T 10.47 P 9.01 B 12.58]
t=1406 A0 process(input_slot=1,station=0) -> started +9t [T 10.23 P 8.62 B 12.47]
t=1417 A1 process(input_slot=2,station=0) -> started +10t [T 9.97 P 8.19 B 12.35]
t=1431 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 9.63 P 10.64 B 12.19]
t=1440 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=22) [T 12.42 P 10.28 B 12.09]
t=1450 A1 move_to(target_zone=1) -> pending +9t [T 12.18 P 9.89 B 11.98]
t=1462 A0 process(input_slot=2,station=0) -> started +11t [T 11.89 P 9.42 B 11.85]
t=1475 A1 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=24) [T 11.58 P 8.90 B 11.71]
t=1482 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=19) [T 11.41 P 11.63 B 11.63]
t=1495 A0 process(input_slot=3,station=0) -> started +12t [T 11.10 P 11.12 B 11.48]
t=1509 A1 gather(resource_node=8) -> started +13t STALE(ended,age=33) [T 10.76 P 10.57 B 11.33]
t=1518 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=22) [T 10.54 P 13.21 B 11.23]
t=1525 A0 move_to(target_zone=3) -> pending +6t [T 10.38 P 12.94 B 11.15]
t=1550 A1 gather(resource_node=8) -> started +24t STALE(ended,age=40) [T 9.78 P 11.95 B 10.88]
t=1563 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=37) [T 9.46 P 11.44 B 10.73]
t=1575 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 9.18 P 10.97 B 10.60]
t=1587 A0 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 8.89 P 10.50 B 10.47]
t=1603 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=27) [T 8.50 P 9.87 B 10.29]
t=1612 A0 gather(resource_node=10) -> started +8t STALE(ended,age=24) [T 8.29 P 9.51 B 10.19]
t=1626 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=22) [T 7.95 P 8.96 B 12.04]
t=1646 A1 process(input_slot=1,station=0) -> started +19t [T 7.47 P 8.17 B 11.82]
t=1656 A0 gather(resource_node=10) -> started +9t STALE(ended,age=43) [T 7.23 P 7.78 B 11.71]
t=1668 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 6.94 P 7.31 B 13.57]
t=1681 A1 process(input_slot=3,station=0) -> started +12t [T 6.63 P 6.80 B 13.43]
t=1696 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=39) [T 6.27 P 6.21 B 13.27]
t=1708 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=26) [T 8.98 P 5.73 B 13.13]
t=1722 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 8.65 P 5.18 B 12.98]
t=1732 A1 process(input_slot=2,station=0) -> started +9t [T 8.41 P 4.79 B 12.87]
t=1752 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=29) [T 7.93 P 7.00 B 12.65]
t=1789 A1 deposit(target=0,slot=0) -> success +36t STALE(ended,age=56) [T 7.04 P 5.55 B 14.24]
t=1801 A0 process(input_slot=1,station=0) -> started +11t [T 6.75 P 5.07 B 14.11]
t=1813 A1 move_to(target_zone=1) -> pending +11t [T 6.46 P 4.60 B 13.97]
t=1824 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 6.20 P 7.17 B 13.85]
t=1843 A0 process(input_slot=2,station=0) -> started +18t [T 5.74 P 6.42 B 13.64]
t=1853 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=39) [T 5.50 P 6.03 B 13.53]
t=1868 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=24) [T 5.14 P 8.44 B 13.37]
t=1884 A0 process(input_slot=3,station=0) -> started +15t [T 4.76 P 7.81 B 13.19]
t=1894 A1 gather(resource_node=7) -> started +9t STALE(ended,age=40) [T 4.52 P 7.41 B 13.08]
t=1914 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=29) [T 4.04 P 9.63 B 12.86]
t=1925 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=30) [T 3.78 P 9.19 B 12.74]
t=1941 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=15) [T 3.39 P 8.56 B 12.56]
t=1962 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=20) [T 2.89 P 7.74 B 12.33]
t=1976 A1 deposit(target=0,slot=2) -> success +13t [T 5.55 P 7.19 B 12.17]
t=1987 A1 process(input_slot=1,station=0) -> started +10t [T 5.29 P 6.75 B 12.05]
t=1999 A0 move_to(target_zone=3) -> pending +11t [T 5.00 P 6.28 B 11.92]
t=2012 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 7.69 P 5.77 B 11.78]
t=2046 A1 move_to(target_zone=1) -> pending +33t [T 6.87 P 4.43 B 11.40]
t=2062 A0 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=62) [T 6.49 P 3.80 B 11.23]
t=2075 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 6.18 P 3.29 B 11.08]
t=2085 A0 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 5.94 P 2.89 B 10.97]
t=2094 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 5.72 P 2.54 B 10.87]
t=2110 A1 gather(resource_node=7) -> started +15t STALE(ended,age=34) [T 5.34 P 1.91 B 10.70]
t=2119 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 5.12 P 1.56 B 10.60]
t=2136 A0 deposit(target=0,slot=2) -> success +16t STALE(ended,age=16) [T 4.71 P 3.89 B 10.41]
t=2146 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=35) [T 4.47 P 3.49 B 10.30]
t=2158 A0 process(input_slot=1,station=0) -> started +11t [T 4.18 P 3.02 B 10.17]
t=2170 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=23) [T 3.90 P 2.55 B 10.03]
t=2187 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=28) [T 3.49 P 4.88 B 9.85]
t=2199 A1 deposit(target=0,slot=2) -> success +11t STALE(ended,age=28) [T 6.20 P 4.41 B 9.71]
t=2209 A1 process(input_slot=1,station=0) -> started +9t [T 5.96 P 4.01 B 9.60]
t=2226 A0 move_to(target_zone=3) -> pending +16t [T 5.55 P 3.35 B 9.41]
t=2243 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=33) [T 8.14 P 2.68 B 9.23]
t=2256 A1 move_to(target_zone=1) -> pending +12t [T 7.83 P 2.16 B 9.08]
t=2281 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=54) [T 7.23 P 1.18 B 8.81]
t=2295 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=38) [T 6.90 P 0.63 B 8.65]
t=2303 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=21) [T 6.70 P 0.31 B 8.56]
t=2311 A1 gather(resource_node=7) -> started +7t STALE(ended,age=15) [T 6.51 P 0.00 B 8.48]
t=2325 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=21) [T 6.18 P 0.00 B 8.32]
t=2338 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 5.86 P 0.00 B 8.18]
t=2349 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=23) [T 5.60 P 0.00 B 8.06]
t=2359 A0 deposit(target=0,slot=1) -> success +9t [T 5.36 P 2.96 B 7.95]
t=2370 A0 move_to(target_zone=4) -> pending +10t [T 5.10 P 2.53 B 7.82]
t=2386 A1 process(input_slot=1,station=0) -> started +15t STALE(arrival_bet,age=47) [T 4.71 P 1.90 B 7.65]
t=2396 A0 gather(resource_node=11) -> started +9t STALE(arrival_bet,age=25) [T 4.47 P 1.50 B 7.54]
t=2409 A1 deposit(target=0,slot=2) -> success +12t STALE(ended,age=22) [T 7.16 P 0.99 B 7.39]
t=2419 A0 gather(resource_node=11) -> started +9t STALE(ended,age=22) [T 6.92 P 0.60 B 7.28]
t=2433 A1 process(input_slot=0,station=0) -> started +13t [T 6.58 P 0.05 B 7.13]
t=2448 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=28) [T 6.22 P 0.00 B 6.96]
t=2459 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=25) [T 5.96 P 0.00 B 8.84]
t=2470 A1 move_to(target_zone=1) -> pending +10t [T 5.70 P 0.00 B 8.72]
t=2483 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=34) [T 5.38 P 0.00 B 8.58]
t=2495 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=24) [T 5.10 P 0.00 B 8.44]
t=2504 A0 deposit(target=0,slot=2) -> success +8t STALE(ended,age=20) [T 4.88 P 1.96 B 8.35]
t=2519 A0 process(input_slot=1,station=0) -> started +14t [T 4.52 P 1.37 B 8.18]
t=2531 A1 gather(resource_node=7) -> started +11t STALE(ended,age=35) [T 4.23 P 0.90 B 8.05]
t=2548 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=28) [T 3.82 P 2.23 B 7.86]
t=2556 A0 move_to(target_zone=3) -> pending +7t [T 3.63 P 1.91 B 7.77]
t=2582 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=50) [T 3.01 P 0.89 B 7.48]
t=2594 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=37) [T 2.72 P 0.42 B 7.35]
t=2607 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 2.41 P 0.00 B 7.21]
t=2626 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=31) [T 1.95 P 0.00 B 7.00]
t=2638 A1 deposit(target=0,slot=2) -> success +11t STALE(ended,age=30) [T 4.66 P 0.00 B 6.87]
t=2651 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 4.35 P 0.00 B 6.72]
t=2660 A1 process(input_slot=1,station=0) -> started +8t [T 4.14 P 0.00 B 6.62]
t=2667 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +6t STALE(ended,age=15) [T 3.97 P 0.00 B 6.55]
t=2683 A0 process(input_slot=0,station=0) -> started +15t [T 3.58 P 0.00 B 6.37]
t=2694 A1 observe() -> ok +10t [T 3.34 P 0.00 B 6.26]
t=2705 A1 deposit(target=0,slot=0) -> success +11t [T 6.06 P 0.00 B 6.13]
t=2724 A0 observe() -> ok +18t [T 5.62 P 0.00 B 5.93]
t=2735 A0 deposit(target=0,slot=1) -> success +11t [T 5.34 P 2.96 B 5.80]
t=2746 A0 move_to(target_zone=3) -> pending +10t [T 5.07 P 2.53 B 5.67]
t=2756 A1 move_to(target_zone=1) -> pending +9t [T 4.83 P 2.13 B 5.56]
t=2770 A0 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=23) [T 4.50 P 1.58 B 5.41]
t=2784 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=27) [T 4.16 P 1.03 B 5.25]
t=2801 A0 gather(resource_node=10) -> started +16t STALE(ended,age=30) [T 3.75 P 0.36 B 5.07]
t=2813 A1 gather(resource_node=7) -> started +11t STALE(ended,age=28) [T 3.46 P 0.00 B 4.93]
t=2831 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=29) [T 3.03 P 0.00 B 4.74]
t=2847 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=33) [T 2.65 P 0.00 B 4.56]
t=2860 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=28) [T 2.34 P 0.00 B 4.42]
t=2873 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=25) [T 2.02 P 0.00 B 4.27]
t=2886 A0 observe() -> ok +12t [T 1.74 P 0.00 B 4.14]
t=2907 A0 deposit(target=0,slot=2) -> success +21t [T 1.21 P 2.96 B 3.90]
t=2916 A0 process(input_slot=1,station=0) -> started +8t [T 0.99 P 2.61 B 3.80]
t=2935 A1 observe() -> ok +18t [T 0.56 P 1.90 B 3.60]
t=2954 A1 process(input_slot=1,station=0) -> started +19t [T 0.08 P 1.11 B 3.38]
t=2966 A0 observe() -> ok +11t [T 0.00 P 0.68 B 3.26]
t=2979 A1 observe() -> ok +13t [T 0.00 P 0.17 B 3.11]
t=2987 A1 deposit(target=0,slot=0) -> success +8t [T 2.98 P 0.00 B 3.01]
t=2996 A0 deposit(target=0,slot=0) -> success +8t [T 2.76 P 2.96 B 2.91]
t=3010 A1 deposit(target=0,slot=2) -> success +13t [T 2.42 P 2.41 B 4.76]
t=3023 A0 move_to(target_zone=3) -> pending +12t [T 2.11 P 1.90 B 4.62]
t=3031 A1 move_to(target_zone=1) -> pending +7t [T 1.92 P 1.58 B 4.53]
t=3041 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=17) [T 1.68 P 1.19 B 4.42]
t=3051 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=19) [T 1.44 P 0.80 B 4.31]
t=3066 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=24) [T 1.08 P 0.21 B 4.14]
t=3083 A1 gather(resource_node=7) -> started +16t STALE(ended,age=31) [T 0.67 P 0.00 B 3.95]
t=3100 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=33) [T 0.26 P 0.00 B 3.77]
t=3114 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=30) [T 0.00 P 0.00 B 3.61]
t=3123 A0 observe() -> ok +8t [T 0.00 P 0.00 B 3.52]
t=3133 A0 deposit(target=0,slot=1) -> success +10t [T 0.00 P 2.96 B 3.40]
t=3151 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 0.00 P 2.25 B 3.20]
t=3170 A1 observe() -> ok +18t [T 0.00 P 1.54 B 3.00]
t=3180 A1 deposit(target=0,slot=2) -> success +10t [T 2.98 P 1.11 B 2.88]
t=3192 A1 process(input_slot=1,station=0) -> started +11t [T 2.69 P 0.64 B 2.75]
t=3199 A0 move_to(target_zone=3) -> pending +6t [T 2.52 P 0.36 B 2.67]
t=3214 A1 observe() -> ok +14t [T 2.18 P 0.00 B 2.52]
t=3232 A0 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=32) [T 1.73 P 0.00 B 2.31]
t=3245 A1 observe() -> ok +12t [T 1.44 P 0.00 B 2.18]
t=3254 A1 deposit(target=0,slot=0) -> success +9t [T 4.20 P 0.00 B 2.07]
t=3268 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=35) [T 3.86 P 0.00 B 1.91]
t=3280 A0 observe() -> ok +11t [T 3.60 P 0.00 B 1.79]
t=3291 A0 process(input_slot=0,station=0) -> started +11t [T 3.31 P 0.00 B 1.66]
t=3301 A0 observe() -> ok +9t [T 3.10 P 0.00 B 1.56]
