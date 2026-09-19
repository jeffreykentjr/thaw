## H. HEADER
t=0-1537 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s203_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=203
t=0-1537 outcome=loss survival=1537/3500 realized_gap=20.72 cv=0.54 turns: decision=106 dispatch=71 dispatch_all=71 observe=34 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1537 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=16/16/16/16 cost_usd=0.175 censored=False infra_excluded=False
t=0-1537 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1537 digest_version=1.1 est_tokens=4894 compressed=none warnings=0

## M. BUFFER MILESTONES
t=16 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=349 10% T=20.6/30 P=17.3/30 B=16.1/30 I=100.0
t=690 20% T=12.4/30 P=3.8/30 B=16.4/30 I=100.0
t=1044 30% T=3.9/30 P=0.0/30(OFF) B=16.5/30 I=84.2
t=1395 40% T=3.7/30 P=0.0/30(OFF) B=14.6/30 I=21.2
t=900 thermal first < 25% of max (7.40/30)
t=1103 thermal first < 10% of max (2.53/30)
t=612 power first < 25% of max (6.91/30)
t=716 power first < 10% of max (2.82/30)
t=1215-1300 thermal OFFLINE 85t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=795-871 power OFFLINE 76t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=1032-1083 power OFFLINE 51t | at onset: A0 Z0 process:started, A1 Z0 process
t=1265-1537 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 move:success
t=795 integrity first < 100 (98.80)
t=1537 integrity floor 0.00
t=1537 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=42-359 A0.C1 Z0>Z1 14t | gather x3 node7x3 ore 10u | >Z0 21t | process x3 | deposit x3 thermal [T 14.5->20.6] | idle 253t in 11 spans (long: t=68-113,t=117-150,t=210-240,t=256-287,t=318-348) | turns: 11 dispatch, 5 observe, 0 clock, 0 fail
t=360-933 A0.C2 Z0>Z1 22t | gather x3 node8x3 xeno 10u | >Z0 18t | process x3 (1 stalls) | deposit x2 biofilter [B 13.2->17.7] | idle 509t in 11 spans (long: t=398-437,t=441-471,t=508-566,t=572-626,t=649-689,t=707-747,t=748-933) | turns: 10 dispatch, 5 observe, 0 clock, 1 fail
t=934-1282 A0.C3 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 16t | process x2 | deposit x1 biofilter [B 14.9->16.8] deposit x2 power [P 0.0->3.4] | idle 297t in 9 spans (long: t=1042-1082,t=1108-1146,t=1147-1282) | turns: 9 dispatch, 4 observe, 0 clock, 0 fail
t=1283-1537 A0.C4 Z0>Z3 17t | gather x2 node10x2 cryo 10u | >Z0 19t | process x1 | idle 170t in 4 spans (long: t=1294-1326,t=1330-1374,t=1378-1425,t=1437-1484) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=0-1537 A0 SUMMARY cycles=4 slots/trip={2: 2, 3: 2} lane_mix={'thermal': 3, 'biofilter': 3, 'power': 4} mean_cycle=373t idle=1229t (80.0% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 8, 'gather': 10, 'process': 10, 'deposit': 8}
t=56-370 A1.C1 Z0>Z3 32t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 14.7->18.0] | idle 269t in 8 spans (long: t=91-134,t=138-182,t=223-269,t=270-302,t=331-370) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=371-715 A1.C2 Z0>Z1 24t | gather x2 node8x2 xeno 5u | >Z0 25t | process x1 | deposit x1 biofilter [B 14.7->16.6] | idle 298t in 6 spans (long: t=386-413,t=417-457,t=461-510,t=526-588,t=594-671,t=672-715) | turns: 6 dispatch, 1 observe, 0 clock, 0 fail
t=716-1117 A1.C3 Z0>Z3 12t | gather x2 node10x2 cryo 10u | >Z0 15t | process x3 | deposit x2 power [P 0.0->4.3] | idle 345t in 9 spans (long: t=727-759,t=833-870,t=913-947,t=953-1117) | turns: 9 dispatch, 4 observe, 0 clock, 0 fail
t=1118-1364 A1.C4 Z0>Z1 16t | gather x2 node7x2 ore 5u | >Z0 15t | process x2 | deposit x2 thermal [T 0.0->4.9] deposit x1 biofilter [B 13.1->15.0] | idle 182t in 9 spans (long: t=1133-1158,t=1215-1272) | turns: 9 dispatch, 3 observe, 0 clock, 0 fail
t=1365-1537 A1.C5 Z0>Z1 21t | gather x1 node7 ore 5u | >Z0 22t | process x1 | idle 112t in 3 spans (long: t=1398-1462,t=1478-1512) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1537 A1 SUMMARY cycles=5 slots/trip={1: 1, 2: 4} lane_mix={'power': 4, 'biofilter': 2, 'thermal': 3} mean_cycle=295t idle=1206t (78.5% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 10, 'gather': 9, 'process': 9, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=20 max=30 over 106 turns
t=0 E.2 STALE-basis dispatches: 25/72 dispatch turns (basis action already ended: 16; arrival bets while basis showed en route: 9; failed among stale: 1; basis age p50=34 max=169 ticks). Per-dispatch flags are in the step list.
t=689 E.3 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=644); STALE basis t=644 showed process in flight, ended ~t=649
t=795-871 E.4 integrity 100.0->87.5 over 6 steps (declining)
t=795 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=795 E.6 n_offline 0->1
t=871 E.7 power back ONLINE (offline since t=795)
t=871 E.8 n_offline 1->0
t=1032-1083 E.9 integrity 87.5->78.5 over 4 steps (declining)
t=1032 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=1032 E.11 n_offline 0->1
t=1083 E.12 power back ONLINE (offline since t=1032)
t=1083 E.13 n_offline 1->0
t=1215-1537 E.14 integrity 78.5->0.0 over 25 steps (declining)
t=1215 E.15 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=1215 E.16 n_offline 0->1
t=1265 E.17 compaction #1 tokens_before=120085 summary=ok
t=1265 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=1273 E.19 n_offline 1->2
t=1300 E.20 thermal back ONLINE (offline since t=1215)
t=1300 E.21 n_offline 2->1
t=1539 E.22 terminal_state -> terminal_loss
t=1345-1537 TERMINAL SEGMENT (last 15 decision turns):
t=1345 A1 deposit(target=0,slot=1) -> success +9t [T 4.87 P 0.00 B 13.14]
t=1356 A1 deposit(target=0,slot=0) -> success +10t [T 4.61 P 0.00 B 15.02]
t=1364 A1 move_to(target_zone=1) -> pending +7t [T 4.42 P 0.00 B 14.93]
t=1374 A0 gather(resource_node=10) -> started +9t STALE(ended,age=47) [T 4.18 P 0.00 B 14.82]
t=1386 A1 observe() -> ok +11t [T 3.91 P 0.00 B 14.70]
t=1394 A1 gather(resource_node=7) -> started +8t [T 3.70 P 0.00 B 14.60]
t=1408 A0 observe() -> ok +13t [T 3.38 P 0.00 B 14.46]
t=1425 A0 move_to(target_zone=0) -> pending +17t [T 2.95 P 0.00 B 14.26]
t=1445 A1 observe() -> ok +19t [T 2.50 P 0.00 B 14.05]
t=1462 A1 move_to(target_zone=0) -> pending +17t [T 2.06 P 0.00 B 13.85]
t=1473 A0 observe() -> ok +10t [T 1.82 P 0.00 B 13.74]
t=1484 A0 process(input_slot=0,station=0) -> started +11t [T 1.54 P 0.00 B 13.61]
t=1500 A1 observe() -> ok +15t [T 1.18 P 0.00 B 13.44]
t=1512 A1 process(input_slot=0,station=0) -> started +12t [T 0.86 P 0.00 B 13.30]
t=1527 A0 observe() -> ok +14t [T 0.53 P 0.00 B 13.14]
t=1326-1537 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1326 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 2.33 P 0.00 B 13.35]
t=1345 A1 deposit(target=0,slot=1) -> success +9t [T 4.87 P 0.00 B 13.14]
t=1356 A1 deposit(target=0,slot=0) -> success +10t [T 4.61 P 0.00 B 15.02]
t=1364 A1 move_to(target_zone=1) -> pending +7t [T 4.42 P 0.00 B 14.93]
t=1374 A0 gather(resource_node=10) -> started +9t STALE(ended,age=47) [T 4.18 P 0.00 B 14.82]
t=1394 A1 gather(resource_node=7) -> started +8t [T 3.70 P 0.00 B 14.60]
t=1425 A0 move_to(target_zone=0) -> pending +17t [T 2.95 P 0.00 B 14.26]
t=1462 A1 move_to(target_zone=0) -> pending +17t [T 2.06 P 0.00 B 13.85]
t=1484 A0 process(input_slot=0,station=0) -> started +11t [T 1.54 P 0.00 B 13.61]
t=1512 A1 process(input_slot=0,station=0) -> started +12t [T 0.86 P 0.00 B 13.30]

