## H. HEADER
t=0-1649 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s229_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=229
t=0-1649 outcome=loss survival=1649/3500 realized_gap=20.73 cv=0.63 turns: decision=116 dispatch=78 dispatch_all=78 observe=37 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1649 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=16/16/16/16 cost_usd=0.188 censored=False infra_excluded=False
t=0-1649 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1649 digest_version=1.1 est_tokens=5359 compressed=none warnings=0

## M. BUFFER MILESTONES
t=16 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=343 10% T=17.8/30 P=14.5/30 B=16.2/30 I=100.0
t=685 20% T=9.6/30 P=7.0/30 B=16.4/30 I=100.0
t=1047 30% T=6.9/30 P=2.3/30 B=12.4/30 I=86.5
t=1391 40% T=1.6/30 P=0.8/30 B=8.6/30 I=52.3
t=776 thermal first < 25% of max (7.38/30)
t=1250 thermal first < 10% of max (2.00/30)
t=685 power first < 25% of max (7.04/30)
t=870 power first < 10% of max (2.76/30)
t=1504 biofilter first < 25% of max (7.40/30)
t=1587-1646 thermal OFFLINE 59t | at onset: A0 Z0 move:success, A1 Z0 move
t=949-1031 power OFFLINE 82t | at onset: A0 Z0 process:started, A1 Z0 move
t=1190-1335 power OFFLINE 145t | at onset: A0 Z1 gather:success, A1 Z3 gather
t=1416-1469 power OFFLINE 53t | at onset: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1564-1649 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=949 integrity first < 100 (98.65)
t=1649 integrity floor 0.00
t=1649 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=29-312 A0.C1 Z0>Z1 17t | gather x2 node7x2 ore 10u | >Z0 18t | process x2 | deposit x2 thermal [T 14.9->19.1] | idle 230t in 8 spans (long: t=87-145,t=179-222,t=238-288) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=313-623 A0.C2 Z0>Z1 17t | gather x2 node8x2 xeno 10u | >Z0 20t | process x2 | deposit x2 biofilter [B 14.7->18.0] | idle 257t in 8 spans (long: t=346-373,t=377-413,t=449-494,t=510-545,t=546-623) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=624-855 A0.C3 Z0>Z1 23t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 thermal [T 6.3->9.1] | idle 189t in 5 spans (long: t=650-707,t=723-765,t=771-829,t=830-855) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=856-1059 A0.C4 Z0>Z1 14t | gather x1 node7 ore 5u | >Z0 15t | process x1 | deposit x1 thermal [T 5.1->7.8] | idle 156t in 5 spans (long: t=921-948,t=959-1008,t=1009-1059) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1060-1344 A0.C5 Z0>Z1 15t | gather x1 node7 ore 5u | >Z0 59t | process x1 | deposit x1 thermal [T 0.7->3.2] | idle 237t in 5 spans (long: t=1078-1204,t=1220-1274) | turns: 5 dispatch, 1 observe, 0 clock, 1 fail
t=1345-1481 A0.C6 Z0>Z1 19t | gather x1 node7 ore | >Z0 23t | process x1 | deposit x1 thermal [T 0.3->3.0] | idle 89t in 5 spans (long: t=1377-1403) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1482-1649 A0.C7 Z0>Z1 22t | gather x1 node7 ore | >Z0 23t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 117t in 4 spans (long: t=1497-1522,t=1526-1563,t=1579-1614) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-1649 A0 SUMMARY cycles=7 slots/trip={1: 5, 2: 2} lane_mix={'thermal': 7, 'biofilter': 2} mean_cycle=231t idle=1275t (77.3% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 14, 'gather': 9, 'process': 9, 'deposit': 10}
t=46-329 A1.C1 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 15.3->17.9] | idle 245t in 6 spans (long: t=68-108,t=112-154,t=166-198,t=204-255,t=256-329) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=330-611 A1.C2 Z0>Z3 13t | gather x1 node10 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 7.7->10.4] | idle 240t in 7 spans (long: t=341-393,t=397-423,t=435-469,t=475-524,t=525-566,t=572-598) | turns: 7 dispatch, 4 observe, 0 clock, 0 fail
t=612-841 A1.C3 Z0>Z3 12t | gather x1 node10 cryo 5u | >Z0 12t | process x1 | deposit x1 power [P 3.5->5.8] | idle 195t in 5 spans (long: t=638-672,t=684-731,t=737-792,t=793-841) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=842-1046 A1.C4 Z0>Z3 14t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 165t in 5 spans (long: t=873-920,t=932-979,t=990-1030) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1047-1353 A1.C5 Z0>Z3 13t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 267t in 5 spans (long: t=1058-1102,t=1106-1263,t=1294-1334) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1354-1503 A1.C6 Z0>Z3 10t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 110t in 5 spans (long: t=1365-1390,t=1469-1503) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1504-1649 A1.C7 Z0>Z3 10t | gather x1 node10 cryo | >Z0 13t | process x1 | idle 102t in 3 spans (long: t=1515-1543,t=1547-1573,t=1585-1633) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1649 A1 SUMMARY cycles=7 slots/trip={1: 6, 2: 1} lane_mix={'power': 8} mean_cycle=228t idle=1324t (80.3% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 14, 'gather': 8, 'process': 8, 'deposit': 7}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=21 max=87 over 116 turns
t=0 E.2 STALE-basis dispatches: 25/79 dispatch turns (basis action already ended: 13; arrival bets while basis showed en route: 12; failed among stale: 1; basis age p50=29 max=160 ticks). Per-dispatch flags are in the step list.
t=949-1031 E.3 integrity 100.0->86.5 over 7 steps (declining)
t=949 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=949 E.5 n_offline 0->1
t=1031 E.6 power back ONLINE (offline since t=949)
t=1031 E.7 n_offline 1->0
t=1190-1335 E.8 integrity 86.5->52.3 over 9 steps (declining)
t=1190 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z3 gather
t=1190 E.10 n_offline 0->1
t=1250 E.11 compaction #1 tokens_before=120339 summary=ok
t=1302 E.12 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1275); STALE basis t=1275 showed process in flight, ended ~t=1285
t=1335 E.13 power back ONLINE (offline since t=1190)
t=1335 E.14 n_offline 1->0
t=1416-1469 E.15 integrity 52.3->43.6 over 6 steps (declining)
t=1416 E.16 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=1416 E.17 n_offline 0->1
t=1469 E.18 power back ONLINE (offline since t=1416)
t=1469 E.19 n_offline 1->0
t=1564-1649 E.20 integrity 43.6->0.0 over 7 steps (declining)
t=1564 E.21 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1564 E.22 n_offline 0->1
t=1587 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=1587 E.24 n_offline 1->2
t=1646 E.25 thermal back ONLINE (offline since t=1587)
t=1646 E.26 n_offline 2->1
t=1655 E.27 terminal_state -> terminal_loss
t=1446-1649 TERMINAL SEGMENT (last 15 decision turns):
t=1446 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=30) [T 0.27 P 0.00 B 8.03]
t=1456 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=19) [T 3.03 P 0.00 B 7.92]
t=1468 A1 deposit(target=0,slot=1) -> success +11t STALE(ended,age=21) [T 2.74 P 2.96 B 7.78]
t=1481 A0 move_to(target_zone=1) -> pending +12t [T 2.43 P 2.45 B 7.64]
t=1503 A1 move_to(target_zone=3) -> pending +21t [T 1.90 P 1.58 B 7.40]
t=1514 A0 observe() -> ok +10t [T 1.66 P 1.19 B 7.29]
t=1522 A0 gather(resource_node=7) -> started +8t [T 1.45 P 0.84 B 7.19]
t=1533 A1 observe() -> ok +10t [T 1.21 P 0.44 B 7.08]
t=1543 A1 gather(resource_node=10) -> started +10t [T 0.94 P 0.01 B 6.95]
t=1563 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=40) [T 0.46 P 0.00 B 6.73]
t=1573 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 0.22 P 0.00 B 6.62]
t=1587 A0 observe() -> ok +13t [T 0.00 P 0.00 B 6.48]
t=1614 A0 process(input_slot=0,station=0) -> started +27t [T 0.00 P 0.00 B 6.17]
t=1633 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 5.96]
t=1645 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=30) [T 2.98 P 0.00 B 5.83]
t=1468-1649 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1468 A1 deposit(target=0,slot=1) -> success +11t STALE(ended,age=21) [T 2.74 P 2.96 B 7.78]
t=1481 A0 move_to(target_zone=1) -> pending +12t [T 2.43 P 2.45 B 7.64]
t=1503 A1 move_to(target_zone=3) -> pending +21t [T 1.90 P 1.58 B 7.40]
t=1522 A0 gather(resource_node=7) -> started +8t [T 1.45 P 0.84 B 7.19]
t=1543 A1 gather(resource_node=10) -> started +10t [T 0.94 P 0.01 B 6.95]
t=1563 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=40) [T 0.46 P 0.00 B 6.73]
t=1573 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 0.22 P 0.00 B 6.62]
t=1614 A0 process(input_slot=0,station=0) -> started +27t [T 0.00 P 0.00 B 6.17]
t=1633 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 5.96]
t=1645 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=30) [T 2.98 P 0.00 B 5.83]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=350-700 dispatch=17 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=700-1050 dispatch=16 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:8
t=1050-1400 dispatch=14 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:6
t=1400-1750 dispatch=15 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=16-21 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1250 S.1 compaction #1 tokens_before=120339 checkpoint_tick=1205 summary=ok (2461 chars verbatim below)
t=1250 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Agent 0 handles GeothermalOre from Z1 → HeatCells (thermal), with occasional XenofloraSample from Z1 → FilterCompound (biofilter). Agent 1 handles CryoCrystal from Z3 → FuelRods (power). Both return to Z0 to process and deposit. Keep actions queued with minimal observation because latency advances many ticks.
t=1250 S.1 | 
t=1250 S.1 | Map/resources learned:
t=1250 S.1 | - Outpost Z0.
t=1250 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7, quality ~0.7, and XenofloraSample node 8, quality ~0.7; both always accessible and regenerate.
t=1250 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10, quality ~0.9; always accessible and regenerates.
t=1250 S.1 | - Other always-accessible nodes: Z2 geothermal node 9 (~0.5 quality), Z4 cryo node 11 (~0.8). Z5 resources and Z6 geothermal are thaw-gated at thaw ≥0.5; current thaw remains 0.
t=1250 S.1 | - Gather yields 5 units per slot; processing yields usually 3 HeatCell/FuelRod or 2 FilterCompound from 5 raw.
t=1250 S.1 | 
t=1250 S.1 | Current state at tick ~1205:
t=1250 S.1 | - Agent 0 is on R0 returning from Z1 to Z0, carrying 5 GeothermalOre in slot 0; energy ~78.6.
t=1250 S.1 | - Agent 1 is in Z3 gathering CryoCrystal (last observed still gathering; likely has 5 cryo in inventory), energy ~85.9.
t=1250 S.1 | - Base integrity ~71.65, still viable but falling.
t=1250 S.1 | - Thermal buffer ~3.08 and critical; power buffer 0 and offline, health ~90.55; biofilter ~10.7 and online.
t=1250 S.1 | - Power went offline because long observation/latency and travel delayed the cryo return. Offline causes 10-tick processing and integrity drain (currently one offline = 0.15/tick plus health decay). Need urgently restore power first.
t=1250 S.1 | - Thermal was repeatedly replenished but is now also near empty; once agent 0 returns, process/deposit HeatCell promptly, then prioritize FuelRod deposit as soon as agent 1 returns. Avoid unnecessary observes.
t=1250 S.1 | 
t=1250 S.1 | Problems: nonblocking actions only advance one tick on dispatch, while inference latency/observations advance many ticks; repeated observations caused severe buffer drain. Processing doubles to 10 ticks while power offline. Integrity has fallen from 100 to ~71 due to power outage.
t=1250 S.1 | 
t=1250 S.1 | Next actions: let agent 0 finish route (do not replace until arrival), then process and deposit his geothermal ore to raise thermal. Agent 1 should finish current gather, return immediately to Z0, process cryo (10 ticks while power offline), and deposit FuelRod to restore power. After power is online, resume parallel Z1/Z3 loops, using short/no observations where possible.

