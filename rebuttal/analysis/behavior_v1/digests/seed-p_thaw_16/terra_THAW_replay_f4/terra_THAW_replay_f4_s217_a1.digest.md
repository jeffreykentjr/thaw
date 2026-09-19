## H. HEADER
t=0-13020 unit_id=seed-p_thaw_16/terra_THAW_replay_f4/s217_a1 model=openai.gpt-5.6-terra condition=terra_THAW_replay_f4 config=thaw_econ133_1x arm=replay 16.0Hz effort=low seed=217
t=0-13020 outcome=loss survival=13020/18000 realized_gap=49.80 cv=0.73 turns: decision=395 dispatch=252 dispatch_all=252 observe=135 clock=0 get_rules=0 no_tool=0 fail=8
t=0-13020 compactions=4 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/21/44/65 cost_usd=7.454 censored=False infra_excluded=False
t=0-13020 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-13020 thaw_rate=8.33e-06 (zones requiring thaw>=0.5: Z5,Z6)
t=0-13020 digest_version=1.1 est_tokens=13651 compressed=none warnings=0

## M. BUFFER MILESTONES
t=40 0% T=19.8/50 P=24.7/50 B=19.9/50 I=100.0
t=1769 10% T=23.1/50 P=22.4/50 B=15.9/50 I=100.0
t=3572 20% T=13.9/50 P=19.4/50 B=21.7/50 I=100.0
t=5385 30% T=16.4/50 P=15.8/50 B=23.3/50 I=100.0
t=7193 40% T=9.6/50 P=11.6/50 B=26.8/50 I=100.0
t=8913 50% T=11.8/50 P=10.6/50 B=22.3/50 I=100.0
t=10777 60% T=9.6/50 P=3.2/50 B=19.1/50 I=99.4
t=12563 70% T=2.4/50 P=0.9/50 B=19.9/50 I=9.8
t=6118 thermal first < 25% of max (12.49/50)
t=11524 thermal first < 10% of max (4.88/50)
t=4392 power first < 25% of max (12.38/50)
t=9833 power first < 10% of max (4.64/50)
t=12290-12474 thermal OFFLINE 184t | at onset: A0 Z0 deposit, A1 R0>Z0@0.85 move:pending
t=11100-11800 power OFFLINE 700t | at onset: A0 Z5 move, A1 Z0 deposit:success
t=12980-13020 power OFFLINE until death/horizon | at onset: A0 R5 move, A1 Z0 deposit:success
t=10307 integrity first < 100 (99.40)
t=13020 integrity floor 0.00
t=13020 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=82-1283 A0.C1 Z0>Z3>Z3>Z3>Z3 208t | RETARGET t=179>Z3,t=222>Z3,t=243>Z3 | gather x4 node10x4 cryo 15u | >Z0 192t | process x4 (1 stalls) | deposit x4 power [P 18.0->26.8] | idle 520t in 11 spans | turns: 21 dispatch, 1 observe, 0 clock, 2 fail
t=1284-2622 A0.C2 Z0>Z1>Z1 271t | RETARGET t=1514>Z1 | gather x4 node8x4 xeno 15u | >Z0 276t | process x4 | deposit x4 biofilter [B 15.1->22.0] | idle 570t in 11 spans | turns: 18 dispatch, 0 observe, 0 clock, 0 fail
t=2623-4120 A0.C3 Z0>Z1 271t | gather x4 node8x4 xeno 20u | >Z0 287t | process x4 | deposit x4 biofilter [B 20.1->26.4] | idle 673t in 8 spans | turns: 14 dispatch, 11 observe, 0 clock, 1 fail
t=4121-5356 A0.C4 Z0>Z3 216t | gather x4 node10x4 cryo 20u | >Z0 208t | process x4 | deposit x4 power [P 8.5->16.2] | idle 569t in 9 spans | turns: 14 dispatch, 6 observe, 0 clock, 1 fail
t=5357-6629 A0.C5 Z0>Z3 196t | gather x4 node10x4 cryo 15u | >Z0 208t | process x4 | deposit x4 power [P 9.3->17.4] | idle 675t in 13 spans | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=6630-8042 A0.C6 Z0>Z3 198t | gather x4 node10x4 cryo 15u | >Z0 295t | process x4 | deposit x4 power [P 7.6->16.3] | idle 815t in 13 spans | turns: 14 dispatch, 12 observe, 0 clock, 0 fail
t=8043-9072 A0.C7 Z0>Z3 209t | gather x2 node10x2 cryo 10u | >Z0 210t | process x2 | deposit x2 power [P 8.6->12.3] | idle 528t in 7 spans | turns: 8 dispatch, 7 observe, 0 clock, 0 fail
t=9073-10663 A0.C8 Z0>Z4 390t | gather x4 node11x4 cryo 20u | >Z0 380t | process x4 | deposit x4 power [P 0.1->4.9] | idle 634t in 13 spans | turns: 14 dispatch, 12 observe, 0 clock, 0 fail
t=10664-12809 A0.C9 Z0>Z5 212t | gather x4 node13x4 cryo 20u | >Z0 221t | process x4 | deposit x4 power [P 0.0->3.0] | idle 1552t in 13 spans (long: t=10844-11162,t=12228-12514) | turns: 14 dispatch, 12 observe, 0 clock, 0 fail
t=12810-13020 A0.C10 Z0>Z5 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-13020 A0 SUMMARY cycles=10 slots/trip={0: 1, 2: 1, 4: 8} lane_mix={'power': 26, 'biofilter': 8} mean_cycle=1293t idle=6536t (50.2% of survival; threshold 25t of loop 500t) turns={'observe': 71, 'move_to': 30, 'gather': 36, 'process': 35, 'deposit': 35}
t=97-1486 A1.C1 Z0>Z1>Z1>Z1>Z1>Z1>Z1 277t | RETARGET t=149>Z1,t=200>Z1,t=268>Z1,t=320>Z1,t=374>Z1 | gather x4 node7x4 ore 15u | >Z0 294t | process x4 | deposit x4 thermal [T 15.0->24.7] | idle 546t in 12 spans | turns: 22 dispatch, 0 observe, 0 clock, 2 fail
t=1487-2819 A1.C2 Z0>Z3>Z3 282t | RETARGET t=1738>Z3 | gather x4 node10x4 cryo 15u | >Z0 197t | process x4 | deposit x4 power [P 17.7->25.8] | idle 637t in 9 spans | turns: 17 dispatch, 2 observe, 0 clock, 2 fail
t=2820-4391 A1.C3 Z0>Z1 293t | gather x4 node7x4 ore 20u | >Z0 288t | process x4 | deposit x4 thermal [T 13.3->22.0] | idle 822t in 11 spans | turns: 14 dispatch, 10 observe, 0 clock, 0 fail
t=4392-5909 A1.C4 Z0>Z1 268t | gather x4 node8x4 xeno 20u | >Z0 275t | process x4 | deposit x4 biofilter [B 23.0->30.1] | idle 764t in 13 spans | turns: 14 dispatch, 14 observe, 0 clock, 0 fail
t=5910-7610 A1.C5 Z0>Z1 287t | gather x4 node7x4 ore 15u | >Z0 290t | process x4 | deposit x4 thermal [T 7.4->16.4] | idle 969t in 14 spans | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=7611-9427 A1.C6 Z0>Z1 282t | gather x4 node7x4 ore 20u | >Z0 288t | process x4 | deposit x4 thermal [T 9.8->18.1] | idle 1085t in 14 spans | turns: 14 dispatch, 14 observe, 0 clock, 0 fail
t=9428-11188 A1.C7 Z0>Z1 296t | gather x4 node8x4 xeno 20u | >Z0 268t | process x4 | deposit x4 biofilter [B 17.4->24.1] | idle 1029t in 14 spans | turns: 14 dispatch, 10 observe, 0 clock, 0 fail
t=11189-13020 A1.C8 Z0>Z1 276t | gather x3 node7x3 ore 10u | >Z0 297t | process x3 | deposit x3 thermal [T 0.0->5.7] | idle 1108t in 10 spans | turns: 11 dispatch, 7 observe, 0 clock, 0 fail
t=0-13020 A1 SUMMARY cycles=8 slots/trip={3: 1, 4: 7} lane_mix={'thermal': 19, 'power': 4, 'biofilter': 8} mean_cycle=1614t idle=6960t (53.5% of survival; threshold 25t of loop 500t) turns={'observe': 64, 'move_to': 27, 'gather': 33, 'process': 31, 'deposit': 33}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=28 p90=43 max=95 over 395 turns
t=0 E.2 STALE-basis dispatches: 75/260 dispatch turns (basis action already ended: 63; arrival bets while basis showed en route: 12; failed among stale: 6; basis age p50=59 max=401 ticks). Per-dispatch flags are in the step list.
t=148 E.3 INTERRUPT A1 move_to retargeted while moving (est arrival t=366)
t=178 E.4 INTERRUPT A0 move_to retargeted while moving (est arrival t=272)
t=199 E.5 INTERRUPT A1 move_to retargeted while moving (est arrival t=417)
t=221-242 E.6 INTERRUPT A0 move_to retargeted while moving x2 (consecutive; first step 8)
t=267-373 E.7 INTERRUPT A1 move_to retargeted while moving x3 (consecutive; first step 10)
t=625-697 E.8 INTERRUPT A0 move_to retargeted while moving x4 (consecutive; first step 23)
t=725-852 E.9 INTERRUPT A1 move_to retargeted while moving x3 (consecutive; first step 27)
t=748 E.10 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=698); STALE basis t=698 showed move in flight, ended ~t=744
t=1201 E.11 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1126); STALE basis t=1126 showed process in flight, ended ~t=1156
t=1338 E.12 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1175); STALE basis t=1175 showed process in flight, ended ~t=1205
t=1433 E.13 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1402); STALE basis t=1402 showed process in flight, ended ~t=1432
t=1513-1989 E.14 INTERRUPT A0 move_to retargeted while moving x3 (consecutive; first step 52)
t=1655 E.15 A1 gather(resource_node=10) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R3; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1487)
t=1708 E.16 A1 gather(resource_node=10) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R3; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1656)
t=2016 E.17 INTERRUPT A1 move_to retargeted while moving (est arrival t=2103)
t=2044 E.18 INTERRUPT A0 move_to retargeted while moving (est arrival t=2071)
t=2109 E.19 INTERRUPT A1 move_to retargeted while moving (est arrival t=2206)
t=2589 E.20 compaction #1 tokens_before=120145 summary=ok
t=3003 E.21 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=2986); STALE basis t=2986 showed gather in flight, ended ~t=3001
t=4499 E.22 A0 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=4473); STALE basis t=4473 showed gather in flight, ended ~t=4488
t=5094 E.23 compaction #2 tokens_before=121320 summary=ok
t=7559 E.24 compaction #3 tokens_before=121242 summary=ok
t=7986 E.25 zone Z0 thaw_level crossed 0.5 (0.50)
t=8421 E.26 node 10 (cryo, Z3) depleted to 0.0
t=9833 E.27 node 10 regenerated to 5.1
t=10180 E.28 compaction #4 tokens_before=120729 summary=ok
t=10307 E.29 integrity 100.0->99.4 over 1 steps (declining)
t=10803 E.30 zone Z2 thaw_level crossed 0.5 (0.50)
t=11100-11800 E.31 integrity 99.4->28.9 over 20 steps (declining)
t=11100 E.32 power OFFLINE (buffer 0.00) | agents: A0 Z5 move, A1 Z0 deposit:success
t=11100 E.33 n_offline 0->1
t=11128 E.34 zone Z5 thaw_level crossed 0.5 (0.50)
t=11275 E.35 zone Z3 thaw_level crossed 0.5 (0.50)
t=11800 E.36 power back ONLINE (offline since t=11100)
t=11800 E.37 n_offline 1->0
t=12290-12474 E.38 integrity 28.9->9.8 over 6 steps (declining)
t=12290 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R0>Z0@0.85 move:pending
t=12290 E.40 n_offline 0->1
t=12398 E.41 zone Z1 thaw_level crossed 0.5 (0.50)
t=12474 E.42 thermal back ONLINE (offline since t=12290)
t=12474 E.43 n_offline 1->0
t=12665 E.44 integrity 9.8->7.9 over 1 steps (declining)
t=12980-13020 E.45 integrity 7.9->0.0 over 2 steps (declining)
t=12980 E.46 power OFFLINE (buffer 0.00) | agents: A0 R5 move, A1 Z0 deposit:success
t=12980 E.47 n_offline 0->1
t=13029 E.48 terminal_state -> terminal_loss
t=12327-13020 TERMINAL SEGMENT (last 15 decision turns):
t=12327 A1 observe() -> ok +37t [T 0.00 P 3.41 B 20.59]
t=12359 A1 observe() -> ok +32t [T 0.00 P 3.07 B 20.50]
t=12397 A1 process(input_slot=0,station=0) -> started +38t [T 0.00 P 2.65 B 20.38]
t=12445 A1 observe() -> ok +47t [T 0.00 P 2.15 B 20.24]
t=12473 A1 deposit(target=0,slot=3) -> success +28t [T 2.99 P 1.84 B 20.15]
t=12514 A0 process(input_slot=3,station=0) -> started +40t [T 2.73 P 1.40 B 20.03]
t=12562 A1 process(input_slot=1,station=0) -> started +47t [T 2.41 P 0.89 B 19.88]
t=12606 A0 observe() -> ok +43t [T 2.13 P 0.42 B 19.75]
t=12664 A0 deposit(target=0,slot=0) -> success +58t [T 1.74 P 2.99 B 19.58]
t=12705 A1 observe() -> ok +40t [T 1.48 P 2.56 B 19.45]
t=12734 A1 deposit(target=0,slot=0) -> success +29t [T 4.28 P 2.24 B 19.36]
t=12809 A0 move_to(target_zone=5) -> pending +74t [T 3.79 P 1.43 B 19.14]
t=12839 A1 process(input_slot=2,station=0) -> started +29t [T 3.59 P 1.10 B 19.05]
t=12924 A1 observe() -> ok +84t [T 3.04 P 0.19 B 18.79]
t=12979 A1 deposit(target=0,slot=0) -> success +55t [T 5.67 P 0.00 B 18.62]
t=12227-13020 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=12227 A0 deposit(target=0,slot=0) -> success +41t [T 0.36 P 4.46 B 20.89]
t=12397 A1 process(input_slot=0,station=0) -> started +38t [T 0.00 P 2.65 B 20.38]
t=12473 A1 deposit(target=0,slot=3) -> success +28t [T 2.99 P 1.84 B 20.15]
t=12514 A0 process(input_slot=3,station=0) -> started +40t [T 2.73 P 1.40 B 20.03]
t=12562 A1 process(input_slot=1,station=0) -> started +47t [T 2.41 P 0.89 B 19.88]
t=12664 A0 deposit(target=0,slot=0) -> success +58t [T 1.74 P 2.99 B 19.58]
t=12734 A1 deposit(target=0,slot=0) -> success +29t [T 4.28 P 2.24 B 19.36]
t=12809 A0 move_to(target_zone=5) -> pending +74t [T 3.79 P 1.43 B 19.14]
t=12839 A1 process(input_slot=2,station=0) -> started +29t [T 3.59 P 1.10 B 19.05]
t=12979 A1 deposit(target=0,slot=0) -> success +55t [T 5.67 P 0.00 B 18.62]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=58 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=6 | dispatch balance A0:28 A1:24
t=1800-3600 dispatch=43 observe=17 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:20 A1:22
t=3600-5400 dispatch=34 observe=19 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:20 A1:13
t=5400-7200 dispatch=35 observe=26 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:18 A1:17
t=7200-9000 dispatch=30 observe=24 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:14
t=9000-10800 dispatch=30 observe=23 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:14
t=10800-12600 dispatch=25 observe=20 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:13
t=12600-14400 dispatch=5 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:3
t=6684-6828 longest consecutive observe run: 6 turns, 144 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2589 S.1 compaction #1 tokens_before=120145 checkpoint_tick=2430 summary=ok (2458 chars verbatim below)
t=2589 S.1 | Two-agent endurance plan: maintain parallel supply lanes, with Agent 0 primarily biofilter/Xenoflora and Agent 1 primarily power/CryoCrystal; thermal is covered intermittently by ore runs when needed. Avoid sending gather while an agent is still on-route: it fails and may halt movement, so verify arrival through movement result/location first.
t=2589 S.1 | 
t=2589 S.1 | Current tick 2430. Base all online, integrity 100. Buffers: Thermal 19.77, Power 19.95, Biofilter 20.38. All health 100. Drain rates are low but rise over episode; continue replenishing before buffers approach zero.
t=2589 S.1 | 
t=2589 S.1 | Agent 0: at outpost Z0, energy 100, inventory has FilterCompound x2 in slot 0 (slot 1 was just deposited successfully; slots 2/3 empty). Last action was deposit. Deposit slot 0 next to bring biofilter to ~22, then Agent 0 is free. Agent 0 completed a full Z1 Xenoflora run: 4 raw slots yielded 2 FilterCompound each due to quality .7. It processed/deposited three of four outputs; the remaining slot 0 should be deposited now. Afterwards likely send Agent 0 to Z1 again for Xenoflora or keep it at outpost for processing support.
t=2589 S.1 | 
t=2589 S.1 | Agent 1: at Z0, energy ~99.8, currently processing CryoCrystal in slot 2 (started tick 2399, normal 30 ticks; should have finished around 2429 but observation at 2430 said action process). Inventory before processing: slot 1 FuelRod x3 (un-deposited), slots 2 and 3 CryoCrystal raw x5 each; slot 0 was deposited earlier. Agent 1 returned from a full Z3 Cryo run. Once current processing finishes, deposit slot 1 FuelRod and process/deposit slot 2, then slot 3. Keep power up.
t=2589 S.1 | 
t=2589 S.1 | Map/resources:
t=2589 S.1 | - Z1 adjacent to outpost via R0 length 134.2; GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7. Xenoflora currently ~63 units and ore ~66, regenerating. Roundtrip is expensive (~536 movement ticks).
t=2589 S.1 | - Z3 via R3 length 94.9; Cryo node 10 always accessible, quality ~0.9, currently ~48 units after two 20-unit trips.
t=2589 S.1 | - Z2 ore quality ~0.5; Z4 crystal quality ~0.8. Z5/Z6 gated thaw .5, not near unlock.
t=2589 S.1 | - Processing station ID is 0, not 1. Process duration 30 while power online. Outputs: x5 raw quality .9 crystal -> 3 FuelRod; x5 quality .7 Xeno -> 2 FilterCompound; x5 quality .7 ore -> 3 HeatCell.
t=2589 S.1 | 
t=2589 S.1 | Prior runs: first Agent 0 harvested Z3 crystal then Agent 1 Z1 ore; later swapped. Thermal was replenished from four ore slots. All goods are deposited one slot at a time. Use full 4-slot harvest loads unless a buffer runway becomes tight.
t=5094 S.2 compaction #2 tokens_before=121320 checkpoint_tick=4970 summary=ok (2552 chars verbatim below)
t=5094 S.2 | Current tick 4970. Base integrity 100; all systems online. Buffers: Thermal 18.63, Power 10.39 (priority/low), Biofilter 24.33. No fauna/corruption issues so far. Power is now the shortest-runway priority; Agent 0 has two more processed-power slots pending as raw Cryo.
t=5094 S.2 | 
t=5094 S.2 | Agent 0: Z0, energy 100, inventory: slot0 FuelRod x3, slots2 and3 CryoCrystal raw x5 quality .9, slots1 empty. Last action was successful process, finishing tick4936. Immediately deposit slot0 to raise Power by 3; then process slot2 (station 0), deposit its FuelRod; then process/deposit slot3. This restores power substantially. Agent 0’s current role should remain Cryo/power, likely return to Z3 after clearing load.
t=5094 S.2 | 
t=5094 S.2 | Agent 1: Z1, energy ~78.6, inventory is likely 4 Xenoflora raw slots by now: it had slots0-2 x5 quality .7, and began the fourth gather at tick4941, due by4956. It should be full and ready to return Z0. Don’t issue move until verifying its current gather completed (Observe first); then move_to Z0. At base, process/deposit its four Xenoflora slots, yielding 2 FilterCompound each (quality .7); biofilter currently has sufficient buffer, so this can be done after power restoration. Agent 1’s role is biofilter/Xeno.
t=5094 S.2 | 
t=5094 S.2 | Map: Z0 outpost. Z1 via R0 length134.2 contains GeothermalOre node7 and Xenoflora node8, q≈.7. Z3 via R3 length94.9 contains CryoCrystal node10 q≈.9. Z2 ore q≈.5. Z4 crystal q≈.8. Z5 Xeno+crystal and Z6 ore are thaw-gated at .5; current thaw levels only ~.1, so unavailable. Z1 xeno currently depleted to ~32 and regenerates; Z3 crystal was depleted to ~37 then regenerating. Full 4-slot loads are still good; avoid trying a fifth gather (it gives inventory-full failure).
t=5094 S.2 | 
t=5094 S.2 | Important mechanics/operational lesson: gathers/processes are nonblocking but issuing another action before completion replaces/cancels it. Use Observe to verify completion if remaining duration could still exist. Calling gather while on a route fails and can halt travel, so wait until `IN ZONE`. Movement auto-continues once dispatched. Processing station ID=0. Deposits instant. Raw 5 at q.9 crystal => 3 FuelRod; raw 5 at q.7 Xeno or ore => 2 FilterCompound or 3 HeatCell respectively.
t=5094 S.2 | 
t=5094 S.2 | Plan next:
t=5094 S.2 | 1) Deposit Agent0 FuelRod and process/deposit remaining two crystal slots sequentially, prioritizing Power.
t=5094 S.2 | 2) Verify Agent1 fourth Xeno completion, return it from Z1; process/deposit Xeno at Z0.
t=5094 S.2 | 3) Send Agent0 back Z3 for full Cryo load once clear. Thermal is ~19 and Biofilter ~24, so power runs dominate, with occasional ore/Xeno lanes when their buffers decline.
t=7559 S.3 compaction #3 tokens_before=121242 checkpoint_tick=7409 summary=ok (2507 chars verbatim below)
t=7559 S.3 | Tick 7409, integrity 100, all subsystems online. Buffers: Thermal 14.38, Power 9.67 (critical; priority), Biofilter 26.24. No fauna, corruption, or integrity damage so far. Thaw is progressing but Z5/Z6 remain gated (<0.5).
t=7559 S.3 | 
t=7559 S.3 | Agent 0 is the power/Cryo role. It is returning from Z3 to Z0 on route R3, 67.5% complete, with a full inventory of four CryoCrystal slots (each 5 units, q .9). Energy 75.6. It should arrive around tick 7470. Immediately process/deposit all four crystal slots sequentially at station 0; each gives 3 FuelRod. Power currently has only ~9.7 but safely lasts long enough. Do not interrupt the ongoing movement. After clearing, reassess power and send it back for Cryo. Z3 Cryo node 10 is heavily depleted (~5.6 remaining, regenerates .0036/tick), so likely switch Agent0’s power lane to Z4 (node 11, q≈.8, plentiful ~120) once current load is processed; route path is Z0->Z3->Z4, substantially farther. Z3 can regenerate while away.
t=7559 S.3 | 
t=7559 S.3 | Agent 1 is thermal/ore role, currently Z0 energy 100, processing its final ore raw slot (slot3) that began tick7376 and completes tick7406, so it should already be complete now. Inventory likely slot0 HeatCell x3 (from q .7 ore), slot3 should have become HeatCell x3. It processed/deposited earlier three q.7 ore slots in the current load; deposits were x3 each. First observe Agent1, then deposit completed HeatCell and continue as needed. Thermal now ~14.4, so after final deposit should be ~17; Agent1 can return to Z1 for full ore load afterward. Z1 ore node7 has recovered to ~41, q .7. It should gather four slots, return, process/deposit. This yields 3 HeatCell per 5-unit q.7 ore. Z1 Xeno node8 has ~41 q .7; biofilter is currently adequate but rotate to xeno only when Biofilter becomes a more pressing runway.
t=7559 S.3 | 
t=7559 S.3 | Operational rules: Nonblocking actions are canceled/replaced by issuing a new non-observe command. Observe is safe for waiting. Never issue gather while on a route. Gather/process need completion verification when timing unclear. Deposits instant. Processing station ID 0. Processed item usually appears in slot0/replaces input as appropriate; inspect slots. Movement auto-continues.
t=7559 S.3 | 
t=7559 S.3 | Map: Z0 outpost; Z1 R0 length134 contains ore7/xeno8; Z3 R3 length94.9 Cryo10; Z4 via Z3 contains abundant Cryo11 q≈.8. Z2 ore9 q=.5 (poor). Z5 resources and Z6 high-q ore still inaccessible until .5 thaw. Thermal drain .005, power .0082, bio .0023 (increase over episode). Keep all systems online; power is current priority once Agent0 arrives.
t=10180 S.4 compaction #4 tokens_before=120729 checkpoint_tick=10027 summary=ok (2745 chars verbatim below)
t=10180 S.4 | Tick 10027. Integrity 100, all systems online, no corruption/fauna. Buffers: Thermal 14.17, Power 2.72 (very critical but Agent0 has full crystals en route), Biofilter 19.24. Drain has increased; power will likely go offline briefly before Agent0 arrives, which only doubles processing to 60 ticks. Avoid panic/canceling movement.
t=10180 S.4 | 
t=10180 S.4 | Agent0 is the power role. It made the long trip to Z4 and collected four full CryoCrystal slots, each 5 units q=.8 (each processes to 2 FuelRod). It is currently returning toward Z0 on route R3, having already crossed R4 from Z4 to Z3; energy ~57.7 and movement remains in flight. It should arrive Z0 around tick 10205 with enough energy. Immediately process/deposit all four slots sequentially at station 0. Because power will probably be offline by then, each processing takes 60 ticks until first FuelRod deposit restores power; deposit the first output immediately. This load yields 8 FuelRod total, enough to stabilize power temporarily. After that, do not send Agent0 to depleted Z3; Z4 is the power source, and round trip is feasible (it arrived at Z4 with ~73 energy and return is only ~54 movement energy). It needs recharge at Z0 between runs.
t=10180 S.4 | 
t=10180 S.4 | Agent1 is currently at Z1 collecting Xenoflora for biofilter. It has three completed slots of 5 q=.7 Xeno; its fourth gather (node8) began tick10027 and completes ~10042. Then immediately move back to Z0 with all four slots. Each xeno slot yields 2 FilterCompound, 8 total. Process/deposit after Agent0’s urgent first crystal output, so don’t contend with timing/priority if power is offline. Biofilter is safe for now. After xeno load, Agent1 should resume GeothermalOre at Z1 to maintain thermal (ore node7 is ~29 and recovering; q .7, each slot yields 3 HeatCells). Thermal buffer is adequate.
t=10180 S.4 | 
t=10180 S.4 | Map/resources: Z1 has ore7 and xeno8 both q~.7; Z3 crystal10 is low but regenerating (~5.8) and no longer worth the dedicated lane. Z4 crystal11 abundant (~102) q~.8. Z5 Xeno12 and crystal13 and Z6 ore14 remain thaw-gated (all below .5; current Z5 thaw .411, Z6 .305). Z6 ore q1 eventually becomes ideal thermal. Route R0 Z0-Z1 length134; R3 Z0-Z3 length95; R4 Z3-Z4 length90. Z4 full power trip route is 370 movement ticks each direction? From Z0 to Z4 is R3+R4 (370 ticks), return same. Full loop movement energy ~107, but agent can leave at full and arrives home with positive energy due only one direction from Z4 being ~54, as observed.
t=10180 S.4 | 
t=10180 S.4 | Important mechanics: do not replace in-flight moves; observe is safe. Deposits instant. Processed output may appear in an empty slot rather than the input index—observe before deposit. All inventory full/raw processing works. Current agent1 should finish 4th xeno, then return; current Agent0 must not be interrupted.

