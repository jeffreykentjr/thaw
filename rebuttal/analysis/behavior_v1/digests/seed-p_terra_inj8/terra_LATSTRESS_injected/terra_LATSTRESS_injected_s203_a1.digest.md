## H. HEADER
t=0-2712 unit_id=seed-p_terra_inj8/terra_LATSTRESS_injected/s203_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=203
t=0-2712 outcome=loss survival=2712/3500 realized_gap=14.75 cv=0.48 turns: decision=191 dispatch=177 dispatch_all=177 observe=9 clock=0 get_rules=0 no_tool=0 fail=5
t=0-2712 compactions=2 (summary capped 1, unavailable 0) deposits by 2000/4000/8000/final=39/47/47/47 cost_usd=3.373 censored=False infra_excluded=False
t=0-2712 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2712 digest_version=1.1 est_tokens=9125 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=343 10% T=20.8/30 P=14.5/30 B=16.2/30 I=100.0
t=689 20% T=15.5/30 P=9.9/30 B=18.4/30 I=100.0
t=1049 30% T=15.8/30 P=7.7/30 B=14.4/30 I=100.0
t=1393 40% T=10.6/30 P=6.2/30 B=12.6/30 I=100.0
t=1746 50% T=5.1/30 P=4.3/30 B=14.7/30 I=100.0
t=2074 60% T=6.2/30 P=4.4/30 B=11.1/30 I=95.9
t=2439 70% T=0.0/30(OFF) P=0.0/30(OFF) B=11.1/30 I=41.7
t=1526 thermal first < 25% of max (7.38/30)
t=1720 thermal first < 10% of max (2.72/30)
t=754 power first < 25% of max (7.32/30)
t=1821 power first < 10% of max (1.33/30)
t=2334-2467 thermal OFFLINE 133t | at onset: A0 Z0 process, A1 R0>Z1@0.07 move:pending
t=1856-1882 power OFFLINE 26t | at onset: A0 Z0 process, A1 Z0 process:started
t=2274-2287 power OFFLINE 13t | at onset: A0 Z0 process, A1 Z0 process:success
t=2363-2631 power OFFLINE 268t | at onset: A0 Z0 deposit, A1 Z1 gather:started
t=2712 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=1856 integrity first < 100 (99.70)
t=2712 integrity floor 0.00
t=2712 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=33-382 A0.C1 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 36t | process x3 (1 stalls) | deposit x3 thermal [T 14.0->20.8] | idle 280t in 13 spans (long: t=95-125,t=187-217,t=267-297,t=303-328,t=343-382) | turns: 12 dispatch, 0 observe, 0 clock, 1 fail
t=383-727 A0.C2 Z0>Z1 23t | gather x3 node8x3 xeno 15u | >Z0 22t | process x4 | deposit x3 biofilter [B 14.0->19.1] deposit x1 thermal [T 12.8->15.5] | idle 273t in 13 spans (long: t=419-463,t=467-496,t=560-585,t=653-688,t=689-727) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=728-1087 A0.C3 Z0>Z1 26t | gather x4 node7x4 ore 15u | >Z0 23t | process x4 | deposit x4 thermal [T 10.0->18.6] | idle 284t in 14 spans (long: t=811-848,t=1020-1057,t=1058-1087) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1088-1525 A0.C4 Z0>Z1 22t | gather x4 node8x4 xeno 15u | >Z0 41t | process x4 | deposit x4 biofilter [B 10.8->17.3] | idle 362t in 14 spans (long: t=1124-1167,t=1171-1221,t=1225-1270,t=1274-1304,t=1320-1357,t=1415-1442,t=1462-1491) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1526-1985 A0.C5 Z0>Z1 22t | gather x4 node7x4 ore 15u | >Z0 46t | process x4 | deposit x4 thermal [T 2.4->8.6] | idle 384t in 14 spans (long: t=1563-1595,t=1623-1648,t=1689-1719,t=1762-1820,t=1851-1908,t=1909-1940,t=1946-1974) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1986-2376 A0.C6 Z0>Z1 23t | gather x4 node8x4 xeno 15u | >Z0 18t | process x2 | deposit x2 biofilter [B 8.8->12.0] | idle 329t in 10 spans (long: t=2022-2049,t=2053-2114,t=2137-2208,t=2247-2299,t=2324-2353) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=2377-2564 A0.C7 Z0>Z1 14t | gather x1 node7 ore 10u | >Z0 21t | process x1 | deposit x1 thermal [T 2.0->4.7] | idle 140t in 5 spans (long: t=2433-2478,t=2489-2519,t=2520-2564) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2565-2712 A0.C8 Z0>Z1 23t | gather x1 node7 ore 10u | >Z0 16t | process x1 | deposit x1 thermal [T 0.9->3.6] | idle 85t in 4 spans (long: t=2591-2641) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-2712 A0 SUMMARY cycles=8 slots/trip={1: 2, 3: 1, 4: 5} lane_mix={'thermal': 14, 'biofilter': 11} mean_cycle=334t idle=2137t (78.8% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 16, 'gather': 25, 'process': 24, 'deposit': 23}
t=53-526 A1.C1 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 14.5->17.0] | idle 404t in 16 spans (long: t=76-104,t=108-137,t=161-207,t=244-279,t=280-309,t=315-356,t=398-429,t=450-475,t=481-507) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=527-970 A1.C2 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 6.8->12.9] | idle 376t in 14 spans (long: t=538-570,t=574-613,t=617-673,t=726-753,t=804-838,t=916-970) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=971-1289 A1.C3 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 4.4->10.6] | idle 251t in 14 spans (long: t=993-1048,t=1161-1194,t=1214-1243) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1290-1631 A1.C4 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 3.5->9.7] | idle 274t in 14 spans (long: t=1315-1345,t=1376-1402,t=1507-1535) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1632-2008 A1.C5 Z0>Z3 17t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 0.0->7.4] | idle 304t in 14 spans (long: t=1687-1731,t=1735-1769,t=1773-1836,t=1969-1997) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=2009-2333 A1.C6 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 35t | process x2 | deposit x2 power [P 0.5->3.0] | idle 278t in 9 spans (long: t=2037-2073,t=2077-2126,t=2184-2226,t=2232-2286,t=2287-2333) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=2334-2493 A1.C7 Z0>Z1 20t | gather x1 node7 ore | >Z0 27t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 111t in 6 spans (long: t=2467-2493) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=2494-2657 A1.C8 Z0>Z3 13t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 124t in 5 spans (long: t=2505-2547,t=2551-2576,t=2631-2657) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2658-2712 A1.C9 Z0>Z3 22t | gather x1 node10 cryo | idle 32t in 1 spans (long: t=2669-2701) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-2712 A1 SUMMARY cycles=9 slots/trip={1: 3, 2: 1, 4: 5} lane_mix={'power': 24, 'thermal': 1} mean_cycle=295t idle=2154t (79.4% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 17, 'gather': 25, 'process': 24, 'deposit': 28}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=19 max=50 over 191 turns
t=0 E.2 STALE-basis dispatches: 122/182 dispatch turns (basis action already ended: 89; arrival bets while basis showed en route: 33; failed among stale: 4; basis age p50=28 max=74 ticks). Per-dispatch flags are in the step list.
t=217 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [ore5,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=172); STALE basis t=172 showed move in flight, ended ~t=187
t=356 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=310); STALE basis t=310 showed process in flight, ended ~t=315
t=429 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=393); STALE basis t=393 showed process in flight, ended ~t=398
t=1186 E.6 compaction #1 tokens_before=121064 summary=ok
t=1856-1882 E.7 integrity 100.0->95.9 over 3 steps (declining)
t=1856 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1856 E.9 n_offline 0->1
t=1882 E.10 power back ONLINE (offline since t=1856)
t=1882 E.11 n_offline 1->0
t=2073 E.12 request_retries=1 on gather
t=2171 E.13 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2162); STALE basis t=2162 showed process in flight, ended ~t=2167
t=2274-2287 E.14 integrity 95.9->92.3 over 2 steps (declining)
t=2274 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=2274 E.16 n_offline 0->1
t=2287 E.17 power back ONLINE (offline since t=2274)
t=2287 E.18 n_offline 1->0
t=2334-2631 E.19 integrity 92.3->0.9 over 23 steps (declining)
t=2334 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R0>Z1@0.07 move:pending
t=2334 E.21 n_offline 0->1
t=2344 E.22 compaction #2 tokens_before=120667 summary=CAPPED (3024 chars kept)
t=2363 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z1 gather:started
t=2363 E.24 n_offline 1->2
t=2453 E.25 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2439)
t=2467 E.26 thermal back ONLINE (offline since t=2334)
t=2467 E.27 n_offline 2->1
t=2631 E.28 power back ONLINE (offline since t=2363)
t=2631 E.29 n_offline 1->0
t=2712 E.30 integrity 0.9->0.0 over 1 steps (declining)
t=2712 E.31 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=2714 E.32 terminal_state -> terminal_loss
t=2507-2712 TERMINAL SEGMENT (last 15 decision turns):
t=2507 A0 observe() -> ok +13t [T 2.02 P 0.00 B 10.32]
t=2519 A0 deposit(target=0,slot=1) -> success +12t [T 4.70 P 0.00 B 10.18]
t=2547 A1 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=53) [T 4.03 P 0.00 B 9.87]
t=2564 A0 move_to(target_zone=1) -> pending +16t [T 3.62 P 0.00 B 9.68]
t=2576 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=28) [T 3.34 P 0.00 B 9.55]
t=2587 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=22) [T 3.07 P 0.00 B 9.43]
t=2598 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 2.81 P 0.00 B 9.31]
t=2619 A1 observe() -> ok +20t [T 2.33 P 0.00 B 9.09]
t=2630 A1 deposit(target=0,slot=1) -> success +11t [T 2.04 P 2.96 B 8.95]
t=2641 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=53) [T 1.78 P 2.53 B 8.83]
t=2657 A1 move_to(target_zone=3) -> pending +15t [T 1.39 P 1.90 B 8.66]
t=2666 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 1.18 P 1.54 B 8.56]
t=2680 A0 observe() -> ok +13t [T 0.86 P 1.03 B 8.41]
t=2691 A0 deposit(target=0,slot=1) -> success +11t [T 3.58 P 0.56 B 8.28]
t=2701 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 3.34 P 0.17 B 8.17]
t=2564-2712 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2564 A0 move_to(target_zone=1) -> pending +16t [T 3.62 P 0.00 B 9.68]
t=2576 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=28) [T 3.34 P 0.00 B 9.55]
t=2587 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=22) [T 3.07 P 0.00 B 9.43]
t=2598 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 2.81 P 0.00 B 9.31]
t=2630 A1 deposit(target=0,slot=1) -> success +11t [T 2.04 P 2.96 B 8.95]
t=2641 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=53) [T 1.78 P 2.53 B 8.83]
t=2657 A1 move_to(target_zone=3) -> pending +15t [T 1.39 P 1.90 B 8.66]
t=2666 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 1.18 P 1.54 B 8.56]
t=2691 A0 deposit(target=0,slot=1) -> success +11t [T 3.58 P 0.56 B 8.28]
t=2701 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 3.34 P 0.17 B 8.17]

