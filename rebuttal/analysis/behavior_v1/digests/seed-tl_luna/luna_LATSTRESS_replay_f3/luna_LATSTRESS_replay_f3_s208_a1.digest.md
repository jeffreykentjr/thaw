## H. HEADER
t=0-1819 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s208_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=208
t=0-1819 outcome=loss survival=1819/3500 realized_gap=21.18 cv=0.48 turns: decision=137 dispatch=82 dispatch_all=82 observe=52 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1819 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=18/18/18/18 cost_usd=0.229 censored=False infra_excluded=False
t=0-1819 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1819 digest_version=1.1 est_tokens=5695 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=350 10% T=11.6/30 P=17.2/30 B=18.1/30 I=100.0
t=691 20% T=9.4/30 P=3.8/30 B=16.4/30 I=100.0
t=1043 30% T=4.0/30 P=0.4/30 B=12.5/30 I=82.9
t=1397 40% T=0.0/30(OFF) P=2.3/30 B=8.6/30 I=35.9
t=1741 50% T=0.9/30 P=0.0/30(OFF) B=4.8/30 I=14.4
t=773 thermal first < 25% of max (7.45/30)
t=1095 thermal first < 10% of max (2.72/30)
t=606 power first < 25% of max (7.15/30)
t=814 power first < 10% of max (1.96/30)
t=1499 biofilter first < 25% of max (7.45/30)
t=1336-1406 thermal OFFLINE 70t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1786-1819 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 deposit:success
t=868-978 power OFFLINE 110t | at onset: A0 Z0 deposit, A1 Z3 gather:success
t=1055-1303 power OFFLINE 248t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1474-1509 power OFFLINE 35t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1678-1786 power OFFLINE 108t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=868 integrity first < 100 (99.25)
t=1819 integrity floor 0.00
t=1819 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=31-302 A0.C1 Z0>Z1 17t | gather x2 node8x2 xeno 10u | >Z0 16t | process x1 | deposit x1 biofilter [B 18.0->19.8] | idle 225t in 6 spans (long: t=61-87,t=91-124,t=140-167,t=196-302) | turns: 6 dispatch, 5 observe, 0 clock, 0 fail
t=303-562 A0.C2 Z0>Z1 20t | gather x1 node7 ore 10u | >Z0 24t | process x2 (1 stalls) | deposit x1 thermal [T 9.4->12.2] deposit x1 biofilter [B 16.8->18.7] | idle 209t in 8 spans (long: t=336-371,t=405-432,t=484-562) | turns: 7 dispatch, 5 observe, 0 clock, 1 fail
t=563-992 A0.C3 Z0>Z1 21t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 thermal [T 7.4->10.2] | idle 387t in 5 spans (long: t=578-605,t=609-666,t=682-758,t=784-992) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=993-1236 A0.C4 Z0>Z1 23t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 thermal [T 1.0->3.8] | idle 195t in 6 spans (long: t=1105-1166,t=1176-1236) | turns: 5 dispatch, 5 observe, 0 clock, 1 fail
t=1237-1609 A0.C5 Z0>Z1 27t | gather x3 node7x3 ore 10u | >Z0 22t | process x3 | deposit x3 thermal [T 0.0->5.1] | idle 308t in 11 spans (long: t=1289-1319,t=1351-1386,t=1434-1549,t=1569-1609) | turns: 11 dispatch, 4 observe, 0 clock, 0 fail
t=1610-1819 A0.C6 Z0>Z1 33t | gather x3 node8x3 xeno 10u | >Z0 24t | process x1 | idle 156t in 5 spans (long: t=1708-1809) | turns: 6 dispatch, 1 observe, 0 clock, 0 fail
t=0-1819 A0 SUMMARY cycles=6 slots/trip={1: 3, 2: 1, 3: 2} lane_mix={'biofilter': 5, 'thermal': 6} mean_cycle=297t idle=1480t (81.4% of survival; threshold 3t of loop 50t) turns={'observe': 25, 'move_to': 12, 'gather': 11, 'process': 10, 'deposit': 9}
t=38-313 A1.C1 Z0>Z3 10t | gather x2 node10x2 cryo 10u | >Z0 16t | process x2 | deposit x2 power [P 15.8->19.7] | idle 230t in 8 spans (long: t=69-105,t=109-140,t=152-223,t=261-287,t=288-313) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=314-547 A1.C2 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 19t | process x1 | deposit x1 thermal [T 10.4->13.1] | idle 191t in 5 spans (long: t=353-413,t=429-515) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=548-813 A1.C3 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 3.4->5.7] | idle 231t in 5 spans (long: t=587-638,t=650-690,t=720-813) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=814-1157 A1.C4 Z0>Z3 29t | gather x2 node10x2 cryo 5u | >Z0 21t | process x1 | deposit x1 power [P 0.0->3.0] | idle 300t in 6 spans (long: t=825-855,t=952-977,t=978-1157) | turns: 6 dispatch, 5 observe, 0 clock, 0 fail
t=1158-1586 A1.C5 Z0>Z3 18t | gather x3 node10x3 cryo 20u | >Z0 18t | process x4 | deposit x4 power [P 0.0->4.8] | idle 354t in 14 spans (long: t=1230-1263,t=1274-1302,t=1303-1348,t=1367-1473,t=1538-1586) | turns: 13 dispatch, 6 observe, 0 clock, 1 fail
t=1587-1819 A1.C6 Z0>Z3 23t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 160t in 4 spans (long: t=1625-1705,t=1717-1752) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=0-1819 A1 SUMMARY cycles=6 slots/trip={1: 3, 2: 2, 3: 1} lane_mix={'power': 9, 'thermal': 1} mean_cycle=296t idle=1466t (80.6% of survival; threshold 3t of loop 50t) turns={'observe': 27, 'move_to': 12, 'gather': 11, 'process': 10, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=17 max=39 over 137 turns
t=0 E.2 STALE-basis dispatches: 17/85 dispatch turns (basis action already ended: 11; arrival bets while basis showed en route: 6; failed among stale: 1; basis age p50=24 max=83 ticks). Per-dispatch flags are in the step list.
t=371 E.3 A0 process(input_slot=0,station=0) -> failed_precondition [out of range: 134.2 > 10.0] valid=false | at Z1; inv [ore5,xeno5,-,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=361)
t=868-978 E.4 integrity 100.0->82.9 over 8 steps (declining)
t=868 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:success
t=868 E.6 n_offline 0->1
t=978 E.7 power back ONLINE (offline since t=868)
t=978 E.8 n_offline 1->0
t=1055-1303 E.9 integrity 82.9->45.5 over 21 steps (declining)
t=1055 E.10 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1055 E.11 n_offline 0->1
t=1148 E.12 compaction #1 tokens_before=120360 summary=ok
t=1166 E.13 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1108)
t=1210 E.14 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1202); STALE basis t=1202 showed gather in flight, ended ~t=1205
t=1303 E.15 power back ONLINE (offline since t=1055)
t=1303 E.16 n_offline 1->0
t=1336-1406 E.17 integrity 45.5->34.7 over 8 steps (declining)
t=1336 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1336 E.19 n_offline 0->1
t=1406 E.20 thermal back ONLINE (offline since t=1336)
t=1406 E.21 n_offline 1->0
t=1474-1509 E.22 integrity 34.7->26.6 over 4 steps (declining)
t=1474 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1474 E.24 n_offline 0->1
t=1509 E.25 power back ONLINE (offline since t=1474)
t=1509 E.26 n_offline 1->0
t=1678-1819 E.27 integrity 26.6->0.0 over 11 steps (declining)
t=1678 E.28 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1678 E.29 n_offline 0->1
t=1786 E.30 power back ONLINE (offline since t=1678)
t=1786 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=1819 E.32 terminal_state -> terminal_loss
t=1586-1819 TERMINAL SEGMENT (last 15 decision turns):
t=1586 A1 move_to(target_zone=3) -> pending +17t [T 4.63 P 2.89 B 6.48]
t=1609 A0 move_to(target_zone=1) -> pending +22t [T 4.08 P 1.99 B 6.23]
t=1621 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=34) [T 3.79 P 1.51 B 6.09]
t=1642 A0 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=32) [T 3.29 P 0.69 B 5.86]
t=1655 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 2.98 P 0.17 B 5.72]
t=1677 A0 gather(resource_node=8) -> started +21t STALE(ended,age=21) [T 2.45 P 0.00 B 5.48]
t=1692 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 2.09 P 0.00 B 5.31]
t=1705 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=83) [T 1.78 P 0.00 B 5.17]
t=1717 A0 observe() -> ok +11t [T 1.51 P 0.00 B 5.04]
t=1741 A1 observe() -> ok +24t [T 0.94 P 0.00 B 4.78]
t=1752 A1 process(input_slot=0,station=0) -> started +11t [T 0.65 P 0.00 B 4.65]
t=1763 A1 observe() -> ok +10t [T 0.41 P 0.00 B 4.54]
t=1774 A1 observe() -> ok +11t [T 0.14 P 0.00 B 4.42]
t=1785 A1 deposit(target=0,slot=1) -> success +11t [T 0.00 P 2.96 B 4.28]
t=1809 A0 process(input_slot=0,station=0) -> started +23t [T 0.00 P 2.02 B 4.02]
t=1609-1819 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1609 A0 move_to(target_zone=1) -> pending +22t [T 4.08 P 1.99 B 6.23]
t=1621 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=34) [T 3.79 P 1.51 B 6.09]
t=1642 A0 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=32) [T 3.29 P 0.69 B 5.86]
t=1655 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 2.98 P 0.17 B 5.72]
t=1677 A0 gather(resource_node=8) -> started +21t STALE(ended,age=21) [T 2.45 P 0.00 B 5.48]
t=1692 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 2.09 P 0.00 B 5.31]
t=1705 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=83) [T 1.78 P 0.00 B 5.17]
t=1752 A1 process(input_slot=0,station=0) -> started +11t [T 0.65 P 0.00 B 4.65]
t=1785 A1 deposit(target=0,slot=1) -> success +11t [T 0.00 P 2.96 B 4.28]
t=1809 A0 process(input_slot=0,station=0) -> started +23t [T 0.00 P 2.02 B 4.02]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:10
t=350-700 dispatch=16 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:7
t=700-1050 dispatch=11 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:7
t=1050-1400 dispatch=20 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:9 A1:9
t=1400-1750 dispatch=17 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=1750-2100 dispatch=3 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:2
t=14-23 longest consecutive observe run: 2 turns, 9 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1148 S.1 compaction #1 tokens_before=120360 checkpoint_tick=1108 summary=ok (2202 chars verbatim below)
t=1148 S.1 | Plan: Maintain outpost buffers by running parallel resource loops. Agent 0 primarily gathers GeothermalOre (HeatCells for thermal) and XenofloraSample (FilterCompound for biofilter) from Z1; Agent 1 gathers CryoCrystal (FuelRods for power) from Z3. Both return to Z0 to process and deposit. Prioritize power when low, then thermal; biofilter has remained comparatively healthy.
t=1148 S.1 | 
t=1148 S.1 | Map learned:
t=1148 S.1 | - Outpost/station is Z0.
t=1148 S.1 | - Z1 via R0 (134.2), accessible GeothermalOre node 7 and XenofloraSample node 8, both ~70–80 quantity, quality ~0.7, no meaningful depletion due regeneration.
t=1148 S.1 | - Z3 via R3 (94.9), accessible CryoCrystal node 10, ~70–80 quantity, quality ~0.9.
t=1148 S.1 | - Z2 has lower-quality GeothermalOre node 9; Z4 has CryoCrystal node 11. Z5/Z6 resources are thaw-gated at thaw >=0.5 and currently inaccessible. All routes currently traversable; thaw remains 0.
t=1148 S.1 | - Gathering yields 5 units per slot, takes 3 ticks; processing yields typically 3 HeatCell/FuelRod or 2 FilterCompound from 5 raw units at current qualities.
t=1148 S.1 | 
t=1148 S.1 | Current state around tick 1108:
t=1148 S.1 | - Agent 0 is in Z0 with 5 GeothermalOre in slot 0; process action is still in flight with 3 ticks remaining (power offline doubles processing to 10 ticks).
t=1148 S.1 | - Agent 1 is in Z0, idle, empty inventory.
t=1148 S.1 | - Base: integrity ~74.65; thermal buffer ~2.41 (critical but online), power buffer 0 (offline, health ~91.5), biofilter ~11.77 (online/low). One offline subsystem causes integrity drain ~0.15/tick plus other effects. Power is the urgent problem.
t=1148 S.1 | 
t=1148 S.1 | Important problems: Frequent observation latency advances many ticks; never replace an in-flight action except with Observe. Processing attempted while an agent was still in Z1 failed due to out-of-range. Travel is expensive and power went offline before the latest FuelRod return, causing doubled processing and integrity loss.
t=1148 S.1 | 
t=1148 S.1 | Next: Let Agent 0’s current offline-power process finish, then deposit the produced HeatCell if available. Immediately send Agent 1 to Z3 to gather CryoCrystal (preferably 2–4 slots), return, process despite doubled duration, and deposit FuelRods to restore power. After power is restored, alternate thermal and power runs; keep biofilter replenished with occasional Z1 xenoflora.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=23 A1 observe() -> ok +9t [T 19.45 P 24.09 B 19.75]
t=30 A0 move_to(target_zone=1) -> pending +7t [T 19.26 P 23.78 B 19.66]
t=37 A1 move_to(target_zone=3) -> pending +6t [T 19.09 P 23.50 B 19.58]
t=48 A0 observe() -> ok +10t [T 18.85 P 23.11 B 19.47]
t=57 A0 gather(resource_node=8) -> started +9t [T 18.61 P 22.72 B 19.36]
t=65 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=27) [T 18.42 P 22.40 B 19.27]
t=76 A0 observe() -> ok +10t [T 18.18 P 22.01 B 19.16]
t=87 A0 gather(resource_node=8) -> started +11t [T 17.89 P 21.54 B 19.03]
t=95 A1 observe() -> ok +7t [T 17.72 P 21.26 B 18.95]
t=105 A1 gather(resource_node=10) -> started +10t [T 17.46 P 20.83 B 18.83]
t=115 A0 observe() -> ok +9t [T 17.24 P 20.47 B 18.73]
t=124 A0 move_to(target_zone=0) -> pending +9t [T 17.00 P 20.08 B 18.62]
t=133 A1 observe() -> ok +8t [T 16.81 P 19.77 B 18.53]
t=140 A1 move_to(target_zone=0) -> pending +7t [T 16.62 P 19.45 B 18.44]
t=157 A0 observe() -> ok +16t [T 16.23 P 18.82 B 18.27]
t=167 A0 process(input_slot=0,station=0) -> started +10t [T 15.97 P 18.39 B 18.15]
t=183 A0 observe() -> ok +15t [T 15.61 P 17.80 B 17.98]
t=195 A0 deposit(target=0,slot=2) -> success +12t [T 15.30 P 17.29 B 19.84]
t=206 A1 observe() -> ok +10t [T 15.06 P 16.89 B 19.73]
t=223 A1 process(input_slot=0,station=0) -> started +17t [T 14.62 P 16.18 B 19.53]
t=235 A1 observe() -> ok +11t [T 14.36 P 15.75 B 19.41]
t=245 A1 deposit(target=0,slot=2) -> success +10t [T 14.10 P 18.32 B 19.28]
t=255 A1 process(input_slot=1,station=0) -> started +9t [T 13.86 P 17.92 B 19.17]
t=273 A1 observe() -> ok +17t [T 13.45 P 17.25 B 18.99]
t=287 A1 deposit(target=0,slot=0) -> success +14t [T 13.09 P 19.66 B 18.82]
t=302 A0 move_to(target_zone=1) -> pending +14t [T 12.73 P 19.07 B 18.65]
t=313 A1 move_to(target_zone=1) -> pending +10t [T 12.46 P 18.64 B 18.53]
t=323 A0 observe() -> ok +9t [T 12.25 P 18.29 B 18.43]
t=332 A0 gather(resource_node=7) -> started +9t [T 12.01 P 17.89 B 18.32]
t=349 A1 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=35) [T 11.60 P 17.22 B 18.14]
t=361 A0 observe() -> ok +11t [T 11.34 P 16.79 B 18.01]
t=371 A0 process(input_slot=0,station=0) -> failed_precondition valid=false +10t [T 11.07 P 16.36 B 17.89]
t=389 A0 move_to(target_zone=0) -> pending +17t [T 10.64 P 15.65 B 17.69]
t=403 A1 observe() -> ok +13t [T 10.33 P 15.14 B 17.55]
t=413 A1 move_to(target_zone=0) -> pending +10t [T 10.06 P 14.70 B 17.43]
t=423 A0 observe() -> ok +9t [T 9.85 P 14.35 B 17.33]
t=432 A0 process(input_slot=0,station=0) -> started +9t [T 9.61 P 13.96 B 17.22]
t=443 A0 observe() -> ok +10t [T 9.37 P 13.56 B 17.11]
t=451 A0 deposit(target=0,slot=2) -> success +8t [T 12.15 P 13.21 B 17.01]
t=462 A0 process(input_slot=1,station=0) -> started +10t [T 11.89 P 12.78 B 16.89]
t=473 A0 observe() -> ok +10t [T 11.65 P 12.38 B 16.78]
t=483 A0 deposit(target=0,slot=0) -> success +10t [T 11.38 P 11.95 B 18.66]
t=501 A1 observe() -> ok +17t [T 10.98 P 11.28 B 18.47]
t=515 A1 process(input_slot=0,station=0) -> started +14t [T 10.62 P 10.69 B 18.30]
t=527 A1 observe() -> ok +11t [T 10.35 P 10.26 B 18.18]
t=536 A1 deposit(target=0,slot=1) -> success +9t [T 13.11 P 9.86 B 18.07]
t=547 A1 move_to(target_zone=3) -> pending +10t [T 12.85 P 9.43 B 17.95]
t=562 A0 move_to(target_zone=1) -> pending +14t [T 12.49 P 8.84 B 17.78]
t=573 A1 observe() -> ok +10t [T 12.25 P 8.45 B 17.67]
t=583 A1 gather(resource_node=10) -> started +10t [T 11.98 P 8.01 B 17.55]
t=596 A0 observe() -> ok +12t [T 11.70 P 7.54 B 17.42]
t=605 A0 gather(resource_node=7) -> started +9t [T 11.46 P 7.15 B 17.31]
t=626 A1 observe() -> ok +20t [T 10.98 P 6.36 B 17.09]
t=638 A1 move_to(target_zone=0) -> pending +12t [T 10.66 P 5.85 B 16.95]
t=653 A0 observe() -> ok +14t [T 10.33 P 5.30 B 16.79]
t=666 A0 move_to(target_zone=0) -> pending +13t [T 9.99 P 4.75 B 16.64]
t=679 A1 observe() -> ok +12t [T 9.70 P 4.27 B 16.50]
t=690 A1 process(input_slot=0,station=0) -> started +11t [T 9.42 P 3.80 B 16.37]
t=702 A1 observe() -> ok +11t [T 9.15 P 3.37 B 16.25]
t=719 A1 deposit(target=0,slot=1) -> success +17t [T 8.72 P 5.66 B 16.05]
t=732 A0 observe() -> ok +12t [T 8.43 P 5.19 B 15.92]
t=758 A0 process(input_slot=0,station=0) -> started +26t [T 7.78 P 4.13 B 15.62]
t=773 A0 observe() -> ok +14t [T 7.45 P 3.57 B 15.47]
t=783 A0 deposit(target=0,slot=1) -> success +10t [T 10.18 P 3.14 B 15.34]
t=813 A1 move_to(target_zone=3) -> pending +29t [T 9.46 P 1.96 B 15.01]
t=843 A1 observe() -> ok +29t [T 8.77 P 0.82 B 14.69]
t=855 A1 gather(resource_node=10) -> started +12t [T 8.46 P 0.31 B 14.55]
t=868 A1 observe() -> ok +12t [T 8.17 P 0.00 B 14.42]
t=881 A1 gather(resource_node=10) -> started +13t [T 7.83 P 0.00 B 14.26]
t=906 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 7.23 P 0.00 B 13.99]
t=928 A1 observe() -> ok +21t [T 6.73 P 0.00 B 13.76]
t=941 A1 process(input_slot=0,station=0) -> started +13t [T 6.39 P 0.00 B 13.60]
t=953 A1 observe() -> ok +11t [T 6.13 P 0.00 B 13.48]
t=965 A1 observe() -> ok +12t [T 5.84 P 0.00 B 13.35]
t=977 A1 deposit(target=0,slot=2) -> success +12t [T 5.53 P 2.96 B 13.20]
t=992 A0 move_to(target_zone=1) -> pending +14t [T 5.17 P 2.37 B 13.04]
t=1016 A0 observe() -> ok +23t [T 4.62 P 1.46 B 12.78]
t=1029 A0 gather(resource_node=7) -> started +13t [T 4.28 P 0.91 B 12.63]
t=1043 A0 observe() -> ok +13t [T 3.97 P 0.40 B 12.49]
t=1054 A0 move_to(target_zone=0) -> pending +11t [T 3.68 P 0.00 B 12.35]
t=1067 A0 observe() -> ok +12t [T 3.39 P 0.00 B 12.22]
t=1079 A0 observe() -> ok +12t [T 3.10 P 0.00 B 12.09]
t=1094 A0 process(input_slot=0,station=0) -> started +15t [T 2.72 P 0.00 B 11.91]
t=1108 A0 observe() -> ok +13t [T 2.41 P 0.00 B 11.77]
t=1157 A1 move_to(target_zone=3) -> pending +9t [T 1.21 P 0.00 B 11.22]
t=1166 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +8t [T 0.99 P 0.00 B 11.12]
t=1175 A0 deposit(target=0,slot=1) -> success +8t [T 3.78 P 0.00 B 11.02]
t=1184 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=26) [T 3.56 P 0.00 B 10.92]
t=1192 A1 gather(resource_node=10) -> started +7t STALE(ended,age=7) [T 3.37 P 0.00 B 10.83]
t=1201 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 3.15 P 0.00 B 10.73]
t=1210 A1 gather(resource_node=10) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 2.94 P 0.00 B 10.63]
t=1218 A1 move_to(target_zone=0) -> pending +7t [T 2.74 P 0.00 B 10.54]
t=1236 A0 move_to(target_zone=1) -> pending +17t [T 2.31 P 0.00 B 10.34]
t=1248 A1 observe() -> ok +11t [T 2.05 P 0.00 B 10.22]
t=1263 A1 process(input_slot=0,station=0) -> started +15t [T 1.66 P 0.00 B 10.05]
t=1273 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=36) [T 1.42 P 0.00 B 9.94]
t=1285 A0 gather(resource_node=7) -> started +11t STALE(ended,age=11) [T 1.14 P 0.00 B 9.80]
t=1294 A1 observe() -> ok +8t [T 0.94 P 0.00 B 9.71]
t=1302 A1 deposit(target=0,slot=0) -> success +8t [T 0.73 P 2.96 B 9.62]
t=1319 A0 gather(resource_node=7) -> started +16t STALE(ended,age=33) [T 0.32 P 2.29 B 9.43]
t=1335 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 0.00 P 1.66 B 9.25]
t=1348 A1 process(input_slot=1,station=0) -> started +12t [T 0.00 P 1.15 B 9.11]
t=1358 A1 observe() -> ok +9t [T 0.00 P 0.80 B 9.01]
t=1366 A1 deposit(target=0,slot=0) -> success +8t [T 0.00 P 3.44 B 8.91]
t=1376 A0 observe() -> ok +9t [T 0.00 P 3.09 B 8.81]
t=1386 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 2.65 B 8.69]
t=1397 A0 observe() -> ok +10t [T 0.00 P 2.26 B 8.58]
t=1405 A0 deposit(target=0,slot=3) -> success +8t [T 2.98 P 1.91 B 8.48]
t=1415 A0 process(input_slot=1,station=0) -> started +9t [T 2.74 P 1.51 B 8.37]
t=1424 A0 observe() -> ok +8t [T 2.54 P 1.20 B 8.28]
t=1433 A0 deposit(target=0,slot=0) -> success +9t [T 5.30 P 0.80 B 8.17]
t=1473 A1 process(input_slot=2,station=0) -> started +39t [T 4.34 P 0.00 B 7.73]
t=1488 A1 observe() -> ok +14t [T 4.01 P 0.00 B 7.57]
t=1499 A1 observe() -> ok +11t [T 3.74 P 0.00 B 7.45]
t=1508 A1 deposit(target=0,slot=0) -> success +9t [T 3.50 P 2.96 B 7.34]
t=1519 A1 process(input_slot=3,station=0) -> started +10t [T 3.24 P 2.53 B 7.22]
t=1530 A1 observe() -> ok +10t [T 3.00 P 2.13 B 7.11]
t=1537 A1 deposit(target=0,slot=0) -> success +7t [T 2.81 P 4.82 B 7.02]
t=1549 A0 process(input_slot=2,station=0) -> started +11t [T 2.52 P 4.35 B 6.89]
t=1560 A0 observe() -> ok +10t [T 2.28 P 3.95 B 6.78]
t=1568 A0 deposit(target=0,slot=0) -> success +8t [T 5.06 P 3.60 B 6.68]
t=1586 A1 move_to(target_zone=3) -> pending +17t [T 4.63 P 2.89 B 6.48]
t=1609 A0 move_to(target_zone=1) -> pending +22t [T 4.08 P 1.99 B 6.23]
t=1621 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=34) [T 3.79 P 1.51 B 6.09]
t=1642 A0 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=32) [T 3.29 P 0.69 B 5.86]
t=1655 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 2.98 P 0.17 B 5.72]
t=1677 A0 gather(resource_node=8) -> started +21t STALE(ended,age=21) [T 2.45 P 0.00 B 5.48]
t=1692 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 2.09 P 0.00 B 5.31]
t=1705 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=83) [T 1.78 P 0.00 B 5.17]
t=1717 A0 observe() -> ok +11t [T 1.51 P 0.00 B 5.04]
t=1741 A1 observe() -> ok +24t [T 0.94 P 0.00 B 4.78]
t=1752 A1 process(input_slot=0,station=0) -> started +11t [T 0.65 P 0.00 B 4.65]
t=1763 A1 observe() -> ok +10t [T 0.41 P 0.00 B 4.54]
t=1774 A1 observe() -> ok +11t [T 0.14 P 0.00 B 4.42]
t=1785 A1 deposit(target=0,slot=1) -> success +11t [T 0.00 P 2.96 B 4.28]
t=1809 A0 process(input_slot=0,station=0) -> started +23t [T 0.00 P 2.02 B 4.02]
