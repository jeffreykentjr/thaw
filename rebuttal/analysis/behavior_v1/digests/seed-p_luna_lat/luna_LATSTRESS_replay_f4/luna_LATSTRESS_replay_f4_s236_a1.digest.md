## H. HEADER
t=0-1327 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s236_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=236
t=0-1327 outcome=loss survival=1327/3500 realized_gap=41.30 cv=0.45 turns: decision=43 dispatch=31 dispatch_all=31 observe=12 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1327 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/7/7/7 cost_usd=0.050 censored=False infra_excluded=False
t=0-1327 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1327 digest_version=1.1 est_tokens=2561 compressed=none warnings=0

## M. BUFFER MILESTONES
t=27 0% T=19.4/30 P=23.9/30 B=19.7/30 I=100.0
t=335 10% T=12.0/30 P=11.8/30 B=16.3/30 I=100.0
t=685 20% T=9.6/30 P=4.0/30 B=12.4/30 I=100.0
t=1025 30% T=4.4/30 P=0.0/30(OFF) B=8.7/30 I=64.3
t=771 thermal first < 25% of max (7.50/30)
t=1088 thermal first < 10% of max (2.89/30)
t=552 power first < 25% of max (6.27/30)
t=735 power first < 10% of max (2.07/30)
t=1153 biofilter first < 25% of max (7.27/30)
t=1219-1327 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 process:success
t=822-1244 power OFFLINE 422t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1327 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=822 integrity first < 100 (94.75)
t=1327 integrity floor 0.00
t=1327 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=61-938 A0.C1 Z0>Z1 31t | gather x3 node7x3 ore 10u | >Z0 18t | process x3 | deposit x3 thermal [T 10.0->9.3] | idle 813t in 11 spans (long: t=76-109,t=113-180,t=184-269,t=273-316,t=359-446,t=447-551,t=557-684,t=685-734,t=740-821,t=822-938) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=939-1268 A0.C2 Z0>Z1 35t | gather x1 node8 xeno | >Z0 26t | process x1 | deposit x1 biofilter [B 7.3->8.8] | idle 282t in 5 spans (long: t=954-999,t=1040-1087,t=1098-1194,t=1195-1268) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1269-1327 A0.C3 Z0>Z1 31t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1327 A0 SUMMARY cycles=3 slots/trip={0: 1, 1: 1, 3: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=421t idle=1095t (82.5% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 5, 'gather': 4, 'process': 4, 'deposit': 4}
t=92-884 A1.C1 Z0>Z3 18t | gather x2 node10x2 cryo 5u | >Z0 20t | process x2 | deposit x2 power [P 10.2->7.5] | idle 747t in 8 spans (long: t=103-134,t=138-218,t=222-296,t=308-334,t=340-393,t=394-498,t=504-595,t=596-884) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=885-1299 A1.C2 Z0>Z3 54t | gather x1 node10 cryo | >Z0 37t | process x1 | deposit x1 power [P 0.0->3.0] | idle 375t in 5 spans (long: t=896-973,t=977-1050,t=1062-1120,t=1131-1243,t=1244-1299) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1300-1327 A1.C3 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1327 A1 SUMMARY cycles=3 slots/trip={0: 1, 1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=411t idle=1122t (84.6% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 5, 'gather': 3, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=51 max=62 over 43 turns
t=0 E.2 STALE-basis dispatches: 12/31 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 8; failed among stale: 0; basis age p50=48 max=88 ticks). Per-dispatch flags are in the step list.
t=822-1327 E.3 integrity 100.0->0.0 over 16 steps (declining)
t=822 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=822 E.5 n_offline 0->1
t=1219 E.6 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=1219 E.7 n_offline 1->2
t=1244 E.8 power back ONLINE (offline since t=822)
t=1244 E.9 n_offline 2->1
t=1327 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=1329 E.11 terminal_state -> terminal_loss
t=821-1327 TERMINAL SEGMENT (last 15 decision turns):
t=821 A0 deposit(target=0,slot=0) -> success +50t [T 9.27 P 0.00 B 10.93]
t=884 A1 move_to(target_zone=3) -> pending +62t [T 7.76 P 0.00 B 10.23]
t=938 A0 move_to(target_zone=1) -> pending +53t [T 6.46 P 0.00 B 9.63]
t=973 A1 gather(resource_node=10) -> started +34t STALE(arrival_bet,age=88) [T 5.62 P 0.00 B 9.25]
t=999 A0 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=60) [T 5.00 P 0.00 B 8.96]
t=1024 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 4.40 P 0.00 B 8.68]
t=1050 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=76) [T 3.78 P 0.00 B 8.40]
t=1087 A0 process(input_slot=0,station=0) -> started +36t STALE(arrival_bet,age=62) [T 2.89 P 0.00 B 7.99]
t=1120 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=69) [T 2.10 P 0.00 B 7.62]
t=1153 A0 observe() -> ok +32t [T 1.33 P 0.00 B 7.27]
t=1194 A0 deposit(target=0,slot=1) -> success +41t [T 0.32 P 0.00 B 8.81]
t=1219 A1 observe() -> ok +24t [T 0.00 P 0.00 B 8.54]
t=1243 A1 deposit(target=0,slot=1) -> success +24t [T 0.00 P 2.96 B 8.27]
t=1268 A0 move_to(target_zone=1) -> pending +24t [T 0.00 P 1.98 B 7.99]
t=1299 A1 move_to(target_zone=1) -> pending +30t [T 0.00 P 0.76 B 7.65]
t=973-1327 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=973 A1 gather(resource_node=10) -> started +34t STALE(arrival_bet,age=88) [T 5.62 P 0.00 B 9.25]
t=999 A0 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=60) [T 5.00 P 0.00 B 8.96]
t=1024 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 4.40 P 0.00 B 8.68]
t=1050 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=76) [T 3.78 P 0.00 B 8.40]
t=1087 A0 process(input_slot=0,station=0) -> started +36t STALE(arrival_bet,age=62) [T 2.89 P 0.00 B 7.99]
t=1120 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=69) [T 2.10 P 0.00 B 7.62]
t=1194 A0 deposit(target=0,slot=1) -> success +41t [T 0.32 P 0.00 B 8.81]
t=1243 A1 deposit(target=0,slot=1) -> success +24t [T 0.00 P 2.96 B 8.27]
t=1268 A0 move_to(target_zone=1) -> pending +24t [T 0.00 P 1.98 B 7.99]
t=1299 A1 move_to(target_zone=1) -> pending +30t [T 0.00 P 0.76 B 7.65]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=350-700 dispatch=7 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=7 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:2
t=1050-1400 dispatch=7 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:4
t=27-39 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=27 A0 observe() -> ok +26t [T 19.35 P 23.94 B 19.70]
t=39 A1 observe() -> ok +12t [T 19.06 P 23.46 B 19.57]
t=60 A0 move_to(target_zone=1) -> pending +21t [T 18.54 P 22.60 B 19.33]
t=91 A1 move_to(target_zone=3) -> pending +30t [T 17.79 P 21.38 B 18.98]
t=109 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=48) [T 17.36 P 20.67 B 18.79]
t=134 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=42) [T 16.76 P 19.69 B 18.51]
t=163 A0 observe() -> ok +28t [T 16.09 P 18.58 B 18.20]
t=180 A0 gather(resource_node=7) -> started +17t [T 15.66 P 17.88 B 18.00]
t=197 A1 observe() -> ok +16t [T 15.27 P 17.25 B 17.83]
t=218 A1 gather(resource_node=10) -> started +21t [T 14.74 P 16.38 B 17.58]
t=239 A0 observe() -> ok +20t [T 14.26 P 15.59 B 17.36]
t=269 A0 gather(resource_node=7) -> started +30t [T 13.52 P 14.37 B 17.02]
t=296 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=77) [T 12.87 P 13.31 B 16.72]
t=316 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=46) [T 12.39 P 12.52 B 16.50]
t=334 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=37) [T 11.96 P 11.81 B 16.30]
t=353 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=36) [T 11.50 P 11.07 B 16.09]
t=375 A1 observe() -> ok +21t [T 11.00 P 10.24 B 15.86]
t=393 A1 deposit(target=0,slot=2) -> success +18t [T 10.54 P 12.49 B 15.65]
t=418 A0 observe() -> ok +24t [T 9.97 P 11.55 B 15.39]
t=446 A0 deposit(target=0,slot=3) -> success +28t [T 12.27 P 10.41 B 15.07]
t=498 A1 process(input_slot=1,station=0) -> started +51t [T 11.02 P 8.36 B 14.49]
t=551 A0 process(input_slot=1,station=0) -> started +52t [T 9.75 P 6.27 B 13.91]
t=575 A1 observe() -> ok +23t [T 9.20 P 5.37 B 13.65]
t=595 A1 deposit(target=0,slot=0) -> success +20t [T 8.70 P 7.54 B 13.42]
t=629 A0 observe() -> ok +33t [T 7.90 P 6.24 B 13.06]
t=684 A0 deposit(target=0,slot=0) -> success +55t [T 9.56 P 4.04 B 12.44]
t=734 A0 process(input_slot=2,station=0) -> started +49t [T 8.36 P 2.07 B 11.89]
t=771 A0 observe() -> ok +36t [T 7.50 P 0.65 B 11.49]
t=821 A0 deposit(target=0,slot=0) -> success +50t [T 9.27 P 0.00 B 10.93]
t=884 A1 move_to(target_zone=3) -> pending +62t [T 7.76 P 0.00 B 10.23]
t=938 A0 move_to(target_zone=1) -> pending +53t [T 6.46 P 0.00 B 9.63]
t=973 A1 gather(resource_node=10) -> started +34t STALE(arrival_bet,age=88) [T 5.62 P 0.00 B 9.25]
t=999 A0 gather(resource_node=8) -> started +25t STALE(arrival_bet,age=60) [T 5.00 P 0.00 B 8.96]
t=1024 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=24) [T 4.40 P 0.00 B 8.68]
t=1050 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=76) [T 3.78 P 0.00 B 8.40]
t=1087 A0 process(input_slot=0,station=0) -> started +36t STALE(arrival_bet,age=62) [T 2.89 P 0.00 B 7.99]
t=1120 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=69) [T 2.10 P 0.00 B 7.62]
t=1153 A0 observe() -> ok +32t [T 1.33 P 0.00 B 7.27]
t=1194 A0 deposit(target=0,slot=1) -> success +41t [T 0.32 P 0.00 B 8.81]
t=1219 A1 observe() -> ok +24t [T 0.00 P 0.00 B 8.54]
t=1243 A1 deposit(target=0,slot=1) -> success +24t [T 0.00 P 2.96 B 8.27]
t=1268 A0 move_to(target_zone=1) -> pending +24t [T 0.00 P 1.98 B 7.99]
t=1299 A1 move_to(target_zone=1) -> pending +30t [T 0.00 P 0.76 B 7.65]
