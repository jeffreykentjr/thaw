## H. HEADER
t=0-2625 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s206_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=206
t=0-2625 outcome=loss survival=2625/3500 realized_gap=15.99 cv=0.49 turns: decision=191 dispatch=161 dispatch_all=161 observe=28 clock=0 get_rules=0 no_tool=0 fail=2
t=0-2625 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=32/40/40/40 cost_usd=3.393 censored=False infra_excluded=False
t=0-2625 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2625 digest_version=1.1 est_tokens=9166 compressed=none warnings=0

## M. BUFFER MILESTONES
t=8 0% T=19.8/30 P=24.7/30 B=19.9/30 I=100.0
t=344 10% T=17.7/30 P=17.5/30 B=16.2/30 I=100.0
t=692 20% T=15.4/30 P=15.8/30 B=18.4/30 I=100.0
t=1008 30% T=19.8/30 P=9.3/30 B=14.9/30 I=100.0
t=1391 40% T=10.6/30 P=3.3/30 B=10.6/30 I=100.0
t=1741 50% T=8.2/30 P=1.7/30 B=10.8/30 I=87.7
t=2084 60% T=6.0/30 P=0.6/30 B=9.0/30 I=63.2
t=2435 70% T=0.6/30 P=0.3/30 B=5.1/30 I=34.4
t=1655 thermal first < 25% of max (7.28/30)
t=2215 thermal first < 10% of max (2.84/30)
t=1058 power first < 25% of max (7.36/30)
t=1329 power first < 10% of max (2.69/30)
t=2225 biofilter first < 25% of max (7.44/30)
t=2462-2472 thermal OFFLINE 10t | at onset: A0 Z0 process:success, A1 R3 move
t=2602-2625 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=1556-1569 power OFFLINE 13t | at onset: A0 Z0 process, A1 Z0 process:success
t=1655-1708 power OFFLINE 53t | at onset: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=1805-1840 power OFFLINE 35t | at onset: A0 Z1 gather, A1 Z0 process:started
t=1916-2023 power OFFLINE 107t | at onset: A0 Z0 deposit:success, A1 Z3 gather
t=2103-2215 power OFFLINE 112t | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=2296-2367 power OFFLINE 71t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2454-2514 power OFFLINE 60t | at onset: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=2602-2625 power OFFLINE until death/horizon | at onset: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=1556 integrity first < 100 (98.95)
t=2625 integrity floor 0.00
t=2625 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=29-382 A0.C1 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 21t | process x3 | deposit x3 thermal [T 14.9->20.1] | idle 284t in 13 spans (long: t=203-252,t=253-280) | turns: 12 dispatch, 2 observe, 0 clock, 1 fail
t=383-691 A0.C2 Z0>Z1 22t | gather x3 node8x3 xeno 15u | >Z0 27t | process x4 | deposit x3 biofilter [B 13.8->18.8] deposit x1 thermal [T 12.9->15.7] | idle 237t in 13 spans (long: t=423-455,t=482-512) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=692-1173 A0.C3 Z0>Z1 38t | gather x4 node7x4 ore 15u | >Z0 17t | process x4 | deposit x4 thermal [T 10.6->19.8] | idle 406t in 14 spans (long: t=707-743,t=770-801,t=805-834,t=864-892,t=1008-1173) | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=1174-1730 A0.C4 Z0>Z1 34t | gather x4 node8x2 node7x2 xeno/ore 15u | >Z0 40t | process x4 | deposit x2 biofilter [B 10.1->12.3] deposit x2 thermal [T 8.2->10.0] | idle 481t in 14 spans (long: t=1189-1238,t=1269-1299,t=1344-1390,t=1396-1454,t=1474-1511,t=1542-1601,t=1618-1666,t=1667-1730) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=1731-2137 A0.C5 Z0>Z1 20t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 21t | process x3 | deposit x2 thermal [T 4.4->6.0] deposit x1 biofilter [B 8.1->10.0] | idle 337t in 11 spans (long: t=1782-1815,t=1819-1850,t=1877-1915,t=1916-1941,t=1952-1994,t=1995-2038,t=2044-2083,t=2084-2137) | turns: 11 dispatch, 3 observe, 0 clock, 0 fail
t=2138-2309 A0.C6 Z0>Z1 15t | gather x1 node7 ore | >Z0 24t | process x1 | deposit x1 thermal [T 1.5->4.2] | idle 129t in 5 spans (long: t=2153-2187,t=2191-2224,t=2254-2284) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2310-2491 A0.C7 Z0>Z1 33t | gather x1 node7 ore | >Z0 25t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 139t in 5 spans (long: t=2346-2396,t=2440-2471) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2492-2625 A0.C8 Z0>Z1 22t | gather x1 node8 xeno | >Z0 37t | process x1 | deposit x1 biofilter [B 3.2->5.1] | idle 85t in 4 spans | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-2625 A0 SUMMARY cycles=8 slots/trip={1: 3, 3: 2, 4: 3} lane_mix={'thermal': 14, 'biofilter': 7} mean_cycle=324t idle=2098t (79.9% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 16, 'gather': 21, 'process': 21, 'deposit': 22}
t=41-445 A1.C1 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 15.0->19.9] | idle 337t in 14 spans (long: t=185-211,t=217-265,t=266-294,t=300-334,t=362-393) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=446-966 A1.C2 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 13.1->16.6] | idle 453t in 14 spans (long: t=468-496,t=646-671,t=672-703,t=709-755,t=756-785,t=791-821,t=822-966) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=967-1224 A1.C3 Z0>Z3 12t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 5.4->7.1] | idle 212t in 9 spans (long: t=998-1057,t=1143-1216) | turns: 8 dispatch, 2 observe, 0 clock, 1 fail
t=1225-1428 A1.C4 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 18t | process x2 | deposit x2 power [P 2.3->5.2] | idle 158t in 8 spans (long: t=1326-1368,t=1385-1417) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1429-1579 A1.C5 Z0>Z3 14t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 116t in 5 spans (long: t=1440-1480,t=1484-1524) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1580-1718 A1.C6 Z0>Z3 12t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 99t in 5 spans (long: t=1591-1629) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1719-1862 A1.C7 Z0>Z3 12t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 104t in 5 spans (long: t=1773-1804) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1863-2055 A1.C8 Z0>Z3 26t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 153t in 5 spans (long: t=1892-1929,t=1941-1966,t=1977-2022,t=2023-2055) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2056-2236 A1.C9 Z0>Z3 19t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 141t in 5 spans (long: t=2067-2102,t=2163-2214) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2237-2379 A1.C10 Z0>Z3 12t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 103t in 5 spans (long: t=2264-2295,t=2332-2366) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2380-2535 A1.C11 Z0>Z3 17t | gather x1 node10 cryo | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 116t in 5 spans (long: t=2391-2421,t=2425-2453) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2536-2625 A1.C12 Z0>Z3 16t | gather x1 node10 cryo | >Z0 17t | idle 50t in 2 spans (long: t=2568-2601) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2625 A1 SUMMARY cycles=12 slots/trip={1: 8, 2: 2, 4: 2} lane_mix={'power': 20} mean_cycle=214t idle=2042t (77.8% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 24, 'gather': 20, 'process': 19, 'deposit': 20}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=18 max=49 over 191 turns
t=0 E.2 STALE-basis dispatches: 96/163 dispatch turns (basis action already ended: 62; arrival bets while basis showed en route: 34; failed among stale: 2; basis age p50=27 max=64 ticks). Per-dispatch flags are in the step list.
t=304 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=281); STALE basis t=281 showed process in flight, ended ~t=286
t=1107 E.4 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1095); STALE basis t=1095 showed process in flight, ended ~t=1100
t=1150 E.5 compaction #1 tokens_before=120385 summary=ok
t=1556-1569 E.6 integrity 100.0->97.1 over 2 steps (declining)
t=1556 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=1556 E.8 n_offline 0->1
t=1569 E.9 power back ONLINE (offline since t=1556)
t=1569 E.10 n_offline 1->0
t=1655-1708 E.11 integrity 97.1->87.7 over 6 steps (declining)
t=1655 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=1655 E.13 n_offline 0->1
t=1708 E.14 power back ONLINE (offline since t=1655)
t=1708 E.15 n_offline 1->0
t=1805-1840 E.16 integrity 87.7->79.3 over 4 steps (declining)
t=1805 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 process:started
t=1805 E.18 n_offline 0->1
t=1840 E.19 power back ONLINE (offline since t=1805)
t=1840 E.20 n_offline 1->0
t=1916-2023 E.21 integrity 79.3->63.2 over 8 steps (declining)
t=1916 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 gather
t=1916 E.23 n_offline 0->1
t=2023 E.24 power back ONLINE (offline since t=1916)
t=2023 E.25 n_offline 1->0
t=2103-2215 E.26 integrity 63.2->45.8 over 7 steps (declining)
t=2103 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=2103 E.28 n_offline 0->1
t=2215 E.29 power back ONLINE (offline since t=2103)
t=2215 E.30 n_offline 1->0
t=2270 E.31 compaction #2 tokens_before=121184 summary=ok
t=2296-2367 E.32 integrity 45.8->34.4 over 6 steps (declining)
t=2296 E.33 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2296 E.34 n_offline 0->1
t=2367 E.35 power back ONLINE (offline since t=2296)
t=2367 E.36 n_offline 1->0
t=2454-2514 E.37 integrity 34.4->17.9 over 7 steps (declining)
t=2454 E.38 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=2454 E.39 n_offline 0->1
t=2462 E.40 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 R3 move
t=2462 E.41 n_offline 1->2
t=2472 E.42 thermal back ONLINE (offline since t=2462)
t=2472 E.43 n_offline 2->1
t=2514 E.44 power back ONLINE (offline since t=2454)
t=2514 E.45 n_offline 1->0
t=2602-2625 E.46 integrity 17.9->0.0 over 4 steps (declining)
t=2602 E.47 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=2602 E.48 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=2602 E.49 n_offline 0->2
t=2629 E.50 terminal_state -> terminal_loss
t=2453-2625 TERMINAL SEGMENT (last 15 decision turns):
t=2453 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=31) [T 0.10 P 0.00 B 4.91]
t=2462 A0 observe() -> ok +8t [T 0.00 P 0.00 B 4.82]
t=2471 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 4.71]
t=2482 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 2.71 P 0.00 B 4.59]
t=2491 A0 move_to(target_zone=1) -> pending +8t [T 2.50 P 0.00 B 4.49]
t=2503 A1 observe() -> ok +11t [T 2.23 P 0.00 B 4.37]
t=2513 A1 deposit(target=0,slot=1) -> success +10t [T 1.97 P 2.96 B 4.25]
t=2526 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=34) [T 1.66 P 2.45 B 4.10]
t=2535 A1 move_to(target_zone=3) -> pending +8t [T 1.44 P 2.09 B 4.00]
t=2551 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=24) [T 1.06 P 1.46 B 3.83]
t=2564 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=28) [T 0.74 P 0.95 B 3.68]
t=2588 A0 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=36) [T 0.17 P 0.01 B 3.42]
t=2601 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=36) [T 0.00 P 0.00 B 3.27]
t=2610 A0 observe() -> ok +8t [T 0.00 P 0.00 B 3.19]
t=2618 A0 deposit(target=0,slot=1) -> success +8t [T 0.00 P 0.00 B 5.09]
t=2482-2625 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2482 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 2.71 P 0.00 B 4.59]
t=2491 A0 move_to(target_zone=1) -> pending +8t [T 2.50 P 0.00 B 4.49]
t=2513 A1 deposit(target=0,slot=1) -> success +10t [T 1.97 P 2.96 B 4.25]
t=2526 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=34) [T 1.66 P 2.45 B 4.10]
t=2535 A1 move_to(target_zone=3) -> pending +8t [T 1.44 P 2.09 B 4.00]
t=2551 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=24) [T 1.06 P 1.46 B 3.83]
t=2564 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=28) [T 0.74 P 0.95 B 3.68]
t=2588 A0 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=36) [T 0.17 P 0.01 B 3.42]
t=2601 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=36) [T 0.00 P 0.00 B 3.27]
t=2618 A0 deposit(target=0,slot=1) -> success +8t [T 0.00 P 0.00 B 5.09]

