## H. HEADER
t=0-1472 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s218_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=218
t=0-1472 outcome=loss survival=1472/3500 realized_gap=19.67 cv=0.49 turns: decision=119 dispatch=72 dispatch_all=72 observe=46 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1472 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=16/16/16/16 cost_usd=0.194 censored=False infra_excluded=False
t=0-1472 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1472 digest_version=1.1 est_tokens=4842 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=348 10% T=17.6/30 P=17.3/30 B=16.2/30 I=100.0
t=697 20% T=15.3/30 P=6.6/30 B=14.3/30 I=100.0
t=1049 30% T=6.8/30 P=1.4/30 B=12.4/30 I=89.8
t=1391 40% T=0.0/30(OFF) P=0.0/30(OFF) B=14.6/30 I=48.2
t=1041 thermal first < 25% of max (7.02/30)
t=1220 thermal first < 10% of max (2.72/30)
t=608 power first < 25% of max (7.07/30)
t=871 power first < 10% of max (2.72/30)
t=1346-1472 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 R1>Z2@0.11 move:pending
t=945-1009 power OFFLINE 64t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=1085-1208 power OFFLINE 123t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=1365-1472 power OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 Z2 move
t=945 integrity first < 100 (99.25)
t=1472 integrity floor 0.00
t=1472 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=33-439 A0.C1 Z0>Z1 33t | gather x4 node7x4 ore 15u | >Z0 17t | process x4 | deposit x4 thermal [T 14.8->21.8] | idle 331t in 14 spans (long: t=48-74,t=78-103,t=107-137,t=141-171,t=267-317,t=323-369,t=388-422) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=440-747 A0.C2 Z0>Z1 22t | gather x3 node8x3 xeno 15u | >Z0 17t | process x1 | deposit x1 biofilter [B 13.0->14.8] | idle 257t in 7 spans (long: t=521-566,t=582-621,t=627-654,t=655-747) | turns: 7 dispatch, 6 observe, 0 clock, 0 fail
t=748-1055 A0.C3 Z0>Z1 28t | gather x1 node8 xeno 15u | >Z0 30t | process x1 | deposit x1 biofilter [B 12.4->14.2] | idle 265t in 5 spans (long: t=826-853,t=859-885,t=886-1055) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1056-1472 A0.C4 Z0>Z1 20t | gather x2 node8x2 xeno 15u | >Z0 18t | process x4 | deposit x3 biofilter [B 10.4->14.8] | idle 281t in 10 spans (long: t=1109-1147,t=1194-1236,t=1252-1301,t=1330-1380) | turns: 11 dispatch, 4 observe, 0 clock, 0 fail
t=0-1472 A0 SUMMARY cycles=4 slots/trip={1: 1, 2: 1, 3: 1, 4: 1} lane_mix={'thermal': 4, 'biofilter': 6} mean_cycle=359t idle=1134t (77.0% of survival; threshold 3t of loop 50t) turns={'observe': 25, 'move_to': 8, 'gather': 10, 'process': 10, 'deposit': 9}
t=39-450 A1.C1 Z0>Z3 27t | gather x3 node10x3 cryo 15u | >Z0 17t | process x2 | deposit x2 power [P 13.8->17.3] | idle 362t in 9 spans (long: t=50-80,t=84-112,t=116-145,t=149-189,t=201-276,t=312-347,t=348-450) | turns: 9 dispatch, 6 observe, 0 clock, 0 fail
t=451-759 A1.C2 Z0>Z3 11t | gather x1 node10 cryo 10u | >Z0 13t | process x2 | deposit x2 power [P 4.0->8.0] | idle 267t in 7 spans (long: t=462-540,t=544-594,t=606-676) | turns: 7 dispatch, 5 observe, 0 clock, 0 fail
t=760-1048 A1.C3 Z0>Z3 16t | gather x1 node10 cryo 5u | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 5 spans (long: t=771-921,t=1009-1048) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1049-1345 A1.C4 Z0>Z3 16t | gather x3 node10x3 cryo 10u | >Z0 18t | process x3 | deposit x2 power [P 0.0->3.7] | idle 235t in 11 spans (long: t=1098-1126,t=1176-1207,t=1225-1255,t=1279-1345) | turns: 10 dispatch, 3 observe, 0 clock, 1 fail
t=1346-1472 A1.C5 Z0>Z2 19t | gather x1 node9 ore | >Z0 16t | process x1 | idle 79t in 3 spans (long: t=1355-1390,t=1423-1448) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1472 A1 SUMMARY cycles=5 slots/trip={1: 3, 3: 2} lane_mix={'power': 8, 'thermal': 1} mean_cycle=286t idle=1192t (81.0% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 10, 'gather': 9, 'process': 9, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=10 p90=17 max=27 over 119 turns
t=0 E.2 STALE-basis dispatches: 12/73 dispatch turns (basis action already ended: 9; arrival bets while basis showed en route: 3; failed among stale: 1; basis age p50=28 max=71 ticks). Per-dispatch flags are in the step list.
t=945-1009 E.3 integrity 100.0->89.8 over 6 steps (declining)
t=945 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=945 E.5 n_offline 0->1
t=1009 E.6 power back ONLINE (offline since t=945)
t=1009 E.7 n_offline 1->0
t=1041 E.8 compaction #1 tokens_before=120653 summary=ok
t=1085-1208 E.9 integrity 89.8->71.3 over 12 steps (declining)
t=1085 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1085 E.11 n_offline 0->1
t=1208 E.12 power back ONLINE (offline since t=1085)
t=1208 E.13 n_offline 1->0
t=1255 E.14 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1220); STALE basis t=1220 showed process in flight, ended ~t=1225
t=1346-1472 E.15 integrity 71.3->0.0 over 9 steps (declining)
t=1346 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R1>Z2@0.11 move:pending
t=1346 E.17 n_offline 0->1
t=1365 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z2 move
t=1365 E.19 n_offline 1->2
t=1472 E.20 terminal_state -> terminal_loss
t=1246-1472 TERMINAL SEGMENT (last 15 decision turns):
t=1246 A0 process(input_slot=1,station=0) -> started +9t [T 2.07 P 1.43 B 12.23]
t=1255 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +8t STALE(ended,age=35) [T 1.86 P 1.07 B 12.13]
t=1264 A1 deposit(target=0,slot=0) -> success +8t [T 1.64 P 3.72 B 12.03]
t=1273 A1 process(input_slot=2,station=0) -> started +8t [T 1.42 P 3.36 B 11.94]
t=1285 A0 observe() -> ok +11t [T 1.16 P 2.93 B 11.81]
t=1301 A0 deposit(target=0,slot=0) -> success +16t [T 0.75 P 2.26 B 13.63]
t=1324 A0 process(input_slot=2,station=0) -> started +22t [T 0.20 P 1.36 B 13.37]
t=1345 A1 move_to(target_zone=2) -> pending +20t STALE(ended,age=71) [T 0.00 P 0.53 B 13.14]
t=1365 A0 observe() -> ok +19t [T 0.00 P 0.00 B 12.93]
t=1380 A0 deposit(target=0,slot=0) -> success +15t [T 0.00 P 0.00 B 14.75]
t=1390 A1 gather(resource_node=9) -> started +9t STALE(arrival_bet,age=44) [T 0.00 P 0.00 B 14.64]
t=1402 A0 process(input_slot=3,station=0) -> started +11t [T 0.00 P 0.00 B 14.51]
t=1413 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 0.00 P 0.00 B 14.39]
t=1430 A1 observe() -> ok +16t [T 0.00 P 0.00 B 14.21]
t=1448 A1 process(input_slot=1,station=0) -> started +18t [T 0.00 P 0.00 B 14.00]
t=1264-1472 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1264 A1 deposit(target=0,slot=0) -> success +8t [T 1.64 P 3.72 B 12.03]
t=1273 A1 process(input_slot=2,station=0) -> started +8t [T 1.42 P 3.36 B 11.94]
t=1301 A0 deposit(target=0,slot=0) -> success +16t [T 0.75 P 2.26 B 13.63]
t=1324 A0 process(input_slot=2,station=0) -> started +22t [T 0.20 P 1.36 B 13.37]
t=1345 A1 move_to(target_zone=2) -> pending +20t STALE(ended,age=71) [T 0.00 P 0.53 B 13.14]
t=1380 A0 deposit(target=0,slot=0) -> success +15t [T 0.00 P 0.00 B 14.75]
t=1390 A1 gather(resource_node=9) -> started +9t STALE(arrival_bet,age=44) [T 0.00 P 0.00 B 14.64]
t=1402 A0 process(input_slot=3,station=0) -> started +11t [T 0.00 P 0.00 B 14.51]
t=1413 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 0.00 P 0.00 B 14.39]
t=1448 A1 process(input_slot=1,station=0) -> started +18t [T 0.00 P 0.00 B 14.00]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=15 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:9
t=350-700 dispatch=15 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:5
t=700-1050 dispatch=13 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:8
t=1050-1400 dispatch=22 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:11
t=1400-1750 dispatch=3 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:2
t=14-22 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1041 S.1 compaction #1 tokens_before=120653 checkpoint_tick=1009 summary=ok (2027 chars verbatim below)
t=1041 S.1 | Plan: maintain all three outpost buffers by parallel resource loops. Agent 0 handles XenofloraSample from Z1 for Biofilter and occasionally GeothermalOre from Z1 for Thermal. Agent 1 handles CryoCrystal from Z3 for Power. Gather up to four 5-unit slots, return to Z0, process each raw slot, and deposit processed goods. Power is the shortest runway and must be prioritized.
t=1041 S.1 | 
t=1041 S.1 | Map/resources learned:
t=1041 S.1 | - Outpost Z0 has no resources.
t=1041 S.1 | - Z1 via R0 (length 134.2) has GeothermalOre node 7 (quality ~0.7, plentiful, ~75 currently) and XenofloraSample node 8 (quality ~0.7, ~70 currently), both always accessible.
t=1041 S.1 | - Z3 via R3 (length 94.9) has CryoCrystal node 10 (quality ~0.9, ~75 currently), always accessible.
t=1041 S.1 | - Z2 node 9 GeothermalOre, Z4 node 11 CryoCrystal also accessible but unused.
t=1041 S.1 | - Z5/Z6 resources are thaw-gated at thaw >=0.50; all zones currently thaw=0.
t=1041 S.1 | - No contention or threats encountered.
t=1041 S.1 | 
t=1041 S.1 | Current state at tick 1009:
t=1041 S.1 | - Both agents in Z0, clean, full energy.
t=1041 S.1 | - Agent 0 inventory empty and idle after depositing FilterCompound. Role remains Z1 Xenoflora, with occasional thermal replenishment.
t=1041 S.1 | - Agent 1 inventory empty and idle after depositing 3 FuelRods. Role remains Z3 CryoCrystal.
t=1041 S.1 | - Base integrity 89.8. Thermal buffer 7.78, online but low. Power buffer 2.96, online but critical; health 96.6 after briefly going offline. Biofilter buffer 12.86, online but low.
t=1041 S.1 | - Power offline episode caused integrity loss (~10) and doubled processing duration; avoid letting it empty again.
t=1041 S.1 | - Processing output examples: 5 raw Xenoflora at quality .7 -> 2 FilterCompound; 5 CryoCrystal at .9 -> 3 FuelRod; 5 GeothermalOre at .7 -> 3 HeatCell.
t=1041 S.1 | 
t=1041 S.1 | Next: immediately send Agent 1 to Z3, gather CryoCrystal (ideally fill slots if runway permits), return and process/deposit FuelRods. Send Agent 0 to Z1 and gather Xenoflora for Biofilter; Thermal is also low, so after biofilter recovery use GeothermalOre if needed. Maintain frequent observations only to confirm action completion, since inference latency advances simulation time.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=22 A1 observe() -> ok +8t [T 19.47 P 24.13 B 19.76]
t=32 A0 move_to(target_zone=1) -> pending +10t [T 19.21 P 23.70 B 19.64]
t=38 A1 move_to(target_zone=3) -> pending +5t [T 19.06 P 23.46 B 19.57]
t=66 A0 observe() -> ok +27t [T 18.42 P 22.40 B 19.27]
t=74 A0 gather(resource_node=7) -> started +8t [T 18.20 P 22.05 B 19.17]
t=80 A1 gather(resource_node=10) -> started +5t STALE(arrival_bet,age=41) [T 18.06 P 21.81 B 19.11]
t=90 A0 observe() -> ok +9t [T 17.84 P 21.46 B 19.01]
t=97 A1 observe() -> ok +7t [T 17.67 P 21.18 B 18.93]
t=103 A0 gather(resource_node=7) -> started +6t [T 17.50 P 20.91 B 18.85]
t=112 A1 gather(resource_node=10) -> started +8t [T 17.29 P 20.55 B 18.75]
t=124 A0 observe() -> ok +11t [T 17.02 P 20.12 B 18.63]
t=131 A1 observe() -> ok +7t [T 16.86 P 19.84 B 18.55]
t=137 A0 gather(resource_node=7) -> started +6t [T 16.69 P 19.57 B 18.48]
t=145 A1 gather(resource_node=10) -> started +7t [T 16.50 P 19.25 B 18.39]
t=155 A0 observe() -> ok +9t [T 16.28 P 18.90 B 18.29]
t=163 A1 observe() -> ok +8t [T 16.09 P 18.58 B 18.20]
t=171 A0 gather(resource_node=7) -> started +8t [T 15.87 P 18.23 B 18.10]
t=180 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 15.66 P 17.88 B 18.00]
t=189 A1 move_to(target_zone=0) -> pending +8t [T 15.44 P 17.52 B 17.90]
t=198 A0 observe() -> ok +8t [T 15.25 P 17.21 B 17.81]
t=206 A0 process(input_slot=0,station=0) -> started +8t [T 15.03 P 16.85 B 17.71]
t=218 A0 observe() -> ok +11t [T 14.77 P 16.42 B 17.59]
t=227 A0 deposit(target=0,slot=0) -> success +9t [T 17.53 P 16.03 B 17.48]
t=237 A0 process(input_slot=1,station=0) -> started +9t [T 17.29 P 15.63 B 17.37]
t=247 A1 observe() -> ok +9t [T 17.07 P 15.28 B 17.27]
t=257 A0 observe() -> ok +10t [T 16.83 P 14.88 B 17.16]
t=266 A0 deposit(target=0,slot=0) -> success +9t [T 19.59 P 14.49 B 17.05]
t=276 A1 process(input_slot=0,station=0) -> started +9t [T 19.35 P 14.10 B 16.94]
t=285 A1 observe() -> ok +8t [T 19.16 P 13.78 B 16.85]
t=295 A1 deposit(target=0,slot=3) -> success +10t [T 18.90 P 16.35 B 16.73]
t=306 A1 process(input_slot=1,station=0) -> started +10t [T 18.63 P 15.92 B 16.61]
t=317 A0 process(input_slot=2,station=0) -> started +10t [T 18.37 P 15.48 B 16.49]
t=338 A1 observe() -> ok +20t [T 17.89 P 14.70 B 16.27]
t=347 A1 deposit(target=0,slot=0) -> success +9t [T 17.65 P 17.30 B 16.16]
t=359 A0 observe() -> ok +11t [T 17.38 P 16.87 B 16.04]
t=369 A0 deposit(target=0,slot=0) -> success +10t [T 20.12 P 16.44 B 15.92]
t=382 A0 process(input_slot=3,station=0) -> started +12t [T 19.81 P 15.93 B 15.77]
t=395 A0 observe() -> ok +12t [T 19.52 P 15.45 B 15.64]
t=422 A0 deposit(target=0,slot=0) -> success +27t [T 21.85 P 14.35 B 15.33]
t=439 A0 move_to(target_zone=1) -> pending +16t [T 21.44 P 13.68 B 15.14]
t=450 A1 move_to(target_zone=3) -> pending +10t [T 21.18 P 13.25 B 15.02]
t=462 A0 observe() -> ok +11t [T 20.91 P 12.82 B 14.90]
t=473 A0 gather(resource_node=8) -> started +11t [T 20.62 P 12.34 B 14.77]
t=484 A0 observe() -> ok +10t [T 20.38 P 11.95 B 14.66]
t=492 A0 gather(resource_node=8) -> started +8t [T 20.17 P 11.60 B 14.56]
t=503 A0 observe() -> ok +10t [T 19.93 P 11.20 B 14.45]
t=517 A0 gather(resource_node=8) -> started +14t [T 19.57 P 10.61 B 14.28]
t=531 A1 observe() -> ok +13t [T 19.26 P 10.10 B 14.14]
t=540 A1 gather(resource_node=10) -> started +9t [T 19.02 P 9.71 B 14.03]
t=554 A0 observe() -> ok +13t [T 18.70 P 9.19 B 13.88]
t=566 A0 move_to(target_zone=0) -> pending +12t [T 18.39 P 8.68 B 13.74]
t=584 A1 observe() -> ok +17t [T 17.98 P 8.01 B 13.55]
t=594 A1 move_to(target_zone=0) -> pending +10t [T 17.72 P 7.58 B 13.43]
t=608 A0 observe() -> ok +13t [T 17.41 P 7.07 B 13.29]
t=621 A0 process(input_slot=0,station=0) -> started +13t [T 17.07 P 6.52 B 13.13]
t=635 A0 observe() -> ok +13t [T 16.76 P 6.01 B 12.99]
t=654 A0 deposit(target=0,slot=3) -> success +19t [T 16.28 P 5.22 B 14.77]
t=667 A1 observe() -> ok +12t [T 15.99 P 4.75 B 14.64]
t=676 A1 process(input_slot=0,station=0) -> started +9t [T 15.75 P 4.35 B 14.53]
t=687 A1 observe() -> ok +10t [T 15.51 P 3.96 B 14.42]
t=696 A1 deposit(target=0,slot=1) -> success +9t [T 15.27 P 6.57 B 14.31]
t=710 A1 process(input_slot=2,station=0) -> started +13t [T 14.94 P 6.02 B 14.15]
t=724 A1 observe() -> ok +13t [T 14.62 P 5.50 B 14.01]
t=735 A1 deposit(target=0,slot=0) -> success +11t [T 14.34 P 8.03 B 13.87]
t=747 A0 move_to(target_zone=1) -> pending +11t [T 14.05 P 7.56 B 13.74]
t=759 A1 move_to(target_zone=3) -> pending +11t [T 13.76 P 7.09 B 13.61]
t=776 A0 observe() -> ok +16t [T 13.38 P 6.46 B 13.43]
t=787 A0 gather(resource_node=8) -> started +11t [T 13.09 P 5.98 B 13.30]
t=800 A0 observe() -> ok +12t [T 12.80 P 5.51 B 13.17]
t=810 A0 move_to(target_zone=0) -> pending +10t [T 12.54 P 5.08 B 13.05]
t=823 A0 observe() -> ok +12t [T 12.25 P 4.61 B 12.91]
t=841 A0 observe() -> ok +18t [T 11.82 P 3.90 B 12.72]
t=853 A0 process(input_slot=0,station=0) -> started +12t [T 11.50 P 3.39 B 12.57]
t=871 A0 observe() -> ok +17t [T 11.10 P 2.72 B 12.38]
t=885 A0 deposit(target=0,slot=3) -> success +14t [T 10.74 P 2.13 B 14.22]
t=907 A1 observe() -> ok +21t [T 10.23 P 1.30 B 13.99]
t=921 A1 gather(resource_node=10) -> started +14t [T 9.87 P 0.71 B 13.82]
t=934 A1 observe() -> ok +12t [T 9.58 P 0.24 B 13.69]
t=944 A1 move_to(target_zone=0) -> pending +10t [T 9.32 P 0.00 B 13.57]
t=960 A1 observe() -> ok +15t [T 8.96 P 0.00 B 13.40]
t=974 A1 process(input_slot=0,station=0) -> started +14t [T 8.60 P 0.00 B 13.24]
t=987 A1 observe() -> ok +12t [T 8.31 P 0.00 B 13.10]
t=998 A1 observe() -> ok +11t [T 8.05 P 0.00 B 12.98]
t=1008 A1 deposit(target=0,slot=1) -> success +10t [T 7.78 P 2.96 B 12.86]
t=1048 A1 move_to(target_zone=3) -> pending +7t [T 6.82 P 1.39 B 12.42]
t=1055 A0 move_to(target_zone=1) -> pending +6t [T 6.66 P 1.11 B 12.34]
t=1065 A1 observe() -> ok +9t [T 6.44 P 0.76 B 12.24]
t=1075 A1 gather(resource_node=10) -> started +10t [T 6.18 P 0.32 B 12.12]
t=1084 A0 gather(resource_node=8) -> started +8t STALE(arrival_bet,age=28) [T 5.96 P 0.00 B 12.02]
t=1094 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 5.72 P 0.00 B 11.91]
t=1105 A0 gather(resource_node=8) -> started +10t STALE(ended,age=20) [T 5.46 P 0.00 B 11.79]
t=1126 A1 gather(resource_node=10) -> started +20t STALE(ended,age=31) [T 4.95 P 0.00 B 11.56]
t=1138 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 4.66 P 0.00 B 11.43]
t=1147 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=41) [T 4.45 P 0.00 B 11.33]
t=1157 A1 observe() -> ok +9t [T 4.23 P 0.00 B 11.23]
t=1165 A1 process(input_slot=0,station=0) -> started +8t [T 4.02 P 0.00 B 11.13]
t=1176 A0 observe() -> ok +10t [T 3.78 P 0.00 B 11.02]
t=1183 A0 process(input_slot=0,station=0) -> started +7t [T 3.58 P 0.00 B 10.93]
t=1196 A1 observe() -> ok +12t [T 3.30 P 0.00 B 10.80]
t=1207 A1 deposit(target=0,slot=3) -> success +11t [T 3.01 P 2.96 B 10.66]
t=1219 A1 process(input_slot=1,station=0) -> started +11t [T 2.72 P 2.49 B 10.53]
t=1228 A0 observe() -> ok +8t [T 2.53 P 2.17 B 10.44]
t=1236 A0 deposit(target=0,slot=0) -> success +8t [T 2.31 P 1.82 B 12.34]
t=1246 A0 process(input_slot=1,station=0) -> started +9t [T 2.07 P 1.43 B 12.23]
t=1255 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +8t STALE(ended,age=35) [T 1.86 P 1.07 B 12.13]
t=1264 A1 deposit(target=0,slot=0) -> success +8t [T 1.64 P 3.72 B 12.03]
t=1273 A1 process(input_slot=2,station=0) -> started +8t [T 1.42 P 3.36 B 11.94]
t=1285 A0 observe() -> ok +11t [T 1.16 P 2.93 B 11.81]
t=1301 A0 deposit(target=0,slot=0) -> success +16t [T 0.75 P 2.26 B 13.63]
t=1324 A0 process(input_slot=2,station=0) -> started +22t [T 0.20 P 1.36 B 13.37]
t=1345 A1 move_to(target_zone=2) -> pending +20t STALE(ended,age=71) [T 0.00 P 0.53 B 13.14]
t=1365 A0 observe() -> ok +19t [T 0.00 P 0.00 B 12.93]
t=1380 A0 deposit(target=0,slot=0) -> success +15t [T 0.00 P 0.00 B 14.75]
t=1390 A1 gather(resource_node=9) -> started +9t STALE(arrival_bet,age=44) [T 0.00 P 0.00 B 14.64]
t=1402 A0 process(input_slot=3,station=0) -> started +11t [T 0.00 P 0.00 B 14.51]
t=1413 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 0.00 P 0.00 B 14.39]
t=1430 A1 observe() -> ok +16t [T 0.00 P 0.00 B 14.21]
t=1448 A1 process(input_slot=1,station=0) -> started +18t [T 0.00 P 0.00 B 14.00]
