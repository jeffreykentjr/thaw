## H. HEADER
t=0-3500 unit_id=seed-tl_terra_4/terra_LATSTRESS_replay_f2/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f2 config=latstress_1x arm=replay 4.0Hz effort=low seed=202
t=0-3500 outcome=win survival=3500/3500 realized_gap=11.75 cv=0.52 turns: decision=312 dispatch=285 dispatch_all=285 observe=19 clock=0 get_rules=0 no_tool=0 fail=8
t=0-3500 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=47/79/79/79 cost_usd=5.740 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 digest_version=1.1 est_tokens=12717 compressed=none warnings=0

## M. BUFFER MILESTONES
t=6 0% T=19.9/30 P=24.8/30 B=19.9/30 I=100.0
t=342 10% T=19.8/30 P=23.5/30 B=16.2/30 I=100.0
t=684 20% T=11.6/30 P=10.1/30 B=24.4/30 I=100.0
t=1048 30% T=8.8/30 P=10.8/30 B=22.4/30 I=100.0
t=1397 40% T=12.5/30 P=18.0/30 B=20.6/30 I=100.0
t=1737 50% T=13.3/30 P=13.6/30 B=16.8/30 I=100.0
t=2097 60% T=16.7/30 P=10.5/30 B=12.8/30 I=100.0
t=2438 70% T=8.5/30 P=5.0/30 B=17.1/30 I=100.0
t=2796 80% T=8.9/30 P=1.7/30 B=13.1/30 I=89.3
t=3148 90% T=9.4/30 P=6.5/30 B=11.2/30 I=75.5
t=3500 100% T=4.0/30 P=0.6/30 B=9.4/30 I=75.4
t=2984 thermal first < 25% of max (7.38/30)
t=2178 power first < 25% of max (7.27/30)
t=2498 power first < 10% of max (2.68/30)
t=2570-2618 power OFFLINE 48t | at onset: A0 Z0 move:success, A1 Z0 process
t=2782-2790 power OFFLINE 8t | at onset: A0 Z0 process, A1 Z1 gather:started
t=2842-2876 power OFFLINE 34t | at onset: A0 Z0 move, A1 Z0 process:started
t=2952-3008 power OFFLINE 56t | at onset: A0 Z3 gather, A1 R0>Z0@0.07 move:pending
t=2570 integrity first < 100 (99.40)
t=3415 integrity floor 75.40
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=15-222 A0.C1 Z0>Z2 8t | gather x4 node9x4 ore 15u | >Z0 11t | process x4 | deposit x4 thermal [T 17.3->22.9] | idle 143t in 13 spans (long: t=120-145) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=223-501 A0.C2 Z0>Z1 18t | gather x4 node8x4 xeno 15u | >Z0 31t | process x4 | deposit x4 biofilter [B 15.7->22.6] | idle 203t in 14 spans (long: t=326-355) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=502-900 A0.C3 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 15t | process x4 | deposit x4 power [P 8.1->14.0] | idle 331t in 14 spans (long: t=542-581,t=585-638,t=642-668,t=706-734,t=748-774,t=780-807,t=808-856) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=901-1141 A0.C4 Z0>Z3 45t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 8.7->16.4] | idle 172t in 15 spans (long: t=912-951) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=1142-1408 A0.C5 Z0>Z3 18t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 10.4->18.0] | idle 199t in 14 spans (long: t=1172-1202,t=1371-1396) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1409-1764 A0.C6 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 17t | process x4 | deposit x4 power [P 9.6->16.1] | idle 288t in 14 spans (long: t=1420-1451,t=1455-1483,t=1487-1513,t=1724-1750) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1765-2057 A0.C7 Z0>Z4 25t | gather x4 node11x4 cryo 20u | >Z0 22t | process x4 | deposit x4 power [P 8.1->12.2] | idle 203t in 14 spans (long: t=1807-1879) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=2058-2371 A0.C8 Z0>Z4 10t | gather x4 node11x4 cryo 20u | >Z0 20t | process x4 | deposit x4 power [P 6.1->8.3] | idle 225t in 15 spans (long: t=2220-2251) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=2372-2795 A0.C9 Z0>Z4 28t | gather x4 node11x4 cryo 20u | >Z0 31t | process x4 | deposit x4 power [P 0.0->2.0] | idle 330t in 15 spans (long: t=2441-2468,t=2472-2497,t=2560-2587,t=2672-2699,t=2700-2725,t=2731-2789) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=2796-2892 A0.C10 Z0>Z3 14t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 56t in 6 spans | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=2893-3106 A0.C11 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 0.0->8.6] | idle 139t in 13 spans | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=3107-3500 A0.C12 Z0>Z4 20t | gather x4 node11x4 cryo 15u | >Z0 26t | process x4 | deposit x4 power [P 1.6->2.8] | idle 252t in 13 spans (long: t=3300-3329,t=3330-3375,t=3381-3414) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=12 slots/trip={1: 1, 4: 11} lane_mix={'thermal': 4, 'biofilter': 4, 'power': 37} mean_cycle=290t idle=2541t (72.6% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 24, 'gather': 48, 'process': 45, 'deposit': 47}
t=23-260 A1.C1 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 20.0->27.5] | idle 169t in 13 spans (long: t=195-232) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=261-571 A1.C2 Z0>Z1 17t | gather x4 node8x4 xeno 15u | >Z0 21t | process x3 | deposit x2 biofilter [B 22.0->25.8] | idle 243t in 11 spans (long: t=327-371,t=430-465,t=471-516,t=522-549) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=572-956 A1.C3 Z0>Z1 23t | gather x2 node7x2 ore 10u | >Z0 17t | process x2 | deposit x2 thermal [T 10.0->13.8] deposit x1 biofilter [B 21.6->23.6] | idle 329t in 10 spans (long: t=587-620,t=624-649,t=653-683,t=725-759,t=760-788,t=794-823,t=840-945) | turns: 9 dispatch, 1 observe, 0 clock, 1 fail
t=957-1192 A1.C4 Z0>Z1 20t | gather x3 node7x3 ore 20u | >Z0 16t | process x4 | deposit x3 thermal [T 8.2->15.4] deposit x1 biofilter [B 21.1->22.9] | idle 161t in 13 spans (long: t=1053-1080) | turns: 13 dispatch, 0 observe, 0 clock, 1 fail
t=1193-1548 A1.C5 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 19t | process x4 | deposit x4 thermal [T 10.2->18.4] | idle 280t in 14 spans (long: t=1288-1319,t=1390-1421,t=1467-1494,t=1500-1525) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1549-1954 A1.C6 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 14t | process x4 | deposit x4 thermal [T 11.7->20.4] | idle 329t in 13 spans (long: t=1583-1609,t=1613-1655,t=1659-1693,t=1697-1736,t=1752-1789,t=1795-1822,t=1823-1885) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1955-2242 A1.C7 Z0>Z1 20t | gather x4 node8x4 xeno 15u | >Z0 15t | process x4 | deposit x4 biofilter [B 12.8->19.4] | idle 212t in 14 spans (long: t=2147-2177) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2243-2683 A1.C8 Z0>Z1 18t | gather x4 node7x4 ore 15u | >Z0 14t | process x3 | deposit x3 thermal [T 8.5->13.6] | idle 372t in 12 spans (long: t=2344-2385,t=2453-2484,t=2510-2556,t=2562-2601,t=2602-2683) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=2684-2898 A1.C9 Z0>Z1 16t | gather x2 node8x2 xeno 10u | >Z0 14t | process x2 | deposit x1 thermal [T 8.1->11.0] | idle 156t in 8 spans (long: t=2743-2801,t=2861-2898) | turns: 7 dispatch, 0 observe, 0 clock, 1 fail
t=2899-3209 A1.C10 Z0>Z1 14t | gather x2 node7x2 ore 15u | >Z0 24t | process x4 | deposit x2 thermal [T 6.6->11.0] deposit x2 biofilter [B 9.4->12.8] | idle 238t in 12 spans (long: t=2967-2998,t=3029-3057,t=3085-3117) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=3210-3500 A1.C11 Z0>Z1 20t | gather x2 node7x2 ore 5u | >Z0 23t | process x1 | deposit x1 thermal [T 4.0->6.5] | idle 140t in 5 spans (long: t=3233-3271,t=3275-3306,t=3322-3351,t=3357-3395) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=11 slots/trip={2: 4, 3: 1, 4: 6} lane_mix={'power': 4, 'biofilter': 10, 'thermal': 21} mean_cycle=315t idle=2629t (75.1% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 22, 'gather': 36, 'process': 35, 'deposit': 36}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=9 p90=15 max=25 over 312 turns
t=0 E.2 STALE-basis dispatches: 195/293 dispatch turns (basis action already ended: 160; arrival bets while basis showed en route: 35; failed among stale: 8; basis age p50=22 max=75 ticks). Per-dispatch flags are in the step list.
t=823 E.3 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,filt2,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=789); STALE basis t=789 showed process in flight, ended ~t=794
t=938 E.4 compaction #1 tokens_before=120745 summary=ok
t=1016 E.5 A1 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,-,xeno5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1003); STALE basis t=1003 showed gather in flight, ended ~t=1006
t=1055 E.6 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1039); STALE basis t=1039 showed process in flight, ended ~t=1044
t=1876 E.7 compaction #2 tokens_before=121257 summary=ok
t=1911 E.8 A0 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=1901); STALE basis t=1901 showed gather in flight, ended ~t=1904
t=2157 E.9 A0 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=2135); STALE basis t=2135 showed gather in flight, ended ~t=2138
t=2525 E.10 A0 gather(resource_node=11) -> failed_precondition [inventory full] valid=false | at Z4; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=2498); STALE basis t=2498 showed gather in flight, ended ~t=2501
t=2570-2618 E.11 integrity 100.0->92.3 over 4 steps (declining)
t=2570 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 process
t=2570 E.13 n_offline 0->1
t=2618 E.14 power back ONLINE (offline since t=2570)
t=2618 E.15 n_offline 1->0
t=2782-2790 E.16 integrity 92.3->89.3 over 2 steps (declining)
t=2782 E.17 compaction #3 tokens_before=120260 summary=ok
t=2782 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z1 gather:started
t=2790 E.19 power back ONLINE (offline since t=2782)
t=2842-2876 E.20 integrity 89.3->83.9 over 6 steps (declining)
t=2842 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=2842 E.22 n_offline 0->1
t=2860 E.23 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2842); STALE basis t=2842 showed process in flight, ended ~t=2852
t=2869 E.24 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2854); STALE basis t=2854 showed process in flight, ended ~t=2859
t=2876 E.25 power back ONLINE (offline since t=2842)
t=2876 E.26 n_offline 1->0
t=2952-3008 E.27 integrity 83.9->75.5 over 8 steps (declining)
t=2952 E.28 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 R0>Z0@0.07 move:pending
t=2952 E.29 n_offline 0->1
t=3008 E.30 power back ONLINE (offline since t=2952)
t=3008 E.31 n_offline 1->0
t=3415 E.32 integrity 75.5->75.4 over 1 steps (declining)
t=3500 E.33 terminal_state -> terminal_win
t=3329-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3329 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=34) [T 5.08 P 3.29 B 11.24]
t=3351 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=44) [T 4.55 P 2.42 B 10.99]
t=3375 A0 process(input_slot=2,station=0) -> started +23t [T 3.98 P 1.48 B 10.73]
t=3395 A1 deposit(target=0,slot=2) -> success +19t STALE(ended,age=43) [T 6.50 P 0.69 B 10.51]
t=3414 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=38) [T 6.04 P 1.96 B 10.30]
t=3432 A0 process(input_slot=3,station=0) -> started +17t [T 5.61 P 1.25 B 10.10]
t=3444 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 5.32 P 2.78 B 9.97]
t=3457 A0 observe() -> ok +12t [T 5.03 P 2.31 B 9.84]
t=3474 A0 observe() -> ok +17t [T 4.62 P 1.64 B 9.65]
t=3487 A0 observe() -> ok +13t [T 4.31 P 1.13 B 9.50]
t=3283-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3283 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 6.18 P 3.10 B 11.75]
t=3294 A0 process(input_slot=1,station=0) -> started +10t [T 5.92 P 2.66 B 11.62]
t=3306 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=34) [T 5.63 P 2.19 B 11.49]
t=3329 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=34) [T 5.08 P 3.29 B 11.24]
t=3351 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=44) [T 4.55 P 2.42 B 10.99]
t=3375 A0 process(input_slot=2,station=0) -> started +23t [T 3.98 P 1.48 B 10.73]
t=3395 A1 deposit(target=0,slot=2) -> success +19t STALE(ended,age=43) [T 6.50 P 0.69 B 10.51]
t=3414 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=38) [T 6.04 P 1.96 B 10.30]
t=3432 A0 process(input_slot=3,station=0) -> started +17t [T 5.61 P 1.25 B 10.10]
t=3444 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 5.32 P 2.78 B 9.97]