## C. CONTROLLER TURN USE
t=0-350 dispatch=19 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:8
t=350-700 dispatch=15 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:6
t=700-1050 dispatch=17 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=1050-1400 dispatch=17 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:11
t=1400-1750 dispatch=4 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:2
t=16-34 longest consecutive observe run: 2 turns, 18 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1265 S.1 compaction #1 tokens_before=120085 checkpoint_tick=1215 summary=ok (2613 chars verbatim below)
t=1265 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Prioritize the shortest runway, especially Power, then Thermal, with Biofilter generally safest. Gather in zones, return to Z0, process raw at station 0, and deposit processed goods into outpost target 0.
t=1265 S.1 | 
t=1265 S.1 | Map/resources learned:
t=1265 S.1 | - Outpost Z0.
t=1265 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, quality ~0.7, quantities remain plentiful (~70+).
t=1265 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9, plentiful (~65–80).
t=1265 S.1 | - Z2 has GeothermalOre node 9 (~0.5 quality), Z4 CryoCrystal node 11 (~0.8), but not currently needed.
t=1265 S.1 | - Z5 nodes are thaw-gated; Z6 ore thaw-gated. All zones currently thaw=0.
t=1265 S.1 | - Gathering yields 5 raw units per 3 ticks per inventory slot. Processing yields: ore→3 HeatCells, crystal→3 FuelRods, xenoflora→2 FilterCompounds for 5 units at observed qualities.
t=1265 S.1 | 
t=1265 S.1 | Recent state:
t=1265 S.1 | - Agent 0 currently at Z0, idle, inventory: FilterCompound x2 in slot 0; otherwise empty. Agent 1 currently at Z0, inventory: FilterCompound x2 slot 0, GeothermalOre x5 slot 1, GeothermalOre x5 slot 2; current last action was movement completion.
t=1265 S.1 | - Base at tick ~1215: integrity ~77.5; Thermal buffer=0, offline, health~99.65; Power buffer~0.77, online but critical; Biofilter buffer~14.6, online. One offline subsystem only, so integrity is draining ~0.15/tick plus cold damage. Thermal must be recovered urgently, then Power.
t=1265 S.1 | - Energy is adequate but thermal offline throttles regen.
t=1265 S.1 | 
t=1265 S.1 | Problems encountered:
t=1265 S.1 | - Inference latency advances many ticks; observations caused substantial drain.
t=1265 S.1 | - Long processing doubles to 10 ticks while Power offline.
t=1265 S.1 | - Issuing actions to an agent replaces in-flight actions; used Observe to avoid interruption.
t=1265 S.1 | - A mistaken process call on a processed slot failed harmlessly.
t=1265 S.1 | - Thermal and Power both recently became critical; Power was recovered briefly with FuelRods but drained again.
t=1265 S.1 | 
t=1265 S.1 | Next actions:
t=1265 S.1 | 1. Agent 1 should process its two GeothermalOre slots into HeatCells (Power may go offline, so processing takes 10 ticks), then immediately deposit both HeatCell slots. This is the top priority to restore Thermal.
t=1265 S.1 | 2. Agent 0 should deposit its existing FilterCompound x2 if not already deposited, then process/deposit any remaining filter goods as convenient.
t=1265 S.1 | 3. After Thermal recovery, resume gathering both ore and crystal in parallel; keep Power supplied with CryoCrystal/FuelRod and Thermal supplied with ore/HeatCells. 
t=1265 S.1 | 4. Avoid unnecessary observing; use commands one at a time and inspect only when needed to identify completed long actions.

