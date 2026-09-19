## H. HEADER
t=0-1421 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s204_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=204
t=0-1421 outcome=loss survival=1421/3500 realized_gap=23.66 cv=0.43 turns: decision=99 dispatch=58 dispatch_all=58 observe=40 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1421 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.168 censored=False infra_excluded=False
t=0-1421 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1421 digest_version=1.1 est_tokens=4709 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=348 10% T=14.6/30 P=14.3/30 B=16.2/30 I=100.0
t=687 20% T=6.5/30 P=4.0/30 B=14.4/30 I=100.0
t=1037 30% T=4.1/30 P=2.4/30 B=10.6/30 I=76.1
t=1389 40% T=0.0/30(OFF) P=0.0/30(OFF) B=6.7/30 I=18.6
t=652 thermal first < 25% of max (7.35/30)
t=1088 thermal first < 10% of max (2.89/30)
t=598 power first < 25% of max (7.46/30)
t=721 power first < 10% of max (2.62/30)
t=1318 biofilter first < 25% of max (7.45/30)
t=1211-1246 thermal OFFLINE 35t | at onset: A0 Z0 process:success, A1 Z0 process
t=1378-1421 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=872-1023 power OFFLINE 151t | at onset: A0 Z0 process:started, A1 Z3 gather
t=1103-1268 power OFFLINE 165t | at onset: A0 Z1 gather, A1 Z3 gather:started
t=1349-1421 power OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z3 gather
t=872 integrity first < 100 (98.65)
t=1421 integrity floor 0.00
t=1421 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=34-274 A0.C1 Z0>Z1 25t | gather x1 node7 ore 5u | >Z0 27t | process x1 | deposit x1 thermal [T 14.5->17.2] | idle 198t in 5 spans (long: t=49-75,t=79-133,t=149-184,t=190-242,t=243-274) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=275-525 A0.C2 Z0>Z1 24t | gather x1 node8 xeno 5u | >Z0 24t | process x1 | deposit x1 biofilter [B 15.0->16.9] | idle 208t in 5 spans (long: t=313-361,t=377-407,t=413-459,t=460-525) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=526-778 A0.C3 Z0>Z1 15t | gather x1 node7 ore 5u | >Z0 23t | process x1 | deposit x1 thermal [T 5.7->8.5] | idle 210t in 5 spans (long: t=541-568,t=572-628,t=644-679,t=685-730,t=731-778) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=779-1036 A0.C4 Z0>Z1 15t | gather x1 node7 ore | >Z0 23t | process x1 | deposit x1 thermal [T 3.6->6.2] | idle 210t in 5 spans (long: t=794-820,t=845-871,t=882-950,t=951-1036) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1037-1281 A0.C5 Z0>Z1 14t | gather x1 node7 ore 5u | >Z0 25t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 197t in 5 spans (long: t=1052-1077,t=1081-1135,t=1151-1176,t=1187-1245,t=1246-1281) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1282-1421 A0.C6 Z0>Z1 25t | gather x1 node7 ore 5u | >Z0 21t | process x1 | idle 71t in 3 spans (long: t=1321-1356) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1421 A0 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'thermal': 5, 'biofilter': 1} mean_cycle=230t idle=1094t (77.0% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 12, 'gather': 6, 'process': 6, 'deposit': 5}
t=45-287 A1.C1 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 24t | process x1 | deposit x1 power [P 15.1->17.6] | idle 208t in 5 spans (long: t=56-97,t=101-160,t=172-209,t=215-263) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=288-540 A1.C2 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 8.9->10.9] | idle 218t in 5 spans (long: t=299-332,t=336-385,t=397-441,t=447-509,t=510-540) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=541-793 A1.C3 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 16t | process x1 | deposit x1 power [P 1.6->3.9] | idle 218t in 5 spans (long: t=552-597,t=601-651,t=663-702,t=708-764,t=765-793) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=794-1050 A1.C4 Z0>Z3 12t | gather x1 node10 cryo | >Z0 41t | process x1 | deposit x1 power [P 0.0->3.0] | idle 217t in 5 spans (long: t=805-852,t=856-892,t=904-974,t=985-1022,t=1023-1050) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1051-1306 A1.C5 Z0>Z3 12t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 215t in 6 spans (long: t=1062-1102,t=1106-1147,t=1159-1200,t=1211-1256,t=1268-1306) | turns: 5 dispatch, 2 observe, 0 clock, 1 fail
t=1307-1421 A1.C6 Z0>Z3 11t | gather x1 node10 cryo | >Z0 10t | process x1 | idle 71t in 3 spans (long: t=1339-1367,t=1379-1405) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1421 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 6} mean_cycle=228t idle=1147t (80.7% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 12, 'gather': 6, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=20 max=41 over 99 turns
t=0 E.2 STALE-basis dispatches: 8/59 dispatch turns (basis action already ended: 5; arrival bets while basis showed en route: 3; failed among stale: 1; basis age p50=35 max=55 ticks). Per-dispatch flags are in the step list.
t=872-1023 E.3 integrity 100.0->76.1 over 8 steps (declining)
t=872 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=872 E.5 n_offline 0->1
t=1023 E.6 power back ONLINE (offline since t=872)
t=1023 E.7 n_offline 1->0
t=1103-1268 E.8 integrity 76.1->34.1 over 13 steps (declining)
t=1103 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1103 E.10 n_offline 0->1
t=1211 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=1211 E.12 n_offline 1->2
t=1232 E.13 compaction #1 tokens_before=121016 summary=ok
t=1246 E.14 thermal back ONLINE (offline since t=1211)
t=1246 E.15 n_offline 2->1
t=1256 E.16 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1201); STALE basis t=1201 showed process in flight, ended ~t=1211
t=1268 E.17 power back ONLINE (offline since t=1103)
t=1268 E.18 n_offline 1->0
t=1349-1421 E.19 integrity 34.1->0.0 over 7 steps (declining)
t=1349 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 gather
t=1349 E.21 n_offline 0->1
t=1378 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1378 E.23 n_offline 1->2
t=1421 E.24 terminal_state -> terminal_loss
t=1200-1421 TERMINAL SEGMENT (last 15 decision turns):
t=1200 A1 process(input_slot=0,station=0) -> started +11t [T 0.18 P 0.00 B 8.74]
t=1211 A0 observe() -> ok +10t [T 0.00 P 0.00 B 8.63]
t=1245 A0 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.00 B 8.24]
t=1256 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=55) [T 2.71 P 0.00 B 8.12]
t=1267 A1 deposit(target=0,slot=1) -> success +10t [T 2.45 P 2.96 B 8.00]
t=1281 A0 move_to(target_zone=1) -> pending +13t [T 2.11 P 2.41 B 7.85]
t=1306 A1 move_to(target_zone=3) -> pending +24t [T 1.51 P 1.43 B 7.57]
t=1317 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=35) [T 1.25 P 0.99 B 7.45]
t=1335 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=28) [T 0.82 P 0.28 B 7.25]
t=1349 A0 observe() -> ok +13t [T 0.50 P 0.00 B 7.11]
t=1356 A0 move_to(target_zone=0) -> pending +7t [T 0.31 P 0.00 B 7.02]
t=1367 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=31) [T 0.05 P 0.00 B 6.90]
t=1378 A0 observe() -> ok +10t [T 0.00 P 0.00 B 6.79]
t=1388 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 6.67]
t=1405 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=37) [T 0.00 P 0.00 B 6.48]
t=1256-1421 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1256 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=55) [T 2.71 P 0.00 B 8.12]
t=1267 A1 deposit(target=0,slot=1) -> success +10t [T 2.45 P 2.96 B 8.00]
t=1281 A0 move_to(target_zone=1) -> pending +13t [T 2.11 P 2.41 B 7.85]
t=1306 A1 move_to(target_zone=3) -> pending +24t [T 1.51 P 1.43 B 7.57]
t=1317 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=35) [T 1.25 P 0.99 B 7.45]
t=1335 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=28) [T 0.82 P 0.28 B 7.25]
t=1356 A0 move_to(target_zone=0) -> pending +7t [T 0.31 P 0.00 B 7.02]
t=1367 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=31) [T 0.05 P 0.00 B 6.90]
t=1388 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 6.67]
t=1405 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=37) [T 0.00 P 0.00 B 6.48]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=350-700 dispatch=13 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=700-1050 dispatch=14 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=1050-1400 dispatch=17 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:8
t=1400-1750 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=14-23 longest consecutive observe run: 2 turns, 9 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1232 S.1 compaction #1 tokens_before=121016 checkpoint_tick=1211 summary=ok (2153 chars verbatim below)
t=1232 S.1 | Plan: Maintain all three outpost buffers by assigning agents to parallel resource lanes, returning with one full/partial inventory, processing at station 0, and depositing immediately. Prioritize the shortest runway, especially Power and Thermal. Current integrity is 57.85, so recovery is urgent.
t=1232 S.1 | 
t=1232 S.1 | Agent 0 role: GeothermalOre/HeatCell runner from Z1 (node 7, quality ~0.7). Currently in Z0 with 3 HeatCell in inventory, ready to deposit. Last state: Z0, energy 100, no active task. Thermal is offline (buffer 0), Power is offline (buffer 0), Biofilter online (buffer 8.63). Deposit the HeatCell immediately.
t=1232 S.1 | 
t=1232 S.1 | Agent 1 role: CryoCrystal/FuelRod runner from Z3 (node 10, quality ~0.9). Currently in Z0 processing 5 CryoCrystal into 3 FuelRod; process duration is 10 ticks because Power is offline. Wait/observe until complete, then deposit FuelRod immediately. Agent 1’s previous gather succeeded and inventory contained 5 crystal before processing.
t=1232 S.1 | 
t=1232 S.1 | Map/resource knowledge:
t=1232 S.1 | - Z0 is outpost; no resources.
t=1232 S.1 | - Z1 route R0 length 134.2, accessible GeothermalOre node 7 and XenofloraSample node 8, both quality ~0.7, plentiful and rapidly regenerating.
t=1232 S.1 | - Z3 route R3 length 94.9, accessible CryoCrystal node 10, quality ~0.9, plentiful.
t=1232 S.1 | - Z2 has lower-quality GeothermalOre (~0.5); Z4 has CryoCrystal (~0.8); Z5/Z6 resources are thaw-gated at thaw ≥0.5 and currently inaccessible. All zones remain thaw 0.0.
t=1232 S.1 | - One gather fills up to 5 units and takes 3 ticks. Processing yields: ore→3 HeatCell, crystal→3 FuelRod, xenoflora→2 FilterCompound for 5 units at observed qualities.
t=1232 S.1 | 
t=1232 S.1 | Problems: Long travel makes buffers deplete; Power and Thermal both reached zero, causing integrity cascade (two offline drains 0.6/tick plus effects). Power offline doubles processing duration. Thermal offline throttles energy regen, but agents currently have ample energy. Integrity has fallen from 100 to ~57.8; recover subsystems rapidly.
t=1232 S.1 | 
t=1232 S.1 | Next actions: deposit Agent 0’s HeatCell now; after Agent 1’s process completes, deposit FuelRod. Then send agents back out, alternating ore/crystal and possibly xenoflora, using short urgent loops. Avoid unnecessary observes due latency.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=23 A1 observe() -> ok +9t [T 19.45 P 24.09 B 19.75]
t=33 A0 move_to(target_zone=1) -> pending +10t [T 19.18 P 23.66 B 19.62]
t=44 A1 move_to(target_zone=3) -> pending +10t [T 18.92 P 23.23 B 19.50]
t=59 A0 observe() -> ok +14t [T 18.58 P 22.68 B 19.35]
t=75 A0 gather(resource_node=7) -> started +16t [T 18.18 P 22.01 B 19.16]
t=88 A1 observe() -> ok +12t [T 17.89 P 21.54 B 19.03]
t=97 A1 gather(resource_node=10) -> started +9t [T 17.65 P 21.14 B 18.92]
t=123 A0 observe() -> ok +25t [T 17.05 P 20.16 B 18.64]
t=133 A0 move_to(target_zone=0) -> pending +10t [T 16.78 P 19.73 B 18.52]
t=146 A1 observe() -> ok +12t [T 16.50 P 19.25 B 18.39]
t=160 A1 move_to(target_zone=0) -> pending +14t [T 16.14 P 18.66 B 18.22]
t=169 A0 observe() -> ok +8t [T 15.94 P 18.35 B 18.13]
t=184 A0 process(input_slot=0,station=0) -> started +15t [T 15.56 P 17.72 B 17.96]
t=194 A1 observe() -> ok +9t [T 15.34 P 17.36 B 17.86]
t=209 A1 process(input_slot=0,station=0) -> started +15t [T 14.96 P 16.73 B 17.68]
t=229 A0 observe() -> ok +19t [T 14.50 P 15.99 B 17.47]
t=242 A0 deposit(target=0,slot=1) -> success +13t [T 17.17 P 15.44 B 17.32]
t=252 A1 observe() -> ok +9t [T 16.95 P 15.08 B 17.22]
t=263 A1 deposit(target=0,slot=1) -> success +11t [T 16.66 P 17.61 B 17.09]
t=274 A0 move_to(target_zone=1) -> pending +10t [T 16.40 P 17.18 B 16.96]
t=287 A1 move_to(target_zone=3) -> pending +12t [T 16.09 P 16.66 B 16.82]
t=299 A0 observe() -> ok +11t [T 15.82 P 16.23 B 16.70]
t=309 A0 gather(resource_node=8) -> started +10t [T 15.56 P 15.80 B 16.58]
t=321 A1 observe() -> ok +11t [T 15.30 P 15.37 B 16.46]
t=332 A1 gather(resource_node=10) -> started +11t [T 15.01 P 14.89 B 16.32]
t=348 A0 observe() -> ok +15t [T 14.65 P 14.30 B 16.16]
t=361 A0 move_to(target_zone=0) -> pending +13t [T 14.31 P 13.75 B 16.00]
t=373 A1 observe() -> ok +11t [T 14.05 P 13.32 B 15.88]
t=385 A1 move_to(target_zone=0) -> pending +12t [T 13.74 P 12.81 B 15.74]
t=397 A0 observe() -> ok +11t [T 13.47 P 12.37 B 15.62]
t=407 A0 process(input_slot=0,station=0) -> started +10t [T 13.21 P 11.94 B 15.50]
t=422 A1 observe() -> ok +14t [T 12.87 P 11.39 B 15.34]
t=441 A1 process(input_slot=0,station=0) -> started +19t [T 12.39 P 10.60 B 15.12]
t=449 A0 observe() -> ok +7t [T 12.22 P 10.33 B 15.04]
t=459 A0 deposit(target=0,slot=1) -> success +10t [T 11.96 P 9.89 B 16.92]
t=486 A1 observe() -> ok +26t [T 11.34 P 8.87 B 16.63]
t=509 A1 deposit(target=0,slot=1) -> success +23t [T 10.76 P 10.93 B 16.37]
t=525 A0 move_to(target_zone=1) -> pending +15t [T 10.38 P 10.30 B 16.19]
t=540 A1 move_to(target_zone=3) -> pending +14t [T 10.02 P 9.71 B 16.03]
t=555 A0 observe() -> ok +14t [T 9.68 P 9.16 B 15.87]
t=568 A0 gather(resource_node=7) -> started +13t [T 9.34 P 8.60 B 15.72]
t=589 A1 observe() -> ok +20t [T 8.86 P 7.82 B 15.50]
t=597 A1 gather(resource_node=10) -> started +8t [T 8.65 P 7.46 B 15.40]
t=613 A0 observe() -> ok +15t [T 8.29 P 6.87 B 15.23]
t=628 A0 move_to(target_zone=0) -> pending +15t [T 7.90 P 6.24 B 15.06]
t=641 A1 observe() -> ok +12t [T 7.62 P 5.77 B 14.92]
t=651 A1 move_to(target_zone=0) -> pending +10t [T 7.35 P 5.34 B 14.80]
t=668 A0 observe() -> ok +16t [T 6.97 P 4.71 B 14.63]
t=679 A0 process(input_slot=0,station=0) -> started +11t [T 6.68 P 4.24 B 14.49]
t=687 A1 observe() -> ok +7t [T 6.51 P 3.96 B 14.42]
t=702 A1 process(input_slot=0,station=0) -> started +15t [T 6.13 P 3.33 B 14.24]
t=721 A0 observe() -> ok +18t [T 5.70 P 2.62 B 14.04]
t=730 A0 deposit(target=0,slot=1) -> success +9t [T 8.46 P 2.23 B 13.93]
t=746 A1 observe() -> ok +15t [T 8.10 P 1.64 B 13.76]
t=764 A1 deposit(target=0,slot=1) -> success +18t [T 7.64 P 3.89 B 13.55]
t=778 A0 move_to(target_zone=1) -> pending +13t [T 7.30 P 3.34 B 13.40]
t=793 A1 move_to(target_zone=3) -> pending +14t [T 6.94 P 2.75 B 13.23]
t=806 A0 observe() -> ok +12t [T 6.66 P 2.28 B 13.10]
t=820 A0 gather(resource_node=7) -> started +14t [T 6.30 P 1.69 B 12.94]
t=829 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 6.08 P 1.33 B 12.84]
t=841 A1 observe() -> ok +11t [T 5.82 P 0.90 B 12.72]
t=852 A1 gather(resource_node=10) -> started +11t [T 5.53 P 0.43 B 12.58]
t=861 A0 observe() -> ok +8t [T 5.34 P 0.11 B 12.49]
t=871 A0 process(input_slot=0,station=0) -> started +10t [T 5.07 P 0.00 B 12.37]
t=892 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=39) [T 4.57 P 0.00 B 12.14]
t=934 A0 observe() -> ok +41t [T 3.58 P 0.00 B 11.69]
t=950 A0 deposit(target=0,slot=1) -> success +16t [T 6.18 P 0.00 B 11.50]
t=958 A1 observe() -> ok +7t [T 6.01 P 0.00 B 11.42]
t=974 A1 process(input_slot=0,station=0) -> started +16t [T 5.60 P 0.00 B 11.24]
t=999 A1 observe() -> ok +24t [T 5.02 P 0.00 B 10.97]
t=1022 A1 deposit(target=0,slot=1) -> success +23t [T 4.45 P 2.96 B 10.71]
t=1036 A0 move_to(target_zone=1) -> pending +13t [T 4.11 P 2.41 B 10.55]
t=1050 A1 move_to(target_zone=3) -> pending +13t [T 3.78 P 1.86 B 10.40]
t=1063 A0 observe() -> ok +12t [T 3.49 P 1.39 B 10.26]
t=1077 A0 gather(resource_node=7) -> started +14t [T 3.13 P 0.80 B 10.10]
t=1088 A1 observe() -> ok +10t [T 2.89 P 0.40 B 9.99]
t=1102 A1 gather(resource_node=10) -> started +14t [T 2.53 P 0.00 B 9.82]
t=1115 A0 observe() -> ok +12t [T 2.24 P 0.00 B 9.69]
t=1135 A0 move_to(target_zone=0) -> pending +20t [T 1.74 P 0.00 B 9.46]
t=1147 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=44) [T 1.45 P 0.00 B 9.33]
t=1161 A0 observe() -> ok +13t [T 1.14 P 0.00 B 9.18]
t=1176 A0 process(input_slot=0,station=0) -> started +15t [T 0.75 P 0.00 B 9.01]
t=1189 A1 observe() -> ok +12t [T 0.46 P 0.00 B 8.87]
t=1200 A1 process(input_slot=0,station=0) -> started +11t [T 0.18 P 0.00 B 8.74]
t=1211 A0 observe() -> ok +10t [T 0.00 P 0.00 B 8.63]
t=1245 A0 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.00 B 8.24]
t=1256 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=55) [T 2.71 P 0.00 B 8.12]
t=1267 A1 deposit(target=0,slot=1) -> success +10t [T 2.45 P 2.96 B 8.00]
t=1281 A0 move_to(target_zone=1) -> pending +13t [T 2.11 P 2.41 B 7.85]
t=1306 A1 move_to(target_zone=3) -> pending +24t [T 1.51 P 1.43 B 7.57]
t=1317 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=35) [T 1.25 P 0.99 B 7.45]
t=1335 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=28) [T 0.82 P 0.28 B 7.25]
t=1349 A0 observe() -> ok +13t [T 0.50 P 0.00 B 7.11]
t=1356 A0 move_to(target_zone=0) -> pending +7t [T 0.31 P 0.00 B 7.02]
t=1367 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=31) [T 0.05 P 0.00 B 6.90]
t=1378 A0 observe() -> ok +10t [T 0.00 P 0.00 B 6.79]
t=1388 A0 process(input_slot=0,station=0) -> started +10t [T 0.00 P 0.00 B 6.67]
t=1405 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=37) [T 0.00 P 0.00 B 6.48]
