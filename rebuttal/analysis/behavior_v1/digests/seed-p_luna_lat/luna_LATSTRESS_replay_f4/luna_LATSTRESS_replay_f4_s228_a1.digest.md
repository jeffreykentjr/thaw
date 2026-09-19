## H. HEADER
t=0-1270 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s228_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=228
t=0-1270 outcome=loss survival=1270/3500 realized_gap=34.06 cv=0.42 turns: decision=47 dispatch=35 dispatch_all=35 observe=11 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1270 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/7/7/7 cost_usd=0.057 censored=False infra_excluded=False
t=0-1270 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1270 digest_version=1.1 est_tokens=2795 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=343 10% T=11.8/30 P=11.5/30 B=16.2/30 I=100.0
t=681 20% T=9.7/30 P=1.2/30 B=12.5/30 I=100.0
t=1044 30% T=3.9/30 P=0.0/30(OFF) B=10.5/30 I=61.4
t=942 thermal first < 25% of max (6.39/30)
t=1090 thermal first < 10% of max (2.84/30)
t=463 power first < 25% of max (6.78/30)
t=657 power first < 10% of max (2.14/30)
t=1224-1270 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=722-761 power OFFLINE 39t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=862-1270 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z1 gather:started
t=722 integrity first < 100 (98.35)
t=1270 integrity floor 0.00
t=1270 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-792 A0.C1 Z0>Z1 19t | gather x3 node7x3 ore 10u | >Z0 27t | process x3 | deposit x3 thermal [T 9.6->11.7] | idle 675t in 11 spans (long: t=91-159,t=191-315,t=331-377,t=383-462,t=463-508,t=514-632,t=662-721,t=722-792) | turns: 11 dispatch, 4 observe, 0 clock, 0 fail
t=793-1115 A0.C2 Z0>Z1 21t | gather x1 node8 xeno | >Z0 53t | process x1 | deposit x1 biofilter [B 8.7->10.5] | idle 275t in 5 spans (long: t=808-834,t=838-888,t=904-969,t=980-1043,t=1044-1115) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1116-1270 A0.C3 Z0>Z1 29t | gather x1 node7 ore | >Z0 21t | idle 88t in 2 spans (long: t=1131-1170,t=1174-1223) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1270 A0 SUMMARY cycles=3 slots/trip={1: 2, 3: 1} lane_mix={'thermal': 4, 'biofilter': 1} mean_cycle=405t idle=1038t (81.7% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 6, 'gather': 5, 'process': 4, 'deposit': 4}
t=72-813 A1.C1 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 35t | process x2 | deposit x2 power [P 3.8->3.0] | idle 695t in 9 spans (long: t=83-112,t=116-259,t=263-342,t=354-408,t=414-537,t=557-680,t=686-760,t=761-813) | turns: 8 dispatch, 2 observe, 0 clock, 1 fail
t=814-1144 A1.C2 Z0>Z1 21t | gather x1 node8 xeno | >Z0 28t | process x1 | deposit x1 biofilter [B 10.2->12.0] | idle 283t in 5 spans (long: t=829-861,t=865-941,t=957-999,t=1010-1089,t=1090-1144) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1145-1270 A1.C3 Z0>Z1 26t | gather x1 node7 ore | >Z0 24t | idle 80t in 2 spans (long: t=1160-1194,t=1198-1244) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1270 A1 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'power': 2, 'biofilter': 1, 'thermal': 1} mean_cycle=399t idle=1058t (83.3% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=45 max=55 over 47 turns
t=0 E.2 STALE-basis dispatches: 18/36 dispatch turns (basis action already ended: 8; arrival bets while basis showed en route: 10; failed among stale: 1; basis age p50=53 max=128 ticks). Per-dispatch flags are in the step list.
t=537 E.3 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=409); STALE basis t=409 showed process in flight, ended ~t=414
t=722-761 E.4 integrity 100.0->92.6 over 3 steps (declining)
t=722 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=722 E.6 n_offline 0->1
t=761 E.7 power back ONLINE (offline since t=722)
t=761 E.8 n_offline 1->0
t=862-1270 E.9 integrity 92.6->0.0 over 17 steps (declining)
t=862 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z1 gather:started
t=862 E.11 n_offline 0->1
t=1224 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=1224 E.13 n_offline 1->2
t=1278 E.14 terminal_state -> terminal_loss
t=888-1270 TERMINAL SEGMENT (last 15 decision turns):
t=888 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 7.66 P 0.00 B 10.19]
t=941 A1 move_to(target_zone=0) -> pending +52t STALE(ended,age=79) [T 6.39 P 0.00 B 9.60]
t=969 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=80) [T 5.72 P 0.00 B 9.29]
t=999 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=57) [T 5.00 P 0.00 B 8.96]
t=1025 A0 observe() -> ok +25t [T 4.40 P 0.00 B 8.68]
t=1043 A0 deposit(target=0,slot=1) -> success +18t [T 3.94 P 0.00 B 10.47]
t=1066 A1 observe() -> ok +22t [T 3.42 P 0.00 B 10.23]
t=1089 A1 deposit(target=0,slot=1) -> success +23t [T 2.84 P 0.00 B 11.97]
t=1115 A0 move_to(target_zone=1) -> pending +25t [T 2.22 P 0.00 B 11.68]
t=1144 A1 move_to(target_zone=1) -> pending +28t [T 1.52 P 0.00 B 11.36]
t=1170 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=54) [T 0.90 P 0.00 B 11.07]
t=1194 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=49) [T 0.32 P 0.00 B 10.81]
t=1223 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=52) [T 0.00 P 0.00 B 10.49]
t=1244 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=49) [T 0.00 P 0.00 B 10.26]
t=1269 A0 observe() -> ok +24t [T 0.00 P 0.00 B 9.99]
t=969-1270 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=969 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=80) [T 5.72 P 0.00 B 9.29]
t=999 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=57) [T 5.00 P 0.00 B 8.96]
t=1043 A0 deposit(target=0,slot=1) -> success +18t [T 3.94 P 0.00 B 10.47]
t=1089 A1 deposit(target=0,slot=1) -> success +23t [T 2.84 P 0.00 B 11.97]
t=1115 A0 move_to(target_zone=1) -> pending +25t [T 2.22 P 0.00 B 11.68]
t=1144 A1 move_to(target_zone=1) -> pending +28t [T 1.52 P 0.00 B 11.36]
t=1170 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=54) [T 0.90 P 0.00 B 11.07]
t=1194 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=49) [T 0.32 P 0.00 B 10.81]
t=1223 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=52) [T 0.00 P 0.00 B 10.49]
t=1244 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=49) [T 0.00 P 0.00 B 10.26]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=9 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:3
t=700-1050 dispatch=11 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=1050-1400 dispatch=7 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:4
t=24-36 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=36 A1 observe() -> ok +12t [T 19.14 P 23.58 B 19.60]
t=52 A0 move_to(target_zone=1) -> pending +16t [T 18.73 P 22.91 B 19.41]
t=71 A1 move_to(target_zone=3) -> pending +18t [T 18.27 P 22.17 B 19.21]
t=87 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=34) [T 17.89 P 21.54 B 19.03]
t=112 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=40) [T 17.29 P 20.55 B 18.75]
t=138 A0 observe() -> ok +25t [T 16.69 P 19.57 B 18.48]
t=159 A0 gather(resource_node=7) -> started +21t [T 16.16 P 18.70 B 18.23]
t=187 A0 gather(resource_node=7) -> started +27t STALE(ended,age=27) [T 15.49 P 17.60 B 17.92]
t=209 A1 observe() -> ok +21t [T 14.98 P 16.77 B 17.69]
t=259 A1 gather(resource_node=10) -> started +50t [T 13.76 P 14.77 B 17.13]
t=315 A0 move_to(target_zone=0) -> pending +55t STALE(ended,age=127) [T 12.42 P 12.56 B 16.51]
t=342 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=82) [T 11.77 P 11.50 B 16.21]
t=377 A0 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=61) [T 10.93 P 10.12 B 15.83]
t=408 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=65) [T 10.18 P 8.90 B 15.48]
t=434 A0 observe() -> ok +25t [T 9.58 P 7.92 B 15.21]
t=462 A0 deposit(target=0,slot=3) -> success +28t [T 11.89 P 6.78 B 14.89]
t=508 A0 process(input_slot=1,station=0) -> started +45t [T 10.78 P 4.97 B 14.38]
t=537 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +28t STALE(ended,age=128) [T 10.09 P 3.82 B 14.06]
t=556 A1 deposit(target=0,slot=2) -> success +18t [T 9.63 P 6.08 B 13.85]
t=612 A0 observe() -> ok +55t [T 8.31 P 3.91 B 13.24]
t=632 A0 deposit(target=0,slot=0) -> success +20t [T 10.81 P 3.09 B 13.01]
t=656 A0 process(input_slot=2,station=0) -> started +23t [T 10.23 P 2.14 B 12.75]
t=680 A1 process(input_slot=1,station=0) -> started +23t [T 9.66 P 1.20 B 12.48]
t=703 A0 observe() -> ok +22t [T 9.13 P 0.33 B 12.24]
t=721 A0 deposit(target=0,slot=0) -> success +18t [T 11.67 P 0.00 B 12.03]
t=740 A1 observe() -> ok +18t [T 11.24 P 0.00 B 11.83]
t=760 A1 deposit(target=0,slot=0) -> success +20t [T 10.74 P 2.96 B 11.60]
t=792 A0 move_to(target_zone=1) -> pending +31t [T 9.97 P 1.70 B 11.25]
t=813 A1 move_to(target_zone=1) -> pending +20t [T 9.46 P 0.87 B 11.01]
t=834 A0 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=41) [T 8.96 P 0.05 B 10.78]
t=861 A1 gather(resource_node=8) -> started +26t STALE(arrival_bet,age=47) [T 8.31 P 0.00 B 10.48]
t=888 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=53) [T 7.66 P 0.00 B 10.19]
t=941 A1 move_to(target_zone=0) -> pending +52t STALE(ended,age=79) [T 6.39 P 0.00 B 9.60]
t=969 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=80) [T 5.72 P 0.00 B 9.29]
t=999 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=57) [T 5.00 P 0.00 B 8.96]
t=1025 A0 observe() -> ok +25t [T 4.40 P 0.00 B 8.68]
t=1043 A0 deposit(target=0,slot=1) -> success +18t [T 3.94 P 0.00 B 10.47]
t=1066 A1 observe() -> ok +22t [T 3.42 P 0.00 B 10.23]
t=1089 A1 deposit(target=0,slot=1) -> success +23t [T 2.84 P 0.00 B 11.97]
t=1115 A0 move_to(target_zone=1) -> pending +25t [T 2.22 P 0.00 B 11.68]
t=1144 A1 move_to(target_zone=1) -> pending +28t [T 1.52 P 0.00 B 11.36]
t=1170 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=54) [T 0.90 P 0.00 B 11.07]
t=1194 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=49) [T 0.32 P 0.00 B 10.81]
t=1223 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=52) [T 0.00 P 0.00 B 10.49]
t=1244 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=49) [T 0.00 P 0.00 B 10.26]
t=1269 A0 observe() -> ok +24t [T 0.00 P 0.00 B 9.99]
