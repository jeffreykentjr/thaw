## H. HEADER
t=0-1334 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s239_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=239
t=0-1334 outcome=loss survival=1334/3500 realized_gap=26.39 cv=0.41 turns: decision=84 dispatch=49 dispatch_all=49 observe=34 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1334 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.147 censored=False infra_excluded=False
t=0-1334 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1334 digest_version=1.1 est_tokens=3567 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=326 10% T=15.2/30 P=15.2/30 B=16.4/30 I=100.0
t=692 20% T=9.4/30 P=6.8/30 B=14.4/30 I=100.0
t=1047 30% T=0.9/30 P=0.0/30(OFF) B=12.4/30 I=83.8
t=782 thermal first < 25% of max (7.23/30)
t=975 thermal first < 10% of max (2.60/30)
t=601 power first < 25% of max (7.34/30)
t=797 power first < 10% of max (2.63/30)
t=1097-1179 thermal OFFLINE 82t | at onset: A0 Z0 move:success, A1 Z3 gather
t=1310-1334 thermal OFFLINE until death/horizon | at onset: A0 Z1 move:success, A1 Z3 move
t=890-915 power OFFLINE 25t | at onset: A0 Z0 process:success, A1 Z0 process
t=1000-1242 power OFFLINE 242t | at onset: A0 Z1 move:success, A1 Z3 move
t=1325-1334 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z3 move
t=890 integrity first < 100 (95.95)
t=1334 integrity floor 0.00
t=1334 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=32-403 A0.C1 Z0>Z1 24t | gather x2 node7x2 ore 10u | >Z0 23t | process x2 | deposit x2 thermal [T 13.7->17.6] | idle 318t in 8 spans (long: t=67-113,t=117-180,t=196-225,t=231-272,t=291-351,t=352-403) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=404-665 A0.C2 Z0>Z1 27t | gather x1 node8 xeno 5u | >Z0 18t | process x1 | deposit x1 biofilter [B 13.5->15.4] | idle 219t in 5 spans (long: t=446-502,t=518-554,t=560-600,t=601-665) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=666-974 A0.C3 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 24t | process x1 | deposit x1 power [P 0.0->3.0] | idle 274t in 5 spans (long: t=677-710,t=714-757,t=769-821,t=827-914,t=915-974) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=975-1275 A0.C4 Z0>Z1 14t | gather x1 node7 ore 5u | >Z0 21t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 253t in 5 spans (long: t=1016-1075,t=1123-1178,t=1179-1275) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1276-1334 A0.C5 Z0>Z1 17t | gather x1 node7 ore | idle 33t in 1 spans (long: t=1291-1324) | turns: 2 dispatch, 1 observe, 0 clock, 0 fail
t=0-1334 A0 SUMMARY cycles=5 slots/trip={1: 4, 2: 1} lane_mix={'thermal': 4, 'biofilter': 1, 'power': 1} mean_cycle=260t idle=1097t (82.2% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 9, 'gather': 6, 'process': 5, 'deposit': 5}
t=45-415 A1.C1 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 (1 stalls) | deposit x2 power [P 13.3->15.6] | idle 324t in 9 spans (long: t=79-132,t=136-203,t=215-247,t=253-296,t=309-368) | turns: 8 dispatch, 3 observe, 0 clock, 1 fail
t=416-680 A1.C2 Z0>Z3 15t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 6.6->9.1] | idle 230t in 5 spans (long: t=427-465,t=469-520,t=532-578,t=584-632,t=633-680) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=681-988 A1.C3 Z0>Z1 30t | gather x1 node8 xeno 5u | >Z0 14t | process x1 | deposit x1 biofilter [B 11.7->13.5] | idle 265t in 5 spans (long: t=696-724,t=728-796,t=812-849,t=855-950,t=951-988) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=989-1292 A1.C4 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 264t in 5 spans (long: t=1000-1046,t=1050-1147,t=1159-1204,t=1215-1241,t=1242-1292) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1293-1334 A1.C5 Z0>Z3 17t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1334 A1 SUMMARY cycles=5 slots/trip={0: 1, 1: 3, 2: 1} lane_mix={'power': 4, 'biofilter': 1} mean_cycle=257t idle=1083t (81.2% of survival; threshold 3t of loop 50t) turns={'observe': 14, 'move_to': 9, 'gather': 5, 'process': 6, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=23 max=40 over 84 turns
t=0 E.2 STALE-basis dispatches: 6/50 dispatch turns (basis action already ended: 3; arrival bets while basis showed en route: 3; failed among stale: 1; basis age p50=48 max=70 ticks). Per-dispatch flags are in the step list.
t=296 E.3 A1 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=248); STALE basis t=248 showed process in flight, ended ~t=253
t=890-915 E.4 integrity 100.0->92.3 over 2 steps (declining)
t=890 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=890 E.6 n_offline 0->1
t=915 E.7 power back ONLINE (offline since t=890)
t=915 E.8 n_offline 1->0
t=1000-1242 E.9 integrity 92.3->11.9 over 17 steps (declining)
t=1000 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1000 E.11 n_offline 0->1
t=1097 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z3 gather
t=1097 E.13 n_offline 1->2
t=1179 E.14 thermal back ONLINE (offline since t=1097)
t=1179 E.15 n_offline 2->1
t=1242 E.16 power back ONLINE (offline since t=1000)
t=1242 E.17 n_offline 1->0
t=1310-1334 E.18 integrity 11.9->0.0 over 3 steps (declining)
t=1310 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 move
t=1310 E.20 n_offline 0->1
t=1325 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1325 E.22 n_offline 1->2
t=1334 E.23 terminal_state -> terminal_loss
t=1097-1334 TERMINAL SEGMENT (last 15 decision turns):
t=1097 A0 observe() -> ok +21t [T 0.00 P 0.00 B 11.89]
t=1112 A0 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 11.71]
t=1126 A1 observe() -> ok +13t [T 0.00 P 0.00 B 11.57]
t=1147 A1 move_to(target_zone=0) -> pending +21t [T 0.00 P 0.00 B 11.33]
t=1167 A0 observe() -> ok +19t [T 0.00 P 0.00 B 11.12]
t=1178 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 10.98]
t=1192 A1 observe() -> ok +13t [T 2.66 P 0.00 B 10.84]
t=1204 A1 process(input_slot=0,station=0) -> started +12t [T 2.35 P 0.00 B 10.70]
t=1217 A1 observe() -> ok +12t [T 2.06 P 0.00 B 10.56]
t=1230 A1 observe() -> ok +13t [T 1.75 P 0.00 B 10.42]
t=1241 A1 deposit(target=0,slot=1) -> success +11t [T 1.46 P 2.96 B 10.29]
t=1275 A0 move_to(target_zone=1) -> pending +33t [T 0.65 P 1.62 B 9.91]
t=1292 A1 move_to(target_zone=3) -> pending +16t [T 0.24 P 0.95 B 9.73]
t=1310 A0 observe() -> ok +17t [T 0.00 P 0.28 B 9.54]
t=1324 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.00 B 9.37]
t=1046-1334 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1046 A1 gather(resource_node=10) -> started +17t [T 0.87 P 0.00 B 12.44]
t=1075 A0 move_to(target_zone=0) -> pending +11t [T 0.18 P 0.00 B 12.12]
t=1112 A0 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 11.71]
t=1147 A1 move_to(target_zone=0) -> pending +21t [T 0.00 P 0.00 B 11.33]
t=1178 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 10.98]
t=1204 A1 process(input_slot=0,station=0) -> started +12t [T 2.35 P 0.00 B 10.70]
t=1241 A1 deposit(target=0,slot=1) -> success +11t [T 1.46 P 2.96 B 10.29]
t=1275 A0 move_to(target_zone=1) -> pending +33t [T 0.65 P 1.62 B 9.91]
t=1292 A1 move_to(target_zone=3) -> pending +16t [T 0.24 P 0.95 B 9.73]
t=1324 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.00 B 9.37]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=350-700 dispatch=15 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:8
t=700-1050 dispatch=12 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=1050-1400 dispatch=9 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=14-22 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=22 A1 observe() -> ok +8t [T 19.47 P 24.13 B 19.76]
t=31 A0 move_to(target_zone=1) -> pending +9t [T 19.23 P 23.74 B 19.65]
t=44 A1 move_to(target_zone=3) -> pending +12t [T 18.92 P 23.23 B 19.50]
t=56 A0 observe() -> ok +11t [T 18.66 P 22.80 B 19.38]
t=63 A0 gather(resource_node=7) -> started +7t [T 18.46 P 22.48 B 19.29]
t=75 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=30) [T 18.18 P 22.01 B 19.16]
t=101 A0 observe() -> ok +25t [T 17.58 P 21.02 B 18.88]
t=113 A0 gather(resource_node=7) -> started +12t [T 17.26 P 20.51 B 18.74]
t=123 A1 observe() -> ok +9t [T 17.05 P 20.16 B 18.64]
t=132 A1 gather(resource_node=10) -> started +9t [T 16.81 P 19.77 B 18.53]
t=146 A0 observe() -> ok +13t [T 16.50 P 19.25 B 18.39]
t=180 A0 move_to(target_zone=0) -> pending +34t [T 15.66 P 17.88 B 18.00]
t=203 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=70) [T 15.10 P 16.97 B 17.75]
t=214 A0 observe() -> ok +10t [T 14.86 P 16.58 B 17.64]
t=225 A0 process(input_slot=0,station=0) -> started +11t [T 14.58 P 16.10 B 17.51]
t=239 A1 observe() -> ok +13t [T 14.26 P 15.59 B 17.36]
t=247 A1 process(input_slot=0,station=0) -> started +8t [T 14.05 P 15.24 B 17.26]
t=261 A0 observe() -> ok +13t [T 13.74 P 14.73 B 17.12]
t=272 A0 deposit(target=0,slot=2) -> success +11t [T 16.45 P 14.25 B 16.99]
t=285 A0 process(input_slot=1,station=0) -> started +12t [T 16.14 P 13.74 B 16.84]
t=296 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +10t STALE(ended,age=48) [T 15.87 P 13.31 B 16.72]
t=308 A1 deposit(target=0,slot=2) -> success +11t [T 15.58 P 15.84 B 16.59]
t=326 A0 observe() -> ok +17t [T 15.18 P 15.17 B 16.40]
t=351 A0 deposit(target=0,slot=0) -> success +25t [T 17.55 P 14.15 B 16.11]
t=368 A1 process(input_slot=1,station=0) -> started +16t [T 17.14 P 13.48 B 15.93]
t=378 A1 observe() -> ok +9t [T 16.93 P 13.12 B 15.83]
t=390 A1 deposit(target=0,slot=0) -> success +12t [T 16.62 P 15.61 B 15.68]
t=403 A0 move_to(target_zone=1) -> pending +12t [T 16.30 P 15.10 B 15.54]
t=415 A1 move_to(target_zone=3) -> pending +11t [T 16.02 P 14.63 B 15.41]
t=431 A0 observe() -> ok +15t [T 15.66 P 14.04 B 15.24]
t=442 A0 gather(resource_node=8) -> started +11t [T 15.37 P 13.56 B 15.11]
t=465 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=49) [T 14.82 P 12.66 B 14.86]
t=488 A0 observe() -> ok +22t [T 14.29 P 11.79 B 14.61]
t=502 A0 move_to(target_zone=0) -> pending +14t [T 13.93 P 11.20 B 14.45]
t=520 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=54) [T 13.50 P 10.49 B 14.25]
t=538 A0 observe() -> ok +17t [T 13.09 P 9.82 B 14.06]
t=554 A0 process(input_slot=0,station=0) -> started +16t [T 12.68 P 9.16 B 13.87]
t=566 A1 observe() -> ok +11t [T 12.42 P 8.72 B 13.75]
t=578 A1 process(input_slot=0,station=0) -> started +12t [T 12.10 P 8.21 B 13.61]
t=592 A0 observe() -> ok +13t [T 11.79 P 7.70 B 13.46]
t=600 A0 deposit(target=0,slot=1) -> success +8t [T 11.58 P 7.34 B 15.37]
t=620 A1 observe() -> ok +19t [T 11.12 P 6.60 B 15.16]
t=632 A1 deposit(target=0,slot=1) -> success +12t [T 10.81 P 9.09 B 15.01]
t=665 A0 move_to(target_zone=3) -> pending +32t [T 10.02 P 7.79 B 14.65]
t=680 A1 move_to(target_zone=1) -> pending +14t [T 9.66 P 7.20 B 14.48]
t=692 A0 observe() -> ok +11t [T 9.39 P 6.76 B 14.36]
t=710 A0 gather(resource_node=10) -> started +18t [T 8.94 P 6.02 B 14.15]
t=724 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=43) [T 8.60 P 5.46 B 14.00]
t=737 A0 observe() -> ok +12t [T 8.31 P 4.99 B 13.86]
t=757 A0 move_to(target_zone=0) -> pending +20t [T 7.81 P 4.17 B 13.63]
t=782 A1 observe() -> ok +24t [T 7.23 P 3.22 B 13.37]
t=796 A1 move_to(target_zone=0) -> pending +14t [T 6.87 P 2.63 B 13.20]
t=811 A0 observe() -> ok +14t [T 6.54 P 2.08 B 13.05]
t=821 A0 process(input_slot=0,station=0) -> started +10t [T 6.27 P 1.65 B 12.93]
t=836 A1 observe() -> ok +14t [T 5.94 P 1.10 B 12.77]
t=849 A1 process(input_slot=0,station=0) -> started +13t [T 5.60 P 0.54 B 12.62]
t=890 A0 observe() -> ok +40t [T 4.64 P 0.00 B 12.17]
t=914 A0 deposit(target=0,slot=1) -> success +24t [T 4.04 P 2.96 B 11.90]
t=932 A1 observe() -> ok +17t [T 3.63 P 2.29 B 11.71]
t=950 A1 deposit(target=0,slot=1) -> success +18t [T 3.18 P 1.54 B 13.50]
t=974 A0 move_to(target_zone=1) -> pending +23t [T 2.60 P 0.60 B 13.24]
t=988 A1 move_to(target_zone=3) -> pending +13t [T 2.26 P 0.05 B 13.08]
t=1000 A0 observe() -> ok +11t [T 2.00 P 0.00 B 12.96]
t=1012 A0 gather(resource_node=7) -> started +12t [T 1.69 P 0.00 B 12.82]
t=1029 A1 observe() -> ok +16t [T 1.30 P 0.00 B 12.64]
t=1046 A1 gather(resource_node=10) -> started +17t [T 0.87 P 0.00 B 12.44]
t=1064 A0 observe() -> ok +17t [T 0.46 P 0.00 B 12.25]
t=1075 A0 move_to(target_zone=0) -> pending +11t [T 0.18 P 0.00 B 12.12]
t=1097 A0 observe() -> ok +21t [T 0.00 P 0.00 B 11.89]
t=1112 A0 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 11.71]
t=1126 A1 observe() -> ok +13t [T 0.00 P 0.00 B 11.57]
t=1147 A1 move_to(target_zone=0) -> pending +21t [T 0.00 P 0.00 B 11.33]
t=1167 A0 observe() -> ok +19t [T 0.00 P 0.00 B 11.12]
t=1178 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 10.98]
t=1192 A1 observe() -> ok +13t [T 2.66 P 0.00 B 10.84]
t=1204 A1 process(input_slot=0,station=0) -> started +12t [T 2.35 P 0.00 B 10.70]
t=1217 A1 observe() -> ok +12t [T 2.06 P 0.00 B 10.56]
t=1230 A1 observe() -> ok +13t [T 1.75 P 0.00 B 10.42]
t=1241 A1 deposit(target=0,slot=1) -> success +11t [T 1.46 P 2.96 B 10.29]
t=1275 A0 move_to(target_zone=1) -> pending +33t [T 0.65 P 1.62 B 9.91]
t=1292 A1 move_to(target_zone=3) -> pending +16t [T 0.24 P 0.95 B 9.73]
t=1310 A0 observe() -> ok +17t [T 0.00 P 0.28 B 9.54]
t=1324 A0 gather(resource_node=7) -> started +14t [T 0.00 P 0.00 B 9.37]
