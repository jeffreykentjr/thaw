## H. HEADER
t=0-5879 unit_id=env-luna/luna_THAW_paused/s0_a1 model=openai.gpt-5.6-luna condition=luna_THAW_paused config=thaw_econ133_1x arm=paused effort=low seed=0
t=0-5879 outcome=loss survival=5879/18000 realized_gap=74.63 cv=1.23 turns: decision=143 dispatch=75 dispatch_all=79 observe=2 clock=62 get_rules=0 no_tool=0 fail=6
t=0-5879 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/9/14/14 cost_usd=0.246 censored=False infra_excluded=False
t=0-5879 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-5879 thaw_rate=8.33e-06 (zones requiring thaw>=0.5: Z5,Z6)
t=0-5879 digest_version=1.1 est_tokens=5745 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1671 10% T=14.6/50 P=16.2/50 B=18.1/50 I=100.0
t=3589 20% T=8.8/50 P=3.2/50 B=15.6/50 I=100.0
t=5377 30% T=2.5/50 P=0.0/50(OFF) B=13.3/50 I=28.4
t=2153 thermal first < 25% of max (12.18/50)
t=4377 thermal first < 10% of max (4.75/50)
t=2153 power first < 25% of max (12.25/50)
t=3378 power first < 10% of max (5.00/50)
t=5879 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.21 move:pending, A1 Z0 deposit
t=3986-4106 power OFFLINE 120t | at onset: A0 Z0 move:success, A1 Z0 deposit
t=4665-4978 power OFFLINE 313t | at onset: A0 Z0 move:success, A1 Z3 gather
t=5376-5496 power OFFLINE 120t | at onset: A0 Z0 move:success, A1 R0 move
t=5879 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.21 move:pending, A1 Z0 deposit
t=3986 integrity first < 100 (98.10)
t=5879 integrity floor 0.00
t=5879 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=2-591 A0.C1 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 17.1->20.0] | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=592-1669 A0.C2 Z0>Z1 269t | gather x1 node8 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 17.1->19.1] | idle 490t in 2 spans (long: t=1266-1669) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=1670-2516 A0.C3 Z0>Z2 160t | gather x1 node9 ore 5u | >Z0 160t | process x1 | deposit x1 thermal [T 12.0->14.0] | idle 477t in 2 spans (long: t=2185-2516) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=2517-3217 A0.C4 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 5.6->8.6] | idle 271t in 1 spans (long: t=2946-3217) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=3218-3588 A0.C5 Z0>Z2 160t | gather x1 node9 ore 5u | >Z0 160t | process x1 | deposit x1 thermal [T 6.9->8.8] | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=3589-4107 A0.C6 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 58t in 1 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=4108-4978 A0.C7 Z0>Z1 269t | gather x2 node7x2 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 2.6->5.6] | idle 251t in 2 spans | turns: 6 dispatch, 0 observe, 5 clock, 1 fail
t=4979-5536 A0.C8 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 98t in 2 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=5537-5879 A0.C9 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 ?t | turns: 3 dispatch, 0 observe, 3 clock, 0 fail
t=0-5879 A0 SUMMARY cycles=9 slots/trip={1: 8, 2: 1} lane_mix={'thermal': 6, 'biofilter': 1, 'power': 3} mean_cycle=652t idle=1645t (28.0% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 19, 'wait_for': 37, 'gather': 10, 'process': 8, 'deposit': 8, 'advance_ticks': 1}
t=3-592 A1.C1 Z0>Z3 268t | gather x1 node10 cryo 5u | >Z0 268t | process x1 | deposit x1 power [P 20.2->23.1] | idle 158t in 2 spans | turns: 5 dispatch, 0 observe, 2 clock, 0 fail
t=593-1670 A1.C2 Z0>Z4 370t | gather x2 node11x2 cryo 5u | >Z0 370t | process x1 | deposit x1 power [P 14.3->16.3] | idle 284t in 1 spans (long: t=982-1266) | turns: 6 dispatch, 0 observe, 4 clock, 1 fail
t=1671-2946 A1.C3 Z0>Z1 320t | gather x1 node8 xeno 5u | >Z0 274t | process x1 (2 stalls) | deposit x1 biofilter [B 16.2->18.2] | idle 681t in 4 spans (long: t=2516-2946) | turns: 5 dispatch, 0 observe, 5 clock, 4 fail
t=2947-4106 A1.C4 Z0>Z1 269t | gather x1 node8 xeno 5u | >Z0 322t | process x1 | deposit x1 biofilter [B 15.6->17.6] | idle 572t in 2 spans (long: t=3619-4106) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=4107-4979 A1.C5 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 412t in 2 spans (long: t=4313-4666) | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=4980-5879 A1.C6 Z0>Z1 269t | gather x1 node8 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 12.9->14.9] | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=0-5879 A1 SUMMARY cycles=6 slots/trip={1: 5, 2: 1} lane_mix={'power': 4, 'biofilter': 3} mean_cycle=978t idle=2107t (35.8% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 13, 'gather': 7, 'wait_for': 22, 'process': 8, 'deposit': 6, 'advance_ticks': 2}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 3/79 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 3; failed among stale: 0; basis age p50=269 max=320 ticks). Per-dispatch flags are in the step list.
t=965 E.2 A1 move_to(target_zone=0) -> interrupted [action changed] | at Z4; inv [-,-,-,-]; station 0/2; can_gather=[11] can_process=0 can_deposit=0 (basis t=964)
t=2282 E.3 A1 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2282)
t=2283 E.4 A1 advance_ticks(ticks=100) -> exhausted [agent is exhausted] | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2283)
t=2383 E.5 A1 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2383)
t=2384 E.6 A1 advance_ticks(ticks=100) -> exhausted [agent is exhausted] | at Z0; inv [xeno5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2384)
t=3588 E.7 compaction #1 tokens_before=121338 summary=ok
t=3986-4105 E.8 integrity 100.0->86.2 over 4 steps (declining)
t=3986 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=3986 E.10 n_offline 0->1
t=4106 E.11 power back ONLINE (offline since t=3986)
t=4106 E.12 n_offline 1->0
t=4378 E.13 A0 move_to(target_zone=0) -> interrupted [action changed] | at Z1; inv [-,-,-,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=4378)
t=4665-4666 E.14 integrity 86.2->65.1 over 2 steps (declining)
t=4665 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z3 gather
t=4665 E.16 n_offline 0->1
t=4667-4977 E.17 integrity 65.1->34.0 over 8 steps (declining)
t=4978 E.18 power back ONLINE (offline since t=4665)
t=4978 E.19 n_offline 1->0
t=5376-5495 E.20 integrity 34.0->16.6 over 4 steps (declining)
t=5376 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 R0 move
t=5376 E.22 n_offline 0->1
t=5496 E.23 power back ONLINE (offline since t=5376)
t=5496 E.24 n_offline 1->0
t=5879 E.25 integrity 16.6->0.0 over 1 steps (declining)
t=5879 E.26 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.21 move:pending, A1 Z0 deposit
t=5879 E.27 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.21 move:pending, A1 Z0 deposit
t=5879 E.28 n_offline 0->2
t=5879 E.29 terminal_state -> terminal_loss
t=5266-5879 TERMINAL SEGMENT (last 15 decision turns):
t=5266 A0 wait_for(max_ticks=300) -> success [T 2.48 P 0.00 B 13.34]
t=5376 A0 process(input_slot=0,station=0) -> started [T 2.47 P 0.00 B 13.34]
t=5377 A0 wait_for(max_ticks=100) -> pending [T 1.94 P 0.00 B 13.09]
t=5477 A0 wait_for(max_ticks=30) -> success [T 1.84 P 0.00 B 13.05]
t=5495 A0 deposit(target=0,slot=1) -> success [T 1.84 P 2.99 B 13.04]
t=5496 A1 wait_for(max_ticks=300) -> success [T 1.63 P 2.65 B 12.95]
t=5535 A1 process(input_slot=0,station=0) -> started [T 1.62 P 2.64 B 12.95]
t=5536 A0 move_to(target_zone=1) -> pending [T 1.62 P 2.63 B 12.94]
t=5537 A1 wait_for(max_ticks=50) -> success [T 1.46 P 2.38 B 12.87]
t=5566 A1 deposit(target=0,slot=1) -> success [T 1.46 P 2.37 B 14.87]
t=5567 A0 wait_for(max_ticks=300) -> success [T 0.17 P 0.27 B 14.28]
t=5806 A0 gather(resource_node=7) -> started [T 0.17 P 0.26 B 14.28]
t=5807 A0 wait_for(max_ticks=50) -> success [T 0.09 P 0.12 B 14.24]
t=5822 A0 move_to(target_zone=0) -> pending [T 0.08 P 0.12 B 14.24]
t=5823 A0 wait_for(max_ticks=300) -> finished [T 0.00 P 0.00 B 14.10]
t=5185-5879 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5185 A0 move_to(target_zone=0) -> pending [T 3.49 P 1.18 B 13.80]
t=5249 A1 gather(resource_node=8) -> started [T 3.15 P 0.63 B 13.65]
t=5265 A1 move_to(target_zone=0) -> pending [T 3.06 P 0.49 B 13.61]
t=5376 A0 process(input_slot=0,station=0) -> started [T 2.47 P 0.00 B 13.34]
t=5495 A0 deposit(target=0,slot=1) -> success [T 1.84 P 2.99 B 13.04]
t=5535 A1 process(input_slot=0,station=0) -> started [T 1.62 P 2.64 B 12.95]
t=5536 A0 move_to(target_zone=1) -> pending [T 1.62 P 2.63 B 12.94]
t=5566 A1 deposit(target=0,slot=1) -> success [T 1.46 P 2.37 B 14.87]
t=5806 A0 gather(resource_node=7) -> started [T 0.17 P 0.26 B 14.28]
t=5822 A0 move_to(target_zone=0) -> pending [T 0.08 P 0.12 B 14.24]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=24 observe=2 wait_for=15 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:12
t=1800-3600 dispatch=25 observe=0 wait_for=17 advance_ticks=3 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:15 A1:8
t=3600-5400 dispatch=24 observe=0 wait_for=21 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:9
t=5400-7200 dispatch=6 observe=0 wait_for=6 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=3588 S.1 compaction #1 tokens_before=121338 checkpoint_tick=3588 summary=ok (2345 chars verbatim below)
t=3588 S.1 | Plan: maintain all three outpost buffers through repeated gather → return → process → deposit loops, using agents in parallel. Prioritize the shortest runway, especially Power and Thermal, while keeping Biofilter supplied.
t=3588 S.1 | 
t=3588 S.1 | Map/resources learned:
t=3588 S.1 | - Outpost Z0 has no resources.
t=3588 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 (quality ~0.7, ~80 units) and XenofloraSample node 8 (quality ~0.7, ~75–80 units). Both always accessible.
t=3588 S.1 | - Z2 via R1 (80): GeothermalOre node 9 (quality ~0.5, currently ~22.6 units after one 5-unit gather; regenerates slowly).
t=3588 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10 (quality ~0.9, ~78 units).
t=3588 S.1 | - Z4 via Z0→Z3→R4: CryoCrystal node 11 (quality ~0.8, ~120 units).
t=3588 S.1 | - Z5 resources require thaw ≥0.5; Z6 ore requires thaw ≥0.5, not yet useful.
t=3588 S.1 | - Routes are currently traversable and frozen.
t=3588 S.1 | 
t=3588 S.1 | Agent roles/current state:
t=3588 S.1 | - Agent 0: currently at Z0 with 5 GeothermalOre (quality 0.5) from Z2. It has just started processing slot 0 at station 0 (30 ticks; Power still online). After completion, deposit HeatCells to Thermal.
t=3588 S.1 | - Agent 1: at Z0 with 5 XenofloraSample (quality 0.7) from Z1. It has just started processing slot 0 at station 0. After completion, deposit FilterCompound to Biofilter.
t=3588 S.1 | 
t=3588 S.1 | Latest base state (tick ~3588): integrity 100; Thermal buffer ~8.84 (critical), Power ~3.22 (critical), Biofilter ~15.65 (low), all still operational. Power is the most urgent; process immediately while online. Thermal is also declining. Agents have adequate energy (Agent 0 ~80.6, Agent 1 ~70.1).
t=3588 S.1 | 
t=3588 S.1 | Problems encountered:
t=3588 S.1 | - Long travel times consume many ticks and energy.
t=3588 S.1 | - Agents must not be commanded while gathering/processing or the action is interrupted; one gather was accidentally interrupted after 2 ticks.
t=3588 S.1 | - Agent 1 became exhausted after a long return trip; had to wait/advance ticks in Z0 to regenerate before processing.
t=3588 S.1 | - Quality reduces processing yield (5 units at 0.7 yields 2 FilterCompound; 5 at 0.5 yields 2 HeatCell; 5 at 0.9 yields 3 FuelRod).
t=3588 S.1 | 
t=3588 S.1 | Next:
t=3588 S.1 | 1. Let both current processing actions finish; deposit Agent 0’s HeatCells and Agent 1’s FilterCompound.
t=3588 S.1 | 2. Restore Power urgently by sending an energized agent to Z3 for CryoCrystal (shorter than Z4), while the other cycles Z1 xenoflora or Z2 ore as needed.
t=3588 S.1 | 3. Keep agents returning to Z0 before energy becomes critically low; regenerate in outpost when necessary.

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 wait_for(max_ticks=400) -> success [T 18.64 P 22.78 B 19.38]
t=271 A0 gather(resource_node=7) -> started [T 18.64 P 22.77 B 19.37]
t=272 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 18.63 P 22.76 B 19.37]
t=273 A0 wait_for(max_ticks=30) -> success [T 18.56 P 22.65 B 19.34]
t=287 A1 wait_for(max_ticks=30) -> success [T 18.56 P 22.64 B 19.34]
t=288 A0 move_to(target_zone=0) -> pending [T 18.55 P 22.63 B 19.34]
t=289 A1 move_to(target_zone=0) -> pending [T 18.55 P 22.62 B 19.33]
t=290 A0 wait_for(max_ticks=300) -> success [T 17.21 P 20.42 B 18.72]
t=558 A0 process(input_slot=0,station=0) -> started [T 17.20 P 20.41 B 18.71]
t=559 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=269) [T 17.20 P 20.40 B 18.71]
t=560 A0 wait_for(max_ticks=40) -> success [T 17.05 P 20.17 B 18.64]
t=589 A0 deposit(target=0,slot=1) -> success [T 20.05 P 20.16 B 18.64]
t=590 A1 wait_for(max_ticks=40) -> success [T 20.05 P 20.16 B 18.64]
t=590 A1 deposit(target=0,slot=1) -> success [T 20.04 P 23.15 B 18.64]
t=591 A0 move_to(target_zone=1) -> pending [T 20.04 P 23.14 B 18.64]
t=592 A1 move_to(target_zone=4) -> pending [T 20.03 P 23.13 B 18.63]
t=593 A0 wait_for(max_ticks=300) -> success [T 18.69 P 20.93 B 18.02]
t=861 A0 gather(resource_node=8) -> started [T 18.68 P 20.92 B 18.01]
t=862 A1 wait_for(max_ticks=300) -> success [T 18.18 P 20.09 B 17.78]
t=963 A0 wait_for(max_ticks=30) -> success [T 18.18 P 20.09 B 17.78]
t=963 A1 gather(resource_node=11) -> started [T 18.17 P 20.08 B 17.78]
t=964 A0 move_to(target_zone=0) -> pending [T 18.17 P 20.07 B 17.78]
t=965 A1 move_to(target_zone=0) -> interrupted [T 18.16 P 20.07 B 17.77]
t=966 A1 gather(resource_node=11) -> started [T 18.16 P 20.06 B 17.77]
t=967 A0 wait_for(max_ticks=300) -> success [T 16.82 P 17.86 B 17.16]
t=1234 A0 process(input_slot=0,station=0) -> started [T 16.81 P 17.85 B 17.15]
t=1235 A0 wait_for(max_ticks=40) -> success [T 16.66 P 17.60 B 17.08]
t=1265 A0 deposit(target=0,slot=1) -> success [T 16.65 P 17.59 B 19.08]
t=1266 A1 wait_for(max_ticks=30) -> success [T 16.65 P 17.59 B 19.08]
t=1266 A1 move_to(target_zone=0) -> pending [T 16.65 P 17.59 B 19.08]
t=1267 A1 wait_for(max_ticks=400) -> success [T 14.79 P 14.53 B 18.22]
t=1637 A1 process(input_slot=0,station=0) -> started [T 14.78 P 14.52 B 18.22]
t=1638 A1 wait_for(max_ticks=40) -> success [T 14.63 P 14.27 B 18.15]
t=1668 A1 deposit(target=0,slot=1) -> success [T 14.62 P 16.26 B 18.15]
t=1669 A0 move_to(target_zone=2) -> pending [T 14.62 P 16.26 B 18.15]
t=1670 A1 move_to(target_zone=1) -> pending [T 14.61 P 16.25 B 18.14]
t=1671 A0 wait_for(max_ticks=200) -> success [T 13.81 P 14.93 B 17.77]
t=1830 A0 gather(resource_node=9) -> started [T 13.81 P 14.92 B 17.77]
t=1831 A0 advance_ticks(ticks=160) -> success [T 13.00 P 13.60 B 17.40]
t=1991 A1 gather(resource_node=8) -> started STALE(arrival_bet,age=320) [T 12.99 P 13.59 B 17.40]
t=1992 A0 move_to(target_zone=0) -> pending [T 12.99 P 13.58 B 17.39]
t=1993 A1 wait_for(max_ticks=30) -> success [T 12.92 P 13.46 B 17.36]
t=2007 A1 move_to(target_zone=0) -> pending [T 12.91 P 13.46 B 17.36]
t=2008 A0 wait_for(max_ticks=200) -> success [T 12.18 P 12.25 B 17.02]
t=2153 A0 process(input_slot=0,station=0) -> started [T 12.17 P 12.24 B 17.02]
t=2154 A0 wait_for(max_ticks=40) -> success [T 12.02 P 11.99 B 16.95]
t=2184 A0 deposit(target=0,slot=1) -> success [T 14.02 P 11.99 B 16.95]
t=2185 A1 wait_for(max_ticks=200) -> success [T 13.52 P 11.18 B 16.72]
t=2282 A1 process(input_slot=0,station=0) -> exhausted [T 13.52 P 11.17 B 16.72]
t=2283 A1 advance_ticks(ticks=100) -> exhausted [T 13.01 P 10.34 B 16.49]
t=2383 A1 process(input_slot=0,station=0) -> exhausted [T 13.01 P 10.33 B 16.48]
t=2384 A1 advance_ticks(ticks=100) -> exhausted [T 12.50 P 9.50 B 16.25]
t=2484 A1 process(input_slot=0,station=0) -> started [T 12.49 P 9.49 B 16.25]
t=2485 A1 wait_for(max_ticks=40) -> success [T 12.34 P 9.24 B 16.18]
t=2515 A1 deposit(target=0,slot=1) -> success [T 12.34 P 9.23 B 18.17]
t=2516 A0 move_to(target_zone=3) -> pending [T 12.33 P 9.22 B 18.17]
t=2517 A0 wait_for(max_ticks=250) -> success [T 11.36 P 7.63 B 17.73]
t=2707 A0 gather(resource_node=10) -> started [T 11.36 P 7.63 B 17.72]
t=2708 A0 wait_for(max_ticks=30) -> success [T 11.28 P 7.50 B 17.69]
t=2723 A0 move_to(target_zone=0) -> pending [T 11.28 P 7.49 B 17.69]
t=2724 A0 wait_for(max_ticks=250) -> success [T 10.31 P 5.90 B 17.24]
t=2914 A0 process(input_slot=0,station=0) -> started [T 10.30 P 5.89 B 17.24]
t=2915 A0 wait_for(max_ticks=40) -> success [T 10.15 P 5.64 B 17.17]
t=2945 A0 deposit(target=0,slot=1) -> success [T 10.14 P 8.63 B 17.17]
t=2946 A1 move_to(target_zone=1) -> pending [T 10.14 P 8.62 B 17.16]
t=2947 A1 wait_for(max_ticks=300) -> success [T 8.76 P 6.36 B 16.53]
t=3216 A1 gather(resource_node=8) -> started [T 8.75 P 6.36 B 16.53]
t=3217 A0 move_to(target_zone=2) -> pending [T 8.75 P 6.35 B 16.52]
t=3218 A1 wait_for(max_ticks=30) -> success [T 8.68 P 6.23 B 16.49]
t=3232 A1 move_to(target_zone=0) -> pending [T 8.67 P 6.22 B 16.49]
t=3233 A0 wait_for(max_ticks=200) -> success [T 7.93 P 5.00 B 16.15]
t=3378 A0 gather(resource_node=9) -> started [T 7.92 P 4.99 B 16.14]
t=3379 A0 wait_for(max_ticks=30) -> success [T 7.84 P 4.86 B 16.11]
t=3394 A0 move_to(target_zone=0) -> pending [T 7.84 P 4.86 B 16.11]
t=3395 A0 wait_for(max_ticks=200) -> success [T 7.01 P 3.50 B 15.73]
t=3555 A0 process(input_slot=0,station=0) -> started [T 7.01 P 3.50 B 15.72]
t=3556 A0 wait_for(max_ticks=40) -> success [T 6.85 P 3.24 B 15.65]
t=3586 A0 deposit(target=0,slot=1) -> success [T 8.85 P 3.23 B 15.65]
t=3587 A1 wait_for(max_ticks=200) -> success [T 8.85 P 3.23 B 15.65]
t=3587 A1 process(input_slot=0,station=0) -> started [T 8.84 P 3.22 B 15.65]
t=3588 A0 move_to(target_zone=3) -> pending [T 8.84 P 3.22 B 15.65]
t=3589 A1 wait_for(max_ticks=100) -> success [T 8.69 P 2.97 B 15.58]
t=3618 A1 deposit(target=0,slot=1) -> success [T 8.68 P 2.96 B 17.57]
t=3619 A0 wait_for(max_ticks=500) -> success [T 7.86 P 1.61 B 17.19]
t=3779 A0 gather(resource_node=10) -> started [T 7.85 P 1.60 B 17.19]
t=3780 A0 wait_for(max_ticks=100) -> success [T 7.77 P 1.47 B 17.16]
t=3795 A0 move_to(target_zone=0) -> pending [T 7.77 P 1.46 B 17.15]
t=3796 A0 wait_for(max_ticks=500) -> success [T 6.78 P 0.00 B 16.70]
t=3986 A0 process(input_slot=0,station=0) -> started [T 6.78 P 0.00 B 16.70]
t=3987 A0 wait_for(max_ticks=100) -> pending [T 6.26 P 0.00 B 16.46]
t=4087 A0 wait_for(max_ticks=50) -> success [T 6.17 P 0.00 B 16.42]
t=4105 A0 deposit(target=0,slot=1) -> success [T 6.16 P 2.99 B 16.41]
t=4106 A1 move_to(target_zone=3) -> pending [T 6.16 P 2.98 B 16.41]
t=4107 A0 move_to(target_zone=1) -> pending [T 6.15 P 2.97 B 16.41]
t=4108 A1 wait_for(max_ticks=400) -> success [T 5.17 P 1.36 B 15.96]
t=4297 A1 gather(resource_node=10) -> started [T 5.16 P 1.35 B 15.95]
t=4298 A0 wait_for(max_ticks=300) -> success [T 4.75 P 0.67 B 15.76]
t=4377 A0 gather(resource_node=7) -> started [T 4.74 P 0.67 B 15.76]
t=4378 A0 move_to(target_zone=0) -> interrupted [T 4.74 P 0.66 B 15.76]
t=4379 A0 gather(resource_node=7) -> started [T 4.73 P 0.65 B 15.76]
t=4380 A0 wait_for(max_ticks=100) -> success [T 4.65 P 0.52 B 15.72]
t=4395 A0 move_to(target_zone=0) -> pending [T 4.65 P 0.51 B 15.72]
t=4396 A0 wait_for(max_ticks=400) -> success [T 3.24 P 0.00 B 15.07]
t=4665 A0 process(input_slot=0,station=0) -> started [T 3.23 P 0.00 B 15.07]
t=4666 A1 wait_for(max_ticks=100) -> success [T 3.23 P 0.00 B 15.07]
t=4666 A1 move_to(target_zone=0) -> pending [T 3.23 P 0.00 B 15.06]
t=4667 A0 wait_for(max_ticks=100) -> pending [T 2.70 P 0.00 B 14.82]
t=4767 A0 wait_for(max_ticks=30) -> success [T 2.61 P 0.00 B 14.78]
t=4785 A0 deposit(target=0,slot=1) -> success [T 5.60 P 0.00 B 14.78]
t=4786 A1 wait_for(max_ticks=300) -> success [T 5.23 P 0.00 B 14.60]
t=4857 A1 process(input_slot=0,station=0) -> started [T 5.22 P 0.00 B 14.60]
t=4858 A1 wait_for(max_ticks=100) -> pending [T 4.69 P 0.00 B 14.36]
t=4958 A1 wait_for(max_ticks=30) -> success [T 4.59 P 0.00 B 14.31]
t=4977 A1 deposit(target=0,slot=1) -> success [T 4.59 P 2.99 B 14.31]
t=4978 A0 move_to(target_zone=3) -> pending [T 4.58 P 2.98 B 14.31]
t=4979 A1 move_to(target_zone=1) -> pending [T 4.58 P 2.97 B 14.31]
t=4980 A0 wait_for(max_ticks=300) -> success [T 3.58 P 1.33 B 13.85]
t=5169 A0 gather(resource_node=10) -> started [T 3.57 P 1.32 B 13.84]
t=5170 A0 wait_for(max_ticks=50) -> success [T 3.49 P 1.19 B 13.81]
t=5185 A0 move_to(target_zone=0) -> pending [T 3.49 P 1.18 B 13.80]
t=5186 A1 wait_for(max_ticks=300) -> success [T 3.15 P 0.64 B 13.65]
t=5249 A1 gather(resource_node=8) -> started [T 3.15 P 0.63 B 13.65]
t=5250 A1 wait_for(max_ticks=50) -> success [T 3.07 P 0.50 B 13.61]
t=5265 A1 move_to(target_zone=0) -> pending [T 3.06 P 0.49 B 13.61]
t=5266 A0 wait_for(max_ticks=300) -> success [T 2.48 P 0.00 B 13.34]
t=5376 A0 process(input_slot=0,station=0) -> started [T 2.47 P 0.00 B 13.34]
t=5377 A0 wait_for(max_ticks=100) -> pending [T 1.94 P 0.00 B 13.09]
t=5477 A0 wait_for(max_ticks=30) -> success [T 1.84 P 0.00 B 13.05]
t=5495 A0 deposit(target=0,slot=1) -> success [T 1.84 P 2.99 B 13.04]
t=5496 A1 wait_for(max_ticks=300) -> success [T 1.63 P 2.65 B 12.95]
t=5535 A1 process(input_slot=0,station=0) -> started [T 1.62 P 2.64 B 12.95]
t=5536 A0 move_to(target_zone=1) -> pending [T 1.62 P 2.63 B 12.94]
t=5537 A1 wait_for(max_ticks=50) -> success [T 1.46 P 2.38 B 12.87]
t=5566 A1 deposit(target=0,slot=1) -> success [T 1.46 P 2.37 B 14.87]
t=5567 A0 wait_for(max_ticks=300) -> success [T 0.17 P 0.27 B 14.28]
t=5806 A0 gather(resource_node=7) -> started [T 0.17 P 0.26 B 14.28]
t=5807 A0 wait_for(max_ticks=50) -> success [T 0.09 P 0.12 B 14.24]
t=5822 A0 move_to(target_zone=0) -> pending [T 0.08 P 0.12 B 14.24]
t=5823 A0 wait_for(max_ticks=300) -> finished [T 0.00 P 0.00 B 14.10]
