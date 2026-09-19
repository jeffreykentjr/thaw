## H. HEADER
t=0-1709 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s223_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=223
t=0-1709 outcome=loss survival=1709/3500 realized_gap=17.59 cv=0.53 turns: decision=121 dispatch=91 dispatch_all=91 observe=25 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1709 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=20/20/20/20 cost_usd=0.198 censored=False infra_excluded=False
t=0-1709 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1709 digest_version=1.1 est_tokens=5837 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=327 10% T=18.2/30 P=18.1/30 B=16.4/30 I=100.0
t=686 20% T=9.5/30 P=6.0/30 B=16.4/30 I=100.0
t=1041 30% T=4.0/30 P=0.0/30 B=14.5/30 I=100.0
t=1396 40% T=4.5/30 P=3.0/30 B=10.6/30 I=58.3
t=794 thermal first < 25% of max (6.94/30)
t=965 thermal first < 10% of max (2.84/30)
t=669 power first < 25% of max (6.67/30)
t=794 power first < 10% of max (1.75/30)
t=1585-1709 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 deposit:success
t=1055-1288 power OFFLINE 233t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1378-1396 power OFFLINE 18t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=1474-1585 power OFFLINE 111t | at onset: A0 Z1 gather, A1 Z3 gather:started
t=1666-1709 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=1055 integrity first < 100 (97.90)
t=1709 integrity floor 0.00
t=1709 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=27-326 A0.C1 Z0>Z1 17t | gather x2 node7x2 ore 5u | >Z0 18t | process x2 | deposit x2 thermal [T 15.5->19.2] | idle 246t in 8 spans (long: t=82-107,t=147-196,t=197-239,t=245-283,t=284-326) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=327-617 A0.C2 Z0>Z1 34t | gather x2 node8x2 xeno 5u | >Z0 20t | process x2 | deposit x2 biofilter [B 14.5->17.6] | idle 237t in 8 spans (long: t=342-372,t=376-412,t=416-445,t=481-510,t=528-579,t=580-617) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=618-883 A0.C3 Z0>Z1 28t | gather x1 node8 xeno | >Z0 18t | process x1 | deposit x1 biofilter [B 14.7->16.6] | idle 223t in 5 spans (long: t=649-685,t=701-793,t=799-852,t=853-883) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=884-1086 A0.C4 Z0>Z1 28t | gather x2 node7x2 ore 5u | >Z0 25t | process x2 | deposit x2 thermal [T 1.9->6.7] | idle 149t in 8 spans (long: t=899-925,t=1016-1054,t=1055-1086) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1087-1410 A0.C5 Z0>Z1 26t | gather x2 node7x2 ore 5u | >Z0 16t | process x2 | deposit x2 thermal [T 0.8->4.9] | idle 263t in 10 spans (long: t=1193-1264,t=1378-1410) | turns: 8 dispatch, 0 observe, 0 clock, 2 fail
t=1411-1629 A0.C6 Z0>Z1 21t | gather x2 node8x2 xeno 5u | >Z0 19t | process x3 | deposit x2 biofilter [B 8.8->12.1] | idle 148t in 9 spans (long: t=1499-1528,t=1565-1596) | turns: 9 dispatch, 2 observe, 0 clock, 1 fail
t=1630-1709 A0.C7 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 ?t | idle 44t in 3 spans | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1709 A0 SUMMARY cycles=7 slots/trip={1: 1, 2: 6} lane_mix={'thermal': 8, 'biofilter': 5} mean_cycle=239t idle=1310t (76.7% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 14, 'gather': 13, 'process': 12, 'deposit': 14}
t=35-360 A1.C1 Z0>Z3 17t | gather x2 node10x2 cryo 5u | >Z0 24t | process x2 | deposit x2 power [P 16.3->18.8] | idle 280t in 8 spans (long: t=64-99,t=159-229,t=258-310,t=311-360) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=361-599 A1.C2 Z0>Z4 23t | gather x2 node11x2 cryo 5u | >Z0 21t | process x1 | deposit x1 power [P 9.8->11.4] | idle 180t in 6 spans (long: t=405-434,t=492-549,t=550-599) | turns: 6 dispatch, 2 observe, 0 clock, 0 fail
t=600-1072 A1.C3 Z0>Z3 18t | gather x2 node10x2 cryo 10u | >Z0 16t | process x3 | deposit x3 power [P 1.7->5.1] | idle 420t in 10 spans (long: t=633-668,t=672-703,t=755-808,t=824-868,t=874-911,t=912-1072) | turns: 10 dispatch, 2 observe, 0 clock, 0 fail
t=1073-1419 A1.C4 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x2 power [P 0.0->3.0] | idle 294t in 10 spans (long: t=1084-1112,t=1177-1208,t=1219-1275,t=1288-1336,t=1342-1387) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=1420-1643 A1.C5 Z0>Z3 12t | gather x2 node10x2 cryo 5u | >Z0 35t | process x1 | deposit x1 power [P 0.0->3.0] | idle 180t in 6 spans (long: t=1505-1541,t=1552-1584,t=1585-1643) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=1644-1709 A1.C6 Z0>Z3 12t | gather x2 node10x2 cryo | idle 27t in 2 spans | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1709 A1 SUMMARY cycles=6 slots/trip={2: 6} lane_mix={'power': 12} mean_cycle=278t idle=1381t (80.8% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 11, 'gather': 12, 'process': 9, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=19 max=43 over 121 turns
t=0 E.2 STALE-basis dispatches: 49/96 dispatch turns (basis action already ended: 34; arrival bets while basis showed en route: 15; failed among stale: 5; basis age p50=27 max=86 ticks). Per-dispatch flags are in the step list.
t=1055-1288 E.3 integrity 100.0->63.1 over 15 steps (declining)
t=1055 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1055 E.5 n_offline 0->1
t=1254 E.6 compaction #1 tokens_before=120848 summary=ok
t=1275 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1209); STALE basis t=1209 showed process in flight, ended ~t=1219
t=1288 E.8 power back ONLINE (offline since t=1055)
t=1288 E.9 n_offline 1->0
t=1298 E.10 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1265); STALE basis t=1265 showed process in flight, ended ~t=1275
t=1356 E.11 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1329); STALE basis t=1329 showed process in flight, ended ~t=1334
t=1378-1396 E.12 integrity 63.1->58.3 over 3 steps (declining)
t=1378 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=1378 E.14 n_offline 0->1
t=1387 E.15 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1337); STALE basis t=1337 showed process in flight, ended ~t=1342
t=1396 E.16 power back ONLINE (offline since t=1378)
t=1396 E.17 n_offline 1->0
t=1474-1709 E.18 integrity 58.3->0.0 over 20 steps (declining)
t=1474 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1474 E.20 n_offline 0->1
t=1585 E.21 power back ONLINE (offline since t=1474)
t=1585 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 deposit:success
t=1608 E.23 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1597); STALE basis t=1597 showed process in flight, ended ~t=1602
t=1666 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1666 E.25 n_offline 1->2
t=1718 E.26 terminal_state -> terminal_loss
t=1528-1709 TERMINAL SEGMENT (last 15 decision turns):
t=1528 A0 process(input_slot=0,station=0) -> started +25t [T 1.30 P 0.00 B 9.12]
t=1541 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=47) [T 0.99 P 0.00 B 8.98]
t=1553 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=24) [T 0.70 P 0.00 B 8.84]
t=1564 A0 deposit(target=0,slot=2) -> success +10t STALE(ended,age=10) [T 0.44 P 0.00 B 10.72]
t=1584 A1 deposit(target=0,slot=2) -> success +19t STALE(ended,age=42) [T 0.00 P 2.96 B 10.50]
t=1596 A0 process(input_slot=1,station=0) -> started +11t [T 0.00 P 2.49 B 10.37]
t=1608 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 0.00 P 2.02 B 10.24]
t=1617 A0 deposit(target=0,slot=0) -> success +8t [T 0.00 P 1.66 B 12.14]
t=1629 A0 move_to(target_zone=1) -> pending +11t [T 0.00 P 1.19 B 12.01]
t=1643 A1 move_to(target_zone=3) -> pending +13t [T 0.00 P 0.64 B 11.85]
t=1655 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 0.00 P 0.17 B 11.72]
t=1665 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 0.00 P 0.00 B 11.61]
t=1677 A0 gather(resource_node=7) -> started +11t STALE(ended,age=21) [T 0.00 P 0.00 B 11.48]
t=1686 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 0.00 P 0.00 B 11.38]
t=1697 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=19) [T 0.00 P 0.00 B 11.25]
t=1596-1709 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1596 A0 process(input_slot=1,station=0) -> started +11t [T 0.00 P 2.49 B 10.37]
t=1608 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 0.00 P 2.02 B 10.24]
t=1617 A0 deposit(target=0,slot=0) -> success +8t [T 0.00 P 1.66 B 12.14]
t=1629 A0 move_to(target_zone=1) -> pending +11t [T 0.00 P 1.19 B 12.01]
t=1643 A1 move_to(target_zone=3) -> pending +13t [T 0.00 P 0.64 B 11.85]
t=1655 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 0.00 P 0.17 B 11.72]
t=1665 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 0.00 P 0.00 B 11.61]
t=1677 A0 gather(resource_node=7) -> started +11t STALE(ended,age=21) [T 0.00 P 0.00 B 11.48]
t=1686 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 0.00 P 0.00 B 11.38]
t=1697 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=19) [T 0.00 P 0.00 B 11.25]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=350-700 dispatch=19 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=700-1050 dispatch=16 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=1050-1400 dispatch=21 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:9 A1:8
t=1400-1750 dispatch=23 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:9
t=12-19 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1254 S.1 compaction #1 tokens_before=120848 checkpoint_tick=1209 summary=ok (2400 chars verbatim below)
t=1254 S.1 | Plan: keep all three subsystem buffers operational by running parallel gather → return → process → deposit loops. Agent 0 handles GeothermalOre from Z1 for HeatCells and XenofloraSample from Z1 for FilterCompound. Agent 1 handles CryoCrystal from Z3 (or Z4) for FuelRods. Outpost is Z0; all routes are traversable frozen terrain.
t=1254 S.1 | 
t=1254 S.1 | Map/resources learned:
t=1254 S.1 | - Z1: node 7 GeothermalOre, quality ~0.7, quantity ~65–80; node 8 XenofloraSample, quality ~0.7, quantity ~75–80. Both always accessible.
t=1254 S.1 | - Z3: node 10 CryoCrystal, quality ~0.9, quantity ~70–80, always accessible.
t=1254 S.1 | - Z4: node 11 CryoCrystal, quality ~0.8, quantity ~115–120, always accessible.
t=1254 S.1 | - Z2 node 9 GeothermalOre quality ~0.5; Z5/Z6 resources gated at thaw >=0.5, currently thaw 0.0.
t=1254 S.1 | - Gather gives 5 units/slot, quality applied during processing. Typical yields: 3 HeatCell/FuelRod per 5 raw; 2 FilterCompound.
t=1254 S.1 | - Routes: Z0–Z1 length 134.2, Z0–Z3 length 94.9; Z3–Z4 length 90. Movement is slow enough that two slots per trip is generally worthwhile.
t=1254 S.1 | 
t=1254 S.1 | Current state around tick 1209:
t=1254 S.1 | - Agent 0: Z0, idle/moving recently, empty inventory, energy ~75; should next be sent to Z1 for GeothermalOre (thermal is very low).
t=1254 S.1 | - Agent 1: Z0, currently processing CryoCrystal slot 0; action started at tick 1209 and takes 10 ticks because Power is offline. Inventory has slot 0 and slot 1 CryoCrystal, each 5 units; slot 0 in flight, slot 1 pending.
t=1254 S.1 | - Base: integrity ~74.8 and falling due to one offline subsystem. Thermal buffer ~2.98 (critical but online), Power buffer 0 and offline with health ~91.6, Biofilter ~12.65 (online). Power must be restored urgently; processing is doubled while offline. No second subsystem is offline yet.
t=1254 S.1 | 
t=1254 S.1 | Problems: inference/observe latency advances many ticks, causing buffers to drain while waiting; power reached zero before the second crystal trip returned, causing integrity loss (~0.15/tick for one offline). Need avoid unnecessary observes and issue commands quickly. Processing while Power offline takes 10 ticks.
t=1254 S.1 | 
t=1254 S.1 | Next actions: let Agent 1’s current process complete, process slot 1, then deposit every FuelRod immediately (including any completed slot). Agent 0 should travel to Z1 and gather GeothermalOre (prefer two slots), return and process HeatCells, depositing immediately to keep Thermal above zero. After Power is recovered, resume parallel loops, then replenish Biofilter with Xenoflora from Z1.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=26 A0 move_to(target_zone=1) -> pending +7t [T 19.35 P 23.94 B 19.70]
t=34 A1 move_to(target_zone=3) -> pending +7t [T 19.16 P 23.62 B 19.61]
t=44 A0 observe() -> ok +9t [T 18.94 P 23.27 B 19.51]
t=51 A0 gather(resource_node=7) -> started +7t [T 18.75 P 22.95 B 19.43]
t=60 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=25) [T 18.54 P 22.60 B 19.33]
t=69 A0 observe() -> ok +8t [T 18.34 P 22.28 B 19.24]
t=78 A0 gather(resource_node=7) -> started +9t [T 18.10 P 21.89 B 19.13]
t=88 A1 observe() -> ok +9t [T 17.89 P 21.54 B 19.03]
t=99 A1 gather(resource_node=10) -> started +11t [T 17.60 P 21.06 B 18.90]
t=107 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=28) [T 17.41 P 20.75 B 18.81]
t=117 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=17) [T 17.17 P 20.36 B 18.70]
t=126 A0 observe() -> ok +8t [T 16.98 P 20.04 B 18.61]
t=141 A0 process(input_slot=0,station=0) -> started +15t [T 16.59 P 19.41 B 18.43]
t=153 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=35) [T 16.30 P 18.94 B 18.30]
t=187 A0 observe() -> ok +33t [T 15.51 P 17.64 B 17.94]
t=196 A0 deposit(target=0,slot=2) -> success +9t [T 18.27 P 17.25 B 17.83]
t=222 A1 observe() -> ok +25t [T 17.67 P 16.26 B 17.55]
t=229 A1 deposit(target=0,slot=2) -> success +7t [T 17.48 P 18.95 B 17.46]
t=239 A0 process(input_slot=1,station=0) -> started +9t [T 17.24 P 18.55 B 17.35]
t=252 A1 process(input_slot=1,station=0) -> started +12t [T 16.93 P 18.04 B 17.21]
t=274 A0 observe() -> ok +21t [T 16.42 P 17.22 B 16.98]
t=283 A0 deposit(target=0,slot=0) -> success +9t [T 19.18 P 16.82 B 16.86]
t=296 A1 observe() -> ok +12t [T 18.90 P 16.35 B 16.73]
t=310 A1 deposit(target=0,slot=0) -> success +14t [T 18.54 P 18.76 B 16.57]
t=326 A0 move_to(target_zone=1) -> pending +15t [T 18.15 P 18.13 B 16.39]
t=360 A1 move_to(target_zone=4) -> pending +33t [T 17.34 P 16.79 B 16.01]
t=372 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=45) [T 17.05 P 16.32 B 15.88]
t=384 A1 observe() -> ok +11t [T 16.78 P 15.89 B 15.76]
t=401 A1 gather(resource_node=11) -> started +17t [T 16.35 P 15.18 B 15.56]
t=412 A0 gather(resource_node=8) -> started +10t STALE(ended,age=39) [T 16.09 P 14.74 B 15.44]
t=434 A1 gather(resource_node=11) -> started +21t STALE(ended,age=32) [T 15.56 P 13.88 B 15.20]
t=445 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=32) [T 15.30 P 13.45 B 15.08]
t=454 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=19) [T 15.08 P 13.09 B 14.98]
t=466 A0 observe() -> ok +11t [T 14.82 P 12.66 B 14.86]
t=475 A0 process(input_slot=0,station=0) -> started +9t [T 14.58 P 12.26 B 14.75]
t=486 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=31) [T 14.31 P 11.83 B 14.62]
t=497 A0 observe() -> ok +10t [T 14.07 P 11.44 B 14.51]
t=510 A0 deposit(target=0,slot=2) -> success +13t [T 13.74 P 10.89 B 16.36]
t=522 A0 process(input_slot=1,station=0) -> started +11t [T 13.45 P 10.41 B 16.23]
t=539 A1 observe() -> ok +16t [T 13.06 P 9.78 B 16.05]
t=549 A1 deposit(target=0,slot=2) -> success +10t [T 12.80 P 11.35 B 15.93]
t=561 A0 observe() -> ok +11t [T 12.54 P 10.92 B 15.81]
t=579 A0 deposit(target=0,slot=0) -> success +18t [T 12.08 P 10.17 B 17.60]
t=599 A1 move_to(target_zone=3) -> pending +19t [T 11.60 P 9.38 B 17.38]
t=617 A0 move_to(target_zone=1) -> pending +17t [T 11.17 P 8.68 B 17.18]
t=629 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=29) [T 10.88 P 8.20 B 17.04]
t=645 A0 gather(resource_node=8) -> started +15t STALE(arrival_bet,age=27) [T 10.50 P 7.57 B 16.87]
t=668 A1 gather(resource_node=10) -> started +22t STALE(ended,age=38) [T 9.94 P 6.67 B 16.61]
t=685 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=39) [T 9.54 P 6.00 B 16.43]
t=703 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=34) [T 9.10 P 5.29 B 16.23]
t=720 A0 observe() -> ok +16t [T 8.72 P 4.66 B 16.05]
t=733 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=29) [T 8.38 P 4.11 B 15.90]
t=749 A1 process(input_slot=1,station=0) -> started +15t STALE(ended,age=15) [T 8.00 P 3.48 B 15.72]
t=793 A0 process(input_slot=0,station=0) -> started +43t [T 6.94 P 1.75 B 15.23]
t=808 A1 deposit(target=0,slot=3) -> success +14t STALE(ended,age=58) [T 6.58 P 4.16 B 15.07]
t=823 A1 deposit(target=0,slot=0) -> success +14t [T 6.22 P 5.57 B 14.90]
t=839 A0 observe() -> ok +15t [T 5.86 P 4.98 B 14.74]
t=852 A0 deposit(target=0,slot=1) -> success +13t [T 5.53 P 4.43 B 16.58]
t=868 A1 process(input_slot=2,station=0) -> started +15t [T 5.14 P 3.80 B 16.41]
t=883 A0 move_to(target_zone=1) -> pending +14t [T 4.78 P 3.21 B 16.24]
t=895 A1 observe() -> ok +11t [T 4.52 P 2.77 B 16.12]
t=911 A1 deposit(target=0,slot=0) -> success +16t [T 4.11 P 5.10 B 15.93]
t=925 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=41) [T 3.78 P 4.55 B 15.78]
t=940 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 3.42 P 3.96 B 15.61]
t=952 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 3.13 P 3.49 B 15.48]
t=965 A0 observe() -> ok +12t [T 2.84 P 3.02 B 15.35]
t=978 A0 observe() -> ok +13t [T 2.53 P 2.51 B 15.20]
t=990 A0 process(input_slot=0,station=0) -> started +12t [T 2.22 P 1.99 B 15.06]
t=1003 A0 process(input_slot=1,station=0) -> started +12t STALE(ended,age=12) [T 1.90 P 1.48 B 14.92]
t=1015 A0 deposit(target=0,slot=2) -> success +11t STALE(ended,age=11) [T 4.62 P 1.01 B 14.78]
t=1027 A1 observe() -> ok +11t [T 4.35 P 0.58 B 14.66]
t=1041 A0 observe() -> ok +14t [T 4.02 P 0.03 B 14.51]
t=1054 A0 deposit(target=0,slot=0) -> success +13t [T 6.68 P 0.00 B 14.35]
t=1072 A1 move_to(target_zone=3) -> pending +17t [T 6.25 P 0.00 B 14.15]
t=1086 A0 move_to(target_zone=1) -> pending +13t [T 5.91 P 0.00 B 14.00]
t=1112 A1 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=39) [T 5.29 P 0.00 B 13.71]
t=1126 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=39) [T 4.95 P 0.00 B 13.56]
t=1140 A1 gather(resource_node=10) -> started +13t STALE(ended,age=27) [T 4.62 P 0.00 B 13.40]
t=1152 A0 gather(resource_node=7) -> started +11t STALE(ended,age=25) [T 4.33 P 0.00 B 13.27]
t=1165 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 4.02 P 0.00 B 13.13]
t=1177 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 3.73 P 0.00 B 13.00]
t=1194 A1 observe() -> ok +16t [T 3.34 P 0.00 B 12.82]
t=1208 A1 process(input_slot=0,station=0) -> started +14t [T 2.98 P 0.00 B 12.65]
t=1264 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=86) [T 1.64 P 0.00 B 12.03]
t=1275 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=66) [T 1.38 P 0.00 B 11.91]
t=1287 A1 deposit(target=0,slot=2) -> success +11t [T 1.09 P 2.96 B 11.78]
t=1298 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=33) [T 0.82 P 2.53 B 11.66]
t=1307 A0 deposit(target=0,slot=2) -> success +8t [T 3.61 P 2.17 B 11.56]
t=1328 A0 process(input_slot=1,station=0) -> started +20t [T 3.10 P 1.35 B 11.33]
t=1336 A1 process(input_slot=1,station=0) -> started +7t [T 2.91 P 1.03 B 11.24]
t=1356 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +19t STALE(ended,age=27) [T 2.43 P 0.24 B 11.02]
t=1377 A0 deposit(target=0,slot=0) -> success +20t [T 4.93 P 0.00 B 10.79]
t=1387 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +9t STALE(ended,age=50) [T 4.69 P 0.00 B 10.68]
t=1395 A1 deposit(target=0,slot=0) -> success +7t [T 4.50 P 2.96 B 10.59]
t=1410 A0 move_to(target_zone=1) -> pending +14t [T 4.14 P 2.37 B 10.42]
t=1419 A1 move_to(target_zone=3) -> pending +8t [T 3.92 P 2.02 B 10.32]
t=1432 A0 observe() -> ok +12t [T 3.63 P 1.54 B 10.19]
t=1445 A0 gather(resource_node=8) -> started +13t [T 3.30 P 0.99 B 10.04]
t=1454 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=34) [T 3.08 P 0.64 B 9.94]
t=1464 A0 gather(resource_node=8) -> started +9t STALE(ended,age=18) [T 2.84 P 0.24 B 9.83]
t=1473 A1 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 2.62 P 0.00 B 9.73]
t=1483 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=18) [T 2.38 P 0.00 B 9.62]
t=1493 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 2.14 P 0.00 B 9.51]
t=1503 A0 observe() -> ok +9t [T 1.93 P 0.00 B 9.41]
t=1528 A0 process(input_slot=0,station=0) -> started +25t [T 1.30 P 0.00 B 9.12]
t=1541 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=47) [T 0.99 P 0.00 B 8.98]
t=1553 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=24) [T 0.70 P 0.00 B 8.84]
t=1564 A0 deposit(target=0,slot=2) -> success +10t STALE(ended,age=10) [T 0.44 P 0.00 B 10.72]
t=1584 A1 deposit(target=0,slot=2) -> success +19t STALE(ended,age=42) [T 0.00 P 2.96 B 10.50]
t=1596 A0 process(input_slot=1,station=0) -> started +11t [T 0.00 P 2.49 B 10.37]
t=1608 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 0.00 P 2.02 B 10.24]
t=1617 A0 deposit(target=0,slot=0) -> success +8t [T 0.00 P 1.66 B 12.14]
t=1629 A0 move_to(target_zone=1) -> pending +11t [T 0.00 P 1.19 B 12.01]
t=1643 A1 move_to(target_zone=3) -> pending +13t [T 0.00 P 0.64 B 11.85]
t=1655 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 0.00 P 0.17 B 11.72]
t=1665 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 0.00 P 0.00 B 11.61]
t=1677 A0 gather(resource_node=7) -> started +11t STALE(ended,age=21) [T 0.00 P 0.00 B 11.48]
t=1686 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 0.00 P 0.00 B 11.38]
t=1697 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=19) [T 0.00 P 0.00 B 11.25]
