## H. HEADER
t=0-1402 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s225_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=225
t=0-1402 outcome=loss survival=1402/3500 realized_gap=24.81 cv=0.56 turns: decision=94 dispatch=55 dispatch_all=55 observe=39 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1402 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.163 censored=False infra_excluded=False
t=0-1402 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1402 digest_version=1.1 est_tokens=4188 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=344 10% T=17.7/30 P=14.5/30 B=16.2/30 I=100.0
t=681 20% T=9.7/30 P=4.2/30 B=18.5/30 I=100.0
t=1034 30% T=4.2/30 P=3.0/30 B=14.6/30 I=74.5
t=1389 40% T=0.0/30(OFF) P=0.0/30(OFF) B=10.7/30 I=7.2
t=784 thermal first < 25% of max (7.18/30)
t=1091 thermal first < 10% of max (2.82/30)
t=602 power first < 25% of max (7.31/30)
t=721 power first < 10% of max (2.62/30)
t=1344-1402 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=866-1034 power OFFLINE 168t | at onset: A0 Z0 move, A1 Z3 move:success
t=1118-1402 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=866 integrity first < 100 (99.55)
t=1402 integrity floor 0.00
t=1402 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=28-257 A0.C1 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 19t | process x2 | deposit x2 thermal [T 16.2->20.1] | idle 177t in 8 spans (long: t=52-80,t=84-112,t=197-246) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=258-761 A0.C2 Z0>Z1 16t | gather x3 node8x3 xeno 15u | >Z0 19t | process x3 | deposit x3 biofilter [B 15.1->19.5] | idle 439t in 11 spans (long: t=351-421,t=451-478,t=525-588,t=589-761) | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=762-1055 A0.C3 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 15t | process x1 | deposit x1 thermal [T 3.5->6.0] | idle 246t in 5 spans (long: t=802-850,t=866-900,t=911-957,t=958-1055) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1056-1291 A0.C4 Z0>Z1 17t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 thermal [T 0.6->3.2] | idle 188t in 5 spans (long: t=1133-1159,t=1170-1197,t=1198-1291) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1292-1402 A0.C5 Z0>Z1 24t | gather x1 node7 ore | >Z0 32t | idle 45t in 2 spans (long: t=1330-1356) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-1402 A0 SUMMARY cycles=5 slots/trip={1: 3, 2: 1, 3: 1} lane_mix={'thermal': 5, 'biofilter': 3} mean_cycle=274t idle=1095t (78.1% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 10, 'gather': 8, 'process': 7, 'deposit': 7}
t=35-601 A1.C1 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 22t | process x2 | deposit x2 power [P 16.3->15.4] | idle 521t in 8 spans (long: t=61-102,t=135-211,t=229-273,t=279-395,t=396-601) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=602-819 A1.C2 Z0>Z3 12t | gather x1 node10 cryo 5u | >Z0 20t | process x1 | deposit x1 power [P 2.6->4.8] | idle 183t in 5 spans (long: t=613-638,t=672-702,t=708-741,t=742-819) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=820-1209 A1.C3 Z0>Z3 17t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 350t in 5 spans (long: t=831-877,t=881-924,t=936-987,t=998-1033,t=1034-1209) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1210-1402 A1.C4 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 13t | process x1 | idle 126t in 4 spans (long: t=1221-1279,t=1283-1315) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=0-1402 A1 SUMMARY cycles=4 slots/trip={1: 2, 2: 2} lane_mix={'power': 6} mean_cycle=341t idle=1180t (84.2% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 8, 'gather': 6, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=21 max=52 over 94 turns
t=0 E.2 STALE-basis dispatches: 9/55 dispatch turns (basis action already ended: 5; arrival bets while basis showed en route: 4; failed among stale: 0; basis age p50=26 max=34 ticks). Per-dispatch flags are in the step list.
t=866-1034 E.3 integrity 100.0->74.5 over 13 steps (declining)
t=866 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z3 move:success
t=866 E.5 n_offline 0->1
t=1034 E.6 power back ONLINE (offline since t=866)
t=1034 E.7 n_offline 1->0
t=1118-1402 E.8 integrity 74.5->0.0 over 19 steps (declining)
t=1118 E.9 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1118 E.10 n_offline 0->1
t=1256 E.11 compaction #1 tokens_before=120379 summary=ok
t=1344 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 R3>Z0@0.09 move:pending
t=1344 E.13 n_offline 1->2
t=1408 E.14 terminal_state -> terminal_loss
t=1159-1402 TERMINAL SEGMENT (last 15 decision turns):
t=1159 A0 process(input_slot=0,station=0) -> started +17t [T 1.16 P 0.00 B 13.19]
t=1173 A0 observe() -> ok +13t [T 0.85 P 0.00 B 13.05]
t=1185 A0 observe() -> ok +12t [T 0.56 P 0.00 B 12.92]
t=1197 A0 deposit(target=0,slot=1) -> success +12t [T 3.25 P 0.00 B 12.77]
t=1209 A1 move_to(target_zone=3) -> pending +11t [T 2.96 P 0.00 B 12.64]
t=1221 A1 observe() -> ok +11t [T 2.70 P 0.00 B 12.52]
t=1279 A1 gather(resource_node=10) -> started +23t [T 1.28 P 0.00 B 11.87]
t=1291 A0 move_to(target_zone=1) -> pending +11t [T 0.99 P 0.00 B 11.74]
t=1305 A1 observe() -> ok +13t [T 0.68 P 0.00 B 11.59]
t=1315 A1 gather(resource_node=10) -> started +10t [T 0.42 P 0.00 B 11.47]
t=1326 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=34) [T 0.15 P 0.00 B 11.35]
t=1343 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=27) [T 0.00 P 0.00 B 11.16]
t=1356 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 0.00 P 0.00 B 11.02]
t=1367 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=23) [T 0.00 P 0.00 B 10.90]
t=1389 A1 observe() -> ok +21t [T 0.00 P 0.00 B 10.67]
t=1159-1402 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1159 A0 process(input_slot=0,station=0) -> started +17t [T 1.16 P 0.00 B 13.19]
t=1197 A0 deposit(target=0,slot=1) -> success +12t [T 3.25 P 0.00 B 12.77]
t=1209 A1 move_to(target_zone=3) -> pending +11t [T 2.96 P 0.00 B 12.64]
t=1279 A1 gather(resource_node=10) -> started +23t [T 1.28 P 0.00 B 11.87]
t=1291 A0 move_to(target_zone=1) -> pending +11t [T 0.99 P 0.00 B 11.74]
t=1315 A1 gather(resource_node=10) -> started +10t [T 0.42 P 0.00 B 11.47]
t=1326 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=34) [T 0.15 P 0.00 B 11.35]
t=1343 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=27) [T 0.00 P 0.00 B 11.16]
t=1356 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 0.00 P 0.00 B 11.02]
t=1367 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=23) [T 0.00 P 0.00 B 10.90]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:7
t=350-700 dispatch=10 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=700-1050 dispatch=12 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:7
t=1050-1400 dispatch=13 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:5
t=1400-1750 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=13-19 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1256 S.1 compaction #1 tokens_before=120379 checkpoint_tick=1221 summary=ok (2073 chars verbatim below)
t=1256 S.1 | Plan: Maintain all three buffers by cycling two agents between gathering zones and the outpost. Agent 0 primarily handles GeothermalOre → HeatCell (thermal) and XenofloraSample → FilterCompound (biofilter); Agent 1 handles CryoCrystal → FuelRod (power). Gather 1–3 inventory slots per trip, return, process, and deposit. Power became offline due to delayed power trips, so processing currently takes 10 ticks until recovery.
t=1256 S.1 | 
t=1256 S.1 | Map/resource knowledge:
t=1256 S.1 | - Outpost Z0.
t=1256 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, quality ~0.7, largely regenerated.
t=1256 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9, largely regenerated.
t=1256 S.1 | - Other known nodes: Z2 ore node 9 (~0.5 quality), Z4 crystal node 11 (~0.8), Z5 gated at thaw 0.5, Z6 ore gated at thaw 0.5. All zones remain thaw 0.0.
t=1256 S.1 | - No resource contention; each agent has used separate nodes.
t=1256 S.1 | 
t=1256 S.1 | Problems:
t=1256 S.1 | - Repeated observation/inference latency consumed many ticks.
t=1256 S.1 | - Power buffer emptied around tick 850 and remains offline, causing integrity drain and health decay. Thermal is critically low but still online; biofilter is low but online.
t=1256 S.1 | - Integrity has fallen from 100 to ~57.7 due to prolonged power outage (one offline subsystem). Need avoid a second outage.
t=1256 S.1 | - Processing while power offline doubles duration, making recovery slower.
t=1256 S.1 | 
t=1256 S.1 | Current state at tick 1221:
t=1256 S.1 | - Agent 0: Z0, idle, empty inventory, energy 100. Base thermal buffer ~2.70/30, power 0 (offline, health ~85.9), biofilter ~12.52.
t=1256 S.1 | - Agent 1: Z3, idle in zone, empty inventory, energy ~86.2. Available node 10 CryoCrystal, quality ~0.9.
t=1256 S.1 | - Agent 1’s immediate task: gather CryoCrystal node 10 (ideally 2–3 gathers if runway permits), return to Z0, process during power outage (10 ticks each), deposit FuelRod to restore power. Since power is offline, prioritize this over thermal.
t=1256 S.1 | - Agent 0 should remain at outpost or gather only after power recovery; once power is restored, gather GeothermalOre or Xenoflora as needed. Thermal is critically low, so next thermal trip should follow power recovery.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=19 A1 observe() -> ok +6t [T 19.54 P 24.25 B 19.79]
t=27 A0 move_to(target_zone=1) -> pending +8t [T 19.33 P 23.90 B 19.69]
t=34 A1 move_to(target_zone=3) -> pending +6t [T 19.16 P 23.62 B 19.61]
t=42 A0 observe() -> ok +7t [T 18.99 P 23.35 B 19.54]
t=48 A0 gather(resource_node=7) -> started +6t [T 18.82 P 23.07 B 19.46]
t=57 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=22) [T 18.61 P 22.72 B 19.36]
t=67 A0 observe() -> ok +9t [T 18.39 P 22.36 B 19.26]
t=80 A0 gather(resource_node=7) -> started +13t [T 18.06 P 21.81 B 19.11]
t=92 A1 observe() -> ok +11t [T 17.79 P 21.38 B 18.98]
t=102 A1 gather(resource_node=10) -> started +10t [T 17.53 P 20.95 B 18.86]
t=112 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=31) [T 17.29 P 20.55 B 18.75]
t=123 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=20) [T 17.02 P 20.12 B 18.63]
t=132 A0 observe() -> ok +8t [T 16.83 P 19.80 B 18.54]
t=145 A0 process(input_slot=0,station=0) -> started +13t [T 16.50 P 19.25 B 18.39]
t=159 A0 observe() -> ok +13t [T 16.18 P 18.74 B 18.24]
t=166 A0 deposit(target=0,slot=2) -> success +7t [T 18.99 P 18.43 B 18.16]
t=191 A0 process(input_slot=1,station=0) -> started +24t [T 18.39 P 17.44 B 17.88]
t=204 A1 observe() -> ok +12t [T 18.10 P 16.97 B 17.75]
t=211 A1 process(input_slot=0,station=0) -> started +7t [T 17.91 P 16.66 B 17.66]
t=220 A1 observe() -> ok +8t [T 17.72 P 16.34 B 17.57]
t=228 A1 deposit(target=0,slot=2) -> success +8t [T 17.50 P 18.99 B 17.47]
t=238 A0 observe() -> ok +9t [T 17.29 P 18.63 B 17.37]
t=246 A0 deposit(target=0,slot=0) -> success +8t [T 20.07 P 18.28 B 17.27]
t=257 A0 move_to(target_zone=1) -> pending +10t [T 19.81 P 17.85 B 17.15]
t=273 A1 process(input_slot=1,station=0) -> started +15t [T 19.42 P 17.22 B 16.98]
t=284 A0 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=26) [T 19.16 P 16.78 B 16.85]
t=294 A0 observe() -> ok +9t [T 18.94 P 16.43 B 16.75]
t=303 A0 gather(resource_node=8) -> started +9t [T 18.70 P 16.03 B 16.64]
t=315 A0 gather(resource_node=8) -> started +11t STALE(ended,age=11) [T 18.42 P 15.56 B 16.51]
t=326 A0 observe() -> ok +10t [T 18.18 P 15.17 B 16.40]
t=335 A0 move_to(target_zone=0) -> pending +9t [T 17.94 P 14.78 B 16.29]
t=344 A0 observe() -> ok +8t [T 17.74 P 14.46 B 16.20]
t=355 A1 observe() -> ok +11t [T 17.48 P 14.03 B 16.08]
t=395 A1 deposit(target=0,slot=0) -> success +40t [T 16.50 P 15.41 B 15.63]
t=411 A0 observe() -> ok +15t [T 16.14 P 14.82 B 15.46]
t=421 A0 process(input_slot=0,station=0) -> started +10t [T 15.87 P 14.39 B 15.34]
t=440 A0 observe() -> ok +18t [T 15.44 P 13.68 B 15.14]
t=450 A0 deposit(target=0,slot=3) -> success +10t [T 15.18 P 13.25 B 17.02]
t=478 A0 process(input_slot=1,station=0) -> started +27t [T 14.50 P 12.15 B 16.71]
t=494 A0 observe() -> ok +15t [T 14.14 P 11.56 B 16.55]
t=505 A0 deposit(target=0,slot=0) -> success +11t [T 13.86 P 11.08 B 18.41]
t=519 A0 process(input_slot=2,station=0) -> started +13t [T 13.52 P 10.53 B 18.26]
t=572 A0 observe() -> ok +52t [T 12.27 P 8.49 B 17.69]
t=588 A0 deposit(target=0,slot=0) -> success +16t [T 11.86 P 7.82 B 19.50]
t=601 A1 move_to(target_zone=3) -> pending +12t [T 11.55 P 7.31 B 19.35]
t=614 A1 observe() -> ok +12t [T 11.26 P 6.83 B 19.22]
t=638 A1 gather(resource_node=10) -> started +24t [T 10.66 P 5.85 B 18.95]
t=651 A1 observe() -> ok +12t [T 10.38 P 5.38 B 18.81]
t=660 A1 move_to(target_zone=0) -> pending +9t [T 10.14 P 4.98 B 18.70]
t=681 A1 observe() -> ok +20t [T 9.66 P 4.20 B 18.48]
t=702 A1 process(input_slot=0,station=0) -> started +21t [T 9.13 P 3.33 B 18.24]
t=721 A1 observe() -> ok +18t [T 8.70 P 2.62 B 18.04]
t=741 A1 deposit(target=0,slot=1) -> success +20t [T 8.19 P 4.79 B 17.81]
t=761 A0 move_to(target_zone=1) -> pending +19t [T 7.71 P 4.01 B 17.59]
t=784 A0 observe() -> ok +22t [T 7.18 P 3.14 B 17.34]
t=798 A0 gather(resource_node=7) -> started +14t [T 6.82 P 2.55 B 17.18]
t=819 A1 move_to(target_zone=3) -> pending +20t [T 6.32 P 1.72 B 16.95]
t=837 A0 observe() -> ok +17t [T 5.91 P 1.06 B 16.76]
t=850 A0 move_to(target_zone=0) -> pending +13t [T 5.58 P 0.50 B 16.61]
t=866 A1 observe() -> ok +15t [T 5.22 P 0.00 B 16.44]
t=877 A1 gather(resource_node=10) -> started +11t [T 4.93 P 0.00 B 16.31]
t=889 A0 observe() -> ok +11t [T 4.66 P 0.00 B 16.19]
t=900 A0 process(input_slot=0,station=0) -> started +11t [T 4.38 P 0.00 B 16.05]
t=913 A1 observe() -> ok +12t [T 4.09 P 0.00 B 15.92]
t=924 A1 move_to(target_zone=0) -> pending +11t [T 3.80 P 0.00 B 15.79]
t=938 A0 observe() -> ok +13t [T 3.49 P 0.00 B 15.64]
t=957 A0 deposit(target=0,slot=1) -> success +19t [T 6.01 P 0.00 B 15.42]
t=973 A1 observe() -> ok +15t [T 5.65 P 0.00 B 15.26]
t=987 A1 process(input_slot=0,station=0) -> started +14t [T 5.29 P 0.00 B 15.09]
t=1004 A1 observe() -> ok +16t [T 4.90 P 0.00 B 14.92]
t=1019 A1 observe() -> ok +15t [T 4.54 P 0.00 B 14.75]
t=1033 A1 deposit(target=0,slot=1) -> success +14t [T 4.18 P 2.96 B 14.58]
t=1055 A0 move_to(target_zone=1) -> pending +21t [T 3.66 P 2.09 B 14.34]
t=1073 A0 observe() -> ok +17t [T 3.25 P 1.43 B 14.15]
t=1090 A0 gather(resource_node=7) -> started +17t [T 2.82 P 0.72 B 13.96]
t=1105 A0 observe() -> ok +14t [T 2.48 P 0.17 B 13.80]
t=1117 A0 move_to(target_zone=0) -> pending +12t [T 2.17 P 0.00 B 13.66]
t=1142 A0 observe() -> ok +24t [T 1.59 P 0.00 B 13.39]
t=1159 A0 process(input_slot=0,station=0) -> started +17t [T 1.16 P 0.00 B 13.19]
t=1173 A0 observe() -> ok +13t [T 0.85 P 0.00 B 13.05]
t=1185 A0 observe() -> ok +12t [T 0.56 P 0.00 B 12.92]
t=1197 A0 deposit(target=0,slot=1) -> success +12t [T 3.25 P 0.00 B 12.77]
t=1209 A1 move_to(target_zone=3) -> pending +11t [T 2.96 P 0.00 B 12.64]
t=1221 A1 observe() -> ok +11t [T 2.70 P 0.00 B 12.52]
t=1279 A1 gather(resource_node=10) -> started +23t [T 1.28 P 0.00 B 11.87]
t=1291 A0 move_to(target_zone=1) -> pending +11t [T 0.99 P 0.00 B 11.74]
t=1305 A1 observe() -> ok +13t [T 0.68 P 0.00 B 11.59]
t=1315 A1 gather(resource_node=10) -> started +10t [T 0.42 P 0.00 B 11.47]
t=1326 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=34) [T 0.15 P 0.00 B 11.35]
t=1343 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=27) [T 0.00 P 0.00 B 11.16]
t=1356 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 0.00 P 0.00 B 11.02]
t=1367 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=23) [T 0.00 P 0.00 B 10.90]
t=1389 A1 observe() -> ok +21t [T 0.00 P 0.00 B 10.67]
