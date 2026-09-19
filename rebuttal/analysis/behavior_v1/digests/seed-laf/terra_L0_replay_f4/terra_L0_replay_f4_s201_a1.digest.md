## H. HEADER
t=0-1182 unit_id=seed-laf/terra_L0_replay_f4/s201_a1 model=openai.gpt-5.6-terra condition=terra_L0_replay_f4 config=level0_6x_fast arm=replay 16.0Hz effort=low seed=201
t=0-1182 outcome=loss survival=1182/3000 realized_gap=24.60 cv=0.20 turns: decision=48 dispatch=43 dispatch_all=43 observe=2 clock=0 get_rules=0 no_tool=0 fail=3
t=0-1182 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.601 censored=False infra_excluded=False
t=0-1182 tick_compression=12.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/100@0.024 P:25/100@0.039360000000000006 B:20/100@0.011040000000000001
t=0-1182 digest_version=1.1 est_tokens=3126 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/100 P=24.1/100 B=19.7/100 I=100.0
t=274 10% T=13.4/100 P=14.2/100 B=17.0/100 I=100.0
t=595 20% T=11.7/100 P=7.6/100 B=15.4/100 I=100.0
t=880 30% T=4.9/100 P=0.9/100 B=12.3/100 I=76.6
t=24 thermal first < 25% of max (19.42/100)
t=675 thermal first < 10% of max (9.80/100)
t=24 power first < 25% of max (24.06/100)
t=398 power first < 10% of max (9.33/100)
t=24 biofilter first < 25% of max (19.74/100)
t=806-827 power OFFLINE 21t | at onset: A0 Z0 move, A1 Z0 noop:failed_precondition
t=1092-1182 power OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=806 integrity first < 100 (88.60)
t=1182 integrity floor 0.00
t=1182 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=59-647 A0.C1 Z0>Z1 23t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 36t | process x3 (1 stalls) | deposit x2 thermal [T 11.0->13.8] deposit x1 biofilter [B 13.7->15.4] | idle 518t in 14 spans (long: t=74-106,t=110-141,t=145-184,t=188-215,t=219-273,t=289-337,t=360-397,t=398-449,t=455-487,t=509-554,t=560-594,t=595-647) | turns: 12 dispatch, 0 observe, 0 clock, 2 fail
t=648-1091 A0.C2 Z0>Z1 27t | gather x1 node8 xeno 5u | >Z0 22t | process x2 | deposit x1 thermal [T 4.4->6.7] deposit x1 biofilter [B 10.9->12.6] | idle 394t in 7 spans (long: t=663-702,t=706-757,t=773-879,t=885-928,t=929-975,t=981-1028,t=1029-1091) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=1092-1182 A0.C3 Z0>Z1 25t | gather x1 node7 ore | idle 32t in 1 spans (long: t=1107-1139) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1182 A0 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=374t idle=944t (79.9% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 5, 'gather': 6, 'process': 6, 'deposit': 6}
t=82-621 A1.C1 Z0>Z3 25t | gather x4 node10x4 cryo 15u | >Z0 23t | process x2 | deposit x2 power [P 7.3->8.4] | idle 486t in 10 spans (long: t=93-124,t=128-163,t=167-250,t=254-309,t=313-374,t=386-432,t=438-467,t=468-532,t=538-573,t=574-621) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=622-1058 A1.C2 Z0>Z3 26t | gather x1 node10 cryo 10u | >Z0 23t | process x3 | deposit x3 power [P 0.0->3.0] | idle 387t in 10 spans (long: t=633-674,t=678-734,t=746-779,t=827-854,t=860-901,t=902-954,t=960-1004,t=1005-1058) | turns: 9 dispatch, 0 observe, 0 clock, 1 fail
t=1059-1182 A1.C3 Z0>Z3 33t | gather x1 node10 cryo | >Z0 ?t | idle 91t in 2 spans (long: t=1070-1116,t=1120-1165) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1182 A1 SUMMARY cycles=3 slots/trip={1: 2, 4: 1} lane_mix={'power': 6} mean_cycle=366t idle=964t (81.6% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 6, 'gather': 6, 'process': 5, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=31 max=35 over 48 turns
t=0 E.2 STALE-basis dispatches: 31/46 dispatch turns (basis action already ended: 21; arrival bets while basis showed en route: 10; failed among stale: 3; basis age p50=48 max=121 ticks). Per-dispatch flags are in the step list.
t=337 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [ore5,ore5,ore5,xeno5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=274); STALE basis t=274 showed move in flight, ended ~t=289
t=487 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=450); STALE basis t=450 showed process in flight, ended ~t=455
t=805 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=780); STALE basis t=780 showed process in flight, ended ~t=785
t=806-827 E.6 integrity 100.0->76.6 over 2 steps (declining)
t=806 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 noop:failed_precondition
t=806 E.8 n_offline 0->1
t=827 E.9 power back ONLINE (offline since t=806)
t=827 E.10 n_offline 1->0
t=1005 E.11 integrity 76.6->61.0 over 1 steps (declining)
t=1092-1182 E.12 integrity 61.0->0.0 over 5 steps (declining)
t=1092 E.13 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z3 move
t=1092 E.14 n_offline 0->1
t=1186 E.15 terminal_state -> terminal_loss
t=805-1182 TERMINAL SEGMENT (last 15 decision turns):
t=805 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 6.66 P 0.00 B 13.10]
t=826 A1 deposit(target=0,slot=1) -> success +20t [T 6.15 P 2.96 B 12.87]
t=854 A1 process(input_slot=2,station=0) -> started +27t [T 5.48 P 1.86 B 12.56]
t=879 A0 process(input_slot=2,station=0) -> started +24t STALE(arrival_bet,age=121) [T 4.88 P 0.87 B 12.29]
t=901 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=46) [T 4.35 P 3.01 B 12.04]
t=928 A0 deposit(target=0,slot=1) -> success +26t STALE(ended,age=48) [T 6.70 P 1.95 B 11.74]
t=954 A1 process(input_slot=3,station=0) -> started +25t [T 6.08 P 0.92 B 11.46]
t=975 A0 process(input_slot=0,station=0) -> started +20t [T 5.58 P 0.10 B 11.23]
t=1004 A1 deposit(target=0,slot=0) -> success +28t STALE(ended,age=49) [T 4.88 P 2.96 B 10.91]
t=1028 A0 deposit(target=0,slot=1) -> success +23t STALE(ended,age=52) [T 4.30 P 2.02 B 12.64]
t=1058 A1 move_to(target_zone=3) -> pending +29t [T 3.58 P 0.84 B 12.31]
t=1091 A0 move_to(target_zone=1) -> pending +32t [T 2.79 P 0.00 B 11.94]
t=1116 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=57) [T 2.19 P 0.00 B 11.67]
t=1139 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=47) [T 1.64 P 0.00 B 11.41]
t=1165 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=48) [T 1.02 P 0.00 B 11.13]
t=928-1182 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=928 A0 deposit(target=0,slot=1) -> success +26t STALE(ended,age=48) [T 6.70 P 1.95 B 11.74]
t=954 A1 process(input_slot=3,station=0) -> started +25t [T 6.08 P 0.92 B 11.46]
t=975 A0 process(input_slot=0,station=0) -> started +20t [T 5.58 P 0.10 B 11.23]
t=1004 A1 deposit(target=0,slot=0) -> success +28t STALE(ended,age=49) [T 4.88 P 2.96 B 10.91]
t=1028 A0 deposit(target=0,slot=1) -> success +23t STALE(ended,age=52) [T 4.30 P 2.02 B 12.64]
t=1058 A1 move_to(target_zone=3) -> pending +29t [T 3.58 P 0.84 B 12.31]
t=1091 A0 move_to(target_zone=1) -> pending +32t [T 2.79 P 0.00 B 11.94]
t=1116 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=57) [T 2.19 P 0.00 B 11.67]
t=1139 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=47) [T 1.64 P 0.00 B 11.41]
t=1165 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=48) [T 1.02 P 0.00 B 11.13]

