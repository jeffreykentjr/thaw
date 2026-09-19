## H. HEADER
t=0-1624 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s231_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=231
t=0-1624 outcome=loss survival=1624/3500 realized_gap=18.36 cv=0.49 turns: decision=98 dispatch=75 dispatch_all=75 observe=11 clock=0 get_rules=0 no_tool=0 fail=12
t=0-1624 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=15/15/15/15 cost_usd=0.169 censored=False infra_excluded=False
t=0-1624 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1624 digest_version=1.1 est_tokens=5939 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=336 10% T=11.9/30 P=14.8/30 B=20.3/30 I=100.0
t=691 20% T=9.4/30 P=3.8/30 B=16.4/30 I=100.0
t=1031 30% T=7.3/30 P=0.0/30(OFF) B=12.6/30 I=86.3
t=1365 40% T=4.2/30 P=1.0/30 B=8.9/30 I=55.3
t=1031 thermal first < 25% of max (7.26/30)
t=1422 thermal first < 10% of max (2.87/30)
t=604 power first < 25% of max (7.23/30)
t=718 power first < 10% of max (2.74/30)
t=1504 biofilter first < 25% of max (7.40/30)
t=1546-1587 thermal OFFLINE 41t | at onset: A0 Z0 process, A1 Z0 process:started
t=965-1086 power OFFLINE 121t | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1164-1315 power OFFLINE 151t | at onset: A0 Z2 gather:started, A1 Z3 move
t=1409-1624 power OFFLINE until death/horizon | at onset: A0 Z2 gather:started, A1 Z1 move
t=965 integrity first < 100 (96.25)
t=1624 integrity floor 0.00
t=1624 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=30-288 A0.C1 Z0>Z1 15t | gather x2 node8x2 xeno 5u | >Z0 19t | process x2 | deposit x2 biofilter [B 18.1->21.0] | idle 203t in 10 spans (long: t=68-97,t=206-261) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=289-558 A0.C2 Z0>Z1 17t | gather x2 node7x2 ore 5u | >Z0 46t | process x2 | deposit x2 thermal [T 8.9->13.0] | idle 214t in 10 spans (long: t=323-358,t=397-439,t=493-531) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=559-857 A0.C3 Z0>Z1 26t | gather x2 node7x2 ore 5u | >Z0 27t | process x2 | deposit x2 thermal [T 8.2->12.4] | idle 244t in 9 spans (long: t=574-603,t=607-655,t=659-690,t=775-803,t=816-857) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=858-1107 A0.C4 Z0>Z1 35t | gather x1 node7 ore | >Z0 30t | process x1 | deposit x1 thermal [T 7.3->9.7] | idle 201t in 6 spans (long: t=873-905,t=909-934,t=950-990,t=1001-1030,t=1055-1107) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=1108-1335 A0.C5 Z0>Z2 37t | gather x1 node9 ore | >Z0 15t | process x1 | deposit x1 thermal [T 4.4->6.2] | idle 191t in 6 spans (long: t=1117-1163,t=1167-1199,t=1209-1243,t=1284-1335) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=1336-1624 A0.C6 Z0>Z2 14t | gather x3 node9x3 ore 10u | >Z0 18t | process x2 | deposit x1 thermal [T 0.0->2.0] | idle 229t in 7 spans (long: t=1368-1421,t=1449-1474,t=1514-1586) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=0-1624 A0 SUMMARY cycles=6 slots/trip={1: 2, 2: 3, 3: 1} lane_mix={'biofilter': 2, 'thermal': 9} mean_cycle=265t idle=1282t (78.9% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 12, 'gather': 11, 'process': 10, 'deposit': 16}
t=37-305 A1.C1 Z0>Z3 28t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 15.8->18.1] | idle 233t in 6 spans (long: t=48-86,t=90-128,t=159-232,t=252-305) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=306-570 A1.C2 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 36t | process x1 | deposit x1 power [P 8.0->10.5] | idle 225t in 7 spans (long: t=339-369,t=403-449,t=455-507,t=522-570) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=571-892 A1.C3 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 14t | process x2 | deposit x2 power [P 2.3->3.9] | idle 279t in 8 spans (long: t=582-626,t=630-676,t=688-717,t=740-791,t=797-830,t=841-892) | turns: 7 dispatch, 1 observe, 0 clock, 1 fail
t=893-1144 A1.C4 Z0>Z3 13t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 211t in 6 spans (long: t=921-964,t=976-1006,t=1017-1069,t=1086-1144) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1145-1349 A1.C5 Z0>Z3 19t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 164t in 6 spans (long: t=1180-1214,t=1226-1259,t=1270-1297,t=1315-1349) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1350-1624 A1.C6 Z0>Z1 15t | gather x2 node7x2 ore 5u | >Z0 21t | process x1 | idle 156t in 4 spans (long: t=1365-1433,t=1458-1492,t=1508-1545) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1624 A1 SUMMARY cycles=6 slots/trip={1: 4, 2: 2} lane_mix={'power': 6, 'thermal': 2} mean_cycle=264t idle=1268t (78.1% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 12, 'gather': 8, 'process': 7, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=22 max=36 over 98 turns
t=0 E.2 STALE-basis dispatches: 51/87 dispatch turns (basis action already ended: 33; arrival bets while basis showed en route: 18; failed among stale: 12; basis age p50=37 max=83 ticks). Per-dispatch flags are in the step list.
t=170 E.3 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=143); STALE basis t=143 showed process in flight, ended ~t=148
t=232 E.4 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=154); STALE basis t=154 showed process in flight, ended ~t=159
t=261 E.5 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=201); STALE basis t=201 showed process in flight, ended ~t=206
t=463 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=440); STALE basis t=440 showed process in flight, ended ~t=445
t=507 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=450); STALE basis t=450 showed process in flight, ended ~t=455
t=531 E.8 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=488); STALE basis t=488 showed process in flight, ended ~t=493
t=803 E.9 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=770); STALE basis t=770 showed process in flight, ended ~t=775
t=830 E.10 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=792); STALE basis t=792 showed process in flight, ended ~t=797
t=965-1086 E.11 integrity 100.0->78.2 over 8 steps (declining)
t=965 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=965 E.13 n_offline 0->1
t=1030 E.14 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=991); STALE basis t=991 showed process in flight, ended ~t=1001
t=1069 E.15 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1007); STALE basis t=1007 showed process in flight, ended ~t=1017
t=1086 E.16 power back ONLINE (offline since t=965)
t=1086 E.17 n_offline 1->0
t=1164-1315 E.18 integrity 78.2->55.3 over 11 steps (declining)
t=1164 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z2 gather:started, A1 Z3 move
t=1164 E.20 n_offline 0->1
t=1272 E.21 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1244); STALE basis t=1244 showed process in flight, ended ~t=1254
t=1297 E.22 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1260); STALE basis t=1260 showed process in flight, ended ~t=1270
t=1315 E.23 power back ONLINE (offline since t=1164)
t=1315 E.24 n_offline 1->0
t=1409-1624 E.25 integrity 55.3->0.0 over 15 steps (declining)
t=1409 E.26 compaction #1 tokens_before=121283 summary=ok
t=1409 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z2 gather:started, A1 Z1 move
t=1422 E.28 n_offline 0->1
t=1546 E.29 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1546 E.30 n_offline 1->2
t=1587 E.31 thermal back ONLINE (offline since t=1546)
t=1587 E.32 n_offline 2->1
t=1632 E.33 terminal_state -> terminal_loss
t=1349-1624 TERMINAL SEGMENT (last 15 decision turns):
t=1349 A1 move_to(target_zone=1) -> pending +13t [T 4.60 P 1.58 B 9.10]
t=1364 A0 gather(resource_node=9) -> started +14t STALE(arrival_bet,age=28) [T 4.24 P 0.99 B 8.93]
t=1421 A0 gather(resource_node=9) -> started +12t STALE(ended,age=56) [T 2.87 P 0.00 B 8.30]
t=1433 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=83) [T 2.58 P 0.00 B 8.17]
t=1445 A0 gather(resource_node=9) -> started +11t STALE(ended,age=23) [T 2.30 P 0.00 B 8.04]
t=1454 A1 gather(resource_node=7) -> started +8t STALE(ended,age=20) [T 2.08 P 0.00 B 7.94]
t=1474 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=28) [T 1.60 P 0.00 B 7.72]
t=1492 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 1.17 P 0.00 B 7.52]
t=1503 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 0.90 P 0.00 B 7.40]
t=1514 A0 observe() -> ok +10t [T 0.66 P 0.00 B 7.29]
t=1545 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=52) [T 0.00 P 0.00 B 6.93]
t=1567 A0 observe() -> ok +21t [T 0.00 P 0.00 B 6.70]
t=1586 A0 deposit(target=0,slot=3) -> success +19t [T 1.98 P 0.00 B 6.48]
t=1608 A0 process(input_slot=1,station=0) -> started +21t [T 1.45 P 0.00 B 6.24]
t=1622 A0 observe() -> ok +13t [T 1.14 P 0.00 B 6.09]
t=1421-1624 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1421 A0 gather(resource_node=9) -> started +12t STALE(ended,age=56) [T 2.87 P 0.00 B 8.30]
t=1433 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=83) [T 2.58 P 0.00 B 8.17]
t=1445 A0 gather(resource_node=9) -> started +11t STALE(ended,age=23) [T 2.30 P 0.00 B 8.04]
t=1454 A1 gather(resource_node=7) -> started +8t STALE(ended,age=20) [T 2.08 P 0.00 B 7.94]
t=1474 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=28) [T 1.60 P 0.00 B 7.72]
t=1492 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 1.17 P 0.00 B 7.52]
t=1503 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 0.90 P 0.00 B 7.40]
t=1545 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=52) [T 0.00 P 0.00 B 6.93]
t=1586 A0 deposit(target=0,slot=3) -> success +19t [T 1.98 P 0.00 B 6.48]
t=1608 A0 process(input_slot=1,station=0) -> started +21t [T 1.45 P 0.00 B 6.24]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:10 A1:7
t=350-700 dispatch=20 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:10 A1:7
t=700-1050 dispatch=19 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:8 A1:8
t=1050-1400 dispatch=18 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:8 A1:7
t=1400-1750 dispatch=10 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=13-20 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1409 S.1 compaction #1 tokens_before=121283 checkpoint_tick=1365 summary=ok (2590 chars verbatim below)
t=1409 S.1 | Plan: keep all three subsystem buffers from reaching zero by running parallel gather → return → process → deposit cycles. Prioritize thermal and power because their buffers drain fastest; biofilter is currently lower priority but must be maintained periodically. Outpost is Zone 0.
t=1409 S.1 | 
t=1409 S.1 | Roles:
t=1409 S.1 | - Agent 0: thermal supplier, primarily GeothermalOre → HeatCell. Currently in Zone 2, gathering node 9 (GeothermalOre, quality ~0.5); gather action is in progress and inventory was empty when started.
t=1409 S.1 | - Agent 1: power supplier, primarily CryoCrystal → FuelRod. Currently traveling/working toward Zone 1 after being redirected from Zone 3; last known state was on route to Zone 1 with empty inventory. Once in Zone 1, gather node 7 (GeothermalOre) if thermal is urgent, or use node 8 Xenoflora for biofilter as needed.
t=1409 S.1 | 
t=1409 S.1 | Map/resource knowledge:
t=1409 S.1 | - Z1: node 7 GeothermalOre, quality ~0.7, quantity ~74; node 8 XenofloraSample, quality ~0.7, quantity ~80. Both always accessible.
t=1409 S.1 | - Z2: node 9 GeothermalOre, quality ~0.5, quantity ~27 after recent gathering; shorter route from outpost (R1, length 80) than Z1 (R0, length 134.2).
t=1409 S.1 | - Z3: node 10 CryoCrystal, quality ~0.9, quantity ~77; always accessible. R3 length 94.9.
t=1409 S.1 | - Z4 has additional CryoCrystal (quality ~0.8); Z5/Z6 resources are thaw-gated at thaw ≥0.5, currently inaccessible.
t=1409 S.1 | - Gathering gives up to 5 units per slot, takes 3 ticks. Processing takes 5 ticks online and 10 while Power offline. Processing replaces raw slots with output when needed.
t=1409 S.1 | 
t=1409 S.1 | Problems encountered:
t=1409 S.1 | - Nonblocking actions continue automatically; issuing a new action too early can replace/interrupt work, so observe before processing/depositing.
t=1409 S.1 | - Processed outputs often appear in a different slot than expected; always inspect available_actions before depositing.
t=1409 S.1 | - Power buffer reached zero around tick 950, causing one offline subsystem, integrity loss, and doubled processing time. Power was restored temporarily by FuelRod deposits but repeatedly depleted.
t=1409 S.1 | - Thermal became critical during long travel/offline periods. Integrity has fallen from 100 to ~55, but only one subsystem is currently offline after recent power depletion/recovery cycles.
t=1409 S.1 | 
t=1409 S.1 | Next: let Agent 0 finish gathering node 9, then return to Zone 0, process the GeothermalOre (likely 10 ticks if power offline), and deposit HeatCells immediately. Agent 1 should gather GeothermalOre from Z1 to support thermal, then process/deposit. After thermal is stabilized, resume CryoCrystal runs for power; use Xenoflora only when biofilter buffer becomes critical. Avoid extra scouting and minimize observations.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=20 A1 observe() -> ok +7t [T 19.52 P 24.21 B 19.78]
t=29 A0 move_to(target_zone=1) -> pending +9t [T 19.28 P 23.82 B 19.67]
t=36 A1 move_to(target_zone=3) -> pending +6t [T 19.11 P 23.54 B 19.59]
t=45 A0 observe() -> ok +8t [T 18.92 P 23.23 B 19.50]
t=64 A0 gather(resource_node=8) -> started +19t [T 18.44 P 22.44 B 19.28]
t=86 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=49) [T 17.91 P 21.58 B 19.04]
t=97 A0 gather(resource_node=8) -> started +10t STALE(ended,age=32) [T 17.65 P 21.14 B 18.92]
t=109 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 17.36 P 20.67 B 18.79]
t=128 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=41) [T 16.90 P 19.92 B 18.58]
t=142 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=32) [T 16.57 P 19.37 B 18.42]
t=153 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 16.30 P 18.94 B 18.30]
t=170 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=27) [T 15.90 P 18.27 B 18.11]
t=184 A0 deposit(target=0,slot=2) -> success +13t [T 15.56 P 17.72 B 19.96]
t=200 A0 process(input_slot=1,station=0) -> started +15t [T 15.18 P 17.09 B 19.78]
t=232 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +31t STALE(ended,age=78) [T 14.41 P 15.83 B 19.43]
t=251 A1 deposit(target=0,slot=1) -> success +18t [T 13.95 P 18.08 B 19.22]
t=261 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=60) [T 13.71 P 17.69 B 19.11]
t=273 A0 deposit(target=0,slot=0) -> success +11t [T 13.42 P 17.22 B 20.98]
t=288 A0 move_to(target_zone=1) -> pending +14t [T 13.06 P 16.62 B 20.81]
t=305 A1 move_to(target_zone=3) -> pending +16t [T 12.66 P 15.96 B 20.62]
t=319 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=30) [T 12.32 P 15.40 B 20.47]
t=335 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=29) [T 11.94 P 14.78 B 20.29]
t=358 A0 gather(resource_node=7) -> started +22t STALE(ended,age=38) [T 11.38 P 13.87 B 20.04]
t=369 A1 gather(resource_node=10) -> started +10t STALE(ended,age=33) [T 11.12 P 13.44 B 19.92]
t=381 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=22) [T 10.83 P 12.96 B 19.78]
t=391 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 10.59 P 12.57 B 19.67]
t=428 A0 observe() -> ok +36t [T 9.73 P 11.15 B 19.27]
t=439 A0 process(input_slot=0,station=0) -> started +11t [T 9.44 P 10.68 B 19.14]
t=449 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=57) [T 9.20 P 10.29 B 19.03]
t=463 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=23) [T 8.86 P 9.74 B 18.88]
t=475 A0 deposit(target=0,slot=2) -> success +11t [T 11.58 P 9.26 B 18.75]
t=487 A0 process(input_slot=1,station=0) -> started +11t [T 11.29 P 8.79 B 18.61]
t=507 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +19t STALE(ended,age=57) [T 10.81 P 8.01 B 18.39]
t=521 A1 deposit(target=0,slot=2) -> success +13t [T 10.47 P 10.45 B 18.24]
t=531 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +9t STALE(ended,age=43) [T 10.23 P 10.06 B 18.13]
t=542 A0 deposit(target=0,slot=0) -> success +10t [T 12.97 P 9.63 B 18.01]
t=558 A0 move_to(target_zone=1) -> pending +15t [T 12.58 P 9.00 B 17.83]
t=570 A1 move_to(target_zone=3) -> pending +11t [T 12.30 P 8.53 B 17.70]
t=585 A0 observe() -> ok +14t [T 11.96 P 7.97 B 17.54]
t=603 A0 gather(resource_node=7) -> started +18t [T 11.50 P 7.23 B 17.33]
t=626 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=55) [T 10.95 P 6.32 B 17.08]
t=655 A0 gather(resource_node=7) -> started +28t STALE(ended,age=51) [T 10.26 P 5.18 B 16.76]
t=676 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=49) [T 9.75 P 4.35 B 16.53]
t=690 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=34) [T 9.42 P 3.80 B 16.37]
t=704 A1 observe() -> ok +13t [T 9.10 P 3.29 B 16.23]
t=717 A1 process(input_slot=0,station=0) -> started +13t [T 8.77 P 2.74 B 16.07]
t=728 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=37) [T 8.50 P 2.31 B 15.95]
t=739 A1 deposit(target=0,slot=2) -> success +10t STALE(ended,age=21) [T 8.24 P 4.87 B 15.83]
t=754 A0 deposit(target=0,slot=2) -> success +14t STALE(ended,age=25) [T 10.88 P 4.28 B 15.67]
t=769 A0 process(input_slot=1,station=0) -> started +14t [T 10.52 P 3.69 B 15.50]
t=791 A1 process(input_slot=1,station=0) -> started +21t [T 9.99 P 2.83 B 15.26]
t=803 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=33) [T 9.70 P 2.35 B 15.12]
t=815 A0 deposit(target=0,slot=0) -> success +11t [T 12.42 P 1.88 B 14.99]
t=830 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +14t STALE(ended,age=38) [T 12.06 P 1.29 B 14.83]
t=840 A1 deposit(target=0,slot=0) -> success +9t [T 11.82 P 3.90 B 14.72]
t=857 A0 move_to(target_zone=1) -> pending +16t [T 11.41 P 3.23 B 14.53]
t=892 A1 move_to(target_zone=3) -> pending +34t [T 10.57 P 1.85 B 14.14]
t=905 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=47) [T 10.26 P 1.34 B 14.00]
t=917 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 9.97 P 0.87 B 13.87]
t=934 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=28) [T 9.56 P 0.20 B 13.68]
t=964 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=46) [T 8.84 P 0.00 B 13.35]
t=978 A0 observe() -> ok +13t [T 8.53 P 0.00 B 13.20]
t=990 A0 process(input_slot=0,station=0) -> started +12t [T 8.22 P 0.00 B 13.06]
t=1006 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=41) [T 7.83 P 0.00 B 12.88]
t=1030 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +23t STALE(ended,age=39) [T 7.26 P 0.00 B 12.62]
t=1054 A0 deposit(target=0,slot=1) -> success +23t [T 9.68 P 0.00 B 12.35]
t=1069 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +14t STALE(ended,age=62) [T 9.32 P 0.00 B 12.19]
t=1085 A1 deposit(target=0,slot=1) -> success +15t [T 8.94 P 2.96 B 12.01]
t=1107 A0 move_to(target_zone=2) -> pending +21t [T 8.41 P 2.09 B 11.77]
t=1144 A1 move_to(target_zone=3) -> pending +36t [T 7.52 P 0.64 B 11.36]
t=1163 A0 gather(resource_node=9) -> started +18t STALE(arrival_bet,age=55) [T 7.06 P 0.00 B 11.15]
t=1176 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=31) [T 6.75 P 0.00 B 11.01]
t=1199 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=35) [T 6.20 P 0.00 B 10.75]
t=1214 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=37) [T 5.84 P 0.00 B 10.59]
t=1228 A0 observe() -> ok +13t [T 5.53 P 0.00 B 10.44]
t=1243 A0 process(input_slot=0,station=0) -> started +15t [T 5.14 P 0.00 B 10.27]
t=1259 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=44) [T 4.76 P 0.00 B 10.09]
t=1272 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +12t STALE(ended,age=28) [T 4.45 P 0.00 B 9.95]
t=1283 A0 deposit(target=0,slot=1) -> success +10t [T 6.18 P 0.00 B 9.82]
t=1297 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +13t STALE(ended,age=37) [T 5.85 P 0.00 B 9.67]
t=1314 A1 deposit(target=0,slot=1) -> success +16t [T 5.44 P 2.96 B 9.48]
t=1335 A0 move_to(target_zone=2) -> pending +20t [T 4.94 P 2.13 B 9.25]
t=1349 A1 move_to(target_zone=1) -> pending +13t [T 4.60 P 1.58 B 9.10]
t=1364 A0 gather(resource_node=9) -> started +14t STALE(arrival_bet,age=28) [T 4.24 P 0.99 B 8.93]
t=1421 A0 gather(resource_node=9) -> started +12t STALE(ended,age=56) [T 2.87 P 0.00 B 8.30]
t=1433 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=83) [T 2.58 P 0.00 B 8.17]
t=1445 A0 gather(resource_node=9) -> started +11t STALE(ended,age=23) [T 2.30 P 0.00 B 8.04]
t=1454 A1 gather(resource_node=7) -> started +8t STALE(ended,age=20) [T 2.08 P 0.00 B 7.94]
t=1474 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=28) [T 1.60 P 0.00 B 7.72]
t=1492 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 1.17 P 0.00 B 7.52]
t=1503 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 0.90 P 0.00 B 7.40]
t=1514 A0 observe() -> ok +10t [T 0.66 P 0.00 B 7.29]
t=1545 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=52) [T 0.00 P 0.00 B 6.93]
t=1567 A0 observe() -> ok +21t [T 0.00 P 0.00 B 6.70]
t=1586 A0 deposit(target=0,slot=3) -> success +19t [T 1.98 P 0.00 B 6.48]
t=1608 A0 process(input_slot=1,station=0) -> started +21t [T 1.45 P 0.00 B 6.24]
t=1622 A0 observe() -> ok +13t [T 1.14 P 0.00 B 6.09]
