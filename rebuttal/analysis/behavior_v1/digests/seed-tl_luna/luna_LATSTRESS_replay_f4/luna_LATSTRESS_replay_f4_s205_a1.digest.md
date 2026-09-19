## H. HEADER
t=0-1045 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s205_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=205
t=0-1045 outcome=loss survival=1045/3500 realized_gap=33.41 cv=0.48 turns: decision=40 dispatch=30 dispatch_all=30 observe=10 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1045 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.045 censored=False infra_excluded=False
t=0-1045 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1045 digest_version=1.1 est_tokens=2428 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=329 10% T=12.1/30 P=12.1/30 B=16.4/30 I=100.0
t=696 20% T=3.3/30 P=0.6/30 B=18.3/30 I=100.0
t=531 thermal first < 25% of max (7.26/30)
t=720 thermal first < 10% of max (2.72/30)
t=501 power first < 25% of max (5.28/30)
t=581 power first < 10% of max (2.13/30)
t=838-1045 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z0 process:success
t=720-746 power OFFLINE 26t | at onset: A0 Z1 move, A1 Z0 process:success
t=838-859 power OFFLINE 21t | at onset: A0 Z1 gather, A1 Z0 process:success
t=969-1045 power OFFLINE until death/horizon | at onset: A0 Z0 move, A1 R3>Z3@0.09 move:pending
t=720 integrity first < 100 (98.65)
t=1045 integrity floor 0.00
t=1045 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=57-695 A0.C1 Z0>Z1 18t | gather x3 node8x3 xeno 10u | >Z0 17t | process x3 | deposit x3 biofilter [B 15.9->19.0] | idle 574t in 11 spans (long: t=72-114,t=118-156,t=160-221,t=255-303,t=309-400,t=428-530,t=553-637,t=638-695) | turns: 11 dispatch, 3 observe, 0 clock, 0 fail
t=696-1045 A0.C2 Z0>Z1 24t | gather x4 node7x4 ore 15u | >Z0 40t | process x1 | idle 282t in 6 spans (long: t=711-767,t=771-817,t=821-882,t=944-1025) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=0-1045 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'biofilter': 3, 'thermal': 4} mean_cycle=494t idle=856t (81.9% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 4, 'gather': 7, 'process': 4, 'deposit': 3}
t=75-968 A1.C1 Z0>Z3 15t | gather x3 node10x3 cryo 10u | >Z0 42t | process x3 | deposit x3 power [P 2.1->3.0] | idle 837t in 11 spans (long: t=86-133,t=137-180,t=184-256,t=260-328,t=340-500,t=506-609,t=610-662,t=668-745,t=746-794,t=800-858,t=859-968) | turns: 11 dispatch, 4 observe, 0 clock, 0 fail
t=969-1045 A1.C2 Z0>Z3 31t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1045 A1 SUMMARY cycles=2 slots/trip={0: 1, 3: 1} lane_mix={'power': 3} mean_cycle=484t idle=837t (80.1% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 3, 'gather': 3, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=32 max=56 over 40 turns
t=0 E.2 STALE-basis dispatches: 14/30 dispatch turns (basis action already ended: 12; arrival bets while basis showed en route: 2; failed among stale: 0; basis age p50=49 max=107 ticks). Per-dispatch flags are in the step list.
t=720-746 E.3 integrity 100.0->94.9 over 2 steps (declining)
t=720 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 process:success
t=720 E.5 n_offline 0->1
t=746 E.6 power back ONLINE (offline since t=720)
t=746 E.7 n_offline 1->0
t=838-1045 E.8 integrity 94.9->0.0 over 9 steps (declining)
t=838 E.9 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 process:success
t=838 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 process:success
t=838 E.11 n_offline 0->2
t=859 E.12 power back ONLINE (offline since t=838)
t=859 E.13 n_offline 2->1
t=969 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z3@0.09 move:pending
t=969 E.15 n_offline 1->2
t=1046 E.16 terminal_state -> terminal_loss
t=662-1045 TERMINAL SEGMENT (last 15 decision turns):
t=662 A1 process(input_slot=1,station=0) -> started +24t [T 4.09 P 1.90 B 18.68]
t=695 A0 move_to(target_zone=1) -> pending +32t [T 3.30 P 0.61 B 18.32]
t=720 A1 observe() -> ok +24t [T 2.72 P 0.00 B 18.05]
t=745 A1 deposit(target=0,slot=0) -> success +25t [T 2.10 P 2.96 B 17.76]
t=767 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=71) [T 1.57 P 2.09 B 17.52]
t=794 A1 process(input_slot=2,station=0) -> started +26t [T 0.92 P 1.03 B 17.22]
t=817 A0 gather(resource_node=7) -> started +22t STALE(ended,age=49) [T 0.37 P 0.13 B 16.97]
t=838 A1 observe() -> ok +20t [T 0.00 P 0.00 B 16.75]
t=858 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.96 B 16.52]
t=882 A0 gather(resource_node=7) -> started +23t STALE(ended,age=64) [T 0.00 P 2.02 B 16.25]
t=906 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.00 P 1.07 B 15.99]
t=928 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 0.00 P 0.21 B 15.74]
t=968 A1 move_to(target_zone=3) -> pending +39t [T 0.00 P 0.00 B 15.30]
t=1000 A0 observe() -> ok +31t [T 0.00 P 0.00 B 14.96]
t=1025 A0 process(input_slot=0,station=0) -> started +25t [T 0.00 P 0.00 B 14.67]
t=745-1045 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=745 A1 deposit(target=0,slot=0) -> success +25t [T 2.10 P 2.96 B 17.76]
t=767 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=71) [T 1.57 P 2.09 B 17.52]
t=794 A1 process(input_slot=2,station=0) -> started +26t [T 0.92 P 1.03 B 17.22]
t=817 A0 gather(resource_node=7) -> started +22t STALE(ended,age=49) [T 0.37 P 0.13 B 16.97]
t=858 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.96 B 16.52]
t=882 A0 gather(resource_node=7) -> started +23t STALE(ended,age=64) [T 0.00 P 2.02 B 16.25]
t=906 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.00 P 1.07 B 15.99]
t=928 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 0.00 P 0.21 B 15.74]
t=968 A1 move_to(target_zone=3) -> pending +39t [T 0.00 P 0.00 B 15.30]
t=1025 A0 process(input_slot=0,station=0) -> started +25t [T 0.00 P 0.00 B 14.67]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=350-700 dispatch=9 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:3
t=700-1050 dispatch=10 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=24-38 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=38 A1 observe() -> ok +14t [T 19.09 P 23.50 B 19.58]
t=56 A0 move_to(target_zone=1) -> pending +18t [T 18.63 P 22.76 B 19.37]
t=74 A1 move_to(target_zone=3) -> pending +17t [T 18.20 P 22.05 B 19.17]
t=90 A0 observe() -> ok +15t [T 17.84 P 21.46 B 19.01]
t=114 A0 gather(resource_node=8) -> started +24t [T 17.24 P 20.47 B 18.73]
t=133 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=58) [T 16.78 P 19.73 B 18.52]
t=156 A0 gather(resource_node=8) -> started +22t STALE(ended,age=41) [T 16.23 P 18.82 B 18.27]
t=180 A1 gather(resource_node=10) -> started +23t STALE(ended,age=46) [T 15.66 P 17.88 B 18.00]
t=221 A0 gather(resource_node=8) -> started +40t STALE(ended,age=64) [T 14.67 P 16.26 B 17.55]
t=239 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 14.24 P 15.55 B 17.35]
t=256 A1 gather(resource_node=10) -> started +16t STALE(ended,age=75) [T 13.83 P 14.88 B 17.16]
t=277 A0 observe() -> ok +20t [T 13.35 P 14.10 B 16.94]
t=303 A0 process(input_slot=0,station=0) -> started +26t [T 12.70 P 13.03 B 16.64]
t=328 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=71) [T 12.10 P 12.05 B 16.37]
t=371 A0 observe() -> ok +42t [T 11.10 P 10.40 B 15.90]
t=400 A0 deposit(target=0,slot=3) -> success +29t [T 10.38 P 9.22 B 17.57]
t=422 A0 process(input_slot=1,station=0) -> started +21t [T 9.85 P 8.35 B 17.33]
t=444 A1 observe() -> ok +21t [T 9.34 P 7.52 B 17.10]
t=500 A1 process(input_slot=0,station=0) -> started +56t [T 7.98 P 5.28 B 16.47]
t=530 A0 process(input_slot=2,station=0) -> started +29t STALE(ended,age=107) [T 7.26 P 4.10 B 16.14]
t=552 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=21) [T 6.73 P 3.23 B 17.90]
t=581 A1 observe() -> ok +28t [T 6.06 P 2.13 B 17.59]
t=609 A1 deposit(target=0,slot=3) -> success +28t [T 5.36 P 3.99 B 17.27]
t=637 A0 deposit(target=0,slot=1) -> success +27t [T 4.69 P 2.89 B 18.96]
t=662 A1 process(input_slot=1,station=0) -> started +24t [T 4.09 P 1.90 B 18.68]
t=695 A0 move_to(target_zone=1) -> pending +32t [T 3.30 P 0.61 B 18.32]
t=720 A1 observe() -> ok +24t [T 2.72 P 0.00 B 18.05]
t=745 A1 deposit(target=0,slot=0) -> success +25t [T 2.10 P 2.96 B 17.76]
t=767 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=71) [T 1.57 P 2.09 B 17.52]
t=794 A1 process(input_slot=2,station=0) -> started +26t [T 0.92 P 1.03 B 17.22]
t=817 A0 gather(resource_node=7) -> started +22t STALE(ended,age=49) [T 0.37 P 0.13 B 16.97]
t=838 A1 observe() -> ok +20t [T 0.00 P 0.00 B 16.75]
t=858 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.96 B 16.52]
t=882 A0 gather(resource_node=7) -> started +23t STALE(ended,age=64) [T 0.00 P 2.02 B 16.25]
t=906 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.00 P 1.07 B 15.99]
t=928 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=21) [T 0.00 P 0.21 B 15.74]
t=968 A1 move_to(target_zone=3) -> pending +39t [T 0.00 P 0.00 B 15.30]
t=1000 A0 observe() -> ok +31t [T 0.00 P 0.00 B 14.96]
t=1025 A0 process(input_slot=0,station=0) -> started +25t [T 0.00 P 0.00 B 14.67]
