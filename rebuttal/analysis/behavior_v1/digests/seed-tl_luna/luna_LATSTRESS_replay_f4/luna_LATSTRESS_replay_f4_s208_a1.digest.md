## H. HEADER
t=0-1327 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s208_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=208
t=0-1327 outcome=loss survival=1327/3500 realized_gap=39.84 cv=0.57 turns: decision=52 dispatch=32 dispatch_all=32 observe=20 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1327 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.067 censored=False infra_excluded=False
t=0-1327 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1327 digest_version=1.1 est_tokens=2647 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=339 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=685 20% T=6.6/30 P=4.0/30 B=12.4/30 I=100.0
t=1042 30% T=4.0/30 P=0.0/30(OFF) B=8.5/30 I=61.7
t=650 thermal first < 25% of max (7.40/30)
t=1175 thermal first < 10% of max (0.80/30)
t=532 power first < 25% of max (7.06/30)
t=650 power first < 10% of max (2.42/30)
t=1175 biofilter first < 25% of max (7.03/30)
t=1211-1327 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 process:success
t=800-1236 power OFFLINE 436t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1317-1327 power OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 Z0 deposit
t=800 integrity first < 100 (98.05)
t=1327 integrity floor 0.00
t=1327 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=61-436 A0.C1 Z0>Z1 29t | gather x2 node7x2 ore 5u | >Z0 17t | process x1 | deposit x1 thermal [T 11.9->14.4] | idle 329t in 6 spans (long: t=76-107,t=111-189,t=193-226,t=242-289,t=295-358,t=359-436) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=437-844 A0.C2 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 18t | process x2 | deposit x2 thermal [T 6.2->9.8] | idle 358t in 7 spans (long: t=452-531,t=535-568,t=584-649,t=655-726,t=727-755,t=761-799,t=800-844) | turns: 7 dispatch, 4 observe, 0 clock, 0 fail
t=845-1327 A0.C3 Z0>Z1 36t | gather x1 node7 ore | >Z0 24t | process x1 | idle 415t in 3 spans (long: t=860-961,t=965-1041,t=1057-1295) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1327 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 4} mean_cycle=421t idle=1102t (83.0% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 6, 'gather': 4, 'process': 4, 'deposit': 3}
t=74-419 A1.C1 Z0>Z3 16t | gather x1 node10 cryo 5u | >Z0 17t | process x1 | deposit x1 power [P 10.2->12.6] | idle 311t in 5 spans (long: t=85-132,t=136-243,t=255-311,t=317-391,t=392-419) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=420-821 A1.C2 Z0>Z3 17t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 1.7->4.0] | idle 367t in 5 spans (long: t=431-488,t=492-551,t=563-603,t=609-684,t=685-821) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=822-1327 A1.C3 Z0>Z3 23t | gather x1 node10 cryo | >Z0 28t | process x1 | deposit x1 power [P 0.0->3.0] | idle 375t in 4 spans (long: t=833-920,t=924-1013,t=1025-1174,t=1185-1235) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=0-1327 A1 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 3} mean_cycle=417t idle=1053t (79.4% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 6, 'gather': 3, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=36 max=108 over 52 turns
t=0 E.2 STALE-basis dispatches: 8/32 dispatch turns (basis action already ended: 5; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=62 max=116 ticks). Per-dispatch flags are in the step list.
t=800-1327 E.3 integrity 100.0->0.0 over 16 steps (declining)
t=800 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=800 E.5 n_offline 0->1
t=1211 E.6 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:success
t=1211 E.7 n_offline 1->2
t=1236 E.8 power back ONLINE (offline since t=800)
t=1236 E.9 n_offline 2->1
t=1317 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1317 E.11 n_offline 1->2
t=1337 E.12 terminal_state -> terminal_loss
t=799-1327 TERMINAL SEGMENT (last 15 decision turns):
t=799 A0 deposit(target=0,slot=0) -> success +19t [T 9.80 P 0.00 B 11.17]
t=821 A1 move_to(target_zone=3) -> pending +21t [T 9.27 P 0.00 B 10.93]
t=844 A0 move_to(target_zone=1) -> pending +22t [T 8.72 P 0.00 B 10.67]
t=881 A1 observe() -> ok +36t [T 7.86 P 0.00 B 10.27]
t=920 A1 gather(resource_node=10) -> started +39t [T 6.90 P 0.00 B 9.83]
t=961 A0 gather(resource_node=7) -> started +40t STALE(arrival_bet,age=116) [T 5.91 P 0.00 B 9.38]
t=1013 A1 move_to(target_zone=0) -> pending +51t STALE(ended,age=92) [T 4.66 P 0.00 B 8.81]
t=1041 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=79) [T 3.99 P 0.00 B 8.50]
t=1066 A1 observe() -> ok +24t [T 3.42 P 0.00 B 8.23]
t=1174 A1 process(input_slot=0,station=0) -> started +108t [T 0.80 P 0.00 B 7.03]
t=1211 A1 observe() -> ok +36t [T 0.00 P 0.00 B 6.63]
t=1235 A1 deposit(target=0,slot=1) -> success +24t [T 0.00 P 2.96 B 6.35]
t=1272 A0 observe() -> ok +36t [T 0.00 P 1.54 B 5.96]
t=1295 A0 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.60 B 5.69]
t=1317 A0 observe() -> ok +21t [T 0.00 P 0.00 B 5.46]
t=799-1327 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=799 A0 deposit(target=0,slot=0) -> success +19t [T 9.80 P 0.00 B 11.17]
t=821 A1 move_to(target_zone=3) -> pending +21t [T 9.27 P 0.00 B 10.93]
t=844 A0 move_to(target_zone=1) -> pending +22t [T 8.72 P 0.00 B 10.67]
t=920 A1 gather(resource_node=10) -> started +39t [T 6.90 P 0.00 B 9.83]
t=961 A0 gather(resource_node=7) -> started +40t STALE(arrival_bet,age=116) [T 5.91 P 0.00 B 9.38]
t=1013 A1 move_to(target_zone=0) -> pending +51t STALE(ended,age=92) [T 4.66 P 0.00 B 8.81]
t=1041 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=79) [T 3.99 P 0.00 B 8.50]
t=1174 A1 process(input_slot=0,station=0) -> started +108t [T 0.80 P 0.00 B 7.03]
t=1235 A1 deposit(target=0,slot=1) -> success +24t [T 0.00 P 2.96 B 6.35]
t=1295 A0 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.60 B 5.69]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=11 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:6
t=700-1050 dispatch=9 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:3
t=1050-1400 dispatch=3 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:2
t=25-38 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=38 A1 observe() -> ok +13t [T 19.09 P 23.50 B 19.58]
t=60 A0 move_to(target_zone=1) -> pending +22t [T 18.54 P 22.60 B 19.33]
t=73 A1 move_to(target_zone=3) -> pending +12t [T 18.22 P 22.09 B 19.18]
t=90 A0 observe() -> ok +16t [T 17.84 P 21.46 B 19.01]
t=107 A0 gather(resource_node=7) -> started +17t [T 17.41 P 20.75 B 18.81]
t=132 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=58) [T 16.81 P 19.77 B 18.53]
t=152 A0 observe() -> ok +19t [T 16.35 P 19.02 B 18.32]
t=189 A0 gather(resource_node=7) -> started +37t [T 15.44 P 17.52 B 17.90]
t=209 A1 observe() -> ok +19t [T 14.98 P 16.77 B 17.69]
t=226 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=36) [T 14.55 P 16.07 B 17.49]
t=243 A1 move_to(target_zone=0) -> pending +16t [T 14.14 P 15.40 B 17.31]
t=261 A0 observe() -> ok +17t [T 13.74 P 14.73 B 17.12]
t=289 A0 process(input_slot=0,station=0) -> started +28t [T 13.04 P 13.59 B 16.80]
t=311 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=67) [T 12.51 P 12.72 B 16.56]
t=339 A0 observe() -> ok +27t [T 11.86 P 11.66 B 16.26]
t=358 A0 deposit(target=0,slot=2) -> success +19t [T 14.38 P 10.87 B 16.04]
t=375 A1 observe() -> ok +16t [T 14.00 P 10.24 B 15.86]
t=391 A1 deposit(target=0,slot=1) -> success +16t [T 13.59 P 12.57 B 15.67]
t=419 A1 move_to(target_zone=3) -> pending +27t [T 12.92 P 11.47 B 15.36]
t=436 A0 move_to(target_zone=1) -> pending +16t [T 12.51 P 10.80 B 15.18]
t=456 A1 observe() -> ok +19t [T 12.06 P 10.05 B 14.97]
t=488 A1 gather(resource_node=10) -> started +32t [T 11.26 P 8.75 B 14.60]
t=512 A0 observe() -> ok +23t [T 10.71 P 7.85 B 14.35]
t=531 A0 gather(resource_node=7) -> started +19t [T 10.23 P 7.06 B 14.13]
t=551 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=62) [T 9.75 P 6.27 B 13.91]
t=568 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=36) [T 9.34 P 5.60 B 13.72]
t=587 A1 observe() -> ok +18t [T 8.91 P 4.90 B 13.52]
t=603 A1 process(input_slot=0,station=0) -> started +16t [T 8.50 P 4.23 B 13.33]
t=623 A0 observe() -> ok +19t [T 8.05 P 3.48 B 13.12]
t=649 A0 process(input_slot=0,station=0) -> started +26t [T 7.40 P 2.42 B 12.82]
t=669 A1 observe() -> ok +19t [T 6.94 P 1.67 B 12.61]
t=684 A1 deposit(target=0,slot=1) -> success +15t [T 6.56 P 4.04 B 12.44]
t=702 A0 observe() -> ok +17t [T 6.15 P 3.37 B 12.25]
t=726 A0 deposit(target=0,slot=2) -> success +24t [T 8.55 P 2.39 B 11.97]
t=755 A0 process(input_slot=1,station=0) -> started +28t [T 7.86 P 1.24 B 11.65]
t=780 A0 observe() -> ok +24t [T 7.28 P 0.30 B 11.39]
t=799 A0 deposit(target=0,slot=0) -> success +19t [T 9.80 P 0.00 B 11.17]
t=821 A1 move_to(target_zone=3) -> pending +21t [T 9.27 P 0.00 B 10.93]
t=844 A0 move_to(target_zone=1) -> pending +22t [T 8.72 P 0.00 B 10.67]
t=881 A1 observe() -> ok +36t [T 7.86 P 0.00 B 10.27]
t=920 A1 gather(resource_node=10) -> started +39t [T 6.90 P 0.00 B 9.83]
t=961 A0 gather(resource_node=7) -> started +40t STALE(arrival_bet,age=116) [T 5.91 P 0.00 B 9.38]
t=1013 A1 move_to(target_zone=0) -> pending +51t STALE(ended,age=92) [T 4.66 P 0.00 B 8.81]
t=1041 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=79) [T 3.99 P 0.00 B 8.50]
t=1066 A1 observe() -> ok +24t [T 3.42 P 0.00 B 8.23]
t=1174 A1 process(input_slot=0,station=0) -> started +108t [T 0.80 P 0.00 B 7.03]
t=1211 A1 observe() -> ok +36t [T 0.00 P 0.00 B 6.63]
t=1235 A1 deposit(target=0,slot=1) -> success +24t [T 0.00 P 2.96 B 6.35]
t=1272 A0 observe() -> ok +36t [T 0.00 P 1.54 B 5.96]
t=1295 A0 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.60 B 5.69]
t=1317 A0 observe() -> ok +21t [T 0.00 P 0.00 B 5.46]
