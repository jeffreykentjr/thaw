## H. HEADER
t=0-2786 unit_id=seed-tl_terra_8/terra_LATSTRESS_replay_f3/s201_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=201
t=0-2786 outcome=loss survival=2786/3500 realized_gap=16.09 cv=0.58 turns: decision=191 dispatch=166 dispatch_all=166 observe=19 clock=0 get_rules=0 no_tool=0 fail=6
t=0-2786 compactions=2 (summary capped 1, unavailable 0) deposits by 2000/4000/8000/final=33/42/42/42 cost_usd=3.366 censored=False infra_excluded=False
t=0-2786 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2786 digest_version=1.1 est_tokens=9405 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=347 10% T=17.7/30 P=17.3/30 B=16.2/30 I=100.0
t=700 20% T=12.2/30 P=12.4/30 B=14.3/30 I=100.0
t=1037 30% T=7.1/30 P=8.2/30 B=14.6/30 I=100.0
t=1393 40% T=7.6/30 P=6.2/30 B=10.6/30 I=100.0
t=1741 50% T=2.2/30 P=3.1/30 B=10.8/30 I=93.5
t=2091 60% T=2.8/30 P=0.0/30(OFF) B=6.9/30 I=75.7
t=2443 70% T=3.4/30 P=1.0/30 B=5.0/30 I=41.9
t=1037 thermal first < 25% of max (7.11/30)
t=1715 thermal first < 10% of max (2.84/30)
t=1056 power first < 25% of max (7.44/30)
t=1176 power first < 10% of max (2.71/30)
t=2051 biofilter first < 25% of max (7.36/30)
t=2638 biofilter first < 10% of max (2.88/30)
t=2591-2606 thermal OFFLINE 15t | at onset: A0 Z0 process, A1 Z3 gather:started
t=2737-2786 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=1557-1593 power OFFLINE 36t | at onset: A0 Z0 process, A1 Z0 process:started
t=1911-1992 power OFFLINE 81t | at onset: A0 Z0 process:started, A1 Z3 gather
t=2079-2155 power OFFLINE 76t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=2239-2393 power OFFLINE 154t | at onset: A0 Z0 deposit:success, A1 Z3 gather
t=2476-2540 power OFFLINE 64t | at onset: A0 Z1 move, A1 Z3 gather:success
t=2622-2693 power OFFLINE 71t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2780-2786 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z3 gather
t=1557 integrity first < 100 (98.80)
t=2786 integrity floor 0.00
t=2786 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=35-404 A0.C1 Z0>Z1 17t | gather x4 node7x4 ore 15u | >Z0 15t | process x3 | deposit x3 thermal [T 14.4->19.6] | idle 301t in 12 spans (long: t=127-153,t=198-243,t=268-324,t=342-390) | turns: 12 dispatch, 3 observe, 0 clock, 0 fail
t=405-890 A0.C2 Z0>Z1 18t | gather x3 node8x3 xeno 15u | >Z0 30t | process x4 | deposit x3 biofilter [B 13.3->16.3] deposit x1 thermal [T 10.3->13.0] | idle 414t in 13 spans (long: t=420-465,t=558-584,t=590-623,t=643-714,t=734-792,t=812-877) | turns: 13 dispatch, 4 observe, 0 clock, 0 fail
t=891-1324 A0.C3 Z0>Z1 14t | gather x3 node7x3 ore 10u | >Z0 19t | process x3 | deposit x3 thermal [T 4.4->9.8] | idle 368t in 12 spans (long: t=906-931,t=986-1036,t=1077-1157,t=1158-1184,t=1190-1219,t=1242-1268,t=1299-1324) | turns: 11 dispatch, 0 observe, 0 clock, 1 fail
t=1325-1688 A0.C4 Z0>Z1 20t | gather x4 node8x3 node7 xeno/ore 15u | >Z0 33t | process x3 | deposit x1 thermal [T 5.2->7.9] deposit x2 biofilter [B 8.4->11.5] | idle 294t in 13 spans (long: t=1504-1540,t=1546-1575,t=1576-1604,t=1605-1633,t=1639-1672) | turns: 12 dispatch, 0 observe, 0 clock, 1 fail
t=1689-1965 A0.C5 Z0>Z1 26t | gather x3 node7x3 ore 15u | >Z0 28t | process x3 | deposit x3 thermal [T 0.6->6.5] | idle 207t in 11 spans (long: t=1799-1829,t=1876-1910,t=1937-1965) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1966-2442 A0.C6 Z0>Z1 14t | gather x3 node7x3 ore 15u | >Z0 22t | process x4 | deposit x3 thermal [T 1.3->3.7] deposit x1 biofilter [B 3.9->5.7] | idle 395t in 13 spans (long: t=1981-2006,t=2010-2036,t=2040-2065,t=2106-2135,t=2170-2206,t=2212-2238,t=2239-2267,t=2278-2379,t=2380-2412) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=2443-2637 A0.C7 Z0>Z1 33t | gather x1 node7 ore | >Z0 30t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 152t in 5 spans (long: t=2458-2498,t=2542-2572,t=2578-2605,t=2606-2637) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2638-2786 A0.C8 Z0>Z1 24t | gather x2 node8 node7 xeno/ore 5u | >Z0 43t | process x1 | idle 102t in 4 spans (long: t=2665-2715,t=2752-2779) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-2786 A0 SUMMARY cycles=8 slots/trip={1: 1, 2: 1, 3: 4, 4: 2} lane_mix={'thermal': 16, 'biofilter': 7} mean_cycle=343t idle=2233t (80.2% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 16, 'gather': 23, 'process': 22, 'deposit': 23}
t=28-452 A1.C1 Z0>Z3 15t | gather x4 node10x4 cryo 20u | >Z0 10t | process x4 (1 stalls) | deposit x4 power [P 17.0->19.7] | idle 355t in 16 spans (long: t=185-215,t=231-282,t=310-358,t=376-438) | turns: 14 dispatch, 5 observe, 0 clock, 2 fail
t=453-945 A1.C2 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 11.4->12.9] | idle 425t in 14 spans (long: t=603-664,t=693-753,t=772-831,t=857-917,t=918-945) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=946-1392 A1.C3 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 23t | process x4 | deposit x4 power [P 1.0->7.0] | idle 377t in 16 spans (long: t=973-1017,t=1021-1055,t=1059-1084,t=1088-1175) | turns: 15 dispatch, 0 observe, 0 clock, 1 fail
t=1393-1861 A1.C4 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 26t | process x4 | deposit x4 power [P 0.0->3.5] | idle 396t in 14 spans (long: t=1462-1491,t=1526-1556,t=1567-1592,t=1593-1618,t=1624-1652,t=1653-1701,t=1728-1778,t=1807-1861) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1862-2023 A1.C5 Z0>Z3 14t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 121t in 6 spans (long: t=1897-1924,t=1992-2023) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=2024-2191 A1.C6 Z0>Z3 13t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 128t in 5 spans (long: t=2123-2154,t=2155-2191) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2192-2421 A1.C7 Z0>Z3 15t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 190t in 5 spans (long: t=2293-2392,t=2393-2421) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2422-2556 A1.C8 Z0>Z3 21t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 95t in 5 spans (long: t=2457-2487) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2557-2726 A1.C9 Z0>Z3 16t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 130t in 5 spans (long: t=2594-2621,t=2660-2692,t=2693-2726) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2727-2786 A1.C10 Z0>Z3 10t | gather x1 node10 cryo | idle 10t in 1 spans | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-2786 A1 SUMMARY cycles=10 slots/trip={1: 6, 4: 4} lane_mix={'power': 22} mean_cycle=275t idle=2227t (79.9% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 20, 'gather': 23, 'process': 22, 'deposit': 23}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=34 over 191 turns
t=0 E.2 STALE-basis dispatches: 104/172 dispatch turns (basis action already ended: 71; arrival bets while basis showed en route: 33; failed among stale: 6; basis age p50=27 max=111 ticks). Per-dispatch flags are in the step list.
t=133 E.3 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=116); STALE basis t=116 showed gather in flight, ended ~t=119
t=168 E.4 A1 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=144); STALE basis t=144 showed move in flight, ended ~t=155
t=1150 E.5 compaction #1 tokens_before=120480 summary=ok
t=1219 E.6 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1185); STALE basis t=1185 showed process in flight, ended ~t=1190
t=1277 E.7 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1252); STALE basis t=1252 showed process in flight, ended ~t=1257
t=1557-1593 E.8 integrity 100.0->93.5 over 3 steps (declining)
t=1557 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1557 E.10 n_offline 0->1
t=1575 E.11 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1541); STALE basis t=1541 showed process in flight, ended ~t=1546
t=1593 E.12 power back ONLINE (offline since t=1557)
t=1593 E.13 n_offline 1->0
t=1911-1992 E.14 integrity 93.5->79.3 over 7 steps (declining)
t=1911 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=1911 E.16 n_offline 0->1
t=1979 E.17 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1951); STALE basis t=1951 showed process in flight, ended ~t=1961
t=1992 E.18 power back ONLINE (offline since t=1911)
t=1992 E.19 n_offline 1->0
t=2079-2155 E.20 integrity 79.3->66.2 over 5 steps (declining)
t=2079 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=2079 E.22 n_offline 0->1
t=2155 E.23 power back ONLINE (offline since t=2079)
t=2155 E.24 n_offline 1->0
t=2239-2393 E.25 integrity 66.2->41.9 over 7 steps (declining)
t=2239 E.26 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 gather
t=2239 E.27 n_offline 0->1
t=2362 E.28 compaction #2 tokens_before=120880 summary=CAPPED (3206 chars kept)
t=2393 E.29 power back ONLINE (offline since t=2239)
t=2393 E.30 n_offline 1->0
t=2476-2540 E.31 integrity 41.9->31.3 over 6 steps (declining)
t=2476 E.32 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z3 gather:success
t=2476 E.33 n_offline 0->1
t=2540 E.34 power back ONLINE (offline since t=2476)
t=2540 E.35 n_offline 1->0
t=2591-2693 E.36 integrity 31.3->16.4 over 7 steps (declining)
t=2591 E.37 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z3 gather:started
t=2591 E.38 n_offline 0->1
t=2606 E.39 thermal back ONLINE (offline since t=2591)
t=2606 E.40 n_offline 1->0
t=2622 E.41 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2622 E.42 n_offline 0->1
t=2693 E.43 power back ONLINE (offline since t=2622)
t=2693 E.44 n_offline 1->0
t=2737-2786 E.45 integrity 16.4->0.0 over 4 steps (declining)
t=2737 E.46 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=2737 E.47 n_offline 0->1
t=2780 E.48 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=2780 E.49 n_offline 1->2
t=2790 E.50 terminal_state -> terminal_loss
t=2539-2786 TERMINAL SEGMENT (last 15 decision turns):
t=2539 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=27) [T 1.04 P 2.96 B 3.96]
t=2556 A1 move_to(target_zone=3) -> pending +16t [T 0.63 P 2.29 B 3.77]
t=2572 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=45) [T 0.25 P 1.66 B 3.59]
t=2590 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=33) [T 0.00 P 0.95 B 3.40]
t=2605 A0 deposit(target=0,slot=1) -> success +14t STALE(ended,age=32) [T 2.98 P 0.36 B 3.23]
t=2621 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 2.59 P 0.00 B 3.05]
t=2637 A0 move_to(target_zone=1) -> pending +15t [T 2.21 P 0.00 B 2.88]
t=2649 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=27) [T 1.92 P 0.00 B 2.74]
t=2661 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=23) [T 1.63 P 0.00 B 2.61]
t=2692 A1 deposit(target=0,slot=1) -> success +30t STALE(ended,age=42) [T 0.89 P 2.96 B 2.27]
t=2715 A0 gather(resource_node=7) -> started +22t STALE(ended,age=53) [T 0.34 P 2.06 B 2.02]
t=2726 A1 move_to(target_zone=3) -> pending +10t [T 0.07 P 1.62 B 1.89]
t=2736 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 0.00 P 1.23 B 1.78]
t=2748 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=21) [T 0.00 P 0.76 B 1.65]
t=2779 A0 process(input_slot=1,station=0) -> started +30t STALE(arrival_bet,age=42) [T 0.00 P 0.00 B 1.31]
t=2621-2786 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2621 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 2.59 P 0.00 B 3.05]
t=2637 A0 move_to(target_zone=1) -> pending +15t [T 2.21 P 0.00 B 2.88]
t=2649 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=27) [T 1.92 P 0.00 B 2.74]
t=2661 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=23) [T 1.63 P 0.00 B 2.61]
t=2692 A1 deposit(target=0,slot=1) -> success +30t STALE(ended,age=42) [T 0.89 P 2.96 B 2.27]
t=2715 A0 gather(resource_node=7) -> started +22t STALE(ended,age=53) [T 0.34 P 2.06 B 2.02]
t=2726 A1 move_to(target_zone=3) -> pending +10t [T 0.07 P 1.62 B 1.89]
t=2736 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 0.00 P 1.23 B 1.78]
t=2748 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=21) [T 0.00 P 0.76 B 1.65]
t=2779 A0 process(input_slot=1,station=0) -> started +30t STALE(arrival_bet,age=42) [T 0.00 P 0.00 B 1.31]

