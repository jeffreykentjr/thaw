## H. HEADER
t=0-1211 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s204_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=204
t=0-1211 outcome=loss survival=1211/3500 realized_gap=39.31 cv=0.47 turns: decision=49 dispatch=30 dispatch_all=30 observe=19 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1211 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.061 censored=False infra_excluded=False
t=0-1211 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1211 digest_version=1.1 est_tokens=2530 compressed=none warnings=0

## M. BUFFER MILESTONES
t=27 0% T=19.4/30 P=23.9/30 B=19.7/30 I=100.0
t=328 10% T=12.1/30 P=12.1/30 B=16.4/30 I=100.0
t=683 20% T=9.6/30 P=4.1/30 B=12.5/30 I=100.0
t=1040 30% T=1.0/30 P=3.0/30 B=10.5/30 I=62.2
t=789 thermal first < 25% of max (7.06/30)
t=974 thermal first < 10% of max (2.62/30)
t=446 power first < 25% of max (7.45/30)
t=638 power first < 10% of max (2.89/30)
t=1117-1211 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=789-1040 power OFFLINE 251t | at onset: A0 Z1 gather:success, A1 Z3 gather
t=1117-1211 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=789 integrity first < 100 (99.70)
t=1211 integrity floor 0.00
t=1211 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=54-682 A0.C1 Z0>Z1 14t | gather x2 node7x2 ore 10u | >Z0 18t | process x2 | deposit x2 thermal [T 12.1->15.3] | idle 575t in 8 spans (long: t=87-149,t=153-228,t=244-301,t=307-354,t=382-445,t=446-682) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=683-1080 A0.C2 Z0>Z1 20t | gather x1 node8 xeno 5u | >Z0 23t | process x1 | deposit x1 biofilter [B 9.7->11.5] | idle 350t in 5 spans (long: t=698-724,t=728-815,t=831-910,t=921-952,t=953-1080) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1081-1211 A0.C3 Z0>Z1 36t | gather x1 node7 ore 5u | >Z0 ?t | idle 93t in 2 spans (long: t=1096-1145,t=1149-1193) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1211 A0 SUMMARY cycles=3 slots/trip={1: 2, 2: 1} lane_mix={'thermal': 3, 'biofilter': 1} mean_cycle=385t idle=1018t (84.1% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 6, 'gather': 4, 'process': 3, 'deposit': 3}
t=68-702 A1.C1 Z0>Z3 16t | gather x2 node10x2 cryo 10u | >Z0 22t | process x2 | deposit x2 power [P 5.6->5.2] | idle 589t in 8 spans (long: t=103-188,t=192-263,t=275-467,t=473-575,t=576-613,t=619-655,t=656-702) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=703-1116 A1.C2 Z0>Z3 22t | gather x1 node10 cryo 5u | >Z0 21t | process x1 | deposit x1 power [P 0.0->3.0] | idle 374t in 5 spans (long: t=714-756,t=760-859,t=871-1001,t=1012-1039,t=1040-1116) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1117-1211 A1.C3 Z0>Z1 29t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1211 A1 SUMMARY cycles=3 slots/trip={0: 1, 1: 1, 2: 1} lane_mix={'power': 3} mean_cycle=380t idle=963t (79.5% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 5, 'gather': 3, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=32 max=83 over 49 turns
t=0 E.2 STALE-basis dispatches: 5/30 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 5; failed among stale: 0; basis age p50=41 max=64 ticks). Per-dispatch flags are in the step list.
t=789-1040 E.3 integrity 100.0->62.2 over 12 steps (declining)
t=789 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 gather
t=789 E.5 n_offline 0->1
t=1040 E.6 power back ONLINE (offline since t=789)
t=1040 E.7 n_offline 1->0
t=1117-1211 E.8 integrity 62.2->0.0 over 5 steps (declining)
t=1117 E.9 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=1117 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R0>Z1@0.07 move:pending
t=1117 E.11 n_offline 0->2
t=1214 E.12 terminal_state -> terminal_loss
t=839-1211 TERMINAL SEGMENT (last 15 decision turns):
t=839 A1 observe() -> ok +23t [T 5.86 P 0.00 B 10.74]
t=859 A1 move_to(target_zone=0) -> pending +20t [T 5.36 P 0.00 B 10.51]
t=881 A0 observe() -> ok +21t [T 4.86 P 0.00 B 10.27]
t=910 A0 process(input_slot=0,station=0) -> started +29t [T 4.14 P 0.00 B 9.94]
t=934 A0 observe() -> ok +23t [T 3.58 P 0.00 B 9.69]
t=952 A0 deposit(target=0,slot=1) -> success +18t [T 3.13 P 0.00 B 11.48]
t=974 A1 observe() -> ok +21t [T 2.62 P 0.00 B 11.25]
t=1001 A1 process(input_slot=0,station=0) -> started +27t [T 1.95 P 0.00 B 10.94]
t=1023 A1 observe() -> ok +21t [T 1.45 P 0.00 B 10.71]
t=1039 A1 deposit(target=0,slot=1) -> success +16t [T 1.04 P 2.96 B 10.52]
t=1080 A0 move_to(target_zone=1) -> pending +40t [T 0.06 P 1.35 B 10.07]
t=1116 A1 move_to(target_zone=1) -> pending +35t [T 0.00 P 0.00 B 9.67]
t=1145 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.35]
t=1170 A0 observe() -> ok +24t [T 0.00 P 0.00 B 9.08]
t=1193 A0 move_to(target_zone=0) -> pending +23t [T 0.00 P 0.00 B 8.82]
t=815-1211 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=815 A0 move_to(target_zone=0) -> pending +26t [T 6.42 P 0.00 B 10.99]
t=859 A1 move_to(target_zone=0) -> pending +20t [T 5.36 P 0.00 B 10.51]
t=910 A0 process(input_slot=0,station=0) -> started +29t [T 4.14 P 0.00 B 9.94]
t=952 A0 deposit(target=0,slot=1) -> success +18t [T 3.13 P 0.00 B 11.48]
t=1001 A1 process(input_slot=0,station=0) -> started +27t [T 1.95 P 0.00 B 10.94]
t=1039 A1 deposit(target=0,slot=1) -> success +16t [T 1.04 P 2.96 B 10.52]
t=1080 A0 move_to(target_zone=1) -> pending +40t [T 0.06 P 1.35 B 10.07]
t=1116 A1 move_to(target_zone=1) -> pending +35t [T 0.00 P 0.00 B 9.67]
t=1145 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.35]
t=1193 A0 move_to(target_zone=0) -> pending +23t [T 0.00 P 0.00 B 8.82]

