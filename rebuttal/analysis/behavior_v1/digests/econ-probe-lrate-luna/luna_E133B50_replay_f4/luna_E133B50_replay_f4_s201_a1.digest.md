## H. HEADER
t=0-5512 unit_id=econ-probe-lrate-luna/luna_E133B50_replay_f4/s201_a1 model=openai.gpt-5.6-luna condition=luna_E133B50_replay_f4 config=econ_m133_b50_1x arm=replay 16.0Hz effort=low seed=201
t=0-5512 outcome=loss survival=5512/18000 realized_gap=84.84 cv=0.74 turns: decision=205 dispatch=64 dispatch_all=64 observe=140 clock=0 get_rules=0 no_tool=0 fail=1
t=0-5512 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/9/12/12 cost_usd=0.354 censored=False infra_excluded=False
t=0-5512 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-5512 digest_version=1.1 est_tokens=6695 compressed=none warnings=0

## M. BUFFER MILESTONES
t=36 0% T=19.8/50 P=24.7/50 B=19.9/50 I=100.0
t=1773 10% T=14.1/50 P=16.5/50 B=17.9/50 I=100.0
t=3586 20% T=8.1/50 P=4.6/50 B=17.8/50 I=100.0
t=5398 30% T=2.0/50 P=0.0/50(OFF) B=15.6/50 I=11.3
t=2116 thermal first < 25% of max (12.42/50)
t=4814 thermal first < 10% of max (4.93/50)
t=2264 power first < 25% of max (12.44/50)
t=3553 power first < 10% of max (4.87/50)
t=4166-4862 power OFFLINE 696t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=5263-5512 power OFFLINE until death/horizon | at onset: A0 R1>Z0@0.83 move:pending, A1 R0 move
t=4166 integrity first < 100 (98.00)
t=5512 integrity floor 0.00
t=5512 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=69-851 A0.C1 Z0>Z1 283t | gather x1 node7 ore 5u | >Z0 280t | process x1 | deposit x1 thermal [T 16.2->19.0] | idle 195t in 5 spans | turns: 5 dispatch, 14 observe, 0 clock, 0 fail
t=852-1772 A0.C2 Z0>Z3 210t | gather x1 node10 cryo 5u | >Z0 252t | process x1 | deposit x1 power [P 15.1->17.9] | idle 491t in 5 spans | turns: 5 dispatch, 9 observe, 0 clock, 0 fail
t=1773-2554 A0.C3 Z0>Z1 268t | gather x1 node7 ore 5u | >Z0 288t | process x1 | deposit x1 thermal [T 10.5->13.4] | idle 177t in 4 spans | turns: 5 dispatch, 11 observe, 0 clock, 0 fail
t=2555-3268 A0.C4 Z0>Z3 210t | gather x1 node10 cryo 5u | >Z0 207t | process x1 | deposit x1 power [P 5.2->8.1] | idle 249t in 3 spans | turns: 5 dispatch, 9 observe, 0 clock, 0 fail
t=3269-4245 A0.C5 Z0>Z1 284t | gather x1 node7 ore 5u | >Z0 304t | process x1 | deposit x1 thermal [T 6.2->9.1] | idle 375t in 4 spans (long: t=3989-4245) | turns: 5 dispatch, 11 observe, 0 clock, 0 fail
t=4246-4891 A0.C6 Z0>Z3 216t | gather x1 node10 cryo 5u | >Z0 197t | process x1 | deposit x1 power [P 0.0->3.0] | idle 180t in 4 spans | turns: 5 dispatch, 19 observe, 0 clock, 0 fail
t=4892-5512 A0.C7 Z0>Z2 159t | gather x1 node9 ore 5u | >Z0 173t | process x1 | deposit x1 thermal [T 1.8->3.5] | idle 178t in 2 spans | turns: 5 dispatch, 10 observe, 0 clock, 0 fail
t=0-5512 A0 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'thermal': 4, 'power': 3} mean_cycle=777t idle=1845t (33.5% of survival; threshold 25t of loop 500t) turns={'observe': 84, 'move_to': 14, 'gather': 7, 'process': 7, 'deposit': 7}
t=86-824 A1.C1 Z0>Z3 192t | gather x1 node10 cryo | >Z0 212t | process x1 | deposit x1 power [P 19.8->22.6] | idle 309t in 5 spans | turns: 5 dispatch, 7 observe, 0 clock, 0 fail
t=825-1804 A1.C2 Z0>Z1 291t | gather x1 node8 xeno 5u | >Z0 289t | process x1 | deposit x1 biofilter [B 16.1->18.0] | idle 392t in 5 spans | turns: 5 dispatch, 13 observe, 0 clock, 0 fail
t=1805-2629 A1.C3 Z0>Z1 285t | gather x1 node8 xeno 5u | >Z0 283t | process x1 | deposit x1 biofilter [B 16.1->18.0] | idle 237t in 5 spans | turns: 5 dispatch, 10 observe, 0 clock, 0 fail
t=2630-3474 A1.C4 Z0>Z1>Z1 323t | RETARGET t=2928>Z1 | gather x1 node8 xeno 5u | >Z0 281t | process x1 | deposit x1 biofilter [B 16.2->18.1] | idle 224t in 4 spans | turns: 6 dispatch, 11 observe, 0 clock, 1 fail
t=3475-4738 A1.C5 Z0>Z1 273t | gather x1 node8 xeno 5u | >Z0 283t | process x1 | deposit x1 biofilter [B 16.4->18.4] | idle 663t in 4 spans (long: t=4194-4738) | turns: 5 dispatch, 8 observe, 0 clock, 0 fail
t=4739-5512 A1.C6 Z0>Z1 290t | gather x1 node8 xeno 5u | >Z0 328t | idle 146t in 2 spans | turns: 3 dispatch, 6 observe, 0 clock, 0 fail
t=0-5512 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 1, 'biofilter': 5} mean_cycle=904t idle=1971t (35.8% of survival; threshold 25t of loop 500t) turns={'observe': 56, 'move_to': 13, 'gather': 7, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=23 p90=35 max=83 over 205 turns
t=0 E.2 STALE-basis dispatches: 18/65 dispatch turns (basis action already ended: 1; arrival bets while basis showed en route: 17; failed among stale: 0; basis age p50=46 max=119 ticks). Per-dispatch flags are in the step list.
t=2390 E.3 compaction #1 tokens_before=120118 summary=ok
t=2873 E.4 A1 gather(resource_node=8) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R0>Z1@0.83; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2853)
t=4166-4862 E.5 integrity 100.0->28.5 over 28 steps (declining)
t=4166 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=4166 E.7 n_offline 0->1
t=4622 E.8 compaction #2 tokens_before=120494 summary=ok
t=4862 E.9 power back ONLINE (offline since t=4166)
t=4862 E.10 n_offline 1->0
t=5263-5512 E.11 integrity 28.5->0.0 over 10 steps (declining)
t=5263 E.12 power OFFLINE (buffer 0.00) | agents: A0 R1>Z0@0.83 move:pending, A1 R0 move
t=5263 E.13 n_offline 0->1
t=5518 E.14 terminal_state -> terminal_loss
t=5105-5512 TERMINAL SEGMENT (last 15 decision turns):
t=5105 A0 observe() -> ok +34t [T 3.48 P 1.00 B 16.26]
t=5130 A0 move_to(target_zone=0) -> pending +25t [T 3.35 P 0.79 B 16.20]
t=5153 A1 observe() -> ok +22t [T 3.24 P 0.61 B 16.15]
t=5170 A1 move_to(target_zone=0) -> pending +17t [T 3.15 P 0.46 B 16.11]
t=5197 A0 observe() -> ok +26t [T 3.02 P 0.24 B 16.05]
t=5221 A1 observe() -> ok +24t [T 2.90 P 0.05 B 15.99]
t=5263 A0 observe() -> ok +42t [T 2.69 P 0.00 B 15.89]
t=5283 A0 observe() -> ok +20t [T 2.59 P 0.00 B 15.85]
t=5303 A0 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=20) [T 2.48 P 0.00 B 15.80]
t=5324 A0 observe() -> ok +20t [T 2.38 P 0.00 B 15.75]
t=5347 A1 observe() -> ok +23t [T 2.27 P 0.00 B 15.70]
t=5368 A0 observe() -> ok +21t [T 2.16 P 0.00 B 15.65]
t=5398 A0 observe() -> ok +30t [T 2.01 P 0.00 B 15.58]
t=5437 A0 observe() -> ok +39t [T 1.82 P 0.00 B 15.49]
t=5498 A0 deposit(target=0,slot=1) -> success +61t [T 3.51 P 0.00 B 15.35]
t=4718-5512 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4718 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 5.41 P 0.00 B 17.15]
t=4738 A1 move_to(target_zone=1) -> pending +19t [T 5.31 P 0.00 B 17.10]
t=4861 A0 deposit(target=0,slot=1) -> success +14t [T 4.69 P 2.99 B 16.82]
t=4891 A0 move_to(target_zone=2) -> pending +29t [T 4.54 P 2.75 B 16.75]
t=5050 A1 gather(resource_node=8) -> started +21t [T 3.75 P 1.44 B 16.38]
t=5070 A0 gather(resource_node=9) -> started +19t STALE(arrival_bet,age=116) [T 3.65 P 1.28 B 16.34]
t=5130 A0 move_to(target_zone=0) -> pending +25t [T 3.35 P 0.79 B 16.20]
t=5170 A1 move_to(target_zone=0) -> pending +17t [T 3.15 P 0.46 B 16.11]
t=5303 A0 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=20) [T 2.48 P 0.00 B 15.80]
t=5498 A0 deposit(target=0,slot=1) -> success +61t [T 3.51 P 0.00 B 15.35]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=21 observe=45 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=1800-3600 dispatch=24 observe=46 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:12
t=3600-5400 dispatch=19 observe=48 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:7
t=5400-7200 dispatch=1 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1
t=104-278 longest consecutive observe run: 9 turns, 174 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2390 S.1 compaction #1 tokens_before=120118 checkpoint_tick=2312 summary=ok (2324 chars verbatim below)
t=2390 S.1 | Plan: sustain all three outpost subsystems by rotating agents through gathering, returning, processing, and depositing. Keep thermal prioritized, then power, then biofilter, while avoiding offline buffers. Use parallel agents on different resource chains where possible.
t=2390 S.1 | 
t=2390 S.1 | Roles/current state:
t=2390 S.1 | - Agent 0: gathering GeothermalOre for HeatCells and CryoCrystal for FuelRods. Currently carrying 5 GeothermalOre (quality 0.7), traveling from Z1 back to outpost Z0 on R0, progress ~0.56, target Z0.
t=2390 S.1 | - Agent 1: gathering XenofloraSample for FilterCompound. Currently traveling from Z1 back to Z0 on R0, carrying 5 XenofloraSample (quality 0.7), progress ~0.56, target Z0.
t=2390 S.1 | Both agents are clean and have ample energy.
t=2390 S.1 | 
t=2390 S.1 | Map/resources learned:
t=2390 S.1 | - Outpost Z0.
t=2390 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7 and XenofloraSample node 8, both always accessible, around 75–80 units remaining and regenerating.
t=2390 S.1 | - Z2 via R1 length 80: GeothermalOre node 9, always accessible, around 30 units.
t=2390 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10, always accessible, around 77 units.
t=2390 S.1 | - Z4 via Z3/R4: CryoCrystal node 11, around 120 units.
t=2390 S.1 | - Z5 resources require thaw >=0.50; Z6 ore requires thaw >=0.50. Current thaw remains 0.0, so avoid those.
t=2390 S.1 | - Processing station is station 0 in Z0. Yields observed: 5 Ore at quality .7 -> 3 HeatCells; 5 CryoCrystal at .9 -> 3 FuelRods; 5 Xenoflora at .7 -> 2 FilterCompounds.
t=2390 S.1 | 
t=2390 S.1 | Completed deposits:
t=2390 S.1 | - Agent 1 deposited 3 FuelRods, raising power buffer.
t=2390 S.1 | - Agent 0 deposited 3 HeatCells, raising thermal buffer.
t=2390 S.1 | - Agent 1 deposited 2 FilterCompounds, raising biofilter buffer.
t=2390 S.1 | Subsystems remain online. Latest buffers approximately thermal 11.44, power 12.04, biofilter 16.68; integrity 100. No failures yet, but thermal is shortest runway.
t=2390 S.1 | 
t=2390 S.1 | Problems: movement is slow and costly; must use observations while agents are in flight because issuing another action interrupts movement. Only one action can be commanded per tool call. Gathering one slot then returning is currently safest due travel time, though four-slot batching would be more efficient if runway permits.
t=2390 S.1 | 
t=2390 S.1 | Next: allow both agents to reach Z0. Process/deposit Agent 0’s ore first for thermal recovery, then Agent 1’s xenoflora for biofilter. Afterward send Agent 0 to Z3 for CryoCrystal and Agent 1 to Z1 for Xenoflora/Ore, maintaining parallel supply.
t=4622 S.2 compaction #2 tokens_before=120494 checkpoint_tick=4546 summary=ok (2379 chars verbatim below)
t=4622 S.2 | Plan: Maintain all three outpost subsystems through gather → return → process → deposit loops, prioritizing thermal first, then power, then biofilter. Avoid batching inventories for now because travel is long and subsystem buffers are low. Power is currently the emergency priority because its buffer reached zero; restore it quickly with CryoCrystal → FuelRod.
t=4622 S.2 | 
t=4622 S.2 | Current roles/tasks:
t=4622 S.2 | - Agent 0: carrying 5 CryoCrystal (quality 0.9), returning from Z3 to outpost Z0 on route R3. At tick 4546, route progress 0.132 toward Z0. After arrival, process slot 0 at station 0 (power is offline, so processing takes 60 ticks), then deposit the resulting ~3 FuelRod units immediately.
t=4622 S.2 | - Agent 1: idle at outpost Z0, empty inventory, clean, full energy. It can be sent to Z1 for Xenoflora or GeothermalOre after Agent 0 restores power, but thermal is also low and should be replenished soon.
t=4622 S.2 | 
t=4622 S.2 | Base at tick 4546: integrity ~60.0; thermal buffer ~6.27 (online but critical); power buffer 0, health ~86.7, offline; biofilter buffer ~17.54 (online). One offline subsystem drains integrity at 0.1/tick, so do not delay the FuelRod delivery. Power offline doubles processing duration.
t=4622 S.2 | 
t=4622 S.2 | Map/resources:
t=4622 S.2 | - Z0 outpost.
t=4622 S.2 | - Z1 via R0 length 134.2: GeothermalOre node 7 (~78 units, quality ~0.7) and Xenoflora node 8 (~72, quality ~0.7), always accessible.
t=4622 S.2 | - Z2 via R1 length 80: GeothermalOre node 9 (~30, quality ~0.5), always accessible.
t=4622 S.2 | - Z3 via R3 length 94.9: CryoCrystal node 10 (~75–80, quality ~0.9), always accessible.
t=4622 S.2 | - Z4 via Z3/R4: CryoCrystal node 11 (~120, quality ~0.8).
t=4622 S.2 | - Z5 nodes gated until thaw ≥0.50; Z6 ore gated until thaw ≥0.50. Current thaw is 0 everywhere.
t=4622 S.2 | - No contention currently; agents have gathered independently. Resources regenerate slowly.
t=4622 S.2 | 
t=4622 S.2 | Problems encountered: actions interrupt movement; attempting gather while on-route stopped Agent 1’s movement and required reissuing Move. Available-action listings sometimes show process while nearly on-route, but processing should only be commanded once the agent is physically in Z0. Integrity has already fallen from 100 to ~60 due the power outage, so restore power immediately.
t=4622 S.2 | 
t=4622 S.2 | Next: continue observing Agent 0 only until it reaches Z0, process its CryoCrystal, wait for completion, and deposit FuelRods. Then send Agent 1 to Z1 for Xenoflora or GeothermalOre, while Agent 0 handles whichever subsystem is shortest runway.

