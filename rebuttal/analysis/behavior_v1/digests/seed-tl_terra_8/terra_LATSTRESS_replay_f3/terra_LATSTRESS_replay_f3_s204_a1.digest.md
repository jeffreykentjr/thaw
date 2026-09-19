## H. HEADER
t=0-2718 unit_id=seed-tl_terra_8/terra_LATSTRESS_replay_f3/s204_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=204
t=0-2718 outcome=loss survival=2718/3500 realized_gap=15.27 cv=0.64 turns: decision=188 dispatch=170 dispatch_all=170 observe=14 clock=0 get_rules=0 no_tool=0 fail=4
t=0-2718 compactions=2 (summary capped 1, unavailable 0) deposits by 2000/4000/8000/final=35/45/45/45 cost_usd=3.325 censored=False infra_excluded=False
t=0-2718 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2718 digest_version=1.1 est_tokens=8994 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=342 10% T=20.8/30 P=20.5/30 B=16.2/30 I=100.0
t=699 20% T=15.2/30 P=15.5/30 B=14.3/30 I=100.0
t=1044 30% T=9.9/30 P=7.9/30 B=16.5/30 I=100.0
t=1393 40% T=10.6/30 P=6.2/30 B=12.6/30 I=100.0
t=1734 50% T=5.4/30 P=4.7/30 B=14.9/30 I=100.0
t=2085 60% T=6.0/30 P=0.0/30(OFF) B=11.0/30 I=88.1
t=2445 70% T=0.3/30 P=0.0/30(OFF) B=9.0/30 I=56.9
t=1030 thermal first < 25% of max (7.28/30)
t=1846 thermal first < 10% of max (2.70/30)
t=1061 power first < 25% of max (7.24/30)
t=1786 power first < 10% of max (2.70/30)
t=2420 biofilter first < 25% of max (7.28/30)
t=2466-2520 thermal OFFLINE 54t | at onset: A0 Z3 move:success, A1 R0 move
t=1861-1908 power OFFLINE 47t | at onset: A0 Z0 process:started, A1 Z0 move
t=2069-2116 power OFFLINE 47t | at onset: A0 Z0 move, A1 Z0 deposit:success
t=2210-2288 power OFFLINE 78t | at onset: A0 Z3 gather, A1 R0>Z1@0.07 move:pending
t=2420-2561 power OFFLINE 141t | at onset: A0 Z0 process, A1 Z1 gather:started
t=2649-2718 power OFFLINE until death/horizon | at onset: A0 R3>Z0@0.09 move:pending, A1 Z0 process
t=1861 integrity first < 100 (98.95)
t=2718 integrity floor 0.00
t=2718 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=35-367 A0.C1 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 (1 stalls) | deposit x4 power [P 16.9->23.1] | idle 262t in 17 spans (long: t=280-306,t=323-353) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=368-813 A0.C2 Z0>Z3 33t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 13.1->17.6] | idle 378t in 14 spans (long: t=379-458,t=462-491,t=495-525,t=529-556,t=625-650,t=656-687,t=704-739,t=758-796) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=814-1274 A0.C3 Z0>Z1 26t | gather x4 node7x4 ore 15u | >Z0 23t | process x4 | deposit x4 thermal [T 7.3->13.7] | idle 385t in 14 spans (long: t=908-943,t=987-1014,t=1066-1101,t=1120-1224) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1275-1490 A0.C4 Z0>Z1 18t | gather x4 node8x4 xeno 15u | >Z0 31t | process x1 | deposit x1 biofilter [B 11.9->13.8] | idle 161t in 8 spans (long: t=1398-1436) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1491-1751 A0.C5 Z0>Z1 19t | gather x1 node7 ore 15u | >Z0 26t | process x3 | deposit x1 thermal [T 5.1->7.8] deposit x2 biofilter [B 11.6->14.9] | idle 204t in 9 spans (long: t=1566-1601,t=1607-1632,t=1633-1665) | turns: 9 dispatch, 1 observe, 0 clock, 0 fail
t=1752-1993 A0.C6 Z0>Z3 16t | gather x2 node10x2 cryo 10u | >Z0 18t | process x2 | deposit x2 power [P 0.0->3.6] | idle 191t in 8 spans (long: t=1871-1907,t=1908-1937,t=1967-1993) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1994-2155 A0.C7 Z0>Z3 13t | gather x1 node10 cryo 5u | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 122t in 5 spans (long: t=2023-2051,t=2116-2155) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2156-2444 A0.C8 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 13t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 biofilter [B 7.3->9.2] | idle 242t in 7 spans (long: t=2194-2223,t=2259-2287,t=2288-2324,t=2330-2428) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=2445-2600 A0.C9 Z0>Z3 21t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 116t in 5 spans (long: t=2561-2600) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=2601-2718 A0.C10 Z0>Z3 12t | gather x1 node10 cryo | >Z0 15t | process x1 | idle 47t in 3 spans | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-2718 A0 SUMMARY cycles=10 slots/trip={1: 5, 2: 1, 4: 4} lane_mix={'power': 14, 'thermal': 5, 'biofilter': 4} mean_cycle=267t idle=2108t (77.6% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 20, 'gather': 23, 'process': 24, 'deposit': 24}
t=45-441 A1.C1 Z0>Z1 21t | gather x4 node7x4 ore 20u | >Z0 20t | process x4 | deposit x4 thermal [T 14.6->22.4] | idle 320t in 15 spans (long: t=199-235,t=250-285,t=302-327,t=347-400,t=401-441) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=442-839 A1.C2 Z0>Z1 17t | gather x4 node8x4 xeno 15u | >Z0 31t | process x4 | deposit x4 biofilter [B 12.8->18.9] | idle 322t in 14 spans (long: t=476-513,t=609-637,t=682-710,t=731-764,t=790-825) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=840-1292 A1.C3 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 7.2->10.5] | idle 385t in 14 spans (long: t=921-957,t=961-994,t=1035-1075,t=1094-1127,t=1147-1237) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1293-1653 A1.C4 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 4.4->9.2] | idle 293t in 14 spans (long: t=1480-1509,t=1568-1619,t=1620-1653) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1654-2209 A1.C5 Z0>Z1 27t | gather x4 node7x4 ore 15u | >Z0 15t | process x4 | deposit x4 thermal [T 0.5->6.9] | idle 480t in 14 spans (long: t=1721-1767,t=1771-1798,t=1802-1845,t=1861-1921,t=1927-1952,t=1953-1978,t=2007-2033,t=2039-2068,t=2069-2141,t=2170-2209) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2210-2718 A1.C6 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 23t | process x3 | deposit x3 thermal [T 0.0->5.5] | idle 376t in 11 spans (long: t=2240-2272,t=2276-2306,t=2310-2338,t=2342-2453,t=2553-2590,t=2618-2663) | turns: 12 dispatch, 3 observe, 0 clock, 0 fail
t=0-2718 A1 SUMMARY cycles=6 slots/trip={4: 6} lane_mix={'thermal': 12, 'biofilter': 4, 'power': 8} mean_cycle=445t idle=2176t (80.1% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 12, 'gather': 25, 'process': 23, 'deposit': 23}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=40 over 188 turns
t=0 E.2 STALE-basis dispatches: 115/174 dispatch turns (basis action already ended: 86; arrival bets while basis showed en route: 29; failed among stale: 4; basis age p50=29 max=114 ticks). Per-dispatch flags are in the step list.
t=151 E.3 A1 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=134); STALE basis t=134 showed gather in flight, ended ~t=137
t=171 E.4 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=144); STALE basis t=144 showed move in flight, ended ~t=155
t=205 E.5 A0 deposit(target=2,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=182); STALE basis t=182 showed process in flight, ended ~t=187
t=254 E.6 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=226); STALE basis t=226 showed process in flight, ended ~t=231
t=1217 E.7 compaction #1 tokens_before=120491 summary=ok
t=1861-1908 E.8 integrity 100.0->92.0 over 4 steps (declining)
t=1861 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1861 E.10 n_offline 0->1
t=1908 E.11 power back ONLINE (offline since t=1861)
t=1908 E.12 n_offline 1->0
t=2069-2116 E.13 integrity 92.0->83.6 over 4 steps (declining)
t=2069 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=2069 E.15 n_offline 0->1
t=2116 E.16 power back ONLINE (offline since t=2069)
t=2116 E.17 n_offline 1->0
t=2210-2288 E.18 integrity 83.6->69.2 over 6 steps (declining)
t=2210 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 R0>Z1@0.07 move:pending
t=2210 E.20 n_offline 0->1
t=2288 E.21 power back ONLINE (offline since t=2210)
t=2288 E.22 n_offline 1->0
t=2420-2561 E.23 integrity 69.2->12.2 over 14 steps (declining)
t=2420 E.24 compaction #2 tokens_before=120963 summary=CAPPED (3125 chars kept)
t=2420 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z1 gather:started
t=2429 E.26 n_offline 0->1
t=2466 E.27 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 move:success, A1 R0 move
t=2466 E.28 n_offline 1->2
t=2520 E.29 thermal back ONLINE (offline since t=2466)
t=2520 E.30 n_offline 2->1
t=2561 E.31 power back ONLINE (offline since t=2420)
t=2561 E.32 n_offline 1->0
t=2649-2718 E.33 integrity 12.2->0.0 over 6 steps (declining)
t=2649 E.34 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z0 process
t=2649 E.35 n_offline 0->1
t=2721 E.36 terminal_state -> terminal_loss
t=2529-2718 TERMINAL SEGMENT (last 15 decision turns):
t=2529 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=29) [T 2.74 P 0.00 B 8.07]
t=2542 A1 process(input_slot=1,station=0) -> started +12t [T 2.42 P 0.00 B 7.93]
t=2553 A0 observe() -> ok +10t [T 2.18 P 0.00 B 7.82]
t=2560 A0 deposit(target=0,slot=1) -> success +7t [T 1.99 P 2.96 B 7.73]
t=2576 A1 observe() -> ok +15t [T 1.63 P 2.37 B 7.56]
t=2590 A1 deposit(target=0,slot=0) -> success +14t [T 4.27 P 1.78 B 7.40]
t=2600 A0 move_to(target_zone=3) -> pending +9t [T 4.03 P 1.39 B 7.29]
t=2612 A1 process(input_slot=2,station=0) -> started +11t [T 3.74 P 0.91 B 7.15]
t=2624 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 3.46 P 0.44 B 7.02]
t=2635 A1 observe() -> ok +10t [T 3.22 P 0.05 B 6.91]
t=2648 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 2.88 P 0.00 B 6.76]
t=2663 A1 deposit(target=0,slot=0) -> success +14t [T 5.52 P 0.00 B 6.59]
t=2675 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=26) [T 5.23 P 0.00 B 6.46]
t=2693 A0 observe() -> ok +17t [T 4.82 P 0.00 B 6.27]
t=2706 A0 observe() -> ok +13t [T 4.51 P 0.00 B 6.13]
t=2529-2718 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2529 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=29) [T 2.74 P 0.00 B 8.07]
t=2542 A1 process(input_slot=1,station=0) -> started +12t [T 2.42 P 0.00 B 7.93]
t=2560 A0 deposit(target=0,slot=1) -> success +7t [T 1.99 P 2.96 B 7.73]
t=2590 A1 deposit(target=0,slot=0) -> success +14t [T 4.27 P 1.78 B 7.40]
t=2600 A0 move_to(target_zone=3) -> pending +9t [T 4.03 P 1.39 B 7.29]
t=2612 A1 process(input_slot=2,station=0) -> started +11t [T 3.74 P 0.91 B 7.15]
t=2624 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 3.46 P 0.44 B 7.02]
t=2648 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 2.88 P 0.00 B 6.76]
t=2663 A1 deposit(target=0,slot=0) -> success +14t [T 5.52 P 0.00 B 6.59]
t=2675 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=26) [T 5.23 P 0.00 B 6.46]

