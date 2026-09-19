## H. HEADER
t=0-1517 unit_id=seed-tl_terra_16/terra_LATSTRESS_replay_f4/s210_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=210
t=0-1517 outcome=loss survival=1517/3500 realized_gap=26.38 cv=0.38 turns: decision=60 dispatch=51 dispatch_all=51 observe=6 clock=0 get_rules=0 no_tool=1 fail=3
t=0-1517 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=12/12/12/12 cost_usd=0.882 censored=False infra_excluded=False
t=0-1517 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1517 digest_version=1.1 est_tokens=3595 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=340 10% T=11.8/30 P=11.6/30 B=16.2/30 I=100.0
t=691 20% T=15.4/30 P=6.8/30 B=12.4/30 I=100.0
t=1024 30% T=7.4/30 P=3.0/30 B=8.7/30 I=87.5
t=1396 40% T=0.0/30(OFF) P=0.7/30 B=6.6/30 I=40.7
t=1024 thermal first < 25% of max (7.42/30)
t=1224 thermal first < 10% of max (2.62/30)
t=604 power first < 25% of max (7.23/30)
t=890 power first < 10% of max (1.97/30)
t=1339 biofilter first < 25% of max (7.22/30)
t=1339-1465 thermal OFFLINE 126t | at onset: A0 Z1 gather, A1 Z0 deposit:success
t=955-1024 power OFFLINE 69t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1116-1339 power OFFLINE 223t | at onset: A0 Z0 process:success, A1 Z3 move
t=1425-1517 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=955 integrity first < 100 (97.75)
t=1517 integrity floor 0.00
t=1517 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=67-739 A0.C1 Z0>Z1 26t | gather x4 node7x4 ore 20u | >Z0 23t | process x4 | deposit x4 thermal [T 11.4->15.4] | idle 595t in 16 spans (long: t=82-107,t=111-144,t=148-179,t=183-222,t=226-256,t=289-339,t=345-379,t=380-416,t=422-452,t=453-479,t=480-560,t=566-603,t=604-642,t=648-690,t=691-739) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=740-1250 A0.C2 Z0>Z1 27t | gather x2 node8x2 xeno 5u | >Z0 24t | process x2 | deposit x1 biofilter [B 7.7->9.4] | idle 453t in 7 spans (long: t=755-793,t=797-848,t=852-954,t=970-1052,t=1058-1141,t=1142-1200,t=1211-1250) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=1251-1517 A0.C3 Z0>Z1 30t | gather x1 node7 ore | >Z0 30t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 167t in 4 spans (long: t=1266-1308,t=1312-1365,t=1381-1424,t=1435-1464) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1517 A0 SUMMARY cycles=3 slots/trip={1: 1, 2: 1, 4: 1} lane_mix={'thermal': 5, 'biofilter': 2} mean_cycle=483t idle=1215t (80.1% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 6, 'gather': 8, 'process': 7, 'deposit': 7}
t=78-766 A1.C1 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 22t | process x4 | deposit x4 power [P 10.0->8.8] | idle 621t in 14 spans (long: t=89-125,t=129-161,t=165-195,t=199-237,t=241-296,t=308-358,t=364-398,t=399-434,t=440-507,t=508-581,t=587-622,t=623-661,t=667-715,t=716-766) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=767-1081 A1.C2 Z0>Z1>Z3 27t | RETARGET t=826>Z3 | gather x1 node10 cryo | >Z0 25t | process x1 | deposit x1 power [P 0.0->3.0] | idle 229t in 7 spans (long: t=782-825,t=893-929,t=941-978,t=1024-1081) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=1082-1517 A1.C3 Z0>Z3 34t | gather x1 node10 cryo | >Z0 27t | process x1 | deposit x1 power [P 0.0->3.0] | idle 218t in 4 spans (long: t=1093-1166,t=1170-1223,t=1235-1280,t=1291-1338) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1517 A1 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'power': 6} mean_cycle=479t idle=1068t (70.4% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 7, 'gather': 6, 'process': 6, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=33 max=52 over 61 turns
t=0 E.2 STALE-basis dispatches: 35/54 dispatch turns (basis action already ended: 26; arrival bets while basis showed en route: 9; failed among stale: 3; basis age p50=48 max=105 ticks). Per-dispatch flags are in the step list.
t=256 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=223); STALE basis t=223 showed gather in flight, ended ~t=226
t=452 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=417); STALE basis t=417 showed process in flight, ended ~t=422
t=955-1024 E.5 integrity 100.0->87.5 over 4 steps (declining)
t=955 E.6 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=955 E.7 n_offline 0->1
t=1001 E.8 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=979); STALE basis t=979 showed process in flight, ended ~t=989
t=1024 E.9 power back ONLINE (offline since t=955)
t=1024 E.10 n_offline 1->0
t=1116-1517 E.11 integrity 87.5->0.0 over 15 steps (declining)
t=1116 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z3 move
t=1116 E.13 n_offline 0->1
t=1339 E.14 power back ONLINE (offline since t=1116)
t=1339 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 deposit:success
t=1425 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1425 E.17 n_offline 1->2
t=1465 E.18 thermal back ONLINE (offline since t=1339)
t=1465 E.19 n_offline 2->1
t=1500 E.20 no_tool_call x1 (model replied without a tool call; first step 60)
t=1520 E.21 terminal_state -> terminal_loss
t=1052-1517 TERMINAL SEGMENT (last 15 decision turns):
t=1052 A0 process(input_slot=0,station=0) -> started +28t STALE(arrival_bet,age=97) [T 6.73 P 1.82 B 8.38]
t=1081 A1 move_to(target_zone=3) -> pending +28t [T 6.03 P 0.68 B 8.06]
t=1116 A0 observe() -> ok +34t [T 5.22 P 0.00 B 7.68]
t=1141 A0 deposit(target=0,slot=2) -> success +25t [T 4.59 P 0.00 B 9.39]
t=1166 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=84) [T 3.99 P 0.00 B 9.12]
t=1200 A0 process(input_slot=1,station=0) -> started +33t [T 3.18 P 0.00 B 8.74]
t=1223 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=56) [T 2.62 P 0.00 B 8.49]
t=1250 A0 move_to(target_zone=1) -> pending +26t STALE(ended,age=49) [T 1.98 P 0.00 B 8.19]
t=1280 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=56) [T 1.26 P 0.00 B 7.86]
t=1308 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=57) [T 0.58 P 0.00 B 7.55]
t=1338 A1 deposit(target=0,slot=1) -> success +29t STALE(ended,age=57) [T 0.00 P 2.96 B 7.22]
t=1365 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=56) [T 0.00 P 1.90 B 6.92]
t=1396 A0 observe() -> ok +30t [T 0.00 P 0.72 B 6.59]
t=1424 A0 process(input_slot=1,station=0) -> started +28t [T 0.00 P 0.00 B 6.27]
t=1464 A0 deposit(target=0,slot=2) -> success +39t STALE(ended,age=39) [T 2.98 P 0.00 B 5.83]
t=1166-1517 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1166 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=84) [T 3.99 P 0.00 B 9.12]
t=1200 A0 process(input_slot=1,station=0) -> started +33t [T 3.18 P 0.00 B 8.74]
t=1223 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=56) [T 2.62 P 0.00 B 8.49]
t=1250 A0 move_to(target_zone=1) -> pending +26t STALE(ended,age=49) [T 1.98 P 0.00 B 8.19]
t=1280 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=56) [T 1.26 P 0.00 B 7.86]
t=1308 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=57) [T 0.58 P 0.00 B 7.55]
t=1338 A1 deposit(target=0,slot=1) -> success +29t STALE(ended,age=57) [T 0.00 P 2.96 B 7.22]
t=1365 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=56) [T 0.00 P 1.90 B 6.92]
t=1424 A0 process(input_slot=1,station=0) -> started +28t [T 0.00 P 0.00 B 6.27]
t=1464 A0 deposit(target=0,slot=2) -> success +39t STALE(ended,age=39) [T 2.98 P 0.00 B 5.83]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=350-700 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:7
t=700-1050 dispatch=12 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:7
t=1050-1400 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=1400-1750 dispatch=2 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:2
t=24-37 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=1500 R.60 CTRL thinking (pinned, verbatim)
t=1500 R.60 | Thermal was restored, but power remains offline and integrity is critically low.

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=37 A1 observe() -> ok +13t [T 19.11 P 23.54 B 19.59]
t=66 A0 move_to(target_zone=1) -> pending +29t [T 18.39 P 22.36 B 19.26]
t=77 A1 move_to(target_zone=3) -> pending +10t [T 18.13 P 21.93 B 19.14]
t=93 A0 observe() -> ok +15t [T 17.77 P 21.34 B 18.97]
t=107 A0 gather(resource_node=7) -> started +14t [T 17.41 P 20.75 B 18.81]
t=125 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=47) [T 16.98 P 20.04 B 18.61]
t=144 A0 gather(resource_node=7) -> started +18t STALE(ended,age=36) [T 16.52 P 19.29 B 18.40]
t=161 A1 gather(resource_node=10) -> started +16t STALE(ended,age=35) [T 16.11 P 18.62 B 18.21]
t=179 A0 gather(resource_node=7) -> started +17t STALE(ended,age=34) [T 15.68 P 17.92 B 18.01]
t=195 A1 gather(resource_node=10) -> started +15t STALE(ended,age=33) [T 15.30 P 17.29 B 17.84]
t=222 A0 gather(resource_node=7) -> started +26t STALE(ended,age=42) [T 14.65 P 16.22 B 17.54]
t=237 A1 gather(resource_node=10) -> started +14t STALE(ended,age=41) [T 14.29 P 15.63 B 17.37]
t=256 A0 gather(resource_node=7) -> failed_precondition valid=false +18t STALE(ended,age=33) [T 13.83 P 14.88 B 17.16]
t=273 A0 move_to(target_zone=0) -> pending +16t [T 13.42 P 14.22 B 16.98]
t=296 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=58) [T 12.87 P 13.31 B 16.72]
t=319 A0 observe() -> ok +22t [T 12.34 P 12.44 B 16.48]
t=339 A0 process(input_slot=0,station=0) -> started +20t [T 11.84 P 11.62 B 16.25]
t=358 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=61) [T 11.38 P 10.87 B 16.04]
t=379 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=39) [T 13.88 P 10.04 B 15.80]
t=398 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=39) [T 13.42 P 12.30 B 15.60]
t=416 A0 process(input_slot=1,station=0) -> started +17t [T 12.99 P 11.59 B 15.40]
t=434 A1 process(input_slot=1,station=0) -> started +17t [T 12.56 P 10.88 B 15.20]
t=452 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=35) [T 12.13 P 10.17 B 15.00]
t=479 A0 deposit(target=0,slot=0) -> success +26t [T 14.48 P 9.11 B 14.70]
t=507 A1 deposit(target=0,slot=0) -> success +27t STALE(ended,age=72) [T 13.81 P 11.01 B 14.39]
t=560 A0 process(input_slot=2,station=0) -> started +52t [T 12.54 P 8.92 B 13.81]
t=581 A1 process(input_slot=2,station=0) -> started +20t [T 12.03 P 8.09 B 13.57]
t=603 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=42) [T 14.50 P 7.23 B 13.33]
t=622 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=40) [T 14.05 P 9.48 B 13.12]
t=642 A0 process(input_slot=3,station=0) -> started +19t [T 13.57 P 8.69 B 12.90]
t=661 A1 process(input_slot=3,station=0) -> started +18t [T 13.11 P 7.94 B 12.69]
t=690 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=47) [T 15.42 P 6.80 B 12.37]
t=715 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=53) [T 14.82 P 8.82 B 12.10]
t=739 A0 move_to(target_zone=1) -> pending +23t [T 14.24 P 7.87 B 11.83]
t=766 A1 move_to(target_zone=1) -> pending +26t [T 13.59 P 6.81 B 11.53]
t=793 A0 gather(resource_node=8) -> started +26t STALE(arrival_bet,age=53) [T 12.94 P 5.75 B 11.23]
t=825 A1 move_to(target_zone=3) -> pending +31t STALE(ended,age=58) [T 12.18 P 4.49 B 10.88]
t=848 A0 gather(resource_node=8) -> started +22t STALE(ended,age=54) [T 11.62 P 3.58 B 10.63]
t=889 A1 gather(resource_node=10) -> started +40t STALE(arrival_bet,age=63) [T 10.64 P 1.97 B 10.17]
t=929 A1 move_to(target_zone=0) -> pending +39t STALE(ended,age=39) [T 9.68 P 0.40 B 9.73]
t=954 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=105) [T 9.08 P 0.00 B 9.46]
t=978 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=48) [T 8.50 P 0.00 B 9.19]
t=1001 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 7.95 P 0.00 B 8.94]
t=1023 A1 deposit(target=0,slot=1) -> success +21t [T 7.42 P 2.96 B 8.70]
t=1052 A0 process(input_slot=0,station=0) -> started +28t STALE(arrival_bet,age=97) [T 6.73 P 1.82 B 8.38]
t=1081 A1 move_to(target_zone=3) -> pending +28t [T 6.03 P 0.68 B 8.06]
t=1116 A0 observe() -> ok +34t [T 5.22 P 0.00 B 7.68]
t=1141 A0 deposit(target=0,slot=2) -> success +25t [T 4.59 P 0.00 B 9.39]
t=1166 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=84) [T 3.99 P 0.00 B 9.12]
t=1200 A0 process(input_slot=1,station=0) -> started +33t [T 3.18 P 0.00 B 8.74]
t=1223 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=56) [T 2.62 P 0.00 B 8.49]
t=1250 A0 move_to(target_zone=1) -> pending +26t STALE(ended,age=49) [T 1.98 P 0.00 B 8.19]
t=1280 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=56) [T 1.26 P 0.00 B 7.86]
t=1308 A0 gather(resource_node=7) -> started +27t STALE(arrival_bet,age=57) [T 0.58 P 0.00 B 7.55]
t=1338 A1 deposit(target=0,slot=1) -> success +29t STALE(ended,age=57) [T 0.00 P 2.96 B 7.22]
t=1365 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=56) [T 0.00 P 1.90 B 6.92]
t=1396 A0 observe() -> ok +30t [T 0.00 P 0.72 B 6.59]
t=1424 A0 process(input_slot=1,station=0) -> started +28t [T 0.00 P 0.00 B 6.27]
t=1464 A0 deposit(target=0,slot=2) -> success +39t STALE(ended,age=39) [T 2.98 P 0.00 B 5.83]
t=1500 CTRL thinking() -> no_tool_call valid=false +35t [T 2.14 P 0.00 B 5.44]
