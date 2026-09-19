## H. HEADER
t=0-2223 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s1_a2 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=1
t=0-2223 outcome=provider_failure survival=2223/18000 realized_gap=102.33 cv=0.72 turns: decision=52 dispatch=10 dispatch_all=10 observe=42 clock=0 get_rules=0 no_tool=0 fail=0
t=0-2223 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.734 censored=None infra_excluded=True
t=0-2223 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-2223 digest_version=1.1 est_tokens=2346 compressed=none warnings=0

## M. BUFFER MILESTONES
t=54 0% T=19.8/100 P=24.7/100 B=19.9/100 I=100.0
t=1667 10% T=16.7/100 P=17.7/100 B=17.1/100 I=100.0
t=54 thermal first < 25% of max (19.80/100)
t=54 power first < 25% of max (24.67/100)
t=54 biofilter first < 25% of max (19.91/100)
t=54 integrity floor 100.00
t=2223 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=525-2223 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 14.7->17.6] | idle 603t in 4 spans (long: t=958-1308) | turns: 5 dispatch, 22 observe, 0 clock, 0 fail
t=0-2223 A0 SUMMARY cycles=1 slots/trip={1: 1} lane_mix={'?': 1} mean_cycle=1698t idle=603t (27.1% of survival; threshold 25t of loop 500t) turns={'observe': 23, 'move_to': 2, 'gather': 1, 'process': 1, 'deposit': 1}
t=604-2223 A1.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 17.3->20.2] | idle 423t in 4 spans | turns: 5 dispatch, 19 observe, 0 clock, 0 fail
t=0-2223 A1 SUMMARY cycles=1 slots/trip={1: 1} lane_mix={'?': 1} mean_cycle=1619t idle=423t (19.0% of survival; threshold 25t of loop 500t) turns={'move_to': 2, 'observe': 19, 'gather': 1, 'process': 1, 'deposit': 1}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 8/10 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 4; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=524 E.2 request_retries=2 on move_to
t=603 E.3 conversation_reset (not tied to a compaction row)
t=700 E.4 conversation_reset (not tied to a compaction row)
t=840 E.5 conversation_reset (not tied to a compaction row)
t=880 E.6 conversation_reset (not tied to a compaction row)
t=903 E.7 conversation_reset (not tied to a compaction row)
t=928 E.8 conversation_reset (not tied to a compaction row)
t=968 E.9 conversation_reset (not tied to a compaction row)
t=991 E.10 conversation_reset (not tied to a compaction row)
t=1007 E.11 conversation_reset (not tied to a compaction row)
t=1023 E.12 conversation_reset (not tied to a compaction row)
t=1045 E.13 conversation_reset (not tied to a compaction row)
t=1063 E.14 conversation_reset (not tied to a compaction row)
t=1079 E.15 conversation_reset (not tied to a compaction row)
t=1094 E.16 conversation_reset (not tied to a compaction row)
t=1112 E.17 conversation_reset (not tied to a compaction row)
t=1126 E.18 conversation_reset (not tied to a compaction row)
t=1147 E.19 conversation_reset (not tied to a compaction row)
t=1166 E.20 conversation_reset (not tied to a compaction row)
t=1186 E.21 conversation_reset (not tied to a compaction row)
t=1203 E.22 conversation_reset (not tied to a compaction row)
t=1265 E.23 conversation_reset (not tied to a compaction row)
t=1297 E.24 conversation_reset (not tied to a compaction row)
t=1322 E.25 conversation_reset (not tied to a compaction row)
t=1415 E.26 conversation_reset (not tied to a compaction row)
t=1557 E.27 conversation_reset (not tied to a compaction row)
t=2223 E.28 provider_request -> provider_failure
t=2223 E.29 final_state -> provider_failure
t=1265-2223 TERMINAL SEGMENT (last 10 decision turns):
t=1265 A1 deposit(target=0,slot=1) -> success +13t STALE(ended,age=None) [T 15.25 P 20.21 B 17.82]
t=1290 A0 observe() -> ok +24t [T 15.16 P 20.07 B 17.78]
t=1297 A1 observe() -> ok +7t [T 15.14 P 20.02 B 17.76]
t=1308 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 15.09 P 19.95 B 17.74]
t=1322 A0 observe() -> ok +13t [T 15.04 P 19.87 B 17.72]
t=1329 A1 observe() -> ok +7t [T 15.02 P 19.83 B 17.71]
t=1415 A0 observe() -> ok +86t [T 14.69 P 19.30 B 17.56]
t=1445 A0 deposit(target=0,slot=1) -> success +30t STALE(ended,age=None) [T 17.58 P 19.11 B 17.51]
t=1557 A0 observe() -> ok +111t [T 17.16 P 18.43 B 17.32]
t=1667 A1 observe() -> ok +110t [T 16.75 P 17.75 B 17.13]
t=524-2223 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=524 A0 move_to(target_zone=1) -> pending +470t [T 18.03 P 21.77 B 19.09]
t=603 A1 move_to(target_zone=3) -> pending +78t [T 17.74 P 21.29 B 18.96]
t=851 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=None) [T 16.81 P 19.76 B 18.53]
t=903 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=None) [T 16.61 P 19.44 B 18.44]
t=957 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=None) [T 16.41 P 19.11 B 18.35]
t=982 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=None) [T 16.31 P 18.96 B 18.31]
t=1186 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=None) [T 15.55 P 17.70 B 17.95]
t=1265 A1 deposit(target=0,slot=1) -> success +13t STALE(ended,age=None) [T 15.25 P 20.21 B 17.82]
t=1308 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 15.09 P 19.95 B 17.74]
t=1445 A0 deposit(target=0,slot=1) -> success +30t STALE(ended,age=None) [T 17.58 P 19.11 B 17.51]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=10 observe=42 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1800-3600 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=991-1172 longest consecutive observe run: 22 turns, 181 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=54 A0 observe() -> ok +53t [T 19.80 P 24.67 B 19.91]
t=524 A0 move_to(target_zone=1) -> pending +470t [T 18.03 P 21.77 B 19.09]
t=603 A1 move_to(target_zone=3) -> pending +78t [T 17.74 P 21.29 B 18.96]
t=672 A0 observe() -> ok +68t [T 17.48 P 20.87 B 18.84]
t=700 A1 observe() -> ok +28t [T 17.38 P 20.70 B 18.79]
t=783 A0 observe() -> ok +83t [T 17.06 P 20.19 B 18.65]
t=840 A0 observe() -> ok +57t [T 16.85 P 19.83 B 18.55]
t=851 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=None) [T 16.81 P 19.76 B 18.53]
t=880 A0 observe() -> ok +28t [T 16.70 P 19.59 B 18.48]
t=889 A1 observe() -> ok +9t [T 16.67 P 19.53 B 18.47]
t=903 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=None) [T 16.61 P 19.44 B 18.44]
t=915 A1 observe() -> ok +11t [T 16.57 P 19.37 B 18.42]
t=928 A0 observe() -> ok +13t [T 16.52 P 19.29 B 18.40]
t=957 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=None) [T 16.41 P 19.11 B 18.35]
t=968 A1 observe() -> ok +10t [T 16.37 P 19.05 B 18.33]
t=982 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=None) [T 16.31 P 18.96 B 18.31]
t=991 A0 observe() -> ok +8t [T 16.28 P 18.91 B 18.29]
t=999 A1 observe() -> ok +8t [T 16.25 P 18.86 B 18.28]
t=1007 A0 observe() -> ok +8t [T 16.22 P 18.81 B 18.26]
t=1014 A1 observe() -> ok +7t [T 16.20 P 18.76 B 18.25]
t=1023 A0 observe() -> ok +9t [T 16.16 P 18.71 B 18.24]
t=1038 A1 observe() -> ok +15t [T 16.11 P 18.62 B 18.21]
t=1045 A0 observe() -> ok +7t [T 16.08 P 18.57 B 18.20]
t=1056 A1 observe() -> ok +11t [T 16.04 P 18.51 B 18.18]
t=1063 A0 observe() -> ok +7t [T 16.01 P 18.46 B 18.17]
t=1070 A1 observe() -> ok +7t [T 15.99 P 18.42 B 18.16]
t=1079 A0 observe() -> ok +9t [T 15.95 P 18.36 B 18.14]
t=1087 A1 observe() -> ok +8t [T 15.92 P 18.32 B 18.13]
t=1094 A0 observe() -> ok +7t [T 15.90 P 18.27 B 18.11]
t=1104 A1 observe() -> ok +10t [T 15.86 P 18.21 B 18.10]
t=1112 A0 observe() -> ok +8t [T 15.83 P 18.16 B 18.08]
t=1119 A0 observe() -> ok +7t [T 15.80 P 18.12 B 18.07]
t=1126 A1 observe() -> ok +7t [T 15.78 P 18.08 B 18.06]
t=1139 A0 observe() -> ok +13t [T 15.73 P 18.00 B 18.04]
t=1147 A0 observe() -> ok +8t [T 15.70 P 17.95 B 18.02]
t=1155 A1 observe() -> ok +8t [T 15.67 P 17.90 B 18.01]
t=1166 A0 observe() -> ok +11t [T 15.63 P 17.83 B 17.99]
t=1172 A1 observe() -> ok +6t [T 15.61 P 17.79 B 17.98]
t=1186 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=None) [T 15.55 P 17.70 B 17.95]
t=1195 A1 observe() -> ok +8t [T 15.52 P 17.65 B 17.94]
t=1203 A0 observe() -> ok +8t [T 15.49 P 17.60 B 17.93]
t=1252 A1 observe() -> ok +49t [T 15.31 P 17.30 B 17.84]
t=1265 A1 deposit(target=0,slot=1) -> success +13t STALE(ended,age=None) [T 15.25 P 20.21 B 17.82]
t=1290 A0 observe() -> ok +24t [T 15.16 P 20.07 B 17.78]
t=1297 A1 observe() -> ok +7t [T 15.14 P 20.02 B 17.76]
t=1308 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 15.09 P 19.95 B 17.74]
t=1322 A0 observe() -> ok +13t [T 15.04 P 19.87 B 17.72]
t=1329 A1 observe() -> ok +7t [T 15.02 P 19.83 B 17.71]
t=1415 A0 observe() -> ok +86t [T 14.69 P 19.30 B 17.56]
t=1445 A0 deposit(target=0,slot=1) -> success +30t STALE(ended,age=None) [T 17.58 P 19.11 B 17.51]
t=1557 A0 observe() -> ok +111t [T 17.16 P 18.43 B 17.32]
t=1667 A1 observe() -> ok +110t [T 16.75 P 17.75 B 17.13]
