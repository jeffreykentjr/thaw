## H. HEADER
t=0-988 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s238_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=238
t=0-988 outcome=loss survival=988/3500 realized_gap=48.42 cv=0.42 turns: decision=34 dispatch=20 dispatch_all=20 observe=14 clock=0 get_rules=0 no_tool=0 fail=0
t=0-988 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.035 censored=False infra_excluded=False
t=0-988 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-988 digest_version=1.1 est_tokens=2003 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=348 10% T=11.6/30 P=11.3/30 B=16.2/30 I=100.0
t=678 20% T=3.7/30 P=4.3/30 B=14.5/30 I=100.0
t=527 thermal first < 25% of max (7.35/30)
t=720 thermal first < 10% of max (2.72/30)
t=527 power first < 25% of max (7.26/30)
t=720 power first < 10% of max (2.66/30)
t=843-988 thermal OFFLINE until death/horizon | at onset: A0 Z2 move, A1 Z0 deposit:success
t=806-988 power OFFLINE until death/horizon | at onset: A0 Z2 move, A1 Z0 process:success
t=806 integrity first < 100 (97.15)
t=988 integrity floor 0.00
t=988 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=64-766 A0.C1 Z0>Z3 14t | gather x2 node10x2 cryo 10u | >Z0 20t | process x2 | deposit x2 power [P 9.6->6.4] | idle 657t in 8 spans (long: t=96-161,t=165-261,t=273-347,t=353-416,t=417-453,t=459-623,t=624-766) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=767-988 A0.C2 Z0>Z2 39t | gather x1 node9 ore 5u | >Z0 28t | process x1 | idle 193t in 3 spans (long: t=776-869,t=873-929,t=939-983) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-988 A0 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'power': 2, 'thermal': 1} mean_cycle=462t idle=850t (86.0% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 3, 'process': 3, 'deposit': 2}
t=78-988 A1.C1 Z0>Z1 15t | gather x2 node8x2 xeno 10u | >Z0 19t | process x2 | deposit x2 biofilter [B 12.7->14.7] | idle 712t in 7 spans (long: t=93-122,t=126-221,t=225-303,t=319-526,t=532-677,t=678-719,t=725-842) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=0-988 A1 SUMMARY cycles=1 slots/trip={2: 1} lane_mix={'biofilter': 2} mean_cycle=910t idle=712t (72.1% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 2, 'gather': 2, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=44 max=71 over 34 turns
t=0 E.2 STALE-basis dispatches: 3/20 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=44 max=102 ticks). Per-dispatch flags are in the step list.
t=806-988 E.3 integrity 100.0->0.0 over 8 steps (declining)
t=806 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z2 move, A1 Z0 process:success
t=806 E.5 n_offline 0->1
t=843 E.6 thermal OFFLINE (buffer 0.00) | agents: A0 Z2 move, A1 Z0 deposit:success
t=843 E.7 n_offline 1->2
t=994 E.8 terminal_state -> terminal_loss
t=501-988 TERMINAL SEGMENT (last 15 decision turns):
t=501 A1 observe() -> ok +47t [T 7.98 P 8.28 B 14.47]
t=526 A1 process(input_slot=0,station=0) -> started +25t [T 7.35 P 7.26 B 14.18]
t=598 A0 observe() -> ok +71t [T 5.65 P 4.46 B 13.40]
t=623 A0 deposit(target=0,slot=0) -> success +25t [T 5.02 P 6.44 B 13.11]
t=657 A1 observe() -> ok +33t [T 4.23 P 5.14 B 12.75]
t=677 A1 deposit(target=0,slot=2) -> success +20t [T 3.73 P 4.31 B 14.52]
t=719 A1 process(input_slot=1,station=0) -> started +41t [T 2.72 P 2.66 B 14.05]
t=766 A0 move_to(target_zone=2) -> pending +46t [T 1.59 P 0.81 B 13.53]
t=806 A1 observe() -> ok +39t [T 0.66 P 0.00 B 13.10]
t=842 A1 deposit(target=0,slot=0) -> success +36t [T 0.00 P 0.00 B 14.69]
t=869 A0 gather(resource_node=9) -> started +26t STALE(arrival_bet,age=102) [T 0.00 P 0.00 B 14.40]
t=906 A0 observe() -> ok +36t [T 0.00 P 0.00 B 14.00]
t=929 A0 move_to(target_zone=0) -> pending +23t [T 0.00 P 0.00 B 13.73]
t=958 A0 observe() -> ok +28t [T 0.00 P 0.00 B 13.42]
t=983 A0 process(input_slot=0,station=0) -> started +25t [T 0.00 P 0.00 B 13.14]
t=453-988 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=453 A0 process(input_slot=1,station=0) -> started +36t [T 9.10 P 10.13 B 14.99]
t=526 A1 process(input_slot=0,station=0) -> started +25t [T 7.35 P 7.26 B 14.18]
t=623 A0 deposit(target=0,slot=0) -> success +25t [T 5.02 P 6.44 B 13.11]
t=677 A1 deposit(target=0,slot=2) -> success +20t [T 3.73 P 4.31 B 14.52]
t=719 A1 process(input_slot=1,station=0) -> started +41t [T 2.72 P 2.66 B 14.05]
t=766 A0 move_to(target_zone=2) -> pending +46t [T 1.59 P 0.81 B 13.53]
t=842 A1 deposit(target=0,slot=0) -> success +36t [T 0.00 P 0.00 B 14.69]
t=869 A0 gather(resource_node=9) -> started +26t STALE(arrival_bet,age=102) [T 0.00 P 0.00 B 14.40]
t=929 A0 move_to(target_zone=0) -> pending +23t [T 0.00 P 0.00 B 13.73]
t=983 A0 process(input_slot=0,station=0) -> started +25t [T 0.00 P 0.00 B 13.14]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=5 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:2
t=700-1050 dispatch=6 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=25-36 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.40 P 24.02 B 19.72]
t=36 A1 observe() -> ok +11t [T 19.14 P 23.58 B 19.60]
t=63 A0 move_to(target_zone=3) -> pending +27t [T 18.46 P 22.48 B 19.29]
t=77 A1 move_to(target_zone=1) -> pending +13t [T 18.13 P 21.93 B 19.14]
t=92 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=28) [T 17.77 P 21.34 B 18.97]
t=122 A1 gather(resource_node=8) -> started +29t STALE(arrival_bet,age=44) [T 17.05 P 20.16 B 18.64]
t=143 A0 observe() -> ok +20t [T 16.57 P 19.37 B 18.42]
t=161 A0 gather(resource_node=10) -> started +18t [T 16.11 P 18.62 B 18.21]
t=181 A1 observe() -> ok +19t [T 15.66 P 17.88 B 18.00]
t=221 A1 gather(resource_node=8) -> started +40t [T 14.67 P 16.26 B 17.55]
t=243 A0 observe() -> ok +21t [T 14.17 P 15.44 B 17.32]
t=261 A0 move_to(target_zone=0) -> pending +18t [T 13.71 P 14.69 B 17.11]
t=282 A1 observe() -> ok +20t [T 13.23 P 13.90 B 16.89]
t=303 A1 move_to(target_zone=0) -> pending +21t [T 12.70 P 13.03 B 16.64]
t=323 A0 observe() -> ok +19t [T 12.25 P 12.29 B 16.43]
t=347 A0 process(input_slot=0,station=0) -> started +24t [T 11.65 P 11.30 B 16.16]
t=392 A0 observe() -> ok +44t [T 10.59 P 9.57 B 15.67]
t=416 A0 deposit(target=0,slot=2) -> success +24t [T 9.99 P 11.59 B 15.40]
t=453 A0 process(input_slot=1,station=0) -> started +36t [T 9.10 P 10.13 B 14.99]
t=501 A1 observe() -> ok +47t [T 7.98 P 8.28 B 14.47]
t=526 A1 process(input_slot=0,station=0) -> started +25t [T 7.35 P 7.26 B 14.18]
t=598 A0 observe() -> ok +71t [T 5.65 P 4.46 B 13.40]
t=623 A0 deposit(target=0,slot=0) -> success +25t [T 5.02 P 6.44 B 13.11]
t=657 A1 observe() -> ok +33t [T 4.23 P 5.14 B 12.75]
t=677 A1 deposit(target=0,slot=2) -> success +20t [T 3.73 P 4.31 B 14.52]
t=719 A1 process(input_slot=1,station=0) -> started +41t [T 2.72 P 2.66 B 14.05]
t=766 A0 move_to(target_zone=2) -> pending +46t [T 1.59 P 0.81 B 13.53]
t=806 A1 observe() -> ok +39t [T 0.66 P 0.00 B 13.10]
t=842 A1 deposit(target=0,slot=0) -> success +36t [T 0.00 P 0.00 B 14.69]
t=869 A0 gather(resource_node=9) -> started +26t STALE(arrival_bet,age=102) [T 0.00 P 0.00 B 14.40]
t=906 A0 observe() -> ok +36t [T 0.00 P 0.00 B 14.00]
t=929 A0 move_to(target_zone=0) -> pending +23t [T 0.00 P 0.00 B 13.73]
t=958 A0 observe() -> ok +28t [T 0.00 P 0.00 B 13.42]
t=983 A0 process(input_slot=0,station=0) -> started +25t [T 0.00 P 0.00 B 13.14]
