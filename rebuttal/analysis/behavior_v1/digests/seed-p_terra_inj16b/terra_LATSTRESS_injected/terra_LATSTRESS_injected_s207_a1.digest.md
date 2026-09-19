## H. HEADER
t=0-1514 unit_id=seed-p_terra_inj16b/terra_LATSTRESS_injected/s207_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=207
t=0-1514 outcome=loss survival=1514/3500 realized_gap=25.34 cv=0.23 turns: decision=59 dispatch=54 dispatch_all=54 observe=2 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1514 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.844 censored=False infra_excluded=False
t=0-1514 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1514 digest_version=1.1 est_tokens=3649 compressed=none warnings=0

## M. BUFFER MILESTONES
t=29 0% T=19.3/30 P=23.9/30 B=19.7/30 I=100.0
t=349 10% T=11.6/30 P=11.3/30 B=16.1/30 I=100.0
t=698 20% T=9.2/30 P=9.5/30 B=12.3/30 I=100.0
t=1050 30% T=6.8/30 P=3.0/30 B=8.4/30 I=83.6
t=1393 40% T=0.0/30(OFF) P=0.0/30(OFF) B=6.6/30 I=33.8
t=1050 thermal first < 25% of max (6.80/30)
t=1225 thermal first < 10% of max (2.60/30)
t=677 power first < 25% of max (7.35/30)
t=865 power first < 10% of max (2.95/30)
t=1154 biofilter first < 25% of max (7.26/30)
t=1363-1429 thermal OFFLINE 66t | at onset: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=947-1050 power OFFLINE 103t | at onset: A0 Z0 move, A1 Z1 gather:started
t=1127-1278 power OFFLINE 151t | at onset: A0 Z3 gather:started, A1 Z0 move
t=1363-1514 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=947 integrity first < 100 (98.95)
t=1514 integrity floor 0.00
t=1514 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=112-840 A0.C1 Z0>Z1 16t | gather x4 node7x4 ore 15u | >Z0 35t | process x4 | deposit x4 thermal [T 7.7->12.4] | idle 653t in 14 spans (long: t=127-173,t=177-220,t=224-263,t=267-308,t=312-373,t=389-458,t=464-532,t=533-585,t=591-629,t=630-676,t=682-742,t=771-814,t=815-840) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=841-1075 A0.C2 Z0>Z3 24t | gather x1 node10 cryo | >Z0 38t | process x1 | deposit x1 power [P 0.0->3.0] | idle 194t in 6 spans (long: t=852-882,t=920-974,t=1001-1049,t=1050-1075) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1076-1453 A0.C3 Z0>Z3 25t | gather x1 node10 cryo | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 338t in 5 spans (long: t=1087-1126,t=1130-1179,t=1191-1224,t=1235-1277,t=1278-1453) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1454-1514 A0.C4 Z0>Z3 25t | gather x1 node10 cryo | >Z0 ?t | idle 40t in 2 spans (long: t=1482-1509) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1514 A0 SUMMARY cycles=4 slots/trip={1: 3, 4: 1} lane_mix={'thermal': 4, 'power': 3} mean_cycle=350t idle=1225t (80.9% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 8, 'gather': 7, 'process': 6, 'deposit': 7}
t=91-717 A1.C1 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 (1 stalls) | deposit x4 power [P 10.3->9.5] | idle 557t in 16 spans (long: t=102-127,t=156-202,t=206-238,t=242-289,t=301-330,t=354-408,t=409-436,t=442-484,t=485-510,t=511-564,t=570-604,t=605-646,t=652-697) | turns: 14 dispatch, 0 observe, 0 clock, 2 fail
t=718-1307 A1.C2 Z0>Z1 25t | gather x3 node8x3 xeno 10u | >Z0 26t | process x2 | deposit x1 biofilter [B 7.0->8.7] | idle 523t in 8 spans (long: t=733-794,t=798-864,t=868-946,t=950-1100,t=1116-1153,t=1164-1201,t=1202-1247,t=1258-1307) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1308-1514 A1.C3 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 30t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 74t in 4 spans (long: t=1335-1362,t=1403-1428) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1514 A1 SUMMARY cycles=3 slots/trip={1: 1, 3: 1, 4: 1} lane_mix={'power': 4, 'biofilter': 3, 'thermal': 1} mean_cycle=474t idle=1154t (76.2% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 8, 'process': 8, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=31 max=48 over 59 turns
t=0 E.2 STALE-basis dispatches: 41/57 dispatch turns (basis action already ended: 28; arrival bets while basis showed en route: 13; failed among stale: 3; basis age p50=47 max=153 ticks). Per-dispatch flags are in the step list.
t=330 E.3 A1 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=290); STALE basis t=290 showed move in flight, ended ~t=301
t=484 E.4 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=437); STALE basis t=437 showed process in flight, ended ~t=442
t=947-1050 E.5 integrity 100.0->83.6 over 4 steps (declining)
t=947 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z1 gather:started
t=947 E.7 n_offline 0->1
t=1000 E.8 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=975); STALE basis t=975 showed process in flight, ended ~t=985
t=1050 E.9 power back ONLINE (offline since t=947)
t=1050 E.10 n_offline 1->0
t=1127-1278 E.11 integrity 83.6->60.8 over 7 steps (declining)
t=1127 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 move
t=1127 E.13 n_offline 0->1
t=1278 E.14 power back ONLINE (offline since t=1127)
t=1278 E.15 n_offline 1->0
t=1363-1514 E.16 integrity 60.8->0.0 over 7 steps (declining)
t=1363 E.17 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=1363 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=1363 E.19 n_offline 0->2
t=1429 E.20 thermal back ONLINE (offline since t=1363)
t=1429 E.21 n_offline 2->1
t=1520 E.22 terminal_state -> terminal_loss
t=1126-1514 TERMINAL SEGMENT (last 15 decision turns):
t=1126 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=50) [T 4.95 P 0.00 B 7.56]
t=1153 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=52) [T 4.30 P 0.00 B 7.26]
t=1179 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=52) [T 3.68 P 0.00 B 6.97]
t=1201 A1 deposit(target=0,slot=3) -> success +21t STALE(ended,age=47) [T 3.15 P 0.00 B 8.73]
t=1224 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=44) [T 2.60 P 0.00 B 8.48]
t=1247 A1 process(input_slot=1,station=0) -> started +22t [T 2.05 P 0.00 B 8.22]
t=1277 A0 deposit(target=0,slot=1) -> success +29t STALE(ended,age=52) [T 1.33 P 2.96 B 7.89]
t=1307 A1 move_to(target_zone=1) -> pending +29t STALE(ended,age=59) [T 0.61 P 1.78 B 7.56]
t=1331 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=23) [T 0.03 P 0.84 B 7.29]
t=1362 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.00 P 0.00 B 6.95]
t=1392 A1 process(input_slot=1,station=0) -> started +29t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 6.62]
t=1428 A1 deposit(target=0,slot=3) -> success +35t STALE(ended,age=35) [T 2.98 P 0.00 B 6.22]
t=1453 A0 move_to(target_zone=3) -> pending +24t [T 2.38 P 0.00 B 5.95]
t=1478 A0 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=24) [T 1.78 P 0.00 B 5.67]
t=1509 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 1.03 P 0.00 B 5.33]
t=1247-1514 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1247 A1 process(input_slot=1,station=0) -> started +22t [T 2.05 P 0.00 B 8.22]
t=1277 A0 deposit(target=0,slot=1) -> success +29t STALE(ended,age=52) [T 1.33 P 2.96 B 7.89]
t=1307 A1 move_to(target_zone=1) -> pending +29t STALE(ended,age=59) [T 0.61 P 1.78 B 7.56]
t=1331 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=23) [T 0.03 P 0.84 B 7.29]
t=1362 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.00 P 0.00 B 6.95]
t=1392 A1 process(input_slot=1,station=0) -> started +29t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 6.62]
t=1428 A1 deposit(target=0,slot=3) -> success +35t STALE(ended,age=35) [T 2.98 P 0.00 B 6.22]
t=1453 A0 move_to(target_zone=3) -> pending +24t [T 2.38 P 0.00 B 5.95]
t=1478 A0 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=24) [T 1.78 P 0.00 B 5.67]
t=1509 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 1.03 P 0.00 B 5.33]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:7
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:7
t=700-1050 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:4
t=1050-1400 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:8
t=1400-1750 dispatch=4 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:1
t=29-69 longest consecutive observe run: 2 turns, 40 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=29 A0 observe() -> ok +28t [T 19.30 P 23.86 B 19.68]
t=69 A1 observe() -> ok +40t [T 18.34 P 22.28 B 19.24]
t=90 A1 move_to(target_zone=3) -> pending +21t [T 17.82 P 21.42 B 19.00]
t=111 A0 move_to(target_zone=1) -> pending +20t [T 17.31 P 20.59 B 18.76]
t=127 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=36) [T 16.93 P 19.96 B 18.59]
t=152 A1 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 16.33 P 18.98 B 18.31]
t=173 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=61) [T 15.82 P 18.15 B 18.08]
t=202 A1 gather(resource_node=10) -> started +28t STALE(ended,age=49) [T 15.13 P 17.01 B 17.76]
t=220 A0 gather(resource_node=7) -> started +17t STALE(ended,age=46) [T 14.70 P 16.30 B 17.56]
t=238 A1 gather(resource_node=10) -> started +17t STALE(ended,age=35) [T 14.26 P 15.59 B 17.36]
t=263 A0 gather(resource_node=7) -> started +24t STALE(ended,age=42) [T 13.66 P 14.61 B 17.09]
t=289 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=50) [T 13.04 P 13.59 B 16.80]
t=308 A0 gather(resource_node=7) -> started +18t STALE(ended,age=44) [T 12.58 P 12.84 B 16.59]
t=330 A1 process(input_slot=0,station=1) -> failed_precondition valid=false +21t STALE(arrival_bet,age=40) [T 12.06 P 11.97 B 16.35]
t=348 A1 process(input_slot=0,station=0) -> started +17t [T 11.62 P 11.26 B 16.15]
t=373 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=64) [T 11.02 P 10.28 B 15.87]
t=408 A1 deposit(target=0,slot=0) -> success +34t STALE(ended,age=59) [T 10.18 P 11.90 B 15.48]
t=436 A1 process(input_slot=1,station=0) -> started +27t [T 9.51 P 10.80 B 15.18]
t=458 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=84) [T 8.98 P 9.93 B 14.93]
t=484 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +25t STALE(ended,age=47) [T 8.36 P 8.91 B 14.65]
t=510 A1 deposit(target=0,slot=0) -> success +25t [T 7.74 P 10.89 B 14.36]
t=532 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=73) [T 10.21 P 10.02 B 14.12]
t=564 A1 process(input_slot=2,station=0) -> started +31t [T 9.44 P 8.76 B 13.76]
t=585 A0 process(input_slot=1,station=0) -> started +20t [T 8.94 P 7.94 B 13.53]
t=604 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=39) [T 8.48 P 10.19 B 13.32]
t=629 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=43) [T 10.88 P 9.20 B 13.04]
t=646 A1 process(input_slot=3,station=0) -> started +16t [T 10.47 P 8.53 B 12.86]
t=676 A0 process(input_slot=2,station=0) -> started +29t [T 9.75 P 7.35 B 12.53]
t=697 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=50) [T 9.25 P 9.53 B 12.29]
t=717 A1 move_to(target_zone=1) -> pending +19t [T 8.77 P 8.74 B 12.07]
t=742 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=65) [T 11.17 P 7.76 B 11.80]
t=765 A0 process(input_slot=3,station=0) -> started +22t [T 10.62 P 6.85 B 11.54]
t=794 A1 gather(resource_node=8) -> started +28t STALE(arrival_bet,age=76) [T 9.92 P 5.71 B 11.22]
t=814 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=48) [T 12.44 P 4.92 B 11.00]
t=840 A0 move_to(target_zone=3) -> pending +25t [T 11.82 P 3.90 B 10.72]
t=864 A1 gather(resource_node=8) -> started +23t STALE(ended,age=69) [T 11.24 P 2.95 B 10.45]
t=882 A0 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=41) [T 10.81 P 2.25 B 10.25]
t=908 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 10.18 P 1.22 B 9.96]
t=946 A1 gather(resource_node=8) -> started +37t STALE(ended,age=81) [T 9.27 P 0.00 B 9.55]
t=974 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=65) [T 8.60 P 0.00 B 9.24]
t=1000 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 7.98 P 0.00 B 8.95]
t=1049 A0 deposit(target=0,slot=1) -> success +48t [T 6.80 P 2.96 B 8.41]
t=1075 A0 move_to(target_zone=3) -> pending +25t [T 6.18 P 1.94 B 8.12]
t=1100 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=153) [T 5.58 P 0.95 B 7.85]
t=1126 A0 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=50) [T 4.95 P 0.00 B 7.56]
t=1153 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=52) [T 4.30 P 0.00 B 7.26]
t=1179 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=52) [T 3.68 P 0.00 B 6.97]
t=1201 A1 deposit(target=0,slot=3) -> success +21t STALE(ended,age=47) [T 3.15 P 0.00 B 8.73]
t=1224 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=44) [T 2.60 P 0.00 B 8.48]
t=1247 A1 process(input_slot=1,station=0) -> started +22t [T 2.05 P 0.00 B 8.22]
t=1277 A0 deposit(target=0,slot=1) -> success +29t STALE(ended,age=52) [T 1.33 P 2.96 B 7.89]
t=1307 A1 move_to(target_zone=1) -> pending +29t STALE(ended,age=59) [T 0.61 P 1.78 B 7.56]
t=1331 A1 gather(resource_node=7) -> started +23t STALE(arrival_bet,age=23) [T 0.03 P 0.84 B 7.29]
t=1362 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.00 P 0.00 B 6.95]
t=1392 A1 process(input_slot=1,station=0) -> started +29t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 6.62]
t=1428 A1 deposit(target=0,slot=3) -> success +35t STALE(ended,age=35) [T 2.98 P 0.00 B 6.22]
t=1453 A0 move_to(target_zone=3) -> pending +24t [T 2.38 P 0.00 B 5.95]
t=1478 A0 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=24) [T 1.78 P 0.00 B 5.67]
t=1509 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 1.03 P 0.00 B 5.33]