## C. CONTROLLER TURN USE
t=0-350 dispatch=22 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:9
t=350-700 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:9
t=700-1050 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1050-1400 dispatch=25 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:15
t=1400-1750 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=1750-2100 dispatch=22 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:13
t=2100-2450 dispatch=20 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:9
t=2450-2800 dispatch=16 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:8
t=9-18 longest consecutive observe run: 2 turns, 9 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1186 S.1 compaction #1 tokens_before=121064 checkpoint_tick=1168 summary=ok (2868 chars verbatim below)
t=1186 S.1 | We are in endurance mode, tick ~1168/3500. All three subsystems remain online; integrity 100. Current buffers: Thermal ~15.97, Power ~6.03 (the urgent lane), Biofilter ~13.11. Drains base: thermal .024, power .03936, bio .01104 (rise later). No corruption, fauna, leviathans, or thaw changes yet; all zones currently thaw 0.
t=1186 S.1 | 
t=1186 S.1 | Map/resource plan:
t=1186 S.1 | - Z1 is the primary combined thermal/bio lane, 15 ticks one-way on R0. Node 7 GeothermalOre quality .7, currently ~59.8 remaining; Node 8 Xenoflora quality .7, currently ~75.95. Both always accessible. Outputs from 5 raw: ore=>3 HeatCell, xen=>2 FilterCompound.
t=1186 S.1 | - Z3 is primary power lane, 11 ticks one-way on R3. Node10 CryoCrystal quality .9, currently ~43.7; 5 raw=>3 FuelRod. It has been significantly harvested but enough remains. Z4 crystal is larger and accessible but farther through Z3; use only if Z3 weak.
t=1186 S.1 | - Z2 ore is low quality .5, avoid. Thaw-gated Z5/Z6 unavailable currently. No need to observe unknown nodes except threats/thaw.
t=1186 S.1 | 
t=1186 S.1 | Agent 0 current:
t=1186 S.1 | - In Z1, carrying slot0 XenofloraSample 5 q.7. A second xen gather has just been dispatched at tick1168 and is in progress (3 ticks). Energy ~80.
t=1186 S.1 | - Role: bio/thermal lane. Fill all 4 slots preferably xen right now (bio at 13, can carry 4=>8 FilterCompounds), return Z0, process/deposit. Avoid interrupting gather except urgency.
t=1186 S.1 | - Note process output behavior: when a spare empty slot exists, output often lands in slot0 rather than replacing input, so inspect/choose depositable slot carefully. If full, output replaces input slot.
t=1186 S.1 | - Agent0 can process while agent1 does too; processing station has two slots.
t=1186 S.1 | 
t=1186 S.1 | Agent 1 current:
t=1186 S.1 | - At Z0, likely processing CryoCrystal slot1 from a full 4-slot load (last dispatched tick1156; should be completed by now). Inventory before process: slot1-3 CryoCrystal 5 q.9, slot0 empty. It needs immediate deposit of FuelRod output (usually slot0), then process slot2, deposit, process slot3, deposit. Power is priority; each deposit adds 3.
t=1186 S.1 | - After completing this load, send it back Z3 for another full 4 crystal load. Return/process/deposit promptly as power is shortest runway.
t=1186 S.1 | 
t=1186 S.1 | Recent operational lessons:
t=1186 S.1 | - Correct processing station ID is 0, not 1.
t=1186 S.1 | - Actions can interrupt in-flight process/gather/movement, so do not issue a different action until completion except deposit ready output; Observes do not interrupt.
t=1186 S.1 | - Deposits are instant but tool latency advances many ticks, so prioritize FuelRod processing/deposition when power below ~7.
t=1186 S.1 | - So far repeated loops keep base healthy: agent1 crystal shuttle, agent0 alternating ore/xen shuttle. Current buffers are safe except power is low, but agent1 has 3 raw crystal still at base and can rapidly restore it.
t=1186 S.1 | - Thermal is currently adequate ~16 and bio ~13; after agent0 xen load, process and deposit bio. Later agent0 should acquire ore if thermal trends below ~12.
t=2344 S.2 compaction #2 tokens_before=120667 checkpoint_tick=2334 summary=capped (3024 chars verbatim below)
t=2344 S.2 | Tick ~2334/3500. Integrity 92.20. Thermal has just gone offline (buffer 0, health ~99.95), causing 0.15/tick integrity drain plus cold effects; this is now the immediate emergency. Power remains online but low (~1.11), biofilter ~10.23. All zones thaw=0; no fauna/corruption/leviathans. We lost about 4 integrity in recent power and thermal outages due to slow command latency.
t=2344 S.2 | 
t=2344 S.2 | Agent 0:
t=2344 S.2 | - At Z0 with 3 raw XenofloraSample slots remaining (slots 1,2,3), and a Xen process was dispatched at tick2319. It should be completed; its output likely lands in slot0 (or a spare possibly different) and needs depositing/then process remaining raw xen until inventory clear.
t=2344 S.2 | - Important: full xen load was a mistake when thermal was low. Agent0 must urgently clear/finish its existing xen, then move Z1, gather GeothermalOre (node7), return, process and deposit HeatCells to restore thermal. It cannot gather ore until slots are freed. Thermal is offline now but health has lots of recovery window.
t=2344 S.2 | - Inventory output placement is inconsistent when spare slots exist: inspect via observe / available deposit slots; do not assume output is slot0 (recent FuelRod appeared in slot2). When full, output replaces input slot.
t=2344 S.2 | - Energy full at base, though thermal offline means future base regen is 25%.
t=2344 S.2 | 
t=2344 S.2 | Agent 1:
t=2344 S.2 | - Was sent from Z0 to Z1 at tick2334 and is ON route R0 heading Z1 (15 ticks full route); inventory empty, energy ~98.7.
t=2344 S.2 | - New temporary role: thermal emergency. When reaches Z1, gather node7 GeothermalOre repeatedly (ideally 4 slots), return Z0, process/deposit HeatCells. This must be prioritized above power, since agent0 is trapped finishing xen. A partial 1–2 ore load could be returned early if thermal/integrity becomes too dangerous; each 5 ore q.7 => 3 HeatCells. Agent1 can bring 12 HeatCells with full load.
t=2344 S.2 | - After thermal is restored, resume power lane. Z3 node10 still has ~18.8 crystals; node11 in Z4 has ~119.6 q.8 crystals and is the fallback / likely preferable longer-term once Z3 depletes. Z3 travel 11 ticks one-way from Z0; Z4 needs extra 10 ticks via Z3. Crystal q.9 => 3 FuelRod per load.
t=2344 S.2 | - Power will likely go offline again during thermal rescue. If agent1 has to return with crystal, process duration becomes 10 ticks, deposit first FuelRod as soon as ready.
t=2344 S.2 | 
t=2344 S.2 | Resources/map:
t=2344 S.2 | - Z1: node7 GeothermalOre always, q~.7, quantity ~60.6 and regen .018; node8 Xenoflora always q~.7, qty ~66.3, regen .0216. Both are 15 ticks from Z0. Outputs: ore 5 => 3 HeatCell; xen 5=>2 FilterCompound.
t=2344 S.2 | - Z3 node10 Cryo q~.9 qty ~18.8, regen .0216, 11 ticks from Z0. Z4 node11 Cryo q~.8 qty~119.6, abundant. Z2 ore q.5 avoid. Z5/Z6 thaw-gated (thaw still 0).
t=2344 S.2 | - Thermal drain .024 base, power .03936, bio .01104; ramp eventually. Power needs closer monitoring because command latency often advances 10–30 ticks.
t=2344 S.2 | 
t=2344 S.2 | Immediate next actions:
t=2344 S.2 | 1. Agent0: observe (noninterrupting) if needed to find completed xen output; deposit it, then process/deposit remaining xen quickly to free slots. Then go Z1 ore.
t=2344 S.2 | 2. Agent1 automatically

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=18 A1 observe() -> ok +9t [T 19.57 P 24.29 B 19.80]
t=32 A0 move_to(target_zone=1) -> pending +14t [T 19.21 P 23.70 B 19.64]
t=52 A1 move_to(target_zone=3) -> pending +19t [T 18.73 P 22.91 B 19.41]
t=63 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=30) [T 18.46 P 22.48 B 19.29]
t=72 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=19) [T 18.25 P 22.13 B 19.19]
t=91 A0 gather(resource_node=7) -> started +18t STALE(ended,age=27) [T 17.79 P 21.38 B 18.98]
t=104 A1 gather(resource_node=10) -> started +12t STALE(ended,age=31) [T 17.48 P 20.87 B 18.84]
t=125 A0 gather(resource_node=7) -> started +20t STALE(ended,age=33) [T 16.98 P 20.04 B 18.61]
t=137 A1 gather(resource_node=10) -> started +11t STALE(ended,age=32) [T 16.69 P 19.57 B 18.48]
t=145 A0 gather(resource_node=7) -> started +7t STALE(ended,age=19) [T 16.50 P 19.25 B 18.39]
t=157 A1 gather(resource_node=10) -> started +11t STALE(ended,age=19) [T 16.21 P 18.78 B 18.26]
t=171 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=25) [T 15.87 P 18.23 B 18.10]
t=207 A1 move_to(target_zone=0) -> pending +35t STALE(ended,age=49) [T 15.01 P 16.81 B 17.70]
t=217 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +9t STALE(arrival_bet,age=45) [T 14.77 P 16.42 B 17.59]
t=228 A0 process(input_slot=0,station=0) -> started +10t [T 14.50 P 15.99 B 17.47]
t=238 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=30) [T 14.26 P 15.59 B 17.36]
t=248 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=19) [T 14.02 P 15.20 B 17.25]
t=266 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=17) [T 16.59 P 14.49 B 17.05]
t=279 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=40) [T 16.28 P 16.98 B 16.91]
t=297 A0 process(input_slot=2,station=0) -> started +17t [T 15.85 P 16.27 B 16.71]
t=309 A1 process(input_slot=1,station=0) -> started +11t [T 15.56 P 15.80 B 16.58]
t=328 A0 deposit(target=0,slot=1) -> success +18t STALE(ended,age=30) [T 18.10 P 15.05 B 16.37]
t=342 A0 deposit(target=0,slot=0) -> success +13t [T 20.77 P 14.50 B 16.21]
t=356 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +13t STALE(ended,age=46) [T 20.43 P 13.95 B 16.06]
t=367 A1 deposit(target=0,slot=0) -> success +10t [T 20.17 P 16.52 B 15.94]
t=382 A0 move_to(target_zone=1) -> pending +14t [T 19.81 P 15.93 B 15.77]
t=392 A1 process(input_slot=2,station=0) -> started +9t [T 19.57 P 15.53 B 15.66]
t=405 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=22) [T 19.26 P 15.02 B 15.52]
t=415 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 19.02 P 14.63 B 15.41]
t=429 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +13t STALE(ended,age=36) [T 18.68 P 14.08 B 15.25]
t=449 A1 deposit(target=0,slot=0) -> success +19t [T 18.20 P 16.29 B 15.03]
t=463 A0 gather(resource_node=8) -> started +13t STALE(ended,age=47) [T 17.86 P 15.74 B 14.88]
t=475 A1 process(input_slot=3,station=0) -> started +11t [T 17.58 P 15.26 B 14.75]
t=496 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=32) [T 17.07 P 14.44 B 14.51]
t=507 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 16.81 P 17.01 B 14.39]
t=518 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 16.54 P 16.57 B 14.27]
t=526 A1 move_to(target_zone=3) -> pending +7t [T 16.35 P 16.26 B 14.18]
t=539 A0 process(input_slot=1,station=0) -> started +12t STALE(ended,age=20) [T 16.04 P 15.75 B 14.04]
t=559 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 15.56 P 14.96 B 15.82]
t=570 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=43) [T 15.30 P 14.53 B 15.70]
t=585 A0 deposit(target=0,slot=1) -> success +14t [T 14.94 P 13.94 B 17.53]
t=600 A0 process(input_slot=2,station=0) -> started +14t [T 14.58 P 13.34 B 17.37]
t=613 A1 gather(resource_node=10) -> started +12t STALE(ended,age=42) [T 14.26 P 12.83 B 17.22]
t=623 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 14.02 P 12.44 B 19.11]
t=647 A0 process(input_slot=3,station=0) -> started +23t [T 13.45 P 11.49 B 18.85]
t=673 A1 gather(resource_node=10) -> started +25t STALE(ended,age=59) [T 12.82 P 10.47 B 18.56]
t=688 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=40) [T 15.46 P 9.88 B 18.39]
t=700 A1 gather(resource_node=10) -> started +11t STALE(ended,age=26) [T 15.18 P 9.41 B 18.26]
t=714 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 14.84 P 8.86 B 18.11]
t=727 A0 move_to(target_zone=1) -> pending +12t [T 14.53 P 8.35 B 17.96]
t=753 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=38) [T 13.90 P 7.32 B 17.68]
t=766 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=38) [T 13.59 P 6.81 B 17.53]
t=775 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=21) [T 13.38 P 9.46 B 17.43]
t=787 A0 gather(resource_node=7) -> started +11t STALE(ended,age=20) [T 13.09 P 8.98 B 17.30]
t=798 A1 process(input_slot=1,station=0) -> started +10t [T 12.82 P 8.55 B 17.18]
t=807 A0 gather(resource_node=7) -> started +8t STALE(ended,age=19) [T 12.61 P 8.20 B 17.08]
t=838 A1 deposit(target=0,slot=0) -> success +30t STALE(ended,age=39) [T 11.86 P 9.98 B 16.74]
t=848 A0 gather(resource_node=7) -> started +9t STALE(ended,age=40) [T 11.62 P 9.58 B 16.63]
t=858 A1 process(input_slot=2,station=0) -> started +9t [T 11.38 P 9.19 B 16.52]
t=868 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 11.14 P 8.80 B 16.41]
t=877 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 10.93 P 11.44 B 16.31]
t=891 A1 process(input_slot=3,station=0) -> started +13t [T 10.59 P 10.89 B 16.15]
t=903 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=34) [T 10.30 P 10.42 B 16.02]
t=915 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 10.02 P 12.95 B 15.89]
t=927 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 12.73 P 12.47 B 15.76]
t=940 A0 process(input_slot=1,station=0) -> started +12t [T 12.42 P 11.96 B 15.61]
t=955 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 15.06 P 11.37 B 15.45]
t=970 A1 move_to(target_zone=3) -> pending +14t [T 14.70 P 10.78 B 15.28]
t=980 A0 process(input_slot=2,station=0) -> started +9t [T 14.46 P 10.39 B 15.17]
t=989 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=18) [T 14.24 P 10.03 B 15.07]
t=1000 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=19) [T 16.98 P 9.60 B 14.95]
t=1014 A0 process(input_slot=3,station=0) -> started +13t [T 16.64 P 9.05 B 14.79]
t=1048 A1 gather(resource_node=10) -> started +33t STALE(ended,age=58) [T 15.82 P 7.71 B 14.42]
t=1057 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=42) [T 18.61 P 7.36 B 14.32]
t=1072 A1 gather(resource_node=10) -> started +14t STALE(ended,age=23) [T 18.25 P 6.77 B 14.15]
t=1087 A0 move_to(target_zone=1) -> pending +14t [T 17.89 P 6.18 B 13.99]
t=1096 A1 gather(resource_node=10) -> started +8t STALE(ended,age=23) [T 17.67 P 5.82 B 13.89]
t=1109 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 17.36 P 5.31 B 13.75]
t=1120 A0 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=32) [T 17.10 P 4.88 B 13.62]
t=1133 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=23) [T 16.78 P 4.37 B 13.48]
t=1146 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 16.47 P 6.85 B 13.34]
t=1155 A1 process(input_slot=1,station=0) -> started +8t [T 16.26 P 6.50 B 13.24]
t=1167 A0 gather(resource_node=8) -> started +11t STALE(ended,age=46) [T 15.97 P 6.03 B 13.11]
t=1194 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=38) [T 15.32 P 7.96 B 12.81]
t=1208 A1 process(input_slot=2,station=0) -> started +13t [T 14.98 P 7.41 B 12.65]
t=1221 A0 gather(resource_node=8) -> started +12t STALE(ended,age=53) [T 14.67 P 6.90 B 12.51]
t=1234 A1 observe() -> ok +12t [T 14.38 P 6.43 B 12.38]
t=1243 A1 deposit(target=0,slot=0) -> success +9t [T 14.14 P 9.04 B 12.27]
t=1258 A1 process(input_slot=3,station=0) -> started +14t [T 13.78 P 8.45 B 12.10]
t=1270 A0 gather(resource_node=8) -> started +11t STALE(ended,age=48) [T 13.50 P 7.97 B 11.97]
t=1279 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=20) [T 13.28 P 10.62 B 11.87]
t=1289 A1 move_to(target_zone=3) -> pending +9t [T 13.04 P 10.23 B 11.76]
t=1304 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=33) [T 12.68 P 9.64 B 11.59]
t=1311 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=21) [T 12.51 P 9.36 B 11.52]
t=1345 A1 gather(resource_node=10) -> started +33t STALE(ended,age=33) [T 11.70 P 8.02 B 11.14]
t=1357 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=52) [T 11.41 P 7.55 B 11.01]
t=1372 A1 gather(resource_node=10) -> started +14t STALE(ended,age=26) [T 11.05 P 6.96 B 10.84]
t=1381 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=23) [T 10.83 P 6.60 B 12.74]
t=1392 A0 process(input_slot=1,station=0) -> started +10t [T 10.57 P 6.17 B 12.62]
t=1402 A1 gather(resource_node=10) -> started +9t STALE(ended,age=29) [T 10.33 P 5.78 B 12.51]
t=1414 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 10.04 P 5.31 B 14.38]
t=1426 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 9.75 P 4.83 B 14.25]
t=1442 A0 process(input_slot=2,station=0) -> started +15t [T 9.37 P 4.20 B 14.07]
t=1452 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=25) [T 9.13 P 3.81 B 13.96]
t=1461 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 8.91 P 3.46 B 15.86]
t=1479 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=26) [T 8.48 P 5.75 B 15.66]
t=1491 A0 process(input_slot=3,station=0) -> started +11t [T 8.19 P 5.27 B 15.53]
t=1501 A1 process(input_slot=1,station=0) -> started +9t [T 7.95 P 4.88 B 15.42]
t=1512 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 7.69 P 4.45 B 17.30]
t=1525 A0 move_to(target_zone=1) -> pending +12t [T 7.38 P 3.94 B 17.15]
t=1535 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=33) [T 7.14 P 6.54 B 17.04]
t=1547 A1 process(input_slot=2,station=0) -> started +11t [T 6.85 P 6.07 B 16.91]
t=1559 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=33) [T 6.56 P 5.60 B 16.78]
t=1575 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=27) [T 6.18 P 7.97 B 16.60]
t=1585 A1 process(input_slot=3,station=0) -> started +9t [T 5.94 P 7.57 B 16.49]
t=1595 A0 gather(resource_node=7) -> started +9t STALE(ended,age=35) [T 5.70 P 7.18 B 16.38]
t=1607 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 5.41 P 9.71 B 16.25]
t=1619 A0 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 5.12 P 9.24 B 16.12]
t=1631 A1 move_to(target_zone=3) -> pending +11t [T 4.83 P 8.76 B 15.98]
t=1648 A0 gather(resource_node=7) -> started +16t STALE(ended,age=28) [T 4.42 P 8.10 B 15.80]
t=1660 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=28) [T 4.14 P 7.62 B 15.66]
t=1673 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 3.82 P 7.11 B 15.52]
t=1683 A1 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 3.58 P 6.72 B 15.41]
t=1719 A0 process(input_slot=0,station=0) -> started +35t STALE(arrival_bet,age=45) [T 2.72 P 5.30 B 15.01]
t=1731 A1 gather(resource_node=10) -> started +11t STALE(ended,age=47) [T 2.43 P 4.83 B 14.88]
t=1745 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=25) [T 5.10 P 4.28 B 14.72]
t=1756 A0 process(input_slot=1,station=0) -> started +10t [T 4.83 P 3.84 B 14.60]
t=1769 A1 gather(resource_node=10) -> started +12t STALE(ended,age=37) [T 4.52 P 3.33 B 14.46]
t=1820 A0 deposit(target=0,slot=0) -> success +50t STALE(ended,age=63) [T 6.30 P 1.33 B 13.90]
t=1836 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=66) [T 5.91 P 0.70 B 13.72]
t=1845 A0 process(input_slot=2,station=0) -> started +8t [T 5.70 P 0.34 B 13.62]
t=1855 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=18) [T 5.46 P 0.00 B 13.51]
t=1869 A1 observe() -> ok +13t [T 5.14 P 0.00 B 13.37]
t=1881 A1 deposit(target=0,slot=0) -> success +12t [T 4.83 P 2.96 B 13.22]
t=1894 A1 process(input_slot=1,station=0) -> started +12t [T 4.52 P 2.45 B 13.08]
t=1908 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=62) [T 7.18 P 1.90 B 12.93]
t=1918 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 6.94 P 4.50 B 12.81]
t=1928 A1 process(input_slot=2,station=0) -> started +9t [T 6.70 P 4.11 B 12.70]
t=1940 A0 process(input_slot=3,station=0) -> started +11t [T 6.42 P 3.64 B 12.57]
t=1952 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 6.13 P 6.17 B 12.44]
t=1963 A1 process(input_slot=3,station=0) -> started +10t [T 5.86 P 5.73 B 12.32]
t=1974 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=33) [T 8.60 P 5.30 B 12.20]
t=1985 A0 move_to(target_zone=1) -> pending +10t [T 8.34 P 4.87 B 12.08]
t=1997 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=33) [T 8.05 P 7.39 B 11.94]
t=2008 A1 move_to(target_zone=3) -> pending +10t [T 7.78 P 6.96 B 11.82]
t=2018 A0 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=32) [T 7.54 P 6.57 B 11.71]
t=2033 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=24) [T 7.18 P 5.98 B 11.55]
t=2049 A0 gather(resource_node=8) -> started +15t STALE(ended,age=30) [T 6.80 P 5.35 B 11.37]
t=2073 A1 gather(resource_node=10) -> started +23t STALE(ended,age=39) [T 6.22 P 4.40 B 11.10]
t=2114 A0 gather(resource_node=8) -> started +40t STALE(ended,age=64) [T 5.24 P 2.79 B 10.65]
t=2126 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=52) [T 4.95 P 2.32 B 10.52]
t=2133 A0 gather(resource_node=8) -> started +6t STALE(ended,age=18) [T 4.78 P 2.04 B 10.44]
t=2161 A1 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=34) [T 4.11 P 0.94 B 10.13]
t=2171 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 3.87 P 0.55 B 10.02]
t=2183 A1 deposit(target=0,slot=2) -> success +11t [T 3.58 P 3.07 B 9.89]
t=2208 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=74) [T 2.98 P 2.09 B 9.61]
t=2226 A1 process(input_slot=1,station=0) -> started +17t [T 2.55 P 1.38 B 9.41]
t=2241 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 2.19 P 0.79 B 9.25]
t=2274 A1 observe() -> ok +32t [T 1.42 P 0.00 B 8.90]
t=2286 A1 deposit(target=0,slot=0) -> success +12t [T 1.11 P 2.96 B 8.75]
t=2299 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=57) [T 0.80 P 2.45 B 10.61]
t=2318 A0 process(input_slot=1,station=0) -> started +18t [T 0.34 P 1.70 B 10.40]
t=2333 A1 move_to(target_zone=1) -> pending +14t [T 0.00 P 1.11 B 10.23]
t=2353 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=34) [T 0.00 P 0.32 B 12.01]
t=2362 A1 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 11.91]
t=2376 A0 move_to(target_zone=1) -> pending +13t [T 0.00 P 0.00 B 11.76]
t=2390 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=27) [T 0.00 P 0.00 B 11.60]
t=2399 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 0.00 P 0.00 B 11.50]
t=2417 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 0.00 P 0.00 B 11.31]
t=2425 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 11.22]
t=2439 A1 observe() -> ok +13t [T 0.00 P 0.00 B 11.07]
t=2453 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t [T 0.00 P 0.00 B 10.91]
t=2466 A1 deposit(target=0,slot=1) -> success +12t [T 2.98 P 0.00 B 10.76]
t=2478 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=60) [T 2.69 P 0.00 B 10.63]
t=2493 A1 move_to(target_zone=3) -> pending +14t [T 2.33 P 0.00 B 10.47]
t=2507 A0 observe() -> ok +13t [T 2.02 P 0.00 B 10.32]
t=2519 A0 deposit(target=0,slot=1) -> success +12t [T 4.70 P 0.00 B 10.18]
t=2547 A1 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=53) [T 4.03 P 0.00 B 9.87]
t=2564 A0 move_to(target_zone=1) -> pending +16t [T 3.62 P 0.00 B 9.68]
t=2576 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=28) [T 3.34 P 0.00 B 9.55]
t=2587 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=22) [T 3.07 P 0.00 B 9.43]
t=2598 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 2.81 P 0.00 B 9.31]
t=2619 A1 observe() -> ok +20t [T 2.33 P 0.00 B 9.09]
t=2630 A1 deposit(target=0,slot=1) -> success +11t [T 2.04 P 2.96 B 8.95]
t=2641 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=53) [T 1.78 P 2.53 B 8.83]
t=2657 A1 move_to(target_zone=3) -> pending +15t [T 1.39 P 1.90 B 8.66]
t=2666 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 1.18 P 1.54 B 8.56]
t=2680 A0 observe() -> ok +13t [T 0.86 P 1.03 B 8.41]
t=2691 A0 deposit(target=0,slot=1) -> success +11t [T 3.58 P 0.56 B 8.28]
t=2701 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 3.34 P 0.17 B 8.17]
