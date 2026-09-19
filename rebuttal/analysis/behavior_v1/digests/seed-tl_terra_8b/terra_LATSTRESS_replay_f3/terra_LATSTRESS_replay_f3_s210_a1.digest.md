## H. HEADER
t=0-2645 unit_id=seed-tl_terra_8b/terra_LATSTRESS_replay_f3/s210_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=210
t=0-2645 outcome=loss survival=2645/3500 realized_gap=15.39 cv=0.58 turns: decision=175 dispatch=165 dispatch_all=165 observe=6 clock=0 get_rules=0 no_tool=0 fail=4
t=0-2645 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=31/40/40/40 cost_usd=3.194 censored=False infra_excluded=False
t=0-2645 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2645 digest_version=1.1 est_tokens=9417 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=344 10% T=20.7/30 P=17.5/30 B=16.2/30 I=100.0
t=684 20% T=15.6/30 P=10.1/30 B=18.4/30 I=100.0
t=1045 30% T=9.9/30 P=4.9/30 B=18.5/30 I=100.0
t=1396 40% T=7.5/30 P=0.0/30(OFF) B=14.6/30 I=77.2
t=1741 50% T=8.2/30 P=2.0/30 B=10.8/30 I=63.4
t=2099 60% T=3.0/30 P=1.1/30 B=10.8/30 I=45.2
t=2407 70% T=1.6/30 P=0.0/30(OFF) B=7.4/30 I=25.9
t=1273 thermal first < 25% of max (7.45/30)
t=1960 thermal first < 10% of max (2.96/30)
t=751 power first < 25% of max (7.44/30)
t=1102 power first < 10% of max (2.63/30)
t=2407 biofilter first < 25% of max (7.43/30)
t=2483-2517 thermal OFFLINE 34t | at onset: A0 R0 move, A1 Z0 process:started
t=2645 thermal OFFLINE until death/horizon | at onset: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1273-1409 power OFFLINE 136t | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1566-1641 power OFFLINE 75t | at onset: A0 Z0 process:started, A1 Z3 gather
t=1799-1825 power OFFLINE 26t | at onset: A0 Z1 gather, A1 Z0 process:started
t=1985-2051 power OFFLINE 66t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=2211-2286 power OFFLINE 75t | at onset: A0 Z1 gather, A1 Z3 gather:started
t=2378-2493 power OFFLINE 115t | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=2645 power OFFLINE until death/horizon | at onset: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1182 integrity first < 100 (98.05)
t=2645 integrity floor 0.00
t=2645 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=29-423 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 19t | process x4 | deposit x4 thermal [T 15.7->23.1] | idle 319t in 15 spans (long: t=207-232,t=250-292,t=315-343,t=369-423) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=424-817 A0.C2 Z0>Z1 16t | gather x3 node8x3 xeno 10u | >Z0 14t | process x3 | deposit x3 biofilter [B 16.9->21.1] | idle 328t in 12 spans (long: t=439-470,t=474-517,t=521-555,t=559-592,t=678-704,t=705-733,t=739-803) | turns: 11 dispatch, 0 observe, 0 clock, 1 fail
t=818-1086 A0.C3 Z0>Z1 15t | gather x2 node7x2 ore 5u | >Z0 17t | process x1 | deposit x1 thermal [T 8.0->10.4] | idle 220t in 6 spans (long: t=833-863,t=867-915,t=919-944,t=967-998,t=1023-1086) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=1087-1386 A0.C4 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 16t | process x2 | deposit x1 power [P 0.1->3.0] deposit x1 thermal [T 5.8->8.3] | idle 253t in 7 spans (long: t=1120-1148,t=1182-1286,t=1297-1360,t=1361-1386) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=1387-1716 A0.C5 Z0>Z1 22t | gather x2 node7x2 ore 5u | >Z0 15t | process x2 | deposit x2 thermal [T 5.1->9.2] | idle 271t in 8 spans (long: t=1402-1434,t=1438-1486,t=1490-1538,t=1576-1628,t=1655-1701) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1717-1948 A0.C6 Z0>Z1 24t | gather x2 node8x2 xeno 5u | >Z0 23t | process x2 | deposit x2 biofilter [B 9.5->12.6] | idle 178t in 8 spans (long: t=1744-1784,t=1874-1910) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1949-2173 A0.C7 Z0>Z1 23t | gather x2 node7x2 ore 5u | >Z0 28t | process x2 | deposit x2 thermal [T 0.1->4.8] | idle 171t in 8 spans (long: t=1975-2005,t=2009-2038,t=2054-2080,t=2119-2146,t=2147-2173) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2174-2330 A0.C8 Z0>Z1 24t | gather x1 node7 ore | >Z0 17t | process x1 | deposit x1 thermal [T 1.5->4.1] | idle 109t in 5 spans (long: t=2201-2237,t=2301-2330) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2331-2552 A0.C9 Z0>Z1 15t | gather x1 node7 ore | >Z0 99t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 179t in 5 spans (long: t=2363-2393,t=2409-2504,t=2517-2552) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2553-2645 A0.C10 Z0>Z1 29t | gather x1 node7 ore | >Z0 ?t | idle 30t in 2 spans | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2645 A0 SUMMARY cycles=10 slots/trip={1: 4, 2: 4, 3: 1, 4: 1} lane_mix={'thermal': 13, 'biofilter': 5, 'power': 1} mean_cycle=261t idle=2058t (77.8% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 20, 'gather': 19, 'process': 18, 'deposit': 21}
t=36-278 A1.C1 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 10t | process x2 | deposit x2 power [P 17.0->20.7] | idle 189t in 10 spans (long: t=183-213,t=228-261) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=279-581 A1.C2 Z0>Z1 14t | gather x2 node8x2 xeno 15u | >Z0 23t | process x4 | deposit x2 biofilter [B 15.3->18.1] deposit x2 power [P 12.5->14.6] | idle 235t in 12 spans (long: t=397-439,t=503-530) | turns: 12 dispatch, 1 observe, 0 clock, 0 fail
t=582-899 A1.C3 Z0>Z3 11t | gather x3 node10x3 cryo 10u | >Z0 14t | process x3 | deposit x3 power [P 7.4->11.4] | idle 261t in 11 spans (long: t=635-683,t=687-719,t=791-832) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=900-1272 A1.C4 Z0>Z1>Z3 16t | gather x2 node7x2 ore 10u | >Z0 18t | process x1 | deposit x1 thermal [T 8.2->10.8] | idle 303t in 6 spans (long: t=934-977,t=981-1044,t=1107-1133,t=1134-1272) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=1273-1510 A1.C5 Z0>Z3 14t | gather x2 node10x2 cryo 10u | >Z0 18t | process x3 | deposit x2 power [P 0.0->4.5] deposit x1 thermal [T 5.3->8.0] | idle 179t in 11 spans (long: t=1301-1328,t=1470-1500) | turns: 10 dispatch, 0 observe, 0 clock, 1 fail
t=1511-1689 A1.C6 Z0>Z3 28t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 0.0->4.5] | idle 128t in 8 spans (long: t=1522-1553,t=1557-1585) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1690-1887 A1.C7 Z0>Z3 12t | gather x2 node10x2 cryo 5u | >Z0 15t | process x2 | deposit x2 power [P 0.0->4.6] | idle 147t in 8 spans (long: t=1701-1727,t=1859-1887) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1888-2160 A1.C8 Z0>Z3 23t | gather x2 node10x2 cryo 5u | >Z0 21t | process x2 | deposit x2 power [P 0.0->3.0] | idle 222t in 8 spans (long: t=1899-1924,t=1928-1959,t=1996-2024,t=2072-2131,t=2132-2160) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2161-2315 A1.C9 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 111t in 6 spans (long: t=2286-2315) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=2316-2560 A1.C10 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 16t | process x2 | deposit x2 power [P 0.0->4.0] | idle 198t in 7 spans (long: t=2349-2377,t=2417-2492,t=2493-2530) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=2561-2645 A1.C11 Z0>Z3 21t | gather x1 node10 cryo | >Z0 ?t | idle 38t in 2 spans (long: t=2585-2614) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2645 A1 SUMMARY cycles=11 slots/trip={1: 2, 2: 7, 3: 1, 4: 1} lane_mix={'power': 19, 'biofilter': 2, 'thermal': 2} mean_cycle=236t idle=2011t (76.0% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 23, 'gather': 23, 'process': 22, 'deposit': 23}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=18 max=31 over 175 turns
t=0 E.2 STALE-basis dispatches: 118/169 dispatch turns (basis action already ended: 81; arrival bets while basis showed en route: 37; failed among stale: 4; basis age p50=28 max=110 ticks). Per-dispatch flags are in the step list.
t=232 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=202); STALE basis t=202 showed process in flight, ended ~t=207
t=643 E.4 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=618); STALE basis t=618 showed process in flight, ended ~t=623
t=998 E.5 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=962); STALE basis t=962 showed process in flight, ended ~t=967
t=1068 E.6 INTERRUPT A1 move_to retargeted while moving (est arrival t=1071)
t=1182 E.7 integrity 100.0->98.0 over 1 steps (declining)
t=1256 E.8 compaction #1 tokens_before=120998 summary=ok
t=1273-1409 E.9 integrity 98.0->75.4 over 10 steps (declining)
t=1273 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1273 E.11 n_offline 0->1
t=1395 E.12 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,ore5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1376); STALE basis t=1376 showed process in flight, ended ~t=1386
t=1409 E.13 power back ONLINE (offline since t=1273)
t=1409 E.14 n_offline 1->0
t=1566-1641 E.15 integrity 75.4->63.4 over 7 steps (declining)
t=1566 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=1566 E.17 n_offline 0->1
t=1641 E.18 power back ONLINE (offline since t=1566)
t=1641 E.19 n_offline 1->0
t=1799-1825 E.20 integrity 63.4->58.6 over 3 steps (declining)
t=1799 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 process:started
t=1799 E.22 n_offline 0->1
t=1825 E.23 power back ONLINE (offline since t=1799)
t=1825 E.24 n_offline 1->0
t=1985-2051 E.25 integrity 58.6->47.5 over 5 steps (declining)
t=1985 E.26 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=1985 E.27 n_offline 0->1
t=2051 E.28 power back ONLINE (offline since t=1985)
t=2051 E.29 n_offline 1->0
t=2099 E.30 integrity 47.5->45.2 over 1 steps (declining)
t=2132 E.31 integrity 45.2->44.5 over 1 steps (declining)
t=2211-2286 E.32 integrity 44.5->32.8 over 6 steps (declining)
t=2211 E.33 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=2211 E.34 n_offline 0->1
t=2286 E.35 power back ONLINE (offline since t=2211)
t=2286 E.36 n_offline 1->0
t=2378-2517 E.37 integrity 32.8->0.9 over 7 steps (declining)
t=2378 E.38 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=2378 E.39 n_offline 0->1
t=2483 E.40 compaction #2 tokens_before=120366 summary=ok
t=2483 E.41 thermal OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z0 process:started
t=2493 E.42 power back ONLINE (offline since t=2378)
t=2517 E.43 thermal back ONLINE (offline since t=2483)
t=2517 E.44 n_offline 1->0
t=2645 E.45 integrity 0.9->0.0 over 1 steps (declining)
t=2645 E.46 terminal_state -> terminal_loss
t=2645 E.47 thermal OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=2645 E.48 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=2359-2645 TERMINAL SEGMENT (last 15 decision turns):
t=2359 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=28) [T 2.71 P 0.05 B 7.95]
t=2377 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=31) [T 2.28 P 0.00 B 7.75]
t=2393 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=33) [T 1.90 P 0.00 B 7.57]
t=2406 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=28) [T 1.58 P 0.00 B 7.43]
t=2492 A1 deposit(target=0,slot=2) -> success +9t STALE(ended,age=85) [T 0.00 P 2.96 B 6.48]
t=2504 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=110) [T 0.00 P 2.49 B 6.35]
t=2516 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=11) [T 2.98 P 2.02 B 6.21]
t=2530 A1 process(input_slot=1,station=0) -> started +13t [T 2.64 P 1.46 B 6.06]
t=2542 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 2.35 P 3.99 B 5.93]
t=2552 A0 move_to(target_zone=1) -> pending +9t [T 2.11 P 3.60 B 5.82]
t=2560 A1 move_to(target_zone=3) -> pending +7t [T 1.92 P 3.28 B 5.73]
t=2581 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=20) [T 1.42 P 2.46 B 5.50]
t=2590 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=37) [T 1.20 P 2.10 B 5.40]
t=2602 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.91 P 1.63 B 5.26]
t=2614 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=32) [T 0.62 P 1.16 B 5.13]
t=2504-2645 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2504 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=110) [T 0.00 P 2.49 B 6.35]
t=2516 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=11) [T 2.98 P 2.02 B 6.21]
t=2530 A1 process(input_slot=1,station=0) -> started +13t [T 2.64 P 1.46 B 6.06]
t=2542 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 2.35 P 3.99 B 5.93]
t=2552 A0 move_to(target_zone=1) -> pending +9t [T 2.11 P 3.60 B 5.82]
t=2560 A1 move_to(target_zone=3) -> pending +7t [T 1.92 P 3.28 B 5.73]
t=2581 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=20) [T 1.42 P 2.46 B 5.50]
t=2590 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=37) [T 1.20 P 2.10 B 5.40]
t=2602 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.91 P 1.63 B 5.26]
t=2614 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=32) [T 0.62 P 1.16 B 5.13]

