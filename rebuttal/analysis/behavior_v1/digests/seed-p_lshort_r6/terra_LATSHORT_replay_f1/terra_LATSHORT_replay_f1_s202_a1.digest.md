## H. HEADER
t=0-3500 unit_id=seed-p_lshort_r6/terra_LATSHORT_replay_f1/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 6.0Hz effort=low seed=202
t=0-3500 outcome=win survival=3500/3500 realized_gap=12.41 cv=0.64 turns: decision=318 dispatch=274 dispatch_all=274 observe=38 clock=0 get_rules=0 no_tool=0 fail=6
t=0-3500 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=48/72/72/72 cost_usd=5.857 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-3500 digest_version=1.1 est_tokens=12960 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/21 P=24.6/30 B=19.9/20 I=100.0
t=346 10% T=14.7/21 P=20.4/30 B=19.9/20 I=100.0
t=692 20% T=15.4/21 P=21.8/30 B=19.5/20 I=100.0
t=1044 30% T=12.9/21 P=19.9/30 B=19.2/20 I=100.0
t=1392 40% T=10.6/21 P=18.2/30 B=18.3/20 I=100.0
t=1740 50% T=8.2/21 P=16.5/30 B=18.3/20 I=100.0
t=2094 60% T=8.7/21 P=10.6/30 B=18.4/20 I=100.0
t=2449 70% T=6.2/21 P=4.6/30 B=17.1/20 I=100.0
t=2797 80% T=3.9/21 P=0.0/30(OFF) B=13.2/20 I=88.1
t=3146 90% T=1.8/21 P=1.3/30 B=9.4/20 I=62.9
t=3500 100% T=1.5/21 P=0.0/30(OFF) B=5.4/20 I=27.3
t=2372 thermal first < 25% of max (5.07/21)
t=2877 thermal first < 10% of max (1.95/21)
t=2384 power first < 25% of max (7.17/30)
t=2600 power first < 10% of max (2.66/30)
t=2965-2972 thermal OFFLINE 7t | at onset: A0 Z0 process:success, A1 R0 move
t=3224-3260 thermal OFFLINE 36t | at onset: A0 Z0 process:started, A1 Z0 process
t=3389-3445 thermal OFFLINE 56t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=2743-2846 power OFFLINE 103t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=3000-3105 power OFFLINE 105t | at onset: A0 Z3 move:success, A1 Z0 process
t=3181-3243 power OFFLINE 62t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=3474-3500 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 move:success
t=2743 integrity first < 100 (96.25)
t=3500 integrity floor 27.29
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=23-378 A0.C1 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 14t | process x4 | deposit x4 power [P 17.7->22.8] | idle 286t in 16 spans (long: t=46-75,t=98-127,t=218-257) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=379-658 A0.C2 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 17.2->23.9] | idle 212t in 14 spans | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=659-975 A0.C3 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 17.6->23.1] | idle 249t in 14 spans (long: t=877-931) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=976-1265 A0.C4 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 16.8->24.5] | idle 222t in 14 spans (long: t=987-1014,t=1018-1043,t=1231-1265) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=1266-1595 A0.C5 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 17.8->23.0] | idle 262t in 14 spans (long: t=1414-1444,t=1450-1476,t=1477-1504) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1596-1960 A0.C6 Z0>Z4 20t | gather x4 node11x4 cryo 15u | >Z0 27t | process x4 | deposit x4 power [P 13.1->16.4] | idle 278t in 14 spans (long: t=1734-1819,t=1905-1930) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1961-2212 A0.C7 Z0>Z4 21t | gather x4 node11x4 cryo 15u | >Z0 25t | process x4 | deposit x4 power [P 10.3->14.3] | idle 164t in 14 spans | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=2213-2524 A0.C8 Z0>Z4 10t | gather x2 node11x2 cryo 5u | >Z0 28t | process x2 | deposit x2 power [P 3.2->6.0] | idle 245t in 9 spans (long: t=2234-2289,t=2293-2354,t=2358-2397,t=2419-2458) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=2525-2692 A0.C9 Z0>Z4 21t | gather x1 node11 cryo | >Z0 21t | process x1 | deposit x1 power [P 0.9->2.5] | idle 112t in 6 spans (long: t=2656-2692) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=2693-2866 A0.C10 Z0>Z3 73t | gather x1 node10 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 134t in 5 spans (long: t=2704-2773) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=2867-2982 A0.C11 Z0>Z1 20t | gather x1 node7 ore | >Z0 18t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 73t in 5 spans | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=2983-3124 A0.C12 Z0>Z3 17t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 102t in 5 spans (long: t=3011-3042) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=3125-3309 A0.C13 Z0>Z1 21t | gather x1 node7 ore | >Z0 21t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 137t in 5 spans (long: t=3140-3168,t=3234-3259,t=3260-3309) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=3310-3500 A0.C14 Z0>Z1 42t | gather x1 node7 ore | >Z0 20t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 93t in 4 spans (long: t=3325-3365,t=3414-3444) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=14 slots/trip={1: 6, 2: 1, 4: 7} lane_mix={'power': 33, 'thermal': 3} mean_cycle=247t idle=2569t (73.4% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 28, 'gather': 36, 'process': 36, 'deposit': 40}
t=28-385 A1.C1 Z0>Z1 15t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 25t | process x4 | deposit x2 thermal [T 14.9->17.1] deposit x2 biofilter [B 17.0->20.0] | idle 282t in 14 spans (long: t=109-134,t=181-235,t=252-285) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=386-668 A1.C2 Z0>Z1 14t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 23t | process x4 | deposit x2 thermal [T 13.4->17.6] deposit x2 biofilter [B 17.6->20.0] | idle 207t in 14 spans | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=669-982 A1.C3 Z0>Z1 23t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 20t | process x4 | deposit x2 thermal [T 12.6->15.5] deposit x2 biofilter [B 17.8->20.0] | idle 238t in 14 spans (long: t=860-919) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=983-1275 A1.C4 Z0>Z1 32t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 14t | process x4 | deposit x2 thermal [T 10.9->15.0] deposit x2 biofilter [B 17.9->20.0] | idle 217t in 14 spans (long: t=998-1027,t=1239-1275) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1276-1606 A1.C5 Z0>Z1 19t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 20t | process x4 | deposit x2 thermal [T 10.1->13.0] deposit x2 biofilter [B 17.4->20.0] | idle 255t in 14 spans (long: t=1424-1456,t=1462-1491,t=1492-1518) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1607-1967 A1.C6 Z0>Z1 23t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 92t | process x4 (1 stalls) | deposit x2 thermal [T 6.0->9.9] deposit x2 biofilter [B 16.9->19.9] | idle 284t in 15 spans (long: t=1768-1826) | turns: 15 dispatch, 1 observe, 0 clock, 1 fail
t=1968-2222 A1.C7 Z0>Z1 14t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 15t | process x4 | deposit x2 thermal [T 6.2->10.4] deposit x2 biofilter [B 18.2->20.0] | idle 180t in 14 spans (long: t=2185-2222) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=2223-2536 A1.C8 Z0>Z1 67t | gather x2 node7x2 ore 5u | >Z0 14t | process x2 | deposit x2 thermal [T 3.8->8.6] | idle 259t in 9 spans (long: t=2238-2324,t=2328-2371,t=2475-2536) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=2537-2765 A1.C9 Z0>Z1 20t | gather x1 node7 ore | >Z0 27t | process x1 | deposit x1 thermal [T 4.0->6.7] | idle 186t in 5 spans (long: t=2632-2677,t=2678-2765) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=2766-2906 A1.C10 Z0>Z3 19t | gather x1 node10 cryo 5u | >Z0 12t | process x1 | deposit x1 power [P 1.7->4.3] | idle 106t in 5 spans (long: t=2777-2802) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=2907-3033 A1.C11 Z0>Z1 18t | gather x1 node7 ore 5u | >Z0 14t | process x1 | deposit x1 thermal [T 1.9->4.7] | idle 84t in 5 spans (long: t=2997-3024) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=3034-3378 A1.C12 Z0>Z3 24t | gather x3 node10x3 cryo 10u | >Z0 11t | process x3 | deposit x3 power [P 0.0->4.7] | idle 283t in 11 spans (long: t=3045-3078,t=3082-3111,t=3141-3180,t=3213-3242,t=3243-3269,t=3305-3351,t=3352-3378) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=3379-3500 A1.C13 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 14t | process x1 | idle 74t in 4 spans (long: t=3424-3459) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=13 slots/trip={1: 3, 2: 2, 3: 1, 4: 7} lane_mix={'thermal': 18, 'biofilter': 14, 'power': 6} mean_cycle=266t idle=2655t (75.9% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 27, 'gather': 38, 'process': 38, 'deposit': 37}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=9 p90=13 max=53 over 318 turns
t=0 E.2 STALE-basis dispatches: 174/280 dispatch turns (basis action already ended: 132; arrival bets while basis showed en route: 42; failed among stale: 5; basis age p50=20 max=106 ticks). Per-dispatch flags are in the step list.
t=185 E.3 A0 deposit(target=1,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=164); STALE basis t=164 showed process in flight, ended ~t=169
t=257 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=213); STALE basis t=213 showed process in flight, ended ~t=218
t=914 E.5 compaction #1 tokens_before=120209 summary=ok
t=1739 E.6 A1 process(input_slot=0,station=0) -> failed_precondition [out of range: 26.2 > 10.0] valid=false | at R0>Z0@0.07; inv [ore5,xeno5,ore5,xeno5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1728)
t=1814 E.7 compaction #2 tokens_before=120704 summary=ok
t=2425 E.8 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2411); STALE basis t=2411 showed process in flight, ended ~t=2416
t=2484 E.9 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2459); STALE basis t=2459 showed process in flight, ended ~t=2464
t=2644 E.10 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2616); STALE basis t=2616 showed process in flight, ended ~t=2621
t=2743-2846 E.11 integrity 100.0->80.9 over 12 steps (declining)
t=2743 E.12 compaction #3 tokens_before=121118 summary=ok
t=2743 E.13 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=2766 E.14 n_offline 0->1
t=2846 E.15 power back ONLINE (offline since t=2743)
t=2846 E.16 n_offline 1->0
t=2965-2972 E.17 integrity 80.9->79.0 over 2 steps (declining)
t=2965 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 R0 move
t=2965 E.19 n_offline 0->1
t=2972 E.20 thermal back ONLINE (offline since t=2965)
t=2972 E.21 n_offline 1->0
t=3000-3105 E.22 integrity 79.0->62.9 over 12 steps (declining)
t=3000 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z3 move:success, A1 Z0 process
t=3000 E.24 n_offline 0->1
t=3105 E.25 power back ONLINE (offline since t=3000)
t=3105 E.26 n_offline 1->0
t=3181-3260 E.27 integrity 62.9->41.6 over 9 steps (declining)
t=3181 E.28 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=3181 E.29 n_offline 0->1
t=3224 E.30 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=3224 E.31 n_offline 1->2
t=3243 E.32 power back ONLINE (offline since t=3181)
t=3243 E.33 n_offline 2->1
t=3260 E.34 thermal back ONLINE (offline since t=3224)
t=3260 E.35 n_offline 1->0
t=3389-3445 E.36 integrity 41.6->32.5 over 6 steps (declining)
t=3389 E.37 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=3389 E.38 n_offline 0->1
t=3445 E.39 thermal back ONLINE (offline since t=3389)
t=3445 E.40 n_offline 1->0
t=3474-3500 E.41 integrity 32.5->27.3 over 4 steps (declining)
t=3474 E.42 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=3474 E.43 n_offline 0->1
t=3505 E.44 terminal_state -> terminal_win
t=3388-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3388 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 0.00 P 3.21 B 6.70]
t=3399 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=20) [T 0.00 P 2.78 B 6.58]
t=3408 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 0.00 P 2.43 B 6.48]
t=3420 A1 gather(resource_node=10) -> started +11t STALE(ended,age=20) [T 0.00 P 1.95 B 6.34]
t=3430 A0 observe() -> ok +9t [T 0.00 P 1.60 B 6.24]
t=3444 A0 deposit(target=0,slot=1) -> success +14t [T 2.98 P 1.01 B 6.08]
t=3459 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=38) [T 2.62 P 0.42 B 5.91]
t=3474 A1 observe() -> ok +14t [T 2.28 P 0.00 B 5.76]
t=3484 A1 process(input_slot=0,station=0) -> started +10t [T 2.02 P 0.00 B 5.64]
t=3496 A1 observe() -> ok +11t [T 1.75 P 0.00 B 5.52]
t=3351-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3351 A1 deposit(target=0,slot=0) -> success +28t [T 0.77 P 4.67 B 7.11]
t=3365 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=55) [T 0.43 P 4.12 B 6.95]
t=3378 A1 move_to(target_zone=3) -> pending +12t [T 0.12 P 3.61 B 6.81]
t=3388 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 0.00 P 3.21 B 6.70]
t=3399 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=20) [T 0.00 P 2.78 B 6.58]
t=3408 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 0.00 P 2.43 B 6.48]
t=3420 A1 gather(resource_node=10) -> started +11t STALE(ended,age=20) [T 0.00 P 1.95 B 6.34]
t=3444 A0 deposit(target=0,slot=1) -> success +14t [T 2.98 P 1.01 B 6.08]
t=3459 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=38) [T 2.62 P 0.42 B 5.91]
t=3484 A1 process(input_slot=0,station=0) -> started +10t [T 2.02 P 0.00 B 5.64]

