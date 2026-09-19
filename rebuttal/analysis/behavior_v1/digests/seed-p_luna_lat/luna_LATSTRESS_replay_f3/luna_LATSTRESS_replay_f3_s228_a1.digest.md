## H. HEADER
t=0-2138 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s228_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=228
t=0-2138 outcome=loss survival=2138/3500 realized_gap=18.50 cv=0.68 turns: decision=149 dispatch=104 dispatch_all=104 observe=35 clock=0 get_rules=0 no_tool=0 fail=10
t=0-2138 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=26/27/27/27 cost_usd=0.259 censored=False infra_excluded=False
t=0-2138 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2138 digest_version=1.1 est_tokens=6813 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=345 10% T=17.7/30 P=17.4/30 B=16.2/30 I=100.0
t=686 20% T=18.5/30 P=7.0/30 B=14.4/30 I=100.0
t=1049 30% T=18.8/30 P=0.8/30 B=14.4/30 I=80.3
t=1392 40% T=10.6/30 P=3.9/30 B=12.6/30 I=51.4
t=1744 50% T=11.1/30 P=1.1/30 B=8.7/30 I=32.2
t=2100 60% T=2.6/30 P=0.0/30(OFF) B=6.8/30 I=5.6
t=1524 thermal first < 25% of max (7.42/30)
t=2100 thermal first < 10% of max (2.60/30)
t=686 power first < 25% of max (7.00/30)
t=806 power first < 10% of max (2.28/30)
t=1859 biofilter first < 25% of max (7.48/30)
t=873-995 power OFFLINE 122t | at onset: A0 Z0 process:started, A1 Z3 move
t=1075-1264 power OFFLINE 189t | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1494-1549 power OFFLINE 55t | at onset: A0 Z0 move, A1 Z0 process:started
t=1628-1696 power OFFLINE 68t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1870-1990 power OFFLINE 120t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=2067-2138 power OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 Z0 deposit
t=873 integrity first < 100 (98.50)
t=2138 integrity floor 0.00
t=2138 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=27-412 A0.C1 Z0>Z1 20t | gather x4 node7x4 ore 20u | >Z0 23t | process x4 | deposit x4 thermal [T 14.9->22.4] | idle 309t in 15 spans (long: t=127-154,t=223-284,t=296-344,t=350-376) | turns: 14 dispatch, 3 observe, 0 clock, 1 fail
t=413-1367 A0.C2 Z0>Z1 23t | gather x4 node7x4 ore 15u | >Z0 18t | process x4 | deposit x4 thermal [T 16.0->21.9] | idle 872t in 16 spans (long: t=505-535,t=539-584,t=644-685,t=686-730,t=748-777,t=778-835,t=836-872,t=919-1367) | turns: 14 dispatch, 5 observe, 0 clock, 2 fail
t=1368-1815 A0.C3 Z0>Z1 14t | gather x3 node7x3 ore 10u | >Z0 24t | process x3 | deposit x3 thermal [T 5.7->11.4] | idle 378t in 11 spans (long: t=1417-1446,t=1485-1572,t=1578-1606,t=1638-1667,t=1678-1731,t=1732-1815) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=1816-2138 A0.C4 Z0>Z1 16t | gather x2 node8x2 xeno 5u | >Z0 19t | process x1 | deposit x1 biofilter [B 5.2->6.8] | idle 238t in 5 spans (long: t=1873-1901,t=1917-2018,t=2024-2099) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=0-2138 A0 SUMMARY cycles=4 slots/trip={2: 1, 3: 1, 4: 2} lane_mix={'thermal': 11, 'biofilter': 2} mean_cycle=527t idle=1797t (84.1% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 8, 'gather': 13, 'process': 12, 'deposit': 15}
t=35-425 A1.C1 Z0>Z3 12t | gather x3 node10x3 cryo 10u | >Z0 12t | process x3 | deposit x3 power [P 15.5->19.6] | idle 331t in 14 spans (long: t=114-165,t=205-240,t=277-306,t=365-425) | turns: 11 dispatch, 0 observe, 0 clock, 3 fail
t=426-852 A1.C2 Z0>Z1 22t | gather x4 node8x4 xeno 15u | >Z0 19t | process x3 | deposit x3 biofilter [B 12.9->16.9] | idle 356t in 14 spans (long: t=461-487,t=491-516,t=520-571,t=670-706,t=719-760,t=766-805,t=822-852) | turns: 12 dispatch, 0 observe, 0 clock, 2 fail
t=853-1074 A1.C3 Z0>Z3 20t | gather x1 node10 cryo 5u | >Z0 12t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 biofilter [B 14.4->16.3] | idle 173t in 9 spans (long: t=890-930,t=1013-1048) | turns: 7 dispatch, 1 observe, 0 clock, 2 fail
t=1075-1347 A1.C4 Z0>Z3 12t | gather x3 node10x3 cryo 10u | >Z0 80t | process x3 | deposit x3 power [P 0.0->6.0] | idle 211t in 11 spans (long: t=1148-1226,t=1237-1263) | turns: 11 dispatch, 6 observe, 0 clock, 0 fail
t=1348-1804 A1.C5 Z0>Z3 20t | gather x3 node10x3 cryo 10u | >Z0 11t | process x3 | deposit x3 power [P 0.0->3.0] | idle 390t in 11 spans (long: t=1429-1458,t=1504-1548,t=1549-1650,t=1661-1695,t=1696-1743,t=1749-1789) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=1805-2138 A1.C6 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x1 power [P 0.0->3.0] | idle 269t in 6 spans (long: t=1862-1889,t=1901-1934,t=1945-1989,t=1990-2117) | turns: 7 dispatch, 5 observe, 0 clock, 0 fail
t=0-2138 A1 SUMMARY cycles=6 slots/trip={1: 1, 2: 1, 3: 3, 4: 1} lane_mix={'power': 12, 'biofilter': 4} mean_cycle=350t idle=1730t (80.9% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 12, 'gather': 16, 'process': 16, 'deposit': 22}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=19 max=35 over 149 turns
t=0 E.2 STALE-basis dispatches: 53/114 dispatch turns (basis action already ended: 44; arrival bets while basis showed en route: 9; failed among stale: 10; basis age p50=28 max=54 ticks). Per-dispatch flags are in the step list.
t=240 E.3 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=200); STALE basis t=200 showed process in flight, ended ~t=205
t=306 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=272); STALE basis t=272 showed process in flight, ended ~t=277
t=355 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=332); STALE basis t=332 showed process in flight, ended ~t=337
t=376 E.6 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [heat3,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=345); STALE basis t=345 showed process in flight, ended ~t=350
t=706 E.7 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=665); STALE basis t=665 showed process in flight, ended ~t=670
t=777 E.8 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=743); STALE basis t=743 showed process in flight, ended ~t=748
t=805 E.9 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=761); STALE basis t=761 showed process in flight, ended ~t=766
t=873-995 E.10 integrity 100.0->80.3 over 10 steps (declining)
t=873 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 move
t=873 E.12 n_offline 0->1
t=904 E.13 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=873); STALE basis t=873 showed process in flight, ended ~t=883
t=981 E.14 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=955); STALE basis t=955 showed process in flight, ended ~t=965
t=995 E.15 power back ONLINE (offline since t=873)
t=995 E.16 n_offline 1->0
t=1048 E.17 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1008); STALE basis t=1008 showed process in flight, ended ~t=1013
t=1075-1264 E.18 integrity 80.3->51.4 over 13 steps (declining)
t=1075 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1075 E.20 n_offline 0->1
t=1192 E.21 compaction #1 tokens_before=120671 summary=ok
t=1264 E.22 power back ONLINE (offline since t=1075)
t=1264 E.23 n_offline 1->0
t=1494-1549 E.24 integrity 51.4->42.8 over 4 steps (declining)
t=1494 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=1494 E.26 n_offline 0->1
t=1549 E.27 power back ONLINE (offline since t=1494)
t=1549 E.28 n_offline 1->0
t=1628-1696 E.29 integrity 42.8->32.2 over 6 steps (declining)
t=1628 E.30 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1628 E.31 n_offline 0->1
t=1696 E.32 power back ONLINE (offline since t=1628)
t=1696 E.33 n_offline 1->0
t=1790 E.34 integrity 32.2->29.5 over 1 steps (declining)
t=1870-1990 E.35 integrity 29.5->10.9 over 9 steps (declining)
t=1870 E.36 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1870 E.37 n_offline 0->1
t=1990 E.38 power back ONLINE (offline since t=1870)
t=1990 E.39 n_offline 1->0
t=2067-2138 E.40 integrity 10.9->0.0 over 5 steps (declining)
t=2067 E.41 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=2067 E.42 n_offline 0->1
t=2142 E.43 terminal_state -> terminal_loss
t=1889-2138 TERMINAL SEGMENT (last 15 decision turns):
t=1889 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=30) [T 7.64 P 0.00 B 7.13]
t=1901 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=31) [T 7.35 P 0.00 B 7.00]
t=1921 A1 observe() -> ok +19t [T 6.90 P 0.00 B 6.79]
t=1934 A1 process(input_slot=0,station=0) -> started +13t [T 6.56 P 0.00 B 6.64]
t=1947 A1 observe() -> ok +12t [T 6.27 P 0.00 B 6.51]
t=1960 A0 observe() -> ok +13t [T 5.96 P 0.00 B 6.36]
t=1975 A1 observe() -> ok +15t [T 5.60 P 0.00 B 6.20]
t=1989 A1 deposit(target=0,slot=2) -> success +14t [T 5.24 P 2.96 B 6.03]
t=2003 A0 observe() -> ok +13t [T 4.93 P 2.45 B 5.89]
t=2018 A0 process(input_slot=0,station=0) -> started +15t [T 4.54 P 1.82 B 5.71]
t=2032 A1 observe() -> ok +13t [T 4.23 P 1.31 B 5.57]
t=2067 A0 observe() -> ok +35t [T 3.39 P 0.00 B 5.18]
t=2099 A0 deposit(target=0,slot=2) -> success +32t [T 2.60 P 0.00 B 6.82]
t=2117 A1 process(input_slot=1,station=0) -> started +17t [T 2.17 P 0.00 B 6.62]
t=2132 A1 observe() -> ok +14t [T 1.83 P 0.00 B 6.46]
t=1844-2138 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1844 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=28) [T 8.72 P 0.80 B 7.63]
t=1858 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 8.38 P 0.24 B 7.48]
t=1869 A0 gather(resource_node=8) -> started +10t STALE(ended,age=24) [T 8.12 P 0.00 B 7.36]
t=1889 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=30) [T 7.64 P 0.00 B 7.13]
t=1901 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=31) [T 7.35 P 0.00 B 7.00]
t=1934 A1 process(input_slot=0,station=0) -> started +13t [T 6.56 P 0.00 B 6.64]
t=1989 A1 deposit(target=0,slot=2) -> success +14t [T 5.24 P 2.96 B 6.03]
t=2018 A0 process(input_slot=0,station=0) -> started +15t [T 4.54 P 1.82 B 5.71]
t=2099 A0 deposit(target=0,slot=2) -> success +32t [T 2.60 P 0.00 B 6.82]
t=2117 A1 process(input_slot=1,station=0) -> started +17t [T 2.17 P 0.00 B 6.62]

