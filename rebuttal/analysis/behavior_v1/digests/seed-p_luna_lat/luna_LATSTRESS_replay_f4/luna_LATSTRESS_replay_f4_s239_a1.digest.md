## H. HEADER
t=0-1176 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s239_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=239
t=0-1176 outcome=loss survival=1176/3500 realized_gap=34.06 cv=0.50 turns: decision=38 dispatch=28 dispatch_all=28 observe=5 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1176 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.041 censored=False infra_excluded=False
t=0-1176 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1176 digest_version=1.1 est_tokens=2818 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=315 10% T=12.4/30 P=12.6/30 B=16.5/30 I=100.0
t=689 20% T=9.5/30 P=0.9/30 B=12.4/30 I=100.0
t=1045 30% T=0.9/30 P=0.0/30(OFF) B=10.5/30 I=61.3
t=776 thermal first < 25% of max (7.38/30)
t=978 thermal first < 10% of max (2.53/30)
t=465 power first < 25% of max (6.70/30)
t=657 power first < 10% of max (2.14/30)
t=1088-1176 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=715-776 power OFFLINE 61t | at onset: A0 Z0 process:started, A1 Z0 process
t=887-1176 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=715 integrity first < 100 (99.40)
t=1176 integrity floor 0.00
t=1176 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=65-908 A0.C1 Z0>Z1 16t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 25t | process x3 | deposit x2 thermal [T 10.2->10.9] deposit x1 biofilter [B 11.2->12.7] | idle 771t in 14 spans (long: t=80-109,t=113-172,t=176-212,t=216-265,t=281-353,t=359-408,t=409-436,t=437-464,t=470-605,t=631-714,t=725-795,t=796-837,t=838-908) | turns: 11 dispatch, 1 observe, 0 clock, 3 fail
t=909-1176 A0.C2 Z0>Z1 26t | gather x2 node7 node8 ore/xeno 5u | >Z0 38t | process x1 | idle 206t in 4 spans (long: t=924-977,t=981-1011,t=1015-1087,t=1103-1154) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=0-1176 A0 SUMMARY cycles=2 slots/trip={2: 1, 3: 1} lane_mix={'thermal': 3, 'biofilter': 2} mean_cycle=555t idle=977t (83.1% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 5, 'process': 4, 'deposit': 6}
t=81-886 A1.C1 Z0>Z3 29t | gather x3 node10x3 cryo 10u | >Z0 24t | process x2 | deposit x2 power [P 6.7->3.0] | idle 754t in 11 spans (long: t=92-147,t=151-190,t=194-240,t=244-290,t=302-378,t=384-501,t=502-656,t=657-688,t=694-753,t=776-886) | turns: 9 dispatch, 0 observe, 0 clock, 2 fail
t=887-1176 A1.C2 Z0>Z3 22t | gather x1 node10 cryo 5u | >Z0 43t | idle 142t in 2 spans (long: t=898-954,t=958-1044) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-1176 A1 SUMMARY cycles=2 slots/trip={1: 1, 3: 1} lane_mix={'power': 4} mean_cycle=547t idle=896t (76.2% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 4, 'gather': 4, 'process': 2, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=26 p90=41 max=103 over 38 turns
t=0 E.2 STALE-basis dispatches: 18/33 dispatch turns (basis action already ended: 14; arrival bets while basis showed en route: 4; failed among stale: 4; basis age p50=62 max=140 ticks). Per-dispatch flags are in the step list.
t=408 E.3 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,xeno5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=354); STALE basis t=354 showed process in flight, ended ~t=359
t=605 E.4 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=465); STALE basis t=465 showed process in flight, ended ~t=470
t=656 E.5 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=502)
t=715-776 E.6 integrity 100.0->90.4 over 3 steps (declining)
t=715 E.7 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=715 E.8 n_offline 0->1
t=753 E.9 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=689); STALE basis t=689 showed process in flight, ended ~t=694
t=776 E.10 power back ONLINE (offline since t=715)
t=776 E.11 n_offline 1->0
t=795 E.12 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=715); STALE basis t=715 showed process in flight, ended ~t=725
t=887-1176 E.13 integrity 90.4->0.0 over 11 steps (declining)
t=887 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=887 E.15 n_offline 0->1
t=1088 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=1088 E.17 n_offline 1->2
t=1179 E.18 terminal_state -> terminal_loss
t=714-1176 TERMINAL SEGMENT (last 15 decision turns):
t=714 A0 process(input_slot=1,station=0) -> started +25t [T 8.84 P 0.00 B 12.11]
t=753 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +38t STALE(ended,age=64) [T 7.90 P 0.00 B 11.68]
t=775 A1 deposit(target=0,slot=0) -> success +21t [T 7.38 P 2.96 B 11.43]
t=795 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=80) [T 6.90 P 2.17 B 11.21]
t=837 A0 deposit(target=0,slot=0) -> success +41t [T 5.89 P 0.52 B 12.75]
t=886 A1 move_to(target_zone=3) -> pending +48t [T 4.71 P 0.00 B 12.21]
t=908 A0 move_to(target_zone=1) -> pending +21t [T 4.18 P 0.00 B 11.96]
t=935 A1 observe() -> ok +26t [T 3.56 P 0.00 B 11.68]
t=954 A1 gather(resource_node=10) -> started +19t [T 3.08 P 0.00 B 11.46]
t=977 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=68) [T 2.53 P 0.00 B 11.20]
t=1011 A0 gather(resource_node=8) -> started +33t STALE(ended,age=33) [T 1.71 P 0.00 B 10.83]
t=1044 A1 move_to(target_zone=0) -> pending +32t STALE(ended,age=89) [T 0.92 P 0.00 B 10.46]
t=1087 A0 move_to(target_zone=0) -> pending +42t STALE(ended,age=75) [T 0.00 P 0.00 B 9.99]
t=1126 A0 observe() -> ok +38t [T 0.00 P 0.00 B 9.57]
t=1154 A0 process(input_slot=0,station=0) -> started +28t [T 0.00 P 0.00 B 9.25]
t=795-1176 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=795 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=80) [T 6.90 P 2.17 B 11.21]
t=837 A0 deposit(target=0,slot=0) -> success +41t [T 5.89 P 0.52 B 12.75]
t=886 A1 move_to(target_zone=3) -> pending +48t [T 4.71 P 0.00 B 12.21]
t=908 A0 move_to(target_zone=1) -> pending +21t [T 4.18 P 0.00 B 11.96]
t=954 A1 gather(resource_node=10) -> started +19t [T 3.08 P 0.00 B 11.46]
t=977 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=68) [T 2.53 P 0.00 B 11.20]
t=1011 A0 gather(resource_node=8) -> started +33t STALE(ended,age=33) [T 1.71 P 0.00 B 10.83]
t=1044 A1 move_to(target_zone=0) -> pending +32t STALE(ended,age=89) [T 0.92 P 0.00 B 10.46]
t=1087 A0 move_to(target_zone=0) -> pending +42t STALE(ended,age=75) [T 0.00 P 0.00 B 9.99]
t=1154 A0 process(input_slot=0,station=0) -> started +28t [T 0.00 P 0.00 B 9.25]

