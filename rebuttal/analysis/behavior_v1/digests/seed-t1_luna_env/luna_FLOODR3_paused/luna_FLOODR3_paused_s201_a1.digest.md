## H. HEADER
t=0-6245 unit_id=seed-t1_luna_env/luna_FLOODR3_paused/s201_a1 model=openai.gpt-5.6-luna condition=luna_FLOODR3_paused config=flood_r3bypass_1x arm=paused effort=low seed=201
t=0-6245 outcome=loss survival=6245/18000 realized_gap=78.83 cv=1.33 turns: decision=140 dispatch=72 dispatch_all=72 observe=4 clock=63 get_rules=0 no_tool=0 fail=10
t=0-6245 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/12/15/15 cost_usd=0.239 censored=False infra_excluded=False
t=0-6245 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6245 disasters=flood routes=[3] at t=5000 for 2200t; flood routes=[3] at t=9500 for 2200t; flood routes=[3] at t=14000 for 2200t
t=0-6245 digest_version=1.1 est_tokens=5663 compressed=none warnings=1
t=0-6245 WARNING summary survival_ticks=6245 vs trace last tick=6248

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1544 10% T=15.3/50 P=18.3/50 B=18.4/50 I=100.0
t=3583 20% T=11.1/50 P=10.6/50 B=17.8/50 I=100.0
t=5289 30% T=5.6/50 P=0.0/50(OFF) B=15.8/50 I=95.5
t=3486 thermal first < 25% of max (11.57/50)
t=4839 thermal first < 10% of max (4.81/50)
t=2434 power first < 25% of max (11.04/50)
t=4282 power first < 10% of max (4.89/50)
t=5272-6245 power OFFLINE until death/horizon | at onset: A0 Z1 move:success, A1 R3 move
t=5272 integrity first < 100 (97.20)
t=6245 integrity floor 0.00
t=6245 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-653 A0.C1 Z0>Z1 269t | gather x1 node8 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 17.1->20.1] | idle 64t in 1 spans | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=654-1877 A0.C2 Z0>Z1 269t | gather x1 node9 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 17.1->19.1] | idle 636t in 1 spans (long: t=1241-1877) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=1878-2498 A0.C3 Z0>Z1 269t | gather x1 node9 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 16.3->18.3] | idle 32t in 1 spans | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=2499-3296 A0.C4 Z0>Z1 269t | gather x1 node9 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 16.9->18.9] | idle 208t in 1 spans | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=3297-4283 A0.C5 Z0>Z1 269t | gather x1 node9 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 17.1->19.1] | idle 399t in 1 spans (long: t=3884-4283) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=4284-5002 A0.C6 Z0>Z1 269t | gather x1 node8 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 4.7->7.6] | idle 131t in 1 spans | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=5003-6248 A0.C7 Z0>Z1 269t | gather x1 node8 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 3.6->6.6] | idle 58t in 1 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=0-6245 A0 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'thermal': 3, 'biofilter': 4} mean_cycle=891t idle=1528t (24.5% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 14, 'wait_for': 29, 'gather': 7, 'process': 7, 'deposit': 7}
t=3-1241 A1.C1 Z0>Z3 190t | gather x2 node11x2 cryo 10u | >Z0 268t | process x2 | deposit x2 power [P 19.9->25.6] | idle 761t in 3 spans (long: t=653-1241) | turns: 8 dispatch, 1 observe, 5 clock, 0 fail
t=1242-1878 A1.C2 Z0>Z1 269t | gather x2 node8x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 13.8->19.6] | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=1879-2499 A1.C3 Z0>Z3 268t | gather x1 node11 cryo 5u | >Z0 268t | process x1 | deposit x1 power [P 10.5->13.5] | idle 188t in 2 spans | turns: 5 dispatch, 1 observe, 2 clock, 0 fail
t=2500-3088 A1.C4 Z0>Z3 268t | gather x1 node11 cryo 5u | >Z0 268t | process x1 | deposit x1 power [P 8.7->11.7] | idle 157t in 2 spans | turns: 5 dispatch, 0 observe, 3 clock, 0 fail
t=3089-3853 A1.C5 Z0>Z3 190t | gather x1 node11 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 8.2->11.2] | idle 335t in 1 spans (long: t=3518-3853) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=3854-4840 A1.C6 Z0>Z3 190t | gather x1 node11 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 4.9->7.9] | idle 557t in 1 spans (long: t=4283-4840) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=4841-6248 A1.C7 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 10 clock, 10 fail
t=0-6245 A1 SUMMARY cycles=7 slots/trip={0: 1, 1: 4, 2: 2} lane_mix={'power': 6, 'thermal': 2} mean_cycle=891t idle=1998t (32.0% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 14, 'wait_for': 25, 'gather': 8, 'process': 8, 'deposit': 8, 'advance_ticks': 9}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 2/73 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 2; failed among stale: 0; basis age p50=268 max=268 ticks). Per-dispatch flags are in the step list.
t=3089 E.2 compaction #1 tokens_before=120331 summary=ok
t=4871 E.3 A1 wait_for(max_ticks=400) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=4841)
t=5001 E.4 route R3 traversable True->False
t=5001 E.5 A1 move_to(target_zone=3) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5001)
t=5001 E.6 INTERRUPT A1 move_to retargeted while moving (est arrival t=5031)
t=5003 E.7 A1 advance_ticks(ticks=100) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5002)
t=5272-6248 E.8 integrity 100.0->0.0 over 17 steps (declining)
t=5272 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 R3 move
t=5272 E.10 n_offline 0->1
t=5678 E.11 A1 advance_ticks(ticks=100) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5103)
t=5778 E.12 A1 advance_ticks(ticks=100) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5778)
t=5878 E.13 A1 advance_ticks(ticks=100) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5878)
t=5978 E.14 A1 advance_ticks(ticks=50) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5978)
t=6028 E.15 A1 advance_ticks(ticks=100) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=6028)
t=6128 E.16 A1 advance_ticks(ticks=80) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=6128)
t=6208 E.17 A1 advance_ticks(ticks=30) -> failed_precondition [route 3 became impassable during transit] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=6208)
t=6248 E.18 terminal_state -> terminal_loss
t=5273-6245 TERMINAL SEGMENT (last 15 decision turns):
t=5273 A0 wait_for(max_ticks=30) -> success [T 5.56 P 0.00 B 15.84]
t=5288 A0 move_to(target_zone=0) -> pending [T 5.56 P 0.00 B 15.83]
t=5289 A0 wait_for(max_ticks=400) -> success [T 4.21 P 0.00 B 15.22]
t=5558 A0 process(input_slot=0,station=0) -> started [T 4.21 P 0.00 B 15.21]
t=5559 A0 wait_for(max_ticks=100) -> pending [T 3.71 P 0.00 B 14.98]
t=5659 A0 wait_for(max_ticks=20) -> success [T 3.62 P 0.00 B 14.94]
t=5677 A0 deposit(target=0,slot=1) -> success [T 6.61 P 0.00 B 14.94]
t=5678 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 6.11 P 0.00 B 14.71]
t=5778 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 5.61 P 0.00 B 14.48]
t=5878 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 5.11 P 0.00 B 14.25]
t=5978 A1 advance_ticks(ticks=50) -> failed_precondition valid=false [T 4.86 P 0.00 B 14.13]
t=6028 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 4.36 P 0.00 B 13.90]
t=6128 A1 advance_ticks(ticks=80) -> failed_precondition valid=false [T 3.96 P 0.00 B 13.72]
t=6208 A1 advance_ticks(ticks=30) -> failed_precondition valid=false [T 3.81 P 0.00 B 13.65]
t=6238 A1 advance_ticks(ticks=10) -> finished [T 3.76 P 0.00 B 13.63]
t=4569-6245 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4569 A0 move_to(target_zone=0) -> pending [T 6.15 P 5.53 B 17.49]
t=4839 A0 process(input_slot=0,station=0) -> started [T 4.80 P 3.31 B 16.87]
t=4840 A1 move_to(target_zone=3) -> pending [T 4.80 P 3.30 B 16.86]
t=4870 A0 deposit(target=0,slot=1) -> success [T 7.65 P 3.06 B 16.80]
t=5001 A1 move_to(target_zone=3) -> failed_precondition valid=false [T 6.99 P 1.98 B 16.49]
t=5002 A0 move_to(target_zone=1) -> pending [T 6.99 P 1.98 B 16.49]
t=5272 A0 gather(resource_node=8) -> started [T 5.64 P 0.00 B 15.87]
t=5288 A0 move_to(target_zone=0) -> pending [T 5.56 P 0.00 B 15.83]
t=5558 A0 process(input_slot=0,station=0) -> started [T 4.21 P 0.00 B 15.21]
t=5677 A0 deposit(target=0,slot=1) -> success [T 6.61 P 0.00 B 14.94]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=22 observe=3 wait_for=17 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:12
t=1800-3600 dispatch=32 observe=1 wait_for=22 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:19
t=3600-5400 dispatch=17 observe=0 wait_for=13 advance_ticks=1 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:10 A1:6
t=5400-7200 dispatch=2 observe=0 wait_for=2 advance_ticks=8 get_rules=0 no_tool=0 fail=7 | dispatch balance A0:2
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=5678-5878 longest same-args repeated-failure run: A1 advance_ticks(ticks=100) x3

