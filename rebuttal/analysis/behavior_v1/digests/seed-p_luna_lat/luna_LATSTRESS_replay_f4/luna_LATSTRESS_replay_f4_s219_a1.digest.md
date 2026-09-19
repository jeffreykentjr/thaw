## H. HEADER
t=0-1216 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s219_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=219
t=0-1216 outcome=loss survival=1216/3500 realized_gap=30.58 cv=0.42 turns: decision=52 dispatch=35 dispatch_all=35 observe=13 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1216 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.067 censored=False infra_excluded=False
t=0-1216 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1216 digest_version=1.1 est_tokens=3093 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=348 10% T=11.6/30 P=11.3/30 B=16.2/30 I=100.0
t=689 20% T=9.5/30 P=0.9/30 B=12.4/30 I=100.0
t=1026 30% T=1.4/30 P=0.0/30(OFF) B=10.7/30 I=64.1
t=653 thermal first < 25% of max (7.33/30)
t=981 thermal first < 10% of max (2.46/30)
t=542 power first < 25% of max (6.67/30)
t=653 power first < 10% of max (2.30/30)
t=1102-1216 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=810-1051 power OFFLINE 241t | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=1141-1216 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=810 integrity first < 100 (96.55)
t=1216 integrity floor 0.00
t=1216 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-459 A0.C1 Z0>Z1 29t | gather x2 node7x2 ore 5u | >Z0 22t | process x1 | deposit x1 thermal [T 11.6->14.1] | idle 359t in 7 spans (long: t=68-96,t=100-176,t=180-227,t=243-298,t=304-347,t=370-459) | turns: 6 dispatch, 3 observe, 0 clock, 1 fail
t=460-1076 A0.C2 Z0>Z1 29t | gather x1 node8 xeno 5u | >Z0 17t | process x2 | deposit x1 thermal [T 6.9->9.5] deposit x1 biofilter [B 11.8->13.5] | idle 566t in 8 spans (long: t=475-509,t=513-581,t=597-634,t=640-688,t=689-726,t=746-771,t=772-1076) | turns: 7 dispatch, 2 observe, 0 clock, 1 fail
t=1077-1216 A0.C3 Z0>Z1 25t | gather x1 node7 ore | >Z0 25t | idle 93t in 2 spans (long: t=1092-1140,t=1144-1189) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1216 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=387t idle=1018t (83.7% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 5}
t=65-488 A1.C1 Z0>Z3 17t | gather x1 node10 cryo 5u | >Z0 22t | process x1 | deposit x1 power [P 9.3->11.5] | idle 388t in 6 spans (long: t=76-115,t=119-249,t=261-324,t=330-397,t=420-488) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=489-809 A1.C2 Z0>Z3 21t | gather x1 node10 cryo | >Z0 16t | process x1 | deposit x1 power [P 0.9->3.2] | idle 286t in 5 spans (long: t=500-541,t=545-598,t=610-652,t=658-706,t=707-809) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=810-1101 A1.C3 Z0>Z3 23t | gather x1 node10 cryo | >Z0 19t | process x2 | deposit x1 power [P 0.0->3.0] | idle 240t in 7 spans (long: t=821-851,t=882-907,t=927-980,t=991-1050,t=1051-1101) | turns: 6 dispatch, 4 observe, 0 clock, 1 fail
t=1102-1216 A1.C4 Z0>Z1 20t | gather x1 node8 xeno | >Z0 ?t | idle 93t in 2 spans (long: t=1117-1166,t=1170-1214) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1216 A1 SUMMARY cycles=4 slots/trip={1: 4} lane_mix={'power': 3, 'biofilter': 1} mean_cycle=287t idle=1007t (82.8% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 8, 'gather': 4, 'process': 4, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=32 max=45 over 52 turns
t=0 E.2 STALE-basis dispatches: 17/39 dispatch turns (basis action already ended: 11; arrival bets while basis showed en route: 6; failed among stale: 4; basis age p50=50 max=74 ticks). Per-dispatch flags are in the step list.
t=347 E.3 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=299); STALE basis t=299 showed process in flight, ended ~t=304
t=397 E.4 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=325); STALE basis t=325 showed process in flight, ended ~t=330
t=745 E.5 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=727); STALE basis t=727 showed process in flight, ended ~t=732
t=810-1051 E.6 integrity 100.0->60.5 over 11 steps (declining)
t=810 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=810 E.8 n_offline 0->1
t=926 E.9 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=908); STALE basis t=908 showed process in flight, ended ~t=918
t=1051 E.10 power back ONLINE (offline since t=810)
t=1051 E.11 n_offline 1->0
t=1102-1216 E.12 integrity 60.5->0.0 over 7 steps (declining)
t=1102 E.13 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=1102 E.14 n_offline 0->1
t=1141 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1141 E.16 n_offline 1->2
t=1225 E.17 terminal_state -> terminal_loss
t=870-1216 TERMINAL SEGMENT (last 15 decision turns):
t=870 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 5.10 P 0.00 B 12.38]
t=890 A1 observe() -> ok +19t [T 4.64 P 0.00 B 12.17]
t=907 A1 process(input_slot=0,station=0) -> started +17t [T 4.21 P 0.00 B 11.98]
t=926 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 3.75 P 0.00 B 11.77]
t=948 A1 observe() -> ok +21t [T 3.25 P 0.00 B 11.53]
t=980 A1 process(input_slot=0,station=0) -> started +32t [T 2.46 P 0.00 B 11.17]
t=1026 A1 observe() -> ok +45t [T 1.38 P 0.00 B 10.67]
t=1050 A1 deposit(target=0,slot=1) -> success +24t [T 0.78 P 2.96 B 10.40]
t=1076 A0 move_to(target_zone=1) -> pending +25t [T 0.15 P 1.94 B 10.11]
t=1101 A1 move_to(target_zone=1) -> pending +24t [T 0.00 P 0.95 B 9.83]
t=1122 A0 observe() -> ok +20t [T 0.00 P 0.17 B 9.61]
t=1140 A0 gather(resource_node=7) -> started +18t [T 0.00 P 0.00 B 9.40]
t=1166 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.12]
t=1189 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 0.00 P 0.00 B 8.86]
t=1214 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=47) [T 0.00 P 0.00 B 8.59]
t=907-1216 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=907 A1 process(input_slot=0,station=0) -> started +17t [T 4.21 P 0.00 B 11.98]
t=926 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 3.75 P 0.00 B 11.77]
t=980 A1 process(input_slot=0,station=0) -> started +32t [T 2.46 P 0.00 B 11.17]
t=1050 A1 deposit(target=0,slot=1) -> success +24t [T 0.78 P 2.96 B 10.40]
t=1076 A0 move_to(target_zone=1) -> pending +25t [T 0.15 P 1.94 B 10.11]
t=1101 A1 move_to(target_zone=1) -> pending +24t [T 0.00 P 0.95 B 9.83]
t=1140 A0 gather(resource_node=7) -> started +18t [T 0.00 P 0.00 B 9.40]
t=1166 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.12]
t=1189 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 0.00 P 0.00 B 8.86]
t=1214 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=47) [T 0.00 P 0.00 B 8.59]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=350-700 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:2 A1:6
t=1050-1400 dispatch=7 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:4
t=25-36 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=36 A1 observe() -> ok +11t [T 19.14 P 23.58 B 19.60]
t=52 A0 move_to(target_zone=1) -> pending +16t [T 18.73 P 22.91 B 19.41]
t=64 A1 move_to(target_zone=3) -> pending +11t [T 18.44 P 22.44 B 19.28]
t=82 A0 observe() -> ok +17t [T 18.03 P 21.77 B 19.09]
t=96 A0 gather(resource_node=7) -> started +14t [T 17.67 P 21.18 B 18.93]
t=115 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=50) [T 17.22 P 20.43 B 18.72]
t=149 A0 observe() -> ok +33t [T 16.42 P 19.14 B 18.36]
t=176 A0 gather(resource_node=7) -> started +27t [T 15.75 P 18.03 B 18.05]
t=199 A1 observe() -> ok +22t [T 15.22 P 17.17 B 17.80]
t=227 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=50) [T 14.53 P 16.03 B 17.48]
t=249 A1 move_to(target_zone=0) -> pending +21t [T 14.00 P 15.16 B 17.24]
t=272 A0 observe() -> ok +22t [T 13.47 P 14.29 B 17.00]
t=298 A0 process(input_slot=0,station=0) -> started +26t [T 12.82 P 13.23 B 16.70]
t=324 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=74) [T 12.20 P 12.21 B 16.41]
t=347 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +22t STALE(ended,age=48) [T 11.65 P 11.30 B 16.16]
t=369 A0 deposit(target=0,slot=2) -> success +21t [T 14.12 P 10.44 B 15.92]
t=397 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=72) [T 13.45 P 9.33 B 15.61]
t=419 A1 deposit(target=0,slot=1) -> success +21t [T 12.92 P 11.47 B 15.36]
t=459 A0 move_to(target_zone=1) -> pending +39t [T 11.96 P 9.89 B 14.92]
t=488 A1 move_to(target_zone=3) -> pending +28t [T 11.26 P 8.75 B 14.60]
t=509 A0 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=49) [T 10.76 P 7.93 B 14.37]
t=541 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=52) [T 9.99 P 6.67 B 14.02]
t=581 A0 move_to(target_zone=0) -> pending +39t STALE(ended,age=71) [T 9.03 P 5.09 B 13.57]
t=598 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=56) [T 8.62 P 4.42 B 13.39]
t=615 A0 observe() -> ok +16t [T 8.24 P 3.79 B 13.21]
t=634 A0 process(input_slot=1,station=0) -> started +19t [T 7.76 P 3.01 B 12.99]
t=652 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=53) [T 7.33 P 2.30 B 12.79]
t=671 A0 observe() -> ok +18t [T 6.90 P 1.59 B 12.59]
t=688 A0 deposit(target=0,slot=2) -> success +17t [T 9.46 P 0.88 B 12.39]
t=706 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=53) [T 9.03 P 3.17 B 12.19]
t=726 A0 process(input_slot=0,station=0) -> started +19t [T 8.55 P 2.39 B 11.97]
t=745 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 8.10 P 1.64 B 11.76]
t=771 A0 deposit(target=0,slot=1) -> success +25t [T 7.47 P 0.61 B 13.48]
t=809 A1 move_to(target_zone=3) -> pending +37t [T 6.56 P 0.00 B 13.06]
t=833 A1 observe() -> ok +23t [T 6.01 P 0.00 B 12.80]
t=851 A1 gather(resource_node=10) -> started +18t [T 5.55 P 0.00 B 12.59]
t=870 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 5.10 P 0.00 B 12.38]
t=890 A1 observe() -> ok +19t [T 4.64 P 0.00 B 12.17]
t=907 A1 process(input_slot=0,station=0) -> started +17t [T 4.21 P 0.00 B 11.98]
t=926 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 3.75 P 0.00 B 11.77]
t=948 A1 observe() -> ok +21t [T 3.25 P 0.00 B 11.53]
t=980 A1 process(input_slot=0,station=0) -> started +32t [T 2.46 P 0.00 B 11.17]
t=1026 A1 observe() -> ok +45t [T 1.38 P 0.00 B 10.67]
t=1050 A1 deposit(target=0,slot=1) -> success +24t [T 0.78 P 2.96 B 10.40]
t=1076 A0 move_to(target_zone=1) -> pending +25t [T 0.15 P 1.94 B 10.11]
t=1101 A1 move_to(target_zone=1) -> pending +24t [T 0.00 P 0.95 B 9.83]
t=1122 A0 observe() -> ok +20t [T 0.00 P 0.17 B 9.61]
t=1140 A0 gather(resource_node=7) -> started +18t [T 0.00 P 0.00 B 9.40]
t=1166 A1 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.12]
t=1189 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 0.00 P 0.00 B 8.86]
t=1214 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=47) [T 0.00 P 0.00 B 8.59]
