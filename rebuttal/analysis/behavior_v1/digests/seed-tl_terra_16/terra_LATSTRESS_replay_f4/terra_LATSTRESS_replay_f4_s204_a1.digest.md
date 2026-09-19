## H. HEADER
t=0-1300 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s204_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=204
t=0-1300 outcome=loss survival=1300/3500 realized_gap=28.95 cv=0.37 turns: decision=45 dispatch=39 dispatch_all=39 observe=2 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1300 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.542 censored=False infra_excluded=False
t=0-1300 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1300 digest_version=1.1 est_tokens=3348 compressed=none warnings=0

## M. BUFFER MILESTONES
t=34 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=338 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=684 20% T=9.6/30 P=4.1/30 B=12.4/30 I=100.0
t=1046 30% T=0.9/30 P=0.0/30(OFF) B=10.5/30 I=72.5
t=788 thermal first < 25% of max (7.09/30)
t=978 thermal first < 10% of max (2.53/30)
t=543 power first < 25% of max (6.63/30)
t=724 power first < 10% of max (2.50/30)
t=1105-1203 thermal OFFLINE 98t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=788-885 power OFFLINE 97t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=978-1177 power OFFLINE 199t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1258-1300 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=788 integrity first < 100 (99.85)
t=1300 integrity floor 0.00
t=1300 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=71-683 A0.C1 Z0>Z1 20t | gather x2 GeothermalOrex2 ore 5u | >Z0 22t | process x2 (1 stalls) | deposit x2 thermal [T 10.8->11.8] | idle 556t in 11 spans (long: t=86-121,t=125-183,t=187-261,t=277-313,t=343-384,t=385-432,t=433-516,t=522-567,t=590-683) | turns: 8 dispatch, 0 observe, 0 clock, 3 fail
t=684-977 A0.C2 Z0>Z1 19t | gather x1 XenofloraSample xeno | >Z0 19t | process x1 | deposit x1 biofilter [B 10.2->12.0] | idle 246t in 5 spans (long: t=727-787,t=803-831,t=842-907,t=908-977) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=978-1231 A0.C3 Z0>Z1 22t | gather x1 GeothermalOre ore | >Z0 24t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 206t in 5 spans (long: t=993-1021,t=1025-1104,t=1120-1150,t=1161-1202,t=1203-1231) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1232-1300 A0.C4 Z0>Z1 26t | gather x1 GeothermalOre ore | idle 39t in 1 spans (long: t=1247-1286) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1300 A0 SUMMARY cycles=4 slots/trip={1: 3, 2: 1} lane_mix={'thermal': 4, 'biofilter': 1} mean_cycle=306t idle=1047t (80.5% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 7, 'gather': 5, 'process': 5, 'deposit': 6}
t=91-702 A1.C1 Z0>Z3 31t | gather x2 CryoCrystalx2 cryo 5u | >Z0 30t | process x2 | deposit x2 power [P 8.0->5.6] | idle 566t in 8 spans (long: t=102-147,t=151-216,t=220-283,t=295-363,t=369-493,t=494-542,t=548-644,t=645-702) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=703-954 A1.C2 Z0>Z3 21t | gather x1 CryoCrystal cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 211t in 6 spans (long: t=714-748,t=780-806,t=817-864,t=885-954) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=955-1257 A1.C3 Z0>Z3 23t | gather x1 CryoCrystal cryo | >Z0 59t | process x1 | deposit x1 power [P 0.0->3.0] | idle 263t in 5 spans (long: t=966-999,t=1003-1045,t=1057-1128,t=1139-1176,t=1177-1257) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1258-1300 A1.C4 Z0>Z3 29t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1300 A1 SUMMARY cycles=4 slots/trip={0: 1, 1: 2, 2: 1} lane_mix={'power': 4} mean_cycle=302t idle=1040t (80.0% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 7, 'gather': 4, 'process': 4, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=46 max=60 over 45 turns
t=0 E.2 STALE-basis dispatches: 29/43 dispatch turns (basis action already ended: 16; arrival bets while basis showed en route: 13; failed among stale: 4; basis age p50=51 max=129 ticks). Per-dispatch flags are in the step list.
t=313 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=262); STALE basis t=262 showed move in flight, ended ~t=277
t=384 E.4 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=338); STALE basis t=338 showed process in flight, ended ~t=343
t=567 E.5 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=517); STALE basis t=517 showed process in flight, ended ~t=522
t=788-885 E.6 integrity 100.0->85.4 over 5 steps (declining)
t=788 E.7 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=788 E.8 n_offline 0->1
t=864 E.9 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=807); STALE basis t=807 showed process in flight, ended ~t=817
t=885 E.10 power back ONLINE (offline since t=788)
t=885 E.11 n_offline 1->0
t=978-1203 E.12 integrity 85.4->7.2 over 9 steps (declining)
t=978 E.13 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=978 E.14 n_offline 0->1
t=1105 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1105 E.16 n_offline 1->2
t=1177 E.17 power back ONLINE (offline since t=978)
t=1177 E.18 n_offline 2->1
t=1203 E.19 thermal back ONLINE (offline since t=1105)
t=1203 E.20 n_offline 1->0
t=1258-1300 E.21 integrity 7.2->0.0 over 3 steps (declining)
t=1258 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1258 E.23 n_offline 0->1
t=1306 E.24 terminal_state -> terminal_loss
t=884-1300 TERMINAL SEGMENT (last 15 decision turns):
t=884 A1 deposit(target=0,slot=1) -> success +19t [T 4.76 P 2.96 B 10.23]
t=907 A0 deposit(target=0,slot=1) -> success +22t STALE(ended,age=75) [T 4.21 P 2.06 B 11.98]
t=954 A1 move_to(target_zone=3) -> pending +46t [T 3.08 P 0.21 B 11.46]
t=977 A0 move_to(target_zone=1) -> pending +22t [T 2.53 P 0.00 B 11.20]
t=999 A1 gather(resource_type=CryoCrystal) -> started +21t STALE(arrival_bet,age=44) [T 2.00 P 0.00 B 10.96]
t=1021 A0 gather(resource_type=GeothermalOre) -> started +21t STALE(arrival_bet,age=43) [T 1.47 P 0.00 B 10.72]
t=1045 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=45) [T 0.90 P 0.00 B 10.45]
t=1104 A0 move_to(target_zone=0) -> pending +58t STALE(ended,age=82) [T 0.00 P 0.00 B 9.80]
t=1128 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=82) [T 0.00 P 0.00 B 9.54]
t=1150 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=45) [T 0.00 P 0.00 B 9.29]
t=1176 A1 deposit(target=0,slot=1) -> success +25t STALE(ended,age=47) [T 0.00 P 2.96 B 9.01]
t=1202 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=51) [T 2.98 P 1.94 B 8.72]
t=1231 A0 move_to(target_zone=1) -> pending +28t [T 2.28 P 0.80 B 8.40]
t=1257 A1 move_to(target_zone=3) -> pending +25t [T 1.66 P 0.00 B 8.11]
t=1286 A0 gather(resource_type=GeothermalOre) -> started +28t STALE(arrival_bet,age=54) [T 0.96 P 0.00 B 7.79]
t=1021-1300 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1021 A0 gather(resource_type=GeothermalOre) -> started +21t STALE(arrival_bet,age=43) [T 1.47 P 0.00 B 10.72]
t=1045 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=45) [T 0.90 P 0.00 B 10.45]
t=1104 A0 move_to(target_zone=0) -> pending +58t STALE(ended,age=82) [T 0.00 P 0.00 B 9.80]
t=1128 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=82) [T 0.00 P 0.00 B 9.54]
t=1150 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=45) [T 0.00 P 0.00 B 9.29]
t=1176 A1 deposit(target=0,slot=1) -> success +25t STALE(ended,age=47) [T 0.00 P 2.96 B 9.01]
t=1202 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=51) [T 2.98 P 1.94 B 8.72]
t=1231 A0 move_to(target_zone=1) -> pending +28t [T 2.28 P 0.80 B 8.40]
t=1257 A1 move_to(target_zone=3) -> pending +25t [T 1.66 P 0.00 B 8.11]
t=1286 A0 gather(resource_type=GeothermalOre) -> started +28t STALE(arrival_bet,age=54) [T 0.96 P 0.00 B 7.79]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=350-700 dispatch=10 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:8
t=1050-1400 dispatch=8 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=34-49 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=34 A0 observe() -> ok +33t [T 19.18 P 23.66 B 19.62]
t=49 A1 observe() -> ok +15t [T 18.82 P 23.07 B 19.46]
t=70 A0 move_to(target_zone=1) -> pending +21t [T 18.30 P 22.21 B 19.22]
t=90 A1 move_to(target_zone=3) -> pending +19t [T 17.82 P 21.42 B 19.00]
t=121 A0 gather(resource_type=GeothermalOre) -> started +30t STALE(arrival_bet,age=50) [T 17.07 P 20.20 B 18.65]
t=147 A1 gather(resource_type=CryoCrystal) -> started +25t STALE(arrival_bet,age=56) [T 16.45 P 19.17 B 18.37]
t=183 A0 gather(resource_type=GeothermalOre) -> started +35t STALE(ended,age=61) [T 15.58 P 17.76 B 17.97]
t=216 A1 gather(resource_type=CryoCrystal) -> started +32t STALE(ended,age=68) [T 14.79 P 16.46 B 17.60]
t=261 A0 move_to(target_zone=0) -> pending +44t STALE(ended,age=77) [T 13.71 P 14.69 B 17.11]
t=283 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=66) [T 13.18 P 13.82 B 16.86]
t=313 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +29t STALE(arrival_bet,age=51) [T 12.46 P 12.64 B 16.53]
t=337 A0 process(input_slot=0,station=0) -> started +23t [T 11.89 P 11.70 B 16.27]
t=363 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=79) [T 11.26 P 10.67 B 15.98]
t=384 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=46) [T 10.76 P 9.85 B 15.75]
t=432 A0 deposit(target=0,slot=2) -> success +47t [T 12.61 P 7.96 B 15.22]
t=493 A1 deposit(target=0,slot=2) -> success +60t STALE(ended,age=129) [T 11.14 P 8.56 B 14.55]
t=516 A0 process(input_slot=1,station=0) -> started +22t [T 10.59 P 7.65 B 14.29]
t=542 A1 process(input_slot=1,station=0) -> started +25t [T 9.97 P 6.63 B 14.01]
t=567 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +24t STALE(ended,age=50) [T 9.37 P 5.64 B 13.73]
t=589 A0 deposit(target=0,slot=0) -> success +21t [T 11.84 P 4.78 B 13.49]
t=644 A1 deposit(target=0,slot=0) -> success +54t STALE(ended,age=101) [T 10.52 P 5.61 B 12.88]
t=683 A0 move_to(target_zone=1) -> pending +38t [T 9.58 P 4.08 B 12.45]
t=702 A1 move_to(target_zone=3) -> pending +18t [T 9.13 P 3.33 B 12.24]
t=723 A0 gather(resource_type=XenofloraSample) -> started +20t STALE(arrival_bet,age=39) [T 8.62 P 2.50 B 12.01]
t=748 A1 gather(resource_type=CryoCrystal) -> started +24t STALE(arrival_bet,age=45) [T 8.02 P 1.52 B 11.73]
t=768 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 7.54 P 0.73 B 11.51]
t=787 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=63) [T 7.09 P 0.00 B 11.30]
t=806 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=37) [T 6.63 P 0.00 B 11.09]
t=831 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=43) [T 6.03 P 0.00 B 10.81]
t=864 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +32t STALE(ended,age=57) [T 5.24 P 0.00 B 10.45]
t=884 A1 deposit(target=0,slot=1) -> success +19t [T 4.76 P 2.96 B 10.23]
t=907 A0 deposit(target=0,slot=1) -> success +22t STALE(ended,age=75) [T 4.21 P 2.06 B 11.98]
t=954 A1 move_to(target_zone=3) -> pending +46t [T 3.08 P 0.21 B 11.46]
t=977 A0 move_to(target_zone=1) -> pending +22t [T 2.53 P 0.00 B 11.20]
t=999 A1 gather(resource_type=CryoCrystal) -> started +21t STALE(arrival_bet,age=44) [T 2.00 P 0.00 B 10.96]
t=1021 A0 gather(resource_type=GeothermalOre) -> started +21t STALE(arrival_bet,age=43) [T 1.47 P 0.00 B 10.72]
t=1045 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=45) [T 0.90 P 0.00 B 10.45]
t=1104 A0 move_to(target_zone=0) -> pending +58t STALE(ended,age=82) [T 0.00 P 0.00 B 9.80]
t=1128 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=82) [T 0.00 P 0.00 B 9.54]
t=1150 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=45) [T 0.00 P 0.00 B 9.29]
t=1176 A1 deposit(target=0,slot=1) -> success +25t STALE(ended,age=47) [T 0.00 P 2.96 B 9.01]
t=1202 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=51) [T 2.98 P 1.94 B 8.72]
t=1231 A0 move_to(target_zone=1) -> pending +28t [T 2.28 P 0.80 B 8.40]
t=1257 A1 move_to(target_zone=3) -> pending +25t [T 1.66 P 0.00 B 8.11]
t=1286 A0 gather(resource_type=GeothermalOre) -> started +28t STALE(arrival_bet,age=54) [T 0.96 P 0.00 B 7.79]