## C. CONTROLLER TURN USE
t=0-350 dispatch=27 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=350-700 dispatch=23 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:13
t=700-1050 dispatch=21 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:11
t=1050-1400 dispatch=17 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:8
t=1400-1750 dispatch=24 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:15
t=1750-2100 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:13
t=2100-2450 dispatch=21 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:11
t=2450-2800 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:6
t=12-17 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1256 S.1 compaction #1 tokens_before=120998 checkpoint_tick=1182 summary=ok (3160 chars verbatim below)
t=1256 S.1 | We are in endurance Thaw, tick ~1182/3500. Goal is to maintain thermal/power/bio buffers through resource loops. All zones remain frozen/thaw 0.0. No fauna/corruption encountered. Outpost integrity 98.05 after a short power outage; recoverable.
t=1256 S.1 | 
t=1256 S.1 | Current base:
t=1256 S.1 | - Thermal buffer 9.63/30, health 100, online (low)
t=1256 S.1 | - Power buffer 2.96/30, health 99.35, online but critical. It briefly hit zero, caused integrity loss; depositing FuelRods restored it.
t=1256 S.1 | - Biofilter 16.95/30, healthy.
t=1256 S.1 | Prioritize POWER immediately, then thermal. Drain rates: power highest 0.03936/tick; thermal 0.024; bio 0.011.
t=1256 S.1 | 
t=1256 S.1 | Agents:
t=1256 S.1 | - Agent 0: at Z0, energy ~92.7. Inventory: slot1 GeothermalOre x5 quality .7, all others empty. It just processed/deposited a CryoCrystal as 3 FuelRods, restoring power to 2.96. Must next process its ore (slot1) and deposit HeatCells, unless moving for another urgent crystal run is preferable after power has a small cushion.
t=1256 S.1 | - Agent 1: at Z0, energy 100, empty inventory, idle after previous ore processing/depositing. Best role: immediately dispatch to Z3 for CryoCrystal, gather 2–4 slots, return and process/deposit FuelRods. Z3 route one-way ~11 ticks (R3); round trip plus gather/process is manageable but power needs frequent replenishment.
t=1256 S.1 | 
t=1256 S.1 | Map/nodes:
t=1256 S.1 | - Z1 (R0, ~15 ticks one-way): node 7 GeothermalOre, high capacity, quality .7; node 8 XenofloraSample quality .7. Current rough quantities after harvesting/regeneration: ore ~60, flora ~74. Both always accessible.
t=1256 S.1 | - Z3 (R3, ~11 ticks one-way): node 10 CryoCrystal, quality .9, ~64 remaining, always accessible. Primary power lane.
t=1256 S.1 | - Z2 ore quality .5, low capacity, avoid.
t=1256 S.1 | - Z4 crystal quality .8 but farther via Z3; avoid while Z3 exists.
t=1256 S.1 | - Z5 / Z6 thaw-gated >=.5, inaccessible.
t=1256 S.1 | Recipes: ore x5 q.7 -> 3 HeatCells; crystal x5 q.9 -> 3 FuelRods; flora x5 q.7 -> 2 FilterCompound.
t=1256 S.1 | 
t=1256 S.1 | Important mechanics learned:
t=1256 S.1 | - Processing output placement is inconsistent-looking but follows free-slot placement; always inspect `can_deposit` before depositing rather than guess. We had failed deposits from wrong slot.
t=1256 S.1 | - Full raw inventories can process; process takes 5 normally, but 10 if power offline. Power may be offline momentarily between dispatch and completion.
t=1256 S.1 | - Movement route commitment is dangerous: retargeting while on a route only applies after reaching the committed endpoint. We accidentally sent Agent 1 from Z1 toward Z3 and then retargeted; it had already committed R3 and almost traversed it, wasting energy/time. Do not issue changed destinations midroute.
t=1256 S.1 | - Use observations sparingly due latency ticking simulation, but check inventory/deposit slots when processing finishes.
t=1256 S.1 | - Both agents can process concurrently (station capacity 2).
t=1256 S.1 | 
t=1256 S.1 | Next actions:
t=1256 S.1 | 1. Dispatch Agent 1 Z3 now, gather crystals and return; urgency because power only ~3 (about 75 ticks).
t=1256 S.1 | 2. Agent 0 process ore slot1 at Z0 and deposit resulting HeatCells to stabilize thermal.
t=1256 S.1 | 3. When Agent 1 returns, process/deposit crystal slots consecutively until power is ~20+.
t=1256 S.1 | 4. Then restore standard lanes: Agent 0 thermal/Z1 (with occasional flora); Agent 1 power/Z3. Maintain bio with 2–3 flora periodically; bio currently safe.
t=2483 S.2 compaction #2 tokens_before=120366 checkpoint_tick=2407 summary=ok (2963 chars verbatim below)
t=2483 S.2 | We are at tick ~2407/3500 in Thaw endurance. Outpost integrity has fallen badly to ~25.88, but is alive. No fauna/corruption/thaw events; all zones thaw=0.0. Main issue is replay latency causing 10–20+ ticks between commands, so power repeatedly goes offline during each Z3 round trip; each outage costs ~0.15 integrity/tick. Continue decisive commands, avoid observations except for unclear deposit slots.
t=2483 S.2 | 
t=2483 S.2 | Base at latest:
t=2483 S.2 | - Thermal 1.584/30, health 99.25, online but critical.
t=2483 S.2 | - Power 0/30, health 76.05, offline.
t=2483 S.2 | - Biofilter 7.43/30, online but low.
t=2483 S.2 | - Integrity 25.884.
t=2483 S.2 | Drains: thermal .024/tick, power .03936, bio .01104. Deposits typically add: ore x5 q.7 => 3 HeatCell, crystal x5 q.9 => 3 FuelRod, flora x5 q.7 => 2 FilterCompound.
t=2483 S.2 | 
t=2483 S.2 | Current agents:
t=2483 S.2 | - Agent 1 at Z0, energy ~89.7, inventory slot0 CryoCrystal x5 q.9, slot1 CryoCrystal x5 q.9. It has JUST been ordered to process slot0 while power offline (10 tick process), started tick 2407. When done output should appear in slot2 (because slot1 occupied); immediately deposit slot2 to restore power, then process slot1 (normal 5 ticks after restoration), output likely slot0, deposit it. Then send Agent1 Z3 again for 2 crystals, returning immediately after 2 gathers. Do NOT take it elsewhere.
t=2483 S.2 | - Agent 0 is ON R0 returning Z1->Z0, energy ~61.6, inventory slot0 GeothermalOre x5 q.7. Its route progression had it near enough to arrive soon. When at Z0, process ore (likely 10 due current power outage, or 5 if Agent1 recovers power first), then output with all other slots free likely goes slot1; deposit promptly to stabilize thermal. Then send Agent0 Z1 for ore. Gather one or two ore then return; prior second-gather weirdly sometimes resulted only in one ore (likely command timing/replacement), so confirm by output snapshot if needed, but do not over-observe. Thermal is near zero and priority after immediate power recovery.
t=2483 S.2 | 
t=2483 S.2 | Map/nodes:
t=2483 S.2 | - Z1: node7 GeothermalOre q~52.5, quality .7; node8 Xenoflora q~80, quality .7. Always accessible. R0 ~15 ticks each way.
t=2483 S.2 | - Z3: node10 Cryo q~35.55, quality .9, depleted but regenerates; enough for now. R3 ~11 ticks each way.
t=2483 S.2 | - Z2 ore q .5 avoid. Z4 crystal q .8 farther, use only if Z3 depletes. Z5/Z6 thaw-gated, inaccessible.
t=2483 S.2 | - Bio needs another 2 flora slots relatively soon (buffer 7.4, runway ~670 ticks), but do not sacrifice power/thermal presently.
t=2483 S.2 | 
t=2483 S.2 | Slot/output behavior learned:
t=2483 S.2 | - Processing puts output in a free slot, not necessarily input slot. Typical:
t=2483 S.2 |   input slot0 while slot1 occupied -> output slot2.
t=2483 S.2 |   input slot1 when slot0 free -> output slot0.
t=2483 S.2 |   input slot0 with slot1 free -> output slot1.
t=2483 S.2 | Check `can_deposit` only if uncertain. Failed deposit is inexpensive but costs a tick.
t=2483 S.2 | 
t=2483 S.2 | Plan: Agent1 exclusively power lane Z3, 2 crystal per trip. Agent0 exclusively thermal Z1 ore lane; add 2 flora only after thermal buffer is safely >~8. Keep processing/depositing promptly. Avoid retargeting agents while on routes, as route edge is committed.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=17 A1 observe() -> ok +5t [T 19.59 P 24.33 B 19.81]
t=28 A0 move_to(target_zone=1) -> pending +11t [T 19.30 P 23.86 B 19.68]
t=35 A1 move_to(target_zone=3) -> pending +6t [T 19.14 P 23.58 B 19.60]
t=43 A0 observe() -> ok +7t [T 18.97 P 23.31 B 19.53]
t=50 A0 gather(resource_node=7) -> started +7t [T 18.78 P 22.99 B 19.44]
t=62 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=26) [T 18.49 P 22.52 B 19.30]
t=72 A0 gather(resource_node=7) -> started +9t STALE(ended,age=21) [T 18.25 P 22.13 B 19.19]
t=80 A1 gather(resource_node=10) -> started +7t STALE(ended,age=17) [T 18.06 P 21.81 B 19.11]
t=91 A0 gather(resource_node=7) -> started +10t STALE(ended,age=18) [T 17.79 P 21.38 B 18.98]
t=102 A1 gather(resource_node=10) -> started +10t STALE(ended,age=21) [T 17.53 P 20.95 B 18.86]
t=111 A0 gather(resource_node=7) -> started +8t STALE(ended,age=19) [T 17.31 P 20.59 B 18.76]
t=125 A1 gather(resource_node=10) -> started +13t STALE(ended,age=22) [T 16.98 P 20.04 B 18.61]
t=135 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=23) [T 16.74 P 19.65 B 18.50]
t=144 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 16.52 P 19.29 B 18.40]
t=155 A0 observe() -> ok +10t [T 16.28 P 18.90 B 18.29]
t=164 A0 process(input_slot=0,station=0) -> started +9t [T 16.04 P 18.51 B 18.18]
t=177 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=32) [T 15.73 P 17.99 B 18.03]
t=190 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 18.42 P 17.48 B 17.89]
t=201 A0 process(input_slot=1,station=0) -> started +10t [T 18.15 P 17.05 B 17.77]
t=213 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=35) [T 17.86 P 19.58 B 17.64]
t=222 A1 process(input_slot=1,station=0) -> started +8t [T 17.65 P 19.22 B 17.54]
t=232 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=30) [T 17.41 P 18.83 B 17.43]
t=249 A0 deposit(target=0,slot=0) -> success +16t [T 20.00 P 18.16 B 17.24]
t=261 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=38) [T 19.71 P 20.69 B 17.11]
t=278 A1 move_to(target_zone=1) -> pending +16t [T 19.30 P 20.02 B 16.92]
t=292 A0 process(input_slot=2,station=0) -> started +13t [T 18.97 P 19.47 B 16.77]
t=303 A1 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=24) [T 18.70 P 19.03 B 16.64]
t=314 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 21.44 P 18.60 B 16.52]
t=330 A1 gather(resource_node=8) -> started +15t STALE(ended,age=26) [T 21.06 P 17.97 B 16.35]
t=343 A0 process(input_slot=3,station=0) -> started +12t [T 20.74 P 17.46 B 16.20]
t=356 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 20.43 P 16.95 B 16.06]
t=368 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 23.14 P 16.48 B 15.93]
t=380 A1 observe() -> ok +11t [T 22.88 P 16.04 B 15.80]
t=391 A1 process(input_slot=0,station=0) -> started +11t [T 22.59 P 15.57 B 15.67]
t=423 A0 move_to(target_zone=1) -> pending +31t [T 21.82 P 14.31 B 15.32]
t=439 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=47) [T 21.44 P 13.68 B 17.14]
t=457 A1 process(input_slot=2,station=0) -> started +17t [T 21.01 P 12.97 B 16.94]
t=470 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=46) [T 20.70 P 12.46 B 16.80]
t=484 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 20.36 P 14.91 B 16.65]
t=497 A1 process(input_slot=1,station=0) -> started +12t [T 20.05 P 14.40 B 16.50]
t=517 A0 gather(resource_node=8) -> started +19t STALE(ended,age=46) [T 19.57 P 13.61 B 16.28]
t=530 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=32) [T 19.26 P 13.10 B 18.14]
t=543 A1 process(input_slot=3,station=0) -> started +12t [T 18.94 P 12.59 B 17.99]
t=555 A0 gather(resource_node=8) -> started +11t STALE(ended,age=37) [T 18.66 P 12.12 B 17.86]
t=568 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 18.34 P 14.60 B 17.72]
t=581 A1 move_to(target_zone=3) -> pending +12t [T 18.03 P 14.09 B 17.57]
t=592 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=36) [T 17.77 P 13.66 B 17.45]
t=606 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=24) [T 17.43 P 13.11 B 17.30]
t=617 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 17.17 P 12.68 B 17.18]
t=631 A1 gather(resource_node=10) -> started +13t STALE(ended,age=24) [T 16.83 P 12.12 B 17.02]
t=643 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=25) [T 16.54 P 11.65 B 16.89]
t=655 A0 deposit(target=0,slot=3) -> success +11t [T 16.26 P 11.18 B 18.76]
t=672 A0 process(input_slot=1,station=0) -> started +16t [T 15.85 P 10.51 B 18.57]
t=683 A1 gather(resource_node=10) -> started +10t STALE(ended,age=51) [T 15.58 P 10.08 B 18.45]
t=704 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=31) [T 15.08 P 9.25 B 20.22]
t=719 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=35) [T 14.72 P 8.66 B 20.05]
t=733 A0 process(input_slot=2,station=0) -> started +13t [T 14.38 P 8.11 B 19.90]
t=750 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=30) [T 13.98 P 7.44 B 19.71]
t=771 A1 deposit(target=0,slot=3) -> success +20t STALE(ended,age=20) [T 13.47 P 9.61 B 19.48]
t=785 A1 process(input_slot=1,station=0) -> started +13t [T 13.14 P 9.06 B 19.32]
t=803 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=69) [T 12.70 P 8.35 B 21.12]
t=817 A0 move_to(target_zone=1) -> pending +13t [T 12.37 P 7.80 B 20.97]
t=832 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=46) [T 12.01 P 10.21 B 20.80]
t=851 A1 process(input_slot=2,station=0) -> started +18t [T 11.55 P 9.47 B 20.59]
t=863 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=45) [T 11.26 P 8.99 B 20.46]
t=879 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=27) [T 10.88 P 11.36 B 20.29]
t=899 A1 move_to(target_zone=1) -> pending +19t [T 10.40 P 10.58 B 20.06]
t=915 A0 gather(resource_node=7) -> started +15t STALE(ended,age=51) [T 10.02 P 9.95 B 19.89]
t=930 A1 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=30) [T 9.66 P 9.36 B 19.72]
t=944 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=28) [T 9.32 P 8.80 B 19.57]
t=961 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=16) [T 8.91 P 8.14 B 19.38]
t=977 A1 gather(resource_node=7) -> started +15t STALE(ended,age=46) [T 8.53 P 7.51 B 19.20]
t=998 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=36) [T 8.02 P 6.68 B 18.97]
t=1022 A0 deposit(target=0,slot=2) -> success +23t [T 10.45 P 5.73 B 18.71]
t=1044 A1 move_to(target_zone=3) -> pending +21t STALE(ended,age=66) [T 9.92 P 4.87 B 18.46]
t=1068 A1 move_to(target_zone=0) -> pending +23t [T 9.34 P 3.92 B 18.20]
t=1086 A0 move_to(target_zone=3) -> pending +17t [T 8.91 P 3.22 B 18.00]
t=1101 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 8.55 P 2.63 B 17.83]
t=1116 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 8.19 P 2.03 B 17.67]
t=1133 A1 deposit(target=0,slot=2) -> success +16t STALE(ended,age=31) [T 10.78 P 1.37 B 17.48]
t=1148 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=31) [T 10.42 P 0.78 B 17.32]
t=1164 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=15) [T 10.04 P 0.15 B 17.14]
t=1181 A0 deposit(target=0,slot=2) -> success +16t STALE(ended,age=16) [T 9.63 P 2.96 B 16.95]
t=1272 A1 move_to(target_zone=3) -> pending +16t [T 7.45 P 0.00 B 15.95]
t=1286 A0 process(input_slot=1,station=0) -> started +13t [T 7.11 P 0.00 B 15.79]
t=1297 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=24) [T 6.85 P 0.00 B 15.67]
t=1328 A1 gather(resource_node=10) -> started +30t STALE(ended,age=30) [T 6.10 P 0.00 B 15.33]
t=1342 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 5.77 P 0.00 B 15.17]
t=1360 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=73) [T 8.34 P 0.00 B 14.97]
t=1375 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 7.98 P 0.00 B 14.81]
t=1386 A0 move_to(target_zone=1) -> pending +10t [T 7.71 P 0.00 B 14.69]
t=1395 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +8t STALE(ended,age=19) [T 7.50 P 0.00 B 14.59]
t=1408 A1 deposit(target=0,slot=3) -> success +12t [T 7.18 P 2.96 B 14.45]
t=1421 A1 process(input_slot=2,station=0) -> started +12t [T 6.87 P 2.45 B 14.30]
t=1434 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=47) [T 6.56 P 1.94 B 14.16]
t=1446 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 6.27 P 4.46 B 14.03]
t=1464 A1 process(input_slot=1,station=0) -> started +17t [T 5.84 P 3.76 B 13.83]
t=1486 A0 gather(resource_node=7) -> started +21t STALE(ended,age=51) [T 5.31 P 2.89 B 13.58]
t=1500 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=35) [T 7.98 P 2.34 B 13.43]
t=1510 A1 move_to(target_zone=3) -> pending +9t [T 7.74 P 1.95 B 13.32]
t=1538 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=51) [T 7.06 P 0.84 B 13.01]
t=1553 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=42) [T 6.70 P 0.25 B 12.84]
t=1565 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=26) [T 6.42 P 0.00 B 12.71]
t=1585 A1 gather(resource_node=10) -> started +19t STALE(ended,age=31) [T 5.94 P 0.00 B 12.49]
t=1595 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 5.70 P 0.00 B 12.38]
t=1606 A0 observe() -> ok +10t [T 5.46 P 0.00 B 12.27]
t=1619 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=23) [T 5.12 P 0.00 B 12.12]
t=1628 A0 deposit(target=0,slot=2) -> success +8t [T 7.90 P 0.00 B 12.02]
t=1640 A1 deposit(target=0,slot=2) -> success +11t STALE(ended,age=20) [T 7.62 P 2.96 B 11.88]
t=1649 A0 process(input_slot=1,station=0) -> started +8t [T 7.40 P 2.61 B 11.78]
t=1659 A1 process(input_slot=1,station=0) -> started +9t [T 7.16 P 2.21 B 11.67]
t=1676 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 6.75 P 4.54 B 11.49]
t=1689 A1 move_to(target_zone=3) -> pending +12t [T 6.44 P 4.03 B 11.34]
t=1701 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=51) [T 9.15 P 3.56 B 11.21]
t=1716 A0 move_to(target_zone=1) -> pending +14t [T 8.79 P 2.97 B 11.04]
t=1727 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=37) [T 8.53 P 2.54 B 10.92]
t=1740 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=23) [T 8.22 P 2.02 B 10.78]
t=1755 A1 gather(resource_node=10) -> started +14t STALE(ended,age=27) [T 7.86 P 1.43 B 10.61]
t=1769 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 7.52 P 0.88 B 10.46]
t=1784 A0 gather(resource_node=8) -> started +14t STALE(ended,age=43) [T 7.16 P 0.29 B 10.29]
t=1798 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=28) [T 6.82 P 0.00 B 10.14]
t=1812 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=27) [T 6.49 P 0.00 B 9.98]
t=1824 A1 deposit(target=0,slot=2) -> success +11t STALE(ended,age=25) [T 6.20 P 2.96 B 9.85]
t=1835 A1 process(input_slot=1,station=0) -> started +10t [T 5.94 P 2.53 B 9.73]
t=1846 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=33) [T 5.67 P 2.09 B 9.61]
t=1858 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 5.38 P 4.62 B 9.48]
t=1873 A0 deposit(target=0,slot=2) -> success +14t STALE(ended,age=26) [T 5.02 P 4.03 B 11.31]
t=1887 A1 move_to(target_zone=3) -> pending +13t [T 4.69 P 3.48 B 11.16]
t=1910 A0 process(input_slot=1,station=0) -> started +22t [T 4.14 P 2.58 B 10.90]
t=1924 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=36) [T 3.80 P 2.02 B 10.75]
t=1937 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 3.49 P 1.51 B 12.60]
t=1948 A0 move_to(target_zone=1) -> pending +10t [T 3.22 P 1.08 B 12.48]
t=1959 A1 gather(resource_node=10) -> started +10t STALE(ended,age=34) [T 2.96 P 0.65 B 12.36]
t=1971 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=22) [T 2.67 P 0.17 B 12.23]
t=1984 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 2.36 P 0.00 B 12.09]
t=2005 A0 gather(resource_node=7) -> started +20t STALE(ended,age=33) [T 1.86 P 0.00 B 11.85]
t=2024 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=39) [T 1.40 P 0.00 B 11.64]
t=2038 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=32) [T 1.06 P 0.00 B 11.49]
t=2050 A1 deposit(target=0,slot=2) -> success +11t STALE(ended,age=25) [T 0.78 P 2.96 B 11.36]
t=2066 A1 process(input_slot=1,station=0) -> started +15t [T 0.39 P 2.33 B 11.18]
t=2080 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=41) [T 0.06 P 1.78 B 11.03]
t=2098 A0 deposit(target=0,slot=2) -> success +17t STALE(ended,age=17) [T 2.98 P 1.07 B 10.83]
t=2113 A0 process(input_slot=1,station=0) -> started +14t [T 2.62 P 0.48 B 10.66]
t=2131 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=64) [T 2.18 P 2.96 B 10.46]
t=2146 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=32) [T 4.82 P 2.37 B 10.30]
t=2160 A1 move_to(target_zone=3) -> pending +13t [T 4.49 P 1.82 B 10.14]
t=2173 A0 move_to(target_zone=1) -> pending +12t [T 4.18 P 1.31 B 10.00]
t=2185 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 3.89 P 0.84 B 9.87]
t=2197 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=23) [T 3.60 P 0.36 B 9.73]
t=2210 A1 gather(resource_node=10) -> started +12t STALE(ended,age=24) [T 3.29 P 0.00 B 9.59]
t=2224 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 2.95 P 0.00 B 9.44]
t=2237 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=39) [T 2.64 P 0.00 B 9.29]
t=2254 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=29) [T 2.23 P 0.00 B 9.11]
t=2271 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=33) [T 1.82 P 0.00 B 8.92]
t=2285 A1 deposit(target=0,slot=2) -> success +13t STALE(ended,age=30) [T 1.49 P 2.96 B 8.76]
t=2300 A0 deposit(target=0,slot=1) -> success +14t STALE(ended,age=28) [T 4.13 P 2.37 B 8.60]
t=2315 A1 move_to(target_zone=3) -> pending +14t [T 3.77 P 1.78 B 8.43]
t=2330 A0 move_to(target_zone=1) -> pending +14t [T 3.41 P 1.19 B 8.27]
t=2345 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 3.05 P 0.60 B 8.10]
t=2359 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=28) [T 2.71 P 0.05 B 7.95]
t=2377 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=31) [T 2.28 P 0.00 B 7.75]
t=2393 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=33) [T 1.90 P 0.00 B 7.57]
t=2406 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=28) [T 1.58 P 0.00 B 7.43]
t=2492 A1 deposit(target=0,slot=2) -> success +9t STALE(ended,age=85) [T 0.00 P 2.96 B 6.48]
t=2504 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=110) [T 0.00 P 2.49 B 6.35]
t=2516 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=11) [T 2.98 P 2.02 B 6.21]
t=2530 A1 process(input_slot=1,station=0) -> started +13t [T 2.64 P 1.46 B 6.06]
t=2542 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 2.35 P 3.99 B 5.93]
t=2552 A0 move_to(target_zone=1) -> pending +9t [T 2.11 P 3.60 B 5.82]
t=2560 A1 move_to(target_zone=3) -> pending +7t [T 1.92 P 3.28 B 5.73]
t=2581 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=20) [T 1.42 P 2.46 B 5.50]
t=2590 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=37) [T 1.20 P 2.10 B 5.40]
t=2602 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.91 P 1.63 B 5.26]
t=2614 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=32) [T 0.62 P 1.16 B 5.13]
