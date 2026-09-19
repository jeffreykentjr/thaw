## H. HEADER
t=0-969 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s226_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=226
t=0-969 outcome=loss survival=969/3500 realized_gap=45.89 cv=0.51 turns: decision=34 dispatch=19 dispatch_all=19 observe=15 clock=0 get_rules=0 no_tool=0 fail=0
t=0-969 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=3/3/3/3 cost_usd=0.035 censored=False infra_excluded=False
t=0-969 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-969 digest_version=1.1 est_tokens=2000 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.4/30 P=24.0/30 B=19.7/30 I=100.0
t=350 10% T=11.6/30 P=11.2/30 B=16.1/30 I=100.0
t=682 20% T=3.6/30 P=1.2/30 B=16.5/30 I=100.0
t=525 thermal first < 25% of max (7.40/30)
t=733 thermal first < 10% of max (2.41/30)
t=467 power first < 25% of max (6.62/30)
t=566 power first < 10% of max (2.72/30)
t=848-969 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=733-969 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=733 integrity first < 100 (96.70)
t=969 integrity floor 0.00
t=969 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=85-707 A0.C1 Z0>Z1 37t | gather x2 node8x2 xeno 10u | >Z0 58t | process x2 | deposit x2 biofilter [B 14.0->16.5] | idle 569t in 8 spans (long: t=100-141,t=145-237,t=241-349,t=365-485,t=491-565,t=592-681,t=682-707) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=708-969 A0.C2 Z0>Z1 25t | gather x1 node7 ore 5u | >Z0 23t | idle 160t in 2 spans (long: t=723-775,t=779-887) | turns: 3 dispatch, 3 observe, 0 clock, 0 fail
t=0-969 A0 SUMMARY cycles=2 slots/trip={1: 1, 2: 1} lane_mix={'biofilter': 2, 'thermal': 1} mean_cycle=442t idle=729t (75.2% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 4, 'gather': 3, 'process': 2, 'deposit': 2}
t=97-732 A1.C1 Z0>Z3 25t | gather x1 node10 cryo 5u | >Z0 59t | process x1 | deposit x1 power [P 1.1->3.4] | idle 601t in 5 spans (long: t=108-178,t=182-407,t=419-524,t=530-624,t=625-732) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=733-969 A1.C2 Z0>Z3 22t | gather x1 node10 cryo | >Z0 44t | idle 162t in 2 spans (long: t=744-847,t=851-910) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-969 A1 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 2} mean_cycle=436t idle=763t (78.7% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 4, 'gather': 2, 'process': 1, 'deposit': 1}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=50 max=59 over 34 turns
t=0 E.2 STALE-basis dispatches: 2/19 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=62 max=81 ticks). Per-dispatch flags are in the step list.
t=733-969 E.3 integrity 100.0->0.0 over 10 steps (declining)
t=733 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=733 E.5 n_offline 0->1
t=848 E.6 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=848 E.7 n_offline 1->2
t=975 E.8 terminal_state -> terminal_loss
t=586-969 TERMINAL SEGMENT (last 15 decision turns):
t=586 A0 process(input_slot=1,station=0) -> started +20t [T 5.91 P 1.90 B 15.52]
t=607 A1 observe() -> ok +20t [T 5.43 P 1.11 B 15.30]
t=624 A1 deposit(target=0,slot=1) -> success +17t [T 5.00 P 3.40 B 15.10]
t=648 A0 observe() -> ok +23t [T 4.45 P 2.49 B 14.85]
t=681 A0 deposit(target=0,slot=0) -> success +33t [T 3.63 P 1.16 B 16.47]
t=707 A0 move_to(target_zone=1) -> pending +25t [T 3.01 P 0.13 B 16.18]
t=732 A1 move_to(target_zone=3) -> pending +24t [T 2.41 P 0.00 B 15.91]
t=755 A0 observe() -> ok +22t [T 1.88 P 0.00 B 15.67]
t=775 A0 gather(resource_node=7) -> started +20t [T 1.38 P 0.00 B 15.43]
t=797 A1 observe() -> ok +21t [T 0.87 P 0.00 B 15.20]
t=847 A1 gather(resource_node=10) -> started +50t [T 0.00 P 0.00 B 14.64]
t=870 A0 observe() -> ok +22t [T 0.00 P 0.00 B 14.40]
t=887 A0 move_to(target_zone=0) -> pending +17t [T 0.00 P 0.00 B 14.20]
t=910 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=62) [T 0.00 P 0.00 B 13.94]
t=955 A0 observe() -> ok +44t [T 0.00 P 0.00 B 13.46]
t=565-969 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=565 A0 deposit(target=0,slot=2) -> success +20t [T 6.42 P 2.72 B 15.75]
t=586 A0 process(input_slot=1,station=0) -> started +20t [T 5.91 P 1.90 B 15.52]
t=624 A1 deposit(target=0,slot=1) -> success +17t [T 5.00 P 3.40 B 15.10]
t=681 A0 deposit(target=0,slot=0) -> success +33t [T 3.63 P 1.16 B 16.47]
t=707 A0 move_to(target_zone=1) -> pending +25t [T 3.01 P 0.13 B 16.18]
t=732 A1 move_to(target_zone=3) -> pending +24t [T 2.41 P 0.00 B 15.91]
t=775 A0 gather(resource_node=7) -> started +20t [T 1.38 P 0.00 B 15.43]
t=847 A1 gather(resource_node=10) -> started +50t [T 0.00 P 0.00 B 14.64]
t=887 A0 move_to(target_zone=0) -> pending +17t [T 0.00 P 0.00 B 14.20]
t=910 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=62) [T 0.00 P 0.00 B 13.94]

