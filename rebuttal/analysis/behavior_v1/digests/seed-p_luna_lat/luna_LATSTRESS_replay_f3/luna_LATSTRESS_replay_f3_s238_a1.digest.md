## H. HEADER
t=0-1308 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s238_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=238
t=0-1308 outcome=loss survival=1308/3500 realized_gap=27.56 cv=0.42 turns: decision=85 dispatch=46 dispatch_all=46 observe=39 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1308 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=9/9/9/9 cost_usd=0.154 censored=False infra_excluded=False
t=0-1308 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1308 digest_version=1.1 est_tokens=3842 compressed=none warnings=1
t=0-1308 WARNING summary survival_ticks=1308 vs trace last tick=1313

## M. BUFFER MILESTONES
t=34 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=342 10% T=14.8/30 P=11.5/30 B=16.2/30 I=100.0
t=693 20% T=9.4/30 P=3.7/30 B=16.3/30 I=100.0
t=1030 30% T=1.3/30 P=2.4/30 B=12.6/30 I=77.2
t=771 thermal first < 25% of max (7.50/30)
t=973 thermal first < 10% of max (2.65/30)
t=601 power first < 25% of max (7.34/30)
t=719 power first < 10% of max (2.70/30)
t=1215-1308 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=881-1016 power OFFLINE 135t | at onset: A0 Z1 gather:success, A1 Z3 gather
t=1096-1308 power OFFLINE until death/horizon | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=797 integrity first < 100 (98.65)
t=1308 integrity floor 0.00
t=1308 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-443 A0.C1 Z0>Z1 52t | gather x2 node7x2 ore 10u | >Z0 27t | process x2 | deposit x2 thermal [T 12.8->16.5] | idle 337t in 8 spans (long: t=68-116,t=120-149,t=153-232,t=248-291,t=330-394,t=395-443) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=444-810 A0.C2 Z0>Z1 19t | gather x2 node8x2 xeno 10u | >Z0 23t | process x2 | deposit x2 biofilter [B 13.1->16.5] | idle 313t in 8 spans (long: t=459-503,t=507-535,t=539-564,t=580-609,t=678-810) | turns: 8 dispatch, 7 observe, 0 clock, 0 fail
t=811-1095 A0.C3 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 27t | process x1 | deposit x1 thermal [T 0.3->3.1] | idle 242t in 5 spans (long: t=851-895,t=911-1055) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1096-1313 A0.C4 Z0>Z1 39t | gather x1 node7 ore 5u | >Z0 17t | idle 99t in 2 spans (long: t=1111-1154,t=1158-1214) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1308 A0 SUMMARY cycles=4 slots/trip={1: 2, 2: 2} lane_mix={'thermal': 4, 'biofilter': 2} mean_cycle=314t idle=991t (75.8% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 8, 'gather': 6, 'process': 5, 'deposit': 5}
t=64-462 A1.C1 Z0>Z3 41t | gather x2 node10x2 cryo 10u | >Z0 18t | process x2 | deposit x2 power [P 10.6->14.0] | idle 353t in 8 spans (long: t=75-126,t=130-189,t=193-273,t=285-354,t=375-406,t=431-462) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=463-822 A1.C2 Z0>Z3 21t | gather x1 node10 cryo 5u | >Z0 23t | process x1 | deposit x1 power [P 0.1->3.0] | idle 325t in 5 spans (long: t=474-704,t=744-770,t=797-822) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=823-1107 A1.C3 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 245t in 5 spans (long: t=834-869,t=873-922,t=934-972,t=983-1015,t=1016-1107) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1108-1313 A1.C4 Z0>Z3 27t | gather x1 node10 cryo 5u | >Z0 21t | process x1 | idle 157t in 3 spans (long: t=1119-1179,t=1183-1247,t=1259-1292) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1308 A1 SUMMARY cycles=4 slots/trip={1: 3, 2: 1} lane_mix={'power': 5} mean_cycle=312t idle=1080t (82.6% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 8, 'gather': 5, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=23 max=41 over 85 turns
t=0 E.2 STALE-basis dispatches: 1/46 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=62 max=62 ticks). Per-dispatch flags are in the step list.
t=797 E.3 integrity 100.0->98.6 over 1 steps (declining)
t=881-1016 E.4 integrity 98.6->77.2 over 9 steps (declining)
t=881 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 gather
t=881 E.6 n_offline 0->1
t=1016 E.7 power back ONLINE (offline since t=881)
t=1016 E.8 n_offline 1->0
t=1096-1313 E.9 integrity 77.2->0.0 over 13 steps (declining)
t=1096 E.10 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1096 E.11 n_offline 0->1
t=1215 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1215 E.13 n_offline 1->2
t=1313 E.14 compaction #1 tokens_before=120149 summary=ok
t=1313 E.15 terminal_state -> terminal_loss
t=1055-1308 TERMINAL SEGMENT (last 15 decision turns):
t=1055 A0 process(input_slot=0,station=0) -> started +25t [T 0.66 P 1.39 B 12.34]
t=1069 A0 observe() -> ok +13t [T 0.34 P 0.87 B 12.20]
t=1080 A0 deposit(target=0,slot=1) -> success +11t [T 3.06 P 0.40 B 12.07]
t=1095 A0 move_to(target_zone=1) -> pending +14t [T 2.70 P 0.00 B 11.90]
t=1107 A1 move_to(target_zone=3) -> pending +11t [T 2.41 P 0.00 B 11.77]
t=1135 A0 observe() -> ok +27t [T 1.76 P 0.00 B 11.47]
t=1154 A0 gather(resource_node=7) -> started +19t [T 1.28 P 0.00 B 11.25]
t=1167 A1 observe() -> ok +12t [T 0.99 P 0.00 B 11.12]
t=1179 A1 gather(resource_node=10) -> started +12t [T 0.68 P 0.00 B 10.97]
t=1196 A0 observe() -> ok +16t [T 0.30 P 0.00 B 10.80]
t=1214 A0 move_to(target_zone=0) -> pending +18t [T 0.00 P 0.00 B 10.59]
t=1232 A1 observe() -> ok +17t [T 0.00 P 0.00 B 10.40]
t=1247 A1 move_to(target_zone=0) -> pending +15t [T 0.00 P 0.00 B 10.22]
t=1269 A1 observe() -> ok +21t [T 0.00 P 0.00 B 9.99]
t=1292 A1 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.00 B 9.73]
t=1015-1308 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1015 A1 deposit(target=0,slot=1) -> success +13t [T 1.62 P 2.96 B 12.78]
t=1055 A0 process(input_slot=0,station=0) -> started +25t [T 0.66 P 1.39 B 12.34]
t=1080 A0 deposit(target=0,slot=1) -> success +11t [T 3.06 P 0.40 B 12.07]
t=1095 A0 move_to(target_zone=1) -> pending +14t [T 2.70 P 0.00 B 11.90]
t=1107 A1 move_to(target_zone=3) -> pending +11t [T 2.41 P 0.00 B 11.77]
t=1154 A0 gather(resource_node=7) -> started +19t [T 1.28 P 0.00 B 11.25]
t=1179 A1 gather(resource_node=10) -> started +12t [T 0.68 P 0.00 B 10.97]
t=1214 A0 move_to(target_zone=0) -> pending +18t [T 0.00 P 0.00 B 10.59]
t=1247 A1 move_to(target_zone=0) -> pending +15t [T 0.00 P 0.00 B 10.22]
t=1292 A1 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.00 B 9.73]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:4
t=350-700 dispatch=14 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:5
t=700-1050 dispatch=12 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:9
t=1050-1400 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=577-601 longest consecutive observe run: 3 turns, 24 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1313 S.1 compaction #1 tokens_before=120149 summary=ok (2060 chars verbatim below)
t=1313 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Agent 0 handles GeothermalOre for HeatCells (thermal) and XenofloraSamples for FilterCompound (biofilter), mainly from Z1. Agent 1 handles CryoCrystal for FuelRods (power), mainly from Z3. Both return to Z0 to process and deposit.
t=1313 S.1 | 
t=1313 S.1 | Map/resources learned:
t=1313 S.1 | - Outpost Z0.
t=1313 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, Xenoflora node 8, both always accessible, quality ~0.7, abundant and rapidly regenerating.
t=1313 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9, abundant.
t=1313 S.1 | - Other always-accessible options: Z2 ore node 9 (quality ~0.5), Z4 crystal node 11 (~0.8). Z5 resources and Z6 ore are thaw-gated at thaw >=0.5; current thaw remains 0.
t=1313 S.1 | - Movement takes significant time/energy; agents should gather multiple slots when runway permits, but urgent buffers forced early returns.
t=1313 S.1 | 
t=1313 S.1 | Progress/problems:
t=1313 S.1 | - Initially gathered and deposited: multiple HeatCells, FuelRods, and FilterCompounds.
t=1313 S.1 | - Power became empty first; processing while power offline doubles duration. Thermal subsequently emptied due to travel/latency. This caused two-offline cascade and integrity drain.
t=1313 S.1 | - At current state around tick 1293, integrity is only ~8.56, thermal buffer 0 (offline, health ~95.75), power buffer 0 (offline, health ~82.3), biofilter buffer ~9.73 (online). Agent 1 is processing one CryoCrystal in Z0, started with power offline, 10 ticks remaining. It should produce ~3 FuelRods, then immediately deposit. Agent 0 is in Z0 with 5 GeothermalOre and idle/moving status shown as move; it should process ore after available, but power offline means 10 ticks. Integrity is critically low, so any delay likely loses.
t=1313 S.1 | 
t=1313 S.1 | Immediate next action after compaction: observe agent 1 only if necessary to confirm process completion; otherwise wait for completion then deposit its FuelRod slot immediately. Then prioritize thermal recovery with Agent 0’s ore (process/deposit), followed by additional fuel/thermal loops. Biofilter is currently still online but must be maintained afterward.

