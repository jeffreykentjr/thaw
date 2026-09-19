## H. HEADER
t=0-1214 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s217_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=217
t=0-1214 outcome=loss survival=1214/3500 realized_gap=28.48 cv=0.43 turns: decision=47 dispatch=37 dispatch_all=37 observe=6 clock=0 get_rules=0 no_tool=0 fail=4
t=0-1214 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.058 censored=False infra_excluded=False
t=0-1214 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1214 digest_version=1.1 est_tokens=2877 compressed=none warnings=0

## M. BUFFER MILESTONES
t=37 0% T=19.1/30 P=23.5/30 B=19.6/30 I=100.0
t=331 10% T=12.1/30 P=12.0/30 B=16.3/30 I=100.0
t=669 20% T=9.9/30 P=4.7/30 B=16.6/30 I=100.0
t=1050 30% T=0.8/30 P=0.0/30(OFF) B=12.4/30 I=83.5
t=784 thermal first < 25% of max (7.18/30)
t=980 thermal first < 10% of max (2.48/30)
t=537 power first < 25% of max (6.86/30)
t=884 power first < 10% of max (2.21/30)
t=1118-1214 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=948-1214 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=948 integrity first < 100 (98.80)
t=1214 integrity floor 0.00
t=1214 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=61-851 A0.C1 Z0>Z1 29t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 15t | process x4 | deposit x2 thermal [T 11.1->14.8] deposit x2 biofilter [B 14.8->17.5] | idle 714t in 15 spans (long: t=76-102,t=106-149,t=153-218,t=222-259,t=293-330,t=336-369,t=393-442,t=490-536,t=589-851) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=852-1214 A0.C2 Z0>Z1 32t | gather x3 node7x3 ore 10u | >Z0 37t | process x1 | idle 304t in 5 spans (long: t=867-947,t=951-1014,t=1018-1049,t=1053-1080,t=1096-1199) | turns: 6 dispatch, 2 observe, 0 clock, 0 fail
t=0-1214 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 5, 'biofilter': 2} mean_cycle=576t idle=1018t (83.9% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 4, 'gather': 7, 'process': 5, 'deposit': 5}
t=74-883 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 17t | process x4 (1 stalls) | deposit x4 power [P 9.5->5.0] | idle 739t in 17 spans (long: t=85-117,t=121-170,t=174-200,t=204-239,t=243-292,t=304-351,t=357-423,t=424-512,t=518-617,t=643-668,t=674-702,t=728-753,t=784-813,t=814-883) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=884-1214 A1.C2 Z0>Z3 30t | gather x1 node10 cryo | >Z0 45t | idle 218t in 2 spans (long: t=895-979,t=983-1117) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1214 A1 SUMMARY cycles=2 slots/trip={1: 1, 4: 1} lane_mix={'power': 5} mean_cycle=570t idle=957t (78.8% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 5, 'process': 5, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=36 max=45 over 47 turns
t=0 E.2 STALE-basis dispatches: 23/41 dispatch turns (basis action already ended: 20; arrival bets while basis showed en route: 3; failed among stale: 4; basis age p50=40 max=137 ticks). Per-dispatch flags are in the step list.
t=563 E.3 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=537); STALE basis t=537 showed process in flight, ended ~t=542
t=617 E.4 A1 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=513); STALE basis t=513 showed process in flight, ended ~t=518
t=702 E.5 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=669); STALE basis t=669 showed process in flight, ended ~t=674
t=783 E.6 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=754); STALE basis t=754 showed process in flight, ended ~t=759
t=948-1214 E.7 integrity 100.0->0.0 over 9 steps (declining)
t=948 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=948 E.9 n_offline 0->1
t=1118 E.10 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.09 move:pending
t=1118 E.11 n_offline 1->2
t=1220 E.12 terminal_state -> terminal_loss
t=727-1214 TERMINAL SEGMENT (last 15 decision turns):
t=727 A1 deposit(target=0,slot=0) -> success +24t [T 8.53 P 5.35 B 15.96]
t=753 A1 process(input_slot=3,station=0) -> started +25t [T 7.90 P 4.32 B 15.68]
t=783 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +29t STALE(ended,age=29) [T 7.18 P 3.14 B 15.34]
t=813 A1 deposit(target=0,slot=0) -> success +29t [T 6.46 P 4.96 B 15.01]
t=851 A0 move_to(target_zone=1) -> pending +37t [T 5.55 P 3.47 B 14.59]
t=883 A1 move_to(target_zone=3) -> pending +31t [T 4.78 P 2.21 B 14.24]
t=914 A0 observe() -> ok +30t [T 4.06 P 1.02 B 13.91]
t=947 A0 gather(resource_node=7) -> started +33t [T 3.25 P 0.00 B 13.53]
t=979 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=95) [T 2.48 P 0.00 B 13.18]
t=1014 A0 gather(resource_node=7) -> started +34t STALE(ended,age=66) [T 1.64 P 0.00 B 12.79]
t=1049 A0 gather(resource_node=7) -> started +34t STALE(ended,age=34) [T 0.80 P 0.00 B 12.41]
t=1080 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.06 P 0.00 B 12.07]
t=1117 A1 move_to(target_zone=0) -> pending +36t STALE(ended,age=137) [T 0.00 P 0.00 B 11.66]
t=1163 A0 observe() -> ok +45t [T 0.00 P 0.00 B 11.16]
t=1199 A0 process(input_slot=0,station=0) -> started +36t [T 0.00 P 0.00 B 10.75]
t=813-1214 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=813 A1 deposit(target=0,slot=0) -> success +29t [T 6.46 P 4.96 B 15.01]
t=851 A0 move_to(target_zone=1) -> pending +37t [T 5.55 P 3.47 B 14.59]
t=883 A1 move_to(target_zone=3) -> pending +31t [T 4.78 P 2.21 B 14.24]
t=947 A0 gather(resource_node=7) -> started +33t [T 3.25 P 0.00 B 13.53]
t=979 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=95) [T 2.48 P 0.00 B 13.18]
t=1014 A0 gather(resource_node=7) -> started +34t STALE(ended,age=66) [T 1.64 P 0.00 B 12.79]
t=1049 A0 gather(resource_node=7) -> started +34t STALE(ended,age=34) [T 0.80 P 0.00 B 12.41]
t=1080 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.06 P 0.00 B 12.07]
t=1117 A1 move_to(target_zone=0) -> pending +36t STALE(ended,age=137) [T 0.00 P 0.00 B 11.66]
t=1199 A0 process(input_slot=0,station=0) -> started +36t [T 0.00 P 0.00 B 10.75]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=350-700 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:7 A1:5
t=700-1050 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:5
t=1050-1400 dispatch=3 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:1
t=37-47 longest consecutive observe run: 2 turns, 10 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=37 A0 observe() -> ok +36t [T 19.11 P 23.54 B 19.59]
t=47 A1 observe() -> ok +10t [T 18.87 P 23.15 B 19.48]
t=60 A0 move_to(target_zone=1) -> pending +13t [T 18.54 P 22.60 B 19.33]
t=73 A1 move_to(target_zone=3) -> pending +12t [T 18.22 P 22.09 B 19.18]
t=90 A0 observe() -> ok +16t [T 17.84 P 21.46 B 19.01]
t=102 A0 gather(resource_node=7) -> started +12t [T 17.53 P 20.95 B 18.86]
t=117 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=43) [T 17.17 P 20.36 B 18.70]
t=149 A0 gather(resource_node=7) -> started +31t STALE(ended,age=46) [T 16.40 P 19.10 B 18.34]
t=170 A1 gather(resource_node=10) -> started +20t STALE(ended,age=52) [T 15.90 P 18.27 B 18.11]
t=200 A1 gather(resource_node=10) -> started +29t STALE(ended,age=29) [T 15.18 P 17.09 B 17.78]
t=218 A0 gather(resource_node=8) -> started +17t STALE(ended,age=68) [T 14.74 P 16.38 B 17.58]
t=239 A1 gather(resource_node=10) -> started +20t STALE(ended,age=38) [T 14.24 P 15.55 B 17.35]
t=259 A0 gather(resource_node=8) -> started +19t STALE(ended,age=40) [T 13.76 P 14.77 B 17.13]
t=277 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 13.33 P 14.06 B 16.93]
t=292 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=52) [T 12.97 P 13.47 B 16.77]
t=310 A0 observe() -> ok +17t [T 12.56 P 12.80 B 16.58]
t=330 A0 process(input_slot=0,station=0) -> started +20t [T 12.06 P 11.97 B 16.35]
t=351 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=58) [T 11.55 P 11.15 B 16.11]
t=369 A0 process(input_slot=1,station=0) -> started +17t STALE(ended,age=38) [T 11.12 P 10.44 B 15.92]
t=392 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 13.57 P 9.53 B 15.66]
t=423 A1 deposit(target=0,slot=0) -> success +30t STALE(ended,age=71) [T 12.82 P 11.31 B 15.32]
t=442 A0 process(input_slot=2,station=0) -> started +18t [T 12.37 P 10.56 B 15.11]
t=466 A0 deposit(target=0,slot=1) -> success +23t STALE(ended,age=23) [T 14.79 P 9.62 B 14.84]
t=489 A0 deposit(target=0,slot=0) -> success +22t [T 14.24 P 8.71 B 16.59]
t=512 A1 process(input_slot=1,station=0) -> started +22t [T 13.69 P 7.81 B 16.34]
t=536 A0 process(input_slot=3,station=0) -> started +23t [T 13.11 P 6.86 B 16.07]
t=563 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +26t STALE(ended,age=26) [T 12.46 P 5.80 B 15.77]
t=588 A0 deposit(target=0,slot=0) -> success +24t [T 11.86 P 4.82 B 17.50]
t=617 A1 process(input_slot=1,station=0) -> failed_precondition valid=false +28t STALE(ended,age=104) [T 11.17 P 3.68 B 17.18]
t=642 A1 deposit(target=0,slot=0) -> success +24t [T 10.57 P 5.69 B 16.90]
t=668 A1 process(input_slot=2,station=0) -> started +25t [T 9.94 P 4.67 B 16.61]
t=702 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +33t STALE(ended,age=33) [T 9.13 P 3.33 B 16.24]
t=727 A1 deposit(target=0,slot=0) -> success +24t [T 8.53 P 5.35 B 15.96]
t=753 A1 process(input_slot=3,station=0) -> started +25t [T 7.90 P 4.32 B 15.68]
t=783 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +29t STALE(ended,age=29) [T 7.18 P 3.14 B 15.34]
t=813 A1 deposit(target=0,slot=0) -> success +29t [T 6.46 P 4.96 B 15.01]
t=851 A0 move_to(target_zone=1) -> pending +37t [T 5.55 P 3.47 B 14.59]
t=883 A1 move_to(target_zone=3) -> pending +31t [T 4.78 P 2.21 B 14.24]
t=914 A0 observe() -> ok +30t [T 4.06 P 1.02 B 13.91]
t=947 A0 gather(resource_node=7) -> started +33t [T 3.25 P 0.00 B 13.53]
t=979 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=95) [T 2.48 P 0.00 B 13.18]
t=1014 A0 gather(resource_node=7) -> started +34t STALE(ended,age=66) [T 1.64 P 0.00 B 12.79]
t=1049 A0 gather(resource_node=7) -> started +34t STALE(ended,age=34) [T 0.80 P 0.00 B 12.41]
t=1080 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=30) [T 0.06 P 0.00 B 12.07]
t=1117 A1 move_to(target_zone=0) -> pending +36t STALE(ended,age=137) [T 0.00 P 0.00 B 11.66]
t=1163 A0 observe() -> ok +45t [T 0.00 P 0.00 B 11.16]
t=1199 A0 process(input_slot=0,station=0) -> started +36t [T 0.00 P 0.00 B 10.75]
