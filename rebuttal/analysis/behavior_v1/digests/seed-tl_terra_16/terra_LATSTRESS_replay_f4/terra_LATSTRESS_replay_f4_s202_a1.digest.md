## H. HEADER
t=0-1440 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=202
t=0-1440 outcome=loss survival=1440/3500 realized_gap=28.12 cv=0.45 turns: decision=55 dispatch=47 dispatch_all=47 observe=5 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1440 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.753 censored=False infra_excluded=False
t=0-1440 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1440 digest_version=1.1 est_tokens=3379 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=347 10% T=11.7/30 P=11.3/30 B=16.2/30 I=100.0
t=686 20% T=12.5/30 P=7.0/30 B=12.4/30 I=100.0
t=1037 30% T=7.1/30 P=0.0/30(OFF) B=8.6/30 I=85.4
t=1368 40% T=0.0/30(OFF) P=0.0/30(OFF) B=6.9/30 I=42.8
t=933 thermal first < 25% of max (6.61/30)
t=1270 thermal first < 10% of max (1.52/30)
t=446 power first < 25% of max (7.45/30)
t=872 power first < 10% of max (2.68/30)
t=1336 biofilter first < 25% of max (7.25/30)
t=1336-1440 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=964-1058 power OFFLINE 94t | at onset: A0 Z0 deposit:success, A1 Z0 move
t=1145-1203 power OFFLINE 58t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=1310-1440 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z1 gather:started
t=964 integrity first < 100 (96.40)
t=1440 integrity floor 0.00
t=1440 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-712 A0.C1 Z0>Z1 39t | gather x4 node7x4 ore 15u | >Z0 20t | process x4 | deposit x3 thermal [T 9.3->12.5] | idle 584t in 13 spans (long: t=69-121,t=125-162,t=166-198,t=202-233,t=237-283,t=299-346,t=352-425,t=431-474,t=475-532,t=538-581,t=582-622,t=628-685,t=686-712) | turns: 13 dispatch, 2 observe, 0 clock, 0 fail
t=713-1440 A0.C2 Z0>Z1 26t | gather x3 node8x3 xeno 10u | >Z0 39t | process x1 | deposit x1 thermal [T 6.6->8.9] deposit x1 biofilter [B 7.7->9.4] | idle 375t in 8 spans (long: t=728-763,t=767-802,t=806-844,t=848-893,t=909-963,t=964-1009,t=1020-1112,t=1113-1144) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=0-1440 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=692t idle=959t (66.6% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 7, 'process': 5, 'deposit': 6}
t=67-783 A1.C1 Z0>Z3 26t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 6.3->7.9] | idle 649t in 14 spans (long: t=78-140,t=144-180,t=184-215,t=219-250,t=254-303,t=315-365,t=371-445,t=451-509,t=510-556,t=562-602,t=603-640,t=662-738,t=739-783) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=784-1269 A1.C2 Z0>Z3 19t | gather x2 node10x2 cryo 5u | >Z0 31t | process x2 | deposit x2 power [P 0.0->3.0] | idle 434t in 9 spans (long: t=795-821,t=825-871,t=875-932,t=944-988,t=999-1036,t=1058-1084,t=1090-1202,t=1203-1269) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=1270-1440 A1.C3 Z0>Z1 40t | gather x1 node7 ore | >Z0 32t | process x1 | idle 115t in 4 spans (long: t=1378-1431) | turns: 4 dispatch, 0 observe, 0 clock, 1 fail
t=0-1440 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'power': 6, 'thermal': 1} mean_cycle=457t idle=1198t (83.2% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 6, 'gather': 7, 'process': 7, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=34 max=66 over 55 turns
t=0 E.2 STALE-basis dispatches: 33/50 dispatch turns (basis action already ended: 25; arrival bets while basis showed en route: 8; failed among stale: 3; basis age p50=48 max=102 ticks). Per-dispatch flags are in the step list.
t=964-1058 E.3 integrity 100.0->82.4 over 5 steps (declining)
t=964 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 move
t=964 E.5 n_offline 0->1
t=1036 E.6 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=989); STALE basis t=989 showed process in flight, ended ~t=999
t=1058 E.7 power back ONLINE (offline since t=964)
t=1058 E.8 n_offline 1->0
t=1112 E.9 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1010); STALE basis t=1010 showed process in flight, ended ~t=1020
t=1145-1203 E.10 integrity 82.4->72.1 over 3 steps (declining)
t=1145 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=1145 E.12 n_offline 0->1
t=1203 E.13 power back ONLINE (offline since t=1145)
t=1203 E.14 n_offline 1->0
t=1310-1440 E.15 integrity 72.1->0.0 over 5 steps (declining)
t=1310 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z1 gather:started
t=1310 E.17 n_offline 0->1
t=1336 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=1336 E.19 n_offline 1->2
t=1431 E.20 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1368); STALE basis t=1368 showed process in flight, ended ~t=1378
t=1441 E.21 terminal_state -> terminal_loss
t=963-1440 TERMINAL SEGMENT (last 15 decision turns):
t=963 A0 deposit(target=0,slot=1) -> success +30t STALE(arrival_bet,age=69) [T 8.86 P 0.00 B 9.36]
t=988 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=55) [T 8.26 P 0.00 B 9.08]
t=1009 A0 process(input_slot=0,station=0) -> started +20t [T 7.76 P 0.00 B 8.85]
t=1036 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=47) [T 7.11 P 0.00 B 8.55]
t=1057 A1 deposit(target=0,slot=2) -> success +20t [T 6.61 P 2.96 B 8.32]
t=1084 A1 process(input_slot=1,station=0) -> started +26t [T 5.96 P 1.90 B 8.02]
t=1112 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=102) [T 5.29 P 0.80 B 7.71]
t=1144 A0 deposit(target=0,slot=1) -> success +31t [T 4.52 P 0.00 B 9.36]
t=1169 A1 observe() -> ok +24t [T 3.94 P 0.00 B 9.09]
t=1202 A1 deposit(target=0,slot=0) -> success +33t [T 3.13 P 2.96 B 8.72]
t=1269 A1 move_to(target_zone=1) -> pending +66t [T 1.52 P 0.32 B 7.98]
t=1309 A1 gather(resource_node=7) -> started +39t STALE(arrival_bet,age=39) [T 0.56 P 0.00 B 7.54]
t=1335 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 0.00 P 0.00 B 7.25]
t=1367 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 6.90]
t=1431 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +63t STALE(ended,age=63) [T 0.00 P 0.00 B 6.19]
t=1057-1440 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1057 A1 deposit(target=0,slot=2) -> success +20t [T 6.61 P 2.96 B 8.32]
t=1084 A1 process(input_slot=1,station=0) -> started +26t [T 5.96 P 1.90 B 8.02]
t=1112 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=102) [T 5.29 P 0.80 B 7.71]
t=1144 A0 deposit(target=0,slot=1) -> success +31t [T 4.52 P 0.00 B 9.36]
t=1202 A1 deposit(target=0,slot=0) -> success +33t [T 3.13 P 2.96 B 8.72]
t=1269 A1 move_to(target_zone=1) -> pending +66t [T 1.52 P 0.32 B 7.98]
t=1309 A1 gather(resource_node=7) -> started +39t STALE(arrival_bet,age=39) [T 0.56 P 0.00 B 7.54]
t=1335 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 0.00 P 0.00 B 7.25]
t=1367 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 6.90]
t=1431 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +63t STALE(ended,age=63) [T 0.00 P 0.00 B 6.19]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=350-700 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:7
t=700-1050 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=1050-1400 dispatch=9 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:1 A1:7
t=1400-1750 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance -
t=24-35 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=35 A1 observe() -> ok +11t [T 19.16 P 23.62 B 19.61]
t=53 A0 move_to(target_zone=1) -> pending +18t [T 18.70 P 22.87 B 19.40]
t=66 A1 move_to(target_zone=3) -> pending +12t [T 18.39 P 22.36 B 19.26]
t=93 A0 observe() -> ok +26t [T 17.77 P 21.34 B 18.97]
t=121 A0 gather(resource_node=7) -> started +28t [T 17.07 P 20.20 B 18.65]
t=140 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=73) [T 16.62 P 19.45 B 18.44]
t=162 A0 gather(resource_node=7) -> started +21t STALE(ended,age=40) [T 16.09 P 18.58 B 18.20]
t=180 A1 gather(resource_node=10) -> started +17t STALE(ended,age=39) [T 15.66 P 17.88 B 18.00]
t=198 A0 gather(resource_node=7) -> started +17t STALE(ended,age=35) [T 15.22 P 17.17 B 17.80]
t=215 A1 gather(resource_node=10) -> started +16t STALE(ended,age=34) [T 14.82 P 16.50 B 17.62]
t=233 A0 gather(resource_node=7) -> started +17t STALE(ended,age=34) [T 14.38 P 15.79 B 17.42]
t=250 A1 gather(resource_node=10) -> started +16t STALE(ended,age=34) [T 13.98 P 15.12 B 17.23]
t=283 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=49) [T 13.18 P 13.82 B 16.86]
t=303 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=52) [T 12.70 P 13.03 B 16.64]
t=325 A0 observe() -> ok +21t [T 12.20 P 12.21 B 16.41]
t=346 A0 process(input_slot=0,station=0) -> started +21t [T 11.67 P 11.34 B 16.17]
t=365 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=61) [T 11.22 P 10.59 B 15.96]
t=425 A0 process(input_slot=1,station=0) -> started +59t STALE(ended,age=78) [T 9.78 P 8.23 B 15.30]
t=445 A1 process(input_slot=1,station=0) -> started +19t STALE(ended,age=79) [T 9.30 P 7.45 B 15.08]
t=474 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=48) [T 11.60 P 6.30 B 14.76]
t=509 A1 deposit(target=0,slot=0) -> success +34t STALE(ended,age=63) [T 10.76 P 7.93 B 14.37]
t=532 A0 process(input_slot=2,station=0) -> started +22t [T 10.21 P 7.02 B 14.12]
t=556 A1 process(input_slot=2,station=0) -> started +23t [T 9.63 P 6.08 B 13.85]
t=581 A0 deposit(target=0,slot=1) -> success +24t STALE(ended,age=48) [T 12.03 P 5.09 B 13.57]
t=602 A1 deposit(target=0,slot=1) -> success +20t STALE(ended,age=45) [T 11.53 P 7.27 B 13.34]
t=622 A0 process(input_slot=3,station=0) -> started +19t [T 11.05 P 6.48 B 13.12]
t=640 A1 process(input_slot=3,station=0) -> started +17t [T 10.62 P 5.77 B 12.92]
t=661 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=20) [T 10.11 P 7.94 B 12.69]
t=685 A0 deposit(target=0,slot=0) -> success +23t STALE(ended,age=62) [T 12.54 P 7.00 B 12.43]
t=712 A0 move_to(target_zone=1) -> pending +26t [T 11.89 P 5.94 B 12.13]
t=738 A1 deposit(target=0,slot=1) -> success +25t [T 11.26 P 7.91 B 11.84]
t=763 A0 gather(resource_node=8) -> started +24t STALE(arrival_bet,age=50) [T 10.66 P 6.93 B 11.57]
t=783 A1 move_to(target_zone=3) -> pending +19t [T 10.18 P 6.14 B 11.34]
t=802 A0 gather(resource_node=8) -> started +18t STALE(ended,age=38) [T 9.73 P 5.39 B 11.14]
t=821 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=37) [T 9.27 P 4.65 B 10.93]
t=844 A0 gather(resource_node=8) -> started +22t STALE(ended,age=41) [T 8.72 P 3.74 B 10.67]
t=871 A1 gather(resource_node=10) -> started +26t STALE(ended,age=49) [T 8.07 P 2.68 B 10.37]
t=893 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=48) [T 7.54 P 1.81 B 10.13]
t=932 A1 move_to(target_zone=0) -> pending +38t STALE(ended,age=60) [T 6.61 P 0.28 B 9.70]
t=963 A0 deposit(target=0,slot=1) -> success +30t STALE(arrival_bet,age=69) [T 8.86 P 0.00 B 9.36]
t=988 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=55) [T 8.26 P 0.00 B 9.08]
t=1009 A0 process(input_slot=0,station=0) -> started +20t [T 7.76 P 0.00 B 8.85]
t=1036 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +26t STALE(ended,age=47) [T 7.11 P 0.00 B 8.55]
t=1057 A1 deposit(target=0,slot=2) -> success +20t [T 6.61 P 2.96 B 8.32]
t=1084 A1 process(input_slot=1,station=0) -> started +26t [T 5.96 P 1.90 B 8.02]
t=1112 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=102) [T 5.29 P 0.80 B 7.71]
t=1144 A0 deposit(target=0,slot=1) -> success +31t [T 4.52 P 0.00 B 9.36]
t=1169 A1 observe() -> ok +24t [T 3.94 P 0.00 B 9.09]
t=1202 A1 deposit(target=0,slot=0) -> success +33t [T 3.13 P 2.96 B 8.72]
t=1269 A1 move_to(target_zone=1) -> pending +66t [T 1.52 P 0.32 B 7.98]
t=1309 A1 gather(resource_node=7) -> started +39t STALE(arrival_bet,age=39) [T 0.56 P 0.00 B 7.54]
t=1335 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 0.00 P 0.00 B 7.25]
t=1367 A1 process(input_slot=0,station=0) -> started +31t STALE(arrival_bet,age=31) [T 0.00 P 0.00 B 6.90]
t=1431 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +63t STALE(ended,age=63) [T 0.00 P 0.00 B 6.19]
