## H. HEADER
t=0-1402 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s234_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=234
t=0-1402 outcome=loss survival=1402/3500 realized_gap=34.26 cv=0.48 turns: decision=50 dispatch=39 dispatch_all=39 observe=11 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.064 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=2935 compressed=none warnings=0

## M. BUFFER MILESTONES
t=28 0% T=19.3/30 P=23.9/30 B=19.7/30 I=100.0
t=337 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=699 20% T=12.2/30 P=2.2/30 B=12.3/30 I=93.4
t=1047 30% T=6.9/30 P=0.8/30 B=8.4/30 I=80.6
t=1397 40% T=0.0/30(OFF) P=0.0/30(OFF) B=4.6/30 I=2.4
t=913 thermal first < 25% of max (7.09/30)
t=1234 thermal first < 10% of max (2.38/30)
t=456 power first < 25% of max (7.05/30)
t=561 power first < 10% of max (2.92/30)
t=1149 biofilter first < 25% of max (7.32/30)
t=1365-1402 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 process:started
t=641-680 power OFFLINE 39t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=838-860 power OFFLINE 22t | at onset: A0 Z0 process, A1 Z0 process:success
t=946-993 power OFFLINE 47t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=1070-1402 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=641 integrity first < 100 (99.10)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=63-1046 A0.C1 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 30t | process x4 | deposit x4 thermal [T 7.8->9.3] | idle 908t in 14 spans (long: t=78-103,t=107-189,t=193-251,t=255-317,t=352-386,t=412-455,t=461-539,t=561-586,t=587-812,t=818-945,t=946-1046) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=1047-1402 A0.C2 Z0>Z1 23t | gather x3 node8x3 xeno 10u | >Z0 21t | process x1 | idle 191t in 5 spans (long: t=1062-1091,t=1095-1148,t=1152-1200,t=1204-1233,t=1249-1281) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=669t idle=1099t (78.4% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 7, 'process': 5, 'deposit': 4}
t=83-1069 A1.C1 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 24t | process x4 | deposit x4 power [P 0.0->3.0] | idle 914t in 14 spans (long: t=94-156,t=160-209,t=213-278,t=282-366,t=370-431,t=443-640,t=651-679,t=704-755,t=756-781,t=787-859,t=860-885,t=891-992,t=993-1069) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=1070-1402 A1.C2 Z0>Z3 22t | gather x2 node10x2 cryo 5u | >Z0 27t | process x1 | idle 263t in 4 spans (long: t=1081-1118,t=1122-1177,t=1181-1254,t=1266-1364) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=659t idle=1177t (84.0% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 4, 'gather': 6, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=25 p90=39 max=53 over 50 turns
t=0 E.2 STALE-basis dispatches: 21/39 dispatch turns (basis action already ended: 15; arrival bets while basis showed en route: 6; failed among stale: 0; basis age p50=52 max=87 ticks). Per-dispatch flags are in the step list.
t=641-680 E.3 integrity 100.0->93.4 over 3 steps (declining)
t=641 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=641 E.5 n_offline 0->1
t=680 E.6 power back ONLINE (offline since t=641)
t=680 E.7 n_offline 1->0
t=838-860 E.8 integrity 93.4->89.2 over 2 steps (declining)
t=838 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=838 E.10 n_offline 0->1
t=860 E.11 power back ONLINE (offline since t=838)
t=860 E.12 n_offline 1->0
t=946-993 E.13 integrity 89.2->80.6 over 3 steps (declining)
t=946 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=946 E.15 n_offline 0->1
t=993 E.16 power back ONLINE (offline since t=946)
t=993 E.17 n_offline 1->0
t=1070-1402 E.18 integrity 80.6->0.0 over 13 steps (declining)
t=1070 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1070 E.20 n_offline 0->1
t=1365 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1365 E.22 n_offline 1->2
t=1406 E.23 terminal_state -> terminal_loss
t=971-1402 TERMINAL SEGMENT (last 15 decision turns):
t=971 A1 observe() -> ok +25t [T 8.70 P 0.00 B 9.28]
t=992 A1 deposit(target=0,slot=0) -> success +21t [T 8.17 P 2.96 B 9.04]
t=1046 A0 move_to(target_zone=1) -> pending +53t [T 6.87 P 0.84 B 8.44]
t=1069 A1 move_to(target_zone=3) -> pending +22t [T 6.32 P 0.00 B 8.19]
t=1091 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=44) [T 5.79 P 0.00 B 7.94]
t=1118 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=48) [T 5.14 P 0.00 B 7.65]
t=1148 A0 gather(resource_node=8) -> started +29t STALE(ended,age=56) [T 4.42 P 0.00 B 7.32]
t=1177 A1 gather(resource_node=10) -> started +28t STALE(ended,age=58) [T 3.73 P 0.00 B 7.00]
t=1200 A0 gather(resource_node=8) -> started +22t STALE(ended,age=51) [T 3.18 P 0.00 B 6.74]
t=1233 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 2.38 P 0.00 B 6.38]
t=1254 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=76) [T 1.88 P 0.00 B 6.15]
t=1281 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=47) [T 1.23 P 0.00 B 5.85]
t=1321 A1 observe() -> ok +39t [T 0.30 P 0.00 B 5.42]
t=1364 A1 process(input_slot=0,station=0) -> started +43t [T 0.00 P 0.00 B 4.93]
t=1397 A1 observe() -> ok +32t [T 0.00 P 0.00 B 4.58]
t=1069-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1069 A1 move_to(target_zone=3) -> pending +22t [T 6.32 P 0.00 B 8.19]
t=1091 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=44) [T 5.79 P 0.00 B 7.94]
t=1118 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=48) [T 5.14 P 0.00 B 7.65]
t=1148 A0 gather(resource_node=8) -> started +29t STALE(ended,age=56) [T 4.42 P 0.00 B 7.32]
t=1177 A1 gather(resource_node=10) -> started +28t STALE(ended,age=58) [T 3.73 P 0.00 B 7.00]
t=1200 A0 gather(resource_node=8) -> started +22t STALE(ended,age=51) [T 3.18 P 0.00 B 6.74]
t=1233 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 2.38 P 0.00 B 6.38]
t=1254 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=76) [T 1.88 P 0.00 B 6.15]
t=1281 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=47) [T 1.23 P 0.00 B 5.85]
t=1364 A1 process(input_slot=0,station=0) -> started +43t [T 0.00 P 0.00 B 4.93]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=350-700 dispatch=11 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=700-1050 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:5
t=1050-1400 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=28-42 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=28 A0 observe() -> ok +27t [T 19.33 P 23.90 B 19.69]
t=42 A1 observe() -> ok +14t [T 18.99 P 23.35 B 19.54]
t=62 A0 move_to(target_zone=1) -> pending +20t [T 18.49 P 22.52 B 19.30]
t=82 A1 move_to(target_zone=3) -> pending +19t [T 18.01 P 21.73 B 19.08]
t=103 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=40) [T 17.50 P 20.91 B 18.85]
t=156 A1 gather(resource_node=10) -> started +52t STALE(arrival_bet,age=73) [T 16.23 P 18.82 B 18.27]
t=189 A0 gather(resource_node=7) -> started +32t STALE(ended,age=85) [T 15.44 P 17.52 B 17.90]
t=209 A1 gather(resource_node=10) -> started +19t STALE(ended,age=52) [T 14.96 P 16.73 B 17.68]
t=251 A0 gather(resource_node=7) -> started +41t STALE(ended,age=61) [T 13.95 P 15.08 B 17.22]
t=278 A1 gather(resource_node=10) -> started +26t STALE(ended,age=68) [T 13.30 P 14.02 B 16.92]
t=317 A0 gather(resource_node=7) -> started +38t STALE(ended,age=65) [T 12.37 P 12.48 B 16.49]
t=336 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 11.91 P 11.74 B 16.28]
t=366 A1 gather(resource_node=10) -> started +29t STALE(ended,age=87) [T 11.19 P 10.55 B 15.95]
t=386 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=49) [T 10.71 P 9.77 B 15.73]
t=406 A0 process(input_slot=1,station=0) -> started +19t STALE(ended,age=19) [T 10.23 P 8.98 B 15.51]
t=431 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=64) [T 9.63 P 8.00 B 15.23]
t=455 A0 process(input_slot=2,station=0) -> started +23t STALE(ended,age=48) [T 9.06 P 7.05 B 14.97]
t=507 A0 observe() -> ok +51t [T 7.83 P 5.04 B 14.40]
t=539 A0 deposit(target=0,slot=0) -> success +32t [T 10.04 P 3.75 B 14.04]
t=560 A0 deposit(target=0,slot=1) -> success +20t [T 12.54 P 2.92 B 13.81]
t=586 A0 deposit(target=0,slot=2) -> success +25t [T 14.91 P 1.90 B 13.52]
t=616 A1 observe() -> ok +29t [T 14.22 P 0.75 B 13.20]
t=640 A1 process(input_slot=0,station=0) -> started +24t [T 13.62 P 0.00 B 12.92]
t=663 A1 observe() -> ok +22t [T 13.09 P 0.00 B 12.68]
t=679 A1 deposit(target=0,slot=0) -> success +16t [T 12.68 P 2.96 B 12.49]
t=698 A1 process(input_slot=1,station=0) -> started +18t [T 12.22 P 2.21 B 12.28]
t=726 A1 observe() -> ok +27t [T 11.58 P 1.15 B 11.99]
t=755 A1 deposit(target=0,slot=0) -> success +29t [T 10.86 P 2.97 B 11.65]
t=781 A1 process(input_slot=2,station=0) -> started +25t [T 10.23 P 1.95 B 11.37]
t=812 A0 process(input_slot=3,station=0) -> started +30t [T 9.49 P 0.73 B 11.02]
t=838 A1 observe() -> ok +25t [T 8.89 P 0.00 B 10.75]
t=859 A1 deposit(target=0,slot=0) -> success +21t [T 8.36 P 2.96 B 10.51]
t=885 A1 process(input_slot=3,station=0) -> started +25t [T 7.74 P 1.94 B 10.22]
t=913 A0 observe() -> ok +27t [T 7.09 P 0.87 B 9.92]
t=945 A0 deposit(target=0,slot=0) -> success +32t [T 9.30 P 0.00 B 9.56]
t=971 A1 observe() -> ok +25t [T 8.70 P 0.00 B 9.28]
t=992 A1 deposit(target=0,slot=0) -> success +21t [T 8.17 P 2.96 B 9.04]
t=1046 A0 move_to(target_zone=1) -> pending +53t [T 6.87 P 0.84 B 8.44]
t=1069 A1 move_to(target_zone=3) -> pending +22t [T 6.32 P 0.00 B 8.19]
t=1091 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=44) [T 5.79 P 0.00 B 7.94]
t=1118 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=48) [T 5.14 P 0.00 B 7.65]
t=1148 A0 gather(resource_node=8) -> started +29t STALE(ended,age=56) [T 4.42 P 0.00 B 7.32]
t=1177 A1 gather(resource_node=10) -> started +28t STALE(ended,age=58) [T 3.73 P 0.00 B 7.00]
t=1200 A0 gather(resource_node=8) -> started +22t STALE(ended,age=51) [T 3.18 P 0.00 B 6.74]
t=1233 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 2.38 P 0.00 B 6.38]
t=1254 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=76) [T 1.88 P 0.00 B 6.15]
t=1281 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=47) [T 1.23 P 0.00 B 5.85]
t=1321 A1 observe() -> ok +39t [T 0.30 P 0.00 B 5.42]
t=1364 A1 process(input_slot=0,station=0) -> started +43t [T 0.00 P 0.00 B 4.93]
t=1397 A1 observe() -> ok +32t [T 0.00 P 0.00 B 4.58]
