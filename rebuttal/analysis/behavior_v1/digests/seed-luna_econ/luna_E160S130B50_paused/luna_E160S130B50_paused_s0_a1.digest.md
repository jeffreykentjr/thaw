## H. HEADER
t=0-6990 unit_id=luna_E160S130B50_paused_s0_a1 model=openai.gpt-5.6-luna condition=luna_E160S130B50_paused config=econ_m160_s130_b50_1x arm=paused effort=low seed=0
t=0-6990 outcome=None survival=6990/18000 realized_gap=? cv=? turns: decision=315 dispatch=182 dispatch_all=184 observe=7 clock=124 get_rules=0 no_tool=0 fail=2
t=0-6990 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=? censored=None infra_excluded=None
t=0-6990 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-6990 digest_version=1.1 est_tokens=9388 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1765 10% T=21.4/50 P=16.6/50 B=21.1/50 I=100.0
t=3574 20% T=16.6/50 P=16.8/50 B=20.1/50 I=100.0
t=5393 30% T=17.6/50 P=22.9/50 B=23.1/50 I=100.0
t=3044 power first < 25% of max (10.05/50)
t=1 integrity floor 100.00
t=6990 horizon reached (None)

## T. TRIP/CYCLE TABLE
t=2-821 A0.C1 Z0>Z1 281t | gather x4 node7x2 node8x2 ore/xeno | process x3 | deposit x2 thermal [T 15.5->21.1] deposit x1 biofilter [B 17.8->19.8] | idle 357t in 1 spans (long: t=367-724) | turns: 11 dispatch, 2 observe, 8 clock, 1 fail
t=822-2029 A0.C2 Z0>Z1 271t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 270t | process x4 | deposit x2 thermal [T 17.2->23.0] deposit x2 biofilter [B 17.8->21.7] | idle 472t in 1 spans (long: t=1557-2029) | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=2030-3172 A0.C3 Z0>Z1 272t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 268t | process x4 | deposit x2 thermal [T 15.8->21.4] deposit x2 biofilter [B 18.5->22.3] | idle 378t in 1 spans (long: t=2794-3172) | turns: 14 dispatch, 0 observe, 11 clock, 0 fail
t=3173-4070 A0.C4 Z0>Z1 272t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 272t | process x4 | deposit x2 thermal [T 14.7->20.4] deposit x2 biofilter [B 19.2->23.0] | idle 128t in 2 spans | turns: 14 dispatch, 0 observe, 12 clock, 0 fail
t=4071-5122 A0.C5 Z0>Z1 269t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 269t | process x4 | deposit x2 thermal [T 15.8->21.4] deposit x2 biofilter [B 20.9->24.7] | idle 319t in 1 spans (long: t=4803-5122) | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=5123-5890 A0.C6 Z0>Z1 269t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 269t | process x4 | deposit x2 thermal [T 15.4->21.0] deposit x2 biofilter [B 22.0->25.8] | idle 33t in 1 spans | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=5891-6719 A0.C7 Z0>Z1 269t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 269t | process x4 | deposit x2 thermal [T 16.8->22.5] deposit x2 biofilter [B 23.9->27.7] | idle 97t in 1 spans | turns: 14 dispatch, 0 observe, 10 clock, 0 fail
t=6720-6990 A0.C8 Z0>Z1 269t | gather x1 node7 ore | turns: 2 dispatch, 0 observe, 1 clock, 0 fail
t=0-6990 A0 SUMMARY cycles=8 slots/trip={1: 1, 4: 7} lane_mix={'thermal': 15, 'biofilter': 14} mean_cycle=873t idle=1784t (25.5% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 15, 'advance_ticks': 48, 'gather': 29, 'process': 27, 'deposit': 27, 'wait_for': 24}
t=3-820 A1.C1 Z0>Z3 280t | gather x4 node10x4 cryo | process x3 | deposit x3 power [P 18.5->26.9] | idle 446t in 3 spans (long: t=368-628) | turns: 11 dispatch, 0 observe, 6 clock, 1 fail
t=821-1557 A1.C2 Z0>Z3 191t | gather x1 node10 cryo 5u | >Z0 315t | idle 338t in 2 spans (long: t=1284-1557) | turns: 3 dispatch, 0 observe, 2 clock, 0 fail
t=1558-2030 A1.C3 Z0>Z3 190t | gather x1 node10 cryo 10u | >Z0 200t | process x2 | deposit x2 power [P 14.4->20.0] | turns: 7 dispatch, 0 observe, 5 clock, 0 fail
t=2031-3173 A1.C4 Z0>Z3 260t | gather x4 node10x4 cryo 15u | >Z0 378t | process x4 | deposit x4 power [P 9.7->20.8] | idle 568t in 5 spans | turns: 14 dispatch, 0 observe, 8 clock, 0 fail
t=3174-4071 A1.C5 Z0>Z3 260t | gather x4 node10x4 cryo 20u | >Z0 260t | process x4 | deposit x4 power [P 12.9->24.0] | idle 280t in 4 spans | turns: 14 dispatch, 1 observe, 7 clock, 0 fail
t=4072-5123 A1.C6 Z0>Z3 268t | gather x4 node10x4 cryo 20u | >Z0 190t | process x4 | deposit x4 power [P 14.6->25.6] | idle 477t in 2 spans (long: t=4468-4803) | turns: 14 dispatch, 1 observe, 9 clock, 0 fail
t=5124-5891 A1.C7 Z0>Z3 268t | gather x3 node10x3 cryo 15u | >Z0 238t | process x3 | deposit x3 power [P 18.7->27.0] | idle 223t in 2 spans | turns: 11 dispatch, 1 observe, 6 clock, 0 fail
t=5892-6990 A1.C8 Z0>Z3 268t | gather x4 node10x4 cryo 20u | >Z0 190t | process x3 | deposit x2 power [P 18.6->24.3] | idle 381t in 2 spans (long: t=6241-6527) | turns: 11 dispatch, 0 observe, 9 clock, 0 fail
t=0-6990 A1 SUMMARY cycles=8 slots/trip={1: 2, 3: 1, 4: 5} lane_mix={'power': 25} mean_cycle=872t idle=2713t (38.8% of survival; threshold 25t of loop 500t) turns={'observe': 4, 'move_to': 16, 'advance_ticks': 33, 'gather': 25, 'process': 23, 'deposit': 22, 'wait_for': 19}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 9/184 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 5; failed among stale: 0; basis age p50=260 max=463 ticks). Per-dispatch flags are in the step list.
t=366 E.2 A0 move_to(target_zone=0) -> interrupted [action changed] | at Z1; inv [ore5,xeno5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=365)
t=367 E.3 A1 move_to(target_zone=0) -> interrupted [action changed] | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=366)
t=2030 E.4 compaction #1 tokens_before=121343 summary=ok
t=3941 E.5 compaction #2 tokens_before=120715 summary=ok
t=5489 E.6 compaction #3 tokens_before=120301 summary=ok
t=6719-6990 TERMINAL SEGMENT (last 10 decision turns):
t=6719 A0 move_to(target_zone=1) -> pending [T 21.68 P 18.88 B 27.45]
t=6720 A1 wait_for(max_ticks=40) -> success [T 21.50 P 18.59 B 27.37]
t=6749 A1 deposit(target=0,slot=0) -> success [T 21.50 P 21.58 B 27.37]
t=6750 A1 process(input_slot=1,station=0) -> started [T 21.49 P 21.57 B 27.37]
t=6751 A1 wait_for(max_ticks=40) -> success [T 21.31 P 21.27 B 27.28]
t=6781 A1 deposit(target=0,slot=0) -> success [T 21.30 P 24.27 B 27.28]
t=6782 A1 process(input_slot=2,station=0) -> started [T 21.30 P 24.26 B 27.28]
t=6783 A0 wait_for(max_ticks=300) -> success [T 20.06 P 22.23 B 26.71]
t=6989 A0 gather(resource_node=7) -> started [T 20.06 P 22.22 B 26.71]
t=6990 A1 wait_for(max_ticks=40) -> success [T 20.06 P 22.22 B 26.71]
t=6589-6990 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=6589 A0 deposit(target=0,slot=0) -> success [T 22.46 P 20.15 B 25.81]
t=6590 A0 process(input_slot=3,station=0) -> started [T 22.45 P 20.14 B 25.81]
t=6621 A0 deposit(target=0,slot=0) -> success [T 22.27 P 19.84 B 27.72]
t=6718 A1 process(input_slot=0,station=0) -> started [T 21.68 P 18.88 B 27.46]
t=6719 A0 move_to(target_zone=1) -> pending [T 21.68 P 18.88 B 27.45]
t=6749 A1 deposit(target=0,slot=0) -> success [T 21.50 P 21.58 B 27.37]
t=6750 A1 process(input_slot=1,station=0) -> started [T 21.49 P 21.57 B 27.37]
t=6781 A1 deposit(target=0,slot=0) -> success [T 21.30 P 24.27 B 27.28]
t=6782 A1 process(input_slot=2,station=0) -> started [T 21.30 P 24.26 B 27.28]
t=6989 A0 gather(resource_node=7) -> started [T 20.06 P 22.22 B 26.71]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=44 observe=4 wait_for=0 advance_ticks=29 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:25 A1:17
t=1800-3600 dispatch=44 observe=0 wait_for=0 advance_ticks=32 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:20 A1:24
t=3600-5400 dispatch=47 observe=2 wait_for=13 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:24 A1:23
t=5400-7200 dispatch=49 observe=1 wait_for=30 advance_ticks=4 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:28 A1:21
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2030 S.1 compaction #1 tokens_before=121343 checkpoint_tick=2030 summary=ok (2082 chars verbatim below)
t=2030 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Agent 0 handles Zone 1 geothermal ore and xenoflora for HeatCells and FilterCompounds; Agent 1 handles Zone 3 cryo crystals for FuelRods. Gather several 5-unit inventory slots, return to Zone 0, process each raw slot (30 ticks while power online), and deposit the resulting goods. Power is the shortest runway, so prioritize crystal trips, while thermal and biofilter are also replenished regularly.
t=2030 S.1 | 
t=2030 S.1 | Map/resource knowledge:
t=2030 S.1 | - Outpost is Zone 0.
t=2030 S.1 | - Zone 1 (route R0, length 134.2) has node 7 GeothermalOre and node 8 XenofloraSample, both always accessible, quality about 0.7, ample quantities (~90–100 remaining).
t=2030 S.1 | - Zone 3 (route R3, length 94.9) has node 10 CryoCrystal, always accessible, quality about 0.9, ~87 remaining.
t=2030 S.1 | - Zone 2 has lower-quality ore; Zone 4 has more crystals; Zones 5/6 are thaw-gated at 0.50 and currently inaccessible.
t=2030 S.1 | - All routes currently traversable and zones remain thaw=0.00.
t=2030 S.1 | 
t=2030 S.1 | Current subsystem state at tick 2030: integrity 100; thermal buffer ~19.82/50, power ~20.02/50, biofilter ~20.40/50; all online. Agent 0 is on R0 traveling from Zone 0 to Zone 1, empty inventory, energy ~99.9. Agent 1 is in Zone 0, empty inventory, energy ~82.4, idle/last deposit. Agent 1 has already delivered several FuelRod batches; Agent 0 has delivered HeatCell and FilterCompound batches.
t=2030 S.1 | 
t=2030 S.1 | Past issues: movement takes hundreds of ticks and consumes substantial energy; do not interrupt gathering before completion because redispatch cancels it. Use explicit advance_ticks while the other agent continues concurrently. Processing full inventories works, but process and deposit slots individually. Agent 1 previously returned with two crystal slots and successfully processed/deposited them.
t=2030 S.1 | 
t=2030 S.1 | Next: advance Agent 0 until Zone 1 arrival (~268 ticks), then gather alternating ore/xenoflora to fill four slots. Meanwhile send Agent 1 back to Zone 3 once power buffer needs replenishment, gather crystals, return, process and deposit. Keep monitoring buffers; avoid letting power fall to zero.
t=3941 S.2 compaction #2 tokens_before=120715 checkpoint_tick=3941 summary=ok (1994 chars verbatim below)
t=3941 S.2 | Plan: Maintain all three outpost subsystem buffers by parallel gathering loops. Agent 0 runs Zone 1 for GeothermalOre (HeatCell/thermal) and XenofloraSample (FilterCompound/biofilter). Agent 1 runs Zone 3 for CryoCrystal (FuelRod/power). Each agent gathers up to four 5-unit slots, returns to Zone 0, processes each slot (30 ticks while power online), and deposits outputs. Power is shortest runway, so ensure Agent 1’s batches are prioritized, while Agent 0 replenishes thermal/biofilter.
t=3941 S.2 | 
t=3941 S.2 | Map: Outpost Z0. R0 connects Z0–Z1 (134.2 length); R3 connects Z0–Z3 (94.9). Z1 nodes: 7 GeothermalOre and 8 XenofloraSample, quality ~0.7, ample remaining quantities (~78 and ~86 currently). Z3 node 10 CryoCrystal, quality ~0.9, ~56 remaining. Z4 has another crystal node but has not been used. Z2 ore is low quality (~0.5). Z5/6 resources remain thaw-gated (thaw is still 0.00). Routes are traversable. Gathering causes noise but no fauna/leviathan encountered.
t=3941 S.2 | 
t=3941 S.2 | Current tick 3941. Integrity remains 100. All subsystems online: thermal buffer ~20.35, power ~13.22, biofilter ~21.12. Agent 0 is in Z0 with inventory: empty slots 0–2 and XenofloraSample 5 units in slot 3; currently idle after depositing 3 HeatCells, and should process slot 3 next. Agent 1 is in Z0, currently processing a crystal batch (in-flight; likely one of four slots), with other crystal slots still awaiting processing/deposit. Agent energies are healthy (~72 for Agent 0, ~95 for Agent 1).
t=3941 S.2 | 
t=3941 S.2 | Important mechanics: movement takes ~270 ticks each way and consumes substantial energy; do not interrupt in-flight actions. Use advance_ticks on one agent to progress both. Processing supports full inventories but slots must be handled individually. Deposit immediately after each process. Keep power online to avoid doubled processing time. After current batches are processed/deposited, send both agents back out concurrently (Agent 0 to Z1, Agent 1 to Z3) and repeat. Monitor buffers frequently; avoid allowing power to reach zero.
t=5489 S.3 compaction #3 tokens_before=120301 checkpoint_tick=5489 summary=ok (1990 chars verbatim below)
t=5489 S.3 | Plan: Maintain all three outpost buffers with parallel gathering loops. Agent 0 handles Zone 1 GeothermalOre and XenofloraSample, producing HeatCells and FilterCompounds for thermal/biofilter. Agent 1 handles Zone 3 CryoCrystal, producing FuelRods for power. Gather four inventory slots per trip when possible, return to Z0, process each slot (30 ticks while power online), deposit immediately, then repeat. Power is the shortest runway and should be prioritized, but all subsystems must remain online.
t=5489 S.3 | 
t=5489 S.3 | Map: Outpost Z0. R0 connects Z0–Z1 (134.2 length; roughly 268 ticks each way). R3 connects Z0–Z3 (94.9; roughly 190 ticks each way). Z1 nodes: 7 GeothermalOre and 8 XenofloraSample, quality about 0.7, both always accessible and regenerating; quantities remain ample (roughly 64–73 ore and 72–81 xenoflora recently). Z3 node 10 CryoCrystal, quality about 0.9, always accessible; quantity has fallen to roughly 28–43 after repeated harvesting but regenerates. Z4 node 11 has abundant CryoCrystal (~155), useful as a future replacement if Z3 depletes. Z2 ore is low quality (~0.5). Z5/Z6 nodes remain thaw-gated; thaw level is still 0.00. No fauna, leviathan, corruption, or route problems encountered.
t=5489 S.3 | 
t=5489 S.3 | Current tick 5489. Integrity is 100. All subsystems online: thermal buffer ~17.06, power ~21.99, biofilter ~22.85. Agent 0 is in transit from Z1 to Z0 with a full inventory: ore 5, xenoflora 5, ore 5, xenoflora 5. Agent 1 is in Z3 with three CryoCrystal slots (5 each) and one empty slot; its latest gather just completed and it should gather once more to fill slot 3, then return to Z0. Agent 0 should be allowed to finish movement before processing. Energies are adequate: Agent 0 ~76 while traveling; Agent 1 ~74.
t=5489 S.3 | 
t=5489 S.3 | Recent successful loops kept integrity perfect. Ensure no agent action interrupts an in-flight movement/gather/process. After Agent 1 fills its fourth slot, send it to Z0. When agents arrive, process/deposit all batches, watching power buffer and processing duration.

