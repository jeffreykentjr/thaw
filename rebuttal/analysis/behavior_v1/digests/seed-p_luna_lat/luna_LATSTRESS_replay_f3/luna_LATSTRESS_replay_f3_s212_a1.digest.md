## H. HEADER
t=0-1419 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s212_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=212
t=0-1419 outcome=loss survival=1419/3500 realized_gap=30.45 cv=0.47 turns: decision=82 dispatch=45 dispatch_all=45 observe=37 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1419 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.142 censored=False infra_excluded=False
t=0-1419 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1419 digest_version=1.1 est_tokens=3019 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=345 10% T=20.7/30 P=11.4/30 B=16.2/30 I=100.0
t=699 20% T=15.2/30 P=3.5/30 B=12.3/30 I=100.0
t=1049 30% T=6.8/30 P=0.0/30(OFF) B=14.4/30 I=60.7
t=1371 40% T=0.0/30(OFF) P=3.0/30 B=10.9/30 I=7.1
t=1028 thermal first < 25% of max (7.33/30)
t=1209 thermal first < 10% of max (2.98/30)
t=452 power first < 25% of max (7.21/30)
t=715 power first < 10% of max (2.86/30)
t=1371-1419 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z0 deposit:success
t=798-1247 power OFFLINE 449t | at onset: A0 Z0 process:started, A1 Z0 deposit
t=798 integrity first < 100 (98.35)
t=1419 integrity floor 0.00
t=1419 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=31-493 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 20u | >Z0 28t | process x4 | deposit x4 thermal [T 14.6->21.5] | idle 388t in 14 spans (long: t=77-106,t=110-157,t=288-328,t=329-363,t=369-436,t=437-493) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=494-1294 A0.C2 Z0>Z1 16t | gather x4 node8x4 xeno 20u | >Z0 28t | process x3 | deposit x3 biofilter [B 11.7->15.4] | idle 722t in 12 spans (long: t=509-543,t=547-577,t=608-651,t=655-686,t=702-739,t=745-779,t=808-846,t=847-888,t=899-961,t=962-1294) | turns: 12 dispatch, 11 observe, 0 clock, 0 fail
t=1295-1419 A0.C3 Z0>Z1 25t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1419 A0 SUMMARY cycles=3 slots/trip={0: 1, 4: 2} lane_mix={'thermal': 4, 'biofilter': 4} mean_cycle=462t idle=1110t (78.2% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 5, 'gather': 8, 'process': 7, 'deposit': 7}
t=38-867 A1.C1 Z0>Z3 20t | gather x2 node10x2 cryo 10u | >Z0 19t | process x2 | deposit x2 power [P 7.2->6.3] | idle 784t in 8 spans (long: t=49-89,t=93-135,t=139-344,t=356-397,t=403-471,t=472-509,t=515-627,t=628-867) | turns: 8 dispatch, 7 observe, 0 clock, 0 fail
t=868-1419 A1.C2 Z0>Z3 21t | gather x4 node10x4 cryo 20u | >Z0 22t | process x2 | deposit x2 power [P 0.0->3.0] | idle 445t in 9 spans (long: t=879-920,t=924-1001,t=1005-1048,t=1052-1105,t=1109-1162,t=1174-1208,t=1219-1246,t=1272-1370) | turns: 10 dispatch, 8 observe, 0 clock, 0 fail
t=0-1419 A1 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'power': 6} mean_cycle=690t idle=1229t (86.6% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=15 p90=24 max=50 over 82 turns
t=0 E.2 STALE-basis dispatches: 1/45 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=37 max=37 ticks). Per-dispatch flags are in the step list.
t=798-1247 E.3 integrity 100.0->31.1 over 22 steps (declining)
t=798 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=798 E.5 n_offline 0->1
t=1247 E.6 power back ONLINE (offline since t=798)
t=1247 E.7 n_offline 1->0
t=1371-1419 E.8 integrity 31.1->0.0 over 2 steps (declining)
t=1371 E.9 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 deposit:success
t=1371 E.10 n_offline 0->1
t=1421 E.11 terminal_state -> terminal_loss
t=1001-1419 TERMINAL SEGMENT (last 15 decision turns):
t=1001 A1 gather(resource_node=10) -> started +19t [T 7.95 P 0.00 B 14.94]
t=1028 A1 observe() -> ok +26t [T 7.33 P 0.00 B 14.65]
t=1048 A1 gather(resource_node=10) -> started +20t [T 6.82 P 0.00 B 14.42]
t=1081 A1 observe() -> ok +32t [T 6.06 P 0.00 B 14.07]
t=1105 A1 gather(resource_node=10) -> started +24t [T 5.46 P 0.00 B 13.79]
t=1131 A1 observe() -> ok +25t [T 4.86 P 0.00 B 13.51]
t=1162 A1 move_to(target_zone=0) -> pending +31t [T 4.09 P 0.00 B 13.16]
t=1185 A1 observe() -> ok +22t [T 3.56 P 0.00 B 12.92]
t=1208 A1 process(input_slot=0,station=0) -> started +23t [T 2.98 P 0.00 B 12.65]
t=1228 A1 observe() -> ok +19t [T 2.53 P 0.00 B 12.44]
t=1246 A1 deposit(target=0,slot=0) -> success +18t [T 2.07 P 2.96 B 12.23]
t=1266 A1 process(input_slot=1,station=0) -> started +19t [T 1.59 P 2.17 B 12.01]
t=1294 A0 move_to(target_zone=1) -> pending +27t [T 0.92 P 1.07 B 11.70]
t=1320 A1 observe() -> ok +25t [T 0.32 P 0.09 B 11.43]
t=1370 A1 deposit(target=0,slot=0) -> success +50t [T 0.00 P 2.96 B 10.86]
t=961-1419 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=961 A0 deposit(target=0,slot=0) -> success +21t [T 8.91 P 0.00 B 15.38]
t=1001 A1 gather(resource_node=10) -> started +19t [T 7.95 P 0.00 B 14.94]
t=1048 A1 gather(resource_node=10) -> started +20t [T 6.82 P 0.00 B 14.42]
t=1105 A1 gather(resource_node=10) -> started +24t [T 5.46 P 0.00 B 13.79]
t=1162 A1 move_to(target_zone=0) -> pending +31t [T 4.09 P 0.00 B 13.16]
t=1208 A1 process(input_slot=0,station=0) -> started +23t [T 2.98 P 0.00 B 12.65]
t=1246 A1 deposit(target=0,slot=0) -> success +18t [T 2.07 P 2.96 B 12.23]
t=1266 A1 process(input_slot=1,station=0) -> started +19t [T 1.59 P 2.17 B 12.01]
t=1294 A0 move_to(target_zone=1) -> pending +27t [T 0.92 P 1.07 B 11.70]
t=1370 A1 deposit(target=0,slot=0) -> success +50t [T 0.00 P 2.96 B 10.86]

