## H. HEADER
t=0-1289 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s233_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=233
t=0-1289 outcome=loss survival=1289/3500 realized_gap=43.62 cv=0.42 turns: decision=46 dispatch=27 dispatch_all=27 observe=19 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1289 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.055 censored=False infra_excluded=False
t=0-1289 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1289 digest_version=1.1 est_tokens=2534 compressed=none warnings=0

## M. BUFFER MILESTONES
t=32 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=339 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=696 20% T=6.3/30 P=0.0/30(OFF) B=12.3/30 I=90.8
t=1034 30% T=4.2/30 P=1.9/30 B=8.6/30 I=67.3
t=537 thermal first < 25% of max (7.11/30)
t=1108 thermal first < 10% of max (2.41/30)
t=460 power first < 25% of max (6.89/30)
t=565 power first < 10% of max (2.76/30)
t=1133 biofilter first < 25% of max (7.49/30)
t=1229-1289 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=638-714 power OFFLINE 76t | at onset: A0 Z0 process:success, A1 Z0 process
t=801-875 power OFFLINE 74t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=966-1006 power OFFLINE 40t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=1108-1289 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=638 integrity first < 100 (99.55)
t=1289 integrity floor 0.00
t=1289 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=95-1033 A0.C1 Z0>Z1 17t | gather x3 node7x3 ore 15u | >Z0 28t | process x3 | deposit x3 thermal [T 4.7->5.8] | idle 874t in 11 spans (long: t=110-150,t=154-280,t=284-364,t=368-459,t=475-536,t=542-659,t=660-736,t=742-800,t=801-899,t=905-965,t=966-1033) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=1034-1289 A0.C2 Z0>Z1 21t | gather x1 node7 ore 5u | >Z0 33t | idle 175t in 2 spans (long: t=1049-1107,t=1111-1228) | turns: 3 dispatch, 3 observe, 0 clock, 0 fail
t=0-1289 A0 SUMMARY cycles=2 slots/trip={1: 1, 3: 1} lane_mix={'thermal': 4} mean_cycle=596t idle=1049t (81.4% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 4, 'process': 3, 'deposit': 3}
t=112-1054 A1.C1 Z0>Z3 39t | gather x3 node10x3 cryo 10u | >Z0 32t | process x3 | deposit x3 power [P 0.0->3.0] | idle 886t in 11 spans (long: t=123-187,t=191-320,t=324-411,t=415-487,t=499-611,t=617-713,t=714-756,t=762-874,t=875-927,t=933-1005,t=1006-1054) | turns: 11 dispatch, 6 observe, 0 clock, 0 fail
t=1055-1289 A1.C2 Z0>Z3 20t | gather x1 node10 cryo | idle 89t in 1 spans (long: t=1066-1155) | turns: 2 dispatch, 1 observe, 0 clock, 0 fail
t=0-1289 A1 SUMMARY cycles=2 slots/trip={1: 1, 3: 1} lane_mix={'power': 4} mean_cycle=588t idle=975t (75.6% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 3, 'gather': 4, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=39 max=63 over 46 turns
t=0 E.2 STALE-basis dispatches: 3/27 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 2; failed among stale: 0; basis age p50=75 max=75 ticks). Per-dispatch flags are in the step list.
t=638-714 E.3 integrity 100.0->88.3 over 4 steps (declining)
t=638 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=638 E.5 n_offline 0->1
t=714 E.6 power back ONLINE (offline since t=638)
t=714 E.7 n_offline 1->0
t=801-875 E.8 integrity 88.3->75.5 over 3 steps (declining)
t=801 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=801 E.10 n_offline 0->1
t=875 E.11 power back ONLINE (offline since t=801)
t=875 E.12 n_offline 1->0
t=966-1006 E.13 integrity 75.5->67.3 over 3 steps (declining)
t=966 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=966 E.15 n_offline 0->1
t=1006 E.16 power back ONLINE (offline since t=966)
t=1006 E.17 n_offline 1->0
t=1108-1289 E.18 integrity 67.3->0.0 over 7 steps (declining)
t=1108 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1108 E.20 n_offline 0->1
t=1229 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1229 E.22 n_offline 1->2
t=1294 E.23 terminal_state -> terminal_loss
t=899-1289 TERMINAL SEGMENT (last 15 decision turns):
t=899 A0 process(input_slot=2,station=0) -> started +24t [T 4.40 P 1.98 B 10.06]
t=927 A1 process(input_slot=2,station=0) -> started +27t [T 3.73 P 0.87 B 9.76]
t=947 A0 observe() -> ok +19t [T 3.27 P 0.13 B 9.55]
t=965 A0 deposit(target=0,slot=0) -> success +18t [T 5.82 P 0.00 B 9.34]
t=987 A1 observe() -> ok +21t [T 5.31 P 0.00 B 9.10]
t=1005 A1 deposit(target=0,slot=0) -> success +18t [T 4.86 P 2.96 B 8.89]
t=1033 A0 move_to(target_zone=1) -> pending +27t [T 4.18 P 1.86 B 8.58]
t=1054 A1 move_to(target_zone=3) -> pending +20t [T 3.68 P 1.03 B 8.35]
t=1075 A0 observe() -> ok +20t [T 3.20 P 0.24 B 8.13]
t=1107 A0 gather(resource_node=7) -> started +32t [T 2.41 P 0.00 B 7.77]
t=1133 A1 observe() -> ok +25t [T 1.81 P 0.00 B 7.49]
t=1155 A1 gather(resource_node=10) -> started +22t [T 1.26 P 0.00 B 7.24]
t=1189 A0 observe() -> ok +33t [T 0.46 P 0.00 B 6.87]
t=1228 A0 move_to(target_zone=0) -> pending +39t [T 0.00 P 0.00 B 6.43]
t=1262 A0 observe() -> ok +33t [T 0.00 P 0.00 B 6.07]
t=874-1289 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=874 A1 deposit(target=0,slot=0) -> success +26t [T 5.00 P 2.96 B 10.34]
t=899 A0 process(input_slot=2,station=0) -> started +24t [T 4.40 P 1.98 B 10.06]
t=927 A1 process(input_slot=2,station=0) -> started +27t [T 3.73 P 0.87 B 9.76]
t=965 A0 deposit(target=0,slot=0) -> success +18t [T 5.82 P 0.00 B 9.34]
t=1005 A1 deposit(target=0,slot=0) -> success +18t [T 4.86 P 2.96 B 8.89]
t=1033 A0 move_to(target_zone=1) -> pending +27t [T 4.18 P 1.86 B 8.58]
t=1054 A1 move_to(target_zone=3) -> pending +20t [T 3.68 P 1.03 B 8.35]
t=1107 A0 gather(resource_node=7) -> started +32t [T 2.41 P 0.00 B 7.77]
t=1155 A1 gather(resource_node=10) -> started +22t [T 1.26 P 0.00 B 7.24]
t=1228 A0 move_to(target_zone=0) -> pending +39t [T 0.00 P 0.00 B 6.43]

