## H. HEADER
t=0-1214 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s208_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=208
t=0-1214 outcome=loss survival=1214/3500 realized_gap=27.55 cv=0.28 turns: decision=44 dispatch=39 dispatch_all=39 observe=3 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1214 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.522 censored=False infra_excluded=False
t=0-1214 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1214 digest_version=1.1 est_tokens=2808 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=317 10% T=12.4/30 P=12.5/30 B=16.5/30 I=100.0
t=689 20% T=6.5/30 P=6.9/30 B=12.4/30 I=100.0
t=1036 30% T=1.1/30 P=0.0/30(OFF) B=12.6/30 I=85.6
t=535 thermal first < 25% of max (7.16/30)
t=971 thermal first < 10% of max (2.70/30)
t=447 power first < 25% of max (7.41/30)
t=871 power first < 10% of max (2.72/30)
t=1085-1214 thermal OFFLINE until death/horizon | at onset: A0 Z3 gather:started, A1 Z1 gather
t=953-1214 power OFFLINE until death/horizon | at onset: A0 Z3 gather:started, A1 Z0 process
t=953 integrity first < 100 (98.05)
t=1214 integrity floor 0.00
t=1214 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=75-849 A0.C1 Z0>Z3 18t | gather x4 node10x4 cryo 15u | >Z0 25t | process x4 (1 stalls) | deposit x4 power [P 5.8->4.8] | idle 705t in 16 spans (long: t=86-127,t=131-185,t=189-264,t=268-316,t=320-394,t=406-446,t=473-510,t=540-588,t=589-615,t=645-688,t=689-731,t=737-818,t=819-849) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=850-1214 A0.C2 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 23t | process x1 | idle 287t in 6 spans (long: t=861-903,t=907-952,t=956-1035,t=1039-1084,t=1088-1136,t=1148-1176) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=0-1214 A0 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'power': 8} mean_cycle=569t idle=992t (81.7% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 8, 'process': 6, 'deposit': 5}
t=93-1006 A1.C1 Z0>Z1 35t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 27t | process x4 | deposit x2 thermal [T 7.2->7.9] deposit x2 biofilter [B 10.6->13.3] | idle 838t in 14 spans (long: t=108-162,t=166-220,t=224-292,t=296-366,t=370-419,t=435-487,t=493-568,t=569-665,t=671-753,t=781-870,t=871-929,t=935-970,t=971-1006) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1007-1214 A1.C2 Z0>Z1 29t | gather x1 node7 ore | >Z0 20t | process x1 | idle 117t in 3 spans (long: t=1022-1061,t=1065-1116,t=1132-1159) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1214 A1 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'thermal': 3, 'biofilter': 2} mean_cycle=560t idle=955t (78.7% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 4, 'gather': 5, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=35 max=49 over 44 turns
t=0 E.2 STALE-basis dispatches: 29/41 dispatch turns (basis action already ended: 21; arrival bets while basis showed en route: 8; failed among stale: 2; basis age p50=54 max=94 ticks). Per-dispatch flags are in the step list.
t=446 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=395); STALE basis t=395 showed move in flight, ended ~t=406
t=588 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=535); STALE basis t=535 showed process in flight, ended ~t=540
t=953-1214 E.5 integrity 100.0->0.0 over 12 steps (declining)
t=953 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 process
t=953 E.7 n_offline 0->1
t=1085 E.8 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z1 gather
t=1085 E.9 n_offline 1->2
t=1215 E.10 terminal_state -> terminal_loss
t=849-1214 TERMINAL SEGMENT (last 15 decision turns):
t=849 A0 move_to(target_zone=3) -> pending +30t [T 5.60 P 3.54 B 10.62]
t=870 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=94) [T 5.10 P 2.72 B 12.38]
t=903 A0 gather(resource_node=10) -> started +32t STALE(arrival_bet,age=53) [T 4.30 P 1.42 B 12.02]
t=929 A1 process(input_slot=3,station=0) -> started +25t [T 3.68 P 0.40 B 11.73]
t=952 A0 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 3.13 P 0.00 B 11.48]
t=970 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=40) [T 2.70 P 0.00 B 13.28]
t=1006 A1 move_to(target_zone=1) -> pending +35t [T 1.83 P 0.00 B 12.88]
t=1035 A0 gather(resource_node=10) -> started +28t STALE(ended,age=82) [T 1.14 P 0.00 B 12.56]
t=1061 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=54) [T 0.51 P 0.00 B 12.28]
t=1084 A0 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 0.00 P 0.00 B 12.02]
t=1116 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=54) [T 0.00 P 0.00 B 11.67]
t=1136 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=51) [T 0.00 P 0.00 B 11.45]
t=1159 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=42) [T 0.00 P 0.00 B 11.19]
t=1176 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=39) [T 0.00 P 0.00 B 11.01]
t=1192 A1 observe() -> ok +15t [T 0.00 P 0.00 B 10.84]
t=952-1214 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=952 A0 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 3.13 P 0.00 B 11.48]
t=970 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=40) [T 2.70 P 0.00 B 13.28]
t=1006 A1 move_to(target_zone=1) -> pending +35t [T 1.83 P 0.00 B 12.88]
t=1035 A0 gather(resource_node=10) -> started +28t STALE(ended,age=82) [T 1.14 P 0.00 B 12.56]
t=1061 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=54) [T 0.51 P 0.00 B 12.28]
t=1084 A0 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 0.00 P 0.00 B 12.02]
t=1116 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=54) [T 0.00 P 0.00 B 11.67]
t=1136 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=51) [T 0.00 P 0.00 B 11.45]
t=1159 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=42) [T 0.00 P 0.00 B 11.19]
t=1176 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=39) [T 0.00 P 0.00 B 11.01]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:7 A1:5
t=700-1050 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=1050-1400 dispatch=6 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=23-53 longest consecutive observe run: 2 turns, 30 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.45 P 24.09 B 19.75]
t=53 A1 observe() -> ok +30t [T 18.73 P 22.91 B 19.41]
t=74 A0 move_to(target_zone=3) -> pending +21t [T 18.20 P 22.05 B 19.17]
t=92 A1 move_to(target_zone=1) -> pending +17t [T 17.77 P 21.34 B 18.97]
t=127 A0 gather(resource_node=10) -> started +34t STALE(arrival_bet,age=52) [T 16.93 P 19.96 B 18.59]
t=162 A1 gather(resource_node=7) -> started +34t STALE(arrival_bet,age=69) [T 16.09 P 18.58 B 18.20]
t=185 A0 gather(resource_node=10) -> started +22t STALE(ended,age=57) [T 15.54 P 17.68 B 17.95]
t=220 A1 gather(resource_node=7) -> started +34t STALE(ended,age=57) [T 14.70 P 16.30 B 17.56]
t=264 A0 gather(resource_node=10) -> started +43t STALE(ended,age=78) [T 13.64 P 14.57 B 17.07]
t=292 A1 gather(resource_node=8) -> started +27t STALE(ended,age=71) [T 12.97 P 13.47 B 16.77]
t=316 A0 gather(resource_node=10) -> started +23t STALE(ended,age=51) [T 12.39 P 12.52 B 16.50]
t=366 A1 gather(resource_node=8) -> started +49t STALE(ended,age=73) [T 11.19 P 10.55 B 15.95]
t=394 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=77) [T 10.52 P 9.45 B 15.64]
t=419 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=52) [T 9.92 P 8.47 B 15.36]
t=446 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +26t STALE(arrival_bet,age=51) [T 9.27 P 7.41 B 15.07]
t=467 A0 process(input_slot=0,station=0) -> started +20t [T 8.77 P 6.58 B 14.83]
t=487 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=67) [T 8.29 P 5.79 B 14.61]
t=510 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=42) [T 7.74 P 7.89 B 14.36]
t=534 A0 process(input_slot=1,station=0) -> started +23t [T 7.16 P 6.94 B 14.09]
t=568 A1 deposit(target=0,slot=0) -> success +33t STALE(ended,age=80) [T 9.34 P 5.60 B 13.72]
t=588 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=53) [T 8.86 P 4.82 B 13.50]
t=615 A0 deposit(target=0,slot=0) -> success +26t [T 8.22 P 6.75 B 13.20]
t=639 A0 process(input_slot=2,station=0) -> started +23t [T 7.64 P 5.81 B 12.93]
t=665 A1 process(input_slot=1,station=0) -> started +25t [T 7.02 P 4.79 B 12.65]
t=688 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=48) [T 6.46 P 6.88 B 12.39]
t=731 A0 process(input_slot=3,station=0) -> started +42t [T 5.43 P 5.19 B 11.92]
t=753 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=87) [T 7.90 P 4.32 B 11.68]
t=775 A1 process(input_slot=2,station=0) -> started +21t [T 7.38 P 3.46 B 11.43]
t=818 A0 deposit(target=0,slot=0) -> success +42t STALE(ended,age=86) [T 6.34 P 4.76 B 10.96]
t=849 A0 move_to(target_zone=3) -> pending +30t [T 5.60 P 3.54 B 10.62]
t=870 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=94) [T 5.10 P 2.72 B 12.38]
t=903 A0 gather(resource_node=10) -> started +32t STALE(arrival_bet,age=53) [T 4.30 P 1.42 B 12.02]
t=929 A1 process(input_slot=3,station=0) -> started +25t [T 3.68 P 0.40 B 11.73]
t=952 A0 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 3.13 P 0.00 B 11.48]
t=970 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=40) [T 2.70 P 0.00 B 13.28]
t=1006 A1 move_to(target_zone=1) -> pending +35t [T 1.83 P 0.00 B 12.88]
t=1035 A0 gather(resource_node=10) -> started +28t STALE(ended,age=82) [T 1.14 P 0.00 B 12.56]
t=1061 A1 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=54) [T 0.51 P 0.00 B 12.28]
t=1084 A0 gather(resource_node=10) -> started +22t STALE(ended,age=48) [T 0.00 P 0.00 B 12.02]
t=1116 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=54) [T 0.00 P 0.00 B 11.67]
t=1136 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=51) [T 0.00 P 0.00 B 11.45]
t=1159 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=42) [T 0.00 P 0.00 B 11.19]
t=1176 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=39) [T 0.00 P 0.00 B 11.01]
t=1192 A1 observe() -> ok +15t [T 0.00 P 0.00 B 10.84]
