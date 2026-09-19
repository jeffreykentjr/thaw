## H. HEADER
t=0-2408 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s207_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=207
t=0-2408 outcome=loss survival=2408/3500 realized_gap=15.50 cv=0.43 turns: decision=176 dispatch=148 dispatch_all=148 observe=24 clock=0 get_rules=0 no_tool=0 fail=4
t=0-2408 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=30/35/35/35 cost_usd=3.200 censored=False infra_excluded=False
t=0-2408 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2408 digest_version=1.1 est_tokens=8632 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=349 10% T=14.6/30 P=20.3/30 B=16.1/30 I=100.0
t=689 20% T=15.5/30 P=12.9/30 B=16.4/30 I=100.0
t=1050 30% T=12.8/30 P=4.7/30 B=16.4/30 I=100.0
t=1394 40% T=10.5/30 P=3.9/30 B=12.6/30 I=85.4
t=1745 50% T=5.1/30 P=0.0/30(OFF) B=10.7/30 I=70.4
t=2092 60% T=0.0/30(OFF) P=0.0/30(OFF) B=8.9/30 I=37.1
t=1647 thermal first < 25% of max (7.47/30)
t=1967 thermal first < 10% of max (2.79/30)
t=979 power first < 25% of max (7.47/30)
t=1099 power first < 10% of max (2.74/30)
t=2221 biofilter first < 25% of max (7.48/30)
t=2092-2104 thermal OFFLINE 12t | at onset: A0 Z0 process:success, A1 Z0 process
t=2367-2408 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1245-1342 power OFFLINE 97t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=1504-1570 power OFFLINE 66t | at onset: A0 Z0 process:started, A1 Z0 move
t=1724-1783 power OFFLINE 59t | at onset: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1867-1878 power OFFLINE 11t | at onset: A0 Z0 process, A1 Z0 process:success
t=1967-2133 power OFFLINE 166t | at onset: A0 Z1 move, A1 Z3 gather:started
t=2378-2408 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 move
t=1245 integrity first < 100 (99.85)
t=2408 integrity floor 0.00
t=2408 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=46-394 A0.C1 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 16.7->21.9] | idle 280t in 15 spans (long: t=197-224,t=296-332,t=354-382) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=395-780 A0.C2 Z0>Z1 15t | gather x4 node8x4 xeno 15u | >Z0 14t | process x4 | deposit x4 biofilter [B 13.6->19.6] | idle 310t in 14 spans (long: t=473-503,t=507-541,t=615-644,t=666-704,t=725-764) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=781-1033 A0.C3 Z0>Z1 15t | gather x3 node7x3 ore 10u | >Z0 22t | process x2 | deposit x2 thermal [T 9.2->13.5] | idle 193t in 11 spans (long: t=810-853,t=877-904) | turns: 9 dispatch, 0 observe, 0 clock, 2 fail
t=1034-1257 A0.C4 Z0>Z3 16t | gather x1 node10 cryo 5u | >Z0 12t | process x2 | deposit x1 power [P 1.3->4.0] deposit x1 thermal [T 12.3->14.5] | idle 182t in 7 spans (long: t=1045-1088,t=1143-1182,t=1188-1230,t=1231-1257) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=1258-1659 A0.C5 Z0>Z1 14t | gather x4 node8x4 xeno 15u | >Z0 15t | process x1 | deposit x1 biofilter [B 10.4->12.3] | idle 342t in 8 spans (long: t=1292-1358,t=1362-1393,t=1397-1429,t=1433-1473,t=1514-1605,t=1606-1659) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1660-1945 A0.C6 Z0>Z1 17t | gather x1 node7 ore 15u | >Z0 21t | process x2 | deposit x1 thermal [T 3.9->6.7] deposit x1 biofilter [B 9.0->10.9] | idle 231t in 7 spans (long: t=1728-1756,t=1767-1804,t=1805-1838,t=1844-1913,t=1914-1945) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=1946-2245 A0.C7 Z0>Z1 21t | gather x2 node7x2 ore 15u | >Z0 24t | process x2 | deposit x2 thermal [T 0.0->3.9] | idle 241t in 8 spans (long: t=1980-2012,t=2074-2103,t=2104-2148,t=2154-2190,t=2191-2245) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=2246-2408 A0.C8 Z0>Z1 31t | gather x2 node7x2 ore 15u | >Z0 26t | process x1 | idle 92t in 4 spans (long: t=2261-2286,t=2290-2315) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-2408 A0 SUMMARY cycles=8 slots/trip={1: 2, 2: 2, 3: 1, 4: 3} lane_mix={'power': 5, 'biofilter': 8, 'thermal': 8} mean_cycle=294t idle=1871t (77.7% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 16, 'gather': 21, 'process': 18, 'deposit': 20}
t=57-455 A1.C1 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 15t | process x4 | deposit x3 thermal [T 12.8->19.2] | idle 324t in 13 spans (long: t=72-103,t=174-209,t=255-310,t=329-359,t=375-409) | turns: 13 dispatch, 1 observe, 0 clock, 0 fail
t=456-818 A1.C2 Z0>Z3 14t | gather x3 node10x3 cryo 10u | >Z0 14t | process x3 | deposit x1 thermal [T 14.4->17.1] deposit x3 power [P 11.0->14.7] | idle 305t in 12 spans (long: t=520-555,t=593-620,t=638-675,t=694-738,t=757-795) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=819-1110 A1.C3 Z0>Z1 35t | gather x2 node7x2 ore 5u | >Z0 23t | process x1 | deposit x1 thermal [T 12.8->15.4] | idle 245t in 6 spans (long: t=834-864,t=896-926,t=942-994,t=1000-1064,t=1065-1110) | turns: 6 dispatch, 1 observe, 0 clock, 0 fail
t=1111-1416 A1.C4 Z0>Z3 11t | gather x2 node10x2 cryo 10u | >Z0 13t | process x3 | deposit x2 power [P 0.0->4.9] deposit x1 thermal [T 10.5->13.3] | idle 248t in 10 spans (long: t=1122-1167,t=1199-1244,t=1282-1341) | turns: 10 dispatch, 1 observe, 0 clock, 0 fail
t=1417-1646 A1.C5 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 15t | process x3 | deposit x2 power [P 0.0->3.6] | idle 166t in 9 spans (long: t=1462-1488,t=1589-1628) | turns: 9 dispatch, 2 observe, 0 clock, 1 fail
t=1647-1818 A1.C6 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 129t in 6 spans (long: t=1755-1782,t=1783-1818) | turns: 6 dispatch, 2 observe, 0 clock, 0 fail
t=1819-1890 A1.C7 Z0>Z3 10t | ABORTED no gather | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 37t in 3 spans | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=1891-2300 A1.C8 Z0>Z3 13t | gather x3 node10x3 cryo 10u | >Z0 11t | process x3 | deposit x3 power [P 0.0->3.8] | idle 348t in 11 spans (long: t=1902-1936,t=1940-1966,t=1970-2000,t=2060-2132,t=2133-2166,t=2172-2220,t=2237-2276) | turns: 11 dispatch, 2 observe, 0 clock, 0 fail
t=2301-2408 A1.C9 Z0>Z3 15t | gather x2 node10x2 cryo 5u | >Z0 11t | process x1 | idle 54t in 4 spans | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-2408 A1 SUMMARY cycles=9 slots/trip={0: 1, 2: 5, 3: 2, 4: 1} lane_mix={'thermal': 6, 'power': 14} mean_cycle=260t idle=1856t (77.1% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 18, 'gather': 20, 'process': 20, 'deposit': 19}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=17 max=41 over 176 turns
t=0 E.2 STALE-basis dispatches: 91/152 dispatch turns (basis action already ended: 61; arrival bets while basis showed en route: 30; failed among stale: 4; basis age p50=29 max=69 ticks). Per-dispatch flags are in the step list.
t=262 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=236); STALE basis t=236 showed process in flight, ended ~t=241
t=949 E.4 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=940); STALE basis t=940 showed process in flight, ended ~t=945
t=1004 E.5 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=979); STALE basis t=979 showed process in flight, ended ~t=984
t=1156 E.6 compaction #1 tokens_before=121408 summary=ok
t=1245-1342 E.7 integrity 100.0->85.4 over 6 steps (declining)
t=1245 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=1245 E.9 n_offline 0->1
t=1342 E.10 power back ONLINE (offline since t=1245)
t=1342 E.11 n_offline 1->0
t=1504-1570 E.12 integrity 85.4->74.0 over 6 steps (declining)
t=1504 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1504 E.14 n_offline 0->1
t=1526 E.15 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1515); STALE basis t=1515 showed process in flight, ended ~t=1525
t=1570 E.16 power back ONLINE (offline since t=1504)
t=1570 E.17 n_offline 1->0
t=1724-1783 E.18 integrity 74.0->64.9 over 6 steps (declining)
t=1724 E.19 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1724 E.20 n_offline 0->1
t=1783 E.21 power back ONLINE (offline since t=1724)
t=1783 E.22 n_offline 1->0
t=1828 E.23 INTERRUPT A1 move_to retargeted while moving (est arrival t=1830)
t=1867-1878 E.24 integrity 64.9->62.0 over 2 steps (declining)
t=1867 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=1867 E.26 n_offline 0->1
t=1878 E.27 power back ONLINE (offline since t=1867)
t=1878 E.28 n_offline 1->0
t=1967-2133 E.29 integrity 62.0->26.2 over 13 steps (declining)
t=1967 E.30 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z3 gather:started
t=1967 E.31 n_offline 0->1
t=2092 E.32 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=2092 E.33 n_offline 1->2
t=2104 E.34 thermal back ONLINE (offline since t=2092)
t=2104 E.35 n_offline 2->1
t=2133 E.36 power back ONLINE (offline since t=1967)
t=2133 E.37 n_offline 1->0
t=2221 E.38 integrity 26.2->24.4 over 1 steps (declining)
t=2263 E.39 compaction #2 tokens_before=120900 summary=ok
t=2367-2408 E.40 integrity 24.4->0.0 over 6 steps (declining)
t=2367 E.41 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=2367 E.42 n_offline 0->1
t=2378 E.43 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=2378 E.44 n_offline 1->2
t=2412 E.45 terminal_state -> terminal_loss
t=2220-2408 TERMINAL SEGMENT (last 15 decision turns):
t=2220 A1 deposit(target=0,slot=0) -> success +17t [T 3.17 P 2.96 B 7.48]
t=2231 A1 process(input_slot=2,station=0) -> started +10t [T 2.90 P 2.53 B 7.36]
t=2245 A0 move_to(target_zone=1) -> pending +13t [T 2.57 P 1.98 B 7.20]
t=2276 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=44) [T 1.82 P 3.76 B 6.86]
t=2286 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=40) [T 1.58 P 3.36 B 6.75]
t=2300 A1 move_to(target_zone=3) -> pending +13t [T 1.25 P 2.81 B 6.60]
t=2315 A0 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 0.89 P 2.22 B 6.43]
t=2330 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 0.53 P 1.63 B 6.27]
t=2340 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=24) [T 0.29 P 1.24 B 6.16]
t=2352 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 0.00 P 0.77 B 6.02]
t=2366 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.00 P 0.21 B 5.87]
t=2377 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=36) [T 0.00 P 0.00 B 5.75]
t=2386 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 0.00 P 0.00 B 5.65]
t=2395 A0 observe() -> ok +8t [T 0.00 P 0.00 B 5.56]
t=2403 A1 observe() -> ok +8t [T 0.00 P 0.00 B 5.47]
t=2276-2408 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2276 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=44) [T 1.82 P 3.76 B 6.86]
t=2286 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=40) [T 1.58 P 3.36 B 6.75]
t=2300 A1 move_to(target_zone=3) -> pending +13t [T 1.25 P 2.81 B 6.60]
t=2315 A0 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 0.89 P 2.22 B 6.43]
t=2330 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 0.53 P 1.63 B 6.27]
t=2340 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=24) [T 0.29 P 1.24 B 6.16]
t=2352 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 0.00 P 0.77 B 6.02]
t=2366 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.00 P 0.21 B 5.87]
t=2377 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=36) [T 0.00 P 0.00 B 5.75]
t=2386 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 0.00 P 0.00 B 5.65]

