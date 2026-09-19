## H. HEADER
t=0-1324 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s208_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=208
t=0-1324 outcome=loss survival=1324/3500 realized_gap=25.50 cv=0.40 turns: decision=54 dispatch=47 dispatch_all=47 observe=5 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1324 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.727 censored=False infra_excluded=False
t=0-1324 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1324 digest_version=1.1 est_tokens=3187 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=347 10% T=11.7/30 P=11.3/30 B=16.2/30 I=100.0
t=681 20% T=3.7/30 P=10.2/30 B=16.5/30 I=100.0
t=1021 30% T=1.5/30 P=3.0/30 B=14.7/30 I=88.0
t=546 thermal first < 25% of max (6.90/30)
t=720 thermal first < 10% of max (2.72/30)
t=757 power first < 25% of max (7.20/30)
t=873 power first < 10% of max (2.64/30)
t=1086-1288 thermal OFFLINE 202t | at onset: A0 Z0 process:started, A1 Z1 move
t=958-1021 power OFFLINE 63t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=1112-1138 power OFFLINE 26t | at onset: A0 Z0 process, A1 Z1 gather:started
t=1231-1324 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 process:started
t=958 integrity first < 100 (97.30)
t=1324 integrity floor 0.00
t=1324 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=64-680 A0.C1 Z0>Z3 30t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 (1 stalls) | deposit x4 power [P 11.3->11.4] | idle 547t in 16 spans (long: t=75-110,t=114-149,t=153-190,t=194-226,t=230-271,t=283-310,t=333-368,t=393-452,t=498-568,t=596-649,t=650-680) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=681-1324 A0.C2 Z0>Z3 20t | gather x2 node10x2 cryo 5u | >Z0 25t | process x2 | deposit x2 power [P 0.0->3.0] | idle 407t in 7 spans (long: t=692-738,t=742-825,t=829-899,t=911-957,t=968-1020,t=1021-1085,t=1091-1137) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=0-1324 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=630t idle=954t (72.1% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 4, 'gather': 6, 'process': 7, 'deposit': 7}
t=94-545 A1.C1 Z0>Z1 17t | gather x4 node8x4 xeno 15u | >Z0 20t | process x2 | deposit x2 biofilter [B 15.7->18.3] | idle 390t in 10 spans (long: t=133-168,t=172-206,t=210-252,t=256-290,t=306-346,t=352-404,t=405-431,t=437-514,t=515-545) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=546-1054 A1.C2 Z0>Z1 23t | gather x2 node7x2 ore 15u | >Z0 19t | process x3 | deposit x2 thermal [T 1.8->5.6] deposit x1 biofilter [B 14.1->15.8] | idle 448t in 10 spans (long: t=561-629,t=633-700,t=811-848,t=878-924,t=925-1054) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=1055-1324 A1.C3 Z0>Z1 31t | gather x1 node7 ore 5u | >Z0 31t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 186t in 4 spans (long: t=1070-1111,t=1115-1175,t=1191-1230,t=1241-1287) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-1324 A1 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'biofilter': 4, 'thermal': 3} mean_cycle=409t idle=1024t (77.3% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 7, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=31 max=38 over 54 turns
t=0 E.2 STALE-basis dispatches: 32/49 dispatch turns (basis action already ended: 23; arrival bets while basis showed en route: 9; failed among stale: 2; basis age p50=46 max=86 ticks). Per-dispatch flags are in the step list.
t=310 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=272); STALE basis t=272 showed move in flight, ended ~t=283
t=452 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=388); STALE basis t=388 showed process in flight, ended ~t=393
t=958-1021 E.5 integrity 100.0->88.0 over 3 steps (declining)
t=958 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=958 E.7 n_offline 0->1
t=1021 E.8 power back ONLINE (offline since t=958)
t=1021 E.9 n_offline 1->0
t=1086-1324 E.10 integrity 88.0->0.0 over 9 steps (declining)
t=1086 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z1 move
t=1086 E.12 n_offline 0->1
t=1112 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z1 gather:started
t=1112 E.14 n_offline 1->2
t=1138 E.15 power back ONLINE (offline since t=1112)
t=1138 E.16 n_offline 2->1
t=1231 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1231 E.18 n_offline 1->2
t=1288 E.19 thermal back ONLINE (offline since t=1086)
t=1288 E.20 n_offline 2->1
t=1328 E.21 terminal_state -> terminal_loss
t=872-1324 TERMINAL SEGMENT (last 15 decision turns):
t=872 A1 process(input_slot=2,station=0) -> started +23t [T 5.05 P 2.64 B 14.36]
t=899 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=73) [T 4.40 P 1.58 B 14.06]
t=924 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=51) [T 3.80 P 0.59 B 15.79]
t=957 A0 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=57) [T 3.01 P 0.00 B 15.42]
t=992 A0 observe() -> ok +34t [T 2.19 P 0.00 B 15.05]
t=1020 A0 deposit(target=0,slot=2) -> success +28t [T 1.50 P 2.96 B 14.73]
t=1054 A1 move_to(target_zone=1) -> pending +33t [T 0.68 P 1.62 B 14.35]
t=1085 A0 process(input_slot=1,station=0) -> started +30t [T 0.00 P 0.40 B 14.01]
t=1111 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=56) [T 0.00 P 0.00 B 13.72]
t=1137 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=51) [T 0.00 P 2.96 B 13.44]
t=1175 A1 move_to(target_zone=0) -> pending +37t STALE(ended,age=63) [T 0.00 P 1.46 B 13.02]
t=1207 A1 observe() -> ok +31t [T 0.00 P 0.24 B 12.68]
t=1230 A1 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.00 B 12.41]
t=1256 A1 observe() -> ok +25t [T 0.00 P 0.00 B 12.13]
t=1287 A1 deposit(target=0,slot=1) -> success +31t [T 2.98 P 0.00 B 11.78]
t=924-1324 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=924 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=51) [T 3.80 P 0.59 B 15.79]
t=957 A0 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=57) [T 3.01 P 0.00 B 15.42]
t=1020 A0 deposit(target=0,slot=2) -> success +28t [T 1.50 P 2.96 B 14.73]
t=1054 A1 move_to(target_zone=1) -> pending +33t [T 0.68 P 1.62 B 14.35]
t=1085 A0 process(input_slot=1,station=0) -> started +30t [T 0.00 P 0.40 B 14.01]
t=1111 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=56) [T 0.00 P 0.00 B 13.72]
t=1137 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=51) [T 0.00 P 2.96 B 13.44]
t=1175 A1 move_to(target_zone=0) -> pending +37t STALE(ended,age=63) [T 0.00 P 1.46 B 13.02]
t=1230 A1 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.00 B 12.41]
t=1287 A1 deposit(target=0,slot=1) -> success +31t [T 2.98 P 0.00 B 11.78]

