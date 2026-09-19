## H. HEADER
t=0-1082 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s206_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=206
t=0-1082 outcome=loss survival=1082/3500 realized_gap=38.60 cv=0.40 turns: decision=42 dispatch=26 dispatch_all=26 observe=16 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1082 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.048 censored=False infra_excluded=False
t=0-1082 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1082 digest_version=1.1 est_tokens=2378 compressed=none warnings=0

## M. BUFFER MILESTONES
t=37 0% T=19.1/30 P=23.5/30 B=19.6/30 I=100.0
t=349 10% T=11.6/30 P=11.3/30 B=16.1/30 I=100.0
t=689 20% T=3.5/30 P=0.9/30 B=16.4/30 I=100.0
t=1035 30% T=0.0/30(OFF) P=0.0/30(OFF) B=12.6/30 I=28.1
t=523 thermal first < 25% of max (7.45/30)
t=715 thermal first < 10% of max (2.84/30)
t=465 power first < 25% of max (6.70/30)
t=642 power first < 10% of max (2.73/30)
t=1014-1082 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z0 deposit
t=715-907 power OFFLINE 192t | at onset: A0 Z0 move:success, A1 Z0 move
t=1014-1082 power OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z0 deposit
t=715 integrity first < 100 (99.40)
t=1082 integrity floor 0.00
t=1082 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=70-565 A0.C1 Z0>Z1 16t | gather x2 node8x2 xeno 5u | >Z0 37t | process x2 | deposit x2 biofilter [B 15.4->18.0] | idle 442t in 8 spans (long: t=111-196,t=200-251,t=267-348,t=354-433,t=434-464,t=470-540) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=566-927 A0.C2 Z0>Z1 18t | gather x1 node7 ore | >Z0 24t | process x1 | deposit x1 thermal [T 0.1->3.0] | idle 314t in 5 spans (long: t=581-620,t=624-664,t=680-753,t=764-858,t=859-927) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=928-1082 A0.C3 Z0>Z1 27t | gather x1 node7 ore 5u | >Z0 27t | idle 87t in 2 spans (long: t=943-976,t=980-1034) | turns: 3 dispatch, 3 observe, 0 clock, 0 fail
t=0-1082 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'biofilter': 2, 'thermal': 2} mean_cycle=337t idle=843t (77.9% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 3}
t=86-583 A1.C1 Z0>Z3 22t | gather x1 node10 cryo 5u | >Z0 38t | process x1 | deposit x1 power [P 5.8->8.1] | idle 463t in 5 spans (long: t=97-132,t=136-288,t=300-395,t=401-505,t=506-583) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=584-1082 A1.C2 Z0>Z3 37t | gather x1 node10 cryo | >Z0 26t | process x1 | deposit x1 power [P 0.0->3.0] | idle 284t in 4 spans (long: t=595-641,t=645-688,t=700-798,t=809-906) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-1082 A1 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 2} mean_cycle=498t idle=747t (69.0% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 4, 'gather': 2, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=36 max=39 over 42 turns
t=0 E.2 STALE-basis dispatches: 7/26 dispatch turns (basis action already ended: 3; arrival bets while basis showed en route: 4; failed among stale: 0; basis age p50=46 max=57 ticks). Per-dispatch flags are in the step list.
t=715-907 E.3 integrity 100.0->59.5 over 8 steps (declining)
t=715 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=715 E.5 n_offline 0->1
t=907 E.6 power back ONLINE (offline since t=715)
t=907 E.7 n_offline 1->0
t=1014-1082 E.8 integrity 59.5->0.0 over 4 steps (declining)
t=1014 E.9 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z0 deposit
t=1014 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z0 deposit
t=1014 E.11 n_offline 0->2
t=1082 E.12 terminal_state -> terminal_loss
t=688-1082 TERMINAL SEGMENT (last 15 decision turns):
t=688 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=46) [T 3.46 P 0.88 B 16.39]
t=715 A0 observe() -> ok +26t [T 2.84 P 0.00 B 16.11]
t=753 A0 process(input_slot=0,station=0) -> started +38t [T 1.90 P 0.00 B 15.68]
t=780 A1 observe() -> ok +26t [T 1.28 P 0.00 B 15.39]
t=798 A1 process(input_slot=0,station=0) -> started +18t [T 0.82 P 0.00 B 15.18]
t=830 A0 observe() -> ok +31t [T 0.08 P 0.00 B 14.84]
t=858 A0 deposit(target=0,slot=1) -> success +28t [T 2.98 P 0.00 B 14.52]
t=888 A1 observe() -> ok +29t [T 2.28 P 0.00 B 14.20]
t=906 A1 deposit(target=0,slot=1) -> success +18t [T 1.82 P 2.96 B 13.99]
t=927 A0 move_to(target_zone=1) -> pending +20t [T 1.32 P 2.13 B 13.76]
t=955 A0 observe() -> ok +27t [T 0.67 P 1.07 B 13.46]
t=976 A0 gather(resource_node=7) -> started +21t [T 0.14 P 0.21 B 13.21]
t=1014 A0 observe() -> ok +37t [T 0.00 P 0.00 B 12.81]
t=1034 A0 move_to(target_zone=0) -> pending +20t [T 0.00 P 0.00 B 12.57]
t=1062 A0 observe() -> ok +27t [T 0.00 P 0.00 B 12.28]
t=641-1082 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=641 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=57) [T 4.59 P 2.73 B 16.91]
t=664 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=43) [T 4.04 P 1.83 B 16.66]
t=688 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=46) [T 3.46 P 0.88 B 16.39]
t=753 A0 process(input_slot=0,station=0) -> started +38t [T 1.90 P 0.00 B 15.68]
t=798 A1 process(input_slot=0,station=0) -> started +18t [T 0.82 P 0.00 B 15.18]
t=858 A0 deposit(target=0,slot=1) -> success +28t [T 2.98 P 0.00 B 14.52]
t=906 A1 deposit(target=0,slot=1) -> success +18t [T 1.82 P 2.96 B 13.99]
t=927 A0 move_to(target_zone=1) -> pending +20t [T 1.32 P 2.13 B 13.76]
t=976 A0 gather(resource_node=7) -> started +21t [T 0.14 P 0.21 B 13.21]
t=1034 A0 move_to(target_zone=0) -> pending +20t [T 0.00 P 0.00 B 12.57]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=350-700 dispatch=11 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=7 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:2
t=1050-1400 dispatch=0 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=37-52 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=37 A0 observe() -> ok +36t [T 19.11 P 23.54 B 19.59]
t=52 A1 observe() -> ok +15t [T 18.75 P 22.95 B 19.43]
t=69 A0 move_to(target_zone=1) -> pending +17t [T 18.32 P 22.24 B 19.23]
t=85 A1 move_to(target_zone=3) -> pending +15t [T 17.94 P 21.62 B 19.05]
t=107 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=37) [T 17.41 P 20.75 B 18.81]
t=132 A1 gather(resource_node=10) -> started +24t STALE(arrival_bet,age=46) [T 16.81 P 19.77 B 18.53]
t=172 A0 observe() -> ok +39t [T 15.87 P 18.23 B 18.10]
t=196 A0 gather(resource_node=8) -> started +24t [T 15.27 P 17.25 B 17.83]
t=230 A1 observe() -> ok +33t [T 14.48 P 15.95 B 17.46]
t=251 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=54) [T 13.95 P 15.08 B 17.22]
t=288 A1 move_to(target_zone=0) -> pending +36t [T 13.06 P 13.62 B 16.81]
t=327 A0 observe() -> ok +38t [T 12.15 P 12.13 B 16.39]
t=348 A0 process(input_slot=0,station=0) -> started +21t [T 11.62 P 11.26 B 16.15]
t=373 A1 observe() -> ok +24t [T 11.05 P 10.32 B 15.88]
t=395 A1 process(input_slot=0,station=0) -> started +22t [T 10.50 P 9.41 B 15.63]
t=415 A0 observe() -> ok +19t [T 10.04 P 8.67 B 15.42]
t=433 A0 deposit(target=0,slot=2) -> success +18t [T 9.58 P 7.92 B 17.21]
t=464 A0 process(input_slot=1,station=0) -> started +30t [T 8.84 P 6.70 B 16.87]
t=488 A1 observe() -> ok +23t [T 8.29 P 5.79 B 16.61]
t=505 A1 deposit(target=0,slot=1) -> success +17t [T 7.86 P 8.08 B 16.41]
t=523 A0 observe() -> ok +17t [T 7.45 P 7.41 B 16.23]
t=540 A0 deposit(target=0,slot=0) -> success +17t [T 7.02 P 6.71 B 18.03]
t=565 A0 move_to(target_zone=1) -> pending +24t [T 6.42 P 5.72 B 17.75]
t=583 A1 move_to(target_zone=3) -> pending +17t [T 5.98 P 5.01 B 17.55]
t=620 A0 gather(resource_node=7) -> started +36t STALE(arrival_bet,age=54) [T 5.10 P 3.56 B 17.14]
t=641 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=57) [T 4.59 P 2.73 B 16.91]
t=664 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=43) [T 4.04 P 1.83 B 16.66]
t=688 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=46) [T 3.46 P 0.88 B 16.39]
t=715 A0 observe() -> ok +26t [T 2.84 P 0.00 B 16.11]
t=753 A0 process(input_slot=0,station=0) -> started +38t [T 1.90 P 0.00 B 15.68]
t=780 A1 observe() -> ok +26t [T 1.28 P 0.00 B 15.39]
t=798 A1 process(input_slot=0,station=0) -> started +18t [T 0.82 P 0.00 B 15.18]
t=830 A0 observe() -> ok +31t [T 0.08 P 0.00 B 14.84]
t=858 A0 deposit(target=0,slot=1) -> success +28t [T 2.98 P 0.00 B 14.52]
t=888 A1 observe() -> ok +29t [T 2.28 P 0.00 B 14.20]
t=906 A1 deposit(target=0,slot=1) -> success +18t [T 1.82 P 2.96 B 13.99]
t=927 A0 move_to(target_zone=1) -> pending +20t [T 1.32 P 2.13 B 13.76]
t=955 A0 observe() -> ok +27t [T 0.67 P 1.07 B 13.46]
t=976 A0 gather(resource_node=7) -> started +21t [T 0.14 P 0.21 B 13.21]
t=1014 A0 observe() -> ok +37t [T 0.00 P 0.00 B 12.81]
t=1034 A0 move_to(target_zone=0) -> pending +20t [T 0.00 P 0.00 B 12.57]
t=1062 A0 observe() -> ok +27t [T 0.00 P 0.00 B 12.28]
