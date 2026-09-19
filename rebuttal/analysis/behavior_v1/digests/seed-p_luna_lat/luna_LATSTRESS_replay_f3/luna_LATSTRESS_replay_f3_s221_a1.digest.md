## H. HEADER
t=0-1445 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s221_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=221
t=0-1445 outcome=loss survival=1445/3500 realized_gap=26.98 cv=0.63 turns: decision=76 dispatch=50 dispatch_all=50 observe=24 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1445 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.126 censored=False infra_excluded=False
t=0-1445 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1445 digest_version=1.1 est_tokens=3317 compressed=none warnings=0

## M. BUFFER MILESTONES
t=21 0% T=19.5/30 P=24.2/30 B=19.8/30 I=100.0
t=349 10% T=14.6/30 P=14.3/30 B=16.1/30 I=100.0
t=696 20% T=15.3/30 P=6.6/30 B=12.3/30 I=100.0
t=1039 30% T=7.1/30 P=0.0/30(OFF) B=12.5/30 I=73.6
t=1384 40% T=0.0/30(OFF) P=0.0/30(OFF) B=12.7/30 I=20.4
t=1024 thermal first < 25% of max (7.42/30)
t=1238 thermal first < 10% of max (2.29/30)
t=681 power first < 25% of max (7.20/30)
t=802 power first < 10% of max (2.43/30)
t=1350-1445 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 R0>Z1@0.07 move:pending
t=865-1292 power OFFLINE 427t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 process
t=1384-1410 power OFFLINE 26t | at onset: A0 Z0 process:success, A1 Z1 move
t=865 integrity first < 100 (99.70)
t=1445 integrity floor 0.00
t=1445 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=34-864 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 27t | process x4 | deposit x4 thermal [T 13.4->17.3] | idle 756t in 14 spans (long: t=65-93,t=97-128,t=159-188,t=204-243,t=249-288,t=289-332,t=338-396,t=397-435,t=441-532,t=552-611,t=612-864) | turns: 14 dispatch, 8 observe, 0 clock, 0 fail
t=865-1445 A0.C2 Z0>Z3 41t | gather x4 node10x4 cryo 20u | >Z0 29t | process x2 | deposit x2 power [P 0.0->3.0] | idle 486t in 10 spans (long: t=876-956,t=960-987,t=991-1023,t=1027-1095,t=1148-1194,t=1205-1291,t=1292-1318,t=1324-1409) | turns: 10 dispatch, 4 observe, 0 clock, 1 fail
t=0-1445 A0 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'thermal': 4, 'power': 4} mean_cycle=705t idle=1242t (86.0% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 4, 'gather': 9, 'process': 6, 'deposit': 6}
t=41-562 A1.C1 Z0>Z3 21t | gather x3 node10x3 cryo 15u | >Z0 10t | process x3 | deposit x3 power [P 13.0->14.4] | idle 465t in 11 spans (long: t=74-109,t=141-178,t=190-258,t=264-318,t=319-348,t=354-451,t=470-496,t=497-562) | turns: 11 dispatch, 3 observe, 0 clock, 0 fail
t=563-1349 A1.C2 Z0>Z1 15t | gather x4 node8x4 xeno 20u | >Z0 26t | process x4 | deposit x4 biofilter [B 11.1->16.1] | idle 700t in 15 spans (long: t=578-641,t=741-778,t=784-816,t=841-922,t=923-970,t=1016-1059,t=1077-1349) | turns: 14 dispatch, 6 observe, 0 clock, 1 fail
t=1350-1445 A1.C3 Z0>Z1 34t | ABORTED no gather | turns: 1 dispatch, 1 observe, 0 clock, 0 fail
t=0-1445 A1 SUMMARY cycles=3 slots/trip={0: 1, 3: 1, 4: 1} lane_mix={'power': 3, 'biofilter': 4} mean_cycle=467t idle=1165t (80.6% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 5, 'gather': 8, 'process': 7, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=16 p90=29 max=43 over 76 turns
t=0 E.2 STALE-basis dispatches: 16/52 dispatch turns (basis action already ended: 14; arrival bets while basis showed en route: 2; failed among stale: 2; basis age p50=30 max=102 ticks). Per-dispatch flags are in the step list.
t=710 E.3 A1 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=696); STALE basis t=696 showed gather in flight, ended ~t=699
t=865-1292 E.4 integrity 100.0->35.8 over 20 steps (declining)
t=865 E.5 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 process
t=865 E.6 n_offline 0->1
t=1116 E.7 A0 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1096); STALE basis t=1096 showed gather in flight, ended ~t=1099
t=1292 E.8 power back ONLINE (offline since t=865)
t=1292 E.9 n_offline 1->0
t=1350-1445 E.10 integrity 35.8->0.0 over 5 steps (declining)
t=1350 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R0>Z1@0.07 move:pending
t=1350 E.12 n_offline 0->1
t=1384 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z1 move
t=1384 E.14 n_offline 1->2
t=1410 E.15 power back ONLINE (offline since t=1384)
t=1410 E.16 n_offline 2->1
t=1454 E.17 terminal_state -> terminal_loss
t=1059-1445 TERMINAL SEGMENT (last 15 decision turns):
t=1059 A1 deposit(target=0,slot=0) -> success +20t [T 6.56 P 0.00 B 14.30]
t=1076 A1 deposit(target=0,slot=1) -> success +16t [T 6.15 P 0.00 B 16.11]
t=1095 A0 gather(resource_node=10) -> started +18t STALE(ended,age=71) [T 5.70 P 0.00 B 15.90]
t=1116 A0 gather(resource_node=10) -> failed_precondition valid=false +20t STALE(ended,age=20) [T 5.19 P 0.00 B 15.67]
t=1136 A0 move_to(target_zone=0) -> pending +19t [T 4.71 P 0.00 B 15.45]
t=1166 A0 observe() -> ok +29t [T 4.02 P 0.00 B 15.13]
t=1194 A0 process(input_slot=0,station=0) -> started +28t [T 3.32 P 0.00 B 14.81]
t=1238 A1 observe() -> ok +43t [T 2.29 P 0.00 B 14.33]
t=1265 A0 observe() -> ok +27t [T 1.64 P 0.00 B 14.03]
t=1291 A0 deposit(target=0,slot=0) -> success +26t [T 0.99 P 2.96 B 13.74]
t=1318 A0 process(input_slot=1,station=0) -> started +26t [T 0.34 P 1.90 B 13.44]
t=1349 A1 move_to(target_zone=1) -> pending +30t [T 0.00 P 0.68 B 13.10]
t=1384 A0 observe() -> ok +34t [T 0.00 P 0.00 B 12.72]
t=1409 A0 deposit(target=0,slot=0) -> success +25t [T 0.00 P 2.96 B 12.43]
t=1434 A1 observe() -> ok +24t [T 0.00 P 2.02 B 12.17]
t=1059-1445 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1059 A1 deposit(target=0,slot=0) -> success +20t [T 6.56 P 0.00 B 14.30]
t=1076 A1 deposit(target=0,slot=1) -> success +16t [T 6.15 P 0.00 B 16.11]
t=1095 A0 gather(resource_node=10) -> started +18t STALE(ended,age=71) [T 5.70 P 0.00 B 15.90]
t=1116 A0 gather(resource_node=10) -> failed_precondition valid=false +20t STALE(ended,age=20) [T 5.19 P 0.00 B 15.67]
t=1136 A0 move_to(target_zone=0) -> pending +19t [T 4.71 P 0.00 B 15.45]
t=1194 A0 process(input_slot=0,station=0) -> started +28t [T 3.32 P 0.00 B 14.81]
t=1291 A0 deposit(target=0,slot=0) -> success +26t [T 0.99 P 2.96 B 13.74]
t=1318 A0 process(input_slot=1,station=0) -> started +26t [T 0.34 P 1.90 B 13.44]
t=1349 A1 move_to(target_zone=1) -> pending +30t [T 0.00 P 0.68 B 13.10]
t=1409 A0 deposit(target=0,slot=0) -> success +25t [T 0.00 P 2.96 B 12.43]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=350-700 dispatch=13 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:8
t=700-1050 dispatch=12 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:7
t=1050-1400 dispatch=9 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:3
t=1400-1750 dispatch=1 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1
t=21-26 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=21 A0 observe() -> ok +20t [T 19.50 P 24.17 B 19.77]
t=26 A1 observe() -> ok +5t [T 19.38 P 23.98 B 19.71]
t=33 A0 move_to(target_zone=1) -> pending +7t [T 19.18 P 23.66 B 19.62]
t=40 A1 move_to(target_zone=3) -> pending +6t [T 19.02 P 23.39 B 19.55]
t=48 A0 observe() -> ok +7t [T 18.85 P 23.11 B 19.47]
t=61 A0 gather(resource_node=7) -> started +13t [T 18.51 P 22.56 B 19.32]
t=70 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=29) [T 18.30 P 22.21 B 19.22]
t=81 A0 observe() -> ok +10t [T 18.06 P 21.81 B 19.11]
t=93 A0 gather(resource_node=7) -> started +12t [T 17.74 P 21.30 B 18.96]
t=109 A1 gather(resource_node=10) -> started +15t STALE(ended,age=38) [T 17.36 P 20.67 B 18.79]
t=119 A1 observe() -> ok +9t [T 17.14 P 20.32 B 18.69]
t=128 A0 gather(resource_node=7) -> started +9t STALE(ended,age=34) [T 16.90 P 19.92 B 18.58]
t=137 A1 gather(resource_node=10) -> started +8t [T 16.69 P 19.57 B 18.48]
t=148 A0 observe() -> ok +10t [T 16.45 P 19.17 B 18.37]
t=155 A0 gather(resource_node=7) -> started +7t [T 16.26 P 18.86 B 18.28]
t=167 A1 observe() -> ok +11t [T 15.99 P 18.43 B 18.16]
t=178 A1 move_to(target_zone=0) -> pending +11t [T 15.70 P 17.95 B 18.02]
t=188 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=32) [T 15.46 P 17.56 B 17.91]
t=216 A0 observe() -> ok +27t [T 14.82 P 16.50 B 17.62]
t=243 A0 process(input_slot=0,station=0) -> started +27t [T 14.14 P 15.40 B 17.31]
t=258 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=79) [T 13.78 P 14.81 B 17.14]
t=277 A0 observe() -> ok +18t [T 13.35 P 14.10 B 16.94]
t=288 A0 deposit(target=0,slot=0) -> success +11t [T 16.06 P 13.62 B 16.81]
t=306 A1 observe() -> ok +17t [T 15.66 P 12.96 B 16.62]
t=318 A1 deposit(target=0,slot=3) -> success +12t [T 15.34 P 15.44 B 16.48]
t=332 A0 process(input_slot=1,station=0) -> started +13t [T 15.01 P 14.89 B 16.32]
t=348 A1 process(input_slot=1,station=0) -> started +15t [T 14.62 P 14.26 B 16.15]
t=384 A0 observe() -> ok +35t [T 13.78 P 12.89 B 15.76]
t=396 A0 deposit(target=0,slot=0) -> success +12t [T 16.47 P 12.37 B 15.62]
t=435 A0 process(input_slot=2,station=0) -> started +38t [T 15.54 P 10.84 B 15.19]
t=451 A1 process(input_slot=2,station=0) -> started +15t STALE(ended,age=102) [T 15.15 P 10.21 B 15.01]
t=469 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=17) [T 14.72 P 12.50 B 14.81]
t=496 A1 deposit(target=0,slot=1) -> success +26t [T 14.07 P 14.44 B 14.51]
t=513 A0 observe() -> ok +16t [T 13.69 P 13.81 B 14.34]
t=532 A0 deposit(target=0,slot=0) -> success +19t [T 16.21 P 13.02 B 14.12]
t=546 A0 process(input_slot=3,station=0) -> started +13t [T 15.87 P 12.47 B 13.96]
t=562 A1 move_to(target_zone=1) -> pending +15t [T 15.49 P 11.84 B 13.78]
t=578 A0 observe() -> ok +15t [T 15.13 P 11.25 B 13.62]
t=611 A0 deposit(target=0,slot=0) -> success +33t [T 17.31 P 9.91 B 13.24]
t=629 A1 observe() -> ok +17t [T 16.90 P 9.24 B 13.06]
t=641 A1 gather(resource_node=8) -> started +12t [T 16.59 P 8.73 B 12.91]
t=656 A1 gather(resource_node=8) -> started +14t STALE(ended,age=14) [T 16.23 P 8.14 B 12.75]
t=680 A1 gather(resource_node=8) -> started +23t STALE(ended,age=23) [T 15.66 P 7.20 B 12.48]
t=695 A1 gather(resource_node=8) -> started +14t STALE(ended,age=14) [T 15.30 P 6.61 B 12.32]
t=710 A1 gather(resource_node=8) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 14.94 P 6.02 B 12.15]
t=725 A1 move_to(target_zone=0) -> pending +14t [T 14.58 P 5.42 B 11.99]
t=752 A1 observe() -> ok +26t [T 13.95 P 4.40 B 11.70]
t=778 A1 process(input_slot=0,station=0) -> started +26t [T 13.30 P 3.34 B 11.40]
t=802 A1 observe() -> ok +23t [T 12.75 P 2.43 B 11.15]
t=816 A1 deposit(target=0,slot=0) -> success +14t [T 12.39 P 1.84 B 12.98]
t=835 A1 process(input_slot=1,station=0) -> started +18t [T 11.94 P 1.10 B 12.77]
t=864 A0 move_to(target_zone=3) -> pending +28t [T 11.24 P 0.00 B 12.45]
t=906 A1 observe() -> ok +41t [T 10.26 P 0.00 B 12.00]
t=922 A1 deposit(target=0,slot=0) -> success +16t [T 9.85 P 0.00 B 13.81]
t=940 A0 observe() -> ok +17t [T 9.44 P 0.00 B 13.62]
t=956 A0 gather(resource_node=10) -> started +16t [T 9.03 P 0.00 B 13.43]
t=970 A1 process(input_slot=2,station=0) -> started +13t [T 8.70 P 0.00 B 13.28]
t=987 A0 gather(resource_node=10) -> started +16t STALE(ended,age=30) [T 8.29 P 0.00 B 13.09]
t=1005 A1 process(input_slot=3,station=0) -> started +17t STALE(ended,age=34) [T 7.86 P 0.00 B 12.89]
t=1023 A0 gather(resource_node=10) -> started +17t STALE(ended,age=35) [T 7.42 P 0.00 B 12.70]
t=1039 A1 observe() -> ok +15t [T 7.06 P 0.00 B 12.53]
t=1059 A1 deposit(target=0,slot=0) -> success +20t [T 6.56 P 0.00 B 14.30]
t=1076 A1 deposit(target=0,slot=1) -> success +16t [T 6.15 P 0.00 B 16.11]
t=1095 A0 gather(resource_node=10) -> started +18t STALE(ended,age=71) [T 5.70 P 0.00 B 15.90]
t=1116 A0 gather(resource_node=10) -> failed_precondition valid=false +20t STALE(ended,age=20) [T 5.19 P 0.00 B 15.67]
t=1136 A0 move_to(target_zone=0) -> pending +19t [T 4.71 P 0.00 B 15.45]
t=1166 A0 observe() -> ok +29t [T 4.02 P 0.00 B 15.13]
t=1194 A0 process(input_slot=0,station=0) -> started +28t [T 3.32 P 0.00 B 14.81]
t=1238 A1 observe() -> ok +43t [T 2.29 P 0.00 B 14.33]
t=1265 A0 observe() -> ok +27t [T 1.64 P 0.00 B 14.03]
t=1291 A0 deposit(target=0,slot=0) -> success +26t [T 0.99 P 2.96 B 13.74]
t=1318 A0 process(input_slot=1,station=0) -> started +26t [T 0.34 P 1.90 B 13.44]
t=1349 A1 move_to(target_zone=1) -> pending +30t [T 0.00 P 0.68 B 13.10]
t=1384 A0 observe() -> ok +34t [T 0.00 P 0.00 B 12.72]
t=1409 A0 deposit(target=0,slot=0) -> success +25t [T 0.00 P 2.96 B 12.43]
t=1434 A1 observe() -> ok +24t [T 0.00 P 2.02 B 12.17]
