## H. HEADER
t=0-8439 unit_id=econ-probe-lrate-luna/luna_E133B50_replay_f4/s0_a1 model=openai.gpt-5.6-luna condition=luna_E133B50_replay_f4 config=econ_m133_b50_1x arm=replay 16.0Hz effort=low seed=0
t=0-8439 outcome=loss survival=8439/18000 realized_gap=55.81 cv=1.07 turns: decision=341 dispatch=140 dispatch_all=141 observe=191 clock=0 get_rules=0 no_tool=0 fail=10
t=0-8439 compactions=4 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/13/34/36 cost_usd=0.630 censored=False infra_excluded=False
t=0-8439 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-8439 digest_version=1.1 est_tokens=11246 compressed=none warnings=0

## M. BUFFER MILESTONES
t=46 0% T=19.8/50 P=24.6/50 B=19.9/50 I=100.0
t=1781 10% T=14.1/50 P=16.4/50 B=17.9/50 I=100.0
t=3589 20% T=17.1/50 P=10.6/50 B=17.7/50 I=100.0
t=5398 30% T=8.0/50 P=7.7/50 B=19.6/50 I=100.0
t=7199 40% T=11.0/50 P=6.6/50 B=27.4/50 I=43.5
t=2107 thermal first < 25% of max (12.47/50)
t=2271 power first < 25% of max (12.38/50)
t=4272 power first < 10% of max (4.97/50)
t=6346-6907 power OFFLINE 561t | at onset: A0 Z3 gather, A1 R0>Z1@0.96 move:pending
t=8009-8439 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z1 gather
t=6346 integrity first < 100 (99.50)
t=8439 integrity floor 0.00
t=8439 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=92-2000 A0.C1 Z0>Z1 294t | gather x2 node7x2 ore 10u | >Z0 270t | process x1 | deposit x1 thermal [T 15.8->18.6] | idle 1265t in 4 spans (long: t=871-2000) | turns: 6 dispatch, 11 observe, 0 clock, 0 fail
t=2001-3618 A0.C2 Z0>Z1 270t | gather x3 node7x3 ore 20u | >Z0 273t | process x5 | deposit x4 thermal [T 8.6->18.5] | idle 774t in 9 spans (long: t=3301-3618) | turns: 14 dispatch, 14 observe, 0 clock, 1 fail
t=3619-4761 A0.C3 Z0>Z3 193t | gather x4 node10x4 cryo 20u | >Z0 189t | process x4 | deposit x4 power [P 4.2->13.2] | idle 427t in 9 spans | turns: 14 dispatch, 4 observe, 0 clock, 4 fail
t=4762-6058 A0.C4 Z0>Z1 268t | gather x4 node7x4 ore 15u | >Z0 278t | process x4 (1 stalls) | deposit x4 thermal [T 7.1->17.2] | idle 459t in 11 spans | turns: 14 dispatch, 14 observe, 0 clock, 2 fail
t=6059-7219 A0.C5 Z0>Z3 189t | gather x3 node10x3 cryo 15u | >Z0 215t | process x3 | deposit x3 power [P 0.0->7.2] | idle 579t in 10 spans | turns: 11 dispatch, 18 observe, 0 clock, 1 fail
t=7220-8439 A0.C6 Z0>Z1 278t | gather x4 node7x4 ore 15u | >Z0 298t | process x2 | deposit x2 thermal [T 6.0->11.0] | idle 442t in 6 spans | turns: 10 dispatch, 24 observe, 0 clock, 0 fail
t=0-8439 A0 SUMMARY cycles=6 slots/trip={2: 1, 3: 2, 4: 3} lane_mix={'thermal': 13, 'power': 7} mean_cycle=1390t idle=3946t (46.8% of survival; threshold 25t of loop 500t) turns={'observe': 86, 'move_to': 12, 'gather': 22, 'process': 21, 'deposit': 22}
t=106-896 A1.C1 Z0>Z3 198t | gather x2 node10x2 cryo 10u | >Z0 209t | process x2 | deposit x2 power [P 19.1->24.2] | idle 294t in 7 spans | turns: 8 dispatch, 15 observe, 0 clock, 0 fail
t=897-2106 A1.C2 Z0>Z1 286t | gather x3 node8x3 xeno 15u | >Z0 280t | process x3 | deposit x3 biofilter [B 16.1->21.5] | idle 455t in 8 spans | turns: 11 dispatch, 32 observe, 0 clock, 0 fail
t=2107-3250 A1.C3 Z0>Z3 200t | gather x3 node10x3 cryo 15u | >Z0 199t | process x3 | deposit x3 power [P 7.9->14.1] | idle 576t in 9 spans | turns: 11 dispatch, 15 observe, 0 clock, 0 fail
t=3251-4796 A1.C4 Z0>Z1 268t | gather x4 node8x4 xeno 20u | >Z0 336t | process x4 | deposit x3 biofilter [B 16.1->21.5] | idle 789t in 13 spans | turns: 14 dispatch, 19 observe, 0 clock, 2 fail
t=4797-6089 A1.C5 Z0>Z1 270t | gather x3 node8x3 xeno 10u | >Z0 279t | process x3 | deposit x4 biofilter [B 19.1->26.2] | idle 592t in 11 spans | turns: 12 dispatch, 7 observe, 0 clock, 0 fail
t=6090-7352 A1.C6 Z0>Z1 281t | gather x3 node8x3 xeno 10u | >Z0 278t | process x3 | deposit x3 biofilter [B 24.0->29.3] | idle 528t in 10 spans | turns: 11 dispatch, 10 observe, 0 clock, 0 fail
t=7353-8439 A1.C7 Z0>Z1>Z3 306t | gather x2 node7x2 ore | idle 629t in 3 spans | turns: 4 dispatch, 6 observe, 0 clock, 0 fail
t=0-8439 A1 SUMMARY cycles=7 slots/trip={2: 2, 3: 4, 4: 1} lane_mix={'power': 5, 'biofilter': 13, 'thermal': 2} mean_cycle=1190t idle=3863t (45.8% of survival; threshold 25t of loop 500t) turns={'observe': 105, 'move_to': 15, 'gather': 20, 'process': 18, 'deposit': 20}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=21 p90=34 max=70 over 341 turns
t=0 E.2 STALE-basis dispatches: 40/150 dispatch turns (basis action already ended: 37; arrival bets while basis showed en route: 3; failed among stale: 8; basis age p50=56 max=207 ticks). Per-dispatch flags are in the step list.
t=2090 E.3 compaction #1 tokens_before=120691 summary=ok
t=2467 E.4 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=2408); STALE basis t=2408 showed gather in flight, ended ~t=2423
t=2903 E.5 INTERRUPT A0 deposit dispatched while process in flight (est end t=2911)
t=4042 E.6 compaction #2 tokens_before=121155 summary=ok
t=4105 E.7 A0 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=4088); STALE basis t=4088 showed gather in flight, ended ~t=4103
t=4171 E.8 A1 deposit(target=0,slot=0) -> failed_precondition [agent is on a route; must be in a zone to deposit] valid=false | at R0>Z0@0.91; inv [xeno5,xeno5,xeno5,xeno5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=4148)
t=4418 E.9 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,xeno5,xeno5]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=4360); STALE basis t=4360 showed process in flight, ended ~t=4390
t=4455 E.10 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=4399); STALE basis t=4399 showed process in flight, ended ~t=4429
t=4575 E.11 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=4516); STALE basis t=4516 showed process in flight, ended ~t=4546
t=4703 E.12 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=4631); STALE basis t=4631 showed process in flight, ended ~t=4661
t=5685 E.13 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=5629); STALE basis t=5629 showed process in flight, ended ~t=5659
t=6018 E.14 A0 process(input_slot=2,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=5956)
t=6150 E.15 compaction #3 tokens_before=120445 summary=ok
t=6346-6907 E.16 integrity 100.0->43.5 over 25 steps (declining)
t=6346 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 R0>Z1@0.96 move:pending
t=6346 E.18 n_offline 0->1
t=6749 E.19 A0 process(input_slot=1,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=6678); STALE basis t=6678 showed process in flight, ended ~t=6738
t=6907 E.20 power back ONLINE (offline since t=6346)
t=6907 E.21 n_offline 1->0
t=8009-8439 E.22 integrity 43.5->0.0 over 18 steps (declining)
t=8009 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z1 gather
t=8009 E.24 n_offline 0->1
t=8181 E.25 compaction #4 tokens_before=121377 summary=ok
t=8448 E.26 terminal_state -> terminal_loss
t=8034-8439 TERMINAL SEGMENT (last 15 decision turns):
t=8034 A1 observe() -> ok +25t [T 6.83 P 0.00 B 27.52]
t=8055 A1 gather(resource_node=7) -> started +21t [T 6.72 P 0.00 B 27.47]
t=8077 A0 observe() -> ok +21t [T 6.62 P 0.00 B 27.42]
t=8100 A1 observe() -> ok +23t [T 6.50 P 0.00 B 27.37]
t=8202 A0 observe() -> ok +21t [T 5.99 P 0.00 B 27.13]
t=8217 A0 deposit(target=0,slot=0) -> success +15t [T 8.91 P 0.00 B 27.10]
t=8269 A0 process(input_slot=1,station=0) -> started +51t [T 8.65 P 0.00 B 26.98]
t=8283 A1 move_to(target_zone=3) -> pending +13t [T 8.58 P 0.00 B 26.94]
t=8303 A0 observe() -> ok +19t [T 8.49 P 0.00 B 26.90]
t=8317 A1 observe() -> ok +14t [T 8.42 P 0.00 B 26.87]
t=8334 A0 observe() -> ok +17t [T 8.33 P 0.00 B 26.83]
t=8350 A0 observe() -> ok +16t [T 8.25 P 0.00 B 26.79]
t=8367 A0 observe() -> ok +17t [T 8.17 P 0.00 B 26.75]
t=8390 A0 observe() -> ok +23t [T 8.05 P 0.00 B 26.70]
t=8407 A0 deposit(target=0,slot=0) -> success +17t [T 10.96 P 0.00 B 26.66]
t=7582-8439 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=7582 A0 gather(resource_node=7) -> started +22t STALE(ended,age=22) [T 9.09 P 3.45 B 28.56]
t=7604 A0 gather(resource_node=7) -> started +21t STALE(ended,age=21) [T 8.98 P 3.27 B 28.51]
t=7658 A0 move_to(target_zone=0) -> pending +53t STALE(ended,age=53) [T 8.71 P 2.83 B 28.38]
t=7814 A1 gather(resource_node=7) -> started +23t [T 7.93 P 1.55 B 28.02]
t=8008 A0 process(input_slot=0,station=0) -> started +51t [T 6.96 P 0.00 B 27.58]
t=8055 A1 gather(resource_node=7) -> started +21t [T 6.72 P 0.00 B 27.47]
t=8217 A0 deposit(target=0,slot=0) -> success +15t [T 8.91 P 0.00 B 27.10]
t=8269 A0 process(input_slot=1,station=0) -> started +51t [T 8.65 P 0.00 B 26.98]
t=8283 A1 move_to(target_zone=3) -> pending +13t [T 8.58 P 0.00 B 26.94]
t=8407 A0 deposit(target=0,slot=0) -> success +17t [T 10.96 P 0.00 B 26.66]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=22 observe=57 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:16
t=1800-3600 dispatch=32 observe=43 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:17
t=3600-5400 dispatch=42 observe=26 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=6 | dispatch balance A0:20 A1:16
t=5400-7200 dispatch=39 observe=34 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:19 A1:17
t=7200-9000 dispatch=15 observe=31 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:5
t=914-1183 longest consecutive observe run: 13 turns, 269 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2090 S.1 compaction #1 tokens_before=120691 checkpoint_tick=2001 summary=ok (2537 chars verbatim below)
t=2090 S.1 | Plan: Maintain all three subsystem buffers by running parallel resource loops. Thermal uses HeatCells from GeothermalOre, power uses FuelRods from CryoCrystal, and biofilter uses FilterCompounds from XenofloraSample. Gather multiple 5-unit inventory slots per trip, return to Z0, process each raw slot at station 0, then deposit the resulting goods.
t=2090 S.1 | 
t=2090 S.1 | Map/resources learned:
t=2090 S.1 | - Outpost is Z0.
t=2090 S.1 | - Z1 is reachable via R0 (length 134.2, frozen) and contains node 7 GeothermalOre (quality ~0.7) and node 8 XenofloraSample (quality ~0.7), both always accessible. Quantities have remained plentiful (~65–75 after harvesting, with regeneration).
t=2090 S.1 | - Z3 is reachable via R3 (length 94.9, frozen) and contains node 10 CryoCrystal (quality ~0.9), always accessible. It remains plentiful (~70–76).
t=2090 S.1 | - Other known nodes: Z2 node 9 GeothermalOre (~0.5 quality), Z4 node 11 CryoCrystal (~0.8), Z5 nodes 12/13 gated until thaw 0.50, Z6 node 14 GeothermalOre gated until thaw 0.50.
t=2090 S.1 | - All routes currently traversable; thaw remains 0.00.
t=2090 S.1 | 
t=2090 S.1 | Previous successful deliveries:
t=2090 S.1 | - Agent 1 brought two CryoCrystal slots, processed each into 3 FuelRod, deposited 6 FuelRod total. Power buffer rose to ~24.
t=2090 S.1 | - Agent 0 brought two GeothermalOre slots, processed each into 3 HeatCell, deposited 6 HeatCell total. Thermal buffer rose to ~18.
t=2090 S.1 | - Agent 1 then gathered three XenofloraSample slots, processed all into 2 FilterCompound each, and deposited 6 FilterCompound total. Biofilter buffer rose to ~21.5.
t=2090 S.1 | - No integrity loss or subsystem outage occurred. Current base at about tick 2001: integrity 100, thermal ~13.0, power ~14.6, biofilter ~21.4, all online.
t=2090 S.1 | 
t=2090 S.1 | Current agent tasks:
t=2090 S.1 | - Agent 0: just dispatched from Z0 toward Z1 on R0 to gather more GeothermalOre for thermal. Inventory has one leftover GeothermalOre (5 units) in slot 1; after returning, process it too, then gather/process additional ore.
t=2090 S.1 | - Agent 1: idle in Z0 with empty inventory, ready to be sent for CryoCrystal (Z3) or Xenoflora (Z1). Power has the shortest runway, so prioritize a CryoCrystal trip next, while Agent 0 handles thermal.
t=2090 S.1 | 
t=2090 S.1 | Important mechanics/issues:
t=2090 S.1 | - Nonblocking gather/process actions continue automatically; do not replace them.
t=2090 S.1 | - Observe advances time and is needed to see completion/inventory. Movement trips are long (~268 ticks round-trip to Z1), so avoid unnecessary observations but poll periodically.
t=2090 S.1 | - Processing at station 0 takes 30 ticks while power online. Deposit is instant.
t=2090 S.1 | - Keep all three buffers replenished before they reach zero; current buffers are low but safe.
t=4042 S.2 compaction #2 tokens_before=121155 checkpoint_tick=3973 summary=ok (2005 chars verbatim below)
t=4042 S.2 | Plan: maintain all three outpost subsystem buffers through parallel resource loops. Thermal uses GeothermalOre → HeatCell, power uses CryoCrystal → FuelRod, and biofilter uses XenofloraSample → FilterCompound. Gather four inventory slots per trip, return to Z0, process each slot at station 0, and deposit promptly. Avoid interrupting in-flight actions; observations advance time and should be used sparingly.
t=4042 S.2 | 
t=4042 S.2 | Map/resources learned:
t=4042 S.2 | - Outpost Z0.
t=4042 S.2 | - Z1 via R0 (134.2 frozen): node 7 GeothermalOre, node 8 XenofloraSample, both always accessible and regenerating. Current approximate quantities: ore 65.6, xenoflora 54.9 after recent harvesting.
t=4042 S.2 | - Z3 via R3 (94.9 frozen): node 10 CryoCrystal, always accessible, current quantity ~58.2 after harvesting.
t=4042 S.2 | - Z2 node 9 GeothermalOre (~30, quality 0.5), Z4 node 11 CryoCrystal (~119, quality 0.8), both accessible.
t=4042 S.2 | - Z5 nodes 12 Xenoflora and 13 CryoCrystal gated until thaw ≥0.50; Z6 node 14 GeothermalOre gated until thaw ≥0.50. Thaw remains 0.00.
t=4042 S.2 | - No leviathans or corruption encountered.
t=4042 S.2 | 
t=4042 S.2 | Recent deliveries raised buffers safely. At snapshot around tick 3973: integrity 100; thermal ~15.14, power ~7.42 (critical/shortest runway), biofilter ~16.86; all online. Agent 0 is in Z3 gathering CryoCrystal; it has one completed 5-unit slot and an in-flight/just-dispatched gather for another slot. Agent 1 is returning from Z1 to Z0 on R0 with four XenofloraSample slots (20 raw total), heading home for biofilter processing.
t=4042 S.2 | 
t=4042 S.2 | Next actions:
t=4042 S.2 | 1. Let agent 0 finish filling up to four CryoCrystal slots, then return to Z0 and process/deposit FuelRods urgently because power buffer is lowest.
t=4042 S.2 | 2. Let agent 1 complete its return, process all four Xenoflora slots and deposit FilterCompounds.
t=4042 S.2 | 3. After power delivery, resume ore/thermal trips as needed. Use observations only to confirm arrivals/completions; never replace an in-flight gather/process/move accidentally. A prior mistake interrupted agent 0’s processing by depositing too early, requiring reprocessing.
t=6150 S.3 compaction #3 tokens_before=120445 checkpoint_tick=6090 summary=ok (2130 chars verbatim below)
t=6150 S.3 | Plan: Maintain all three outpost subsystem buffers with parallel resource loops. Thermal uses GeothermalOre → HeatCell, power uses CryoCrystal → FuelRod, and biofilter uses XenofloraSample → FilterCompound. Gather multiple 5-unit slots per trip, return to Z0, process each raw slot at station 0, then deposit processed outputs promptly. Prioritize power when critical, then thermal; avoid replacing in-flight actions. Observations advance time and should be minimized.
t=6150 S.3 | 
t=6150 S.3 | Map/resources:
t=6150 S.3 | - Outpost Z0.
t=6150 S.3 | - Z1 via R0, length 134.2 frozen: node 7 GeothermalOre and node 8 XenofloraSample, always accessible, regenerating.
t=6150 S.3 | - Z2 via R1, node 9 GeothermalOre, accessible but low quality (~0.5).
t=6150 S.3 | - Z3 via R3, length 94.9 frozen: node 10 CryoCrystal, accessible (~0.9 quality).
t=6150 S.3 | - Z4 via Z3-R4, node 11 CryoCrystal, accessible (~0.8 quality).
t=6150 S.3 | - Z5 nodes 12 Xenoflora and 13 CryoCrystal require thaw ≥0.50; inaccessible so far.
t=6150 S.3 | - Z6 node 14 GeothermalOre requires thaw ≥0.50; inaccessible.
t=6150 S.3 | - Thaw remains 0.00. No leviathans/corruption encountered.
t=6150 S.3 | 
t=6150 S.3 | Recent state around tick 6090:
t=6150 S.3 | - Integrity 100, all subsystems online.
t=6150 S.3 | - Thermal buffer ~16.55 (low), power ~2.06 (critical), biofilter ~25.99 (healthy).
t=6150 S.3 | - Agent 0 is moving from Z0 toward Z3 on route R3 to gather CryoCrystal for urgent power replenishment. Inventory empty; energy 100. Once in Z3, observe once if needed, gather node 10 repeatedly (likely 3–4 slots), return to Z0, process/deposit.
t=6150 S.3 | - Agent 1 is moving from Z0 toward Z1 on R0 to gather Xenoflora for biofilter. Inventory empty, energy 100. Gather node 8 repeatedly, then return/process/deposit.
t=6150 S.3 | 
t=6150 S.3 | Previous successful loops delivered HeatCells, FuelRods, and FilterCompounds. Processing outputs often replace raw input slots or appear in slot 0 when spare-slot behavior is involved; always inspect available depositable slots before depositing. Failed attempts occurred when depositing on-route, depositing an empty slot, or processing an already-processed/empty slot; these actions interrupt movement or in-flight work, so avoid them. Movement progresses automatically but may require an observe call to advance/reveal arrival.
t=8181 S.4 compaction #4 tokens_before=121377 checkpoint_tick=8100 summary=ok (2753 chars verbatim below)
t=8181 S.4 | Plan: Maintain all three subsystem buffers through parallel resource loops. Thermal uses GeothermalOre → HeatCell, power uses CryoCrystal → FuelRod, and biofilter uses XenofloraSample → FilterCompound. Gather four 5-unit slots per trip where possible, return to Z0, process each raw slot, then deposit processed goods promptly. Power is currently the most urgent because it has repeatedly gone offline; thermal is also low.
t=8181 S.4 | 
t=8181 S.4 | Map/resources learned:
t=8181 S.4 | - Outpost Z0.
t=8181 S.4 | - Z1 via R0 length 134.2: GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.7.
t=8181 S.4 | - Z2 via R1: GeothermalOre node 9, quality ~0.5.
t=8181 S.4 | - Z3 via R3: CryoCrystal node 10, quality ~0.9.
t=8181 S.4 | - Z4 via Z3-R4: CryoCrystal node 11, quality ~0.8.
t=8181 S.4 | - Z5 nodes 12/13 and Z6 node 14 remain inaccessible because thaw is still 0.00.
t=8181 S.4 | - Nodes regenerate. Node 7 was depleted from ~56 to ~28 after recent gathering; node 10 remains ~48; node 8 ~40. No contention, leviathans, or corruption.
t=8181 S.4 | 
t=8181 S.4 | Current state around tick 8100:
t=8181 S.4 | - Integrity ~33.8, but currently all subsystems except power status? Power is offline: buffer 0, health ~77.9; thermal buffer ~6.5, biofilter ~27.4. One offline subsystem causes rapid integrity drain (~0.1/tick plus effects), so power recovery is critical.
t=8181 S.4 | - Agent 0 is in Z0 processing four GeothermalOre slots. Its first process began at tick 8009 while power was online, then power went offline and processing duration doubled to 60 ticks. At tick 8100 it had ~26 ticks remaining; do not replace this in-flight process. Once completed, process/deposit the resulting HeatCells, then process the remaining ore slots. Thermal buffer is low but stable.
t=8181 S.4 | - Agent 1 is in Z1, gathering GeothermalOre node 7 for thermal support. Inventory currently has two 5-unit GeothermalOre slots; the last gather succeeded at tick 8071. Continue gathering until inventory is full if runway permits, then move to Z0 and process/deposit. However, if integrity becomes critical, return immediately.
t=8181 S.4 | 
t=8181 S.4 | Important mechanics/problems:
t=8181 S.4 | - Observe advances time and should be minimized, but is needed to reveal completion/arrival.
t=8181 S.4 | - Never issue process/gather/move on an agent with an in-flight action unless intentionally replacing it; prior redispatch interrupted processing.
t=8181 S.4 | - Processing while power offline takes 60 ticks; depositing fuel rods restored power successfully before.
t=8181 S.4 | - Depositable/processable slots must be checked from observation; processed outputs can appear in different slots.
t=8181 S.4 | - Movement is slow and route progress requires many ticks; agents consume energy on routes but regenerate at Z0.
t=8181 S.4 | - Recent successful recovery deposited 3 FuelRods twice, raising power buffer from 0 to ~7, but it has since drained to zero during the current long thermal return/process cycle.

