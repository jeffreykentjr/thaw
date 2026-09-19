## H. HEADER
t=0-1456 unit_id=seed-p_terra_inj16/terra_LATSTRESS_injected/s201_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=201
t=0-1456 outcome=loss survival=1456/3500 realized_gap=28.20 cv=0.39 turns: decision=54 dispatch=48 dispatch_all=48 observe=4 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1456 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.724 censored=False infra_excluded=False
t=0-1456 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1456 digest_version=1.1 est_tokens=3232 compressed=none warnings=0

## M. BUFFER MILESTONES
t=18 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=316 10% T=12.4/30 P=12.6/30 B=16.5/30 I=100.0
t=700 20% T=9.2/30 P=3.4/30 B=12.3/30 I=100.0
t=1041 30% T=7.0/30 P=0.0/30(OFF) B=8.5/30 I=84.8
t=1400 40% T=0.0/30(OFF) P=0.0/30(OFF) B=4.5/30 I=33.5
t=1041 thermal first < 25% of max (7.02/30)
t=1230 thermal first < 10% of max (2.48/30)
t=467 power first < 25% of max (6.62/30)
t=791 power first < 10% of max (2.87/30)
t=1149 biofilter first < 25% of max (7.32/30)
t=1355-1456 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z1 gather:started
t=945-1205 power OFFLINE 260t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1383-1456 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z1 gather
t=945 integrity first < 100 (99.25)
t=1456 integrity floor 0.00
t=1456 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=68-944 A0.C1 Z0>Z1 36t | gather x4 node7x4 ore 15u | >Z0 20t | process x4 | deposit x4 thermal [T 7.6->9.9] | idle 801t in 14 spans (long: t=83-128,t=132-201,t=205-252,t=256-315,t=319-384,t=400-466,t=472-539,t=568-642,t=671-744,t=745-773,t=779-918,t=919-944) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=945-1456 A0.C2 Z0>Z1 30t | gather x4 node8x4 xeno 15u | >Z0 26t | process x1 | deposit x1 biofilter [B 4.5->6.2] | idle 423t in 7 spans (long: t=960-1005,t=1009-1092,t=1096-1148,t=1152-1264,t=1268-1328,t=1344-1382,t=1393-1426) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=0-1456 A0 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'thermal': 4, 'biofilter': 4} mean_cycle=694t idle=1224t (84.1% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 8, 'process': 5, 'deposit': 5}
t=81-844 A1.C1 Z0>Z3 23t | gather x4 node10x4 cryo 15u | >Z0 34t | process x4 | deposit x4 power [P 5.9->4.5] | idle 695t in 15 spans (long: t=92-156,t=160-224,t=228-281,t=285-356,t=360-404,t=416-485,t=491-516,t=517-583,t=624-699,t=724-790,t=796-825) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=845-1311 A1.C2 Z0>Z3 74t | gather x2 node10x2 cryo 5u | >Z0 28t | process x2 | deposit x2 power [P 0.0->3.0] | idle 415t in 9 spans (long: t=856-974,t=978-1040,t=1076-1111,t=1122-1173,t=1174-1204,t=1235-1290) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=1312-1456 A1.C3 Z0>Z1 17t | gather x1 node7 ore | >Z0 27t | process x1 | idle 102t in 3 spans (long: t=1327-1354,t=1358-1399,t=1415-1449) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1456 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 6, 'thermal': 1} mean_cycle=458t idle=1212t (83.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 7, 'process': 7, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=34 max=73 over 54 turns
t=0 E.2 STALE-basis dispatches: 34/50 dispatch turns (basis action already ended: 26; arrival bets while basis showed en route: 8; failed among stale: 2; basis age p50=60 max=144 ticks). Per-dispatch flags are in the step list.
t=599 E.3 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=584); STALE basis t=584 showed process in flight, ended ~t=589
t=945-1205 E.4 integrity 100.0->60.4 over 10 steps (declining)
t=945 E.5 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=945 E.6 n_offline 0->1
t=1173 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1112); STALE basis t=1112 showed process in flight, ended ~t=1122
t=1205 E.8 power back ONLINE (offline since t=945)
t=1205 E.9 n_offline 1->0
t=1291 E.10 integrity 60.4->58.9 over 1 steps (declining)
t=1355-1456 E.11 integrity 58.9->0.0 over 6 steps (declining)
t=1355 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z1 gather:started
t=1355 E.13 n_offline 0->1
t=1383 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z1 gather
t=1383 E.15 n_offline 1->2
t=1460 E.16 terminal_state -> terminal_loss
t=1092-1456 TERMINAL SEGMENT (last 15 decision turns):
t=1092 A0 gather(resource_node=8) -> started +27t STALE(ended,age=86) [T 5.77 P 0.00 B 7.93]
t=1111 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=46) [T 5.31 P 0.00 B 7.72]
t=1148 A0 gather(resource_node=8) -> started +36t STALE(ended,age=55) [T 4.42 P 0.00 B 7.32]
t=1173 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=61) [T 3.82 P 0.00 B 7.04]
t=1204 A1 deposit(target=0,slot=2) -> success +30t [T 3.08 P 2.96 B 6.70]
t=1229 A1 process(input_slot=1,station=0) -> started +24t [T 2.48 P 1.98 B 6.42]
t=1264 A0 gather(resource_node=8) -> started +34t STALE(ended,age=115) [T 1.64 P 0.60 B 6.03]
t=1290 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=60) [T 1.02 P 2.96 B 5.75]
t=1311 A1 move_to(target_zone=1) -> pending +20t [T 0.51 P 2.13 B 5.52]
t=1328 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=63) [T 0.10 P 1.46 B 5.33]
t=1354 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=42) [T 0.00 P 0.44 B 5.04]
t=1382 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=53) [T 0.00 P 0.00 B 4.73]
t=1399 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=44) [T 0.00 P 0.00 B 4.54]
t=1426 A0 deposit(target=0,slot=0) -> success +26t STALE(ended,age=43) [T 0.00 P 0.00 B 6.25]
t=1449 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 5.99]
t=1229-1456 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1229 A1 process(input_slot=1,station=0) -> started +24t [T 2.48 P 1.98 B 6.42]
t=1264 A0 gather(resource_node=8) -> started +34t STALE(ended,age=115) [T 1.64 P 0.60 B 6.03]
t=1290 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=60) [T 1.02 P 2.96 B 5.75]
t=1311 A1 move_to(target_zone=1) -> pending +20t [T 0.51 P 2.13 B 5.52]
t=1328 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=63) [T 0.10 P 1.46 B 5.33]
t=1354 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=42) [T 0.00 P 0.44 B 5.04]
t=1382 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=53) [T 0.00 P 0.00 B 4.73]
t=1399 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=44) [T 0.00 P 0.00 B 4.54]
t=1426 A0 deposit(target=0,slot=0) -> success +26t STALE(ended,age=43) [T 0.00 P 0.00 B 6.25]
t=1449 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 5.99]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=14 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:7
t=700-1050 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:6
t=1050-1400 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:8
t=1400-1750 dispatch=2 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:1
t=18-41 longest consecutive observe run: 2 turns, 23 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=18 A0 observe() -> ok +17t [T 19.57 P 24.29 B 19.80]
t=41 A1 observe() -> ok +23t [T 19.02 P 23.39 B 19.55]
t=67 A0 move_to(target_zone=1) -> pending +26t [T 18.37 P 22.32 B 19.25]
t=80 A1 move_to(target_zone=3) -> pending +12t [T 18.06 P 21.81 B 19.11]
t=104 A0 observe() -> ok +23t [T 17.50 P 20.91 B 18.85]
t=128 A0 gather(resource_node=7) -> started +24t [T 16.90 P 19.92 B 18.58]
t=156 A1 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=75) [T 16.23 P 18.82 B 18.27]
t=201 A0 gather(resource_node=7) -> started +44t STALE(ended,age=72) [T 15.15 P 17.05 B 17.77]
t=224 A1 gather(resource_node=10) -> started +22t STALE(ended,age=67) [T 14.60 P 16.14 B 17.52]
t=252 A0 gather(resource_node=7) -> started +27t STALE(ended,age=50) [T 13.93 P 15.04 B 17.21]
t=281 A1 gather(resource_node=10) -> started +28t STALE(ended,age=56) [T 13.23 P 13.90 B 16.89]
t=315 A0 gather(resource_node=7) -> started +33t STALE(ended,age=62) [T 12.42 P 12.56 B 16.51]
t=356 A1 gather(resource_node=10) -> started +40t STALE(ended,age=74) [T 11.43 P 10.95 B 16.06]
t=384 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=68) [T 10.76 P 9.85 B 15.75]
t=404 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=47) [T 10.28 P 9.06 B 15.53]
t=439 A0 observe() -> ok +34t [T 9.46 P 7.72 B 15.15]
t=466 A0 process(input_slot=0,station=0) -> started +27t [T 8.79 P 6.62 B 14.84]
t=485 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=80) [T 8.34 P 5.87 B 14.63]
t=516 A1 deposit(target=0,slot=0) -> success +30t STALE(ended,age=30) [T 7.59 P 7.65 B 14.29]
t=539 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=72) [T 10.04 P 6.75 B 14.04]
t=562 A0 process(input_slot=1,station=0) -> started +22t [T 9.49 P 5.84 B 13.78]
t=583 A1 process(input_slot=1,station=0) -> started +20t [T 8.98 P 5.01 B 13.55]
t=599 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 8.60 P 4.38 B 13.38]
t=623 A1 deposit(target=0,slot=0) -> success +23t [T 8.02 P 6.44 B 13.11]
t=642 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=79) [T 10.57 P 5.69 B 12.90]
t=665 A0 process(input_slot=2,station=0) -> started +22t [T 10.02 P 4.79 B 12.65]
t=699 A1 process(input_slot=2,station=0) -> started +33t [T 9.20 P 3.45 B 12.27]
t=723 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=23) [T 8.62 P 5.50 B 12.01]
t=744 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=78) [T 11.12 P 4.68 B 11.78]
t=773 A0 process(input_slot=3,station=0) -> started +28t [T 10.42 P 3.54 B 11.46]
t=790 A1 process(input_slot=3,station=0) -> started +16t [T 10.02 P 2.87 B 11.27]
t=825 A1 deposit(target=0,slot=0) -> success +34t STALE(ended,age=34) [T 9.18 P 4.49 B 10.88]
t=844 A1 move_to(target_zone=3) -> pending +18t [T 8.72 P 3.74 B 10.67]
t=918 A0 deposit(target=0,slot=0) -> success +73t STALE(ended,age=144) [T 9.94 P 0.83 B 9.85]
t=944 A0 move_to(target_zone=1) -> pending +25t [T 9.32 P 0.00 B 9.57]
t=974 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=129) [T 8.60 P 0.00 B 9.24]
t=1005 A0 gather(resource_node=8) -> started +30t STALE(arrival_bet,age=60) [T 7.86 P 0.00 B 8.89]
t=1040 A1 gather(resource_node=10) -> started +34t STALE(ended,age=65) [T 7.02 P 0.00 B 8.51]
t=1064 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 6.44 P 0.00 B 8.24]
t=1092 A0 gather(resource_node=8) -> started +27t STALE(ended,age=86) [T 5.77 P 0.00 B 7.93]
t=1111 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=46) [T 5.31 P 0.00 B 7.72]
t=1148 A0 gather(resource_node=8) -> started +36t STALE(ended,age=55) [T 4.42 P 0.00 B 7.32]
t=1173 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +24t STALE(ended,age=61) [T 3.82 P 0.00 B 7.04]
t=1204 A1 deposit(target=0,slot=2) -> success +30t [T 3.08 P 2.96 B 6.70]
t=1229 A1 process(input_slot=1,station=0) -> started +24t [T 2.48 P 1.98 B 6.42]
t=1264 A0 gather(resource_node=8) -> started +34t STALE(ended,age=115) [T 1.64 P 0.60 B 6.03]
t=1290 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=60) [T 1.02 P 2.96 B 5.75]
t=1311 A1 move_to(target_zone=1) -> pending +20t [T 0.51 P 2.13 B 5.52]
t=1328 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=63) [T 0.10 P 1.46 B 5.33]
t=1354 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=42) [T 0.00 P 0.44 B 5.04]
t=1382 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=53) [T 0.00 P 0.00 B 4.73]
t=1399 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=44) [T 0.00 P 0.00 B 4.54]
t=1426 A0 deposit(target=0,slot=0) -> success +26t STALE(ended,age=43) [T 0.00 P 0.00 B 6.25]
t=1449 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=49) [T 0.00 P 0.00 B 5.99]