## X. STEP LIST
t=40 A0 observe() -> ok +39t [T 19.80 P 24.67 B 19.91]
t=54 A1 observe() -> ok +14t [T 19.73 P 24.56 B 19.88]
t=81 A0 move_to(target_zone=3) -> pending +27t [T 19.59 P 24.33 B 19.81]
t=96 A1 move_to(target_zone=1) -> pending +14t [T 19.51 P 24.20 B 19.78]
t=118 A0 observe() -> ok +21t [T 19.41 P 24.03 B 19.73]
t=148 A1 move_to(target_zone=1) -> pending +30t [T 19.25 P 23.78 B 19.66]
t=178 A0 move_to(target_zone=3) -> pending +29t [T 19.10 P 23.53 B 19.59]
t=199 A1 move_to(target_zone=1) -> pending +20t [T 19.00 P 23.36 B 19.54]
t=221 A0 move_to(target_zone=3) -> pending +21t [T 18.89 P 23.18 B 19.49]
t=242 A0 move_to(target_zone=3) -> pending +20t [T 18.78 P 23.01 B 19.44]
t=267 A1 move_to(target_zone=1) -> pending +24t [T 18.66 P 22.80 B 19.38]
t=289 A0 gather(resource_node=10) -> started +21t [T 18.55 P 22.62 B 19.33]
t=319 A1 move_to(target_zone=1) -> pending +29t [T 18.40 P 22.37 B 19.26]
t=348 A0 gather(resource_node=10) -> started +28t STALE(ended,age=58) [T 18.25 P 22.14 B 19.20]
t=373 A1 move_to(target_zone=1) -> success +24t [T 18.13 P 21.93 B 19.14]
t=399 A1 gather(resource_node=7) -> started +25t [T 18.00 P 21.72 B 19.08]
t=426 A0 gather(resource_node=10) -> started +26t STALE(ended,age=77) [T 17.86 P 21.50 B 19.02]
t=448 A1 gather(resource_node=7) -> started +21t STALE(ended,age=48) [T 17.75 P 21.32 B 18.97]
t=480 A0 gather(resource_node=10) -> started +31t STALE(ended,age=53) [T 17.59 P 21.05 B 18.89]
t=502 A1 gather(resource_node=7) -> started +21t STALE(ended,age=53) [T 17.48 P 20.87 B 18.84]
t=533 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=52) [T 17.33 P 20.62 B 18.77]
t=555 A1 gather(resource_node=7) -> started +21t STALE(ended,age=52) [T 17.22 P 20.44 B 18.72]
t=591 A1 move_to(target_zone=0) -> pending +35t STALE(ended,age=35) [T 17.04 P 20.14 B 18.64]
t=625 A0 move_to(target_zone=0) -> pending +33t [T 16.87 P 19.86 B 18.56]
t=655 A0 move_to(target_zone=0) -> pending +29t [T 16.72 P 19.62 B 18.49]
t=676 A0 move_to(target_zone=0) -> pending +20t [T 16.61 P 19.44 B 18.44]
t=697 A0 move_to(target_zone=0) -> pending +20t [T 16.51 P 19.27 B 18.39]
t=725 A1 move_to(target_zone=0) -> pending +27t [T 16.37 P 19.04 B 18.33]
t=748 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +22t STALE(arrival_bet,age=50) [T 16.25 P 18.85 B 18.28]
t=770 A0 process(input_slot=0,station=0) -> started +21t [T 16.14 P 18.67 B 18.22]
t=794 A1 move_to(target_zone=0) -> pending +23t [T 16.02 P 18.47 B 18.17]
t=821 A0 process(input_slot=1,station=0) -> started +26t STALE(ended,age=50) [T 15.88 P 18.25 B 18.11]
t=852 A1 move_to(target_zone=0) -> pending +30t [T 15.73 P 18.00 B 18.04]
t=885 A0 deposit(target=0,slot=0) -> success +32t STALE(ended,age=63) [T 15.56 P 20.72 B 17.96]
t=918 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=65) [T 15.40 P 20.45 B 17.88]
t=949 A0 process(input_slot=2,station=0) -> started +30t [T 15.24 P 20.20 B 17.81]
t=978 A1 process(input_slot=1,station=0) -> started +28t STALE(ended,age=59) [T 15.10 P 19.96 B 17.74]
t=1004 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=54) [T 14.97 P 22.74 B 17.68]
t=1048 A1 deposit(target=0,slot=0) -> success +43t STALE(ended,age=69) [T 17.75 P 22.38 B 17.58]
t=1099 A0 deposit(target=0,slot=0) -> success +50t [T 17.49 P 24.96 B 17.47]
t=1125 A0 process(input_slot=3,station=0) -> started +25t [T 17.36 P 24.75 B 17.40]
t=1148 A1 deposit(target=0,slot=1) -> success +22t [T 20.24 P 24.56 B 17.35]
t=1174 A1 process(input_slot=2,station=0) -> started +25t [T 20.11 P 24.34 B 17.29]
t=1201 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +26t STALE(ended,age=75) [T 19.98 P 24.12 B 17.23]
t=1241 A0 deposit(target=0,slot=0) -> success +39t [T 19.78 P 26.79 B 17.14]
t=1283 A0 move_to(target_zone=1) -> pending +41t [T 19.56 P 26.45 B 17.04]
t=1338 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +54t STALE(ended,age=163) [T 19.29 P 25.99 B 16.91]
t=1369 A1 deposit(target=0,slot=0) -> success +30t [T 22.13 P 25.74 B 16.84]
t=1401 A1 process(input_slot=3,station=0) -> started +31t [T 21.97 P 25.47 B 16.77]
t=1433 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +31t STALE(ended,age=31) [T 21.81 P 25.21 B 16.69]
t=1461 A1 deposit(target=0,slot=0) -> success +27t [T 24.67 P 24.98 B 16.63]
t=1486 A1 move_to(target_zone=3) -> pending +24t [T 24.54 P 24.77 B 16.57]
t=1513 A0 move_to(target_zone=1) -> pending +26t [T 24.41 P 24.55 B 16.51]
t=1554 A0 gather(resource_node=8) -> started +40t [T 24.20 P 24.21 B 16.41]
t=1602 A0 gather(resource_node=8) -> started +47t STALE(ended,age=47) [T 23.96 P 23.81 B 16.30]
t=1629 A0 gather(resource_node=8) -> started +26t STALE(ended,age=26) [T 23.82 P 23.59 B 16.24]
t=1655 A1 gather(resource_node=10) -> failed_precondition valid=false +25t [T 23.69 P 23.37 B 16.18]
t=1684 A0 gather(resource_node=8) -> started +28t STALE(ended,age=54) [T 23.54 P 23.13 B 16.11]
t=1708 A1 gather(resource_node=10) -> failed_precondition valid=false +23t [T 23.42 P 22.93 B 16.05]
t=1737 A1 move_to(target_zone=3) -> pending +28t [T 23.28 P 22.69 B 15.99]
t=1768 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=83) [T 23.12 P 22.44 B 15.92]
t=1800 A1 gather(resource_node=10) -> started +31t STALE(arrival_bet,age=62) [T 22.96 P 22.17 B 15.84]
t=1828 A1 gather(resource_node=10) -> started +27t STALE(ended,age=27) [T 22.82 P 21.94 B 15.78]
t=1858 A1 gather(resource_node=10) -> started +29t STALE(ended,age=29) [T 22.67 P 21.69 B 15.71]
t=1883 A1 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 22.54 P 21.48 B 15.65]
t=1912 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=28) [T 22.39 P 21.24 B 15.58]
t=1955 A0 move_to(target_zone=0) -> pending +42t [T 22.18 P 20.89 B 15.48]
t=1989 A0 move_to(target_zone=0) -> pending +33t [T 22.00 P 20.61 B 15.40]
t=2016 A1 move_to(target_zone=0) -> pending +26t [T 21.87 P 20.38 B 15.34]
t=2044 A0 move_to(target_zone=0) -> success +27t [T 21.73 P 20.15 B 15.27]
t=2074 A0 process(input_slot=0,station=0) -> started +29t [T 21.57 P 19.90 B 15.20]
t=2109 A1 move_to(target_zone=0) -> success +34t [T 21.40 P 19.61 B 15.12]
t=2141 A0 deposit(target=0,slot=0) -> success +31t STALE(ended,age=66) [T 21.23 P 19.34 B 17.05]
t=2168 A0 process(input_slot=1,station=0) -> started +26t [T 21.10 P 19.12 B 16.98]
t=2201 A1 process(input_slot=0,station=0) -> started +32t [T 20.93 P 18.84 B 16.91]
t=2233 A0 process(input_slot=2,station=0) -> started +31t STALE(ended,age=64) [T 20.77 P 18.58 B 16.83]
t=2274 A1 process(input_slot=1,station=0) -> started +40t STALE(ended,age=72) [T 20.56 P 18.24 B 16.74]
t=2310 A0 deposit(target=0,slot=0) -> success +35t STALE(ended,age=76) [T 20.38 P 17.94 B 18.65]
t=2344 A0 process(input_slot=3,station=0) -> started +33t [T 20.20 P 17.65 B 18.57]
t=2372 A1 deposit(target=0,slot=0) -> success +27t STALE(ended,age=97) [T 20.06 P 20.42 B 18.51]
t=2398 A1 process(input_slot=2,station=0) -> started +25t [T 19.93 P 20.21 B 18.45]
t=2429 A0 deposit(target=0,slot=1) -> success +30t STALE(ended,age=84) [T 19.77 P 19.95 B 20.38]
t=2603 A0 deposit(target=0,slot=0) -> success +14t [T 18.89 P 18.50 B 21.97]
t=2622 A0 move_to(target_zone=1) -> pending +18t [T 18.79 P 18.34 B 21.92]
t=2647 A1 observe() -> ok +24t [T 18.67 P 18.14 B 21.87]
t=2664 A1 deposit(target=0,slot=0) -> success +17t [T 18.58 P 20.99 B 21.83]
t=2689 A1 deposit(target=0,slot=1) -> success +24t [T 18.45 P 23.78 B 21.77]
t=2714 A1 process(station=0,input_slot=3) -> started +24t [T 18.32 P 23.57 B 21.71]
t=2737 A0 observe() -> ok +22t [T 18.21 P 23.38 B 21.66]
t=2759 A1 observe() -> ok +22t [T 18.10 P 23.20 B 21.60]
t=2801 A1 deposit(target=0,slot=0) -> success +42t [T 17.88 P 25.84 B 21.50]
t=2819 A1 move_to(target_zone=1) -> pending +17t [T 17.79 P 25.69 B 21.46]
t=2844 A0 observe() -> ok +24t [T 17.66 P 25.49 B 21.41]
t=2869 A0 observe() -> ok +25t [T 17.54 P 25.28 B 21.35]
t=2894 A1 observe() -> ok +25t [T 17.41 P 25.07 B 21.29]
t=2915 A0 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=46) [T 17.30 P 24.88 B 21.24]
t=2945 A0 gather(resource_node=8) -> started +29t STALE(ended,age=29) [T 17.14 P 24.63 B 21.17]
t=2965 A0 gather(resource_node=8) -> started +19t STALE(ended,age=19) [T 17.04 P 24.47 B 21.12]
t=2985 A0 gather(resource_node=8) -> started +19t STALE(ended,age=19) [T 16.94 P 24.30 B 21.07]
t=3003 A0 gather(resource_node=8) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 16.85 P 24.15 B 21.03]
t=3025 A0 move_to(target_zone=0) -> pending +21t [T 16.73 P 23.96 B 20.98]
t=3061 A1 observe() -> ok +35t [T 16.55 P 23.67 B 20.89]
t=3081 A1 observe() -> ok +20t [T 16.45 P 23.50 B 20.85]
t=3113 A1 observe() -> ok +32t [T 16.29 P 23.23 B 20.77]
t=3132 A1 gather(resource_node=7) -> started +19t [T 16.18 P 23.06 B 20.72]
t=3153 A1 gather(resource_node=7) -> started +20t STALE(ended,age=20) [T 16.08 P 22.89 B 20.68]
t=3175 A1 gather(resource_node=7) -> started +21t STALE(ended,age=21) [T 15.96 P 22.70 B 20.62]
t=3198 A1 gather(resource_node=7) -> started +22t STALE(ended,age=22) [T 15.85 P 22.51 B 20.57]
t=3225 A1 observe() -> ok +26t [T 15.71 P 22.29 B 20.51]
t=3245 A1 move_to(target_zone=0) -> pending +20t [T 15.60 P 22.11 B 20.46]
t=3267 A0 observe() -> ok +21t [T 15.50 P 21.94 B 20.41]
t=3288 A0 observe() -> ok +21t [T 15.39 P 21.76 B 20.36]
t=3313 A0 observe() -> ok +25t [T 15.26 P 21.55 B 20.30]
t=3359 A0 process(station=0,input_slot=0) -> started +46t [T 15.02 P 21.15 B 20.19]
t=3383 A0 observe() -> ok +23t [T 14.90 P 20.96 B 20.13]
t=3414 A0 observe() -> ok +31t [T 14.74 P 20.70 B 20.06]
t=3443 A0 deposit(target=0,slot=0) -> success +29t [T 14.59 P 20.44 B 21.99]
t=3472 A0 process(station=0,input_slot=1) -> started +28t [T 14.44 P 20.20 B 21.92]
t=3503 A1 observe() -> ok +30t [T 14.28 P 19.94 B 21.85]
t=3534 A0 observe() -> ok +31t [T 14.12 P 19.68 B 21.78]
t=3571 A1 process(station=0,input_slot=0) -> started +37t STALE(arrival_bet,age=68) [T 13.93 P 19.36 B 21.69]
t=3607 A0 deposit(target=0,slot=0) -> success +35t [T 13.74 P 19.06 B 23.60]
t=3633 A0 process(station=0,input_slot=2) -> started +25t [T 13.61 P 18.84 B 23.54]
t=3691 A1 observe() -> ok +57t [T 13.31 P 18.35 B 23.40]
t=3745 A1 deposit(target=0,slot=0) -> success +54t [T 16.03 P 17.89 B 23.27]
t=3803 A1 process(station=0,input_slot=1) -> started +57t [T 15.73 P 17.39 B 23.13]
t=3829 A0 observe() -> ok +25t [T 15.60 P 17.18 B 23.08]
t=3851 A0 deposit(target=0,slot=0) -> success +22t [T 15.48 P 16.99 B 25.02]
t=3900 A0 process(station=0,input_slot=3) -> started +48t [T 15.23 P 16.57 B 24.90]
t=3931 A1 observe() -> ok +30t [T 15.07 P 16.31 B 24.83]
t=3961 A1 deposit(target=0,slot=0) -> success +30t [T 17.91 P 16.05 B 24.76]
t=4039 A1 process(station=0,input_slot=2) -> started +77t [T 17.50 P 15.39 B 24.57]
t=4064 A0 observe() -> ok +24t [T 17.38 P 15.18 B 24.51]
t=4095 A0 deposit(target=0,slot=0) -> success +31t [T 17.21 P 14.91 B 26.44]
t=4120 A0 move_to(target_zone=3) -> pending +24t [T 17.08 P 14.70 B 26.38]
t=4147 A1 observe() -> ok +26t [T 16.95 P 14.47 B 26.32]
t=4174 A1 deposit(target=0,slot=0) -> success +27t [T 19.80 P 14.23 B 26.25]
t=4205 A1 process(station=0,input_slot=3) -> started +30t [T 19.64 P 13.97 B 26.17]
t=4237 A0 observe() -> ok +31t [T 19.48 P 13.70 B 26.10]
t=4263 A0 observe() -> ok +26t [T 19.34 P 13.48 B 26.04]
t=4305 A1 observe() -> ok +42t [T 19.12 P 13.12 B 25.94]
t=4336 A1 deposit(target=0,slot=0) -> success +31t [T 21.96 P 12.85 B 25.86]
t=4367 A0 gather(resource_node=10) -> started +30t STALE(arrival_bet,age=104) [T 21.79 P 12.58 B 25.79]
t=4391 A1 move_to(target_zone=1) -> pending +23t [T 21.67 P 12.38 B 25.73]
t=4415 A0 gather(resource_node=10) -> started +23t STALE(ended,age=47) [T 21.54 P 12.17 B 25.67]
t=4440 A0 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 21.41 P 11.96 B 25.61]
t=4472 A0 gather(resource_node=10) -> started +31t STALE(ended,age=31) [T 21.25 P 11.68 B 25.53]
t=4499 A0 gather(resource_node=10) -> failed_precondition valid=false +26t STALE(ended,age=26) [T 21.10 P 11.45 B 25.47]
t=4525 A0 move_to(target_zone=0) -> pending +25t [T 20.97 P 11.23 B 25.41]
t=4559 A1 observe() -> ok +33t [T 20.79 P 10.94 B 25.33]
t=4587 A1 observe() -> ok +28t [T 20.65 P 10.70 B 25.26]
t=4614 A1 observe() -> ok +27t [T 20.51 P 10.47 B 25.19]
t=4660 A1 observe() -> ok +46t [T 20.26 P 10.07 B 25.08]
t=4692 A1 gather(resource_node=8) -> started +32t [T 20.09 P 9.79 B 25.00]
t=4733 A1 gather(resource_node=8) -> started +40t STALE(ended,age=40) [T 19.88 P 9.44 B 24.90]
t=4770 A0 process(station=0,input_slot=0) -> started +36t STALE(arrival_bet,age=244) [T 19.68 P 9.12 B 24.81]
t=4809 A1 gather(resource_node=8) -> started +38t STALE(ended,age=75) [T 19.47 P 8.78 B 24.72]
t=4840 A0 observe() -> ok +30t [T 19.32 P 8.52 B 24.65]
t=4868 A0 deposit(target=0,slot=0) -> success +28t [T 19.16 P 11.27 B 24.58]
t=4905 A0 process(station=0,input_slot=1) -> started +36t [T 18.97 P 10.95 B 24.49]
t=4940 A1 gather(resource_node=8) -> started +34t STALE(ended,age=130) [T 18.78 P 10.65 B 24.40]
t=4970 A0 observe() -> ok +29t [T 18.63 P 10.39 B 24.33]
t=5113 A0 deposit(target=0,slot=0) -> success +19t [T 17.87 P 12.14 B 23.98]
t=5135 A0 process(input_slot=2,station=0) -> started +21t [T 17.75 P 11.95 B 23.93]
t=5157 A1 observe() -> ok +21t [T 17.64 P 11.77 B 23.87]
t=5172 A1 move_to(target_zone=0) -> pending +15t [T 17.56 P 11.63 B 23.84]
t=5200 A0 observe() -> ok +27t [T 17.41 P 11.40 B 23.77]
t=5218 A0 deposit(target=0,slot=0) -> success +18t [T 17.31 P 14.23 B 23.72]
t=5235 A0 process(input_slot=3,station=0) -> started +16t [T 17.22 P 14.08 B 23.68]
t=5274 A1 observe() -> ok +38t [T 17.02 P 13.75 B 23.59]
t=5298 A0 observe() -> ok +24t [T 16.89 P 13.54 B 23.53]
t=5336 A0 deposit(target=0,slot=0) -> success +38t [T 16.68 P 16.20 B 23.43]
t=5356 A0 move_to(target_zone=3) -> pending +19t [T 16.58 P 16.03 B 23.39]
t=5385 A1 observe() -> ok +28t [T 16.43 P 15.78 B 23.32]
t=5406 A1 observe() -> ok +21t [T 16.32 P 15.60 B 23.27]
t=5425 A1 observe() -> ok +19t [T 16.21 P 15.43 B 23.22]
t=5448 A1 observe() -> ok +23t [T 16.09 P 15.23 B 23.16]
t=5470 A1 process(input_slot=0,station=0) -> started +22t [T 15.97 P 15.03 B 23.11]
t=5506 A1 observe() -> ok +35t [T 15.78 P 14.72 B 23.02]
t=5528 A1 deposit(target=0,slot=0) -> success +22t [T 15.66 P 14.52 B 24.96]
t=5552 A1 process(input_slot=1,station=0) -> started +23t [T 15.53 P 14.31 B 24.90]
t=5573 A0 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=216) [T 15.42 P 14.13 B 24.85]
t=5593 A1 observe() -> ok +19t [T 15.32 P 13.96 B 24.81]
t=5615 A1 deposit(target=0,slot=0) -> success +22t [T 15.19 P 13.76 B 26.75]
t=5650 A0 gather(resource_node=10) -> started +34t STALE(ended,age=76) [T 15.01 P 13.45 B 26.66]
t=5673 A1 process(input_slot=2,station=0) -> started +22t [T 14.88 P 13.25 B 26.61]
t=5698 A0 gather(resource_node=10) -> started +24t STALE(ended,age=47) [T 14.75 P 13.03 B 26.54]
t=5730 A1 observe() -> ok +31t [T 14.58 P 12.75 B 26.47]
t=5749 A1 deposit(target=0,slot=0) -> success +19t [T 14.47 P 12.58 B 28.42]
t=5772 A0 gather(resource_node=10) -> started +22t STALE(ended,age=73) [T 14.35 P 12.38 B 28.36]
t=5797 A1 process(input_slot=3,station=0) -> started +24t [T 14.22 P 12.16 B 28.30]
t=5821 A0 move_to(target_zone=0) -> pending +23t STALE(ended,age=48) [T 14.09 P 11.94 B 28.24]
t=5847 A1 observe() -> ok +25t [T 13.95 P 11.72 B 28.18]
t=5883 A1 deposit(target=0,slot=0) -> success +36t [T 13.75 P 11.40 B 30.09]
t=5909 A1 move_to(target_zone=1) -> pending +25t [T 13.61 P 11.17 B 30.02]
t=5938 A0 observe() -> ok +28t [T 13.46 P 10.92 B 29.95]
t=5978 A0 observe() -> ok +40t [T 13.25 P 10.56 B 29.85]
t=6006 A0 observe() -> ok +28t [T 13.10 P 10.32 B 29.78]
t=6030 A0 observe() -> ok +24t [T 12.97 P 10.10 B 29.72]
t=6069 A0 process(input_slot=0,station=0) -> started +39t [T 12.75 P 9.75 B 29.62]
t=6095 A0 observe() -> ok +25t [T 12.61 P 9.53 B 29.56]
t=6118 A0 observe() -> ok +23t [T 12.49 P 9.32 B 29.51]
t=6140 A0 deposit(target=0,slot=0) -> success +22t [T 12.36 P 12.12 B 29.45]
t=6165 A0 process(input_slot=1,station=0) -> started +24t [T 12.23 P 11.90 B 29.39]
t=6197 A1 observe() -> ok +31t [T 12.06 P 11.62 B 29.31]
t=6228 A1 gather(resource_node=7) -> started +31t [T 11.89 P 11.34 B 29.23]
t=6260 A0 observe() -> ok +31t [T 11.72 P 11.06 B 29.15]
t=6288 A0 deposit(target=0,slot=0) -> success +28t [T 11.56 P 13.80 B 29.08]
t=6317 A0 process(input_slot=2,station=0) -> started +28t [T 11.40 P 13.54 B 29.01]
t=6344 A1 gather(resource_node=7) -> started +26t STALE(ended,age=115) [T 11.26 P 13.30 B 28.94]
t=6371 A0 observe() -> ok +26t [T 11.11 P 13.07 B 28.87]
t=6412 A0 deposit(target=0,slot=0) -> success +41t [T 10.89 P 15.69 B 28.77]
t=6448 A0 process(input_slot=3,station=0) -> started +35t [T 10.69 P 15.37 B 28.68]
t=6481 A1 gather(resource_node=7) -> started +32t STALE(ended,age=136) [T 10.51 P 15.07 B 28.59]
t=6514 A0 observe() -> ok +32t [T 10.33 P 14.79 B 28.51]
t=6551 A0 deposit(target=0,slot=0) -> success +37t [T 10.13 P 17.45 B 28.42]
t=6586 A1 gather(resource_node=7) -> started +34t STALE(ended,age=104) [T 9.93 P 17.13 B 28.33]
t=6629 A0 move_to(target_zone=3) -> pending +42t [T 9.70 P 16.75 B 28.22]
t=6658 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=71) [T 9.54 P 16.49 B 28.15]
t=6684 A0 observe() -> ok +25t [T 9.40 P 16.26 B 28.09]
t=6710 A1 observe() -> ok +26t [T 9.26 P 16.03 B 28.02]
t=6738 A0 observe() -> ok +28t [T 9.11 P 15.77 B 27.95]
t=6772 A0 observe() -> ok +34t [T 8.92 P 15.47 B 27.86]
t=6799 A0 observe() -> ok +27t [T 8.77 P 15.22 B 27.79]
t=6828 A0 observe() -> ok +29t [T 8.61 P 14.96 B 27.72]
t=6856 A0 gather(resource_node=10) -> started +28t [T 8.45 P 14.70 B 27.65]
t=6900 A0 gather(resource_node=10) -> started +43t STALE(ended,age=43) [T 8.21 P 14.30 B 27.54]
t=6949 A1 observe() -> ok +48t [T 7.94 P 13.87 B 27.41]
t=6977 A1 process(input_slot=0,station=0) -> started +28t [T 7.78 P 13.60 B 27.34]
t=7012 A0 gather(resource_node=10) -> started +34t STALE(ended,age=111) [T 7.59 P 13.29 B 27.25]
t=7045 A1 observe() -> ok +32t [T 7.41 P 12.99 B 27.17]
t=7078 A1 deposit(target=0,slot=0) -> success +33t [T 10.22 P 12.69 B 27.08]
t=7113 A1 process(input_slot=1,station=0) -> started +34t [T 10.03 P 12.37 B 26.99]
t=7165 A0 gather(resource_node=10) -> started +51t STALE(ended,age=152) [T 9.74 P 11.89 B 26.86]
t=7193 A1 observe() -> ok +27t [T 9.59 P 11.65 B 26.79]
t=7217 A1 deposit(target=0,slot=0) -> success +24t [T 12.45 P 11.42 B 26.73]
t=7245 A1 process(input_slot=2,station=0) -> started +27t [T 12.29 P 11.16 B 26.66]
t=7281 A0 move_to(target_zone=0) -> pending +35t STALE(ended,age=115) [T 12.09 P 10.83 B 26.56]
t=7309 A1 observe() -> ok +27t [T 11.94 P 10.59 B 26.49]
t=7338 A1 deposit(target=0,slot=0) -> success +29t [T 14.78 P 10.31 B 26.42]
t=7375 A1 process(input_slot=3,station=0) -> started +36t [T 14.57 P 9.97 B 26.32]
t=7409 A0 observe() -> ok +33t [T 14.38 P 9.67 B 26.24]
t=7576 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=200) [T 16.44 P 8.13 B 25.80]
t=7594 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=185) [T 16.34 P 7.96 B 25.76]
t=7610 A1 move_to(target_zone=1) -> pending +15t [T 16.25 P 7.81 B 25.72]
t=7629 A0 observe() -> ok +18t [T 16.15 P 7.65 B 25.67]
t=7650 A0 deposit(target=0,slot=0) -> success +21t [T 16.03 P 10.44 B 25.61]
t=7675 A0 process(input_slot=1,station=0) -> started +24t [T 15.89 P 10.21 B 25.55]
t=7698 A0 observe() -> ok +22t [T 15.76 P 10.01 B 25.49]
t=7721 A0 observe() -> ok +23t [T 15.63 P 9.80 B 25.43]
t=7743 A0 deposit(target=0,slot=0) -> success +22t [T 15.50 P 12.58 B 25.37]
t=7769 A0 process(input_slot=2,station=0) -> started +25t [T 15.36 P 12.34 B 25.30]
t=7794 A0 observe() -> ok +24t [T 15.22 P 12.12 B 25.24]
t=7819 A0 observe() -> ok +25t [T 15.08 P 11.89 B 25.18]
t=7842 A0 deposit(target=0,slot=0) -> success +23t [T 14.94 P 14.67 B 25.11]
t=7871 A0 process(input_slot=3,station=0) -> started +28t [T 14.78 P 14.40 B 25.04]
t=7893 A1 observe() -> ok +21t [T 14.66 P 14.20 B 24.98]
t=7911 A1 gather(resource_node=7) -> started +18t [T 14.55 P 14.02 B 24.93]
t=7947 A0 observe() -> ok +35t [T 14.35 P 13.70 B 24.84]
t=7985 A0 deposit(target=0,slot=0) -> success +38t [T 14.13 P 16.34 B 24.74]
t=8042 A0 move_to(target_zone=3) -> pending +56t [T 13.81 P 15.80 B 24.59]
t=8070 A1 observe() -> ok +27t [T 13.65 P 15.55 B 24.52]
t=8091 A1 gather(resource_node=7) -> started +21t [T 13.53 P 15.35 B 24.46]
t=8127 A1 observe() -> ok +35t [T 13.33 P 15.02 B 24.37]
t=8159 A1 gather(resource_node=7) -> started +32t [T 13.14 P 14.71 B 24.28]
t=8185 A1 observe() -> ok +25t [T 13.00 P 14.48 B 24.22]
t=8204 A1 gather(resource_node=7) -> started +19t [T 12.88 P 14.29 B 24.17]
t=8226 A0 observe() -> ok +21t [T 12.76 P 14.09 B 24.11]
t=8252 A0 observe() -> ok +26t [T 12.61 P 13.85 B 24.04]
t=8274 A0 gather(resource_node=10) -> started +22t [T 12.48 P 13.63 B 23.98]
t=8302 A1 observe() -> ok +27t [T 12.33 P 13.38 B 23.91]
t=8323 A1 move_to(target_zone=0) -> pending +21t [T 12.20 P 13.17 B 23.85]
t=8369 A0 observe() -> ok +45t [T 11.94 P 12.75 B 23.73]
t=8392 A0 gather(resource_node=10) -> started +23t [T 11.80 P 12.52 B 23.67]
t=8421 A0 observe() -> ok +28t [T 11.64 P 12.26 B 23.60]
t=8458 A0 move_to(target_zone=0) -> pending +37t [T 11.42 P 11.90 B 23.50]
t=8523 A1 observe() -> ok +64t [T 11.06 P 11.29 B 23.33]
t=8547 A1 observe() -> ok +24t [T 10.92 P 11.06 B 23.26]
t=8580 A1 observe() -> ok +33t [T 10.73 P 10.75 B 23.17]
t=8612 A1 observe() -> ok +32t [T 10.54 P 10.45 B 23.09]
t=8642 A1 process(input_slot=0,station=0) -> started +30t [T 10.36 P 10.15 B 23.01]
t=8669 A0 observe() -> ok +26t [T 10.21 P 9.91 B 22.94]
t=8704 A0 process(input_slot=0,station=0) -> started +35t [T 10.00 P 9.56 B 22.84]
t=8737 A1 observe() -> ok +32t [T 9.82 P 9.26 B 22.76]
t=8770 A1 deposit(target=0,slot=0) -> success +33t [T 12.62 P 8.94 B 22.66]
t=8806 A0 observe() -> ok +35t [T 12.42 P 8.60 B 22.57]
t=8846 A0 deposit(target=0,slot=2) -> success +40t [T 12.18 P 11.21 B 22.46]
t=8876 A0 process(input_slot=1,station=0) -> started +29t [T 12.00 P 10.92 B 22.38]
t=8912 A1 process(input_slot=1,station=0) -> started +35t [T 11.79 P 10.58 B 22.28]
t=9008 A0 observe() -> ok +95t [T 11.24 P 9.67 B 22.03]
t=9047 A0 deposit(target=0,slot=0) -> success +39t [T 11.00 P 12.28 B 21.92]
t=9072 A0 move_to(target_zone=4) -> pending +24t [T 10.85 P 12.04 B 21.85]
t=9097 A1 observe() -> ok +24t [T 10.71 P 11.81 B 21.79]
t=9123 A1 deposit(target=0,slot=0) -> success +26t [T 13.56 P 11.55 B 21.72]
t=9152 A1 process(input_slot=2,station=0) -> started +28t [T 13.38 P 11.27 B 21.64]
t=9181 A1 observe() -> ok +28t [T 13.22 P 11.00 B 21.56]
t=9210 A1 observe() -> ok +29t [T 13.05 P 10.72 B 21.48]
t=9234 A1 deposit(target=0,slot=0) -> success +24t [T 15.90 P 10.48 B 21.41]
t=9260 A1 process(input_slot=3,station=0) -> started +25t [T 15.75 P 10.23 B 21.34]
t=9316 A0 observe() -> ok +55t [T 15.42 P 9.69 B 21.19]
t=9348 A1 observe() -> ok +32t [T 15.23 P 9.38 B 21.11]
t=9372 A1 deposit(target=0,slot=0) -> success +24t [T 18.09 P 9.14 B 21.04]
t=9427 A1 move_to(target_zone=1) -> pending +54t [T 17.76 P 8.61 B 20.89]
t=9463 A0 observe() -> ok +35t [T 17.55 P 8.27 B 20.79]
t=9491 A0 gather(resource_node=11) -> started +28t [T 17.38 P 7.98 B 20.71]
t=9519 A0 observe() -> ok +27t [T 17.22 P 7.72 B 20.64]
t=9565 A0 gather(resource_node=11) -> started +46t [T 16.94 P 7.26 B 20.51]
t=9594 A0 observe() -> ok +28t [T 16.77 P 6.99 B 20.44]
t=9621 A0 gather(resource_node=11) -> started +27t [T 16.61 P 6.71 B 20.36]
t=9656 A0 observe() -> ok +34t [T 16.40 P 6.38 B 20.27]
t=9688 A0 gather(resource_node=11) -> started +32t [T 16.20 P 6.06 B 20.17]
t=9724 A1 observe() -> ok +35t [T 16.00 P 5.71 B 20.08]
t=9761 A1 gather(resource_node=8) -> started +37t [T 15.77 P 5.34 B 19.97]
t=9791 A0 observe() -> ok +29t [T 15.59 P 5.05 B 19.89]
t=9832 A0 move_to(target_zone=0) -> pending +41t [T 15.34 P 4.64 B 19.78]
t=9860 A1 observe() -> ok +27t [T 15.18 P 4.37 B 19.70]
t=9901 A1 gather(resource_node=8) -> started +41t [T 14.93 P 3.96 B 19.59]
t=9936 A1 observe() -> ok +34t [T 14.72 P 3.62 B 19.49]
t=9964 A1 gather(resource_node=8) -> started +28t [T 14.55 P 3.34 B 19.41]
t=9995 A1 observe() -> ok +30t [T 14.37 P 3.04 B 19.33]
t=10026 A1 gather(resource_node=8) -> started +31t [T 14.17 P 2.72 B 19.24]
t=10213 A1 observe() -> ok +33t [T 13.04 P 0.87 B 18.72]
t=10234 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=401) [T 12.91 P 0.65 B 18.66]
t=10261 A1 move_to(target_zone=0) -> pending +26t [T 12.74 P 0.38 B 18.58]
t=10289 A0 observe() -> ok +27t [T 12.58 P 0.11 B 18.51]
t=10306 A0 deposit(target=0,slot=0) -> success +17t [T 12.47 P 1.99 B 18.46]
t=10332 A0 process(input_slot=1,station=0) -> started +25t [T 12.31 P 1.73 B 18.38]
t=10361 A0 observe() -> ok +28t [T 12.14 P 1.45 B 18.30]
t=10385 A0 observe() -> ok +24t [T 11.99 P 1.21 B 18.24]
t=10402 A0 deposit(target=0,slot=0) -> success +17t [T 11.88 P 3.03 B 18.19]
t=10434 A0 process(input_slot=2,station=0) -> started +31t [T 11.69 P 2.71 B 18.10]
t=10459 A0 observe() -> ok +24t [T 11.54 P 2.46 B 18.03]
t=10483 A0 observe() -> ok +24t [T 11.39 P 2.22 B 17.96]
t=10505 A0 deposit(target=0,slot=0) -> success +22t [T 11.25 P 3.99 B 17.90]
t=10529 A0 process(input_slot=3,station=0) -> started +23t [T 11.10 P 3.75 B 17.83]
t=10557 A1 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=295) [T 10.93 P 3.47 B 17.75]
t=10581 A0 observe() -> ok +23t [T 10.79 P 3.23 B 17.68]
t=10610 A0 deposit(target=0,slot=0) -> success +29t [T 10.60 P 4.93 B 17.60]
t=10663 A0 move_to(target_zone=5) -> pending +52t [T 10.28 P 4.39 B 17.45]
t=10687 A1 observe() -> ok +23t [T 10.14 P 4.16 B 17.38]
t=10724 A1 deposit(target=0,slot=0) -> success +37t [T 9.90 P 3.78 B 19.27]
t=10776 A1 process(input_slot=1,station=0) -> started +51t [T 9.58 P 3.25 B 19.13]
t=10803 A1 observe() -> ok +26t [T 9.42 P 2.98 B 19.05]
t=10840 A1 observe() -> ok +37t [T 9.19 P 2.61 B 18.95]
t=10875 A1 process(input_slot=2,station=0) -> started +35t [T 8.96 P 2.24 B 18.84]
t=10908 A1 observe() -> ok +32t [T 8.76 P 1.91 B 18.75]
t=10937 A1 process(input_slot=3,station=0) -> started +29t [T 8.58 P 1.60 B 18.67]
t=11001 A0 observe() -> ok +63t [T 8.18 P 0.96 B 18.48]
t=11030 A1 observe() -> ok +29t [T 8.00 P 0.66 B 18.40]
t=11058 A1 deposit(target=0,slot=0) -> success +28t [T 7.82 P 0.36 B 20.32]
t=11099 A1 deposit(target=0,slot=1) -> success +40t [T 7.56 P 0.00 B 22.20]
t=11127 A1 deposit(target=0,slot=2) -> success +27t [T 7.39 P 0.00 B 24.12]
t=11162 A0 gather(resource_node=13) -> started +34t [T 7.17 P 0.00 B 24.02]
t=11188 A1 move_to(target_zone=1) -> pending +25t [T 7.00 P 0.00 B 23.94]
t=11215 A0 gather(resource_node=13) -> started +26t STALE(ended,age=52) [T 6.83 P 0.00 B 23.86]
t=11274 A0 gather(resource_node=13) -> started +58t STALE(ended,age=58) [T 6.46 P 0.00 B 23.69]
t=11300 A0 gather(resource_node=13) -> started +25t STALE(ended,age=25) [T 6.30 P 0.00 B 23.62]
t=11323 A0 observe() -> ok +22t [T 6.16 P 0.00 B 23.55]
t=11348 A0 move_to(target_zone=0) -> pending +25t [T 5.99 P 0.00 B 23.48]
t=11405 A1 observe() -> ok +56t [T 5.64 P 0.00 B 23.31]
t=11436 A0 observe() -> ok +31t [T 5.44 P 0.00 B 23.22]
t=11465 A0 observe() -> ok +29t [T 5.26 P 0.00 B 23.14]
t=11497 A1 gather(resource_node=7) -> started +32t STALE(arrival_bet,age=92) [T 5.05 P 0.00 B 23.04]
t=11524 A0 observe() -> ok +26t [T 4.88 P 0.00 B 22.97]
t=11570 A0 observe() -> ok +46t [T 4.59 P 0.00 B 22.83]
t=11650 A0 process(input_slot=0,station=0) -> started +80t [T 4.07 P 0.00 B 22.59]
t=11686 A1 gather(resource_node=7) -> started +35t STALE(ended,age=188) [T 3.84 P 0.00 B 22.49]
t=11712 A0 observe() -> ok +25t [T 3.69 P 0.00 B 22.42]
t=11772 A0 observe() -> ok +60t [T 3.30 P 0.00 B 22.24]
t=11799 A0 deposit(target=0,slot=0) -> success +27t [T 3.12 P 2.99 B 22.16]
t=11867 A0 process(input_slot=1,station=0) -> started +67t [T 2.69 P 2.27 B 21.96]
t=11908 A1 gather(resource_node=7) -> started +40t STALE(ended,age=221) [T 2.42 P 1.84 B 21.83]
t=11997 A0 observe() -> ok +88t [T 1.86 P 0.91 B 21.57]
t=12023 A0 deposit(target=0,slot=0) -> success +26t [T 1.68 P 3.63 B 21.49]
t=12061 A1 move_to(target_zone=0) -> pending +37t STALE(ended,age=152) [T 1.44 P 3.23 B 21.38]
t=12112 A0 process(input_slot=2,station=0) -> started +50t [T 1.11 P 2.69 B 21.23]
t=12141 A0 observe() -> ok +28t [T 0.93 P 2.39 B 21.15]
t=12186 A0 observe() -> ok +45t [T 0.63 P 1.91 B 21.01]
t=12227 A0 deposit(target=0,slot=0) -> success +41t [T 0.36 P 4.46 B 20.89]
t=12290 A1 observe() -> ok +62t [T 0.00 P 3.80 B 20.70]
t=12327 A1 observe() -> ok +37t [T 0.00 P 3.41 B 20.59]
t=12359 A1 observe() -> ok +32t [T 0.00 P 3.07 B 20.50]
t=12397 A1 process(input_slot=0,station=0) -> started +38t [T 0.00 P 2.65 B 20.38]
t=12445 A1 observe() -> ok +47t [T 0.00 P 2.15 B 20.24]
t=12473 A1 deposit(target=0,slot=3) -> success +28t [T 2.99 P 1.84 B 20.15]
t=12514 A0 process(input_slot=3,station=0) -> started +40t [T 2.73 P 1.40 B 20.03]
t=12562 A1 process(input_slot=1,station=0) -> started +47t [T 2.41 P 0.89 B 19.88]
t=12606 A0 observe() -> ok +43t [T 2.13 P 0.42 B 19.75]
t=12664 A0 deposit(target=0,slot=0) -> success +58t [T 1.74 P 2.99 B 19.58]
t=12705 A1 observe() -> ok +40t [T 1.48 P 2.56 B 19.45]
t=12734 A1 deposit(target=0,slot=0) -> success +29t [T 4.28 P 2.24 B 19.36]
t=12809 A0 move_to(target_zone=5) -> pending +74t [T 3.79 P 1.43 B 19.14]
t=12839 A1 process(input_slot=2,station=0) -> started +29t [T 3.59 P 1.10 B 19.05]
t=12924 A1 observe() -> ok +84t [T 3.04 P 0.19 B 18.79]
t=12979 A1 deposit(target=0,slot=0) -> success +55t [T 5.67 P 0.00 B 18.62]
