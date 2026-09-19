## H. HEADER
t=0-1321 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s224_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=224
t=0-1321 outcome=loss survival=1321/3500 realized_gap=33.51 cv=0.50 turns: decision=50 dispatch=36 dispatch_all=36 observe=12 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1321 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.064 censored=False infra_excluded=False
t=0-1321 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1321 digest_version=1.1 est_tokens=2779 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=330 10% T=12.1/30 P=12.0/30 B=16.4/30 I=100.0
t=684 20% T=9.6/30 P=3.0/30 B=12.4/30 I=92.8
t=1018 30% T=1.6/30 P=0.0/30(OFF) B=8.8/30 I=88.1
t=798 thermal first < 25% of max (6.85/30)
t=970 thermal first < 10% of max (2.72/30)
t=461 power first < 25% of max (6.86/30)
t=572 power first < 10% of max (2.49/30)
t=1142 biofilter first < 25% of max (7.39/30)
t=1241-1304 thermal OFFLINE 63t | at onset: A0 Z0 process:started, A1 Z0 move
t=659-684 power OFFLINE 25t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1018-1321 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=659 integrity first < 100 (96.40)
t=1321 integrity floor 0.00
t=1321 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=64-844 A0.C1 Z0>Z1 41t | gather x4 node7x4 ore 20u | >Z0 17t | process x3 | deposit x2 thermal [T 8.3->12.7] | idle 712t in 12 spans (long: t=79-123,t=127-222,t=328-460,t=554-844) | turns: 11 dispatch, 3 observe, 0 clock, 1 fail
t=845-1321 A0.C2 Z0>Z1 29t | gather x2 node7x2 ore 10u | >Z0 53t | process x2 | deposit x2 thermal [T 0.3->3.0] | idle 396t in 7 spans (long: t=860-902,t=906-969,t=973-1017,t=1033-1099,t=1100-1240,t=1251-1277) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=0-1321 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'thermal': 6} mean_cycle=628t idle=1108t (83.9% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 7, 'process': 5, 'deposit': 4}
t=77-873 A1.C1 Z0>Z3 28t | gather x4 node10x4 cryo 20u | >Z0 19t | process x4 | deposit x4 power [P 0.0->6.6] | idle 723t in 15 spans (long: t=88-178,t=182-352,t=433-602,t=608-658,t=731-757,t=763-797,t=821-873) | turns: 14 dispatch, 3 observe, 0 clock, 1 fail
t=874-1321 A1.C2 Z0>Z1 29t | gather x1 node8 xeno 5u | >Z0 33t | idle 281t in 2 spans (long: t=889-945,t=949-1174) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1321 A1 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'power': 4, 'biofilter': 1} mean_cycle=622t idle=1004t (76.0% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=37 max=55 over 50 turns
t=0 E.2 STALE-basis dispatches: 18/38 dispatch turns (basis action already ended: 17; arrival bets while basis showed en route: 1; failed among stale: 2; basis age p50=24 max=66 ticks). Per-dispatch flags are in the step list.
t=293 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=275); STALE basis t=275 showed gather in flight, ended ~t=278
t=404 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=388); STALE basis t=388 showed gather in flight, ended ~t=391
t=659-684 E.5 integrity 100.0->92.8 over 2 steps (declining)
t=659 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=659 E.7 n_offline 0->1
t=684 E.8 power back ONLINE (offline since t=659)
t=684 E.9 n_offline 1->0
t=1018-1321 E.10 integrity 92.8->0.0 over 10 steps (declining)
t=1018 E.11 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=1018 E.12 n_offline 0->1
t=1241 E.13 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1241 E.14 n_offline 1->2
t=1304 E.15 thermal back ONLINE (offline since t=1241)
t=1304 E.16 n_offline 2->1
t=1324 E.17 terminal_state -> terminal_loss
t=844-1321 TERMINAL SEGMENT (last 15 decision turns):
t=844 A0 move_to(target_zone=1) -> pending +23t [T 5.72 P 5.62 B 10.67]
t=873 A1 move_to(target_zone=1) -> pending +28t [T 5.02 P 4.48 B 10.35]
t=902 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=57) [T 4.33 P 3.34 B 10.03]
t=924 A1 observe() -> ok +21t [T 3.82 P 2.51 B 9.80]
t=945 A1 gather(resource_node=8) -> started +21t [T 3.30 P 1.65 B 9.56]
t=969 A0 gather(resource_node=7) -> started +23t STALE(ended,age=66) [T 2.72 P 0.70 B 9.29]
t=1017 A0 move_to(target_zone=0) -> pending +47t STALE(ended,age=47) [T 1.57 P 0.00 B 8.76]
t=1071 A0 observe() -> ok +53t [T 0.30 P 0.00 B 8.18]
t=1099 A0 deposit(target=0,slot=0) -> success +28t [T 2.98 P 0.00 B 7.86]
t=1142 A1 observe() -> ok +42t [T 1.97 P 0.00 B 7.39]
t=1174 A1 move_to(target_zone=0) -> pending +32t [T 1.18 P 0.00 B 7.03]
t=1208 A0 observe() -> ok +33t [T 0.38 P 0.00 B 6.66]
t=1240 A0 process(input_slot=1,station=0) -> started +32t [T 0.00 P 0.00 B 6.30]
t=1277 A0 process(input_slot=2,station=0) -> started +36t STALE(ended,age=36) [T 0.00 P 0.00 B 5.89]
t=1303 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=25) [T 2.98 P 0.00 B 5.60]
t=873-1321 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=873 A1 move_to(target_zone=1) -> pending +28t [T 5.02 P 4.48 B 10.35]
t=902 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=57) [T 4.33 P 3.34 B 10.03]
t=945 A1 gather(resource_node=8) -> started +21t [T 3.30 P 1.65 B 9.56]
t=969 A0 gather(resource_node=7) -> started +23t STALE(ended,age=66) [T 2.72 P 0.70 B 9.29]
t=1017 A0 move_to(target_zone=0) -> pending +47t STALE(ended,age=47) [T 1.57 P 0.00 B 8.76]
t=1099 A0 deposit(target=0,slot=0) -> success +28t [T 2.98 P 0.00 B 7.86]
t=1174 A1 move_to(target_zone=0) -> pending +32t [T 1.18 P 0.00 B 7.03]
t=1240 A0 process(input_slot=1,station=0) -> started +32t [T 0.00 P 0.00 B 6.30]
t=1277 A0 process(input_slot=2,station=0) -> started +36t STALE(ended,age=36) [T 0.00 P 0.00 B 5.89]
t=1303 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=25) [T 2.98 P 0.00 B 5.60]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:2
t=350-700 dispatch=13 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:7
t=700-1050 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:7
t=1050-1400 dispatch=5 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:1
t=26-47 longest consecutive observe run: 2 turns, 21 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=47 A1 observe() -> ok +21t [T 18.87 P 23.15 B 19.48]
t=63 A0 move_to(target_zone=1) -> pending +16t [T 18.46 P 22.48 B 19.29]
t=76 A1 move_to(target_zone=3) -> pending +12t [T 18.15 P 21.97 B 19.15]
t=105 A0 observe() -> ok +28t [T 17.48 P 20.87 B 18.84]
t=123 A0 gather(resource_node=7) -> started +18t [T 17.02 P 20.12 B 18.63]
t=141 A1 observe() -> ok +17t [T 16.62 P 19.45 B 18.44]
t=178 A1 gather(resource_node=10) -> started +37t [T 15.70 P 17.95 B 18.02]
t=198 A0 observe() -> ok +19t [T 15.25 P 17.21 B 17.81]
t=222 A0 gather(resource_node=7) -> started +24t [T 14.65 P 16.22 B 17.54]
t=250 A0 gather(resource_node=7) -> started +27t STALE(ended,age=27) [T 13.98 P 15.12 B 17.23]
t=274 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 13.40 P 14.18 B 16.96]
t=293 A0 gather(resource_node=7) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 12.94 P 13.43 B 16.75]
t=312 A0 move_to(target_zone=0) -> pending +18t [T 12.49 P 12.68 B 16.54]
t=330 A1 observe() -> ok +17t [T 12.08 P 12.01 B 16.36]
t=352 A1 gather(resource_node=10) -> started +22t [T 11.53 P 11.11 B 16.10]
t=371 A1 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 11.07 P 10.36 B 15.89]
t=387 A1 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 10.69 P 9.73 B 15.72]
t=404 A1 gather(resource_node=10) -> failed_precondition valid=false +16t STALE(ended,age=16) [T 10.28 P 9.06 B 15.53]
t=421 A1 move_to(target_zone=0) -> pending +16t [T 9.87 P 8.39 B 15.34]
t=441 A0 observe() -> ok +19t [T 9.42 P 7.64 B 15.13]
t=460 A0 process(input_slot=0,station=0) -> started +19t [T 8.94 P 6.86 B 14.91]
t=487 A0 process(input_slot=1,station=0) -> started +26t STALE(ended,age=26) [T 8.29 P 5.79 B 14.61]
t=510 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 10.74 P 4.89 B 14.36]
t=532 A0 process(input_slot=2,station=0) -> started +21t [T 10.21 P 4.02 B 14.12]
t=553 A0 deposit(target=0,slot=1) -> success +20t STALE(ended,age=20) [T 12.70 P 3.19 B 13.88]
t=572 A1 observe() -> ok +18t [T 12.27 P 2.49 B 13.69]
t=602 A1 process(input_slot=0,station=0) -> started +30t [T 11.53 P 1.27 B 13.34]
t=658 A1 process(input_slot=1,station=0) -> started +55t STALE(ended,age=55) [T 10.18 P 0.00 B 12.72]
t=683 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=24) [T 9.58 P 2.96 B 12.45]
t=706 A1 process(input_slot=2,station=0) -> started +22t [T 9.03 P 2.06 B 12.19]
t=730 A1 deposit(target=0,slot=1) -> success +23t STALE(ended,age=23) [T 8.46 P 4.11 B 11.93]
t=757 A1 process(input_slot=3,station=0) -> started +26t [T 7.81 P 3.05 B 11.63]
t=797 A1 deposit(target=0,slot=0) -> success +39t STALE(ended,age=39) [T 6.85 P 4.47 B 11.19]
t=820 A1 deposit(target=0,slot=1) -> success +22t [T 6.30 P 6.57 B 10.94]
t=844 A0 move_to(target_zone=1) -> pending +23t [T 5.72 P 5.62 B 10.67]
t=873 A1 move_to(target_zone=1) -> pending +28t [T 5.02 P 4.48 B 10.35]
t=902 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=57) [T 4.33 P 3.34 B 10.03]
t=924 A1 observe() -> ok +21t [T 3.82 P 2.51 B 9.80]
t=945 A1 gather(resource_node=8) -> started +21t [T 3.30 P 1.65 B 9.56]
t=969 A0 gather(resource_node=7) -> started +23t STALE(ended,age=66) [T 2.72 P 0.70 B 9.29]
t=1017 A0 move_to(target_zone=0) -> pending +47t STALE(ended,age=47) [T 1.57 P 0.00 B 8.76]
t=1071 A0 observe() -> ok +53t [T 0.30 P 0.00 B 8.18]
t=1099 A0 deposit(target=0,slot=0) -> success +28t [T 2.98 P 0.00 B 7.86]
t=1142 A1 observe() -> ok +42t [T 1.97 P 0.00 B 7.39]
t=1174 A1 move_to(target_zone=0) -> pending +32t [T 1.18 P 0.00 B 7.03]
t=1208 A0 observe() -> ok +33t [T 0.38 P 0.00 B 6.66]
t=1240 A0 process(input_slot=1,station=0) -> started +32t [T 0.00 P 0.00 B 6.30]
t=1277 A0 process(input_slot=2,station=0) -> started +36t STALE(ended,age=36) [T 0.00 P 0.00 B 5.89]
t=1303 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=25) [T 2.98 P 0.00 B 5.60]