## C. CONTROLLER TURN USE
t=0-350 dispatch=24 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:12 A1:10
t=350-700 dispatch=23 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:10
t=700-1050 dispatch=20 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=6 | dispatch balance A0:5 A1:9
t=1050-1400 dispatch=16 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:14
t=1400-1750 dispatch=17 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1750-2100 dispatch=13 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:7
t=2100-2450 dispatch=1 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=1237-1255 longest consecutive observe run: 3 turns, 18 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1192 S.1 compaction #1 tokens_before=120671 checkpoint_tick=1137 summary=ok (2591 chars verbatim below)
t=1192 S.1 | Plan: Maintain all three subsystem buffers by running parallel gather → return → process → deposit loops. Power is the shortest runway and must be prioritized; thermal and biofilter are currently healthy. Use Agent 0 mainly for GeothermalOre → HeatCell (thermal), Agent 1 mainly for CryoCrystal → FuelRod (power), with occasional XenofloraSample → FilterCompound (biofilter). Keep agents returning to Zone 0 before buffers empty.
t=1192 S.1 | 
t=1192 S.1 | Map/resources learned:
t=1192 S.1 | - Outpost Zone 0.
t=1192 S.1 | - Zone 1 via R0 length 134.2: GeothermalOre node 7, quality ~0.7, and XenofloraSample node 8, quality ~0.7; both always accessible and regenerate.
t=1192 S.1 | - Zone 3 via R3 length 94.9: CryoCrystal node 10, quality ~0.9, always accessible.
t=1192 S.1 | - Zone 2 has lower-quality ore node 9; Zone 4 has crystal node 11; gated Zone 5 nodes 12/13 and Zone 6 node 14 require thaw ≥0.5. All zones remain thaw 0.0 so far.
t=1192 S.1 | - Gather fills one slot with 5 units, takes 3 ticks. Processing yields approximately 3 HeatCell per 5 ore, 3 FuelRod per 5 crystal, and 2 FilterCompound per 5 xenoflora at current qualities.
t=1192 S.1 | 
t=1192 S.1 | Current state around tick 1137:
t=1192 S.1 | - Agent 0 is in transit/returning from Zone 1 to Zone 0 on R0, carrying 3 completed? Current inventory shown all four slots: 5 GeothermalOre in slots 0–2 and slot 3 empty? Latest snapshot actually Agent 0 is in Zone 0/idle after prior processing/deposits; verify on next observation. Its recent task was thermal ore processing.
t=1192 S.1 | - Agent 1 is on R3 returning from Zone 3 to Zone 0, carrying three slots of 5 CryoCrystal (15 total), with one empty slot. Latest command is Move to Zone 0 and should be allowed to finish automatically.
t=1192 S.1 | 
t=1192 S.1 | Problems encountered:
t=1192 S.1 | - Nonblocking actions continue across calls; issuing a new action interrupts the current one, so use Observe or command the other agent to let actions finish.
t=1192 S.1 | - Long inference latency consumed ticks and caused Power buffer to hit zero repeatedly. Power went offline several times, doubling processing duration and causing integrity loss. Integrity fell from 100 to ~70.3, but only one subsystem is offline and health remains ~90.1.
t=1192 S.1 | - Depositing wrong slots caused harmless failed-precondition errors; always inspect inventory after processing.
t=1192 S.1 | - Power has been offline at latest snapshot (buffer 0), while thermal ~16.7 and biofilter ~15.4 remain online.
t=1192 S.1 | 
t=1192 S.1 | Next: let Agent 1 finish returning, observe it, process its crystal slots immediately (10 ticks while power offline), then deposit FuelRod to restore Power. Process/deposit any remaining ore or xenoflora afterward. Avoid unnecessary observations and use the other agent for parallel actions.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=26 A0 move_to(target_zone=1) -> pending +7t [T 19.35 P 23.94 B 19.70]
t=34 A1 move_to(target_zone=3) -> pending +7t [T 19.16 P 23.62 B 19.61]
t=47 A0 observe() -> ok +12t [T 18.87 P 23.15 B 19.48]
t=56 A0 gather(resource_node=7) -> started +9t [T 18.63 P 22.76 B 19.37]
t=65 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=30) [T 18.42 P 22.40 B 19.27]
t=75 A0 gather(resource_node=7) -> started +9t STALE(ended,age=18) [T 18.18 P 22.01 B 19.16]
t=89 A1 gather(resource_node=10) -> started +13t STALE(ended,age=23) [T 17.84 P 21.46 B 19.01]
t=100 A0 gather(resource_node=7) -> started +10t STALE(ended,age=24) [T 17.58 P 21.02 B 18.88]
t=110 A1 gather(resource_node=10) -> started +9t STALE(ended,age=20) [T 17.34 P 20.63 B 18.77]
t=123 A0 gather(resource_node=7) -> started +12t STALE(ended,age=22) [T 17.02 P 20.12 B 18.63]
t=141 A0 observe() -> ok +17t [T 16.62 P 19.45 B 18.44]
t=154 A0 move_to(target_zone=0) -> pending +13t [T 16.28 P 18.90 B 18.29]
t=165 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=54) [T 16.02 P 18.47 B 18.17]
t=178 A0 observe() -> ok +12t [T 15.73 P 17.99 B 18.03]
t=187 A0 process(input_slot=0,station=0) -> started +9t [T 15.49 P 17.60 B 17.92]
t=199 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=33) [T 15.20 P 17.13 B 17.79]
t=210 A0 process(input_slot=1,station=0) -> started +10t STALE(ended,age=22) [T 14.94 P 16.70 B 17.67]
t=222 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 17.65 P 16.22 B 17.54]
t=240 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=40) [T 17.22 P 15.51 B 17.34]
t=255 A1 deposit(target=0,slot=3) -> success +14t [T 16.86 P 17.92 B 17.17]
t=271 A1 process(input_slot=1,station=0) -> started +15t [T 16.47 P 17.29 B 17.00]
t=284 A0 process(input_slot=2,station=0) -> started +12t [T 16.16 P 16.78 B 16.85]
t=295 A0 deposit(target=0,slot=1) -> success +10t STALE(ended,age=10) [T 18.90 P 16.35 B 16.73]
t=306 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=34) [T 18.63 P 15.92 B 16.61]
t=315 A1 deposit(target=0,slot=0) -> success +8t [T 18.42 P 18.56 B 16.51]
t=331 A1 process(input_slot=2,station=0) -> started +15t [T 18.03 P 17.93 B 16.33]
t=344 A0 process(input_slot=3,station=0) -> started +12t [T 17.72 P 17.42 B 16.19]
t=355 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=23) [T 17.46 P 16.99 B 16.07]
t=364 A1 deposit(target=0,slot=0) -> success +8t [T 17.24 P 19.63 B 15.97]
t=376 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +11t STALE(ended,age=31) [T 16.95 P 19.16 B 15.84]
t=388 A0 deposit(target=0,slot=0) -> success +11t [T 19.66 P 18.69 B 15.71]
t=399 A0 deposit(target=0,slot=1) -> success +10t [T 22.40 P 18.26 B 15.58]
t=412 A0 move_to(target_zone=1) -> pending +12t [T 22.09 P 17.74 B 15.44]
t=425 A1 move_to(target_zone=1) -> pending +12t [T 21.78 P 17.23 B 15.30]
t=436 A0 observe() -> ok +10t [T 21.54 P 16.84 B 15.19]
t=447 A0 gather(resource_node=7) -> started +11t [T 21.25 P 16.37 B 15.05]
t=457 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=31) [T 21.01 P 15.97 B 14.94]
t=474 A0 gather(resource_node=7) -> started +16t STALE(ended,age=26) [T 20.60 P 15.30 B 14.76]
t=487 A1 gather(resource_node=8) -> started +12t STALE(ended,age=29) [T 20.29 P 14.79 B 14.61]
t=501 A0 gather(resource_node=7) -> started +13t STALE(ended,age=26) [T 19.95 P 14.24 B 14.46]
t=516 A1 gather(resource_node=8) -> started +14t STALE(ended,age=28) [T 19.59 P 13.65 B 14.29]
t=535 A0 gather(resource_node=7) -> started +18t STALE(ended,age=33) [T 19.14 P 12.90 B 14.08]
t=571 A1 gather(resource_node=8) -> started +35t STALE(ended,age=54) [T 18.27 P 11.49 B 13.69]
t=584 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=48) [T 17.96 P 10.97 B 13.54]
t=594 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 17.72 P 10.58 B 13.43]
t=603 A0 observe() -> ok +8t [T 17.53 P 10.27 B 13.34]
t=613 A0 process(input_slot=0,station=0) -> started +10t [T 17.26 P 9.83 B 13.22]
t=625 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=30) [T 16.98 P 9.36 B 13.09]
t=638 A0 process(input_slot=1,station=0) -> started +12t STALE(ended,age=24) [T 16.66 P 8.85 B 12.95]
t=652 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 16.33 P 8.30 B 14.79]
t=664 A1 process(input_slot=1,station=0) -> started +11t [T 16.04 P 7.83 B 14.66]
t=685 A0 deposit(target=0,slot=1) -> success +20t STALE(ended,age=46) [T 18.54 P 7.00 B 14.43]
t=706 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +20t STALE(ended,age=41) [T 18.03 P 6.17 B 14.19]
t=718 A1 deposit(target=0,slot=0) -> success +11t [T 17.74 P 5.70 B 16.06]
t=730 A0 deposit(target=0,slot=0) -> success +11t [T 20.46 P 5.23 B 15.93]
t=742 A0 process(input_slot=2,station=0) -> started +11t [T 20.17 P 4.76 B 15.80]
t=760 A1 process(input_slot=2,station=0) -> started +17t [T 19.74 P 4.05 B 15.60]
t=777 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +16t STALE(ended,age=34) [T 19.33 P 3.38 B 15.41]
t=805 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +27t STALE(ended,age=44) [T 18.66 P 2.28 B 15.10]
t=821 A1 deposit(target=0,slot=0) -> success +15t [T 18.27 P 1.65 B 16.93]
t=835 A0 deposit(target=0,slot=0) -> success +13t [T 20.94 P 1.10 B 16.77]
t=852 A1 move_to(target_zone=3) -> pending +16t [T 20.53 P 0.43 B 16.58]
t=872 A0 process(input_slot=3,station=0) -> started +19t [T 20.05 P 0.00 B 16.36]
t=886 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=33) [T 19.71 P 0.00 B 16.21]
t=904 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +17t STALE(ended,age=31) [T 19.28 P 0.00 B 16.01]
t=918 A0 deposit(target=0,slot=0) -> success +13t [T 21.94 P 0.00 B 15.85]
t=930 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=43) [T 21.66 P 0.00 B 15.72]
t=943 A1 observe() -> ok +12t [T 21.37 P 0.00 B 15.59]
t=954 A1 process(input_slot=0,station=0) -> started +11t [T 21.08 P 0.00 B 15.46]
t=969 A0 observe() -> ok +14t [T 20.74 P 0.00 B 15.30]
t=981 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=26) [T 20.43 P 0.00 B 15.16]
t=994 A1 deposit(target=0,slot=1) -> success +12t [T 20.12 P 2.96 B 15.02]
t=1007 A1 process(input_slot=3,station=0) -> started +12t [T 19.81 P 2.45 B 14.87]
t=1034 A0 observe() -> ok +26t [T 19.18 P 1.43 B 14.58]
t=1048 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +14t STALE(ended,age=40) [T 18.82 P 0.84 B 14.42]
t=1061 A1 deposit(target=0,slot=0) -> success +12t [T 18.51 P 0.32 B 16.28]
t=1074 A1 move_to(target_zone=3) -> pending +12t [T 18.20 P 0.00 B 16.13]
t=1087 A1 observe() -> ok +12t [T 17.91 P 0.00 B 16.00]
t=1099 A1 gather(resource_node=10) -> started +12t [T 17.60 P 0.00 B 15.86]
t=1112 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 17.29 P 0.00 B 15.71]
t=1125 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 16.98 P 0.00 B 15.57]
t=1136 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 16.71 P 0.00 B 15.45]
t=1217 A1 observe() -> ok +25t [T 14.79 P 0.00 B 14.56]
t=1226 A1 process(input_slot=0,station=0) -> started +9t [T 14.55 P 0.00 B 14.45]
t=1237 A1 observe() -> ok +10t [T 14.31 P 0.00 B 14.34]
t=1247 A0 observe() -> ok +10t [T 14.07 P 0.00 B 14.23]
t=1255 A1 observe() -> ok +8t [T 13.88 P 0.00 B 14.15]
t=1263 A1 deposit(target=0,slot=3) -> success +8t [T 13.66 P 2.96 B 14.05]
t=1274 A1 process(input_slot=1,station=0) -> started +10t [T 13.40 P 2.53 B 13.92]
t=1284 A1 observe() -> ok +9t [T 13.18 P 2.17 B 13.82]
t=1292 A1 deposit(target=0,slot=0) -> success +8t [T 12.97 P 4.82 B 13.73]
t=1311 A1 process(input_slot=2,station=0) -> started +18t [T 12.51 P 4.07 B 13.52]
t=1328 A1 observe() -> ok +16t [T 12.13 P 3.44 B 13.34]
t=1338 A1 deposit(target=0,slot=0) -> success +10t [T 11.86 P 6.01 B 13.22]
t=1347 A1 move_to(target_zone=3) -> pending +8t [T 11.65 P 5.65 B 13.12]
t=1367 A0 move_to(target_zone=1) -> pending +19t [T 11.17 P 4.87 B 12.90]
t=1381 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=33) [T 10.83 P 4.32 B 12.74]
t=1391 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=23) [T 10.59 P 3.92 B 12.63]
t=1403 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 10.30 P 3.45 B 12.50]
t=1413 A0 gather(resource_node=7) -> started +9t STALE(ended,age=21) [T 10.06 P 3.06 B 12.39]
t=1425 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 9.78 P 2.58 B 12.26]
t=1446 A0 gather(resource_node=7) -> started +20t STALE(ended,age=32) [T 9.27 P 1.76 B 12.03]
t=1458 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=32) [T 8.98 P 1.29 B 11.89]
t=1469 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 8.72 P 0.85 B 11.77]
t=1479 A1 observe() -> ok +9t [T 8.50 P 0.50 B 11.67]
t=1493 A1 process(input_slot=0,station=0) -> started +14t [T 8.14 P 0.00 B 11.51]
t=1524 A0 observe() -> ok +30t [T 7.42 P 0.00 B 11.18]
t=1535 A1 observe() -> ok +11t [T 7.16 P 0.00 B 11.05]
t=1548 A1 deposit(target=0,slot=3) -> success +13t [T 6.82 P 2.96 B 10.90]
t=1572 A0 process(input_slot=0,station=0) -> started +23t [T 6.25 P 2.02 B 10.63]
t=1583 A1 observe() -> ok +10t [T 6.01 P 1.62 B 10.52]
t=1597 A0 observe() -> ok +14t [T 5.67 P 1.07 B 10.37]
t=1606 A0 deposit(target=0,slot=3) -> success +9t [T 8.43 P 0.68 B 10.26]
t=1617 A0 process(input_slot=1,station=0) -> started +10t [T 8.17 P 0.24 B 10.14]
t=1628 A0 observe() -> ok +10t [T 7.93 P 0.00 B 10.03]
t=1637 A0 deposit(target=0,slot=0) -> success +9t [T 10.69 P 0.00 B 9.92]
t=1650 A1 process(input_slot=1,station=0) -> started +12t [T 10.38 P 0.00 B 9.77]
t=1667 A0 process(input_slot=2,station=0) -> started +16t [T 9.97 P 0.00 B 9.59]
t=1682 A1 observe() -> ok +14t [T 9.63 P 0.00 B 9.43]
t=1695 A1 deposit(target=0,slot=0) -> success +13t [T 9.30 P 2.96 B 9.28]
t=1718 A0 observe() -> ok +22t [T 8.77 P 2.09 B 9.03]
t=1731 A0 deposit(target=0,slot=0) -> success +13t [T 11.43 P 1.54 B 8.88]
t=1743 A1 process(input_slot=2,station=0) -> started +11t [T 11.14 P 1.07 B 8.75]
t=1753 A0 observe() -> ok +9t [T 10.93 P 0.72 B 8.65]
t=1762 A1 observe() -> ok +9t [T 10.71 P 0.36 B 8.55]
t=1789 A1 deposit(target=0,slot=0) -> success +27t [T 10.04 P 2.96 B 8.24]
t=1804 A1 move_to(target_zone=3) -> pending +14t [T 9.68 P 2.37 B 8.07]
t=1815 A0 move_to(target_zone=1) -> pending +10t [T 9.42 P 1.94 B 7.95]
t=1831 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=26) [T 9.03 P 1.31 B 7.78]
t=1844 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=28) [T 8.72 P 0.80 B 7.63]
t=1858 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 8.38 P 0.24 B 7.48]
t=1869 A0 gather(resource_node=8) -> started +10t STALE(ended,age=24) [T 8.12 P 0.00 B 7.36]
t=1889 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=30) [T 7.64 P 0.00 B 7.13]
t=1901 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=31) [T 7.35 P 0.00 B 7.00]
t=1921 A1 observe() -> ok +19t [T 6.90 P 0.00 B 6.79]
t=1934 A1 process(input_slot=0,station=0) -> started +13t [T 6.56 P 0.00 B 6.64]
t=1947 A1 observe() -> ok +12t [T 6.27 P 0.00 B 6.51]
t=1960 A0 observe() -> ok +13t [T 5.96 P 0.00 B 6.36]
t=1975 A1 observe() -> ok +15t [T 5.60 P 0.00 B 6.20]
t=1989 A1 deposit(target=0,slot=2) -> success +14t [T 5.24 P 2.96 B 6.03]
t=2003 A0 observe() -> ok +13t [T 4.93 P 2.45 B 5.89]
t=2018 A0 process(input_slot=0,station=0) -> started +15t [T 4.54 P 1.82 B 5.71]
t=2032 A1 observe() -> ok +13t [T 4.23 P 1.31 B 5.57]
t=2067 A0 observe() -> ok +35t [T 3.39 P 0.00 B 5.18]
t=2099 A0 deposit(target=0,slot=2) -> success +32t [T 2.60 P 0.00 B 6.82]
t=2117 A1 process(input_slot=1,station=0) -> started +17t [T 2.17 P 0.00 B 6.62]
t=2132 A1 observe() -> ok +14t [T 1.83 P 0.00 B 6.46]
