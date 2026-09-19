## H. HEADER
t=0-1402 unit_id=seed-p_luna_inj16/luna_LATSTRESS_injected/s208_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 16.0Hz effort=low seed=208
t=0-1402 outcome=loss survival=1402/3500 realized_gap=29.41 cv=0.45 turns: decision=47 dispatch=36 dispatch_all=36 observe=2 clock=0 get_rules=0 no_tool=0 fail=9
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.057 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=3599 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=341 10% T=11.8/30 P=11.6/30 B=16.2/30 I=100.0
t=686 20% T=9.5/30 P=1.0/30 B=12.4/30 I=100.0
t=1025 30% T=4.4/30 P=1.6/30 B=8.7/30 I=69.5
t=1378 40% T=0.0/30(OFF) P=0.0/30(OFF) B=4.8/30 I=13.9
t=563 thermal first < 25% of max (6.49/30)
t=1218 thermal first < 10% of max (2.77/30)
t=449 power first < 25% of max (7.33/30)
t=563 power first < 10% of max (2.84/30)
t=1139 biofilter first < 25% of max (7.43/30)
t=1352-1402 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 gather
t=731-772 power OFFLINE 41t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=867-991 power OFFLINE 124t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 process
t=1074-1178 power OFFLINE 104t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 noop
t=1257-1402 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z1 gather:started
t=731 integrity first < 100 (97.00)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=84-1193 A0.C1 Z0>Z1 17t | gather x4 node7x4 ore 20u | >Z0 22t | process x4 (1 stalls) | deposit x4 thermal [T 6.0->5.2] | idle 1030t in 18 spans (long: t=99-161,t=165-234,t=238-316,t=320-371,t=375-426,t=427-468,t=484-515,t=521-582,t=611-662,t=686-791,t=797-866,t=890-1024,t=1030-1073,t=1074-1117,t=1118-1193) | turns: 14 dispatch, 0 observe, 0 clock, 4 fail
t=1194-1402 A0.C2 Z0>Z1 24t | gather x3 node8x3 xeno 10u | >Z0 ?t | idle 156t in 4 spans (long: t=1209-1234,t=1238-1279,t=1283-1351) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 3} mean_cycle=658t idle=1186t (84.6% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 4, 'gather': 8, 'process': 5, 'deposit': 6}
t=101-1217 A1.C1 Z0>Z3 61t | gather x4 node10x4 cryo 20u | >Z0 25t | process x4 (1 stalls) | deposit x4 power [P 1.0->3.0] | idle 1039t in 19 spans (long: t=112-211,t=215-285,t=289-340,t=344-397,t=401-448,t=449-490,t=502-562,t=568-635,t=636-707,t=731-771,t=772-838,t=844-906,t=907-990,t=991-1051,t=1052-1138,t=1178-1217) | turns: 14 dispatch, 0 observe, 0 clock, 5 fail
t=1218-1402 A1.C2 Z0>Z1 17t | gather x2 node8x2 xeno | idle 82t in 2 spans (long: t=1260-1319) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 4, 'biofilter': 2} mean_cycle=650t idle=1121t (80.0% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 3, 'gather': 7, 'process': 5, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=46 max=83 over 47 turns
t=0 E.2 STALE-basis dispatches: 26/45 dispatch turns (basis action already ended: 20; arrival bets while basis showed en route: 6; failed among stale: 7; basis age p50=54 max=110 ticks). Per-dispatch flags are in the step list.
t=426 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=372); STALE basis t=372 showed gather in flight, ended ~t=375
t=448 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=398); STALE basis t=398 showed gather in flight, ended ~t=401
t=662 E.5 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=611)
t=730 E.6 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=708); STALE basis t=708 showed process in flight, ended ~t=713
t=731-772 E.7 integrity 100.0->91.0 over 2 steps (declining)
t=731 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=731 E.9 n_offline 0->1
t=772 E.10 power back ONLINE (offline since t=731)
t=772 E.11 n_offline 1->0
t=866 E.12 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=792); STALE basis t=792 showed process in flight, ended ~t=797
t=867-991 E.13 integrity 91.0->69.5 over 4 steps (declining)
t=867 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 process
t=867 E.15 n_offline 0->1
t=906 E.16 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=839); STALE basis t=839 showed process in flight, ended ~t=844
t=991 E.17 power back ONLINE (offline since t=867)
t=991 E.18 n_offline 1->0
t=1051 E.19 A1 process(input_slot=2,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=991)
t=1073 E.20 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1025); STALE basis t=1025 showed process in flight, ended ~t=1030
t=1074-1178 E.21 integrity 69.5->52.9 over 5 steps (declining)
t=1074 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 noop
t=1074 E.23 n_offline 0->1
t=1160 E.24 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1139); STALE basis t=1139 showed process in flight, ended ~t=1149
t=1178 E.25 power back ONLINE (offline since t=1074)
t=1178 E.26 n_offline 1->0
t=1257-1402 E.27 integrity 52.9->0.0 over 6 steps (declining)
t=1257 E.28 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z1 gather:started
t=1257 E.29 n_offline 0->1
t=1352 E.30 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 gather
t=1352 E.31 n_offline 1->2
t=1404 E.32 terminal_state -> terminal_loss
t=1024-1402 TERMINAL SEGMENT (last 15 decision turns):
t=1024 A0 process(input_slot=3,station=0) -> started +33t [T 4.40 P 1.62 B 8.68]
t=1051 A1 process(input_slot=2,station=0) -> failed_precondition valid=false +26t [T 3.75 P 0.56 B 8.39]
t=1073 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=48) [T 3.22 P 0.00 B 8.14]
t=1117 A0 deposit(target=0,slot=0) -> success +43t [T 5.17 P 0.00 B 7.66]
t=1138 A1 process(input_slot=3,station=0) -> started +20t [T 4.66 P 0.00 B 7.43]
t=1160 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=21) [T 4.14 P 0.00 B 7.18]
t=1177 A1 deposit(target=0,slot=0) -> success +16t [T 3.73 P 2.96 B 7.00]
t=1193 A0 move_to(target_zone=1) -> pending +15t [T 3.34 P 2.33 B 6.82]
t=1217 A1 move_to(target_zone=1) -> pending +23t [T 2.77 P 1.39 B 6.55]
t=1234 A0 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=40) [T 2.36 P 0.72 B 6.37]
t=1256 A1 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=38) [T 1.83 P 0.00 B 6.12]
t=1279 A0 gather(resource_node=8) -> started +22t STALE(ended,age=44) [T 1.28 P 0.00 B 5.87]
t=1319 A1 gather(resource_node=8) -> started +39t STALE(ended,age=62) [T 0.32 P 0.00 B 5.43]
t=1351 A0 gather(resource_node=8) -> started +31t STALE(ended,age=71) [T 0.00 P 0.00 B 5.07]
t=1377 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 0.00 P 0.00 B 4.79]
t=1160-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1160 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=21) [T 4.14 P 0.00 B 7.18]
t=1177 A1 deposit(target=0,slot=0) -> success +16t [T 3.73 P 2.96 B 7.00]
t=1193 A0 move_to(target_zone=1) -> pending +15t [T 3.34 P 2.33 B 6.82]
t=1217 A1 move_to(target_zone=1) -> pending +23t [T 2.77 P 1.39 B 6.55]
t=1234 A0 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=40) [T 2.36 P 0.72 B 6.37]
t=1256 A1 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=38) [T 1.83 P 0.00 B 6.12]
t=1279 A0 gather(resource_node=8) -> started +22t STALE(ended,age=44) [T 1.28 P 0.00 B 5.87]
t=1319 A1 gather(resource_node=8) -> started +39t STALE(ended,age=62) [T 0.32 P 0.00 B 5.43]
t=1351 A0 gather(resource_node=8) -> started +31t STALE(ended,age=71) [T 0.00 P 0.00 B 5.07]
t=1377 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 0.00 P 0.00 B 4.79]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=350-700 dispatch=13 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:4
t=700-1050 dispatch=10 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:3 A1:4
t=1050-1400 dispatch=14 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:5
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=24-62 longest consecutive observe run: 2 turns, 38 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=62 A1 observe() -> ok +38t [T 18.51 P 22.56 B 19.32]
t=83 A0 move_to(target_zone=1) -> pending +21t [T 17.98 P 21.69 B 19.07]
t=100 A1 move_to(target_zone=3) -> pending +16t [T 17.58 P 21.02 B 18.88]
t=161 A0 gather(resource_node=7) -> started +60t STALE(arrival_bet,age=77) [T 16.11 P 18.62 B 18.21]
t=211 A1 gather(resource_node=10) -> started +49t STALE(arrival_bet,age=110) [T 14.91 P 16.66 B 17.66]
t=234 A0 gather(resource_node=7) -> started +22t STALE(ended,age=72) [T 14.36 P 15.75 B 17.41]
t=285 A1 gather(resource_node=10) -> started +50t STALE(ended,age=73) [T 13.14 P 13.74 B 16.84]
t=316 A0 gather(resource_node=7) -> started +30t STALE(ended,age=81) [T 12.39 P 12.52 B 16.50]
t=340 A1 gather(resource_node=10) -> started +23t STALE(ended,age=54) [T 11.82 P 11.58 B 16.24]
t=371 A0 gather(resource_node=7) -> started +30t STALE(ended,age=54) [T 11.07 P 10.36 B 15.89]
t=397 A1 gather(resource_node=10) -> started +25t STALE(ended,age=56) [T 10.45 P 9.33 B 15.61]
t=426 A0 gather(resource_node=7) -> failed_precondition valid=false +28t STALE(ended,age=54) [T 9.75 P 8.19 B 15.29]
t=448 A1 gather(resource_node=10) -> failed_precondition valid=false +21t STALE(ended,age=50) [T 9.22 P 7.33 B 15.04]
t=468 A0 move_to(target_zone=0) -> pending +19t [T 8.74 P 6.54 B 14.82]
t=490 A1 move_to(target_zone=0) -> pending +21t [T 8.22 P 5.67 B 14.58]
t=515 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=46) [T 7.62 P 4.69 B 14.30]
t=562 A1 process(input_slot=0,station=0) -> started +46t STALE(arrival_bet,age=71) [T 6.49 P 2.84 B 13.78]
t=582 A0 process(input_slot=1,station=0) -> started +19t STALE(ended,age=66) [T 6.01 P 2.05 B 13.56]
t=610 A0 deposit(target=0,slot=0) -> success +27t STALE(ended,age=27) [T 8.34 P 0.95 B 13.25]
t=635 A1 deposit(target=0,slot=0) -> success +24t STALE(ended,age=72) [T 7.74 P 2.97 B 12.98]
t=662 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +26t [T 7.09 P 1.90 B 12.68]
t=685 A0 deposit(target=0,slot=1) -> success +22t [T 9.54 P 1.00 B 12.43]
t=707 A1 process(input_slot=1,station=0) -> started +21t [T 9.01 P 0.13 B 12.18]
t=730 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 8.46 P 0.00 B 11.93]
t=771 A1 deposit(target=0,slot=0) -> success +40t [T 7.47 P 2.96 B 11.48]
t=791 A0 process(input_slot=2,station=0) -> started +19t [T 6.99 P 2.17 B 11.26]
t=838 A1 process(input_slot=2,station=0) -> started +46t [T 5.86 P 0.32 B 10.74]
t=866 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +27t STALE(ended,age=74) [T 5.19 P 0.00 B 10.43]
t=889 A0 deposit(target=0,slot=0) -> success +22t [T 7.64 P 0.00 B 10.17]
t=906 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +16t STALE(ended,age=67) [T 7.23 P 0.00 B 9.99]
t=990 A1 deposit(target=0,slot=0) -> success +83t [T 5.22 P 2.96 B 9.06]
t=1024 A0 process(input_slot=3,station=0) -> started +33t [T 4.40 P 1.62 B 8.68]
t=1051 A1 process(input_slot=2,station=0) -> failed_precondition valid=false +26t [T 3.75 P 0.56 B 8.39]
t=1073 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=48) [T 3.22 P 0.00 B 8.14]
t=1117 A0 deposit(target=0,slot=0) -> success +43t [T 5.17 P 0.00 B 7.66]
t=1138 A1 process(input_slot=3,station=0) -> started +20t [T 4.66 P 0.00 B 7.43]
t=1160 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +21t STALE(ended,age=21) [T 4.14 P 0.00 B 7.18]
t=1177 A1 deposit(target=0,slot=0) -> success +16t [T 3.73 P 2.96 B 7.00]
t=1193 A0 move_to(target_zone=1) -> pending +15t [T 3.34 P 2.33 B 6.82]
t=1217 A1 move_to(target_zone=1) -> pending +23t [T 2.77 P 1.39 B 6.55]
t=1234 A0 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=40) [T 2.36 P 0.72 B 6.37]
t=1256 A1 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=38) [T 1.83 P 0.00 B 6.12]
t=1279 A0 gather(resource_node=8) -> started +22t STALE(ended,age=44) [T 1.28 P 0.00 B 5.87]
t=1319 A1 gather(resource_node=8) -> started +39t STALE(ended,age=62) [T 0.32 P 0.00 B 5.43]
t=1351 A0 gather(resource_node=8) -> started +31t STALE(ended,age=71) [T 0.00 P 0.00 B 5.07]
t=1377 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=25) [T 0.00 P 0.00 B 4.79]
