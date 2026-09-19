## H. HEADER
t=0-1402 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f4/s203_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=203
t=0-1402 outcome=loss survival=1402/3500 realized_gap=25.63 cv=0.37 turns: decision=58 dispatch=47 dispatch_all=47 observe=6 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1402 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.080 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=3436 compressed=none warnings=0

## M. BUFFER MILESTONES
t=32 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=332 10% T=12.0/30 P=11.9/30 B=16.3/30 I=100.0
t=697 20% T=9.3/30 P=3.6/30 B=12.3/30 I=100.0
t=1045 30% T=6.9/30 P=4.9/30 B=12.5/30 I=65.3
t=1381 40% T=0.0/30(OFF) P=0.0/30(OFF) B=8.8/30 I=12.1
t=1045 thermal first < 25% of max (6.92/30)
t=1225 thermal first < 10% of max (2.60/30)
t=450 power first < 25% of max (7.29/30)
t=719 power first < 10% of max (2.70/30)
t=1355-1402 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 move
t=815-1019 power OFFLINE 204t | at onset: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=1193-1402 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=815 integrity first < 100 (95.80)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=74-1069 A0.C1 Z0>Z1 27t | gather x4 node7x4 ore 20u | >Z0 22t | process x4 | deposit x4 thermal [T 9.6->13.6] | idle 918t in 16 spans (long: t=89-131,t=135-174,t=178-211,t=215-250,t=254-282,t=283-331,t=347-414,t=470-625,t=631-665,t=666-696,t=702-740,t=766-1069) | turns: 14 dispatch, 1 observe, 0 clock, 2 fail
t=1070-1402 A0.C2 Z0>Z1 26t | gather x3 node7x3 ore 10u | >Z0 23t | process x1 | idle 256t in 6 spans (long: t=1085-1127,t=1131-1169,t=1173-1224,t=1228-1282,t=1298-1354) | turns: 6 dispatch, 1 observe, 0 clock, 1 fail
t=0-1402 A0 SUMMARY cycles=2 slots/trip={3: 1, 4: 1} lane_mix={'thermal': 7} mean_cycle=664t idle=1174t (83.7% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 4, 'gather': 8, 'process': 5, 'deposit': 6}
t=101-608 A1.C1 Z0>Z3 31t | gather x4 node10x4 cryo 20u | >Z0 40t | process x2 | deposit x2 power [P 3.6->7.9] | idle 453t in 11 spans (long: t=112-152,t=156-188,t=192-226,t=230-265,t=269-297,t=298-353,t=365-520) | turns: 10 dispatch, 1 observe, 0 clock, 1 fail
t=609-1095 A1.C2 Z0>Z1 17t | gather x2 node8x2 xeno 20u | >Z0 30t | process x4 | deposit x2 biofilter [B 10.0->13.5] deposit x2 power [P 0.0->4.9] | idle 398t in 13 spans (long: t=650-718,t=722-786,t=787-814,t=830-866,t=1019-1044,t=1045-1095) | turns: 12 dispatch, 1 observe, 0 clock, 1 fail
t=1096-1402 A1.C3 Z0>Z3 32t | gather x3 node10x3 cryo 10u | >Z0 24t | idle 186t in 4 spans (long: t=1107-1148,t=1152-1192,t=1196-1257,t=1261-1305) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=3 slots/trip={2: 1, 3: 1, 4: 1} lane_mix={'power': 7, 'biofilter': 2} mean_cycle=433t idle=1037t (74.0% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 6, 'gather': 11, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=31 max=40 over 58 turns
t=0 E.2 STALE-basis dispatches: 32/52 dispatch turns (basis action already ended: 27; arrival bets while basis showed en route: 5; failed among stale: 5; basis age p50=38 max=71 ticks). Per-dispatch flags are in the step list.
t=282 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=251); STALE basis t=251 showed gather in flight, ended ~t=254
t=297 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=266); STALE basis t=266 showed gather in flight, ended ~t=269
t=665 E.5 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=626); STALE basis t=626 showed process in flight, ended ~t=631
t=786 E.6 A1 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,-,cryo5,cryo5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=719); STALE basis t=719 showed gather in flight, ended ~t=722
t=815-1019 E.7 integrity 100.0->65.3 over 9 steps (declining)
t=815 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=815 E.9 n_offline 0->1
t=1019 E.10 power back ONLINE (offline since t=815)
t=1019 E.11 n_offline 1->0
t=1193-1402 E.12 integrity 65.3->0.0 over 9 steps (declining)
t=1193 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1193 E.14 n_offline 0->1
t=1355 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1355 E.16 n_offline 1->2
t=1380 E.17 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1355); STALE basis t=1355 showed process in flight, ended ~t=1365
t=1409 E.18 terminal_state -> terminal_loss
t=1018-1402 TERMINAL SEGMENT (last 15 decision turns):
t=1018 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 7.54 P 2.96 B 12.75]
t=1044 A1 deposit(target=0,slot=1) -> success +25t [T 6.92 P 4.94 B 12.46]
t=1069 A0 move_to(target_zone=1) -> pending +24t [T 6.32 P 3.95 B 12.19]
t=1095 A1 move_to(target_zone=3) -> pending +25t [T 5.70 P 2.93 B 11.90]
t=1127 A0 gather(resource_node=7) -> started +31t STALE(arrival_bet,age=57) [T 4.93 P 1.67 B 11.55]
t=1148 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=52) [T 4.42 P 0.84 B 11.32]
t=1169 A0 gather(resource_node=7) -> started +20t STALE(ended,age=41) [T 3.92 P 0.02 B 11.08]
t=1192 A1 gather(resource_node=10) -> started +22t STALE(ended,age=43) [T 3.37 P 0.00 B 10.83]
t=1224 A0 gather(resource_node=7) -> started +31t STALE(ended,age=54) [T 2.60 P 0.00 B 10.48]
t=1257 A1 gather(resource_node=10) -> started +32t STALE(ended,age=64) [T 1.81 P 0.00 B 10.11]
t=1282 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=57) [T 1.21 P 0.00 B 9.84]
t=1305 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=47) [T 0.66 P 0.00 B 9.58]
t=1330 A0 observe() -> ok +24t [T 0.08 P 0.00 B 9.32]
t=1354 A0 process(input_slot=0,station=0) -> started +24t [T 0.00 P 0.00 B 9.04]
t=1380 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 0.00 P 0.00 B 8.75]
t=1127-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1127 A0 gather(resource_node=7) -> started +31t STALE(arrival_bet,age=57) [T 4.93 P 1.67 B 11.55]
t=1148 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=52) [T 4.42 P 0.84 B 11.32]
t=1169 A0 gather(resource_node=7) -> started +20t STALE(ended,age=41) [T 3.92 P 0.02 B 11.08]
t=1192 A1 gather(resource_node=10) -> started +22t STALE(ended,age=43) [T 3.37 P 0.00 B 10.83]
t=1224 A0 gather(resource_node=7) -> started +31t STALE(ended,age=54) [T 2.60 P 0.00 B 10.48]
t=1257 A1 gather(resource_node=10) -> started +32t STALE(ended,age=64) [T 1.81 P 0.00 B 10.11]
t=1282 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=57) [T 1.21 P 0.00 B 9.84]
t=1305 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=47) [T 0.66 P 0.00 B 9.58]
t=1354 A0 process(input_slot=0,station=0) -> started +24t [T 0.00 P 0.00 B 9.04]
t=1380 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 0.00 P 0.00 B 8.75]