## C. CONTROLLER TURN USE
t=0-350 dispatch=27 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:12
t=350-700 dispatch=35 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:18
t=700-1050 dispatch=29 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:14
t=1050-1400 dispatch=36 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:18 A1:18
t=1400-1750 dispatch=28 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:14
t=1750-2100 dispatch=32 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:17
t=2100-2450 dispatch=25 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:13
t=2450-2800 dispatch=21 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:12 A1:7
t=2800-3150 dispatch=26 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=3150-3500 dispatch=21 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:12
t=9-15 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=914 S.1 compaction #1 tokens_before=120209 checkpoint_tick=872 summary=ok (2500 chars verbatim below)
t=914 S.1 | We are maintaining the outpost successfully with a repeated two-lane supply loop. At the latest state (tick ~872), all subsystems are online and integrity remains 100. Buffers were approximately Thermal 14.07/21, Power 20.68/30, Biofilter 19.53/20. No corruption, threats, or thaw progression observed yet (all zones thaw 0.0).
t=914 S.1 | 
t=914 S.1 | Roles:
t=914 S.1 | - Agent 0: Power lane. Travels Z0 ↔ Z3, gathers CryoCrystal node 10, processes to FuelRods and deposits. Cryo quality ~0.9, each 5-unit gather processes to 3 FuelRods. Z3 crystal node is depleted from 80 to roughly 38 but regenerates slowly; Z4 has a much larger Cryo node 11 (~120 quality .8) and can eventually be used if Z3 becomes constrained.
t=914 S.1 | - Agent 1: Thermal + bio lane. Travels Z0 ↔ Z1, alternates GeothermalOre node 7 and Xenoflora node 8. Both quality ~0.7; 5 ore gives 3 HeatCells and 5 flora gives 2 FilterCompounds. Node 7 has been reduced to roughly 64, node 8 to ~67; both regenerate.
t=914 S.1 | 
t=914 S.1 | Current task:
t=914 S.1 | - Agent 0 is at Z0, processing CryoCrystal in slot 2 (started at tick 872, 5 ticks). Inventory then has one more raw crystal in slot 3.
t=914 S.1 | - Agent 1 is at Z0, idle after depositing prior loads. Inventory still has raw GeothermalOre in slot 2 and raw Xenoflora in slot 3.
t=914 S.1 | Use the station in parallel: process Agent 1’s ore slot 2 while Agent 0 is processing. Then deposit finished outputs. Processing outputs often relocate into the first empty inventory slot (typically slot 0), so inspect depositable slots or target slot 0 rather than assuming the input slot holds output.
t=914 S.1 | 
t=914 S.1 | Important mechanics / corrections:
t=914 S.1 | - Deposit target is outpost ID 0, not agent ID 1. One failed deposit occurred due to using target 1.
t=914 S.1 | - Processing and gathering run nonblocking, but model-call latency advances many ticks; by the next command actions are usually complete. Do not overwrite a newly started action too early unless intentional.
t=914 S.1 | - Full 4-slot gathers are travel-efficient. Agent 0 should return once four Cryo slots filled. Agent 1 should continue a 2 ore / 2 flora mix to sustain Thermal and Biofilter.
t=914 S.1 | - Process two agents concurrently whenever possible; immediately deposit processed FuelRods/HeatCells/FilterCompounds to avoid buffer risk.
t=914 S.1 | - Power is the shortest runway, so keep Agent 0’s FuelRod flow prioritized; thermal is next. Biofilter drains slowly but keep Agent 1’s two flora slots.
t=914 S.1 | - Both agents regenerate well at Z0 and have no exposure. Continue normal loop after processing/depositing remaining slots: Agent 0 back to Z3, Agent 1 back to Z1.
t=1814 S.2 compaction #2 tokens_before=120704 checkpoint_tick=1765 summary=ok (2766 chars verbatim below)
t=1814 S.2 | We are in a stable endurance loop at tick ~1765, integrity 100, all subsystems online. Current buffers: Thermal ~7.64/21 (lowest; must process/deposit Agent 1 ore promptly), Power ~15.53/30, Bio ~18.01/20. No thaw, fauna, corruption, or threats observed; all zones still thaw 0.0.
t=1814 S.2 | 
t=1814 S.2 | Roles and lanes:
t=1814 S.2 | - Agent 1 is Thermal + Bio: Z0 ↔ Z1, gather 2 GeothermalOre (node 7) plus 2 Xenoflora (node 8), process/deposit. Quality ~0.7, each ore yields 3 HeatCells and flora yields 2 FilterCompounds.
t=1814 S.2 | - Agent 0 is Power: initially Z0 ↔ Z3 Cryo node 10 (quality .9 -> 3 FuelRods per 5 raw), but that node was heavily depleted (~17 and slowly regrowing). Agent 0 has shifted to Z4 Cryo node 11 via Z3; node 11 is plentiful (~104), quality .8 -> only 2 FuelRods per 5 raw. Therefore full 4-slot loads only yield 8 FuelRods and travel is longer, but node capacity is ample.
t=1814 S.2 | 
t=1814 S.2 | Current exact-ish state:
t=1814 S.2 | - Agent 0 reached Z0 after returning from Z4 with a full four CryoCrystal load (all quality .8), but has not begun processing them. Energy regenerating around 74/100 and rising at outpost. Start processing slots 0/1/2/3 sequentially and deposit outputs (outputs appear in slot 0). With thermal buffer low, use Agent 1’s ore concurrently.
t=1814 S.2 | - Agent 1: full inventory [ore, flora, ore, flora], currently ON route R0 Z1→Z0 at ~87% progress, energy ~61.3. It had movement accidentally interrupted: I mistakenly tried Process while still on-route, which failed precondition and stopped movement. I reissued `move_to(agent1,target_zone=0)` at tick 1765; do not issue non-move actions until it arrives. Once in Z0, process ore slot 0 immediately and deposit 3 HeatCells. Then continue flora/ore/flora sequence.
t=1814 S.2 | - Agent 0 last route return succeeded and it is in Z0, no in-flight task.
t=1814 S.2 | 
t=1814 S.2 | Important mechanics:
t=1814 S.2 | - Do not command gather/process/deposit while on-route; such failed actions interrupt movement.
t=1814 S.2 | - Move is auto-pathing but can be interrupted by another action.
t=1814 S.2 | - Processing takes 5 ticks; tool-call latency often advances 8–15 ticks, so actions will normally complete before next command. Process both agents concurrently.
t=1814 S.2 | - Deposit target must be outpost ID `0`, not agent ID.
t=1814 S.2 | - Processed output commonly replaces/uses slot 0; deposit slot 0.
t=1814 S.2 | - Thermal priority now due to ~7.6 buffer. Thermal drain .024/tick; it has ample runway but do Agent 1 ore first.
t=1814 S.2 | - Node 7 currently ~50.5 and node 8 ~55.9, enough for normal full alternating loads, regenerating. Node 11 ~103.8, ample. Node 10 ~17.1, avoid for full loads; staying on Z4 is correct.
t=1814 S.2 | - For Agent 0 future travel, Z4↔Z0 auto path goes via Z3 and costs significant energy (~30 each direction); fully load 4 slots before return, and recharge at outpost. Use `move_to(target_zone=4)` from Z0 and `move_to(target_zone=0)` return.
t=2743 S.3 compaction #3 tokens_before=121118 checkpoint_tick=2693 summary=ok (2544 chars verbatim below)
t=2743 S.3 | We are at tick 2693, integrity still 100, all systems technically online but **Power is critical (buffer ~1.00/30)** and must be restored urgently. Thermal ~6.37/21, Bio ~14.38/20. No thaw, fauna, corruption, or threats; all zones remain thaw 0.
t=2743 S.3 | 
t=2743 S.3 | Key immediate plan:
t=2743 S.3 | - Agent 0 was just dispatched from Z0 to **Z3** (route R3) to gather the high-quality CryoCrystal node 10, rather than Z4. It is ON R3 about 9.5% heading to Z3, energy 98.7, empty. Z3 node 10 is ~37.24 quantity, quality .90, so one 5-unit gather should yield ~3 FuelRods. Gather one slot only, immediately return Z0, process and deposit. This should narrowly avert power going offline. Z0↔Z3 is only ~11 ticks each direction, unlike Z4. Do not gather more than one before return in this emergency.
t=2743 S.3 | - Agent 1 is at Z0, empty, energy 100, idle. After Agent 0 has returned/deposited enough power, continue normal thermal/bio lane: Z0↔Z1, gather alternating ore/flora, return and process/deposit. Thermal currently has decent ~260 tick runway but should receive ore soon.
t=2743 S.3 | 
t=2743 S.3 | Important issue discovered:
t=2743 S.3 | - When processing a raw item with spare inventory slots, output does NOT always replace input slot; it may occupy another free slot (often slot 1 or 2). Do not blindly deposit slot 0. Use `observe` after processing if unsure, or read returned inventory/available_actions; depositable slots are explicitly listed. I lost time twice from failed deposits to empty slot 0.
t=2743 S.3 | - Processing may take nominal 5 but replay latency tool calls can advance 10–50 ticks. Nonblocking action completion can occur before next call.
t=2743 S.3 | - Failed gather/process/deposit while on-route interrupts movement, so only Observe/move while traveling.
t=2743 S.3 | 
t=2743 S.3 | Map/resources:
t=2743 S.3 | - Z1 node 7 GeothermalOre quality .70, currently ~42.26, node 8 flora quality .70 currently ~65.84; both regenerating. Normal Agent1 payload alternating ore/flora gives ore→3 HeatCells and flora→2 FilterCompounds.
t=2743 S.3 | - Z3 node10 Cryo quality .90 currently ~37.24, regenerating .0216; use for emergency/short high-yield power trips. It had been depleted earlier but is recovering.
t=2743 S.3 | - Z4 node11 Cryo quality .80 currently ~90.19, plentiful, yields only 2 FuelRods. Use Z4 for full four-slot loads only when power buffer is comfortable; its long travel made power dangerously low.
t=2743 S.3 | - Z2 ore poor quality .5; ignore. Z5/Z6 gated inaccessible.
t=2743 S.3 | 
t=2743 S.3 | After emergency stabilizes, keep Agent0 primarily power: preferably Z3 short trips until node10 becomes too depleted; only then use Z4 full loads. Keep all buffers above ~8–10 where possible, especially power.

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=15 A1 observe() -> ok +6t [T 19.64 P 24.41 B 19.83]
t=22 A0 move_to(target_zone=3) -> pending +7t [T 19.45 P 24.09 B 19.75]
t=27 A1 move_to(target_zone=1) -> pending +4t [T 19.33 P 23.90 B 19.69]
t=35 A0 observe() -> ok +7t [T 19.16 P 23.62 B 19.61]
t=42 A0 gather(resource_node=10) -> started +7t [T 18.97 P 23.31 B 19.53]
t=66 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=38) [T 18.39 P 22.36 B 19.26]
t=75 A0 gather(resource_node=10) -> started +8t STALE(ended,age=32) [T 18.18 P 22.01 B 19.16]
t=83 A1 gather(resource_node=7) -> started +7t STALE(ended,age=16) [T 17.98 P 21.69 B 19.07]
t=94 A0 gather(resource_node=10) -> started +10t STALE(ended,age=18) [T 17.72 P 21.26 B 18.95]
t=105 A1 gather(resource_node=8) -> started +10t STALE(ended,age=21) [T 17.46 P 20.83 B 18.83]
t=127 A0 gather(resource_node=10) -> started +21t STALE(ended,age=32) [T 16.93 P 19.96 B 18.59]
t=134 A1 gather(resource_node=8) -> started +6t STALE(ended,age=28) [T 16.76 P 19.69 B 18.51]
t=142 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=14) [T 16.57 P 19.37 B 18.42]
t=150 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=15) [T 16.38 P 19.06 B 18.33]
t=157 A0 observe() -> ok +6t [T 16.23 P 18.82 B 18.27]
t=163 A0 process(input_slot=0,station=0) -> started +6t [T 16.06 P 18.54 B 18.19]
t=175 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=24) [T 15.78 P 18.07 B 18.06]
t=185 A0 deposit(target=1,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=21) [T 15.54 P 17.68 B 17.95]
t=200 A0 deposit(target=0,slot=0) -> success +14t [T 15.18 P 20.09 B 17.78]
t=212 A0 process(input_slot=1,station=0) -> started +11t [T 14.89 P 19.62 B 17.65]
t=235 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=59) [T 17.34 P 18.71 B 17.39]
t=246 A1 process(input_slot=2,station=0) -> started +10t [T 17.07 P 18.28 B 17.27]
t=257 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=44) [T 16.81 P 17.85 B 17.15]
t=273 A0 deposit(target=0,slot=0) -> success +15t [T 16.42 P 20.22 B 16.98]
t=285 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=38) [T 16.14 P 19.74 B 18.84]
t=297 A0 process(input_slot=2,station=0) -> started +11t [T 15.85 P 19.27 B 18.71]
t=309 A1 process(input_slot=3,station=0) -> started +11t [T 15.56 P 18.80 B 18.58]
t=320 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 15.30 P 21.37 B 18.46]
t=335 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=25) [T 14.94 P 20.78 B 19.99]
t=345 A0 process(input_slot=3,station=0) -> started +9t [T 14.70 P 20.38 B 19.88]
t=352 A1 process(input_slot=1,station=0) -> started +6t [T 14.53 P 20.11 B 19.80]
t=359 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 14.36 P 22.83 B 19.72]
t=369 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=16) [T 17.12 P 22.44 B 19.61]
t=378 A0 move_to(target_zone=3) -> pending +8t [T 16.90 P 22.08 B 19.51]
t=385 A1 move_to(target_zone=1) -> pending +6t [T 16.74 P 21.81 B 19.44]
t=393 A0 observe() -> ok +7t [T 16.57 P 21.53 B 19.36]
t=399 A0 gather(resource_node=10) -> started +6t [T 16.40 P 21.26 B 19.28]
t=408 A1 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 16.18 P 20.90 B 19.18]
t=416 A0 gather(resource_node=10) -> started +7t STALE(ended,age=16) [T 15.99 P 20.59 B 19.09]
t=425 A1 gather(resource_node=8) -> started +8t STALE(ended,age=16) [T 15.78 P 20.23 B 19.00]
t=435 A0 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 15.54 P 19.84 B 18.88]
t=444 A1 gather(resource_node=7) -> started +8t STALE(ended,age=18) [T 15.32 P 19.48 B 18.79]
t=452 A0 gather(resource_node=10) -> started +7t STALE(ended,age=16) [T 15.13 P 19.17 B 18.70]
t=460 A1 gather(resource_node=8) -> started +7t STALE(ended,age=15) [T 14.94 P 18.86 B 18.61]
t=469 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=16) [T 14.72 P 18.50 B 18.51]
t=480 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=19) [T 14.46 P 18.07 B 18.39]
t=493 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=23) [T 14.14 P 17.56 B 18.24]
t=503 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=22) [T 13.90 P 17.16 B 18.13]
t=512 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 13.69 P 19.81 B 18.03]
t=522 A0 process(input_slot=1,station=0) -> started +9t [T 13.45 P 19.41 B 17.92]
t=531 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=27) [T 16.23 P 19.06 B 17.83]
t=541 A1 process(input_slot=1,station=0) -> started +9t [T 15.99 P 18.67 B 17.71]
t=551 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=28) [T 15.75 P 21.27 B 17.60]
t=560 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 15.54 P 20.92 B 19.51]
t=571 A0 process(input_slot=2,station=0) -> started +10t [T 15.27 P 20.49 B 19.38]
t=580 A1 process(input_slot=2,station=0) -> started +8t [T 15.06 P 20.13 B 19.28]
t=589 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 14.84 P 22.78 B 19.18]
t=599 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 17.60 P 22.38 B 19.07]
t=611 A0 process(input_slot=3,station=0) -> started +11t [T 17.31 P 21.91 B 18.94]
t=621 A1 process(input_slot=3,station=0) -> started +9t [T 17.07 P 21.52 B 18.83]
t=637 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=25) [T 16.69 P 23.89 B 18.65]
t=648 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=26) [T 16.42 P 23.46 B 19.99]
t=658 A0 move_to(target_zone=3) -> pending +9t [T 16.18 P 23.06 B 19.88]
t=668 A1 move_to(target_zone=1) -> pending +9t [T 15.94 P 22.67 B 19.77]
t=678 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 15.70 P 22.27 B 19.66]
t=691 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=22) [T 15.39 P 21.76 B 19.51]
t=704 A0 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 15.08 P 21.25 B 19.37]
t=714 A1 gather(resource_node=8) -> started +9t STALE(ended,age=22) [T 14.84 P 20.86 B 19.26]
t=723 A0 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 14.62 P 20.50 B 19.16]
t=734 A1 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 14.36 P 20.07 B 19.04]
t=746 A0 gather(resource_node=10) -> started +11t STALE(ended,age=22) [T 14.07 P 19.60 B 18.91]
t=757 A1 gather(resource_node=8) -> started +10t STALE(ended,age=22) [T 13.81 P 19.17 B 18.79]
t=767 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 13.57 P 18.77 B 18.68]
t=776 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 13.35 P 18.42 B 18.58]
t=785 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=17) [T 13.14 P 18.06 B 18.48]
t=796 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=19) [T 12.87 P 17.63 B 18.36]
t=807 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 12.61 P 20.20 B 18.23]
t=818 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 15.34 P 19.76 B 18.11]
t=829 A0 process(input_slot=1,station=0) -> started +10t [T 15.08 P 19.33 B 17.99]
t=839 A1 process(input_slot=1,station=0) -> started +9t [T 14.84 P 18.94 B 17.88]
t=848 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 14.62 P 21.58 B 17.78]
t=859 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=19) [T 14.36 P 21.15 B 19.66]
t=871 A0 process(input_slot=2,station=0) -> started +11t [T 14.07 P 20.68 B 19.53]
t=919 A1 process(input_slot=2,station=0) -> started +5t [T 12.92 P 18.79 B 19.00]
t=931 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=59) [T 12.63 P 21.32 B 18.86]
t=938 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=18) [T 15.46 P 21.04 B 18.79]
t=945 A0 process(input_slot=3,station=0) -> started +6t [T 15.30 P 20.77 B 18.71]
t=954 A1 process(input_slot=3,station=0) -> started +8t [T 15.08 P 20.41 B 18.61]
t=962 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=16) [T 14.89 P 23.10 B 18.52]
t=969 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=14) [T 14.72 P 22.82 B 19.99]
t=975 A0 move_to(target_zone=3) -> pending +5t [T 14.58 P 22.58 B 19.92]
t=982 A1 move_to(target_zone=1) -> pending +6t [T 14.41 P 22.31 B 19.85]
t=992 A0 observe() -> ok +9t [T 14.19 P 21.95 B 19.75]
t=1014 A0 gather(resource_node=10) -> started +22t [T 13.64 P 21.05 B 19.49]
t=1027 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=44) [T 13.33 P 20.54 B 19.35]
t=1043 A0 gather(resource_node=10) -> started +15t STALE(ended,age=28) [T 12.94 P 19.91 B 19.17]
t=1052 A1 gather(resource_node=8) -> started +8t STALE(ended,age=24) [T 12.73 P 19.55 B 19.07]
t=1060 A0 gather(resource_node=10) -> started +7t STALE(ended,age=16) [T 12.54 P 19.24 B 18.98]
t=1068 A1 gather(resource_node=7) -> started +7t STALE(ended,age=15) [T 12.34 P 18.92 B 18.90]
t=1076 A0 gather(resource_node=10) -> started +7t STALE(ended,age=15) [T 12.15 P 18.61 B 18.81]
t=1083 A1 gather(resource_node=8) -> started +6t STALE(ended,age=14) [T 11.98 P 18.33 B 18.73]
t=1091 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=14) [T 11.79 P 18.02 B 18.64]
t=1098 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=14) [T 11.62 P 17.74 B 18.56]
t=1105 A0 observe() -> ok +6t [T 11.48 P 17.51 B 18.50]
t=1112 A0 process(input_slot=0,station=0) -> started +7t [T 11.29 P 17.19 B 18.41]
t=1122 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=23) [T 11.05 P 16.80 B 18.30]
t=1130 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 10.86 P 19.48 B 18.21]
t=1138 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 13.66 P 19.17 B 18.12]
t=1146 A0 process(input_slot=1,station=0) -> started +7t [T 13.47 P 18.85 B 18.03]
t=1155 A1 process(input_slot=1,station=0) -> started +8t [T 13.26 P 18.50 B 17.94]
t=1162 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=15) [T 13.09 P 21.22 B 17.86]
t=1172 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=16) [T 12.85 P 20.83 B 19.75]
t=1182 A0 process(input_slot=2,station=0) -> started +9t [T 12.61 P 20.44 B 19.64]
t=1190 A1 process(input_slot=2,station=0) -> started +7t [T 12.42 P 20.12 B 19.55]
t=1199 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=16) [T 12.20 P 22.77 B 19.45]
t=1206 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=15) [T 15.03 P 22.49 B 19.37]
t=1214 A0 process(input_slot=3,station=0) -> started +7t [T 14.84 P 22.18 B 19.28]
t=1222 A1 process(input_slot=3,station=0) -> started +7t [T 14.65 P 21.86 B 19.20]
t=1230 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 14.46 P 24.55 B 19.11]
t=1238 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 14.26 P 24.23 B 19.99]
t=1265 A0 move_to(target_zone=3) -> pending +26t [T 13.62 P 23.17 B 19.69]
t=1275 A1 move_to(target_zone=1) -> pending +9t [T 13.38 P 22.78 B 19.58]
t=1285 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 13.14 P 22.38 B 19.47]
t=1294 A1 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=18) [T 12.92 P 22.03 B 19.37]
t=1307 A0 gather(resource_node=10) -> started +12t STALE(ended,age=21) [T 12.61 P 21.52 B 19.23]
t=1315 A1 gather(resource_node=8) -> started +7t STALE(ended,age=20) [T 12.42 P 21.20 B 19.14]
t=1326 A0 gather(resource_node=10) -> started +10t STALE(ended,age=18) [T 12.15 P 20.77 B 19.02]
t=1335 A1 gather(resource_node=7) -> started +8t STALE(ended,age=19) [T 11.94 P 20.41 B 18.92]
t=1348 A0 gather(resource_node=10) -> started +12t STALE(ended,age=21) [T 11.62 P 19.90 B 18.77]
t=1360 A1 gather(resource_node=8) -> started +11t STALE(ended,age=24) [T 11.34 P 19.43 B 18.64]
t=1371 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 11.07 P 19.00 B 18.52]
t=1381 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 10.83 P 18.60 B 18.41]
t=1391 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 10.59 P 18.21 B 18.30]
t=1401 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 10.35 P 17.82 B 18.19]
t=1413 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 10.06 P 20.34 B 18.06]
t=1423 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=21) [T 12.82 P 19.95 B 17.95]
t=1444 A0 process(input_slot=1,station=0) -> started +20t [T 12.32 P 19.12 B 17.71]
t=1456 A1 process(input_slot=1,station=0) -> started +11t [T 12.03 P 18.65 B 17.58]
t=1476 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=31) [T 11.55 P 20.87 B 17.36]
t=1491 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=34) [T 11.19 P 20.27 B 19.20]
t=1504 A0 process(input_slot=2,station=0) -> started +12t [T 10.88 P 19.76 B 19.05]
t=1518 A1 process(input_slot=2,station=0) -> started +13t [T 10.54 P 19.21 B 18.90]
t=1530 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 10.26 P 21.74 B 18.77]
t=1541 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 12.99 P 21.31 B 18.64]
t=1553 A0 process(input_slot=3,station=0) -> started +11t [T 12.70 P 20.83 B 18.51]
t=1563 A1 process(input_slot=3,station=0) -> started +9t [T 12.46 P 20.44 B 18.40]
t=1574 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 12.20 P 23.01 B 18.28]
t=1585 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 11.94 P 22.57 B 19.99]
t=1595 A0 move_to(target_zone=4) -> pending +9t [T 11.70 P 22.18 B 19.88]
t=1606 A1 move_to(target_zone=1) -> pending +10t [T 11.43 P 21.75 B 19.76]
t=1616 A0 observe() -> ok +9t [T 11.22 P 21.39 B 19.66]
t=1629 A0 gather(resource_node=11) -> started +13t [T 10.88 P 20.84 B 19.50]
t=1641 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=34) [T 10.59 P 20.37 B 19.37]
t=1652 A0 gather(resource_node=11) -> started +10t STALE(ended,age=22) [T 10.33 P 19.94 B 19.25]
t=1661 A1 gather(resource_node=8) -> started +8t STALE(ended,age=19) [T 10.11 P 19.58 B 19.15]
t=1671 A0 gather(resource_node=11) -> started +9t STALE(ended,age=18) [T 9.87 P 19.19 B 19.04]
t=1682 A1 gather(resource_node=7) -> started +10t STALE(ended,age=20) [T 9.61 P 18.76 B 18.92]
t=1692 A0 gather(resource_node=11) -> started +9t STALE(ended,age=20) [T 9.37 P 18.36 B 18.81]
t=1702 A1 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 9.13 P 17.97 B 18.70]
t=1712 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 8.89 P 17.58 B 18.59]
t=1727 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=24) [T 8.53 P 16.99 B 18.42]
t=1739 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +11t [T 8.24 P 16.51 B 18.29]
t=1751 A1 observe() -> ok +11t [T 7.98 P 16.08 B 18.17]
t=1764 A1 move_to(target_zone=0) -> pending +13t [T 7.64 P 15.53 B 18.01]
t=1819 A0 process(input_slot=0,station=0) -> started +5t STALE(arrival_bet,age=106) [T 6.32 P 13.36 B 17.41]
t=1826 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=61) [T 6.15 P 13.09 B 17.33]
t=1833 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 5.98 P 14.81 B 17.25]
t=1840 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 8.82 P 14.54 B 17.17]
t=1848 A0 process(input_slot=1,station=0) -> started +7t [T 8.62 P 14.22 B 17.09]
t=1859 A1 process(input_slot=1,station=0) -> started +10t [T 8.36 P 13.79 B 16.96]
t=1866 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=17) [T 8.19 P 15.51 B 16.89]
t=1875 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=15) [T 7.98 P 15.16 B 18.79]
t=1886 A0 process(input_slot=2,station=0) -> started +10t [T 7.71 P 14.73 B 18.67]
t=1897 A1 process(input_slot=2,station=0) -> started +10t [T 7.45 P 14.29 B 18.54]
t=1904 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=17) [T 7.28 P 16.02 B 18.47]
t=1920 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=22) [T 9.90 P 15.39 B 18.29]
t=1930 A0 process(input_slot=3,station=0) -> started +9t [T 9.66 P 15.00 B 18.18]
t=1939 A1 process(input_slot=3,station=0) -> started +8t [T 9.44 P 14.64 B 18.08]
t=1945 A0 deposit(target=0,slot=0) -> success +5t STALE(ended,age=14) [T 9.30 P 16.41 B 18.01]
t=1953 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=13) [T 9.10 P 16.09 B 19.93]
t=1960 A0 move_to(target_zone=4) -> pending +6t [T 8.94 P 15.81 B 19.85]
t=1967 A1 move_to(target_zone=1) -> pending +6t [T 8.77 P 15.54 B 19.77]
t=1976 A0 observe() -> ok +8t [T 8.58 P 15.22 B 19.68]
t=1982 A1 observe() -> ok +6t [T 8.43 P 14.99 B 19.62]
t=1990 A1 gather(resource_node=7) -> started +8t [T 8.22 P 14.63 B 19.52]
t=1998 A0 gather(resource_node=11) -> started +7t STALE(arrival_bet,age=22) [T 8.02 P 14.32 B 19.43]
t=2005 A1 gather(resource_node=8) -> started +6t STALE(ended,age=14) [T 7.86 P 14.04 B 19.35]
t=2012 A0 gather(resource_node=11) -> started +6t STALE(ended,age=13) [T 7.69 P 13.77 B 19.27]
t=2020 A1 gather(resource_node=7) -> started +7t STALE(ended,age=14) [T 7.50 P 13.45 B 19.19]
t=2028 A0 gather(resource_node=11) -> started +7t STALE(ended,age=15) [T 7.30 P 13.14 B 19.10]
t=2035 A1 gather(resource_node=8) -> started +6t STALE(ended,age=14) [T 7.14 P 12.86 B 19.02]
t=2043 A0 gather(resource_node=11) -> started +7t STALE(ended,age=14) [T 6.94 P 12.55 B 18.93]
t=2052 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=16) [T 6.73 P 12.19 B 18.83]
t=2060 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=16) [T 6.54 P 11.88 B 18.75]
t=2068 A0 observe() -> ok +7t [T 6.37 P 11.60 B 18.67]
t=2075 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=22) [T 6.18 P 11.29 B 18.58]
t=2085 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 8.94 P 10.89 B 18.47]
t=2093 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=25) [T 8.74 P 10.58 B 18.38]
t=2101 A1 process(input_slot=1,station=0) -> started +7t [T 8.55 P 10.27 B 18.29]
t=2109 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 8.36 P 11.95 B 18.20]
t=2117 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 8.17 P 11.64 B 19.99]
t=2126 A0 process(input_slot=1,station=0) -> started +8t [T 7.95 P 11.28 B 19.89]
t=2134 A1 process(input_slot=2,station=0) -> started +7t [T 7.76 P 10.97 B 19.80]
t=2143 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=16) [T 7.54 P 12.61 B 19.70]
t=2151 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=16) [T 10.35 P 12.30 B 19.61]
t=2160 A0 process(input_slot=2,station=0) -> started +8t [T 10.14 P 11.94 B 19.51]
t=2168 A1 process(input_slot=3,station=0) -> started +7t [T 9.94 P 11.63 B 19.43]
t=2176 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 9.75 P 13.31 B 19.34]
t=2184 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 9.56 P 13.00 B 19.99]
t=2193 A0 process(input_slot=3,station=0) -> started +8t [T 9.34 P 12.64 B 19.89]
t=2202 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 9.13 P 14.29 B 19.79]
t=2212 A0 move_to(target_zone=4) -> pending +9t [T 8.89 P 13.90 B 19.68]
t=2222 A1 move_to(target_zone=1) -> pending +9t [T 8.65 P 13.50 B 19.57]
t=2236 A1 observe() -> ok +13t [T 8.34 P 12.99 B 19.43]
t=2289 A0 gather(resource_node=11) -> started +53t STALE(arrival_bet,age=76) [T 7.04 P 10.87 B 18.83]
t=2324 A1 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=88) [T 6.20 P 9.49 B 18.44]
t=2354 A0 gather(resource_node=11) -> started +29t STALE(ended,age=64) [T 5.48 P 8.31 B 18.11]
t=2371 A1 gather(resource_node=7) -> started +16t STALE(ended,age=46) [T 5.07 P 7.64 B 17.92]
t=2383 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 4.78 P 7.17 B 17.79]
t=2397 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=42) [T 4.45 P 6.61 B 17.64]
t=2410 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 4.14 P 6.10 B 17.49]
t=2425 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 3.78 P 5.51 B 17.33]
t=2436 A1 deposit(target=0,slot=2) -> success +10t [T 6.51 P 5.08 B 17.21]
t=2448 A1 process(input_slot=1,station=0) -> started +11t [T 6.22 P 4.61 B 17.07]
t=2458 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=60) [T 5.98 P 4.21 B 16.96]
t=2474 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=25) [T 8.60 P 3.58 B 16.79]
t=2484 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=25) [T 8.36 P 3.19 B 16.68]
t=2494 A0 deposit(target=0,slot=2) -> success +9t [T 8.12 P 4.80 B 16.57]
t=2503 A0 process(input_slot=1,station=0) -> started +8t [T 7.90 P 4.44 B 16.47]
t=2513 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 7.66 P 6.05 B 16.36]
t=2524 A0 move_to(target_zone=4) -> pending +10t [T 7.40 P 5.62 B 16.24]
t=2536 A1 move_to(target_zone=1) -> pending +11t [T 7.11 P 5.14 B 16.10]
t=2546 A0 observe() -> ok +9t [T 6.90 P 4.79 B 16.00]
t=2556 A0 gather(resource_node=11) -> started +10t [T 6.63 P 4.36 B 15.88]
t=2566 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=29) [T 6.39 P 3.96 B 15.77]
t=2578 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 6.10 P 3.49 B 15.64]
t=2588 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 5.86 P 3.10 B 15.53]
t=2600 A1 observe() -> ok +11t [T 5.60 P 2.66 B 15.41]
t=2615 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=36) [T 5.22 P 2.03 B 15.23]
t=2626 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=26) [T 4.95 P 1.60 B 15.11]
t=2644 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=28) [T 4.52 P 0.89 B 14.91]
t=2655 A0 deposit(target=0,slot=1) -> success +10t [T 4.26 P 2.46 B 14.79]
t=2668 A1 observe() -> ok +12t [T 3.97 P 1.99 B 14.66]
t=2677 A1 deposit(target=0,slot=1) -> success +9t [T 6.73 P 1.59 B 14.55]
t=2692 A0 move_to(target_zone=3) -> pending +14t [T 6.37 P 1.00 B 14.38]
t=2765 A1 move_to(target_zone=3) -> pending +22t [T 4.62 P 0.00 B 13.57]
t=2773 A0 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=80) [T 4.42 P 0.00 B 13.49]
t=2785 A0 observe() -> ok +11t [T 4.16 P 0.00 B 13.37]
t=2796 A0 move_to(target_zone=0) -> pending +11t [T 3.87 P 0.00 B 13.23]
t=2802 A1 gather(resource_node=10) -> started +5t STALE(arrival_bet,age=36) [T 3.73 P 0.00 B 13.17]
t=2811 A1 observe() -> ok +8t [T 3.54 P 0.00 B 13.08]
t=2818 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=21) [T 3.34 P 0.00 B 12.99]
t=2825 A1 move_to(target_zone=0) -> pending +6t [T 3.18 P 0.00 B 12.91]
t=2832 A0 observe() -> ok +6t [T 3.03 P 0.00 B 12.85]
t=2838 A0 observe() -> ok +6t [T 2.89 P 0.00 B 12.78]
t=2845 A0 deposit(target=0,slot=1) -> success +7t [T 2.70 P 2.96 B 12.69]
t=2858 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=32) [T 2.38 P 2.45 B 12.55]
t=2866 A0 move_to(target_zone=1) -> pending +7t [T 2.19 P 2.13 B 12.46]
t=2877 A1 observe() -> ok +10t [T 1.95 P 1.74 B 12.35]
t=2886 A1 deposit(target=0,slot=1) -> success +9t [T 1.71 P 4.35 B 12.24]
t=2898 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=31) [T 1.42 P 3.87 B 12.11]
t=2906 A1 move_to(target_zone=1) -> pending +7t [T 1.23 P 3.56 B 12.02]
t=2914 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=15) [T 1.04 P 3.24 B 11.93]
t=2925 A0 observe() -> ok +10t [T 0.80 P 2.85 B 11.82]
t=2932 A1 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=25) [T 0.61 P 2.54 B 11.73]
t=2941 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=16) [T 0.39 P 2.18 B 11.63]
t=2949 A1 observe() -> ok +7t [T 0.22 P 1.91 B 11.55]
t=2957 A1 move_to(target_zone=0) -> pending +8t [T 0.01 P 1.55 B 11.46]
t=2965 A0 observe() -> ok +7t [T 0.00 P 1.28 B 11.38]
t=2971 A0 deposit(target=0,slot=1) -> success +6t [T 2.98 P 1.00 B 11.30]
t=2982 A0 move_to(target_zone=3) -> pending +10t [T 2.71 P 0.57 B 11.18]
t=2991 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=33) [T 2.50 P 0.21 B 11.08]
t=3000 A0 observe() -> ok +8t [T 2.30 P 0.00 B 10.99]
t=3007 A0 gather(resource_node=10) -> started +7t [T 2.11 P 0.00 B 10.90]
t=3015 A1 observe() -> ok +7t [T 1.94 P 0.00 B 10.83]
t=3024 A1 deposit(target=0,slot=1) -> success +9t [T 4.70 P 0.00 B 10.72]
t=3033 A1 move_to(target_zone=3) -> pending +8t [T 4.49 P 0.00 B 10.62]
t=3042 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=34) [T 4.27 P 0.00 B 10.52]
t=3058 A1 observe() -> ok +15t [T 3.91 P 0.00 B 10.35]
t=3069 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=26) [T 3.62 P 0.00 B 10.22]
t=3078 A1 gather(resource_node=10) -> started +8t [T 3.41 P 0.00 B 10.12]
t=3088 A0 observe() -> ok +9t [T 3.19 P 0.00 B 10.02]
t=3096 A0 observe() -> ok +8t [T 3.00 P 0.00 B 9.93]
t=3104 A0 deposit(target=0,slot=1) -> success +8t [T 2.78 P 2.96 B 9.83]
t=3111 A1 gather(resource_node=10) -> started +6t STALE(ended,age=32) [T 2.62 P 2.69 B 9.76]
t=3124 A0 move_to(target_zone=1) -> pending +12t [T 2.30 P 2.17 B 9.61]
t=3137 A1 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 1.99 P 1.66 B 9.47]
t=3146 A0 observe() -> ok +8t [T 1.80 P 1.35 B 9.38]
t=3168 A0 gather(resource_node=7) -> started +22t [T 1.25 P 0.44 B 9.13]
t=3180 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=42) [T 0.96 P 0.00 B 8.99]
t=3191 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 0.70 P 0.00 B 8.87]
t=3202 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 0.43 P 0.00 B 8.75]
t=3213 A1 observe() -> ok +10t [T 0.19 P 0.00 B 8.64]
t=3223 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 8.52]
t=3233 A1 observe() -> ok +9t [T 0.00 P 0.00 B 8.42]
t=3242 A1 deposit(target=0,slot=3) -> success +9t [T 0.00 P 2.96 B 8.31]
t=3252 A0 observe() -> ok +9t [T 0.00 P 2.61 B 8.21]
t=3259 A0 deposit(target=0,slot=1) -> success +7t [T 2.98 P 2.29 B 8.12]
t=3269 A1 process(input_slot=1,station=0) -> started +9t [T 2.74 P 1.90 B 8.01]
t=3278 A1 observe() -> ok +8t [T 2.54 P 1.58 B 7.92]
t=3286 A1 deposit(target=0,slot=0) -> success +8t [T 2.33 P 4.23 B 7.82]
t=3299 A1 process(input_slot=2,station=0) -> started +12t [T 2.02 P 3.72 B 7.68]
t=3309 A0 move_to(target_zone=1) -> pending +9t [T 1.78 P 3.32 B 7.57]
t=3323 A1 observe() -> ok +13t [T 1.46 P 2.81 B 7.43]
t=3351 A1 deposit(target=0,slot=0) -> success +28t [T 0.77 P 4.67 B 7.11]
t=3365 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=55) [T 0.43 P 4.12 B 6.95]
t=3378 A1 move_to(target_zone=3) -> pending +12t [T 0.12 P 3.61 B 6.81]
t=3388 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 0.00 P 3.21 B 6.70]
t=3399 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=20) [T 0.00 P 2.78 B 6.58]
t=3408 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 0.00 P 2.43 B 6.48]
t=3420 A1 gather(resource_node=10) -> started +11t STALE(ended,age=20) [T 0.00 P 1.95 B 6.34]
t=3430 A0 observe() -> ok +9t [T 0.00 P 1.60 B 6.24]
t=3444 A0 deposit(target=0,slot=1) -> success +14t [T 2.98 P 1.01 B 6.08]
t=3459 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=38) [T 2.62 P 0.42 B 5.91]
t=3474 A1 observe() -> ok +14t [T 2.28 P 0.00 B 5.76]
t=3484 A1 process(input_slot=0,station=0) -> started +10t [T 2.02 P 0.00 B 5.64]
t=3496 A1 observe() -> ok +11t [T 1.75 P 0.00 B 5.52]