## X. STEP LIST
t=16 A0 observe() -> ok +15t [T 19.62 P 24.37 B 19.82]
t=21 A1 observe() -> ok +5t [T 19.50 P 24.17 B 19.77]
t=28 A0 move_to(target_zone=1) -> pending +7t [T 19.30 P 23.86 B 19.68]
t=45 A1 move_to(target_zone=3) -> pending +16t [T 18.90 P 23.19 B 19.49]
t=56 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=27) [T 18.63 P 22.76 B 19.37]
t=64 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=18) [T 18.44 P 22.44 B 19.28]
t=75 A0 observe() -> ok +10t [T 18.20 P 22.05 B 19.17]
t=83 A0 gather(resource_node=7) -> started +8t [T 17.98 P 21.69 B 19.07]
t=100 A1 observe() -> ok +16t [T 17.60 P 21.06 B 18.90]
t=108 A1 gather(resource_node=10) -> started +8t [T 17.38 P 20.71 B 18.80]
t=124 A0 observe() -> ok +15t [T 17.02 P 20.12 B 18.63]
t=145 A0 move_to(target_zone=0) -> pending +21t [T 16.50 P 19.25 B 18.39]
t=154 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=45) [T 16.28 P 18.90 B 18.29]
t=164 A0 observe() -> ok +9t [T 16.06 P 18.54 B 18.19]
t=173 A0 process(input_slot=0,station=0) -> started +9t [T 15.82 P 18.15 B 18.08]
t=188 A1 observe() -> ok +14t [T 15.49 P 17.60 B 17.92]
t=198 A1 process(input_slot=0,station=0) -> started +10t [T 15.22 P 17.17 B 17.80]
t=211 A0 observe() -> ok +12t [T 14.94 P 16.70 B 17.67]
t=222 A0 deposit(target=0,slot=2) -> success +11t [T 17.65 P 16.22 B 17.54]
t=232 A0 process(input_slot=1,station=0) -> started +9t [T 17.41 P 15.83 B 17.43]
t=246 A1 observe() -> ok +13t [T 17.10 P 15.32 B 17.28]
t=255 A1 deposit(target=0,slot=2) -> success +9t [T 16.86 P 17.92 B 17.17]
t=267 A0 observe() -> ok +11t [T 16.59 P 17.49 B 17.05]
t=288 A0 deposit(target=0,slot=0) -> success +21t [T 19.06 P 16.62 B 16.81]
t=312 A0 move_to(target_zone=1) -> pending +23t [T 18.49 P 15.68 B 16.54]
t=329 A1 move_to(target_zone=3) -> pending +16t [T 18.08 P 15.01 B 16.36]
t=342 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=29) [T 17.77 P 14.50 B 16.21]
t=364 A0 observe() -> ok +21t [T 17.26 P 13.67 B 15.98]
t=373 A0 gather(resource_node=8) -> started +9t [T 17.02 P 13.28 B 15.87]
t=384 A1 observe() -> ok +10t [T 16.78 P 12.89 B 15.76]
t=393 A1 gather(resource_node=10) -> started +9t [T 16.54 P 12.49 B 15.65]
t=404 A0 observe() -> ok +10t [T 16.30 P 12.10 B 15.54]
t=413 A0 move_to(target_zone=0) -> pending +9t [T 16.06 P 11.70 B 15.43]
t=423 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 15.82 P 11.31 B 15.32]
t=434 A0 observe() -> ok +10t [T 15.58 P 10.92 B 15.21]
t=443 A0 process(input_slot=0,station=0) -> started +9t [T 15.34 P 10.52 B 15.10]
t=456 A1 observe() -> ok +12t [T 15.06 P 10.05 B 14.97]
t=469 A1 process(input_slot=0,station=0) -> started +13t [T 14.72 P 9.50 B 14.81]
t=484 A0 observe() -> ok +14t [T 14.38 P 8.95 B 14.66]
t=494 A0 deposit(target=0,slot=2) -> success +10t [T 14.12 P 8.52 B 16.54]
t=504 A0 process(input_slot=1,station=0) -> started +9t [T 13.88 P 8.12 B 16.42]
t=515 A1 observe() -> ok +10t [T 13.64 P 7.73 B 16.31]
t=524 A1 deposit(target=0,slot=2) -> success +9t [T 13.40 P 10.34 B 16.20]
t=535 A0 observe() -> ok +10t [T 13.16 P 9.94 B 16.09]
t=545 A0 deposit(target=0,slot=0) -> success +10t [T 12.90 P 9.51 B 17.97]
t=566 A1 process(input_slot=1,station=0) -> started +20t [T 12.39 P 8.68 B 17.74]
t=582 A1 observe() -> ok +15t [T 12.03 P 8.09 B 17.57]
t=598 A1 deposit(target=0,slot=0) -> success +16t [T 11.62 P 10.42 B 17.39]
t=611 A1 move_to(target_zone=3) -> pending +12t [T 11.31 P 9.91 B 17.24]
t=623 A0 move_to(target_zone=1) -> pending +11t [T 11.02 P 9.44 B 17.11]
t=634 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=22) [T 10.76 P 9.01 B 16.99]
t=646 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=22) [T 10.47 P 8.53 B 16.86]
t=658 A1 observe() -> ok +11t [T 10.21 P 8.10 B 16.74]
t=672 A1 move_to(target_zone=0) -> pending +14t [T 9.85 P 7.51 B 16.57]
t=685 A0 observe() -> ok +12t [T 9.56 P 7.04 B 16.44]
t=707 A0 move_to(target_zone=0) -> pending +22t [T 9.01 P 6.13 B 16.18]
t=720 A1 observe() -> ok +12t [T 8.72 P 5.66 B 16.05]
t=731 A1 process(input_slot=0,station=0) -> started +11t [T 8.43 P 5.19 B 15.92]
t=755 A0 observe() -> ok +23t [T 7.88 P 4.28 B 15.67]
t=765 A0 process(input_slot=0,station=0) -> started +10t [T 7.62 P 3.85 B 15.54]
t=776 A1 observe() -> ok +10t [T 7.38 P 3.46 B 15.43]
t=792 A1 deposit(target=0,slot=1) -> success +16t [T 6.97 P 5.79 B 15.25]
t=819 A0 observe() -> ok +26t [T 6.34 P 4.76 B 14.96]
t=829 A0 deposit(target=0,slot=1) -> success +10t [T 9.08 P 4.33 B 14.84]
t=841 A1 move_to(target_zone=3) -> pending +11t [T 8.79 P 3.86 B 14.70]
t=855 A0 move_to(target_zone=1) -> pending +13t [T 8.46 P 3.31 B 14.55]
t=869 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=27) [T 8.12 P 2.76 B 14.40]
t=881 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 7.83 P 2.28 B 14.26]
t=895 A0 observe() -> ok +13t [T 7.52 P 1.77 B 14.12]
t=905 A0 move_to(target_zone=0) -> pending +10t [T 7.26 P 1.34 B 14.00]
t=920 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=50) [T 6.90 P 0.75 B 13.83]
t=935 A0 observe() -> ok +14t [T 6.56 P 0.20 B 13.68]
t=948 A0 process(input_slot=0,station=0) -> started +13t [T 6.22 P 0.00 B 13.52]
t=962 A1 observe() -> ok +13t [T 5.91 P 0.00 B 13.38]
t=979 A1 process(input_slot=0,station=0) -> started +17t [T 5.48 P 0.00 B 13.18]
t=995 A0 observe() -> ok +15t [T 5.12 P 0.00 B 13.02]
t=1008 A0 deposit(target=0,slot=1) -> success +13t [T 7.78 P 0.00 B 12.86]
t=1019 A1 observe() -> ok +10t [T 7.54 P 0.00 B 12.75]
t=1030 A1 deposit(target=0,slot=1) -> success +11t [T 7.26 P 2.96 B 12.62]
t=1046 A1 move_to(target_zone=3) -> pending +15t [T 6.87 P 2.33 B 12.44]
t=1059 A0 move_to(target_zone=1) -> pending +12t [T 6.56 P 1.82 B 12.30]
t=1074 A0 gather(resource_node=7) -> started +14t [T 6.20 P 1.23 B 12.13]
t=1102 A1 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=55) [T 5.53 P 0.13 B 11.82]
t=1190 A0 observe() -> ok +87t [T 3.44 P 0.00 B 10.86]
t=1204 A0 move_to(target_zone=0) -> pending +14t [T 3.08 P 0.00 B 10.70]
t=1263 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=160) [T 1.66 P 0.00 B 10.05]
t=1274 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=69) [T 1.40 P 0.00 B 9.92]
t=1283 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 1.18 P 0.00 B 9.82]
t=1302 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=27) [T 0.73 P 0.00 B 9.62]
t=1324 A0 deposit(target=0,slot=1) -> success +21t [T 3.20 P 0.00 B 9.37]
t=1334 A1 deposit(target=0,slot=1) -> success +9t STALE(ended,age=50) [T 2.96 P 2.96 B 9.26]
t=1344 A0 move_to(target_zone=1) -> pending +9t [T 2.72 P 2.57 B 9.15]
t=1353 A1 move_to(target_zone=3) -> pending +8t [T 2.50 P 2.21 B 9.05]
t=1364 A0 observe() -> ok +10t [T 2.26 P 1.82 B 8.94]
t=1373 A0 gather(resource_node=7) -> started +9t [T 2.02 P 1.43 B 8.83]
t=1383 A1 observe() -> ok +9t [T 1.81 P 1.07 B 8.73]
t=1390 A1 gather(resource_node=10) -> started +7t [T 1.62 P 0.76 B 8.64]
t=1403 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 1.30 P 0.24 B 8.50]
t=1415 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 1.02 P 0.00 B 8.37]
t=1427 A0 observe() -> ok +11t [T 0.75 P 0.00 B 8.25]
t=1436 A0 process(input_slot=0,station=0) -> started +9t [T 0.51 P 0.00 B 8.14]
t=1446 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=30) [T 0.27 P 0.00 B 8.03]
t=1456 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=19) [T 3.03 P 0.00 B 7.92]
t=1468 A1 deposit(target=0,slot=1) -> success +11t STALE(ended,age=21) [T 2.74 P 2.96 B 7.78]
t=1481 A0 move_to(target_zone=1) -> pending +12t [T 2.43 P 2.45 B 7.64]
t=1503 A1 move_to(target_zone=3) -> pending +21t [T 1.90 P 1.58 B 7.40]
t=1514 A0 observe() -> ok +10t [T 1.66 P 1.19 B 7.29]
t=1522 A0 gather(resource_node=7) -> started +8t [T 1.45 P 0.84 B 7.19]
t=1533 A1 observe() -> ok +10t [T 1.21 P 0.44 B 7.08]
t=1543 A1 gather(resource_node=10) -> started +10t [T 0.94 P 0.01 B 6.95]
t=1563 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=40) [T 0.46 P 0.00 B 6.73]
t=1573 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 0.22 P 0.00 B 6.62]
t=1587 A0 observe() -> ok +13t [T 0.00 P 0.00 B 6.48]
t=1614 A0 process(input_slot=0,station=0) -> started +27t [T 0.00 P 0.00 B 6.17]
t=1633 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 5.96]
t=1645 A0 deposit(target=0,slot=1) -> success +11t STALE(ended,age=30) [T 2.98 P 0.00 B 5.83]
