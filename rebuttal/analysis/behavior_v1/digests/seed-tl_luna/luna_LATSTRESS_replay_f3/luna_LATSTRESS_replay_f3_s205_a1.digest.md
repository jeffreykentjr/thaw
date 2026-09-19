## H. HEADER
t=0-2165 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s205_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=205
t=0-2165 outcome=loss survival=2165/3500 realized_gap=18.23 cv=0.49 turns: decision=156 dispatch=106 dispatch_all=106 observe=39 clock=0 get_rules=0 no_tool=0 fail=11
t=0-2165 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=27/28/28/28 cost_usd=0.277 censored=False infra_excluded=False
t=0-2165 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2165 digest_version=1.1 est_tokens=6729 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=340 10% T=17.8/30 P=11.6/30 B=16.2/30 I=100.0
t=695 20% T=9.3/30 P=6.6/30 B=16.3/30 I=100.0
t=1042 30% T=13.0/30 P=0.0/30(OFF) B=12.5/30 I=73.1
t=1383 40% T=7.8/30 P=1.3/30 B=8.7/30 I=62.9
t=1737 50% T=5.3/30 P=5.7/30 B=4.8/30 I=38.3
t=2082 60% T=0.0/30 P=2.4/30 B=7.0/30 I=22.1
t=1276 thermal first < 25% of max (7.38/30)
t=1968 thermal first < 10% of max (2.77/30)
t=682 power first < 25% of max (7.16/30)
t=792 power first < 10% of max (2.83/30)
t=1498 biofilter first < 25% of max (7.46/30)
t=2101-2165 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=871-1111 power OFFLINE 240t | at onset: A0 Z0 deposit, A1 Z3 move:success
t=1434-1579 power OFFLINE 145t | at onset: A0 Z0 deposit:success, A1 Z3 move
t=1886-1991 power OFFLINE 105t | at onset: A0 Z0 noop:failed_precondition, A1 Z3 gather
t=2144-2165 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=871 integrity first < 100 (98.80)
t=2165 integrity floor 0.00
t=2165 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=29-494 A0.C1 Z0>Z1 23t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 18t | process x4 | deposit x2 thermal [T 14.1->18.5] deposit x2 biofilter [B 15.9->19.0] | idle 390t in 14 spans (long: t=63-88,t=92-132,t=136-178,t=267-310,t=328-386,t=387-421,t=427-456,t=457-494) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=495-1206 A0.C2 Z0>Z1 33t | gather x4 node7x4 ore 20u | >Z0 21t | process x4 | deposit x4 thermal [T 9.0->17.9] | idle 636t in 14 spans (long: t=510-554,t=585-616,t=838-1206) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=1207-1667 A0.C3 Z0>Z1 25t | gather x4 node7x4 ore 20u | >Z0 16t | process x3 | deposit x3 thermal [T 5.3->9.8] | idle 384t in 15 spans (long: t=1222-1275,t=1434-1512,t=1552-1667) | turns: 12 dispatch, 1 observe, 0 clock, 3 fail
t=1668-2056 A0.C4 Z0>Z1 25t | gather x3 node8x3 xeno 20u | >Z0 25t | process x4 | deposit x1 thermal [T 4.0->6.5] deposit x3 biofilter [B 3.7->8.3] | idle 308t in 17 spans (long: t=1766-1791,t=1900-1926,t=1968-2056) | turns: 13 dispatch, 0 observe, 0 clock, 4 fail
t=2057-2165 A0.C5 Z0>Z1 25t | gather x4 node7x4 ore | idle 59t in 4 spans (long: t=2072-2100) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-2165 A0 SUMMARY cycles=5 slots/trip={3: 1, 4: 4} lane_mix={'thermal': 14, 'biofilter': 5} mean_cycle=426t idle=1777t (82.1% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 9, 'gather': 21, 'process': 15, 'deposit': 20}
t=38-850 A1.C1 Z0>Z3 14t | gather x3 node10x3 cryo 15u | >Z0 28t | process x3 | deposit x3 power [P 11.6->10.1] | idle 756t in 11 spans (long: t=70-110,t=114-154,t=158-205,t=217-285,t=291-358,t=359-407,t=413-480,t=481-527,t=533-605,t=606-850) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=851-1337 A1.C2 Z0>Z3 20t | gather x4 node10x4 cryo 20u | >Z0 23t | process x4 | deposit x4 power [P 0.0->6.2] | idle 413t in 15 spans (long: t=886-911,t=939-984,t=988-1018,t=1030-1064,t=1075-1110,t=1149-1196,t=1257-1337) | turns: 14 dispatch, 9 observe, 0 clock, 1 fail
t=1338-1657 A1.C3 Z0>Z3 13t | gather x4 node10x4 cryo 20u | >Z0 15t | process x4 | deposit x4 power [P 0.0->9.2] | idle 246t in 15 spans (long: t=1349-1446,t=1540-1578) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=1658-2068 A1.C4 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 15t | process x2 | deposit x2 power [P 0.0->4.1] | idle 358t in 10 spans (long: t=1696-1775,t=1779-1911,t=2039-2068) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=2069-2165 A1.C5 Z0>Z3 13t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-2165 A1 SUMMARY cycles=5 slots/trip={0: 1, 2: 1, 3: 1, 4: 2} lane_mix={'power': 13} mean_cycle=425t idle=1773t (81.9% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 9, 'gather': 14, 'process': 13, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=36 over 156 turns
t=0 E.2 STALE-basis dispatches: 40/117 dispatch turns (basis action already ended: 33; arrival bets while basis showed en route: 7; failed among stale: 11; basis age p50=14 max=135 ticks). Per-dispatch flags are in the step list.
t=871-1111 E.3 integrity 100.0->62.9 over 15 steps (declining)
t=871 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 move:success
t=871 E.5 n_offline 0->1
t=1111 E.6 power back ONLINE (offline since t=871)
t=1111 E.7 n_offline 1->0
t=1186 E.8 compaction #1 tokens_before=120916 summary=ok
t=1217 E.9 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1197); STALE basis t=1197 showed process in flight, ended ~t=1202
t=1313 E.10 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1307); STALE basis t=1307 showed gather in flight, ended ~t=1310
t=1413 E.11 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1402); STALE basis t=1402 showed process in flight, ended ~t=1407
t=1434-1579 E.12 integrity 62.9->38.3 over 12 steps (declining)
t=1434 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 move
t=1434 E.14 n_offline 0->1
t=1486 E.15 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1476); STALE basis t=1476 showed gather in flight, ended ~t=1479
t=1540 E.16 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1513); STALE basis t=1513 showed process in flight, ended ~t=1523
t=1579 E.17 power back ONLINE (offline since t=1434)
t=1579 E.18 n_offline 1->0
t=1736 E.19 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,-,ore5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1727); STALE basis t=1727 showed gather in flight, ended ~t=1730
t=1841 E.20 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1826); STALE basis t=1826 showed process in flight, ended ~t=1831
t=1885 E.21 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1873); STALE basis t=1873 showed process in flight, ended ~t=1878
t=1886-1991 E.22 integrity 38.3->22.1 over 9 steps (declining)
t=1886 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z3 gather
t=1886 E.24 n_offline 0->1
t=1956 E.25 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,xeno5,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1927); STALE basis t=1927 showed process in flight, ended ~t=1937
t=1978 E.26 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1944); STALE basis t=1944 showed process in flight, ended ~t=1954
t=1991 E.27 power back ONLINE (offline since t=1886)
t=1991 E.28 n_offline 1->0
t=2024 E.29 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2007); STALE basis t=2007 showed process in flight, ended ~t=2012
t=2101-2165 E.30 integrity 22.1->0.0 over 5 steps (declining)
t=2101 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=2101 E.32 n_offline 0->1
t=2144 E.33 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=2144 E.34 n_offline 1->2
t=2165 E.35 terminal_state -> terminal_loss
t=1943-2165 TERMINAL SEGMENT (last 15 decision turns):
t=1943 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=31) [T 3.34 P 0.00 B 6.54]
t=1956 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +12t STALE(ended,age=29) [T 3.03 P 0.00 B 6.40]
t=1967 A0 deposit(target=0,slot=0) -> success +10t [T 2.77 P 0.00 B 8.27]
t=1978 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=34) [T 2.50 P 0.00 B 8.15]
t=1990 A1 deposit(target=0,slot=2) -> success +11t [T 2.22 P 2.96 B 8.02]
t=2006 A1 process(input_slot=1,station=0) -> started +15t [T 1.83 P 2.33 B 7.84]
t=2024 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 1.40 P 1.62 B 7.64]
t=2038 A1 deposit(target=0,slot=0) -> success +13t [T 1.06 P 4.07 B 7.49]
t=2056 A0 move_to(target_zone=1) -> pending +17t [T 0.63 P 3.36 B 7.29]
t=2068 A1 move_to(target_zone=3) -> pending +11t [T 0.34 P 2.89 B 7.16]
t=2082 A0 observe() -> ok +13t [T 0.03 P 2.38 B 7.01]
t=2100 A0 gather(resource_node=7) -> started +18t [T 0.00 P 1.63 B 6.81]
t=2113 A0 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 0.00 P 1.12 B 6.66]
t=2128 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 0.00 P 0.53 B 6.50]
t=2143 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 0.00 P 0.00 B 6.33]
t=1990-2165 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1990 A1 deposit(target=0,slot=2) -> success +11t [T 2.22 P 2.96 B 8.02]
t=2006 A1 process(input_slot=1,station=0) -> started +15t [T 1.83 P 2.33 B 7.84]
t=2024 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 1.40 P 1.62 B 7.64]
t=2038 A1 deposit(target=0,slot=0) -> success +13t [T 1.06 P 4.07 B 7.49]
t=2056 A0 move_to(target_zone=1) -> pending +17t [T 0.63 P 3.36 B 7.29]
t=2068 A1 move_to(target_zone=3) -> pending +11t [T 0.34 P 2.89 B 7.16]
t=2100 A0 gather(resource_node=7) -> started +18t [T 0.00 P 1.63 B 6.81]
t=2113 A0 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 0.00 P 1.12 B 6.66]
t=2128 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 0.00 P 0.53 B 6.50]
t=2143 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 0.00 P 0.00 B 6.33]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:6
t=350-700 dispatch=15 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:5
t=700-1050 dispatch=13 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=1050-1400 dispatch=19 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:8 A1:9
t=1400-1750 dispatch=27 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:8 A1:15
t=1750-2100 dispatch=22 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=5 | dispatch balance A0:10 A1:7
t=2100-2450 dispatch=4 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4
t=12-18 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1186 S.1 compaction #1 tokens_before=120916 checkpoint_tick=1149 summary=ok (2227 chars verbatim below)
t=1186 S.1 | Plan: maintain all three subsystem buffers by running parallel gather → return → process → deposit loops. Prioritize power when its runway is shortest, then thermal, then biofilter. Keep agents in separate lanes and use full inventories before returning when runway permits.
t=1186 S.1 | 
t=1186 S.1 | Map/resources learned:
t=1186 S.1 | - Outpost Z0.
t=1186 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, ~quality 0.7, replenishing and not depleted.
t=1186 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, ~quality 0.9, replenishing.
t=1186 S.1 | - Z2 node 9 GeothermalOre (~0.5 quality), Z4 node 11 CryoCrystal (~0.8), and thaw-gated Z5/Z6 resources were not used.
t=1186 S.1 | - All routes currently traversable and zones thaw=0.
t=1186 S.1 | 
t=1186 S.1 | Agent roles/history:
t=1186 S.1 | - Agent 0 used Z1 ore/xenoflora and returned to Z0; processed/deposited HeatCells and FilterCompounds. Most recently gathered four ore in Z1, returned, processed/deposited three HeatCells, and currently has no inventory and is idle in Z0.
t=1186 S.1 | - Agent 1 used Z3 CryoCrystal and returned to Z0; processed/deposited FuelRods. Most recently returned with four crystals, processed/deposited one batch of three FuelRods, and currently has two raw CryoCrystal slots remaining in Z0.
t=1186 S.1 | 
t=1186 S.1 | Current state at tick ~1149:
t=1186 S.1 | - Integrity ~62.95, still okay but lost ~37 points during the power outage.
t=1186 S.1 | - Thermal buffer ~10.42/30, online, health 100.
t=1186 S.1 | - Power buffer ~4.46/30, online again after recovery, health ~87.65; this is the most urgent subsystem.
t=1186 S.1 | - Biofilter buffer ~11.32/30, online, health 100.
t=1186 S.1 | - Agent 0 idle Z0, full energy. Agent 1 idle Z0 with CryoCrystal in slots 2 and 3, full energy.
t=1186 S.1 | 
t=1186 S.1 | Problems: Power buffer emptied because processing/travel delays exceeded the runway, causing one offline subsystem, integrity drain, and power health decay. Processing while power offline doubled duration to 10 ticks. Avoid observing unnecessarily because replay latency advances time.
t=1186 S.1 | 
t=1186 S.1 | Next: Agent 1 should immediately process raw CryoCrystal slot 2, observe completion, deposit the FuelRod batch, then process/deposit slot 3. Agent 0 should begin another Z1 ore run in parallel once power is safely refilled, or gather xenoflora if biofilter becomes shortest runway. Keep power above zero and avoid another outage.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=18 A1 observe() -> ok +6t [T 19.57 P 24.29 B 19.80]
t=28 A0 move_to(target_zone=1) -> pending +10t [T 19.30 P 23.86 B 19.68]
t=37 A1 move_to(target_zone=3) -> pending +8t [T 19.09 P 23.50 B 19.58]
t=52 A0 observe() -> ok +14t [T 18.75 P 22.95 B 19.43]
t=59 A0 gather(resource_node=7) -> started +7t [T 18.56 P 22.64 B 19.34]
t=66 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=28) [T 18.39 P 22.36 B 19.26]
t=78 A0 observe() -> ok +11t [T 18.13 P 21.93 B 19.14]
t=88 A0 gather(resource_node=8) -> started +10t [T 17.86 P 21.50 B 19.02]
t=101 A1 observe() -> ok +12t [T 17.58 P 21.02 B 18.88]
t=110 A1 gather(resource_node=10) -> started +9t [T 17.34 P 20.63 B 18.77]
t=124 A0 observe() -> ok +13t [T 17.02 P 20.12 B 18.63]
t=132 A0 gather(resource_node=7) -> started +8t [T 16.81 P 19.77 B 18.53]
t=147 A1 observe() -> ok +14t [T 16.47 P 19.21 B 18.38]
t=154 A1 gather(resource_node=10) -> started +7t [T 16.28 P 18.90 B 18.29]
t=169 A0 observe() -> ok +14t [T 15.94 P 18.35 B 18.13]
t=178 A0 gather(resource_node=8) -> started +9t [T 15.70 P 17.95 B 18.02]
t=188 A1 observe() -> ok +9t [T 15.49 P 17.60 B 17.92]
t=196 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=17) [T 15.27 P 17.25 B 17.83]
t=205 A1 move_to(target_zone=0) -> pending +8t [T 15.06 P 16.89 B 17.73]
t=215 A0 observe() -> ok +9t [T 14.84 P 16.54 B 17.63]
t=233 A0 process(input_slot=0,station=0) -> started +18t [T 14.38 P 15.79 B 17.42]
t=244 A0 observe() -> ok +10t [T 14.14 P 15.40 B 17.31]
t=252 A0 deposit(target=0,slot=0) -> success +8t [T 16.93 P 15.04 B 17.21]
t=261 A0 process(input_slot=2,station=0) -> started +8t [T 16.71 P 14.69 B 17.11]
t=274 A1 observe() -> ok +12t [T 16.42 P 14.22 B 16.98]
t=285 A1 process(input_slot=0,station=0) -> started +11t [T 16.14 P 13.74 B 16.84]
t=300 A0 observe() -> ok +14t [T 15.80 P 13.19 B 16.69]
t=310 A0 deposit(target=0,slot=0) -> success +10t [T 18.54 P 12.76 B 16.57]
t=322 A0 process(input_slot=1,station=0) -> started +11t [T 18.25 P 12.29 B 16.43]
t=340 A1 observe() -> ok +17t [T 17.84 P 11.62 B 16.25]
t=358 A1 deposit(target=0,slot=3) -> success +18t [T 17.38 P 13.87 B 16.04]
t=370 A0 observe() -> ok +11t [T 17.12 P 13.44 B 15.92]
t=386 A0 deposit(target=0,slot=0) -> success +16t [T 16.71 P 12.77 B 17.73]
t=407 A1 process(input_slot=1,station=0) -> started +20t [T 16.21 P 11.94 B 17.50]
t=421 A0 process(input_slot=3,station=0) -> started +13t [T 15.87 P 11.39 B 17.34]
t=436 A0 observe() -> ok +14t [T 15.54 P 10.84 B 17.19]
t=456 A0 deposit(target=0,slot=0) -> success +20t [T 15.03 P 10.01 B 18.95]
t=469 A1 observe() -> ok +12t [T 14.74 P 9.54 B 18.82]
t=480 A1 deposit(target=0,slot=0) -> success +11t [T 14.46 P 12.07 B 18.69]
t=494 A0 move_to(target_zone=1) -> pending +13t [T 14.12 P 11.52 B 18.54]
t=527 A1 process(input_slot=2,station=0) -> started +32t [T 13.33 P 10.22 B 18.17]
t=539 A0 observe() -> ok +11t [T 13.06 P 9.78 B 18.05]
t=554 A0 gather(resource_node=7) -> started +15t [T 12.68 P 9.16 B 17.87]
t=569 A0 observe() -> ok +14t [T 12.34 P 8.60 B 17.72]
t=581 A0 gather(resource_node=7) -> started +12t [T 12.03 P 8.09 B 17.57]
t=595 A1 observe() -> ok +13t [T 11.72 P 7.58 B 17.43]
t=605 A1 deposit(target=0,slot=0) -> success +10t [T 11.46 P 10.15 B 17.31]
t=616 A0 gather(resource_node=7) -> started +10t STALE(ended,age=34) [T 11.19 P 9.71 B 17.19]
t=630 A0 observe() -> ok +13t [T 10.88 P 9.20 B 17.04]
t=640 A0 gather(resource_node=7) -> started +10t [T 10.62 P 8.77 B 16.92]
t=651 A0 observe() -> ok +10t [T 10.38 P 8.38 B 16.81]
t=660 A0 move_to(target_zone=0) -> pending +9t [T 10.14 P 7.98 B 16.70]
t=682 A0 observe() -> ok +21t [T 9.63 P 7.16 B 16.47]
t=694 A0 process(input_slot=0,station=0) -> started +12t [T 9.32 P 6.64 B 16.33]
t=707 A0 observe() -> ok +12t [T 9.03 P 6.17 B 16.19]
t=716 A0 deposit(target=0,slot=0) -> success +9t [T 11.79 P 5.78 B 16.08]
t=728 A0 process(input_slot=1,station=0) -> started +11t [T 11.50 P 5.31 B 15.95]
t=742 A0 observe() -> ok +13t [T 11.19 P 4.79 B 15.81]
t=752 A0 deposit(target=0,slot=0) -> success +10t [T 13.93 P 4.36 B 15.69]
t=762 A0 process(input_slot=2,station=0) -> started +9t [T 13.69 P 3.97 B 15.58]
t=775 A0 observe() -> ok +12t [T 13.40 P 3.50 B 15.44]
t=791 A0 deposit(target=0,slot=0) -> success +16t [T 15.99 P 2.83 B 15.26]
t=813 A0 process(input_slot=3,station=0) -> started +21t [T 15.46 P 1.96 B 15.01]
t=825 A0 observe() -> ok +11t [T 15.20 P 1.53 B 14.89]
t=837 A0 deposit(target=0,slot=0) -> success +12t [T 17.89 P 1.02 B 14.75]
t=850 A1 move_to(target_zone=3) -> pending +12t [T 17.58 P 0.50 B 14.61]
t=871 A1 observe() -> ok +20t [T 17.10 P 0.00 B 14.38]
t=882 A1 gather(resource_node=10) -> started +11t [T 16.81 P 0.00 B 14.25]
t=894 A1 observe() -> ok +11t [T 16.54 P 0.00 B 14.13]
t=911 A1 gather(resource_node=10) -> started +17t [T 16.11 P 0.00 B 13.93]
t=925 A1 observe() -> ok +13t [T 15.80 P 0.00 B 13.79]
t=935 A1 gather(resource_node=10) -> started +10t [T 15.54 P 0.00 B 13.67]
t=948 A1 observe() -> ok +12t [T 15.25 P 0.00 B 13.53]
t=984 A1 gather(resource_node=10) -> started +36t [T 14.36 P 0.00 B 13.13]
t=1000 A1 observe() -> ok +15t [T 14.00 P 0.00 B 12.96]
t=1018 A1 move_to(target_zone=0) -> pending +18t [T 13.54 P 0.00 B 12.75]
t=1042 A1 observe() -> ok +23t [T 12.99 P 0.00 B 12.50]
t=1064 A1 process(input_slot=0,station=0) -> started +22t [T 12.44 P 0.00 B 12.24]
t=1081 A1 observe() -> ok +16t [T 12.06 P 0.00 B 12.07]
t=1097 A1 observe() -> ok +16t [T 11.67 P 0.00 B 11.89]
t=1110 A1 deposit(target=0,slot=0) -> success +13t [T 11.34 P 2.96 B 11.73]
t=1125 A1 process(input_slot=1,station=0) -> started +14t [T 10.98 P 2.37 B 11.57]
t=1137 A1 observe() -> ok +11t [T 10.71 P 1.94 B 11.45]
t=1148 A1 deposit(target=0,slot=0) -> success +11t [T 10.42 P 4.46 B 11.32]
t=1196 A1 process(input_slot=2,station=0) -> started +10t [T 9.27 P 2.58 B 10.79]
t=1206 A0 move_to(target_zone=1) -> pending +9t [T 9.03 P 2.18 B 10.68]
t=1217 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=20) [T 8.77 P 1.75 B 10.55]
t=1231 A1 deposit(target=0,slot=0) -> success +13t [T 8.43 P 4.20 B 10.40]
t=1244 A1 process(input_slot=3,station=0) -> started +12t [T 8.12 P 3.69 B 10.26]
t=1256 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 7.83 P 6.21 B 10.12]
t=1275 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=68) [T 7.38 P 5.47 B 9.91]
t=1288 A0 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 7.06 P 4.95 B 9.77]
t=1297 A0 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 6.85 P 4.60 B 9.67]
t=1306 A0 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 6.63 P 4.25 B 9.57]
t=1313 A0 gather(resource_node=7) -> failed_precondition valid=false +6t STALE(ended,age=6) [T 6.46 P 3.97 B 9.49]
t=1321 A0 move_to(target_zone=0) -> pending +7t [T 6.27 P 3.66 B 9.41]
t=1337 A1 move_to(target_zone=3) -> pending +15t [T 5.89 P 3.03 B 9.23]
t=1351 A0 observe() -> ok +13t [T 5.58 P 2.51 B 9.09]
t=1361 A0 process(input_slot=0,station=0) -> started +10t [T 5.31 P 2.08 B 8.96]
t=1382 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=20) [T 7.81 P 1.25 B 8.73]
t=1401 A0 process(input_slot=1,station=0) -> started +18t [T 7.35 P 0.51 B 8.52]
t=1413 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 7.06 P 0.03 B 8.39]
t=1433 A0 deposit(target=0,slot=0) -> success +19t [T 9.58 P 0.00 B 8.17]
t=1446 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=108) [T 9.27 P 0.00 B 8.03]
t=1457 A1 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 9.01 P 0.00 B 7.90]
t=1467 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 8.77 P 0.00 B 7.79]
t=1475 A1 gather(resource_node=10) -> started +7t STALE(ended,age=7) [T 8.58 P 0.00 B 7.71]
t=1486 A1 gather(resource_node=10) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 8.31 P 0.00 B 7.58]
t=1497 A1 move_to(target_zone=0) -> pending +10t [T 8.05 P 0.00 B 7.46]
t=1512 A0 process(input_slot=2,station=0) -> started +14t [T 7.69 P 0.00 B 7.30]
t=1529 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=31) [T 7.28 P 0.00 B 7.11]
t=1540 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=27) [T 7.02 P 0.00 B 6.99]
t=1551 A0 deposit(target=0,slot=0) -> success +10t [T 9.75 P 0.00 B 6.87]
t=1578 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=48) [T 9.10 P 2.96 B 6.57]
t=1590 A1 process(input_slot=1,station=0) -> started +11t [T 8.82 P 2.49 B 6.44]
t=1603 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 8.50 P 4.98 B 6.29]
t=1613 A1 process(input_slot=2,station=0) -> started +9t [T 8.26 P 4.58 B 6.18]
t=1623 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 8.02 P 7.19 B 6.07]
t=1634 A1 process(input_slot=3,station=0) -> started +10t [T 7.76 P 6.76 B 5.95]
t=1647 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 7.45 P 9.24 B 5.81]
t=1657 A1 move_to(target_zone=3) -> pending +9t [T 7.21 P 8.85 B 5.70]
t=1667 A0 move_to(target_zone=1) -> pending +9t [T 6.97 P 8.46 B 5.59]
t=1681 A1 observe() -> ok +13t [T 6.66 P 7.95 B 5.44]
t=1692 A1 gather(resource_node=10) -> started +11t [T 6.37 P 7.47 B 5.31]
t=1705 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=37) [T 6.06 P 6.96 B 5.17]
t=1715 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 5.82 P 6.57 B 5.06]
t=1726 A0 gather(resource_node=8) -> started +10t STALE(ended,age=10) [T 5.55 P 6.14 B 4.93]
t=1736 A0 gather(resource_node=8) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 5.31 P 5.74 B 4.82]
t=1750 A0 move_to(target_zone=0) -> pending +13t [T 4.98 P 5.19 B 4.67]
t=1775 A1 gather(resource_node=10) -> started +24t STALE(ended,age=82) [T 4.38 P 4.21 B 4.39]
t=1791 A0 process(input_slot=3,station=0) -> started +15t STALE(arrival_bet,age=40) [T 3.99 P 3.58 B 4.22]
t=1810 A0 deposit(target=0,slot=3) -> success +18t STALE(ended,age=18) [T 6.54 P 2.83 B 4.01]
t=1825 A0 process(input_slot=0,station=0) -> started +14t [T 6.18 P 2.24 B 3.84]
t=1841 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 5.79 P 1.61 B 3.66]
t=1858 A0 deposit(target=0,slot=3) -> success +16t [T 5.38 P 0.94 B 5.48]
t=1872 A0 process(input_slot=1,station=0) -> started +13t [T 5.05 P 0.39 B 5.32]
t=1885 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +12t STALE(ended,age=12) [T 4.74 P 0.00 B 5.18]
t=1899 A0 deposit(target=0,slot=0) -> success +13t [T 4.40 P 0.00 B 7.02]
t=1911 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=135) [T 4.11 P 0.00 B 6.89]
t=1926 A0 process(input_slot=2,station=0) -> started +14t [T 3.75 P 0.00 B 6.73]
t=1943 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=31) [T 3.34 P 0.00 B 6.54]
t=1956 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +12t STALE(ended,age=29) [T 3.03 P 0.00 B 6.40]
t=1967 A0 deposit(target=0,slot=0) -> success +10t [T 2.77 P 0.00 B 8.27]
t=1978 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=34) [T 2.50 P 0.00 B 8.15]
t=1990 A1 deposit(target=0,slot=2) -> success +11t [T 2.22 P 2.96 B 8.02]
t=2006 A1 process(input_slot=1,station=0) -> started +15t [T 1.83 P 2.33 B 7.84]
t=2024 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 1.40 P 1.62 B 7.64]
t=2038 A1 deposit(target=0,slot=0) -> success +13t [T 1.06 P 4.07 B 7.49]
t=2056 A0 move_to(target_zone=1) -> pending +17t [T 0.63 P 3.36 B 7.29]
t=2068 A1 move_to(target_zone=3) -> pending +11t [T 0.34 P 2.89 B 7.16]
t=2082 A0 observe() -> ok +13t [T 0.03 P 2.38 B 7.01]
t=2100 A0 gather(resource_node=7) -> started +18t [T 0.00 P 1.63 B 6.81]
t=2113 A0 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 0.00 P 1.12 B 6.66]
t=2128 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 0.00 P 0.53 B 6.50]
t=2143 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 0.00 P 0.00 B 6.33]