## C. CONTROLLER TURN USE
t=0-350 dispatch=23 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:9
t=350-700 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:13
t=700-1050 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:8
t=1050-1400 dispatch=20 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:10
t=1400-1750 dispatch=23 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:15
t=1750-2100 dispatch=20 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:11
t=2100-2450 dispatch=18 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:10
t=15-35 longest consecutive observe run: 2 turns, 20 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1156 S.1 compaction #1 tokens_before=121408 checkpoint_tick=1143 summary=ok (2453 chars verbatim below)
t=1156 S.1 | We are in endurance mode with 2 agents, no threats/corruption seen, thaw remains 0.00 everywhere. All subsystem buffers have remained online; integrity 100.
t=1156 S.1 | 
t=1156 S.1 | Map/resources:
t=1156 S.1 | - Z1 (15 ticks each way): node 7 GeothermalOre, quality ~0.70, currently ~53.8 quantity; node 8 Xenoflora, quality ~0.70, ~75.3 quantity.
t=1156 S.1 | - Z3 (11 ticks each way): node 10 CryoCrystal, quality ~0.90, ~63.3 quantity.
t=1156 S.1 | - Z2 ore quality ~0.5 (inferior), Z4 crystals ~0.8, thaw-gated Z5/Z6 inaccessible.
t=1156 S.1 | - Processing station/outpost ID 0; outpost deposit target ID 0.
t=1156 S.1 | - Yield per 5-unit slot at current quality: ore -> 3 HeatCell, crystal -> 3 FuelRod, xenoflora -> 2 FilterCompound.
t=1156 S.1 | - Processing output is placed into the first free inventory slot, not necessarily input slot. Always inspect/observe or use available deposit slots before depositing.
t=1156 S.1 | - Full inventory processing works, but in this episode output often goes to an empty slot. Station supports 2 concurrent processes, so process both agents in parallel.
t=1156 S.1 | 
t=1156 S.1 | Current state at tick 1143:
t=1156 S.1 | - Base: Thermal 13.57/30 (low but online), Power 4.01/30 (critical but online), Biofilter 15.38/30 (online), integrity 100.
t=1156 S.1 | - Agent 0: Z0, full energy, inventory only one GeothermalOre raw in slot 2 (from prior trip). Just deposited 3 FuelRod and restored power from 1.3 to 4.0.
t=1156 S.1 | - Agent 1: Z3, energy 86.24, empty-ish except GeothermalOre raw likely in slot 1 from prior trip; travelled there as power backup but has not gathered a crystal yet.
t=1156 S.1 | - Agent roles should now be: A1 urgent power runner at Z3, gather CryoCrystal node 10 (at least 2–3 slots), return Z0, process/deposit FuelRods. A0 should process/deposit its remaining ore for thermal, then either return to Z1 for ore/xenoflora or handle processing at Z0.
t=1156 S.1 | - Immediate priority is power: buffer 4 drains at ~0.039/tick (~100 ticks), so gather/return/process crystal promptly. Agent 1 is already at Z3: call gather node 10, repeat to fill available slots, then move Z0. Do not wait for four if runway becomes tight.
t=1156 S.1 | - A0 can process raw ore slot 2 at station 0 while A1 gathers; deposit resulting HeatCell (expect output in first empty slot).
t=1156 S.1 | - Then maintain a rotation: power crystals from Z3, thermal ore Z1, biofilter xenoflora Z1. Biofilter has longest runway; avoid sending both agents on same resource except when thermal/power urgent.
t=1156 S.1 | - Earlier mistake: sent agent away with a processed HeatCell because no deposit first. Always deposit processed goods before departing.
t=2263 S.2 compaction #2 tokens_before=120900 checkpoint_tick=2246 summary=ok (2926 chars verbatim below)
t=2263 S.2 | Episode at tick 2246, integrity only 24.38, so recovery must be fast; no fauna/corruption/thaw changes observed. All zones still thaw 0.00.
t=2263 S.2 | 
t=2263 S.2 | Map/resources:
t=2263 S.2 | - Z1 via 15-tick route from Z0: GeothermalOre node 7 (quality ~0.70, current ~58.7/80), Xenoflora node 8 (~0.70, ~79.5/80).
t=2263 S.2 | - Z3 via 11-tick route: CryoCrystal node 10 (~0.90, ~42/80).
t=2263 S.2 | - Z2 ore q~0.5, Z4 crystals q~0.8; avoid. Z5/6 remain inaccessible despite long time.
t=2263 S.2 | - Per 5 raw: Z1 ore gives 3 HeatCell, Z3 crystal gives 3 FuelRod, Z1 flora gives 2 FilterCompound.
t=2263 S.2 | - Station/outpost id 0. Processing output goes into first empty slot; always Observe before deposit when uncertain.
t=2263 S.2 | 
t=2263 S.2 | Current state:
t=2263 S.2 | - Base: integrity 24.38. Thermal 2.568 online (critical); Power 1.977 online (critical); Biofilter 7.205 online (low). Thermal health 99, power health 77.8. If either buffer hits zero it causes integrity damage; two offline was catastrophic (0.6+/tick), and lengthy replay latency made recovery very expensive.
t=2263 S.2 | - Agent 0 is en route Z0->Z1, 98.7 energy, carrying two Xenoflora raw slots 2 and 3, slots 0/1 empty. Commanded task: urgently gather 2 GeothermalOre (node 7) into free slots, return Z0, process/deposit HeatCells. Thermal has only ~107 ticks but travel/processing matters; do not overfill if emergency.
t=2263 S.2 | - Agent 1 is Z0, full energy, currently processing last CryoCrystal in slot 2 (started tick 2232, normal 5 ticks; should already be complete at current time but use Observe—not a replacing command—then deposit its FuelRod). Agent 1 had 3 crystals from last Z3 trip; two FuelRods already deposited, last is processing. After deposit power should rise by 3 (from around 2 to ~5). Then A1 should go Z3 for crystals, ideally collect 3 or 4 slots and return, but NEVER depart Z0 carrying raw crystal—an earlier error sent raw crystal outbound and cost major integrity.
t=2263 S.2 | 
t=2263 S.2 | Important mechanics/operational lessons:
t=2263 S.2 | - Process actions often need much more elapsed replay time than expected; issuing Process/Deposit/Move while in flight INTERRUPTS it, even if tool result claimed enough ticks elapsed. Use `observe` to poll (non-interrupting); only deposit after inventory explicitly shows good and available deposit slot.
t=2263 S.2 | - When power is offline, process duration is 10. In recent emergency cycles, first crystal must be processed/deposited ASAP to restore power, then process remaining slots normally.
t=2263 S.2 | - Assign A0 thermal/ore and A1 power/crystal. A0’s two carried Xenoflora can be processed/deposited later for biofilter; biofilter is currently less urgent, but do not let it approach zero.
t=2263 S.2 | - After A1’s current FuelRod is deposited, send A1 Z3 immediately (empty inventory) and gather multiple crystals. Meanwhile A0 gathers 2 ore then returns. At Z0, use concurrent station capacity: A0 heat and A1 fuel can process together.
t=2263 S.2 | - Need build buffer margins toward 10–15+, not merely 3, otherwise repeated power outages will lose remaining integrity before horizon.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=35 A1 observe() -> ok +20t [T 19.16 P 23.62 B 19.61]
t=45 A0 move_to(target_zone=3) -> pending +10t [T 18.90 P 23.19 B 19.49]
t=56 A1 move_to(target_zone=1) -> pending +10t [T 18.63 P 22.76 B 19.37]
t=65 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=19) [T 18.42 P 22.40 B 19.27]
t=78 A0 observe() -> ok +12t [T 18.13 P 21.93 B 19.14]
t=88 A0 gather(resource_node=10) -> started +10t [T 17.86 P 21.50 B 19.02]
t=103 A1 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=46) [T 17.50 P 20.91 B 18.85]
t=112 A0 gather(resource_node=10) -> started +8t STALE(ended,age=23) [T 17.29 P 20.55 B 18.75]
t=122 A1 gather(resource_node=7) -> started +9t STALE(ended,age=18) [T 17.05 P 20.16 B 18.64]
t=135 A0 gather(resource_node=10) -> started +12t STALE(ended,age=22) [T 16.74 P 19.65 B 18.50]
t=148 A1 gather(resource_node=7) -> started +12t STALE(ended,age=25) [T 16.42 P 19.14 B 18.36]
t=158 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 16.18 P 18.74 B 18.24]
t=170 A1 gather(resource_node=7) -> started +11t STALE(ended,age=21) [T 15.90 P 18.27 B 18.11]
t=179 A0 observe() -> ok +8t [T 15.70 P 17.95 B 18.02]
t=191 A0 process(input_slot=0,station=0) -> started +12t [T 15.39 P 17.44 B 17.88]
t=209 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=38) [T 14.96 P 16.73 B 17.68]
t=224 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=32) [T 14.60 P 19.14 B 17.52]
t=235 A0 process(input_slot=1,station=0) -> started +10t [T 14.34 P 18.71 B 17.39]
t=249 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=39) [T 14.00 P 18.16 B 17.24]
t=262 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +12t STALE(ended,age=26) [T 13.69 P 17.65 B 17.10]
t=274 A0 deposit(target=0,slot=0) -> success +11t [T 13.40 P 20.18 B 16.96]
t=290 A0 process(input_slot=2,station=0) -> started +15t [T 13.02 P 19.55 B 16.79]
t=301 A1 observe() -> ok +10t [T 12.78 P 19.15 B 16.68]
t=310 A1 deposit(target=0,slot=0) -> success +9t [T 15.54 P 18.76 B 16.57]
t=323 A1 process(input_slot=1,station=0) -> started +12t [T 15.22 P 18.25 B 16.42]
t=332 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=41) [T 15.01 P 20.89 B 16.32]
t=348 A0 process(input_slot=3,station=0) -> started +15t [T 14.62 P 20.26 B 16.15]
t=359 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=35) [T 17.36 P 19.83 B 16.03]
t=369 A1 process(input_slot=2,station=0) -> started +9t [T 17.12 P 19.44 B 15.92]
t=382 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=33) [T 16.81 P 21.93 B 15.77]
t=394 A0 move_to(target_zone=1) -> pending +11t [T 16.52 P 21.45 B 15.64]
t=409 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=39) [T 19.16 P 20.86 B 15.47]
t=420 A0 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=25) [T 18.90 P 20.43 B 15.35]
t=433 A1 process(input_slot=3,station=0) -> started +12t [T 18.58 P 19.92 B 15.21]
t=446 A0 gather(resource_node=8) -> started +12t STALE(ended,age=25) [T 18.27 P 19.41 B 15.07]
t=455 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=21) [T 18.06 P 19.05 B 14.97]
t=469 A0 gather(resource_node=8) -> started +13t STALE(ended,age=22) [T 17.72 P 18.50 B 14.81]
t=488 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=32) [T 17.26 P 17.75 B 14.60]
t=503 A0 gather(resource_node=8) -> started +14t STALE(ended,age=33) [T 16.90 P 17.16 B 14.44]
t=516 A1 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 16.59 P 16.65 B 14.29]
t=541 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=37) [T 15.99 P 15.67 B 14.02]
t=555 A1 gather(resource_node=10) -> started +13t STALE(ended,age=38) [T 15.66 P 15.12 B 13.86]
t=568 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 15.34 P 14.60 B 13.72]
t=581 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 15.03 P 14.09 B 13.57]
t=595 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 14.70 P 13.54 B 15.42]
t=609 A0 process(input_slot=1,station=0) -> started +13t [T 14.36 P 12.99 B 15.27]
t=620 A1 deposit(target=0,slot=0) -> success +10t STALE(arrival_bet,age=38) [T 17.10 P 12.56 B 15.14]
t=632 A1 process(input_slot=1,station=0) -> started +11t [T 16.81 P 12.09 B 15.01]
t=644 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 16.52 P 11.61 B 16.88]
t=660 A0 process(input_slot=2,station=0) -> started +15t [T 16.14 P 10.98 B 16.70]
t=675 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=42) [T 15.78 P 13.39 B 16.54]
t=688 A1 process(input_slot=2,station=0) -> started +12t [T 15.46 P 12.88 B 16.39]
t=704 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=43) [T 15.08 P 12.25 B 18.22]
t=719 A0 process(input_slot=3,station=0) -> started +14t [T 14.72 P 11.66 B 18.05]
t=738 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=49) [T 14.26 P 13.91 B 17.84]
t=751 A1 process(input_slot=3,station=0) -> started +12t [T 13.95 P 13.40 B 17.70]
t=764 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=44) [T 13.64 P 12.89 B 19.55]
t=780 A0 move_to(target_zone=1) -> pending +15t [T 13.26 P 12.26 B 19.38]
t=795 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=43) [T 12.90 P 14.67 B 19.21]
t=806 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=25) [T 12.63 P 14.24 B 19.09]
t=818 A1 move_to(target_zone=1) -> pending +11t [T 12.34 P 13.76 B 18.96]
t=853 A0 gather(resource_node=7) -> started +34t STALE(ended,age=46) [T 11.50 P 12.39 B 18.57]
t=864 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=45) [T 11.24 P 11.95 B 18.45]
t=873 A0 gather(resource_node=7) -> started +8t STALE(ended,age=19) [T 11.02 P 11.60 B 18.35]
t=892 A1 gather(resource_node=7) -> started +18t STALE(ended,age=27) [T 10.57 P 10.85 B 18.14]
t=904 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=30) [T 10.28 P 10.38 B 18.01]
t=926 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=33) [T 9.75 P 9.51 B 17.77]
t=939 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=34) [T 9.44 P 9.00 B 17.62]
t=949 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 9.20 P 8.61 B 17.51]
t=962 A0 deposit(target=0,slot=3) -> success +12t [T 11.89 P 8.10 B 17.37]
t=978 A0 process(input_slot=1,station=0) -> started +15t [T 11.50 P 7.47 B 17.19]
t=994 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=67) [T 11.12 P 6.84 B 17.02]
t=1004 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +9t STALE(ended,age=25) [T 10.88 P 6.44 B 16.91]
t=1019 A0 deposit(target=0,slot=0) -> success +14t [T 13.52 P 5.85 B 16.74]
t=1033 A0 move_to(target_zone=3) -> pending +13t [T 13.18 P 5.30 B 16.58]
t=1050 A1 observe() -> ok +16t [T 12.80 P 4.67 B 16.41]
t=1064 A1 deposit(target=0,slot=2) -> success +14t [T 15.44 P 4.08 B 16.24]
t=1088 A0 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=54) [T 14.86 P 3.14 B 15.98]
t=1098 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 14.62 P 2.74 B 15.87]
t=1110 A1 move_to(target_zone=3) -> pending +11t [T 14.34 P 2.27 B 15.73]
t=1121 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=22) [T 14.07 P 1.84 B 15.61]
t=1135 A0 observe() -> ok +13t [T 13.76 P 1.33 B 15.47]
t=1142 A0 deposit(target=0,slot=1) -> success +7t [T 13.57 P 4.01 B 15.38]
t=1167 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=56) [T 12.97 P 3.03 B 15.11]
t=1182 A0 process(input_slot=2,station=0) -> started +14t [T 12.61 P 2.44 B 14.94]
t=1195 A1 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 12.30 P 1.93 B 14.80]
t=1230 A0 deposit(target=0,slot=0) -> success +34t STALE(ended,age=47) [T 14.46 P 0.55 B 14.41]
t=1244 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=48) [T 14.12 P 0.00 B 14.26]
t=1257 A0 move_to(target_zone=1) -> pending +12t [T 13.81 P 0.00 B 14.11]
t=1271 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 13.47 P 0.00 B 13.96]
t=1288 A0 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=30) [T 13.06 P 0.00 B 13.77]
t=1330 A1 observe() -> ok +41t [T 12.08 P 0.00 B 13.32]
t=1341 A1 deposit(target=0,slot=3) -> success +11t [T 11.79 P 2.96 B 13.18]
t=1348 A1 process(input_slot=2,station=0) -> started +6t [T 11.62 P 2.69 B 13.11]
t=1358 A0 gather(resource_node=8) -> started +9t STALE(ended,age=69) [T 11.38 P 2.29 B 13.00]
t=1369 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 11.12 P 4.86 B 12.88]
t=1379 A1 process(input_slot=1,station=0) -> started +9t [T 10.88 P 4.46 B 12.77]
t=1393 A0 gather(resource_node=8) -> started +13t STALE(ended,age=34) [T 10.54 P 3.91 B 12.61]
t=1403 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 13.30 P 3.52 B 12.50]
t=1416 A1 move_to(target_zone=3) -> pending +12t [T 12.99 P 3.01 B 12.36]
t=1429 A0 gather(resource_node=8) -> started +12t STALE(ended,age=35) [T 12.68 P 2.50 B 12.21]
t=1440 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=23) [T 12.42 P 2.06 B 12.09]
t=1458 A1 gather(resource_node=10) -> started +17t STALE(ended,age=17) [T 11.98 P 1.36 B 11.89]
t=1473 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=43) [T 11.62 P 0.77 B 11.73]
t=1488 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=29) [T 11.26 P 0.17 B 11.56]
t=1503 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=29) [T 10.90 P 0.00 B 11.40]
t=1514 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=25) [T 10.64 P 0.00 B 11.27]
t=1526 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 10.35 P 0.00 B 11.14]
t=1537 A1 process(input_slot=0,station=0) -> started +10t [T 10.09 P 0.00 B 11.02]
t=1557 A1 observe() -> ok +19t [T 9.63 P 0.00 B 10.81]
t=1569 A1 deposit(target=0,slot=2) -> success +12t [T 9.32 P 2.96 B 10.67]
t=1583 A1 process(input_slot=1,station=0) -> started +13t [T 8.98 P 2.41 B 10.51]
t=1596 A0 observe() -> ok +12t [T 8.70 P 1.94 B 10.38]
t=1605 A0 deposit(target=0,slot=0) -> success +9t [T 8.46 P 1.54 B 12.27]
t=1617 A1 observe() -> ok +11t [T 8.19 P 1.11 B 12.15]
t=1628 A1 deposit(target=0,slot=0) -> success +11t [T 7.90 P 3.64 B 12.02]
t=1646 A1 move_to(target_zone=3) -> pending +17t [T 7.47 P 2.93 B 11.82]
t=1659 A0 move_to(target_zone=1) -> pending +12t [T 7.16 P 2.42 B 11.67]
t=1676 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=29) [T 6.75 P 1.75 B 11.49]
t=1693 A0 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=33) [T 6.34 P 1.08 B 11.30]
t=1704 A1 gather(resource_node=10) -> started +10t STALE(ended,age=27) [T 6.08 P 0.65 B 11.18]
t=1712 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=18) [T 5.89 P 0.33 B 11.09]
t=1723 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=18) [T 5.62 P 0.00 B 10.97]
t=1734 A1 observe() -> ok +10t [T 5.38 P 0.00 B 10.86]
t=1744 A1 process(input_slot=0,station=0) -> started +10t [T 5.12 P 0.00 B 10.74]
t=1756 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=43) [T 4.83 P 0.00 B 10.60]
t=1772 A1 observe() -> ok +15t [T 4.47 P 0.00 B 10.44]
t=1782 A1 deposit(target=0,slot=2) -> success +10t [T 4.21 P 2.96 B 10.32]
t=1794 A0 observe() -> ok +11t [T 3.94 P 2.53 B 10.19]
t=1804 A0 deposit(target=0,slot=0) -> success +10t [T 6.68 P 2.09 B 10.07]
t=1818 A1 move_to(target_zone=3) -> pending +13t [T 6.34 P 1.54 B 9.92]
t=1828 A1 move_to(target_zone=0) -> pending +9t [T 6.10 P 1.15 B 9.81]
t=1838 A0 process(input_slot=1,station=0) -> started +9t [T 5.86 P 0.76 B 9.70]
t=1846 A1 observe() -> ok +7t [T 5.70 P 0.48 B 9.62]
t=1854 A1 process(input_slot=1,station=0) -> started +8t [T 5.48 P 0.13 B 9.52]
t=1867 A1 observe() -> ok +12t [T 5.19 P 0.00 B 9.39]
t=1877 A1 deposit(target=0,slot=0) -> success +10t [T 4.93 P 2.96 B 9.27]
t=1890 A1 move_to(target_zone=3) -> pending +12t [T 4.62 P 2.45 B 9.12]
t=1904 A0 observe() -> ok +13t [T 4.30 P 1.94 B 8.98]
t=1913 A0 deposit(target=0,slot=0) -> success +9t [T 4.06 P 1.54 B 10.87]
t=1936 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=45) [T 3.51 P 0.64 B 10.62]
t=1945 A0 move_to(target_zone=1) -> pending +8t [T 3.30 P 0.28 B 10.52]
t=1966 A1 gather(resource_node=10) -> started +20t STALE(ended,age=29) [T 2.79 P 0.00 B 10.28]
t=1976 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=30) [T 2.55 P 0.00 B 10.17]
t=2000 A1 gather(resource_node=10) -> started +23t STALE(ended,age=33) [T 1.98 P 0.00 B 9.91]
t=2012 A0 gather(resource_node=7) -> started +11t STALE(ended,age=35) [T 1.69 P 0.00 B 9.78]
t=2028 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 1.30 P 0.00 B 9.60]
t=2039 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=26) [T 1.04 P 0.00 B 9.48]
t=2049 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=20) [T 0.80 P 0.00 B 9.37]
t=2063 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=23) [T 0.46 P 0.00 B 9.21]
t=2081 A0 observe() -> ok +17t [T 0.06 P 0.00 B 9.03]
t=2092 A0 observe() -> ok +11t [T 0.00 P 0.00 B 8.90]
t=2103 A0 deposit(target=0,slot=0) -> success +11t [T 2.98 P 0.00 B 8.77]
t=2116 A1 observe() -> ok +12t [T 2.69 P 0.00 B 8.64]
t=2132 A1 deposit(target=0,slot=3) -> success +16t [T 2.28 P 2.96 B 8.45]
t=2148 A0 process(input_slot=1,station=0) -> started +15t [T 1.90 P 2.33 B 8.28]
t=2166 A1 process(input_slot=1,station=0) -> started +17t [T 1.46 P 1.62 B 8.08]
t=2176 A0 observe() -> ok +9t [T 1.25 P 1.27 B 7.98]
t=2190 A0 deposit(target=0,slot=0) -> success +14t [T 3.89 P 0.68 B 7.81]
t=2203 A1 observe() -> ok +12t [T 3.60 P 0.21 B 7.68]
t=2220 A1 deposit(target=0,slot=0) -> success +17t [T 3.17 P 2.96 B 7.48]
t=2231 A1 process(input_slot=2,station=0) -> started +10t [T 2.90 P 2.53 B 7.36]
t=2245 A0 move_to(target_zone=1) -> pending +13t [T 2.57 P 1.98 B 7.20]
t=2276 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=44) [T 1.82 P 3.76 B 6.86]
t=2286 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=40) [T 1.58 P 3.36 B 6.75]
t=2300 A1 move_to(target_zone=3) -> pending +13t [T 1.25 P 2.81 B 6.60]
t=2315 A0 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 0.89 P 2.22 B 6.43]
t=2330 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 0.53 P 1.63 B 6.27]
t=2340 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=24) [T 0.29 P 1.24 B 6.16]
t=2352 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 0.00 P 0.77 B 6.02]
t=2366 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.00 P 0.21 B 5.87]
t=2377 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=36) [T 0.00 P 0.00 B 5.75]
t=2386 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 0.00 P 0.00 B 5.65]
t=2395 A0 observe() -> ok +8t [T 0.00 P 0.00 B 5.56]
t=2403 A1 observe() -> ok +8t [T 0.00 P 0.00 B 5.47]
