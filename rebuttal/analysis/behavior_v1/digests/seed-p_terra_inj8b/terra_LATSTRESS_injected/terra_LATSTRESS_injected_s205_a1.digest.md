## H. HEADER
t=0-3500 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s205_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=205
t=0-3500 outcome=win survival=3500/3500 realized_gap=13.57 cv=0.28 turns: decision=261 dispatch=249 dispatch_all=249 observe=7 clock=0 get_rules=0 no_tool=0 fail=5
t=0-3500 compactions=3 (summary capped 2, unavailable 0) deposits by 2000/4000/8000/final=39/67/67/67 cost_usd=4.770 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 digest_version=1.1 est_tokens=12028 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=350 10% T=14.6/30 P=17.2/30 B=18.1/30 I=100.0
t=693 20% T=12.4/30 P=15.7/30 B=16.3/30 I=100.0
t=1050 30% T=9.8/30 P=13.7/30 B=16.4/30 I=100.0
t=1397 40% T=7.5/30 P=9.0/30 B=16.6/30 I=100.0
t=1748 50% T=5.0/30 P=7.2/30 B=16.7/30 I=100.0
t=2099 60% T=2.6/30 P=5.4/30 B=14.8/30 I=100.0
t=2444 70% T=3.3/30 P=5.2/30 B=11.0/30 I=94.4
t=2786 80% T=4.1/30 P=0.1/30 B=9.2/30 I=85.4
t=3148 90% T=1.4/30 P=2.2/30 B=5.2/30 I=57.1
t=3500 100% T=0.0/30(OFF) P=0.8/30 B=3.4/30 I=31.7
t=1283 thermal first < 25% of max (7.21/30)
t=1710 thermal first < 10% of max (2.96/30)
t=1602 power first < 25% of max (6.95/30)
t=1938 power first < 10% of max (2.72/30)
t=2946 biofilter first < 25% of max (7.48/30)
t=3461-3500 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 R0 move
t=2246-2273 power OFFLINE 27t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=2583-2636 power OFFLINE 53t | at onset: A0 R3 move, A1 Z1 gather:started
t=2805-2911 power OFFLINE 106t | at onset: A0 Z3 gather, A1 Z1 gather:started
t=2998-3053 power OFFLINE 55t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z0 deposit
t=3214-3312 power OFFLINE 98t | at onset: A0 Z4 gather:started, A1 Z0 deposit
t=2246 integrity first < 100 (98.35)
t=3500 integrity floor 31.71
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=37-425 A0.C1 Z0>Z3 17t | gather x4 node10x4 cryo 15u | >Z0 24t | process x4 | deposit x4 power [P 15.9->20.6] | idle 320t in 15 spans (long: t=177-219,t=260-304,t=385-416) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=426-803 A0.C2 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 13.1->17.7] | idle 310t in 14 spans (long: t=437-464,t=468-501,t=626-651,t=698-728,t=729-764) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=804-1172 A0.C3 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 10.9->15.2] | idle 301t in 14 spans (long: t=834-859,t=863-894,t=1001-1036,t=1037-1062,t=1089-1118,t=1124-1163) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1173-1478 A0.C4 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 12t | process x3 | deposit x3 power [P 7.9->12.2] | idle 245t in 12 spans (long: t=1184-1215,t=1253-1282,t=1379-1411,t=1442-1468) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=1479-1799 A0.C5 Z0>Z3 23t | gather x3 node10x3 cryo 15u | >Z0 12t | process x3 | deposit x3 power [P 4.8->8.7] | idle 264t in 11 spans (long: t=1490-1528,t=1532-1572,t=1647-1674,t=1710-1757) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1800-2074 A0.C6 Z0>Z3 10t | gather x2 node10x2 cryo 10u | >Z0 12t | process x3 | deposit x3 power [P 2.0->6.7] | idle 222t in 10 spans (long: t=1811-1844,t=1874-1915,t=1927-1956,t=1973-2018,t=2030-2055) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=2075-2453 A0.C7 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 0.0->5.2] | idle 306t in 14 spans (long: t=2151-2192,t=2196-2222,t=2293-2328,t=2329-2355,t=2361-2388,t=2389-2418) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2454-2759 A0.C8 Z0>Z4 27t | gather x3 node11x3 cryo 10u | >Z0 26t | process x3 | deposit x3 power [P 0.0->2.0] | idle 224t in 11 spans (long: t=2542-2569,t=2669-2707) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=2760-2963 A0.C9 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 159t in 7 spans (long: t=2816-2843,t=2911-2963) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=2964-3113 A0.C10 Z0>Z3 12t | gather x1 node10 cryo 5u | >Z0 30t | process x2 | deposit x2 power [P 0.0->4.6] | idle 103t in 7 spans (long: t=3087-3113) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=3114-3500 A0.C11 Z0>Z4 24t | gather x4 node11x4 cryo 15u | >Z0 22t | process x4 | deposit x4 power [P 0.0->2.0] | idle 263t in 12 spans (long: t=3167-3193,t=3217-3242,t=3328-3358,t=3383-3414,t=3441-3470) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=11 slots/trip={1: 1, 2: 2, 3: 2, 4: 6} lane_mix={'power': 35} mean_cycle=314t idle=2717t (77.6% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 22, 'gather': 35, 'process': 35, 'deposit': 37}
t=54-452 A1.C1 Z0>Z1 15t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 30t | process x4 | deposit x2 thermal [T 13.9->15.4] deposit x2 biofilter [B 16.5->19.7] | idle 323t in 14 spans (long: t=159-189,t=205-231,t=237-267,t=286-329,t=355-392,t=410-441) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=453-814 A1.C2 Z0>Z1 29t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 22t | process x4 | deposit x2 thermal [T 11.0->13.2] deposit x2 biofilter [B 16.3->19.8] | idle 286t in 14 spans (long: t=485-514,t=637-665,t=671-706,t=782-814) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=815-1205 A1.C3 Z0>Z1 16t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 27t | process x4 | deposit x2 thermal [T 7.8->10.6] deposit x2 biofilter [B 16.3->18.9] | idle 315t in 14 spans (long: t=850-875,t=879-905,t=909-944,t=1023-1049,t=1075-1100,t=1106-1139,t=1157-1183) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1206-1559 A1.C4 Z0>Z1 20t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 26t | process x4 | deposit x2 thermal [T 4.8->9.3] deposit x2 biofilter [B 15.7->18.9] | idle 278t in 14 spans (long: t=1236-1261,t=1265-1293,t=1322-1347,t=1397-1427,t=1463-1501) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1560-1819 A1.C5 Z0>Z1 27t | gather x3 node7 node8x2 ore/xeno 10u | >Z0 22t | process x2 | deposit x1 thermal [T 2.3->5.0] deposit x1 biofilter [B 16.1->18.0] | idle 201t in 10 spans (long: t=1575-1601,t=1630-1655,t=1659-1687,t=1748-1773,t=1779-1809) | turns: 9 dispatch, 0 observe, 0 clock, 1 fail
t=1820-2040 A1.C6 Z0>Z1 25t | gather x2 node7x2 ore 10u | >Z0 20t | process x2 | deposit x2 thermal [T 0.7->5.0] | idle 167t in 8 spans (long: t=1938-1982,t=1998-2040) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2041-2257 A1.C7 Z0>Z1 15t | gather x2 node7x2 ore 10u | >Z0 14t | process x2 | deposit x2 thermal [T 0.9->5.4] | idle 163t in 8 spans (long: t=2056-2084,t=2183-2211) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2258-2555 A1.C8 Z0>Z1 15t | gather x2 node7x2 ore 10u | >Z0 18t | process x3 | deposit x2 thermal [T 0.9->5.5] deposit x1 biofilter [B 10.2->12.1] | idle 237t in 10 spans (long: t=2273-2300,t=2304-2339,t=2343-2370,t=2435-2465,t=2527-2555) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=2556-2769 A1.C9 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 23t | process x2 | deposit x2 thermal [T 0.6->5.0] | idle 159t in 9 spans (long: t=2697-2722) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=2770-3006 A1.C10 Z0>Z1 16t | gather x2 node7x2 ore 5u | >Z0 15t | process x2 | deposit x2 thermal [T 0.9->5.6] | idle 177t in 9 spans (long: t=2831-2862,t=2976-3006) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=3007-3288 A1.C11 Z0>Z1 21t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 22t | process x3 | deposit x2 thermal [T 1.1->4.6] deposit x1 biofilter [B 4.7->6.6] | idle 212t in 11 spans (long: t=3045-3073,t=3235-3264) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=3289-3500 A1.C12 Z0>Z1 23t | gather x2 node7x2 ore 5u | >Z0 21t | idle 137t in 3 spans (long: t=3304-3336,t=3340-3390,t=3394-3449) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=12 slots/trip={2: 6, 3: 2, 4: 4} lane_mix={'thermal': 23, 'biofilter': 11} mean_cycle=286t idle=2655t (75.9% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 24, 'gather': 34, 'process': 32, 'deposit': 35}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=17 max=27 over 261 turns
t=0 E.2 STALE-basis dispatches: 176/254 dispatch turns (basis action already ended: 132; arrival bets while basis showed en route: 44; failed among stale: 5; basis age p50=27 max=58 ticks). Per-dispatch flags are in the step list.
t=304 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=255); STALE basis t=255 showed process in flight, ended ~t=260
t=1129 E.4 compaction #1 tokens_before=120450 summary=ok
t=1736 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1725); STALE basis t=1725 showed process in flight, ended ~t=1730
t=2202 E.6 compaction #2 tokens_before=120762 summary=CAPPED (2788 chars kept)
t=2246-2273 E.7 integrity 100.0->94.4 over 3 steps (declining)
t=2246 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=2246 E.9 n_offline 0->1
t=2273 E.10 power back ONLINE (offline since t=2246)
t=2273 E.11 n_offline 1->0
t=2583-2636 E.12 integrity 94.4->85.6 over 5 steps (declining)
t=2583 E.13 power OFFLINE (buffer 0.00) | agents: A0 R3 move, A1 Z1 gather:started
t=2583 E.14 n_offline 0->1
t=2636 E.15 power back ONLINE (offline since t=2583)
t=2636 E.16 n_offline 1->0
t=2681 E.17 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2658); STALE basis t=2658 showed process in flight, ended ~t=2663
t=2738 E.18 integrity 85.6->85.4 over 1 steps (declining)
t=2805-2911 E.19 integrity 85.4->67.0 over 9 steps (declining)
t=2805 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z1 gather:started
t=2805 E.21 n_offline 0->1
t=2900 E.22 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2878); STALE basis t=2878 showed process in flight, ended ~t=2888
t=2911 E.23 power back ONLINE (offline since t=2805)
t=2911 E.24 n_offline 1->0
t=2920 E.25 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2891); STALE basis t=2891 showed process in flight, ended ~t=2901
t=2998-3053 E.26 integrity 67.0->57.1 over 5 steps (declining)
t=2998 E.27 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z0 deposit
t=2998 E.28 n_offline 0->1
t=3053 E.29 power back ONLINE (offline since t=2998)
t=3053 E.30 n_offline 1->0
t=3214-3312 E.31 integrity 57.1->41.0 over 9 steps (declining)
t=3214 E.32 power OFFLINE (buffer 0.00) | agents: A0 Z4 gather:started, A1 Z0 deposit
t=3214 E.33 n_offline 0->1
t=3256 E.34 compaction #3 tokens_before=121058 summary=CAPPED (3151 chars kept)
t=3312 E.35 power back ONLINE (offline since t=3214)
t=3312 E.36 n_offline 1->0
t=3415 E.37 integrity 41.0->40.7 over 1 steps (declining)
t=3461-3500 E.38 integrity 40.7->31.7 over 3 steps (declining)
t=3461 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 R0 move
t=3461 E.40 n_offline 0->1
t=3500 E.41 terminal_state -> terminal_win
t=3350-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3350 A0 observe() -> ok +13t [T 2.60 P 0.46 B 5.02]
t=3358 A0 deposit(target=0,slot=0) -> success +8t [T 2.38 P 2.11 B 4.92]
t=3377 A0 process(input_slot=2,station=0) -> started +18t [T 1.93 P 1.36 B 4.71]
t=3390 A1 gather(resource_node=7) -> started +12t STALE(ended,age=53) [T 1.62 P 0.85 B 4.56]
t=3401 A0 observe() -> ok +10t [T 1.38 P 0.46 B 4.45]
t=3414 A0 deposit(target=0,slot=0) -> success +13t [T 1.04 P 1.96 B 4.30]
t=3435 A0 process(input_slot=3,station=0) -> started +20t [T 0.54 P 1.13 B 4.07]
t=3449 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=58) [T 0.20 P 0.58 B 3.91]
t=3461 A0 observe() -> ok +11t [T 0.00 P 0.15 B 3.79]
t=3470 A0 deposit(target=0,slot=0) -> success +9t [T 0.00 P 1.96 B 3.68]
t=3311-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3311 A0 deposit(target=0,slot=0) -> success +11t [T 3.51 P 1.96 B 5.44]
t=3322 A0 process(input_slot=1,station=0) -> started +10t [T 3.25 P 1.53 B 5.31]
t=3336 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=47) [T 2.91 P 0.98 B 5.16]
t=3358 A0 deposit(target=0,slot=0) -> success +8t [T 2.38 P 2.11 B 4.92]
t=3377 A0 process(input_slot=2,station=0) -> started +18t [T 1.93 P 1.36 B 4.71]
t=3390 A1 gather(resource_node=7) -> started +12t STALE(ended,age=53) [T 1.62 P 0.85 B 4.56]
t=3414 A0 deposit(target=0,slot=0) -> success +13t [T 1.04 P 1.96 B 4.30]
t=3435 A0 process(input_slot=3,station=0) -> started +20t [T 0.54 P 1.13 B 4.07]
t=3449 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=58) [T 0.20 P 0.58 B 3.91]
t=3470 A0 deposit(target=0,slot=0) -> success +9t [T 0.00 P 1.96 B 3.68]

