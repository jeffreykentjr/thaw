## H. HEADER
t=0-1457 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s221_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=221
t=0-1457 outcome=loss survival=1457/3500 realized_gap=26.80 cv=0.54 turns: decision=57 dispatch=43 dispatch_all=43 observe=5 clock=0 get_rules=0 no_tool=0 fail=9
t=0-1457 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.078 censored=False infra_excluded=False
t=0-1457 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1457 digest_version=1.1 est_tokens=3756 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=344 10% T=11.7/30 P=11.5/30 B=16.2/30 I=100.0
t=684 20% T=9.6/30 P=4.1/30 B=12.4/30 I=100.0
t=1023 30% T=7.4/30 P=0.0/30(OFF) B=8.7/30 I=87.4
t=1385 40% T=0.0/30(OFF) P=0.8/30 B=6.7/30 I=33.5
t=1023 thermal first < 25% of max (7.45/30)
t=1223 thermal first < 10% of max (2.65/30)
t=446 power first < 25% of max (7.45/30)
t=727 power first < 10% of max (2.39/30)
t=1142 biofilter first < 25% of max (7.39/30)
t=1356-1457 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 process:started
t=866-893 power OFFLINE 27t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=1023-1331 power OFFLINE 308t | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1409-1457 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 process
t=866 integrity first < 100 (99.55)
t=1457 integrity floor 0.00
t=1457 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=72-920 A0.C1 Z0>Z1 50t | gather x4 node7x4 ore 15u | >Z0 16t | process x4 (1 stalls) | deposit x4 thermal [T 9.3->11.9] | idle 770t in 17 spans (long: t=87-138,t=142-172,t=176-216,t=220-280,t=284-311,t=327-385,t=391-429,t=435-466,t=467-511,t=512-551,t=552-614,t=620-683,t=707-767,t=773-808,t=809-835,t=836-920) | turns: 14 dispatch, 2 observe, 0 clock, 3 fail
t=921-1457 A0.C2 Z0>Z1 102t | gather x2 node8x2 xeno 5u | >Z0 18t | process x2 | deposit x2 biofilter [B 6.3->8.4] | idle 423t in 9 spans (long: t=936-1056,t=1060-1104,t=1108-1141,t=1157-1202,t=1213-1243,t=1300-1384) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=0-1457 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=692t idle=1193t (81.9% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 4, 'gather': 6, 'process': 7, 'deposit': 10}
t=85-1022 A1.C1 Z0>Z3 37t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 6.6->3.0] | idle 868t in 16 spans (long: t=96-152,t=156-193,t=197-262,t=266-294,t=298-327,t=339-410,t=416-445,t=451-482,t=483-585,t=586-660,t=666-726,t=745-788,t=794-865,t=866-892,t=893-1022) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=1023-1457 A1.C2 Z0>Z3 34t | gather x2 node10x2 cryo 5u | >Z0 20t | process x2 | deposit x1 power [P 0.0->3.0] | idle 365t in 8 spans (long: t=1034-1080,t=1084-1123,t=1127-1159,t=1171-1222,t=1233-1311,t=1361-1438) | turns: 7 dispatch, 0 observe, 0 clock, 2 fail
t=0-1457 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=686t idle=1233t (84.6% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 6, 'process': 6, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=37 max=101 over 57 turns
t=0 E.2 STALE-basis dispatches: 29/52 dispatch turns (basis action already ended: 24; arrival bets while basis showed en route: 5; failed among stale: 8; basis age p50=43 max=135 ticks). Per-dispatch flags are in the step list.
t=511 E.3 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=467)
t=683 E.4 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=615); STALE basis t=615 showed process in flight, ended ~t=620
t=726 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=661); STALE basis t=661 showed process in flight, ended ~t=666
t=808 E.6 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=768); STALE basis t=768 showed process in flight, ended ~t=773
t=865 E.7 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=789); STALE basis t=789 showed process in flight, ended ~t=794
t=866-893 E.8 integrity 100.0->95.6 over 2 steps (declining)
t=866 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=866 E.10 n_offline 0->1
t=893 E.11 power back ONLINE (offline since t=866)
t=893 E.12 n_offline 1->0
t=1023-1457 E.13 integrity 95.6->0.0 over 20 steps (declining)
t=1023 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1023 E.15 n_offline 0->1
t=1243 E.16 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1203); STALE basis t=1203 showed process in flight, ended ~t=1213
t=1311 E.17 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1223); STALE basis t=1223 showed process in flight, ended ~t=1233
t=1331 E.18 power back ONLINE (offline since t=1023)
t=1331 E.19 n_offline 1->0
t=1356 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1356 E.21 n_offline 0->1
t=1384 E.22 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1290); STALE basis t=1290 showed process in flight, ended ~t=1300
t=1409 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=1409 E.24 n_offline 1->2
t=1438 E.25 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1356); STALE basis t=1356 showed process in flight, ended ~t=1361
t=1459 E.26 terminal_state -> terminal_loss
t=1123-1457 TERMINAL SEGMENT (last 15 decision turns):
t=1123 A1 gather(resource_node=10) -> started +18t STALE(ended,age=42) [T 5.02 P 0.00 B 7.59]
t=1141 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=36) [T 4.59 P 0.00 B 7.39]
t=1159 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=35) [T 4.16 P 0.00 B 7.19]
t=1180 A0 observe() -> ok +20t [T 3.68 P 0.00 B 6.97]
t=1202 A0 process(input_slot=0,station=0) -> started +22t [T 3.13 P 0.00 B 6.72]
t=1222 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=62) [T 2.65 P 0.00 B 6.50]
t=1243 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=40) [T 2.14 P 0.00 B 6.27]
t=1265 A0 deposit(target=0,slot=2) -> success +21t [T 1.62 P 0.00 B 8.02]
t=1289 A0 process(input_slot=1,station=0) -> started +23t [T 1.04 P 0.00 B 7.76]
t=1311 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +21t STALE(ended,age=88) [T 0.51 P 0.00 B 7.52]
t=1330 A1 deposit(target=0,slot=2) -> success +18t [T 0.06 P 2.96 B 7.31]
t=1355 A1 process(input_slot=1,station=0) -> started +24t [T 0.00 P 1.98 B 7.03]
t=1384 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +28t STALE(ended,age=94) [T 0.00 P 0.84 B 6.71]
t=1408 A0 deposit(target=0,slot=0) -> success +23t [T 0.00 P 0.00 B 8.44]
t=1438 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +29t STALE(ended,age=82) [T 0.00 P 0.00 B 8.11]
t=1222-1457 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1222 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=62) [T 2.65 P 0.00 B 6.50]
t=1243 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=40) [T 2.14 P 0.00 B 6.27]
t=1265 A0 deposit(target=0,slot=2) -> success +21t [T 1.62 P 0.00 B 8.02]
t=1289 A0 process(input_slot=1,station=0) -> started +23t [T 1.04 P 0.00 B 7.76]
t=1311 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +21t STALE(ended,age=88) [T 0.51 P 0.00 B 7.52]
t=1330 A1 deposit(target=0,slot=2) -> success +18t [T 0.06 P 2.96 B 7.31]
t=1355 A1 process(input_slot=1,station=0) -> started +24t [T 0.00 P 1.98 B 7.03]
t=1384 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +28t STALE(ended,age=94) [T 0.00 P 0.84 B 6.71]
t=1408 A0 deposit(target=0,slot=0) -> success +23t [T 0.00 P 0.00 B 8.44]
t=1438 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +29t STALE(ended,age=82) [T 0.00 P 0.00 B 8.11]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:4 A1:4
t=1050-1400 dispatch=15 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:6
t=1400-1750 dispatch=2 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:1
t=25-54 longest consecutive observe run: 2 turns, 29 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=54 A1 observe() -> ok +29t [T 18.70 P 22.87 B 19.40]
t=71 A0 move_to(target_zone=1) -> pending +17t [T 18.27 P 22.17 B 19.21]
t=84 A1 move_to(target_zone=3) -> pending +12t [T 17.96 P 21.65 B 19.06]
t=122 A0 observe() -> ok +37t [T 17.07 P 20.20 B 18.65]
t=138 A0 gather(resource_node=7) -> started +16t [T 16.66 P 19.53 B 18.47]
t=152 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=67) [T 16.33 P 18.98 B 18.31]
t=172 A0 gather(resource_node=7) -> started +19t STALE(ended,age=33) [T 15.85 P 18.19 B 18.09]
t=193 A1 gather(resource_node=10) -> started +20t STALE(ended,age=40) [T 15.34 P 17.36 B 17.86]
t=216 A0 gather(resource_node=7) -> started +22t STALE(ended,age=43) [T 14.79 P 16.46 B 17.60]
t=262 A1 gather(resource_node=10) -> started +45t STALE(ended,age=68) [T 13.69 P 14.65 B 17.10]
t=280 A0 gather(resource_node=7) -> started +17t STALE(ended,age=63) [T 13.26 P 13.94 B 16.90]
t=294 A1 gather(resource_node=10) -> started +13t STALE(ended,age=31) [T 12.92 P 13.39 B 16.74]
t=311 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=30) [T 12.51 P 12.72 B 16.56]
t=327 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=32) [T 12.13 P 12.09 B 16.38]
t=344 A0 observe() -> ok +16t [T 11.74 P 11.46 B 16.20]
t=385 A0 process(input_slot=0,station=0) -> started +41t [T 10.74 P 9.81 B 15.74]
t=410 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=82) [T 10.14 P 8.82 B 15.46]
t=429 A0 process(input_slot=1,station=0) -> started +18t STALE(ended,age=43) [T 9.68 P 8.08 B 15.25]
t=445 A1 process(input_slot=1,station=0) -> started +15t STALE(ended,age=34) [T 9.30 P 7.45 B 15.08]
t=466 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=36) [T 11.79 P 6.62 B 14.84]
t=482 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=36) [T 11.41 P 8.99 B 14.67]
t=511 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +28t [T 10.71 P 7.85 B 14.35]
t=551 A0 deposit(target=0,slot=1) -> success +39t [T 12.75 P 6.27 B 13.91]
t=585 A1 deposit(target=0,slot=1) -> success +33t [T 11.94 P 7.94 B 13.53]
t=614 A0 process(input_slot=2,station=0) -> started +28t [T 11.24 P 6.79 B 13.21]
t=660 A1 process(input_slot=2,station=0) -> started +45t [T 10.14 P 4.98 B 12.70]
t=683 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +22t STALE(ended,age=68) [T 9.58 P 4.08 B 12.45]
t=706 A0 deposit(target=0,slot=0) -> success +22t [T 12.03 P 3.17 B 12.19]
t=726 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +19t STALE(ended,age=65) [T 11.55 P 2.39 B 11.97]
t=744 A1 deposit(target=0,slot=0) -> success +17t [T 11.12 P 4.68 B 11.78]
t=767 A0 process(input_slot=3,station=0) -> started +22t [T 10.57 P 3.77 B 11.52]
t=788 A1 process(input_slot=3,station=0) -> started +20t [T 10.06 P 2.94 B 11.29]
t=808 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +19t STALE(ended,age=40) [T 9.58 P 2.16 B 11.07]
t=835 A0 deposit(target=0,slot=0) -> success +26t [T 11.94 P 1.10 B 10.77]
t=865 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +29t STALE(ended,age=76) [T 11.22 P 0.00 B 10.44]
t=892 A1 deposit(target=0,slot=0) -> success +26t [T 10.57 P 2.96 B 10.14]
t=920 A0 move_to(target_zone=1) -> pending +27t [T 9.90 P 1.86 B 9.83]
t=1022 A1 move_to(target_zone=3) -> pending +101t [T 7.45 P 0.00 B 8.71]
t=1056 A0 gather(resource_node=8) -> started +33t STALE(arrival_bet,age=135) [T 6.63 P 0.00 B 8.33]
t=1080 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=57) [T 6.06 P 0.00 B 8.07]
t=1104 A0 gather(resource_node=8) -> started +23t STALE(ended,age=47) [T 5.48 P 0.00 B 7.80]
t=1123 A1 gather(resource_node=10) -> started +18t STALE(ended,age=42) [T 5.02 P 0.00 B 7.59]
t=1141 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=36) [T 4.59 P 0.00 B 7.39]
t=1159 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=35) [T 4.16 P 0.00 B 7.19]
t=1180 A0 observe() -> ok +20t [T 3.68 P 0.00 B 6.97]
t=1202 A0 process(input_slot=0,station=0) -> started +22t [T 3.13 P 0.00 B 6.72]
t=1222 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=62) [T 2.65 P 0.00 B 6.50]
t=1243 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=40) [T 2.14 P 0.00 B 6.27]
t=1265 A0 deposit(target=0,slot=2) -> success +21t [T 1.62 P 0.00 B 8.02]
t=1289 A0 process(input_slot=1,station=0) -> started +23t [T 1.04 P 0.00 B 7.76]
t=1311 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +21t STALE(ended,age=88) [T 0.51 P 0.00 B 7.52]
t=1330 A1 deposit(target=0,slot=2) -> success +18t [T 0.06 P 2.96 B 7.31]
t=1355 A1 process(input_slot=1,station=0) -> started +24t [T 0.00 P 1.98 B 7.03]
t=1384 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +28t STALE(ended,age=94) [T 0.00 P 0.84 B 6.71]
t=1408 A0 deposit(target=0,slot=0) -> success +23t [T 0.00 P 0.00 B 8.44]
t=1438 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +29t STALE(ended,age=82) [T 0.00 P 0.00 B 8.11]