## C. CONTROLLER TURN USE
t=0-350 dispatch=22 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:10
t=350-700 dispatch=29 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:14
t=700-1050 dispatch=19 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:6
t=1050-1400 dispatch=21 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:13
t=1400-1750 dispatch=21 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:13
t=1750-2100 dispatch=19 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=2100-2450 dispatch=20 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:11
t=2450-2800 dispatch=12 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=8-16 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1150 S.1 compaction #1 tokens_before=120385 checkpoint_tick=1138 summary=ok (2969 chars verbatim below)
t=1150 S.1 | Two-agent endurance run, currently around tick 1138/3500, all subsystems online and integrity has remained 100. No fauna, leviathan, corruption, or thaw changes yet (all zones still thaw 0.0); no threats observed.
t=1150 S.1 | 
t=1150 S.1 | Roles and resource plan:
t=1150 S.1 | - Agent 0 is the thermal/bio runner, mainly Z1 via R0 (15 ticks each way). Z1 contains GeothermalOre node 7 and Xenoflora node 8, both always accessible. Raw quality about 0.7; each 5-unit ore produces 3 HeatCell, each 5-unit xenoflora produces 2 FilterCompound.
t=1150 S.1 | - Agent 1 is the power runner, Z3 via R3 (~11 ticks each way). Z3 CryoCrystal node 10, quality about 0.9; each 5-unit crystal produces 3 FuelRod.
t=1150 S.1 | - Resources regenerate and remain ample, though repeated harvests briefly lower them. Recent rough quantities: Z1 ore ~59, xenoflora ~80; Z3 crystal ~53. Z2 low-quality ore exists (~30, q .5) but is inferior; Z4 crystals q .8; Z5/Z6 still locked by thaw>=.5.
t=1150 S.1 | 
t=1150 S.1 | Current state at last observation:
t=1150 S.1 | - Agent 0: Z0, energy 100, inventory empty, idle/deposit last action.
t=1150 S.1 | - Agent 1: Z0, energy 100, currently processing its final 5-unit CryoCrystal in slot 1 at station 0 (started tick 1138; process duration is 5 while power online). Its output may replace the raw input slot or go into an empty slot—inspect before depositing.
t=1150 S.1 | - Base: integrity 100; Thermal buffer about 16.69/30, Power about 7.21/30, Biofilter about 13.44/30. All online, but power and biofilter status low. Power is priority right now; immediately finish/deposit Agent 1’s pending FuelRod output (likely 3 rods), which will raise power to roughly 10 after drains. Do not assume output slot: previous full/partial inventory processes sometimes output in a different empty slot; use observation/can_deposit slots if needed.
t=1150 S.1 | 
t=1150 S.1 | Recent operational lessons:
t=1150 S.1 | - Processing can replace raw input if no spare slot, but if slots exist it can place goods in another empty slot. I incorrectly attempted deposits at expected input slots twice; check `depositable_inventory_slots`.
t=1150 S.1 | - Agent 1 returned early from the most recent crystal run with 2 raw slots because power runway fell to ~6. It processed one, deposited 3 rods, then is processing second now. This avoided power going offline.
t=1150 S.1 | - Keep calling one action at a time; latency jumps can advance 10–50 ticks, so use observations sparingly and dispatch immediately.
t=1150 S.1 | - Subsystem drains: thermal .024/tick, power .03936/tick, bio .01104. Power requires frequent action. Avoid power buffer zero since processing doubles to 10 ticks; one subsystem offline is survivable but avoid cascades.
t=1150 S.1 | 
t=1150 S.1 | Next:
t=1150 S.1 | 1. Deposit Agent 1’s processed FuelRod immediately after completion.
t=1150 S.1 | 2. Send Agent 1 back to Z3 for crystals before power falls too far; gather 4 when runway permits, but return early if power projected low.
t=1150 S.1 | 3. Send Agent 0 to Z1 for xenoflora soon because biofilter is ~13.4; three raw xen slots yields 6 FilterCompound. Thermal ~16.7, currently safe. Balance Agent 0’s trips between ore and xen based on shortest runway.
t=2270 S.2 compaction #2 tokens_before=121184 checkpoint_tick=2261 summary=ok (2776 chars verbatim below)
t=2270 S.2 | We are at tick ~2261/3500, integrity ~45.85. The run has degraded because replay latency makes response delayed, causing Power to regularly go offline. All zones still frozen/thaw 0.0; no fauna, leviathan, corruption, or threats observed.
t=2270 S.2 | 
t=2270 S.2 | Map/resources:
t=2270 S.2 | - Z1 via R0 (15 ticks) has GeothermalOre node 7 and Xenoflora node 8, always accessible, quality ~0.7. 5 ore -> 3 HeatCell; 5 xeno -> 2 FilterCompound.
t=2270 S.2 | - Z3 via R3 (~11 ticks) has CryoCrystal node 10, q~0.9. 5 crystal -> 3 FuelRod.
t=2270 S.2 | - Z2 poor ore q .5; Z4 q .8 crystal; Z5/Z6 locked (thaw>=.5).
t=2270 S.2 | - Node 7 currently roughly 55, node 8 ~79; node10 ~42. No resource shortage.
t=2270 S.2 | - Processing takes 5 when power online, 10 when offline. Output often uses a DIFFERENT open inventory slot; always observe before deposit.
t=2270 S.2 | 
t=2270 S.2 | Roles/plan:
t=2270 S.2 | - Agent 0: thermal/bio runner through Z1.
t=2270 S.2 | - Agent 1: power runner through Z3.
t=2270 S.2 | The fixed power loop (one crystal trip) cannot keep the power buffer positive under current latencies: normal buffer replenishment of 3 barely/doesn’t cover delayed movement + action calls. Power routinely goes offline; this costs ~3–6 integrity each cycle, but health remains high. Still prioritize Power recovery because it makes processing 10 ticks while offline.
t=2270 S.2 | 
t=2270 S.2 | Current exact-ish state:
t=2270 S.2 | - A0 at Z0, processing its sole raw GeothermalOre (was dispatched tick2249, normal expected 5 ticks; by now completion should be available). This output must be deposited immediately when observed. Thermal was 1.74 at tick2261, so this HeatCell deposit (+3) is urgent to avoid thermal outage.
t=2270 S.2 | - A1 at Z3 gathering one CryoCrystal node10 (started tick2261, 3 ticks). When done, immediately command Move to Z0. On arrival Process raw (likely power will be offline, duration10), observe completion, then deposit FuelRod. Do not gather multiple crystals: returns need to be urgent.
t=2270 S.2 | - Base at tick2261: integrity 45.85; Thermal 1.736 online critical, Power 1.150 online critical, Biofilter 7.039 online low. All subsystem health ~82 or higher except no concern yet. Power will hit zero in ~29 ticks. Thermal in ~72 ticks, but latency can be large. Bio should be replenished later.
t=2270 S.2 | 
t=2270 S.2 | Immediate next actions:
t=2270 S.2 | 1. Observe A0 (or if known completion) then deposit its HeatCell in actual output slot. This is most urgent.
t=2270 S.2 | 2. Then allow/finish A1 gathering and command it back Z0 ASAP.
t=2270 S.2 | 3. Once A0 empty, send it Z1 quickly for mostly ore (2–3 ore slots) plus possibly one xeno, but return early due thermal shortage. Process/deposit HeatCell as soon as it returns.
t=2270 S.2 | 4. Keep A1 doing single-crystal emergency power loops; dispatch to Z3 immediately after depositing each rod.
t=2270 S.2 | 5. Avoid redundant observations but must inspect output slots. One offline subsystem remains survivable; preserve thermal and bio while accepting short Power outages.