## C. CONTROLLER TURN USE
t=0-350 dispatch=10 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=350-700 dispatch=10 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=11 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:4
t=1050-1400 dispatch=2 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2
t=24-38 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=38 A1 observe() -> ok +14t [T 19.09 P 23.50 B 19.58]
t=64 A0 move_to(target_zone=1) -> pending +26t [T 18.44 P 22.44 B 19.28]
t=80 A1 move_to(target_zone=3) -> pending +15t [T 18.06 P 21.81 B 19.11]
t=109 A0 gather(resource_node=7) -> started +28t STALE(arrival_bet,age=44) [T 17.36 P 20.67 B 18.79]
t=147 A1 gather(resource_node=10) -> started +37t STALE(arrival_bet,age=66) [T 16.45 P 19.17 B 18.37]
t=172 A0 gather(resource_node=8) -> started +24t STALE(ended,age=62) [T 15.85 P 18.19 B 18.09]
t=190 A1 gather(resource_node=10) -> started +17t STALE(ended,age=42) [T 15.42 P 17.48 B 17.89]
t=212 A0 gather(resource_node=7) -> started +21t STALE(ended,age=39) [T 14.89 P 16.62 B 17.65]
t=240 A1 gather(resource_node=10) -> started +27t STALE(ended,age=49) [T 14.22 P 15.51 B 17.34]
t=265 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=52) [T 13.62 P 14.53 B 17.06]
t=290 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=49) [T 13.02 P 13.55 B 16.79]
t=315 A0 observe() -> ok +24t [T 12.44 P 12.60 B 16.52]
t=353 A0 process(input_slot=0,station=0) -> started +38t [T 11.50 P 11.07 B 16.09]
t=378 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=87) [T 10.90 P 10.08 B 15.82]
t=408 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +29t STALE(ended,age=54) [T 10.18 P 8.90 B 15.48]
t=436 A0 deposit(target=0,slot=3) -> success +27t [T 12.51 P 7.80 B 15.18]
t=464 A0 process(input_slot=2,station=0) -> started +27t [T 11.84 P 6.70 B 14.87]
t=501 A1 deposit(target=0,slot=3) -> success +36t STALE(ended,age=122) [T 10.95 P 8.24 B 14.46]
t=605 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +103t STALE(ended,age=140) [T 8.46 P 4.15 B 13.31]
t=630 A0 deposit(target=0,slot=0) -> success +24t [T 10.86 P 3.16 B 13.03]
t=656 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +25t [T 10.23 P 2.14 B 12.75]
t=688 A1 process(input_slot=1,station=0) -> started +31t [T 9.46 P 0.88 B 12.39]
t=714 A0 process(input_slot=1,station=0) -> started +25t [T 8.84 P 0.00 B 12.11]
t=753 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +38t STALE(ended,age=64) [T 7.90 P 0.00 B 11.68]
t=775 A1 deposit(target=0,slot=0) -> success +21t [T 7.38 P 2.96 B 11.43]
t=795 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=80) [T 6.90 P 2.17 B 11.21]
t=837 A0 deposit(target=0,slot=0) -> success +41t [T 5.89 P 0.52 B 12.75]
t=886 A1 move_to(target_zone=3) -> pending +48t [T 4.71 P 0.00 B 12.21]
t=908 A0 move_to(target_zone=1) -> pending +21t [T 4.18 P 0.00 B 11.96]
t=935 A1 observe() -> ok +26t [T 3.56 P 0.00 B 11.68]
t=954 A1 gather(resource_node=10) -> started +19t [T 3.08 P 0.00 B 11.46]
t=977 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=68) [T 2.53 P 0.00 B 11.20]
t=1011 A0 gather(resource_node=8) -> started +33t STALE(ended,age=33) [T 1.71 P 0.00 B 10.83]
t=1044 A1 move_to(target_zone=0) -> pending +32t STALE(ended,age=89) [T 0.92 P 0.00 B 10.46]
t=1087 A0 move_to(target_zone=0) -> pending +42t STALE(ended,age=75) [T 0.00 P 0.00 B 9.99]
t=1126 A0 observe() -> ok +38t [T 0.00 P 0.00 B 9.57]
t=1154 A0 process(input_slot=0,station=0) -> started +28t [T 0.00 P 0.00 B 9.25]