## C. CONTROLLER TURN USE
t=0-350 dispatch=6 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=350-700 dispatch=7 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1050-1400 dispatch=4 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:2
t=32-55 longest consecutive observe run: 2 turns, 23 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=32 A0 observe() -> ok +31t [T 19.23 P 23.74 B 19.65]
t=55 A1 observe() -> ok +23t [T 18.68 P 22.84 B 19.39]
t=94 A0 move_to(target_zone=1) -> pending +39t [T 17.72 P 21.26 B 18.95]
t=111 A1 move_to(target_zone=3) -> pending +16t [T 17.31 P 20.59 B 18.76]
t=150 A0 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=55) [T 16.38 P 19.06 B 18.33]
t=187 A1 gather(resource_node=10) -> started +36t STALE(arrival_bet,age=75) [T 15.49 P 17.60 B 17.92]
t=251 A0 observe() -> ok +63t [T 13.98 P 15.12 B 17.23]
t=280 A0 gather(resource_node=7) -> started +29t [T 13.26 P 13.94 B 16.90]
t=304 A1 observe() -> ok +23t [T 12.70 P 13.03 B 16.64]
t=320 A1 gather(resource_node=10) -> started +16t [T 12.30 P 12.37 B 16.46]
t=339 A0 observe() -> ok +18t [T 11.86 P 11.66 B 16.26]
t=364 A0 gather(resource_node=7) -> started +25t [T 11.24 P 10.63 B 15.97]
t=388 A1 observe() -> ok +23t [T 10.69 P 9.73 B 15.72]
t=411 A1 gather(resource_node=10) -> started +23t [T 10.11 P 8.78 B 15.45]
t=438 A0 observe() -> ok +26t [T 9.49 P 7.76 B 15.16]
t=459 A0 move_to(target_zone=0) -> pending +21t [T 8.96 P 6.89 B 14.92]
t=487 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=75) [T 8.29 P 5.79 B 14.61]
t=520 A0 observe() -> ok +32t [T 7.52 P 4.53 B 14.26]
t=536 A0 process(input_slot=0,station=0) -> started +16t [T 7.11 P 3.86 B 14.07]
t=565 A1 observe() -> ok +28t [T 6.44 P 2.76 B 13.76]
t=611 A1 process(input_slot=0,station=0) -> started +46t [T 5.31 P 0.91 B 13.24]
t=638 A0 observe() -> ok +26t [T 4.69 P 0.00 B 12.96]
t=659 A0 deposit(target=0,slot=3) -> success +21t [T 7.16 P 0.00 B 12.71]
t=696 A1 observe() -> ok +36t [T 6.30 P 0.00 B 12.32]
t=713 A1 deposit(target=0,slot=3) -> success +17t [T 5.86 P 2.96 B 12.12]
t=736 A0 process(input_slot=1,station=0) -> started +22t [T 5.31 P 2.06 B 11.86]
t=756 A1 process(input_slot=1,station=0) -> started +19t [T 4.83 P 1.27 B 11.64]
t=777 A0 observe() -> ok +20t [T 4.35 P 0.48 B 11.42]
t=800 A0 deposit(target=0,slot=0) -> success +23t [T 6.78 P 0.00 B 11.16]
t=848 A1 observe() -> ok +47t [T 5.65 P 0.00 B 10.64]
t=874 A1 deposit(target=0,slot=0) -> success +26t [T 5.00 P 2.96 B 10.34]
t=899 A0 process(input_slot=2,station=0) -> started +24t [T 4.40 P 1.98 B 10.06]
t=927 A1 process(input_slot=2,station=0) -> started +27t [T 3.73 P 0.87 B 9.76]
t=947 A0 observe() -> ok +19t [T 3.27 P 0.13 B 9.55]
t=965 A0 deposit(target=0,slot=0) -> success +18t [T 5.82 P 0.00 B 9.34]
t=987 A1 observe() -> ok +21t [T 5.31 P 0.00 B 9.10]
t=1005 A1 deposit(target=0,slot=0) -> success +18t [T 4.86 P 2.96 B 8.89]
t=1033 A0 move_to(target_zone=1) -> pending +27t [T 4.18 P 1.86 B 8.58]
t=1054 A1 move_to(target_zone=3) -> pending +20t [T 3.68 P 1.03 B 8.35]
t=1075 A0 observe() -> ok +20t [T 3.20 P 0.24 B 8.13]
t=1107 A0 gather(resource_node=7) -> started +32t [T 2.41 P 0.00 B 7.77]
t=1133 A1 observe() -> ok +25t [T 1.81 P 0.00 B 7.49]
t=1155 A1 gather(resource_node=10) -> started +22t [T 1.26 P 0.00 B 7.24]
t=1189 A0 observe() -> ok +33t [T 0.46 P 0.00 B 6.87]
t=1228 A0 move_to(target_zone=0) -> pending +39t [T 0.00 P 0.00 B 6.43]
t=1262 A0 observe() -> ok +33t [T 0.00 P 0.00 B 6.07]
