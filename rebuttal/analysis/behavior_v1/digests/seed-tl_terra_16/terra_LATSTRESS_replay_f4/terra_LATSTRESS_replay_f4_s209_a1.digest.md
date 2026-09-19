## H. HEADER
t=0-1463 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s209_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=209
t=0-1463 outcome=loss survival=1463/3500 realized_gap=25.57 cv=0.35 turns: decision=59 dispatch=51 dispatch_all=51 observe=5 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1463 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.835 censored=False infra_excluded=False
t=0-1463 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1463 digest_version=1.1 est_tokens=3471 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.5/30 P=24.1/30 B=19.8/30 I=100.0
t=339 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=691 20% T=12.4/30 P=9.8/30 B=12.4/30 I=100.0
t=1038 30% T=7.1/30 P=3.0/30 B=8.5/30 I=85.4
t=1354 40% T=0.0/30(OFF) P=0.0/30(OFF) B=9.1/30 I=65.0
t=1038 thermal first < 25% of max (7.09/30)
t=1237 thermal first < 10% of max (2.31/30)
t=754 power first < 25% of max (7.32/30)
t=880 power first < 10% of max (2.36/30)
t=1354-1463 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=969-1038 power OFFLINE 69t | at onset: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1202-1266 power OFFLINE 64t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=1354-1463 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=969 integrity first < 100 (95.65)
t=1463 integrity floor 0.00
t=1463 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=74-753 A0.C1 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 (1 stalls) | deposit x4 power [P 9.2->9.8] | idle 609t in 17 spans (long: t=85-114,t=118-174,t=178-213,t=217-248,t=252-283,t=344-400,t=421-459,t=465-495,t=519-567,t=573-608,t=609-653,t=659-690,t=691-753) | turns: 14 dispatch, 1 observe, 0 clock, 3 fail
t=754-1329 A0.C2 Z0>Z3 23t | gather x3 node10x3 cryo 10u | >Z0 37t | process x3 | deposit x3 power [P 0.0->3.0] | idle 509t in 11 spans (long: t=765-801,t=805-830,t=834-879,t=883-931,t=943-994,t=1005-1037,t=1038-1066,t=1072-1124,t=1125-1201,t=1212-1265,t=1266-1329) | turns: 11 dispatch, 1 observe, 0 clock, 0 fail
t=1330-1463 A0.C3 Z0>Z1 24t | gather x1 node7 ore | >Z0 ?t | idle 79t in 2 spans (long: t=1345-1401) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1463 A0 SUMMARY cycles=3 slots/trip={1: 1, 3: 1, 4: 1} lane_mix={'power': 7, 'thermal': 1} mean_cycle=462t idle=1197t (81.8% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 8, 'process': 8, 'deposit': 9}
t=87-732 A1.C1 Z0>Z1 15t | gather x4 node7x4 ore 15u | >Z0 18t | process x4 | deposit x4 thermal [T 9.9->14.9] | idle 570t in 14 spans (long: t=102-155,t=159-195,t=199-231,t=235-266,t=270-301,t=317-356,t=362-440,t=441-477,t=483-540,t=541-587,t=593-630,t=631-672,t=678-711) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=733-1353 A1.C2 Z0>Z1 21t | gather x2 node8x2 xeno 5u | >Z0 26t | process x2 | deposit x2 biofilter [B 7.6->9.6] | idle 562t in 8 spans (long: t=748-776,t=780-854,t=858-968,t=984-1090,t=1096-1168,t=1169-1236,t=1247-1301,t=1302-1353) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=1354-1463 A1.C3 Z0>Z3 48t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1463 A1 SUMMARY cycles=3 slots/trip={0: 1, 2: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=458t idle=1132t (77.4% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 5, 'gather': 6, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=36 max=51 over 59 turns
t=0 E.2 STALE-basis dispatches: 33/54 dispatch turns (basis action already ended: 26; arrival bets while basis showed en route: 7; failed among stale: 3; basis age p50=47 max=121 ticks). Per-dispatch flags are in the step list.
t=319 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=284); STALE basis t=284 showed move in flight, ended ~t=295
t=400 E.4 A0 deposit(target=2,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=339); STALE basis t=339 showed process in flight, ended ~t=344
t=495 E.5 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=460); STALE basis t=460 showed process in flight, ended ~t=465
t=969-1038 E.6 integrity 100.0->85.4 over 4 steps (declining)
t=969 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=969 E.8 n_offline 0->1
t=1038 E.9 power back ONLINE (offline since t=969)
t=1038 E.10 n_offline 1->0
t=1125 E.11 integrity 85.4->83.8 over 1 steps (declining)
t=1202-1266 E.12 integrity 83.8->74.0 over 3 steps (declining)
t=1202 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1202 E.14 n_offline 0->1
t=1266 E.15 power back ONLINE (offline since t=1202)
t=1266 E.16 n_offline 1->0
t=1354-1463 E.17 integrity 74.0->0.0 over 4 steps (declining)
t=1354 E.18 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1354 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1354 E.20 n_offline 0->2
t=1469 E.21 terminal_state -> terminal_loss
t=994-1463 TERMINAL SEGMENT (last 15 decision turns):
t=994 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=62) [T 8.12 P 0.00 B 9.02]
t=1016 A0 observe() -> ok +21t [T 7.62 P 0.00 B 8.78]
t=1037 A0 deposit(target=0,slot=3) -> success +21t [T 7.09 P 2.96 B 8.54]
t=1066 A0 process(input_slot=1,station=0) -> started +28t [T 6.39 P 1.82 B 8.22]
t=1090 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=121) [T 5.82 P 0.87 B 7.96]
t=1124 A0 deposit(target=0,slot=0) -> success +33t STALE(ended,age=57) [T 5.00 P 2.96 B 7.58]
t=1168 A1 deposit(target=0,slot=2) -> success +43t STALE(ended,age=77) [T 3.94 P 1.23 B 9.09]
t=1201 A0 process(input_slot=2,station=0) -> started +32t [T 3.15 P 0.00 B 8.73]
t=1236 A1 process(input_slot=1,station=0) -> started +34t [T 2.31 P 0.00 B 8.34]
t=1265 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=63) [T 1.62 P 2.96 B 8.02]
t=1301 A1 deposit(target=0,slot=0) -> success +35t STALE(ended,age=64) [T 0.75 P 1.54 B 9.63]
t=1329 A0 move_to(target_zone=1) -> pending +27t [T 0.08 P 0.44 B 9.32]
t=1353 A1 move_to(target_zone=3) -> pending +23t [T 0.00 P 0.00 B 9.05]
t=1401 A0 gather(resource_node=7) -> started +47t STALE(arrival_bet,age=71) [T 0.00 P 0.00 B 8.52]
t=1428 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 0.00 P 0.00 B 8.22]
t=1124-1463 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1124 A0 deposit(target=0,slot=0) -> success +33t STALE(ended,age=57) [T 5.00 P 2.96 B 7.58]
t=1168 A1 deposit(target=0,slot=2) -> success +43t STALE(ended,age=77) [T 3.94 P 1.23 B 9.09]
t=1201 A0 process(input_slot=2,station=0) -> started +32t [T 3.15 P 0.00 B 8.73]
t=1236 A1 process(input_slot=1,station=0) -> started +34t [T 2.31 P 0.00 B 8.34]
t=1265 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=63) [T 1.62 P 2.96 B 8.02]
t=1301 A1 deposit(target=0,slot=0) -> success +35t STALE(ended,age=64) [T 0.75 P 1.54 B 9.63]
t=1329 A0 move_to(target_zone=1) -> pending +27t [T 0.08 P 0.44 B 9.32]
t=1353 A1 move_to(target_zone=3) -> pending +23t [T 0.00 P 0.00 B 9.05]
t=1401 A0 gather(resource_node=7) -> started +47t STALE(arrival_bet,age=71) [T 0.00 P 0.00 B 8.52]
t=1428 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 0.00 P 0.00 B 8.22]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=350-700 dispatch=16 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:7 A1:7
t=700-1050 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=1050-1400 dispatch=10 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1400-1750 dispatch=2 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2
t=22-37 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.47 P 24.13 B 19.76]
t=37 A1 observe() -> ok +15t [T 19.11 P 23.54 B 19.59]
t=73 A0 move_to(target_zone=3) -> pending +36t [T 18.22 P 22.09 B 19.18]
t=86 A1 move_to(target_zone=1) -> pending +12t [T 17.91 P 21.58 B 19.04]
t=102 A0 observe() -> ok +15t [T 17.55 P 20.99 B 18.87]
t=114 A0 gather(resource_node=10) -> started +12t [T 17.24 P 20.47 B 18.73]
t=134 A1 observe() -> ok +19t [T 16.78 P 19.73 B 18.52]
t=155 A1 gather(resource_node=7) -> started +21t [T 16.26 P 18.86 B 18.28]
t=174 A0 gather(resource_node=10) -> started +18t STALE(ended,age=59) [T 15.80 P 18.11 B 18.07]
t=195 A1 gather(resource_node=7) -> started +20t STALE(ended,age=39) [T 15.30 P 17.29 B 17.84]
t=213 A0 gather(resource_node=10) -> started +17t STALE(ended,age=38) [T 14.86 P 16.58 B 17.64]
t=231 A1 gather(resource_node=7) -> started +17t STALE(ended,age=35) [T 14.43 P 15.87 B 17.44]
t=248 A0 gather(resource_node=10) -> started +16t STALE(ended,age=34) [T 14.02 P 15.20 B 17.25]
t=266 A1 gather(resource_node=7) -> started +17t STALE(ended,age=34) [T 13.59 P 14.49 B 17.05]
t=283 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=34) [T 13.18 P 13.82 B 16.86]
t=301 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=34) [T 12.75 P 13.11 B 16.67]
t=319 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +17t STALE(arrival_bet,age=35) [T 12.32 P 12.40 B 16.47]
t=338 A0 process(input_slot=0,station=0) -> started +18t [T 11.86 P 11.66 B 16.26]
t=356 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=54) [T 11.43 P 10.95 B 16.06]
t=400 A0 deposit(target=2,slot=0) -> failed_precondition valid=false +43t STALE(ended,age=61) [T 10.38 P 9.22 B 15.57]
t=420 A0 deposit(target=0,slot=0) -> success +19t [T 9.90 P 11.43 B 15.35]
t=440 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=83) [T 12.42 P 10.64 B 15.13]
t=459 A0 process(input_slot=1,station=0) -> started +18t [T 11.96 P 9.89 B 14.92]
t=477 A1 process(input_slot=1,station=0) -> started +17t [T 11.53 P 9.19 B 14.72]
t=495 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=35) [T 11.10 P 8.48 B 14.52]
t=518 A0 deposit(target=0,slot=0) -> success +22t [T 10.54 P 10.57 B 14.27]
t=540 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=62) [T 13.02 P 9.71 B 14.03]
t=567 A0 process(input_slot=2,station=0) -> started +26t [T 12.37 P 8.64 B 13.73]
t=587 A1 process(input_slot=2,station=0) -> started +19t [T 11.89 P 7.86 B 13.51]
t=608 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=40) [T 11.38 P 10.03 B 13.28]
t=630 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=42) [T 13.86 P 9.16 B 13.03]
t=653 A0 process(input_slot=3,station=0) -> started +22t [T 13.30 P 8.26 B 12.78]
t=672 A1 process(input_slot=3,station=0) -> started +18t [T 12.85 P 7.51 B 12.57]
t=690 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=36) [T 12.42 P 9.80 B 12.37]
t=711 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=38) [T 14.91 P 8.98 B 12.14]
t=732 A1 move_to(target_zone=1) -> pending +20t [T 14.41 P 8.15 B 11.91]
t=753 A0 move_to(target_zone=3) -> pending +20t [T 13.90 P 7.32 B 11.68]
t=776 A1 gather(resource_node=8) -> started +22t STALE(arrival_bet,age=43) [T 13.35 P 6.42 B 11.42]
t=801 A0 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=47) [T 12.75 P 5.43 B 11.15]
t=830 A0 gather(resource_node=10) -> started +28t STALE(ended,age=28) [T 12.06 P 4.29 B 10.83]
t=854 A1 gather(resource_node=8) -> started +23t STALE(ended,age=77) [T 11.48 P 3.35 B 10.56]
t=879 A0 gather(resource_node=10) -> started +24t STALE(ended,age=48) [T 10.88 P 2.36 B 10.29]
t=931 A0 move_to(target_zone=0) -> pending +51t STALE(ended,age=51) [T 9.63 P 0.32 B 9.71]
t=968 A1 move_to(target_zone=0) -> pending +36t STALE(ended,age=113) [T 8.74 P 0.00 B 9.30]
t=994 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=62) [T 8.12 P 0.00 B 9.02]
t=1016 A0 observe() -> ok +21t [T 7.62 P 0.00 B 8.78]
t=1037 A0 deposit(target=0,slot=3) -> success +21t [T 7.09 P 2.96 B 8.54]
t=1066 A0 process(input_slot=1,station=0) -> started +28t [T 6.39 P 1.82 B 8.22]
t=1090 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=121) [T 5.82 P 0.87 B 7.96]
t=1124 A0 deposit(target=0,slot=0) -> success +33t STALE(ended,age=57) [T 5.00 P 2.96 B 7.58]
t=1168 A1 deposit(target=0,slot=2) -> success +43t STALE(ended,age=77) [T 3.94 P 1.23 B 9.09]
t=1201 A0 process(input_slot=2,station=0) -> started +32t [T 3.15 P 0.00 B 8.73]
t=1236 A1 process(input_slot=1,station=0) -> started +34t [T 2.31 P 0.00 B 8.34]
t=1265 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=63) [T 1.62 P 2.96 B 8.02]
t=1301 A1 deposit(target=0,slot=0) -> success +35t STALE(ended,age=64) [T 0.75 P 1.54 B 9.63]
t=1329 A0 move_to(target_zone=1) -> pending +27t [T 0.08 P 0.44 B 9.32]
t=1353 A1 move_to(target_zone=3) -> pending +23t [T 0.00 P 0.00 B 9.05]
t=1401 A0 gather(resource_node=7) -> started +47t STALE(arrival_bet,age=71) [T 0.00 P 0.00 B 8.52]
t=1428 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 0.00 P 0.00 B 8.22]