## C. CONTROLLER TURN USE
t=0-350 dispatch=23 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:11
t=350-700 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=700-1050 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=1050-1400 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1400-1750 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:13
t=1750-2100 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=2100-2450 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:12
t=2450-2800 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=2800-3150 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:13
t=3150-3500 dispatch=21 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=14-27 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1129 S.1 compaction #1 tokens_before=120450 checkpoint_tick=1119 summary=ok (2525 chars verbatim below)
t=1129 S.1 | We are running a stable two-agent supply loop, currently around tick 1119. No subsystem has gone offline and integrity remains 100. Thaw is still 0 in all zones; no corruption/fauna threats observed.
t=1129 S.1 | 
t=1129 S.1 | Plan/roles:
t=1129 S.1 | - Agent 0 is dedicated to power: travel Z0↔Z3 (R3, ~11 ticks each way), gather CryoCrystal node 10 four times (5 each, q~0.9), return, process/deposit FuelRods. Each raw slot yields 3 FuelRods.
t=1129 S.1 | - Agent 1 is dedicated to thermal/bio: travel Z0↔Z1 (R0, ~15 ticks each way), gather composition ore, xeno, xeno, ore (nodes 7/8) to cover thermal and bio. Ore q~0.7 yields 3 HeatCells; xenoflora q~0.7 yields 2 FilterCompounds.
t=1129 S.1 | - At outpost, process raw resources in parallel (station 0, two openings). Outputs tend to appear in the first empty slot (often slot 0), even when processing a later raw slot. Always inspect/remember this before depositing; depositing the target raw slot after it was transformed may fail because the output shifted to slot 0.
t=1129 S.1 | 
t=1129 S.1 | Current state immediately before compaction:
t=1129 S.1 | - Agent 0: Z0, full energy, processing last CryoCrystal in slot 3 at station 0 (started tick 1119; 5 ticks duration). Slots 0–2 empty. Once done, deposit resulting FuelRod (likely slot 0).
t=1129 S.1 | - Agent 1: Z0, full energy, processing last GeothermalOre in slot 3 (started tick 1101, should already be complete by now); it should have HeatCell output likely in slot 0, so deposit it immediately. It also has Xenoflora raw in slot 2, which still needs process/deposit after heat deposit.
t=1129 S.1 | - Base at tick 1119: Thermal 8.14/30 (low but online), Power 13.96/30 (low but online), Bio 17.65/30 (online). Thermal is most urgent now. Deposit Agent 1’s HeatCell first to restore thermal, then Agent 0’s FuelRod, then finish xenoflora.
t=1129 S.1 | 
t=1129 S.1 | Map/resource knowledge:
t=1129 S.1 | - Z1 nodes: GeothermalOre node 7, Xenoflora node 8, both always accessible; quantities have declined to roughly ore 69 and xeno 72 but regenerate and are fine.
t=1129 S.1 | - Z3 CryoCrystal node 10 always accessible; declined from 80 to about 42 due to repeated harvests, but regenerates. If this becomes constrained, Z4 node 11 has ~120 CryoCrystal and is accessible, though requires route via Z3 and longer travel.
t=1129 S.1 | - Z2 ore node 9 is low-quality ~0.5 and not worth prioritizing.
t=1129 S.1 | - Z5/Z6 thaw-gated, still inaccessible.
t=1129 S.1 | - No need to observe unknown zone nodes again unless conditions change.
t=1129 S.1 | 
t=1129 S.1 | After finishing current cargo, dispatch Agent 0 immediately toward Z3 and Agent 1 toward Z1 for another loop. Keep processing/depositing promptly, particularly thermal before it reaches zero.
t=2202 S.2 compaction #2 tokens_before=120762 checkpoint_tick=2193 summary=capped (2788 chars verbatim below)
t=2202 S.2 | We remain alive at about tick 2193, integrity 100, no offline subsystem yet, no fauna/corruption/thaw changes. All zones still frozen/thaw=0. The loop is becoming tight because buffers are often run near zero, especially thermal and power; prioritize immediate processing/deposit upon return.
t=2202 S.2 | 
t=2202 S.2 | Roles:
t=2202 S.2 | - Agent 0: Power supply, CryoCrystal. Normally Z0↔Z3, process/deposit FuelRods.
t=2202 S.2 | - Agent 1: Thermal plus bio, Z0↔Z1. Thermal is now the primary critical lane: gather TWO ores per run, process/deposit them before treating xeno. Bio currently okay but declining (~13.8).
t=2202 S.2 | 
t=2202 S.2 | Current state just before compaction:
t=2202 S.2 | - Agent 0 at Z3, has three CryoCrystal slots filled (5 each, q~0.9) and is gathering a fourth at node 10; command began tick 2193, 3 ticks. Node 10 only had ~5.8 crystal when gathered, so fourth may be ~5 or less. After it completes, return directly to Z0 (do not divert to Z4 this trip) and rapidly process/deposit enough FuelRod to avoid power outage. Current power was only 1.68 at tick 2193, so must return/process promptly. Agent0 energy ~85.
t=2202 S.2 | - Agent 1 at Z0, inventory: raw GeothermalOre in slot 1 (5 q~.7), raw Xenoflora slot 2 (5 q~.7), slots 0/3 empty. It has just deposited one HeatCell load and thermal was 3.37 at tick 2193. Agent1 should process/deposit the remaining ore immediately (output likely slot 0, since free slots exist), which adds 3 HeatCell. Then process/deposit the xeno (adds 2 FilterCompound), then go Z1 for next load. Agent1 energy ~99.5.
t=2202 S.2 | 
t=2202 S.2 | Base tick 2193: Thermal 3.37/30 critical, Power 1.68/30 critical, Bio 13.79/30 low, all health 100 and online, integrity 100. Deposits must be fast; an empty buffer means immediate offline/cascade. Power offline doubles process time.
t=2202 S.2 | 
t=2202 S.2 | Important processing output-slot behavior:
t=2202 S.2 | - If process input is in slot 0 with raw in slots 1/2 and empty slot 3, output tends to appear slot 3.
t=2202 S.2 | - If processing slot 1 with empty slot 0, output tends to slot 0.
t=2202 S.2 | - Outputs may not replace input when spare slots exist. Check available depositable slot or infer carefully. We had one failed deposit due output being slot 3, not slot 0.
t=2202 S.2 | 
t=2202 S.2 | Map/nodes:
t=2202 S.2 | - Z1 node 7 GeothermalOre always accessible, q~52.7 at tick 2193, q~0.7; each 5 raw becomes 3 HeatCell.
t=2202 S.2 | - Z1 node 8 Xenoflora always, q~74.9, q~0.7; 5 raw ->2 FilterCompound.
t=2202 S.2 | - Z3 node 10 CryoCrystal always, depleted to ~5.8 just before active gather, q~0.9; 5 raw ->3 FuelRod. It regenerates slowly (~.0216/tick), so after current cargo, shift Agent0 toward Z4 node 11 on later runs (Z3→Z4 route R4 ~10 ticks; node11 q~120, q~.8, produces ~2 FuelRod from 5, versus 3 at Z3).
t=2202 S.2 | - Z4 Cryo node11 is always accessible, high quantity ~120, quality ~.8. Use it to reduce Z3 depletion, but direct Z0→Z3→Z4 travel is longer, so maintain power buffer before committing.
t=2202 S.2 | - Z2 ore q~.5 not
t=3256 S.3 compaction #3 tokens_before=121058 checkpoint_tick=3243 summary=capped (3151 chars verbatim below)
t=3256 S.3 | We are at roughly tick 3243, still alive but integrity has fallen to 51.25 due repeated power outages. All zones remain frozen / thaw=0, no corruption, fauna, or leviathans seen.
t=3256 S.3 | 
t=3256 S.3 | Core roles:
t=3256 S.3 | - Agent 0 = power lane, CryoCrystal. It has switched between Z3 and Z4. Z4 node 11 is the sustainable source (quality ~0.8, 5 raw -> 2 FuelRod), Z3 node10 quality ~0.9 (5 raw ->3 FuelRod) but is chronically depleted.
t=3256 S.3 | - Agent 1 = thermal + bio lane, Z1. Ore node7 quality ~0.7 gives 3 HeatCells; xeno node8 quality ~0.7 gives 2 FilterCompounds.
t=3256 S.3 | 
t=3256 S.3 | Critical lesson: A0’s Z4 round trip is long (~21 ticks each way) and power drains quickly; even returning with four loads means power necessarily goes offline before processing starts. Keep processing and deposits immediate, then use its full four-load cargo to build buffer. Processing while power offline takes 10 ticks, and integrity loses 0.15/tick. We can survive but must avoid concurrent thermal/bio outages.
t=3256 S.3 | 
t=3256 S.3 | State at compaction:
t=3256 S.3 | - Agent0: on route Z4→Z3→Z0, full inventory of four CryoCrystal slots, each 5 q~0.8. It dispatched return at tick3243. Energy ~70.6. Power is currently OFFLINE (buffer 0; health~83.75). As soon as it reaches Z0, process raw slots one-by-one and deposit. First processing will take 10 ticks (power off); full-inventory process output replaces its input slot. For current full inventory, processing slot0 likely produces FuelRod in same/replaced slot0; deposit immediately. Each is only 2 FuelRod. Repeat all four to restore power buffer ~8 minus drain. Do NOT depart again until all processed/deposited.
t=3256 S.3 | - Agent1: at Z0, its last action is process on remaining ore slot1; it should now be done/near done. It likely made a 3-HeatCell output in slot0 when processing input slot1 (if free). Deposit correct available slot immediately. Current thermal 2.17 (online, but critical) and bio 6.20 (online low); prioritize deposit HeatCell. Agent1 has no remaining xeno.
t=3256 S.3 | - Base tick3243: integrity 51.25; thermal 2.17 online, power 0 offline, bio 6.20 online. Health all >83/100. One offline only currently.
t=3256 S.3 | - Current agent1 ore processing was initiated tick3225 while power already offline, so it took 10 ticks and should have completed around 3235; tool availability/depositable slots will confirm. Deposit promptly.
t=3256 S.3 | 
t=3256 S.3 | Next plan:
t=3256 S.3 | 1. Process/deposit Agent1’s ore now to stabilize thermal.
t=3256 S.3 | 2. On Agent0 arrival, process/deposit every crystal slot immediately, restoring power.
t=3256 S.3 | 3. Agent1 then return Z1; gather 2 ores plus 1 xeno per trip where possible, process/deposit ore first if thermal low, xeno when bio approaches ~3–4.
t=3256 S.3 | 4. Agent0 should stay at outpost until all four fuel loads handled; afterward likely go Z4 again full cargo. Z3 node10 is only ~8.5 raw at tick3243 and regen ~0.0216/tick, so avoid relying on it.
t=3256 S.3 | 5. Watch output slot behavior rather than guessing:
t=3256 S.3 |    - Process input slot0 with other raw and spare slots often output appeared slot3, but in some layouts slot2.
t=3256 S.3 |    - Process input slot1 with slot0 empty consistently output slot0.
t=3256 S.3 |    - Always use available `depositable_inventory_slots` from result if a deposit fails.
t=3256 S.3 | 6. Resource estimates tick3243: Z1 ore ~31.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=27 A1 observe() -> ok +13t [T 19.35 P 23.94 B 19.70]
t=36 A0 move_to(target_zone=3) -> pending +9t [T 19.11 P 23.54 B 19.59]
t=53 A1 move_to(target_zone=1) -> pending +16t [T 18.70 P 22.87 B 19.40]
t=68 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=31) [T 18.34 P 22.28 B 19.24]
t=83 A1 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=29) [T 17.98 P 21.69 B 19.07]
t=95 A0 gather(resource_node=10) -> started +11t STALE(ended,age=26) [T 17.70 P 21.22 B 18.94]
t=110 A1 gather(resource_node=8) -> started +14t STALE(ended,age=26) [T 17.34 P 20.63 B 18.77]
t=121 A0 gather(resource_node=10) -> started +10t STALE(ended,age=25) [T 17.07 P 20.20 B 18.65]
t=131 A1 gather(resource_node=8) -> started +9t STALE(ended,age=20) [T 16.83 P 19.80 B 18.54]
t=143 A0 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 16.54 P 19.33 B 18.41]
t=155 A1 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 16.26 P 18.86 B 18.28]
t=165 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 16.02 P 18.47 B 18.17]
t=189 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=33) [T 15.44 P 17.52 B 17.90]
t=201 A0 observe() -> ok +11t [T 15.18 P 17.09 B 17.78]
t=219 A0 process(input_slot=0,station=0) -> started +18t [T 14.72 P 16.34 B 17.57]
t=231 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=41) [T 14.43 P 15.87 B 17.44]
t=239 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=19) [T 14.24 P 18.55 B 17.35]
t=254 A0 process(input_slot=1,station=0) -> started +14t [T 13.88 P 17.96 B 17.18]
t=267 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=35) [T 16.57 P 17.45 B 17.04]
t=280 A1 process(input_slot=1,station=0) -> started +12t [T 16.26 P 16.94 B 16.90]
t=304 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=49) [T 15.68 P 16.00 B 16.63]
t=316 A0 deposit(target=0,slot=0) -> success +11t [T 15.39 P 18.52 B 16.50]
t=329 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=48) [T 15.08 P 18.01 B 18.36]
t=339 A0 process(input_slot=2,station=0) -> started +9t [T 14.84 P 17.62 B 18.25]
t=349 A1 process(input_slot=2,station=0) -> started +9t [T 14.60 P 17.22 B 18.14]
t=359 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 14.36 P 19.83 B 18.03]
t=379 A0 process(input_slot=3,station=0) -> started +19t [T 13.88 P 19.04 B 17.80]
t=392 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=42) [T 13.57 P 18.53 B 19.66]
t=404 A1 process(input_slot=3,station=0) -> started +11t [T 13.28 P 18.06 B 19.53]
t=416 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 12.99 P 20.59 B 19.40]
t=425 A0 move_to(target_zone=3) -> pending +8t [T 12.78 P 20.23 B 19.30]
t=441 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=36) [T 15.39 P 19.60 B 19.12]
t=452 A1 move_to(target_zone=1) -> pending +10t [T 15.13 P 19.17 B 19.00]
t=464 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=38) [T 14.84 P 18.70 B 18.87]
t=481 A1 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=28) [T 14.43 P 18.03 B 18.68]
t=501 A0 gather(resource_node=10) -> started +19t STALE(ended,age=36) [T 13.95 P 17.24 B 18.46]
t=514 A1 gather(resource_node=8) -> started +12t STALE(ended,age=32) [T 13.64 P 16.73 B 18.31]
t=524 A0 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 13.40 P 16.34 B 18.20]
t=539 A1 gather(resource_node=8) -> started +14t STALE(ended,age=24) [T 13.04 P 15.75 B 18.04]
t=552 A0 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 12.73 P 15.23 B 17.90]
t=564 A1 gather(resource_node=7) -> started +11t STALE(ended,age=24) [T 12.44 P 14.76 B 17.76]
t=574 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 12.20 P 14.37 B 17.65]
t=584 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 11.96 P 13.97 B 17.54]
t=595 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=20) [T 11.70 P 13.54 B 17.42]
t=606 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 11.43 P 13.11 B 17.30]
t=625 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=29) [T 10.98 P 15.36 B 17.09]
t=636 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=29) [T 13.71 P 14.93 B 16.97]
t=651 A0 process(input_slot=1,station=0) -> started +14t [T 13.35 P 14.34 B 16.80]
t=665 A1 process(input_slot=1,station=0) -> started +13t [T 13.02 P 13.79 B 16.65]
t=679 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 12.68 P 16.24 B 16.49]
t=692 A0 process(input_slot=2,station=0) -> started +12t [T 12.37 P 15.72 B 16.35]
t=706 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=40) [T 12.03 P 15.17 B 18.19]
t=713 A1 process(input_slot=2,station=0) -> started +6t [T 11.86 P 14.90 B 18.12]
t=728 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=35) [T 11.50 P 17.31 B 17.95]
t=739 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=25) [T 11.24 P 16.87 B 19.83]
t=752 A1 process(input_slot=3,station=0) -> started +12t [T 10.93 P 16.36 B 19.69]
t=764 A0 process(input_slot=3,station=0) -> started +11t [T 10.64 P 15.89 B 19.55]
t=781 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=28) [T 13.23 P 15.22 B 19.37]
t=793 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=28) [T 12.94 P 17.75 B 19.23]
t=803 A0 move_to(target_zone=3) -> pending +9t [T 12.70 P 17.35 B 19.12]
t=814 A1 move_to(target_zone=1) -> pending +10t [T 12.44 P 16.92 B 19.00]
t=830 A0 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=26) [T 12.06 P 16.29 B 18.83]
t=846 A1 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=31) [T 11.67 P 15.66 B 18.65]
t=859 A0 gather(resource_node=10) -> started +12t STALE(ended,age=28) [T 11.36 P 15.15 B 18.51]
t=875 A1 gather(resource_node=8) -> started +15t STALE(ended,age=28) [T 10.98 P 14.52 B 18.33]
t=894 A0 gather(resource_node=10) -> started +18t STALE(ended,age=34) [T 10.52 P 13.77 B 18.12]
t=905 A1 gather(resource_node=8) -> started +10t STALE(ended,age=29) [T 10.26 P 13.34 B 18.00]
t=920 A0 gather(resource_node=10) -> started +14t STALE(ended,age=25) [T 9.90 P 12.75 B 17.83]
t=934 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 9.56 P 12.20 B 17.68]
t=944 A1 gather(resource_node=7) -> started +9t STALE(ended,age=38) [T 9.32 P 11.80 B 17.57]
t=958 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=23) [T 8.98 P 11.25 B 17.41]
t=968 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=23) [T 8.74 P 10.86 B 17.30]
t=980 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 8.46 P 13.39 B 17.17]
t=995 A0 process(input_slot=1,station=0) -> started +14t [T 8.10 P 12.80 B 17.00]
t=1008 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=39) [T 7.78 P 12.29 B 16.86]
t=1022 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 10.45 P 11.73 B 16.71]
t=1036 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=40) [T 10.11 P 14.18 B 16.55]
t=1049 A1 process(input_slot=1,station=0) -> started +12t [T 9.80 P 13.67 B 16.41]
t=1062 A0 process(input_slot=2,station=0) -> started +12t [T 9.49 P 13.16 B 16.26]
t=1074 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 9.20 P 12.69 B 18.13]
t=1088 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=25) [T 8.86 P 15.14 B 17.98]
t=1100 A1 process(input_slot=3,station=0) -> started +11t [T 8.58 P 14.66 B 17.85]
t=1118 A0 process(input_slot=3,station=0) -> started +17t [T 8.14 P 13.96 B 17.65]
t=1139 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=38) [T 10.64 P 13.13 B 17.41]
t=1151 A1 process(input_slot=2,station=0) -> started +11t [T 10.35 P 12.66 B 17.28]
t=1163 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=44) [T 10.06 P 15.18 B 17.15]
t=1172 A0 move_to(target_zone=3) -> pending +8t [T 9.85 P 14.83 B 17.05]
t=1183 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 9.58 P 14.40 B 18.93]
t=1205 A1 move_to(target_zone=1) -> pending +21t [T 9.06 P 13.53 B 18.69]
t=1215 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=42) [T 8.82 P 13.14 B 18.58]
t=1225 A0 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 8.58 P 12.74 B 18.47]
t=1232 A1 gather(resource_node=7) -> started +6t STALE(arrival_bet,age=26) [T 8.41 P 12.47 B 18.39]
t=1249 A0 gather(resource_node=10) -> started +16t STALE(ended,age=23) [T 8.00 P 11.80 B 18.20]
t=1261 A1 gather(resource_node=8) -> started +11t STALE(ended,age=28) [T 7.71 P 11.33 B 18.07]
t=1282 A0 gather(resource_node=10) -> started +20t STALE(ended,age=32) [T 7.21 P 10.50 B 17.84]
t=1293 A1 gather(resource_node=8) -> started +10t STALE(ended,age=31) [T 6.94 P 10.07 B 17.71]
t=1306 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=23) [T 6.63 P 9.56 B 17.57]
t=1318 A1 gather(resource_node=7) -> started +11t STALE(ended,age=24) [T 6.34 P 9.08 B 17.44]
t=1331 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 6.03 P 8.57 B 17.30]
t=1347 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=28) [T 5.65 P 7.94 B 17.12]
t=1360 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=28) [T 5.34 P 10.43 B 16.97]
t=1373 A0 process(input_slot=1,station=0) -> started +12t [T 5.02 P 9.92 B 16.83]
t=1382 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=34) [T 4.81 P 9.57 B 16.73]
t=1396 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 7.47 P 9.01 B 16.58]
t=1411 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=37) [T 7.11 P 11.42 B 16.41]
t=1427 A1 process(input_slot=3,station=0) -> started +15t [T 6.73 P 10.79 B 16.24]
t=1436 A0 process(input_slot=2,station=0) -> started +8t [T 6.51 P 10.44 B 16.14]
t=1446 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 9.27 P 10.05 B 16.03]
t=1457 A1 process(input_slot=1,station=0) -> started +10t [T 9.01 P 9.61 B 15.90]
t=1468 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 8.74 P 12.18 B 15.78]
t=1478 A0 move_to(target_zone=3) -> pending +9t [T 8.50 P 11.79 B 15.67]
t=1501 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=43) [T 7.95 P 10.88 B 17.42]
t=1516 A1 process(input_slot=2,station=0) -> started +14t [T 7.59 P 10.29 B 17.25]
t=1528 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=49) [T 7.30 P 9.82 B 17.12]
t=1545 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=28) [T 6.90 P 9.15 B 18.93]
t=1559 A1 move_to(target_zone=1) -> pending +13t [T 6.56 P 8.60 B 18.78]
t=1572 A0 gather(resource_node=10) -> started +12t STALE(ended,age=43) [T 6.25 P 8.09 B 18.63]
t=1586 A0 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 5.91 P 7.54 B 18.48]
t=1601 A1 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=41) [T 5.55 P 6.95 B 18.31]
t=1614 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=27) [T 5.24 P 6.43 B 18.17]
t=1626 A1 gather(resource_node=8) -> started +11t STALE(ended,age=24) [T 4.95 P 5.96 B 18.04]
t=1641 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=26) [T 4.59 P 5.37 B 17.87]
t=1655 A1 gather(resource_node=8) -> started +13t STALE(ended,age=28) [T 4.26 P 4.82 B 17.72]
t=1674 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=32) [T 3.80 P 7.07 B 17.51]
t=1687 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=31) [T 3.49 P 6.56 B 17.36]
t=1698 A0 process(input_slot=1,station=0) -> started +10t [T 3.22 P 6.13 B 17.24]
t=1709 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 2.96 P 8.69 B 17.12]
t=1724 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=36) [T 2.60 P 8.10 B 16.96]
t=1736 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 2.31 P 7.63 B 16.82]
t=1747 A1 deposit(target=0,slot=3) -> success +10t [T 5.05 P 7.20 B 16.70]
t=1757 A0 process(input_slot=2,station=0) -> started +9t [T 4.81 P 6.81 B 16.59]
t=1773 A1 process(input_slot=1,station=0) -> started +15t [T 4.42 P 6.18 B 16.42]
t=1785 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=27) [T 4.14 P 8.70 B 16.28]
t=1799 A0 move_to(target_zone=3) -> pending +13t [T 3.80 P 8.15 B 16.13]
t=1809 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=35) [T 3.56 P 7.76 B 18.02]
t=1819 A1 move_to(target_zone=1) -> pending +9t [T 3.32 P 7.36 B 17.91]
t=1844 A0 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=44) [T 2.72 P 6.38 B 17.63]
t=1856 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=36) [T 2.43 P 5.91 B 17.50]
t=1870 A0 gather(resource_node=10) -> started +13t STALE(ended,age=25) [T 2.10 P 5.36 B 17.34]
t=1883 A1 gather(resource_node=7) -> started +12t STALE(ended,age=26) [T 1.78 P 4.85 B 17.20]
t=1895 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 1.50 P 4.37 B 17.07]
t=1915 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=44) [T 1.02 P 3.59 B 16.85]
t=1927 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=31) [T 0.73 P 3.11 B 16.72]
t=1937 A1 deposit(target=0,slot=3) -> success +9t STALE(ended,age=9) [T 3.49 P 2.72 B 16.60]
t=1956 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=40) [T 3.03 P 1.97 B 16.40]
t=1972 A0 deposit(target=0,slot=2) -> success +15t STALE(ended,age=15) [T 2.65 P 4.34 B 16.22]
t=1982 A1 process(input_slot=1,station=0) -> started +9t [T 2.41 P 3.95 B 16.11]
t=1997 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 5.05 P 3.36 B 15.94]
t=2018 A0 process(input_slot=1,station=0) -> started +20t [T 4.54 P 2.53 B 15.71]
t=2029 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 4.28 P 5.10 B 15.59]
t=2040 A1 move_to(target_zone=1) -> pending +10t [T 4.02 P 4.67 B 15.47]
t=2055 A0 process(input_slot=3,station=0) -> started +14t [T 3.66 P 4.08 B 15.30]
t=2065 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 3.42 P 6.68 B 15.19]
t=2074 A0 move_to(target_zone=3) -> pending +8t [T 3.20 P 6.33 B 15.09]
t=2084 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=43) [T 2.96 P 5.93 B 14.98]
t=2098 A0 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=23) [T 2.62 P 5.38 B 14.83]
t=2107 A1 gather(resource_node=7) -> started +8t STALE(ended,age=22) [T 2.41 P 5.03 B 14.73]
t=2122 A0 gather(resource_node=10) -> started +14t STALE(ended,age=23) [T 2.05 P 4.44 B 14.56]
t=2133 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=25) [T 1.78 P 4.01 B 14.44]
t=2147 A0 gather(resource_node=10) -> started +13t STALE(ended,age=24) [T 1.45 P 3.45 B 14.29]
t=2170 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=36) [T 0.90 P 2.55 B 14.03]
t=2182 A1 deposit(target=0,slot=3) -> success +11t STALE(ended,age=11) [T 3.61 P 2.08 B 13.90]
t=2192 A0 gather(resource_node=10) -> started +9t STALE(ended,age=44) [T 3.37 P 1.68 B 13.79]
t=2211 A1 process(input_slot=1,station=0) -> started +9t [T 2.91 P 0.94 B 13.58]
t=2222 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=29) [T 2.65 P 0.50 B 13.46]
t=2232 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 5.41 P 0.11 B 13.35]
t=2245 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=22) [T 5.10 P 0.00 B 13.20]
t=2257 A1 move_to(target_zone=1) -> pending +11t [T 4.81 P 0.00 B 13.07]
t=2272 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=26) [T 4.45 P 2.96 B 12.91]
t=2287 A0 process(input_slot=1,station=0) -> started +14t [T 4.09 P 2.37 B 12.74]
t=2300 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=42) [T 3.78 P 1.86 B 12.60]
t=2328 A0 deposit(target=0,slot=0) -> success +27t STALE(ended,age=40) [T 3.10 P 3.76 B 12.29]
t=2339 A1 gather(resource_node=7) -> started +10t STALE(ended,age=38) [T 2.84 P 3.32 B 12.17]
t=2355 A0 process(input_slot=2,station=0) -> started +15t [T 2.46 P 2.69 B 11.99]
t=2370 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=30) [T 2.10 P 2.10 B 11.82]
t=2388 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=32) [T 1.66 P 4.39 B 11.63]
t=2406 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=35) [T 1.23 P 3.69 B 11.43]
t=2418 A0 process(input_slot=3,station=0) -> started +11t [T 0.94 P 3.21 B 11.29]
t=2434 A1 deposit(target=0,slot=3) -> success +15t STALE(ended,age=27) [T 3.56 P 2.58 B 11.12]
t=2443 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=24) [T 3.34 P 5.23 B 11.02]
t=2453 A0 move_to(target_zone=4) -> pending +9t [T 3.10 P 4.84 B 10.91]
t=2465 A1 process(input_slot=1,station=0) -> started +11t [T 2.82 P 4.36 B 10.78]
t=2480 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 5.46 P 3.77 B 10.61]
t=2490 A0 gather(resource_node=11) -> started +9t STALE(arrival_bet,age=36) [T 5.22 P 3.38 B 10.50]
t=2504 A1 process(input_slot=2,station=0) -> started +13t [T 4.88 P 2.83 B 10.35]
t=2513 A0 gather(resource_node=11) -> started +8t STALE(ended,age=22) [T 4.66 P 2.47 B 10.25]
t=2526 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=21) [T 4.35 P 1.96 B 12.10]
t=2538 A0 gather(resource_node=11) -> started +11t STALE(ended,age=24) [T 4.06 P 1.49 B 11.97]
t=2555 A1 move_to(target_zone=1) -> pending +16t [T 3.66 P 0.82 B 11.78]
t=2569 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=30) [T 3.32 P 0.27 B 11.63]
t=2582 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=26) [T 3.01 P 0.00 B 11.48]
t=2595 A1 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 2.70 P 0.00 B 11.34]
t=2610 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=40) [T 2.34 P 0.00 B 11.18]
t=2622 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=26) [T 2.05 P 0.00 B 11.04]
t=2635 A0 deposit(target=0,slot=3) -> success +12t STALE(ended,age=24) [T 1.74 P 1.96 B 10.90]
t=2645 A0 process(input_slot=1,station=0) -> started +9t [T 1.50 P 1.57 B 10.79]
t=2657 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=34) [T 1.21 P 1.09 B 10.66]
t=2668 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 0.94 P 2.66 B 10.53]
t=2681 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +12t STALE(ended,age=23) [T 0.63 P 2.15 B 10.39]
t=2696 A1 deposit(target=0,slot=2) -> success +14t [T 3.27 P 1.56 B 10.23]
t=2707 A0 process(input_slot=2,station=0) -> started +10t [T 3.01 P 1.13 B 10.10]
t=2722 A1 process(input_slot=1,station=0) -> started +14t [T 2.65 P 0.54 B 9.94]
t=2737 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 2.29 P 1.96 B 9.77]
t=2749 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=26) [T 5.00 P 1.49 B 9.64]
t=2759 A0 move_to(target_zone=3) -> pending +9t [T 4.76 P 1.09 B 9.53]
t=2769 A1 move_to(target_zone=1) -> pending +9t [T 4.52 P 0.70 B 9.42]
t=2785 A0 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=25) [T 4.14 P 0.07 B 9.24]
t=2804 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=34) [T 3.68 P 0.00 B 9.03]
t=2812 A0 gather(resource_node=10) -> started +7t STALE(ended,age=26) [T 3.49 P 0.00 B 8.95]
t=2827 A1 gather(resource_node=7) -> started +14t STALE(ended,age=22) [T 3.13 P 0.00 B 8.78]
t=2843 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 2.74 P 0.00 B 8.60]
t=2862 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=34) [T 2.29 P 0.00 B 8.39]
t=2877 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=33) [T 1.93 P 0.00 B 8.23]
t=2890 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 1.62 P 0.00 B 8.08]
t=2900 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +9t STALE(ended,age=22) [T 1.38 P 0.00 B 7.97]
t=2910 A0 deposit(target=0,slot=2) -> success +9t [T 1.14 P 2.96 B 7.86]
t=2920 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +9t STALE(ended,age=29) [T 0.90 P 2.57 B 7.75]
t=2933 A1 deposit(target=0,slot=2) -> success +12t [T 3.58 P 2.06 B 7.61]
t=2945 A1 process(input_slot=1,station=0) -> started +11t [T 3.30 P 1.58 B 7.48]
t=2963 A0 move_to(target_zone=3) -> pending +17t [T 2.86 P 0.87 B 7.28]
t=2975 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=29) [T 5.58 P 0.40 B 7.15]
t=2985 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 5.34 P 0.01 B 7.04]
t=2997 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 5.05 P 0.00 B 6.90]
t=3006 A1 move_to(target_zone=1) -> pending +8t [T 4.83 P 0.00 B 6.80]
t=3027 A0 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=29) [T 4.33 P 0.00 B 6.57]
t=3041 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=34) [T 3.99 P 0.00 B 6.42]
t=3052 A0 deposit(target=0,slot=2) -> success +10t STALE(ended,age=24) [T 3.73 P 2.96 B 6.30]
t=3062 A0 process(input_slot=1,station=0) -> started +9t [T 3.49 P 2.57 B 6.19]
t=3073 A1 gather(resource_node=7) -> started +10t STALE(ended,age=31) [T 3.22 P 2.13 B 6.06]
t=3086 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 2.91 P 4.62 B 5.92]
t=3101 A1 gather(resource_node=8) -> started +14t STALE(ended,age=27) [T 2.55 P 4.03 B 5.75]
t=3113 A0 move_to(target_zone=4) -> pending +11t [T 2.26 P 3.56 B 5.62]
t=3125 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 1.98 P 3.09 B 5.49]
t=3137 A0 gather(resource_node=11) -> started +11t STALE(arrival_bet,age=23) [T 1.69 P 2.62 B 5.36]
t=3147 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=21) [T 1.45 P 2.22 B 5.25]
t=3163 A0 gather(resource_node=11) -> started +15t STALE(ended,age=25) [T 1.06 P 1.59 B 5.07]
t=3173 A1 deposit(target=0,slot=3) -> success +9t STALE(ended,age=25) [T 3.82 P 1.20 B 4.96]
t=3182 A1 process(input_slot=2,station=0) -> started +8t [T 3.61 P 0.84 B 4.86]
t=3193 A0 gather(resource_node=11) -> started +10t STALE(ended,age=29) [T 3.34 P 0.41 B 4.74]
t=3203 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 3.10 P 0.02 B 6.63]
t=3213 A0 gather(resource_node=11) -> started +9t STALE(ended,age=19) [T 2.86 P 0.00 B 6.52]
t=3224 A1 process(input_slot=1,station=0) -> started +10t [T 2.60 P 0.00 B 6.40]
t=3242 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=28) [T 2.17 P 0.00 B 6.20]
t=3264 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=39) [T 4.64 P 0.00 B 5.96]
t=3279 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=36) [T 4.28 P 0.00 B 5.79]
t=3288 A1 move_to(target_zone=1) -> pending +8t [T 4.06 P 0.00 B 5.69]
t=3300 A0 observe() -> ok +11t [T 3.80 P 0.00 B 5.57]
t=3311 A0 deposit(target=0,slot=0) -> success +11t [T 3.51 P 1.96 B 5.44]
t=3322 A0 process(input_slot=1,station=0) -> started +10t [T 3.25 P 1.53 B 5.31]
t=3336 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=47) [T 2.91 P 0.98 B 5.16]
t=3350 A0 observe() -> ok +13t [T 2.60 P 0.46 B 5.02]
t=3358 A0 deposit(target=0,slot=0) -> success +8t [T 2.38 P 2.11 B 4.92]
t=3377 A0 process(input_slot=2,station=0) -> started +18t [T 1.93 P 1.36 B 4.71]
t=3390 A1 gather(resource_node=7) -> started +12t STALE(ended,age=53) [T 1.62 P 0.85 B 4.56]
t=3401 A0 observe() -> ok +10t [T 1.38 P 0.46 B 4.45]
t=3414 A0 deposit(target=0,slot=0) -> success +13t [T 1.04 P 1.96 B 4.30]
t=3435 A0 process(input_slot=3,station=0) -> started +20t [T 0.54 P 1.13 B 4.07]
t=3449 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=58) [T 0.20 P 0.58 B 3.91]
t=3461 A0 observe() -> ok +11t [T 0.00 P 0.15 B 3.79]
t=3470 A0 deposit(target=0,slot=0) -> success +9t [T 0.00 P 1.96 B 3.68]