## C. CONTROLLER TURN USE
t=0-350 dispatch=13 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:6 A1:5
t=350-700 dispatch=14 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:7
t=700-1050 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:2 A1:10
t=1050-1400 dispatch=12 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:5
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=32-44 longest consecutive observe run: 2 turns, 12 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=32 A0 observe() -> ok +31t [T 19.23 P 23.74 B 19.65]
t=44 A1 observe() -> ok +12t [T 18.94 P 23.27 B 19.51]
t=73 A0 move_to(target_zone=1) -> pending +29t [T 18.22 P 22.09 B 19.18]
t=100 A1 move_to(target_zone=3) -> pending +26t [T 17.58 P 21.02 B 18.88]
t=131 A0 gather(resource_node=7) -> started +30t STALE(arrival_bet,age=57) [T 16.83 P 19.80 B 18.54]
t=152 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=51) [T 16.33 P 18.98 B 18.31]
t=174 A0 gather(resource_node=7) -> started +21t STALE(ended,age=42) [T 15.80 P 18.11 B 18.07]
t=188 A1 gather(resource_node=10) -> started +13t STALE(ended,age=35) [T 15.46 P 17.56 B 17.91]
t=211 A0 gather(resource_node=7) -> started +22t STALE(ended,age=36) [T 14.91 P 16.66 B 17.66]
t=226 A1 gather(resource_node=10) -> started +14t STALE(ended,age=37) [T 14.55 P 16.07 B 17.49]
t=250 A0 gather(resource_node=7) -> started +23t STALE(ended,age=38) [T 13.98 P 15.12 B 17.23]
t=265 A1 gather(resource_node=10) -> started +14t STALE(ended,age=38) [T 13.62 P 14.53 B 17.06]
t=282 A0 gather(resource_node=7) -> failed_precondition valid=false +16t STALE(ended,age=31) [T 13.21 P 13.86 B 16.88]
t=297 A1 gather(resource_node=10) -> failed_precondition valid=false +14t STALE(ended,age=31) [T 12.85 P 13.27 B 16.71]
t=331 A0 move_to(target_zone=0) -> pending +33t [T 12.03 P 11.93 B 16.33]
t=353 A1 move_to(target_zone=0) -> pending +21t [T 11.50 P 11.07 B 16.09]
t=394 A0 observe() -> ok +40t [T 10.54 P 9.49 B 15.65]
t=414 A0 process(input_slot=0,station=0) -> started +20t [T 10.04 P 8.67 B 15.42]
t=432 A0 process(input_slot=1,station=0) -> started +17t STALE(ended,age=17) [T 9.61 P 7.96 B 15.22]
t=449 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 12.20 P 7.29 B 15.03]
t=469 A0 deposit(target=0,slot=1) -> success +19t [T 14.72 P 6.50 B 14.81]
t=489 A1 observe() -> ok +19t [T 14.26 P 5.75 B 14.60]
t=520 A1 process(input_slot=0,station=0) -> started +31t [T 13.50 P 4.49 B 14.25]
t=543 A1 process(input_slot=1,station=0) -> started +22t STALE(ended,age=22) [T 12.94 P 3.59 B 13.99]
t=564 A1 deposit(target=0,slot=0) -> success +20t STALE(ended,age=20) [T 12.44 P 5.76 B 13.76]
t=587 A1 deposit(target=0,slot=1) -> success +22t [T 11.89 P 7.86 B 13.51]
t=608 A1 move_to(target_zone=1) -> pending +20t [T 11.38 P 7.03 B 13.28]
t=625 A0 process(input_slot=2,station=0) -> started +16t [T 10.98 P 6.36 B 13.09]
t=646 A1 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=37) [T 10.47 P 5.53 B 12.86]
t=665 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +18t STALE(ended,age=39) [T 10.02 P 4.79 B 12.65]
t=696 A0 process(input_slot=3,station=0) -> started +30t [T 9.27 P 3.57 B 12.31]
t=718 A1 gather(resource_node=8) -> started +21t STALE(ended,age=71) [T 8.74 P 2.70 B 12.06]
t=740 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=43) [T 11.22 P 1.83 B 11.82]
t=765 A0 deposit(target=0,slot=1) -> success +24t [T 13.62 P 0.85 B 11.54]
t=786 A1 gather(resource_node=8) -> failed_precondition valid=false +20t STALE(ended,age=67) [T 13.11 P 0.02 B 11.31]
t=814 A1 move_to(target_zone=0) -> pending +27t [T 12.44 P 0.00 B 11.00]
t=845 A1 observe() -> ok +30t [T 11.72 P 0.00 B 10.67]
t=866 A1 process(input_slot=0,station=0) -> started +21t [T 11.19 P 0.00 B 10.43]
t=901 A1 process(input_slot=1,station=0) -> started +34t STALE(ended,age=34) [T 10.35 P 0.00 B 10.04]
t=929 A1 deposit(target=0,slot=0) -> success +27t STALE(ended,age=27) [T 9.68 P 0.00 B 11.73]
t=949 A1 deposit(target=0,slot=1) -> success +19t [T 9.20 P 0.00 B 13.51]
t=973 A1 process(input_slot=2,station=0) -> started +23t [T 8.62 P 0.00 B 13.25]
t=995 A1 process(input_slot=3,station=0) -> started +21t STALE(ended,age=21) [T 8.10 P 0.00 B 13.00]
t=1018 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 7.54 P 2.96 B 12.75]
t=1044 A1 deposit(target=0,slot=1) -> success +25t [T 6.92 P 4.94 B 12.46]
t=1069 A0 move_to(target_zone=1) -> pending +24t [T 6.32 P 3.95 B 12.19]
t=1095 A1 move_to(target_zone=3) -> pending +25t [T 5.70 P 2.93 B 11.90]
t=1127 A0 gather(resource_node=7) -> started +31t STALE(arrival_bet,age=57) [T 4.93 P 1.67 B 11.55]
t=1148 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=52) [T 4.42 P 0.84 B 11.32]
t=1169 A0 gather(resource_node=7) -> started +20t STALE(ended,age=41) [T 3.92 P 0.02 B 11.08]
t=1192 A1 gather(resource_node=10) -> started +22t STALE(ended,age=43) [T 3.37 P 0.00 B 10.83]
t=1224 A0 gather(resource_node=7) -> started +31t STALE(ended,age=54) [T 2.60 P 0.00 B 10.48]
t=1257 A1 gather(resource_node=10) -> started +32t STALE(ended,age=64) [T 1.81 P 0.00 B 10.11]
t=1282 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=57) [T 1.21 P 0.00 B 9.84]
t=1305 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=47) [T 0.66 P 0.00 B 9.58]
t=1330 A0 observe() -> ok +24t [T 0.08 P 0.00 B 9.32]
t=1354 A0 process(input_slot=0,station=0) -> started +24t [T 0.00 P 0.00 B 9.04]
t=1380 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +25t STALE(ended,age=25) [T 0.00 P 0.00 B 8.75]