## C. CONTROLLER TURN USE
t=0-350 dispatch=38 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:20 A1:18
t=350-700 dispatch=25 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:11
t=700-1050 dispatch=30 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:17 A1:11
t=1050-1400 dispatch=36 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:19 A1:16
t=1400-1750 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:11
t=1750-2100 dispatch=34 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:18 A1:15
t=2100-2450 dispatch=29 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:14
t=2450-2800 dispatch=21 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:8
t=2800-3150 dispatch=36 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:20 A1:14
t=3150-3500 dispatch=20 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:8
t=3457-3487 longest consecutive observe run: 3 turns, 30 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=938 S.1 compaction #1 tokens_before=120745 checkpoint_tick=901 summary=ok (2247 chars verbatim below)
t=938 S.1 | We are in an endurance survival run, tick ~901/3500. All systems are online and integrity remains 100. Current buffers around Thermal 12.38/30 (low), Power 13.54/30 (low), Biofilter 22.05/30 (safe). Drain rates: thermal .024/tick, power .03936/tick, bio .01104/tick. Power is shortest runway, so keep a dedicated crystal loop active; thermal is second priority. No thaw progress yet (all zones thaw 0), no fauna/corruption observed.
t=938 S.1 | 
t=938 S.1 | Map/resources:
t=938 S.1 | - Z1: GeothermalOre node 7 (quality ~0.7, plentiful ~75 remaining), Xenoflora node 8 (~54 remaining, quality ~0.7). Route Z0-Z1 length 134 (~15 ticks).
t=938 S.1 | - Z2: ore node 9 quality .5, low stock; avoid unless necessary (Z0-Z2 ~9 ticks).
t=938 S.1 | - Z3: CryoCrystal node 10 quality .9, ~58 remaining; Z0-Z3 ~11 ticks. Best power source.
t=938 S.1 | - Z4 crystal .8, not needed currently; Z5/Z6 gated thaw .5.
t=938 S.1 | Processing 5 ticks with power online. Per 5 raw: Z3 crystal => 3 FuelRod; Z1 ore q.7 => 3 HeatCell; Z1 xeno q.7 => 2 FilterCompound. Agents have four slots.
t=938 S.1 | 
t=938 S.1 | Current agent tasks:
t=938 S.1 | - Agent 0: dispatched from Z0 toward Z3 (route 3) to harvest CryoCrystal for power. It has empty inventory and high energy (~98.7). On arrival, gather node 10 four times, return Z0, process/deposit FuelRods promptly. We previously did this successfully.
t=938 S.1 | - Agent 1: at Z0, empty except possibly previously retained/processed items were cleared/deposited; it should be dispatched next to Z1 for GeothermalOre (thermal) after confirming state. Gather 4 ore ideally, return, process/deposit HeatCells. It may have a residual FilterCompound / raw xeno depending on snapshot—deposit/process it if convenient, but thermal replenishment takes priority.
t=938 S.1 | 
t=938 S.1 | Operational rhythm: parallelize A0 power (Z3 crystals) and A1 thermal (Z1 ore); Biofilter has ample runway and can be supplied occasionally using Z1 xeno. Keep batches full before return unless a buffer becomes critical. On return, process and deposit immediately; do not issue gather/move while on route. Nonblocking actions often complete during tool latency—check inventory/available process slots rather than relying on stale “action” field.
t=938 S.1 | 
t=938 S.1 | One mistake occurred: attempted deposit on empty slot; always inspect inventory slot indices. No threats, exposure, or subsystem outages so far.
t=1876 S.2 compaction #2 tokens_before=121257 checkpoint_tick=1823 summary=ok (3073 chars verbatim below)
t=1876 S.2 | Tick ~1823/3500; integrity 100, all systems online. Current buffers: Thermal 14.25, Power 13.25, Biofilter 15.87. Drain priorities remain power (.03936/tick), thermal (.024), bio (.011). No thaw progress (all shown 0.0), fauna, leviathans, corruption, or integrity damage yet.
t=1876 S.2 | 
t=1876 S.2 | Map/resource strategy:
t=1876 S.2 | - A1 is dedicated thermal from Z1 GeothermalOre node 7, quality ~0.70 => 5 raw processes to 3 HeatCell. Z1 is route 0, ~15 ticks one way. Node has regenerated but was harvested repeatedly; presently ~36.6 units, sufficient for several more batches, with passive regen .018. Carry four raw batches then return/process/deposit.
t=1876 S.2 | - A0 was dedicated power. Z3 CryoCrystal node 10 quality ~.9 gave 3 FuelRods per batch, but has become low (~18.5) after repeated harvesting. A0 has now switched to Z4 CryoCrystal node 11, which is abundant (~114.8/120), quality ~.8, so 5 raw likely yields 2 FuelRod (not 3). Route to Z4 path is Z0-Z3-Z4 (~21 ticks); still sufficient to maintain power if batches are full. Z4 node regen .024.
t=1876 S.2 | - Z1 Xenoflora node 8 is ample (~73.8), q~.7 => 2 FilterCompound/batch. Biofilter is currently safe but will need occasional supply. Gated Z5/Z6 remain inaccessible because thaw level 0.
t=1876 S.2 | - Z2 ore q .5 should be avoided except emergencies.
t=1876 S.2 | 
t=1876 S.2 | Current state:
t=1876 S.2 | - Agent 0: at Z4, has just completed first gather from node 11 (inventory likely slot0 CryoCrystal 5; observation at t1823 says last action gather, node reduced ~5). Energy ~72.86. Continue gather node 11 three more times to fill four slots, then move to Z0, process/deposit each FuelRod promptly. Note q .8 output probably 2 per raw slot, so a full batch ~8 rods. Do not attempt deposit/process while on route.
t=1876 S.2 | - Agent 1: at Z0, inventory slots 1,2,3 contain three GeothermalOre (5,q.7); slot0 was just processed/deposited as 3 HeatCells. Energy 100. Immediately process slot1, deposit output (output typically appears in lowest free slot, often slot0), then process slot2/deposit, slot3/deposit. After clearing, dispatch back to Z1 for a full thermal batch. It has already returned with a full 4 ore batch.
t=1876 S.2 | - A0 travel returns should replenish some energy at base; currently enough to finish gathers and return.
t=1876 S.2 | 
t=1876 S.2 | Processing behavior/details:
t=1876 S.2 | - Processing takes 5 ticks (power online); nonblocking tool latency usually completes it before next turn. Processed goods often appear in lowest vacant slot rather than original input slot, so inspect/remember before deposit; repeatedly trying to deposit original input caused harmless failed-precondition errors.
t=1876 S.2 | - Deposit instantly and good unit adds one buffer point. Use one command per process/deposit step.
t=1876 S.2 | - A0’s old Z3 node should be reserved for a small emergency batch only; use Z4 now.
t=1876 S.2 | 
t=1876 S.2 | Near-term command sequence: A1 process/deposit all three remaining ore slots; A0 gather 3 more Z4 crystal slots, return, then process/deposit. Keep thermal/power around 15+ with staggered loops. Once Biofilter trends near ~10–12, have A1 substitute at least one Z1 ore gather with xenoflora or process a retained xeno batch, but don’t jeopardize thermal.
t=2782 S.3 compaction #3 tokens_before=120260 checkpoint_tick=2740 summary=ok (2241 chars verbatim below)
t=2782 S.3 | Tick ~2740/3500. Integrity 92.35; it took about 7.65 damage during a brief Power outage because A0’s long Z4 return plus processing was too late. All systems currently online, but Power critically low (about 1.16), thermal ~10.24, bio ~13.75. Drains are thermal .024, power .03936, bio .011; no fauna/corruption/thaw movement observed (all thaw=0).
t=2782 S.3 | 
t=2782 S.3 | Map/resources:
t=2782 S.3 | - Z1 via R0: GeothermalOre node 7 q~.7 (5 raw -> 3 HeatCell), current quantity ~33 and regenerates .018. Xenoflora node 8 q~.7 (5 -> 2 FilterCompound), ~68.7 and regen .0216.
t=2782 S.3 | - Z4 via Z0-Z3-Z4: Cryo node 11 q~.8 (5 -> 2 FuelRod), ~82, abundant/regen .024. Route is roughly 21 ticks one way. Z3 Cryo node10 q~.9, but only ~38 now; avoid except emergencies.
t=2782 S.3 | - Z2 ore q .5 avoid. Z5/Z6 gated despite permanent thaw=0.
t=2782 S.3 | No threats.
t=2782 S.3 | 
t=2782 S.3 | Agent 0 (power runner): currently at Z0, inventory slot3 has a raw CryoCrystal 5 q.8; other slots empty. Last action process on slot3 was dispatched around tick2726, likely completed; immediately deposit output in slot0 to add 2 FuelRod. Then dispatch A0 to Z4, gather four full Cryo batches, return promptly, and process/deposit quickly. Do not delay once Power gets below ~5: Z4 run can cause outage if departed too late. The latest full batch cycle caused outage from power starting ~1.6, so target departure with power closer to 7-9, and process/deposit all 4 on return.
t=2782 S.3 | 
t=2782 S.3 | Agent 1 (thermal/bio): currently Z1, inventory: slot0 Xenoflora raw 5 q.7, slots1-2 empty, slot3 GeothermalOre raw 5 q.7. It has just started/likely is gathering a second xeno at t2740. Complete up to two more xeno gathers if slots permit (it has only two empty slots after current completes, so total 3 xeno + 1 ore). Return Z0; process/deposit the carried ore (3 HeatCell) and xeno (2 Filter each) to restore thermal/bio. Thermal needs priority (~10) over bio (~14), but enough runway. For next trips favor Geothermal until thermal around 18+, use xeno batches occasionally to keep bio >14.
t=2782 S.3 | 
t=2782 S.3 | Processing: outputs appear in lowest vacant slot (usually slot0), not original input slot. Deposit instant. Process is 5 ticks online and 10 while Power offline. Avoid wasting commands trying original raw slots for deposit. Movement commands auto-route/continue; gather 3 ticks.

