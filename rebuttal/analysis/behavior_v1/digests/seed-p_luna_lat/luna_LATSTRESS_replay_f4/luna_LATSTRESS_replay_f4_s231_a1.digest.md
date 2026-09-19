## H. HEADER
t=0-1402 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s231_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=231
t=0-1402 outcome=loss survival=1402/3500 realized_gap=37.74 cv=0.71 turns: decision=48 dispatch=34 dispatch_all=34 observe=12 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.059 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=2832 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=340 10% T=11.8/30 P=11.6/30 B=16.2/30 I=100.0
t=689 20% T=9.5/30 P=3.9/30 B=12.4/30 I=100.0
t=1032 30% T=7.2/30 P=3.0/30 B=8.6/30 I=74.8
t=1374 40% T=0.0/30(OFF) P=0.0/30(OFF) B=4.8/30 I=16.3
t=796 thermal first < 25% of max (6.90/30)
t=1213 thermal first < 10% of max (2.89/30)
t=475 power first < 25% of max (6.30/30)
t=636 power first < 10% of max (2.97/30)
t=1183 biofilter first < 25% of max (6.94/30)
t=1348-1402 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=796-819 power OFFLINE 23t | at onset: A0 Z0 process, A1 Z0 process:success
t=905-1032 power OFFLINE 127t | at onset: A0 Z0 process, A1 Z0 process:started
t=1117-1402 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 move
t=796 integrity first < 100 (98.65)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-1068 A0.C1 Z0>Z1 19t | gather x4 node7x4 ore 20u | >Z0 22t | process x4 | deposit x4 thermal [T 8.6->8.7] | idle 939t in 15 spans (long: t=68-93,t=97-174,t=178-247,t=251-287,t=291-324,t=325-359,t=375-416,t=422-500,t=501-572,t=578-635,t=636-746,t=752-858,t=883-969,t=970-1068) | turns: 14 dispatch, 4 observe, 0 clock, 1 fail
t=1069-1402 A0.C2 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 26t | idle 259t in 2 spans (long: t=1084-1116,t=1120-1347) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'thermal': 5} mean_cycle=674t idle=1198t (85.4% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 4}
t=72-1090 A1.C1 Z0>Z3 22t | gather x4 node10x4 cryo 20u | >Z0 35t | process x4 | deposit x4 power [P 4.2->3.0] | idle 945t in 15 spans (long: t=83-138,t=142-205,t=209-269,t=273-306,t=310-339,t=340-381,t=393-442,t=448-550,t=551-590,t=596-688,t=689-721,t=727-818,t=819-904,t=915-1031,t=1032-1090) | turns: 14 dispatch, 4 observe, 0 clock, 1 fail
t=1091-1402 A1.C2 Z0>Z1 26t | gather x1 node8 xeno 5u | >Z0 ?t | idle 263t in 2 spans (long: t=1106-1182,t=1186-1373) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'power': 4, 'biofilter': 1} mean_cycle=664t idle=1208t (86.2% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=41 max=100 over 48 turns
t=0 E.2 STALE-basis dispatches: 14/36 dispatch turns (basis action already ended: 8; arrival bets while basis showed en route: 6; failed among stale: 2; basis age p50=56 max=91 ticks). Per-dispatch flags are in the step list.
t=324 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=288); STALE basis t=288 showed gather in flight, ended ~t=291
t=339 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=307); STALE basis t=307 showed gather in flight, ended ~t=310
t=796-819 E.5 integrity 100.0->95.3 over 2 steps (declining)
t=796 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=796 E.7 n_offline 0->1
t=819 E.8 power back ONLINE (offline since t=796)
t=819 E.9 n_offline 1->0
t=905-1032 E.10 integrity 95.3->74.8 over 5 steps (declining)
t=905 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=905 E.12 n_offline 0->1
t=1032 E.13 power back ONLINE (offline since t=905)
t=1032 E.14 n_offline 1->0
t=1117-1402 E.15 integrity 74.8->0.0 over 7 steps (declining)
t=1117 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 move
t=1117 E.17 n_offline 0->1
t=1348 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z1 gather
t=1348 E.19 n_offline 1->2
t=1402 E.20 terminal_state -> terminal_loss
t=858-1402 TERMINAL SEGMENT (last 15 decision turns):
t=858 A0 deposit(target=0,slot=0) -> success +21t [T 8.38 P 1.39 B 10.52]
t=877 A0 process(input_slot=3,station=0) -> started +18t [T 7.93 P 0.64 B 10.31]
t=904 A1 process(input_slot=3,station=0) -> started +26t [T 7.28 P 0.00 B 10.01]
t=944 A0 observe() -> ok +39t [T 6.34 P 0.00 B 9.58]
t=969 A0 deposit(target=0,slot=0) -> success +25t [T 8.72 P 0.00 B 9.29]
t=1004 A1 observe() -> ok +34t [T 7.90 P 0.00 B 8.92]
t=1031 A1 deposit(target=0,slot=0) -> success +27t [T 7.23 P 2.96 B 8.61]
t=1068 A0 move_to(target_zone=1) -> pending +36t [T 6.34 P 1.50 B 8.20]
t=1090 A1 move_to(target_zone=1) -> pending +21t [T 5.82 P 0.64 B 7.96]
t=1116 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=47) [T 5.19 P 0.00 B 7.67]
t=1182 A1 gather(resource_node=8) -> started +65t STALE(arrival_bet,age=91) [T 3.61 P 0.00 B 6.94]
t=1213 A0 observe() -> ok +30t [T 2.89 P 0.00 B 6.61]
t=1247 A1 observe() -> ok +34t [T 2.07 P 0.00 B 6.23]
t=1347 A0 move_to(target_zone=0) -> pending +100t [T 0.00 P 0.00 B 5.12]
t=1373 A1 move_to(target_zone=0) -> pending +25t [T 0.00 P 0.00 B 4.83]
t=877-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=877 A0 process(input_slot=3,station=0) -> started +18t [T 7.93 P 0.64 B 10.31]
t=904 A1 process(input_slot=3,station=0) -> started +26t [T 7.28 P 0.00 B 10.01]
t=969 A0 deposit(target=0,slot=0) -> success +25t [T 8.72 P 0.00 B 9.29]
t=1031 A1 deposit(target=0,slot=0) -> success +27t [T 7.23 P 2.96 B 8.61]
t=1068 A0 move_to(target_zone=1) -> pending +36t [T 6.34 P 1.50 B 8.20]
t=1090 A1 move_to(target_zone=1) -> pending +21t [T 5.82 P 0.64 B 7.96]
t=1116 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=47) [T 5.19 P 0.00 B 7.67]
t=1182 A1 gather(resource_node=8) -> started +65t STALE(arrival_bet,age=91) [T 3.61 P 0.00 B 6.94]
t=1347 A0 move_to(target_zone=0) -> pending +100t [T 0.00 P 0.00 B 5.12]
t=1373 A1 move_to(target_zone=0) -> pending +25t [T 0.00 P 0.00 B 4.83]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:5
t=350-700 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=1050-1400 dispatch=6 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=24-36 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=36 A1 observe() -> ok +12t [T 19.14 P 23.58 B 19.60]
t=52 A0 move_to(target_zone=1) -> pending +16t [T 18.73 P 22.91 B 19.41]
t=71 A1 move_to(target_zone=3) -> pending +18t [T 18.27 P 22.17 B 19.21]
t=93 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=40) [T 17.74 P 21.30 B 18.96]
t=138 A1 gather(resource_node=10) -> started +44t STALE(arrival_bet,age=66) [T 16.66 P 19.53 B 18.47]
t=174 A0 gather(resource_node=7) -> started +35t STALE(ended,age=80) [T 15.80 P 18.11 B 18.07]
t=205 A1 gather(resource_node=10) -> started +30t STALE(ended,age=66) [T 15.06 P 16.89 B 17.73]
t=247 A0 gather(resource_node=7) -> started +41t STALE(ended,age=72) [T 14.05 P 15.24 B 17.26]
t=269 A1 gather(resource_node=10) -> started +21t STALE(ended,age=63) [T 13.52 P 14.37 B 17.02]
t=287 A0 gather(resource_node=7) -> started +17t STALE(ended,age=39) [T 13.09 P 13.66 B 16.82]
t=306 A1 gather(resource_node=10) -> started +18t STALE(ended,age=36) [T 12.63 P 12.92 B 16.61]
t=324 A0 gather(resource_node=7) -> failed_precondition valid=false +17t STALE(ended,age=36) [T 12.20 P 12.21 B 16.41]
t=339 A1 gather(resource_node=10) -> failed_precondition valid=false +14t STALE(ended,age=32) [T 11.84 P 11.62 B 16.25]
t=359 A0 move_to(target_zone=0) -> pending +19t [T 11.36 P 10.83 B 16.03]
t=381 A1 move_to(target_zone=0) -> pending +21t [T 10.83 P 9.96 B 15.78]
t=416 A0 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=56) [T 9.99 P 8.59 B 15.40]
t=442 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=60) [T 9.37 P 7.56 B 15.11]
t=475 A0 observe() -> ok +32t [T 8.60 P 6.30 B 14.76]
t=500 A0 deposit(target=0,slot=0) -> success +25t [T 10.98 P 5.28 B 14.47]
t=528 A1 observe() -> ok +27t [T 10.33 P 4.22 B 14.17]
t=550 A1 deposit(target=0,slot=0) -> success +22t [T 9.78 P 6.31 B 13.92]
t=572 A0 process(input_slot=1,station=0) -> started +21t [T 9.25 P 5.45 B 13.67]
t=590 A1 process(input_slot=1,station=0) -> started +17t [T 8.82 P 4.74 B 13.48]
t=610 A0 observe() -> ok +19t [T 8.36 P 3.99 B 13.27]
t=635 A0 deposit(target=0,slot=0) -> success +25t [T 10.74 P 2.97 B 12.98]
t=661 A1 observe() -> ok +25t [T 10.14 P 1.98 B 12.70]
t=688 A1 deposit(target=0,slot=0) -> success +27t [T 9.46 P 3.88 B 12.39]
t=721 A1 process(input_slot=2,station=0) -> started +32t [T 8.67 P 2.58 B 12.03]
t=746 A0 process(input_slot=2,station=0) -> started +24t [T 8.07 P 1.60 B 11.75]
t=796 A1 observe() -> ok +49t [T 6.90 P 0.00 B 11.21]
t=818 A1 deposit(target=0,slot=0) -> success +22t [T 6.34 P 2.96 B 10.96]
t=837 A0 observe() -> ok +18t [T 5.91 P 2.25 B 10.76]
t=858 A0 deposit(target=0,slot=0) -> success +21t [T 8.38 P 1.39 B 10.52]
t=877 A0 process(input_slot=3,station=0) -> started +18t [T 7.93 P 0.64 B 10.31]
t=904 A1 process(input_slot=3,station=0) -> started +26t [T 7.28 P 0.00 B 10.01]
t=944 A0 observe() -> ok +39t [T 6.34 P 0.00 B 9.58]
t=969 A0 deposit(target=0,slot=0) -> success +25t [T 8.72 P 0.00 B 9.29]
t=1004 A1 observe() -> ok +34t [T 7.90 P 0.00 B 8.92]
t=1031 A1 deposit(target=0,slot=0) -> success +27t [T 7.23 P 2.96 B 8.61]
t=1068 A0 move_to(target_zone=1) -> pending +36t [T 6.34 P 1.50 B 8.20]
t=1090 A1 move_to(target_zone=1) -> pending +21t [T 5.82 P 0.64 B 7.96]
t=1116 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=47) [T 5.19 P 0.00 B 7.67]
t=1182 A1 gather(resource_node=8) -> started +65t STALE(arrival_bet,age=91) [T 3.61 P 0.00 B 6.94]
t=1213 A0 observe() -> ok +30t [T 2.89 P 0.00 B 6.61]
t=1247 A1 observe() -> ok +34t [T 2.07 P 0.00 B 6.23]
t=1347 A0 move_to(target_zone=0) -> pending +100t [T 0.00 P 0.00 B 5.12]
t=1373 A1 move_to(target_zone=0) -> pending +25t [T 0.00 P 0.00 B 4.83]