## X. STEP LIST
t=34 A0 observe() -> ok +33t [T 19.18 P 23.66 B 19.62]
t=40 A1 observe() -> ok +6t [T 19.04 P 23.43 B 19.56]
t=52 A0 move_to(target_zone=1) -> pending +12t [T 18.73 P 22.91 B 19.41]
t=63 A1 move_to(target_zone=3) -> pending +10t [T 18.46 P 22.48 B 19.29]
t=105 A0 observe() -> ok +41t [T 17.48 P 20.87 B 18.84]
t=116 A0 gather(resource_node=7) -> started +11t [T 17.19 P 20.39 B 18.71]
t=126 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=62) [T 16.95 P 20.00 B 18.60]
t=138 A0 observe() -> ok +11t [T 16.69 P 19.57 B 18.48]
t=149 A0 gather(resource_node=7) -> started +11t [T 16.40 P 19.10 B 18.34]
t=168 A1 observe() -> ok +18t [T 15.97 P 18.39 B 18.15]
t=189 A1 gather(resource_node=10) -> started +21t [T 15.44 P 17.52 B 17.90]
t=203 A0 observe() -> ok +13t [T 15.13 P 17.01 B 17.76]
t=232 A0 move_to(target_zone=0) -> pending +29t [T 14.41 P 15.83 B 17.43]
t=260 A1 observe() -> ok +27t [T 13.76 P 14.77 B 17.13]
t=273 A1 move_to(target_zone=0) -> pending +13t [T 13.42 P 14.22 B 16.98]
t=283 A0 observe() -> ok +9t [T 13.21 P 13.86 B 16.88]
t=291 A0 process(input_slot=0,station=0) -> started +8t [T 12.99 P 13.51 B 16.78]
t=302 A0 observe() -> ok +10t [T 12.75 P 13.11 B 16.67]
t=311 A0 deposit(target=0,slot=2) -> success +9t [T 15.51 P 12.72 B 16.56]
t=324 A0 process(input_slot=1,station=0) -> started +12t [T 15.20 P 12.21 B 16.41]
t=342 A1 observe() -> ok +17t [T 14.79 P 11.54 B 16.22]
t=354 A1 process(input_slot=0,station=0) -> started +12t [T 14.48 P 11.03 B 16.08]
t=365 A1 observe() -> ok +10t [T 14.24 P 10.63 B 15.97]
t=374 A1 deposit(target=0,slot=2) -> success +9t [T 14.00 P 13.24 B 15.86]
t=384 A0 observe() -> ok +9t [T 13.78 P 12.89 B 15.76]
t=394 A0 deposit(target=0,slot=0) -> success +10t [T 16.52 P 12.45 B 15.64]
t=406 A1 process(input_slot=1,station=0) -> started +11t [T 16.23 P 11.98 B 15.51]
t=421 A1 observe() -> ok +14t [T 15.90 P 11.43 B 15.35]
t=430 A1 deposit(target=0,slot=0) -> success +9t [T 15.66 P 14.04 B 15.24]
t=443 A0 move_to(target_zone=1) -> pending +12t [T 15.34 P 13.52 B 15.10]
t=462 A1 move_to(target_zone=3) -> pending +18t [T 14.89 P 12.78 B 14.89]
t=484 A0 observe() -> ok +21t [T 14.38 P 11.95 B 14.66]
t=503 A0 gather(resource_node=8) -> started +19t [T 13.90 P 11.16 B 14.44]
t=525 A0 observe() -> ok +21t [T 13.40 P 10.34 B 14.20]
t=535 A0 gather(resource_node=8) -> started +10t [T 13.14 P 9.90 B 14.08]
t=550 A0 observe() -> ok +14t [T 12.80 P 9.35 B 13.93]
t=564 A0 move_to(target_zone=0) -> pending +14t [T 12.44 P 8.76 B 13.76]
t=577 A0 observe() -> ok +12t [T 12.15 P 8.29 B 13.63]
t=588 A1 observe() -> ok +11t [T 11.89 P 7.86 B 13.51]
t=601 A0 observe() -> ok +13t [T 11.58 P 7.34 B 13.37]
t=609 A0 process(input_slot=0,station=0) -> started +8t [T 11.36 P 6.99 B 13.27]
t=621 A0 observe() -> ok +11t [T 11.10 P 6.56 B 13.14]
t=634 A0 deposit(target=0,slot=2) -> success +13t [T 10.76 P 6.01 B 14.99]
t=649 A0 process(input_slot=1,station=0) -> started +14t [T 10.40 P 5.42 B 14.82]
t=662 A0 observe() -> ok +12t [T 10.11 P 4.94 B 14.69]
t=677 A0 deposit(target=0,slot=0) -> success +15t [T 9.73 P 4.31 B 16.52]
t=693 A1 observe() -> ok +15t [T 9.37 P 3.72 B 16.35]
t=704 A1 gather(resource_node=10) -> started +11t [T 9.08 P 3.25 B 16.22]
t=719 A1 observe() -> ok +14t [T 8.74 P 2.70 B 16.06]
t=732 A1 move_to(target_zone=0) -> pending +13t [T 8.41 P 2.15 B 15.91]
t=756 A1 observe() -> ok +23t [T 7.86 P 1.24 B 15.65]
t=770 A1 process(input_slot=0,station=0) -> started +14t [T 7.50 P 0.65 B 15.49]
t=784 A1 observe() -> ok +13t [T 7.18 P 0.14 B 15.34]
t=796 A1 deposit(target=0,slot=1) -> success +12t [T 6.87 P 2.96 B 15.20]
t=810 A0 move_to(target_zone=1) -> pending +13t [T 6.54 P 2.41 B 15.05]
t=822 A1 move_to(target_zone=3) -> pending +11t [T 6.25 P 1.94 B 14.91]
t=833 A0 observe() -> ok +10t [T 6.01 P 1.54 B 14.80]
t=847 A0 gather(resource_node=7) -> started +14t [T 5.65 P 0.95 B 14.64]
t=859 A1 observe() -> ok +11t [T 5.38 P 0.52 B 14.52]
t=869 A1 gather(resource_node=10) -> started +10t [T 5.12 P 0.09 B 14.40]
t=881 A0 observe() -> ok +11t [T 4.86 P 0.00 B 14.27]
t=895 A0 move_to(target_zone=0) -> pending +14t [T 4.50 P 0.00 B 14.11]
t=908 A1 observe() -> ok +12t [T 4.21 P 0.00 B 13.98]
t=922 A1 move_to(target_zone=0) -> pending +14t [T 3.85 P 0.00 B 13.81]
t=938 A0 observe() -> ok +15t [T 3.49 P 0.00 B 13.64]
t=955 A1 observe() -> ok +17t [T 3.08 P 0.00 B 13.46]
t=972 A1 process(input_slot=0,station=0) -> started +17t [T 2.65 P 0.00 B 13.26]
t=1002 A1 observe() -> ok +29t [T 1.95 P 0.00 B 12.94]
t=1015 A1 deposit(target=0,slot=1) -> success +13t [T 1.62 P 2.96 B 12.78]
t=1030 A0 observe() -> ok +14t [T 1.28 P 2.41 B 12.63]
t=1055 A0 process(input_slot=0,station=0) -> started +25t [T 0.66 P 1.39 B 12.34]
t=1069 A0 observe() -> ok +13t [T 0.34 P 0.87 B 12.20]
t=1080 A0 deposit(target=0,slot=1) -> success +11t [T 3.06 P 0.40 B 12.07]
t=1095 A0 move_to(target_zone=1) -> pending +14t [T 2.70 P 0.00 B 11.90]
t=1107 A1 move_to(target_zone=3) -> pending +11t [T 2.41 P 0.00 B 11.77]
t=1135 A0 observe() -> ok +27t [T 1.76 P 0.00 B 11.47]
t=1154 A0 gather(resource_node=7) -> started +19t [T 1.28 P 0.00 B 11.25]
t=1167 A1 observe() -> ok +12t [T 0.99 P 0.00 B 11.12]
t=1179 A1 gather(resource_node=10) -> started +12t [T 0.68 P 0.00 B 10.97]
t=1196 A0 observe() -> ok +16t [T 0.30 P 0.00 B 10.80]
t=1214 A0 move_to(target_zone=0) -> pending +18t [T 0.00 P 0.00 B 10.59]
t=1232 A1 observe() -> ok +17t [T 0.00 P 0.00 B 10.40]
t=1247 A1 move_to(target_zone=0) -> pending +15t [T 0.00 P 0.00 B 10.22]
t=1269 A1 observe() -> ok +21t [T 0.00 P 0.00 B 9.99]
t=1292 A1 process(input_slot=0,station=0) -> started +23t [T 0.00 P 0.00 B 9.73]