## X. STEP LIST
t=16 A0 observe() -> ok +15t [T 19.62 P 24.37 B 19.82]
t=34 A1 observe() -> ok +18t [T 19.18 P 23.66 B 19.62]
t=41 A0 move_to(target_zone=1) -> pending +7t [T 18.99 P 23.35 B 19.54]
t=55 A1 move_to(target_zone=3) -> pending +13t [T 18.66 P 22.80 B 19.38]
t=64 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 18.44 P 22.44 B 19.28]
t=87 A1 gather(resource_node=10) -> started +22t STALE(arrival_bet,age=31) [T 17.89 P 21.54 B 19.03]
t=104 A0 observe() -> ok +16t [T 17.50 P 20.91 B 18.85]
t=113 A0 gather(resource_node=7) -> started +9t [T 17.26 P 20.51 B 18.74]
t=123 A1 observe() -> ok +9t [T 17.05 P 20.16 B 18.64]
t=134 A1 gather(resource_node=10) -> started +11t [T 16.76 P 19.69 B 18.51]
t=150 A0 gather(resource_node=7) -> started +15t STALE(ended,age=36) [T 16.38 P 19.06 B 18.33]
t=171 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 15.87 P 18.23 B 18.10]
t=182 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=47) [T 15.61 P 17.80 B 17.98]
t=193 A0 observe() -> ok +10t [T 15.37 P 17.40 B 17.87]
t=204 A0 process(input_slot=0,station=0) -> started +11t [T 15.08 P 16.93 B 17.74]
t=217 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=34) [T 14.77 P 16.42 B 17.59]
t=230 A0 observe() -> ok +12t [T 14.48 P 15.95 B 17.46]
t=240 A0 deposit(target=0,slot=3) -> success +10t [T 17.22 P 15.51 B 17.34]
t=250 A0 process(input_slot=1,station=0) -> started +9t [T 16.98 P 15.12 B 17.23]
t=261 A1 observe() -> ok +10t [T 16.74 P 14.73 B 17.12]
t=269 A1 deposit(target=0,slot=2) -> success +8t [T 16.52 P 17.37 B 17.02]
t=281 A0 observe() -> ok +11t [T 16.26 P 16.94 B 16.90]
t=287 A0 deposit(target=0,slot=0) -> success +6t [T 19.09 P 16.66 B 16.82]
t=296 A1 observe() -> ok +8t [T 18.90 P 16.35 B 16.73]
t=302 A1 process(input_slot=1,station=0) -> started +6t [T 18.73 P 16.07 B 16.65]
t=312 A0 process(input_slot=2,station=0) -> started +9t [T 18.49 P 15.68 B 16.54]
t=323 A1 observe() -> ok +10t [T 18.25 P 15.29 B 16.43]
t=330 A1 deposit(target=0,slot=0) -> success +7t [T 18.06 P 17.97 B 16.35]
t=340 A0 observe() -> ok +9t [T 17.84 P 17.62 B 16.25]
t=348 A0 deposit(target=0,slot=0) -> success +8t [T 20.62 P 17.26 B 16.15]
t=359 A0 move_to(target_zone=1) -> pending +10t [T 20.36 P 16.83 B 16.03]
t=370 A1 move_to(target_zone=1) -> pending +10t [T 20.10 P 16.40 B 15.90]
t=382 A0 observe() -> ok +11t [T 19.83 P 15.96 B 15.78]
t=394 A0 gather(resource_node=8) -> started +12t [T 19.52 P 15.45 B 15.64]
t=413 A1 gather(resource_node=8) -> started +18t STALE(arrival_bet,age=42) [T 19.06 P 14.70 B 15.43]
t=426 A0 observe() -> ok +12t [T 18.78 P 14.23 B 15.30]
t=437 A0 gather(resource_node=8) -> started +11t [T 18.49 P 13.76 B 15.16]
t=457 A1 gather(resource_node=8) -> started +19t STALE(ended,age=43) [T 18.01 P 12.97 B 14.94]
t=471 A0 gather(resource_node=8) -> started +13t STALE(ended,age=33) [T 17.67 P 12.42 B 14.79]
t=492 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 17.17 P 11.60 B 14.56]
t=510 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=52) [T 16.74 P 10.89 B 14.36]
t=536 A0 observe() -> ok +25t [T 16.14 P 9.90 B 14.08]
t=566 A0 process(input_slot=0,station=0) -> started +30t [T 15.39 P 8.68 B 13.74]
t=588 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=77) [T 14.86 P 7.82 B 13.50]
t=612 A0 observe() -> ok +23t [T 14.31 P 6.91 B 13.24]
t=626 A0 deposit(target=0,slot=3) -> success +14t [T 13.95 P 6.32 B 15.08]
t=643 A0 process(input_slot=1,station=0) -> started +16t [T 13.54 P 5.65 B 14.89]
t=657 A1 observe() -> ok +13t [T 13.23 P 5.14 B 14.75]
t=671 A1 deposit(target=0,slot=2) -> success +14t [T 12.87 P 4.55 B 16.58]
t=689 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +17t STALE(ended,age=45) [T 12.44 P 3.84 B 16.38]
t=701 A0 process(input_slot=2,station=0) -> started +11t [T 12.15 P 3.37 B 16.25]
t=715 A1 move_to(target_zone=3) -> pending +13t [T 11.82 P 2.82 B 16.10]
t=728 A0 observe() -> ok +12t [T 11.53 P 2.35 B 15.96]
t=747 A0 deposit(target=0,slot=0) -> success +19t [T 11.05 P 1.56 B 17.74]
t=759 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=43) [T 10.76 P 1.09 B 17.61]
t=773 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 10.42 P 0.54 B 17.46]
t=794 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 9.92 P 0.00 B 17.22]
t=810 A1 observe() -> ok +15t [T 9.56 P 0.00 B 17.06]
t=822 A1 process(input_slot=0,station=0) -> started +12t [T 9.25 P 0.00 B 16.91]
t=839 A1 observe() -> ok +16t [T 8.86 P 0.00 B 16.74]
t=853 A1 observe() -> ok +14t [T 8.53 P 0.00 B 16.58]
t=870 A1 deposit(target=0,slot=3) -> success +17t [T 8.10 P 2.96 B 16.38]
t=885 A1 process(input_slot=2,station=0) -> started +14t [T 7.74 P 2.37 B 16.22]
t=900 A1 observe() -> ok +14t [T 7.40 P 1.82 B 16.06]
t=912 A1 deposit(target=0,slot=0) -> success +12t [T 7.09 P 4.31 B 15.92]
t=933 A0 move_to(target_zone=3) -> pending +20t [T 6.58 P 3.48 B 15.69]
t=947 A1 process(input_slot=1,station=0) -> started +13t [T 6.25 P 2.93 B 15.53]
t=959 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=25) [T 5.96 P 2.46 B 15.40]
t=972 A0 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 5.65 P 1.95 B 15.26]
t=986 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 5.31 P 1.39 B 15.10]
t=1003 A0 observe() -> ok +16t [T 4.93 P 0.77 B 14.93]
t=1015 A0 deposit(target=0,slot=1) -> success +12t [T 4.62 P 0.25 B 16.78]
t=1031 A0 process(input_slot=0,station=0) -> started +15t [T 4.23 P 0.00 B 16.61]
t=1044 A0 observe() -> ok +12t [T 3.94 P 0.00 B 16.47]
t=1059 A0 observe() -> ok +15t [T 3.58 P 0.00 B 16.31]
t=1082 A0 deposit(target=0,slot=1) -> success +23t [T 3.01 P 2.96 B 16.04]
t=1102 A0 process(input_slot=2,station=0) -> started +19t [T 2.53 P 2.17 B 15.82]
t=1117 A1 move_to(target_zone=1) -> pending +14t STALE(ended,age=169) [T 2.17 P 1.58 B 15.66]
t=1134 A0 observe() -> ok +16t [T 1.78 P 0.95 B 15.48]
t=1146 A0 deposit(target=0,slot=0) -> success +12t [T 1.47 P 3.44 B 15.34]
t=1158 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=40) [T 1.18 P 2.97 B 15.20]
t=1182 A1 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.61 P 2.02 B 14.94]
t=1199 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 0.20 P 1.36 B 14.75]
t=1215 A1 observe() -> ok +15t [T 0.00 P 0.77 B 14.59]
t=1272 A1 process(input_slot=1,station=0) -> started +7t [T 0.00 P 0.00 B 13.95]
t=1282 A0 move_to(target_zone=3) -> pending +9t [T 0.00 P 0.00 B 13.84]
t=1291 A1 observe() -> ok +8t [T 0.00 P 0.00 B 13.75]
t=1299 A1 deposit(target=0,slot=3) -> success +8t [T 2.98 P 0.00 B 13.65]
t=1316 A1 process(input_slot=2,station=0) -> started +16t [T 2.57 P 0.00 B 13.46]
t=1326 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 2.33 P 0.00 B 13.35]
t=1336 A1 observe() -> ok +9t [T 2.11 P 0.00 B 13.25]
t=1345 A1 deposit(target=0,slot=1) -> success +9t [T 4.87 P 0.00 B 13.14]
t=1356 A1 deposit(target=0,slot=0) -> success +10t [T 4.61 P 0.00 B 15.02]
t=1364 A1 move_to(target_zone=1) -> pending +7t [T 4.42 P 0.00 B 14.93]
t=1374 A0 gather(resource_node=10) -> started +9t STALE(ended,age=47) [T 4.18 P 0.00 B 14.82]
t=1386 A1 observe() -> ok +11t [T 3.91 P 0.00 B 14.70]
t=1394 A1 gather(resource_node=7) -> started +8t [T 3.70 P 0.00 B 14.60]
t=1408 A0 observe() -> ok +13t [T 3.38 P 0.00 B 14.46]
t=1425 A0 move_to(target_zone=0) -> pending +17t [T 2.95 P 0.00 B 14.26]
t=1445 A1 observe() -> ok +19t [T 2.50 P 0.00 B 14.05]
t=1462 A1 move_to(target_zone=0) -> pending +17t [T 2.06 P 0.00 B 13.85]
t=1473 A0 observe() -> ok +10t [T 1.82 P 0.00 B 13.74]
t=1484 A0 process(input_slot=0,station=0) -> started +11t [T 1.54 P 0.00 B 13.61]
t=1500 A1 observe() -> ok +15t [T 1.18 P 0.00 B 13.44]
t=1512 A1 process(input_slot=0,station=0) -> started +12t [T 0.86 P 0.00 B 13.30]
t=1527 A0 observe() -> ok +14t [T 0.53 P 0.00 B 13.14]
