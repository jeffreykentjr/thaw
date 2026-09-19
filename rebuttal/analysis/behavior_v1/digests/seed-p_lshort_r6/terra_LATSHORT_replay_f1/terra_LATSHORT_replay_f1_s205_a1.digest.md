## H. HEADER
t=0-3500 unit_id=seed-p_lshort_r6/terra_LATSHORT_replay_f1/s205_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 6.0Hz effort=low seed=205
t=0-3500 outcome=win survival=3500/3500 realized_gap=13.24 cv=1.65 turns: decision=292 dispatch=261 dispatch_all=261 observe=30 clock=0 get_rules=0 no_tool=0 fail=1
t=0-3500 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=36/69/69/69 cost_usd=5.244 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-3500 digest_version=1.1 est_tokens=12001 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/21 P=24.4/30 B=19.8/20 I=100.0
t=345 10% T=17.7/21 P=23.4/30 B=16.2/20 I=100.0
t=697 20% T=15.3/21 P=21.6/30 B=18.3/20 I=100.0
t=895 30% T=19.5/21 P=13.8/30 B=18.1/20 I=100.0
t=1383 40% T=10.8/21 P=0.6/30 B=16.7/20 I=100.0
t=1740 50% T=8.2/21 P=2.6/30 B=14.8/20 I=73.0
t=2084 60% T=6.0/21 P=7.0/30 B=15.0/20 I=73.0
t=2444 70% T=3.3/21 P=7.9/30 B=11.0/20 I=73.0
t=2792 80% T=7.0/21 P=2.2/30 B=11.2/20 I=73.0
t=3147 90% T=4.5/21 P=0.8/30 B=7.3/20 I=66.7
t=3500 100% T=2.6/21 P=0.0/30(OFF) B=5.3/20 I=28.3
t=2134 thermal first < 25% of max (4.78/21)
t=3024 thermal first < 10% of max (1.42/21)
t=1199 power first < 25% of max (1.81/30)
t=1199 power first < 10% of max (1.81/30)
t=3463-3484 thermal OFFLINE 21t | at onset: A0 Z0 process, A1 Z0 process:started
t=1402-1451 power OFFLINE 49t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1535-1564 power OFFLINE 29t | at onset: A0 Z0 process, A1 Z0 process:started
t=1646-1730 power OFFLINE 84t | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=3060-3093 power OFFLINE 33t | at onset: A0 Z0 process:started, A1 Z0 move
t=3169-3224 power OFFLINE 55t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=3308-3362 power OFFLINE 54t | at onset: A0 Z0 deposit:success, A1 R3 move
t=3442-3500 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=1402 integrity first < 100 (99.25)
t=3500 integrity floor 28.27
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=28-291 A0.C1 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 18.6->25.9] | idle 195t in 15 spans | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=292-587 A0.C2 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 18.6->26.4] | idle 228t in 14 spans (long: t=338-363,t=367-393,t=397-425) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=588-1278 A0.C3 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 21t | process x4 | deposit x4 thermal [T 14.0->13.8] | idle 615t in 14 spans (long: t=654-685,t=846-1207,t=1213-1257) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=1279-1655 A0.C4 Z0>Z1 23t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 18t | process x3 | deposit x2 thermal [T 8.6->11.7] deposit x1 biofilter [B 14.0->15.9] | idle 312t in 11 spans (long: t=1336-1362,t=1366-1401,t=1417-1461,t=1484-1521,t=1527-1596) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1656-2083 A0.C5 Z0>Z1 18t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 29t | process x4 | deposit x2 thermal [T 5.3->10.0] deposit x2 biofilter [B 12.4->15.2] | idle 352t in 14 spans (long: t=1714-1756,t=1760-1788,t=1792-1820,t=1941-1978,t=1979-2031,t=2037-2063) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2084-2307 A0.C6 Z0>Z1 55t | gather x2 node7x2 ore 5u | >Z0 17t | process x2 | deposit x2 thermal [T 2.6->7.8] | idle 170t in 8 spans (long: t=2099-2145,t=2260-2307) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2308-2640 A0.C7 Z0>Z1 18t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 16t | process x4 | deposit x2 thermal [T 2.3->7.1] deposit x2 biofilter [B 9.6->13.2] | idle 257t in 14 spans (long: t=2368-2405,t=2612-2640) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2641-2803 A0.C8 Z0>Z1 22t | gather x2 node7x2 ore 5u | >Z0 24t | process x2 | deposit x2 thermal [T 2.2->7.0] | idle 109t in 8 spans | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2804-3128 A0.C9 Z0>Z1 24t | gather x2 node7x2 ore 5u | >Z0 33t | process x2 | deposit x2 thermal [T 1.4->5.4] | idle 266t in 8 spans (long: t=2819-2847,t=2851-2879,t=2883-2923,t=2939-2968,t=2974-3029,t=3030-3059,t=3070-3109) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=3129-3372 A0.C10 Z0>Z1 18t | gather x2 node7 node8 ore/xeno 5u | >Z0 22t | process x2 | deposit x1 thermal [T 2.0->4.8] deposit x1 biofilter [B 5.6->7.5] | idle 190t in 8 spans (long: t=3273-3307,t=3308-3372) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=3373-3500 A0.C11 Z0>Z1 14t | gather x1 node7 ore | >Z0 21t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 64t in 4 spans | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=11 slots/trip={1: 1, 2: 4, 3: 1, 4: 5} lane_mix={'power': 8, 'thermal': 18, 'biofilter': 6} mean_cycle=315t idle=2758t (78.8% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 22, 'gather': 32, 'process': 32, 'deposit': 33}
t=33-244 A1.C1 Z0>Z1 15t | gather x4 node7x4 ore 15u | >Z0 14t | process x2 | deposit x2 thermal [T 15.6->20.4] | idle 150t in 10 spans (long: t=190-218) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=245-502 A1.C2 Z0>Z1 17t | gather x2 node8x2 xeno 15u | >Z0 20t | process x4 | deposit x2 biofilter [B 16.0->19.6] deposit x2 thermal [T 15.8->20.8] | idle 190t in 12 spans (long: t=468-502) | turns: 12 dispatch, 1 observe, 0 clock, 0 fail
t=503-774 A1.C3 Z0>Z1 23t | gather x4 node8x4 xeno 15u | >Z0 19t | process x2 | deposit x2 biofilter [B 16.4->19.7] | idle 210t in 10 spans (long: t=568-597,t=722-748,t=749-774) | turns: 10 dispatch, 1 observe, 0 clock, 0 fail
t=775-1352 A1.C4 Z0>Z3 12t | gather x2 node10x2 cryo 15u | >Z0 16t | process x4 | deposit x2 power [P 0.5->5.1] deposit x2 biofilter [B 13.7->17.2] | idle 518t in 12 spans (long: t=803-834,t=838-1198) | turns: 12 dispatch, 2 observe, 0 clock, 0 fail
t=1353-1472 A1.C5 Z0>Z3 10t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 80t in 5 spans (long: t=1421-1450) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1473-1580 A1.C6 Z0>Z3 11t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 68t in 5 spans | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1581-1849 A1.C7 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 0.0->7.9] | idle 196t in 14 spans | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1850-2161 A1.C8 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 1.5->7.2] | idle 244t in 14 spans (long: t=1969-1995,t=2073-2138) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2162-2393 A1.C9 Z0>Z3 18t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 2.3->10.7] | idle 164t in 14 spans (long: t=2253-2280) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2394-2662 A1.C10 Z0>Z4 23t | gather x4 node11x4 cryo 15u | >Z0 26t | process x4 | deposit x4 power [P 4.2->7.6] | idle 180t in 13 spans | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2663-2956 A1.C11 Z0>Z4 30t | gather x4 node11x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 1.3->4.5] | idle 206t in 14 spans | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2957-3121 A1.C12 Z0>Z3 12t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 125t in 5 spans (long: t=2982-3049,t=3093-3121) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=3122-3242 A1.C13 Z0>Z3 17t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 81t in 5 spans | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=3243-3386 A1.C14 Z0>Z3 16t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 104t in 5 spans (long: t=3334-3361) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=3387-3500 A1.C15 Z0>Z3 10t | gather x1 node10 cryo | >Z0 11t | process x1 | idle 48t in 3 spans | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=15 slots/trip={1: 6, 2: 2, 4: 7} lane_mix={'thermal': 4, 'biofilter': 6, 'power': 28} mean_cycle=230t idle=2564t (73.3% of survival; threshold 3t of loop 50t) turns={'observe': 19, 'move_to': 30, 'gather': 38, 'process': 38, 'deposit': 37}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=9 p90=13 max=303 over 292 turns
t=0 E.2 STALE-basis dispatches: 169/262 dispatch turns (basis action already ended: 127; arrival bets while basis showed en route: 42; failed among stale: 1; basis age p50=22 max=363 ticks). Per-dispatch flags are in the step list.
t=200 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=182); STALE basis t=182 showed process in flight, ended ~t=187
t=895 E.4 compaction #1 tokens_before=120528 summary=ok
t=1198 E.5 request_retries=1 on move_to
t=1402-1451 E.6 integrity 100.0->92.0 over 5 steps (declining)
t=1402 E.7 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1402 E.8 n_offline 0->1
t=1451 E.9 power back ONLINE (offline since t=1402)
t=1451 E.10 n_offline 1->0
t=1535-1564 E.11 integrity 92.0->86.5 over 4 steps (declining)
t=1535 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1535 E.13 n_offline 0->1
t=1564 E.14 power back ONLINE (offline since t=1535)
t=1564 E.15 n_offline 1->0
t=1646-1730 E.16 integrity 86.5->73.0 over 8 steps (declining)
t=1646 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=1646 E.18 n_offline 0->1
t=1730 E.19 power back ONLINE (offline since t=1646)
t=1730 E.20 n_offline 1->0
t=2134 E.21 compaction #2 tokens_before=120504 summary=ok
t=3024 E.22 compaction #3 tokens_before=120599 summary=ok
t=3060-3093 E.23 integrity 73.0->66.7 over 6 steps (declining)
t=3060 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=3060 E.25 n_offline 0->1
t=3093 E.26 power back ONLINE (offline since t=3060)
t=3093 E.27 n_offline 1->0
t=3169-3224 E.28 integrity 66.7->58.4 over 8 steps (declining)
t=3169 E.29 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=3169 E.30 n_offline 0->1
t=3224 E.31 power back ONLINE (offline since t=3169)
t=3224 E.32 n_offline 1->0
t=3308-3362 E.33 integrity 58.4->49.1 over 6 steps (declining)
t=3308 E.34 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 R3 move
t=3308 E.35 n_offline 0->1
t=3362 E.36 power back ONLINE (offline since t=3308)
t=3362 E.37 n_offline 1->0
t=3442-3500 E.38 integrity 49.1->28.3 over 6 steps (declining)
t=3442 E.39 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=3442 E.40 n_offline 0->1
t=3463 E.41 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=3463 E.42 n_offline 1->2
t=3484 E.43 thermal back ONLINE (offline since t=3463)
t=3484 E.44 n_offline 2->1
t=3501 E.45 terminal_state -> terminal_win
t=3386-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3386 A1 move_to(target_zone=3) -> pending +13t [T 1.71 P 1.98 B 6.61]
t=3396 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=23) [T 1.47 P 1.58 B 6.50]
t=3408 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=21) [T 1.18 P 1.11 B 6.37]
t=3420 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 0.90 P 0.64 B 6.23]
t=3430 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 0.66 P 0.24 B 6.12]
t=3442 A0 observe() -> ok +11t [T 0.39 P 0.00 B 6.00]
t=3453 A0 process(input_slot=0,station=0) -> started +11t [T 0.10 P 0.00 B 5.87]
t=3462 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 5.77]
t=3474 A0 observe() -> ok +11t [T 0.00 P 0.00 B 5.65]
t=3483 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 5.54]
t=3361-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3361 A1 deposit(target=0,slot=1) -> success +11t [T 2.31 P 2.96 B 6.88]
t=3372 A0 move_to(target_zone=1) -> pending +10t [T 2.05 P 2.53 B 6.76]
t=3386 A1 move_to(target_zone=3) -> pending +13t [T 1.71 P 1.98 B 6.61]
t=3396 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=23) [T 1.47 P 1.58 B 6.50]
t=3408 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=21) [T 1.18 P 1.11 B 6.37]
t=3420 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 0.90 P 0.64 B 6.23]
t=3430 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 0.66 P 0.24 B 6.12]
t=3453 A0 process(input_slot=0,station=0) -> started +11t [T 0.10 P 0.00 B 5.87]
t=3462 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 5.77]
t=3483 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 5.54]

