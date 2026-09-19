## H. HEADER
t=0-11669 unit_id=seed-t1_luna_env/luna_THAW_paused/s202_a1 model=openai.gpt-5.6-luna condition=luna_THAW_paused config=thaw_econ133_1x arm=paused effort=low seed=202
t=0-11669 outcome=loss survival=11669/18000 realized_gap=55.86 cv=1.44 turns: decision=382 dispatch=209 dispatch_all=209 observe=5 clock=168 get_rules=0 no_tool=0 fail=0
t=0-11669 compactions=4 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/15/35/50 cost_usd=0.701 censored=False infra_excluded=False
t=0-11669 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-11669 thaw_rate=8.33e-06 (zones requiring thaw>=0.5: Z5,Z6)
t=0-11669 digest_version=1.1 est_tokens=12178 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1721 10% T=20.4/50 P=13.8/50 B=20.0/50 I=100.0
t=3598 20% T=16.8/50 P=7.1/50 B=15.6/50 I=100.0
t=5335 30% T=16.7/50 P=10.2/50 B=15.4/50 I=100.0
t=7099 40% T=11.1/50 P=12.5/50 B=15.0/50 I=100.0
t=8955 50% T=8.5/50 P=7.2/50 B=10.2/50 I=100.0
t=10751 60% T=5.7/50 P=0.0/50(OFF) B=9.2/50 I=54.9
t=7034 thermal first < 25% of max (11.47/50)
t=9707 thermal first < 10% of max (4.10/50)
t=1911 power first < 25% of max (12.26/50)
t=7926 power first < 10% of max (4.89/50)
t=6546 biofilter first < 25% of max (12.43/50)
t=11669 thermal OFFLINE until death/horizon | at onset: A0 R3>Z0@0.37 move:pending, A1 Z0 deposit
t=10341-10870 power OFFLINE 529t | at onset: A0 Z4 move:success, A1 R0 move
t=11386-11669 power OFFLINE until death/horizon | at onset: A0 Z4 move, A1 R0>Z0@0.67 move:pending
t=10341 integrity first < 100 (95.90)
t=11669 integrity floor 0.00
t=11669 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=2-829 A0.C1 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 269t | process x2 | deposit x2 biofilter [B 18.6->22.5] | idle 192t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=830-1943 A0.C2 Z0>Z1 269t | gather x3 node7x3 ore 15u | >Z0 269t | process x3 | deposit x3 thermal [T 12.7->21.4] | idle 430t in 1 spans (long: t=1513-1943) | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=1944-3025 A0.C3 Z0>Z1 269t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 16.2->22.0] | idle 446t in 1 spans (long: t=2579-3025) | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=3026-3758 A0.C4 Z0>Z1 269t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 16.6->22.5] | idle 97t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=3759-4459 A0.C5 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 269t | process x2 | deposit x2 biofilter [B 13.8->17.7] | idle 65t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=4460-5319 A0.C6 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 15.2->18.2] | idle 272t in 1 spans (long: t=5047-5319) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=5320-6052 A0.C7 Z0>Z2 160t | gather x2 node9x2 ore 10u | >Z0 160t | process x2 | deposit x2 thermal [T 14.5->18.3] | idle 315t in 2 spans (long: t=5782-6052) | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=6053-6610 A0.C8 Z0>Z3 190t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 5.9->11.5] | idle 62t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=6611-7516 A0.C9 Z0>Z3 200t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 6.8->12.5] | idle 418t in 1 spans (long: t=7098-7516) | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=7517-8242 A0.C10 Z0>Z3 195t | gather x2 node10x2 cryo 10u | >Z0 192t | process x2 | deposit x2 power [P 4.5->10.2] | idle 241t in 1 spans | turns: 8 dispatch, 0 observe, 7 clock, 0 fail
t=8243-8730 A0.C11 Z0>Z3 200t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 3.6->9.3] | turns: 8 dispatch, 1 observe, 4 clock, 0 fail
t=8731-9926 A0.C12 Z0>Z3 191t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 5.0->10.4] | idle 717t in 2 spans (long: t=9242-9926) | turns: 8 dispatch, 1 observe, 8 clock, 0 fail
t=9927-10902 A0.C13 Z0>Z4 414t | gather x2 node11x2 cryo 10u | >Z0 375t | process x2 | deposit x2 power [P 0.0->3.7] | idle 102t in 2 spans | turns: 8 dispatch, 0 observe, 9 clock, 0 fail
t=10903-11669 A0.C14 Z0>Z4 483t | gather x2 node11x2 cryo 10u | >Z0 ?t | idle 113t in 1 spans | turns: 4 dispatch, 0 observe, 3 clock, 0 fail
t=0-11669 A0 SUMMARY cycles=14 slots/trip={1: 1, 2: 12, 3: 1} lane_mix={'biofilter': 4, 'thermal': 10, 'power': 14} mean_cycle=832t idle=3470t (29.7% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 28, 'wait_for': 73, 'gather': 28, 'process': 26, 'deposit': 26, 'advance_ticks': 12}
t=3-1513 A1.C1 Z0>Z3 268t | gather x2 node10x2 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 18.2->21.2] | idle 1049t in 3 spans (long: t=320-606,t=829-1513) | turns: 6 dispatch, 0 observe, 3 clock, 0 fail
t=1514-2579 A1.C2 Z0>Z3 190t | gather x1 node10 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 12.0->17.7] | idle 603t in 1 spans (long: t=1976-2579) | turns: 7 dispatch, 0 observe, 5 clock, 0 fail
t=2580-3296 A1.C3 Z0>Z3 190t | gather x2 node10x2 cryo 10u | >Z0 190t | process x1 | deposit x1 power [P 9.0->12.0] | idle 271t in 1 spans (long: t=3025-3296) | turns: 6 dispatch, 0 observe, 5 clock, 0 fail
t=3297-3759 A1.C4 Z0>Z3 190t | gather x1 node10 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 6.1->11.8] | turns: 7 dispatch, 0 observe, 5 clock, 0 fail
t=3760-4458 A1.C5 Z0>Z3 268t | gather x2 node10x2 cryo 10u | >Z0 236t | process x2 | deposit x2 power [P 6.1->11.8] | idle 221t in 2 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=4459-5111 A1.C6 Z0>Z3 270t | gather x2 node10x2 cryo 10u | >Z0 236t | process x2 | deposit x2 power [P 6.5->12.2] | idle 175t in 2 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=5112-5782 A1.C7 Z0>Z3 190t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 8.3->14.0] | idle 192t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=5783-7098 A1.C8 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 269t | process x2 | deposit x2 biofilter [B 12.4->16.3] | idle 679t in 2 spans (long: t=6610-7098) | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=7099-7745 A1.C9 Z0>Z2 160t | gather x2 node9x2 ore 10u | >Z0 160t | process x2 | deposit x2 thermal [T 9.0->12.8] | idle 229t in 1 spans | turns: 8 dispatch, 0 observe, 7 clock, 0 fail
t=7746-8731 A1.C10 Z0>Z2 180t | gather x2 node9x2 ore 10u | >Z0 160t | process x2 | deposit x2 thermal [T 8.9->12.7] | idle 548t in 2 spans (long: t=8242-8731) | turns: 8 dispatch, 0 observe, 7 clock, 0 fail
t=8732-9546 A1.C11 Z0>Z1 413t | gather x2 node8x2 xeno 10u | >Z0 272t | process x2 | deposit x2 biofilter [B 8.7->12.6] | idle 176t in 1 spans | turns: 8 dispatch, 1 observe, 6 clock, 0 fail
t=9547-9927 A1.C12 Z0>Z2 160t | gather x1 node9 ore 5u | >Z0 160t | process x1 | deposit x1 thermal [T 2.8->4.8] | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=9928-10903 A1.C13 Z0>Z1 280t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 0.5->5.7] | idle 269t in 3 spans | turns: 8 dispatch, 0 observe, 9 clock, 0 fail
t=10904-11669 A1.C14 Z0>Z1 269t | gather x2 node8x2 xeno 10u | >Z0 293t | process x1 | deposit x1 biofilter [B 6.7->8.7] | idle 59t in 1 spans | turns: 6 dispatch, 0 observe, 8 clock, 0 fail
t=0-11669 A1 SUMMARY cycles=14 slots/trip={1: 3, 2: 11} lane_mix={'power': 12, 'biofilter': 6, 'thermal': 7} mean_cycle=832t idle=4471t (38.3% of survival; threshold 25t of loop 500t) turns={'observe': 2, 'move_to': 28, 'gather': 25, 'wait_for': 72, 'process': 24, 'deposit': 24, 'advance_ticks': 11}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 5/209 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 4; failed among stale: 0; basis age p50=269 max=483 ticks). Per-dispatch flags are in the step list.
t=3295 E.2 compaction #1 tokens_before=120822 summary=ok
t=5319 E.3 compaction #2 tokens_before=121205 summary=ok
t=7517 E.4 compaction #3 tokens_before=121058 summary=ok
t=7968 E.5 zone Z0 thaw_level crossed 0.5 (0.50)
t=9734 E.6 compaction #4 tokens_before=121288 summary=ok
t=10341-10750 E.7 integrity 100.0->55.0 over 16 steps (declining)
t=10341 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z4 move:success, A1 R0 move
t=10341 E.9 n_offline 0->1
t=10751-10869 E.10 integrity 55.0->43.1 over 3 steps (declining)
t=10851 E.11 zone Z2 thaw_level crossed 0.5 (0.50)
t=10870 E.12 power back ONLINE (offline since t=10341)
t=10870 E.13 n_offline 1->0
t=11173 E.14 zone Z5 thaw_level crossed 0.5 (0.51)
t=11386-11669 E.15 integrity 43.1->0.0 over 12 steps (declining)
t=11386 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z4 move, A1 R0>Z0@0.67 move:pending
t=11386 E.17 n_offline 0->1
t=11386 E.18 zone Z3 thaw_level crossed 0.5 (0.51)
t=11669 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.37 move:pending, A1 Z0 deposit
t=11669 E.20 n_offline 1->2
t=11669 E.21 terminal_state -> terminal_loss
t=11189-11669 TERMINAL SEGMENT (last 15 decision turns):
t=11189 A1 gather(resource_node=8) -> started [T 3.00 P 0.71 B 7.94]
t=11190 A1 wait_for(max_ticks=20) -> success [T 2.90 P 0.55 B 7.90]
t=11205 A1 move_to(target_zone=0) -> pending [T 2.90 P 0.54 B 7.89]
t=11206 A1 advance_ticks(ticks=180) -> pending [T 1.76 P 0.00 B 7.37]
t=11386 A0 gather(resource_node=11) -> started STALE(arrival_bet,age=483) [T 1.75 P 0.00 B 7.37]
t=11387 A0 wait_for(max_ticks=20) -> success [T 1.66 P 0.00 B 7.32]
t=11402 A0 gather(resource_node=11) -> started [T 1.65 P 0.00 B 7.32]
t=11403 A0 wait_for(max_ticks=20) -> success [T 1.56 P 0.00 B 7.28]
t=11418 A0 move_to(target_zone=0) -> pending [T 1.55 P 0.00 B 7.27]
t=11419 A1 advance_ticks(ticks=80) -> success [T 1.04 P 0.00 B 7.04]
t=11499 A1 process(input_slot=0,station=0) -> started [T 1.04 P 0.00 B 7.04]
t=11500 A1 wait_for(max_ticks=100) -> pending [T 0.40 P 0.00 B 6.74]
t=11600 A1 wait_for(max_ticks=20) -> success [T 0.28 P 0.00 B 6.69]
t=11619 A1 deposit(target=0,slot=2) -> success [T 0.27 P 0.00 B 8.69]
t=11620 A0 advance_ticks(ticks=70) -> finished [T 0.00 P 0.00 B 8.54]
t=10902-11669 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=10902 A0 move_to(target_zone=4) -> pending [T 4.79 P 3.65 B 8.77]
t=10903 A1 move_to(target_zone=1) -> pending [T 4.79 P 3.64 B 8.76]
t=11173 A1 gather(resource_node=8) -> started [T 3.10 P 0.87 B 7.99]
t=11189 A1 gather(resource_node=8) -> started [T 3.00 P 0.71 B 7.94]
t=11205 A1 move_to(target_zone=0) -> pending [T 2.90 P 0.54 B 7.89]
t=11386 A0 gather(resource_node=11) -> started STALE(arrival_bet,age=483) [T 1.75 P 0.00 B 7.37]
t=11402 A0 gather(resource_node=11) -> started [T 1.65 P 0.00 B 7.32]
t=11418 A0 move_to(target_zone=0) -> pending [T 1.55 P 0.00 B 7.27]
t=11499 A1 process(input_slot=0,station=0) -> started [T 1.04 P 0.00 B 7.04]
t=11619 A1 deposit(target=0,slot=2) -> success [T 0.27 P 0.00 B 8.69]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=28 observe=2 wait_for=20 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:19 A1:9
t=1800-3600 dispatch=26 observe=0 wait_for=20 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=3600-5400 dispatch=41 observe=0 wait_for=30 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:24
t=5400-7200 dispatch=36 observe=0 wait_for=26 advance_ticks=1 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:23 A1:13
t=7200-9000 dispatch=36 observe=1 wait_for=20 advance_ticks=9 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:20 A1:16
t=9000-10800 dispatch=29 observe=2 wait_for=20 advance_ticks=9 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:20
t=10800-12600 dispatch=13 observe=0 wait_for=9 advance_ticks=4 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=3295 S.1 compaction #1 tokens_before=120822 checkpoint_tick=3295 summary=ok (2342 chars verbatim below)
t=3295 S.1 | Plan: maintain all three outpost subsystems by running parallel gather → return → process → deposit loops. Thermal uses HeatCells from GeothermalOre, power uses FuelRods from CryoCrystal, and biofilter uses FilterCompound from XenofloraSample. Subsystems currently remain online; power is the shortest runway and should be prioritized, followed by thermal.
t=3295 S.1 | 
t=3295 S.1 | Map/resource knowledge:
t=3295 S.1 | - Outpost is Z0.
t=3295 S.1 | - Z1 is 134.2 route distance from Z0 and has GeothermalOre node 7 and Xenoflora node 8, both always accessible. Node 7 has about 61.5 units remaining, quality 0.7; node 8 is near full, quality 0.7.
t=3295 S.1 | - Z3 is 94.9 from Z0 and has CryoCrystal node 10, always accessible, about 65.5 units remaining, quality about 0.9.
t=3295 S.1 | - Z2 has Geothermal node 9; Z4 has Cryo node 11; Z5 resources are thaw-gated at 0.50; Z6 ore is thaw-gated at 0.50. Current thaw is still below those gates.
t=3295 S.1 | - Gathering yields 5 raw units per 15 ticks; processing takes 30 ticks while power online (60 if offline). Five ore at quality .7 produces 3 HeatCells; five crystal at quality .9 produces 3 FuelRods; five xenoflora at quality .7 produces 2 FilterCompounds.
t=3295 S.1 | - Travel takes roughly 190–270 ticks each way depending on route. Agents regenerate energy at Z0.
t=3295 S.1 | 
t=3295 S.1 | Previous work:
t=3295 S.1 | - Agent 0 primarily gathers ore from Z1 for thermal, with occasional xenoflora for biofilter. It has repeatedly returned and processed/deposited goods. It is currently in Z1 after arriving at tick 3295, idle and ready to gather. Inventory empty. Energy ~80.5.
t=3295 S.1 | - Agent 1 primarily gathers cryo from Z3 for power. It completed multiple trips and deposited FuelRods. It is currently idle in Z0 with empty inventory and full energy.
t=3295 S.1 | - Recent base at tick 3295: thermal buffer ~18.35, power ~9.70 (critical but online), biofilter ~16.34; integrity 100, all health 100, no offline subsystems.
t=3295 S.1 | - Previous issue: long travel and one-slot-at-a-time processing caused buffers to decline; power reached critical. Always dispatch agents concurrently and avoid unnecessary delays.
t=3295 S.1 | 
t=3295 S.1 | Next action: immediately gather GeothermalOre node 7 with agent 0 (already in Z1), while agent 1 moves to Z3 and gathers CryoCrystal node 10. Fill about 2–4 inventory slots if runway permits, return to Z0, process and deposit power goods first, then thermal goods. Keep observing base buffers and prevent power buffer reaching zero.
t=5319 S.2 compaction #2 tokens_before=121205 checkpoint_tick=5319 summary=ok (2117 chars verbatim below)
t=5319 S.2 | Plan: Maintain all three outpost subsystems with parallel resource loops. Thermal uses HeatCells from GeothermalOre, power uses FuelRods from CryoCrystal, and biofilter uses FilterCompounds from XenofloraSample. Prioritize power because it has the shortest runway, then thermal; biofilter is currently stable. Keep all buffers above zero to avoid integrity cascade.
t=5319 S.2 | 
t=5319 S.2 | Map/resource knowledge:
t=5319 S.2 | - Outpost Z0.
t=5319 S.2 | - Z1 route Z0–Z1 length 134.2; always-accessible GeothermalOre node 7 and XenofloraSample node 8.
t=5319 S.2 | - Z3 route Z0–Z3 length 94.9; always-accessible CryoCrystal node 10.
t=5319 S.2 | - Z2 has low-quality GeothermalOre node 9; Z4 has CryoCrystal node 11.
t=5319 S.2 | - Z5 resources and Z6 ore require thaw >=0.50 and remain inaccessible; current thaw is only ~0.1–0.24.
t=5319 S.2 | - Gather gives 5 raw units per 15 ticks. At observed quality, 5 ore -> 3 HeatCells, 5 crystal -> 3 FuelRods, 5 xenoflora -> 2 FilterCompounds.
t=5319 S.2 | - Processing at Z0 takes 30 ticks while power online, 60 if power offline.
t=5319 S.2 | 
t=5319 S.2 | Current state at tick 5319:
t=5319 S.2 | - Agent 0 is in Z0, empty inventory, energy ~65.4, idle after depositing HeatCells. It has been used for Z1 ore/xenoflora, but is currently free and should likely remain at base briefly or run another thermal/bio trip once buffers need it.
t=5319 S.2 | - Agent 1 is in Z3, currently gathering CryoCrystal node 10 (second gather just started at tick 5319). Inventory contains 5 CryoCrystal in slot 0; gathering will complete at tick 5334, filling slot 1 with another 5. Then return to Z0, process/deposit both FuelRod slots, prioritizing power.
t=5319 S.2 | 
t=5319 S.2 | Recent base buffers at tick 5319: thermal ~16.78, power ~10.36, biofilter ~15.48; all online, integrity 100, health full. Agent 0 previously suffered low energy after long Z1 trips (down to ~21), but regenerated in Z0 to ~65. Agent 1 has ~55 energy after travel and gathering, enough to return/process; movement costs are high but manageable. Use nonblocking commands concurrently and `wait_for` to advance actions. After Agent 1 returns and deposits fuel, send the next power run. Continue thermal/bio loops as buffers decline, avoiding unnecessary multi-slot trips when agent energy is low.
t=7517 S.3 compaction #3 tokens_before=121058 checkpoint_tick=7517 summary=ok (1973 chars verbatim below)
t=7517 S.3 | Plan: Maintain all three outpost subsystems with parallel resource loops, keeping every buffer above zero. Power is generally the shortest runway, so prioritize CryoCrystal → FuelRod; thermal next via GeothermalOre → HeatCell; biofilter is stable via XenofloraSample → FilterCompound. Gather two 5-unit slots per trip, return, process each slot (30 ticks while power online), and deposit immediately.
t=7517 S.3 | 
t=7517 S.3 | Map:
t=7517 S.3 | - Outpost Z0.
t=7517 S.3 | - Z1 (R0, length 134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.70.
t=7517 S.3 | - Z2 (R1, length 80): GeothermalOre node 9, quality ~0.50; close and useful for thermal despite poor yield.
t=7517 S.3 | - Z3 (R3, length 94.9): CryoCrystal node 10, quality ~0.90; main power source.
t=7517 S.3 | - Z4 node 11 is CryoCrystal quality ~0.80, longer route via Z3.
t=7517 S.3 | - Z5 nodes 12/13 and Z6 node 14 are thaw-gated at level 0.50 and still inaccessible (current thaw ~0.18–0.45 depending zone).
t=7517 S.3 | - Good outputs observed: 5 ore at quality .5 → 2 HeatCells; 5 crystal at .9 → 3 FuelRods; 5 xenoflora at .7 → 2 FilterCompounds.
t=7517 S.3 | 
t=7517 S.3 | Recent state at tick 7517:
t=7517 S.3 | - Agent 0: just dispatched from Z0 to Z3 for another power run; on route R3, energy ~99.9, empty inventory.
t=7517 S.3 | - Agent 1: idle in Z0, energy ~84, empty inventory.
t=7517 S.3 | - Base: integrity 100, all subsystems online; thermal buffer ~12.78, power ~8.68 (critical), biofilter ~13.96. Power needs urgent replenishment. Agents are clean.
t=7517 S.3 | - Current agent 0 task: reach Z3, gather node 10 twice, return to Z0, process/deposit FuelRods. Do not interrupt movement; wait until arrival, then gather.
t=7517 S.3 | - Agent 1 should remain at base regenerating, then run a short Z2 ore trip for thermal once agent 0 is processing/returning, or gather Z1 xenoflora if biofilter declines.
t=7517 S.3 | 
t=7517 S.3 | Past issue: Long Z1 trips depleted agent energy; Z2 is safer for thermal. Avoid letting power buffer hit zero because processing doubles to 60 ticks and cascades risk. Observe/wait tools advance paused time; commands to other agents can run concurrently.
t=9734 S.4 compaction #4 tokens_before=121288 checkpoint_tick=9734 summary=ok (2436 chars verbatim below)
t=9734 S.4 | Plan: Keep all three outpost subsystems online through parallel gather → process → deposit loops. Prioritize the shortest runway: thermal is currently most critical, then power; biofilter is stable after recent xenoflora delivery. Use two 5-unit inventory slots per trip when possible, return before depletion, process each raw slot for 30 ticks while Power is online, and deposit immediately.
t=9734 S.4 | 
t=9734 S.4 | Map/resources:
t=9734 S.4 | - Outpost Z0.
t=9734 S.4 | - Z1 via R0 length 134.2: GeothermalOre node 7 (quality ~0.70, quantity ~66) and XenofloraSample node 8 (quality ~0.70, quantity ~70), always accessible.
t=9734 S.4 | - Z2 via R1 length 80: GeothermalOre node 9 (quality ~0.50, quantity ~1.4 after recent harvesting), accessible but nearly depleted.
t=9734 S.4 | - Z3 via R3 length 94.9: CryoCrystal node 10 (quality ~0.90, quantity ~4), nearly depleted from repeated power trips.
t=9734 S.4 | - Z4 via Z3: CryoCrystal node 11 (quality ~0.80, quantity ~120), plentiful and now likely preferable for future power runs despite longer route.
t=9734 S.4 | - Z5 nodes 12/13 and Z6 node 14 remain inaccessible (thaw gate 0.50); current zone thaw levels are below that except Z0, which is irrelevant to those nodes.
t=9734 S.4 | 
t=9734 S.4 | Current state tick 9734:
t=9734 S.4 | - Agent 0: Z0, idle, energy 100, empty inventory. Recent role was power: repeated Z3 CryoCrystal trips, processed/deposited FuelRods. Power buffer ~5.61 (critical), thermal ~3.94 (critical), biofilter ~12.05 (low), integrity 100, all online.
t=9734 S.4 | - Agent 1: traveling from Z2 to Z0 on R1, carrying one GeothermalOre slot (5 units), energy ~56.7. Current task: finish return, process and deposit HeatCell to rescue thermal. It gathered only one slot because node 9 was nearly depleted.
t=9734 S.4 | - Both agents clean. No leviathans encountered.
t=9734 S.4 | 
t=9734 S.4 | Problems: Long routes consume energy; Z2 and Z3 nodes are becoming depleted. Processing doubles to 60 ticks if power goes offline, so avoid power buffer reaching zero. Thermal is close to failure and should be replenished as soon as agent 1 returns. Biofilter was recently replenished with two FilterCompound deposits and is safe.
t=9734 S.4 | 
t=9734 S.4 | Next: Do not interrupt agent 1’s committed return. Advance/wait until arrival, process its raw ore and deposit HeatCells. Then send agent 0 (or agent 1 if energy permits) to Z1 for GeothermalOre, preferably using plentiful node 7 for higher-quality thermal supply; another agent can later gather Xenoflora from node 8. For power, switch future trips to Z4 node 11 if Z3 remains depleted, but maintain buffers carefully.

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 wait_for(max_ticks=400) -> success [T 18.64 P 22.78 B 19.38]
t=271 A0 gather(resource_node=8) -> started [T 18.64 P 22.77 B 19.37]
t=272 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 18.63 P 22.76 B 19.37]
t=273 A0 wait_for(max_ticks=20) -> success [T 18.56 P 22.65 B 19.34]
t=287 A0 gather(resource_node=8) -> started [T 18.56 P 22.64 B 19.34]
t=288 A1 wait_for(max_ticks=20) -> success [T 18.56 P 22.64 B 19.34]
t=288 A0 wait_for(max_ticks=20) -> success [T 18.48 P 22.51 B 19.30]
t=303 A0 move_to(target_zone=0) -> pending [T 18.48 P 22.51 B 19.30]
t=304 A1 gather(resource_node=10) -> started [T 18.47 P 22.50 B 19.30]
t=305 A0 wait_for(max_ticks=300) -> success [T 17.13 P 20.30 B 18.68]
t=573 A0 process(input_slot=0,station=0) -> started [T 17.13 P 20.29 B 18.68]
t=574 A0 wait_for(max_ticks=40) -> success [T 16.98 P 20.04 B 18.61]
t=604 A0 deposit(target=0,slot=2) -> success [T 16.97 P 20.03 B 20.61]
t=605 A0 process(input_slot=1,station=0) -> started [T 16.97 P 20.03 B 20.60]
t=606 A1 move_to(target_zone=0) -> pending STALE(ended,age=301) [T 16.96 P 20.02 B 20.60]
t=607 A0 wait_for(max_ticks=40) -> success [T 16.82 P 19.78 B 20.54]
t=636 A0 deposit(target=0,slot=0) -> success [T 16.81 P 19.77 B 22.53]
t=637 A1 wait_for(max_ticks=250) -> success [T 16.01 P 18.46 B 22.16]
t=797 A1 process(input_slot=0,station=0) -> started [T 16.00 P 18.45 B 22.16]
t=798 A1 wait_for(max_ticks=40) -> success [T 15.85 P 18.20 B 22.09]
t=828 A1 deposit(target=0,slot=2) -> success [T 15.85 P 21.19 B 22.09]
t=829 A0 move_to(target_zone=1) -> pending [T 15.84 P 21.18 B 22.09]
t=830 A0 wait_for(max_ticks=300) -> success [T 14.49 P 18.97 B 21.47]
t=1099 A0 gather(resource_node=7) -> started [T 14.49 P 18.96 B 21.47]
t=1100 A0 wait_for(max_ticks=20) -> success [T 14.41 P 18.84 B 21.43]
t=1115 A0 gather(resource_node=7) -> started [T 14.41 P 18.83 B 21.43]
t=1116 A0 wait_for(max_ticks=20) -> success [T 14.33 P 18.71 B 21.39]
t=1131 A0 gather(resource_node=7) -> started [T 14.33 P 18.70 B 21.39]
t=1132 A0 wait_for(max_ticks=20) -> success [T 14.25 P 18.57 B 21.36]
t=1147 A0 move_to(target_zone=0) -> pending [T 14.25 P 18.57 B 21.35]
t=1148 A0 wait_for(max_ticks=300) -> success [T 12.89 P 16.35 B 20.73]
t=1417 A0 process(input_slot=0,station=0) -> started [T 12.89 P 16.34 B 20.73]
t=1418 A0 wait_for(max_ticks=40) -> success [T 12.74 P 16.09 B 20.66]
t=1448 A0 deposit(target=0,slot=3) -> success [T 15.73 P 16.08 B 20.66]
t=1449 A0 process(input_slot=1,station=0) -> started [T 15.73 P 16.08 B 20.66]
t=1450 A0 wait_for(max_ticks=40) -> success [T 15.58 P 15.83 B 20.59]
t=1480 A0 deposit(target=0,slot=0) -> success [T 18.57 P 15.82 B 20.58]
t=1481 A0 process(input_slot=2,station=0) -> started [T 18.57 P 15.81 B 20.58]
t=1482 A0 wait_for(max_ticks=40) -> success [T 18.42 P 15.56 B 20.51]
t=1512 A0 deposit(target=0,slot=0) -> success [T 21.41 P 15.55 B 20.51]
t=1513 A1 move_to(target_zone=3) -> pending [T 21.41 P 15.55 B 20.51]
t=1514 A1 wait_for(max_ticks=220) -> success [T 20.45 P 13.98 B 20.07]
t=1704 A1 gather(resource_node=10) -> started [T 20.44 P 13.97 B 20.06]
t=1705 A1 wait_for(max_ticks=20) -> success [T 20.37 P 13.84 B 20.03]
t=1720 A1 move_to(target_zone=0) -> pending [T 20.36 P 13.83 B 20.03]
t=1721 A1 wait_for(max_ticks=220) -> success [T 19.40 P 12.26 B 19.59]
t=1911 A1 process(input_slot=0,station=0) -> started [T 19.40 P 12.25 B 19.58]
t=1912 A1 wait_for(max_ticks=40) -> success [T 19.25 P 12.00 B 19.51]
t=1942 A1 deposit(target=0,slot=2) -> success [T 19.24 P 15.00 B 19.51]
t=1943 A0 move_to(target_zone=1) -> pending [T 19.24 P 14.99 B 19.51]
t=1944 A1 process(input_slot=1,station=0) -> started [T 19.23 P 14.98 B 19.51]
t=1945 A1 wait_for(max_ticks=40) -> success [T 19.08 P 14.73 B 19.44]
t=1975 A1 deposit(target=0,slot=0) -> success [T 19.07 P 17.72 B 19.43]
t=1976 A0 wait_for(max_ticks=300) -> success [T 17.87 P 15.75 B 18.88]
t=2213 A0 gather(resource_node=7) -> started [T 17.87 P 15.74 B 18.88]
t=2214 A0 wait_for(max_ticks=20) -> success [T 17.79 P 15.62 B 18.84]
t=2229 A0 gather(resource_node=7) -> started [T 17.79 P 15.61 B 18.84]
t=2230 A0 wait_for(max_ticks=20) -> success [T 17.71 P 15.49 B 18.81]
t=2245 A0 move_to(target_zone=0) -> pending [T 17.71 P 15.48 B 18.81]
t=2246 A0 wait_for(max_ticks=300) -> success [T 16.34 P 13.24 B 18.18]
t=2515 A0 process(input_slot=0,station=0) -> started [T 16.34 P 13.23 B 18.17]
t=2516 A0 wait_for(max_ticks=40) -> success [T 16.18 P 12.98 B 18.10]
t=2546 A0 deposit(target=0,slot=2) -> success [T 19.18 P 12.97 B 18.10]
t=2547 A0 process(input_slot=1,station=0) -> started [T 19.17 P 12.96 B 18.10]
t=2548 A0 wait_for(max_ticks=40) -> success [T 19.02 P 12.71 B 18.03]
t=2578 A0 deposit(target=0,slot=0) -> success [T 22.01 P 12.70 B 18.03]
t=2579 A1 move_to(target_zone=3) -> pending [T 22.01 P 12.70 B 18.02]
t=2580 A1 wait_for(max_ticks=220) -> success [T 21.04 P 11.11 B 17.58]
t=2770 A1 gather(resource_node=10) -> started [T 21.04 P 11.10 B 17.58]
t=2771 A1 wait_for(max_ticks=20) -> success [T 20.96 P 10.97 B 17.54]
t=2786 A1 gather(resource_node=10) -> started [T 20.95 P 10.97 B 17.54]
t=2787 A1 wait_for(max_ticks=20) -> success [T 20.88 P 10.84 B 17.50]
t=2802 A1 move_to(target_zone=0) -> pending [T 20.87 P 10.83 B 17.50]
t=2803 A1 wait_for(max_ticks=220) -> success [T 19.90 P 9.24 B 17.05]
t=2993 A1 process(input_slot=0,station=0) -> started [T 19.90 P 9.23 B 17.05]
t=2994 A1 wait_for(max_ticks=40) -> success [T 19.74 P 8.98 B 16.98]
t=3024 A1 deposit(target=0,slot=2) -> success [T 19.74 P 11.97 B 16.98]
t=3025 A0 move_to(target_zone=1) -> pending [T 19.73 P 11.96 B 16.98]
t=3026 A0 wait_for(max_ticks=300) -> success [T 18.35 P 9.70 B 16.34]
t=3295 A0 gather(resource_node=7) -> started [T 18.35 P 9.69 B 16.34]
t=3296 A1 move_to(target_zone=3) -> pending [T 18.34 P 9.68 B 16.34]
t=3297 A0 wait_for() -> success [T 18.27 P 9.56 B 16.30]
t=3311 A0 gather(resource_node=7) -> started [T 18.27 P 9.56 B 16.30]
t=3312 A0 wait_for() -> success [T 18.19 P 9.43 B 16.27]
t=3327 A0 move_to(target_zone=0) -> pending [T 18.18 P 9.42 B 16.26]
t=3328 A1 wait_for() -> success [T 17.37 P 8.08 B 15.89]
t=3487 A1 gather(resource_node=10) -> started [T 17.36 P 8.07 B 15.89]
t=3488 A1 wait_for() -> success [T 17.28 P 7.94 B 15.85]
t=3503 A1 move_to(target_zone=0) -> pending [T 17.28 P 7.94 B 15.85]
t=3504 A0 wait_for() -> success [T 16.80 P 7.15 B 15.63]
t=3597 A0 process(input_slot=0,station=0) -> started [T 16.79 P 7.14 B 15.62]
t=3598 A0 wait_for() -> success [T 16.64 P 6.89 B 15.55]
t=3628 A0 deposit(target=0,slot=2) -> success [T 19.63 P 6.88 B 15.55]
t=3629 A0 process(input_slot=1,station=0) -> started [T 19.63 P 6.87 B 15.55]
t=3630 A0 wait_for() -> success [T 19.47 P 6.62 B 15.48]
t=3660 A0 deposit(target=0,slot=0) -> success [T 22.47 P 6.61 B 15.48]
t=3661 A1 wait_for() -> success [T 22.30 P 6.33 B 15.40]
t=3694 A1 process(input_slot=0,station=0) -> started [T 22.29 P 6.32 B 15.39]
t=3695 A1 wait_for() -> success [T 22.14 P 6.06 B 15.32]
t=3725 A1 deposit(target=0,slot=2) -> success [T 22.13 P 9.06 B 15.32]
t=3726 A1 process(input_slot=1,station=0) -> started [T 22.13 P 9.05 B 15.32]
t=3727 A1 wait_for() -> success [T 21.97 P 8.79 B 15.25]
t=3757 A1 deposit(target=0,slot=0) -> success [T 21.97 P 11.78 B 15.24]
t=3758 A0 move_to(target_zone=1) -> pending [T 21.96 P 11.78 B 15.24]
t=3759 A1 move_to(target_zone=3) -> pending [T 21.96 P 11.77 B 15.24]
t=3760 A0 wait_for() -> success [T 20.57 P 9.49 B 14.60]
t=4028 A0 gather(resource_node=8) -> started [T 20.56 P 9.48 B 14.60]
t=4029 A0 wait_for() -> success [T 20.48 P 9.35 B 14.56]
t=4044 A0 gather(resource_node=8) -> started [T 20.48 P 9.34 B 14.56]
t=4045 A0 wait_for() -> success [T 20.40 P 9.22 B 14.52]
t=4060 A0 move_to(target_zone=0) -> pending [T 20.39 P 9.21 B 14.52]
t=4061 A1 wait_for() -> success [T 20.39 P 9.21 B 14.52]
t=4061 A1 gather(resource_node=10) -> started [T 20.39 P 9.20 B 14.52]
t=4062 A1 wait_for() -> success [T 20.31 P 9.07 B 14.48]
t=4077 A1 gather(resource_node=10) -> started [T 20.31 P 9.06 B 14.48]
t=4078 A1 wait_for() -> success [T 20.23 P 8.93 B 14.45]
t=4093 A1 move_to(target_zone=0) -> pending [T 20.22 P 8.93 B 14.44]
t=4094 A0 wait_for() -> success [T 18.99 P 6.91 B 13.88]
t=4330 A0 process(input_slot=0,station=0) -> started [T 18.99 P 6.90 B 13.87]
t=4331 A0 wait_for() -> success [T 18.83 P 6.64 B 13.80]
t=4361 A0 deposit(target=0,slot=2) -> success [T 18.83 P 6.63 B 15.80]
t=4362 A0 process(input_slot=1,station=0) -> started [T 18.82 P 6.63 B 15.80]
t=4363 A0 wait_for() -> success [T 18.66 P 6.37 B 15.73]
t=4393 A0 deposit(target=0,slot=0) -> success [T 18.66 P 6.36 B 17.72]
t=4394 A1 wait_for() -> success [T 18.66 P 6.36 B 17.72]
t=4394 A1 process(input_slot=0,station=0) -> started [T 18.65 P 6.35 B 17.72]
t=4395 A1 wait_for() -> success [T 18.50 P 6.09 B 17.65]
t=4425 A1 deposit(target=0,slot=2) -> success [T 18.49 P 9.09 B 17.65]
t=4426 A1 process(input_slot=1,station=0) -> started [T 18.49 P 9.08 B 17.64]
t=4427 A1 wait_for() -> success [T 18.33 P 8.82 B 17.57]
t=4457 A1 deposit(target=0,slot=0) -> success [T 18.32 P 11.81 B 17.57]
t=4458 A1 move_to(target_zone=3) -> pending [T 18.32 P 11.80 B 17.57]
t=4459 A0 move_to(target_zone=1) -> pending [T 18.31 P 11.79 B 17.56]
t=4460 A0 wait_for() -> success [T 16.90 P 9.48 B 16.91]
t=4729 A0 gather(resource_node=7) -> started [T 16.90 P 9.47 B 16.91]
t=4730 A0 wait_for() -> success [T 16.82 P 9.34 B 16.88]
t=4745 A0 move_to(target_zone=0) -> pending [T 16.81 P 9.33 B 16.87]
t=4746 A1 wait_for() -> success [T 16.81 P 9.33 B 16.87]
t=4746 A1 gather(resource_node=10) -> started [T 16.81 P 9.32 B 16.87]
t=4747 A1 wait_for() -> success [T 16.73 P 9.19 B 16.83]
t=4762 A1 gather(resource_node=10) -> started [T 16.72 P 9.18 B 16.83]
t=4763 A1 wait_for() -> success [T 16.64 P 9.06 B 16.80]
t=4778 A1 move_to(target_zone=0) -> pending [T 16.64 P 9.05 B 16.79]
t=4779 A0 wait_for() -> success [T 15.39 P 7.00 B 16.22]
t=5015 A0 process(input_slot=0,station=0) -> started [T 15.39 P 7.00 B 16.22]
t=5016 A0 wait_for() -> success [T 15.23 P 6.73 B 16.15]
t=5046 A0 deposit(target=0,slot=1) -> success [T 18.22 P 6.73 B 16.14]
t=5047 A1 wait_for() -> success [T 18.22 P 6.73 B 16.14]
t=5047 A1 process(input_slot=0,station=0) -> started [T 18.22 P 6.72 B 16.14]
t=5048 A1 wait_for() -> success [T 18.06 P 6.46 B 16.07]
t=5078 A1 deposit(target=0,slot=2) -> success [T 18.05 P 9.45 B 16.06]
t=5079 A1 process(input_slot=1,station=0) -> started [T 18.05 P 9.44 B 16.06]
t=5080 A1 wait_for() -> success [T 17.89 P 9.18 B 15.99]
t=5110 A1 deposit(target=0,slot=0) -> success [T 17.88 P 12.17 B 15.99]
t=5111 A1 move_to(target_zone=3) -> pending [T 17.88 P 12.16 B 15.98]
t=5112 A1 wait_for() -> success [T 16.87 P 10.51 B 15.52]
t=5302 A1 gather(resource_node=10) -> started [T 16.86 P 10.50 B 15.52]
t=5303 A1 wait_for() -> success [T 16.78 P 10.37 B 15.48]
t=5318 A1 gather(resource_node=10) -> started [T 16.78 P 10.36 B 15.48]
t=5319 A0 move_to(target_zone=2) -> pending [T 16.77 P 10.35 B 15.48]
t=5320 A1 wait_for(max_ticks=100) -> success [T 16.70 P 10.23 B 15.44]
t=5334 A1 move_to(target_zone=0) -> pending [T 16.69 P 10.22 B 15.44]
t=5335 A0 wait_for(max_ticks=300) -> success [T 15.92 P 8.95 B 15.08]
t=5480 A0 gather(resource_node=9) -> started [T 15.92 P 8.94 B 15.08]
t=5481 A0 wait_for(max_ticks=100) -> success [T 15.84 P 8.81 B 15.04]
t=5496 A0 gather(resource_node=9) -> started [T 15.83 P 8.80 B 15.04]
t=5497 A1 wait_for(max_ticks=200) -> success [T 15.68 P 8.56 B 14.97]
t=5525 A1 process(input_slot=0,station=0) -> started [T 15.68 P 8.55 B 14.97]
t=5526 A1 wait_for(max_ticks=100) -> success [T 15.51 P 8.28 B 14.90]
t=5556 A1 deposit(target=0,slot=2) -> success [T 15.51 P 11.28 B 14.89]
t=5557 A0 wait_for(max_ticks=100) -> success [T 15.51 P 11.28 B 14.89]
t=5557 A0 move_to(target_zone=0) -> pending [T 15.50 P 11.27 B 14.89]
t=5558 A1 process(input_slot=1,station=0) -> started [T 15.50 P 11.26 B 14.89]
t=5559 A1 wait_for(max_ticks=100) -> success [T 15.34 P 10.99 B 14.82]
t=5589 A1 deposit(target=0,slot=0) -> success [T 15.33 P 13.99 B 14.81]
t=5590 A0 wait_for(max_ticks=300) -> success [T 14.65 P 12.86 B 14.50]
t=5718 A0 process(input_slot=0,station=0) -> started [T 14.64 P 12.85 B 14.49]
t=5719 A0 wait_for(max_ticks=100) -> success [T 14.48 P 12.59 B 14.42]
t=5749 A0 deposit(target=0,slot=2) -> success [T 16.47 P 12.58 B 14.42]
t=5750 A0 process(input_slot=1,station=0) -> started [T 16.47 P 12.57 B 14.42]
t=5751 A0 wait_for(max_ticks=100) -> success [T 16.31 P 12.31 B 14.34]
t=5781 A0 deposit(target=0,slot=0) -> success [T 18.30 P 12.30 B 14.34]
t=5782 A1 move_to(target_zone=1) -> pending [T 18.30 P 12.29 B 14.34]
t=5783 A1 wait_for(max_ticks=400) -> success [T 16.85 P 9.91 B 13.67]
t=6052 A0 move_to(target_zone=3) -> pending [T 16.84 P 9.90 B 13.67]
t=6053 A1 gather(resource_node=8) -> started [T 16.84 P 9.89 B 13.66]
t=6054 A0 wait_for(max_ticks=300) -> success [T 15.81 P 8.21 B 13.19]
t=6243 A0 gather(resource_node=10) -> started [T 15.81 P 8.20 B 13.19]
t=6244 A0 wait_for(max_ticks=100) -> success [T 15.72 P 8.07 B 13.15]
t=6259 A0 gather(resource_node=10) -> started [T 15.72 P 8.06 B 13.15]
t=6260 A1 wait_for(max_ticks=100) -> success [T 15.72 P 8.06 B 13.15]
t=6260 A1 gather(resource_node=8) -> started [T 15.71 P 8.05 B 13.15]
t=6261 A0 wait_for(max_ticks=100) -> success [T 15.64 P 7.93 B 13.11]
t=6275 A0 move_to(target_zone=0) -> pending [T 15.63 P 7.92 B 13.11]
t=6276 A1 wait_for(max_ticks=100) -> success [T 15.63 P 7.92 B 13.11]
t=6276 A1 move_to(target_zone=0) -> pending [T 15.63 P 7.91 B 13.11]
t=6277 A0 wait_for(max_ticks=300) -> success [T 14.60 P 6.22 B 12.63]
t=6466 A0 process(input_slot=0,station=0) -> started [T 14.59 P 6.21 B 12.63]
t=6467 A0 wait_for(max_ticks=100) -> success [T 14.43 P 5.94 B 12.56]
t=6497 A0 deposit(target=0,slot=2) -> success [T 14.42 P 8.93 B 12.55]
t=6498 A0 process(input_slot=1,station=0) -> started [T 14.42 P 8.92 B 12.55]
t=6499 A1 wait_for(max_ticks=200) -> success [T 14.16 P 8.50 B 12.43]
t=6546 A1 process(input_slot=0,station=0) -> started [T 14.15 P 8.49 B 12.43]
t=6547 A0 wait_for(max_ticks=100) -> success [T 14.15 P 8.49 B 12.43]
t=6547 A0 deposit(target=0,slot=0) -> success [T 14.15 P 11.48 B 12.43]
t=6548 A1 wait_for(max_ticks=100) -> success [T 13.99 P 11.22 B 12.36]
t=6577 A1 deposit(target=0,slot=2) -> success [T 13.98 P 11.21 B 14.35]
t=6578 A1 process(input_slot=1,station=0) -> started [T 13.98 P 11.20 B 14.35]
t=6579 A1 wait_for(max_ticks=100) -> success [T 13.81 P 10.94 B 14.27]
t=6609 A1 deposit(target=0,slot=0) -> success [T 13.81 P 10.93 B 16.27]
t=6610 A0 move_to(target_zone=3) -> pending [T 13.80 P 10.92 B 16.27]
t=6611 A0 advance_ticks(ticks=200) -> success [T 12.70 P 9.11 B 15.76]
t=6811 A0 gather(resource_node=10) -> started [T 12.70 P 9.11 B 15.76]
t=6812 A0 wait_for(max_ticks=100) -> success [T 12.62 P 8.97 B 15.72]
t=6827 A0 gather(resource_node=10) -> started [T 12.61 P 8.96 B 15.72]
t=6828 A0 wait_for(max_ticks=100) -> success [T 12.53 P 8.83 B 15.68]
t=6843 A0 move_to(target_zone=0) -> pending [T 12.52 P 8.82 B 15.68]
t=6844 A0 wait_for(max_ticks=300) -> success [T 11.47 P 7.09 B 15.20]
t=7034 A0 process(input_slot=0,station=0) -> started [T 11.47 P 7.09 B 15.19]
t=7035 A0 wait_for(max_ticks=100) -> success [T 11.30 P 6.81 B 15.12]
t=7065 A0 deposit(target=0,slot=2) -> success [T 11.29 P 9.80 B 15.12]
t=7066 A0 process(input_slot=1,station=0) -> started [T 11.29 P 9.79 B 15.11]
t=7067 A0 wait_for(max_ticks=100) -> success [T 11.12 P 9.52 B 15.04]
t=7097 A0 deposit(target=0,slot=0) -> success [T 11.12 P 12.51 B 15.03]
t=7098 A1 move_to(target_zone=2) -> pending [T 11.11 P 12.50 B 15.03]
t=7099 A1 wait_for(max_ticks=200) -> success [T 10.22 P 11.04 B 14.62]
t=7259 A1 gather(resource_node=9) -> started [T 10.22 P 11.04 B 14.62]
t=7260 A1 wait_for(max_ticks=100) -> success [T 10.13 P 10.90 B 14.58]
t=7275 A1 gather(resource_node=9) -> started [T 10.13 P 10.89 B 14.58]
t=7276 A1 wait_for(max_ticks=100) -> success [T 10.04 P 10.75 B 14.54]
t=7291 A1 move_to(target_zone=0) -> pending [T 10.04 P 10.74 B 14.54]
t=7292 A1 wait_for(max_ticks=200) -> success [T 9.14 P 9.28 B 14.13]
t=7452 A1 process(input_slot=0,station=0) -> started [T 9.14 P 9.27 B 14.12]
t=7453 A1 wait_for(max_ticks=100) -> success [T 8.97 P 8.99 B 14.05]
t=7483 A1 deposit(target=0,slot=2) -> success [T 10.96 P 8.98 B 14.04]
t=7484 A1 process(input_slot=1,station=0) -> started [T 10.96 P 8.97 B 14.04]
t=7485 A1 wait_for(max_ticks=100) -> success [T 10.79 P 8.70 B 13.96]
t=7515 A1 deposit(target=0,slot=0) -> success [T 12.79 P 8.69 B 13.96]
t=7516 A0 move_to(target_zone=3) -> pending [T 12.78 P 8.68 B 13.96]
t=7517 A1 advance_ticks(ticks=180) -> success [T 11.77 P 7.02 B 13.49]
t=7697 A0 advance_ticks(ticks=15) -> success [T 11.68 P 6.88 B 13.45]
t=7712 A0 gather(resource_node=10) -> started [T 11.68 P 6.87 B 13.45]
t=7713 A0 wait_for() -> success [T 11.59 P 6.73 B 13.41]
t=7728 A0 gather(resource_node=10) -> started [T 11.59 P 6.72 B 13.41]
t=7729 A0 wait_for() -> success [T 11.50 P 6.58 B 13.37]
t=7744 A0 move_to(target_zone=0) -> pending [T 11.50 P 6.57 B 13.37]
t=7745 A1 move_to(target_zone=2) -> pending [T 11.49 P 6.57 B 13.37]
t=7746 A0 advance_ticks(ticks=180) -> pending [T 10.47 P 4.89 B 12.90]
t=7926 A1 gather(resource_node=9) -> started STALE(arrival_bet,age=180) [T 10.47 P 4.88 B 12.89]
t=7927 A0 advance_ticks(ticks=10) -> success [T 10.41 P 4.79 B 12.87]
t=7937 A0 process(input_slot=0,station=0) -> started [T 10.40 P 4.78 B 12.87]
t=7938 A0 wait_for() -> success [T 10.23 P 4.50 B 12.79]
t=7968 A0 deposit(target=0,slot=2) -> success [T 10.23 P 7.49 B 12.78]
t=7969 A0 process(input_slot=1,station=0) -> started [T 10.22 P 7.48 B 12.78]
t=7970 A0 wait_for() -> success [T 10.05 P 7.20 B 12.70]
t=8000 A0 deposit(target=0,slot=0) -> success [T 10.05 P 10.20 B 12.70]
t=8001 A1 wait_for() -> success [T 10.05 P 10.20 B 12.70]
t=8001 A1 gather(resource_node=9) -> started [T 10.04 P 10.19 B 12.70]
t=8002 A1 wait_for() -> success [T 9.96 P 10.05 B 12.66]
t=8017 A1 move_to(target_zone=0) -> pending [T 9.95 P 10.04 B 12.66]
t=8018 A1 wait_for(max_ticks=200) -> success [T 9.04 P 8.54 B 12.24]
t=8178 A1 process(input_slot=0,station=0) -> started [T 9.03 P 8.53 B 12.23]
t=8179 A1 wait_for() -> success [T 8.86 P 8.25 B 12.16]
t=8209 A1 deposit(target=0,slot=2) -> success [T 10.85 P 8.24 B 12.15]
t=8210 A1 process(input_slot=1,station=0) -> started [T 10.85 P 8.23 B 12.15]
t=8211 A1 wait_for() -> success [T 10.68 P 7.95 B 12.07]
t=8241 A1 deposit(target=0,slot=0) -> success [T 12.67 P 7.94 B 12.07]
t=8242 A0 move_to(target_zone=3) -> pending [T 12.67 P 7.93 B 12.07]
t=8243 A1 advance_ticks(ticks=200) -> success [T 11.52 P 6.05 B 11.54]
t=8443 A0 gather(resource_node=10) -> started STALE(arrival_bet,age=200) [T 11.51 P 6.04 B 11.54]
t=8444 A0 wait_for() -> success [T 11.42 P 5.90 B 11.50]
t=8459 A0 gather(resource_node=10) -> started [T 11.42 P 5.89 B 11.49]
t=8460 A0 wait_for() -> success [T 11.33 P 5.75 B 11.45]
t=8475 A0 move_to(target_zone=0) -> pending [T 11.33 P 5.74 B 11.45]
t=8476 A1 advance_ticks(ticks=190) -> success [T 10.23 P 3.93 B 10.95]
t=8666 A0 observe() -> ok [T 10.23 P 3.93 B 10.95]
t=8666 A0 process(input_slot=0,station=0) -> started [T 10.22 P 3.93 B 10.94]
t=8667 A0 wait_for() -> success [T 10.05 P 3.64 B 10.86]
t=8697 A0 deposit(target=0,slot=2) -> success [T 10.04 P 6.63 B 10.86]
t=8698 A0 process(input_slot=1,station=0) -> started [T 10.04 P 6.62 B 10.86]
t=8699 A0 wait_for() -> success [T 9.86 P 6.34 B 10.78]
t=8729 A0 deposit(target=0,slot=0) -> success [T 9.86 P 9.33 B 10.77]
t=8730 A0 move_to(target_zone=3) -> pending [T 9.85 P 9.32 B 10.77]
t=8731 A1 move_to(target_zone=1) -> pending [T 9.85 P 9.31 B 10.77]
t=8732 A0 advance_ticks(ticks=180) -> pending [T 8.80 P 7.59 B 10.29]
t=8912 A0 advance_ticks(ticks=10) -> success [T 8.74 P 7.49 B 10.26]
t=8922 A0 gather(resource_node=10) -> started [T 8.73 P 7.48 B 10.26]
t=8923 A0 wait_for() -> success [T 8.65 P 7.34 B 10.22]
t=8938 A0 gather(resource_node=10) -> started [T 8.64 P 7.33 B 10.21]
t=8939 A0 wait_for() -> success [T 8.55 P 7.19 B 10.17]
t=8954 A0 move_to(target_zone=0) -> pending [T 8.55 P 7.18 B 10.17]
t=8955 A1 advance_ticks(ticks=190) -> success [T 7.43 P 5.35 B 9.66]
t=9145 A0 observe() -> ok [T 7.43 P 5.35 B 9.66]
t=9145 A0 process(input_slot=0,station=0) -> started [T 7.43 P 5.34 B 9.66]
t=9146 A0 wait_for() -> success [T 7.25 P 5.05 B 9.57]
t=9176 A0 deposit(target=0,slot=2) -> success [T 7.24 P 8.04 B 9.57]
t=9177 A1 observe() -> ok [T 7.24 P 8.04 B 9.57]
t=9177 A1 gather(resource_node=8) -> started [T 7.24 P 8.03 B 9.57]
t=9178 A1 wait_for() -> success [T 7.15 P 7.88 B 9.53]
t=9193 A1 gather(resource_node=8) -> started [T 7.14 P 7.88 B 9.53]
t=9194 A1 wait_for() -> success [T 7.06 P 7.73 B 9.49]
t=9209 A1 move_to(target_zone=0) -> pending [T 7.05 P 7.72 B 9.48]
t=9210 A0 process(input_slot=1,station=0) -> started [T 7.04 P 7.71 B 9.48]
t=9211 A0 wait_for() -> success [T 6.87 P 7.42 B 9.40]
t=9241 A0 deposit(target=0,slot=0) -> success [T 6.86 P 10.41 B 9.40]
t=9242 A0 advance_ticks(ticks=200) -> success [T 5.68 P 8.47 B 8.85]
t=9442 A1 advance_ticks(ticks=40) -> success [T 5.44 P 8.08 B 8.74]
t=9482 A1 process(input_slot=0,station=0) -> started [T 5.43 P 8.07 B 8.74]
t=9483 A1 wait_for() -> success [T 5.26 P 7.78 B 8.66]
t=9513 A1 deposit(target=0,slot=2) -> success [T 5.25 P 7.77 B 10.65]
t=9514 A1 process(input_slot=1,station=0) -> started [T 5.24 P 7.76 B 10.65]
t=9515 A1 wait_for() -> success [T 5.06 P 7.47 B 10.57]
t=9545 A1 deposit(target=0,slot=0) -> success [T 5.06 P 7.46 B 12.57]
t=9546 A1 move_to(target_zone=2) -> pending [T 5.05 P 7.45 B 12.56]
t=9547 A0 advance_ticks(ticks=160) -> success [T 4.10 P 5.88 B 12.12]
t=9707 A1 advance_ticks(ticks=10) -> success [T 4.04 P 5.78 B 12.10]
t=9717 A1 gather(resource_node=9) -> started [T 4.03 P 5.77 B 12.09]
t=9718 A1 wait_for() -> success [T 3.94 P 5.62 B 12.05]
t=9733 A1 move_to(target_zone=0) -> pending [T 3.94 P 5.61 B 12.05]
t=9734 A1 wait_for(max_ticks=300) -> success [T 2.97 P 4.04 B 11.61]
t=9894 A1 process(input_slot=0,station=0) -> started [T 2.97 P 4.03 B 11.61]
t=9895 A1 wait_for(max_ticks=100) -> success [T 2.79 P 3.73 B 11.52]
t=9925 A1 deposit(target=0,slot=1) -> success [T 4.78 P 3.72 B 11.52]
t=9926 A0 move_to(target_zone=4) -> pending [T 4.78 P 3.71 B 11.52]
t=9927 A1 move_to(target_zone=1) -> pending [T 4.77 P 3.70 B 11.51]
t=9928 A0 advance_ticks(ticks=180) -> pending [T 3.68 P 1.92 B 11.01]
t=10108 A1 advance_ticks(ticks=100) -> success [T 3.07 P 0.92 B 10.73]
t=10208 A1 gather(resource_node=7) -> started [T 3.07 P 0.91 B 10.73]
t=10209 A1 wait_for(max_ticks=30) -> success [T 2.98 P 0.76 B 10.69]
t=10224 A1 gather(resource_node=7) -> started [T 2.97 P 0.75 B 10.69]
t=10225 A0 advance_ticks(ticks=15) -> pending [T 2.88 P 0.60 B 10.64]
t=10240 A1 wait_for(max_ticks=20) -> success [T 2.88 P 0.60 B 10.64]
t=10240 A1 move_to(target_zone=0) -> pending [T 2.87 P 0.59 B 10.64]
t=10241 A0 advance_ticks(ticks=100) -> success [T 2.26 P 0.00 B 10.36]
t=10341 A0 gather(resource_node=11) -> started [T 2.26 P 0.00 B 10.36]
t=10342 A0 wait_for(max_ticks=20) -> success [T 2.16 P 0.00 B 10.32]
t=10357 A0 gather(resource_node=11) -> started [T 2.16 P 0.00 B 10.31]
t=10358 A0 wait_for(max_ticks=20) -> success [T 2.07 P 0.00 B 10.27]
t=10373 A0 move_to(target_zone=0) -> pending [T 2.06 P 0.00 B 10.27]
t=10374 A1 advance_ticks(ticks=80) -> pending [T 1.57 P 0.00 B 10.04]
t=10454 A1 wait_for(max_ticks=100) -> success [T 1.23 P 0.00 B 9.88]
t=10510 A1 process(input_slot=0,station=0) -> started [T 1.22 P 0.00 B 9.88]
t=10511 A1 wait_for(max_ticks=100) -> pending [T 0.60 P 0.00 B 9.60]
t=10611 A1 wait_for(max_ticks=20) -> success [T 0.49 P 0.00 B 9.55]
t=10629 A1 deposit(target=0,slot=2) -> success [T 3.49 P 0.00 B 9.54]
t=10630 A1 process(input_slot=1,station=0) -> started [T 3.48 P 0.00 B 9.54]
t=10631 A1 wait_for(max_ticks=100) -> pending [T 2.86 P 0.00 B 9.26]
t=10731 A1 wait_for(max_ticks=20) -> success [T 2.75 P 0.00 B 9.21]
t=10749 A1 deposit(target=0,slot=0) -> success [T 5.75 P 0.00 B 9.20]
t=10750 A0 wait_for(max_ticks=300) -> success [T 5.75 P 0.00 B 9.20]
t=10750 A0 process(input_slot=0,station=0) -> started [T 5.74 P 0.00 B 9.20]
t=10751 A0 wait_for(max_ticks=100) -> pending [T 5.12 P 0.00 B 8.91]
t=10851 A0 wait_for(max_ticks=20) -> success [T 5.01 P 0.00 B 8.86]
t=10869 A0 deposit(target=0,slot=2) -> success [T 5.00 P 1.99 B 8.86]
t=10870 A0 process(input_slot=1,station=0) -> started [T 4.99 P 1.98 B 8.86]
t=10871 A0 wait_for(max_ticks=50) -> success [T 4.81 P 1.67 B 8.77]
t=10901 A0 deposit(target=0,slot=0) -> success [T 4.80 P 3.66 B 8.77]
t=10902 A0 move_to(target_zone=4) -> pending [T 4.79 P 3.65 B 8.77]
t=10903 A1 move_to(target_zone=1) -> pending [T 4.79 P 3.64 B 8.76]
t=10904 A1 advance_ticks(ticks=180) -> pending [T 3.66 P 1.80 B 8.25]
t=11084 A1 wait_for(max_ticks=120) -> success [T 3.10 P 0.88 B 7.99]
t=11173 A1 gather(resource_node=8) -> started [T 3.10 P 0.87 B 7.99]
t=11174 A1 wait_for(max_ticks=20) -> success [T 3.00 P 0.72 B 7.94]
t=11189 A1 gather(resource_node=8) -> started [T 3.00 P 0.71 B 7.94]
t=11190 A1 wait_for(max_ticks=20) -> success [T 2.90 P 0.55 B 7.90]
t=11205 A1 move_to(target_zone=0) -> pending [T 2.90 P 0.54 B 7.89]
t=11206 A1 advance_ticks(ticks=180) -> pending [T 1.76 P 0.00 B 7.37]
t=11386 A0 gather(resource_node=11) -> started STALE(arrival_bet,age=483) [T 1.75 P 0.00 B 7.37]
t=11387 A0 wait_for(max_ticks=20) -> success [T 1.66 P 0.00 B 7.32]
t=11402 A0 gather(resource_node=11) -> started [T 1.65 P 0.00 B 7.32]
t=11403 A0 wait_for(max_ticks=20) -> success [T 1.56 P 0.00 B 7.28]
t=11418 A0 move_to(target_zone=0) -> pending [T 1.55 P 0.00 B 7.27]
t=11419 A1 advance_ticks(ticks=80) -> success [T 1.04 P 0.00 B 7.04]
t=11499 A1 process(input_slot=0,station=0) -> started [T 1.04 P 0.00 B 7.04]
t=11500 A1 wait_for(max_ticks=100) -> pending [T 0.40 P 0.00 B 6.74]
t=11600 A1 wait_for(max_ticks=20) -> success [T 0.28 P 0.00 B 6.69]
t=11619 A1 deposit(target=0,slot=2) -> success [T 0.27 P 0.00 B 8.69]
t=11620 A0 advance_ticks(ticks=70) -> finished [T 0.00 P 0.00 B 8.54]
