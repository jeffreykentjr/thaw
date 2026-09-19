## H. HEADER
t=0-1746 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s206_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=206
t=0-1746 outcome=loss survival=1746/3500 realized_gap=24.20 cv=0.37 turns: decision=136 dispatch=71 dispatch_all=71 observe=65 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1746 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=18/18/18/18 cost_usd=0.225 censored=False infra_excluded=False
t=0-1746 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1746 digest_version=1.1 est_tokens=4890 compressed=none warnings=0

## M. BUFFER MILESTONES
t=7 0% T=19.8/30 P=24.7/30 B=19.9/30 I=100.0
t=341 10% T=14.8/30 P=11.6/30 B=16.2/30 I=100.0
t=689 20% T=12.5/30 P=6.9/30 B=14.4/30 I=100.0
t=1042 30% T=4.0/30 P=4.7/30 B=14.5/30 I=89.6
t=1400 40% T=4.8/30 P=0.0/30(OFF) B=10.5/30 I=45.1
t=904 thermal first < 25% of max (7.30/30)
t=1094 thermal first < 10% of max (2.74/30)
t=676 power first < 25% of max (7.39/30)
t=792 power first < 10% of max (2.83/30)
t=1679 biofilter first < 25% of max (7.46/30)
t=1216-1228 thermal OFFLINE 12t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1602-1746 thermal OFFLINE until death/horizon | at onset: A0 R0>Z1@0.74 move:pending, A1 Z0 deposit
t=872-933 power OFFLINE 61t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=1172-1500 power OFFLINE 328t | at onset: A0 Z0 move:success, A1 Z0 deposit
t=1742-1746 power OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 Z0 deposit
t=872 integrity first < 100 (98.65)
t=1746 integrity floor 0.00
t=1746 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=29-530 A0.C1 Z0>Z1 21t | gather x3 node7x3 ore 15u | >Z0 15t | process x3 | deposit x3 thermal [T 12.7->18.9] | idle 437t in 11 spans (long: t=65-96,t=100-156,t=160-200,t=216-259,t=265-314,t=369-419,t=420-530) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=531-1041 A0.C2 Z0>Z1 17t | gather x3 node8x3 xeno 15u | >Z0 19t | process x3 | deposit x3 biofilter [B 12.6->17.5] | idle 446t in 11 spans (long: t=731-772,t=773-1041) | turns: 11 dispatch, 10 observe, 0 clock, 0 fail
t=1042-1591 A0.C3 Z0>Z1 27t | gather x3 node7x3 ore 15u | >Z0 22t | process x3 | deposit x3 thermal [T 0.0->6.7] | idle 470t in 11 spans (long: t=1199-1227,t=1321-1591) | turns: 11 dispatch, 13 observe, 0 clock, 0 fail
t=1592-1746 A0.C4 Z0>Z1 18t | gather x2 node7x2 ore 10u | >Z0 19t | process x1 | idle 91t in 4 spans (long: t=1607-1635,t=1639-1665) | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=0-1746 A0 SUMMARY cycles=4 slots/trip={2: 1, 3: 3} lane_mix={'thermal': 8, 'biofilter': 3} mean_cycle=428t idle=1444t (82.7% of survival; threshold 3t of loop 50t) turns={'observe': 38, 'move_to': 8, 'gather': 11, 'process': 10, 'deposit': 9}
t=41-746 A1.C1 Z0>Z3 21t | gather x3 node10x3 cryo 15u | >Z0 16t | process x3 | deposit x3 power [P 10.2->14.0] | idle 649t in 11 spans (long: t=77-128,t=132-177,t=181-228,t=240-292,t=298-392,t=393-429,t=507-746) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=747-1332 A1.C2 Z0>Z3 12t | gather x3 node10x3 cryo 15u | >Z0 11t | process x3 | deposit x3 power [P 0.0->5.3] | idle 524t in 11 spans (long: t=758-791,t=809-843,t=951-996,t=1027-1332) | turns: 11 dispatch, 9 observe, 0 clock, 0 fail
t=1333-1746 A1.C3 Z0>Z3 12t | gather x3 node10x3 cryo 15u | >Z0 26t | process x3 | deposit x3 power [P 0.0->5.8] | idle 186t in 10 spans (long: t=1358-1387,t=1443-1468,t=1515-1542) | turns: 11 dispatch, 10 observe, 0 clock, 0 fail
t=0-1746 A1 SUMMARY cycles=3 slots/trip={3: 3} lane_mix={'power': 9} mean_cycle=568t idle=1359t (77.8% of survival; threshold 3t of loop 50t) turns={'observe': 27, 'move_to': 6, 'gather': 9, 'process': 9, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=19 max=39 over 136 turns
t=0 E.2 STALE-basis dispatches: 1/71 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=32 max=32 ticks). Per-dispatch flags are in the step list.
t=872-933 E.3 integrity 100.0->89.6 over 6 steps (declining)
t=872 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=872 E.5 n_offline 0->1
t=933 E.6 power back ONLINE (offline since t=872)
t=933 E.7 n_offline 1->0
t=1101 E.8 compaction #1 tokens_before=120553 summary=ok
t=1172-1500 E.9 integrity 89.6->30.2 over 28 steps (declining)
t=1172 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=1172 E.11 n_offline 0->1
t=1216 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1216 E.13 n_offline 1->2
t=1228 E.14 thermal back ONLINE (offline since t=1216)
t=1228 E.15 n_offline 2->1
t=1500 E.16 power back ONLINE (offline since t=1172)
t=1500 E.17 n_offline 1->0
t=1602-1746 E.18 integrity 30.2->0.0 over 11 steps (declining)
t=1602 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.74 move:pending, A1 Z0 deposit
t=1602 E.20 n_offline 0->1
t=1742 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1742 E.22 n_offline 1->2
t=1751 E.23 terminal_state -> terminal_loss
t=1542-1746 TERMINAL SEGMENT (last 15 decision turns):
t=1542 A1 deposit(target=0,slot=0) -> success +22t [T 1.42 P 4.27 B 8.97]
t=1554 A1 process(input_slot=2,station=0) -> started +11t [T 1.13 P 3.80 B 8.83]
t=1564 A1 observe() -> ok +9t [T 0.91 P 3.44 B 8.73]
t=1579 A1 deposit(target=0,slot=0) -> success +15t [T 0.53 P 5.81 B 8.56]
t=1591 A0 move_to(target_zone=1) -> pending +11t [T 0.24 P 5.34 B 8.42]
t=1602 A0 observe() -> ok +10t [T 0.00 P 4.95 B 8.31]
t=1610 A0 observe() -> ok +8t [T 0.00 P 4.63 B 8.23]
t=1635 A0 gather(resource_node=7) -> started +25t [T 0.00 P 3.61 B 7.94]
t=1648 A0 observe() -> ok +12t [T 0.00 P 3.14 B 7.81]
t=1665 A0 gather(resource_node=7) -> started +17t [T 0.00 P 2.43 B 7.61]
t=1679 A0 observe() -> ok +13t [T 0.00 P 1.92 B 7.46]
t=1690 A0 move_to(target_zone=0) -> pending +11t [T 0.00 P 1.44 B 7.33]
t=1710 A0 observe() -> ok +19t [T 0.00 P 0.70 B 7.12]
t=1722 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.18 B 6.98]
t=1742 A0 observe() -> ok +19t [T 0.00 P 0.00 B 6.77]
t=1499-1746 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1499 A1 deposit(target=0,slot=3) -> success +9t [T 2.45 P 2.96 B 9.44]
t=1509 A1 process(input_slot=1,station=0) -> started +9t [T 2.21 P 2.57 B 9.33]
t=1542 A1 deposit(target=0,slot=0) -> success +22t [T 1.42 P 4.27 B 8.97]
t=1554 A1 process(input_slot=2,station=0) -> started +11t [T 1.13 P 3.80 B 8.83]
t=1579 A1 deposit(target=0,slot=0) -> success +15t [T 0.53 P 5.81 B 8.56]
t=1591 A0 move_to(target_zone=1) -> pending +11t [T 0.24 P 5.34 B 8.42]
t=1635 A0 gather(resource_node=7) -> started +25t [T 0.00 P 3.61 B 7.94]
t=1665 A0 gather(resource_node=7) -> started +17t [T 0.00 P 2.43 B 7.61]
t=1690 A0 move_to(target_zone=0) -> pending +11t [T 0.00 P 1.44 B 7.33]
t=1722 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.18 B 6.98]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:6
t=350-700 dispatch=16 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:5
t=700-1050 dispatch=15 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:11
t=1050-1400 dispatch=13 observe=15 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:3
t=1400-1750 dispatch=13 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:8
t=7-16 longest consecutive observe run: 2 turns, 9 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1101 S.1 compaction #1 tokens_before=120553 checkpoint_tick=1094 summary=ok (2222 chars verbatim below)
t=1101 S.1 | Plan: Maintain all three outpost buffers by parallel resource loops. Agent 0 handles GeothermalOre → HeatCell (thermal), then XenofloraSample → FilterCompound (biofilter). Agent 1 handles CryoCrystal → FuelRod (power). Gather several inventory slots, return to Z0, process each slot, and deposit outputs. Prioritize power/thermal when buffers are low.
t=1101 S.1 | 
t=1101 S.1 | Map learned:
t=1101 S.1 | - Outpost Z0.
t=1101 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.7.
t=1101 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9.
t=1101 S.1 | - Z2 has GeothermalOre node 9 (~0.5 quality); Z4 has CryoCrystal node 11 (~0.8); Z5 nodes 12/13 and Z6 node 14 are gated until thaw ≥0.5.
t=1101 S.1 | - No contention or leviathans encountered. All routes traversable.
t=1101 S.1 | 
t=1101 S.1 | Progress:
t=1101 S.1 | - Successfully gathered, processed, and deposited multiple batches:
t=1101 S.1 |   - HeatCells from Z1 ore, substantially restoring thermal several times.
t=1101 S.1 |   - FuelRods from Z3 crystals, restoring power several times.
t=1101 S.1 |   - FilterCompounds from Z1 xenoflora, restoring biofilter.
t=1101 S.1 | - At current tick ~1094:
t=1101 S.1 |   - Agent 0 is in Z1, idle after completing one gather: inventory slot 0 has 5 GeothermalOre (quality 0.7), slots 1–3 empty. Current task is to gather more ore.
t=1101 S.1 |   - Agent 1 is at Z0, empty inventory and idle.
t=1101 S.1 |   - Base integrity ~89.65.
t=1101 S.1 |   - Thermal buffer ~2.74/30 (critical but online).
t=1101 S.1 |   - Power buffer ~2.62/30 (critical but online; health ~96.55 after a prior brief offline period).
t=1101 S.1 |   - Biofilter ~13.92/30 (low but online).
t=1101 S.1 | - Power went offline briefly when its buffer reached zero during the long cryo trip/processing, causing integrity loss and slower processing. It was recovered with a FuelRod deposit. Thermal is now the most urgent buffer.
t=1101 S.1 | 
t=1101 S.1 | Next:
t=1101 S.1 | 1. Let Agent 0 gather 2–3 more GeothermalOre slots, then return Z0 promptly and process/deposit HeatCells. Avoid unnecessary observes; use them only to confirm completion because latency advances many ticks.
t=1101 S.1 | 2. Keep Agent 1 at Z0 ready to process if inventory appears; otherwise send Agent 1 to Z3 for another CryoCrystal batch after thermal is stabilized.
t=1101 S.1 | 3. Continue cycling, watching buffers closely. Avoid letting power and thermal empty simultaneously, since the integrity cascade accelerates.