## X. STEP LIST
t=6 A0 observe() -> ok +5t [T 19.86 P 24.76 B 19.93]
t=9 A1 observe() -> ok +3t [T 19.78 P 24.65 B 19.90]
t=14 A0 move_to(target_zone=2) -> pending +5t [T 19.64 P 24.41 B 19.83]
t=22 A1 move_to(target_zone=3) -> pending +7t [T 19.45 P 24.09 B 19.75]
t=30 A0 gather(resource_node=9) -> started +7t STALE(arrival_bet,age=15) [T 19.26 P 23.78 B 19.66]
t=36 A1 observe() -> ok +5t [T 19.14 P 23.58 B 19.60]
t=40 A1 gather(resource_node=10) -> started +4t [T 19.02 P 23.39 B 19.55]
t=52 A0 gather(resource_node=9) -> started +11t STALE(ended,age=21) [T 18.73 P 22.91 B 19.41]
t=57 A1 gather(resource_node=10) -> started +4t STALE(ended,age=16) [T 18.61 P 22.72 B 19.36]
t=62 A0 gather(resource_node=9) -> started +4t STALE(ended,age=9) [T 18.49 P 22.52 B 19.30]
t=68 A1 gather(resource_node=10) -> started +5t STALE(ended,age=10) [T 18.34 P 22.28 B 19.24]
t=72 A0 gather(resource_node=9) -> started +3t STALE(ended,age=9) [T 18.25 P 22.13 B 19.19]
t=78 A1 gather(resource_node=10) -> started +5t STALE(ended,age=9) [T 18.10 P 21.89 B 19.13]
t=83 A0 move_to(target_zone=0) -> pending +4t STALE(ended,age=10) [T 17.98 P 21.69 B 19.07]
t=89 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=10) [T 17.84 P 21.46 B 19.01]
t=95 A0 observe() -> ok +5t [T 17.72 P 21.26 B 18.95]
t=100 A0 process(input_slot=0,station=0) -> started +5t [T 17.58 P 21.02 B 18.88]
t=106 A1 process(input_slot=0,station=0) -> started +5t STALE(arrival_bet,age=16) [T 17.43 P 20.79 B 18.82]
t=112 A0 process(input_slot=1,station=0) -> started +5t STALE(ended,age=11) [T 17.29 P 20.55 B 18.75]
t=119 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=6) [T 19.12 P 20.28 B 18.68]
t=127 A1 process(input_slot=1,station=0) -> started +7t STALE(ended,age=20) [T 18.93 P 19.96 B 18.59]
t=134 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=6) [T 18.76 P 22.69 B 18.51]
t=145 A0 process(input_slot=2,station=0) -> started +10t [T 18.50 P 22.25 B 18.39]
t=152 A1 process(input_slot=2,station=0) -> started +6t [T 18.33 P 21.98 B 18.31]
t=162 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=16) [T 20.09 P 21.58 B 18.20]
t=171 A1 deposit(target=0,slot=1) -> success +8t STALE(ended,age=18) [T 19.87 P 24.23 B 18.10]
t=181 A0 process(input_slot=3,station=0) -> started +9t [T 19.63 P 23.84 B 17.99]
t=189 A1 process(input_slot=3,station=0) -> started +7t [T 19.44 P 23.52 B 17.90]
t=202 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=20) [T 21.13 P 23.01 B 17.76]
t=213 A0 deposit(target=0,slot=1) -> success +10t [T 22.86 P 22.58 B 17.64]
t=222 A0 move_to(target_zone=1) -> pending +8t [T 22.65 P 22.22 B 17.54]
t=232 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=42) [T 22.41 P 24.83 B 17.43]
t=240 A1 deposit(target=0,slot=1) -> success +7t [T 22.22 P 27.51 B 17.34]
t=250 A0 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=27) [T 21.98 P 27.12 B 17.23]
t=260 A1 move_to(target_zone=1) -> pending +9t [T 21.74 P 26.73 B 17.12]
t=269 A0 gather(resource_node=8) -> started +8t STALE(ended,age=18) [T 21.52 P 26.37 B 17.02]
t=277 A0 gather(resource_node=8) -> started +7t STALE(ended,age=7) [T 21.33 P 26.06 B 16.93]
t=285 A1 gather(resource_node=8) -> started +7t STALE(arrival_bet,age=24) [T 21.14 P 25.74 B 16.84]
t=294 A0 gather(resource_node=8) -> started +8t STALE(ended,age=16) [T 20.92 P 25.39 B 16.74]
t=302 A1 gather(resource_node=8) -> started +7t STALE(ended,age=16) [T 20.73 P 25.07 B 16.65]
t=310 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=15) [T 20.54 P 24.76 B 16.57]
t=323 A1 gather(resource_node=8) -> started +12t STALE(ended,age=20) [T 20.22 P 24.25 B 16.42]
t=342 A0 observe() -> ok +18t [T 19.79 P 23.54 B 16.22]
t=355 A0 process(input_slot=0,station=0) -> started +13t [T 19.46 P 22.99 B 16.07]
t=371 A1 gather(resource_node=8) -> started +15t STALE(ended,age=47) [T 19.07 P 22.36 B 15.89]
t=381 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=25) [T 18.83 P 21.96 B 15.78]
t=391 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 18.59 P 21.57 B 15.67]
t=401 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 18.35 P 21.18 B 17.56]
t=412 A0 process(input_slot=2,station=0) -> started +10t [T 18.09 P 20.74 B 17.44]
t=424 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=32) [T 17.80 P 20.27 B 17.31]
t=437 A0 deposit(target=0,slot=1) -> success +12t STALE(ended,age=24) [T 17.49 P 19.76 B 19.16]
t=451 A0 process(input_slot=3,station=0) -> started +13t [T 17.15 P 19.21 B 19.01]
t=465 A1 process(input_slot=1,station=0) -> started +13t STALE(ended,age=40) [T 16.82 P 18.66 B 18.86]
t=478 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 16.50 P 18.15 B 20.71]
t=488 A0 deposit(target=0,slot=1) -> success +9t [T 16.26 P 17.75 B 22.60]
t=501 A0 move_to(target_zone=3) -> pending +12t [T 15.95 P 17.24 B 22.46]
t=516 A1 process(input_slot=2,station=0) -> started +14t STALE(ended,age=50) [T 15.59 P 16.65 B 22.29]
t=526 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=24) [T 15.35 P 16.26 B 22.18]
t=538 A0 gather(resource_node=10) -> started +11t STALE(ended,age=11) [T 15.06 P 15.78 B 22.05]
t=549 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=32) [T 14.80 P 15.35 B 23.93]
t=560 A1 deposit(target=0,slot=1) -> success +10t [T 14.54 P 14.92 B 25.81]
t=571 A1 move_to(target_zone=1) -> pending +10t [T 14.27 P 14.49 B 25.69]
t=581 A0 gather(resource_node=10) -> started +9t STALE(ended,age=42) [T 14.03 P 14.09 B 25.57]
t=595 A1 observe() -> ok +13t [T 13.72 P 13.58 B 25.43]
t=620 A1 gather(resource_node=7) -> started +25t [T 13.10 P 12.56 B 25.14]
t=638 A0 gather(resource_node=10) -> started +17t STALE(ended,age=56) [T 12.66 P 11.85 B 24.95]
t=649 A1 gather(resource_node=7) -> started +10t STALE(ended,age=28) [T 12.40 P 11.42 B 24.82]
t=668 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=29) [T 11.94 P 10.67 B 24.61]
t=683 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=33) [T 11.58 P 10.08 B 24.45]
t=700 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=31) [T 11.18 P 9.41 B 24.26]
t=719 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=35) [T 10.72 P 8.66 B 24.05]
t=734 A0 process(input_slot=1,station=0) -> started +14t STALE(ended,age=33) [T 10.36 P 8.07 B 23.89]
t=747 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 10.05 P 10.56 B 23.74]
t=759 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=39) [T 12.76 P 10.09 B 23.61]
t=774 A0 process(input_slot=2,station=0) -> started +14t [T 12.40 P 9.50 B 23.44]
t=788 A1 process(input_slot=1,station=0) -> started +13t [T 12.06 P 8.94 B 23.29]
t=807 A0 deposit(target=0,slot=1) -> success +18t STALE(ended,age=32) [T 11.61 P 11.20 B 23.08]
t=823 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=34) [T 11.22 P 10.57 B 22.90]
t=839 A1 deposit(target=0,slot=0) -> success +15t [T 13.84 P 9.94 B 22.73]
t=856 A0 process(input_slot=3,station=0) -> started +16t [T 13.43 P 9.27 B 22.54]
t=871 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 13.07 P 11.68 B 22.37]
t=888 A0 deposit(target=0,slot=1) -> success +16t [T 12.66 P 14.01 B 22.19]
t=900 A0 move_to(target_zone=3) -> pending +11t [T 12.38 P 13.54 B 22.05]
t=945 A1 deposit(target=0,slot=2) -> success +7t [T 11.30 P 11.77 B 23.56]
t=951 A0 gather(resource_node=10) -> started +5t STALE(arrival_bet,age=50) [T 11.15 P 11.53 B 23.49]
t=956 A1 move_to(target_zone=1) -> pending +4t [T 11.03 P 11.33 B 23.43]
t=962 A0 gather(resource_node=10) -> started +5t STALE(ended,age=10) [T 10.89 P 11.10 B 23.37]
t=969 A0 gather(resource_node=10) -> started +6t STALE(ended,age=6) [T 10.72 P 10.82 B 23.29]
t=976 A0 gather(resource_node=10) -> started +6t STALE(ended,age=6) [T 10.55 P 10.55 B 23.21]
t=983 A1 gather(resource_node=7) -> started +6t STALE(arrival_bet,age=26) [T 10.38 P 10.27 B 23.14]
t=989 A0 move_to(target_zone=0) -> pending +5t STALE(ended,age=12) [T 10.24 P 10.03 B 23.07]
t=996 A1 gather(resource_node=7) -> started +6t STALE(ended,age=12) [T 10.07 P 9.76 B 22.99]
t=1002 A1 gather(resource_node=7) -> started +5t STALE(ended,age=5) [T 9.93 P 9.52 B 22.93]
t=1009 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=19) [T 9.76 P 9.25 B 22.85]
t=1016 A1 gather(resource_node=7) -> failed_precondition valid=false +6t STALE(ended,age=13) [T 9.59 P 8.97 B 22.77]
t=1022 A1 move_to(target_zone=0) -> pending +5t [T 9.45 P 8.73 B 22.71]
t=1030 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=20) [T 9.26 P 11.42 B 22.62]
t=1038 A0 process(input_slot=1,station=0) -> started +7t [T 9.06 P 11.10 B 22.53]
t=1047 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 8.85 P 10.75 B 22.43]
t=1055 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +7t STALE(ended,age=16) [T 8.66 P 10.44 B 22.34]
t=1063 A0 deposit(target=0,slot=0) -> success +7t [T 8.46 P 13.12 B 22.25]
t=1073 A0 process(input_slot=2,station=0) -> started +9t [T 8.22 P 12.73 B 22.14]
t=1080 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=32) [T 11.06 P 12.45 B 22.07]
t=1088 A1 process(input_slot=1,station=0) -> started +7t [T 10.86 P 12.14 B 21.98]
t=1098 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=24) [T 10.62 P 14.74 B 21.87]
t=1106 A0 process(input_slot=3,station=0) -> started +7t [T 10.43 P 14.43 B 21.78]
t=1115 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=26) [T 13.22 P 14.07 B 21.68]
t=1123 A1 process(input_slot=2,station=0) -> started +7t [T 13.02 P 13.76 B 21.59]
t=1132 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=25) [T 12.81 P 16.41 B 21.49]
t=1141 A0 move_to(target_zone=3) -> pending +8t [T 12.59 P 16.05 B 21.39]
t=1150 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=26) [T 15.38 P 15.70 B 21.29]
t=1159 A1 process(input_slot=3,station=0) -> started +8t [T 15.16 P 15.34 B 21.19]
t=1168 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=26) [T 14.94 P 14.99 B 21.09]
t=1182 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=22) [T 14.61 P 14.44 B 22.94]
t=1192 A1 move_to(target_zone=1) -> pending +9t [T 14.37 P 14.04 B 22.83]
t=1202 A0 gather(resource_node=10) -> started +9t STALE(ended,age=33) [T 14.13 P 13.65 B 22.72]
t=1212 A0 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 13.89 P 13.26 B 22.61]
t=1224 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=31) [T 13.60 P 12.78 B 22.48]
t=1235 A0 gather(resource_node=10) -> started +10t STALE(ended,age=22) [T 13.34 P 12.35 B 22.35]
t=1245 A1 gather(resource_node=7) -> started +9t STALE(ended,age=20) [T 13.10 P 11.96 B 22.24]
t=1254 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 12.88 P 11.60 B 22.15]
t=1265 A1 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 12.62 P 11.17 B 22.02]
t=1275 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=20) [T 12.38 P 10.78 B 21.91]
t=1284 A1 gather(resource_node=7) -> started +8t STALE(ended,age=18) [T 12.16 P 10.42 B 21.81]
t=1294 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 11.92 P 13.03 B 21.70]
t=1308 A0 process(input_slot=1,station=0) -> started +13t [T 11.58 P 12.48 B 21.55]
t=1319 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=34) [T 11.32 P 12.04 B 21.43]
t=1329 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 11.08 P 14.65 B 21.32]
t=1338 A0 process(input_slot=2,station=0) -> started +8t [T 10.86 P 14.30 B 21.22]
t=1348 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=28) [T 10.62 P 13.90 B 21.11]
t=1356 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 10.43 P 16.59 B 21.02]
t=1365 A0 process(input_slot=3,station=0) -> started +8t [T 10.22 P 16.23 B 20.92]
t=1374 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=25) [T 13.00 P 15.88 B 20.82]
t=1384 A1 process(input_slot=1,station=0) -> started +9t [T 12.76 P 15.49 B 20.71]
t=1396 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=30) [T 12.47 P 18.01 B 20.58]
t=1408 A0 move_to(target_zone=3) -> pending +11t [T 12.18 P 17.54 B 20.45]
t=1421 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=36) [T 14.87 P 17.03 B 20.30]
t=1436 A1 process(input_slot=2,station=0) -> started +14t [T 14.51 P 16.44 B 20.14]
t=1451 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=42) [T 14.15 P 15.85 B 19.97]
t=1466 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 16.79 P 15.26 B 19.80]
t=1483 A0 gather(resource_node=10) -> started +16t STALE(ended,age=31) [T 16.38 P 14.59 B 19.62]
t=1494 A1 process(input_slot=3,station=0) -> started +10t [T 16.12 P 14.16 B 19.50]
t=1513 A0 gather(resource_node=10) -> started +18t STALE(ended,age=29) [T 15.66 P 13.41 B 19.29]
t=1525 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=30) [T 18.38 P 12.94 B 19.15]
t=1537 A0 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 18.09 P 12.46 B 19.02]
t=1548 A1 move_to(target_zone=1) -> pending +10t [T 17.82 P 12.03 B 18.90]
t=1562 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=24) [T 17.49 P 11.48 B 18.74]
t=1579 A1 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=30) [T 17.08 P 10.81 B 18.56]
t=1594 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=31) [T 16.72 P 10.22 B 18.39]
t=1609 A1 gather(resource_node=7) -> started +14t STALE(ended,age=29) [T 16.36 P 9.63 B 18.23]
t=1623 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=28) [T 16.02 P 12.08 B 18.07]
t=1642 A0 process(input_slot=1,station=0) -> started +18t [T 15.57 P 11.33 B 17.86]
t=1655 A1 gather(resource_node=7) -> started +12t STALE(ended,age=45) [T 15.26 P 10.82 B 17.72]
t=1667 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 14.97 P 13.35 B 17.59]
t=1679 A0 process(input_slot=2,station=0) -> started +11t [T 14.68 P 12.88 B 17.45]
t=1693 A1 gather(resource_node=7) -> started +13t STALE(ended,age=37) [T 14.34 P 12.32 B 17.30]
t=1706 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 14.03 P 14.81 B 17.16]
t=1718 A0 process(input_slot=3,station=0) -> started +11t [T 13.74 P 14.34 B 17.02]
t=1736 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=42) [T 13.31 P 13.63 B 16.82]
t=1750 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=31) [T 12.98 P 16.08 B 16.67]
t=1764 A0 move_to(target_zone=4) -> pending +13t [T 12.64 P 15.53 B 16.51]
t=1789 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=52) [T 12.04 P 14.55 B 16.24]
t=1803 A0 gather(resource_node=11) -> started +13t STALE(arrival_bet,age=38) [T 11.70 P 13.99 B 16.08]
t=1822 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=32) [T 14.25 P 13.25 B 15.87]
t=1879 A0 gather(resource_node=11) -> started +3t STALE(ended,age=75) [T 12.88 P 11.00 B 15.25]
t=1885 A1 process(input_slot=1,station=0) -> started +5t [T 12.74 P 10.77 B 15.18]
t=1890 A0 gather(resource_node=11) -> started +4t STALE(ended,age=10) [T 12.62 P 10.57 B 15.12]
t=1895 A1 deposit(target=0,slot=0) -> success +4t STALE(ended,age=9) [T 15.50 P 10.37 B 15.07]
t=1900 A0 gather(resource_node=11) -> started +4t STALE(ended,age=9) [T 15.38 P 10.18 B 15.01]
t=1906 A1 process(input_slot=2,station=0) -> started +5t [T 15.23 P 9.94 B 14.95]
t=1911 A0 gather(resource_node=11) -> failed_precondition valid=false +4t STALE(ended,age=10) [T 15.11 P 9.74 B 14.89]
t=1917 A0 move_to(target_zone=0) -> pending +5t [T 14.97 P 9.51 B 14.83]
t=1923 A1 deposit(target=0,slot=0) -> success +5t STALE(ended,age=16) [T 17.82 P 9.27 B 14.76]
t=1932 A1 process(input_slot=3,station=0) -> started +8t [T 17.61 P 8.92 B 14.66]
t=1939 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=6) [T 20.44 P 8.64 B 14.58]
t=1948 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=30) [T 20.22 P 8.29 B 14.48]
t=1954 A1 move_to(target_zone=1) -> pending +5t [T 20.08 P 8.05 B 14.42]
t=1960 A0 deposit(target=0,slot=0) -> success +5t STALE(ended,age=11) [T 19.94 P 9.81 B 14.35]
t=1967 A0 process(input_slot=1,station=0) -> started +6t [T 19.77 P 9.54 B 14.27]
t=1974 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=6) [T 19.60 P 11.26 B 14.20]
t=1981 A1 gather(resource_node=8) -> started +6t STALE(arrival_bet,age=26) [T 19.43 P 10.99 B 14.12]
t=1988 A0 process(input_slot=2,station=0) -> started +6t [T 19.26 P 10.71 B 14.04]
t=2001 A1 gather(resource_node=8) -> started +12t STALE(ended,age=19) [T 18.95 P 10.20 B 13.90]
t=2014 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 18.64 P 11.69 B 13.75]
t=2023 A1 gather(resource_node=8) -> started +8t STALE(ended,age=21) [T 18.42 P 11.34 B 13.66]
t=2033 A0 process(input_slot=3,station=0) -> started +9t [T 18.18 P 10.94 B 13.55]
t=2044 A1 gather(resource_node=8) -> started +10t STALE(ended,age=20) [T 17.92 P 10.51 B 13.42]
t=2051 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=17) [T 17.75 P 12.23 B 13.35]
t=2057 A0 move_to(target_zone=4) -> pending +5t [T 17.61 P 12.00 B 13.28]
t=2067 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 17.37 P 11.60 B 13.17]
t=2076 A0 observe() -> ok +8t [T 17.18 P 11.29 B 13.08]
t=2082 A0 gather(resource_node=11) -> started +6t STALE(arrival_bet,age=6) [T 17.01 P 11.01 B 13.00]
t=2089 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=21) [T 16.84 P 10.74 B 12.93]
t=2096 A0 gather(resource_node=11) -> started +6t STALE(ended,age=13) [T 16.67 P 10.46 B 12.85]
t=2103 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 16.50 P 10.19 B 14.77]
t=2114 A0 gather(resource_node=11) -> started +10t STALE(ended,age=17) [T 16.24 P 9.75 B 14.65]
t=2124 A1 process(input_slot=1,station=0) -> started +9t [T 16.00 P 9.36 B 14.54]
t=2134 A0 gather(resource_node=11) -> started +9t STALE(ended,age=19) [T 15.76 P 8.97 B 14.43]
t=2146 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 15.47 P 8.49 B 16.30]
t=2157 A0 gather(resource_node=11) -> failed_precondition valid=false +10t STALE(ended,age=22) [T 15.21 P 8.06 B 16.18]
t=2168 A0 move_to(target_zone=0) -> pending +10t [T 14.94 P 7.63 B 16.05]
t=2177 A1 process(input_slot=2,station=0) -> started +8t [T 14.73 P 7.27 B 15.96]
t=2188 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 14.46 P 6.84 B 17.83]
t=2197 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=28) [T 14.25 P 6.49 B 17.73]
t=2208 A1 process(input_slot=3,station=0) -> started +10t [T 13.98 P 6.05 B 17.61]
t=2219 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 13.72 P 7.62 B 17.49]
t=2231 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 13.43 P 7.15 B 19.36]
t=2242 A1 move_to(target_zone=1) -> pending +10t [T 13.17 P 6.72 B 19.24]
t=2251 A0 process(input_slot=1,station=0) -> started +8t [T 12.95 P 6.36 B 19.14]
t=2260 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 12.74 P 8.01 B 19.04]
t=2271 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=28) [T 12.47 P 7.57 B 18.92]
t=2283 A0 process(input_slot=2,station=0) -> started +11t [T 12.18 P 7.10 B 18.79]
t=2295 A1 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 11.90 P 6.63 B 18.65]
t=2308 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 11.58 P 8.12 B 18.51]
t=2319 A1 gather(resource_node=7) -> started +10t STALE(ended,age=23) [T 11.32 P 7.68 B 18.39]
t=2329 A0 process(input_slot=3,station=0) -> started +9t [T 11.08 P 7.29 B 18.28]
t=2340 A1 gather(resource_node=7) -> started +10t STALE(ended,age=20) [T 10.82 P 6.86 B 18.16]
t=2354 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 10.48 P 8.31 B 18.00]
t=2371 A0 move_to(target_zone=4) -> pending +16t [T 10.07 P 7.64 B 17.81]
t=2385 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=44) [T 9.74 P 7.09 B 17.66]
t=2400 A0 observe() -> ok +14t [T 9.40 P 6.54 B 17.50]
t=2410 A0 gather(resource_node=11) -> started +10t [T 9.14 P 6.10 B 17.38]
t=2423 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=37) [T 8.82 P 5.59 B 17.24]
t=2437 A0 gather(resource_node=11) -> started +13t STALE(ended,age=26) [T 8.49 P 5.04 B 17.09]
t=2452 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=28) [T 11.13 P 4.45 B 16.92]
t=2468 A0 gather(resource_node=11) -> started +15t STALE(ended,age=30) [T 10.74 P 3.82 B 16.74]
t=2484 A1 process(input_slot=1,station=0) -> started +15t [T 10.36 P 3.19 B 16.57]
t=2497 A0 gather(resource_node=11) -> started +12t STALE(ended,age=28) [T 10.05 P 2.68 B 16.42]
t=2509 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 12.76 P 2.21 B 16.29]
t=2525 A0 gather(resource_node=11) -> failed_precondition valid=false +15t STALE(ended,age=27) [T 12.38 P 1.58 B 16.11]
t=2538 A0 move_to(target_zone=0) -> pending +12t [T 12.06 P 1.06 B 15.97]
t=2556 A1 process(input_slot=2,station=0) -> started +17t [T 11.63 P 0.36 B 15.77]
t=2570 A0 observe() -> ok +13t [T 11.32 P 0.00 B 15.63]
t=2587 A0 process(input_slot=0,station=0) -> started +17t [T 10.89 P 0.00 B 15.43]
t=2601 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=44) [T 13.55 P 0.00 B 15.27]
t=2617 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=29) [T 13.17 P 1.96 B 15.10]
t=2635 A0 process(input_slot=1,station=0) -> started +17t [T 12.74 P 1.25 B 14.90]
t=2652 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 12.33 P 2.58 B 14.71]
t=2666 A0 process(input_slot=2,station=0) -> started +13t [T 11.99 P 2.03 B 14.56]
t=2683 A1 move_to(target_zone=1) -> pending +16t [T 11.58 P 1.36 B 14.37]
t=2699 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=32) [T 11.20 P 2.73 B 14.19]
t=2713 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=29) [T 10.86 P 2.18 B 14.04]
t=2725 A0 process(input_slot=3,station=0) -> started +11t [T 10.58 P 1.71 B 13.91]
t=2739 A1 gather(resource_node=8) -> started +13t STALE(ended,age=25) [T 10.24 P 1.16 B 13.75]
t=2789 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=63) [T 9.04 P 1.96 B 13.20]
t=2795 A0 move_to(target_zone=3) -> pending +5t [T 8.90 P 1.72 B 13.13]
t=2801 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=61) [T 8.75 P 1.49 B 13.07]
t=2810 A0 observe() -> ok +8t [T 8.56 P 1.17 B 12.98]
t=2815 A0 gather(resource_node=10) -> started +5t [T 8.42 P 0.94 B 12.91]
t=2821 A1 process(input_slot=3,station=0) -> started +5t STALE(arrival_bet,age=19) [T 8.27 P 0.70 B 12.85]
t=2828 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=12) [T 8.10 P 0.43 B 12.77]
t=2834 A1 deposit(target=0,slot=2) -> success +5t STALE(ended,age=12) [T 10.96 P 0.19 B 12.70]
t=2841 A1 process(input_slot=0,station=0) -> started +6t [T 10.79 P 0.00 B 12.63]
t=2848 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=19) [T 10.62 P 0.00 B 12.55]
t=2854 A0 observe() -> ok +5t [T 10.50 P 0.00 B 12.49]
t=2860 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +6t STALE(ended,age=18) [T 10.34 P 0.00 B 12.42]
t=2869 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +8t STALE(ended,age=15) [T 10.12 P 0.00 B 12.32]
t=2875 A0 deposit(target=0,slot=1) -> success +5t [T 9.98 P 2.96 B 12.25]
t=2892 A0 move_to(target_zone=3) -> pending +16t [T 9.57 P 2.29 B 12.06]
t=2898 A1 move_to(target_zone=1) -> pending +5t [T 9.42 P 2.06 B 12.00]
t=2905 A0 observe() -> ok +6t [T 9.28 P 1.82 B 11.93]
t=2912 A0 gather(resource_node=10) -> started +7t [T 9.09 P 1.50 B 11.84]
t=2920 A1 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=21) [T 8.90 P 1.19 B 11.75]
t=2926 A0 gather(resource_node=10) -> started +5t STALE(ended,age=13) [T 8.75 P 0.95 B 11.69]
t=2934 A1 gather(resource_node=7) -> started +7t STALE(ended,age=13) [T 8.56 P 0.64 B 11.60]
t=2942 A0 gather(resource_node=10) -> started +7t STALE(ended,age=15) [T 8.37 P 0.32 B 11.51]
t=2951 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=16) [T 8.15 P 0.00 B 11.41]
t=2958 A0 gather(resource_node=10) -> started +6t STALE(ended,age=15) [T 7.98 P 0.00 B 11.33]
t=2964 A0 move_to(target_zone=0) -> pending +5t STALE(ended,age=5) [T 7.84 P 0.00 B 11.27]
t=2976 A0 observe() -> ok +11t [T 7.58 P 0.00 B 11.15]
t=2983 A0 process(input_slot=0,station=0) -> started +7t [T 7.38 P 0.00 B 11.06]
t=2991 A0 observe() -> ok +7t [T 7.22 P 0.00 B 10.98]
t=2998 A1 process(input_slot=2,station=0) -> started +7t STALE(arrival_bet,age=46) [T 7.02 P 0.00 B 10.89]
t=3007 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=16) [T 6.81 P 2.96 B 10.79]
t=3016 A0 process(input_slot=1,station=0) -> started +8t [T 6.59 P 2.61 B 10.69]
t=3028 A1 deposit(target=0,slot=2) -> success +11t STALE(ended,age=29) [T 9.30 P 2.13 B 10.56]
t=3036 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=19) [T 9.11 P 4.82 B 10.47]
t=3047 A0 process(input_slot=2,station=0) -> started +10t [T 8.85 P 4.39 B 10.35]
t=3057 A1 process(input_slot=3,station=0) -> started +9t [T 8.61 P 3.99 B 10.24]
t=3066 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 8.39 P 6.64 B 10.14]
t=3075 A0 process(input_slot=3,station=0) -> started +8t [T 8.18 P 6.28 B 10.04]
t=3084 A1 deposit(target=0,slot=2) -> success +8t STALE(ended,age=26) [T 10.96 P 5.93 B 9.94]
t=3093 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 10.74 P 8.58 B 9.84]
t=3106 A0 move_to(target_zone=4) -> pending +12t [T 10.43 P 8.06 B 9.70]
t=3117 A1 process(input_slot=0,station=0) -> started +10t [T 10.17 P 7.63 B 9.58]
t=3127 A0 observe() -> ok +9t [T 9.95 P 7.28 B 9.48]
t=3136 A0 gather(resource_node=11) -> started +9t [T 9.71 P 6.88 B 9.37]
t=3147 A1 deposit(target=0,slot=2) -> success +10t STALE(ended,age=29) [T 9.45 P 6.45 B 11.25]
t=3157 A0 gather(resource_node=11) -> started +9t STALE(ended,age=20) [T 9.21 P 6.06 B 11.14]
t=3167 A1 process(input_slot=1,station=0) -> started +9t [T 8.97 P 5.66 B 11.03]
t=3180 A0 gather(resource_node=11) -> started +12t STALE(ended,age=22) [T 8.66 P 5.15 B 10.88]
t=3189 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=21) [T 8.44 P 4.80 B 12.78]
t=3199 A0 gather(resource_node=11) -> started +9t STALE(ended,age=18) [T 8.20 P 4.40 B 12.67]
t=3209 A1 move_to(target_zone=1) -> pending +9t [T 7.96 P 4.01 B 12.56]
t=3219 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 7.72 P 3.62 B 12.45]
t=3229 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=19) [T 7.48 P 3.22 B 12.34]
t=3246 A0 observe() -> ok +16t [T 7.10 P 2.59 B 12.17]
t=3259 A0 process(input_slot=0,station=0) -> started +13t [T 6.76 P 2.04 B 12.01]
t=3271 A1 gather(resource_node=7) -> started +11t STALE(ended,age=41) [T 6.47 P 1.57 B 11.88]
t=3283 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 6.18 P 3.10 B 11.75]
t=3294 A0 process(input_slot=1,station=0) -> started +10t [T 5.92 P 2.66 B 11.62]
t=3306 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=34) [T 5.63 P 2.19 B 11.49]
t=3329 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=34) [T 5.08 P 3.29 B 11.24]
t=3351 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=44) [T 4.55 P 2.42 B 10.99]
t=3375 A0 process(input_slot=2,station=0) -> started +23t [T 3.98 P 1.48 B 10.73]
t=3395 A1 deposit(target=0,slot=2) -> success +19t STALE(ended,age=43) [T 6.50 P 0.69 B 10.51]
t=3414 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=38) [T 6.04 P 1.96 B 10.30]
t=3432 A0 process(input_slot=3,station=0) -> started +17t [T 5.61 P 1.25 B 10.10]
t=3444 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 5.32 P 2.78 B 9.97]
t=3457 A0 observe() -> ok +12t [T 5.03 P 2.31 B 9.84]
t=3474 A0 observe() -> ok +17t [T 4.62 P 1.64 B 9.65]
t=3487 A0 observe() -> ok +13t [T 4.31 P 1.13 B 9.50]
