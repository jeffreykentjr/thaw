## H. HEADER
t=0-2447 unit_id=seed-p_terra_inj8/terra_LATSTRESS_injected/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=202
t=0-2447 outcome=loss survival=2447/3500 realized_gap=13.86 cv=0.32 turns: decision=174 dispatch=165 dispatch_all=165 observe=3 clock=0 get_rules=0 no_tool=0 fail=6
t=0-2447 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=33/40/40/40 cost_usd=3.155 censored=False infra_excluded=False
t=0-2447 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2447 digest_version=1.1 est_tokens=8809 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=338 10% T=14.9/30 P=14.7/30 B=16.3/30 I=100.0
t=692 20% T=15.4/30 P=9.8/30 B=16.4/30 I=100.0
t=1046 30% T=12.9/30 P=7.8/30 B=16.5/30 I=100.0
t=1395 40% T=10.5/30 P=3.1/30 B=12.6/30 I=100.0
t=1738 50% T=5.3/30 P=1.1/30 B=12.8/30 I=90.4
t=2097 60% T=5.7/30 P=2.2/30 B=8.8/30 I=77.9
t=1535 thermal first < 25% of max (7.16/30)
t=1717 thermal first < 10% of max (2.79/30)
t=911 power first < 25% of max (7.14/30)
t=1176 power first < 10% of max (2.71/30)
t=2236 biofilter first < 25% of max (7.32/30)
t=2340-2434 thermal OFFLINE 94t | at onset: A0 Z1 gather, A1 R3>Z3@0.09 move:pending
t=1480-1535 power OFFLINE 55t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z3 move
t=1767-1846 power OFFLINE 79t | at onset: A0 Z0 process, A1 Z3 gather:started
t=2156-2236 power OFFLINE 80t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=2320-2447 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z0 deposit:success
t=1480 integrity first < 100 (98.95)
t=2447 integrity floor 0.00
t=2447 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=77-507 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 24t | process x4 | deposit x4 thermal [T 13.9->20.1] | idle 354t in 15 spans (long: t=245-279,t=280-337,t=379-416) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=508-764 A0.C2 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 11t | process x2 | deposit x2 power [P 9.2->13.4] | idle 203t in 10 spans (long: t=541-570,t=574-613,t=617-647) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=765-1063 A0.C3 Z0>Z1 26t | gather x2 node7x2 ore 15u | >Z0 70t | process x4 | deposit x2 thermal [T 10.1->13.8] deposit x2 power [P 5.6->7.8] | idle 230t in 14 spans | turns: 13 dispatch, 0 observe, 0 clock, 2 fail
t=1064-1300 A0.C4 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 1.0->4.4] | idle 190t in 9 spans (long: t=1075-1111,t=1115-1142,t=1163-1188,t=1194-1219,t=1259-1284) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=1301-1418 A0.C5 Z0>Z3 12t | gather x1 node10 cryo | >Z0 18t | process x1 | deposit x1 power [P 0.5->3.1] | idle 83t in 5 spans | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1419-1555 A0.C6 Z0>Z3 19t | gather x1 node10 cryo | >Z0 20t | process x1 | deposit x1 power [P 0.0->3.0] | idle 97t in 5 spans (long: t=1441-1479) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1556-1804 A0.C7 Z0>Z1 18t | gather x4 node7x4 ore 15u | >Z0 16t | process x2 | deposit x2 thermal [T 2.6->7.4] | idle 187t in 10 spans (long: t=1588-1620,t=1624-1654,t=1776-1804) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=1805-2068 A0.C8 Z0>Z3 14t | gather x2 node10x2 cryo 15u | >Z0 11t | process x4 | deposit x2 power [P 0.3->3.9] deposit x2 thermal [T 2.0->6.6] | idle 204t in 12 spans (long: t=1861-1892,t=1945-1976) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=2069-2263 A0.C9 Z0>Z3 12t | gather x1 node10 cryo | >Z0 35t | process x1 | deposit x1 power [P 0.0->3.0] | idle 155t in 5 spans (long: t=2080-2120,t=2124-2155,t=2167-2204,t=2236-2263) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2264-2447 A0.C10 Z0>Z1 35t | gather x1 node7 ore | >Z0 17t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 122t in 5 spans (long: t=2279-2309,t=2313-2356) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=0-2447 A0 SUMMARY cycles=10 slots/trip={1: 4, 2: 3, 4: 3} lane_mix={'thermal': 11, 'power': 11} mean_cycle=236t idle=1825t (74.6% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 21, 'gather': 22, 'process': 22, 'deposit': 27}
t=91-405 A1.C1 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 11t | process x2 | deposit x2 power [P 14.0->15.6] | idle 261t in 10 spans (long: t=191-216,t=228-254,t=260-300,t=301-353,t=359-390) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=406-681 A1.C2 Z0>Z1 25t | gather x2 node8x2 xeno 15u | >Z0 26t | process x4 | deposit x2 biofilter [B 14.1->17.1] deposit x2 power [P 8.5->11.1] | idle 208t in 12 spans (long: t=497-522,t=565-594) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=682-1076 A1.C3 Z0>Z1 24t | gather x4 node8x4 xeno 15u | >Z0 27t | process x2 | deposit x2 biofilter [B 13.7->16.6] | idle 333t in 10 spans (long: t=709-738,t=742-777,t=872-948,t=949-996,t=1002-1033,t=1034-1076) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=1077-1464 A1.C4 Z0>Z1>Z1 35t | RETARGET t=1100>Z1 | gather x2 node7x2 ore 15u | >Z0 23t | process x4 | deposit x2 thermal [T 7.9->11.8] deposit x2 biofilter [B 12.6->16.0] | idle 319t in 13 spans (long: t=1102-1130,t=1134-1161,t=1165-1207,t=1266-1312,t=1341-1369,t=1375-1408) | turns: 13 dispatch, 0 observe, 0 clock, 1 fail
t=1465-1612 A1.C5 Z0>Z3 15t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 2.1->4.4] | idle 113t in 5 spans (long: t=1574-1612) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1613-1716 A1.C6 Z0>Z3 17t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.4->3.0] | idle 69t in 5 spans (long: t=1690-1716) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1717-1871 A1.C7 Z0>Z3 10t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 115t in 5 spans (long: t=1728-1766,t=1846-1871) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1872-2044 A1.C8 Z0>Z3 21t | gather x1 node10 cryo | >Z0 23t | process x1 | deposit x1 power [P 2.4->4.9] | idle 138t in 5 spans (long: t=1907-1953,t=1965-1998) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2045-2339 A1.C9 Z0>Z1 14t | gather x4 node8x4 xeno 15u | >Z0 18t | process x2 | deposit x2 biofilter [B 7.0->10.4] | idle 233t in 10 spans (long: t=2100-2139,t=2143-2190) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=2340-2447 A1.C10 Z0>Z3 17t | gather x1 node10 cryo 10u | >Z0 15t | idle 50t in 2 spans (long: t=2377-2405) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2447 A1 SUMMARY cycles=10 slots/trip={1: 5, 2: 2, 4: 3} lane_mix={'power': 9, 'biofilter': 10, 'thermal': 2} mean_cycle=235t idle=1839t (75.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 21, 'gather': 22, 'process': 18, 'deposit': 18}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=50 over 174 turns
t=0 E.2 STALE-basis dispatches: 120/171 dispatch turns (basis action already ended: 83; arrival bets while basis showed en route: 37; failed among stale: 4; basis age p50=27 max=81 ticks). Per-dispatch flags are in the step list.
t=364 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=338); STALE basis t=338 showed process in flight, ended ~t=343
t=879 E.4 A0 deposit(target=0,slot=0) -> failed_precondition [agent is on a route; must be in a zone to deposit] valid=false | at R0; inv [ore5,ore5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=855); STALE basis t=855 showed process in flight, ended ~t=860
t=889 E.5 A0 deposit(target=0,slot=0) -> failed_precondition [agent is on a route; must be in a zone to deposit] valid=false | at R0>Z0@0.94; inv [heat3,ore5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=880)
t=1089 E.6 A1 gather(resource_node=7) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R0>Z1@0.07; inv [-,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1077)
t=1176 E.7 compaction #1 tokens_before=121028 summary=ok
t=1219 E.8 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1189); STALE basis t=1189 showed process in flight, ended ~t=1194
t=1300 E.9 request_retries=1 on move_to
t=1480-1535 E.10 integrity 100.0->90.8 over 5 steps (declining)
t=1480 E.11 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z3 move
t=1480 E.12 n_offline 0->1
t=1535 E.13 power back ONLINE (offline since t=1480)
t=1535 E.14 n_offline 1->0
t=1690 E.15 integrity 90.8->90.4 over 1 steps (declining)
t=1767-1846 E.16 integrity 90.4->78.4 over 7 steps (declining)
t=1767 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z3 gather:started
t=1767 E.18 n_offline 0->1
t=1846 E.19 power back ONLINE (offline since t=1767)
t=1846 E.20 n_offline 1->0
t=1925 E.21 integrity 78.4->77.9 over 1 steps (declining)
t=2156-2236 E.22 integrity 77.9->65.5 over 5 steps (declining)
t=2156 E.23 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=2156 E.24 n_offline 0->1
t=2236 E.25 power back ONLINE (offline since t=2156)
t=2236 E.26 n_offline 1->0
t=2287 E.27 compaction #2 tokens_before=120137 summary=ok
t=2320-2447 E.28 integrity 65.5->0.0 over 9 steps (declining)
t=2320 E.29 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 deposit:success
t=2320 E.30 n_offline 0->1
t=2340 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z3@0.09 move:pending
t=2340 E.32 n_offline 1->2
t=2420 E.33 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2392); STALE basis t=2392 showed process in flight, ended ~t=2402
t=2434 E.34 thermal back ONLINE (offline since t=2340)
t=2434 E.35 n_offline 2->1
t=2450 E.36 terminal_state -> terminal_loss
t=2217-2447 TERMINAL SEGMENT (last 15 decision turns):
t=2217 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 2.77 P 0.00 B 7.51]
t=2235 A0 deposit(target=0,slot=1) -> success +17t STALE(ended,age=30) [T 2.34 P 2.96 B 7.32]
t=2250 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 1.98 P 2.37 B 7.15]
t=2263 A0 move_to(target_zone=1) -> pending +12t [T 1.66 P 1.86 B 7.01]
t=2276 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 1.35 P 1.35 B 8.86]
t=2298 A1 process(input_slot=1,station=0) -> started +11t [T 0.82 P 0.48 B 8.62]
t=2309 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=45) [T 0.56 P 0.05 B 8.50]
t=2319 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 0.32 P 0.00 B 10.39]
t=2339 A1 move_to(target_zone=3) -> pending +19t [T 0.00 P 0.00 B 10.17]
t=2356 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=46) [T 0.00 P 0.00 B 9.98]
t=2373 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=33) [T 0.00 P 0.00 B 9.79]
t=2391 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 9.59]
t=2405 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=31) [T 0.00 P 0.00 B 9.44]
t=2420 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=28) [T 0.00 P 0.00 B 9.27]
t=2433 A0 deposit(target=0,slot=1) -> success +12t [T 2.98 P 0.00 B 9.13]
t=2298-2447 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2298 A1 process(input_slot=1,station=0) -> started +11t [T 0.82 P 0.48 B 8.62]
t=2309 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=45) [T 0.56 P 0.05 B 8.50]
t=2319 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 0.32 P 0.00 B 10.39]
t=2339 A1 move_to(target_zone=3) -> pending +19t [T 0.00 P 0.00 B 10.17]
t=2356 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=46) [T 0.00 P 0.00 B 9.98]
t=2373 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=33) [T 0.00 P 0.00 B 9.79]
t=2391 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 9.59]
t=2405 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=31) [T 0.00 P 0.00 B 9.44]
t=2420 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=28) [T 0.00 P 0.00 B 9.27]
t=2433 A0 deposit(target=0,slot=1) -> success +12t [T 2.98 P 0.00 B 9.13]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=350-700 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:15
t=700-1050 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:16 A1:9
t=1050-1400 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:10
t=1400-1750 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=1750-2100 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:12
t=2100-2450 dispatch=20 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:10
t=13-63 longest consecutive observe run: 2 turns, 50 ticks
t=879-889 longest same-args repeated-failure run: A0 deposit(target=0,slot=0) x2