## C. CONTROLLER TURN USE
t=0-350 dispatch=9 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=350-700 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:5
t=1050-1400 dispatch=4 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:1
t=27-38 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=27 A0 observe() -> ok +26t [T 19.35 P 23.94 B 19.70]
t=38 A1 observe() -> ok +11t [T 19.09 P 23.50 B 19.58]
t=53 A0 move_to(target_zone=1) -> pending +15t [T 18.70 P 22.87 B 19.40]
t=67 A1 move_to(target_zone=3) -> pending +13t [T 18.37 P 22.32 B 19.25]
t=83 A0 gather(resource_node=7) -> started +15t STALE(arrival_bet,age=29) [T 17.98 P 21.69 B 19.07]
t=99 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=31) [T 17.60 P 21.06 B 18.90]
t=130 A0 observe() -> ok +30t [T 16.88 P 19.88 B 18.56]
t=149 A0 gather(resource_node=7) -> started +19t [T 16.40 P 19.10 B 18.34]
t=168 A1 observe() -> ok +18t [T 15.97 P 18.39 B 18.15]
t=188 A1 gather(resource_node=10) -> started +20t [T 15.46 P 17.56 B 17.91]
t=209 A0 observe() -> ok +20t [T 14.98 P 16.77 B 17.69]
t=228 A0 move_to(target_zone=0) -> pending +19t [T 14.50 P 15.99 B 17.47]
t=247 A1 observe() -> ok +18t [T 14.07 P 15.28 B 17.27]
t=263 A1 move_to(target_zone=0) -> pending +16t [T 13.66 P 14.61 B 17.09]
t=286 A0 observe() -> ok +22t [T 13.14 P 13.74 B 16.84]
t=301 A0 process(input_slot=0,station=0) -> started +15t [T 12.75 P 13.11 B 16.67]
t=328 A0 observe() -> ok +26t [T 12.13 P 12.09 B 16.38]
t=354 A0 deposit(target=0,slot=2) -> success +26t [T 14.48 P 11.03 B 16.08]
t=376 A0 process(input_slot=1,station=0) -> started +21t [T 13.95 P 10.16 B 15.84]
t=402 A1 observe() -> ok +25t [T 13.35 P 9.18 B 15.56]
t=421 A0 observe() -> ok +19t [T 12.90 P 8.43 B 15.35]
t=445 A0 deposit(target=0,slot=0) -> success +24t [T 15.30 P 7.45 B 15.08]
t=467 A1 process(input_slot=0,station=0) -> started +21t [T 14.77 P 6.58 B 14.83]
t=492 A1 observe() -> ok +24t [T 14.19 P 5.63 B 14.57]
t=575 A1 deposit(target=0,slot=2) -> success +83t [T 12.18 P 5.33 B 13.64]
t=613 A1 process(input_slot=1,station=0) -> started +37t [T 11.26 P 3.83 B 13.22]
t=638 A1 observe() -> ok +24t [T 10.69 P 2.89 B 12.96]
t=655 A1 deposit(target=0,slot=0) -> success +17t [T 10.26 P 5.18 B 12.76]
t=682 A0 move_to(target_zone=1) -> pending +26t [T 9.61 P 4.12 B 12.46]
t=702 A1 move_to(target_zone=3) -> pending +19t [T 9.13 P 3.33 B 12.24]
t=724 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=41) [T 8.60 P 2.46 B 12.00]
t=756 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=53) [T 7.83 P 1.20 B 11.64]
t=789 A0 observe() -> ok +32t [T 7.06 P 0.00 B 11.29]
t=815 A0 move_to(target_zone=0) -> pending +26t [T 6.42 P 0.00 B 10.99]
t=839 A1 observe() -> ok +23t [T 5.86 P 0.00 B 10.74]
t=859 A1 move_to(target_zone=0) -> pending +20t [T 5.36 P 0.00 B 10.51]
t=881 A0 observe() -> ok +21t [T 4.86 P 0.00 B 10.27]
t=910 A0 process(input_slot=0,station=0) -> started +29t [T 4.14 P 0.00 B 9.94]
t=934 A0 observe() -> ok +23t [T 3.58 P 0.00 B 9.69]
t=952 A0 deposit(target=0,slot=1) -> success +18t [T 3.13 P 0.00 B 11.48]
t=974 A1 observe() -> ok +21t [T 2.62 P 0.00 B 11.25]
t=1001 A1 process(input_slot=0,station=0) -> started +27t [T 1.95 P 0.00 B 10.94]
t=1023 A1 observe() -> ok +21t [T 1.45 P 0.00 B 10.71]
t=1039 A1 deposit(target=0,slot=1) -> success +16t [T 1.04 P 2.96 B 10.52]
t=1080 A0 move_to(target_zone=1) -> pending +40t [T 0.06 P 1.35 B 10.07]
t=1116 A1 move_to(target_zone=1) -> pending +35t [T 0.00 P 0.00 B 9.67]
t=1145 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=64) [T 0.00 P 0.00 B 9.35]
t=1170 A0 observe() -> ok +24t [T 0.00 P 0.00 B 9.08]
t=1193 A0 move_to(target_zone=0) -> pending +23t [T 0.00 P 0.00 B 8.82]
