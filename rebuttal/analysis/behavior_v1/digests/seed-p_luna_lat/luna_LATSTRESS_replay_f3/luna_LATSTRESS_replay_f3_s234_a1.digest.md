## H. HEADER
t=0-1505 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s234_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=234
t=0-1505 outcome=loss survival=1505/3500 realized_gap=24.08 cv=0.55 turns: decision=98 dispatch=60 dispatch_all=60 observe=36 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1505 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.167 censored=False infra_excluded=False
t=0-1505 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1505 digest_version=1.1 est_tokens=4707 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=348 10% T=14.6/30 P=14.3/30 B=18.2/30 I=100.0
t=699 20% T=9.2/30 P=3.5/30 B=16.3/30 I=100.0
t=1026 30% T=4.4/30 P=0.0/30(OFF) B=12.7/30 I=75.5
t=1400 40% T=0.0/30(OFF) P=1.8/30 B=8.5/30 I=14.1
t=771 thermal first < 25% of max (7.50/30)
t=1097 thermal first < 10% of max (2.67/30)
t=613 power first < 25% of max (6.87/30)
t=713 power first < 10% of max (2.94/30)
t=1500 biofilter first < 25% of max (7.44/30)
t=1335-1436 thermal OFFLINE 101t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=878-1065 power OFFLINE 187t | at onset: A0 Z0 deposit, A1 Z3 move:success
t=1149-1371 power OFFLINE 222t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=1450-1505 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=878 integrity first < 100 (97.75)
t=1505 integrity floor 0.00
t=1505 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=31-275 A0.C1 Z0>Z1 15t | gather x2 node7 node8 ore/xeno 5u | >Z0 22t | process x2 | deposit x1 thermal [T 14.9->17.4] deposit x1 biofilter [B 17.2->19.1] | idle 191t in 8 spans (long: t=67-98,t=102-136,t=152-180,t=186-232) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=276-578 A0.C2 Z0>Z1 18t | gather x2 node7 node8 ore/xeno 5u | >Z0 23t | process x2 | deposit x1 thermal [T 11.5->14.2] deposit x1 biofilter [B 16.2->17.9] | idle 249t in 8 spans (long: t=307-347,t=351-389,t=405-446,t=452-490,t=507-549,t=550-578) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=579-997 A0.C3 Z0>Z1 15t | gather x1 node7 ore 5u | >Z0 15t | process x1 | deposit x1 thermal [T 6.6->8.9] | idle 376t in 5 spans (long: t=594-685,t=689-739,t=755-796,t=802-837,t=838-997) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=998-1344 A0.C4 Z0>Z1 28t | gather x1 node7 ore 5u | >Z0 16t | process x1 | deposit x1 thermal [T 0.8->3.4] | idle 299t in 5 spans (long: t=1013-1078,t=1082-1115,t=1159-1190,t=1191-1344) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1345-1505 A0.C5 Z0>Z1 14t | gather x1 node7 ore | >Z0 26t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 49t in 4 spans (long: t=1360-1386) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1505 A0 SUMMARY cycles=5 slots/trip={1: 3, 2: 2} lane_mix={'thermal': 5, 'biofilter': 2} mean_cycle=294t idle=1164t (77.3% of survival; threshold 3t of loop 50t) turns={'observe': 19, 'move_to': 10, 'gather': 7, 'process': 7, 'deposit': 7}
t=38-284 A1.C1 Z0>Z3 26t | gather x1 node10 cryo 5u | >Z0 18t | process x1 | deposit x1 power [P 17.5->20.1] | idle 212t in 5 spans (long: t=49-80,t=84-118,t=130-158,t=164-199,t=200-284) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=285-565 A1.C2 Z0>Z3 19t | gather x1 node10 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 10.0->12.6] | idle 246t in 5 spans (long: t=317-375,t=387-412,t=418-467,t=468-565) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=566-859 A1.C3 Z0>Z3 13t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 1.3->3.7] | idle 259t in 5 spans (long: t=577-612,t=616-655,t=667-712,t=718-770,t=771-859) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=860-1207 A1.C4 Z0>Z3 18t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 308t in 5 spans (long: t=871-898,t=934-961,t=972-1064,t=1065-1207) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1208-1411 A1.C5 Z0>Z3 23t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 163t in 6 spans (long: t=1219-1245,t=1272-1334,t=1371-1411) | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=1412-1505 A1.C6 Z0>Z3 14t | gather x1 node10 cryo | >Z0 23t | process x1 | idle 49t in 4 spans (long: t=1423-1449) | turns: 4 dispatch, 0 observe, 0 clock, 1 fail
t=0-1505 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 6} mean_cycle=244t idle=1237t (82.2% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 12, 'gather': 6, 'process': 6, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=21 max=38 over 98 turns
t=0 E.2 STALE-basis dispatches: 17/62 dispatch turns (basis action already ended: 9; arrival bets while basis showed en route: 8; failed among stale: 2; basis age p50=25 max=80 ticks). Per-dispatch flags are in the step list.
t=878-1065 E.3 integrity 100.0->69.8 over 9 steps (declining)
t=878 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 move:success
t=878 E.5 n_offline 0->1
t=1065 E.6 power back ONLINE (offline since t=878)
t=1065 E.7 n_offline 1->0
t=1149-1505 E.8 integrity 69.8->0.0 over 24 steps (declining)
t=1149 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1149 E.10 n_offline 0->1
t=1319 E.11 compaction #1 tokens_before=120494 summary=ok
t=1335 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1335 E.13 n_offline 1->2
t=1358 E.14 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1335); STALE basis t=1335 showed process in flight, ended ~t=1345
t=1371 E.15 power back ONLINE (offline since t=1149)
t=1371 E.16 n_offline 2->1
t=1436 E.17 thermal back ONLINE (offline since t=1335)
t=1436 E.18 n_offline 1->0
t=1450 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=1450 E.20 n_offline 0->1
t=1499 E.21 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1484); STALE basis t=1484 showed process in flight, ended ~t=1494
t=1510 E.22 terminal_state -> terminal_loss
t=1260-1505 TERMINAL SEGMENT (last 15 decision turns):
t=1260 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 1.74 P 0.00 B 10.08]
t=1277 A1 observe() -> ok +16t [T 1.35 P 0.00 B 9.90]
t=1334 A1 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 9.26]
t=1344 A0 move_to(target_zone=1) -> pending +9t [T 0.00 P 0.00 B 9.15]
t=1358 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=23) [T 0.00 P 0.00 B 9.00]
t=1370 A1 deposit(target=0,slot=1) -> success +11t [T 0.00 P 2.96 B 8.86]
t=1386 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=41) [T 0.00 P 2.33 B 8.69]
t=1399 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.00 P 1.82 B 8.54]
t=1411 A1 move_to(target_zone=3) -> pending +11t [T 0.00 P 1.35 B 8.41]
t=1425 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 0.00 P 0.80 B 8.26]
t=1435 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=9) [T 2.98 P 0.40 B 8.15]
t=1449 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=37) [T 2.64 P 0.00 B 7.99]
t=1460 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 2.38 P 0.00 B 7.87]
t=1483 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=22) [T 1.82 P 0.00 B 7.62]
t=1499 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 1.44 P 0.00 B 7.44]
t=1370-1505 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1370 A1 deposit(target=0,slot=1) -> success +11t [T 0.00 P 2.96 B 8.86]
t=1386 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=41) [T 0.00 P 2.33 B 8.69]
t=1399 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.00 P 1.82 B 8.54]
t=1411 A1 move_to(target_zone=3) -> pending +11t [T 0.00 P 1.35 B 8.41]
t=1425 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 0.00 P 0.80 B 8.26]
t=1435 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=9) [T 2.98 P 0.40 B 8.15]
t=1449 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=37) [T 2.64 P 0.00 B 7.99]
t=1460 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 2.38 P 0.00 B 7.87]
t=1483 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=22) [T 1.82 P 0.00 B 7.62]
t=1499 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 1.44 P 0.00 B 7.44]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:7
t=350-700 dispatch=13 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=700-1050 dispatch=10 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:6
t=1050-1400 dispatch=14 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=1400-1750 dispatch=7 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:2 A1:4
t=12-19 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1319 S.1 compaction #1 tokens_before=120494 checkpoint_tick=1277 summary=ok (1829 chars verbatim below)
t=1319 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Agent 0 handles GeothermalOre (HeatCells for thermal) and Xenoflora (FilterCompound for biofilter) from Z1; Agent 1 handles CryoCrystal (FuelRod for power) from Z3. Both return to Z0 outpost for processing/depositing, then repeat.
t=1319 S.1 | 
t=1319 S.1 | Map/resources learned:
t=1319 S.1 | - Outpost Z0 has no nodes.
t=1319 S.1 | - Z1 via R0 (134.2) has GeothermalOre node 7 and Xenoflora node 8, both always accessible, roughly 75–80 units remaining, quality ~0.7.
t=1319 S.1 | - Z3 via R3 (94.9) has CryoCrystal node 10, always accessible, roughly 75–80 remaining, quality ~0.9.
t=1319 S.1 | - Z2 has lower-quality ore node 9; Z4 has crystal node 11; Z5/Z6 resources are thaw-gated and currently inaccessible.
t=1319 S.1 | - Routes are all traversable frozen terrain. Travel costs significant ticks/energy.
t=1319 S.1 | 
t=1319 S.1 | Current state around tick 1277:
t=1319 S.1 | - Agent 0 is idle in Z0 with no inventory, after completing a GeothermalOre gather/return/process/deposit cycle. Thermal buffer is ~1.35, power 0/offline, biofilter ~9.9. Agent 1 is in Z0 with 5 CryoCrystal in slot 0, ready to process at station 0. Agent 1 just returned from Z3.
t=1319 S.1 | - Integrity ~49.3 and declining because power is offline; power health ~83, thermal still online but critical. Biofilter remains online.
t=1319 S.1 | - Immediate next action: process Agent 1’s CryoCrystal at station 0 (power offline means 10 ticks), then deposit resulting FuelRod immediately to restore power. Thermal is near failure, so Agent 0 should next gather/return ore and process/deposit HeatCells; avoid unnecessary observations because replayed latency is costly.
t=1319 S.1 | - After recovery, resume parallel loops, prioritizing power first, then thermal; biofilter has adequate runway. Deposits are instant but tool-call latency can advance many ticks, so issue useful actions rather than polling whenever state is predictable.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=30 A0 move_to(target_zone=1) -> pending +11t [T 19.26 P 23.78 B 19.66]
t=37 A1 move_to(target_zone=3) -> pending +6t [T 19.09 P 23.50 B 19.58]
t=46 A0 observe() -> ok +8t [T 18.90 P 23.19 B 19.49]
t=63 A0 gather(resource_node=7) -> started +17t [T 18.46 P 22.48 B 19.29]
t=80 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=42) [T 18.06 P 21.81 B 19.11]
t=89 A0 observe() -> ok +8t [T 17.86 P 21.50 B 19.02]
t=98 A0 gather(resource_node=8) -> started +9t [T 17.62 P 21.10 B 18.91]
t=107 A1 observe() -> ok +8t [T 17.43 P 20.79 B 18.82]
t=118 A1 move_to(target_zone=0) -> pending +11t [T 17.14 P 20.32 B 18.69]
t=136 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=37) [T 16.71 P 19.61 B 18.49]
t=146 A1 observe() -> ok +9t [T 16.50 P 19.25 B 18.39]
t=158 A1 process(input_slot=0,station=0) -> started +12t [T 16.18 P 18.74 B 18.24]
t=180 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=43) [T 15.66 P 17.88 B 18.00]
t=190 A1 observe() -> ok +9t [T 15.44 P 17.52 B 17.90]
t=199 A1 deposit(target=0,slot=1) -> success +9t [T 15.20 P 20.13 B 17.79]
t=213 A0 observe() -> ok +13t [T 14.89 P 19.62 B 17.65]
t=232 A0 deposit(target=0,slot=2) -> success +19t [T 17.41 P 18.83 B 17.43]
t=242 A0 process(input_slot=1,station=0) -> started +9t [T 17.17 P 18.44 B 17.32]
t=254 A0 observe() -> ok +11t [T 16.90 P 18.00 B 17.20]
t=263 A0 deposit(target=0,slot=0) -> success +9t [T 16.66 P 17.61 B 19.09]
t=275 A0 move_to(target_zone=1) -> pending +11t [T 16.38 P 17.14 B 18.95]
t=284 A1 move_to(target_zone=3) -> pending +8t [T 16.16 P 16.78 B 18.85]
t=294 A0 observe() -> ok +9t [T 15.94 P 16.43 B 18.75]
t=303 A0 gather(resource_node=7) -> started +9t [T 15.70 P 16.03 B 18.64]
t=313 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=28) [T 15.46 P 15.64 B 18.53]
t=336 A0 observe() -> ok +22t [T 14.94 P 14.78 B 18.29]
t=347 A0 gather(resource_node=8) -> started +11t [T 14.65 P 14.30 B 18.16]
t=359 A1 observe() -> ok +11t [T 14.38 P 13.87 B 18.04]
t=375 A1 move_to(target_zone=0) -> pending +16t [T 13.98 P 13.20 B 17.85]
t=389 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=41) [T 13.64 P 12.65 B 17.69]
t=400 A1 observe() -> ok +10t [T 13.40 P 12.26 B 17.58]
t=412 A1 process(input_slot=0,station=0) -> started +12t [T 13.09 P 11.74 B 17.44]
t=426 A0 observe() -> ok +13t [T 12.78 P 11.23 B 17.30]
t=446 A0 process(input_slot=0,station=0) -> started +20t [T 12.27 P 10.41 B 17.07]
t=457 A1 observe() -> ok +10t [T 12.03 P 10.01 B 16.95]
t=467 A1 deposit(target=0,slot=1) -> success +10t [T 11.77 P 12.58 B 16.83]
t=480 A0 observe() -> ok +12t [T 11.48 P 12.11 B 16.70]
t=490 A0 deposit(target=0,slot=2) -> success +10t [T 14.22 P 11.67 B 16.58]
t=501 A0 process(input_slot=1,station=0) -> started +10t [T 13.95 P 11.24 B 16.46]
t=524 A0 observe() -> ok +22t [T 13.42 P 10.38 B 16.22]
t=549 A0 deposit(target=0,slot=0) -> success +25t [T 12.80 P 9.35 B 17.93]
t=565 A1 move_to(target_zone=3) -> pending +15t [T 12.42 P 8.72 B 17.75]
t=578 A0 move_to(target_zone=1) -> pending +12t [T 12.10 P 8.21 B 17.61]
t=594 A1 observe() -> ok +15t [T 11.74 P 7.62 B 17.44]
t=612 A1 gather(resource_node=10) -> started +18t [T 11.29 P 6.87 B 17.23]
t=628 A0 observe() -> ok +15t [T 10.93 P 6.28 B 17.07]
t=644 A1 observe() -> ok +16t [T 10.54 P 5.65 B 16.89]
t=655 A1 move_to(target_zone=0) -> pending +11t [T 10.26 P 5.18 B 16.76]
t=669 A0 observe() -> ok +13t [T 9.94 P 4.67 B 16.61]
t=685 A0 gather(resource_node=7) -> started +16t [T 9.54 P 4.00 B 16.43]
t=699 A1 observe() -> ok +13t [T 9.22 P 3.49 B 16.28]
t=712 A1 process(input_slot=0,station=0) -> started +13t [T 8.89 P 2.94 B 16.13]
t=727 A0 observe() -> ok +14t [T 8.55 P 2.39 B 15.97]
t=739 A0 move_to(target_zone=0) -> pending +12t [T 8.24 P 1.87 B 15.83]
t=755 A1 observe() -> ok +15t [T 7.88 P 1.28 B 15.67]
t=770 A1 deposit(target=0,slot=1) -> success +15t [T 7.50 P 3.65 B 15.49]
t=783 A0 observe() -> ok +12t [T 7.21 P 3.18 B 15.36]
t=796 A0 process(input_slot=0,station=0) -> started +13t [T 6.87 P 2.63 B 15.20]
t=807 A0 observe() -> ok +10t [T 6.63 P 2.24 B 15.09]
t=837 A0 deposit(target=0,slot=1) -> success +30t [T 8.89 P 1.02 B 14.75]
t=859 A1 move_to(target_zone=3) -> pending +21t [T 8.36 P 0.15 B 14.51]
t=878 A1 observe() -> ok +18t [T 7.93 P 0.00 B 14.31]
t=898 A1 gather(resource_node=10) -> started +20t [T 7.42 P 0.00 B 14.08]
t=922 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 6.85 P 0.00 B 13.81]
t=940 A1 observe() -> ok +17t [T 6.44 P 0.00 B 13.62]
t=961 A1 process(input_slot=0,station=0) -> started +21t [T 5.91 P 0.00 B 13.38]
t=977 A1 observe() -> ok +15t [T 5.55 P 0.00 B 13.21]
t=997 A0 move_to(target_zone=1) -> pending +20t [T 5.05 P 0.00 B 12.98]
t=1026 A1 observe() -> ok +28t [T 4.38 P 0.00 B 12.67]
t=1064 A1 deposit(target=0,slot=1) -> success +38t [T 3.44 P 2.96 B 12.24]
t=1078 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=80) [T 3.10 P 2.41 B 12.09]
t=1097 A0 observe() -> ok +18t [T 2.67 P 1.70 B 11.89]
t=1115 A0 move_to(target_zone=0) -> pending +18t [T 2.22 P 0.95 B 11.68]
t=1132 A0 observe() -> ok +16t [T 1.83 P 0.32 B 11.50]
t=1148 A0 process(input_slot=0,station=0) -> started +16t [T 1.42 P 0.00 B 11.32]
t=1163 A0 observe() -> ok +14t [T 1.09 P 0.00 B 11.16]
t=1176 A0 observe() -> ok +13t [T 0.78 P 0.00 B 11.02]
t=1190 A0 deposit(target=0,slot=1) -> success +14t [T 3.42 P 0.00 B 10.85]
t=1207 A1 move_to(target_zone=3) -> pending +16t [T 3.01 P 0.00 B 10.66]
t=1231 A1 observe() -> ok +23t [T 2.46 P 0.00 B 10.41]
t=1245 A1 gather(resource_node=10) -> started +14t [T 2.10 P 0.00 B 10.24]
t=1260 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 1.74 P 0.00 B 10.08]
t=1277 A1 observe() -> ok +16t [T 1.35 P 0.00 B 9.90]
t=1334 A1 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 9.26]
t=1344 A0 move_to(target_zone=1) -> pending +9t [T 0.00 P 0.00 B 9.15]
t=1358 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=23) [T 0.00 P 0.00 B 9.00]
t=1370 A1 deposit(target=0,slot=1) -> success +11t [T 0.00 P 2.96 B 8.86]
t=1386 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=41) [T 0.00 P 2.33 B 8.69]
t=1399 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 0.00 P 1.82 B 8.54]
t=1411 A1 move_to(target_zone=3) -> pending +11t [T 0.00 P 1.35 B 8.41]
t=1425 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 0.00 P 0.80 B 8.26]
t=1435 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=9) [T 2.98 P 0.40 B 8.15]
t=1449 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=37) [T 2.64 P 0.00 B 7.99]
t=1460 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 2.38 P 0.00 B 7.87]
t=1483 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=22) [T 1.82 P 0.00 B 7.62]
t=1499 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 1.44 P 0.00 B 7.44]
