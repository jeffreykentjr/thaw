## H. HEADER
t=0-1176 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s220_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=220
t=0-1176 outcome=loss survival=1176/3500 realized_gap=46.04 cv=0.60 turns: decision=44 dispatch=25 dispatch_all=25 observe=19 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1176 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.051 censored=False infra_excluded=False
t=0-1176 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1176 digest_version=1.1 est_tokens=2243 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=346 10% T=14.7/30 P=11.4/30 B=16.2/30 I=100.0
t=695 20% T=9.3/30 P=3.6/30 B=12.3/30 I=100.0
t=1006 30% T=1.9/30 P=0.0/30(OFF) B=10.9/30 I=67.1
t=831 thermal first < 25% of max (6.06/30)
t=983 thermal first < 10% of max (2.41/30)
t=459 power first < 25% of max (6.93/30)
t=757 power first < 10% of max (1.20/30)
t=1111-1176 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=831-1176 power OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z3 move:success
t=831 integrity first < 100 (93.40)
t=1176 integrity floor 0.00
t=1176 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-584 A0.C1 Z0>Z1 28t | gather x2 node7x2 ore 10u | >Z0 23t | process x2 | deposit x2 thermal [T 12.1->15.5] | idle 477t in 8 spans (long: t=69-95,t=99-146,t=150-252,t=268-309,t=315-345,t=368-436,t=437-584) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=585-1176 A0.C2 Z0>Z1 21t | gather x1 node8 xeno 5u | >Z0 74t | process x1 | deposit x1 biofilter [B 9.1->10.9] | idle 374t in 4 spans (long: t=600-669,t=673-756,t=772-956,t=967-1005) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=0-1176 A0 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'thermal': 2, 'biofilter': 1} mean_cycle=560t idle=851t (72.4% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 3, 'process': 3, 'deposit': 3}
t=66-605 A1.C1 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 19t | process x2 | deposit x2 power [P 6.9->8.9] | idle 494t in 8 spans (long: t=77-110,t=114-211,t=215-275,t=287-396,t=402-474,t=504-560,t=561-605) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=606-1176 A1.C2 Z0>Z3 45t | gather x1 node10 cryo 5u | >Z0 27t | process x1 | idle 525t in 3 spans (long: t=617-865,t=869-1110,t=1122-1158) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1176 A1 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=554t idle=1019t (86.6% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 3, 'process': 3, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=51 max=74 over 44 turns
t=0 E.2 STALE-basis dispatches: 2/25 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=44 max=63 ticks). Per-dispatch flags are in the step list.
t=831-1176 E.3 integrity 100.0->0.0 over 11 steps (declining)
t=831 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z3 move:success
t=831 E.5 n_offline 0->1
t=1111 E.6 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=1111 E.7 n_offline 1->2
t=1179 E.8 terminal_state -> terminal_loss
t=605-1176 TERMINAL SEGMENT (last 15 decision turns):
t=605 A1 move_to(target_zone=3) -> pending +20t [T 11.46 P 7.15 B 13.31]
t=651 A0 observe() -> ok +45t [T 10.38 P 5.38 B 12.81]
t=669 A0 gather(resource_node=8) -> started +18t [T 9.92 P 4.63 B 12.60]
t=695 A0 observe() -> ok +25t [T 9.32 P 3.64 B 12.33]
t=756 A0 move_to(target_zone=0) -> pending +61t [T 7.83 P 1.20 B 11.64]
t=831 A1 observe() -> ok +74t [T 6.06 P 0.00 B 10.83]
t=865 A1 gather(resource_node=10) -> started +34t [T 5.22 P 0.00 B 10.44]
t=917 A0 observe() -> ok +51t [T 3.99 P 0.00 B 9.88]
t=956 A0 process(input_slot=0,station=0) -> started +39t [T 3.03 P 0.00 B 9.43]
t=983 A0 observe() -> ok +26t [T 2.41 P 0.00 B 9.15]
t=1005 A0 deposit(target=0,slot=1) -> success +22t [T 1.86 P 0.00 B 10.89]
t=1058 A1 observe() -> ok +52t [T 0.61 P 0.00 B 10.32]
t=1110 A1 move_to(target_zone=0) -> pending +52t [T 0.00 P 0.00 B 9.73]
t=1138 A1 observe() -> ok +27t [T 0.00 P 0.00 B 9.44]
t=1158 A1 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 9.20]
t=560-1176 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=560 A1 deposit(target=0,slot=0) -> success +18t [T 12.54 P 8.92 B 13.81]
t=584 A0 move_to(target_zone=1) -> pending +23t [T 11.96 P 7.97 B 13.54]
t=605 A1 move_to(target_zone=3) -> pending +20t [T 11.46 P 7.15 B 13.31]
t=669 A0 gather(resource_node=8) -> started +18t [T 9.92 P 4.63 B 12.60]
t=756 A0 move_to(target_zone=0) -> pending +61t [T 7.83 P 1.20 B 11.64]
t=865 A1 gather(resource_node=10) -> started +34t [T 5.22 P 0.00 B 10.44]
t=956 A0 process(input_slot=0,station=0) -> started +39t [T 3.03 P 0.00 B 9.43]
t=1005 A0 deposit(target=0,slot=1) -> success +22t [T 1.86 P 0.00 B 10.89]
t=1110 A1 move_to(target_zone=0) -> pending +52t [T 0.00 P 0.00 B 9.73]
t=1158 A1 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 9.20]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=350-700 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:5
t=700-1050 dispatch=4 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:1
t=1050-1400 dispatch=2 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:2
t=23-37 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.45 P 24.09 B 19.75]
t=37 A1 observe() -> ok +14t [T 19.11 P 23.54 B 19.59]
t=53 A0 move_to(target_zone=1) -> pending +16t [T 18.70 P 22.87 B 19.40]
t=65 A1 move_to(target_zone=3) -> pending +11t [T 18.42 P 22.40 B 19.27]
t=82 A0 observe() -> ok +16t [T 18.03 P 21.77 B 19.09]
t=95 A0 gather(resource_node=7) -> started +13t [T 17.70 P 21.22 B 18.94]
t=110 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=44) [T 17.34 P 20.63 B 18.77]
t=132 A0 observe() -> ok +21t [T 16.83 P 19.80 B 18.54]
t=146 A0 gather(resource_node=7) -> started +14t [T 16.47 P 19.21 B 18.38]
t=168 A1 observe() -> ok +21t [T 15.97 P 18.39 B 18.15]
t=211 A1 gather(resource_node=10) -> started +43t [T 14.91 P 16.66 B 17.66]
t=233 A0 observe() -> ok +21t [T 14.41 P 15.83 B 17.43]
t=252 A0 move_to(target_zone=0) -> pending +19t [T 13.93 P 15.04 B 17.21]
t=275 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=63) [T 13.38 P 14.14 B 16.95]
t=295 A0 observe() -> ok +19t [T 12.92 P 13.39 B 16.74]
t=309 A0 process(input_slot=0,station=0) -> started +14t [T 12.56 P 12.80 B 16.58]
t=328 A0 observe() -> ok +18t [T 12.13 P 12.09 B 16.38]
t=345 A0 deposit(target=0,slot=2) -> success +17t [T 14.70 P 11.38 B 16.18]
t=362 A0 process(input_slot=1,station=0) -> started +16t [T 14.29 P 10.71 B 15.99]
t=380 A1 observe() -> ok +17t [T 13.88 P 10.04 B 15.80]
t=396 A1 process(input_slot=0,station=0) -> started +16t [T 13.47 P 9.37 B 15.62]
t=419 A0 observe() -> ok +22t [T 12.94 P 8.51 B 15.37]
t=436 A0 deposit(target=0,slot=0) -> success +17t [T 15.51 P 7.80 B 15.18]
t=459 A1 observe() -> ok +22t [T 14.98 P 6.93 B 14.93]
t=474 A1 deposit(target=0,slot=2) -> success +15t [T 14.60 P 9.30 B 14.76]
t=498 A1 process(input_slot=1,station=0) -> started +23t [T 14.02 P 8.36 B 14.49]
t=542 A1 observe() -> ok +43t [T 12.99 P 6.67 B 14.02]
t=560 A1 deposit(target=0,slot=0) -> success +18t [T 12.54 P 8.92 B 13.81]
t=584 A0 move_to(target_zone=1) -> pending +23t [T 11.96 P 7.97 B 13.54]
t=605 A1 move_to(target_zone=3) -> pending +20t [T 11.46 P 7.15 B 13.31]
t=651 A0 observe() -> ok +45t [T 10.38 P 5.38 B 12.81]
t=669 A0 gather(resource_node=8) -> started +18t [T 9.92 P 4.63 B 12.60]
t=695 A0 observe() -> ok +25t [T 9.32 P 3.64 B 12.33]
t=756 A0 move_to(target_zone=0) -> pending +61t [T 7.83 P 1.20 B 11.64]
t=831 A1 observe() -> ok +74t [T 6.06 P 0.00 B 10.83]
t=865 A1 gather(resource_node=10) -> started +34t [T 5.22 P 0.00 B 10.44]
t=917 A0 observe() -> ok +51t [T 3.99 P 0.00 B 9.88]
t=956 A0 process(input_slot=0,station=0) -> started +39t [T 3.03 P 0.00 B 9.43]
t=983 A0 observe() -> ok +26t [T 2.41 P 0.00 B 9.15]
t=1005 A0 deposit(target=0,slot=1) -> success +22t [T 1.86 P 0.00 B 10.89]
t=1058 A1 observe() -> ok +52t [T 0.61 P 0.00 B 10.32]
t=1110 A1 move_to(target_zone=0) -> pending +52t [T 0.00 P 0.00 B 9.73]
t=1138 A1 observe() -> ok +27t [T 0.00 P 0.00 B 9.44]
t=1158 A1 process(input_slot=0,station=0) -> started +20t [T 0.00 P 0.00 B 9.20]