## C. CONTROLLER TURN USE
t=0-350 dispatch=24 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:11
t=350-700 dispatch=21 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:12
t=700-1050 dispatch=18 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:8
t=1050-1400 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:9 A1:13
t=1400-1750 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:11
t=1750-2100 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:10
t=2100-2450 dispatch=17 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=2450-2800 dispatch=20 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:11
t=13-21 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1150 S.1 compaction #1 tokens_before=120480 checkpoint_tick=1085 summary=ok (2451 chars verbatim below)
t=1150 S.1 | We are running endurance with two agents and have kept all subsystems online through tick 1085. All zones still thaw=0.0; no fauna/corruption incidents. Main stable lanes:
t=1150 S.1 | - Z1 node 7 GeothermalOre, quality ~0.7, large/replenishing; route Z0–Z1 takes ~15 ticks one-way.
t=1150 S.1 | - Z1 node 8 Xenoflora, quality ~0.7.
t=1150 S.1 | - Z3 node 10 CryoCrystal, quality ~0.9; route Z0–Z3 ~11 ticks one-way.
t=1150 S.1 | Resource yields per full raw slot (5 units): Ore→3 HeatCells, Crystal→3 FuelRods, Flora→2 FilterCompounds.
t=1150 S.1 | 
t=1150 S.1 | Strategy: Agent 0 should run thermal ore from Z1, while Agent 1 runs power crystal from Z3. Biofilter is much slower drain and can be supported by periodic Agent 0 flora trips; a three-slot flora return yields 6 bio buffer. Process/deposit immediately when back, prioritizing the subsystem with shortest runway. Station ID is 0 (I initially incorrectly used station 1). Two agents may process concurrently. Deposit target is outpost ID 0.
t=1150 S.1 | 
t=1150 S.1 | Current tick 1085:
t=1150 S.1 | - Base integrity 100, all online. Thermal 5.96/30 **critical** (must restore imminently); Power 6.29/30 low; Biofilter 14.02/30 low. None offline yet.
t=1150 S.1 | - Agent 0: Z0, energy 89.3, currently processing slot 0 of three GeothermalOre (5 units q0.7 each); processing started tick 1072, so it should already be complete on next command. Inventory: slots 0,1,2 ore; slot3 empty. Immediately observe/process result or deposit HeatCell slot 0. Deposit it promptly (+3 thermal), then process/deposit remaining ore slots sequentially; keep enough processing priority on thermal. Power staying online matters because offline doubles processing duration.
t=1150 S.1 | - Agent 1: Z3, energy 85.25, currently gathering fourth CryoCrystal slot (started tick 1085). Inventory slots 0–2 each CryoCrystal 5 q0.9, slot3 underway. Once done, return Z0 immediately; process/deposit all four FuelRod slots sequentially (+12 power total). Do not delay for further gathering.
t=1150 S.1 | - With current thermal runway ~250 ticks at early drain, Agent 0’s completed HeatCell needs immediate deposit. Do this before any new travel.
t=1150 S.1 | - Earlier successful cycle pattern: Agent1 filled 4 crystals, returned, process/deposit one at a time; Agent0 filled 4 ores or mixed 3 flora+ore. Inventory full gather attempts fail, so do not issue a fifth gather.
t=1150 S.1 | - There was no need to observe nodes before known gathers; observe was used to check action completion. Replayed latency can advance 10–20 ticks per call, so avoid redundant observes and favor decisive commands.
t=2362 S.2 compaction #2 tokens_before=120880 checkpoint_tick=2283 summary=capped (3206 chars verbatim below)
t=2362 S.2 | We are at approximately tick 2283, still alive but integrity has fallen to 58.3 due repeated short Power outages. All zones remain frozen/thaw 0. No fauna/corruption incidents.
t=2362 S.2 | 
t=2362 S.2 | Core map/resources:
t=2362 S.2 | - Z1: node 7 GeothermalOre, q≈50/80, quality≈0.7, 15 ticks each way from Z0. Full 5 ore yields 3 HeatCells.
t=2362 S.2 | - Z1: node 8 Xenoflora, q≈80/80 q≈0.7, full slot yields 2 FilterCompounds.
t=2362 S.2 | - Z3: node 10 CryoCrystal, q≈33/80 q≈0.9, 11 ticks each way from Z0. Full slot yields 3 FuelRods.
t=2362 S.2 | - Node IDs/station/target: process station=0, deposit target=0.
t=2362 S.2 | - Other lanes are unavailable at thaw 0 (Z5/Z6), Z4 crystal exists but farther.
t=2362 S.2 | 
t=2362 S.2 | Current base at tick 2283:
t=2362 S.2 | - Integrity 58.30.
t=2362 S.2 | - Thermal 4.21/30, online, health 100.
t=2362 S.2 | - Power 0/30, OFFLINE, health 86.10 (processing is 10 ticks); this is the immediate priority.
t=2362 S.2 | - Biofilter 4.80/30, online but critical, health 100.
t=2362 S.2 | Each outage drains integrity ~0.15/tick. Power recovery must be deposited promptly.
t=2362 S.2 | 
t=2362 S.2 | Agent states:
t=2362 S.2 | - Agent 1: Z0, energy 91.4, currently PROCESSING its one CryoCrystal slot (started tick 2283, 10 ticks due offline). Inventory slot0 CryoCrystal 5 q0.9, others empty. When done it will output FuelRod likely into slot1 (because spare slots); immediately deposit that slot to restore Power by +3. In prior similar cases, process with spare slots converts input slot to empty and creates output in next empty slot, often slot1—not necessarily input slot. Inspect/use available deposit slots if needed. Then agent1 must return to Z3 and gather 1 crystal per emergency run; full-four trips have caused Power outages due low buffer/runway. We should keep 1–2 crystal stock cycles fast, perhaps gather 2 only if Power buffer is safely >4.
t=2362 S.2 | - Agent 0: Z0, energy 100, currently PROCESSING one Xenoflora slot (started tick 2268, 10 ticks due Power offline). Inventory had flora slot2 and ore slot3 before process; output likely FilterCompound in slot0, then deposit +2 Biofilter. Agent0 still has one GeothermalOre slot3 q0.7 to process/deposit (+3 thermal) after flora deposit, then should go Z1 for more ore. Thermal is low but has ≈175 ticks runway; biofilter low but much slower drain. Keep Agent0 primarily thermal, with flora processed whenever holding it.
t=2362 S.2 | 
t=2362 S.2 | Recent operating problem: long replay latency causes 10–20 tick jumps; do decisive commands, avoid observes. We repeatedly accidentally deposited wrong slots because output may occupy a spare slot rather than input. Check tool response’s `depositable_inventory_slots` after failed attempts rather than guessing. Power has repeatedly hit zero because agent1 leaves while buffer only ~2–3. Prioritize recovering and raising Power before departing; crystal single-slot emergency round trip takes gather 3 + travel ~11 + process 5 if still online, but replay delays make it precarious. Once Power restored, have agent1 perhaps gather 2 crystals then return/process/deposit both to get buffer ~6+, then repeat. Agent0 should process/deposit all held ore before travel if Thermal under ~5.
t=2362 S.2 | 
t=2362 S.2 | Next action: wait via an Agent0/other safe command only if needed until Agent1 process finishes, then immediately deposit Agent1 FuelRod using the actual depositable output slot (expected slot1) to restore Power

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=21 A1 observe() -> ok +8t [T 19.50 P 24.17 B 19.77]
t=27 A1 move_to(target_zone=3) -> pending +6t [T 19.33 P 23.90 B 19.69]
t=34 A0 move_to(target_zone=1) -> pending +6t [T 19.16 P 23.62 B 19.61]
t=43 A1 observe() -> ok +8t [T 18.97 P 23.31 B 19.53]
t=51 A1 gather(resource_node=10) -> started +8t [T 18.75 P 22.95 B 19.43]
t=62 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=27) [T 18.49 P 22.52 B 19.30]
t=75 A1 gather(resource_node=10) -> started +12t STALE(ended,age=23) [T 18.18 P 22.01 B 19.16]
t=83 A0 gather(resource_node=7) -> started +7t STALE(ended,age=20) [T 17.98 P 21.69 B 19.07]
t=96 A1 gather(resource_node=10) -> started +12t STALE(ended,age=20) [T 17.67 P 21.18 B 18.93]
t=105 A0 gather(resource_node=7) -> started +8t STALE(ended,age=21) [T 17.46 P 20.83 B 18.83]
t=115 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 17.22 P 20.43 B 18.72]
t=123 A0 gather(resource_node=7) -> started +7t STALE(ended,age=17) [T 17.02 P 20.12 B 18.63]
t=133 A1 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=17) [T 16.78 P 19.73 B 18.52]
t=143 A1 move_to(target_zone=0) -> pending +9t [T 16.54 P 19.33 B 18.41]
t=153 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 16.30 P 18.94 B 18.30]
t=168 A1 process(input_slot=0,station=1) -> failed_precondition valid=false +14t STALE(arrival_bet,age=24) [T 15.94 P 18.35 B 18.13]
t=179 A1 process(input_slot=0,station=0) -> started +10t [T 15.68 P 17.92 B 18.01]
t=192 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=38) [T 15.37 P 17.40 B 17.87]
t=204 A1 observe() -> ok +11t [T 15.10 P 16.97 B 17.75]
t=215 A1 deposit(target=0,slot=0) -> success +11t [T 14.82 P 19.50 B 17.62]
t=225 A1 process(input_slot=1,station=0) -> started +9t [T 14.58 P 19.10 B 17.51]
t=235 A0 observe() -> ok +9t [T 14.36 P 18.75 B 17.41]
t=243 A0 deposit(target=0,slot=0) -> success +8t [T 17.14 P 18.40 B 17.31]
t=262 A0 process(input_slot=1,station=0) -> started +18t [T 16.69 P 17.65 B 17.10]
t=274 A1 observe() -> ok +11t [T 16.42 P 17.22 B 16.98]
t=282 A1 deposit(target=0,slot=0) -> success +8t [T 16.21 P 19.86 B 16.88]
t=304 A1 process(input_slot=2,station=0) -> started +21t [T 15.68 P 19.00 B 16.63]
t=315 A0 observe() -> ok +10t [T 15.44 P 18.60 B 16.52]
t=324 A0 deposit(target=0,slot=0) -> success +9t [T 18.20 P 18.21 B 16.41]
t=336 A0 process(input_slot=2,station=0) -> started +11t [T 17.91 P 17.74 B 16.28]
t=347 A1 observe() -> ok +10t [T 17.67 P 17.34 B 16.17]
t=358 A1 deposit(target=0,slot=0) -> success +11t [T 17.38 P 19.87 B 16.04]
t=370 A1 process(input_slot=3,station=0) -> started +11t [T 17.10 P 19.40 B 15.90]
t=380 A0 observe() -> ok +9t [T 16.88 P 19.04 B 15.80]
t=390 A0 deposit(target=0,slot=0) -> success +10t [T 19.62 P 18.61 B 15.68]
t=404 A0 move_to(target_zone=1) -> pending +13t [T 19.28 P 18.06 B 15.53]
t=423 A1 observe() -> ok +18t [T 18.85 P 17.35 B 15.33]
t=438 A1 deposit(target=0,slot=0) -> success +15t [T 18.46 P 19.72 B 15.15]
t=452 A1 move_to(target_zone=3) -> pending +13t [T 18.13 P 19.17 B 15.00]
t=465 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=60) [T 17.82 P 18.66 B 14.86]
t=479 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=26) [T 17.48 P 18.11 B 14.70]
t=492 A0 gather(resource_node=8) -> started +12t STALE(ended,age=26) [T 17.17 P 17.60 B 14.56]
t=506 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 16.83 P 17.04 B 14.40]
t=520 A0 gather(resource_node=8) -> started +13t STALE(ended,age=27) [T 16.50 P 16.49 B 14.25]
t=530 A1 gather(resource_node=10) -> started +9t STALE(ended,age=23) [T 16.26 P 16.10 B 14.14]
t=542 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 15.97 P 15.63 B 14.01]
t=555 A1 gather(resource_node=10) -> started +12t STALE(ended,age=24) [T 15.66 P 15.12 B 13.86]
t=572 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 15.25 P 14.45 B 13.67]
t=584 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=41) [T 14.96 P 13.97 B 13.54]
t=597 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 14.65 P 13.46 B 13.40]
t=611 A0 observe() -> ok +13t [T 14.34 P 12.95 B 13.25]
t=623 A0 deposit(target=0,slot=0) -> success +12t [T 14.02 P 12.44 B 15.11]
t=637 A0 process(input_slot=1,station=0) -> started +13t [T 13.69 P 11.89 B 14.96]
t=651 A1 observe() -> ok +13t [T 13.38 P 11.38 B 14.81]
t=664 A1 deposit(target=0,slot=0) -> success +13t [T 13.04 P 13.83 B 14.66]
t=687 A1 process(input_slot=1,station=0) -> started +22t [T 12.49 P 12.92 B 14.40]
t=700 A0 observe() -> ok +12t [T 12.20 P 12.45 B 14.27]
t=714 A0 deposit(target=0,slot=0) -> success +14t [T 11.84 P 11.86 B 16.11]
t=728 A0 process(input_slot=3,station=0) -> started +13t [T 11.50 P 11.31 B 15.95]
t=742 A1 observe() -> ok +13t [T 11.19 P 10.79 B 15.81]
t=753 A1 deposit(target=0,slot=0) -> success +11t [T 10.90 P 13.32 B 15.68]
t=766 A1 process(input_slot=2,station=0) -> started +12t [T 10.59 P 12.81 B 15.53]
t=778 A0 observe() -> ok +11t [T 10.33 P 12.38 B 15.41]
t=792 A0 deposit(target=0,slot=0) -> success +14t [T 12.97 P 11.79 B 15.25]
t=806 A0 process(input_slot=2,station=0) -> started +13t [T 12.63 P 11.24 B 15.09]
t=820 A1 observe() -> ok +13t [T 12.32 P 10.72 B 14.95]
t=831 A1 deposit(target=0,slot=0) -> success +11t [T 12.03 P 13.25 B 14.81]
t=851 A1 process(input_slot=3,station=0) -> started +19t [T 11.55 P 12.47 B 14.59]
t=866 A0 observe() -> ok +14t [T 11.22 P 11.91 B 14.44]
t=877 A0 deposit(target=0,slot=0) -> success +11t [T 10.93 P 11.44 B 16.31]
t=890 A0 move_to(target_zone=1) -> pending +12t [T 10.62 P 10.93 B 16.16]
t=905 A1 observe() -> ok +14t [T 10.28 P 10.38 B 16.01]
t=917 A1 deposit(target=0,slot=0) -> success +12t [T 9.97 P 12.87 B 15.87]
t=931 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=40) [T 9.63 P 12.32 B 15.71]
t=945 A1 move_to(target_zone=3) -> pending +13t [T 9.30 P 11.77 B 15.56]
t=957 A0 gather(resource_node=7) -> started +11t STALE(ended,age=25) [T 9.01 P 11.29 B 15.42]
t=969 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 8.72 P 10.82 B 15.29]
t=982 A0 gather(resource_node=7) -> started +12t STALE(ended,age=24) [T 8.41 P 10.31 B 15.15]
t=1017 A1 gather(resource_node=10) -> started +34t STALE(ended,age=47) [T 7.57 P 8.93 B 14.76]
t=1036 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=53) [T 7.11 P 8.18 B 14.55]
t=1055 A1 gather(resource_node=10) -> started +18t STALE(ended,age=37) [T 6.66 P 7.44 B 14.34]
t=1071 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=34) [T 6.27 P 6.81 B 14.17]
t=1084 A1 gather(resource_node=10) -> started +12t STALE(ended,age=28) [T 5.96 P 6.29 B 14.02]
t=1157 A0 deposit(target=0,slot=3) -> success +7t STALE(ended,age=85) [T 7.21 P 3.42 B 13.22]
t=1175 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=90) [T 6.78 P 2.71 B 13.02]
t=1184 A0 process(input_slot=1,station=0) -> started +8t [T 6.56 P 2.36 B 12.92]
t=1198 A1 move_to(target_zone=0) -> success +13t STALE(ended,age=22) [T 6.22 P 1.81 B 12.76]
t=1208 A1 process(input_slot=0,station=0) -> started +9t [T 5.98 P 1.41 B 12.65]
t=1219 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=34) [T 5.72 P 0.98 B 12.53]
t=1231 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 5.43 P 3.51 B 12.40]
t=1241 A0 deposit(target=0,slot=0) -> success +9t [T 8.19 P 3.11 B 12.29]
t=1251 A1 process(input_slot=1,station=0) -> started +9t [T 7.95 P 2.72 B 12.18]
t=1268 A0 process(input_slot=2,station=0) -> started +16t [T 7.54 P 2.05 B 11.99]
t=1277 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +8t STALE(ended,age=25) [T 7.33 P 1.70 B 11.89]
t=1287 A1 deposit(target=0,slot=0) -> success +9t [T 7.09 P 4.30 B 11.78]
t=1298 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=29) [T 9.82 P 3.87 B 11.66]
t=1310 A1 process(input_slot=2,station=0) -> started +11t [T 9.54 P 3.40 B 11.53]
t=1324 A0 move_to(target_zone=1) -> pending +13t [T 9.20 P 2.85 B 11.37]
t=1334 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 8.96 P 5.45 B 11.26]
t=1344 A1 process(input_slot=3,station=0) -> started +9t [T 8.72 P 5.06 B 11.15]
t=1359 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=34) [T 8.36 P 4.47 B 10.99]
t=1370 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=25) [T 8.10 P 7.04 B 10.86]
t=1382 A0 gather(resource_node=8) -> started +11t STALE(ended,age=22) [T 7.81 P 6.57 B 10.73]
t=1392 A1 move_to(target_zone=3) -> pending +9t [T 7.57 P 6.17 B 10.62]
t=1402 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 7.33 P 5.78 B 10.51]
t=1412 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 7.09 P 5.38 B 10.40]
t=1423 A0 gather(resource_node=7) -> started +10t STALE(ended,age=20) [T 6.82 P 4.95 B 10.28]
t=1434 A1 gather(resource_node=10) -> started +10t STALE(ended,age=21) [T 6.56 P 4.52 B 10.16]
t=1446 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=22) [T 6.27 P 4.05 B 10.03]
t=1458 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 5.98 P 3.57 B 9.89]
t=1479 A0 process(input_slot=3,station=0) -> started +20t STALE(arrival_bet,age=32) [T 5.48 P 2.75 B 9.66]
t=1491 A1 gather(resource_node=10) -> started +11t STALE(ended,age=32) [T 5.19 P 2.27 B 9.53]
t=1503 A0 deposit(target=0,slot=3) -> success +11t STALE(ended,age=23) [T 7.90 P 1.80 B 9.40]
t=1514 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 7.64 P 1.37 B 9.27]
t=1540 A0 process(input_slot=0,station=0) -> started +25t [T 7.02 P 0.35 B 8.99]
t=1556 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=41) [T 6.63 P 0.00 B 8.81]
t=1575 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=34) [T 6.18 P 0.00 B 8.60]
t=1592 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=35) [T 5.77 P 2.96 B 8.41]
t=1604 A0 deposit(target=0,slot=3) -> success +11t [T 5.48 P 2.49 B 10.28]
t=1618 A1 process(input_slot=1,station=0) -> started +13t [T 5.14 P 1.94 B 10.13]
t=1633 A0 process(input_slot=1,station=0) -> started +14t [T 4.78 P 1.35 B 9.96]
t=1652 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=33) [T 4.33 P 3.60 B 9.75]
t=1672 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=38) [T 3.85 P 2.81 B 11.53]
t=1688 A0 move_to(target_zone=1) -> pending +15t [T 3.46 P 2.18 B 11.35]
t=1701 A1 process(input_slot=2,station=0) -> started +12t [T 3.15 P 1.67 B 11.21]
t=1714 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 2.84 P 1.16 B 11.07]
t=1727 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 2.53 P 3.65 B 10.92]
t=1740 A0 gather(resource_node=7) -> started +12t STALE(ended,age=25) [T 2.22 P 3.14 B 10.78]
t=1753 A0 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 1.90 P 2.62 B 10.64]
t=1765 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 1.62 P 2.15 B 10.50]
t=1778 A1 process(input_slot=3,station=0) -> started +12t [T 1.30 P 1.64 B 10.36]
t=1793 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.94 P 1.05 B 10.19]
t=1806 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=27) [T 0.63 P 3.54 B 10.05]
t=1829 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=35) [T 3.08 P 2.63 B 9.80]
t=1845 A0 process(input_slot=1,station=0) -> started +15t [T 2.70 P 2.00 B 9.62]
t=1861 A1 move_to(target_zone=3) -> pending +15t [T 2.31 P 1.37 B 9.44]
t=1875 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=29) [T 4.98 P 0.82 B 9.29]
t=1893 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=31) [T 4.54 P 0.11 B 9.09]
t=1910 A0 process(input_slot=3,station=0) -> started +16t [T 4.14 P 0.00 B 8.90]
t=1924 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=30) [T 3.80 P 0.00 B 8.75]
t=1936 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 6.51 P 0.00 B 8.62]
t=1950 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 6.18 P 0.00 B 8.46]
t=1965 A0 move_to(target_zone=1) -> pending +14t [T 5.82 P 0.00 B 8.30]
t=1979 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=28) [T 5.48 P 0.00 B 8.14]
t=1991 A1 deposit(target=0,slot=1) -> success +11t [T 5.19 P 2.96 B 8.01]
t=2006 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=40) [T 4.83 P 2.37 B 7.84]
t=2023 A1 move_to(target_zone=3) -> pending +16t [T 4.42 P 1.70 B 7.66]
t=2036 A0 gather(resource_node=7) -> started +12t STALE(ended,age=29) [T 4.11 P 1.19 B 7.51]
t=2050 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=26) [T 3.78 P 0.64 B 7.36]
t=2065 A0 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 3.42 P 0.05 B 7.19]
t=2078 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=27) [T 3.10 P 0.00 B 7.05]
t=2090 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 2.82 P 0.00 B 6.92]
t=2112 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=33) [T 2.29 P 0.00 B 6.67]
t=2135 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=44) [T 1.74 P 0.00 B 6.42]
t=2154 A1 deposit(target=0,slot=1) -> success +18t STALE(ended,age=41) [T 1.28 P 2.96 B 6.21]
t=2169 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=33) [T 3.92 P 2.37 B 6.04]
t=2191 A1 move_to(target_zone=3) -> pending +21t [T 3.39 P 1.50 B 5.80]
t=2206 A0 process(input_slot=1,station=0) -> started +14t [T 3.03 P 0.91 B 5.64]
t=2223 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=31) [T 2.62 P 0.24 B 5.45]
t=2238 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=31) [T 5.26 P 0.00 B 5.28]
t=2251 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=27) [T 4.95 P 0.00 B 5.14]
t=2267 A0 process(input_slot=2,station=0) -> started +15t [T 4.57 P 0.00 B 4.96]
t=2282 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=30) [T 4.21 P 0.00 B 4.80]
t=2379 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=111) [T 1.88 P 0.00 B 5.73]
t=2392 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=109) [T 1.57 P 2.96 B 5.58]
t=2412 A0 process(input_slot=3,station=0) -> started +19t [T 1.09 P 2.17 B 5.36]
t=2421 A1 move_to(target_zone=3) -> pending +8t [T 0.87 P 1.82 B 5.26]
t=2430 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 3.66 P 1.46 B 5.16]
t=2442 A0 move_to(target_zone=1) -> pending +11t [T 3.37 P 0.99 B 5.03]
t=2453 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=31) [T 3.10 P 0.56 B 4.91]
t=2476 A1 observe() -> ok +22t [T 2.58 P 0.00 B 4.67]
t=2487 A1 move_to(target_zone=0) -> pending +11t [T 2.29 P 0.00 B 4.53]
t=2498 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=55) [T 2.02 P 0.00 B 4.41]
t=2511 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=23) [T 1.71 P 0.00 B 4.27]
t=2526 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=27) [T 1.35 P 0.00 B 4.10]
t=2539 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=27) [T 1.04 P 2.96 B 3.96]
t=2556 A1 move_to(target_zone=3) -> pending +16t [T 0.63 P 2.29 B 3.77]
t=2572 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=45) [T 0.25 P 1.66 B 3.59]
t=2590 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=33) [T 0.00 P 0.95 B 3.40]
t=2605 A0 deposit(target=0,slot=1) -> success +14t STALE(ended,age=32) [T 2.98 P 0.36 B 3.23]
t=2621 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 2.59 P 0.00 B 3.05]
t=2637 A0 move_to(target_zone=1) -> pending +15t [T 2.21 P 0.00 B 2.88]
t=2649 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=27) [T 1.92 P 0.00 B 2.74]
t=2661 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=23) [T 1.63 P 0.00 B 2.61]
t=2692 A1 deposit(target=0,slot=1) -> success +30t STALE(ended,age=42) [T 0.89 P 2.96 B 2.27]
t=2715 A0 gather(resource_node=7) -> started +22t STALE(ended,age=53) [T 0.34 P 2.06 B 2.02]
t=2726 A1 move_to(target_zone=3) -> pending +10t [T 0.07 P 1.62 B 1.89]
t=2736 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 0.00 P 1.23 B 1.78]
t=2748 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=21) [T 0.00 P 0.76 B 1.65]
t=2779 A0 process(input_slot=1,station=0) -> started +30t STALE(arrival_bet,age=42) [T 0.00 P 0.00 B 1.31]
