## H. HEADER
t=0-1804 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s232_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=232
t=0-1804 outcome=loss survival=1804/3500 realized_gap=19.56 cv=0.52 turns: decision=116 dispatch=90 dispatch_all=91 observe=25 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1804 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=21/21/21/21 cost_usd=0.189 censored=False infra_excluded=False
t=0-1804 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1804 digest_version=1.1 est_tokens=5485 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=338 10% T=17.9/30 P=17.7/30 B=16.3/30 I=100.0
t=691 20% T=9.4/30 P=9.8/30 B=16.4/30 I=100.0
t=1048 30% T=6.8/30 P=5.2/30 B=16.4/30 I=86.9
t=1399 40% T=1.4/30 P=0.8/30 B=12.6/30 I=73.7
t=1744 50% T=3.0/30 P=0.0/30(OFF) B=8.7/30 I=8.9
t=1028 thermal first < 25% of max (7.33/30)
t=1357 thermal first < 10% of max (2.43/30)
t=754 power first < 25% of max (7.32/30)
t=873 power first < 10% of max (2.64/30)
t=1597-1744 thermal OFFLINE 147t | at onset: A0 Z0 deposit, A1 Z0 deposit:success
t=947-1028 power OFFLINE 81t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1191-1268 power OFFLINE 77t | at onset: A0 Z1 gather:started, A1 Z0 move
t=1423-1543 power OFFLINE 120t | at onset: A0 Z0 process, A1 Z3 gather:started
t=1710-1804 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=947 integrity first < 100 (98.95)
t=1804 integrity floor 0.00
t=1804 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=30-221 A0.C1 Z0>Z1 17t | gather x2 node7x2 ore 5u | >Z0 19t | process x2 | deposit x2 thermal [T 16.7->22.2] | idle 138t in 8 spans (long: t=160-221) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=222-557 A0.C2 Z0>Z1 16t | gather x2 node8x2 xeno 5u | >Z0 19t | process x2 | deposit x2 biofilter [B 15.4->19.0] | idle 282t in 8 spans (long: t=237-264,t=268-325,t=329-359,t=375-402,t=424-453,t=454-557) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=558-859 A0.C3 Z0>Z1 17t | gather x2 node7x2 ore 5u | >Z0 14t | process x2 | deposit x2 thermal [T 8.8->14.2] | idle 248t in 8 spans (long: t=594-620,t=624-676,t=741-859) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=860-1137 A0.C4 Z0>Z1 26t | gather x1 node7 ore | >Z0 25t | process x1 | deposit x1 thermal [T 5.9->8.6] | idle 235t in 5 spans (long: t=889-946,t=962-1075,t=1099-1137) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1138-1613 A0.C5 Z0>Z1 26t | gather x1 node7 ore | >Z0 30t | process x1 | deposit x1 thermal [T 0.6->3.4] | idle 433t in 5 spans (long: t=1153-1190,t=1194-1368,t=1384-1411,t=1441-1613) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1614-1804 A0.C6 Z0>Z1 20t | gather x2 node7x2 ore 5u | >Z0 16t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 79t in 5 spans | turns: 6 dispatch, 5 observe, 0 clock, 0 fail
t=0-1804 A0 SUMMARY cycles=6 slots/trip={1: 2, 2: 4} lane_mix={'thermal': 8, 'biofilter': 2} mean_cycle=295t idle=1415t (78.4% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 12, 'gather': 10, 'process': 9, 'deposit': 9}
t=39-237 A1.C1 Z0>Z3 18t | gather x2 node10x2 cryo 5u | >Z0 20t | process x2 | deposit x2 power [P 17.7->22.8] | idle 153t in 8 spans (long: t=92-117,t=129-175,t=209-237) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=238-574 A1.C2 Z0>Z3 27t | gather x2 node10x2 cryo 5u | >Z0 13t | process x2 | deposit x2 power [P 10.8->15.6] | idle 291t in 8 spans (long: t=249-277,t=281-337,t=341-378,t=390-499,t=544-574) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=575-838 A1.C3 Z0>Z1 16t | gather x2 node8x2 xeno 5u | >Z0 25t | process x2 | deposit x2 biofilter [B 15.3->18.9] | idle 210t in 8 spans (long: t=614-639,t=643-690,t=706-765) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=839-1119 A1.C4 Z0>Z3 21t | gather x2 node10x2 cryo 5u | >Z0 17t | process x2 | deposit x2 power [P 0.0->5.2] | idle 222t in 8 spans (long: t=876-913,t=941-971,t=1048-1119) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=1120-1376 A1.C5 Z0>Z3 18t | gather x2 node10x2 cryo 5u | >Z0 15t | process x2 | deposit x2 power [P 0.0->4.2] | idle 206t in 8 spans (long: t=1187-1229,t=1240-1267,t=1312-1376) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=1377-1757 A1.C6 Z0>Z3 22t | gather x2 node10x2 cryo 5u | >Z0 16t | process x2 | deposit x2 power [P 0.0->3.8] | idle 330t in 8 spans (long: t=1388-1422,t=1426-1453,t=1515-1542,t=1557-1596,t=1597-1757) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=1758-1804 A1.C7 Z0>Z3 20t | gather x1 node10 cryo | idle 20t in 1 spans | turns: 2 dispatch, 1 observe, 0 clock, 0 fail
t=0-1804 A1 SUMMARY cycles=7 slots/trip={1: 1, 2: 6} lane_mix={'power': 11, 'biofilter': 2} mean_cycle=251t idle=1432t (79.4% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 13, 'gather': 13, 'process': 13, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=22 max=47 over 116 turns
t=0 E.2 STALE-basis dispatches: 49/91 dispatch turns (basis action already ended: 36; arrival bets while basis showed en route: 13; failed among stale: 1; basis age p50=26 max=177 ticks). Per-dispatch flags are in the step list.
t=947-1028 E.3 integrity 100.0->86.9 over 6 steps (declining)
t=947 E.4 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=947 E.5 n_offline 0->1
t=984 E.6 A1 process(input_slot=1,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=972); STALE basis t=972 showed process in flight, ended ~t=982
t=1028 E.7 power back ONLINE (offline since t=947)
t=1028 E.8 n_offline 1->0
t=1191-1268 E.9 integrity 86.9->73.7 over 6 steps (declining)
t=1191 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 move
t=1191 E.11 n_offline 0->1
t=1268 E.12 power back ONLINE (offline since t=1191)
t=1268 E.13 n_offline 1->0
t=1357 E.14 compaction #1 tokens_before=120967 summary=ok
t=1423-1543 E.15 integrity 73.7->55.3 over 10 steps (declining)
t=1423 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z3 gather:started
t=1423 E.17 n_offline 0->1
t=1543 E.18 power back ONLINE (offline since t=1423)
t=1543 E.19 n_offline 1->0
t=1597-1804 E.20 integrity 55.3->0.0 over 16 steps (declining)
t=1597 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 deposit:success
t=1597 E.22 n_offline 0->1
t=1710 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1710 E.24 n_offline 1->2
t=1744 E.25 thermal back ONLINE (offline since t=1597)
t=1744 E.26 n_offline 2->1
t=1810 E.27 terminal_state -> terminal_loss
t=1596-1804 TERMINAL SEGMENT (last 15 decision turns):
t=1596 A1 deposit(target=0,slot=0) -> success +23t [T 0.00 P 3.84 B 10.37]
t=1613 A0 move_to(target_zone=1) -> pending +16t [T 0.00 P 3.17 B 10.18]
t=1624 A0 observe() -> ok +10t [T 0.00 P 2.77 B 10.07]
t=1634 A0 observe() -> ok +10t [T 0.00 P 2.38 B 9.96]
t=1644 A0 gather(resource_node=7) -> started +10t [T 0.00 P 1.95 B 9.84]
t=1661 A0 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 0.00 P 1.28 B 9.65]
t=1673 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.80 B 9.52]
t=1690 A0 observe() -> ok +16t [T 0.00 P 0.17 B 9.34]
t=1709 A0 process(input_slot=0,station=0) -> started +19t [T 0.00 P 0.00 B 9.12]
t=1721 A0 observe() -> ok +11t [T 0.00 P 0.00 B 9.00]
t=1734 A0 observe() -> ok +13t [T 0.00 P 0.00 B 8.86]
t=1743 A0 deposit(target=0,slot=2) -> success +9t [T 2.98 P 0.00 B 8.75]
t=1757 A1 move_to(target_zone=3) -> pending +13t [T 2.64 P 0.00 B 8.59]
t=1778 A1 observe() -> ok +20t [T 2.16 P 0.00 B 8.37]
t=1789 A1 gather(resource_node=10) -> started +11t [T 1.87 P 0.00 B 8.24]
t=1551-1804 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1551 A1 process(input_slot=1,station=0) -> started +8t [T 0.75 P 2.61 B 10.87]
t=1596 A1 deposit(target=0,slot=0) -> success +23t [T 0.00 P 3.84 B 10.37]
t=1613 A0 move_to(target_zone=1) -> pending +16t [T 0.00 P 3.17 B 10.18]
t=1644 A0 gather(resource_node=7) -> started +10t [T 0.00 P 1.95 B 9.84]
t=1661 A0 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 0.00 P 1.28 B 9.65]
t=1673 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.80 B 9.52]
t=1709 A0 process(input_slot=0,station=0) -> started +19t [T 0.00 P 0.00 B 9.12]
t=1743 A0 deposit(target=0,slot=2) -> success +9t [T 2.98 P 0.00 B 8.75]
t=1757 A1 move_to(target_zone=3) -> pending +13t [T 2.64 P 0.00 B 8.59]
t=1789 A1 gather(resource_node=10) -> started +11t [T 1.87 P 0.00 B 8.24]

