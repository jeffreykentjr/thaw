## H. HEADER
t=0-2065 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s203_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=203
t=0-2065 outcome=loss survival=2065/3500 realized_gap=18.90 cv=0.47 turns: decision=160 dispatch=101 dispatch_all=101 observe=52 clock=0 get_rules=0 no_tool=0 fail=7
t=0-2065 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=25/27/27/27 cost_usd=0.287 censored=False infra_excluded=False
t=0-2065 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2065 digest_version=1.1 est_tokens=6200 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=339 10% T=23.9/30 P=11.7/30 B=16.3/30 I=100.0
t=693 20% T=15.4/30 P=9.7/30 B=16.3/30 I=100.0
t=1037 30% T=19.1/30 P=0.0/30(OFF) B=16.6/30 I=85.4
t=1388 40% T=10.7/30 P=5.3/30 B=12.7/30 I=58.3
t=1745 50% T=2.1/30 P=5.7/30 B=8.7/30 I=37.6
t=1530 thermal first < 25% of max (7.28/30)
t=1726 thermal first < 10% of max (2.58/30)
t=757 power first < 25% of max (7.20/30)
t=875 power first < 10% of max (2.56/30)
t=1891 biofilter first < 25% of max (7.12/30)
t=1846-1971 thermal OFFLINE 125t | at onset: A0 Z1 gather:started, A1 Z0 move
t=946-1219 power OFFLINE 273t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1530-1661 power OFFLINE 131t | at onset: A0 Z3 gather:success, A1 Z1 gather
t=1971-2065 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 move
t=946 integrity first < 100 (99.10)
t=2065 integrity floor 0.00
t=2065 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=35-509 A0.C1 Z0>Z1 19t | gather x4 node7x4 ore 15u | >Z0 20t | process x4 (1 stalls) | deposit x4 thermal [T 15.8->24.8] | idle 397t in 16 spans (long: t=189-219,t=302-509) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=510-1019 A0.C2 Z0>Z1 14t | gather x4 node8x4 xeno 20u | >Z0 18t | process x4 (1 stalls) | deposit x4 biofilter [B 13.0->20.0] | idle 433t in 16 spans (long: t=729-1019) | turns: 14 dispatch, 3 observe, 0 clock, 2 fail
t=1020-1365 A0.C3 Z0>Z3 17t | gather x4 node10x4 cryo 20u | >Z0 11t | process x4 | deposit x4 power [P 0.0->7.2] | idle 273t in 14 spans (long: t=1106-1133,t=1137-1165,t=1236-1262,t=1310-1339,t=1340-1365) | turns: 14 dispatch, 12 observe, 0 clock, 0 fail
t=1366-1816 A0.C4 Z0>Z3 22t | gather x4 node10x4 cryo 20u | >Z0 21t | process x4 | deposit x4 power [P 0.0->6.9] | idle 378t in 14 spans (long: t=1377-1447,t=1451-1519,t=1626-1660,t=1706-1744,t=1763-1788,t=1789-1816) | turns: 14 dispatch, 12 observe, 0 clock, 0 fail
t=1817-2065 A0.C5 Z0>Z1 14t | gather x2 node7x2 ore 10u | >Z0 16t | process x2 | deposit x2 thermal [T 0.0->4.4] | idle 162t in 7 spans (long: t=1849-1890,t=1996-2035) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=0-2065 A0 SUMMARY cycles=5 slots/trip={2: 1, 4: 4} lane_mix={'thermal': 6, 'biofilter': 4, 'power': 8} mean_cycle=405t idle=1643t (79.6% of survival; threshold 3t of loop 50t) turns={'observe': 36, 'move_to': 10, 'gather': 19, 'process': 20, 'deposit': 19}
t=47-738 A1.C1 Z0>Z3 20t | gather x4 node10x4 cryo 20u | >Z0 10t | process x4 | deposit x4 power [P 8.9->17.4] | idle 624t in 15 spans (long: t=58-131,t=135-322,t=497-738) | turns: 14 dispatch, 3 observe, 0 clock, 1 fail
t=739-1350 A1.C2 Z0>Z1 18t | gather x4 node7x4 ore 20u | >Z0 22t | process x5 (1 stalls) | deposit x4 thermal [T 10.8->20.0] | idle 518t in 16 spans (long: t=1002-1350) | turns: 15 dispatch, 6 observe, 0 clock, 2 fail
t=1351-2065 A1.C3 Z0>Z1 15t | gather x4 node8x4 xeno 20u | >Z0 23t | process x1 | deposit x1 biofilter [B 5.4->7.3] | idle 647t in 7 spans (long: t=1416-1464,t=1468-1493,t=1497-1807,t=1823-1999,t=2010-2056) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=0-2065 A1 SUMMARY cycles=3 slots/trip={4: 3} lane_mix={'power': 4, 'thermal': 4, 'biofilter': 4} mean_cycle=672t idle=1789t (86.6% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 6, 'gather': 14, 'process': 11, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=17 max=36 over 160 turns
t=0 E.2 STALE-basis dispatches: 32/108 dispatch turns (basis action already ended: 31; arrival bets while basis showed en route: 1; failed among stale: 4; basis age p50=11 max=191 ticks). Per-dispatch flags are in the step list.
t=219 E.3 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=189)
t=261 E.4 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=246); STALE basis t=246 showed process in flight, ended ~t=251
t=366 E.5 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=355); STALE basis t=355 showed gather in flight, ended ~t=358
t=582 E.6 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=572); STALE basis t=572 showed gather in flight, ended ~t=575
t=655 E.7 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,filt2,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=645)
t=825 E.8 A1 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=817); STALE basis t=817 showed gather in flight, ended ~t=820
t=904 E.9 A1 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=896)
t=946-1219 E.10 integrity 100.0->58.3 over 24 steps (declining)
t=946 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=946 E.12 n_offline 0->1
t=1062 E.13 compaction #1 tokens_before=120191 summary=ok
t=1219 E.14 power back ONLINE (offline since t=946)
t=1219 E.15 n_offline 1->0
t=1530-1661 E.16 integrity 58.3->37.6 over 12 steps (declining)
t=1530 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:success, A1 Z1 gather
t=1530 E.18 n_offline 0->1
t=1661 E.19 power back ONLINE (offline since t=1530)
t=1661 E.20 n_offline 1->0
t=1846-2065 E.21 integrity 37.6->0.0 over 16 steps (declining)
t=1846 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 move
t=1846 E.23 n_offline 0->1
t=1971 E.24 thermal back ONLINE (offline since t=1846)
t=1971 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 move
t=2066 E.26 terminal_state -> terminal_loss
t=1845-2065 TERMINAL SEGMENT (last 15 decision turns):
t=1845 A0 gather(resource_node=7) -> started +14t [T 0.00 P 4.68 B 7.62]
t=1854 A0 observe() -> ok +8t [T 0.00 P 4.36 B 7.53]
t=1890 A0 gather(resource_node=7) -> started +36t [T 0.00 P 2.91 B 7.12]
t=1898 A0 observe() -> ok +7t [T 0.00 P 2.63 B 7.05]
t=1912 A0 move_to(target_zone=0) -> pending +14t [T 0.00 P 2.04 B 6.88]
t=1929 A0 observe() -> ok +16t [T 0.00 P 1.41 B 6.70]
t=1942 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.86 B 6.55]
t=1954 A0 observe() -> ok +11t [T 0.00 P 0.43 B 6.43]
t=1970 A0 deposit(target=0,slot=2) -> success +16t [T 2.98 P 0.00 B 6.24]
t=1985 A0 process(input_slot=1,station=0) -> started +14t [T 2.62 P 0.00 B 6.08]
t=1999 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=191) [T 2.28 P 0.00 B 5.92]
t=2024 A0 observe() -> ok +24t [T 1.70 P 0.00 B 5.66]
t=2035 A0 deposit(target=0,slot=0) -> success +11t [T 4.42 P 0.00 B 5.52]
t=2046 A1 observe() -> ok +10t [T 4.18 P 0.00 B 5.41]
t=2056 A1 deposit(target=0,slot=0) -> success +10t [T 3.91 P 0.00 B 7.29]
t=1816-2065 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1816 A0 move_to(target_zone=1) -> pending +8t [T 0.39 P 5.82 B 7.94]
t=1845 A0 gather(resource_node=7) -> started +14t [T 0.00 P 4.68 B 7.62]
t=1890 A0 gather(resource_node=7) -> started +36t [T 0.00 P 2.91 B 7.12]
t=1912 A0 move_to(target_zone=0) -> pending +14t [T 0.00 P 2.04 B 6.88]
t=1942 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.86 B 6.55]
t=1970 A0 deposit(target=0,slot=2) -> success +16t [T 2.98 P 0.00 B 6.24]
t=1985 A0 process(input_slot=1,station=0) -> started +14t [T 2.62 P 0.00 B 6.08]
t=1999 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=191) [T 2.28 P 0.00 B 5.92]
t=2035 A0 deposit(target=0,slot=0) -> success +11t [T 4.42 P 0.00 B 5.52]
t=2056 A1 deposit(target=0,slot=0) -> success +10t [T 3.91 P 0.00 B 7.29]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:14 A1:4
t=350-700 dispatch=25 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:12 A1:10
t=700-1050 dispatch=20 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:3 A1:15
t=1050-1400 dispatch=16 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:2
t=1400-1750 dispatch=14 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:3
t=1750-2100 dispatch=13 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:3
t=9-17 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1062 S.1 compaction #1 tokens_before=120191 checkpoint_tick=1053 summary=ok (2573 chars verbatim below)
t=1062 S.1 | Plan: Maintain all three subsystem buffers by running parallel resource loops. Prioritize the shortest runway, especially Power and Thermal; Biofilter is currently healthy. Gather in batches of four inventory slots, return to Zone 0, process each slot, and deposit outputs. Avoid issuing a new command while a long action is in flight because it interrupts the prior action.
t=1062 S.1 | 
t=1062 S.1 | Map/resources learned:
t=1062 S.1 | - Outpost is Zone 0.
t=1062 S.1 | - Zone 1 (route R0, length 134.2) has always-accessible GeothermalOre node 7 (~55–80 remaining, quality ~0.7) and XenofloraSample node 8 (~63–80, quality ~0.7).
t=1062 S.1 | - Zone 3 (route R3, length 94.9) has always-accessible CryoCrystal node 10 (~75–80 remaining, quality ~0.9).
t=1062 S.1 | - Zone 2 node 9 is GeothermalOre (~30, quality ~0.5); Zone 4 node 11 is CryoCrystal (~120, quality ~0.8). Zones 5/6 resources remain thaw-gated at thaw 0.00.
t=1062 S.1 | - No contention currently; agents have used separate nodes.
t=1062 S.1 | 
t=1062 S.1 | Roles/current state:
t=1062 S.1 | - Agent 0 is in Zone 3 and has just started gathering CryoCrystal node 10. Inventory was empty at dispatch; gather takes 3 ticks and will fill slot 0 with 5 units. It should gather four batches, then move to Zone 0, process and deposit FuelRod.
t=1062 S.1 | - Agent 1 is in Zone 0, empty inventory, idle after depositing prior HeatCells. It should wait or be sent to another resource lane as needed.
t=1062 S.1 | 
t=1062 S.1 | Subsystem state at latest observation (tick ~1053):
t=1062 S.1 | - Integrity ~83.05, still okay but falling because Power is offline.
t=1062 S.1 | - Thermal buffer ~18.73/30, online.
t=1062 S.1 | - Power buffer 0/30, offline, health ~94.35; offline causes integrity drain and doubles processing to 10 ticks. Restore Power urgently with CryoCrystal/FuelRod.
t=1062 S.1 | - Biofilter buffer ~16.38/30, online.
t=1062 S.1 | The Power failure happened because its buffer drained during long travel/processing. A prior process was accidentally interrupted by a deposit command; this caused additional integrity loss. Now allow Agent 0’s gather to complete without replacement.
t=1062 S.1 | 
t=1062 S.1 | Next actions:
t=1062 S.1 | 1. Continue Agent 0 gathering node 10 until four CryoCrystal slots are full (issue gather calls only after each prior gather completes).
t=1062 S.1 | 2. Move Agent 0 to Zone 0 and wait for arrival; process all four slots, now expecting 10 ticks each while Power offline. Do not interrupt processing. Deposit each FuelRod as soon as produced, especially the first, to bring Power online.
t=1062 S.1 | 3. Keep Agent 1 in Zone 0 for regeneration and then send it to Zone 1 for GeothermalOre once Power is restored, supporting Thermal. Later alternate Xenoflora for Biofilter.
t=1062 S.1 | 4. Monitor integrity and buffers frequently but minimize unnecessary observes/latency.

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=17 A1 observe() -> ok +8t [T 19.59 P 24.33 B 19.81]
t=34 A0 move_to(target_zone=1) -> pending +17t [T 19.16 P 23.62 B 19.61]
t=46 A1 move_to(target_zone=3) -> pending +11t [T 18.87 P 23.15 B 19.48]
t=54 A0 observe() -> ok +7t [T 18.70 P 22.87 B 19.40]
t=66 A0 gather(resource_node=7) -> started +12t [T 18.39 P 22.36 B 19.26]
t=77 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 18.13 P 21.93 B 19.14]
t=86 A0 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 17.91 P 21.58 B 19.04]
t=98 A0 gather(resource_node=7) -> started +11t STALE(ended,age=11) [T 17.62 P 21.10 B 18.91]
t=111 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 17.31 P 20.59 B 18.76]
t=121 A1 observe() -> ok +9t [T 17.10 P 20.24 B 18.66]
t=131 A1 gather(resource_node=10) -> started +10t [T 16.83 P 19.80 B 18.54]
t=141 A0 observe() -> ok +9t [T 16.62 P 19.45 B 18.44]
t=150 A0 process(input_slot=0,station=0) -> started +9t [T 16.38 P 19.06 B 18.33]
t=174 A0 process(input_slot=1,station=0) -> started +23t STALE(ended,age=23) [T 15.80 P 18.11 B 18.07]
t=188 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 18.46 P 17.56 B 17.91]
t=219 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +30t [T 17.72 P 16.34 B 17.57]
t=231 A0 deposit(target=0,slot=1) -> success +11t [T 20.43 P 15.87 B 17.44]
t=245 A0 process(input_slot=2,station=0) -> started +13t [T 20.10 P 15.32 B 17.28]
t=261 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 19.71 P 14.69 B 17.11]
t=273 A0 process(input_slot=3,station=0) -> started +11t [T 19.42 P 14.22 B 16.98]
t=290 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 22.02 P 13.55 B 16.79]
t=301 A0 deposit(target=0,slot=1) -> success +10t [T 24.75 P 13.11 B 16.67]
t=313 A1 observe() -> ok +11t [T 24.49 P 12.68 B 16.54]
t=322 A1 gather(resource_node=10) -> started +9t [T 24.25 P 12.29 B 16.43]
t=338 A1 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 23.86 P 11.66 B 16.26]
t=354 A1 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 23.48 P 11.03 B 16.08]
t=366 A1 gather(resource_node=10) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 23.19 P 10.55 B 15.95]
t=377 A1 move_to(target_zone=0) -> pending +10t [T 22.93 P 10.12 B 15.83]
t=388 A1 observe() -> ok +10t [T 22.69 P 9.73 B 15.72]
t=395 A1 process(input_slot=0,station=0) -> started +7t [T 22.50 P 9.41 B 15.63]
t=409 A1 process(input_slot=1,station=0) -> started +13t STALE(ended,age=13) [T 22.16 P 8.86 B 15.47]
t=420 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 21.90 P 11.43 B 15.35]
t=437 A1 process(input_slot=2,station=0) -> started +16t [T 21.49 P 10.76 B 15.16]
t=456 A1 process(input_slot=3,station=0) -> started +18t STALE(ended,age=18) [T 21.03 P 10.01 B 14.95]
t=470 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 20.70 P 12.46 B 14.80]
t=479 A1 deposit(target=0,slot=1) -> success +8t [T 20.48 P 15.11 B 14.70]
t=496 A1 deposit(target=0,slot=2) -> success +16t [T 20.07 P 17.44 B 14.51]
t=509 A0 move_to(target_zone=1) -> pending +12t [T 19.76 P 16.93 B 14.37]
t=524 A0 observe() -> ok +14t [T 19.42 P 16.38 B 14.22]
t=537 A0 gather(resource_node=8) -> started +13t [T 19.09 P 15.82 B 14.06]
t=550 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 18.78 P 15.31 B 13.92]
t=559 A0 gather(resource_node=8) -> started +8t STALE(ended,age=8) [T 18.56 P 14.96 B 13.82]
t=571 A0 gather(resource_node=8) -> started +11t STALE(ended,age=11) [T 18.27 P 14.49 B 13.69]
t=582 A0 gather(resource_node=8) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 18.01 P 14.05 B 13.56]
t=591 A0 move_to(target_zone=0) -> pending +8t [T 17.79 P 13.70 B 13.46]
t=602 A0 observe() -> ok +10t [T 17.55 P 13.31 B 13.35]
t=610 A0 observe() -> ok +8t [T 17.36 P 12.99 B 13.27]
t=619 A0 process(input_slot=0,station=0) -> started +9t [T 17.12 P 12.60 B 13.16]
t=629 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=9) [T 16.88 P 12.20 B 13.04]
t=644 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 16.52 P 11.61 B 14.88]
t=655 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +10t [T 16.26 P 11.18 B 14.76]
t=667 A0 deposit(target=0,slot=1) -> success +11t [T 15.97 P 10.71 B 16.63]
t=680 A0 process(input_slot=2,station=0) -> started +12t [T 15.66 P 10.20 B 16.48]
t=692 A0 process(input_slot=3,station=0) -> started +11t STALE(ended,age=11) [T 15.37 P 9.72 B 16.35]
t=710 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=17) [T 14.94 P 9.02 B 18.15]
t=728 A0 deposit(target=0,slot=1) -> success +17t [T 14.50 P 8.31 B 19.95]
t=738 A1 move_to(target_zone=1) -> pending +9t [T 14.26 P 7.91 B 19.84]
t=747 A1 observe() -> ok +8t [T 14.07 P 7.60 B 19.75]
t=757 A1 observe() -> ok +10t [T 13.83 P 7.20 B 19.64]
t=771 A1 gather(resource_node=7) -> started +14t [T 13.47 P 6.61 B 19.48]
t=780 A1 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 13.26 P 6.26 B 19.38]
t=797 A1 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 12.85 P 5.59 B 19.19]
t=816 A1 gather(resource_node=7) -> started +18t STALE(ended,age=18) [T 12.39 P 4.84 B 18.98]
t=825 A1 gather(resource_node=7) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 12.18 P 4.49 B 18.88]
t=838 A1 move_to(target_zone=0) -> pending +12t [T 11.86 P 3.98 B 18.74]
t=849 A1 observe() -> ok +10t [T 11.62 P 3.58 B 18.63]
t=861 A1 observe() -> ok +12t [T 11.34 P 3.11 B 18.49]
t=874 A1 process(input_slot=0,station=0) -> started +13t [T 11.00 P 2.56 B 18.34]
t=883 A1 process(input_slot=1,station=0) -> started +8t STALE(ended,age=8) [T 10.78 P 2.21 B 18.24]
t=895 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 13.50 P 1.73 B 18.11]
t=904 A1 process(input_slot=1,station=0) -> failed_precondition valid=false +8t [T 13.28 P 1.38 B 18.01]
t=919 A1 deposit(target=0,slot=1) -> success +14t [T 15.92 P 0.79 B 17.84]
t=933 A1 process(input_slot=2,station=0) -> started +13t [T 15.58 P 0.24 B 17.69]
t=945 A1 process(input_slot=3,station=0) -> started +11t STALE(ended,age=11) [T 15.30 P 0.00 B 17.56]
t=956 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 18.03 P 0.00 B 17.43]
t=972 A1 process(input_slot=3,station=0) -> started +15t [T 17.65 P 0.00 B 17.26]
t=985 A1 observe() -> ok +12t [T 17.36 P 0.00 B 17.13]
t=992 A1 observe() -> ok +7t [T 17.19 P 0.00 B 17.05]
t=1001 A1 deposit(target=0,slot=0) -> success +9t [T 19.95 P 0.00 B 16.94]
t=1019 A0 move_to(target_zone=3) -> pending +17t [T 19.52 P 0.00 B 16.74]
t=1026 A0 observe() -> ok +6t [T 19.38 P 0.00 B 16.67]
t=1037 A0 observe() -> ok +11t [T 19.11 P 0.00 B 16.55]
t=1052 A0 gather(resource_node=10) -> started +15t [T 18.73 P 0.00 B 16.38]
t=1072 A0 observe() -> ok +10t [T 18.27 P 0.00 B 16.17]
t=1080 A0 gather(resource_node=10) -> started +8t [T 18.06 P 0.00 B 16.07]
t=1092 A0 observe() -> ok +11t [T 17.79 P 0.00 B 15.94]
t=1102 A0 gather(resource_node=10) -> started +10t [T 17.53 P 0.00 B 15.82]
t=1124 A0 observe() -> ok +21t [T 17.02 P 0.00 B 15.59]
t=1133 A0 gather(resource_node=10) -> started +9t [T 16.78 P 0.00 B 15.48]
t=1141 A0 observe() -> ok +7t [T 16.62 P 0.00 B 15.40]
t=1165 A0 move_to(target_zone=0) -> pending +24t [T 16.02 P 0.00 B 15.13]
t=1177 A0 observe() -> ok +11t [T 15.75 P 0.00 B 15.01]
t=1186 A0 process(input_slot=0,station=0) -> started +9t [T 15.51 P 0.00 B 14.90]
t=1197 A0 observe() -> ok +10t [T 15.27 P 0.00 B 14.79]
t=1210 A0 observe() -> ok +13t [T 14.96 P 0.00 B 14.64]
t=1218 A0 deposit(target=0,slot=0) -> success +8t [T 14.74 P 2.96 B 14.54]
t=1230 A0 process(input_slot=1,station=0) -> started +11t [T 14.46 P 2.49 B 14.41]
t=1243 A0 observe() -> ok +12t [T 14.17 P 2.02 B 14.28]
t=1262 A0 deposit(target=0,slot=0) -> success +19t [T 13.69 P 4.23 B 14.06]
t=1272 A0 process(input_slot=2,station=0) -> started +9t [T 13.45 P 3.84 B 13.95]
t=1281 A0 observe() -> ok +8t [T 13.26 P 3.52 B 13.86]
t=1292 A0 deposit(target=0,slot=0) -> success +11t [T 12.97 P 6.05 B 13.73]
t=1304 A0 process(input_slot=3,station=0) -> started +11t [T 12.68 P 5.58 B 13.59]
t=1317 A0 observe() -> ok +12t [T 12.39 P 5.10 B 13.46]
t=1339 A0 deposit(target=0,slot=0) -> success +22t [T 11.84 P 7.20 B 13.21]
t=1350 A1 move_to(target_zone=1) -> pending +10t [T 11.58 P 6.77 B 13.09]
t=1365 A0 move_to(target_zone=3) -> pending +14t [T 11.22 P 6.17 B 12.92]
t=1375 A1 observe() -> ok +9t [T 11.00 P 5.82 B 12.82]
t=1387 A1 gather(resource_node=8) -> started +12t [T 10.69 P 5.31 B 12.68]
t=1402 A1 observe() -> ok +14t [T 10.35 P 4.76 B 12.52]
t=1412 A1 gather(resource_node=8) -> started +10t [T 10.09 P 4.32 B 12.40]
t=1427 A0 observe() -> ok +14t [T 9.75 P 3.77 B 12.25]
t=1447 A0 gather(resource_node=10) -> started +20t [T 9.25 P 2.95 B 12.01]
t=1456 A1 observe() -> ok +8t [T 9.06 P 2.63 B 11.93]
t=1464 A1 gather(resource_node=8) -> started +8t [T 8.84 P 2.28 B 11.83]
t=1480 A1 observe() -> ok +15t [T 8.48 P 1.69 B 11.66]
t=1493 A1 gather(resource_node=8) -> started +13t [T 8.14 P 1.14 B 11.51]
t=1506 A0 observe() -> ok +12t [T 7.86 P 0.66 B 11.37]
t=1519 A0 gather(resource_node=10) -> started +13t [T 7.52 P 0.11 B 11.22]
t=1530 A0 observe() -> ok +10t [T 7.28 P 0.00 B 11.11]
t=1538 A0 gather(resource_node=10) -> started +8t [T 7.06 P 0.00 B 11.01]
t=1550 A0 observe() -> ok +11t [T 6.80 P 0.00 B 10.89]
t=1561 A0 gather(resource_node=10) -> started +11t [T 6.51 P 0.00 B 10.76]
t=1572 A0 observe() -> ok +10t [T 6.27 P 0.00 B 10.65]
t=1583 A0 move_to(target_zone=0) -> pending +11t [T 5.98 P 0.00 B 10.51]
t=1593 A0 observe() -> ok +9t [T 5.77 P 0.00 B 10.41]
t=1605 A0 observe() -> ok +12t [T 5.48 P 0.00 B 10.28]
t=1615 A0 process(input_slot=0,station=0) -> started +10t [T 5.22 P 0.00 B 10.16]
t=1624 A0 observe() -> ok +8t [T 5.02 P 0.00 B 10.07]
t=1640 A0 observe() -> ok +16t [T 4.64 P 0.00 B 9.89]
t=1660 A0 deposit(target=0,slot=0) -> success +20t [T 4.14 P 2.96 B 9.66]
t=1672 A0 process(input_slot=1,station=0) -> started +11t [T 3.85 P 2.49 B 9.53]
t=1679 A0 observe() -> ok +6t [T 3.70 P 2.25 B 9.46]
t=1688 A0 deposit(target=0,slot=0) -> success +9t [T 3.46 P 4.86 B 9.35]
t=1700 A0 process(input_slot=2,station=0) -> started +11t [T 3.18 P 4.39 B 9.22]
t=1726 A0 observe() -> ok +25t [T 2.58 P 3.40 B 8.95]
t=1744 A0 deposit(target=0,slot=0) -> success +18t [T 2.12 P 5.65 B 8.74]
t=1757 A0 process(input_slot=3,station=0) -> started +12t [T 1.81 P 5.14 B 8.59]
t=1771 A0 observe() -> ok +13t [T 1.50 P 4.63 B 8.45]
t=1788 A0 deposit(target=0,slot=0) -> success +17t [T 1.06 P 6.92 B 8.25]
t=1798 A1 observe() -> ok +9t [T 0.85 P 6.57 B 8.15]
t=1807 A1 move_to(target_zone=0) -> pending +9t [T 0.61 P 6.17 B 8.04]
t=1816 A0 move_to(target_zone=1) -> pending +8t [T 0.39 P 5.82 B 7.94]
t=1831 A0 observe() -> ok +14t [T 0.06 P 5.27 B 7.79]
t=1845 A0 gather(resource_node=7) -> started +14t [T 0.00 P 4.68 B 7.62]
t=1854 A0 observe() -> ok +8t [T 0.00 P 4.36 B 7.53]
t=1890 A0 gather(resource_node=7) -> started +36t [T 0.00 P 2.91 B 7.12]
t=1898 A0 observe() -> ok +7t [T 0.00 P 2.63 B 7.05]
t=1912 A0 move_to(target_zone=0) -> pending +14t [T 0.00 P 2.04 B 6.88]
t=1929 A0 observe() -> ok +16t [T 0.00 P 1.41 B 6.70]
t=1942 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.86 B 6.55]
t=1954 A0 observe() -> ok +11t [T 0.00 P 0.43 B 6.43]
t=1970 A0 deposit(target=0,slot=2) -> success +16t [T 2.98 P 0.00 B 6.24]
t=1985 A0 process(input_slot=1,station=0) -> started +14t [T 2.62 P 0.00 B 6.08]
t=1999 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=191) [T 2.28 P 0.00 B 5.92]
t=2024 A0 observe() -> ok +24t [T 1.70 P 0.00 B 5.66]
t=2035 A0 deposit(target=0,slot=0) -> success +11t [T 4.42 P 0.00 B 5.52]
t=2046 A1 observe() -> ok +10t [T 4.18 P 0.00 B 5.41]
t=2056 A1 deposit(target=0,slot=0) -> success +10t [T 3.91 P 0.00 B 7.29]