## X. STEP LIST
t=46 A0 observe() -> ok +45t [T 19.77 P 24.62 B 19.89]
t=60 A1 observe() -> ok +14t [T 19.70 P 24.51 B 19.86]
t=91 A0 move_to(target_zone=1) -> pending +31t [T 19.54 P 24.25 B 19.79]
t=105 A1 move_to(target_zone=3) -> pending +13t [T 19.47 P 24.13 B 19.76]
t=131 A0 observe() -> ok +25t [T 19.35 P 23.93 B 19.70]
t=142 A1 observe() -> ok +11t [T 19.29 P 23.84 B 19.67]
t=161 A0 observe() -> ok +19t [T 19.20 P 23.68 B 19.63]
t=174 A1 observe() -> ok +13t [T 19.13 P 23.57 B 19.60]
t=209 A0 observe() -> ok +35t [T 18.96 P 23.29 B 19.52]
t=221 A1 observe() -> ok +12t [T 18.90 P 23.19 B 19.49]
t=238 A1 observe() -> ok +17t [T 18.81 P 23.05 B 19.45]
t=250 A0 observe() -> ok +12t [T 18.75 P 22.95 B 19.42]
t=272 A1 observe() -> ok +22t [T 18.64 P 22.77 B 19.37]
t=288 A1 observe() -> ok +16t [T 18.56 P 22.64 B 19.34]
t=304 A1 observe() -> ok +16t [T 18.48 P 22.51 B 19.30]
t=322 A1 gather(resource_node=10) -> started +18t [T 18.39 P 22.35 B 19.26]
t=343 A0 observe() -> ok +20t [T 18.29 P 22.19 B 19.21]
t=359 A1 observe() -> ok +16t [T 18.21 P 22.06 B 19.17]
t=385 A1 gather(resource_node=10) -> started +26t [T 18.07 P 21.83 B 19.11]
t=405 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=62) [T 17.97 P 21.67 B 19.07]
t=424 A1 observe() -> ok +18t [T 17.88 P 21.52 B 19.02]
t=442 A1 move_to(target_zone=0) -> pending +18t [T 17.79 P 21.37 B 18.98]
t=464 A0 gather(resource_node=7) -> started +21t STALE(ended,age=58) [T 17.68 P 21.19 B 18.93]
t=482 A0 observe() -> ok +17t [T 17.59 P 21.05 B 18.89]
t=501 A0 move_to(target_zone=0) -> pending +19t [T 17.49 P 20.88 B 18.85]
t=528 A1 observe() -> ok +26t [T 17.36 P 20.67 B 18.79]
t=551 A0 observe() -> ok +23t [T 17.25 P 20.48 B 18.73]
t=574 A1 observe() -> ok +23t [T 17.13 P 20.29 B 18.68]
t=611 A0 observe() -> ok +37t [T 16.95 P 19.99 B 18.59]
t=629 A1 observe() -> ok +18t [T 16.86 P 19.84 B 18.55]
t=652 A1 observe() -> ok +23t [T 16.74 P 19.65 B 18.50]
t=675 A1 process(input_slot=0,station=0) -> started +23t [T 16.62 P 19.46 B 18.45]
t=694 A0 observe() -> ok +18t [T 16.53 P 19.31 B 18.40]
t=716 A1 observe() -> ok +22t [T 16.42 P 19.13 B 18.35]
t=733 A1 deposit(target=0,slot=2) -> success +17t [T 16.33 P 21.98 B 18.31]
t=753 A1 process(input_slot=1,station=0) -> started +19t [T 16.23 P 21.82 B 18.27]
t=772 A0 observe() -> ok +18t [T 16.14 P 21.67 B 18.22]
t=790 A0 process(input_slot=0,station=0) -> started +18t [T 16.05 P 21.51 B 18.18]
t=809 A1 observe() -> ok +18t [T 15.96 P 21.37 B 18.14]
t=830 A1 deposit(target=0,slot=0) -> success +21t [T 15.85 P 24.19 B 18.09]
t=850 A0 observe() -> ok +19t [T 15.75 P 24.03 B 18.04]
t=870 A0 deposit(target=0,slot=2) -> success +20t [T 18.65 P 23.86 B 18.00]
t=896 A1 move_to(target_zone=1) -> pending +25t [T 18.52 P 23.64 B 17.94]
t=914 A1 observe() -> ok +17t [T 18.43 P 23.51 B 17.90]
t=933 A1 observe() -> ok +19t [T 18.34 P 23.35 B 17.85]
t=970 A1 observe() -> ok +37t [T 18.15 P 23.05 B 17.77]
t=992 A1 observe() -> ok +22t [T 18.04 P 22.87 B 17.72]
t=1012 A1 observe() -> ok +20t [T 17.94 P 22.70 B 17.67]
t=1040 A1 observe() -> ok +28t [T 17.80 P 22.47 B 17.61]
t=1058 A1 observe() -> ok +18t [T 17.71 P 22.32 B 17.57]
t=1080 A1 observe() -> ok +22t [T 17.60 P 22.14 B 17.52]
t=1099 A1 observe() -> ok +19t [T 17.51 P 21.99 B 17.47]
t=1119 A1 observe() -> ok +20t [T 17.41 P 21.82 B 17.43]
t=1142 A1 observe() -> ok +23t [T 17.29 P 21.64 B 17.37]
t=1161 A1 observe() -> ok +19t [T 17.20 P 21.48 B 17.33]
t=1183 A1 observe() -> ok +22t [T 17.09 P 21.30 B 17.28]
t=1227 A1 gather(resource_node=8) -> started +44t [T 16.86 P 20.93 B 17.18]
t=1249 A1 observe() -> ok +21t [T 16.76 P 20.76 B 17.13]
t=1270 A1 gather(resource_node=8) -> started +21t [T 16.65 P 20.58 B 17.08]
t=1291 A1 observe() -> ok +20t [T 16.55 P 20.41 B 17.03]
t=1311 A1 gather(resource_node=8) -> started +20t [T 16.44 P 20.24 B 16.98]
t=1343 A1 observe() -> ok +31t [T 16.29 P 19.99 B 16.91]
t=1363 A1 move_to(target_zone=0) -> pending +20t [T 16.18 P 19.82 B 16.86]
t=1386 A1 observe() -> ok +22t [T 16.07 P 19.64 B 16.81]
t=1411 A1 observe() -> ok +25t [T 15.95 P 19.43 B 16.75]
t=1452 A1 observe() -> ok +41t [T 15.74 P 19.09 B 16.66]
t=1476 A1 observe() -> ok +24t [T 15.62 P 18.90 B 16.60]
t=1514 A1 observe() -> ok +38t [T 15.43 P 18.59 B 16.52]
t=1536 A1 observe() -> ok +22t [T 15.32 P 18.41 B 16.47]
t=1556 A1 observe() -> ok +20t [T 15.22 P 18.24 B 16.42]
t=1579 A1 observe() -> ok +23t [T 15.11 P 18.05 B 16.37]
t=1601 A1 observe() -> ok +22t [T 15.00 P 17.87 B 16.32]
t=1621 A1 observe() -> ok +20t [T 14.90 P 17.71 B 16.27]
t=1644 A1 observe() -> ok +23t [T 14.78 P 17.52 B 16.22]
t=1672 A1 process(input_slot=0,station=0) -> started +28t [T 14.64 P 17.28 B 16.15]
t=1704 A1 observe() -> ok +31t [T 14.48 P 17.03 B 16.08]
t=1726 A1 deposit(target=0,slot=3) -> success +22t [T 14.37 P 16.84 B 18.03]
t=1751 A1 process(input_slot=1,station=0) -> started +24t [T 14.24 P 16.63 B 17.97]
t=1781 A1 observe() -> ok +29t [T 14.10 P 16.40 B 17.90]
t=1822 A1 observe() -> ok +41t [T 13.89 P 16.06 B 17.81]
t=1849 A1 deposit(target=0,slot=0) -> success +27t [T 13.75 P 15.83 B 19.74]
t=1874 A1 process(input_slot=2,station=0) -> started +24t [T 13.63 P 15.63 B 19.69]
t=1899 A1 observe() -> ok +24t [T 13.51 P 15.43 B 19.63]
t=1939 A1 observe() -> ok +40t [T 13.31 P 15.10 B 19.54]
t=1964 A1 deposit(target=0,slot=0) -> success +25t [T 13.18 P 14.89 B 21.48]
t=2000 A0 move_to(target_zone=1) -> pending +35t [T 13.00 P 14.59 B 21.40]
t=2106 A1 move_to(target_zone=3) -> pending +16t [T 12.47 P 13.72 B 21.15]
t=2121 A0 observe() -> ok +14t [T 12.40 P 13.61 B 21.12]
t=2139 A1 observe() -> ok +18t [T 12.31 P 13.46 B 21.08]
t=2167 A0 observe() -> ok +28t [T 12.17 P 13.23 B 21.02]
t=2185 A1 observe() -> ok +18t [T 12.08 P 13.08 B 20.97]
t=2201 A0 observe() -> ok +16t [T 12.00 P 12.95 B 20.94]
t=2216 A0 observe() -> ok +15t [T 11.92 P 12.83 B 20.90]
t=2238 A0 observe() -> ok +22t [T 11.81 P 12.65 B 20.85]
t=2256 A0 observe() -> ok +18t [T 11.72 P 12.50 B 20.81]
t=2271 A0 observe() -> ok +15t [T 11.65 P 12.38 B 20.78]
t=2289 A0 gather(resource_node=7) -> started +18t [T 11.55 P 12.22 B 20.73]
t=2307 A1 observe() -> ok +17t [T 11.47 P 12.08 B 20.69]
t=2328 A1 gather(resource_node=10) -> started +21t [T 11.36 P 11.90 B 20.64]
t=2350 A0 gather(resource_node=7) -> started +21t STALE(ended,age=60) [T 11.25 P 11.72 B 20.59]
t=2369 A1 observe() -> ok +18t [T 11.16 P 11.57 B 20.55]
t=2389 A1 gather(resource_node=10) -> started +20t [T 11.05 P 11.40 B 20.50]
t=2407 A0 gather(resource_node=7) -> started +17t STALE(ended,age=56) [T 10.96 P 11.26 B 20.46]
t=2430 A1 observe() -> ok +22t [T 10.85 P 11.07 B 20.41]
t=2448 A1 gather(resource_node=10) -> started +18t [T 10.76 P 10.92 B 20.37]
t=2467 A0 gather(resource_node=7) -> failed_precondition valid=false +18t STALE(ended,age=59) [T 10.66 P 10.76 B 20.32]
t=2496 A0 move_to(target_zone=0) -> pending +28t [T 10.52 P 10.53 B 20.26]
t=2514 A1 observe() -> ok +17t [T 10.43 P 10.39 B 20.22]
t=2533 A1 move_to(target_zone=0) -> pending +19t [T 10.33 P 10.22 B 20.17]
t=2555 A0 observe() -> ok +21t [T 10.23 P 10.05 B 20.12]
t=2574 A1 observe() -> ok +19t [T 10.13 P 9.89 B 20.08]
t=2596 A0 observe() -> ok +22t [T 10.02 P 9.71 B 20.03]
t=2615 A1 observe() -> ok +19t [T 9.93 P 9.56 B 19.98]
t=2658 A1 observe() -> ok +43t [T 9.71 P 9.21 B 19.89]
t=2675 A0 observe() -> ok +17t [T 9.63 P 9.07 B 19.85]
t=2696 A1 observe() -> ok +21t [T 9.52 P 8.89 B 19.80]
t=2714 A1 observe() -> ok +18t [T 9.43 P 8.75 B 19.76]
t=2733 A1 observe() -> ok +19t [T 9.34 P 8.59 B 19.71]
t=2752 A1 process(input_slot=0,station=0) -> started +19t [T 9.24 P 8.43 B 19.67]
t=2770 A0 observe() -> ok +17t [T 9.15 P 8.29 B 19.63]
t=2789 A0 process(input_slot=0,station=0) -> started +19t [T 9.05 P 8.12 B 19.58]
t=2818 A1 observe() -> ok +28t [T 8.91 P 7.89 B 19.52]
t=2838 A1 deposit(target=0,slot=3) -> success +20t [T 8.81 P 10.72 B 19.47]
t=2859 A1 process(input_slot=1,station=0) -> started +20t [T 8.70 P 10.55 B 19.42]
t=2880 A0 process(input_slot=1,station=0) -> started +20t STALE(ended,age=90) [T 8.60 P 10.38 B 19.37]
t=2903 A0 deposit(target=0,slot=0) -> success +22t [T 11.48 P 10.19 B 19.32]
t=2927 A0 process(input_slot=1,station=0) -> started +23t [T 11.36 P 9.99 B 19.26]
t=2950 A1 observe() -> ok +22t [T 11.25 P 9.81 B 19.21]
t=2974 A1 deposit(target=0,slot=0) -> success +24t [T 11.13 P 12.61 B 19.16]
t=2997 A1 process(input_slot=2,station=0) -> started +22t [T 11.01 P 12.42 B 19.10]
t=3018 A0 observe() -> ok +20t [T 10.91 P 12.25 B 19.06]
t=3049 A0 deposit(target=0,slot=0) -> success +31t [T 13.75 P 11.99 B 18.98]
t=3068 A0 process(input_slot=2,station=0) -> started +18t [T 13.66 P 11.84 B 18.94]
t=3091 A1 observe() -> ok +22t [T 13.55 P 11.65 B 18.89]
t=3161 A1 deposit(target=0,slot=0) -> success +70t [T 13.19 P 14.07 B 18.73]
t=3182 A0 observe() -> ok +20t [T 13.09 P 13.91 B 18.68]
t=3203 A0 deposit(target=0,slot=0) -> success +21t [T 15.98 P 13.73 B 18.63]
t=3225 A0 process(input_slot=3,station=0) -> started +21t [T 15.87 P 13.55 B 18.58]
t=3250 A1 move_to(target_zone=1) -> pending +24t [T 15.75 P 13.34 B 18.52]
t=3274 A0 observe() -> ok +23t [T 15.63 P 13.15 B 18.47]
t=3300 A0 deposit(target=0,slot=0) -> success +26t [T 18.50 P 12.93 B 18.41]
t=3327 A1 observe() -> ok +26t [T 18.37 P 12.72 B 18.35]
t=3352 A1 observe() -> ok +25t [T 18.24 P 12.51 B 18.29]
t=3375 A1 observe() -> ok +23t [T 18.13 P 12.33 B 18.24]
t=3395 A1 observe() -> ok +20t [T 18.03 P 12.16 B 18.19]
t=3415 A1 observe() -> ok +20t [T 17.93 P 12.00 B 18.14]
t=3436 A1 observe() -> ok +21t [T 17.82 P 11.83 B 18.10]
t=3458 A1 observe() -> ok +22t [T 17.71 P 11.65 B 18.05]
t=3479 A1 observe() -> ok +21t [T 17.61 P 11.47 B 18.00]
t=3499 A1 observe() -> ok +20t [T 17.51 P 11.31 B 17.95]
t=3519 A1 observe() -> ok +20t [T 17.41 P 11.15 B 17.91]
t=3546 A1 gather(resource_node=8) -> started +27t [T 17.27 P 10.92 B 17.84]
t=3568 A1 observe() -> ok +21t [T 17.16 P 10.74 B 17.79]
t=3588 A1 gather(resource_node=8) -> started +20t [T 17.06 P 10.57 B 17.74]
t=3618 A0 move_to(target_zone=3) -> pending +29t [T 16.91 P 10.33 B 17.68]
t=3653 A1 observe() -> ok +34t [T 16.74 P 10.05 B 17.60]
t=3675 A1 gather(resource_node=8) -> started +22t [T 16.62 P 9.86 B 17.54]
t=3711 A0 observe() -> ok +35t [T 16.45 P 9.57 B 17.46]
t=3738 A1 observe() -> ok +27t [T 16.31 P 9.35 B 17.40]
t=3762 A1 gather(resource_node=8) -> started +24t [T 16.19 P 9.14 B 17.34]
t=3791 A0 observe() -> ok +28t [T 16.05 P 8.91 B 17.28]
t=3812 A0 observe() -> ok +21t [T 15.94 P 8.74 B 17.23]
t=3854 A0 gather(resource_node=10) -> started +42t [T 15.73 P 8.39 B 17.13]
t=3881 A1 observe() -> ok +26t [T 15.60 P 8.18 B 17.07]
t=3903 A1 move_to(target_zone=0) -> pending +22t [T 15.48 P 7.99 B 17.02]
t=3927 A0 observe() -> ok +23t [T 15.37 P 7.80 B 16.97]
t=3949 A0 gather(resource_node=10) -> started +22t [T 15.25 P 7.61 B 16.91]
t=3973 A1 observe() -> ok +23t [T 15.14 P 7.42 B 16.86]
t=4060 A0 gather(resource_node=10) -> started +18t STALE(ended,age=110) [T 14.70 P 6.70 B 16.66]
t=4087 A0 gather(resource_node=10) -> started +26t STALE(ended,age=26) [T 14.56 P 6.48 B 16.60]
t=4105 A0 gather(resource_node=10) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 14.47 P 6.33 B 16.56]
t=4121 A0 move_to(target_zone=0) -> pending +15t [T 14.39 P 6.20 B 16.52]
t=4148 A1 observe() -> ok +26t [T 14.26 P 5.99 B 16.46]
t=4171 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +23t [T 14.14 P 5.79 B 16.40]
t=4188 A1 observe() -> ok +16t [T 14.06 P 5.66 B 16.37]
t=4239 A1 move_to(target_zone=0) -> pending +51t [T 13.80 P 5.23 B 16.25]
t=4271 A1 process(input_slot=0,station=0) -> started +31t [T 13.64 P 4.97 B 16.17]
t=4294 A1 observe() -> ok +22t [T 13.53 P 4.79 B 16.12]
t=4310 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=16) [T 13.45 P 4.65 B 18.08]
t=4329 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=207) [T 13.35 P 4.50 B 18.04]
t=4359 A1 process(input_slot=1,station=0) -> started +29t [T 13.20 P 4.25 B 17.97]
t=4377 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=47) [T 13.11 P 7.10 B 17.93]
t=4398 A0 process(input_slot=1,station=0) -> started +20t [T 13.01 P 6.93 B 17.88]
t=4418 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +19t STALE(ended,age=58) [T 12.91 P 6.77 B 17.84]
t=4437 A1 deposit(target=0,slot=0) -> success +18t [T 12.81 P 6.61 B 19.79]
t=4455 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=56) [T 12.72 P 6.46 B 19.75]
t=4473 A0 deposit(target=0,slot=0) -> success +17t [T 12.63 P 9.31 B 19.71]
t=4490 A1 process(input_slot=2,station=0) -> started +16t [T 12.55 P 9.17 B 19.67]
t=4515 A0 process(input_slot=2,station=0) -> started +24t [T 12.42 P 8.97 B 19.61]
t=4538 A1 observe() -> ok +22t [T 12.31 P 8.79 B 19.56]
t=4556 A1 deposit(target=0,slot=0) -> success +18t [T 12.22 P 8.63 B 21.52]
t=4575 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +18t STALE(ended,age=59) [T 12.12 P 8.48 B 21.47]
t=4611 A0 deposit(target=0,slot=0) -> success +35t [T 11.94 P 11.18 B 21.39]
t=4630 A0 process(input_slot=3,station=0) -> started +18t [T 11.85 P 11.03 B 21.35]
t=4663 A1 process(input_slot=3,station=0) -> started +32t [T 11.68 P 10.76 B 21.27]
t=4703 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +39t STALE(ended,age=72) [T 11.48 P 10.43 B 21.18]
t=4725 A0 deposit(target=0,slot=0) -> success +21t [T 11.37 P 13.25 B 21.13]
t=4761 A0 move_to(target_zone=1) -> pending +35t [T 11.19 P 12.95 B 21.05]
t=4796 A1 move_to(target_zone=1) -> pending +34t STALE(ended,age=132) [T 11.02 P 12.67 B 20.97]
t=4834 A0 observe() -> ok +37t [T 10.83 P 12.36 B 20.88]
t=4855 A1 observe() -> ok +21t [T 10.73 P 12.19 B 20.83]
t=4876 A0 observe() -> ok +21t [T 10.62 P 12.02 B 20.78]
t=4909 A0 observe() -> ok +33t [T 10.46 P 11.75 B 20.71]
t=4933 A1 observe() -> ok +24t [T 10.34 P 11.55 B 20.65]
t=4952 A0 observe() -> ok +19t [T 10.24 P 11.39 B 20.61]
t=4971 A0 observe() -> ok +19t [T 10.15 P 11.24 B 20.57]
t=4992 A0 observe() -> ok +21t [T 10.04 P 11.07 B 20.52]
t=5009 A0 observe() -> ok +17t [T 9.96 P 10.93 B 20.48]
t=5030 A0 observe() -> ok +21t [T 9.85 P 10.76 B 20.43]
t=5048 A0 gather(resource_node=7) -> started +18t [T 9.76 P 10.60 B 20.39]
t=5067 A1 observe() -> ok +18t [T 9.67 P 10.45 B 20.34]
t=5088 A0 gather(resource_node=7) -> started +21t STALE(ended,age=39) [T 9.56 P 10.27 B 20.29]
t=5112 A1 gather(resource_node=8) -> started +23t [T 9.44 P 10.07 B 20.24]
t=5134 A0 gather(resource_node=7) -> started +21t STALE(ended,age=45) [T 9.33 P 9.89 B 20.19]
t=5158 A1 gather(resource_node=8) -> started +23t STALE(ended,age=45) [T 9.21 P 9.70 B 20.13]
t=5179 A0 gather(resource_node=7) -> started +20t STALE(ended,age=44) [T 9.10 P 9.53 B 20.08]
t=5201 A1 gather(resource_node=8) -> started +21t STALE(ended,age=42) [T 8.99 P 9.34 B 20.03]
t=5238 A0 move_to(target_zone=0) -> pending +36t STALE(ended,age=58) [T 8.81 P 9.04 B 19.95]
t=5259 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=57) [T 8.70 P 8.87 B 19.90]
t=5300 A0 observe() -> ok +40t [T 8.50 P 8.54 B 19.81]
t=5333 A1 observe() -> ok +33t [T 8.34 P 8.27 B 19.73]
t=5398 A0 observe() -> ok +65t [T 8.01 P 7.74 B 19.58]
t=5419 A0 observe() -> ok +21t [T 7.91 P 7.57 B 19.53]
t=5442 A1 observe() -> ok +23t [T 7.79 P 7.38 B 19.48]
t=5466 A0 observe() -> ok +24t [T 7.67 P 7.18 B 19.43]
t=5485 A0 observe() -> ok +19t [T 7.58 P 7.02 B 19.38]
t=5517 A0 observe() -> ok +32t [T 7.42 P 6.76 B 19.31]
t=5538 A0 process(input_slot=0,station=0) -> started +21t [T 7.31 P 6.58 B 19.26]
t=5565 A1 observe() -> ok +26t [T 7.18 P 6.37 B 19.20]
t=5584 A1 process(input_slot=1,station=0) -> started +19t [T 7.08 P 6.20 B 19.15]
t=5606 A0 deposit(target=0,slot=0) -> success +21t STALE(ended,age=67) [T 9.97 P 6.02 B 19.10]
t=5628 A0 process(input_slot=1,station=0) -> started +21t [T 9.86 P 5.84 B 19.05]
t=5660 A1 deposit(target=0,slot=0) -> success +31t STALE(ended,age=75) [T 9.70 P 5.58 B 20.98]
t=5685 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +24t STALE(ended,age=56) [T 9.57 P 5.38 B 20.92]
t=5707 A0 deposit(target=0,slot=0) -> success +21t [T 12.46 P 5.20 B 20.87]
t=5730 A1 deposit(target=0,slot=1) -> success +22t [T 12.35 P 5.01 B 22.82]
t=5752 A0 process(input_slot=2,station=0) -> started +21t [T 12.24 P 4.83 B 22.77]
t=5771 A1 process(input_slot=2,station=0) -> started +18t [T 12.14 P 4.67 B 22.72]
t=5804 A1 observe() -> ok +32t [T 11.98 P 4.41 B 22.65]
t=5831 A1 deposit(target=0,slot=0) -> success +27t [T 11.84 P 4.18 B 24.58]
t=5856 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=103) [T 14.72 P 3.97 B 24.53]
t=5903 A0 process(input_slot=3,station=0) -> started +46t [T 14.48 P 3.59 B 24.42]
t=5932 A1 process(input_slot=3,station=0) -> started +28t [T 14.34 P 3.35 B 24.35]
t=5955 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=51) [T 17.22 P 3.16 B 24.30]
t=5979 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=46) [T 17.10 P 2.97 B 26.24]
t=6018 A0 process(input_slot=2,station=0) -> failed_precondition valid=false +38t [T 16.91 P 2.65 B 26.15]
t=6058 A0 move_to(target_zone=3) -> pending +39t [T 16.71 P 2.32 B 26.06]
t=6089 A1 move_to(target_zone=1) -> pending +30t [T 16.55 P 2.06 B 25.99]
t=6168 A0 observe() -> ok +18t [T 16.16 P 1.42 B 25.81]
t=6183 A1 observe() -> ok +15t [T 16.09 P 1.30 B 25.78]
t=6200 A0 observe() -> ok +17t [T 16.00 P 1.16 B 25.74]
t=6214 A0 observe() -> ok +14t [T 15.93 P 1.05 B 25.71]
t=6232 A0 observe() -> ok +18t [T 15.84 P 0.90 B 25.66]
t=6248 A0 observe() -> ok +16t [T 15.76 P 0.77 B 25.63]
t=6263 A0 gather(resource_node=10) -> started +15t [T 15.68 P 0.64 B 25.59]
t=6294 A1 observe() -> ok +30t [T 15.53 P 0.39 B 25.52]
t=6314 A0 gather(resource_node=10) -> started +20t STALE(ended,age=50) [T 15.43 P 0.22 B 25.47]
t=6346 A1 observe() -> ok +31t [T 15.27 P 0.00 B 25.40]
t=6371 A0 observe() -> ok +25t [T 15.15 P 0.00 B 25.35]
t=6387 A0 gather(resource_node=10) -> started +16t [T 15.06 P 0.00 B 25.31]
t=6409 A1 gather(resource_node=8) -> started +21t STALE(arrival_bet,age=63) [T 14.95 P 0.00 B 25.26]
t=6428 A0 observe() -> ok +18t [T 14.86 P 0.00 B 25.21]
t=6444 A0 move_to(target_zone=0) -> pending +16t [T 14.78 P 0.00 B 25.17]
t=6463 A1 gather(resource_node=8) -> started +18t STALE(ended,age=53) [T 14.68 P 0.00 B 25.13]
t=6482 A0 observe() -> ok +18t [T 14.59 P 0.00 B 25.09]
t=6527 A1 gather(resource_node=8) -> started +45t STALE(ended,age=63) [T 14.36 P 0.00 B 24.98]
t=6547 A0 observe() -> ok +19t [T 14.27 P 0.00 B 24.94]
t=6564 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=36) [T 14.18 P 0.00 B 24.90]
t=6587 A0 observe() -> ok +22t [T 14.07 P 0.00 B 24.85]
t=6604 A0 observe() -> ok +17t [T 13.98 P 0.00 B 24.81]
t=6625 A0 observe() -> ok +21t [T 13.88 P 0.00 B 24.76]
t=6660 A0 observe() -> ok +35t [T 13.70 P 0.00 B 24.68]
t=6677 A0 process(input_slot=0,station=0) -> started +17t [T 13.61 P 0.00 B 24.64]
t=6727 A1 observe() -> ok +49t [T 13.37 P 0.00 B 24.53]
t=6749 A0 process(input_slot=1,station=0) -> interrupted +22t STALE(ended,age=71) [T 13.25 P 0.00 B 24.47]
t=6775 A0 observe() -> ok +25t [T 13.13 P 0.00 B 24.42]
t=6803 A1 observe() -> ok +28t [T 12.99 P 0.00 B 24.35]
t=6825 A0 observe() -> ok +22t [T 12.88 P 0.00 B 24.30]
t=6843 A1 observe() -> ok +18t [T 12.79 P 0.00 B 24.26]
t=6861 A1 process(input_slot=0,station=0) -> started +18t [T 12.69 P 0.00 B 24.22]
t=6890 A0 observe() -> ok +28t [T 12.55 P 0.00 B 24.15]
t=6906 A0 deposit(target=0,slot=3) -> success +16t [T 12.47 P 2.99 B 24.11]
t=6923 A1 observe() -> ok +16t [T 12.39 P 2.86 B 24.08]
t=6945 A0 process(input_slot=0,station=0) -> started +22t [T 12.27 P 2.67 B 24.02]
t=6966 A1 observe() -> ok +20t [T 12.17 P 2.51 B 23.98]
t=6992 A1 deposit(target=0,slot=3) -> success +26t [T 12.04 P 2.29 B 25.91]
t=7013 A0 observe() -> ok +20t [T 11.94 P 2.12 B 25.87]
t=7034 A0 deposit(target=0,slot=1) -> success +21t [T 11.83 P 4.94 B 25.82]
t=7065 A0 process(input_slot=2,station=0) -> started +30t [T 11.67 P 4.69 B 25.75]
t=7086 A1 process(input_slot=1,station=0) -> started +20t [T 11.57 P 4.52 B 25.70]
t=7106 A0 observe() -> ok +19t [T 11.47 P 4.36 B 25.65]
t=7125 A0 deposit(target=0,slot=0) -> success +19t [T 11.37 P 7.20 B 25.61]
t=7146 A1 observe() -> ok +20t [T 11.27 P 7.03 B 25.56]
t=7171 A1 deposit(target=0,slot=0) -> success +25t [T 11.14 P 6.82 B 27.50]
t=7198 A1 process(input_slot=2,station=0) -> started +26t [T 11.01 P 6.60 B 27.44]
t=7219 A0 move_to(target_zone=1) -> pending +20t [T 10.90 P 6.43 B 27.39]
t=7242 A1 observe() -> ok +22t [T 10.79 P 6.24 B 27.34]
t=7259 A1 deposit(target=0,slot=0) -> success +17t [T 10.70 P 6.10 B 29.30]
t=7281 A0 observe() -> ok +21t [T 10.60 P 5.92 B 29.25]
t=7304 A0 observe() -> ok +23t [T 10.48 P 5.74 B 29.20]
t=7326 A0 observe() -> ok +22t [T 10.37 P 5.56 B 29.15]
t=7352 A1 move_to(target_zone=1) -> pending +26t [T 10.24 P 5.33 B 29.09]
t=7374 A0 observe() -> ok +21t [T 10.13 P 5.16 B 29.04]
t=7396 A1 observe() -> ok +22t [T 10.02 P 4.98 B 28.99]
t=7432 A0 observe() -> ok +36t [T 9.84 P 4.69 B 28.90]
t=7453 A0 observe() -> ok +21t [T 9.74 P 4.51 B 28.86]
t=7478 A1 observe() -> ok +25t [T 9.61 P 4.31 B 28.80]
t=7498 A0 observe() -> ok +20t [T 9.51 P 4.15 B 28.75]
t=7537 A0 gather(resource_node=7) -> started +39t [T 9.31 P 3.82 B 28.66]
t=7559 A0 gather(resource_node=7) -> started +21t STALE(ended,age=21) [T 9.20 P 3.64 B 28.61]
t=7582 A0 gather(resource_node=7) -> started +22t STALE(ended,age=22) [T 9.09 P 3.45 B 28.56]
t=7604 A0 gather(resource_node=7) -> started +21t STALE(ended,age=21) [T 8.98 P 3.27 B 28.51]
t=7658 A0 move_to(target_zone=0) -> pending +53t STALE(ended,age=53) [T 8.71 P 2.83 B 28.38]
t=7682 A0 observe() -> ok +23t [T 8.59 P 2.64 B 28.33]
t=7703 A0 observe() -> ok +21t [T 8.49 P 2.46 B 28.28]
t=7726 A0 observe() -> ok +23t [T 8.37 P 2.28 B 28.23]
t=7748 A0 observe() -> ok +22t [T 8.26 P 2.10 B 28.18]
t=7771 A0 observe() -> ok +23t [T 8.15 P 1.91 B 28.12]
t=7791 A1 observe() -> ok +20t [T 8.05 P 1.74 B 28.08]
t=7814 A1 gather(resource_node=7) -> started +23t [T 7.93 P 1.55 B 28.02]
t=7837 A0 observe() -> ok +22t [T 7.82 P 1.37 B 27.97]
t=7881 A0 observe() -> ok +44t [T 7.60 P 1.00 B 27.87]
t=7905 A0 observe() -> ok +24t [T 7.48 P 0.81 B 27.82]
t=7926 A0 observe() -> ok +21t [T 7.37 P 0.64 B 27.77]
t=7957 A0 observe() -> ok +31t [T 7.22 P 0.38 B 27.70]
t=8008 A0 process(input_slot=0,station=0) -> started +51t [T 6.96 P 0.00 B 27.58]
t=8034 A1 observe() -> ok +25t [T 6.83 P 0.00 B 27.52]
t=8055 A1 gather(resource_node=7) -> started +21t [T 6.72 P 0.00 B 27.47]
t=8077 A0 observe() -> ok +21t [T 6.62 P 0.00 B 27.42]
t=8100 A1 observe() -> ok +23t [T 6.50 P 0.00 B 27.37]
t=8202 A0 observe() -> ok +21t [T 5.99 P 0.00 B 27.13]
t=8217 A0 deposit(target=0,slot=0) -> success +15t [T 8.91 P 0.00 B 27.10]
t=8269 A0 process(input_slot=1,station=0) -> started +51t [T 8.65 P 0.00 B 26.98]
t=8283 A1 move_to(target_zone=3) -> pending +13t [T 8.58 P 0.00 B 26.94]
t=8303 A0 observe() -> ok +19t [T 8.49 P 0.00 B 26.90]
t=8317 A1 observe() -> ok +14t [T 8.42 P 0.00 B 26.87]
t=8334 A0 observe() -> ok +17t [T 8.33 P 0.00 B 26.83]
t=8350 A0 observe() -> ok +16t [T 8.25 P 0.00 B 26.79]
t=8367 A0 observe() -> ok +17t [T 8.17 P 0.00 B 26.75]
t=8390 A0 observe() -> ok +23t [T 8.05 P 0.00 B 26.70]
t=8407 A0 deposit(target=0,slot=0) -> success +17t [T 10.96 P 0.00 B 26.66]