## X. STEP LIST
t=36 A0 observe() -> ok +35t [T 19.82 P 24.70 B 19.92]
t=50 A1 observe() -> ok +14t [T 19.75 P 24.59 B 19.88]
t=68 A0 move_to(target_zone=1) -> pending +18t [T 19.66 P 24.43 B 19.84]
t=85 A1 move_to(target_zone=3) -> pending +16t [T 19.57 P 24.29 B 19.80]
t=104 A0 observe() -> ok +18t [T 19.48 P 24.15 B 19.76]
t=156 A1 observe() -> ok +52t [T 19.22 P 23.72 B 19.64]
t=173 A0 observe() -> ok +17t [T 19.14 P 23.58 B 19.60]
t=191 A1 observe() -> ok +18t [T 19.05 P 23.43 B 19.56]
t=208 A0 observe() -> ok +17t [T 18.96 P 23.29 B 19.52]
t=222 A1 observe() -> ok +14t [T 18.89 P 23.18 B 19.49]
t=237 A0 observe() -> ok +15t [T 18.82 P 23.06 B 19.45]
t=255 A1 observe() -> ok +18t [T 18.73 P 22.91 B 19.41]
t=278 A0 observe() -> ok +23t [T 18.61 P 22.72 B 19.36]
t=304 A1 gather(resource_node=10) -> started +26t STALE(arrival_bet,age=49) [T 18.48 P 22.50 B 19.30]
t=322 A0 observe() -> ok +17t [T 18.39 P 22.36 B 19.26]
t=351 A1 move_to(target_zone=0) -> pending +29t STALE(ended,age=46) [T 18.24 P 22.11 B 19.19]
t=381 A0 gather(resource_node=7) -> started +29t STALE(arrival_bet,age=59) [T 18.09 P 21.87 B 19.12]
t=405 A0 observe() -> ok +23t [T 17.98 P 21.68 B 19.07]
t=422 A0 move_to(target_zone=0) -> pending +17t [T 17.89 P 21.53 B 19.03]
t=444 A1 observe() -> ok +21t [T 17.78 P 21.36 B 18.98]
t=462 A0 observe() -> ok +18t [T 17.69 P 21.21 B 18.94]
t=518 A1 observe() -> ok +56t [T 17.41 P 20.75 B 18.81]
t=564 A0 observe() -> ok +46t [T 17.18 P 20.38 B 18.70]
t=586 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=68) [T 17.07 P 20.19 B 18.65]
t=614 A0 observe() -> ok +27t [T 16.93 P 19.97 B 18.59]
t=635 A1 observe() -> ok +21t [T 16.83 P 19.79 B 18.54]
t=659 A1 deposit(target=0,slot=1) -> success +24t [T 16.70 P 22.59 B 18.48]
t=679 A0 observe() -> ok +19t [T 16.61 P 22.43 B 18.44]
t=703 A0 observe() -> ok +24t [T 16.49 P 22.24 B 18.38]
t=724 A0 process(input_slot=0,station=0) -> started +21t [T 16.38 P 22.06 B 18.33]
t=747 A0 observe() -> ok +22t [T 16.27 P 21.87 B 18.28]
t=770 A0 observe() -> ok +23t [T 16.15 P 21.69 B 18.23]
t=791 A0 deposit(target=0,slot=1) -> success +21t [T 19.04 P 21.51 B 18.18]
t=824 A1 move_to(target_zone=1) -> pending +32t [T 18.88 P 21.24 B 18.10]
t=851 A0 move_to(target_zone=3) -> pending +26t [T 18.74 P 21.01 B 18.04]
t=878 A1 observe() -> ok +26t [T 18.61 P 20.80 B 17.98]
t=926 A0 observe() -> ok +48t [T 18.37 P 20.41 B 17.87]
t=951 A1 observe() -> ok +25t [T 18.25 P 20.20 B 17.81]
t=975 A0 observe() -> ok +24t [T 18.13 P 20.01 B 17.76]
t=995 A1 observe() -> ok +20t [T 18.03 P 19.84 B 17.71]
t=1017 A0 observe() -> ok +22t [T 17.92 P 19.66 B 17.66]
t=1040 A1 observe() -> ok +23t [T 17.80 P 19.47 B 17.61]
t=1062 A0 observe() -> ok +22t [T 17.69 P 19.29 B 17.56]
t=1081 A0 gather(resource_node=10) -> started +19t [T 17.59 P 19.13 B 17.51]
t=1116 A1 observe() -> ok +34t [T 17.42 P 18.85 B 17.43]
t=1149 A1 gather(resource_node=8) -> started +33t [T 17.25 P 18.57 B 17.35]
t=1203 A0 observe() -> ok +53t [T 16.99 P 18.14 B 17.23]
t=1226 A0 move_to(target_zone=0) -> pending +23t [T 16.87 P 17.94 B 17.18]
t=1250 A1 observe() -> ok +23t [T 16.75 P 17.75 B 17.12]
t=1278 A1 move_to(target_zone=0) -> pending +28t [T 16.61 P 17.51 B 17.06]
t=1302 A0 observe() -> ok +23t [T 16.49 P 17.32 B 17.01]
t=1324 A1 observe() -> ok +22t [T 16.38 P 17.14 B 16.95]
t=1348 A0 observe() -> ok +24t [T 16.26 P 16.95 B 16.90]
t=1370 A1 observe() -> ok +22t [T 16.15 P 16.77 B 16.85]
t=1396 A0 observe() -> ok +26t [T 16.02 P 16.55 B 16.79]
t=1479 A1 observe() -> ok +83t [T 15.61 P 15.87 B 16.60]
t=1515 A0 process(input_slot=0,station=0) -> started +36t STALE(arrival_bet,age=119) [T 15.42 P 15.57 B 16.51]
t=1543 A1 observe() -> ok +27t [T 15.29 P 15.35 B 16.45]
t=1568 A0 observe() -> ok +25t [T 15.16 P 15.14 B 16.39]
t=1594 A0 deposit(target=0,slot=1) -> success +26t [T 15.03 P 17.92 B 16.33]
t=1622 A1 observe() -> ok +27t [T 14.89 P 17.70 B 16.27]
t=1663 A1 process(input_slot=0,station=0) -> started +41t [T 14.68 P 17.36 B 16.17]
t=1688 A1 observe() -> ok +24t [T 14.56 P 17.16 B 16.12]
t=1710 A1 observe() -> ok +22t [T 14.45 P 16.98 B 16.07]
t=1733 A1 deposit(target=0,slot=1) -> success +23t [T 14.33 P 16.78 B 18.01]
t=1772 A0 move_to(target_zone=1) -> pending +38t [T 14.14 P 16.46 B 17.92]
t=1804 A1 move_to(target_zone=1) -> pending +31t [T 13.98 P 16.20 B 17.85]
t=1831 A0 observe() -> ok +26t [T 13.85 P 15.99 B 17.79]
t=1857 A1 observe() -> ok +26t [T 13.72 P 15.77 B 17.73]
t=1887 A0 observe() -> ok +30t [T 13.57 P 15.53 B 17.66]
t=1911 A1 observe() -> ok +24t [T 13.45 P 15.33 B 17.60]
t=1934 A0 observe() -> ok +23t [T 13.33 P 15.14 B 17.55]
t=1961 A1 observe() -> ok +27t [T 13.20 P 14.92 B 17.49]
t=1987 A0 observe() -> ok +26t [T 13.07 P 14.71 B 17.43]
t=2012 A1 observe() -> ok +25t [T 12.94 P 14.50 B 17.37]
t=2041 A0 observe() -> ok +29t [T 12.80 P 14.26 B 17.31]
t=2066 A0 gather(resource_node=7) -> started +25t [T 12.67 P 14.05 B 17.25]
t=2090 A1 observe() -> ok +23t [T 12.55 P 13.86 B 17.19]
t=2115 A1 gather(resource_node=8) -> started +25t [T 12.42 P 13.65 B 17.13]
t=2140 A0 observe() -> ok +24t [T 12.30 P 13.45 B 17.08]
t=2161 A0 move_to(target_zone=0) -> pending +21t [T 12.19 P 13.27 B 17.03]
t=2204 A1 observe() -> ok +42t [T 11.98 P 12.93 B 16.93]
t=2231 A1 move_to(target_zone=0) -> pending +27t [T 11.84 P 12.70 B 16.87]
t=2264 A0 observe() -> ok +32t [T 11.68 P 12.44 B 16.79]
t=2289 A1 observe() -> ok +25t [T 11.56 P 12.23 B 16.73]
t=2312 A0 observe() -> ok +23t [T 11.44 P 12.04 B 16.68]
t=2412 A1 observe() -> ok +22t [T 10.94 P 11.22 B 16.45]
t=2429 A0 observe() -> ok +17t [T 10.86 P 11.08 B 16.41]
t=2450 A1 observe() -> ok +21t [T 10.75 P 10.91 B 16.36]
t=2465 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=36) [T 10.67 P 10.78 B 16.33]
t=2485 A0 observe() -> ok +19t [T 10.58 P 10.62 B 16.28]
t=2499 A0 observe() -> ok +14t [T 10.51 P 10.51 B 16.25]
t=2514 A0 deposit(target=0,slot=1) -> success +15t [T 13.43 P 10.38 B 16.21]
t=2531 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=81) [T 13.34 P 10.24 B 16.18]
t=2554 A0 move_to(target_zone=3) -> pending +22t [T 13.23 P 10.05 B 16.12]
t=2575 A1 observe() -> ok +20t [T 13.13 P 9.89 B 16.08]
t=2591 A1 deposit(target=0,slot=1) -> success +16t [T 13.04 P 9.75 B 18.04]
t=2609 A0 observe() -> ok +17t [T 12.96 P 9.61 B 18.00]
t=2629 A1 move_to(target_zone=1) -> pending +20t [T 12.85 P 9.43 B 17.95]
t=2651 A0 observe() -> ok +21t [T 12.75 P 9.26 B 17.90]
t=2694 A0 observe() -> ok +43t [T 12.53 P 8.91 B 17.80]
t=2715 A1 observe() -> ok +21t [T 12.43 P 8.74 B 17.75]
t=2736 A0 observe() -> ok +21t [T 12.32 P 8.57 B 17.71]
t=2764 A0 gather(resource_node=10) -> started +28t STALE(arrival_bet,age=28) [T 12.18 P 8.33 B 17.64]
t=2792 A1 observe() -> ok +27t [T 12.04 P 8.11 B 17.58]
t=2815 A0 observe() -> ok +23t [T 11.93 P 7.92 B 17.52]
t=2834 A0 move_to(target_zone=0) -> pending +19t [T 11.83 P 7.75 B 17.48]
t=2853 A1 observe() -> ok +18t [T 11.74 P 7.61 B 17.44]
t=2873 A1 gather(resource_node=8) -> failed_precondition valid=false +20t [T 11.63 P 7.43 B 17.39]
t=2893 A1 observe() -> ok +19t [T 11.54 P 7.28 B 17.35]
t=2927 A1 move_to(target_zone=1) -> pending +34t [T 11.36 P 6.99 B 17.26]
t=2953 A0 observe() -> ok +25t [T 11.24 P 6.79 B 17.21]
t=2974 A1 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=46) [T 11.13 P 6.61 B 17.16]
t=2994 A0 observe() -> ok +19t [T 11.03 P 6.45 B 17.11]
t=3018 A0 observe() -> ok +24t [T 10.91 P 6.25 B 17.06]
t=3041 A0 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=23) [T 10.79 P 6.06 B 17.00]
t=3063 A1 observe() -> ok +21t [T 10.69 P 5.88 B 16.95]
t=3082 A1 move_to(target_zone=0) -> pending +19t [T 10.59 P 5.72 B 16.91]
t=3141 A0 observe() -> ok +58t [T 10.30 P 5.24 B 16.77]
t=3163 A0 deposit(target=0,slot=1) -> success +22t [T 10.18 P 8.06 B 16.72]
t=3182 A1 observe() -> ok +18t [T 10.09 P 7.91 B 16.68]
t=3213 A1 observe() -> ok +31t [T 9.94 P 7.65 B 16.61]
t=3239 A1 observe() -> ok +26t [T 9.81 P 7.44 B 16.55]
t=3268 A0 move_to(target_zone=1) -> pending +29t [T 9.66 P 7.19 B 16.48]
t=3291 A1 observe() -> ok +22t [T 9.55 P 7.01 B 16.43]
t=3317 A0 observe() -> ok +26t [T 9.42 P 6.80 B 16.37]
t=3342 A1 observe() -> ok +25t [T 9.29 P 6.60 B 16.31]
t=3363 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=21) [T 9.18 P 6.42 B 16.26]
t=3386 A0 observe() -> ok +22t [T 9.07 P 6.24 B 16.21]
t=3409 A1 observe() -> ok +23t [T 8.96 P 6.05 B 16.16]
t=3444 A1 deposit(target=0,slot=1) -> success +35t [T 8.78 P 5.75 B 18.08]
t=3474 A1 move_to(target_zone=1) -> pending +29t [T 8.63 P 5.51 B 18.01]
t=3505 A0 observe() -> ok +30t [T 8.48 P 5.26 B 17.94]
t=3531 A0 observe() -> ok +26t [T 8.35 P 5.05 B 17.88]
t=3552 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=21) [T 8.24 P 4.87 B 17.83]
t=3586 A0 observe() -> ok +33t [T 8.07 P 4.60 B 17.75]
t=3608 A0 move_to(target_zone=0) -> pending +22t [T 7.96 P 4.41 B 17.70]
t=3632 A0 observe() -> ok +23t [T 7.84 P 4.22 B 17.65]
t=3654 A1 observe() -> ok +22t [T 7.73 P 4.04 B 17.59]
t=3689 A0 observe() -> ok +35t [T 7.56 P 3.75 B 17.51]
t=3721 A0 observe() -> ok +32t [T 7.40 P 3.49 B 17.44]
t=3748 A1 observe() -> ok +27t [T 7.26 P 3.27 B 17.38]
t=3769 A1 gather(resource_node=8) -> started +21t [T 7.15 P 3.09 B 17.33]
t=3794 A1 observe() -> ok +24t [T 7.03 P 2.89 B 17.27]
t=3821 A1 move_to(target_zone=0) -> pending +27t [T 6.89 P 2.66 B 17.21]
t=3856 A0 observe() -> ok +34t [T 6.72 P 2.38 B 17.13]
t=3912 A0 process(input_slot=0,station=0) -> started +56t STALE(arrival_bet,age=56) [T 6.44 P 1.91 B 17.00]
t=3940 A0 observe() -> ok +27t [T 6.30 P 1.69 B 16.94]
t=3961 A0 observe() -> ok +21t [T 6.20 P 1.52 B 16.89]
t=3988 A0 deposit(target=0,slot=1) -> success +27t [T 9.06 P 1.29 B 16.82]
t=4016 A1 observe() -> ok +27t [T 8.92 P 1.07 B 16.76]
t=4047 A1 observe() -> ok +31t [T 8.77 P 0.82 B 16.69]
t=4072 A1 observe() -> ok +25t [T 8.64 P 0.61 B 16.63]
t=4104 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=32) [T 8.48 P 0.34 B 16.56]
t=4133 A1 observe() -> ok +28t [T 8.34 P 0.11 B 16.49]
t=4166 A1 observe() -> ok +33t [T 8.17 P 0.00 B 16.42]
t=4193 A1 deposit(target=0,slot=1) -> success +27t [T 8.03 P 0.00 B 18.35]
t=4245 A0 move_to(target_zone=3) -> pending +51t [T 7.77 P 0.00 B 18.23]
t=4275 A0 observe() -> ok +29t [T 7.63 P 0.00 B 18.17]
t=4298 A0 observe() -> ok +23t [T 7.51 P 0.00 B 18.11]
t=4322 A0 observe() -> ok +24t [T 7.39 P 0.00 B 18.06]
t=4349 A0 observe() -> ok +27t [T 7.26 P 0.00 B 18.00]
t=4376 A0 observe() -> ok +27t [T 7.12 P 0.00 B 17.93]
t=4412 A0 observe() -> ok +36t [T 6.94 P 0.00 B 17.85]
t=4461 A0 gather(resource_node=10) -> started +49t STALE(arrival_bet,age=49) [T 6.69 P 0.00 B 17.74]
t=4496 A0 observe() -> ok +34t [T 6.52 P 0.00 B 17.66]
t=4521 A0 move_to(target_zone=0) -> pending +25t [T 6.39 P 0.00 B 17.60]
t=4546 A0 observe() -> ok +24t [T 6.27 P 0.00 B 17.54]
t=4641 A0 observe() -> ok +19t [T 5.80 P 0.00 B 17.32]
t=4656 A0 observe() -> ok +15t [T 5.72 P 0.00 B 17.29]
t=4668 A0 observe() -> ok +12t [T 5.66 P 0.00 B 17.26]
t=4688 A0 observe() -> ok +20t [T 5.56 P 0.00 B 17.22]
t=4700 A0 observe() -> ok +12t [T 5.50 P 0.00 B 17.19]
t=4718 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 5.41 P 0.00 B 17.15]
t=4738 A1 move_to(target_zone=1) -> pending +19t [T 5.31 P 0.00 B 17.10]
t=4755 A0 observe() -> ok +16t [T 5.23 P 0.00 B 17.06]
t=4777 A0 observe() -> ok +22t [T 5.12 P 0.00 B 17.01]
t=4797 A0 observe() -> ok +20t [T 5.02 P 0.00 B 16.97]
t=4814 A0 observe() -> ok +17t [T 4.93 P 0.00 B 16.93]
t=4830 A0 observe() -> ok +16t [T 4.85 P 0.00 B 16.89]
t=4847 A0 observe() -> ok +17t [T 4.77 P 0.00 B 16.85]
t=4861 A0 deposit(target=0,slot=1) -> success +14t [T 4.69 P 2.99 B 16.82]
t=4891 A0 move_to(target_zone=2) -> pending +29t [T 4.54 P 2.75 B 16.75]
t=4916 A1 observe() -> ok +24t [T 4.42 P 2.55 B 16.69]
t=4936 A0 observe() -> ok +20t [T 4.32 P 2.39 B 16.65]
t=4954 A0 observe() -> ok +18t [T 4.23 P 2.24 B 16.60]
t=5004 A1 observe() -> ok +50t [T 3.98 P 1.83 B 16.49]
t=5029 A1 observe() -> ok +25t [T 3.86 P 1.62 B 16.43]
t=5050 A1 gather(resource_node=8) -> started +21t [T 3.75 P 1.44 B 16.38]
t=5070 A0 gather(resource_node=9) -> started +19t STALE(arrival_bet,age=116) [T 3.65 P 1.28 B 16.34]
t=5105 A0 observe() -> ok +34t [T 3.48 P 1.00 B 16.26]
t=5130 A0 move_to(target_zone=0) -> pending +25t [T 3.35 P 0.79 B 16.20]
t=5153 A1 observe() -> ok +22t [T 3.24 P 0.61 B 16.15]
t=5170 A1 move_to(target_zone=0) -> pending +17t [T 3.15 P 0.46 B 16.11]
t=5197 A0 observe() -> ok +26t [T 3.02 P 0.24 B 16.05]
t=5221 A1 observe() -> ok +24t [T 2.90 P 0.05 B 15.99]
t=5263 A0 observe() -> ok +42t [T 2.69 P 0.00 B 15.89]
t=5283 A0 observe() -> ok +20t [T 2.59 P 0.00 B 15.85]
t=5303 A0 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=20) [T 2.48 P 0.00 B 15.80]
t=5324 A0 observe() -> ok +20t [T 2.38 P 0.00 B 15.75]
t=5347 A1 observe() -> ok +23t [T 2.27 P 0.00 B 15.70]
t=5368 A0 observe() -> ok +21t [T 2.16 P 0.00 B 15.65]
t=5398 A0 observe() -> ok +30t [T 2.01 P 0.00 B 15.58]
t=5437 A0 observe() -> ok +39t [T 1.82 P 0.00 B 15.49]
t=5498 A0 deposit(target=0,slot=1) -> success +61t [T 3.51 P 0.00 B 15.35]