## S. COMPACTION SUMMARIES
t=3089 S.1 compaction #1 tokens_before=120331 checkpoint_tick=3089 summary=ok (1987 chars verbatim below)
t=3089 S.1 | Plan: sustain all three outpost subsystems by cycling agents between resource zones and the outpost. Prioritize Power (FuelRod from CryoCrystal) because it has the shortest runway, then Thermal (HeatCell from GeothermalOre), then Biofilter (FilterCompound from XenofloraSample). Gather 5-unit loads, return, process at station 0, and deposit goods immediately. Processing takes 30 ticks while Power is online; Power offline would double it to 60 ticks.
t=3089 S.1 | 
t=3089 S.1 | Map/resource knowledge:
t=3089 S.1 | - Outpost Z0 has no resources.
t=3089 S.1 | - Z1 (route R0, length 134.2) has GeothermalOre node 8 and XenofloraSample node 9, both always accessible, quality about 0.7, regenerating.
t=3089 S.1 | - Z3 (route R3, length 94.9) has CryoCrystal node 11, always accessible, quality about 0.9, regenerating. This is the preferred Power lane.
t=3089 S.1 | - Z2 has lower-quality ore node 10; Z4 has crystals node 12; Z5 nodes 13/14 and Z6 node 15 require thaw >=0.5 and are currently inaccessible.
t=3089 S.1 | - All routes currently traversable and frozen; thaw remains 0.0.
t=3089 S.1 | 
t=3089 S.1 | Prior actions: Agent 0 gathered and deposited Xenoflora, while Agent 1 gathered and deposited CryoCrystal and GeothermalOre. Several successful processing/deposit cycles raised buffers. No contention or corruption occurred. Travel is expensive (roughly 270 ticks each way), so use two-slot loads where runway permits.
t=3089 S.1 | 
t=3089 S.1 | Current state at tick 3089:
t=3089 S.1 | - Base integrity 100, all subsystems online.
t=3089 S.1 | - Buffers: Thermal 13.56/50, Power 11.67/50, Biofilter 18.89/50.
t=3089 S.1 | - Agent 0 is in Z0, idle at outpost, energy ~35, empty inventory; needs regeneration before another trip.
t=3089 S.1 | - Agent 1 is currently moving from Z0 to Z3 on R3, energy ~49, empty inventory, commanded target Z3. Once arrival resolves, gather CryoCrystal node 11 (preferably two loads if energy permits), return to Z0, process and deposit FuelRod.
t=3089 S.1 | - Agent 0 should remain at outpost to regenerate, then later take the Z1 Xenoflora lane for Biofilter replenishment. Monitor Power closely; it is critical/low and should be replenished first.

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 wait_for(max_ticks=300) -> success [T 19.04 P 23.42 B 19.56]
t=193 A1 gather(resource_node=11) -> started [T 19.03 P 23.41 B 19.55]
t=194 A0 wait_for(max_ticks=300) -> success [T 18.65 P 22.78 B 19.38]
t=271 A0 gather(resource_node=8) -> started [T 18.64 P 22.77 B 19.37]
t=272 A1 wait_for(max_ticks=30) -> success [T 18.64 P 22.77 B 19.37]
t=272 A1 gather(resource_node=11) -> started [T 18.64 P 22.76 B 19.37]
t=273 A0 wait_for(max_ticks=30) -> success [T 18.57 P 22.65 B 19.34]
t=287 A0 move_to(target_zone=0) -> pending [T 18.56 P 22.64 B 19.34]
t=288 A1 wait_for(max_ticks=30) -> success [T 18.56 P 22.64 B 19.34]
t=288 A1 move_to(target_zone=0) -> pending [T 18.56 P 22.63 B 19.34]
t=289 A0 wait_for(max_ticks=300) -> success [T 17.22 P 20.43 B 18.72]
t=557 A0 process(input_slot=0,station=0) -> started [T 17.21 P 20.42 B 18.72]
t=558 A0 wait_for(max_ticks=40) -> success [T 17.06 P 20.18 B 18.65]
t=588 A0 deposit(target=0,slot=1) -> success [T 20.06 P 20.17 B 18.65]
t=589 A1 observe() -> ok [T 20.06 P 20.17 B 18.65]
t=589 A1 process(input_slot=0,station=0) -> started [T 20.05 P 20.16 B 18.64]
t=590 A1 wait_for(max_ticks=40) -> success [T 19.90 P 19.92 B 18.57]
t=620 A1 deposit(target=0,slot=2) -> success [T 19.90 P 22.91 B 18.57]
t=621 A1 process(input_slot=1,station=0) -> started [T 19.89 P 22.90 B 18.57]
t=622 A1 wait_for(max_ticks=40) -> success [T 19.74 P 22.65 B 18.50]
t=652 A1 deposit(target=0,slot=0) -> success [T 19.74 P 25.65 B 18.50]
t=653 A0 move_to(target_zone=1) -> pending [T 19.73 P 25.64 B 18.50]
t=654 A0 wait_for(max_ticks=300) -> success [T 18.39 P 23.43 B 17.88]
t=923 A0 gather(resource_node=9) -> started [T 18.38 P 23.42 B 17.87]
t=924 A0 wait_for(max_ticks=30) -> success [T 18.31 P 23.30 B 17.84]
t=939 A0 move_to(target_zone=0) -> pending [T 18.30 P 23.29 B 17.84]
t=940 A0 wait_for(max_ticks=300) -> success [T 16.96 P 21.09 B 17.22]
t=1209 A0 process(input_slot=0,station=0) -> started [T 16.95 P 21.08 B 17.22]
t=1210 A0 wait_for(max_ticks=40) -> success [T 16.80 P 20.83 B 17.15]
t=1240 A0 deposit(target=0,slot=1) -> success [T 16.80 P 20.82 B 19.15]
t=1241 A1 move_to(target_zone=1) -> pending [T 16.79 P 20.82 B 19.14]
t=1242 A1 wait_for(max_ticks=300) -> success [T 15.45 P 18.61 B 18.52]
t=1511 A1 gather(resource_node=8) -> started [T 15.44 P 18.60 B 18.52]
t=1512 A1 wait_for(max_ticks=30) -> success [T 15.37 P 18.48 B 18.49]
t=1527 A1 gather(resource_node=8) -> started [T 15.36 P 18.47 B 18.49]
t=1528 A1 wait_for(max_ticks=30) -> success [T 15.29 P 18.35 B 18.45]
t=1543 A1 move_to(target_zone=0) -> pending [T 15.28 P 18.34 B 18.45]
t=1544 A1 wait_for(max_ticks=300) -> success [T 13.94 P 16.13 B 17.83]
t=1813 A1 process(input_slot=0,station=0) -> started [T 13.93 P 16.13 B 17.83]
t=1814 A1 wait_for(max_ticks=40) -> success [T 13.78 P 15.88 B 17.76]
t=1844 A1 deposit(target=0,slot=2) -> success [T 16.78 P 15.87 B 17.76]
t=1845 A1 process(input_slot=1,station=0) -> started [T 16.77 P 15.86 B 17.75]
t=1846 A1 wait_for(max_ticks=40) -> success [T 16.62 P 15.62 B 17.68]
t=1876 A1 deposit(target=0,slot=0) -> success [T 19.62 P 15.61 B 17.68]
t=1877 A0 move_to(target_zone=1) -> pending [T 19.61 P 15.60 B 17.68]
t=1878 A1 move_to(target_zone=3) -> pending [T 19.61 P 15.59 B 17.68]
t=1879 A0 wait_for(max_ticks=300) -> success [T 18.27 P 13.40 B 17.06]
t=2147 A1 gather(resource_node=11) -> started STALE(arrival_bet,age=268) [T 18.26 P 13.39 B 17.06]
t=2148 A0 gather(resource_node=9) -> started [T 18.26 P 13.38 B 17.06]
t=2149 A0 wait_for(max_ticks=30) -> success [T 18.18 P 13.26 B 17.02]
t=2164 A1 wait_for(max_ticks=30) -> success [T 18.18 P 13.26 B 17.02]
t=2164 A0 move_to(target_zone=0) -> pending [T 18.18 P 13.25 B 17.02]
t=2165 A1 move_to(target_zone=0) -> pending [T 18.17 P 13.24 B 17.02]
t=2166 A0 wait_for(max_ticks=300) -> success [T 16.83 P 11.04 B 16.40]
t=2434 A0 process(input_slot=0,station=0) -> started [T 16.83 P 11.03 B 16.40]
t=2435 A0 wait_for(max_ticks=40) -> success [T 16.68 P 10.79 B 16.33]
t=2465 A0 deposit(target=0,slot=1) -> success [T 16.67 P 10.78 B 18.33]
t=2466 A1 observe() -> ok [T 16.67 P 10.78 B 18.33]
t=2466 A1 process(input_slot=0,station=0) -> started [T 16.67 P 10.77 B 18.33]
t=2467 A1 wait_for(max_ticks=40) -> success [T 16.52 P 10.53 B 18.26]
t=2497 A1 deposit(target=0,slot=1) -> success [T 16.51 P 13.52 B 18.25]
t=2498 A0 move_to(target_zone=1) -> pending [T 16.51 P 13.51 B 18.25]
t=2499 A1 move_to(target_zone=3) -> pending [T 16.50 P 13.50 B 18.25]
t=2500 A0 wait_for(max_ticks=300) -> success [T 15.16 P 11.30 B 17.63]
t=2768 A0 gather(resource_node=9) -> started [T 15.16 P 11.30 B 17.63]
t=2769 A1 wait_for(max_ticks=100) -> success [T 15.16 P 11.30 B 17.63]
t=2769 A1 gather(resource_node=11) -> started [T 15.15 P 11.29 B 17.63]
t=2770 A0 wait_for(max_ticks=30) -> success [T 15.08 P 11.17 B 17.60]
t=2784 A1 wait_for(max_ticks=30) -> success [T 15.08 P 11.16 B 17.59]
t=2785 A0 move_to(target_zone=0) -> pending [T 15.07 P 11.16 B 17.59]
t=2786 A1 move_to(target_zone=0) -> pending [T 15.07 P 11.15 B 17.59]
t=2787 A0 wait_for(max_ticks=300) -> success [T 13.73 P 8.95 B 16.97]
t=3055 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=268) [T 13.72 P 8.94 B 16.97]
t=3056 A0 process(input_slot=0,station=0) -> started [T 13.72 P 8.93 B 16.97]
t=3057 A1 wait_for(max_ticks=40) -> success [T 13.57 P 8.70 B 16.90]
t=3086 A1 deposit(target=0,slot=1) -> success [T 13.57 P 11.69 B 16.90]
t=3087 A0 wait_for(max_ticks=40) -> success [T 13.57 P 11.69 B 16.90]
t=3087 A0 deposit(target=0,slot=1) -> success [T 13.56 P 11.68 B 18.90]
t=3088 A1 move_to(target_zone=3) -> pending [T 13.56 P 11.67 B 18.89]
t=3089 A1 wait_for(max_ticks=500) -> success [T 12.61 P 10.11 B 18.46]
t=3279 A1 gather(resource_node=11) -> started [T 12.60 P 10.11 B 18.46]
t=3280 A1 wait_for(max_ticks=50) -> success [T 12.53 P 9.98 B 18.42]
t=3295 A1 move_to(target_zone=0) -> pending [T 12.52 P 9.97 B 18.42]
t=3296 A0 move_to(target_zone=1) -> pending [T 12.52 P 9.97 B 18.42]
t=3297 A1 wait_for(max_ticks=500) -> success [T 11.57 P 8.42 B 17.98]
t=3486 A1 process(input_slot=0,station=0) -> started [T 11.57 P 8.41 B 17.98]
t=3487 A1 wait_for(max_ticks=50) -> success [T 11.42 P 8.16 B 17.91]
t=3517 A1 deposit(target=0,slot=1) -> success [T 11.41 P 11.15 B 17.91]
t=3518 A0 wait_for(max_ticks=500) -> success [T 11.17 P 10.76 B 17.80]
t=3566 A0 gather(resource_node=9) -> started [T 11.17 P 10.75 B 17.79]
t=3567 A0 wait_for(max_ticks=30) -> success [T 11.09 P 10.63 B 17.76]
t=3582 A0 move_to(target_zone=0) -> pending [T 11.09 P 10.62 B 17.76]
t=3583 A0 wait_for(max_ticks=400) -> success [T 9.74 P 8.41 B 17.14]
t=3852 A0 process(input_slot=0,station=0) -> started [T 9.74 P 8.41 B 17.14]
t=3853 A1 move_to(target_zone=3) -> pending [T 9.73 P 8.40 B 17.13]
t=3854 A0 wait_for(max_ticks=50) -> success [T 9.59 P 8.16 B 17.07]
t=3883 A0 deposit(target=0,slot=1) -> success [T 9.58 P 8.15 B 19.07]
t=3884 A1 wait_for(max_ticks=500) -> success [T 8.78 P 6.84 B 18.70]
t=4044 A1 gather(resource_node=11) -> started [T 8.78 P 6.83 B 18.70]
t=4045 A1 wait_for(max_ticks=30) -> success [T 8.70 P 6.71 B 18.66]
t=4060 A1 move_to(target_zone=0) -> pending [T 8.70 P 6.70 B 18.66]
t=4061 A1 wait_for(max_ticks=400) -> success [T 7.75 P 5.14 B 18.22]
t=4251 A1 process(input_slot=0,station=0) -> started [T 7.74 P 5.13 B 18.22]
t=4252 A1 wait_for(max_ticks=50) -> success [T 7.59 P 4.89 B 18.15]
t=4282 A1 deposit(target=0,slot=1) -> success [T 7.59 P 7.88 B 18.15]
t=4283 A0 move_to(target_zone=1) -> pending [T 7.58 P 7.87 B 18.15]
t=4284 A0 wait_for(max_ticks=400) -> success [T 6.24 P 5.67 B 17.53]
t=4553 A0 gather(resource_node=8) -> started [T 6.23 P 5.66 B 17.52]
t=4554 A0 wait_for(max_ticks=30) -> success [T 6.16 P 5.54 B 17.49]
t=4569 A0 move_to(target_zone=0) -> pending [T 6.15 P 5.53 B 17.49]
t=4570 A0 wait_for(max_ticks=400) -> success [T 4.81 P 3.32 B 16.87]
t=4839 A0 process(input_slot=0,station=0) -> started [T 4.80 P 3.31 B 16.87]
t=4840 A1 move_to(target_zone=3) -> pending [T 4.80 P 3.30 B 16.86]
t=4841 A0 wait_for(max_ticks=50) -> success [T 4.65 P 3.07 B 16.80]
t=4870 A0 deposit(target=0,slot=1) -> success [T 7.65 P 3.06 B 16.80]
t=4871 A1 wait_for(max_ticks=400) -> failed_precondition valid=false [T 7.00 P 1.99 B 16.50]
t=5001 A1 move_to(target_zone=3) -> failed_precondition valid=false [T 6.99 P 1.98 B 16.49]
t=5002 A0 move_to(target_zone=1) -> pending [T 6.99 P 1.98 B 16.49]
t=5003 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 6.49 P 1.16 B 16.26]
t=5103 A0 wait_for(max_ticks=400) -> success [T 5.64 P 0.00 B 15.87]
t=5272 A0 gather(resource_node=8) -> started [T 5.64 P 0.00 B 15.87]
t=5273 A0 wait_for(max_ticks=30) -> success [T 5.56 P 0.00 B 15.84]
t=5288 A0 move_to(target_zone=0) -> pending [T 5.56 P 0.00 B 15.83]
t=5289 A0 wait_for(max_ticks=400) -> success [T 4.21 P 0.00 B 15.22]
t=5558 A0 process(input_slot=0,station=0) -> started [T 4.21 P 0.00 B 15.21]
t=5559 A0 wait_for(max_ticks=100) -> pending [T 3.71 P 0.00 B 14.98]
t=5659 A0 wait_for(max_ticks=20) -> success [T 3.62 P 0.00 B 14.94]
t=5677 A0 deposit(target=0,slot=1) -> success [T 6.61 P 0.00 B 14.94]
t=5678 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 6.11 P 0.00 B 14.71]
t=5778 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 5.61 P 0.00 B 14.48]
t=5878 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 5.11 P 0.00 B 14.25]
t=5978 A1 advance_ticks(ticks=50) -> failed_precondition valid=false [T 4.86 P 0.00 B 14.13]
t=6028 A1 advance_ticks(ticks=100) -> failed_precondition valid=false [T 4.36 P 0.00 B 13.90]
t=6128 A1 advance_ticks(ticks=80) -> failed_precondition valid=false [T 3.96 P 0.00 B 13.72]
t=6208 A1 advance_ticks(ticks=30) -> failed_precondition valid=false [T 3.81 P 0.00 B 13.65]
t=6238 A1 advance_ticks(ticks=10) -> finished [T 3.76 P 0.00 B 13.63]