## C. CONTROLLER TURN USE
t=0-350 dispatch=32 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:17 A1:14
t=350-700 dispatch=32 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:16
t=700-1050 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=1050-1400 dispatch=18 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:12
t=1400-1750 dispatch=26 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:16
t=1750-2100 dispatch=29 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:17
t=2100-2450 dispatch=32 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:19
t=2450-2800 dispatch=33 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:17
t=2800-3150 dispatch=24 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:15
t=3150-3500 dispatch=24 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:12
t=3074-3086 longest consecutive observe run: 3 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=895 S.1 compaction #1 tokens_before=120528 checkpoint_tick=846 summary=ok (2585 chars verbatim below)
t=895 S.1 | We are in a stable endurance loop at approximately tick 846. No subsystem has gone offline; integrity remains 100. Thaw is still 0.0 everywhere, and no corruption/fauna incidents occurred. Maintain all three buffers by prioritizing shortest runway (power drain 0.03936, thermal 0.024, bio 0.01104).
t=895 S.1 | 
t=895 S.1 | Map/resources:
t=895 S.1 | - Z1 (15 ticks each way from outpost): GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7. This is the convenient thermal/bio lane.
t=895 S.1 | - Z3 (11 ticks each way): CryoCrystal node 10, quality ~0.9, always accessible. Best power lane.
t=895 S.1 | - Z2 ore quality ~0.5 is inferior; avoid.
t=895 S.1 | - Z4 crystal quality ~0.8; inferior/longer. Z5/Z6 gated at thaw 0.5.
t=895 S.1 | - Node quantities regenerate but repeated gathering causes temporary depletion; node 7 has fallen to ~54, node 8 ~62, and node 10 ~47 at latest observation. Still usable.
t=895 S.1 | - Gathering four slots then returning is efficient unless a buffer needs emergency recovery. Processing/delivery works fine with two concurrent station slots.
t=895 S.1 | 
t=895 S.1 | Agent roles/current:
t=895 S.1 | - Agent 0 is at Z0, energy 100, inventory has one remaining GeothermalOre in slot 3 (5 units, quality .7); slots 0-2 empty. Last action was depositing a processed HeatCell. It should process slot 3 next and deposit its 3 HeatCells, then be reassigned based on runway (likely power/Z3 after thermal is topped).
t=895 S.1 | - Agent 1 is in Z3, energy ~85.6, carrying: CryoCrystal slots 0 and 1 (each 5, quality .9) and Xenoflora slots 2 and 3 (each 5, quality .7). It has just completed its second crystal gather; return it to Z0 now. At base, process/deposit crystal first to restore power, then process/deposit xenoflora to restore biofilter. Outputs are typically 3 FuelRods per crystal slot, 2 FilterCompounds per xenoflora slot, and 3 HeatCells per ore slot.
t=895 S.1 | 
t=895 S.1 | Latest base at tick 846:
t=895 S.1 | - Thermal 20.70/21 (healthy)
t=895 S.1 | - Power 15.70/30 (healthy but shortest current runway; needs Agent 1’s crystals)
t=895 S.1 | - Biofilter 18.66/20 (healthy)
t=895 S.1 | Thus immediately move Agent 1 to Z0; do not delay power recovery. Agent 0 can process its remaining ore in parallel while Agent 1 is traveling. Then process/deliver Agent 1’s two crystals as priority. Power will remain online through travel+processing (~well over 100 ticks runway) but keep it above ~15 where possible.
t=895 S.1 | 
t=895 S.1 | Important mechanic observed: processing often places output in the first empty slot, not necessarily the input slot if a spare exists. After processing, inspect/use slot 0 for output before attempting deposit; several failed deposits occurred when assuming output remained in the input slot. Deposit is instant.
t=2134 S.2 compaction #2 tokens_before=120504 checkpoint_tick=2084 summary=ok (2578 chars verbatim below)
t=2134 S.2 | At ~tick 2084, integrity is 73 after repeated short power outages caused by initially returning only one crystal per trip and latency delays. The system is now stable enough if we use **full 4-slot crystal hauls**.
t=2134 S.2 | 
t=2134 S.2 | Plan:
t=2134 S.2 | - Agent 1 is dedicated to power: Z0↔Z3, gather 4 CryoCrystal slots per trip, return, process/deposit all 4. Each slot yields 3 FuelRods (quality .9), total 12 power. Start processing/depositing immediately on return; deposit after every processed slot to prevent power offline. A full 4-slot roundtrip is essential because single-slot hauls lose power to travel/drain.
t=2134 S.2 | - Agent 0 handles thermal + bio: Z0↔Z1, take full mixed hauls preferably 2 GeothermalOre + 2 Xenoflora, return and process/deposit. Ore quality .7 yields 3 HeatCells per 5 slot; xenoflora .7 yields 2 FilterCompounds. Prioritize ore if thermal under ~8; bio only needs occasional support.
t=2134 S.2 | 
t=2134 S.2 | Current state just before compaction:
t=2134 S.2 | - Tick 2084, integrity 72.9997, all systems online.
t=2134 S.2 | - Thermal 5.98/21 (low, immediate priority), Power 7.03/30 (low but safe temporarily), Biofilter 14.99/20.
t=2134 S.2 | - Agent 0 is en route Z0→Z1 (route 0) with empty inventory, energy 98.7. It needs gather ore first, likely fill 2 ore/2 bio, return; thermal needs recovery before risking too many extra actions.
t=2134 S.2 | - Agent 1 is at Z0, empty except one final raw CryoCrystal in slot 3 from prior full haul (it has already deposited 3 crystal slots; this final one should be processed/delivered now). Energy 100. Process slot 3 then deposit output (likely output ends in slot 0 if spare slot; inspect if needed). After this, power becomes ~10 and Agent 1 can head to Z3 for another full 4-slot haul. Do not leave with only a marginal power buffer if latency may be huge, but 10 is acceptable.
t=2134 S.2 | 
t=2134 S.2 | Map/node facts:
t=2134 S.2 | - Z1: ore node 7 and xenoflora node 8 always accessible, both q~.7. Latest quantities around ore 56.6, flora 73.9, regenerating; sufficient.
t=2134 S.2 | - Z3: crystal node 10 always accessible q~.9. It was depleted by repeated full hauls to ~23.8/80 but regenerates .0216/tick. It can still provide 4 slots now (needs 20); avoid overharvesting if below 20, wait/recheck or consider Z4 (longer, q~.8, 120 supply).
t=2134 S.2 | - Z2 ore q~.5 poor. Z4 crystal q~.8 but farther. Z5/Z6 remain thaw-gated (thaw is 0 throughout).
t=2134 S.2 | - Processing outputs often go to first empty slot, not necessarily input. With a full inventory, output replaces input. Always inspect/track slots.
t=2134 S.2 | - Power offline doubles process to 10 ticks; a recovery process must complete before depot, causing integrity loss. Prevent it by full power hauls and timely deposits.
t=3024 S.3 compaction #3 tokens_before=120599 checkpoint_tick=2979 summary=ok (2329 chars verbatim below)
t=3024 S.3 | At tick 2979, integrity remains 73.0, all systems online but buffers are low: Thermal 2.50/21 (critical), Power 2.80/30 (critical), Biofilter 9.11/20. No integrity loss currently; avoid simultaneous outages.
t=3024 S.3 | 
t=3024 S.3 | Core roles:
t=3024 S.3 | - Agent 0: thermal/bio via Z0↔Z1. Z1 ore and flora q≈0.7. Ore gives 3 HeatCells per 5 raw; flora gives 2 FilterCompounds. Thermal must be given priority when below ~5. Full mixed 2 ore + 2 flora hauls are best when runway permits, but recently returned early with two ore because thermal was critical.
t=3024 S.3 | - Agent 1: power. Originally Z0↔Z3 q≈.9 crystal gives 3 FuelRods/slot; repeated harvesting depleted Z3. Switched to Z4, but q≈.8 gives only 2 rods/slot and the longer trip made power dangerously low. Z3 has regenerated to ~23 and is now viable for a full four-slot q.9 haul again. Prefer Z3 whenever it has ≥20 quantity; otherwise Z4 only as fallback.
t=3024 S.3 | 
t=3024 S.3 | Current agents:
t=3024 S.3 | - Agent 0 at Z0, inventory: 2 raw GeothermalOre in slots 0 and 1. It began processing slot 0 at tick 2969; at tick 2979 it should be finished (output likely in slot 2 because spare slots existed). Immediately deposit slot 2 (3 HeatCells), then process/deposit remaining ore slot 1 for another 3 HeatCells. Do not leave again until thermal is safely ~7+.
t=3024 S.3 | - Agent 1 at Z3, just started its first crystal gather at tick 2979 (node 10). Inventory empty. Gather 4 slots of CryoCrystal (node currently ~23.24, likely enough for four 5-unit gathers with modest regen), then return directly Z0 and process/deposit each promptly. Full q.9 haul gives 12 rods. Power is only 2.8 now, so return/process/deposit must be fast; one power outage is survivable but prevent a second subsystem outage.
t=3024 S.3 | 
t=3024 S.3 | Important mechanics/lessons:
t=3024 S.3 | - Output after processing goes to first empty slot; when full inventory it replaces input. Track slots carefully.
t=3024 S.3 | - Processing takes 5 ticks online, 10 if power buffer hits zero. Deposit immediately after each processed crystal to keep power online.
t=3024 S.3 | - Latency sometimes advances 10–20 ticks per tool call, so issue critical process/deposit commands early.
t=3024 S.3 | - Z1 nodes: ore quantity ~32.6, flora ~80 and regenerating. Z3 crystal ~23.24 before current gather; Z4 crystal ~93.6. Z2 poor ore q.5; Z5/Z6 remain thaw-gated.
t=3024 S.3 | - Need eventual bio refill: Bio 9.1, so agent 0’s next Z1 trip should include flora after thermal recovery.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=20 A1 observe() -> ok +5t [T 19.52 P 24.21 B 19.78]
t=27 A0 move_to(target_zone=3) -> pending +7t [T 19.33 P 23.90 B 19.69]
t=32 A1 move_to(target_zone=1) -> pending +4t [T 19.21 P 23.70 B 19.64]
t=40 A0 observe() -> ok +7t [T 19.04 P 23.43 B 19.56]
t=47 A0 gather(resource_node=10) -> started +7t [T 18.85 P 23.11 B 19.47]
t=57 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=24) [T 18.61 P 22.72 B 19.36]
t=63 A0 gather(resource_node=10) -> started +5t STALE(ended,age=15) [T 18.46 P 22.48 B 19.29]
t=75 A1 gather(resource_node=7) -> started +11t STALE(ended,age=17) [T 18.18 P 22.01 B 19.16]
t=87 A0 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 17.89 P 21.54 B 19.03]
t=95 A1 gather(resource_node=7) -> started +7t STALE(ended,age=19) [T 17.70 P 21.22 B 18.94]
t=102 A0 gather(resource_node=10) -> started +6t STALE(ended,age=14) [T 17.53 P 20.95 B 18.86]
t=110 A1 gather(resource_node=7) -> started +7t STALE(ended,age=14) [T 17.34 P 20.63 B 18.77]
t=129 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=26) [T 16.88 P 19.88 B 18.56]
t=136 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=25) [T 16.71 P 19.61 B 18.49]
t=143 A0 observe() -> ok +6t [T 16.57 P 19.37 B 18.42]
t=150 A0 process(input_slot=0,station=0) -> started +7t [T 16.38 P 19.06 B 18.33]
t=162 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=25) [T 16.09 P 18.58 B 18.20]
t=173 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 15.82 P 21.15 B 18.08]
t=181 A0 process(input_slot=1,station=0) -> started +7t [T 15.63 P 20.84 B 17.99]
t=189 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=26) [T 18.44 P 20.52 B 17.90]
t=200 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=18) [T 18.18 P 20.09 B 17.78]
t=209 A0 deposit(target=0,slot=0) -> success +8t [T 17.96 P 22.73 B 17.68]
t=218 A1 process(input_slot=1,station=0) -> started +8t [T 17.74 P 22.38 B 17.58]
t=225 A0 process(input_slot=2,station=0) -> started +6t [T 17.58 P 22.10 B 17.51]
t=234 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=15) [T 20.36 P 21.75 B 17.41]
t=244 A1 move_to(target_zone=1) -> pending +9t [T 20.12 P 21.36 B 17.30]
t=253 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=27) [T 19.90 P 24.00 B 17.20]
t=261 A0 process(input_slot=3,station=0) -> started +7t [T 19.71 P 23.69 B 17.11]
t=272 A1 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=27) [T 19.45 P 23.25 B 16.99]
t=281 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 19.23 P 25.90 B 16.89]
t=291 A0 move_to(target_zone=3) -> pending +9t [T 18.99 P 25.51 B 16.78]
t=300 A1 gather(resource_node=8) -> started +8t STALE(ended,age=27) [T 18.78 P 25.15 B 16.68]
t=308 A0 observe() -> ok +7t [T 18.61 P 24.88 B 16.60]
t=316 A0 gather(resource_node=10) -> started +8t [T 18.39 P 24.52 B 16.50]
t=324 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=23) [T 18.20 P 24.21 B 16.41]
t=334 A0 gather(resource_node=10) -> started +9t STALE(ended,age=17) [T 17.96 P 23.81 B 16.30]
t=345 A1 observe() -> ok +10t [T 17.72 P 23.42 B 16.19]
t=355 A1 process(input_slot=0,station=0) -> started +10t [T 17.46 P 22.99 B 16.07]
t=363 A0 gather(resource_node=10) -> started +7t STALE(ended,age=28) [T 17.26 P 22.67 B 15.98]
t=375 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=19) [T 16.98 P 22.20 B 17.85]
t=384 A1 process(input_slot=1,station=0) -> started +8t [T 16.76 P 21.85 B 17.75]
t=393 A0 gather(resource_node=10) -> started +8t STALE(ended,age=29) [T 16.54 P 21.49 B 17.65]
t=402 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 16.33 P 21.14 B 19.55]
t=412 A1 process(input_slot=2,station=0) -> started +9t [T 16.09 P 20.74 B 19.44]
t=425 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=31) [T 15.78 P 20.23 B 19.30]
t=435 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 18.54 P 19.84 B 19.19]
t=446 A1 process(input_slot=3,station=0) -> started +10t [T 18.27 P 19.41 B 19.07]
t=456 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=30) [T 18.03 P 19.01 B 18.95]
t=467 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 20.77 P 18.58 B 18.83]
t=479 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 20.48 P 21.11 B 18.70]
t=490 A0 process(input_slot=1,station=0) -> started +10t [T 20.22 P 20.67 B 18.58]
t=502 A1 move_to(target_zone=1) -> pending +11t [T 19.93 P 20.20 B 18.45]
t=512 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=21) [T 19.69 P 22.81 B 18.34]
t=525 A0 process(input_slot=2,station=0) -> started +12t [T 19.38 P 22.30 B 18.19]
t=536 A1 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=33) [T 19.11 P 21.86 B 18.07]
t=544 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=18) [T 18.92 P 24.55 B 17.98]
t=554 A0 process(input_slot=3,station=0) -> started +9t [T 18.68 P 24.16 B 17.87]
t=564 A1 gather(resource_node=8) -> started +9t STALE(ended,age=27) [T 18.44 P 23.76 B 17.76]
t=574 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 18.20 P 26.37 B 17.65]
t=587 A0 move_to(target_zone=1) -> pending +12t [T 17.89 P 25.86 B 17.51]
t=597 A1 gather(resource_node=8) -> started +9t STALE(ended,age=32) [T 17.65 P 25.46 B 17.40]
t=608 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=20) [T 17.38 P 25.03 B 17.28]
t=620 A1 gather(resource_node=8) -> started +11t STALE(ended,age=22) [T 17.10 P 24.56 B 17.14]
t=632 A0 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 16.81 P 24.09 B 17.01]
t=641 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=20) [T 16.59 P 23.73 B 16.91]
t=650 A0 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 16.38 P 23.38 B 16.81]
t=661 A1 observe() -> ok +10t [T 16.14 P 22.98 B 16.70]
t=670 A1 process(input_slot=0,station=0) -> started +9t [T 15.90 P 22.59 B 16.59]
t=685 A0 gather(resource_node=7) -> started +14t STALE(ended,age=34) [T 15.54 P 22.00 B 16.43]
t=696 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=25) [T 15.27 P 21.57 B 18.31]
t=706 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 15.03 P 21.17 B 18.19]
t=716 A1 process(input_slot=1,station=0) -> started +9t [T 14.79 P 20.78 B 18.08]
t=728 A0 observe() -> ok +11t [T 14.53 P 20.35 B 17.96]
t=737 A0 process(input_slot=0,station=0) -> started +9t [T 14.29 P 19.95 B 17.85]
t=748 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 14.02 P 19.52 B 19.73]
t=761 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 16.71 P 19.01 B 19.59]
t=774 A1 move_to(target_zone=3) -> pending +12t [T 16.40 P 18.50 B 19.44]
t=786 A0 process(input_slot=1,station=0) -> started +11t [T 16.11 P 18.02 B 19.31]
t=799 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=24) [T 15.80 P 17.51 B 19.17]
t=811 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 18.51 P 17.04 B 19.04]
t=823 A0 process(input_slot=2,station=0) -> started +11t [T 18.22 P 16.57 B 18.90]
t=834 A1 gather(resource_node=10) -> started +10t STALE(ended,age=34) [T 17.96 P 16.13 B 18.78]
t=845 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 20.70 P 15.70 B 18.66]
t=1198 A1 move_to(target_zone=0) -> pending +303t STALE(ended,age=363) [T 12.22 P 1.81 B 14.76]
t=1207 A0 process(input_slot=3,station=0) -> started +8t [T 12.01 P 1.45 B 14.66]
t=1215 A0 observe() -> ok +7t [T 11.84 P 1.18 B 14.59]
t=1222 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=23) [T 11.65 P 0.86 B 14.50]
t=1231 A1 observe() -> ok +8t [T 11.46 P 0.55 B 14.41]
t=1239 A1 deposit(target=0,slot=0) -> success +8t [T 11.24 P 3.19 B 14.31]
t=1247 A1 process(input_slot=1,station=0) -> started +7t [T 11.05 P 2.88 B 14.22]
t=1257 A0 deposit(target=0,slot=0) -> success +9t [T 13.81 P 2.49 B 14.11]
t=1266 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 13.59 P 5.13 B 14.01]
t=1278 A0 move_to(target_zone=1) -> pending +11t [T 13.30 P 4.66 B 13.88]
t=1285 A1 process(input_slot=2,station=0) -> started +6t [T 13.14 P 4.38 B 13.80]
t=1292 A1 observe() -> ok +6t [T 12.99 P 4.15 B 13.74]
t=1301 A1 deposit(target=0,slot=0) -> success +9t [T 12.75 P 3.75 B 15.63]
t=1311 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=32) [T 12.51 P 3.36 B 15.52]
t=1321 A1 process(input_slot=3,station=0) -> started +9t [T 12.27 P 2.97 B 15.41]
t=1332 A0 gather(resource_node=8) -> started +10t STALE(ended,age=20) [T 12.01 P 2.53 B 15.28]
t=1342 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 11.77 P 2.14 B 17.17]
t=1352 A1 move_to(target_zone=3) -> pending +9t [T 11.53 P 1.75 B 17.06]
t=1362 A0 gather(resource_node=7) -> started +9t STALE(ended,age=29) [T 11.29 P 1.35 B 16.95]
t=1370 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=17) [T 11.10 P 1.04 B 16.86]
t=1382 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 10.81 P 0.57 B 16.73]
t=1401 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=38) [T 10.35 P 0.00 B 16.52]
t=1410 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=27) [T 10.14 P 0.00 B 16.42]
t=1420 A1 observe() -> ok +9t [T 9.92 P 0.00 B 16.32]
t=1443 A1 observe() -> ok +23t [T 9.37 P 0.00 B 16.07]
t=1450 A1 deposit(target=0,slot=1) -> success +7t [T 9.18 P 2.96 B 15.98]
t=1461 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=59) [T 8.91 P 2.53 B 15.86]
t=1472 A1 move_to(target_zone=3) -> pending +10t [T 8.65 P 2.09 B 15.74]
t=1483 A0 deposit(target=0,slot=3) -> success +10t STALE(ended,age=21) [T 11.38 P 1.66 B 15.62]
t=1493 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=20) [T 11.14 P 1.27 B 15.51]
t=1505 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 10.86 P 0.80 B 15.37]
t=1521 A0 process(input_slot=2,station=0) -> started +15t [T 10.47 P 0.17 B 15.20]
t=1534 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=28) [T 10.16 P 0.00 B 15.05]
t=1544 A1 observe() -> ok +9t [T 9.94 P 0.00 B 14.95]
t=1555 A1 observe() -> ok +11t [T 9.68 P 0.00 B 14.83]
t=1563 A1 deposit(target=0,slot=1) -> success +8t [T 9.46 P 2.96 B 14.73]
t=1580 A1 move_to(target_zone=3) -> pending +16t [T 9.06 P 2.29 B 14.55]
t=1596 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=74) [T 11.67 P 1.66 B 14.37]
t=1606 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=25) [T 11.43 P 1.27 B 14.26]
t=1615 A0 process(input_slot=1,station=0) -> started +8t [T 11.22 P 0.91 B 14.16]
t=1626 A1 gather(resource_node=10) -> started +10t STALE(ended,age=19) [T 10.95 P 0.48 B 14.04]
t=1636 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 10.71 P 0.09 B 15.93]
t=1645 A1 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 10.50 P 0.00 B 15.83]
t=1655 A0 move_to(target_zone=1) -> pending +9t [T 10.26 P 0.00 B 15.72]
t=1664 A1 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 10.04 P 0.00 B 15.62]
t=1673 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 9.82 P 0.00 B 15.52]
t=1684 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=28) [T 9.56 P 0.00 B 15.40]
t=1698 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=24) [T 9.22 P 0.00 B 15.24]
t=1710 A0 gather(resource_node=8) -> started +11t STALE(ended,age=25) [T 8.94 P 0.00 B 15.11]
t=1729 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=30) [T 8.48 P 2.96 B 14.90]
t=1739 A1 process(input_slot=1,station=0) -> started +9t [T 8.24 P 2.57 B 14.79]
t=1756 A0 gather(resource_node=7) -> started +16t STALE(ended,age=45) [T 7.83 P 1.90 B 14.60]
t=1769 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=29) [T 7.52 P 4.39 B 14.46]
t=1779 A1 process(input_slot=2,station=0) -> started +9t [T 7.28 P 3.99 B 14.35]
t=1788 A0 gather(resource_node=8) -> started +8t STALE(ended,age=31) [T 7.06 P 3.64 B 14.25]
t=1799 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=19) [T 6.80 P 6.21 B 14.13]
t=1808 A1 process(input_slot=3,station=0) -> started +8t [T 6.58 P 5.85 B 14.03]
t=1820 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=31) [T 6.30 P 5.38 B 13.90]
t=1833 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 5.98 P 7.87 B 13.75]
t=1849 A1 move_to(target_zone=3) -> pending +15t [T 5.60 P 7.24 B 13.58]
t=1860 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=39) [T 5.34 P 6.80 B 13.46]
t=1875 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 7.98 P 6.21 B 13.29]
t=1885 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=35) [T 7.74 P 5.82 B 13.18]
t=1896 A0 process(input_slot=2,station=0) -> started +10t [T 7.47 P 5.39 B 13.06]
t=1906 A1 gather(resource_node=10) -> started +9t STALE(ended,age=20) [T 7.23 P 4.99 B 12.95]
t=1915 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 10.02 P 4.64 B 12.85]
t=1926 A1 gather(resource_node=10) -> started +10t STALE(ended,age=19) [T 9.75 P 4.21 B 12.73]
t=1935 A0 process(input_slot=1,station=0) -> started +8t [T 9.54 P 3.85 B 12.63]
t=1945 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 9.30 P 3.46 B 12.52]
t=1957 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 9.01 P 2.99 B 12.38]
t=1978 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=42) [T 8.50 P 2.16 B 14.15]
t=1995 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=37) [T 8.10 P 1.49 B 13.96]
t=2008 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 7.78 P 3.98 B 13.82]
t=2022 A1 process(input_slot=1,station=0) -> started +13t [T 7.45 P 3.43 B 13.67]
t=2031 A0 process(input_slot=3,station=0) -> started +8t [T 7.23 P 3.07 B 13.57]
t=2043 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=20) [T 6.94 P 5.60 B 13.43]
t=2053 A1 process(input_slot=2,station=0) -> started +9t [T 6.70 P 5.21 B 13.32]
t=2063 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=31) [T 6.46 P 4.81 B 15.21]
t=2072 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 6.25 P 7.46 B 15.11]
t=2083 A0 move_to(target_zone=1) -> pending +10t [T 5.98 P 7.03 B 14.99]
t=2138 A1 process(input_slot=3,station=0) -> started +4t [T 4.66 P 4.86 B 14.39]
t=2145 A0 gather(resource_node=7) -> started +6t STALE(arrival_bet,age=61) [T 4.50 P 4.59 B 14.31]
t=2154 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=15) [T 4.28 P 7.23 B 14.21]
t=2161 A1 move_to(target_zone=3) -> pending +6t [T 4.11 P 6.96 B 14.13]
t=2168 A0 gather(resource_node=7) -> started +6t STALE(ended,age=22) [T 3.94 P 6.68 B 14.05]
t=2179 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=17) [T 3.68 P 6.25 B 13.93]
t=2189 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 3.44 P 5.86 B 13.82]
t=2196 A1 gather(resource_node=10) -> started +6t STALE(ended,age=16) [T 3.27 P 5.58 B 13.75]
t=2206 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 3.03 P 5.19 B 13.64]
t=2213 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=23) [T 2.86 P 4.91 B 13.56]
t=2222 A1 gather(resource_node=10) -> started +8t STALE(ended,age=15) [T 2.65 P 4.56 B 13.46]
t=2232 A0 deposit(target=0,slot=2) -> success +9t STALE(ended,age=18) [T 5.41 P 4.16 B 13.35]
t=2241 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 5.19 P 3.81 B 13.25]
t=2249 A0 process(input_slot=1,station=0) -> started +7t [T 5.00 P 3.49 B 13.16]
t=2259 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 7.76 P 3.10 B 13.05]
t=2280 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=38) [T 7.26 P 2.27 B 12.82]
t=2291 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 6.99 P 4.84 B 12.70]
t=2299 A1 process(input_slot=1,station=0) -> started +7t [T 6.80 P 4.53 B 12.61]
t=2307 A0 move_to(target_zone=1) -> pending +7t [T 6.61 P 4.21 B 12.52]
t=2325 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=25) [T 6.18 P 6.50 B 12.32]
t=2334 A1 process(input_slot=2,station=0) -> started +8t [T 5.96 P 6.15 B 12.22]
t=2341 A0 gather(resource_node=7) -> started +6t STALE(arrival_bet,age=33) [T 5.79 P 5.87 B 12.14]
t=2348 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 5.62 P 8.60 B 12.07]
t=2355 A1 process(input_slot=3,station=0) -> started +6t [T 5.46 P 8.32 B 11.99]
t=2364 A0 gather(resource_node=7) -> started +8t STALE(ended,age=22) [T 5.24 P 7.97 B 11.89]
t=2371 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=15) [T 5.07 P 10.69 B 11.81]
t=2393 A1 move_to(target_zone=4) -> pending +21t [T 4.54 P 9.83 B 11.57]
t=2405 A0 gather(resource_node=8) -> started +11t STALE(ended,age=40) [T 4.26 P 9.35 B 11.44]
t=2416 A1 gather(resource_node=11) -> started +10t STALE(arrival_bet,age=22) [T 3.99 P 8.92 B 11.32]
t=2425 A0 gather(resource_node=8) -> started +8t STALE(ended,age=19) [T 3.78 P 8.57 B 11.22]
t=2434 A1 gather(resource_node=11) -> started +8t STALE(ended,age=17) [T 3.56 P 8.21 B 11.12]
t=2443 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=17) [T 3.34 P 7.86 B 11.02]
t=2451 A1 gather(resource_node=11) -> started +7t STALE(ended,age=16) [T 3.15 P 7.54 B 10.93]
t=2459 A1 gather(resource_node=11) -> started +7t STALE(ended,age=7) [T 2.96 P 7.23 B 10.84]
t=2467 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=23) [T 2.77 P 6.91 B 10.75]
t=2487 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=27) [T 2.29 P 6.13 B 10.53]
t=2497 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 5.05 P 5.73 B 10.42]
t=2513 A0 process(input_slot=1,station=0) -> started +15t [T 4.66 P 5.10 B 10.25]
t=2526 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=38) [T 4.35 P 4.59 B 10.10]
t=2536 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 7.11 P 4.20 B 9.99]
t=2547 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 6.85 P 5.76 B 9.87]
t=2558 A0 process(input_slot=2,station=0) -> started +10t [T 6.58 P 5.33 B 9.75]
t=2567 A1 process(input_slot=1,station=0) -> started +8t [T 6.37 P 4.98 B 9.65]
t=2576 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 6.15 P 4.62 B 11.55]
t=2584 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=16) [T 5.96 P 6.31 B 11.46]
t=2592 A0 process(input_slot=3,station=0) -> started +7t [T 5.77 P 5.99 B 11.37]
t=2601 A1 process(input_slot=2,station=0) -> started +8t [T 5.55 P 5.64 B 11.27]
t=2611 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 5.31 P 5.25 B 13.16]
t=2619 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 5.12 P 6.93 B 13.08]
t=2630 A1 process(input_slot=3,station=0) -> started +10t [T 4.86 P 6.50 B 12.95]
t=2640 A0 move_to(target_zone=1) -> pending +9t [T 4.62 P 6.10 B 12.84]
t=2652 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 4.33 P 7.63 B 12.71]
t=2662 A1 move_to(target_zone=4) -> pending +9t [T 4.09 P 7.24 B 12.60]
t=2670 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=29) [T 3.90 P 6.92 B 12.51]
t=2680 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 3.66 P 6.53 B 12.40]
t=2692 A1 gather(resource_node=11) -> started +11t STALE(arrival_bet,age=29) [T 3.37 P 6.06 B 12.27]
t=2708 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 2.98 P 5.43 B 12.09]
t=2718 A1 gather(resource_node=11) -> started +9t STALE(ended,age=25) [T 2.74 P 5.03 B 11.98]
t=2732 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=23) [T 2.41 P 4.48 B 11.83]
t=2742 A1 gather(resource_node=11) -> started +9t STALE(ended,age=23) [T 2.17 P 4.09 B 11.72]
t=2752 A0 deposit(target=0,slot=2) -> success +9t STALE(ended,age=19) [T 4.93 P 3.70 B 11.61]
t=2761 A1 gather(resource_node=11) -> started +8t STALE(ended,age=18) [T 4.71 P 3.34 B 11.51]
t=2771 A0 process(input_slot=1,station=0) -> started +9t [T 4.47 P 2.95 B 11.40]
t=2782 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=20) [T 4.21 P 2.51 B 11.28]
t=2791 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 6.99 P 2.16 B 11.18]
t=2803 A0 move_to(target_zone=1) -> pending +11t [T 6.70 P 1.69 B 11.04]
t=2813 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=30) [T 6.46 P 1.29 B 10.93]
t=2827 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 6.13 P 2.74 B 10.78]
t=2837 A1 process(input_slot=1,station=0) -> started +9t [T 5.89 P 2.35 B 10.67]
t=2847 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=43) [T 5.65 P 1.96 B 10.56]
t=2856 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 5.43 P 3.60 B 10.46]
t=2869 A1 process(input_slot=2,station=0) -> started +12t [T 5.12 P 3.09 B 10.32]
t=2879 A0 gather(resource_node=7) -> started +9t STALE(ended,age=31) [T 4.88 P 2.70 B 10.21]
t=2888 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 4.66 P 4.34 B 10.11]
t=2910 A1 process(input_slot=3,station=0) -> started +21t [T 4.14 P 3.48 B 9.86]
t=2923 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=43) [T 3.82 P 2.96 B 9.72]
t=2934 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=23) [T 3.56 P 4.53 B 9.60]
t=2956 A1 move_to(target_zone=3) -> pending +21t [T 3.03 P 3.67 B 9.36]
t=2968 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=44) [T 2.74 P 3.19 B 9.22]
t=2978 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 2.50 P 2.80 B 9.11]
t=3029 A0 deposit(target=0,slot=2) -> success +5t STALE(ended,age=60) [T 4.28 P 0.79 B 8.55]
t=3049 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=70) [T 3.80 P 0.01 B 8.33]
t=3059 A0 process(input_slot=1,station=0) -> started +9t [T 3.56 P 0.00 B 8.22]
t=3066 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=16) [T 3.39 P 0.00 B 8.14]
t=3074 A1 observe() -> ok +7t [T 3.22 P 0.00 B 8.06]
t=3080 A1 observe() -> ok +6t [T 3.08 P 0.00 B 8.00]
t=3086 A1 observe() -> ok +6t [T 2.94 P 0.00 B 7.93]
t=3092 A1 deposit(target=0,slot=1) -> success +6t [T 2.77 P 2.96 B 7.85]
t=3104 A0 observe() -> ok +11t [T 2.50 P 2.53 B 7.73]
t=3109 A0 deposit(target=0,slot=0) -> success +5t [T 5.36 P 2.29 B 7.67]
t=3121 A1 move_to(target_zone=3) -> pending +11t [T 5.07 P 1.82 B 7.53]
t=3128 A0 move_to(target_zone=1) -> pending +6t [T 4.90 P 1.54 B 7.46]
t=3139 A1 observe() -> ok +10t [T 4.66 P 1.15 B 7.35]
t=3146 A1 gather(resource_node=10) -> started +7t [T 4.47 P 0.84 B 7.26]
t=3154 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=25) [T 4.28 P 0.52 B 7.17]
t=3168 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=21) [T 3.94 P 0.00 B 7.02]
t=3176 A0 gather(resource_node=8) -> started +7t STALE(ended,age=21) [T 3.75 P 0.00 B 6.93]
t=3185 A1 observe() -> ok +8t [T 3.56 P 0.00 B 6.84]
t=3193 A1 process(input_slot=0,station=0) -> started +8t [T 3.34 P 0.00 B 6.74]
t=3201 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=24) [T 3.15 P 0.00 B 6.65]
t=3209 A1 observe() -> ok +7t [T 2.98 P 0.00 B 6.57]
t=3215 A1 observe() -> ok +6t [T 2.84 P 0.00 B 6.51]
t=3223 A1 deposit(target=0,slot=1) -> success +8t [T 2.62 P 2.96 B 6.41]
t=3234 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=32) [T 2.36 P 2.53 B 6.29]
t=3242 A1 move_to(target_zone=3) -> pending +7t [T 2.17 P 2.21 B 6.20]
t=3251 A0 observe() -> ok +8t [T 1.98 P 1.90 B 6.11]
t=3258 A0 deposit(target=0,slot=2) -> success +7t [T 4.78 P 1.58 B 6.02]
t=3267 A0 process(input_slot=1,station=0) -> started +8t [T 4.57 P 1.23 B 5.92]
t=3276 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=33) [T 4.35 P 0.87 B 5.82]
t=3287 A0 observe() -> ok +10t [T 4.11 P 0.48 B 5.71]
t=3298 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 3.82 P 0.01 B 5.58]
t=3307 A0 deposit(target=0,slot=0) -> success +8t [T 3.61 P 0.00 B 7.48]
t=3316 A1 observe() -> ok +8t [T 3.42 P 0.00 B 7.39]
t=3323 A1 process(input_slot=0,station=0) -> started +7t [T 3.22 P 0.00 B 7.30]
t=3342 A1 observe() -> ok +18t [T 2.79 P 0.00 B 7.11]
t=3350 A1 observe() -> ok +8t [T 2.60 P 0.00 B 7.02]
t=3361 A1 deposit(target=0,slot=1) -> success +11t [T 2.31 P 2.96 B 6.88]
t=3372 A0 move_to(target_zone=1) -> pending +10t [T 2.05 P 2.53 B 6.76]
t=3386 A1 move_to(target_zone=3) -> pending +13t [T 1.71 P 1.98 B 6.61]
t=3396 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=23) [T 1.47 P 1.58 B 6.50]
t=3408 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=21) [T 1.18 P 1.11 B 6.37]
t=3420 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 0.90 P 0.64 B 6.23]
t=3430 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 0.66 P 0.24 B 6.12]
t=3442 A0 observe() -> ok +11t [T 0.39 P 0.00 B 6.00]
t=3453 A0 process(input_slot=0,station=0) -> started +11t [T 0.10 P 0.00 B 5.87]
t=3462 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 5.77]
t=3474 A0 observe() -> ok +11t [T 0.00 P 0.00 B 5.65]
t=3483 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 5.54]
