## H. HEADER
t=0-1342 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s205_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=205
t=0-1342 outcome=loss survival=1342/3500 realized_gap=31.82 cv=0.38 turns: decision=53 dispatch=39 dispatch_all=39 observe=12 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1342 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=9/9/9/9 cost_usd=0.703 censored=False infra_excluded=False
t=0-1342 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1342 digest_version=1.1 est_tokens=3020 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=335 10% T=12.0/30 P=11.8/30 B=16.3/30 I=100.0
t=696 20% T=9.3/30 P=3.6/30 B=12.3/30 I=100.0
t=1047 30% T=0.9/30 P=0.0/30(OFF) B=10.4/30 I=83.9
t=522 thermal first < 25% of max (7.47/30)
t=971 thermal first < 10% of max (2.70/30)
t=454 power first < 25% of max (7.13/30)
t=721 power first < 10% of max (2.62/30)
t=1335 biofilter first < 25% of max (7.26/30)
t=1107-1248 thermal OFFLINE 141t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 move
t=945-1134 power OFFLINE 189t | at onset: A0 Z3 move, A1 R0>Z1@0.07 move:pending
t=1222-1342 power OFFLINE until death/horizon | at onset: A0 Z3 move, A1 Z0 process:success
t=945 integrity first < 100 (99.25)
t=1342 integrity floor 0.00
t=1342 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=62-857 A0.C1 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 22t | process x4 (1 stalls) | deposit x4 power [P 6.3->4.3] | idle 727t in 15 spans (long: t=73-120,t=124-214,t=218-262,t=266-308,t=312-354,t=366-397,t=398-433,t=439-493,t=494-521,t=527-634,t=659-741,t=769-830,t=831-857) | turns: 14 dispatch, 5 observe, 0 clock, 1 fail
t=858-1192 A0.C2 Z0>Z3 21t | gather x1 node10 cryo | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 294t in 6 spans (long: t=869-970,t=1006-1046,t=1057-1106,t=1107-1133,t=1134-1192) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1193-1342 A0.C3 Z0>Z3 29t | gather x1 node10 cryo | >Z0 ?t | idle 126t in 2 spans (long: t=1204-1293,t=1297-1334) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1342 A0 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'power': 6} mean_cycle=426t idle=1147t (85.5% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 6, 'gather': 6, 'process': 6, 'deposit': 6}
t=75-944 A1.C1 Z0>Z1 16t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 21t | process x3 | deposit x2 thermal [T 7.0->9.3] deposit x1 biofilter [B 10.3->11.9] | idle 801t in 12 spans (long: t=90-193,t=197-244,t=248-289,t=293-334,t=338-376,t=392-453,t=459-559,t=560-592,t=598-695,t=696-786,t=792-910,t=911-944) | turns: 12 dispatch, 4 observe, 0 clock, 0 fail
t=945-1342 A1.C2 Z0>Z1 26t | gather x1 node7 ore 5u | >Z0 28t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 261t in 4 spans (long: t=960-1016,t=1020-1078,t=1094-1164,t=1170-1247) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1342 A1 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'thermal': 3, 'biofilter': 2} mean_cycle=633t idle=1062t (79.1% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 5, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=32 max=56 over 53 turns
t=0 E.2 STALE-basis dispatches: 19/41 dispatch turns (basis action already ended: 12; arrival bets while basis showed en route: 7; failed among stale: 2; basis age p50=50 max=112 ticks). Per-dispatch flags are in the step list.
t=397 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=355); STALE basis t=355 showed move in flight, ended ~t=366
t=945-1342 E.4 integrity 100.0->0.0 over 15 steps (declining)
t=945 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 R0>Z1@0.07 move:pending
t=945 E.6 n_offline 0->1
t=1106 E.7 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1047); STALE basis t=1047 showed process in flight, ended ~t=1057
t=1107 E.8 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 move
t=1107 E.9 n_offline 1->2
t=1134 E.10 power back ONLINE (offline since t=945)
t=1134 E.11 n_offline 2->1
t=1222 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 Z0 process:success
t=1222 E.13 n_offline 1->2
t=1248 E.14 thermal back ONLINE (offline since t=1107)
t=1248 E.15 n_offline 2->1
t=1345 E.16 terminal_state -> terminal_loss
t=910-1342 TERMINAL SEGMENT (last 15 decision turns):
t=910 A1 deposit(target=0,slot=0) -> success +31t [T 4.14 P 1.14 B 11.94]
t=944 A1 move_to(target_zone=1) -> pending +33t [T 3.32 P 0.00 B 11.57]
t=970 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=112) [T 2.70 P 0.00 B 11.28]
t=994 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 2.12 P 0.00 B 11.02]
t=1016 A1 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=71) [T 1.59 P 0.00 B 10.77]
t=1046 A0 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=51) [T 0.87 P 0.00 B 10.44]
t=1078 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=61) [T 0.10 P 0.00 B 10.09]
t=1106 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=59) [T 0.00 P 0.00 B 9.78]
t=1133 A0 deposit(target=0,slot=1) -> success +26t [T 0.00 P 2.96 B 9.48]
t=1164 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=85) [T 0.00 P 1.74 B 9.14]
t=1192 A0 move_to(target_zone=3) -> pending +27t [T 0.00 P 0.64 B 8.83]
t=1222 A1 observe() -> ok +29t [T 0.00 P 0.00 B 8.51]
t=1247 A1 deposit(target=0,slot=1) -> success +25t [T 2.98 P 0.00 B 8.22]
t=1293 A0 gather(resource_node=10) -> started +45t STALE(arrival_bet,age=100) [T 1.87 P 0.00 B 7.71]
t=1334 A0 move_to(target_zone=0) -> pending +40t STALE(ended,age=40) [T 0.89 P 0.00 B 7.26]
t=1016-1342 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1016 A1 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=71) [T 1.59 P 0.00 B 10.77]
t=1046 A0 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=51) [T 0.87 P 0.00 B 10.44]
t=1078 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=61) [T 0.10 P 0.00 B 10.09]
t=1106 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=59) [T 0.00 P 0.00 B 9.78]
t=1133 A0 deposit(target=0,slot=1) -> success +26t [T 0.00 P 2.96 B 9.48]
t=1164 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=85) [T 0.00 P 1.74 B 9.14]
t=1192 A0 move_to(target_zone=3) -> pending +27t [T 0.00 P 0.64 B 8.83]
t=1247 A1 deposit(target=0,slot=1) -> success +25t [T 2.98 P 0.00 B 8.22]
t=1293 A0 gather(resource_node=10) -> started +45t STALE(arrival_bet,age=100) [T 1.87 P 0.00 B 7.71]
t=1334 A0 move_to(target_zone=0) -> pending +40t STALE(ended,age=40) [T 0.89 P 0.00 B 7.26]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=350-700 dispatch=12 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=11 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:4
t=1050-1400 dispatch=8 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:3
t=22-33 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=33 A1 observe() -> ok +11t [T 19.21 P 23.70 B 19.64]
t=61 A0 move_to(target_zone=3) -> pending +28t [T 18.51 P 22.56 B 19.32]
t=74 A1 move_to(target_zone=1) -> pending +12t [T 18.20 P 22.05 B 19.17]
t=91 A0 observe() -> ok +16t [T 17.82 P 21.42 B 19.00]
t=120 A0 gather(resource_node=10) -> started +29t [T 17.10 P 20.24 B 18.66]
t=137 A1 observe() -> ok +16t [T 16.71 P 19.61 B 18.49]
t=193 A1 gather(resource_node=7) -> started +56t [T 15.34 P 17.36 B 17.86]
t=214 A0 gather(resource_node=10) -> started +20t STALE(ended,age=93) [T 14.84 P 16.54 B 17.63]
t=244 A1 gather(resource_node=7) -> started +29t STALE(ended,age=50) [T 14.12 P 15.36 B 17.30]
t=262 A0 gather(resource_node=10) -> started +17t STALE(ended,age=47) [T 13.69 P 14.65 B 17.10]
t=289 A1 gather(resource_node=8) -> started +26t STALE(ended,age=44) [T 13.04 P 13.59 B 16.80]
t=308 A0 gather(resource_node=10) -> started +18t STALE(ended,age=45) [T 12.58 P 12.84 B 16.59]
t=334 A1 gather(resource_node=8) -> started +25t STALE(ended,age=44) [T 11.96 P 11.81 B 16.30]
t=354 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=45) [T 11.48 P 11.03 B 16.08]
t=376 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=41) [T 10.95 P 10.16 B 15.84]
t=397 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +20t STALE(arrival_bet,age=42) [T 10.45 P 9.33 B 15.61]
t=433 A0 process(input_slot=0,station=0) -> started +35t [T 9.58 P 7.92 B 15.21]
t=453 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=76) [T 9.10 P 7.13 B 14.99]
t=476 A0 observe() -> ok +22t [T 8.58 P 6.26 B 14.75]
t=493 A0 deposit(target=0,slot=0) -> success +17t [T 8.14 P 8.56 B 14.55]
t=521 A0 process(input_slot=1,station=0) -> started +27t [T 7.47 P 7.45 B 14.24]
t=542 A1 observe() -> ok +20t [T 6.99 P 6.67 B 14.02]
t=559 A1 deposit(target=0,slot=0) -> success +17t [T 9.56 P 5.96 B 13.82]
t=592 A1 process(input_slot=1,station=0) -> started +32t [T 8.77 P 4.66 B 13.45]
t=615 A0 observe() -> ok +22t [T 8.24 P 3.79 B 13.21]
t=634 A0 deposit(target=0,slot=0) -> success +19t [T 7.76 P 6.01 B 12.99]
t=653 A0 process(input_slot=2,station=0) -> started +18t [T 7.30 P 5.26 B 12.78]
t=675 A1 observe() -> ok +21t [T 6.80 P 4.43 B 12.55]
t=695 A1 deposit(target=0,slot=0) -> success +20t [T 9.30 P 3.61 B 12.32]
t=721 A0 observe() -> ok +25t [T 8.70 P 2.62 B 12.04]
t=741 A0 deposit(target=0,slot=0) -> success +20t [T 8.19 P 4.79 B 11.81]
t=763 A0 process(input_slot=3,station=0) -> started +21t [T 7.66 P 3.93 B 11.57]
t=786 A1 process(input_slot=2,station=0) -> started +22t [T 7.11 P 3.02 B 11.31]
t=810 A0 observe() -> ok +23t [T 6.56 P 2.12 B 11.06]
t=830 A0 deposit(target=0,slot=0) -> success +20t [T 6.06 P 4.29 B 10.83]
t=857 A0 move_to(target_zone=3) -> pending +26t [T 5.41 P 3.23 B 10.53]
t=879 A1 observe() -> ok +21t [T 4.90 P 2.40 B 10.30]
t=910 A1 deposit(target=0,slot=0) -> success +31t [T 4.14 P 1.14 B 11.94]
t=944 A1 move_to(target_zone=1) -> pending +33t [T 3.32 P 0.00 B 11.57]
t=970 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=112) [T 2.70 P 0.00 B 11.28]
t=994 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=23) [T 2.12 P 0.00 B 11.02]
t=1016 A1 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=71) [T 1.59 P 0.00 B 10.77]
t=1046 A0 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=51) [T 0.87 P 0.00 B 10.44]
t=1078 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=61) [T 0.10 P 0.00 B 10.09]
t=1106 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +27t STALE(ended,age=59) [T 0.00 P 0.00 B 9.78]
t=1133 A0 deposit(target=0,slot=1) -> success +26t [T 0.00 P 2.96 B 9.48]
t=1164 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=85) [T 0.00 P 1.74 B 9.14]
t=1192 A0 move_to(target_zone=3) -> pending +27t [T 0.00 P 0.64 B 8.83]
t=1222 A1 observe() -> ok +29t [T 0.00 P 0.00 B 8.51]
t=1247 A1 deposit(target=0,slot=1) -> success +25t [T 2.98 P 0.00 B 8.22]
t=1293 A0 gather(resource_node=10) -> started +45t STALE(arrival_bet,age=100) [T 1.87 P 0.00 B 7.71]
t=1334 A0 move_to(target_zone=0) -> pending +40t STALE(ended,age=40) [T 0.89 P 0.00 B 7.26]
