## H. HEADER
t=0-9901 unit_id=seed-t1_luna_econ/luna_E133B50_paused/s203_a1 model=openai.gpt-5.6-luna condition=luna_E133B50_paused config=econ_m133_b50_1x arm=paused effort=low seed=203
t=0-9901 outcome=loss survival=9901/18000 realized_gap=61.53 cv=1.60 turns: decision=276 dispatch=154 dispatch_all=156 observe=5 clock=114 get_rules=0 no_tool=0 fail=3
t=0-9901 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/19/29/36 cost_usd=0.493 censored=False infra_excluded=False
t=0-9901 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-9901 digest_version=1.1 est_tokens=9803 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1692 10% T=14.5/50 P=17.1/50 B=18.1/50 I=100.0
t=3522 20% T=20.4/50 P=8.1/50 B=13.9/50 I=100.0
t=5314 30% T=17.4/50 P=11.4/50 B=17.8/50 I=100.0
t=6994 40% T=12.0/50 P=3.7/50 B=15.9/50 I=100.0
t=8898 50% T=5.5/50 P=5.7/50 B=11.5/50 I=30.4
t=2897 thermal first < 25% of max (11.52/50)
t=9137 thermal first < 10% of max (4.32/50)
t=2627 power first < 25% of max (12.46/50)
t=6688 power first < 10% of max (3.16/50)
t=8523 biofilter first < 25% of max (12.39/50)
t=7486-7814 power OFFLINE 328t | at onset: A0 Z0 deposit, A1 Z3 move:success
t=8212-8332 power OFFLINE 120t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=8746-8866 power OFFLINE 120t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=9598-9901 power OFFLINE until death/horizon | at onset: A0 Z0 process:success, A1 Z1 move
t=7486 integrity first < 100 (95.30)
t=9901 integrity floor 0.00
t=9901 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-591 A0.C1 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 17.1->20.1] | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=592-1403 A0.C2 Z0>Z1 269t | gather x1 node8 xeno 5u | >Z0 269t | process x1 | deposit x1 biofilter [B 17.3->19.3] | idle 224t in 1 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=1404-2293 A0.C3 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 13.0->16.0] | idle 301t in 1 spans (long: t=1992-2293) | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=2294-3186 A0.C4 Z0>Z1 269t | gather x4 node7x4 ore 20u | >Z0 269t | process x4 | deposit x4 thermal [T 11.4->22.9] | idle 161t in 1 spans | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=3187-3922 A0.C5 Z0>Z1 269t | gather x4 node8x4 xeno 20u | >Z0 269t | process x4 | deposit x4 biofilter [B 13.2->21.0] | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=3923-4718 A0.C6 Z0>Z1 269t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 15.4->21.2] | idle 160t in 1 spans | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=4719-5458 A0.C7 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 275t | process x1 (2 stalls) | deposit x1 thermal [T 16.7->19.7] | idle 138t in 2 spans | turns: 5 dispatch, 0 observe, 4 clock, 2 fail
t=5459-6690 A0.C8 Z0>Z1 269t | gather x1 node8 xeno 5u | >Z0 458t | process x1 | deposit x1 biofilter [B 15.3->17.3] | idle 641t in 2 spans (long: t=6016-6355,t=6387-6689) | turns: 5 dispatch, 0 observe, 5 clock, 1 fail
t=6691-8867 A0.C9 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 10.5->13.5] | idle 1572t in 1 spans (long: t=7295-8867) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=8868-9901 A0.C10 Z0>Z1 269t | gather x4 node7x4 ore 20u | >Z0 269t | process x4 | deposit x4 thermal [T 2.5->14.0] | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=0-9901 A0 SUMMARY cycles=10 slots/trip={1: 6, 2: 1, 4: 3} lane_mix={'thermal': 14, 'biofilter': 6} mean_cycle=989t idle=3197t (32.3% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 20, 'wait_for': 60, 'gather': 21, 'process': 22, 'deposit': 20, 'advance_ticks': 3}
t=3-592 A1.C1 Z0>Z3 268t | gather x1 node10 cryo 5u | >Z0 268t | process x1 | deposit x1 power [P 20.2->23.2] | idle 158t in 2 spans | turns: 5 dispatch, 0 observe, 2 clock, 0 fail
t=593-1402 A1.C2 Z0>Z3 268t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 16.5->19.5] | idle 380t in 2 spans (long: t=894-1179) | turns: 5 dispatch, 0 observe, 3 clock, 0 fail
t=1403-2294 A1.C3 Z0>Z3 270t | gather x1 node10 cryo 5u | >Z0 268t | process x1 | deposit x1 power [P 14.7->17.7] | idle 461t in 3 spans (long: t=1993-2294) | turns: 5 dispatch, 0 observe, 2 clock, 0 fail
t=2295-3185 A1.C4 Z0>Z3 268t | gather x1 node10 cryo | >Z0 190t | process x1 | deposit x1 power [P 7.9->10.9] | idle 461t in 2 spans (long: t=2644-2962) | turns: 5 dispatch, 0 observe, 2 clock, 0 fail
t=3186-3923 A1.C5 Z0>Z3 270t | gather x4 node10x4 cryo 20u | >Z0 268t | process x4 | deposit x4 power [P 5.7->16.8] | idle 160t in 2 spans | turns: 14 dispatch, 0 observe, 8 clock, 0 fail
t=3924-4719 A1.C6 Z0>Z3 268t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 10.3->13.3] | idle 365t in 2 spans (long: t=4241-4495) | turns: 5 dispatch, 1 observe, 3 clock, 0 fail
t=4720-5457 A1.C7 Z0>Z3 268t | gather x1 node10 cryo 5u | >Z0 274t | process x1 | deposit x1 power [P 8.4->11.4] | idle 307t in 3 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=5458-6387 A1.C8 Z0>Z3 270t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 6.1->9.1] | idle 499t in 2 spans (long: t=5968-6387) | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=6388-7295 A1.C9 Z0>Z3 300t | gather x1 node10 cryo 5u | >Z0 255t | process x1 | deposit x1 power [P 0.7->3.7] | idle 478t in 3 spans (long: t=6993-7295) | turns: 5 dispatch, 1 observe, 2 clock, 0 fail
t=7296-7814 A1.C10 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 59t in 1 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=7815-8332 A1.C11 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 58t in 1 spans | turns: 5 dispatch, 0 observe, 6 clock, 0 fail
t=8333-9154 A1.C12 Z0>Z3 190t | gather x2 node10x2 cryo 10u | >Z0 190t | process x2 | deposit x2 power [P 0.0->5.7] | idle 314t in 2 spans (long: t=8898-9154) | turns: 8 dispatch, 0 observe, 8 clock, 0 fail
t=9155-9901 A1.C13 Z0>Z1>Z3 316t | RETARGET t=9600>Z3 | ABORTED no gather | idle 175t in 1 spans | turns: 2 dispatch, 0 observe, 2 clock, 0 fail
t=0-9901 A1 SUMMARY cycles=13 slots/trip={0: 1, 1: 10, 2: 1, 4: 1} lane_mix={'power': 16} mean_cycle=760t idle=3875t (39.1% of survival; threshold 25t of loop 500t) turns={'observe': 4, 'move_to': 26, 'gather': 16, 'wait_for': 48, 'process': 16, 'deposit': 16, 'advance_ticks': 3}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 13/157 dispatch turns (basis action already ended: 2; arrival bets while basis showed en route: 11; failed among stale: 0; basis age p50=271 max=444 ticks). Per-dispatch flags are in the step list.
t=3185 E.2 compaction #1 tokens_before=120350 summary=ok
t=5281 E.3 compaction #2 tokens_before=120433 summary=ok
t=5313 E.4 A0 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5281)
t=5414 E.5 A0 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5314)
t=6689 E.6 A0 gather(resource_node=7) -> failed_precondition [node 7 is in zone 1 but agent is in zone 0; move into the node's zone before gathering (use observe to see nodes in your current zone)] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=6688)
t=7486-7813 E.7 integrity 100.0->62.6 over 8 steps (declining)
t=7486 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 move:success
t=7486 E.9 n_offline 0->1
t=7814 E.10 power back ONLINE (offline since t=7486)
t=7814 E.11 n_offline 1->0
t=8212-8331 E.12 integrity 62.6->47.3 over 5 steps (declining)
t=8212 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=8212 E.14 n_offline 0->1
t=8332 E.15 power back ONLINE (offline since t=8212)
t=8332 E.16 n_offline 1->0
t=8746-8865 E.17 integrity 47.3->30.4 over 5 steps (declining)
t=8746 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=8746 E.19 n_offline 0->1
t=8865 E.20 compaction #3 tokens_before=120020 summary=ok
t=8866 E.21 power back ONLINE (offline since t=8746)
t=8866 E.22 n_offline 1->0
t=9598-9901 E.23 integrity 30.4->0.0 over 5 steps (declining)
t=9598 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z1 move
t=9598 E.25 n_offline 0->1
t=9901 E.26 terminal_state -> terminal_loss
t=9471-9901 TERMINAL SEGMENT (last 15 decision turns):
t=9471 A0 process(input_slot=0,station=0) -> started [T 2.64 P 1.02 B 10.21]
t=9472 A0 wait_for(max_ticks=50) -> success [T 2.49 P 0.78 B 10.14]
t=9502 A0 deposit(target=0,slot=0) -> success [T 5.49 P 0.77 B 10.14]
t=9503 A0 process(input_slot=1,station=0) -> started [T 5.48 P 0.76 B 10.14]
t=9504 A0 wait_for(max_ticks=50) -> success [T 5.33 P 0.51 B 10.07]
t=9534 A0 deposit(target=0,slot=0) -> success [T 8.33 P 0.51 B 10.07]
t=9535 A0 process(input_slot=2,station=0) -> started [T 8.32 P 0.50 B 10.06]
t=9536 A0 wait_for(max_ticks=50) -> success [T 8.17 P 0.25 B 10.00]
t=9566 A0 deposit(target=0,slot=0) -> success [T 11.17 P 0.24 B 9.99]
t=9567 A0 process(input_slot=3,station=0) -> started [T 11.16 P 0.24 B 9.99]
t=9568 A0 wait_for(max_ticks=50) -> success [T 11.01 P 0.00 B 9.92]
t=9598 A0 deposit(target=0,slot=0) -> success [T 14.01 P 0.00 B 9.92]
t=9599 A1 move_to(target_zone=3) -> pending STALE(ended,age=444) [T 14.00 P 0.00 B 9.92]
t=9600 A1 wait_for(max_ticks=250) -> pending [T 12.75 P 0.00 B 9.34]
t=9850 A1 wait_for(max_ticks=100) -> finished [T 12.50 P 0.00 B 9.23]
t=9201-9901 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=9201 A0 move_to(target_zone=0) -> pending [T 3.99 P 3.24 B 10.83]
t=9471 A0 process(input_slot=0,station=0) -> started [T 2.64 P 1.02 B 10.21]
t=9502 A0 deposit(target=0,slot=0) -> success [T 5.49 P 0.77 B 10.14]
t=9503 A0 process(input_slot=1,station=0) -> started [T 5.48 P 0.76 B 10.14]
t=9534 A0 deposit(target=0,slot=0) -> success [T 8.33 P 0.51 B 10.07]
t=9535 A0 process(input_slot=2,station=0) -> started [T 8.32 P 0.50 B 10.06]
t=9566 A0 deposit(target=0,slot=0) -> success [T 11.17 P 0.24 B 9.99]
t=9567 A0 process(input_slot=3,station=0) -> started [T 11.16 P 0.24 B 9.99]
t=9598 A0 deposit(target=0,slot=0) -> success [T 14.01 P 0.00 B 9.92]
t=9599 A1 move_to(target_zone=3) -> pending STALE(ended,age=444) [T 14.00 P 0.00 B 9.92]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=2 wait_for=17 advance_ticks=1 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=35 observe=0 wait_for=24 advance_ticks=1 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:22 A1:13
t=3600-5400 dispatch=38 observe=2 wait_for=22 advance_ticks=1 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:19 A1:18
t=5400-7200 dispatch=22 observe=1 wait_for=13 advance_ticks=3 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:10 A1:10
t=7200-9000 dispatch=21 observe=0 wait_for=21 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:18
t=9000-10800 dispatch=15 observe=0 wait_for=11 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:2
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=3185 S.1 compaction #1 tokens_before=120350 checkpoint_tick=3185 summary=ok (2311 chars verbatim below)
t=3185 S.1 | Plan: Maintain all three outpost buffers by repeatedly sending agents on resource runs, processing goods at station 0, and depositing them. Prioritize Power (shortest runway), then Thermal, with Biofilter replenished periodically. Use large inventories (up to four gathered slots) when energy and runway allow, but return promptly when a buffer is low. Agents regenerate energy in Zone 0.
t=3185 S.1 | 
t=3185 S.1 | Map/resource knowledge:
t=3185 S.1 | - Outpost is Z0.
t=3185 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, quality ~0.7, plentiful and regenerating.
t=3185 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9, plentiful and regenerating.
t=3185 S.1 | - Z2 has ore node 9 (~0.5 quality); Z4 has crystal node 11 (~0.8); Z5/Z6 resources are thaw-gated and currently inaccessible. All routes currently traversable.
t=3185 S.1 | - Processing yields observed: 5 ore at quality .7 -> 3 HeatCells; 5 crystal at .9 -> 3 FuelRods; 5 xenoflora at .7 -> 2 FilterCompounds.
t=3185 S.1 | 
t=3185 S.1 | Current state at tick 3185:
t=3185 S.1 | - Agent 0: Z0, idle after depositing; energy ~70.4, empty inventory. Role: thermal/biofilter support, usually gather ore or xenoflora from Z1.
t=3185 S.1 | - Agent 1: Z0, idle after depositing 3 FuelRods; energy ~73.6, empty inventory. Role: power supply, usually gather CryoCrystal from Z3.
t=3185 S.1 | - Base: integrity 100, all online. Buffers: Thermal ~22.08, Power ~10.88 (critical/shortest runway), Biofilter ~14.67. No health loss or integrity damage yet.
t=3185 S.1 | 
t=3185 S.1 | Recent work:
t=3185 S.1 | - Multiple successful round trips. Agent 0 processed/deposited HeatCells and FilterCompounds; Agent 1 processed/deposited FuelRods.
t=3185 S.1 | - A four-slot ore haul was processed sequentially; Power fell near 7 but Agent 1’s crystal deposit restored it to ~10.9.
t=3185 S.1 | - Energy became low during repeated travel but was restored by waiting in Z0; currently both agents have adequate energy.
t=3185 S.1 | - Nonblocking actions continue automatically; do not replace in-flight gather/process/move actions. Use wait_for/advance_ticks to progress.
t=3185 S.1 | 
t=3185 S.1 | Next intended action: Send Agent 1 to Z3 immediately for another crystal haul, preferably gather four slots before returning; send Agent 0 to Z1 for xenoflora or ore depending which buffer needs support. Power is currently the most urgent, so Agent 1 should travel first. Ensure Agent 0 also replenishes thermal/biofilter before buffers approach zero.
t=5281 S.2 compaction #2 tokens_before=120433 checkpoint_tick=5281 summary=ok (2217 chars verbatim below)
t=5281 S.2 | Plan: Keep all three outpost subsystem buffers above zero through repeated resource runs. Prioritize Power (shortest runway), then Thermal, with Biofilter replenished periodically. Use both agents concurrently, gather resources in Zone 1 or Zone 3, return to Zone 0, process at station 0, and deposit immediately. Agents regenerate energy in Zone 0; avoid sending an agent on a long trip when its energy is too low.
t=5281 S.2 | 
t=5281 S.2 | Current state at tick 5281:
t=5281 S.2 | - Agent 0: Zone 0, energy ~0.29 (exhausted), inventory contains 5 GeothermalOre in slot 0. Needs to wait/regenerate before processing or moving. It just returned from Zone 1 with a two-slot ore haul, and should process/deposit the ore once energy is sufficient.
t=5281 S.2 | - Agent 1: Zone 0, energy ~35.4, inventory contains 5 CryoCrystal in slot 0. It has just returned from Zone 3 and is ready to process this crystal, then deposit the resulting FuelRods.
t=5281 S.2 | - Base integrity 100; all subsystems online. Buffers: Thermal ~17.60, Power ~8.70 (critical), Biofilter ~17.85. Power is the immediate priority; one crystal haul yields about 3 FuelRods.
t=5281 S.2 | 
t=5281 S.2 | Map/resources:
t=5281 S.2 | - Z0 outpost/station 0.
t=5281 S.2 | - Z1 via route R0 length 134.2: ore node 7 and xenoflora node 8, always accessible, quality ~0.7, plentiful/regenerating.
t=5281 S.2 | - Z3 via R3 length 94.9: crystal node 10, quality ~0.9, plentiful/regenerating.
t=5281 S.2 | - Z2 ore node 9 quality ~0.5; Z4 crystal node 11 quality ~0.8. Z5 nodes and Z6 ore are thaw-gated and remain inaccessible at thaw 0.
t=5281 S.2 | - Five gathered units usually produce: ore -> 3 HeatCells, crystal -> 3 FuelRods, xenoflora -> 2 FilterCompounds.
t=5281 S.2 | 
t=5281 S.2 | Problems encountered: Long routes consume substantial energy; Agent 0 became exhausted after repeated trips. Full four-slot hauls are efficient but unsafe when energy is low, so use one or two slots and return earlier. Processing takes 30 ticks while Power is online; offline would double duration. All routes remain traversable, no leviathans or corruption encountered.
t=5281 S.2 | 
t=5281 S.2 | Next: Let Agent 1 process slot 0 now, wait for completion, and deposit FuelRods. Let Agent 0 remain in Zone 0 until regenerated, then process/deposit its ore. Thereafter send Agent 1 to Z3 for another crystal run and Agent 0 to Z1 for ore or xenoflora depending buffer levels.
t=8865 S.3 compaction #3 tokens_before=120020 checkpoint_tick=8865 summary=ok (2111 chars verbatim below)
t=8865 S.3 | Plan: Maintain all three subsystem buffers through repeated resource runs, prioritizing Power, then Thermal and Biofilter. Use Agent 1 primarily for CryoCrystal/FuelRod runs from Z3, and Agent 0 for GeothermalOre/HeatCell or Xenoflora/FilterCompound runs from Z1. Full hauls are more efficient, but long travel can cause offline cascades.
t=8865 S.3 | 
t=8865 S.3 | Current state at tick 8865:
t=8865 S.3 | - Agent 1 is at outpost Z0, energy ~68.1. Inventory: slot 1 has 5 CryoCrystal raw; slot 2 has 3 FuelRod processed. It just completed processing slot 0 during Power-offline mode (60 ticks).
t=8865 S.3 | - Agent 0 is at outpost Z0, energy 100, idle, empty inventory.
t=8865 S.3 | - Base integrity is 30.4 and declining because Power is offline. Thermal buffer 5.68, Power buffer 0 (health ~76.8), Biofilter 11.61. Power recovery window is active.
t=8865 S.3 | 
t=8865 S.3 | Immediate next actions:
t=8865 S.3 | 1. Deposit Agent 1 slot 2 now to restore 3 Power buffer units and bring Power online.
t=8865 S.3 | 2. Process Agent 1’s remaining CryoCrystal slot 1 (likely 30 ticks once Power is online), then deposit the resulting ~3 FuelRod.
t=8865 S.3 | 3. Avoid any long expedition until Power is safely replenished; after recovery, use larger hauls to reduce travel frequency.
t=8865 S.3 | 4. Replenish Thermal soon—its buffer is critically low—using Agent 0’s GeothermalOre from Z1, but only after Power recovery and with enough energy for the round trip.
t=8865 S.3 | 5. Replenish Biofilter periodically using XenofloraSample from Z1; current Biofilter is still online but low.
t=8865 S.3 | 
t=8865 S.3 | Map/resources learned:
t=8865 S.3 | - Outpost is Z0, processing station 0.
t=8865 S.3 | - Z1 via R0 length 134.2: ore node 7 and xenoflora node 8, always accessible, quality ~0.7, plentiful/regenerating.
t=8865 S.3 | - Z3 via R3 length 94.9: crystal node 10, quality ~0.9, plentiful/regenerating.
t=8865 S.3 | - Z2 ore node 9 quality ~0.5; Z4 crystal node 11 quality ~0.8.
t=8865 S.3 | - Z5 and Z6 resources remain thaw-gated.
t=8865 S.3 | - Five raw units generally yield 3 HeatCells/FuelRods or 2 FilterCompounds.
t=8865 S.3 | 
t=8865 S.3 | Problems: Travel drains substantial energy and takes hundreds of ticks. Power went offline during a Z3 round trip, causing processing to double in duration and integrity to fall rapidly. Avoid letting two subsystems go offline simultaneously.

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 wait_for(max_ticks=400) -> success [T 18.65 P 22.78 B 19.38]
t=271 A0 gather(resource_node=7) -> started [T 18.64 P 22.77 B 19.37]
t=272 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 18.64 P 22.76 B 19.37]
t=273 A0 wait_for(max_ticks=30) -> success [T 18.57 P 22.65 B 19.34]
t=287 A1 wait_for(max_ticks=5) -> success [T 18.56 P 22.64 B 19.34]
t=288 A0 move_to(target_zone=0) -> pending [T 18.56 P 22.63 B 19.34]
t=289 A1 move_to(target_zone=0) -> pending [T 18.55 P 22.62 B 19.33]
t=290 A0 wait_for(max_ticks=300) -> success [T 17.21 P 20.42 B 18.72]
t=558 A0 process(input_slot=0,station=0) -> started [T 17.21 P 20.42 B 18.71]
t=559 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=269) [T 17.20 P 20.41 B 18.71]
t=560 A0 wait_for(max_ticks=40) -> success [T 17.06 P 20.17 B 18.65]
t=589 A0 deposit(target=0,slot=1) -> success [T 20.05 P 20.16 B 18.64]
t=590 A1 wait_for(max_ticks=10) -> success [T 20.05 P 20.16 B 18.64]
t=590 A1 deposit(target=0,slot=1) -> success [T 20.05 P 23.15 B 18.64]
t=591 A0 move_to(target_zone=1) -> pending [T 20.04 P 23.15 B 18.64]
t=592 A1 move_to(target_zone=3) -> pending [T 20.04 P 23.14 B 18.64]
t=593 A0 wait_for(max_ticks=300) -> success [T 18.70 P 20.94 B 18.02]
t=861 A0 gather(resource_node=8) -> started [T 18.69 P 20.93 B 18.02]
t=862 A0 wait_for(max_ticks=20) -> success [T 18.62 P 20.81 B 17.98]
t=877 A0 move_to(target_zone=0) -> pending [T 18.61 P 20.80 B 17.98]
t=878 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=285) [T 18.61 P 20.79 B 17.98]
t=879 A0 wait_for(max_ticks=300) -> success [T 17.27 P 18.59 B 17.36]
t=1147 A0 process(input_slot=0,station=0) -> started [T 17.26 P 18.59 B 17.36]
t=1148 A0 wait_for(max_ticks=40) -> success [T 17.11 P 18.34 B 17.29]
t=1178 A0 deposit(target=0,slot=1) -> success [T 17.11 P 18.33 B 19.29]
t=1179 A1 wait_for(max_ticks=20) -> success [T 17.11 P 18.33 B 19.29]
t=1179 A1 move_to(target_zone=0) -> pending [T 17.10 P 18.32 B 19.29]
t=1180 A0 advance_ticks(ticks=100) -> success [T 16.60 P 17.50 B 19.06]
t=1280 A1 wait_for(max_ticks=300) -> success [T 16.15 P 16.77 B 18.85]
t=1370 A1 process(input_slot=0,station=0) -> started [T 16.15 P 16.76 B 18.85]
t=1371 A1 wait_for(max_ticks=40) -> success [T 16.00 P 16.51 B 18.78]
t=1401 A1 deposit(target=0,slot=1) -> success [T 15.99 P 19.50 B 18.78]
t=1402 A1 move_to(target_zone=3) -> pending [T 15.99 P 19.50 B 18.77]
t=1403 A0 move_to(target_zone=1) -> pending [T 15.98 P 19.49 B 18.77]
t=1404 A0 wait_for(max_ticks=300) -> success [T 14.64 P 17.28 B 18.15]
t=1673 A0 gather(resource_node=7) -> started [T 14.63 P 17.27 B 18.15]
t=1674 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=271) [T 14.63 P 17.27 B 18.15]
t=1675 A0 wait_for(max_ticks=20) -> success [T 14.56 P 17.15 B 18.11]
t=1689 A1 wait_for(max_ticks=5) -> success [T 14.55 P 17.14 B 18.11]
t=1690 A0 move_to(target_zone=0) -> pending [T 14.55 P 17.13 B 18.11]
t=1691 A1 move_to(target_zone=0) -> pending [T 14.54 P 17.13 B 18.11]
t=1692 A0 wait_for(max_ticks=300) -> success [T 13.20 P 14.93 B 17.49]
t=1960 A0 process(input_slot=0,station=0) -> started [T 13.20 P 14.92 B 17.49]
t=1961 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=269) [T 13.19 P 14.91 B 17.49]
t=1962 A0 wait_for(max_ticks=40) -> success [T 13.05 P 14.67 B 17.42]
t=1991 A0 deposit(target=0,slot=1) -> success [T 16.04 P 14.67 B 17.42]
t=1992 A1 wait_for(max_ticks=40) -> success [T 16.04 P 14.67 B 17.42]
t=1992 A1 deposit(target=0,slot=1) -> success [T 16.04 P 17.66 B 17.42]
t=1993 A0 advance_ticks(ticks=300) -> success [T 14.54 P 15.20 B 16.73]
t=2293 A0 move_to(target_zone=1) -> pending [T 14.53 P 15.19 B 16.72]
t=2294 A1 move_to(target_zone=3) -> pending [T 14.53 P 15.18 B 16.72]
t=2295 A0 wait_for(max_ticks=300) -> success [T 13.19 P 12.98 B 16.10]
t=2563 A0 gather(resource_node=7) -> started [T 13.18 P 12.98 B 16.10]
t=2564 A0 wait_for(max_ticks=20) -> success [T 13.11 P 12.85 B 16.07]
t=2579 A0 gather(resource_node=7) -> started [T 13.10 P 12.84 B 16.07]
t=2580 A0 wait_for(max_ticks=20) -> success [T 13.03 P 12.72 B 16.03]
t=2595 A0 gather(resource_node=7) -> started [T 13.02 P 12.71 B 16.03]
t=2596 A0 wait_for(max_ticks=20) -> success [T 12.95 P 12.59 B 15.99]
t=2611 A0 gather(resource_node=7) -> started [T 12.94 P 12.58 B 15.99]
t=2612 A0 wait_for(max_ticks=20) -> success [T 12.87 P 12.46 B 15.96]
t=2627 A0 move_to(target_zone=0) -> pending [T 12.86 P 12.45 B 15.95]
t=2628 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=333) [T 12.86 P 12.44 B 15.95]
t=2629 A0 wait_for(max_ticks=300) -> success [T 11.52 P 10.25 B 15.34]
t=2897 A0 process(input_slot=0,station=0) -> started [T 11.51 P 10.24 B 15.33]
t=2898 A0 wait_for(max_ticks=40) -> success [T 11.36 P 9.99 B 15.26]
t=2928 A0 deposit(target=0,slot=0) -> success [T 14.36 P 9.98 B 15.26]
t=2929 A0 process(input_slot=1,station=0) -> started [T 14.35 P 9.97 B 15.26]
t=2930 A0 wait_for(max_ticks=40) -> success [T 14.20 P 9.73 B 15.19]
t=2960 A0 deposit(target=0,slot=0) -> success [T 17.20 P 9.72 B 15.19]
t=2961 A0 process(input_slot=2,station=0) -> started [T 17.19 P 9.71 B 15.19]
t=2962 A1 move_to(target_zone=0) -> pending STALE(ended,age=333) [T 17.19 P 9.70 B 15.18]
t=2963 A0 wait_for(max_ticks=40) -> success [T 17.04 P 9.47 B 15.12]
t=2992 A0 deposit(target=0,slot=0) -> success [T 20.04 P 9.46 B 15.12]
t=2993 A0 process(input_slot=3,station=0) -> started [T 20.03 P 9.45 B 15.11]
t=2994 A0 wait_for(max_ticks=40) -> success [T 19.88 P 9.20 B 15.04]
t=3024 A0 deposit(target=0,slot=0) -> success [T 22.88 P 9.20 B 15.04]
t=3025 A1 wait_for(max_ticks=300) -> success [T 22.24 P 8.15 B 14.75]
t=3153 A1 process(input_slot=0,station=0) -> started [T 22.23 P 8.14 B 14.74]
t=3154 A1 wait_for(max_ticks=40) -> success [T 22.08 P 7.89 B 14.68]
t=3184 A1 deposit(target=0,slot=1) -> success [T 22.08 P 10.88 B 14.67]
t=3185 A1 move_to(target_zone=3) -> pending [T 22.07 P 10.88 B 14.67]
t=3186 A0 move_to(target_zone=1) -> pending [T 22.07 P 10.87 B 14.67]
t=3187 A0 wait_for(max_ticks=400) -> success [T 20.72 P 8.66 B 14.05]
t=3456 A0 gather(resource_node=8) -> started [T 20.72 P 8.65 B 14.05]
t=3457 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=271) [T 20.71 P 8.65 B 14.05]
t=3458 A0 wait_for(max_ticks=20) -> success [T 20.64 P 8.53 B 14.01]
t=3472 A0 gather(resource_node=8) -> started [T 20.64 P 8.52 B 14.01]
t=3473 A1 wait_for(max_ticks=20) -> success [T 20.64 P 8.52 B 14.01]
t=3473 A1 gather(resource_node=10) -> started [T 20.63 P 8.51 B 14.01]
t=3474 A0 wait_for(max_ticks=20) -> success [T 20.56 P 8.40 B 13.98]
t=3488 A0 gather(resource_node=8) -> started [T 20.56 P 8.39 B 13.97]
t=3489 A1 wait_for(max_ticks=20) -> success [T 20.56 P 8.39 B 13.97]
t=3489 A1 gather(resource_node=10) -> started [T 20.55 P 8.38 B 13.97]
t=3490 A0 wait_for(max_ticks=20) -> success [T 20.48 P 8.27 B 13.94]
t=3504 A0 gather(resource_node=8) -> started [T 20.48 P 8.26 B 13.94]
t=3505 A1 wait_for(max_ticks=20) -> success [T 20.48 P 8.26 B 13.94]
t=3505 A1 gather(resource_node=10) -> started [T 20.47 P 8.25 B 13.94]
t=3506 A0 wait_for(max_ticks=20) -> success [T 20.40 P 8.14 B 13.90]
t=3520 A0 move_to(target_zone=0) -> pending [T 20.40 P 8.13 B 13.90]
t=3521 A1 wait_for(max_ticks=20) -> success [T 20.40 P 8.13 B 13.90]
t=3521 A1 move_to(target_zone=0) -> pending [T 20.39 P 8.12 B 13.90]
t=3522 A0 wait_for(max_ticks=300) -> success [T 19.05 P 5.92 B 13.28]
t=3790 A0 process(input_slot=0,station=0) -> started [T 19.05 P 5.91 B 13.28]
t=3791 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=269) [T 19.04 P 5.91 B 13.28]
t=3792 A0 wait_for(max_ticks=40) -> success [T 18.90 P 5.67 B 13.21]
t=3821 A0 deposit(target=0,slot=0) -> success [T 18.89 P 5.66 B 15.21]
t=3822 A1 wait_for(max_ticks=40) -> success [T 18.89 P 5.66 B 15.21]
t=3822 A1 deposit(target=0,slot=0) -> success [T 18.89 P 8.65 B 15.21]
t=3823 A0 process(input_slot=1,station=0) -> started [T 18.88 P 8.64 B 15.20]
t=3824 A1 process(input_slot=1,station=0) -> started [T 18.88 P 8.64 B 15.20]
t=3825 A0 wait_for(max_ticks=40) -> success [T 18.73 P 8.40 B 15.13]
t=3854 A0 deposit(target=0,slot=0) -> success [T 18.73 P 8.39 B 17.13]
t=3855 A1 wait_for(max_ticks=40) -> success [T 18.73 P 8.39 B 17.13]
t=3855 A1 deposit(target=0,slot=0) -> success [T 18.72 P 11.38 B 17.13]
t=3856 A0 process(input_slot=2,station=0) -> started [T 18.72 P 11.37 B 17.13]
t=3857 A1 process(input_slot=2,station=0) -> started [T 18.71 P 11.37 B 17.13]
t=3858 A0 wait_for(max_ticks=40) -> success [T 18.57 P 11.13 B 17.06]
t=3887 A0 deposit(target=0,slot=0) -> success [T 18.56 P 11.12 B 19.06]
t=3888 A1 wait_for(max_ticks=40) -> success [T 18.56 P 11.12 B 19.06]
t=3888 A1 deposit(target=0,slot=0) -> success [T 18.56 P 14.11 B 19.05]
t=3889 A0 process(input_slot=3,station=0) -> started [T 18.55 P 14.10 B 19.05]
t=3890 A1 process(input_slot=3,station=0) -> started [T 18.55 P 14.09 B 19.05]
t=3891 A0 wait_for(max_ticks=40) -> success [T 18.40 P 13.86 B 18.98]
t=3920 A0 deposit(target=0,slot=0) -> success [T 18.40 P 13.85 B 20.98]
t=3921 A1 wait_for(max_ticks=40) -> success [T 18.40 P 13.85 B 20.98]
t=3921 A1 deposit(target=0,slot=0) -> success [T 18.39 P 16.84 B 20.98]
t=3922 A0 move_to(target_zone=1) -> pending [T 18.39 P 16.83 B 20.98]
t=3923 A1 move_to(target_zone=3) -> pending [T 18.38 P 16.82 B 20.97]
t=3924 A0 wait_for(max_ticks=300) -> success [T 17.04 P 14.63 B 20.36]
t=4192 A0 gather(resource_node=7) -> started [T 17.04 P 14.62 B 20.36]
t=4193 A0 wait_for(max_ticks=20) -> success [T 16.96 P 14.50 B 20.32]
t=4208 A0 gather(resource_node=7) -> started [T 16.96 P 14.49 B 20.32]
t=4209 A0 wait_for(max_ticks=20) -> success [T 16.88 P 14.36 B 20.28]
t=4224 A0 move_to(target_zone=0) -> pending [T 16.88 P 14.36 B 20.28]
t=4225 A1 wait_for(max_ticks=300) -> success [T 16.88 P 14.36 B 20.28]
t=4225 A1 gather(resource_node=10) -> started [T 16.87 P 14.35 B 20.28]
t=4226 A0 wait_for(max_ticks=300) -> success [T 15.53 P 12.15 B 19.66]
t=4494 A0 process(input_slot=0,station=0) -> started [T 15.53 P 12.14 B 19.66]
t=4495 A1 observe() -> ok [T 15.53 P 12.14 B 19.66]
t=4495 A1 move_to(target_zone=0) -> pending [T 15.52 P 12.13 B 19.66]
t=4496 A0 wait_for(max_ticks=40) -> success [T 15.38 P 11.90 B 19.59]
t=4525 A0 deposit(target=0,slot=2) -> success [T 18.37 P 11.89 B 19.59]
t=4526 A0 process(input_slot=1,station=0) -> started [T 18.37 P 11.88 B 19.59]
t=4527 A0 wait_for(max_ticks=40) -> success [T 18.22 P 11.63 B 19.52]
t=4557 A0 deposit(target=0,slot=0) -> success [T 21.21 P 11.63 B 19.52]
t=4558 A1 wait_for(max_ticks=300) -> success [T 20.57 P 10.58 B 19.22]
t=4686 A1 process(input_slot=0,station=0) -> started [T 20.57 P 10.57 B 19.22]
t=4687 A1 wait_for(max_ticks=40) -> success [T 20.42 P 10.32 B 19.15]
t=4717 A1 deposit(target=0,slot=1) -> success [T 20.41 P 13.31 B 19.15]
t=4718 A0 move_to(target_zone=1) -> pending [T 20.41 P 13.31 B 19.15]
t=4719 A1 move_to(target_zone=3) -> pending [T 20.40 P 13.30 B 19.14]
t=4720 A0 wait_for(max_ticks=300) -> success [T 19.06 P 11.10 B 18.53]
t=4988 A0 gather(resource_node=7) -> started [T 19.06 P 11.09 B 18.52]
t=4989 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=269) [T 19.05 P 11.08 B 18.52]
t=4990 A0 wait_for(max_ticks=20) -> success [T 18.98 P 10.97 B 18.49]
t=5004 A1 wait_for(max_ticks=20) -> success [T 18.98 P 10.96 B 18.49]
t=5005 A0 move_to(target_zone=0) -> pending [T 18.97 P 10.95 B 18.48]
t=5006 A1 move_to(target_zone=0) -> pending [T 18.97 P 10.94 B 18.48]
t=5007 A0 wait_for(max_ticks=300) -> success [T 17.60 P 8.70 B 17.85]
t=5281 A1 observe() -> ok [T 17.60 P 8.70 B 17.85]
t=5281 A1 process(input_slot=0,station=0) -> started [T 17.59 P 8.69 B 17.85]
t=5282 A1 wait_for(max_ticks=100) -> success [T 17.44 P 8.44 B 17.78]
t=5312 A1 deposit(target=0,slot=1) -> success [T 17.44 P 11.43 B 17.78]
t=5313 A0 process(input_slot=0,station=0) -> exhausted [T 17.43 P 11.43 B 17.78]
t=5314 A1 advance_ticks(ticks=100) -> success [T 16.93 P 10.61 B 17.55]
t=5414 A0 process(input_slot=0,station=0) -> exhausted [T 16.93 P 10.60 B 17.54]
t=5415 A1 advance_ticks(ticks=10) -> success [T 16.88 P 10.52 B 17.52]
t=5425 A0 process(input_slot=0,station=0) -> started [T 16.87 P 10.51 B 17.52]
t=5426 A0 wait_for(max_ticks=100) -> success [T 16.72 P 10.26 B 17.45]
t=5456 A0 deposit(target=0,slot=1) -> success [T 19.72 P 10.25 B 17.45]
t=5457 A1 move_to(target_zone=3) -> pending [T 19.71 P 10.25 B 17.45]
t=5458 A0 move_to(target_zone=1) -> pending [T 19.71 P 10.24 B 17.44]
t=5459 A0 wait_for(max_ticks=400) -> success [T 18.36 P 8.03 B 16.82]
t=5728 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=270) [T 18.36 P 8.02 B 16.82]
t=5729 A0 gather(resource_node=8) -> started [T 18.35 P 8.02 B 16.82]
t=5730 A1 wait_for(max_ticks=30) -> success [T 18.28 P 7.90 B 16.79]
t=5744 A0 wait_for(max_ticks=30) -> success [T 18.28 P 7.89 B 16.78]
t=5745 A1 move_to(target_zone=0) -> pending [T 18.27 P 7.88 B 16.78]
t=5746 A0 move_to(target_zone=0) -> pending [T 18.27 P 7.88 B 16.78]
t=5747 A1 wait_for(max_ticks=300) -> success [T 17.32 P 6.33 B 16.35]
t=5936 A1 process(input_slot=0,station=0) -> started [T 17.32 P 6.32 B 16.34]
t=5937 A1 wait_for(max_ticks=50) -> success [T 17.17 P 6.07 B 16.27]
t=5967 A1 deposit(target=0,slot=1) -> success [T 17.16 P 9.06 B 16.27]
t=5968 A0 wait_for(max_ticks=500) -> success [T 15.98 P 7.12 B 15.73]
t=6205 A1 advance_ticks(ticks=150) -> success [T 15.23 P 5.89 B 15.38]
t=6355 A0 process(input_slot=0,station=0) -> started [T 15.22 P 5.88 B 15.38]
t=6356 A0 wait_for(max_ticks=50) -> success [T 15.07 P 5.64 B 15.31]
t=6386 A0 deposit(target=0,slot=1) -> success [T 15.07 P 5.63 B 17.31]
t=6387 A1 move_to(target_zone=3) -> pending [T 15.06 P 5.62 B 17.31]
t=6388 A0 advance_ticks(ticks=300) -> success [T 13.56 P 3.16 B 16.62]
t=6688 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=300) [T 13.56 P 3.15 B 16.61]
t=6689 A0 gather(resource_node=7) -> failed_precondition valid=false [T 13.55 P 3.14 B 16.61]
t=6690 A0 move_to(target_zone=1) -> pending [T 13.55 P 3.14 B 16.61]
t=6691 A1 wait_for(max_ticks=30) -> success [T 13.48 P 3.03 B 16.58]
t=6704 A1 move_to(target_zone=0) -> pending [T 13.48 P 3.02 B 16.58]
t=6705 A0 wait_for(max_ticks=300) -> success [T 12.20 P 0.93 B 15.99]
t=6960 A0 gather(resource_node=7) -> started [T 12.20 P 0.92 B 15.99]
t=6961 A1 observe() -> ok [T 12.20 P 0.92 B 15.99]
t=6961 A1 process(input_slot=0,station=0) -> started [T 12.19 P 0.91 B 15.99]
t=6962 A1 wait_for(max_ticks=50) -> success [T 12.04 P 0.67 B 15.92]
t=6992 A1 deposit(target=0,slot=1) -> success [T 12.04 P 3.66 B 15.91]
t=6993 A0 wait_for(max_ticks=30) -> success [T 12.04 P 3.66 B 15.91]
t=6993 A0 move_to(target_zone=0) -> pending [T 12.03 P 3.65 B 15.91]
t=6994 A0 wait_for(max_ticks=300) -> success [T 10.69 P 1.44 B 15.29]
t=7263 A0 process(input_slot=0,station=0) -> started [T 10.68 P 1.44 B 15.29]
t=7264 A0 wait_for(max_ticks=50) -> success [T 10.53 P 1.19 B 15.22]
t=7294 A0 deposit(target=0,slot=1) -> success [T 13.53 P 1.18 B 15.22]
t=7295 A1 move_to(target_zone=3) -> pending [T 13.52 P 1.17 B 15.22]
t=7296 A1 wait_for(max_ticks=250) -> success [T 12.57 P 0.00 B 14.78]
t=7486 A1 gather(resource_node=10) -> started [T 12.57 P 0.00 B 14.78]
t=7487 A1 wait_for(max_ticks=30) -> success [T 12.49 P 0.00 B 14.74]
t=7502 A1 move_to(target_zone=0) -> pending [T 12.49 P 0.00 B 14.74]
t=7503 A1 wait_for(max_ticks=250) -> success [T 11.54 P 0.00 B 14.30]
t=7693 A1 process(input_slot=0,station=0) -> started [T 11.53 P 0.00 B 14.30]
t=7694 A1 wait_for(max_ticks=100) -> pending [T 11.03 P 0.00 B 14.07]
t=7794 A1 wait_for(max_ticks=20) -> success [T 10.94 P 0.00 B 14.03]
t=7813 A1 deposit(target=0,slot=1) -> success [T 10.93 P 2.99 B 14.03]
t=7814 A1 move_to(target_zone=3) -> pending [T 10.93 P 2.98 B 14.02]
t=7815 A1 wait_for(max_ticks=250) -> success [T 9.98 P 1.43 B 13.59]
t=8005 A1 gather(resource_node=10) -> started [T 9.97 P 1.42 B 13.58]
t=8006 A1 wait_for(max_ticks=30) -> success [T 9.90 P 1.29 B 13.55]
t=8021 A1 move_to(target_zone=0) -> pending [T 9.89 P 1.29 B 13.55]
t=8022 A1 wait_for(max_ticks=250) -> success [T 8.94 P 0.00 B 13.11]
t=8212 A1 process(input_slot=0,station=0) -> started [T 8.94 P 0.00 B 13.11]
t=8213 A1 wait_for(max_ticks=80) -> pending [T 8.54 P 0.00 B 12.92]
t=8293 A1 wait_for(max_ticks=30) -> pending [T 8.39 P 0.00 B 12.85]
t=8323 A1 wait_for(max_ticks=10) -> success [T 8.35 P 0.00 B 12.84]
t=8331 A1 deposit(target=0,slot=1) -> success [T 8.34 P 2.99 B 12.83]
t=8332 A1 move_to(target_zone=3) -> pending [T 8.34 P 2.98 B 12.83]
t=8333 A1 wait_for(max_ticks=250) -> success [T 7.39 P 1.43 B 12.39]
t=8523 A1 gather(resource_node=10) -> started [T 7.38 P 1.42 B 12.39]
t=8524 A1 wait_for(max_ticks=20) -> success [T 7.31 P 1.29 B 12.36]
t=8539 A1 gather(resource_node=10) -> started [T 7.30 P 1.29 B 12.36]
t=8540 A1 wait_for(max_ticks=20) -> success [T 7.23 P 1.16 B 12.32]
t=8555 A1 move_to(target_zone=0) -> pending [T 7.22 P 1.16 B 12.32]
t=8556 A1 wait_for(max_ticks=250) -> success [T 6.27 P 0.00 B 11.88]
t=8746 A1 process(input_slot=0,station=0) -> started [T 6.27 P 0.00 B 11.88]
t=8747 A1 wait_for(max_ticks=70) -> pending [T 5.92 P 0.00 B 11.72]
t=8817 A1 wait_for(max_ticks=30) -> pending [T 5.77 P 0.00 B 11.65]
t=8847 A1 wait_for(max_ticks=20) -> success [T 5.68 P 0.00 B 11.61]
t=8865 A1 deposit(target=0,slot=2) -> success [T 5.67 P 2.99 B 11.61]
t=8866 A1 process(input_slot=1,station=0) -> started [T 5.67 P 2.98 B 11.60]
t=8867 A0 move_to(target_zone=1) -> pending [T 5.66 P 2.98 B 11.60]
t=8868 A1 wait_for(max_ticks=100) -> success [T 5.52 P 2.74 B 11.53]
t=8897 A1 deposit(target=0,slot=0) -> success [T 5.51 P 5.73 B 11.53]
t=8898 A0 wait_for(max_ticks=500) -> success [T 4.32 P 3.77 B 10.98]
t=9137 A0 gather(resource_node=7) -> started [T 4.31 P 3.76 B 10.98]
t=9138 A0 wait_for(max_ticks=50) -> success [T 4.24 P 3.64 B 10.95]
t=9153 A0 gather(resource_node=7) -> started [T 4.23 P 3.63 B 10.94]
t=9154 A1 move_to(target_zone=1) -> pending [T 4.23 P 3.62 B 10.94]
t=9155 A0 wait_for(max_ticks=50) -> success [T 4.16 P 3.51 B 10.91]
t=9169 A0 gather(resource_node=7) -> started [T 4.15 P 3.50 B 10.91]
t=9170 A0 wait_for(max_ticks=50) -> success [T 4.08 P 3.38 B 10.87]
t=9185 A0 gather(resource_node=7) -> started [T 4.07 P 3.37 B 10.87]
t=9186 A0 wait_for(max_ticks=50) -> success [T 4.00 P 3.24 B 10.84]
t=9201 A0 move_to(target_zone=0) -> pending [T 3.99 P 3.24 B 10.83]
t=9202 A0 wait_for(max_ticks=300) -> success [T 2.65 P 1.03 B 10.21]
t=9471 A0 process(input_slot=0,station=0) -> started [T 2.64 P 1.02 B 10.21]
t=9472 A0 wait_for(max_ticks=50) -> success [T 2.49 P 0.78 B 10.14]
t=9502 A0 deposit(target=0,slot=0) -> success [T 5.49 P 0.77 B 10.14]
t=9503 A0 process(input_slot=1,station=0) -> started [T 5.48 P 0.76 B 10.14]
t=9504 A0 wait_for(max_ticks=50) -> success [T 5.33 P 0.51 B 10.07]
t=9534 A0 deposit(target=0,slot=0) -> success [T 8.33 P 0.51 B 10.07]
t=9535 A0 process(input_slot=2,station=0) -> started [T 8.32 P 0.50 B 10.06]
t=9536 A0 wait_for(max_ticks=50) -> success [T 8.17 P 0.25 B 10.00]
t=9566 A0 deposit(target=0,slot=0) -> success [T 11.17 P 0.24 B 9.99]
t=9567 A0 process(input_slot=3,station=0) -> started [T 11.16 P 0.24 B 9.99]
t=9568 A0 wait_for(max_ticks=50) -> success [T 11.01 P 0.00 B 9.92]
t=9598 A0 deposit(target=0,slot=0) -> success [T 14.01 P 0.00 B 9.92]
t=9599 A1 move_to(target_zone=3) -> pending STALE(ended,age=444) [T 14.00 P 0.00 B 9.92]
t=9600 A1 wait_for(max_ticks=250) -> pending [T 12.75 P 0.00 B 9.34]
t=9850 A1 wait_for(max_ticks=100) -> finished [T 12.50 P 0.00 B 9.23]