## C. CONTROLLER TURN USE
t=0-300 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=300-600 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:6
t=600-900 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:6
t=900-1200 dispatch=11 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:6
t=24-35 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=35 A1 observe() -> ok +11t [T 19.16 P 23.62 B 19.61]
t=58 A0 move_to(target_zone=1) -> pending +23t [T 18.58 P 22.68 B 19.35]
t=81 A1 move_to(target_zone=3) -> pending +22t [T 18.03 P 21.77 B 19.09]
t=106 A0 gather(resource_node=7) -> started +24t STALE(arrival_bet,age=47) [T 17.43 P 20.79 B 18.82]
t=124 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=42) [T 17.00 P 20.08 B 18.62]
t=141 A0 gather(resource_node=7) -> started +16t STALE(ended,age=34) [T 16.59 P 19.41 B 18.43]
t=163 A1 gather(resource_node=10) -> started +21t STALE(ended,age=38) [T 16.06 P 18.54 B 18.19]
t=184 A0 gather(resource_node=7) -> started +20t STALE(ended,age=42) [T 15.56 P 17.72 B 17.96]
t=215 A0 gather(resource_node=8) -> started +30t STALE(ended,age=30) [T 14.82 P 16.50 B 17.62]
t=250 A1 gather(resource_node=10) -> started +34t STALE(ended,age=86) [T 13.98 P 15.12 B 17.23]
t=273 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=57) [T 13.42 P 14.22 B 16.98]
t=309 A1 gather(resource_node=10) -> started +35t STALE(ended,age=58) [T 12.56 P 12.80 B 16.58]
t=337 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +27t STALE(arrival_bet,age=63) [T 11.89 P 11.70 B 16.27]
t=354 A0 process(input_slot=0,station=0) -> started +16t [T 11.48 P 11.03 B 16.08]
t=374 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=64) [T 11.00 P 10.24 B 15.86]
t=397 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=42) [T 13.45 P 9.33 B 15.61]
t=432 A1 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=57) [T 12.61 P 7.96 B 15.22]
t=449 A0 process(input_slot=1,station=0) -> started +16t [T 12.20 P 7.29 B 15.03]
t=467 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=34) [T 11.77 P 9.58 B 14.83]
t=487 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=37) [T 11.29 P 8.79 B 14.61]
t=508 A0 deposit(target=0,slot=0) -> success +20t [T 13.78 P 7.97 B 14.38]
t=532 A1 process(input_slot=1,station=0) -> started +23t [T 13.21 P 7.02 B 14.12]
t=554 A0 process(input_slot=3,station=0) -> started +21t [T 12.68 P 6.16 B 13.87]
t=573 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=40) [T 12.22 P 8.41 B 13.66]
t=594 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=39) [T 11.72 P 7.58 B 15.43]
t=621 A1 move_to(target_zone=3) -> pending +26t [T 11.07 P 6.52 B 15.13]
t=647 A0 move_to(target_zone=1) -> pending +25t [T 10.45 P 5.49 B 14.85]
t=674 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=52) [T 9.80 P 4.43 B 14.55]
t=702 A0 gather(resource_node=8) -> started +27t STALE(arrival_bet,age=54) [T 9.13 P 3.33 B 14.24]
t=734 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=59) [T 8.36 P 2.07 B 13.89]
t=757 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=54) [T 7.81 P 1.17 B 13.63]
t=779 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=44) [T 7.28 P 0.30 B 13.39]
t=805 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 6.66 P 0.00 B 13.10]
t=826 A1 deposit(target=0,slot=1) -> success +20t [T 6.15 P 2.96 B 12.87]
t=854 A1 process(input_slot=2,station=0) -> started +27t [T 5.48 P 1.86 B 12.56]
t=879 A0 process(input_slot=2,station=0) -> started +24t STALE(arrival_bet,age=121) [T 4.88 P 0.87 B 12.29]
t=901 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=46) [T 4.35 P 3.01 B 12.04]
t=928 A0 deposit(target=0,slot=1) -> success +26t STALE(ended,age=48) [T 6.70 P 1.95 B 11.74]
t=954 A1 process(input_slot=3,station=0) -> started +25t [T 6.08 P 0.92 B 11.46]
t=975 A0 process(input_slot=0,station=0) -> started +20t [T 5.58 P 0.10 B 11.23]
t=1004 A1 deposit(target=0,slot=0) -> success +28t STALE(ended,age=49) [T 4.88 P 2.96 B 10.91]
t=1028 A0 deposit(target=0,slot=1) -> success +23t STALE(ended,age=52) [T 4.30 P 2.02 B 12.64]
t=1058 A1 move_to(target_zone=3) -> pending +29t [T 3.58 P 0.84 B 12.31]
t=1091 A0 move_to(target_zone=1) -> pending +32t [T 2.79 P 0.00 B 11.94]
t=1116 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=57) [T 2.19 P 0.00 B 11.67]
t=1139 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=47) [T 1.64 P 0.00 B 11.41]
t=1165 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=48) [T 1.02 P 0.00 B 11.13]