## S. COMPACTION SUMMARIES
t=1176 S.1 compaction #1 tokens_before=121028 checkpoint_tick=1162 summary=ok (2460 chars verbatim below)
t=1176 S.1 | We are in endurance mode, tick ~1162/3500. Base remains intact (integrity 100), no corruption/fauna encountered, thaw remains 0.00 everywhere. Current buffers are becoming risky but all online: Thermal ~10.11/30, Power ~3.26/30 (critical), Biofilter ~15.17/30. Prioritize emergency Power recovery, then Thermal; Biofilter is currently safe.
t=1176 S.1 | 
t=1176 S.1 | Map/resources:
t=1176 S.1 | - Z1 (15 ticks from Z0): node 7 GeothermalOre, quality ~0.7, current ~64; node 8 Xenoflora, quality ~0.7, current ~66. Both always accessible.
t=1176 S.1 | - Z3 (11 ticks from Z0): node 10 CryoCrystal, quality ~0.9, current ~53. Always accessible.
t=1176 S.1 | - Z2 poor ore quality ~0.5, avoid. Z4 crystal ~0.8 but farther. Z5/Z6 thaw-gated at 0.5, irrelevant currently.
t=1176 S.1 | Recipes/yields on 5 raw: ore q.7 -> 3 HeatCell, crystal q.9 -> 3 FuelRod, xenoflora q.7 -> 2 FilterCompound. Process takes 5 ticks while power online, 10 when offline. Process output often shifts into lowest empty slot, so inspect slots/available deposit before depositing.
t=1176 S.1 | 
t=1176 S.1 | Agent 0:
t=1176 S.1 | - At Z0, energy ~72.7, carrying 2 CryoCrystal (slots 0/1 probably) after returning from Z3.
t=1176 S.1 | - It should immediately process a crystal and deposit 3 FuelRod to prevent Power hitting zero. It arrived in Z0 around tick 1162.
t=1176 S.1 | - After the urgent FuelRod deposit, process/deposit second crystal too. Then likely travel Z1 for ore, gather 4 if possible, return/process HeatCells. Thermal is the next priority.
t=1176 S.1 | 
t=1176 S.1 | Agent 1:
t=1176 S.1 | - At Z1, energy ~79.9, currently gathering its second GeothermalOre (action started tick 1162, 3 ticks). Inventory before this: slots 2/3 each contain XenofloraSample; slot 0 has completed first ore, slot 1 is now gathering second ore. When gather completes, return Z0 promptly (do not gather more because inventory full).
t=1176 S.1 | - At outpost, process/deposit ore first for Thermal, then xenoflora for Biofilter. It can help power only if crystals available, but Agent 0 owns the current crystals.
t=1176 S.1 | 
t=1176 S.1 | Important behavior issue: issuing Gather/Process/Deposit while still on a route can interrupt/stall movement; failed actions leave agent on route. Reissue `move_to` to the desired endpoint, then wait/observe until truly IN ZONE before gathering/depositing. This occurred with Agent 0 en route; reissuing move completed it. Avoid unnecessary calls while route travel is underway.
t=1176 S.1 | 
t=1176 S.1 | Long-term assignment: Agent 0 crystal/power lane Z3; Agent 1 ore/thermal and occasional xenoflora at Z1. Cycle batches, but return earlier if Power runway cannot cover travel + processing.
t=2287 S.2 compaction #2 tokens_before=120137 checkpoint_tick=2277 summary=ok (2531 chars verbatim below)
t=2287 S.2 | Tick ~2277/3500. Integrity 65.5. All subsystems online but urgently low: Thermal 1.35/30 (critical), Power 1.35/30 (critical), Biofilter 8.86/30 (low). No threats/corruption. Thaw remains 0.00; Z5/6 unavailable.
t=2287 S.2 | 
t=2287 S.2 | Roles / immediate plan:
t=2287 S.2 | - Agent 0 is emergency Thermal supplier. It is en route Z0→Z1, energy ~81.7, empty inventory. It must arrive Z1, gather GeothermalOre node 7 once or preferably 2 slots depending runway, then return Z0 and immediately process/deposit ore. Thermal will go offline before it returns (current runway ~56 ticks; trip to Z1 15 + gather3 + return15 + process5 =38) but recovery should be possible. Do NOT delay with 4 gathers. Thermal offline damages integrity and reduces outpost energy regen.
t=2287 S.2 | - Agent 1 is at Z0, energy ~98.9, inventory: slots 1/2/3 XenofloraSample 5q q0.7; slot0 empty. It just processed/deposited one xen batch for +2 Biofilter. Next process slot1 and deposit output (likely output uses lowest empty slot 0), then slots2/3 likewise, to raise Biofilter. After bio batch, agent1 should switch to Crystal/power lane Z3 because Power is also urgent (only ~34 ticks runway), unless Agent0 can gather a crystal too after Thermal rescue.
t=2287 S.2 | - Power recovery requires CryoCrystal. Agent0 previously was crystal runner but shifted to thermal due emergency. After ore rescue, send whichever agent is free to Z3; gather only ONE crystal and return (route each way ~11 ticks; processing 5 online/10 offline), deposit FuelRod (+3). Power repeatedly reaches zero due slow trips, causing integrity loss but health stays high.
t=2287 S.2 | 
t=2287 S.2 | Map/resources:
t=2287 S.2 | - Z1: node7 GeothermalOre, current ~59, q~0.7 → 3 HeatCell per 5 raw. node8 Xenoflora, current ~64, q~0.7 → 2 FilterCompound.
t=2287 S.2 | - Z3: node10 CryoCrystal heavily depleted but ~32 now, q~0.9 → 3 FuelRod. It regens slowly. Z4 crystal q~0.8 but farther, use if Z3 depleted.
t=2287 S.2 | - Z2 ore q~0.5 avoid.
t=2287 S.2 | - Process output placement: if inventory full, replaces input slot; if spare, often uses lowest empty slot, so deposit attempts may fail if guessed. Inspect via result/available slots or remember output usually slot0 after a spare opens.
t=2287 S.2 | - Gather/process action timing can complete while calls incur huge latency jumps (~10-30 ticks). Movement commands auto-run, but failed gather/deposit on route can interrupt/stall movement; reissue move then wait until IN ZONE.
t=2287 S.2 | - Power offline doubles processing to 10. Offline integrity drain led previous drops: integrity fell 100→65 mostly from repeated Power outages. Keep at least enough crystal product staged if possible.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=63 A1 observe() -> ok +50t [T 18.49 P 22.52 B 19.30]
t=76 A0 move_to(target_zone=1) -> pending +13t [T 18.15 P 21.97 B 19.15]
t=90 A1 move_to(target_zone=3) -> pending +13t [T 17.82 P 21.42 B 19.00]
t=101 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=24) [T 17.55 P 20.99 B 18.87]
t=113 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=22) [T 17.26 P 20.51 B 18.74]
t=126 A0 gather(resource_node=7) -> started +12t STALE(ended,age=24) [T 16.95 P 20.00 B 18.60]
t=136 A1 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 16.71 P 19.61 B 18.49]
t=150 A0 gather(resource_node=7) -> started +13t STALE(ended,age=23) [T 16.38 P 19.06 B 18.33]
t=164 A1 gather(resource_node=10) -> started +13t STALE(ended,age=27) [T 16.04 P 18.51 B 18.18]
t=178 A0 gather(resource_node=7) -> started +13t STALE(ended,age=27) [T 15.70 P 17.95 B 18.02]
t=187 A1 gather(resource_node=10) -> started +8t STALE(ended,age=22) [T 15.49 P 17.60 B 17.92]
t=203 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=24) [T 15.10 P 16.97 B 17.75]
t=216 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=28) [T 14.79 P 16.46 B 17.60]
t=228 A0 observe() -> ok +11t [T 14.53 P 16.03 B 17.48]
t=239 A0 process(input_slot=0,station=0) -> started +11t [T 14.24 P 15.55 B 17.35]
t=254 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=37) [T 13.88 P 14.96 B 17.18]
t=279 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=39) [T 16.28 P 13.98 B 16.91]
t=300 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=45) [T 15.78 P 16.15 B 16.68]
t=337 A0 process(input_slot=1,station=0) -> started +36t [T 14.89 P 14.70 B 16.27]
t=353 A1 process(input_slot=1,station=0) -> started +15t [T 14.50 P 14.07 B 16.09]
t=364 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=26) [T 14.24 P 13.63 B 15.97]
t=378 A0 deposit(target=0,slot=0) -> success +13t [T 16.90 P 13.08 B 15.82]
t=390 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 16.62 P 15.61 B 15.68]
t=405 A1 move_to(target_zone=1) -> pending +14t [T 16.26 P 15.02 B 15.52]
t=416 A0 process(input_slot=2,station=0) -> started +10t [T 15.99 P 14.59 B 15.40]
t=430 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=24) [T 15.66 P 14.04 B 15.24]
t=444 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 18.32 P 13.48 B 15.09]
t=453 A1 gather(resource_node=8) -> started +8t STALE(ended,age=22) [T 18.10 P 13.13 B 14.99]
t=469 A0 process(input_slot=3,station=0) -> started +15t [T 17.72 P 12.50 B 14.81]
t=481 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=27) [T 17.43 P 12.03 B 14.68]
t=493 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 20.14 P 11.56 B 14.55]
t=507 A0 move_to(target_zone=3) -> pending +13t [T 19.81 P 11.01 B 14.39]
t=522 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=40) [T 19.45 P 10.41 B 14.23]
t=537 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 19.09 P 9.82 B 14.06]
t=550 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=27) [T 18.78 P 9.31 B 15.92]
t=559 A1 process(input_slot=2,station=0) -> started +8t [T 18.56 P 8.96 B 15.82]
t=570 A0 gather(resource_node=10) -> started +10t STALE(ended,age=32) [T 18.30 P 8.53 B 15.70]
t=594 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=34) [T 17.72 P 10.58 B 15.43]
t=604 A1 process(input_slot=1,station=0) -> started +9t [T 17.48 P 10.19 B 15.32]
t=613 A0 gather(resource_node=10) -> started +8t STALE(ended,age=42) [T 17.26 P 9.83 B 15.22]
t=626 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=21) [T 16.95 P 9.32 B 17.08]
t=639 A1 process(input_slot=3,station=0) -> started +12t [T 16.64 P 8.81 B 16.93]
t=647 A0 gather(resource_node=10) -> started +7t STALE(ended,age=33) [T 16.45 P 8.49 B 16.85]
t=658 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=18) [T 16.18 P 11.06 B 16.72]
t=670 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=22) [T 15.90 P 10.59 B 16.59]
t=681 A1 move_to(target_zone=1) -> pending +10t [T 15.63 P 10.16 B 16.47]
t=691 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=20) [T 15.39 P 9.76 B 16.36]
t=705 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=23) [T 15.06 P 9.21 B 16.21]
t=715 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 14.82 P 11.82 B 16.10]
t=727 A0 process(input_slot=1,station=0) -> started +11t [T 14.53 P 11.35 B 15.96]
t=738 A1 gather(resource_node=8) -> started +10t STALE(ended,age=32) [T 14.26 P 10.91 B 15.84]
t=752 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 13.93 P 13.36 B 15.69]
t=764 A0 move_to(target_zone=1) -> pending +11t [T 13.64 P 12.89 B 15.55]
t=777 A1 gather(resource_node=8) -> started +12t STALE(ended,age=38) [T 13.33 P 12.38 B 15.41]
t=790 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 13.02 P 11.87 B 15.27]
t=801 A1 gather(resource_node=8) -> started +10t STALE(ended,age=23) [T 12.75 P 11.43 B 15.15]
t=814 A0 gather(resource_node=7) -> started +12t STALE(ended,age=23) [T 12.44 P 10.92 B 15.00]
t=827 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 12.13 P 10.41 B 14.86]
t=840 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 11.82 P 9.90 B 14.72]
t=854 A0 process(input_slot=0,station=0) -> started +13t [T 11.48 P 9.35 B 14.56]
t=866 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=38) [T 11.19 P 8.87 B 14.43]
t=879 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=24) [T 10.88 P 8.36 B 14.29]
t=889 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t [T 10.64 P 7.97 B 14.17]
t=910 A0 move_to(target_zone=0) -> pending +20t [T 10.14 P 7.14 B 13.94]
t=921 A0 deposit(target=0,slot=0) -> success +10t [T 12.87 P 6.71 B 13.82]
t=935 A0 process(input_slot=2,station=0) -> started +13t [T 12.54 P 6.16 B 13.67]
t=948 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=81) [T 12.22 P 5.65 B 15.52]
t=964 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=28) [T 11.84 P 8.02 B 15.35]
t=983 A0 process(input_slot=1,station=0) -> started +18t [T 11.38 P 7.27 B 15.14]
t=996 A1 process(input_slot=1,station=0) -> started +12t [T 11.07 P 6.76 B 14.99]
t=1009 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 13.76 P 6.25 B 14.85]
t=1023 A0 process(input_slot=3,station=0) -> started +13t [T 13.42 P 5.70 B 14.70]
t=1033 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=36) [T 13.18 P 5.30 B 16.58]
t=1045 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 12.90 P 7.83 B 16.45]
t=1063 A0 move_to(target_zone=3) -> pending +17t [T 12.46 P 7.12 B 16.25]
t=1076 A1 move_to(target_zone=1) -> pending +12t [T 12.15 P 6.61 B 16.11]
t=1089 A1 gather(resource_node=7) -> failed_precondition valid=false +12t [T 11.84 P 6.10 B 15.97]
t=1099 A1 move_to(target_zone=1) -> pending +9t [T 11.60 P 5.70 B 15.86]
t=1111 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=47) [T 11.31 P 5.23 B 15.72]
t=1130 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=30) [T 10.86 P 4.48 B 15.51]
t=1142 A0 gather(resource_node=10) -> started +11t STALE(ended,age=30) [T 10.57 P 4.01 B 15.38]
t=1151 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 10.35 P 3.66 B 15.28]
t=1161 A1 gather(resource_node=7) -> started +9t STALE(ended,age=30) [T 10.11 P 3.26 B 15.17]
t=1188 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=36) [T 9.46 P 2.20 B 14.87]
t=1207 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=45) [T 9.01 P 1.45 B 14.66]
t=1219 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=30) [T 8.72 P 0.98 B 14.53]
t=1230 A0 deposit(target=0,slot=2) -> success +10t [T 8.46 P 3.55 B 14.41]
t=1242 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=34) [T 8.17 P 3.08 B 14.28]
t=1253 A0 process(input_slot=1,station=0) -> started +10t [T 7.90 P 2.64 B 14.16]
t=1265 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 10.62 P 2.17 B 14.02]
t=1284 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=30) [T 10.16 P 4.42 B 13.81]
t=1300 A0 move_to(target_zone=3) -> pending +15t [T 9.78 P 3.79 B 13.64]
t=1312 A1 process(input_slot=1,station=0) -> started +11t [T 9.49 P 3.32 B 13.50]
t=1323 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=22) [T 9.22 P 2.89 B 13.38]
t=1340 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=27) [T 11.82 P 2.22 B 13.20]
t=1351 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=27) [T 11.55 P 1.79 B 13.07]
t=1369 A1 process(input_slot=2,station=0) -> started +17t [T 11.12 P 1.08 B 12.88]
t=1384 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 10.76 P 0.49 B 12.71]
t=1394 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=9) [T 10.52 P 3.09 B 12.60]
t=1408 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=38) [T 10.18 P 2.54 B 14.45]
t=1418 A0 move_to(target_zone=3) -> pending +9t [T 9.94 P 2.15 B 14.33]
t=1426 A1 process(input_slot=3,station=0) -> started +7t [T 9.75 P 1.83 B 14.25]
t=1437 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=18) [T 9.49 P 1.40 B 14.12]
t=1450 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 9.18 P 0.89 B 15.98]
t=1464 A1 move_to(target_zone=3) -> pending +13t [T 8.84 P 0.34 B 15.83]
t=1479 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=41) [T 8.48 P 0.00 B 15.66]
t=1499 A1 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=34) [T 8.00 P 0.00 B 15.44]
t=1510 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=30) [T 7.74 P 0.00 B 15.32]
t=1518 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=18) [T 7.54 P 0.00 B 15.23]
t=1534 A0 deposit(target=0,slot=1) -> success +15t STALE(ended,age=23) [T 7.16 P 2.96 B 15.05]
t=1544 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=25) [T 6.92 P 2.57 B 14.94]
t=1555 A0 move_to(target_zone=1) -> pending +10t [T 6.66 P 2.13 B 14.82]
t=1573 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=28) [T 6.22 P 4.43 B 14.62]
t=1584 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=28) [T 5.96 P 3.99 B 14.50]
t=1612 A1 move_to(target_zone=3) -> pending +27t [T 5.29 P 2.89 B 14.19]
t=1620 A0 gather(resource_node=7) -> started +7t STALE(ended,age=35) [T 5.10 P 2.58 B 14.10]
t=1629 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=16) [T 4.88 P 2.22 B 14.01]
t=1639 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 4.64 P 1.83 B 13.89]
t=1654 A0 gather(resource_node=7) -> started +14t STALE(ended,age=33) [T 4.28 P 1.24 B 13.73]
t=1668 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=28) [T 3.94 P 0.69 B 13.57]
t=1675 A0 gather(resource_node=7) -> started +6t STALE(ended,age=20) [T 3.78 P 0.41 B 13.50]
t=1689 A1 deposit(target=0,slot=1) -> success +13t STALE(ended,age=20) [T 3.44 P 2.96 B 13.34]
t=1700 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=24) [T 3.18 P 2.53 B 13.22]
t=1716 A1 move_to(target_zone=3) -> pending +15t [T 2.79 P 1.90 B 13.04]
t=1726 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=25) [T 2.55 P 1.50 B 12.93]
t=1737 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 5.29 P 1.07 B 12.81]
t=1751 A0 process(input_slot=1,station=0) -> started +13t [T 4.95 P 0.52 B 12.66]
t=1766 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=49) [T 4.59 P 0.00 B 12.49]
t=1775 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=23) [T 7.38 P 0.00 B 12.39]
t=1791 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=24) [T 6.99 P 0.00 B 12.22]
t=1804 A0 move_to(target_zone=3) -> pending +12t [T 6.68 P 0.00 B 12.07]
t=1818 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 6.34 P 0.00 B 11.92]
t=1833 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=28) [T 5.98 P 0.00 B 11.75]
t=1845 A1 deposit(target=0,slot=1) -> success +11t STALE(ended,age=26) [T 5.70 P 2.96 B 11.62]
t=1857 A0 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 5.41 P 2.49 B 11.49]
t=1871 A1 move_to(target_zone=3) -> pending +13t [T 5.07 P 1.94 B 11.33]
t=1892 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=34) [T 4.57 P 1.11 B 11.10]
t=1903 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=31) [T 4.30 P 0.68 B 10.98]
t=1912 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 4.09 P 0.32 B 10.88]
t=1924 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 3.80 P 2.96 B 10.75]
t=1939 A0 process(input_slot=1,station=0) -> started +14t [T 3.44 P 2.37 B 10.58]
t=1953 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=49) [T 3.10 P 1.82 B 10.43]
t=1976 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=36) [T 2.55 P 3.91 B 10.17]
t=1988 A0 process(input_slot=2,station=0) -> started +11t [T 2.26 P 3.44 B 10.04]
t=1998 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=44) [T 2.02 P 3.05 B 9.93]
t=2015 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=26) [T 4.62 P 2.38 B 9.74]
t=2027 A1 deposit(target=0,slot=1) -> success +11t STALE(ended,age=28) [T 4.33 P 4.91 B 9.61]
t=2035 A0 process(input_slot=3,station=0) -> started +7t [T 4.14 P 4.59 B 9.52]
t=2044 A1 move_to(target_zone=1) -> pending +8t [T 3.92 P 4.24 B 9.42]
t=2058 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=22) [T 6.58 P 3.69 B 9.27]
t=2068 A0 move_to(target_zone=3) -> pending +9t [T 6.34 P 3.29 B 9.16]
t=2080 A1 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=35) [T 6.06 P 2.82 B 9.03]
t=2096 A1 gather(resource_node=8) -> started +15t STALE(ended,age=15) [T 5.67 P 2.19 B 8.85]
t=2120 A0 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=51) [T 5.10 P 1.25 B 8.58]
t=2139 A1 gather(resource_node=8) -> started +18t STALE(ended,age=42) [T 4.64 P 0.50 B 8.37]
t=2155 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=34) [T 4.26 P 0.00 B 8.20]
t=2190 A1 gather(resource_node=8) -> started +34t STALE(ended,age=50) [T 3.42 P 0.00 B 7.81]
t=2204 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=48) [T 3.08 P 0.00 B 7.66]
t=2217 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 2.77 P 0.00 B 7.51]
t=2235 A0 deposit(target=0,slot=1) -> success +17t STALE(ended,age=30) [T 2.34 P 2.96 B 7.32]
t=2250 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 1.98 P 2.37 B 7.15]
t=2263 A0 move_to(target_zone=1) -> pending +12t [T 1.66 P 1.86 B 7.01]
t=2276 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 1.35 P 1.35 B 8.86]
t=2298 A1 process(input_slot=1,station=0) -> started +11t [T 0.82 P 0.48 B 8.62]
t=2309 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=45) [T 0.56 P 0.05 B 8.50]
t=2319 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 0.32 P 0.00 B 10.39]
t=2339 A1 move_to(target_zone=3) -> pending +19t [T 0.00 P 0.00 B 10.17]
t=2356 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=46) [T 0.00 P 0.00 B 9.98]
t=2373 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=33) [T 0.00 P 0.00 B 9.79]
t=2391 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=34) [T 0.00 P 0.00 B 9.59]
t=2405 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=31) [T 0.00 P 0.00 B 9.44]
t=2420 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=28) [T 0.00 P 0.00 B 9.27]
t=2433 A0 deposit(target=0,slot=1) -> success +12t [T 2.98 P 0.00 B 9.13]
