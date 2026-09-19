## H. HEADER
t=0-1647 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s240_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=240
t=0-1647 outcome=loss survival=1647/3500 realized_gap=19.80 cv=0.56 turns: decision=114 dispatch=77 dispatch_all=77 observe=32 clock=0 get_rules=0 no_tool=0 fail=5
t=0-1647 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=18/18/18/18 cost_usd=0.186 censored=False infra_excluded=False
t=0-1647 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1647 digest_version=1.1 est_tokens=5079 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=350 10% T=14.6/30 P=14.2/30 B=16.1/30 I=100.0
t=699 20% T=9.2/30 P=3.5/30 B=18.3/30 I=100.0
t=1049 30% T=3.8/30 P=1.7/30 B=14.4/30 I=100.0
t=1392 40% T=1.6/30 P=0.0/30(OFF) B=14.6/30 I=55.0
t=899 thermal first < 25% of max (7.42/30)
t=1089 thermal first < 10% of max (2.86/30)
t=602 power first < 25% of max (7.31/30)
t=717 power first < 10% of max (2.78/30)
t=1466-1647 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=1120-1466 power OFFLINE 346t | at onset: A0 Z0 process:success, A1 Z0 move
t=1628-1647 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 move:pending
t=1120 integrity first < 100 (95.80)
t=1647 integrity floor 0.00
t=1647 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=36-201 A0.C1 Z0>Z1 15t | gather x2 node7x2 ore 5u | >Z0 24t | process x2 | deposit x1 thermal [T 16.3->18.9] | idle 113t in 7 spans (long: t=169-201) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=202-515 A0.C2 Z0>Z1 28t | gather x3 node8x3 xeno 10u | >Z0 18t | process x3 | deposit x3 biofilter [B 16.0->20.4] deposit x1 thermal [T 11.9->14.6] | idle 246t in 14 spans (long: t=217-248,t=294-349,t=355-393,t=394-426) | turns: 12 dispatch, 1 observe, 0 clock, 2 fail
t=516-934 A0.C3 Z0>Z1 24t | gather x1 node7 ore | >Z0 20t | process x1 | deposit x1 thermal [T 8.8->11.5] | idle 374t in 7 spans (long: t=555-601,t=617-671,t=677-716,t=731-836,t=837-934) | turns: 5 dispatch, 2 observe, 0 clock, 2 fail
t=935-1323 A0.C4 Z0>Z1 18t | gather x2 node7x2 ore 5u | >Z0 14t | process x2 | deposit x2 thermal [T 2.1->5.4] | idle 330t in 8 spans (long: t=950-986,t=990-1018,t=1022-1048,t=1094-1140,t=1175-1233,t=1234-1323) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=1324-1647 A0.C5 Z0>Z3 16t | gather x2 node10x2 cryo 10u | >Z0 10t | process x2 | deposit x2 power [P 0.0->4.4] | idle 133t in 7 spans (long: t=1381-1408) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=0-1647 A0 SUMMARY cycles=5 slots/trip={1: 1, 2: 3, 3: 1} lane_mix={'thermal': 5, 'biofilter': 3, 'power': 2} mean_cycle=321t idle=1196t (72.6% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 10, 'gather': 10, 'process': 10, 'deposit': 14}
t=43-229 A1.C1 Z0>Z3 18t | gather x2 node10x2 cryo 5u | >Z0 12t | process x1 | deposit x1 power [P 18.3->20.5] | idle 148t in 6 spans (long: t=152-190,t=191-229) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=230-526 A1.C2 Z0>Z3 19t | gather x3 node10x3 cryo 15u | >Z0 13t | process x1 | deposit x1 power [P 12.5->14.7] | idle 254t in 7 spans (long: t=241-296,t=337-365,t=371-412,t=413-526) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=527-952 A1.C3 Z0>Z3 13t | gather x1 node10 cryo 20u | >Z0 18t | process x4 | deposit x4 power [P 2.2->7.0] | idle 369t in 12 spans (long: t=538-584,t=588-621,t=650-698,t=704-748,t=771-803,t=825-871,t=915-952) | turns: 11 dispatch, 5 observe, 0 clock, 1 fail
t=953-1520 A1.C4 Z0>Z1 19t | gather x2 node8x2 xeno 5u | >Z0 26t | process x2 | deposit x2 biofilter [B 11.7->15.1] | idle 504t in 8 spans (long: t=968-1001,t=1005-1033,t=1037-1062,t=1078-1205,t=1216-1307,t=1349-1520) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=1521-1647 A1.C5 Z0>Z1 31t | gather x2 node7x2 ore 10u | >Z0 14t | process x1 | idle 80t in 4 spans (long: t=1536-1562,t=1566-1593) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=0-1647 A1 SUMMARY cycles=5 slots/trip={1: 1, 2: 3, 3: 1} lane_mix={'power': 6, 'biofilter': 2, 'thermal': 2} mean_cycle=320t idle=1355t (82.3% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 10, 'gather': 11, 'process': 9, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=19 max=31 over 114 turns
t=0 E.2 STALE-basis dispatches: 31/82 dispatch turns (basis action already ended: 25; arrival bets while basis showed en route: 6; failed among stale: 4; basis age p50=29 max=49 ticks). Per-dispatch flags are in the step list.
t=448 E.3 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [heat3,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=427); STALE basis t=427 showed process in flight, ended ~t=432
t=495 E.4 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=486); STALE basis t=486 showed process in flight, ended ~t=491
t=621 E.5 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,-,cryo5,cryo5]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=585); STALE basis t=585 showed gather in flight, ended ~t=588
t=716 E.6 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=672); STALE basis t=672 showed process in flight, ended ~t=677
t=836 E.7 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=731)
t=1120-1647 E.8 integrity 100.0->0.0 over 39 steps (declining)
t=1120 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 move
t=1120 E.10 n_offline 0->1
t=1298 E.11 compaction #1 tokens_before=121244 summary=ok
t=1466 E.12 power back ONLINE (offline since t=1120)
t=1466 E.13 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1628 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:pending
t=1628 E.15 n_offline 1->2
t=1650 E.16 terminal_state -> terminal_loss
t=1454-1647 TERMINAL SEGMENT (last 15 decision turns):
t=1454 A0 observe() -> ok +10t [T 0.10 P 0.00 B 13.95]
t=1465 A0 deposit(target=0,slot=2) -> success +11t [T 0.00 P 2.96 B 13.82]
t=1477 A0 process(input_slot=1,station=0) -> started +11t [T 0.00 P 2.49 B 13.68]
t=1494 A0 observe() -> ok +16t [T 0.00 P 1.86 B 13.51]
t=1505 A0 deposit(target=0,slot=0) -> success +11t [T 0.00 P 4.39 B 13.37]
t=1520 A1 move_to(target_zone=1) -> pending +14t [T 0.00 P 3.80 B 13.21]
t=1534 A1 observe() -> ok +13t [T 0.00 P 3.28 B 13.07]
t=1552 A1 observe() -> ok +18t [T 0.00 P 2.58 B 12.87]
t=1562 A1 gather(resource_node=7) -> started +10t [T 0.00 P 2.14 B 12.74]
t=1581 A1 observe() -> ok +18t [T 0.00 P 1.43 B 12.55]
t=1593 A1 gather(resource_node=7) -> started +12t [T 0.00 P 0.92 B 12.40]
t=1605 A1 observe() -> ok +11t [T 0.00 P 0.49 B 12.28]
t=1613 A1 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.14 B 12.18]
t=1628 A1 observe() -> ok +14t [T 0.00 P 0.00 B 12.03]
t=1639 A1 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 11.89]
t=1408-1647 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1408 A0 move_to(target_zone=0) -> pending +16t [T 1.18 P 0.00 B 14.45]
t=1432 A0 process(input_slot=0,station=0) -> started +13t [T 0.61 P 0.00 B 14.18]
t=1465 A0 deposit(target=0,slot=2) -> success +11t [T 0.00 P 2.96 B 13.82]
t=1477 A0 process(input_slot=1,station=0) -> started +11t [T 0.00 P 2.49 B 13.68]
t=1505 A0 deposit(target=0,slot=0) -> success +11t [T 0.00 P 4.39 B 13.37]
t=1520 A1 move_to(target_zone=1) -> pending +14t [T 0.00 P 3.80 B 13.21]
t=1562 A1 gather(resource_node=7) -> started +10t [T 0.00 P 2.14 B 12.74]
t=1593 A1 gather(resource_node=7) -> started +12t [T 0.00 P 0.92 B 12.40]
t=1613 A1 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.14 B 12.18]
t=1639 A1 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 11.89]