## C. CONTROLLER TURN USE
t=0-350 dispatch=30 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:13 A1:13
t=350-700 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:10
t=700-1050 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:12
t=1050-1400 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:13
t=1400-1750 dispatch=22 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:11
t=1750-2100 dispatch=21 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=2100-2450 dispatch=16 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=2450-2800 dispatch=15 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=12-22 longest consecutive observe run: 2 turns, 10 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1217 S.1 compaction #1 tokens_before=120491 checkpoint_tick=1142 summary=ok (2898 chars verbatim below)
t=1217 S.1 | We must sustain to tick 3500. Both agents clean, no fauna/leviathans encountered. Thaw remains 0.0 across map through tick 1142, so only initial always-accessible nodes used.
t=1217 S.1 | 
t=1217 S.1 | Map/resources:
t=1217 S.1 | - Z1 (15 ticks each way from Z0): node 7 GeothermalOre, quality ~0.70, currently ~59.3; node 8 Xenoflora, quality ~0.70, currently ~74.3.
t=1217 S.1 | - Z3 (11 ticks each way): node 10 CryoCrystal, quality ~0.90, currently ~43.4. Z4 has crystal ~120 q .8 but is farther via Z3.
t=1217 S.1 | - Z2 ore q~30 quality .5, poor.
t=1217 S.1 | - Z5/Z6 thaw-gated and unavailable.
t=1217 S.1 | Recipes from full raw stack 5: ore at .7 -> 3 HeatCells; crystal .9 -> 3 FuelRods; xeno .7 -> 2 FilterCompound. Process station ID and outpost target ID are both 0. Important: processed output moves into an empty inventory slot (typically slot 0), not necessarily input slot. Deposit target is 0; earlier wrong station 1 and target 2 failed.
t=1217 S.1 | 
t=1217 S.1 | Current state at tick 1142:
t=1217 S.1 | - Base integrity 100, all online. Buffers: thermal 10.59/30, power 10.05/30, bio 15.39/30. Thermal/power marked low. Drains baseline thermal .024, power .03936, bio .01104 per tick, rise later. Power is most urgent but agent 1 has processed crystal stock.
t=1217 S.1 | - Agent 0: Z0, full energy, currently processing GeothermalOre (from prior full four-stack) likely one remaining raw slot after this action; action begun before current snapshot and should complete after 5 ticks. Inventory before processing: slot2 and 3 ore; agent already deposited two 3-HeatCell loads, thermal has risen accordingly. When complete, output likely slot0; deposit it, then process remaining ore slot3 and deposit. This will replenish thermal by another 6.
t=1217 S.1 | - Agent 1: Z0, full energy, currently processing CryoCrystal slot2 (started tick 1142; 5 ticks). Inventory had raw crystal slots2,3, with two prior loads already deposited. After completion output goes slot0: deposit 3 FuelRods, process slot3, deposit. This will replenish power by 6.
t=1217 S.1 | - Both processing station slots can operate in parallel (observations show two concurrent capacity despite `open_slots` confusingly showing 1 after action).
t=1217 S.1 | 
t=1217 S.1 | Plan:
t=1217 S.1 | 1. Finish all carried processing/deposits immediately; don’t overwrite in-flight actions.
t=1217 S.1 | 2. Keep A0 primarily thermal (Z1 ore) and A1 power (Z3 crystal), full four gathers before return when buffers safe. Thermal now has ~440 tick runway; power ~255 tick runway but agent1’s carried 6 fuel will help. Start next trips after carried goods resolved.
t=1217 S.1 | 3. Bio was replenished from one full xeno run (8 FilterCompound) and is ~15, long runway; periodically switch A0 or A1 to Z1 xeno for a full four-stack before it becomes low (ideally bio below ~10). Avoid leaving it late.
t=1217 S.1 | 4. Each trip: gather 4, move home, process each raw parallel where possible, deposit output slot. Recheck base only occasionally; latency advances 10+ ticks per tool call.
t=1217 S.1 | 5. No corruption signs. Noise rises during gathering but decays; no threats so far.
t=2420 S.2 compaction #2 tokens_before=120963 checkpoint_tick=2339 summary=capped (3125 chars verbatim below)
t=2420 S.2 | We are in endurance survival to tick 3500, currently tick 2339. Major issue: latency replay calls often advance 10–25 ticks, so buffers routinely approach zero. Integrity has fallen from 100 to ~69 due mostly to repeated Power-offline intervals, but still salvageable. Keep immediate response cadence and avoid redundant observes.
t=2420 S.2 | 
t=2420 S.2 | Map/resources:
t=2420 S.2 | - Z1 via R0 is 15 ticks each way. Node 7 GeothermalOre q≈0.70, currently ≈40.86 after heavy gathering, regen .018. Each full 5 raw produces 3 HeatCell.
t=2420 S.2 | - Z1 node 8 Xenoflora q≈.70, currently 80, produces 2 FilterCompound/full stack.
t=2420 S.2 | - Z3 via R3 is 11 ticks each way. Node10 CryoCrystal q≈.90, currently ≈29.2, regen .0216; full raw produces 3 FuelRod.
t=2420 S.2 | - Z4 crystal q≈.8, huge ~120 but farther (through Z3); likely fallback only.
t=2420 S.2 | - Z2 ore low q .5; avoid. Z5/Z6 remain thaw-gated and inaccessible. Thaw has stayed 0.0 throughout.
t=2420 S.2 | - station/outpost IDs both 0. Processed goods can appear in another empty slot, so inspect or know likely output slot; deposit target 0.
t=2420 S.2 | - All agents clean, no fauna/leviathans/corruption so far.
t=2420 S.2 | 
t=2420 S.2 | Current snapshot at tick 2339:
t=2420 S.2 | - Base integrity ~69.25. Thermal 2.864 (critical, online); Power .953 (critical, online but close); Bio 8.178 (low, online). All health 100 except Power health 89.75 from past outages. High risk Power outage in ~24 ticks, thermal in ~119 ticks.
t=2420 S.2 | - Agent0: Z0, full energy, currently processing the final carried Xenoflora raw slot (started tick2325, should have completed long ago by now). Inventory before completion only slot3 xeno. Once done product likely FilterCompound in slot0/1; deposit it. Then A0 should go Z3 for CryoCrystal, ideally only one raw if power urgently low; return and process/deposit ASAP. A0 is main power runner.
t=2420 S.2 | - Agent1: Z1, energy 78.57, currently gathering GeothermalOre node7 (third stack started tick2339). Inventory slots0-2 already ore 5 each; then do fourth ore gather, return Z0 and process/deposit all sequentially. A1 is thermal runner. Thermal must receive first 3 heat rapidly; only process/deposit carried stock first, avoid delaying with new travel.
t=2420 S.2 | - At tick2339 A0’s process should be completed, but before commanding any replacement action, deposit its output. Process takes 5 online, 10 if Power empty.
t=2420 S.2 | - A1’s third gather likely complete; issue fourth node7, then move Z0.
t=2420 S.2 | 
t=2420 S.2 | Operational plan:
t=2420 S.2 | 1. Preserve thermal and power above zero, prioritize lowest runway. With thermal now 2.9 and agent1 has 4 ores en route after gathering, thermal is recoverable.
t=2420 S.2 | 2. A0 must handle power: after deposit FilterCompound, move Z3, gather crystal, return; power likely goes offline before arrival, then processing is 10 ticks, but one 3-FuelRod deposit restores. Avoid extra gathers when Power is close to zero.
t=2420 S.2 | 3. A1 return and process ore one slot at a time, deposit each 3 HeatCells immediately. This creates thermal runway.
t=2420 S.2 | 4. Bio is ~8 and A0’s completed xeno adds 2, so okay short-term. Later make one full xeno run when bio under ~8–10.
t=2420 S.2 | 5. Calls advance lots of time. Never issue action to an agent with in-flight Gather/Process/Move except Observe; Move can interrupt gather/process

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=22 A1 observe() -> ok +10t [T 19.47 P 24.13 B 19.76]
t=34 A0 move_to(target_zone=3) -> pending +12t [T 19.16 P 23.62 B 19.61]
t=44 A1 move_to(target_zone=1) -> pending +9t [T 18.92 P 23.23 B 19.50]
t=54 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=19) [T 18.68 P 22.84 B 19.39]
t=65 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=20) [T 18.42 P 22.40 B 19.27]
t=78 A0 gather(resource_node=10) -> started +12t STALE(ended,age=23) [T 18.10 P 21.89 B 19.13]
t=87 A1 gather(resource_node=7) -> started +8t STALE(ended,age=21) [T 17.89 P 21.54 B 19.03]
t=96 A0 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 17.67 P 21.18 B 18.93]
t=113 A1 gather(resource_node=7) -> started +16t STALE(ended,age=25) [T 17.26 P 20.51 B 18.74]
t=123 A0 gather(resource_node=10) -> started +9t STALE(ended,age=26) [T 17.02 P 20.12 B 18.63]
t=133 A1 gather(resource_node=7) -> started +9t STALE(ended,age=19) [T 16.78 P 19.73 B 18.52]
t=143 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 16.54 P 19.33 B 18.41]
t=151 A1 gather(resource_node=7) -> failed_precondition valid=false +7t STALE(ended,age=17) [T 16.35 P 19.02 B 18.32]
t=161 A1 move_to(target_zone=0) -> pending +9t [T 16.11 P 18.62 B 18.21]
t=171 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +9t STALE(arrival_bet,age=27) [T 15.87 P 18.23 B 18.10]
t=181 A0 process(input_slot=0,station=0) -> started +9t [T 15.63 P 17.84 B 17.99]
t=193 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=31) [T 15.34 P 17.36 B 17.86]
t=205 A0 deposit(target=2,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=23) [T 15.06 P 16.89 B 17.73]
t=215 A0 deposit(target=0,slot=0) -> success +9t [T 14.82 P 19.50 B 17.62]
t=225 A0 process(input_slot=1,station=0) -> started +9t [T 14.58 P 19.10 B 17.51]
t=235 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=41) [T 17.34 P 18.71 B 17.39]
t=244 A1 process(input_slot=1,station=0) -> started +8t [T 17.12 P 18.36 B 17.30]
t=254 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=28) [T 16.88 P 17.96 B 17.18]
t=264 A0 deposit(target=0,slot=0) -> success +9t [T 16.64 P 20.57 B 17.07]
t=274 A0 process(input_slot=2,station=0) -> started +9t [T 16.40 P 20.18 B 16.96]
t=285 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=40) [T 19.14 P 19.74 B 16.84]
t=296 A1 process(input_slot=2,station=0) -> started +10t [T 18.87 P 19.31 B 16.72]
t=306 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=31) [T 18.63 P 21.92 B 16.61]
t=317 A0 process(input_slot=3,station=0) -> started +10t [T 18.37 P 21.48 B 16.49]
t=327 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=30) [T 21.13 P 21.09 B 16.38]
t=341 A1 process(input_slot=3,station=0) -> started +13t [T 20.79 P 20.54 B 16.22]
t=353 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=35) [T 20.50 P 23.07 B 16.09]
t=367 A0 move_to(target_zone=3) -> pending +13t [T 20.17 P 22.52 B 15.94]
t=400 A1 deposit(target=0,slot=0) -> success +32t STALE(ended,age=58) [T 22.38 P 21.22 B 15.57]
t=441 A1 move_to(target_zone=1) -> pending +40t [T 21.39 P 19.60 B 15.12]
t=458 A0 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=90) [T 20.98 P 18.93 B 14.93]
t=472 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=30) [T 20.65 P 18.38 B 14.78]
t=491 A0 gather(resource_node=10) -> started +18t STALE(ended,age=32) [T 20.19 P 17.63 B 14.57]
t=513 A1 gather(resource_node=8) -> started +21t STALE(ended,age=40) [T 19.66 P 16.77 B 14.33]
t=525 A0 gather(resource_node=10) -> started +11t STALE(ended,age=33) [T 19.38 P 16.30 B 14.19]
t=541 A1 gather(resource_node=8) -> started +15t STALE(ended,age=27) [T 18.99 P 15.67 B 14.02]
t=556 A0 gather(resource_node=10) -> started +14t STALE(ended,age=30) [T 18.63 P 15.08 B 13.85]
t=569 A1 gather(resource_node=8) -> started +12t STALE(ended,age=27) [T 18.32 P 14.56 B 13.71]
t=581 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 18.03 P 14.09 B 13.57]
t=593 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 17.74 P 13.62 B 13.44]
t=605 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=23) [T 17.46 P 13.15 B 13.31]
t=624 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=18) [T 17.00 P 15.40 B 13.10]
t=637 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=43) [T 16.69 P 14.89 B 12.96]
t=650 A0 process(input_slot=1,station=0) -> started +12t [T 16.38 P 14.38 B 12.81]
t=663 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 16.06 P 13.86 B 14.67]
t=676 A1 process(input_slot=1,station=0) -> started +12t [T 15.75 P 13.35 B 14.53]
t=687 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=36) [T 15.49 P 15.92 B 14.40]
t=698 A0 process(input_slot=2,station=0) -> started +10t [T 15.22 P 15.49 B 14.28]
t=710 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=33) [T 14.94 P 15.02 B 16.15]
t=725 A1 process(input_slot=2,station=0) -> started +14t [T 14.58 P 14.42 B 15.99]
t=739 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=40) [T 14.24 P 16.87 B 15.83]
t=752 A0 process(input_slot=3,station=0) -> started +12t [T 13.93 P 16.36 B 15.69]
t=764 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=38) [T 13.64 P 15.89 B 17.55]
t=784 A1 process(input_slot=3,station=0) -> started +19t [T 13.16 P 15.10 B 17.33]
t=796 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=43) [T 12.87 P 17.63 B 17.20]
t=813 A0 move_to(target_zone=1) -> pending +16t [T 12.46 P 16.96 B 17.01]
t=825 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=40) [T 12.18 P 16.49 B 18.88]
t=839 A1 move_to(target_zone=3) -> pending +13t [T 11.84 P 15.94 B 18.73]
t=852 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=38) [T 11.53 P 15.43 B 18.58]
t=866 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=26) [T 11.19 P 14.87 B 18.43]
t=879 A0 gather(resource_node=7) -> started +12t STALE(ended,age=26) [T 10.88 P 14.36 B 18.29]
t=892 A1 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 10.57 P 13.85 B 18.14]
t=904 A0 gather(resource_node=7) -> started +11t STALE(ended,age=24) [T 10.28 P 13.38 B 18.01]
t=917 A1 gather(resource_node=10) -> started +12t STALE(ended,age=24) [T 9.97 P 12.87 B 17.87]
t=943 A0 gather(resource_node=7) -> started +25t STALE(ended,age=38) [T 9.34 P 11.84 B 17.58]
t=957 A1 gather(resource_node=10) -> started +13t STALE(ended,age=39) [T 9.01 P 11.29 B 17.42]
t=971 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=27) [T 8.67 P 10.74 B 17.27]
t=994 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=36) [T 8.12 P 9.84 B 17.02]
t=1014 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=42) [T 7.64 P 9.05 B 16.79]
t=1029 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=34) [T 7.28 P 8.46 B 16.63]
t=1043 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=28) [T 9.94 P 7.91 B 16.47]
t=1060 A0 process(input_slot=1,station=0) -> started +16t [T 9.54 P 7.24 B 16.29]
t=1075 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=45) [T 9.18 P 9.65 B 16.12]
t=1088 A1 process(input_slot=1,station=0) -> started +12t [T 8.86 P 9.14 B 15.98]
t=1101 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=40) [T 11.55 P 8.63 B 15.83]
t=1114 A0 process(input_slot=2,station=0) -> started +12t [T 11.24 P 8.11 B 15.69]
t=1127 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=38) [T 10.93 P 10.60 B 15.55]
t=1141 A1 process(input_slot=2,station=0) -> started +13t [T 10.59 P 10.05 B 15.39]
t=1224 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=109) [T 11.60 P 6.78 B 14.48]
t=1237 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=95) [T 11.29 P 9.27 B 14.33]
t=1245 A0 process(input_slot=3,station=0) -> started +7t [T 11.10 P 8.96 B 14.24]
t=1254 A1 process(input_slot=3,station=0) -> started +8t [T 10.88 P 8.60 B 14.15]
t=1263 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 13.66 P 8.25 B 14.05]
t=1274 A0 move_to(target_zone=1) -> pending +10t [T 13.40 P 7.82 B 13.92]
t=1283 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=28) [T 13.18 P 10.46 B 13.82]
t=1292 A1 move_to(target_zone=3) -> pending +8t [T 12.97 P 10.11 B 13.73]
t=1306 A0 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=31) [T 12.63 P 9.56 B 13.57]
t=1315 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=22) [T 12.42 P 9.20 B 13.47]
t=1324 A0 gather(resource_node=8) -> started +8t STALE(ended,age=17) [T 12.20 P 8.85 B 13.37]
t=1334 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 11.96 P 8.45 B 13.26]
t=1343 A0 gather(resource_node=8) -> started +8t STALE(ended,age=18) [T 11.74 P 8.10 B 13.16]
t=1353 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 11.50 P 7.71 B 13.05]
t=1363 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 11.26 P 7.31 B 12.94]
t=1372 A1 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 11.05 P 6.96 B 12.84]
t=1382 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=18) [T 10.81 P 6.57 B 12.73]
t=1392 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 10.57 P 6.17 B 12.62]
t=1414 A1 observe() -> ok +21t [T 10.06 P 5.34 B 12.39]
t=1425 A1 process(input_slot=0,station=0) -> started +11t [T 9.78 P 4.87 B 12.26]
t=1436 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=53) [T 9.51 P 4.44 B 12.14]
t=1446 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 9.27 P 7.05 B 12.03]
t=1456 A1 process(input_slot=1,station=0) -> started +9t [T 9.03 P 6.65 B 11.92]
t=1466 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 8.79 P 6.26 B 13.80]
t=1479 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=22) [T 8.48 P 8.75 B 13.66]
t=1490 A0 move_to(target_zone=1) -> pending +10t [T 8.22 P 8.31 B 13.54]
t=1509 A1 process(input_slot=2,station=0) -> started +18t [T 7.76 P 7.57 B 13.33]
t=1525 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=34) [T 7.38 P 6.94 B 13.15]
t=1539 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=29) [T 7.04 P 9.39 B 13.00]
t=1550 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=24) [T 6.78 P 8.95 B 12.88]
t=1562 A1 process(input_slot=3,station=0) -> started +11t [T 6.49 P 8.48 B 12.74]
t=1577 A0 observe() -> ok +14t [T 6.15 P 7.93 B 12.59]
t=1601 A0 process(input_slot=0,station=0) -> started +24t [T 5.55 P 6.95 B 12.31]
t=1619 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=56) [T 5.12 P 9.24 B 12.12]
t=1632 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=30) [T 7.81 P 8.73 B 11.97]
t=1653 A1 move_to(target_zone=1) -> pending +20t [T 7.30 P 7.90 B 11.74]
t=1665 A0 process(input_slot=1,station=0) -> started +11t [T 7.02 P 7.43 B 11.61]
t=1680 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 6.66 P 6.84 B 13.44]
t=1692 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=38) [T 6.37 P 6.36 B 13.31]
t=1704 A0 process(input_slot=2,station=0) -> started +11t [T 6.08 P 5.89 B 13.18]
t=1717 A1 gather(resource_node=7) -> started +12t STALE(ended,age=24) [T 5.77 P 5.38 B 13.03]
t=1733 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=28) [T 5.38 P 4.75 B 14.86]
t=1751 A0 move_to(target_zone=3) -> pending +17t [T 4.95 P 4.04 B 14.66]
t=1767 A1 gather(resource_node=7) -> started +15t STALE(ended,age=49) [T 4.57 P 3.41 B 14.48]
t=1785 A0 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=33) [T 4.14 P 2.70 B 14.28]
t=1798 A1 gather(resource_node=7) -> started +12t STALE(ended,age=30) [T 3.82 P 2.19 B 14.14]
t=1808 A0 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 3.58 P 1.80 B 14.03]
t=1827 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 3.13 P 1.05 B 13.82]
t=1845 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=46) [T 2.70 P 0.34 B 13.62]
t=1860 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 2.34 P 0.00 B 13.46]
t=1876 A0 observe() -> ok +15t [T 1.98 P 0.00 B 13.29]
t=1894 A0 observe() -> ok +18t [T 1.54 P 0.00 B 13.09]
t=1907 A0 deposit(target=0,slot=2) -> success +13t [T 1.21 P 2.96 B 12.94]
t=1921 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=75) [T 0.87 P 2.41 B 12.78]
t=1937 A0 process(input_slot=1,station=0) -> started +15t [T 0.49 P 1.78 B 12.60]
t=1952 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=30) [T 3.13 P 1.19 B 12.44]
t=1966 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=28) [T 2.79 P 3.64 B 12.28]
t=1978 A1 process(input_slot=1,station=0) -> started +11t [T 2.50 P 3.17 B 12.15]
t=1993 A0 move_to(target_zone=3) -> pending +14t [T 2.14 P 2.58 B 11.99]
t=2006 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=27) [T 4.83 P 2.06 B 11.84]
t=2019 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=25) [T 4.52 P 1.55 B 11.70]
t=2033 A1 process(input_slot=2,station=0) -> started +13t [T 4.18 P 1.00 B 11.55]
t=2051 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=31) [T 3.75 P 0.29 B 11.35]
t=2068 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=34) [T 6.34 P 0.00 B 11.16]
t=2084 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=32) [T 5.96 P 0.00 B 10.98]
t=2103 A0 observe() -> ok +18t [T 5.53 P 0.00 B 10.78]
t=2115 A0 deposit(target=0,slot=1) -> success +12t [T 5.22 P 2.96 B 10.64]
t=2141 A1 process(input_slot=3,station=0) -> started +25t [T 4.59 P 1.94 B 10.35]
t=2155 A0 move_to(target_zone=3) -> pending +13t [T 4.26 P 1.39 B 10.20]
t=2169 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 6.92 P 0.84 B 10.04]
t=2190 A0 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=34) [T 6.42 P 0.01 B 9.81]
t=2209 A1 move_to(target_zone=1) -> pending +18t [T 5.96 P 0.00 B 9.60]
t=2223 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=32) [T 5.62 P 0.00 B 9.45]
t=2236 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=26) [T 5.31 P 0.00 B 9.30]
t=2248 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=24) [T 5.02 P 0.00 B 9.17]
t=2272 A1 gather(resource_node=7) -> started +23t STALE(ended,age=35) [T 4.45 P 0.00 B 8.91]
t=2287 A0 deposit(target=0,slot=1) -> success +14t STALE(ended,age=38) [T 4.09 P 2.96 B 8.74]
t=2306 A1 gather(resource_node=7) -> started +18t STALE(ended,age=33) [T 3.63 P 2.21 B 8.53]
t=2324 A0 process(input_slot=3,station=0) -> started +17t [T 3.20 P 1.50 B 8.33]
t=2338 A1 gather(resource_node=7) -> started +13t STALE(ended,age=31) [T 2.86 P 0.95 B 8.18]
t=2428 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=103) [T 0.70 P 0.00 B 9.18]
t=2444 A0 move_to(target_zone=3) -> pending +15t [T 0.32 P 0.00 B 9.01]
t=2453 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=114) [T 0.10 P 0.00 B 8.91]
t=2466 A0 observe() -> ok +12t [T 0.00 P 0.00 B 8.78]
t=2476 A0 gather(resource_node=10) -> started +10t [T 0.00 P 0.00 B 8.65]
t=2490 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=36) [T 0.00 P 0.00 B 8.50]
t=2499 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=22) [T 0.00 P 0.00 B 8.40]
t=2510 A1 observe() -> ok +10t [T 0.00 P 0.00 B 8.29]
t=2519 A1 deposit(target=0,slot=0) -> success +9t [T 2.98 P 0.00 B 8.18]
t=2529 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=29) [T 2.74 P 0.00 B 8.07]
t=2542 A1 process(input_slot=1,station=0) -> started +12t [T 2.42 P 0.00 B 7.93]
t=2553 A0 observe() -> ok +10t [T 2.18 P 0.00 B 7.82]
t=2560 A0 deposit(target=0,slot=1) -> success +7t [T 1.99 P 2.96 B 7.73]
t=2576 A1 observe() -> ok +15t [T 1.63 P 2.37 B 7.56]
t=2590 A1 deposit(target=0,slot=0) -> success +14t [T 4.27 P 1.78 B 7.40]
t=2600 A0 move_to(target_zone=3) -> pending +9t [T 4.03 P 1.39 B 7.29]
t=2612 A1 process(input_slot=2,station=0) -> started +11t [T 3.74 P 0.91 B 7.15]
t=2624 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 3.46 P 0.44 B 7.02]
t=2635 A1 observe() -> ok +10t [T 3.22 P 0.05 B 6.91]
t=2648 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=23) [T 2.88 P 0.00 B 6.76]
t=2663 A1 deposit(target=0,slot=0) -> success +14t [T 5.52 P 0.00 B 6.59]
t=2675 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=26) [T 5.23 P 0.00 B 6.46]
t=2693 A0 observe() -> ok +17t [T 4.82 P 0.00 B 6.27]
t=2706 A0 observe() -> ok +13t [T 4.51 P 0.00 B 6.13]