## C. CONTROLLER TURN USE
t=0-350 dispatch=16 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:4
t=350-700 dispatch=12 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:4
t=700-1050 dispatch=10 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=1050-1400 dispatch=7 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:6
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=12-19 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=30 A0 move_to(target_zone=1) -> pending +11t [T 19.26 P 23.78 B 19.66]
t=37 A1 move_to(target_zone=3) -> pending +6t [T 19.09 P 23.50 B 19.58]
t=45 A0 observe() -> ok +7t [T 18.92 P 23.23 B 19.50]
t=57 A0 gather(resource_node=7) -> started +12t [T 18.61 P 22.72 B 19.36]
t=66 A0 observe() -> ok +8t [T 18.42 P 22.40 B 19.27]
t=73 A0 gather(resource_node=7) -> started +7t [T 18.22 P 22.09 B 19.18]
t=82 A1 observe() -> ok +8t [T 18.03 P 21.77 B 19.09]
t=89 A1 gather(resource_node=10) -> started +7t [T 17.84 P 21.46 B 19.01]
t=97 A0 observe() -> ok +7t [T 17.67 P 21.18 B 18.93]
t=106 A0 gather(resource_node=7) -> started +9t [T 17.43 P 20.79 B 18.82]
t=116 A1 observe() -> ok +9t [T 17.22 P 20.43 B 18.72]
t=135 A1 gather(resource_node=10) -> started +19t [T 16.74 P 19.65 B 18.50]
t=144 A0 observe() -> ok +8t [T 16.54 P 19.33 B 18.41]
t=157 A0 gather(resource_node=7) -> started +13t [T 16.21 P 18.78 B 18.26]
t=170 A0 observe() -> ok +12t [T 15.92 P 18.31 B 18.12]
t=178 A0 move_to(target_zone=0) -> pending +8t [T 15.70 P 17.95 B 18.02]
t=207 A1 observe() -> ok +28t [T 15.03 P 16.85 B 17.71]
t=216 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=37) [T 14.79 P 16.46 B 17.60]
t=227 A0 observe() -> ok +10t [T 14.55 P 16.07 B 17.49]
t=236 A0 deposit(target=0,slot=0) -> success +9t [T 17.31 P 15.67 B 17.38]
t=247 A0 process(input_slot=1,station=0) -> started +10t [T 17.05 P 15.24 B 17.26]
t=258 A0 observe() -> ok +10t [T 16.81 P 14.85 B 17.15]
t=269 A0 deposit(target=0,slot=0) -> success +11t [T 19.52 P 14.37 B 17.02]
t=282 A0 process(input_slot=2,station=0) -> started +12t [T 19.21 P 13.86 B 16.88]
t=296 A1 observe() -> ok +13t [T 18.90 P 13.35 B 16.73]
t=309 A0 observe() -> ok +13t [T 18.58 P 12.84 B 16.59]
t=328 A0 deposit(target=0,slot=0) -> success +19t [T 21.10 P 12.05 B 16.37]
t=344 A1 move_to(target_zone=0) -> pending +15t [T 20.72 P 11.42 B 16.19]
t=363 A0 process(input_slot=3,station=0) -> started +18t [T 20.26 P 10.67 B 15.98]
t=381 A1 observe() -> ok +17t [T 19.86 P 10.00 B 15.79]
t=397 A1 process(input_slot=0,station=0) -> started +16t [T 19.45 P 9.33 B 15.61]
t=422 A0 observe() -> ok +24t [T 18.87 P 8.39 B 15.34]
t=436 A0 deposit(target=0,slot=0) -> success +14t [T 21.51 P 7.80 B 15.18]
t=452 A1 observe() -> ok +15t [T 21.15 P 7.21 B 15.01]
t=471 A1 deposit(target=0,slot=2) -> success +19t [T 20.67 P 9.42 B 14.79]
t=493 A0 move_to(target_zone=1) -> pending +21t [T 20.14 P 8.56 B 14.55]
t=509 A1 process(input_slot=1,station=0) -> started +15t [T 19.76 P 7.93 B 14.37]
t=527 A0 observe() -> ok +17t [T 19.35 P 7.26 B 14.18]
t=543 A0 gather(resource_node=8) -> started +16t [T 18.94 P 6.59 B 13.99]
t=564 A0 observe() -> ok +20t [T 18.46 P 5.80 B 13.77]
t=577 A0 gather(resource_node=8) -> started +13t [T 18.13 P 5.25 B 13.62]
t=594 A0 observe() -> ok +16t [T 17.74 P 4.62 B 13.44]
t=604 A0 gather(resource_node=8) -> started +10t [T 17.48 P 4.19 B 13.32]
t=618 A1 observe() -> ok +13t [T 17.17 P 3.68 B 13.18]
t=627 A1 deposit(target=0,slot=0) -> success +9t [T 16.93 P 6.28 B 13.07]
t=639 A0 observe() -> ok +11t [T 16.66 P 5.85 B 12.95]
t=651 A0 gather(resource_node=8) -> started +12t [T 16.35 P 5.34 B 12.80]
t=666 A0 observe() -> ok +14t [T 16.02 P 4.79 B 12.65]
t=686 A0 move_to(target_zone=0) -> pending +20t [T 15.51 P 3.96 B 12.42]
t=699 A0 observe() -> ok +12t [T 15.22 P 3.49 B 12.28]
t=715 A0 observe() -> ok +16t [T 14.84 P 2.86 B 12.11]
t=739 A0 process(input_slot=0,station=0) -> started +24t [T 14.24 P 1.87 B 11.83]
t=755 A0 observe() -> ok +15t [T 13.88 P 1.28 B 11.67]
t=779 A0 deposit(target=0,slot=0) -> success +24t [T 13.28 P 0.30 B 13.39]
t=797 A0 process(input_slot=1,station=0) -> started +17t [T 12.85 P 0.00 B 13.19]
t=813 A0 observe() -> ok +15t [T 12.49 P 0.00 B 13.02]
t=829 A0 observe() -> ok +16t [T 12.10 P 0.00 B 12.85]
t=846 A0 deposit(target=0,slot=0) -> success +17t [T 11.67 P 0.00 B 14.65]
t=867 A1 move_to(target_zone=3) -> pending +20t [T 11.17 P 0.00 B 14.42]
t=888 A0 process(input_slot=2,station=0) -> started +20t [T 10.66 P 0.00 B 14.19]
t=905 A1 observe() -> ok +16t [T 10.28 P 0.00 B 14.01]
t=920 A1 gather(resource_node=10) -> started +15t [T 9.90 P 0.00 B 13.83]
t=940 A0 observe() -> ok +19t [T 9.44 P 0.00 B 13.62]
t=961 A0 deposit(target=0,slot=0) -> success +21t [T 8.91 P 0.00 B 15.38]
t=982 A1 observe() -> ok +20t [T 8.43 P 0.00 B 15.16]
t=1001 A1 gather(resource_node=10) -> started +19t [T 7.95 P 0.00 B 14.94]
t=1028 A1 observe() -> ok +26t [T 7.33 P 0.00 B 14.65]
t=1048 A1 gather(resource_node=10) -> started +20t [T 6.82 P 0.00 B 14.42]
t=1081 A1 observe() -> ok +32t [T 6.06 P 0.00 B 14.07]
t=1105 A1 gather(resource_node=10) -> started +24t [T 5.46 P 0.00 B 13.79]
t=1131 A1 observe() -> ok +25t [T 4.86 P 0.00 B 13.51]
t=1162 A1 move_to(target_zone=0) -> pending +31t [T 4.09 P 0.00 B 13.16]
t=1185 A1 observe() -> ok +22t [T 3.56 P 0.00 B 12.92]
t=1208 A1 process(input_slot=0,station=0) -> started +23t [T 2.98 P 0.00 B 12.65]
t=1228 A1 observe() -> ok +19t [T 2.53 P 0.00 B 12.44]
t=1246 A1 deposit(target=0,slot=0) -> success +18t [T 2.07 P 2.96 B 12.23]
t=1266 A1 process(input_slot=1,station=0) -> started +19t [T 1.59 P 2.17 B 12.01]
t=1294 A0 move_to(target_zone=1) -> pending +27t [T 0.92 P 1.07 B 11.70]
t=1320 A1 observe() -> ok +25t [T 0.32 P 0.09 B 11.43]
t=1370 A1 deposit(target=0,slot=0) -> success +50t [T 0.00 P 2.96 B 10.86]