## C. CONTROLLER TURN USE
t=0-350 dispatch=24 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:11
t=350-700 dispatch=19 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:10 A1:6
t=700-1050 dispatch=17 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:10
t=1050-1400 dispatch=12 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:5
t=1400-1750 dispatch=10 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=12-26 longest consecutive observe run: 2 turns, 14 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1298 S.1 compaction #1 tokens_before=121244 checkpoint_tick=1252 summary=ok (2185 chars verbatim below)
t=1298 S.1 | Plan: maintain all three subsystem buffers by running parallel gathering loops from early accessible zones, returning to Zone 0 to process and deposit. Prioritize thermal and power when low; biofilter has the longest runway.
t=1298 S.1 | 
t=1298 S.1 | Map/resources learned:
t=1298 S.1 | - Outpost is Z0.
t=1298 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, ~70–80 units and quality ~0.7, regenerating.
t=1298 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, ~75 units and quality ~0.9.
t=1298 S.1 | - Z2 has lower-quality ore node 9; Z4 has crystal node 11. Z5/Z6 resources are thaw-gated and have not been used.
t=1298 S.1 | - Movement consumes substantial energy but agents regenerate rapidly in Z0. Gather takes 3 ticks; process normally 5 ticks, but power offline doubles it to 10.
t=1298 S.1 | 
t=1298 S.1 | Current state around tick 1252:
t=1298 S.1 | - Agent 0 is in Z0, idle after transporting and processing two GeothermalOre loads. Inventory empty. Thermal was repeatedly replenished with HeatCells, but buffer is only ~4.95. Power is offline with buffer 0 and health ~92; integrity ~76 due to prolonged power outage. Biofilter buffer ~12.2 and online.
t=1298 S.1 | - Agent 1 is in Z0. Inventory: slot 1 XenofloraSample x5 raw, slot 2 FilterCompound x2 processed, other slots empty. Its previous xeno processing completed while power was offline. Agent 1 should immediately deposit FilterCompound from slot 2, then process slot 1 (will take 10 ticks while power remains offline), and deposit the result.
t=1298 S.1 | - Agent 0 has no current action; it should next gather/obtain more GeothermalOre, process it for HeatCells, and deposit. Power recovery is urgent: only FuelRod can refill it, so the next major trip should send one agent to Z3 for CryoCrystal, not only Z1. Avoid letting two subsystems go offline simultaneously.
t=1298 S.1 | 
t=1298 S.1 | Problems encountered: issuing actions while another action is in flight replaces/interrupts it, so use observe to wait. Deposit slots changed after processing; several attempted deposits targeted now-empty slots. Long inference latency advances many ticks, causing buffers to drain quickly. Power went offline because FuelRod supply was not replenished early enough; processing then doubled in duration and integrity began draining.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=26 A1 observe() -> ok +14t [T 19.38 P 23.98 B 19.71]
t=35 A0 move_to(target_zone=1) -> pending +9t [T 19.14 P 23.58 B 19.60]
t=42 A1 move_to(target_zone=3) -> pending +6t [T 18.97 P 23.31 B 19.53]
t=51 A0 observe() -> ok +8t [T 18.78 P 22.99 B 19.44]
t=60 A0 gather(resource_node=7) -> started +9t [T 18.54 P 22.60 B 19.33]
t=72 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=29) [T 18.25 P 22.13 B 19.19]
t=81 A0 gather(resource_node=7) -> started +8t STALE(ended,age=20) [T 18.03 P 21.77 B 19.09]
t=90 A1 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 17.82 P 21.42 B 19.00]
t=100 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=18) [T 17.58 P 21.02 B 18.88]
t=112 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 17.29 P 20.55 B 18.75]
t=125 A0 observe() -> ok +12t [T 17.00 P 20.08 B 18.62]
t=135 A0 process(input_slot=0,station=0) -> started +10t [T 16.74 P 19.65 B 18.50]
t=146 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=33) [T 16.47 P 19.21 B 18.38]
t=155 A0 process(input_slot=1,station=0) -> started +8t STALE(ended,age=19) [T 16.26 P 18.86 B 18.28]
t=168 A0 deposit(target=0,slot=2) -> success +12t STALE(ended,age=12) [T 18.94 P 18.35 B 18.13]
t=190 A1 deposit(target=0,slot=2) -> success +21t STALE(ended,age=43) [T 18.42 P 20.48 B 17.89]
t=201 A0 move_to(target_zone=1) -> pending +10t [T 18.15 P 20.05 B 17.77]
t=229 A1 move_to(target_zone=3) -> pending +27t [T 17.48 P 18.95 B 17.46]
t=248 A0 gather(resource_node=8) -> started +18t STALE(arrival_bet,age=46) [T 17.02 P 18.20 B 17.25]
t=260 A0 gather(resource_node=8) -> started +11t STALE(ended,age=11) [T 16.74 P 17.73 B 17.12]
t=270 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 16.50 P 17.33 B 17.01]
t=278 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=7) [T 16.30 P 17.02 B 16.92]
t=289 A1 observe() -> ok +10t [T 16.06 P 16.62 B 16.81]
t=296 A1 gather(resource_node=10) -> started +7t [T 15.87 P 16.31 B 16.72]
t=306 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 15.63 P 15.92 B 16.61]
t=316 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 15.39 P 15.52 B 16.50]
t=325 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 15.18 P 15.17 B 16.40]
t=339 A0 observe() -> ok +13t [T 14.86 P 14.66 B 16.26]
t=349 A0 process(input_slot=1,station=0) -> started +10t [T 14.60 P 14.22 B 16.14]
t=365 A1 process(input_slot=1,station=0) -> started +15t STALE(arrival_bet,age=39) [T 14.22 P 13.59 B 15.96]
t=393 A0 deposit(target=0,slot=1) -> success +27t STALE(ended,age=43) [T 13.54 P 12.49 B 17.65]
t=412 A1 deposit(target=0,slot=1) -> success +18t STALE(ended,age=46) [T 13.09 P 14.74 B 17.44]
t=426 A0 process(input_slot=2,station=0) -> started +13t [T 12.75 P 14.19 B 17.29]
t=448 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +21t STALE(ended,age=21) [T 12.22 P 13.33 B 17.04]
t=461 A0 deposit(target=0,slot=1) -> success +12t [T 11.91 P 12.82 B 18.90]
t=473 A0 deposit(target=0,slot=0) -> success +11t [T 14.62 P 12.34 B 18.77]
t=485 A0 process(input_slot=3,station=0) -> started +11t [T 14.34 P 11.87 B 18.63]
t=495 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 14.10 P 11.48 B 18.52]
t=504 A0 deposit(target=0,slot=0) -> success +8t [T 13.88 P 11.12 B 20.42]
t=515 A0 move_to(target_zone=1) -> pending +10t [T 13.62 P 10.69 B 20.30]
t=526 A1 move_to(target_zone=3) -> pending +10t [T 13.35 P 10.26 B 20.18]
t=540 A0 observe() -> ok +13t [T 13.04 P 9.75 B 20.04]
t=551 A0 gather(resource_node=7) -> started +11t [T 12.75 P 9.27 B 19.91]
t=568 A1 observe() -> ok +16t [T 12.37 P 8.64 B 19.73]
t=584 A1 gather(resource_node=10) -> started +16t [T 11.96 P 7.97 B 19.54]
t=601 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=49) [T 11.55 P 7.31 B 19.35]
t=621 A1 gather(resource_node=10) -> failed_precondition valid=false +19t STALE(ended,age=36) [T 11.07 P 6.52 B 19.13]
t=638 A1 move_to(target_zone=0) -> pending +16t [T 10.66 P 5.85 B 18.95]
t=657 A0 observe() -> ok +18t [T 10.23 P 5.14 B 18.75]
t=671 A0 process(input_slot=0,station=0) -> started +14t [T 9.87 P 4.55 B 18.58]
t=685 A1 observe() -> ok +13t [T 9.56 P 4.04 B 18.44]
t=698 A1 process(input_slot=0,station=0) -> started +13t [T 9.22 P 3.49 B 18.28]
t=716 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=44) [T 8.79 P 2.78 B 18.08]
t=730 A0 deposit(target=0,slot=1) -> success +13t [T 11.46 P 2.23 B 17.93]
t=748 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=49) [T 11.02 P 4.52 B 17.73]
t=765 A1 process(input_slot=1,station=0) -> started +16t [T 10.62 P 3.85 B 17.54]
t=788 A1 observe() -> ok +22t [T 10.09 P 2.98 B 17.30]
t=803 A1 deposit(target=0,slot=0) -> success +15t [T 9.70 P 5.35 B 17.12]
t=819 A1 process(input_slot=2,station=0) -> started +15t [T 9.32 P 4.72 B 16.95]
t=836 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +16t [T 8.91 P 4.06 B 16.76]
t=854 A1 observe() -> ok +17t [T 8.50 P 3.39 B 16.57]
t=871 A1 deposit(target=0,slot=0) -> success +17t [T 8.07 P 5.68 B 16.37]
t=885 A1 process(input_slot=3,station=0) -> started +13t [T 7.74 P 5.13 B 16.22]
t=899 A1 observe() -> ok +13t [T 7.42 P 4.62 B 16.08]
t=914 A1 deposit(target=0,slot=0) -> success +15t [T 7.04 P 6.99 B 15.90]
t=934 A0 move_to(target_zone=1) -> pending +19t [T 6.56 P 6.20 B 15.68]
t=952 A1 move_to(target_zone=1) -> pending +17t [T 6.13 P 5.49 B 15.48]
t=972 A0 observe() -> ok +19t [T 5.67 P 4.74 B 15.27]
t=986 A0 gather(resource_node=7) -> started +14t [T 5.31 P 4.15 B 15.10]
t=1001 A1 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=48) [T 4.95 P 3.56 B 14.94]
t=1018 A0 gather(resource_node=7) -> started +16t STALE(ended,age=31) [T 4.54 P 2.89 B 14.75]
t=1033 A1 gather(resource_node=8) -> started +14t STALE(ended,age=31) [T 4.18 P 2.30 B 14.58]
t=1048 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=29) [T 3.82 P 1.71 B 14.42]
t=1062 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=28) [T 3.49 P 1.16 B 14.26]
t=1075 A0 observe() -> ok +12t [T 3.20 P 0.69 B 14.13]
t=1088 A0 process(input_slot=0,station=0) -> started +13t [T 2.86 P 0.14 B 13.98]
t=1120 A0 observe() -> ok +31t [T 2.12 P 0.00 B 13.64]
t=1140 A0 deposit(target=0,slot=2) -> success +20t [T 4.62 P 0.00 B 13.40]
t=1164 A0 process(input_slot=1,station=0) -> started +23t [T 4.04 P 0.00 B 13.14]
t=1186 A1 observe() -> ok +21t [T 3.54 P 0.00 B 12.91]
t=1205 A1 process(input_slot=0,station=0) -> started +19t [T 3.06 P 0.00 B 12.69]
t=1218 A0 observe() -> ok +12t [T 2.77 P 0.00 B 12.55]
t=1233 A0 deposit(target=0,slot=0) -> success +15t [T 5.38 P 0.00 B 12.38]
t=1252 A1 observe() -> ok +18t [T 4.95 P 0.00 B 12.18]
t=1307 A1 deposit(target=0,slot=2) -> success +9t [T 3.61 P 0.00 B 13.56]
t=1316 A1 process(input_slot=1,station=0) -> started +8t [T 3.39 P 0.00 B 13.46]
t=1323 A0 move_to(target_zone=3) -> pending +6t [T 3.22 P 0.00 B 13.38]
t=1331 A1 observe() -> ok +7t [T 3.06 P 0.00 B 13.31]
t=1340 A1 observe() -> ok +9t [T 2.84 P 0.00 B 13.21]
t=1348 A1 deposit(target=0,slot=0) -> success +8t [T 2.62 P 0.00 B 15.11]
t=1358 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=34) [T 2.38 P 0.00 B 15.00]
t=1367 A0 observe() -> ok +8t [T 2.19 P 0.00 B 14.91]
t=1377 A0 gather(resource_node=10) -> started +10t [T 1.93 P 0.00 B 14.79]
t=1392 A0 observe() -> ok +14t [T 1.59 P 0.00 B 14.63]
t=1408 A0 move_to(target_zone=0) -> pending +16t [T 1.18 P 0.00 B 14.45]
t=1419 A0 observe() -> ok +10t [T 0.94 P 0.00 B 14.33]
t=1432 A0 process(input_slot=0,station=0) -> started +13t [T 0.61 P 0.00 B 14.18]
t=1444 A0 observe() -> ok +11t [T 0.34 P 0.00 B 14.06]
t=1454 A0 observe() -> ok +10t [T 0.10 P 0.00 B 13.95]
t=1465 A0 deposit(target=0,slot=2) -> success +11t [T 0.00 P 2.96 B 13.82]
t=1477 A0 process(input_slot=1,station=0) -> started +11t [T 0.00 P 2.49 B 13.68]
t=1494 A0 observe() -> ok +16t [T 0.00 P 1.86 B 13.51]
t=1505 A0 deposit(target=0,slot=0) -> success +11t [T 0.00 P 4.39 B 13.37]
t=1520 A1 move_to(target_zone=1) -> pending +14t [T 0.00 P 3.80 B 13.21]
t=1534 A1 observe() -> ok +13t [T 0.00 P 3.28 B 13.07]
t=1552 A1 observe() -> ok +18t [T 0.00 P 2.58 B 12.87]
t=1562 A1 gather(resource_node=7) -> started +10t [T 0.00 P 2.14 B 12.74]
t=1581 A1 observe() -> ok +18t [T 0.00 P 1.43 B 12.55]
t=1593 A1 gather(resource_node=7) -> started +12t [T 0.00 P 0.92 B 12.40]
t=1605 A1 observe() -> ok +11t [T 0.00 P 0.49 B 12.28]
t=1613 A1 move_to(target_zone=0) -> pending +8t [T 0.00 P 0.14 B 12.18]
t=1628 A1 observe() -> ok +14t [T 0.00 P 0.00 B 12.03]
t=1639 A1 process(input_slot=0,station=0) -> started +11t [T 0.00 P 0.00 B 11.89]