## C. CONTROLLER TURN USE
t=0-350 dispatch=15 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:7
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:5
t=700-1050 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:8
t=1050-1400 dispatch=7 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:5
t=22-37 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=37 A1 observe() -> ok +15t [T 19.11 P 23.54 B 19.59]
t=63 A0 move_to(target_zone=3) -> pending +26t [T 18.46 P 22.48 B 19.29]
t=93 A1 move_to(target_zone=1) -> pending +29t [T 17.74 P 21.30 B 18.96]
t=110 A0 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=46) [T 17.34 P 20.63 B 18.77]
t=129 A1 gather(resource_node=8) -> started +18t STALE(arrival_bet,age=35) [T 16.88 P 19.88 B 18.56]
t=149 A0 gather(resource_node=10) -> started +19t STALE(ended,age=38) [T 16.40 P 19.10 B 18.34]
t=168 A1 gather(resource_node=8) -> started +18t STALE(ended,age=38) [T 15.94 P 18.35 B 18.13]
t=190 A0 gather(resource_node=10) -> started +21t STALE(ended,age=40) [T 15.42 P 17.48 B 17.89]
t=206 A1 gather(resource_node=8) -> started +15t STALE(ended,age=37) [T 15.03 P 16.85 B 17.71]
t=226 A0 gather(resource_node=10) -> started +19t STALE(ended,age=35) [T 14.55 P 16.07 B 17.49]
t=252 A1 gather(resource_node=8) -> started +25t STALE(ended,age=45) [T 13.93 P 15.04 B 17.21]
t=271 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=44) [T 13.47 P 14.29 B 17.00]
t=290 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 13.02 P 13.55 B 16.79]
t=310 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +19t STALE(arrival_bet,age=38) [T 12.54 P 12.76 B 16.57]
t=327 A0 process(input_slot=0,station=0) -> started +16t [T 12.13 P 12.09 B 16.38]
t=346 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=55) [T 11.67 P 11.34 B 16.17]
t=368 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=40) [T 11.14 P 13.48 B 15.93]
t=387 A0 process(input_slot=1,station=0) -> started +18t [T 10.69 P 12.73 B 15.72]
t=404 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=57) [T 10.28 P 12.06 B 17.53]
t=431 A1 process(input_slot=1,station=0) -> started +26t [T 9.63 P 11.00 B 17.23]
t=452 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +20t STALE(ended,age=64) [T 9.13 P 10.17 B 17.00]
t=472 A0 deposit(target=0,slot=0) -> success +19t [T 8.65 P 12.38 B 16.78]
t=492 A0 process(input_slot=2,station=0) -> started +19t [T 8.17 P 11.60 B 16.56]
t=514 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=82) [T 7.64 P 10.73 B 18.31]
t=545 A1 move_to(target_zone=1) -> pending +30t [T 6.90 P 9.51 B 17.97]
t=568 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=75) [T 6.34 P 11.60 B 17.72]
t=590 A0 process(input_slot=3,station=0) -> started +21t [T 5.82 P 10.74 B 17.48]
t=629 A1 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=83) [T 4.88 P 9.20 B 17.04]
t=649 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=58) [T 4.40 P 11.42 B 16.82]
t=680 A0 move_to(target_zone=3) -> pending +30t [T 3.66 P 10.20 B 16.48]
t=700 A1 gather(resource_node=7) -> started +19t STALE(ended,age=70) [T 3.18 P 9.41 B 16.26]
t=719 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 2.72 P 8.66 B 16.05]
t=738 A0 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=57) [T 2.26 P 7.91 B 15.84]
t=756 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 1.83 P 7.20 B 15.64]
t=783 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=26) [T 4.18 P 6.14 B 15.34]
t=805 A1 process(input_slot=1,station=0) -> started +21t [T 3.66 P 5.28 B 15.10]
t=825 A0 gather(resource_node=10) -> started +19t STALE(ended,age=86) [T 3.18 P 4.49 B 14.88]
t=848 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=42) [T 5.62 P 3.58 B 14.63]
t=872 A1 process(input_slot=2,station=0) -> started +23t [T 5.05 P 2.64 B 14.36]
t=899 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=73) [T 4.40 P 1.58 B 14.06]
t=924 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=51) [T 3.80 P 0.59 B 15.79]
t=957 A0 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=57) [T 3.01 P 0.00 B 15.42]
t=992 A0 observe() -> ok +34t [T 2.19 P 0.00 B 15.05]
t=1020 A0 deposit(target=0,slot=2) -> success +28t [T 1.50 P 2.96 B 14.73]
t=1054 A1 move_to(target_zone=1) -> pending +33t [T 0.68 P 1.62 B 14.35]
t=1085 A0 process(input_slot=1,station=0) -> started +30t [T 0.00 P 0.40 B 14.01]
t=1111 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=56) [T 0.00 P 0.00 B 13.72]
t=1137 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=51) [T 0.00 P 2.96 B 13.44]
t=1175 A1 move_to(target_zone=0) -> pending +37t STALE(ended,age=63) [T 0.00 P 1.46 B 13.02]
t=1207 A1 observe() -> ok +31t [T 0.00 P 0.24 B 12.68]
t=1230 A1 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.00 B 12.41]
t=1256 A1 observe() -> ok +25t [T 0.00 P 0.00 B 12.13]
t=1287 A1 deposit(target=0,slot=1) -> success +31t [T 2.98 P 0.00 B 11.78]
