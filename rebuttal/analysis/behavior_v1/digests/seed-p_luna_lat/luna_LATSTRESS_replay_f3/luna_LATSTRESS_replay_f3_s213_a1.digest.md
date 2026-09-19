## H. HEADER
t=0-1931 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s213_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=213
t=0-1931 outcome=loss survival=1931/3500 realized_gap=19.80 cv=0.52 turns: decision=140 dispatch=92 dispatch_all=92 observe=44 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1931 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=22/22/22/22 cost_usd=0.236 censored=False infra_excluded=False
t=0-1931 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1931 digest_version=1.1 est_tokens=5822 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=345 10% T=17.7/30 P=17.4/30 B=16.2/30 I=100.0
t=697 20% T=12.3/30 P=3.6/30 B=16.3/30 I=100.0
t=1041 30% T=7.0/30 P=3.0/30 B=14.5/30 I=85.0
t=1396 40% T=1.5/30 P=4.4/30 B=12.6/30 I=49.0
t=1730 50% T=3.7/30 P=0.9/30 B=8.9/30 I=26.7
t=1025 thermal first < 25% of max (7.40/30)
t=1340 thermal first < 10% of max (2.84/30)
t=599 power first < 25% of max (7.42/30)
t=870 power first < 10% of max (2.76/30)
t=1861 biofilter first < 25% of max (7.46/30)
t=1463-1511 thermal OFFLINE 48t | at onset: A0 R0>Z0@0.67 move:pending, A1 Z0 deposit
t=953-1041 power OFFLINE 88t | at onset: A0 Z0 process:started, A1 Z0 move
t=1121-1357 power OFFLINE 236t | at onset: A0 Z0 process:started, A1 Z3 move
t=1511-1601 power OFFLINE 90t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1754-1931 power OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 Z3 move
t=953 integrity first < 100 (98.05)
t=1931 integrity floor 0.00
t=1931 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=26-502 A0.C1 Z0>Z1 16t | gather x3 node7x3 ore 10u | >Z0 20t | process x3 | deposit x3 thermal [T 14.1->19.9] | idle 412t in 11 spans (long: t=53-85,t=89-123,t=127-162,t=178-220,t=226-255,t=275-305,t=306-332,t=338-377,t=378-502) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=503-803 A0.C2 Z0>Z3 11t | gather x2 node10x2 cryo 10u | >Z0 17t | process x2 | deposit x2 power [P 3.6->7.1] | idle 255t in 8 spans (long: t=528-556,t=593-657,t=663-717,t=760-803) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=804-1290 A0.C3 Z0>Z1 25t | gather x2 node8x2 xeno 5u | >Z0 14t | process x2 | deposit x2 biofilter [B 13.0->14.8] | idle 422t in 9 spans (long: t=844-869,t=873-908,t=924-952,t=963-1011,t=1012-1120,t=1131-1189,t=1199-1290) | turns: 8 dispatch, 2 observe, 0 clock, 1 fail
t=1291-1931 A0.C4 Z0>Z1 23t | gather x4 node7x4 ore 20u | >Z0 19t | process x4 | deposit x4 thermal [T 0.0->5.8] | idle 397t in 14 spans (long: t=1306-1395,t=1556-1643,t=1649-1692,t=1693-1729,t=1735-1768) | turns: 14 dispatch, 7 observe, 0 clock, 1 fail
t=0-1931 A0 SUMMARY cycles=4 slots/trip={2: 2, 3: 1, 4: 1} lane_mix={'thermal': 7, 'power': 2, 'biofilter': 2} mean_cycle=476t idle=1486t (77.0% of survival; threshold 3t of loop 50t) turns={'observe': 19, 'move_to': 8, 'gather': 12, 'process': 11, 'deposit': 12}
t=33-281 A1.C1 Z0>Z3 17t | gather x2 node10x2 cryo 10u | >Z0 19t | process x2 | deposit x2 power [P 17.8->21.7] | idle 203t in 8 spans (long: t=62-114,t=118-143,t=207-236,t=237-281) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=282-513 A1.C2 Z0>Z1 24t | gather x2 node8x2 xeno 5u | >Z0 15t | process x2 | deposit x2 biofilter [B 15.3->18.6] | idle 178t in 8 spans (long: t=321-365,t=424-452) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=514-856 A1.C3 Z0>Z1 22t | gather x2 node7x2 ore 5u | >Z0 33t | process x1 | deposit x1 thermal [T 9.4->12.1] | idle 296t in 6 spans (long: t=550-612,t=616-684,t=700-785,t=791-828,t=829-856) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=857-1102 A1.C4 Z0>Z3 13t | gather x1 node10 cryo 5u | >Z0 16t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 thermal [T 6.2->8.9] | idle 199t in 7 spans (long: t=894-922,t=934-980,t=991-1040) | turns: 7 dispatch, 3 observe, 0 clock, 0 fail
t=1103-1710 A1.C5 Z0>Z3 18t | gather x4 node10x4 cryo 20u | >Z0 14t | process x5 | deposit x4 power [P 0.0->4.8] | idle 516t in 16 spans (long: t=1114-1209,t=1247-1276,t=1386-1569,t=1631-1710) | turns: 15 dispatch, 7 observe, 0 clock, 2 fail
t=1711-1931 A1.C6 Z0>Z3 19t | gather x4 node10x4 cryo 15u | >Z0 12t | process x1 | idle 156t in 6 spans (long: t=1722-1783,t=1825-1860) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=0-1931 A1 SUMMARY cycles=6 slots/trip={1: 1, 2: 3, 4: 2} lane_mix={'power': 11, 'biofilter': 2, 'thermal': 2} mean_cycle=316t idle=1548t (80.2% of survival; threshold 3t of loop 50t) turns={'observe': 25, 'move_to': 12, 'gather': 16, 'process': 13, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=38 over 140 turns
t=0 E.2 STALE-basis dispatches: 32/96 dispatch turns (basis action already ended: 23; arrival bets while basis showed en route: 9; failed among stale: 4; basis age p50=25 max=104 ticks). Per-dispatch flags are in the step list.
t=953-1041 E.3 integrity 100.0->85.0 over 7 steps (declining)
t=953 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=953 E.5 n_offline 0->1
t=1041 E.6 power back ONLINE (offline since t=953)
t=1041 E.7 n_offline 1->0
t=1121-1357 E.8 integrity 85.0->49.0 over 18 steps (declining)
t=1121 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 move
t=1121 E.10 n_offline 0->1
t=1176 E.11 compaction #1 tokens_before=121164 summary=ok
t=1189 E.12 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1121); STALE basis t=1121 showed process in flight, ended ~t=1131
t=1246 E.13 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1238); STALE basis t=1238 showed gather in flight, ended ~t=1241
t=1313 E.14 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1302); STALE basis t=1302 showed process in flight, ended ~t=1312
t=1357 E.15 power back ONLINE (offline since t=1121)
t=1357 E.16 n_offline 1->0
t=1445 E.17 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1435); STALE basis t=1435 showed gather in flight, ended ~t=1438
t=1463-1601 E.18 integrity 49.0->26.7 over 13 steps (declining)
t=1463 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.67 move:pending, A1 Z0 deposit
t=1463 E.20 n_offline 0->1
t=1511 E.21 thermal back ONLINE (offline since t=1463)
t=1511 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1601 E.23 power back ONLINE (offline since t=1511)
t=1601 E.24 n_offline 1->0
t=1754-1931 E.25 integrity 26.7->0.0 over 11 steps (declining)
t=1754 E.26 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z3 move
t=1754 E.27 n_offline 0->1
t=1932 E.28 terminal_state -> terminal_loss
t=1643-1931 TERMINAL SEGMENT (last 15 decision turns):
t=1643 A0 process(input_slot=2,station=0) -> started +12t [T 2.78 P 4.27 B 9.85]
t=1658 A0 observe() -> ok +14t [T 2.45 P 3.72 B 9.70]
t=1692 A0 deposit(target=0,slot=0) -> success +34t [T 4.61 P 2.34 B 9.31]
t=1710 A1 move_to(target_zone=3) -> pending +17t [T 4.18 P 1.63 B 9.11]
t=1729 A0 process(input_slot=3,station=0) -> started +18t [T 3.72 P 0.88 B 8.90]
t=1754 A0 observe() -> ok +24t [T 3.14 P 0.00 B 8.64]
t=1768 A0 deposit(target=0,slot=0) -> success +14t [T 5.78 P 0.00 B 8.47]
t=1783 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=72) [T 5.42 P 0.00 B 8.31]
t=1802 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 4.97 P 0.00 B 8.10]
t=1821 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 4.51 P 0.00 B 7.89]
t=1860 A1 gather(resource_node=10) -> started +38t STALE(ended,age=38) [T 3.58 P 0.00 B 7.46]
t=1879 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 3.12 P 0.00 B 7.25]
t=1892 A1 observe() -> ok +12t [T 2.83 P 0.00 B 7.11]
t=1906 A1 process(input_slot=0,station=0) -> started +14t [T 2.47 P 0.00 B 6.95]
t=1923 A1 observe() -> ok +16t [T 2.09 P 0.00 B 6.77]
t=1692-1931 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1692 A0 deposit(target=0,slot=0) -> success +34t [T 4.61 P 2.34 B 9.31]
t=1710 A1 move_to(target_zone=3) -> pending +17t [T 4.18 P 1.63 B 9.11]
t=1729 A0 process(input_slot=3,station=0) -> started +18t [T 3.72 P 0.88 B 8.90]
t=1768 A0 deposit(target=0,slot=0) -> success +14t [T 5.78 P 0.00 B 8.47]
t=1783 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=72) [T 5.42 P 0.00 B 8.31]
t=1802 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 4.97 P 0.00 B 8.10]
t=1821 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 4.51 P 0.00 B 7.89]
t=1860 A1 gather(resource_node=10) -> started +38t STALE(ended,age=38) [T 3.58 P 0.00 B 7.46]
t=1879 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 3.12 P 0.00 B 7.25]
t=1906 A1 process(input_slot=0,station=0) -> started +14t [T 2.47 P 0.00 B 6.95]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:10
t=350-700 dispatch=16 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:10
t=700-1050 dispatch=16 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=1050-1400 dispatch=20 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:4 A1:13
t=1400-1750 dispatch=17 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:5
t=1750-2100 dispatch=7 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:6
t=13-18 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1176 S.1 compaction #1 tokens_before=121164 checkpoint_tick=1141 summary=ok (2147 chars verbatim below)
t=1176 S.1 | Plan: maintain all subsystem buffers by parallel resource loops. Agent 0 generally handles Xenoflora (biofilter) and sometimes geothermal; Agent 1 handles CryoCrystal (power) and geothermal/thermal as needed. Gather in the field, return to Z0, process at station 0, then deposit processed slots into outpost 0. Use observations to avoid interrupting long actions.
t=1176 S.1 | 
t=1176 S.1 | Map learned:
t=1176 S.1 | - Outpost Z0.
t=1176 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7 (~70 units, quality ~0.7) and XenofloraSample node 8 (~70–80, quality ~0.7), both always accessible.
t=1176 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10 (~75–80, quality ~0.9), always accessible.
t=1176 S.1 | - Z2 has low-quality geothermal node 9; Z4 has crystal node 11; Z5/Z6 resources are thaw-gated and currently inaccessible at thaw 0.
t=1176 S.1 | - Routes are all traversable frozen terrain.
t=1176 S.1 | 
t=1176 S.1 | Current state around tick 1141:
t=1176 S.1 | - Agent 0 is in Z0 processing the second XenofloraSample slot; process takes 10 ticks because Power is offline. First xeno batch produced 2 FilterCompound and was deposited. Agent 0 inventory currently has one remaining XenofloraSample slot plus the in-flight processing output.
t=1176 S.1 | - Agent 1 is in Z3, idle and ready to gather CryoCrystal node 10. It has no inventory.
t=1176 S.1 | - Base: integrity ~81.25, Thermal buffer ~7.6 (online but low), Power buffer 0 and health ~93.75 (offline), Biofilter buffer ~13.4 (online but low). One subsystem offline causes integrity drain 0.15/tick plus effects. Power offline doubles processing duration; restoring it is urgent.
t=1176 S.1 | - Earlier deposits: multiple HeatCells, FuelRods, and FilterCompounds. Power was allowed to hit zero while agents traveled/processed, causing integrity loss; now prioritize power recovery.
t=1176 S.1 | 
t=1176 S.1 | Next actions:
t=1176 S.1 | 1. Let Agent 0’s current 10-tick xeno process finish, then deposit FilterCompound (biofilter).
t=1176 S.1 | 2. Command Agent 1 to gather CryoCrystal node 10, ideally fill several slots if runway permits, then return to Z0.
t=1176 S.1 | 3. Process and deposit FuelRod as soon as possible to restore Power; avoid unnecessary travel or processing delays. Once Power is online, processing returns to 5 ticks.
t=1176 S.1 | 4. Continue thermal and biofilter replenishment after power is stabilized.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=18 A1 observe() -> ok +5t [T 19.57 P 24.29 B 19.80]
t=25 A0 move_to(target_zone=1) -> pending +7t [T 19.38 P 23.98 B 19.71]
t=32 A1 move_to(target_zone=3) -> pending +6t [T 19.21 P 23.70 B 19.64]
t=42 A0 observe() -> ok +9t [T 18.99 P 23.35 B 19.54]
t=49 A0 gather(resource_node=7) -> started +7t [T 18.80 P 23.03 B 19.45]
t=58 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=25) [T 18.58 P 22.68 B 19.35]
t=73 A0 observe() -> ok +14t [T 18.25 P 22.13 B 19.19]
t=85 A0 gather(resource_node=7) -> started +12t [T 17.94 P 21.62 B 19.05]
t=105 A1 observe() -> ok +19t [T 17.48 P 20.87 B 18.84]
t=114 A1 gather(resource_node=10) -> started +9t [T 17.24 P 20.47 B 18.73]
t=123 A0 gather(resource_node=7) -> started +8t STALE(ended,age=37) [T 17.02 P 20.12 B 18.63]
t=135 A1 observe() -> ok +11t [T 16.76 P 19.69 B 18.51]
t=143 A1 move_to(target_zone=0) -> pending +8t [T 16.54 P 19.33 B 18.41]
t=162 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=38) [T 16.09 P 18.58 B 18.20]
t=173 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=29) [T 15.82 P 18.15 B 18.08]
t=183 A1 observe() -> ok +9t [T 15.61 P 17.80 B 17.98]
t=191 A1 deposit(target=0,slot=2) -> success +8t [T 15.39 P 20.44 B 17.88]
t=201 A1 process(input_slot=1,station=0) -> started +9t [T 15.15 P 20.05 B 17.77]
t=212 A0 observe() -> ok +10t [T 14.91 P 19.66 B 17.66]
t=220 A0 process(input_slot=0,station=0) -> started +8t [T 14.70 P 19.30 B 17.56]
t=229 A1 observe() -> ok +8t [T 14.50 P 18.99 B 17.47]
t=236 A1 deposit(target=0,slot=0) -> success +7t [T 14.31 P 21.67 B 17.38]
t=247 A0 observe() -> ok +10t [T 14.07 P 21.28 B 17.27]
t=255 A0 deposit(target=0,slot=3) -> success +8t [T 16.86 P 20.92 B 17.17]
t=269 A0 process(input_slot=1,station=0) -> started +13t [T 16.52 P 20.37 B 17.02]
t=281 A1 move_to(target_zone=1) -> pending +11t [T 16.23 P 19.90 B 16.89]
t=294 A0 observe() -> ok +12t [T 15.94 P 19.43 B 16.75]
t=305 A0 deposit(target=0,slot=0) -> success +11t [T 18.66 P 18.96 B 16.62]
t=317 A1 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=35) [T 18.37 P 18.48 B 16.49]
t=332 A0 process(input_slot=2,station=0) -> started +14t [T 18.01 P 17.89 B 16.32]
t=345 A1 observe() -> ok +12t [T 17.72 P 17.42 B 16.19]
t=365 A1 gather(resource_node=8) -> started +20t [T 17.22 P 16.59 B 15.96]
t=377 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=44) [T 19.93 P 16.12 B 15.83]
t=390 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 19.62 P 15.61 B 15.68]
t=406 A1 observe() -> ok +15t [T 19.26 P 15.02 B 15.52]
t=418 A1 process(input_slot=0,station=0) -> started +12t [T 18.94 P 14.51 B 15.37]
t=430 A1 observe() -> ok +11t [T 18.68 P 14.08 B 15.25]
t=452 A1 deposit(target=0,slot=2) -> success +22t [T 18.13 P 13.17 B 17.00]
t=465 A1 process(input_slot=1,station=0) -> started +12t [T 17.82 P 12.66 B 16.86]
t=479 A1 observe() -> ok +13t [T 17.50 P 12.15 B 16.71]
t=488 A1 deposit(target=0,slot=0) -> success +9t [T 17.26 P 11.75 B 18.60]
t=502 A0 move_to(target_zone=3) -> pending +13t [T 16.93 P 11.20 B 18.45]
t=513 A1 move_to(target_zone=1) -> pending +10t [T 16.66 P 10.77 B 18.33]
t=524 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=21) [T 16.40 P 10.34 B 18.20]
t=536 A1 observe() -> ok +11t [T 16.14 P 9.90 B 18.08]
t=546 A1 gather(resource_node=7) -> started +10t [T 15.87 P 9.47 B 17.96]
t=556 A0 gather(resource_node=10) -> started +9t STALE(ended,age=31) [T 15.63 P 9.08 B 17.85]
t=570 A0 observe() -> ok +13t [T 15.32 P 8.56 B 17.71]
t=581 A0 move_to(target_zone=0) -> pending +11t [T 15.03 P 8.09 B 17.57]
t=599 A1 observe() -> ok +17t [T 14.62 P 7.42 B 17.39]
t=612 A1 gather(resource_node=7) -> started +13t [T 14.29 P 6.87 B 17.23]
t=633 A0 observe() -> ok +20t [T 13.81 P 6.09 B 17.01]
t=657 A0 process(input_slot=0,station=0) -> started +24t [T 13.21 P 5.10 B 16.74]
t=684 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=71) [T 12.56 P 4.04 B 16.44]
t=697 A0 observe() -> ok +12t [T 12.27 P 3.57 B 16.31]
t=717 A0 deposit(target=0,slot=2) -> success +20t [T 11.77 P 5.74 B 16.07]
t=730 A0 process(input_slot=1,station=0) -> started +12t [T 11.46 P 5.23 B 15.93]
t=748 A0 observe() -> ok +17t [T 11.05 P 4.56 B 15.74]
t=759 A0 deposit(target=0,slot=0) -> success +11t [T 10.76 P 7.09 B 15.61]
t=772 A1 observe() -> ok +12t [T 10.47 P 6.61 B 15.48]
t=785 A1 process(input_slot=0,station=0) -> started +13t [T 10.14 P 6.06 B 15.32]
t=803 A0 move_to(target_zone=1) -> pending +17t [T 9.70 P 5.35 B 15.12]
t=817 A1 observe() -> ok +13t [T 9.39 P 4.84 B 14.98]
t=828 A1 deposit(target=0,slot=2) -> success +11t [T 12.10 P 4.37 B 14.85]
t=840 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=36) [T 11.82 P 3.90 B 14.72]
t=856 A1 move_to(target_zone=3) -> pending +15t [T 11.43 P 3.27 B 14.54]
t=869 A0 gather(resource_node=8) -> started +12t STALE(ended,age=28) [T 11.12 P 2.76 B 14.40]
t=890 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=33) [T 10.62 P 1.93 B 14.16]
t=908 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=38) [T 10.18 P 1.22 B 13.96]
t=922 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=31) [T 9.85 P 0.67 B 13.81]
t=939 A0 observe() -> ok +16t [T 9.46 P 0.04 B 13.63]
t=952 A0 process(input_slot=0,station=0) -> started +13t [T 9.13 P 0.00 B 13.48]
t=967 A1 observe() -> ok +14t [T 8.79 P 0.00 B 13.32]
t=980 A1 process(input_slot=0,station=0) -> started +13t [T 8.46 P 0.00 B 13.17]
t=998 A0 observe() -> ok +17t [T 8.05 P 0.00 B 12.98]
t=1011 A0 deposit(target=0,slot=2) -> success +13t [T 7.71 P 0.00 B 14.83]
t=1025 A1 observe() -> ok +13t [T 7.40 P 0.00 B 14.68]
t=1040 A1 deposit(target=0,slot=2) -> success +15t [T 7.02 P 2.96 B 14.51]
t=1061 A1 process(input_slot=1,station=0) -> started +20t [T 6.51 P 2.13 B 14.28]
t=1076 A1 observe() -> ok +14t [T 6.18 P 1.58 B 14.12]
t=1088 A1 deposit(target=0,slot=0) -> success +12t [T 8.86 P 1.07 B 13.98]
t=1102 A1 move_to(target_zone=3) -> pending +13t [T 8.53 P 0.52 B 13.82]
t=1120 A0 process(input_slot=1,station=0) -> started +17t [T 8.10 P 0.00 B 13.62]
t=1141 A1 observe() -> ok +20t [T 7.62 P 0.00 B 13.40]
t=1189 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +13t STALE(ended,age=68) [T 6.44 P 0.00 B 12.86]
t=1198 A0 deposit(target=0,slot=0) -> success +8t [T 6.22 P 0.00 B 14.76]
t=1209 A1 gather(resource_node=10) -> started +10t [T 5.96 P 0.00 B 14.64]
t=1219 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 5.72 P 0.00 B 14.53]
t=1228 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 5.50 P 0.00 B 14.43]
t=1237 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 5.29 P 0.00 B 14.33]
t=1246 A1 gather(resource_node=10) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 5.07 P 0.00 B 14.23]
t=1276 A1 move_to(target_zone=0) -> pending +29t [T 4.35 P 0.00 B 13.90]
t=1290 A0 move_to(target_zone=1) -> pending +13t [T 4.02 P 0.00 B 13.75]
t=1301 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 3.75 P 0.00 B 13.63]
t=1313 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 3.46 P 0.00 B 13.49]
t=1330 A1 process(input_slot=0,station=0) -> started +16t [T 3.06 P 0.00 B 13.31]
t=1340 A1 observe() -> ok +9t [T 2.84 P 0.00 B 13.21]
t=1349 A1 observe() -> ok +9t [T 2.62 P 0.00 B 13.11]
t=1356 A1 deposit(target=0,slot=0) -> success +7t [T 2.43 P 2.96 B 13.02]
t=1367 A1 process(input_slot=1,station=0) -> started +10t [T 2.17 P 2.53 B 12.90]
t=1378 A1 observe() -> ok +10t [T 1.93 P 2.13 B 12.79]
t=1385 A1 deposit(target=0,slot=0) -> success +7t [T 1.74 P 4.82 B 12.70]
t=1395 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=104) [T 1.50 P 4.43 B 12.59]
t=1414 A0 gather(resource_node=7) -> started +18t STALE(ended,age=18) [T 1.04 P 3.68 B 12.38]
t=1424 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 0.80 P 3.28 B 12.27]
t=1434 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 0.56 P 2.89 B 12.16]
t=1445 A0 gather(resource_node=7) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 0.30 P 2.46 B 12.04]
t=1453 A0 move_to(target_zone=0) -> pending +7t [T 0.10 P 2.14 B 11.95]
t=1463 A0 observe() -> ok +9t [T 0.00 P 1.79 B 11.85]
t=1473 A0 observe() -> ok +10t [T 0.00 P 1.39 B 11.74]
t=1484 A0 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.92 B 11.61]
t=1498 A0 observe() -> ok +13t [T 0.00 P 0.41 B 11.46]
t=1510 A0 deposit(target=0,slot=0) -> success +12t [T 2.98 P 0.00 B 11.32]
t=1521 A0 process(input_slot=1,station=0) -> started +10t [T 2.71 P 0.00 B 11.20]
t=1538 A0 observe() -> ok +16t [T 2.33 P 0.00 B 11.02]
t=1548 A0 observe() -> ok +10t [T 2.09 P 0.00 B 10.91]
t=1555 A0 deposit(target=0,slot=0) -> success +7t [T 4.90 P 0.00 B 10.82]
t=1569 A1 process(input_slot=2,station=0) -> started +13t [T 4.56 P 0.00 B 10.67]
t=1581 A1 observe() -> ok +11t [T 4.30 P 0.00 B 10.55]
t=1590 A1 observe() -> ok +9t [T 4.08 P 0.00 B 10.45]
t=1600 A1 deposit(target=0,slot=0) -> success +10t [T 3.82 P 2.96 B 10.33]
t=1611 A1 process(input_slot=3,station=0) -> started +10t [T 3.55 P 2.53 B 10.20]
t=1621 A1 observe() -> ok +9t [T 3.34 P 2.17 B 10.10]
t=1630 A1 deposit(target=0,slot=0) -> success +9t [T 3.10 P 4.78 B 9.99]
t=1643 A0 process(input_slot=2,station=0) -> started +12t [T 2.78 P 4.27 B 9.85]
t=1658 A0 observe() -> ok +14t [T 2.45 P 3.72 B 9.70]
t=1692 A0 deposit(target=0,slot=0) -> success +34t [T 4.61 P 2.34 B 9.31]
t=1710 A1 move_to(target_zone=3) -> pending +17t [T 4.18 P 1.63 B 9.11]
t=1729 A0 process(input_slot=3,station=0) -> started +18t [T 3.72 P 0.88 B 8.90]
t=1754 A0 observe() -> ok +24t [T 3.14 P 0.00 B 8.64]
t=1768 A0 deposit(target=0,slot=0) -> success +14t [T 5.78 P 0.00 B 8.47]
t=1783 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=72) [T 5.42 P 0.00 B 8.31]
t=1802 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 4.97 P 0.00 B 8.10]
t=1821 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 4.51 P 0.00 B 7.89]
t=1860 A1 gather(resource_node=10) -> started +38t STALE(ended,age=38) [T 3.58 P 0.00 B 7.46]
t=1879 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 3.12 P 0.00 B 7.25]
t=1892 A1 observe() -> ok +12t [T 2.83 P 0.00 B 7.11]
t=1906 A1 process(input_slot=0,station=0) -> started +14t [T 2.47 P 0.00 B 6.95]
t=1923 A1 observe() -> ok +16t [T 2.09 P 0.00 B 6.77]
