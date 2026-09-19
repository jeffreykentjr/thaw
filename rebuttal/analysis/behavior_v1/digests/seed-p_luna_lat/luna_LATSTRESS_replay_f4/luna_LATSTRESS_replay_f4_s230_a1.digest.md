## H. HEADER
t=0-1308 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s230_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=230
t=0-1308 outcome=loss survival=1308/3500 realized_gap=33.94 cv=0.46 turns: decision=53 dispatch=36 dispatch_all=36 observe=16 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1308 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.069 censored=False infra_excluded=False
t=0-1308 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1308 digest_version=1.1 est_tokens=2762 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=335 10% T=12.0/30 P=11.8/30 B=16.3/30 I=100.0
t=693 20% T=9.4/30 P=0.7/30 B=12.3/30 I=100.0
t=1046 30% T=3.9/30 P=0.0/30 B=10.5/30 I=83.8
t=774 thermal first < 25% of max (7.42/30)
t=972 thermal first < 10% of max (2.67/30)
t=468 power first < 25% of max (6.58/30)
t=669 power first < 10% of max (1.67/30)
t=1219-1308 thermal OFFLINE until death/horizon | at onset: A0 Z3 gather, A1 Z3 gather:started
t=828-877 power OFFLINE 49t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=1071-1308 power OFFLINE until death/horizon | at onset: A0 Z3 move, A1 R3>Z3@0.09 move:pending
t=726 integrity first < 100 (97.90)
t=1308 integrity floor 0.00
t=1308 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-1045 A0.C1 Z0>Z1 33t | gather x4 node7x3 node8 ore/xeno 20u | >Z0 19t | process x4 | deposit x3 thermal [T 8.2->4.6] deposit x1 biofilter [B 11.2->12.9] | idle 915t in 15 spans (long: t=69-145,t=149-215,t=219-274,t=278-318,t=322-353,t=389-437,t=443-509,t=510-576,t=582-668,t=669-749,t=755-827,t=828-919,t=925-1017,t=1018-1045) | turns: 14 dispatch, 7 observe, 0 clock, 1 fail
t=1046-1308 A0.C2 Z0>Z3 25t | gather x2 node10x2 cryo 5u | >Z0 24t | idle 186t in 3 spans (long: t=1057-1098,t=1102-1191,t=1195-1251) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1308 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'thermal': 3, 'biofilter': 1, 'power': 2} mean_cycle=626t idle=1101t (84.2% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 4, 'gather': 7, 'process': 4, 'deposit': 4}
t=66-1070 A1.C1 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 24t | process x4 | deposit x4 power [P 4.3->3.0] | idle 937t in 14 spans (long: t=77-175,t=179-234,t=238-295,t=299-334,t=338-392,t=404-467,t=473-553,t=554-608,t=614-725,t=726-773,t=779-876,t=905-971,t=972-1070) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=1071-1308 A1.C2 Z0>Z3 28t | gather x2 node10x2 cryo 5u | >Z0 24t | idle 185t in 3 spans (long: t=1082-1164,t=1168-1218,t=1222-1275) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1308 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=620t idle=1122t (85.8% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=32 max=41 over 53 turns
t=0 E.2 STALE-basis dispatches: 13/37 dispatch turns (basis action already ended: 11; arrival bets while basis showed en route: 2; failed among stale: 1; basis age p50=57 max=92 ticks). Per-dispatch flags are in the step list.
t=353 E.3 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,xeno5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=319); STALE basis t=319 showed gather in flight, ended ~t=322
t=726 E.4 integrity 100.0->97.9 over 1 steps (declining)
t=828-877 E.5 integrity 97.9->86.6 over 3 steps (declining)
t=828 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=828 E.7 n_offline 0->1
t=877 E.8 power back ONLINE (offline since t=828)
t=877 E.9 n_offline 1->0
t=972 E.10 integrity 86.6->83.8 over 1 steps (declining)
t=1071-1308 E.11 integrity 83.8->0.0 over 10 steps (declining)
t=1071 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 R3>Z3@0.09 move:pending
t=1071 E.13 n_offline 0->1
t=1219 E.14 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z3 gather:started
t=1219 E.15 n_offline 1->2
t=1309 E.16 terminal_state -> terminal_loss
t=919-1308 TERMINAL SEGMENT (last 15 decision turns):
t=919 A0 process(input_slot=3,station=0) -> started +19t [T 3.92 P 1.27 B 11.84]
t=946 A1 observe() -> ok +26t [T 3.30 P 0.24 B 11.56]
t=971 A1 deposit(target=0,slot=0) -> success +25t [T 2.67 P 2.96 B 11.27]
t=998 A0 observe() -> ok +26t [T 2.05 P 1.94 B 10.98]
t=1017 A0 deposit(target=0,slot=0) -> success +19t [T 4.57 P 1.15 B 10.76]
t=1045 A0 move_to(target_zone=3) -> pending +27t [T 3.90 P 0.05 B 10.45]
t=1070 A1 move_to(target_zone=3) -> pending +24t [T 3.30 P 0.00 B 10.18]
t=1098 A0 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=52) [T 2.62 P 0.00 B 9.87]
t=1133 A1 observe() -> ok +34t [T 1.81 P 0.00 B 9.49]
t=1164 A1 gather(resource_node=10) -> started +31t [T 1.04 P 0.00 B 9.14]
t=1191 A0 gather(resource_node=10) -> started +26t STALE(ended,age=92) [T 0.39 P 0.00 B 8.84]
t=1218 A1 gather(resource_node=10) -> started +26t STALE(ended,age=53) [T 0.00 P 0.00 B 8.54]
t=1251 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=59) [T 0.00 P 0.00 B 8.18]
t=1275 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=56) [T 0.00 P 0.00 B 7.91]
t=1300 A0 observe() -> ok +24t [T 0.00 P 0.00 B 7.65]
t=971-1308 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=971 A1 deposit(target=0,slot=0) -> success +25t [T 2.67 P 2.96 B 11.27]
t=1017 A0 deposit(target=0,slot=0) -> success +19t [T 4.57 P 1.15 B 10.76]
t=1045 A0 move_to(target_zone=3) -> pending +27t [T 3.90 P 0.05 B 10.45]
t=1070 A1 move_to(target_zone=3) -> pending +24t [T 3.30 P 0.00 B 10.18]
t=1098 A0 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=52) [T 2.62 P 0.00 B 9.87]
t=1164 A1 gather(resource_node=10) -> started +31t [T 1.04 P 0.00 B 9.14]
t=1191 A0 gather(resource_node=10) -> started +26t STALE(ended,age=92) [T 0.39 P 0.00 B 8.84]
t=1218 A1 gather(resource_node=10) -> started +26t STALE(ended,age=53) [T 0.00 P 0.00 B 8.54]
t=1251 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=59) [T 0.00 P 0.00 B 8.18]
t=1275 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=56) [T 0.00 P 0.00 B 7.91]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=350-700 dispatch=10 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:5 A1:4
t=700-1050 dispatch=10 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1050-1400 dispatch=7 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:4
t=24-38 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=38 A1 observe() -> ok +14t [T 19.09 P 23.50 B 19.58]
t=53 A0 move_to(target_zone=1) -> pending +15t [T 18.70 P 22.87 B 19.40]
t=65 A1 move_to(target_zone=3) -> pending +11t [T 18.42 P 22.40 B 19.27]
t=87 A0 observe() -> ok +21t [T 17.91 P 21.58 B 19.04]
t=104 A1 observe() -> ok +17t [T 17.50 P 20.91 B 18.85]
t=145 A0 gather(resource_node=7) -> started +41t [T 16.50 P 19.25 B 18.39]
t=175 A1 gather(resource_node=10) -> started +29t [T 15.78 P 18.07 B 18.06]
t=194 A0 observe() -> ok +18t [T 15.34 P 17.36 B 17.86]
t=215 A0 gather(resource_node=8) -> started +21t [T 14.82 P 16.50 B 17.62]
t=234 A1 gather(resource_node=10) -> started +18t STALE(ended,age=58) [T 14.36 P 15.75 B 17.41]
t=274 A0 gather(resource_node=7) -> started +39t STALE(ended,age=58) [T 13.40 P 14.18 B 16.96]
t=295 A1 gather(resource_node=10) -> started +20t STALE(ended,age=60) [T 12.90 P 13.35 B 16.73]
t=318 A0 gather(resource_node=7) -> started +22t STALE(ended,age=43) [T 12.34 P 12.44 B 16.48]
t=334 A1 gather(resource_node=10) -> started +15t STALE(ended,age=38) [T 11.96 P 11.81 B 16.30]
t=353 A0 gather(resource_node=8) -> failed_precondition valid=false +18t STALE(ended,age=34) [T 11.50 P 11.07 B 16.09]
t=373 A0 move_to(target_zone=0) -> pending +19t [T 11.02 P 10.28 B 15.87]
t=392 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=57) [T 10.57 P 9.53 B 15.66]
t=417 A0 observe() -> ok +24t [T 9.99 P 8.59 B 15.40]
t=437 A0 process(input_slot=0,station=0) -> started +20t [T 9.49 P 7.76 B 15.16]
t=467 A1 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=74) [T 8.77 P 6.58 B 14.83]
t=493 A0 observe() -> ok +25t [T 8.17 P 5.60 B 14.56]
t=509 A0 deposit(target=0,slot=0) -> success +16t [T 10.76 P 4.93 B 14.37]
t=527 A1 observe() -> ok +17t [T 10.35 P 4.26 B 14.18]
t=553 A1 deposit(target=0,slot=0) -> success +26t [T 9.70 P 6.19 B 13.88]
t=576 A0 process(input_slot=2,station=0) -> started +22t [T 9.15 P 5.29 B 13.63]
t=608 A1 process(input_slot=1,station=0) -> started +31t [T 8.38 P 4.03 B 13.28]
t=631 A0 observe() -> ok +22t [T 7.86 P 3.16 B 13.03]
t=668 A0 deposit(target=0,slot=0) -> success +37t [T 9.94 P 1.67 B 12.61]
t=693 A1 observe() -> ok +24t [T 9.37 P 0.72 B 12.35]
t=725 A1 deposit(target=0,slot=0) -> success +32t [T 8.58 P 2.96 B 11.99]
t=749 A0 process(input_slot=1,station=0) -> started +23t [T 8.00 P 2.02 B 11.72]
t=773 A1 process(input_slot=2,station=0) -> started +23t [T 7.42 P 1.07 B 11.46]
t=800 A0 observe() -> ok +26t [T 6.80 P 0.05 B 11.17]
t=827 A0 deposit(target=0,slot=0) -> success +27t [T 6.13 P 0.00 B 12.86]
t=850 A1 observe() -> ok +22t [T 5.60 P 0.00 B 12.62]
t=876 A1 deposit(target=0,slot=0) -> success +26t [T 4.95 P 2.96 B 12.32]
t=899 A1 process(input_slot=3,station=0) -> started +22t [T 4.40 P 2.06 B 12.06]
t=919 A0 process(input_slot=3,station=0) -> started +19t [T 3.92 P 1.27 B 11.84]
t=946 A1 observe() -> ok +26t [T 3.30 P 0.24 B 11.56]
t=971 A1 deposit(target=0,slot=0) -> success +25t [T 2.67 P 2.96 B 11.27]
t=998 A0 observe() -> ok +26t [T 2.05 P 1.94 B 10.98]
t=1017 A0 deposit(target=0,slot=0) -> success +19t [T 4.57 P 1.15 B 10.76]
t=1045 A0 move_to(target_zone=3) -> pending +27t [T 3.90 P 0.05 B 10.45]
t=1070 A1 move_to(target_zone=3) -> pending +24t [T 3.30 P 0.00 B 10.18]
t=1098 A0 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=52) [T 2.62 P 0.00 B 9.87]
t=1133 A1 observe() -> ok +34t [T 1.81 P 0.00 B 9.49]
t=1164 A1 gather(resource_node=10) -> started +31t [T 1.04 P 0.00 B 9.14]
t=1191 A0 gather(resource_node=10) -> started +26t STALE(ended,age=92) [T 0.39 P 0.00 B 8.84]
t=1218 A1 gather(resource_node=10) -> started +26t STALE(ended,age=53) [T 0.00 P 0.00 B 8.54]
t=1251 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=59) [T 0.00 P 0.00 B 8.18]
t=1275 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=56) [T 0.00 P 0.00 B 7.91]
t=1300 A0 observe() -> ok +24t [T 0.00 P 0.00 B 7.65]