## X. STEP LIST
t=0 A0 observe() -> ok [T 19.99 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 19.99 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=2 A1 move_to(target_zone=3) -> pending [T 19.98 P 24.97 B 19.99]
t=3 A0 advance_ticks(ticks=180) -> pending [T 18.90 P 23.20 B 19.49]
t=183 A1 advance_ticks(ticks=100) -> success [T 18.30 P 22.22 B 19.22]
t=283 A1 gather(resource_node=10) -> started [T 18.30 P 22.21 B 19.22]
t=284 A0 observe() -> ok [T 18.30 P 22.21 B 19.22]
t=284 A0 gather(resource_node=7) -> started [T 18.29 P 22.20 B 19.21]
t=285 A0 advance_ticks(ticks=15) -> success [T 18.20 P 22.05 B 19.17]
t=300 A0 gather(resource_node=8) -> started [T 18.19 P 22.04 B 19.17]
t=301 A1 gather(resource_node=10) -> started STALE(ended,age=17) [T 18.19 P 22.03 B 19.17]
t=302 A0 advance_ticks(ticks=15) -> success [T 18.10 P 21.88 B 19.13]
t=317 A1 advance_ticks(ticks=15) -> success [T 18.01 P 21.73 B 19.08]
t=332 A0 gather(resource_node=7) -> started [T 18.00 P 21.72 B 19.08]
t=333 A1 gather(resource_node=10) -> started [T 18.00 P 21.71 B 19.08]
t=334 A0 advance_ticks(ticks=15) -> success [T 17.91 P 21.57 B 19.04]
t=349 A1 advance_ticks(ticks=15) -> success [T 17.82 P 21.42 B 19.00]
t=364 A0 gather(resource_node=8) -> started [T 17.81 P 21.41 B 18.99]
t=365 A1 gather(resource_node=10) -> started [T 17.80 P 21.40 B 18.99]
t=366 A0 move_to(target_zone=0) -> interrupted [T 17.80 P 21.39 B 18.99]
t=367 A1 move_to(target_zone=0) -> interrupted [T 17.79 P 21.38 B 18.98]
t=368 A0 advance_ticks(ticks=260) -> pending [T 16.23 P 18.82 B 18.27]
t=628 A1 process(input_slot=0,station=0) -> started [T 16.23 P 18.81 B 18.26]
t=629 A1 advance_ticks(ticks=30) -> success [T 16.05 P 18.52 B 18.18]
t=659 A1 deposit(target=0,slot=3) -> success [T 16.04 P 21.51 B 18.18]
t=660 A1 process(input_slot=1,station=0) -> started [T 16.03 P 21.50 B 18.18]
t=661 A1 advance_ticks(ticks=30) -> success [T 15.85 P 21.20 B 18.09]
t=691 A1 deposit(target=0,slot=0) -> success [T 15.85 P 24.19 B 18.09]
t=692 A1 process(input_slot=2,station=0) -> started [T 15.84 P 24.18 B 18.09]
t=693 A1 advance_ticks(ticks=30) -> success [T 15.66 P 23.89 B 18.00]
t=723 A1 deposit(target=0,slot=0) -> success [T 15.66 P 26.88 B 18.00]
t=724 A0 observe() -> ok [T 15.66 P 26.88 B 18.00]
t=724 A0 process(input_slot=0,station=0) -> started [T 15.65 P 26.87 B 18.00]
t=725 A0 advance_ticks(ticks=30) -> success [T 15.47 P 26.57 B 17.92]
t=755 A0 deposit(target=0,slot=3) -> success [T 18.46 P 26.56 B 17.91]
t=756 A0 process(input_slot=1,station=0) -> started [T 18.46 P 26.55 B 17.91]
t=757 A0 advance_ticks(ticks=30) -> success [T 18.28 P 26.26 B 17.83]
t=787 A0 deposit(target=0,slot=0) -> success [T 18.27 P 26.25 B 19.83]
t=788 A0 process(input_slot=2,station=0) -> started [T 18.27 P 26.24 B 19.82]
t=789 A0 advance_ticks(ticks=30) -> success [T 18.09 P 25.94 B 19.74]
t=819 A0 deposit(target=0,slot=0) -> success [T 21.08 P 25.93 B 19.74]
t=820 A1 move_to(target_zone=3) -> pending [T 21.07 P 25.92 B 19.73]
t=821 A0 move_to(target_zone=1) -> pending [T 21.07 P 25.91 B 19.73]
t=822 A1 advance_ticks(ticks=190) -> success [T 19.93 P 24.04 B 19.21]
t=1012 A1 gather(resource_node=10) -> started [T 19.92 P 24.03 B 19.20]
t=1013 A1 advance_ticks(ticks=80) -> success [T 19.44 P 23.24 B 18.98]
t=1093 A1 move_to(target_zone=0) -> pending [T 19.44 P 23.24 B 18.98]
t=1094 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=272) [T 19.43 P 23.23 B 18.98]
t=1095 A0 advance_ticks(ticks=15) -> success [T 19.34 P 23.08 B 18.94]
t=1110 A0 gather(resource_node=8) -> started [T 19.33 P 23.07 B 18.93]
t=1111 A0 advance_ticks(ticks=15) -> success [T 19.24 P 22.92 B 18.89]
t=1126 A0 gather(resource_node=7) -> started [T 19.24 P 22.91 B 18.89]
t=1127 A0 advance_ticks(ticks=15) -> success [T 19.15 P 22.76 B 18.85]
t=1142 A0 gather(resource_node=8) -> started [T 19.14 P 22.75 B 18.85]
t=1143 A0 advance_ticks(ticks=15) -> success [T 19.05 P 22.61 B 18.80]
t=1158 A0 move_to(target_zone=0) -> pending [T 19.05 P 22.60 B 18.80]
t=1159 A0 advance_ticks(ticks=250) -> pending [T 17.55 P 20.14 B 18.11]
t=1409 A0 advance_ticks(ticks=20) -> success [T 17.43 P 19.94 B 18.06]
t=1429 A0 process(input_slot=0,station=0) -> started [T 17.42 P 19.93 B 18.05]
t=1430 A0 advance_ticks(ticks=30) -> success [T 17.24 P 19.63 B 17.97]
t=1460 A0 deposit(target=0,slot=0) -> success [T 20.23 P 19.62 B 17.97]
t=1461 A0 process(input_slot=2,station=0) -> started [T 20.23 P 19.61 B 17.96]
t=1462 A0 advance_ticks(ticks=30) -> success [T 20.05 P 19.32 B 17.88]
t=1492 A0 deposit(target=0,slot=0) -> success [T 23.04 P 19.31 B 17.88]
t=1493 A0 process(input_slot=1,station=0) -> started [T 23.04 P 19.30 B 17.88]
t=1494 A0 advance_ticks(ticks=30) -> success [T 22.86 P 19.00 B 17.79]
t=1524 A0 deposit(target=0,slot=0) -> success [T 22.85 P 18.99 B 19.79]
t=1525 A0 process(input_slot=3,station=0) -> started [T 22.84 P 18.98 B 19.79]
t=1526 A0 advance_ticks(ticks=30) -> success [T 22.66 P 18.69 B 19.71]
t=1556 A0 deposit(target=0,slot=0) -> success [T 22.66 P 18.68 B 21.70]
t=1557 A1 move_to(target_zone=3) -> pending STALE(ended,age=463) [T 22.65 P 18.67 B 21.70]
t=1558 A1 advance_ticks(ticks=190) -> success [T 21.51 P 16.80 B 21.18]
t=1748 A1 gather(resource_node=10) -> started [T 21.51 P 16.79 B 21.17]
t=1749 A1 advance_ticks(ticks=15) -> success [T 21.42 P 16.64 B 21.13]
t=1764 A1 move_to(target_zone=0) -> pending [T 21.41 P 16.63 B 21.13]
t=1765 A1 advance_ticks(ticks=200) -> success [T 20.21 P 14.66 B 20.58]
t=1965 A1 process(input_slot=0,station=0) -> started [T 20.20 P 14.65 B 20.57]
t=1966 A1 advance_ticks(ticks=30) -> success [T 20.02 P 14.36 B 20.49]
t=1996 A1 deposit(target=0,slot=2) -> success [T 20.02 P 17.35 B 20.49]
t=1997 A1 process(input_slot=1,station=0) -> started [T 20.01 P 17.34 B 20.49]
t=1998 A1 advance_ticks(ticks=30) -> success [T 19.83 P 17.04 B 20.40]
t=2028 A1 deposit(target=0,slot=0) -> success [T 19.83 P 20.03 B 20.40]
t=2029 A0 move_to(target_zone=1) -> pending [T 19.82 P 20.02 B 20.40]
t=2030 A1 move_to(target_zone=3) -> pending [T 19.81 P 20.01 B 20.39]
t=2031 A0 advance_ticks(ticks=260) -> pending [T 18.25 P 17.46 B 19.68]
t=2291 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=260) [T 18.25 P 17.45 B 19.67]
t=2292 A0 advance_ticks(ticks=10) -> success [T 18.19 P 17.35 B 19.65]
t=2302 A0 gather(resource_node=7) -> started [T 18.18 P 17.34 B 19.64]
t=2303 A0 advance_ticks(ticks=15) -> success [T 18.09 P 17.19 B 19.60]
t=2318 A0 gather(resource_node=8) -> started [T 18.08 P 17.18 B 19.60]
t=2319 A1 advance_ticks(ticks=15) -> success [T 17.99 P 17.03 B 19.56]
t=2334 A0 advance_ticks(ticks=15) -> success [T 17.90 P 16.89 B 19.52]
t=2349 A0 gather(resource_node=7) -> started [T 17.90 P 16.88 B 19.51]
t=2350 A1 gather(resource_node=10) -> started [T 17.89 P 16.87 B 19.51]
t=2351 A0 advance_ticks(ticks=15) -> success [T 17.80 P 16.72 B 19.47]
t=2366 A0 gather(resource_node=8) -> started [T 17.80 P 16.71 B 19.47]
t=2367 A1 advance_ticks(ticks=15) -> success [T 17.71 P 16.56 B 19.43]
t=2382 A0 advance_ticks(ticks=15) -> success [T 17.62 P 16.41 B 19.38]
t=2397 A0 move_to(target_zone=0) -> pending [T 17.61 P 16.40 B 19.38]
t=2398 A1 gather(resource_node=10) -> started [T 17.60 P 16.39 B 19.38]
t=2399 A1 advance_ticks(ticks=15) -> success [T 17.51 P 16.25 B 19.34]
t=2414 A1 gather(resource_node=10) -> started [T 17.51 P 16.24 B 19.33]
t=2415 A0 advance_ticks(ticks=250) -> pending [T 16.01 P 13.78 B 18.64]
t=2665 A1 move_to(target_zone=0) -> pending STALE(ended,age=250) [T 16.00 P 13.77 B 18.64]
t=2666 A0 process(input_slot=0,station=0) -> started [T 16.00 P 13.76 B 18.64]
t=2667 A0 advance_ticks(ticks=30) -> success [T 15.82 P 13.46 B 18.56]
t=2697 A0 deposit(target=0,slot=0) -> success [T 18.81 P 13.45 B 18.55]
t=2698 A0 process(input_slot=1,station=0) -> started [T 18.80 P 13.44 B 18.55]
t=2699 A0 advance_ticks(ticks=30) -> success [T 18.62 P 13.15 B 18.47]
t=2729 A0 deposit(target=0,slot=0) -> success [T 18.62 P 13.14 B 20.47]
t=2730 A0 process(input_slot=2,station=0) -> started [T 18.61 P 13.13 B 20.46]
t=2731 A0 advance_ticks(ticks=30) -> success [T 18.43 P 12.83 B 20.38]
t=2761 A0 deposit(target=0,slot=0) -> success [T 21.43 P 12.82 B 20.38]
t=2762 A0 process(input_slot=3,station=0) -> started [T 21.42 P 12.81 B 20.37]
t=2763 A0 advance_ticks(ticks=30) -> success [T 21.24 P 12.52 B 20.29]
t=2793 A0 deposit(target=0,slot=0) -> success [T 21.23 P 12.51 B 22.29]
t=2794 A1 advance_ticks(ticks=250) -> success [T 19.73 P 10.05 B 21.60]
t=3044 A1 process(input_slot=0,station=0) -> started [T 19.73 P 10.04 B 21.60]
t=3045 A1 advance_ticks(ticks=30) -> success [T 19.55 P 9.74 B 21.51]
t=3075 A1 deposit(target=0,slot=0) -> success [T 19.54 P 12.73 B 21.51]
t=3076 A1 process(input_slot=1,station=0) -> started [T 19.54 P 12.72 B 21.51]
t=3077 A1 advance_ticks(ticks=30) -> success [T 19.36 P 12.43 B 21.42]
t=3107 A1 deposit(target=0,slot=0) -> success [T 19.35 P 15.42 B 21.42]
t=3108 A1 process(input_slot=2,station=0) -> started [T 19.34 P 15.41 B 21.42]
t=3109 A1 advance_ticks(ticks=30) -> success [T 19.16 P 15.11 B 21.34]
t=3139 A1 deposit(target=0,slot=0) -> success [T 19.16 P 18.10 B 21.33]
t=3140 A1 process(input_slot=3,station=0) -> started [T 19.15 P 18.09 B 21.33]
t=3141 A1 advance_ticks(ticks=30) -> success [T 18.97 P 17.80 B 21.25]
t=3171 A1 deposit(target=0,slot=0) -> success [T 18.97 P 20.79 B 21.25]
t=3172 A0 move_to(target_zone=1) -> pending [T 18.96 P 20.78 B 21.24]
t=3173 A1 move_to(target_zone=3) -> pending [T 18.95 P 20.77 B 21.24]
t=3174 A0 advance_ticks(ticks=260) -> pending [T 17.39 P 18.21 B 20.52]
t=3434 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=260) [T 17.39 P 18.20 B 20.52]
t=3435 A0 advance_ticks(ticks=10) -> success [T 17.33 P 18.10 B 20.49]
t=3445 A0 gather(resource_node=7) -> started [T 17.32 P 18.09 B 20.49]
t=3446 A1 advance_ticks(ticks=15) -> success [T 17.23 P 17.94 B 20.45]
t=3461 A1 gather(resource_node=10) -> started [T 17.23 P 17.93 B 20.45]
t=3462 A0 advance_ticks(ticks=15) -> success [T 17.14 P 17.79 B 20.40]
t=3477 A1 advance_ticks(ticks=15) -> success [T 17.05 P 17.64 B 20.36]
t=3492 A0 gather(resource_node=8) -> started [T 17.04 P 17.63 B 20.36]
t=3493 A1 gather(resource_node=10) -> started [T 17.03 P 17.62 B 20.36]
t=3494 A0 advance_ticks(ticks=15) -> success [T 16.94 P 17.47 B 20.32]
t=3509 A0 gather(resource_node=7) -> started [T 16.94 P 17.46 B 20.31]
t=3510 A1 advance_ticks(ticks=15) -> success [T 16.85 P 17.31 B 20.27]
t=3525 A0 advance_ticks(ticks=15) -> success [T 16.76 P 17.17 B 20.23]
t=3540 A0 gather(resource_node=8) -> started [T 16.75 P 17.16 B 20.23]
t=3541 A1 gather(resource_node=10) -> started [T 16.75 P 17.15 B 20.22]
t=3542 A0 advance_ticks(ticks=15) -> success [T 16.66 P 17.00 B 20.18]
t=3557 A1 advance_ticks(ticks=15) -> success [T 16.57 P 16.85 B 20.14]
t=3572 A0 move_to(target_zone=0) -> pending [T 16.56 P 16.84 B 20.14]
t=3573 A1 move_to(target_zone=0) -> pending [T 16.55 P 16.83 B 20.14]
t=3574 A0 advance_ticks(ticks=260) -> pending [T 14.99 P 14.27 B 19.42]
t=3834 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=260) [T 14.99 P 14.26 B 19.42]
t=3835 A0 advance_ticks(ticks=10) -> success [T 14.93 P 14.17 B 19.39]
t=3845 A0 process(input_slot=0,station=0) -> started [T 14.92 P 14.16 B 19.39]
t=3846 A0 advance_ticks(ticks=30) -> success [T 14.74 P 13.86 B 19.30]
t=3876 A0 deposit(target=0,slot=0) -> success [T 17.74 P 13.85 B 19.30]
t=3877 A0 process(input_slot=1,station=0) -> started [T 17.73 P 13.84 B 19.30]
t=3878 A0 advance_ticks(ticks=30) -> success [T 17.55 P 13.55 B 19.21]
t=3908 A0 deposit(target=0,slot=0) -> success [T 17.54 P 13.54 B 21.21]
t=3909 A0 process(input_slot=2,station=0) -> started [T 17.54 P 13.53 B 21.21]
t=3910 A0 advance_ticks(ticks=30) -> success [T 17.36 P 13.23 B 21.13]
t=3940 A0 deposit(target=0,slot=0) -> success [T 20.35 P 13.22 B 21.12]
t=3941 A0 process(input_slot=3,station=0) -> started [T 20.35 P 13.21 B 21.12]
t=3942 A0 advance_ticks(ticks=30) -> success [T 20.17 P 12.92 B 21.04]
t=3972 A0 deposit(target=0,slot=0) -> success [T 20.16 P 12.91 B 23.03]
t=3973 A1 observe() -> ok [T 20.16 P 12.91 B 23.03]
t=3973 A1 deposit(target=0,slot=0) -> success [T 20.15 P 15.90 B 23.03]
t=3974 A1 process(input_slot=1,station=0) -> started [T 20.15 P 15.89 B 23.03]
t=3975 A1 advance_ticks(ticks=30) -> success [T 19.97 P 15.59 B 22.95]
t=4005 A1 deposit(target=0,slot=0) -> success [T 19.96 P 18.58 B 22.94]
t=4006 A1 process(input_slot=2,station=0) -> started [T 19.96 P 18.57 B 22.94]
t=4007 A1 advance_ticks(ticks=30) -> success [T 19.78 P 18.28 B 22.86]
t=4037 A1 deposit(target=0,slot=0) -> success [T 19.77 P 21.27 B 22.86]
t=4038 A1 process(input_slot=3,station=0) -> started [T 19.76 P 21.26 B 22.85]
t=4039 A1 advance_ticks(ticks=30) -> success [T 19.58 P 20.96 B 22.77]
t=4069 A1 deposit(target=0,slot=0) -> success [T 19.58 P 23.95 B 22.77]
t=4070 A0 move_to(target_zone=1) -> pending [T 19.57 P 23.94 B 22.76]
t=4071 A1 move_to(target_zone=3) -> pending [T 19.57 P 23.93 B 22.76]
t=4072 A0 wait_for(max_ticks=400) -> success [T 17.96 P 21.29 B 22.02]
t=4340 A0 gather(resource_node=7) -> started [T 17.95 P 21.28 B 22.02]
t=4341 A0 wait_for(max_ticks=20) -> success [T 17.86 P 21.14 B 21.98]
t=4356 A0 gather(resource_node=8) -> started [T 17.86 P 21.13 B 21.97]
t=4357 A0 wait_for(max_ticks=20) -> success [T 17.77 P 20.98 B 21.93]
t=4372 A0 gather(resource_node=7) -> started [T 17.76 P 20.97 B 21.93]
t=4373 A0 wait_for(max_ticks=20) -> success [T 17.67 P 20.82 B 21.89]
t=4388 A0 gather(resource_node=8) -> started [T 17.66 P 20.81 B 21.89]
t=4389 A0 wait_for(max_ticks=20) -> success [T 17.57 P 20.66 B 21.85]
t=4404 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=332) [T 17.57 P 20.65 B 21.84]
t=4405 A0 move_to(target_zone=0) -> pending [T 17.56 P 20.64 B 21.84]
t=4406 A1 wait_for(max_ticks=20) -> success [T 17.48 P 20.51 B 21.80]
t=4420 A1 gather(resource_node=10) -> started [T 17.47 P 20.50 B 21.80]
t=4421 A1 wait_for(max_ticks=20) -> success [T 17.38 P 20.35 B 21.76]
t=4436 A1 gather(resource_node=10) -> started [T 17.38 P 20.34 B 21.75]
t=4437 A1 wait_for(max_ticks=20) -> success [T 17.29 P 20.19 B 21.71]
t=4452 A1 gather(resource_node=10) -> started [T 17.28 P 20.18 B 21.71]
t=4453 A1 wait_for(max_ticks=20) -> success [T 17.19 P 20.03 B 21.67]
t=4468 A0 wait_for(max_ticks=300) -> success [T 15.95 P 18.00 B 21.10]
t=4675 A0 process(input_slot=0,station=0) -> started [T 15.94 P 17.99 B 21.09]
t=4676 A0 advance_ticks(ticks=30) -> success [T 15.76 P 17.69 B 21.01]
t=4706 A0 deposit(target=0,slot=0) -> success [T 18.76 P 17.68 B 21.01]
t=4707 A0 process(input_slot=1,station=0) -> started [T 18.75 P 17.67 B 21.01]
t=4708 A0 advance_ticks(ticks=30) -> success [T 18.57 P 17.38 B 20.92]
t=4738 A0 deposit(target=0,slot=0) -> success [T 18.56 P 17.37 B 22.92]
t=4739 A0 process(input_slot=2,station=0) -> started [T 18.56 P 17.36 B 22.92]
t=4740 A0 advance_ticks(ticks=30) -> success [T 18.38 P 17.06 B 22.84]
t=4770 A0 deposit(target=0,slot=0) -> success [T 21.37 P 17.05 B 22.83]
t=4771 A0 process(input_slot=3,station=0) -> started [T 21.37 P 17.04 B 22.83]
t=4772 A0 advance_ticks(ticks=30) -> success [T 21.19 P 16.75 B 22.75]
t=4802 A0 deposit(target=0,slot=0) -> success [T 21.18 P 16.74 B 24.74]
t=4803 A1 observe() -> ok [T 21.18 P 16.74 B 24.74]
t=4803 A1 move_to(target_zone=0) -> pending [T 21.17 P 16.73 B 24.74]
t=4804 A1 wait_for(max_ticks=300) -> success [T 20.03 P 14.86 B 24.22]
t=4994 A1 process(input_slot=0,station=0) -> started [T 20.03 P 14.85 B 24.21]
t=4995 A1 advance_ticks(ticks=30) -> success [T 19.85 P 14.55 B 24.13]
t=5025 A1 deposit(target=0,slot=0) -> success [T 19.84 P 17.54 B 24.13]
t=5026 A1 process(input_slot=1,station=0) -> started [T 19.84 P 17.53 B 24.13]
t=5027 A1 advance_ticks(ticks=30) -> success [T 19.66 P 17.24 B 24.04]
t=5057 A1 deposit(target=0,slot=0) -> success [T 19.65 P 20.23 B 24.04]
t=5058 A1 process(input_slot=2,station=0) -> started [T 19.64 P 20.22 B 24.04]
t=5059 A1 advance_ticks(ticks=30) -> success [T 19.46 P 19.92 B 23.95]
t=5089 A1 deposit(target=0,slot=0) -> success [T 19.46 P 22.91 B 23.95]
t=5090 A1 process(input_slot=3,station=0) -> started [T 19.45 P 22.90 B 23.95]
t=5091 A1 advance_ticks(ticks=30) -> success [T 19.27 P 22.61 B 23.87]
t=5121 A1 deposit(target=0,slot=0) -> success [T 19.27 P 25.60 B 23.86]
t=5122 A0 move_to(target_zone=1) -> pending [T 19.26 P 25.59 B 23.86]
t=5123 A1 move_to(target_zone=3) -> pending [T 19.25 P 25.58 B 23.86]
t=5124 A0 wait_for(max_ticks=300) -> success [T 17.65 P 22.94 B 23.12]
t=5392 A0 gather(resource_node=7) -> started [T 17.64 P 22.93 B 23.12]
t=5393 A0 wait_for(max_ticks=20) -> success [T 17.55 P 22.79 B 23.07]
t=5408 A0 gather(resource_node=8) -> started [T 17.54 P 22.78 B 23.07]
t=5409 A0 advance_ticks(ticks=15) -> success [T 17.45 P 22.63 B 23.03]
t=5424 A0 gather(resource_node=7) -> started [T 17.45 P 22.62 B 23.03]
t=5425 A1 wait_for(max_ticks=300) -> success [T 17.45 P 22.62 B 23.03]
t=5425 A1 gather(resource_node=10) -> started [T 17.44 P 22.61 B 23.02]
t=5426 A0 advance_ticks(ticks=15) -> success [T 17.35 P 22.46 B 22.98]
t=5441 A0 gather(resource_node=8) -> started [T 17.35 P 22.45 B 22.98]
t=5442 A0 advance_ticks(ticks=15) -> success [T 17.26 P 22.30 B 22.94]
t=5457 A1 gather(resource_node=10) -> started STALE(ended,age=31) [T 17.25 P 22.29 B 22.94]
t=5458 A0 move_to(target_zone=0) -> pending [T 17.24 P 22.28 B 22.93]
t=5459 A1 wait_for(max_ticks=20) -> success [T 17.16 P 22.15 B 22.89]
t=5473 A1 gather(resource_node=10) -> started [T 17.15 P 22.14 B 22.89]
t=5474 A1 advance_ticks(ticks=15) -> success [T 17.06 P 21.99 B 22.85]
t=5489 A1 move_to(target_zone=0) -> pending [T 17.06 P 21.98 B 22.85]
t=5490 A0 wait_for(max_ticks=1000) -> success [T 15.63 P 19.64 B 22.19]
t=5728 A0 process(input_slot=0,station=0) -> started [T 15.62 P 19.63 B 22.19]
t=5729 A0 wait_for(max_ticks=100) -> success [T 15.44 P 19.33 B 22.11]
t=5759 A0 deposit(target=0,slot=0) -> success [T 18.44 P 19.32 B 22.10]
t=5760 A0 process(input_slot=1,station=0) -> started [T 18.43 P 19.31 B 22.10]
t=5761 A0 wait_for(max_ticks=50) -> success [T 18.25 P 19.02 B 22.02]
t=5791 A0 deposit(target=0,slot=0) -> success [T 18.25 P 19.01 B 24.01]
t=5792 A1 observe() -> ok [T 18.25 P 19.01 B 24.01]
t=5792 A1 process(input_slot=0,station=0) -> started [T 18.24 P 19.00 B 24.01]
t=5793 A0 process(input_slot=2,station=0) -> started [T 18.23 P 18.99 B 24.01]
t=5794 A1 wait_for(max_ticks=40) -> success [T 18.06 P 18.70 B 23.93]
t=5823 A1 deposit(target=0,slot=3) -> success [T 18.05 P 21.69 B 23.93]
t=5824 A0 wait_for(max_ticks=40) -> success [T 18.05 P 21.69 B 23.93]
t=5824 A0 deposit(target=0,slot=0) -> success [T 21.05 P 21.68 B 23.92]
t=5825 A0 process(input_slot=3,station=0) -> started [T 21.04 P 21.67 B 23.92]
t=5826 A1 process(input_slot=1,station=0) -> started [T 21.04 P 21.66 B 23.92]
t=5827 A0 wait_for(max_ticks=40) -> success [T 20.86 P 21.38 B 23.84]
t=5856 A0 deposit(target=0,slot=0) -> success [T 20.86 P 21.37 B 25.84]
t=5857 A1 wait_for(max_ticks=40) -> success [T 20.86 P 21.37 B 25.84]
t=5857 A1 deposit(target=0,slot=0) -> success [T 20.85 P 24.36 B 25.83]
t=5858 A1 process(input_slot=2,station=0) -> started [T 20.84 P 24.35 B 25.83]
t=5859 A1 wait_for(max_ticks=40) -> success [T 20.66 P 24.05 B 25.75]
t=5889 A1 deposit(target=0,slot=0) -> success [T 20.66 P 27.04 B 25.74]
t=5890 A0 move_to(target_zone=1) -> pending [T 20.65 P 27.03 B 25.74]
t=5891 A1 move_to(target_zone=3) -> pending [T 20.65 P 27.02 B 25.74]
t=5892 A0 wait_for(max_ticks=400) -> success [T 19.04 P 24.39 B 25.00]
t=6160 A0 gather(resource_node=7) -> started [T 19.03 P 24.38 B 25.00]
t=6161 A0 wait_for(max_ticks=20) -> success [T 18.94 P 24.23 B 24.95]
t=6176 A0 gather(resource_node=8) -> started [T 18.94 P 24.22 B 24.95]
t=6177 A1 wait_for(max_ticks=200) -> success [T 18.94 P 24.22 B 24.95]
t=6177 A1 gather(resource_node=10) -> started [T 18.93 P 24.21 B 24.95]
t=6178 A0 wait_for(max_ticks=20) -> success [T 18.85 P 24.07 B 24.91]
t=6192 A0 gather(resource_node=7) -> started [T 18.84 P 24.06 B 24.91]
t=6193 A1 wait_for(max_ticks=20) -> success [T 18.84 P 24.06 B 24.91]
t=6193 A1 gather(resource_node=10) -> started [T 18.83 P 24.05 B 24.90]
t=6194 A0 wait_for(max_ticks=20) -> success [T 18.75 P 23.91 B 24.87]
t=6208 A0 gather(resource_node=8) -> started [T 18.74 P 23.90 B 24.86]
t=6209 A1 wait_for(max_ticks=20) -> success [T 18.74 P 23.90 B 24.86]
t=6209 A1 gather(resource_node=10) -> started [T 18.74 P 23.89 B 24.86]
t=6210 A0 wait_for(max_ticks=20) -> success [T 18.65 P 23.76 B 24.82]
t=6224 A0 move_to(target_zone=0) -> pending [T 18.65 P 23.75 B 24.82]
t=6225 A1 wait_for(max_ticks=20) -> success [T 18.65 P 23.75 B 24.82]
t=6225 A1 gather(resource_node=10) -> started [T 18.64 P 23.74 B 24.82]
t=6226 A0 wait_for(max_ticks=300) -> success [T 17.03 P 21.10 B 24.08]
t=6494 A0 process(input_slot=0,station=0) -> started [T 17.03 P 21.09 B 24.07]
t=6495 A0 wait_for(max_ticks=40) -> success [T 16.85 P 20.79 B 23.99]
t=6525 A0 deposit(target=0,slot=0) -> success [T 19.84 P 20.78 B 23.99]
t=6526 A0 process(input_slot=1,station=0) -> started [T 19.84 P 20.77 B 23.99]
t=6527 A1 wait_for(max_ticks=20) -> success [T 19.84 P 20.77 B 23.99]
t=6527 A1 move_to(target_zone=0) -> pending [T 19.83 P 20.76 B 23.98]
t=6528 A0 wait_for(max_ticks=40) -> success [T 19.66 P 20.48 B 23.90]
t=6557 A0 deposit(target=0,slot=0) -> success [T 19.65 P 20.47 B 25.90]
t=6558 A0 process(input_slot=2,station=0) -> started [T 19.64 P 20.46 B 25.90]
t=6559 A0 wait_for(max_ticks=40) -> success [T 19.46 P 20.16 B 25.81]
t=6589 A0 deposit(target=0,slot=0) -> success [T 22.46 P 20.15 B 25.81]
t=6590 A0 process(input_slot=3,station=0) -> started [T 22.45 P 20.14 B 25.81]
t=6591 A0 wait_for(max_ticks=40) -> success [T 22.27 P 19.85 B 25.73]
t=6621 A0 deposit(target=0,slot=0) -> success [T 22.27 P 19.84 B 27.72]
t=6622 A1 wait_for(max_ticks=250) -> success [T 21.69 P 18.89 B 27.46]
t=6718 A1 process(input_slot=0,station=0) -> started [T 21.68 P 18.88 B 27.46]
t=6719 A0 move_to(target_zone=1) -> pending [T 21.68 P 18.88 B 27.45]
t=6720 A1 wait_for(max_ticks=40) -> success [T 21.50 P 18.59 B 27.37]
t=6749 A1 deposit(target=0,slot=0) -> success [T 21.50 P 21.58 B 27.37]
t=6750 A1 process(input_slot=1,station=0) -> started [T 21.49 P 21.57 B 27.37]
t=6751 A1 wait_for(max_ticks=40) -> success [T 21.31 P 21.27 B 27.28]
t=6781 A1 deposit(target=0,slot=0) -> success [T 21.30 P 24.27 B 27.28]
t=6782 A1 process(input_slot=2,station=0) -> started [T 21.30 P 24.26 B 27.28]
t=6783 A0 wait_for(max_ticks=300) -> success [T 20.06 P 22.23 B 26.71]
t=6989 A0 gather(resource_node=7) -> started [T 20.06 P 22.22 B 26.71]
t=6990 A1 wait_for(max_ticks=40) -> success [T 20.06 P 22.22 B 26.71]
