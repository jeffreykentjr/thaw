## H. HEADER
t=0-1721 unit_id=seed-p_terra_inj16/terra_LATSTRESS_injected/s203_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=203
t=0-1721 outcome=loss survival=1721/3500 realized_gap=28.60 cv=0.45 turns: decision=63 dispatch=57 dispatch_all=57 observe=4 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1721 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=13/13/13/13 cost_usd=0.939 censored=False infra_excluded=False
t=0-1721 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1721 digest_version=1.1 est_tokens=3645 compressed=none warnings=0

## M. BUFFER MILESTONES
t=18 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=332 10% T=12.0/30 P=11.9/30 B=16.3/30 I=100.0
t=689 20% T=9.5/30 P=3.9/30 B=12.4/30 I=100.0
t=1042 30% T=7.0/30 P=0.0/30(OFF) B=8.5/30 I=84.5
t=1380 40% T=1.9/30 P=0.0/30(OFF) B=4.8/30 I=45.2
t=1042 thermal first < 25% of max (6.99/30)
t=1250 thermal first < 10% of max (2.00/30)
t=461 power first < 25% of max (6.86/30)
t=636 power first < 10% of max (2.97/30)
t=1160 biofilter first < 25% of max (7.19/30)
t=1542 biofilter first < 10% of max (2.98/30)
t=1721 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 process:started
t=960-1130 power OFFLINE 170t | at onset: A0 Z1 move, A1 Z3 gather:started
t=1250-1498 power OFFLINE 248t | at onset: A0 Z0 process, A1 Z3 gather:started
t=1619-1721 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=868 integrity first < 100 (99.40)
t=1721 integrity floor 0.00
t=1721 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=64-918 A0.C1 Z0>Z1 39t | gather x4 node7x4 ore 15u | >Z0 72t | process x4 | deposit x4 thermal [T 8.9->12.1] | idle 778t in 15 spans (long: t=79-124,t=128-178,t=182-243,t=247-282,t=286-331,t=347-441,t=447-480,t=481-514,t=520-598,t=599-635,t=636-688,t=694-739,t=740-783,t=789-829,t=830-918) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=919-1541 A0.C2 Z0>Z1 41t | gather x3 node7x3 ore 10u | >Z0 25t | process x3 | deposit x3 thermal [T 0.8->4.5] | idle 548t in 11 spans (long: t=934-980,t=984-1015,t=1019-1080,t=1084-1159,t=1175-1203,t=1209-1328,t=1363-1404,t=1405-1479,t=1490-1520) | turns: 11 dispatch, 1 observe, 0 clock, 0 fail
t=1542-1721 A0.C3 Z0>Z1 17t | gather x1 node8 xeno | >Z0 19t | process x1 | idle 116t in 3 spans (long: t=1557-1618,t=1622-1656) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1721 A0 SUMMARY cycles=3 slots/trip={1: 1, 3: 1, 4: 1} lane_mix={'thermal': 7, 'biofilter': 1} mean_cycle=552t idle=1442t (83.8% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 8, 'process': 8, 'deposit': 8}
t=103-895 A1.C1 Z0>Z3 22t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 4.7->3.0] | idle 725t in 14 spans (long: t=114-141,t=145-202,t=206-266,t=270-305,t=309-403,t=415-460,t=466-539,t=540-574,t=580-661,t=662-710,t=716-758,t=759-801,t=807-867,t=868-895) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=896-1184 A1.C2 Z0>Z3 23t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 6 spans (long: t=907-959,t=963-1000,t=1012-1041,t=1052-1100,t=1101-1129,t=1130-1184) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1185-1558 A1.C3 Z0>Z3 19t | gather x1 node10 cryo | >Z0 25t | process x1 | deposit x1 power [P 0.0->3.0] | idle 334t in 5 spans (long: t=1196-1249,t=1253-1379,t=1391-1455,t=1466-1497,t=1498-1558) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1559-1721 A1.C4 Z0>Z3 60t | gather x1 node10 cryo | >Z0 18t | process x1 | idle 134t in 3 spans (long: t=1570-1637,t=1641-1675,t=1687-1720) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1721 A1 SUMMARY cycles=4 slots/trip={1: 3, 4: 1} lane_mix={'power': 7} mean_cycle=404t idle=1441t (83.7% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 8, 'gather': 7, 'process': 7, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=40 max=71 over 63 turns
t=0 E.2 STALE-basis dispatches: 40/59 dispatch turns (basis action already ended: 27; arrival bets while basis showed en route: 13; failed among stale: 2; basis age p50=53 max=129 ticks). Per-dispatch flags are in the step list.
t=598 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=515); STALE basis t=515 showed process in flight, ended ~t=520
t=868 E.4 integrity 100.0->99.4 over 1 steps (declining)
t=960-1130 E.5 integrity 99.4->71.5 over 8 steps (declining)
t=960 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z3 gather:started
t=960 E.7 n_offline 0->1
t=1100 E.8 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1042); STALE basis t=1042 showed process in flight, ended ~t=1052
t=1130 E.9 power back ONLINE (offline since t=960)
t=1130 E.10 n_offline 1->0
t=1250-1498 E.11 integrity 71.5->27.7 over 9 steps (declining)
t=1250 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z3 gather:started
t=1250 E.13 n_offline 0->1
t=1498 E.14 power back ONLINE (offline since t=1250)
t=1498 E.15 n_offline 1->0
t=1619-1721 E.16 integrity 27.7->0.0 over 6 steps (declining)
t=1619 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1619 E.18 n_offline 0->1
t=1721 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1721 E.20 n_offline 1->2
t=1721 E.21 terminal_state -> terminal_loss
t=1352-1721 TERMINAL SEGMENT (last 15 decision turns):
t=1352 A0 process(input_slot=1,station=0) -> started +23t [T 2.53 P 0.00 B 5.06]
t=1379 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=129) [T 1.88 P 0.00 B 4.77]
t=1404 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=51) [T 4.28 P 0.00 B 4.49]
t=1455 A1 process(input_slot=0,station=0) -> started +50t STALE(arrival_bet,age=75) [T 3.06 P 0.00 B 3.93]
t=1479 A0 process(input_slot=2,station=0) -> started +23t [T 2.48 P 0.00 B 3.66]
t=1497 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=41) [T 2.05 P 2.96 B 3.46]
t=1520 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=40) [T 4.50 P 2.06 B 3.21]
t=1541 A0 move_to(target_zone=1) -> pending +20t [T 3.99 P 1.23 B 2.98]
t=1558 A1 move_to(target_zone=3) -> pending +16t [T 3.58 P 0.56 B 2.79]
t=1618 A0 gather(resource_node=8) -> started +59t STALE(arrival_bet,age=76) [T 2.14 P 0.00 B 2.13]
t=1637 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=78) [T 1.69 P 0.00 B 1.92]
t=1656 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 1.23 P 0.00 B 1.71]
t=1675 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 0.78 P 0.00 B 1.50]
t=1693 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 0.34 P 0.00 B 1.30]
t=1720 A1 process(input_slot=0,station=0) -> finished +26t STALE(arrival_bet,age=44) [T 0.00 P 0.00 B 1.00]
t=1497-1721 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1497 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=41) [T 2.05 P 2.96 B 3.46]
t=1520 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=40) [T 4.50 P 2.06 B 3.21]
t=1541 A0 move_to(target_zone=1) -> pending +20t [T 3.99 P 1.23 B 2.98]
t=1558 A1 move_to(target_zone=3) -> pending +16t [T 3.58 P 0.56 B 2.79]
t=1618 A0 gather(resource_node=8) -> started +59t STALE(arrival_bet,age=76) [T 2.14 P 0.00 B 2.13]
t=1637 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=78) [T 1.69 P 0.00 B 1.92]
t=1656 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 1.23 P 0.00 B 1.71]
t=1675 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 0.78 P 0.00 B 1.50]
t=1693 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 0.34 P 0.00 B 1.30]
t=1720 A1 process(input_slot=0,station=0) -> finished +26t STALE(arrival_bet,age=44) [T 0.00 P 0.00 B 1.00]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=350-700 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=1050-1400 dispatch=10 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=1400-1750 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=18-35 longest consecutive observe run: 2 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=18 A0 observe() -> ok +17t [T 19.57 P 24.29 B 19.80]
t=35 A1 observe() -> ok +17t [T 19.16 P 23.62 B 19.61]
t=63 A0 move_to(target_zone=1) -> pending +28t [T 18.46 P 22.48 B 19.29]
t=102 A1 move_to(target_zone=3) -> pending +38t [T 17.53 P 20.95 B 18.86]
t=124 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=60) [T 17.00 P 20.08 B 18.62]
t=141 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=38) [T 16.59 P 19.41 B 18.43]
t=178 A0 gather(resource_node=7) -> started +36t STALE(ended,age=53) [T 15.70 P 17.95 B 18.02]
t=202 A1 gather(resource_node=10) -> started +23t STALE(ended,age=60) [T 15.13 P 17.01 B 17.76]
t=243 A0 gather(resource_node=7) -> started +40t STALE(ended,age=64) [T 14.14 P 15.40 B 17.31]
t=266 A1 gather(resource_node=10) -> started +22t STALE(ended,age=63) [T 13.59 P 14.49 B 17.05]
t=282 A0 gather(resource_node=7) -> started +15t STALE(ended,age=38) [T 13.21 P 13.86 B 16.88]
t=305 A1 gather(resource_node=10) -> started +22t STALE(ended,age=38) [T 12.66 P 12.96 B 16.62]
t=331 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=48) [T 12.03 P 11.93 B 16.33]
t=403 A1 move_to(target_zone=0) -> pending +71t STALE(ended,age=97) [T 10.30 P 9.10 B 15.54]
t=422 A0 observe() -> ok +18t [T 9.87 P 8.39 B 15.34]
t=441 A0 process(input_slot=0,station=0) -> started +19t [T 9.39 P 7.60 B 15.12]
t=460 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=56) [T 8.94 P 6.86 B 14.91]
t=480 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=38) [T 11.46 P 6.07 B 14.69]
t=514 A0 process(input_slot=1,station=0) -> started +33t [T 10.64 P 4.73 B 14.31]
t=539 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=78) [T 10.04 P 6.75 B 14.04]
t=574 A1 process(input_slot=1,station=0) -> started +34t [T 9.20 P 5.37 B 13.65]
t=598 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +23t STALE(ended,age=83) [T 8.62 P 4.42 B 13.39]
t=635 A0 deposit(target=0,slot=0) -> success +36t [T 10.74 P 2.97 B 12.98]
t=661 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=86) [T 10.11 P 4.94 B 12.69]
t=688 A0 process(input_slot=2,station=0) -> started +26t [T 9.46 P 3.88 B 12.39]
t=710 A1 process(input_slot=2,station=0) -> started +21t [T 8.94 P 3.02 B 12.15]
t=739 A0 deposit(target=0,slot=0) -> success +28t STALE(ended,age=50) [T 11.24 P 1.87 B 11.83]
t=758 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=47) [T 10.78 P 4.13 B 11.62]
t=783 A0 process(input_slot=3,station=0) -> started +24t [T 10.18 P 3.14 B 11.34]
t=801 A1 process(input_slot=3,station=0) -> started +17t [T 9.75 P 2.43 B 11.15]
t=829 A0 deposit(target=0,slot=0) -> success +27t STALE(ended,age=45) [T 12.08 P 1.33 B 10.84]
t=867 A1 deposit(target=0,slot=0) -> success +37t STALE(ended,age=65) [T 11.17 P 2.96 B 10.42]
t=895 A1 move_to(target_zone=3) -> pending +27t [T 10.50 P 1.86 B 10.11]
t=918 A0 move_to(target_zone=1) -> pending +22t [T 9.94 P 0.95 B 9.85]
t=959 A1 gather(resource_node=10) -> started +40t STALE(arrival_bet,age=63) [T 8.96 P 0.00 B 9.40]
t=980 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=61) [T 8.46 P 0.00 B 9.17]
t=1000 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=40) [T 7.98 P 0.00 B 8.95]
t=1015 A0 gather(resource_node=7) -> started +14t STALE(ended,age=34) [T 7.62 P 0.00 B 8.78]
t=1041 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=40) [T 6.99 P 0.00 B 8.50]
t=1080 A0 gather(resource_node=7) -> started +38t STALE(ended,age=64) [T 6.06 P 0.00 B 8.07]
t=1100 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +19t STALE(ended,age=58) [T 5.58 P 0.00 B 7.85]
t=1129 A1 deposit(target=0,slot=1) -> success +28t [T 4.88 P 2.96 B 7.53]
t=1159 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=78) [T 4.16 P 1.78 B 7.19]
t=1184 A1 move_to(target_zone=3) -> pending +24t [T 3.56 P 0.80 B 6.92]
t=1203 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=43) [T 3.10 P 0.05 B 6.71]
t=1249 A1 gather(resource_node=10) -> started +45t STALE(arrival_bet,age=64) [T 2.00 P 0.00 B 6.20]
t=1301 A0 observe() -> ok +51t [T 0.78 P 0.00 B 5.64]
t=1328 A0 deposit(target=0,slot=3) -> success +27t [T 3.10 P 0.00 B 5.33]
t=1352 A0 process(input_slot=1,station=0) -> started +23t [T 2.53 P 0.00 B 5.06]
t=1379 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=129) [T 1.88 P 0.00 B 4.77]
t=1404 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=51) [T 4.28 P 0.00 B 4.49]
t=1455 A1 process(input_slot=0,station=0) -> started +50t STALE(arrival_bet,age=75) [T 3.06 P 0.00 B 3.93]
t=1479 A0 process(input_slot=2,station=0) -> started +23t [T 2.48 P 0.00 B 3.66]
t=1497 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=41) [T 2.05 P 2.96 B 3.46]
t=1520 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=40) [T 4.50 P 2.06 B 3.21]
t=1541 A0 move_to(target_zone=1) -> pending +20t [T 3.99 P 1.23 B 2.98]
t=1558 A1 move_to(target_zone=3) -> pending +16t [T 3.58 P 0.56 B 2.79]
t=1618 A0 gather(resource_node=8) -> started +59t STALE(arrival_bet,age=76) [T 2.14 P 0.00 B 2.13]
t=1637 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=78) [T 1.69 P 0.00 B 1.92]
t=1656 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 1.23 P 0.00 B 1.71]
t=1675 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=37) [T 0.78 P 0.00 B 1.50]
t=1693 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=36) [T 0.34 P 0.00 B 1.30]
t=1720 A1 process(input_slot=0,station=0) -> finished +26t STALE(arrival_bet,age=44) [T 0.00 P 0.00 B 1.00]
