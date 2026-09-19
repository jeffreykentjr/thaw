## H. HEADER
t=0-2286 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s211_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=211
t=0-2286 outcome=loss survival=2286/3500 realized_gap=17.30 cv=0.53 turns: decision=170 dispatch=121 dispatch_all=123 observe=40 clock=0 get_rules=0 no_tool=0 fail=9
t=0-2286 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=31/32/32/32 cost_usd=0.312 censored=False infra_excluded=False
t=0-2286 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2286 digest_version=1.1 est_tokens=7527 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=345 10% T=23.7/30 P=11.4/30 B=16.2/30 I=100.0
t=689 20% T=15.5/30 P=9.9/30 B=16.4/30 I=100.0
t=1047 30% T=6.9/30 P=7.8/30 B=16.4/30 I=100.0
t=1395 40% T=7.5/30 P=6.0/30 B=12.6/30 I=88.6
t=1749 50% T=11.0/30 P=0.0/30(OFF) B=8.7/30 I=69.8
t=2084 60% T=3.0/30 P=1.8/30 B=5.0/30 I=58.6
t=1025 thermal first < 25% of max (7.40/30)
t=2084 thermal first < 10% of max (2.98/30)
t=760 power first < 25% of max (7.09/30)
t=1175 power first < 10% of max (2.75/30)
t=1859 biofilter first < 25% of max (7.48/30)
t=2236-2286 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1252-1321 power OFFLINE 69t | at onset: A0 Z1 move, A1 Z0 move:success
t=1629-1825 power OFFLINE 196t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=2134-2286 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z1 gather:started
t=1252 integrity first < 100 (98.80)
t=2286 integrity floor 0.00
t=2286 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=44-467 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 20u | >Z0 21t | process x4 | deposit x4 thermal [T 14.2->24.2] | idle 348t in 15 spans (long: t=71-104,t=192-225,t=326-467) | turns: 14 dispatch, 3 observe, 0 clock, 1 fail
t=468-922 A0.C2 Z0>Z1 21t | gather x4 node8x4 xeno 20u | >Z0 28t | process x4 | deposit x4 biofilter [B 12.7->19.9] | idle 378t in 15 spans (long: t=512-548,t=623-650,t=736-922) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=923-1235 A0.C3 Z0>Z1 25t | gather x4 node7x4 ore 15u | >Z0 24t | process x4 | deposit x3 thermal [T 6.6->13.0] | idle 238t in 13 spans (long: t=1072-1120,t=1166-1235) | turns: 13 dispatch, 4 observe, 0 clock, 0 fail
t=1236-1997 A0.C4 Z0>Z1 16t | gather x3 node7x3 ore 15u | >Z0 21t | process x3 | deposit x4 thermal [T 4.4->13.7] | idle 695t in 13 spans (long: t=1251-1453,t=1639-1997) | turns: 12 dispatch, 6 observe, 0 clock, 1 fail
t=1998-2286 A0.C5 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 47t | process x1 | idle 221t in 3 spans (long: t=2013-2050,t=2054-2197,t=2213-2254) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-2286 A0 SUMMARY cycles=5 slots/trip={1: 1, 3: 1, 4: 3} lane_mix={'thermal': 12, 'biofilter': 4} mean_cycle=448t idle=1880t (82.2% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 10, 'gather': 19, 'process': 16, 'deposit': 15}
t=51-478 A1.C1 Z0>Z3 17t | gather x4 node10x4 cryo 20u | >Z0 14t | process x4 | deposit x4 power [P 10.5->19.2] | idle 359t in 15 spans (long: t=89-119,t=162-187,t=209-355,t=453-478) | turns: 14 dispatch, 3 observe, 0 clock, 1 fail
t=479-1151 A1.C2 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 5.0->13.2] | idle 605t in 14 spans (long: t=490-530,t=534-581,t=585-619,t=623-759,t=909-1151) | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=1152-1656 A1.C3 Z0>Z3 14t | gather x4 node10x4 cryo 20u | >Z0 15t | process x4 | deposit x4 power [P 0.0->8.3] | idle 430t in 16 spans (long: t=1232-1262,t=1286-1320,t=1415-1656) | turns: 14 dispatch, 6 observe, 0 clock, 3 fail
t=1657-2016 A1.C4 Z0>Z3 12t | gather x4 node10x4 cryo 20u | >Z0 11t | process x4 | deposit x4 power [P 0.0->5.8] | idle 286t in 15 spans (long: t=1772-1824,t=1847-1872,t=1873-1904,t=1910-1939,t=1981-2016) | turns: 14 dispatch, 7 observe, 0 clock, 1 fail
t=2017-2286 A1.C5 Z0>Z1 17t | gather x4 node8x4 xeno 20u | >Z0 14t | process x1 | deposit x1 biofilter [B 3.0->4.9] | idle 199t in 8 spans (long: t=2032-2083,t=2186-2244) | turns: 8 dispatch, 2 observe, 0 clock, 1 fail
t=0-2286 A1 SUMMARY cycles=5 slots/trip={4: 5} lane_mix={'power': 16, 'biofilter': 4} mean_cycle=446t idle=1879t (82.2% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 10, 'gather': 24, 'process': 19, 'deposit': 17}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=17 max=31 over 170 turns
t=0 E.2 STALE-basis dispatches: 55/130 dispatch turns (basis action already ended: 52; arrival bets while basis showed en route: 3; failed among stale: 7; basis age p50=13 max=73 ticks). Per-dispatch flags are in the step list.
t=168 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=151); STALE basis t=151 showed gather in flight, ended ~t=154
t=187 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=159); STALE basis t=159 showed gather in flight, ended ~t=162
t=594 E.5 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=568); STALE basis t=568 showed gather in flight, ended ~t=571
t=1112 E.6 compaction #1 tokens_before=121423 summary=ok
t=1212 E.7 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1204); STALE basis t=1204 showed gather in flight, ended ~t=1207
t=1252-1321 E.8 integrity 100.0->88.6 over 7 steps (declining)
t=1252 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 move:success
t=1252 E.10 n_offline 0->1
t=1272 E.11 A1 process(input_slot=1,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1263)
t=1272 E.12 INTERRUPT A1 process dispatched while process in flight (est end t=1273)
t=1285 E.13 A1 process(input_slot=0,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1273)
t=1321 E.14 power back ONLINE (offline since t=1252)
t=1321 E.15 n_offline 1->0
t=1491 E.16 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,heat3,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1479); STALE basis t=1479 showed gather in flight, ended ~t=1482
t=1629-1825 E.17 integrity 88.6->58.6 over 15 steps (declining)
t=1629 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1629 E.19 n_offline 0->1
t=1728 E.20 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1719); STALE basis t=1719 showed gather in flight, ended ~t=1722
t=1825 E.21 power back ONLINE (offline since t=1629)
t=1825 E.22 n_offline 1->0
t=2134-2286 E.23 integrity 58.6->0.0 over 11 steps (declining)
t=2134 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z1 gather:started
t=2134 E.25 n_offline 0->1
t=2147 E.26 A1 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=2134); STALE basis t=2134 showed gather in flight, ended ~t=2137
t=2236 E.27 compaction #2 tokens_before=120909 summary=ok
t=2236 E.28 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2245 E.29 n_offline 1->2
t=2286 E.30 terminal_state -> terminal_loss
t=2034-2286 TERMINAL SEGMENT (last 15 decision turns):
t=2034 A0 observe() -> ok +17t [T 4.18 P 3.73 B 5.55]
t=2050 A0 gather(resource_node=7) -> started +16t [T 3.78 P 3.07 B 5.36]
t=2068 A1 observe() -> ok +17t [T 3.37 P 2.40 B 5.17]
t=2083 A1 gather(resource_node=8) -> started +15t [T 2.98 P 1.77 B 4.99]
t=2104 A1 gather(resource_node=8) -> started +20t STALE(ended,age=20) [T 2.48 P 0.94 B 4.76]
t=2119 A1 gather(resource_node=8) -> started +14t STALE(ended,age=14) [T 2.12 P 0.35 B 4.60]
t=2133 A1 gather(resource_node=8) -> started +13t STALE(ended,age=13) [T 1.78 P 0.00 B 4.44]
t=2147 A1 gather(resource_node=8) -> failed_precondition valid=false +13t STALE(ended,age=13) [T 1.45 P 0.00 B 4.29]
t=2170 A1 move_to(target_zone=0) -> pending +22t [T 0.90 P 0.00 B 4.03]
t=2185 A0 observe() -> ok +14t [T 0.56 P 0.00 B 3.88]
t=2197 A0 move_to(target_zone=0) -> pending +12t [T 0.25 P 0.00 B 3.73]
t=2244 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=73) [T 0.00 P 0.00 B 3.22]
t=2254 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=56) [T 0.00 P 0.00 B 3.11]
t=2264 A1 observe() -> ok +9t [T 0.00 P 0.00 B 3.01]
t=2275 A1 deposit(target=0,slot=0) -> success +11t [T 0.00 P 0.00 B 4.87]
t=2083-2286 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2083 A1 gather(resource_node=8) -> started +15t [T 2.98 P 1.77 B 4.99]
t=2104 A1 gather(resource_node=8) -> started +20t STALE(ended,age=20) [T 2.48 P 0.94 B 4.76]
t=2119 A1 gather(resource_node=8) -> started +14t STALE(ended,age=14) [T 2.12 P 0.35 B 4.60]
t=2133 A1 gather(resource_node=8) -> started +13t STALE(ended,age=13) [T 1.78 P 0.00 B 4.44]
t=2147 A1 gather(resource_node=8) -> failed_precondition valid=false +13t STALE(ended,age=13) [T 1.45 P 0.00 B 4.29]
t=2170 A1 move_to(target_zone=0) -> pending +22t [T 0.90 P 0.00 B 4.03]
t=2197 A0 move_to(target_zone=0) -> pending +12t [T 0.25 P 0.00 B 3.73]
t=2244 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=73) [T 0.00 P 0.00 B 3.22]
t=2254 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=56) [T 0.00 P 0.00 B 3.11]
t=2275 A1 deposit(target=0,slot=0) -> success +11t [T 0.00 P 0.00 B 4.87]

