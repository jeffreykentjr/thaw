## H. HEADER
t=0-1402 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s232_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=232
t=0-1402 outcome=loss survival=1402/3500 realized_gap=34.08 cv=0.52 turns: decision=45 dispatch=34 dispatch_all=34 observe=6 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.054 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=3160 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=343 10% T=11.8/30 P=11.5/30 B=16.2/30 I=100.0
t=690 20% T=12.4/30 P=0.8/30 B=12.4/30 I=100.0
t=1048 30% T=3.8/30 P=0.0/30(OFF) B=8.4/30 I=72.2
t=1358 40% T=0.0/30(OFF) P=0.0/30(OFF) B=5.0/30 I=25.9
t=902 thermal first < 25% of max (7.35/30)
t=1092 thermal first < 10% of max (2.79/30)
t=480 power first < 25% of max (6.11/30)
t=644 power first < 10% of max (2.65/30)
t=1142 biofilter first < 25% of max (7.39/30)
t=1358-1402 thermal OFFLINE until death/horizon | at onset: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=743-764 power OFFLINE 21t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=933-1256 power OFFLINE 323t | at onset: A0 Z1 move:success, A1 Z3 move
t=1358-1402 power OFFLINE until death/horizon | at onset: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=743 integrity first < 100 (95.20)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=63-883 A0.C1 Z0>Z1 30t | gather x3 node7x3 ore 10u | >Z0 34t | process x3 | deposit x3 thermal [T 7.6->12.4] | idle 756t in 11 spans (long: t=78-205,t=209-276,t=280-312,t=316-366,t=382-442,t=448-516,t=540-643,t=690-883) | turns: 11 dispatch, 2 observe, 0 clock, 0 fail
t=884-1402 A0.C2 Z0>Z1 18t | gather x2 node7x2 ore 5u | >Z0 24t | process x2 | deposit x1 thermal [T 1.6->4.0] | idle 415t in 8 spans (long: t=899-954,t=958-1000,t=1039-1091,t=1102-1141,t=1165-1307,t=1313-1357) | turns: 7 dispatch, 2 observe, 0 clock, 2 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={2: 1, 3: 1} lane_mix={'thermal': 5} mean_cycle=669t idle=1171t (83.5% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 4, 'gather': 5, 'process': 5, 'deposit': 6}
t=93-901 A1.C1 Z0>Z3 45t | gather x3 node10x3 cryo 10u | >Z0 20t | process x3 | deposit x3 power [P 3.7->3.3] | idle 750t in 13 spans (long: t=104-253,t=257-294,t=298-342,t=346-400,t=412-479,t=485-587,t=588-708,t=714-742,t=831-901) | turns: 11 dispatch, 0 observe, 0 clock, 2 fail
t=902-1402 A1.C2 Z0>Z3 31t | gather x1 node10 cryo | >Z0 21t | process x1 | deposit x1 power [P 0.0->3.0] | idle 314t in 5 spans (long: t=913-978,t=982-1047,t=1059-1119,t=1130-1204,t=1205-1255) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=0-1402 A1 SUMMARY cycles=2 slots/trip={1: 1, 3: 1} lane_mix={'power': 4} mean_cycle=654t idle=1064t (75.9% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 4, 'process': 4, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=50 max=67 over 45 turns
t=0 E.2 STALE-basis dispatches: 22/39 dispatch turns (basis action already ended: 18; arrival bets while basis showed en route: 4; failed among stale: 5; basis age p50=49 max=160 ticks). Per-dispatch flags are in the step list.
t=742 E.3 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=709); STALE basis t=709 showed process in flight, ended ~t=714
t=743-764 E.4 integrity 100.0->92.2 over 2 steps (declining)
t=743 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=743 E.6 n_offline 0->1
t=764 E.7 power back ONLINE (offline since t=743)
t=764 E.8 n_offline 1->0
t=809 E.9 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=786); STALE basis t=786 showed process in flight, ended ~t=791
t=933-1256 E.10 integrity 92.2->41.2 over 13 steps (declining)
t=933 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=933 E.12 n_offline 0->1
t=1141 E.13 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1092); STALE basis t=1092 showed process in flight, ended ~t=1102
t=1204 E.14 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1120); STALE basis t=1120 showed process in flight, ended ~t=1130
t=1256 E.15 power back ONLINE (offline since t=933)
t=1256 E.16 n_offline 1->0
t=1357 E.17 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1308); STALE basis t=1308 showed process in flight, ended ~t=1313
t=1358-1402 E.18 integrity 41.2->0.0 over 2 steps (declining)
t=1358 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=1358 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=1358 E.21 n_offline 0->2
t=1405 E.22 terminal_state -> terminal_loss
t=933-1402 TERMINAL SEGMENT (last 15 decision turns):
t=933 A0 observe() -> ok +31t [T 6.61 P 0.00 B 9.70]
t=954 A0 gather(resource_node=7) -> started +21t [T 6.08 P 0.00 B 9.46]
t=978 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=76) [T 5.50 P 0.00 B 9.19]
t=1000 A0 gather(resource_node=7) -> started +21t STALE(ended,age=45) [T 4.98 P 0.00 B 8.95]
t=1023 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 4.42 P 0.00 B 8.70]
t=1047 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=68) [T 3.85 P 0.00 B 8.43]
t=1069 A0 observe() -> ok +21t [T 3.34 P 0.00 B 8.20]
t=1091 A0 process(input_slot=0,station=0) -> started +22t [T 2.79 P 0.00 B 7.94]
t=1119 A1 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=71) [T 2.12 P 0.00 B 7.64]
t=1141 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=49) [T 1.59 P 0.00 B 7.39]
t=1164 A0 deposit(target=0,slot=2) -> success +22t [T 4.04 P 0.00 B 7.14]
t=1204 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +39t STALE(ended,age=84) [T 3.08 P 0.00 B 6.70]
t=1255 A1 deposit(target=0,slot=1) -> success +50t [T 1.86 P 2.96 B 6.13]
t=1307 A0 process(input_slot=1,station=0) -> started +51t [T 0.61 P 0.91 B 5.56]
t=1357 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +49t STALE(ended,age=49) [T 0.00 P 0.00 B 5.01]
t=1023-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1023 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 4.42 P 0.00 B 8.70]
t=1047 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=68) [T 3.85 P 0.00 B 8.43]
t=1091 A0 process(input_slot=0,station=0) -> started +22t [T 2.79 P 0.00 B 7.94]
t=1119 A1 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=71) [T 2.12 P 0.00 B 7.64]
t=1141 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=49) [T 1.59 P 0.00 B 7.39]
t=1164 A0 deposit(target=0,slot=2) -> success +22t [T 4.04 P 0.00 B 7.14]
t=1204 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +39t STALE(ended,age=84) [T 3.08 P 0.00 B 6.70]
t=1255 A1 deposit(target=0,slot=1) -> success +50t [T 1.86 P 2.96 B 6.13]
t=1307 A0 process(input_slot=1,station=0) -> started +51t [T 0.61 P 0.91 B 5.56]
t=1357 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +49t STALE(ended,age=49) [T 0.00 P 0.00 B 5.01]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=350-700 dispatch=10 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:3
t=700-1050 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:7
t=1050-1400 dispatch=8 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:3 A1:2
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=23-42 longest consecutive observe run: 2 turns, 19 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.45 P 24.09 B 19.75]
t=42 A1 observe() -> ok +19t [T 18.99 P 23.35 B 19.54]
t=62 A0 move_to(target_zone=1) -> pending +20t [T 18.49 P 22.52 B 19.30]
t=92 A1 move_to(target_zone=3) -> pending +29t [T 17.77 P 21.34 B 18.97]
t=138 A0 observe() -> ok +45t [T 16.69 P 19.57 B 18.48]
t=205 A0 gather(resource_node=7) -> started +67t [T 15.06 P 16.89 B 17.73]
t=253 A1 gather(resource_node=10) -> started +47t STALE(arrival_bet,age=160) [T 13.90 P 15.00 B 17.20]
t=276 A0 gather(resource_node=7) -> started +22t STALE(ended,age=70) [T 13.35 P 14.10 B 16.94]
t=294 A1 gather(resource_node=10) -> started +17t STALE(ended,age=40) [T 12.92 P 13.39 B 16.74]
t=312 A0 gather(resource_node=7) -> started +17t STALE(ended,age=35) [T 12.49 P 12.68 B 16.54]
t=342 A1 gather(resource_node=10) -> started +29t STALE(ended,age=47) [T 11.77 P 11.50 B 16.21]
t=366 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=53) [T 11.19 P 10.55 B 15.95]
t=400 A1 move_to(target_zone=0) -> pending +33t STALE(ended,age=57) [T 10.38 P 9.22 B 15.57]
t=421 A0 observe() -> ok +20t [T 9.90 P 8.43 B 15.35]
t=442 A0 process(input_slot=0,station=0) -> started +21t [T 9.37 P 7.56 B 15.11]
t=479 A1 process(input_slot=0,station=0) -> started +36t STALE(arrival_bet,age=78) [T 8.48 P 6.11 B 14.70]
t=516 A0 process(input_slot=1,station=0) -> started +36t STALE(ended,age=73) [T 7.59 P 4.65 B 14.29]
t=539 A0 deposit(target=0,slot=3) -> success +22t STALE(ended,age=22) [T 10.04 P 3.75 B 14.04]
t=587 A1 deposit(target=0,slot=3) -> success +47t STALE(ended,age=107) [T 8.89 P 4.86 B 13.51]
t=643 A0 process(input_slot=2,station=0) -> started +55t [T 7.54 P 2.65 B 12.89]
t=668 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=24) [T 9.94 P 1.67 B 12.61]
t=689 A0 deposit(target=0,slot=1) -> success +20t [T 12.44 P 0.84 B 12.38]
t=708 A1 process(input_slot=1,station=0) -> started +18t [T 11.98 P 0.09 B 12.17]
t=742 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +33t STALE(ended,age=33) [T 11.17 P 0.00 B 11.80]
t=763 A1 deposit(target=0,slot=0) -> success +20t [T 10.66 P 2.96 B 11.57]
t=785 A1 process(input_slot=2,station=0) -> started +21t [T 10.14 P 2.09 B 11.32]
t=809 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +23t STALE(ended,age=23) [T 9.56 P 1.15 B 11.06]
t=830 A1 deposit(target=0,slot=0) -> success +20t [T 9.06 P 3.32 B 10.83]
t=883 A0 move_to(target_zone=1) -> pending +52t [T 7.78 P 1.24 B 10.24]
t=901 A1 move_to(target_zone=3) -> pending +17t [T 7.35 P 0.53 B 10.04]
t=933 A0 observe() -> ok +31t [T 6.61 P 0.00 B 9.70]
t=954 A0 gather(resource_node=7) -> started +21t [T 6.08 P 0.00 B 9.46]
t=978 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=76) [T 5.50 P 0.00 B 9.19]
t=1000 A0 gather(resource_node=7) -> started +21t STALE(ended,age=45) [T 4.98 P 0.00 B 8.95]
t=1023 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 4.42 P 0.00 B 8.70]
t=1047 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=68) [T 3.85 P 0.00 B 8.43]
t=1069 A0 observe() -> ok +21t [T 3.34 P 0.00 B 8.20]
t=1091 A0 process(input_slot=0,station=0) -> started +22t [T 2.79 P 0.00 B 7.94]
t=1119 A1 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=71) [T 2.12 P 0.00 B 7.64]
t=1141 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=49) [T 1.59 P 0.00 B 7.39]
t=1164 A0 deposit(target=0,slot=2) -> success +22t [T 4.04 P 0.00 B 7.14]
t=1204 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +39t STALE(ended,age=84) [T 3.08 P 0.00 B 6.70]
t=1255 A1 deposit(target=0,slot=1) -> success +50t [T 1.86 P 2.96 B 6.13]
t=1307 A0 process(input_slot=1,station=0) -> started +51t [T 0.61 P 0.91 B 5.56]
t=1357 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +49t STALE(ended,age=49) [T 0.00 P 0.00 B 5.01]