## X. STEP LIST
t=7 A0 observe() -> ok +6t [T 19.83 P 24.72 B 19.92]
t=16 A1 observe() -> ok +9t [T 19.62 P 24.37 B 19.82]
t=28 A0 move_to(target_zone=1) -> pending +12t [T 19.30 P 23.86 B 19.68]
t=40 A1 move_to(target_zone=3) -> pending +11t [T 19.02 P 23.39 B 19.55]
t=50 A0 observe() -> ok +9t [T 18.80 P 23.03 B 19.45]
t=61 A0 gather(resource_node=7) -> started +11t [T 18.51 P 22.56 B 19.32]
t=73 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=32) [T 18.22 P 22.09 B 19.18]
t=84 A0 observe() -> ok +10t [T 17.98 P 21.69 B 19.07]
t=96 A0 gather(resource_node=7) -> started +12t [T 17.67 P 21.18 B 18.93]
t=108 A1 observe() -> ok +11t [T 17.41 P 20.75 B 18.81]
t=128 A1 gather(resource_node=10) -> started +20t [T 16.90 P 19.92 B 18.58]
t=139 A0 observe() -> ok +10t [T 16.66 P 19.53 B 18.47]
t=156 A0 gather(resource_node=7) -> started +17t [T 16.23 P 18.82 B 18.27]
t=167 A1 observe() -> ok +10t [T 15.99 P 18.43 B 18.16]
t=177 A1 gather(resource_node=10) -> started +10t [T 15.73 P 17.99 B 18.03]
t=189 A0 observe() -> ok +11t [T 15.46 P 17.56 B 17.91]
t=200 A0 move_to(target_zone=0) -> pending +11t [T 15.18 P 17.09 B 17.78]
t=216 A1 observe() -> ok +15t [T 14.82 P 16.50 B 17.62]
t=228 A1 move_to(target_zone=0) -> pending +12t [T 14.50 P 15.99 B 17.47]
t=245 A0 observe() -> ok +16t [T 14.12 P 15.36 B 17.30]
t=259 A0 process(input_slot=0,station=0) -> started +14t [T 13.76 P 14.77 B 17.13]
t=270 A1 observe() -> ok +10t [T 13.52 P 14.37 B 17.02]
t=292 A1 process(input_slot=0,station=0) -> started +22t [T 12.97 P 13.47 B 16.77]
t=305 A0 observe() -> ok +12t [T 12.68 P 13.00 B 16.63]
t=314 A0 deposit(target=0,slot=3) -> success +9t [T 15.44 P 12.60 B 16.52]
t=327 A0 process(input_slot=1,station=0) -> started +12t [T 15.13 P 12.09 B 16.38]
t=341 A0 observe() -> ok +13t [T 14.82 P 11.58 B 16.24]
t=353 A0 deposit(target=0,slot=0) -> success +12t [T 17.50 P 11.07 B 16.09]
t=363 A0 process(input_slot=2,station=0) -> started +9t [T 17.26 P 10.67 B 15.98]
t=375 A1 observe() -> ok +11t [T 17.00 P 10.24 B 15.86]
t=392 A1 deposit(target=0,slot=3) -> success +17t [T 16.57 P 12.53 B 15.66]
t=408 A0 observe() -> ok +15t [T 16.21 P 11.94 B 15.50]
t=419 A0 deposit(target=0,slot=0) -> success +11t [T 18.92 P 11.47 B 15.36]
t=429 A1 process(input_slot=1,station=0) -> started +9t [T 18.68 P 11.08 B 15.25]
t=437 A1 observe() -> ok +7t [T 18.51 P 10.80 B 15.18]
t=452 A1 deposit(target=0,slot=0) -> success +15t [T 18.13 P 13.17 B 15.00]
t=477 A1 process(input_slot=2,station=0) -> started +24t [T 17.53 P 12.19 B 14.72]
t=497 A1 observe() -> ok +19t [T 17.07 P 11.44 B 14.51]
t=506 A1 deposit(target=0,slot=0) -> success +9t [T 16.83 P 14.04 B 14.40]
t=530 A0 move_to(target_zone=1) -> pending +23t [T 16.26 P 13.10 B 14.14]
t=539 A0 observe() -> ok +8t [T 16.06 P 12.78 B 14.05]
t=548 A0 observe() -> ok +9t [T 15.85 P 12.43 B 13.95]
t=556 A0 gather(resource_node=8) -> started +8t [T 15.63 P 12.08 B 13.85]
t=567 A0 observe() -> ok +10t [T 15.39 P 11.68 B 13.74]
t=580 A0 gather(resource_node=8) -> started +13t [T 15.06 P 11.13 B 13.59]
t=594 A0 observe() -> ok +13t [T 14.74 P 10.62 B 13.44]
t=607 A0 gather(resource_node=8) -> started +13t [T 14.41 P 10.07 B 13.29]
t=618 A0 observe() -> ok +10t [T 14.17 P 9.68 B 13.18]
t=628 A0 move_to(target_zone=0) -> pending +10t [T 13.90 P 9.24 B 13.06]
t=638 A0 observe() -> ok +9t [T 13.69 P 8.89 B 12.96]
t=648 A0 observe() -> ok +10t [T 13.45 P 8.49 B 12.85]
t=656 A0 process(input_slot=0,station=0) -> started +8t [T 13.23 P 8.14 B 12.75]
t=666 A0 observe() -> ok +9t [T 13.02 P 7.79 B 12.65]
t=675 A0 deposit(target=0,slot=3) -> success +9t [T 12.78 P 7.39 B 14.54]
t=688 A0 process(input_slot=1,station=0) -> started +12t [T 12.46 P 6.88 B 14.39]
t=703 A0 observe() -> ok +14t [T 12.13 P 6.33 B 14.24]
t=713 A0 deposit(target=0,slot=0) -> success +10t [T 11.86 P 5.90 B 16.12]
t=725 A0 process(input_slot=2,station=0) -> started +11t [T 11.58 P 5.42 B 15.99]
t=746 A1 move_to(target_zone=3) -> pending +20t [T 11.07 P 4.60 B 15.75]
t=759 A0 observe() -> ok +12t [T 10.78 P 4.13 B 15.62]
t=772 A0 deposit(target=0,slot=0) -> success +13t [T 10.45 P 3.57 B 17.47]
t=781 A1 observe() -> ok +8t [T 10.26 P 3.26 B 17.38]
t=791 A1 gather(resource_node=10) -> started +10t [T 9.99 P 2.83 B 17.26]
t=799 A1 observe() -> ok +7t [T 9.82 P 2.55 B 17.18]
t=805 A1 gather(resource_node=10) -> started +6t [T 9.66 P 2.28 B 17.10]
t=827 A1 observe() -> ok +21t [T 9.15 P 1.45 B 16.87]
t=843 A1 gather(resource_node=10) -> started +16t [T 8.74 P 0.78 B 16.68]
t=859 A1 observe() -> ok +15t [T 8.38 P 0.19 B 16.52]
t=871 A1 move_to(target_zone=0) -> pending +12t [T 8.07 P 0.00 B 16.37]
t=883 A1 observe() -> ok +11t [T 7.81 P 0.00 B 16.25]
t=903 A1 process(input_slot=0,station=0) -> started +20t [T 7.30 P 0.00 B 16.02]
t=916 A1 observe() -> ok +12t [T 7.02 P 0.00 B 15.89]
t=926 A1 observe() -> ok +10t [T 6.78 P 0.00 B 15.78]
t=932 A1 deposit(target=0,slot=3) -> success +6t [T 6.61 P 2.96 B 15.70]
t=945 A1 process(input_slot=1,station=0) -> started +12t [T 6.30 P 2.45 B 15.56]
t=957 A1 observe() -> ok +11t [T 6.03 P 2.02 B 15.43]
t=996 A1 deposit(target=0,slot=0) -> success +39t [T 5.07 P 3.44 B 14.99]
t=1010 A1 process(input_slot=2,station=0) -> started +13t [T 4.74 P 2.89 B 14.84]
t=1019 A1 observe() -> ok +8t [T 4.54 P 2.58 B 14.75]
t=1026 A1 deposit(target=0,slot=0) -> success +7t [T 4.35 P 5.26 B 14.66]
t=1041 A0 move_to(target_zone=1) -> pending +14t [T 3.99 P 4.67 B 14.50]
t=1054 A0 observe() -> ok +12t [T 3.70 P 4.20 B 14.36]
t=1069 A0 observe() -> ok +15t [T 3.34 P 3.61 B 14.20]
t=1081 A0 gather(resource_node=7) -> started +12t [T 3.03 P 3.10 B 14.06]
t=1094 A0 observe() -> ok +12t [T 2.74 P 2.62 B 13.92]
t=1108 A0 gather(resource_node=7) -> started +7t [T 2.38 P 2.03 B 13.76]
t=1120 A0 observe() -> ok +11t [T 2.12 P 1.60 B 13.64]
t=1127 A0 gather(resource_node=7) -> started +7t [T 1.93 P 1.29 B 13.55]
t=1138 A0 observe() -> ok +10t [T 1.69 P 0.89 B 13.44]
t=1149 A0 move_to(target_zone=0) -> pending +11t [T 1.40 P 0.42 B 13.30]
t=1160 A0 observe() -> ok +10t [T 1.16 P 0.03 B 13.19]
t=1172 A0 observe() -> ok +12t [T 0.87 P 0.00 B 13.06]
t=1188 A0 process(input_slot=0,station=0) -> started +16t [T 0.46 P 0.00 B 12.87]
t=1199 A0 observe() -> ok +10t [T 0.22 P 0.00 B 12.76]
t=1216 A0 observe() -> ok +17t [T 0.00 P 0.00 B 12.58]
t=1227 A0 deposit(target=0,slot=3) -> success +11t [T 2.98 P 0.00 B 12.44]
t=1242 A0 process(input_slot=1,station=0) -> started +14t [T 2.62 P 0.00 B 12.28]
t=1254 A0 observe() -> ok +11t [T 2.35 P 0.00 B 12.16]
t=1265 A0 observe() -> ok +11t [T 2.09 P 0.00 B 12.03]
t=1277 A0 deposit(target=0,slot=0) -> success +12t [T 4.78 P 0.00 B 11.89]
t=1289 A0 process(input_slot=2,station=0) -> started +11t [T 4.49 P 0.00 B 11.76]
t=1299 A0 observe() -> ok +9t [T 4.27 P 0.00 B 11.66]
t=1309 A0 observe() -> ok +10t [T 4.03 P 0.00 B 11.55]
t=1320 A0 deposit(target=0,slot=0) -> success +11t [T 6.74 P 0.00 B 11.42]
t=1332 A1 move_to(target_zone=3) -> pending +11t [T 6.46 P 0.00 B 11.28]
t=1345 A1 observe() -> ok +12t [T 6.17 P 0.00 B 11.15]
t=1354 A1 gather(resource_node=10) -> started +9t [T 5.93 P 0.00 B 11.04]
t=1365 A1 observe() -> ok +10t [T 5.69 P 0.00 B 10.93]
t=1387 A1 gather(resource_node=10) -> started +22t [T 5.14 P 0.00 B 10.68]
t=1400 A1 observe() -> ok +12t [T 4.85 P 0.00 B 10.54]
t=1413 A1 gather(resource_node=10) -> started +13t [T 4.51 P 0.00 B 10.39]
t=1425 A1 observe() -> ok +11t [T 4.25 P 0.00 B 10.27]
t=1431 A1 move_to(target_zone=0) -> pending +6t [T 4.08 P 0.00 B 10.19]
t=1441 A1 observe() -> ok +9t [T 3.86 P 0.00 B 10.09]
t=1458 A1 observe() -> ok +17t [T 3.46 P 0.00 B 9.90]
t=1468 A1 process(input_slot=0,station=0) -> started +10t [T 3.19 P 0.00 B 9.78]
t=1479 A1 observe() -> ok +10t [T 2.95 P 0.00 B 9.67]
t=1490 A1 observe() -> ok +11t [T 2.69 P 0.00 B 9.55]
t=1499 A1 deposit(target=0,slot=3) -> success +9t [T 2.45 P 2.96 B 9.44]
t=1509 A1 process(input_slot=1,station=0) -> started +9t [T 2.21 P 2.57 B 9.33]
t=1520 A1 observe() -> ok +10t [T 1.97 P 2.17 B 9.22]
t=1542 A1 deposit(target=0,slot=0) -> success +22t [T 1.42 P 4.27 B 8.97]
t=1554 A1 process(input_slot=2,station=0) -> started +11t [T 1.13 P 3.80 B 8.83]
t=1564 A1 observe() -> ok +9t [T 0.91 P 3.44 B 8.73]
t=1579 A1 deposit(target=0,slot=0) -> success +15t [T 0.53 P 5.81 B 8.56]
t=1591 A0 move_to(target_zone=1) -> pending +11t [T 0.24 P 5.34 B 8.42]
t=1602 A0 observe() -> ok +10t [T 0.00 P 4.95 B 8.31]
t=1610 A0 observe() -> ok +8t [T 0.00 P 4.63 B 8.23]
t=1635 A0 gather(resource_node=7) -> started +25t [T 0.00 P 3.61 B 7.94]
t=1648 A0 observe() -> ok +12t [T 0.00 P 3.14 B 7.81]
t=1665 A0 gather(resource_node=7) -> started +17t [T 0.00 P 2.43 B 7.61]
t=1679 A0 observe() -> ok +13t [T 0.00 P 1.92 B 7.46]
t=1690 A0 move_to(target_zone=0) -> pending +11t [T 0.00 P 1.44 B 7.33]
t=1710 A0 observe() -> ok +19t [T 0.00 P 0.70 B 7.12]
t=1722 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.18 B 6.98]
t=1742 A0 observe() -> ok +19t [T 0.00 P 0.00 B 6.77]