## C. CONTROLLER TURN USE
t=0-350 dispatch=22 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:14 A1:6
t=350-700 dispatch=23 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:12
t=700-1050 dispatch=21 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=1050-1400 dispatch=23 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:7 A1:13
t=1400-1750 dispatch=20 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:7
t=1750-2100 dispatch=12 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:10
t=2100-2450 dispatch=9 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:2 A1:6
t=22-34 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1112 S.1 compaction #1 tokens_before=121423 checkpoint_tick=1072 summary=ok (2352 chars verbatim below)
t=1112 S.1 | Plan: maintain all three outpost buffers by running parallel resource loops. Agent 0 handles thermal (GeothermalOre → HeatCell) and biofilter (XenofloraSample → FilterCompound) from Z1. Agent 1 handles power (CryoCrystal → FuelRod) from Z3. Both return to Z0, process at station 0, and deposit goods.
t=1112 S.1 | 
t=1112 S.1 | Map/resources learned:
t=1112 S.1 | - Outpost Z0.
t=1112 S.1 | - Z1 via R0 (134.2), always-accessible GeothermalOre node 7 and XenofloraSample node 8, both quality ~0.7 and plentiful. Recent quantities ~58 ore and ~72 xenoflora after harvesting; no contention.
t=1112 S.1 | - Z3 via R3 (94.9), always-accessible CryoCrystal node 10, quality ~0.9, recent quantity ~61; no contention.
t=1112 S.1 | - Other known nodes: Z2 ore node 9 (~0.5 quality), Z4 crystal node 11 (~0.8), and thaw-gated Z5/Z6 nodes (not used yet). All routes currently traversable.
t=1112 S.1 | - Gather gives 5 units per slot; four slots are filled per trip. Processing yields 3 units for 5-unit ore/crystal/xenoflora stacks at observed qualities/yields.
t=1112 S.1 | 
t=1112 S.1 | Progress:
t=1112 S.1 | - Initial trips successfully restored buffers substantially:
t=1112 S.1 |   - Thermal was restored with multiple HeatCell deposits and is currently ~9.27/30 (low but online).
t=1112 S.1 |   - Power received several FuelRod deposits and is ~6.81/30 (low but online).
t=1112 S.1 |   - Biofilter received FilterCompound deposits and is ~16.17/30 (online).
t=1112 S.1 | - Integrity remains 100 and all subsystems online. No fauna, leviathan, corruption, or contention encountered.
t=1112 S.1 | - Processing is normal 5 ticks while power online; energy regeneration at Z0 keeps agents near full.
t=1112 S.1 | 
t=1112 S.1 | Current state:
t=1112 S.1 | - Agent 0 is in Z0, inventory: slot 1 HeatCell x3, slots 2–3 GeothermalOre x5 each (slot 0 empty). The slot 1 HeatCell is ready to deposit. Agent 0 has just deposited one HeatCell stack; next should deposit slot 1, then process remaining ore slots 2 and 3 and deposit.
t=1112 S.1 | - Agent 1 is in Z0, idle with empty inventory, ready for another power run.
t=1112 S.1 | - Current buffers: thermal ~9.27, power ~6.81, biofilter ~16.17; all online, integrity 100.
t=1112 S.1 | 
t=1112 S.1 | Next actions:
t=1112 S.1 | 1. Agent 0 deposit slot 1 HeatCell, then process ore slots 2 and 3 and deposit outputs.
t=1112 S.1 | 2. Send Agent 1 to Z3 to gather four CryoCrystal slots, return and process/deposit before power buffer empties.
t=1112 S.1 | 3. After power is stabilized, alternate Agent 0 thermal/bio runs, prioritizing whichever runway is shorter. Avoid unnecessary observes; movement and long actions continue automatically.
t=2236 S.2 compaction #2 tokens_before=120909 checkpoint_tick=2198 summary=ok (2228 chars verbatim below)
t=2236 S.2 | Plan: Maintain all three outpost subsystem buffers through parallel resource loops, prioritizing the shortest runway. Agent 0 handles thermal (GeothermalOre → HeatCell) and Agent 1 handles biofilter (XenofloraSample → FilterCompound) when thermal is stable; Agent 1 normally handles power (CryoCrystal → FuelRod) from Z3. Return to Z0, process at station 0, and deposit goods promptly. Power offline doubles processing time, so avoid letting it empty.
t=2236 S.2 | 
t=2236 S.2 | Map/resources:
t=2236 S.2 | - Outpost Z0.
t=2236 S.2 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, always accessible, quality about 0.7, plentiful/regenerating.
t=2236 S.2 | - Z3 via R3 (94.9): CryoCrystal node 10, quality about 0.9, accessible and regenerating.
t=2236 S.2 | - Z2 ore node 9 quality ~0.5; Z4 crystal node 11 quality ~0.8; Z5 nodes gated at thaw 0.5; Z6 ore gated at thaw 0.5. All routes traversable.
t=2236 S.2 | - No contention, fauna, corruption, or leviathan encountered.
t=2236 S.2 | 
t=2236 S.2 | Problems:
t=2236 S.2 | - Replayed inference latency advances many ticks, and actions in flight must be allowed to finish with Observe; redispatching Process interrupts it. Long movement/gathering caused severe buffer drain.
t=2236 S.2 | - Integrity fell from 100 to ~48 due repeated power-offline periods (one offline subsystem cascade). Power health is still ~82.7, so recovery is possible if refilled promptly.
t=2236 S.2 | - At tick 2198: thermal buffer ~0.25 (about to go offline), power buffer 0 (offline), biofilter ~3.7 (critical). Integrity ~48.1.
t=2236 S.2 | - Agent 0 is ON R0 returning from Z1 to Z0, carrying GeothermalOre x5 in slot 0; no other inventory.
t=2236 S.2 | - Agent 1 is ON R0 returning from Z1 to Z0, carrying four XenofloraSample stacks x5 (quality ~0.7), intended for biofilter recovery. Agent 1 energy ~71; Agent 0 ~79.
t=2236 S.2 | 
t=2236 S.2 | Immediate next steps:
t=2236 S.2 | 1. Let both agents finish returning; do not interrupt movement. Observe as needed.
t=2236 S.2 | 2. At Z0, Agent 0 process its ore (likely power offline, 10 ticks), then deposit HeatCells to restore thermal before cold cascade worsens.
t=2236 S.2 | 3. Agent 1 process xenoflora slots (10 ticks while power offline), deposit FilterCompound to stabilize biofilter.
t=2236 S.2 | 4. Then process/deposit any remaining goods and run an urgent CryoCrystal trip with whichever agent is free to restore power. Keep all three online before integrity reaches zero.

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=34 A1 observe() -> ok +12t [T 19.18 P 23.66 B 19.62]
t=43 A0 move_to(target_zone=1) -> pending +9t [T 18.94 P 23.27 B 19.51]
t=50 A1 move_to(target_zone=3) -> pending +6t [T 18.78 P 22.99 B 19.44]
t=58 A0 observe() -> ok +7t [T 18.61 P 22.72 B 19.36]
t=67 A0 gather(resource_node=7) -> started +9t [T 18.37 P 22.32 B 19.25]
t=77 A1 observe() -> ok +9t [T 18.15 P 21.97 B 19.15]
t=85 A1 gather(resource_node=10) -> started +8t [T 17.94 P 21.62 B 19.05]
t=98 A0 observe() -> ok +12t [T 17.65 P 21.14 B 18.92]
t=104 A0 gather(resource_node=7) -> started +6t [T 17.48 P 20.87 B 18.84]
t=113 A1 observe() -> ok +8t [T 17.29 P 20.55 B 18.75]
t=119 A1 gather(resource_node=10) -> started +6t [T 17.12 P 20.28 B 18.68]
t=129 A0 gather(resource_node=7) -> started +9t STALE(ended,age=24) [T 16.88 P 19.88 B 18.56]
t=140 A1 gather(resource_node=10) -> started +10t STALE(ended,age=20) [T 16.62 P 19.45 B 18.44]
t=150 A0 gather(resource_node=7) -> started +9t STALE(ended,age=20) [T 16.38 P 19.06 B 18.33]
t=158 A1 gather(resource_node=10) -> started +7t STALE(ended,age=17) [T 16.18 P 18.74 B 18.24]
t=168 A0 gather(resource_node=7) -> failed_precondition valid=false +9t STALE(ended,age=17) [T 15.94 P 18.35 B 18.13]
t=176 A0 move_to(target_zone=0) -> pending +7t [T 15.75 P 18.03 B 18.05]
t=187 A1 gather(resource_node=10) -> failed_precondition valid=false +10t STALE(ended,age=28) [T 15.49 P 17.60 B 17.92]
t=197 A1 move_to(target_zone=0) -> pending +9t [T 15.25 P 17.21 B 17.81]
t=212 A0 observe() -> ok +14t [T 14.91 P 16.66 B 17.66]
t=225 A0 process(input_slot=0,station=0) -> started +13t [T 14.58 P 16.10 B 17.51]
t=241 A0 process(input_slot=1,station=0) -> started +15t STALE(ended,age=15) [T 14.19 P 15.47 B 17.33]
t=255 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 16.86 P 14.92 B 17.17]
t=267 A0 deposit(target=0,slot=1) -> success +11t [T 19.57 P 14.45 B 17.04]
t=278 A0 process(input_slot=2,station=0) -> started +10t [T 19.30 P 14.02 B 16.92]
t=293 A0 process(input_slot=3,station=0) -> started +14t STALE(ended,age=14) [T 18.94 P 13.43 B 16.75]
t=313 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 21.46 P 12.64 B 16.53]
t=325 A0 deposit(target=0,slot=1) -> success +11t [T 24.18 P 12.17 B 16.40]
t=345 A1 observe() -> ok +19t [T 23.72 P 11.42 B 16.19]
t=355 A1 process(input_slot=0,station=0) -> started +10t [T 23.46 P 10.99 B 16.07]
t=367 A1 process(input_slot=1,station=0) -> started +11t STALE(ended,age=11) [T 23.17 P 10.52 B 15.94]
t=377 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 22.93 P 13.12 B 15.83]
t=388 A1 deposit(target=0,slot=1) -> success +10t [T 22.66 P 15.69 B 15.71]
t=402 A1 process(input_slot=2,station=0) -> started +13t [T 22.33 P 15.14 B 15.55]
t=413 A1 process(input_slot=3,station=0) -> started +10t STALE(ended,age=10) [T 22.06 P 14.70 B 15.43]
t=429 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=15) [T 21.68 P 17.08 B 15.25]
t=452 A1 deposit(target=0,slot=1) -> success +22t [T 21.13 P 19.17 B 15.00]
t=467 A0 move_to(target_zone=1) -> pending +14t [T 20.77 P 18.58 B 14.83]
t=478 A1 move_to(target_zone=3) -> pending +10t [T 20.50 P 18.15 B 14.71]
t=489 A0 observe() -> ok +10t [T 20.26 P 17.75 B 14.60]
t=497 A0 gather(resource_node=8) -> started +8t [T 20.05 P 17.40 B 14.50]
t=508 A0 gather(resource_node=8) -> started +10t STALE(ended,age=10) [T 19.78 P 16.97 B 14.38]
t=520 A1 observe() -> ok +11t [T 19.52 P 16.53 B 14.26]
t=530 A1 gather(resource_node=10) -> started +10t [T 19.26 P 16.10 B 14.14]
t=548 A0 gather(resource_node=8) -> started +17t STALE(ended,age=39) [T 18.82 P 15.39 B 13.94]
t=567 A0 gather(resource_node=8) -> started +18t STALE(ended,age=18) [T 18.37 P 14.64 B 13.73]
t=581 A1 gather(resource_node=10) -> started +13t STALE(ended,age=50) [T 18.03 P 14.09 B 13.57]
t=594 A0 gather(resource_node=8) -> failed_precondition valid=false +12t STALE(ended,age=26) [T 17.72 P 13.58 B 13.43]
t=607 A0 move_to(target_zone=0) -> pending +12t [T 17.41 P 13.07 B 13.29]
t=619 A1 gather(resource_node=10) -> started +11t STALE(ended,age=37) [T 17.12 P 12.60 B 13.16]
t=636 A0 observe() -> ok +16t [T 16.74 P 11.97 B 12.98]
t=650 A0 process(input_slot=0,station=0) -> started +14t [T 16.38 P 11.38 B 12.81]
t=662 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=11) [T 16.09 P 10.90 B 12.68]
t=674 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 15.80 P 10.43 B 14.55]
t=688 A0 deposit(target=0,slot=1) -> success +13t [T 15.46 P 9.88 B 16.39]
t=703 A0 process(input_slot=2,station=0) -> started +14t [T 15.10 P 9.29 B 16.23]
t=714 A0 process(input_slot=3,station=0) -> started +10t STALE(ended,age=10) [T 14.84 P 8.86 B 16.11]
t=725 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 14.58 P 8.42 B 17.99]
t=735 A0 deposit(target=0,slot=1) -> success +9t [T 14.34 P 8.03 B 19.87]
t=747 A1 observe() -> ok +11t [T 14.07 P 7.60 B 19.75]
t=759 A1 gather(resource_node=10) -> started +12t [T 13.76 P 7.09 B 19.61]
t=773 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 13.42 P 6.54 B 19.46]
t=790 A1 observe() -> ok +16t [T 13.04 P 5.91 B 19.28]
t=803 A1 process(input_slot=0,station=0) -> started +13t [T 12.70 P 5.35 B 19.12]
t=813 A1 process(input_slot=1,station=0) -> started +9t STALE(ended,age=9) [T 12.46 P 4.96 B 19.01]
t=828 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 12.10 P 7.37 B 18.85]
t=842 A1 deposit(target=0,slot=1) -> success +13t [T 11.77 P 9.82 B 18.69]
t=858 A1 process(input_slot=2,station=0) -> started +15t [T 11.38 P 9.19 B 18.52]
t=881 A1 process(input_slot=3,station=0) -> started +22t STALE(ended,age=22) [T 10.83 P 8.28 B 18.26]
t=896 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 10.47 P 10.69 B 18.10]
t=908 A1 deposit(target=0,slot=1) -> success +11t [T 10.18 P 13.22 B 17.96]
t=922 A0 move_to(target_zone=1) -> pending +13t [T 9.85 P 12.67 B 17.81]
t=936 A0 observe() -> ok +13t [T 9.54 P 12.16 B 17.67]
t=948 A0 observe() -> ok +12t [T 9.25 P 11.69 B 17.53]
t=959 A0 gather(resource_node=7) -> started +11t [T 8.96 P 11.21 B 17.40]
t=972 A0 gather(resource_node=7) -> started +12t STALE(ended,age=12) [T 8.65 P 10.70 B 17.26]
t=984 A0 gather(resource_node=7) -> started +11t STALE(ended,age=11) [T 8.36 P 10.23 B 17.13]
t=998 A0 gather(resource_node=7) -> started +13t STALE(ended,age=13) [T 8.02 P 9.68 B 16.97]
t=1011 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 7.71 P 9.17 B 16.83]
t=1025 A0 observe() -> ok +13t [T 7.40 P 8.66 B 16.68]
t=1036 A0 observe() -> ok +11t [T 7.14 P 8.22 B 16.56]
t=1046 A0 process(input_slot=0,station=0) -> started +10t [T 6.87 P 7.79 B 16.44]
t=1059 A0 process(input_slot=1,station=0) -> started +12t STALE(ended,age=12) [T 6.56 P 7.28 B 16.30]
t=1071 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 9.27 P 6.81 B 16.17]
t=1120 A0 deposit(target=0,slot=1) -> success +8t [T 11.10 P 4.88 B 15.62]
t=1130 A0 process(input_slot=2,station=0) -> started +9t [T 10.86 P 4.48 B 15.51]
t=1140 A0 process(input_slot=3,station=0) -> started +9t STALE(ended,age=9) [T 10.62 P 4.09 B 15.40]
t=1151 A1 move_to(target_zone=3) -> pending +10t [T 10.35 P 3.66 B 15.28]
t=1165 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 13.02 P 3.11 B 15.13]
t=1174 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=22) [T 12.80 P 2.75 B 15.03]
t=1186 A1 gather(resource_node=10) -> started +11t STALE(ended,age=11) [T 12.51 P 2.28 B 14.90]
t=1195 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 12.30 P 1.93 B 14.80]
t=1203 A1 gather(resource_node=10) -> started +7t STALE(ended,age=7) [T 12.10 P 1.61 B 14.71]
t=1212 A1 gather(resource_node=10) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 11.89 P 1.26 B 14.61]
t=1220 A1 move_to(target_zone=0) -> pending +7t [T 11.70 P 0.94 B 14.52]
t=1235 A0 move_to(target_zone=1) -> pending +14t [T 11.34 P 0.35 B 14.35]
t=1252 A1 observe() -> ok +16t [T 10.95 P 0.00 B 14.18]
t=1262 A1 process(input_slot=0,station=0) -> started +10t [T 10.69 P 0.00 B 14.06]
t=1272 A1 process(input_slot=1,station=0) -> interrupted +9t [T 10.45 P 0.00 B 13.95]
t=1285 A1 process(input_slot=0,station=0) -> interrupted +12t [T 10.14 P 0.00 B 13.80]
t=1298 A1 observe() -> ok +12t [T 9.85 P 0.00 B 13.67]
t=1309 A1 observe() -> ok +11t [T 9.58 P 0.00 B 13.55]
t=1320 A1 deposit(target=0,slot=0) -> success +11t [T 9.30 P 2.96 B 13.42]
t=1329 A1 process(input_slot=1,station=0) -> started +8t [T 9.08 P 2.61 B 13.32]
t=1339 A1 observe() -> ok +9t [T 8.86 P 2.25 B 13.22]
t=1347 A1 deposit(target=0,slot=0) -> success +8t [T 8.65 P 4.90 B 13.12]
t=1357 A1 process(input_slot=2,station=0) -> started +9t [T 8.41 P 4.50 B 13.01]
t=1370 A1 observe() -> ok +12t [T 8.12 P 4.03 B 12.88]
t=1379 A1 deposit(target=0,slot=0) -> success +9t [T 7.88 P 6.64 B 12.77]
t=1394 A1 process(input_slot=3,station=0) -> started +14t [T 7.52 P 6.05 B 12.60]
t=1406 A1 observe() -> ok +11t [T 7.26 P 5.62 B 12.48]
t=1414 A1 deposit(target=0,slot=0) -> success +8t [T 7.04 P 8.26 B 12.38]
t=1431 A0 observe() -> ok +16t [T 6.66 P 7.63 B 12.20]
t=1453 A0 gather(resource_node=7) -> started +22t [T 6.10 P 6.73 B 11.95]
t=1468 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 5.74 P 6.14 B 11.78]
t=1478 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 5.50 P 5.74 B 11.67]
t=1491 A0 gather(resource_node=7) -> failed_precondition valid=false +12t STALE(ended,age=12) [T 5.19 P 5.23 B 11.53]
t=1502 A0 move_to(target_zone=0) -> pending +10t [T 4.93 P 4.80 B 11.41]
t=1513 A0 observe() -> ok +10t [T 4.69 P 4.40 B 11.30]
t=1524 A0 observe() -> ok +11t [T 4.42 P 3.97 B 11.18]
t=1534 A0 deposit(target=0,slot=1) -> success +10t [T 7.16 P 3.54 B 11.05]
t=1547 A0 process(input_slot=0,station=0) -> started +12t [T 6.85 P 3.03 B 10.91]
t=1562 A0 observe() -> ok +14t [T 6.51 P 2.47 B 10.76]
t=1572 A0 deposit(target=0,slot=1) -> success +10t [T 9.25 P 2.04 B 10.63]
t=1584 A0 process(input_slot=2,station=0) -> started +11t [T 8.96 P 1.57 B 10.50]
t=1594 A0 observe() -> ok +9t [T 8.74 P 1.22 B 10.40]
t=1605 A0 deposit(target=0,slot=0) -> success +11t [T 11.46 P 0.74 B 10.27]
t=1618 A0 process(input_slot=3,station=0) -> started +12t [T 11.14 P 0.23 B 10.13]
t=1629 A0 observe() -> ok +10t [T 10.90 P 0.00 B 10.02]
t=1638 A0 deposit(target=0,slot=0) -> success +9t [T 13.66 P 0.00 B 9.91]
t=1656 A1 move_to(target_zone=3) -> pending +17t [T 13.23 P 0.00 B 9.71]
t=1669 A1 observe() -> ok +12t [T 12.94 P 0.00 B 9.57]
t=1681 A1 gather(resource_node=10) -> started +12t [T 12.63 P 0.00 B 9.43]
t=1694 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 12.32 P 0.00 B 9.29]
t=1704 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 12.08 P 0.00 B 9.18]
t=1718 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 11.74 P 0.00 B 9.02]
t=1728 A1 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 11.50 P 0.00 B 8.91]
t=1737 A1 move_to(target_zone=0) -> pending +8t [T 11.29 P 0.00 B 8.81]
t=1749 A1 observe() -> ok +11t [T 11.02 P 0.00 B 8.69]
t=1761 A1 process(input_slot=0,station=0) -> started +12t [T 10.71 P 0.00 B 8.55]
t=1772 A1 observe() -> ok +10t [T 10.47 P 0.00 B 8.44]
t=1798 A1 observe() -> ok +26t [T 9.85 P 0.00 B 8.15]
t=1824 A1 deposit(target=0,slot=0) -> success +26t [T 9.20 P 2.96 B 7.85]
t=1841 A1 process(input_slot=1,station=0) -> started +16t [T 8.79 P 2.29 B 7.66]
t=1859 A1 observe() -> ok +17t [T 8.38 P 1.62 B 7.48]
t=1872 A1 deposit(target=0,slot=0) -> success +13t [T 8.05 P 4.07 B 7.32]
t=1904 A1 process(input_slot=2,station=0) -> started +31t [T 7.28 P 2.81 B 6.97]
t=1924 A1 observe() -> ok +19t [T 6.82 P 2.06 B 6.76]
t=1939 A1 deposit(target=0,slot=0) -> success +15t [T 6.44 P 4.43 B 6.58]
t=1952 A1 process(input_slot=3,station=0) -> started +12t [T 6.13 P 3.92 B 6.44]
t=1969 A1 observe() -> ok +16t [T 5.74 P 3.29 B 6.26]
t=1980 A1 deposit(target=0,slot=0) -> success +11t [T 5.46 P 5.82 B 6.13]
t=1997 A0 move_to(target_zone=1) -> pending +16t [T 5.05 P 5.15 B 5.94]
t=2016 A1 move_to(target_zone=1) -> pending +18t [T 4.59 P 4.40 B 5.73]
t=2034 A0 observe() -> ok +17t [T 4.18 P 3.73 B 5.55]
t=2050 A0 gather(resource_node=7) -> started +16t [T 3.78 P 3.07 B 5.36]
t=2068 A1 observe() -> ok +17t [T 3.37 P 2.40 B 5.17]
t=2083 A1 gather(resource_node=8) -> started +15t [T 2.98 P 1.77 B 4.99]
t=2104 A1 gather(resource_node=8) -> started +20t STALE(ended,age=20) [T 2.48 P 0.94 B 4.76]
t=2119 A1 gather(resource_node=8) -> started +14t STALE(ended,age=14) [T 2.12 P 0.35 B 4.60]
t=2133 A1 gather(resource_node=8) -> started +13t STALE(ended,age=13) [T 1.78 P 0.00 B 4.44]
t=2147 A1 gather(resource_node=8) -> failed_precondition valid=false +13t STALE(ended,age=13) [T 1.45 P 0.00 B 4.29]
t=2170 A1 move_to(target_zone=0) -> pending +22t [T 0.90 P 0.00 B 4.03]
t=2185 A0 observe() -> ok +14t [T 0.56 P 0.00 B 3.88]
t=2197 A0 move_to(target_zone=0) -> pending +12t [T 0.25 P 0.00 B 3.73]
t=2244 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=73) [T 0.00 P 0.00 B 3.22]
t=2254 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=56) [T 0.00 P 0.00 B 3.11]
t=2264 A1 observe() -> ok +9t [T 0.00 P 0.00 B 3.01]
t=2275 A1 deposit(target=0,slot=0) -> success +11t [T 0.00 P 0.00 B 4.87]