## C. CONTROLLER TURN USE
t=0-350 dispatch=22 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:11
t=350-700 dispatch=18 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:9
t=700-1050 dispatch=20 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:12
t=1050-1400 dispatch=14 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:9
t=1400-1750 dispatch=15 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=1750-2100 dispatch=2 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:2
t=14-21 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1357 S.1 compaction #1 tokens_before=120967 checkpoint_tick=1312 summary=ok (2513 chars verbatim below)
t=1357 S.1 | Plan: Maintain all three outpost buffers by running two-agent gather/return/process/deposit loops. Prioritize the shortest runway, especially Power, then Thermal, then Biofilter. Agents should gather in parallel from different nodes and return to Zone 0 for processing/depositing. Avoid interrupting long actions; use Observe to let them finish.
t=1357 S.1 | 
t=1357 S.1 | Map/resources learned:
t=1357 S.1 | - Outpost is Zone 0; no resources there.
t=1357 S.1 | - Zone 1 via R0 (134.2 units): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.7, quantities generally ~70–80 and regenerate.
t=1357 S.1 | - Zone 3 via R3 (94.9 units): CryoCrystal node 10, always accessible, quality ~0.9, quantity ~65–80 and regenerates.
t=1357 S.1 | - Zone 2 has lower-quality GeothermalOre node 9; Zone 4 has CryoCrystal node 11. Zones 5/6 resources are thaw-gated (thaw >=0.5), currently inaccessible. All routes currently traversable.
t=1357 S.1 | - Processing yields: ore→HeatCell ~3 per 5 raw, crystal→FuelRod ~3 per 5, xenoflora→FilterCompound ~2 per 5.
t=1357 S.1 | 
t=1357 S.1 | Roles/current state:
t=1357 S.1 | - Agent 0: thermal/ore role, currently in Zone 1 gathering GeothermalOre node 7 (action underway; inventory has one 5-unit ore stack, likely second gather may be underway or recently completed depending snapshot).
t=1357 S.1 | - Agent 1: power/crystal role, back in Zone 0 after returning from Zone 3; inventory empty after depositing 3 FuelRods. Available to move/gather again.
t=1357 S.1 | 
t=1357 S.1 | Recent base state at tick ~1312:
t=1357 S.1 | - Integrity ~73.75 after a Power offline cascade; Power buffer recovered to 4.23 and online, health ~91.25.
t=1357 S.1 | - Thermal buffer critically low ~3.51, online but near failure; health 100.
t=1357 S.1 | - Biofilter ~13.52, online, health 100.
t=1357 S.1 | Need urgently restore Thermal and keep Power supplied. Integrity loss occurred because Power buffer hit zero while agents were traveling/processing. Processing doubled to 10 ticks during Power offline, and accidentally redispatching Process interrupted an in-flight process once; subsequently learned to Observe until completion.
t=1357 S.1 | 
t=1357 S.1 | Next intent:
t=1357 S.1 | 1. Let Agent 0 finish ore gathering, return to Zone 0, process ore (likely normal 5 ticks while Power online), deposit HeatCells immediately to restore Thermal.
t=1357 S.1 | 2. Send Agent 1 to Zone 3 for two crystal gathers, return, process each without redispatch interruption, deposit FuelRods.
t=1357 S.1 | 3. Once Thermal and Power are stable, alternate Agent 0 to xenoflora node 8 for Biofilter replenishment while Agent 1 handles crystal/ore.
t=1357 S.1 | 4. Use Observe sparingly to monitor completion and buffers; never issue a new long action to an agent still busy.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=21 A1 observe() -> ok +7t [T 19.50 P 24.17 B 19.77]
t=29 A0 move_to(target_zone=1) -> pending +8t [T 19.28 P 23.82 B 19.67]
t=38 A1 move_to(target_zone=3) -> pending +8t [T 19.06 P 23.46 B 19.57]
t=47 A0 observe() -> ok +8t [T 18.87 P 23.15 B 19.48]
t=56 A0 gather(resource_node=7) -> started +9t [T 18.63 P 22.76 B 19.37]
t=65 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=26) [T 18.42 P 22.40 B 19.27]
t=76 A0 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 18.15 P 21.97 B 19.15]
t=88 A1 gather(resource_node=10) -> started +11t STALE(ended,age=22) [T 17.86 P 21.50 B 19.02]
t=98 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 17.62 P 21.10 B 18.91]
t=117 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=28) [T 17.17 P 20.36 B 18.70]
t=126 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=27) [T 16.95 P 20.00 B 18.60]
t=137 A0 process(input_slot=1,station=0) -> started +10t STALE(ended,age=10) [T 16.69 P 19.57 B 18.48]
t=147 A0 deposit(target=0,slot=2) -> success +9t STALE(ended,age=9) [T 19.45 P 19.17 B 18.37]
t=159 A0 deposit(target=0,slot=0) -> success +11t [T 22.16 P 18.70 B 18.23]
t=175 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=57) [T 21.78 P 18.07 B 18.06]
t=185 A1 process(input_slot=1,station=0) -> started +9t STALE(ended,age=9) [T 21.54 P 17.68 B 17.95]
t=196 A1 deposit(target=0,slot=2) -> success +10t STALE(ended,age=10) [T 21.27 P 20.25 B 17.83]
t=208 A1 deposit(target=0,slot=0) -> success +11t [T 20.98 P 22.77 B 17.69]
t=221 A0 move_to(target_zone=1) -> pending +12t [T 20.67 P 22.26 B 17.55]
t=237 A1 move_to(target_zone=3) -> pending +15t [T 20.29 P 21.63 B 17.37]
t=264 A0 gather(resource_node=8) -> started +26t STALE(arrival_bet,age=42) [T 19.64 P 20.57 B 17.07]
t=277 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=39) [T 19.33 P 20.06 B 16.93]
t=325 A0 gather(resource_node=8) -> started +47t STALE(ended,age=60) [T 18.18 P 18.17 B 16.40]
t=337 A1 gather(resource_node=10) -> started +11t STALE(ended,age=59) [T 17.89 P 17.70 B 16.27]
t=359 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=33) [T 17.36 P 16.83 B 16.03]
t=378 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=40) [T 16.90 P 16.08 B 15.82]
t=392 A0 observe() -> ok +13t [T 16.59 P 15.57 B 15.67]
t=402 A0 process(input_slot=0,station=0) -> started +10t [T 16.33 P 15.14 B 15.55]
t=412 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=9) [T 16.09 P 14.74 B 15.44]
t=423 A0 deposit(target=0,slot=2) -> success +10t STALE(ended,age=10) [T 15.82 P 14.31 B 17.32]
t=453 A0 deposit(target=0,slot=0) -> success +29t [T 15.10 P 13.13 B 18.99]
t=477 A1 observe() -> ok +23t [T 14.55 P 12.23 B 18.73]
t=499 A1 process(input_slot=0,station=0) -> started +22t [T 14.00 P 11.32 B 18.48]
t=513 A1 process(input_slot=1,station=0) -> started +13t STALE(ended,age=13) [T 13.66 P 10.77 B 18.33]
t=526 A1 deposit(target=0,slot=2) -> success +12t STALE(ended,age=12) [T 13.35 P 13.26 B 18.18]
t=543 A1 deposit(target=0,slot=0) -> success +16t [T 12.94 P 15.59 B 17.99]
t=557 A0 move_to(target_zone=1) -> pending +13t [T 12.61 P 15.04 B 17.84]
t=574 A1 move_to(target_zone=1) -> pending +16t [T 12.20 P 14.37 B 17.65]
t=590 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=32) [T 11.82 P 13.74 B 17.48]
t=610 A1 gather(resource_node=8) -> started +19t STALE(arrival_bet,age=35) [T 11.34 P 12.95 B 17.25]
t=620 A0 gather(resource_node=7) -> started +9t STALE(ended,age=29) [T 11.10 P 12.56 B 17.14]
t=639 A1 gather(resource_node=8) -> started +18t STALE(ended,age=28) [T 10.64 P 11.81 B 16.93]
t=676 A0 move_to(target_zone=0) -> pending +36t STALE(ended,age=55) [T 9.75 P 10.35 B 16.53]
t=690 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=50) [T 9.42 P 9.80 B 16.37]
t=703 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 9.10 P 9.29 B 16.23]
t=715 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=11) [T 8.82 P 8.82 B 16.10]
t=727 A0 deposit(target=0,slot=2) -> success +11t STALE(ended,age=11) [T 11.53 P 8.35 B 15.96]
t=740 A0 deposit(target=0,slot=0) -> success +12t [T 14.22 P 7.83 B 15.82]
t=754 A1 observe() -> ok +13t [T 13.90 P 7.32 B 15.68]
t=765 A1 process(input_slot=0,station=0) -> started +11t [T 13.62 P 6.85 B 15.54]
t=790 A1 process(input_slot=1,station=0) -> started +24t STALE(ended,age=24) [T 13.02 P 5.87 B 15.27]
t=803 A1 deposit(target=0,slot=2) -> success +12t STALE(ended,age=12) [T 12.70 P 5.35 B 17.12]
t=820 A1 deposit(target=0,slot=0) -> success +16t [T 12.30 P 4.69 B 18.94]
t=838 A1 move_to(target_zone=3) -> pending +17t [T 11.86 P 3.98 B 18.74]
t=859 A0 move_to(target_zone=1) -> pending +20t [T 11.36 P 3.15 B 18.51]
t=872 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=33) [T 11.05 P 2.64 B 18.36]
t=885 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 10.74 P 2.13 B 18.22]
t=913 A1 gather(resource_node=10) -> started +27t STALE(ended,age=40) [T 10.06 P 1.02 B 17.91]
t=929 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 9.68 P 0.40 B 17.73]
t=946 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=60) [T 9.27 P 0.00 B 17.55]
t=960 A1 observe() -> ok +13t [T 8.96 P 0.00 B 17.40]
t=971 A1 process(input_slot=0,station=0) -> started +11t [T 8.67 P 0.00 B 17.27]
t=984 A1 process(input_slot=1,station=0) -> interrupted +12t STALE(ended,age=12) [T 8.36 P 0.00 B 17.13]
t=1006 A1 process(input_slot=0,station=0) -> started +21t [T 7.83 P 0.00 B 16.88]
t=1027 A1 deposit(target=0,slot=2) -> success +20t STALE(ended,age=20) [T 7.33 P 2.96 B 16.65]
t=1047 A1 deposit(target=0,slot=1) -> success +19t [T 6.85 P 5.17 B 16.43]
t=1061 A0 observe() -> ok +13t [T 6.54 P 4.66 B 16.29]
t=1075 A0 process(input_slot=0,station=0) -> started +14t [T 6.18 P 4.07 B 16.12]
t=1088 A0 observe() -> ok +12t [T 5.89 P 3.60 B 15.99]
t=1098 A0 deposit(target=0,slot=1) -> success +10t [T 8.62 P 3.17 B 15.87]
t=1119 A1 move_to(target_zone=3) -> pending +20t [T 8.12 P 2.34 B 15.64]
t=1137 A0 move_to(target_zone=1) -> pending +17t [T 7.69 P 1.63 B 15.44]
t=1150 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=30) [T 7.38 P 1.12 B 15.29]
t=1163 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 7.06 P 0.61 B 15.15]
t=1175 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 6.78 P 0.14 B 15.02]
t=1190 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=52) [T 6.42 P 0.00 B 14.85]
t=1216 A1 observe() -> ok +25t [T 5.82 P 0.00 B 14.58]
t=1229 A1 process(input_slot=0,station=0) -> started +13t [T 5.48 P 0.00 B 14.42]
t=1244 A1 observe() -> ok +14t [T 5.14 P 0.00 B 14.27]
t=1257 A1 observe() -> ok +13t [T 4.83 P 0.00 B 14.12]
t=1267 A1 deposit(target=0,slot=2) -> success +10t [T 4.57 P 2.96 B 14.00]
t=1281 A1 process(input_slot=1,station=0) -> started +13t [T 4.23 P 2.41 B 13.85]
t=1298 A1 observe() -> ok +16t [T 3.85 P 1.78 B 13.67]
t=1311 A1 deposit(target=0,slot=0) -> success +13t [T 3.51 P 4.23 B 13.52]
t=1368 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=177) [T 2.14 P 1.99 B 12.89]
t=1376 A1 move_to(target_zone=3) -> pending +7t [T 1.95 P 1.67 B 12.80]
t=1399 A0 observe() -> ok +22t [T 1.42 P 0.80 B 12.56]
t=1411 A0 process(input_slot=0,station=0) -> started +12t [T 1.11 P 0.29 B 12.41]
t=1422 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=45) [T 0.85 P 0.00 B 12.29]
t=1432 A0 observe() -> ok +9t [T 0.63 P 0.00 B 12.19]
t=1440 A0 deposit(target=0,slot=1) -> success +8t [T 3.42 P 0.00 B 12.09]
t=1453 A1 gather(resource_node=10) -> started +12t STALE(ended,age=30) [T 3.10 P 0.00 B 11.95]
t=1478 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 2.50 P 0.00 B 11.67]
t=1495 A1 observe() -> ok +16t [T 2.12 P 0.00 B 11.50]
t=1504 A1 process(input_slot=0,station=0) -> started +9t [T 1.88 P 0.00 B 11.39]
t=1513 A1 observe() -> ok +8t [T 1.69 P 0.00 B 11.30]
t=1523 A1 observe() -> ok +10t [T 1.45 P 0.00 B 11.19]
t=1542 A1 deposit(target=0,slot=2) -> success +19t [T 0.97 P 2.96 B 10.97]
t=1551 A1 process(input_slot=1,station=0) -> started +8t [T 0.75 P 2.61 B 10.87]
t=1573 A1 observe() -> ok +21t [T 0.25 P 1.78 B 10.63]
t=1596 A1 deposit(target=0,slot=0) -> success +23t [T 0.00 P 3.84 B 10.37]
t=1613 A0 move_to(target_zone=1) -> pending +16t [T 0.00 P 3.17 B 10.18]
t=1624 A0 observe() -> ok +10t [T 0.00 P 2.77 B 10.07]
t=1634 A0 observe() -> ok +10t [T 0.00 P 2.38 B 9.96]
t=1644 A0 gather(resource_node=7) -> started +10t [T 0.00 P 1.95 B 9.84]
t=1661 A0 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 0.00 P 1.28 B 9.65]
t=1673 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.80 B 9.52]
t=1690 A0 observe() -> ok +16t [T 0.00 P 0.17 B 9.34]
t=1709 A0 process(input_slot=0,station=0) -> started +19t [T 0.00 P 0.00 B 9.12]
t=1721 A0 observe() -> ok +11t [T 0.00 P 0.00 B 9.00]
t=1734 A0 observe() -> ok +13t [T 0.00 P 0.00 B 8.86]
t=1743 A0 deposit(target=0,slot=2) -> success +9t [T 2.98 P 0.00 B 8.75]
t=1757 A1 move_to(target_zone=3) -> pending +13t [T 2.64 P 0.00 B 8.59]
t=1778 A1 observe() -> ok +20t [T 2.16 P 0.00 B 8.37]
t=1789 A1 gather(resource_node=10) -> started +11t [T 1.87 P 0.00 B 8.24]