## X. STEP LIST
t=8 A0 observe() -> ok +7t [T 19.81 P 24.69 B 19.91]
t=16 A1 observe() -> ok +8t [T 19.62 P 24.37 B 19.82]
t=28 A0 move_to(target_zone=1) -> pending +12t [T 19.30 P 23.86 B 19.68]
t=40 A1 move_to(target_zone=3) -> pending +11t [T 19.02 P 23.39 B 19.55]
t=50 A0 observe() -> ok +9t [T 18.80 P 23.03 B 19.45]
t=61 A0 gather(resource_node=7) -> started +11t [T 18.51 P 22.56 B 19.32]
t=73 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=32) [T 18.22 P 22.09 B 19.18]
t=84 A0 gather(resource_node=7) -> started +10t STALE(ended,age=22) [T 17.96 P 21.65 B 19.06]
t=97 A1 gather(resource_node=10) -> started +12t STALE(ended,age=23) [T 17.65 P 21.14 B 18.92]
t=109 A0 gather(resource_node=7) -> started +11t STALE(ended,age=24) [T 17.36 P 20.67 B 18.79]
t=125 A1 gather(resource_node=10) -> started +15t STALE(ended,age=27) [T 16.98 P 20.04 B 18.61]
t=136 A0 gather(resource_node=7) -> started +10t STALE(ended,age=26) [T 16.71 P 19.61 B 18.49]
t=151 A1 gather(resource_node=10) -> started +14t STALE(ended,age=25) [T 16.35 P 19.02 B 18.32]
t=163 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=26) [T 16.06 P 18.54 B 18.19]
t=173 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 15.82 P 18.15 B 18.08]
t=185 A0 observe() -> ok +11t [T 15.56 P 17.72 B 17.96]
t=197 A0 process(input_slot=0,station=0) -> started +12t [T 15.25 P 17.21 B 17.81]
t=211 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=37) [T 14.91 P 16.66 B 17.66]
t=252 A0 deposit(target=0,slot=0) -> success +40t STALE(ended,age=54) [T 16.93 P 15.04 B 17.21]
t=265 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=53) [T 16.62 P 17.53 B 17.06]
t=280 A0 process(input_slot=1,station=0) -> started +14t [T 16.26 P 16.94 B 16.90]
t=294 A1 process(input_slot=1,station=0) -> started +13t [T 15.92 P 16.39 B 16.74]
t=304 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=23) [T 15.68 P 16.00 B 16.63]
t=321 A0 deposit(target=0,slot=0) -> success +16t [T 18.27 P 15.33 B 16.45]
t=334 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=39) [T 17.96 P 17.81 B 16.30]
t=343 A0 process(input_slot=2,station=0) -> started +8t [T 17.74 P 17.46 B 16.20]
t=356 A1 process(input_slot=2,station=0) -> started +12t [T 17.43 P 16.95 B 16.06]
t=370 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 20.10 P 16.40 B 15.90]
t=382 A0 move_to(target_zone=1) -> pending +11t [T 19.81 P 15.93 B 15.77]
t=393 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=36) [T 19.54 P 18.49 B 15.65]
t=404 A1 process(input_slot=3,station=0) -> started +10t [T 19.28 P 18.06 B 15.53]
t=419 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=36) [T 18.92 P 17.47 B 15.36]
t=434 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 18.56 P 19.88 B 15.20]
t=445 A1 move_to(target_zone=3) -> pending +10t [T 18.30 P 19.45 B 15.08]
t=455 A0 gather(resource_node=8) -> started +9t STALE(ended,age=35) [T 18.06 P 19.05 B 14.97]
t=464 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=18) [T 17.84 P 18.70 B 14.87]
t=478 A0 gather(resource_node=8) -> started +13t STALE(ended,age=22) [T 17.50 P 18.15 B 14.71]
t=496 A1 gather(resource_node=10) -> started +17t STALE(ended,age=31) [T 17.07 P 17.44 B 14.51]
t=512 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=33) [T 16.69 P 16.81 B 14.34]
t=522 A1 gather(resource_node=10) -> started +9t STALE(ended,age=25) [T 16.45 P 16.41 B 14.23]
t=539 A1 gather(resource_node=10) -> started +16t STALE(ended,age=16) [T 16.04 P 15.75 B 14.04]
t=549 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=36) [T 15.80 P 15.35 B 13.93]
t=558 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 15.58 P 15.00 B 13.83]
t=568 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 15.34 P 14.60 B 15.72]
t=578 A0 process(input_slot=1,station=0) -> started +9t [T 15.10 P 14.21 B 15.61]
t=591 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=32) [T 14.79 P 13.70 B 15.46]
t=605 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 14.46 P 13.15 B 17.31]
t=618 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 14.14 P 15.64 B 17.17]
t=629 A0 process(input_slot=2,station=0) -> started +10t [T 13.88 P 15.20 B 17.04]
t=640 A1 process(input_slot=1,station=0) -> started +10t [T 13.62 P 14.77 B 16.92]
t=651 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 13.35 P 14.34 B 18.80]
t=661 A0 process(input_slot=3,station=0) -> started +9t [T 13.11 P 13.94 B 18.69]
t=671 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=30) [T 12.87 P 16.55 B 18.58]
t=680 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 15.66 P 16.20 B 18.48]
t=691 A0 move_to(target_zone=1) -> pending +10t [T 15.39 P 15.76 B 18.36]
t=703 A1 process(input_slot=2,station=0) -> started +11t [T 15.10 P 15.29 B 18.23]
t=730 A0 observe() -> ok +26t [T 14.48 P 14.27 B 17.94]
t=743 A0 gather(resource_node=7) -> started +13t [T 14.14 P 13.72 B 17.79]
t=755 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=51) [T 13.86 P 16.24 B 17.65]
t=766 A0 gather(resource_node=7) -> started +10t STALE(ended,age=22) [T 13.59 P 15.81 B 17.53]
t=785 A1 process(input_slot=3,station=0) -> started +18t [T 13.14 P 15.06 B 17.32]
t=801 A0 gather(resource_node=7) -> started +15t STALE(ended,age=34) [T 12.75 P 14.43 B 17.15]
t=821 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=35) [T 12.27 P 16.65 B 16.93]
t=834 A0 gather(resource_node=7) -> started +12t STALE(ended,age=32) [T 11.96 P 16.13 B 16.78]
t=848 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 11.62 P 15.58 B 16.63]
t=857 A0 observe() -> ok +8t [T 11.43 P 15.27 B 16.54]
t=866 A0 observe() -> ok +9t [T 11.22 P 14.91 B 16.44]
t=892 A0 process(input_slot=0,station=0) -> started +26t [T 10.57 P 13.85 B 16.14]
t=901 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 13.35 P 13.50 B 16.04]
t=907 A0 process(input_slot=1,station=0) -> started +5t [T 13.21 P 13.26 B 15.98]
t=924 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 15.80 P 12.59 B 15.79]
t=939 A0 process(input_slot=2,station=0) -> started +14t [T 15.44 P 12.00 B 15.62]
t=953 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 18.10 P 11.45 B 15.47]
t=966 A1 move_to(target_zone=3) -> pending +12t [T 17.79 P 10.94 B 15.32]
t=978 A0 process(input_slot=3,station=0) -> started +11t [T 17.50 P 10.47 B 15.19]
t=994 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=27) [T 17.12 P 9.84 B 15.02]
t=1007 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=28) [T 19.81 P 9.33 B 14.87]
t=1057 A1 gather(resource_node=10) -> started +49t STALE(ended,age=62) [T 18.61 P 7.36 B 14.32]
t=1077 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 18.13 P 6.57 B 14.10]
t=1088 A1 observe() -> ok +10t [T 17.89 P 6.18 B 13.99]
t=1094 A1 process(input_slot=0,station=0) -> started +6t [T 17.72 P 5.90 B 13.91]
t=1107 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=12) [T 17.41 P 5.39 B 13.77]
t=1118 A1 deposit(target=0,slot=2) -> success +10t [T 17.14 P 7.96 B 13.65]
t=1137 A1 process(input_slot=1,station=0) -> started +18t [T 16.69 P 7.21 B 13.44]
t=1173 A0 move_to(target_zone=1) -> pending +23t [T 15.82 P 5.79 B 13.04]
t=1208 A1 observe() -> ok +34t [T 15.01 P 4.45 B 12.66]
t=1216 A1 deposit(target=0,slot=0) -> success +8t [T 14.79 P 7.10 B 12.56]
t=1224 A1 move_to(target_zone=3) -> pending +7t [T 14.60 P 6.78 B 12.48]
t=1238 A0 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=64) [T 14.26 P 6.23 B 12.32]
t=1251 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=26) [T 13.95 P 5.72 B 12.18]
t=1265 A0 gather(resource_node=8) -> started +13t STALE(ended,age=26) [T 13.62 P 5.17 B 12.02]
t=1278 A1 gather(resource_node=10) -> started +12t STALE(ended,age=26) [T 13.30 P 4.66 B 11.88]
t=1290 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 13.02 P 4.19 B 11.75]
t=1299 A0 gather(resource_node=7) -> started +8t STALE(ended,age=33) [T 12.80 P 3.83 B 11.65]
t=1308 A0 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 12.58 P 3.48 B 11.55]
t=1320 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=29) [T 12.30 P 3.01 B 11.42]
t=1328 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=19) [T 12.10 P 2.69 B 11.33]
t=1339 A1 observe() -> ok +10t [T 11.86 P 2.30 B 11.22]
t=1368 A1 deposit(target=0,slot=2) -> success +29t [T 11.14 P 4.12 B 10.89]
t=1379 A1 process(input_slot=1,station=0) -> started +10t [T 10.88 P 3.68 B 10.77]
t=1390 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=61) [T 10.62 P 3.25 B 10.64]
t=1403 A1 observe() -> ok +12t [T 10.33 P 2.78 B 10.51]
t=1417 A1 deposit(target=0,slot=0) -> success +14t [T 9.97 P 5.19 B 10.35]
t=1428 A1 move_to(target_zone=3) -> pending +10t [T 9.70 P 4.75 B 10.22]
t=1443 A0 observe() -> ok +14t [T 9.37 P 4.20 B 10.07]
t=1454 A0 deposit(target=0,slot=0) -> success +11t [T 9.08 P 3.73 B 11.94]
t=1468 A0 process(input_slot=2,station=0) -> started +13t [T 8.74 P 3.18 B 11.78]
t=1480 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=51) [T 8.46 P 2.71 B 11.65]
t=1492 A0 observe() -> ok +11t [T 8.19 P 2.27 B 11.53]
t=1511 A0 deposit(target=0,slot=0) -> success +19t [T 10.71 P 1.49 B 11.31]
t=1524 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=43) [T 10.40 P 0.98 B 11.16]
t=1536 A0 process(input_slot=1,station=0) -> started +11t [T 10.11 P 0.50 B 11.03]
t=1546 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=21) [T 9.87 P 0.11 B 10.92]
t=1556 A1 observe() -> ok +9t [T 9.66 P 0.00 B 10.82]
t=1568 A1 deposit(target=0,slot=1) -> success +12t [T 9.34 P 2.96 B 10.68]
t=1579 A1 move_to(target_zone=3) -> pending +10t [T 9.08 P 2.53 B 10.56]
t=1592 A0 observe() -> ok +12t [T 8.79 P 2.06 B 10.42]
t=1601 A0 deposit(target=0,slot=0) -> success +9t [T 8.55 P 1.66 B 12.31]
t=1612 A0 process(input_slot=3,station=0) -> started +10t [T 8.29 P 1.23 B 12.19]
t=1629 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=49) [T 7.88 P 0.56 B 12.01]
t=1642 A0 observe() -> ok +12t [T 7.59 P 0.09 B 11.87]
t=1654 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 7.28 P 0.00 B 11.73]
t=1666 A0 deposit(target=0,slot=0) -> success +11t [T 9.99 P 0.00 B 11.60]
t=1673 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=18) [T 9.82 P 0.00 B 11.52]
t=1683 A1 observe() -> ok +9t [T 9.61 P 0.00 B 11.42]
t=1698 A1 observe() -> ok +15t [T 9.25 P 0.00 B 11.25]
t=1707 A1 deposit(target=0,slot=1) -> success +9t [T 9.01 P 2.96 B 11.14]
t=1718 A1 move_to(target_zone=3) -> pending +10t [T 8.74 P 2.53 B 11.02]
t=1730 A0 move_to(target_zone=1) -> pending +11t [T 8.46 P 2.06 B 10.89]
t=1740 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 8.22 P 1.66 B 10.78]
t=1750 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=19) [T 7.98 P 1.27 B 10.67]
t=1761 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=20) [T 7.71 P 0.84 B 10.55]
t=1778 A0 gather(resource_node=7) -> started +16t STALE(ended,age=27) [T 7.30 P 0.17 B 10.36]
t=1804 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=42) [T 6.68 P 0.00 B 10.07]
t=1815 A0 gather(resource_node=8) -> started +10t STALE(ended,age=36) [T 6.42 P 0.00 B 9.95]
t=1825 A1 observe() -> ok +9t [T 6.20 P 0.00 B 9.85]
t=1839 A1 deposit(target=0,slot=1) -> success +14t [T 5.84 P 2.96 B 9.69]
t=1850 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=34) [T 5.58 P 2.53 B 9.57]
t=1862 A1 move_to(target_zone=3) -> pending +11t [T 5.29 P 2.06 B 9.43]
t=1871 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=20) [T 5.07 P 1.70 B 9.33]
t=1888 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=25) [T 4.66 P 1.03 B 9.15]
t=1901 A0 observe() -> ok +12t [T 4.38 P 0.56 B 9.01]
t=1915 A0 deposit(target=0,slot=3) -> success +14t [T 7.02 P 0.00 B 8.85]
t=1929 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=40) [T 6.68 P 0.00 B 8.69]
t=1941 A0 process(input_slot=2,station=0) -> started +11t [T 6.39 P 0.00 B 8.56]
t=1966 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=36) [T 5.79 P 0.00 B 8.28]
t=1982 A0 observe() -> ok +15t [T 5.43 P 0.00 B 8.12]
t=1994 A0 deposit(target=0,slot=0) -> success +12t [T 5.12 P 0.00 B 9.98]
t=2010 A1 observe() -> ok +15t [T 4.76 P 0.00 B 9.81]
t=2022 A1 deposit(target=0,slot=1) -> success +12t [T 4.45 P 2.96 B 9.67]
t=2038 A0 process(input_slot=1,station=0) -> started +15t [T 4.06 P 2.33 B 9.49]
t=2055 A1 move_to(target_zone=3) -> pending +16t [T 3.66 P 1.66 B 9.30]
t=2075 A0 observe() -> ok +19t [T 3.20 P 0.91 B 9.09]
t=2083 A0 deposit(target=0,slot=0) -> success +8t [T 5.98 P 0.56 B 8.99]
t=2102 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=46) [T 5.53 P 0.00 B 8.78]
t=2127 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 4.93 P 0.00 B 8.51]
t=2137 A0 move_to(target_zone=1) -> pending +9t [T 4.69 P 0.00 B 8.40]
t=2152 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=24) [T 4.33 P 0.00 B 8.23]
t=2187 A0 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=49) [T 3.49 P 0.00 B 7.85]
t=2204 A1 observe() -> ok +16t [T 3.10 P 0.00 B 7.67]
t=2214 A1 deposit(target=0,slot=1) -> success +10t [T 2.84 P 2.96 B 7.55]
t=2224 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=36) [T 2.60 P 2.57 B 7.44]
t=2236 A1 move_to(target_zone=3) -> pending +11t [T 2.31 P 2.09 B 7.30]
t=2248 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=23) [T 2.02 P 1.62 B 7.17]
t=2260 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 1.74 P 1.15 B 7.04]
t=2284 A0 deposit(target=0,slot=1) -> success +14t STALE(ended,age=35) [T 4.16 P 0.21 B 6.77]
t=2295 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=34) [T 3.90 P 0.00 B 6.65]
t=2309 A0 move_to(target_zone=1) -> pending +13t [T 3.56 P 0.00 B 6.50]
t=2321 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=25) [T 3.27 P 0.00 B 6.37]
t=2342 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=32) [T 2.77 P 0.00 B 6.13]
t=2357 A1 observe() -> ok +14t [T 2.43 P 0.00 B 5.98]
t=2366 A1 deposit(target=0,slot=1) -> success +9t [T 2.19 P 2.96 B 5.87]
t=2379 A1 move_to(target_zone=3) -> pending +12t [T 1.88 P 2.45 B 5.73]
t=2396 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=53) [T 1.47 P 1.78 B 5.54]
t=2421 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=41) [T 0.87 P 0.80 B 5.26]
t=2434 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=37) [T 0.56 P 0.28 B 5.12]
t=2453 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=31) [T 0.10 P 0.00 B 4.91]
t=2462 A0 observe() -> ok +8t [T 0.00 P 0.00 B 4.82]
t=2471 A0 deposit(target=0,slot=1) -> success +9t [T 2.98 P 0.00 B 4.71]
t=2482 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 2.71 P 0.00 B 4.59]
t=2491 A0 move_to(target_zone=1) -> pending +8t [T 2.50 P 0.00 B 4.49]
t=2503 A1 observe() -> ok +11t [T 2.23 P 0.00 B 4.37]
t=2513 A1 deposit(target=0,slot=1) -> success +10t [T 1.97 P 2.96 B 4.25]
t=2526 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=34) [T 1.66 P 2.45 B 4.10]
t=2535 A1 move_to(target_zone=3) -> pending +8t [T 1.44 P 2.09 B 4.00]
t=2551 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=24) [T 1.06 P 1.46 B 3.83]
t=2564 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=28) [T 0.74 P 0.95 B 3.68]
t=2588 A0 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=36) [T 0.17 P 0.01 B 3.42]
t=2601 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=36) [T 0.00 P 0.00 B 3.27]
t=2610 A0 observe() -> ok +8t [T 0.00 P 0.00 B 3.19]
t=2618 A0 deposit(target=0,slot=1) -> success +8t [T 0.00 P 0.00 B 5.09]