## C. CONTROLLER TURN USE
t=0-350 dispatch=6 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=350-700 dispatch=7 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=6 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=26-69 longest consecutive observe run: 2 turns, 43 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.38 P 23.98 B 19.71]
t=69 A1 observe() -> ok +43t [T 18.34 P 22.28 B 19.24]
t=84 A0 move_to(target_zone=1) -> pending +15t [T 17.96 P 21.65 B 19.06]
t=96 A1 move_to(target_zone=3) -> pending +11t [T 17.67 P 21.18 B 18.93]
t=122 A0 observe() -> ok +25t [T 17.07 P 20.20 B 18.65]
t=141 A0 gather(resource_node=8) -> started +19t [T 16.59 P 19.41 B 18.43]
t=178 A1 gather(resource_node=10) -> started +36t STALE(arrival_bet,age=81) [T 15.70 P 17.95 B 18.02]
t=204 A0 observe() -> ok +25t [T 15.10 P 16.97 B 17.75]
t=237 A0 gather(resource_node=8) -> started +33t [T 14.29 P 15.63 B 17.37]
t=256 A1 observe() -> ok +18t [T 13.86 P 14.92 B 17.17]
t=311 A0 observe() -> ok +55t [T 12.54 P 12.76 B 16.57]
t=349 A0 move_to(target_zone=0) -> pending +38t [T 11.60 P 11.22 B 16.14]
t=407 A1 move_to(target_zone=0) -> pending +57t [T 10.21 P 8.94 B 15.50]
t=467 A0 observe() -> ok +59t [T 8.79 P 6.62 B 14.84]
t=485 A0 process(input_slot=0,station=0) -> started +18t [T 8.34 P 5.87 B 14.63]
t=506 A1 observe() -> ok +20t [T 7.86 P 5.08 B 14.41]
t=524 A1 process(input_slot=0,station=0) -> started +18t [T 7.40 P 4.34 B 14.20]
t=545 A0 observe() -> ok +20t [T 6.92 P 3.55 B 13.98]
t=565 A0 deposit(target=0,slot=2) -> success +20t [T 6.42 P 2.72 B 15.75]
t=586 A0 process(input_slot=1,station=0) -> started +20t [T 5.91 P 1.90 B 15.52]
t=607 A1 observe() -> ok +20t [T 5.43 P 1.11 B 15.30]
t=624 A1 deposit(target=0,slot=1) -> success +17t [T 5.00 P 3.40 B 15.10]
t=648 A0 observe() -> ok +23t [T 4.45 P 2.49 B 14.85]
t=681 A0 deposit(target=0,slot=0) -> success +33t [T 3.63 P 1.16 B 16.47]
t=707 A0 move_to(target_zone=1) -> pending +25t [T 3.01 P 0.13 B 16.18]
t=732 A1 move_to(target_zone=3) -> pending +24t [T 2.41 P 0.00 B 15.91]
t=755 A0 observe() -> ok +22t [T 1.88 P 0.00 B 15.67]
t=775 A0 gather(resource_node=7) -> started +20t [T 1.38 P 0.00 B 15.43]
t=797 A1 observe() -> ok +21t [T 0.87 P 0.00 B 15.20]
t=847 A1 gather(resource_node=10) -> started +50t [T 0.00 P 0.00 B 14.64]
t=870 A0 observe() -> ok +22t [T 0.00 P 0.00 B 14.40]
t=887 A0 move_to(target_zone=0) -> pending +17t [T 0.00 P 0.00 B 14.20]
t=910 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=62) [T 0.00 P 0.00 B 13.94]
t=955 A0 observe() -> ok +44t [T 0.00 P 0.00 B 13.46]
