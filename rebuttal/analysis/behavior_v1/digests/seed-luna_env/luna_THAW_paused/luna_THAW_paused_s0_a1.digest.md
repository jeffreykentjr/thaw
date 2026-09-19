## H. HEADER
t=0-11411 unit_id=seed-luna_env/luna_THAW_paused/s0_a1 model=openai.gpt-5.6-luna condition=luna_THAW_paused config=thaw_econ133_1x arm=paused effort=low seed=0
t=0-11411 outcome=loss survival=11411/18000 realized_gap=52.84 cv=1.77 turns: decision=373 dispatch=213 dispatch_all=216 observe=9 clock=148 get_rules=0 no_tool=0 fail=7
t=0-11411 compactions=4 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=9/21/44/53 cost_usd=0.679 censored=False infra_excluded=False
t=0-11411 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-11411 thaw_rate=8.33e-06 (zones requiring thaw>=0.5: Z5,Z6)
t=0-11411 digest_version=1.1 est_tokens=12282 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1615 10% T=17.9/50 P=20.7/50 B=24.3/50 I=100.0
t=3398 20% T=8.8/50 P=23.8/50 B=26.1/50 I=100.0
t=5345 30% T=19.6/50 P=25.1/50 B=21.4/50 I=100.0
t=7089 40% T=10.2/50 P=23.6/50 B=23.1/50 I=100.0
t=8874 50% T=6.0/50 P=17.0/50 B=24.4/50 I=100.0
t=10737 60% T=3.8/50 P=0.0/50(OFF) B=21.2/50 I=86.1
t=2745 thermal first < 25% of max (12.17/50)
t=9143 thermal first < 10% of max (4.44/50)
t=9430 power first < 25% of max (11.59/50)
t=10117 power first < 10% of max (4.83/50)
t=11362-11411 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=10704-11411 power OFFLINE until death/horizon | at onset: A0 Z4 move:success, A1 Z0 move
t=10704 integrity first < 100 (89.40)
t=11411 integrity floor 0.00
t=11411 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=2-722 A0.C1 Z0>Z1 271t | gather x2 node7x2 ore 10u | >Z0 271t | process x2 | deposit x2 thermal [T 16.9->22.4] | idle 62t in 2 spans | turns: 8 dispatch, 0 observe, 7 clock, 0 fail
t=723-1614 A0.C2 Z0>Z3 191t | gather x3 node10x3 cryo 15u | >Z0 190t | process x3 | deposit x3 power [P 15.3->23.7] | idle 365t in 1 spans (long: t=1249-1614) | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=1615-2554 A0.C3 Z0>Z3 190t | gather x3 node10x3 cryo 15u | >Z0 190t | process x3 | deposit x3 power [P 16.9->25.4] | idle 413t in 1 spans (long: t=2141-2554) | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=2555-3762 A0.C4 Z0>Z3 190t | gather x3 node10x3 cryo 15u | >Z0 190t | process x3 | deposit x3 power [P 18.1->26.5] | idle 682t in 1 spans (long: t=3080-3762) | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=3763-4466 A0.C5 Z0>Z3 191t | gather x3 node10x3 cryo 15u | >Z0 303t | process x3 | deposit x3 power [P 15.8->24.3] | idle 177t in 2 spans | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=4467-5344 A0.C6 Z0>Z3 191t | gather x3 node10x3 cryo 15u | >Z0 190t | process x3 | deposit x3 power [P 19.8->28.2] | idle 349t in 1 spans (long: t=4995-5344) | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=5345-5870 A0.C7 Z0>Z3 190t | gather x3 node10x3 cryo 15u | >Z0 190t | process x3 | deposit x3 power [P 21.1->29.5] | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=5871-6668 A0.C8 Z0>Z3 191t | gather x2 node10x2 cryo 9u | >Z0 190t | process x2 | deposit x2 power [P 25.6->30.3] | idle 318t in 1 spans (long: t=6350-6668) | turns: 8 dispatch, 0 observe, 6 clock, 0 fail
t=6669-7905 A0.C9 Z0>Z4 370t | gather x3 node11x3 cryo 15u | >Z0 370t | process x3 | deposit x3 power [P 19.9->25.2] | idle 334t in 1 spans (long: t=7571-7905) | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=7906-8873 A0.C10 Z0>Z4 370t | gather x2 node11x2 cryo 10u | >Z0 370t | process x2 | deposit x2 power [P 14.2->17.9] | idle 129t in 2 spans | turns: 8 dispatch, 0 observe, 7 clock, 0 fail
t=8874-9494 A0.C11 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 2.6->5.6] | idle 32t in 1 spans | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=9495-10333 A0.C12 Z0>Z1 270t | gather x1 node7 ore 5u | >Z0 288t | process x1 (2 stalls) | deposit x1 thermal [T 0.8->3.8] | idle 213t in 3 spans | turns: 5 dispatch, 0 observe, 7 clock, 5 fail
t=10334-11413 A0.C13 Z0>Z4 370t | gather x2 node11x2 cryo 10u | >Z0 625t | turns: 4 dispatch, 0 observe, 5 clock, 0 fail
t=0-11411 A0 SUMMARY cycles=13 slots/trip={1: 2, 2: 4, 3: 7} lane_mix={'thermal': 4, 'power': 27} mean_cycle=877t idle=3074t (26.9% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 26, 'advance_ticks': 83, 'gather': 31, 'process': 31, 'deposit': 29, 'wait_for': 10}
t=3-723 A1.C1 Z0>Z1 270t | gather x2 node8x2 xeno 10u | >Z0 270t | process x2 | deposit x2 biofilter [B 18.5->22.3] | idle 62t in 2 spans | turns: 8 dispatch, 0 observe, 3 clock, 0 fail
t=724-1806 A1.C2 Z0>Z1 429t | gather x2 node8x2 xeno 10u | >Z0 268t | process x2 | deposit x2 biofilter [B 20.4->24.3] | idle 448t in 2 spans (long: t=993-1249) | turns: 8 dispatch, 1 observe, 5 clock, 0 fail
t=1807-3080 A1.C3 Z0>Z1 269t | gather x3 node8x3 xeno 15u | >Z0 268t | process x3 | deposit x3 biofilter [B 22.2->28.1] | idle 591t in 2 spans (long: t=2554-3080) | turns: 11 dispatch, 1 observe, 7 clock, 0 fail
t=3081-3763 A1.C4 Z0>Z1 268t | gather x3 node7x3 ore 15u | >Z0 268t | process x3 | deposit x3 thermal [T 7.3->15.9] | turns: 11 dispatch, 0 observe, 8 clock, 0 fail
t=3764-4467 A1.C5 Z0>Z1 319t | gather x2 node7x2 ore 10u | >Z0 285t | process x2 | deposit x2 thermal [T 12.5->18.3] | idle 50t in 1 spans | turns: 8 dispatch, 0 observe, 5 clock, 0 fail
t=4468-5871 A1.C6 Z0>Z1 429t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 13.8->19.6] | idle 752t in 2 spans (long: t=5344-5871) | turns: 8 dispatch, 0 observe, 4 clock, 0 fail
t=5872-7088 A1.C7 Z0>Z1 413t | gather x3 node8x3 xeno 15u | >Z0 269t | process x3 | deposit x3 biofilter [B 18.0->23.9] | idle 532t in 3 spans (long: t=6764-7088) | turns: 11 dispatch, 0 observe, 7 clock, 0 fail
t=7089-7906 A1.C8 Z0>Z1 369t | gather x2 node7x2 ore 10u | >Z0 269t | process x2 | deposit x2 thermal [T 5.8->11.6] | idle 181t in 3 spans | turns: 8 dispatch, 1 observe, 4 clock, 0 fail
t=7907-8872 A1.C9 Z0>Z1 369t | gather x3 node8x3 xeno 15u | >Z0 369t | process x3 | deposit x3 biofilter [B 18.6->24.4] | idle 265t in 2 spans | turns: 11 dispatch, 1 observe, 5 clock, 0 fail
t=8873-9495 A1.C10 Z0>Z1 270t | gather x1 node8 xeno 5u | >Z0 284t | process x1 | deposit x1 biofilter [B 22.7->24.7] | turns: 5 dispatch, 1 observe, 1 clock, 0 fail
t=9496-10334 A1.C11 Z0>Z1 269t | gather x1 node7 ore 5u | >Z0 429t | process x1 (1 stalls) | deposit x1 thermal [T 3.3->6.3] | idle 232t in 2 spans | turns: 5 dispatch, 1 observe, 3 clock, 2 fail
t=10335-11413 A1.C12 Z0>Z2 160t | gather x1 node9 ore 5u | >Z0 192t | process x1 | idle 690t in 1 spans (long: t=10672-11362) | turns: 4 dispatch, 1 observe, 3 clock, 0 fail
t=0-11411 A1 SUMMARY cycles=12 slots/trip={1: 3, 2: 5, 3: 4} lane_mix={'biofilter': 14, 'thermal': 11} mean_cycle=950t idle=3803t (33.3% of survival; threshold 25t of loop 500t) turns={'observe': 8, 'move_to': 24, 'gather': 25, 'advance_ticks': 50, 'process': 26, 'deposit': 24, 'wait_for': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 13/216 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 9; failed among stale: 0; basis age p50=271 max=494 ticks). Per-dispatch flags are in the step list.
t=2142 E.2 compaction #1 tokens_before=120812 summary=ok
t=4402 E.3 compaction #2 tokens_before=121223 summary=ok
t=6094 E.4 node 10 (cryo, Z3) depleted to 0.0
t=6668 E.5 compaction #3 tokens_before=121354 summary=ok
t=7490 E.6 node 10 regenerated to 5.0
t=8276 E.7 zone Z0 thaw_level crossed 0.5 (0.54)
t=9161 E.8 compaction #4 tokens_before=120679 summary=ok
t=10086 E.9 A0 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10086)
t=10087 E.10 A0 advance_ticks(ticks=30) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10087)
t=10117 E.11 A0 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10117)
t=10118 E.12 A0 advance_ticks(ticks=40) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10118)
t=10158 E.13 A0 advance_ticks(ticks=70) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10158)
t=10260 E.14 A1 process(input_slot=0,station=0) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10260)
t=10261 E.15 A1 advance_ticks(ticks=40) -> exhausted [agent is exhausted] | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=10261)
t=10704-11362 E.16 integrity 100.0->19.4 over 8 steps (declining)
t=10704 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z4 move:success, A1 Z0 move
t=10704 E.18 n_offline 0->1
t=11237 E.19 zone Z2 thaw_level crossed 0.5 (0.54)
t=11237 E.20 zone Z5 thaw_level crossed 0.5 (0.51)
t=11362 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=11362 E.22 n_offline 1->2
t=11362 E.23 zone Z3 thaw_level crossed 0.5 (0.51)
t=11363-11413 E.24 integrity 19.4->0.0 over 2 steps (declining)
t=11413 E.25 terminal_state -> terminal_loss
t=10335-11411 TERMINAL SEGMENT (last 15 decision turns):
t=10335 A1 wait_for(max_ticks=200) -> success [T 5.32 P 1.04 B 21.93]
t=10495 A1 gather(resource_node=9) -> started [T 5.31 P 1.03 B 21.92]
t=10496 A1 advance_ticks(ticks=15) -> success [T 5.22 P 0.88 B 21.88]
t=10511 A1 move_to(target_zone=0) -> pending [T 5.21 P 0.87 B 21.88]
t=10512 A0 wait_for(max_ticks=500) -> success [T 4.03 P 0.00 B 21.33]
t=10704 A0 gather(resource_node=11) -> started [T 4.02 P 0.00 B 21.33]
t=10705 A0 advance_ticks(ticks=15) -> success [T 3.93 P 0.00 B 21.29]
t=10720 A0 gather(resource_node=11) -> started [T 3.93 P 0.00 B 21.29]
t=10721 A0 advance_ticks(ticks=15) -> success [T 3.83 P 0.00 B 21.24]
t=10736 A0 move_to(target_zone=0) -> pending [T 3.83 P 0.00 B 21.24]
t=10737 A0 wait_for(max_ticks=500) -> pending [T 0.70 P 0.00 B 19.80]
t=11237 A0 wait_for(max_ticks=300) -> success [T 0.00 P 0.00 B 19.44]
t=11362 A1 observe() -> ok [T 0.00 P 0.00 B 19.44]
t=11362 A1 process(input_slot=0,station=0) -> started [T 0.00 P 0.00 B 19.44]
t=11363 A1 advance_ticks(ticks=60) -> finished [T 0.00 P 0.00 B 19.29]
t=10301-11411 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=10301 A1 process(input_slot=0,station=0) -> started [T 3.50 P 2.98 B 22.47]
t=10332 A1 deposit(target=0,slot=1) -> success [T 6.31 P 2.67 B 22.38]
t=10333 A0 move_to(target_zone=4) -> pending [T 6.31 P 2.66 B 22.38]
t=10334 A1 move_to(target_zone=2) -> pending [T 6.30 P 2.65 B 22.38]
t=10495 A1 gather(resource_node=9) -> started [T 5.31 P 1.03 B 21.92]
t=10511 A1 move_to(target_zone=0) -> pending [T 5.21 P 0.87 B 21.88]
t=10704 A0 gather(resource_node=11) -> started [T 4.02 P 0.00 B 21.33]
t=10720 A0 gather(resource_node=11) -> started [T 3.93 P 0.00 B 21.29]
t=10736 A0 move_to(target_zone=0) -> pending [T 3.83 P 0.00 B 21.24]
t=11362 A1 process(input_slot=0,station=0) -> started [T 0.00 P 0.00 B 19.44]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=36 observe=3 wait_for=0 advance_ticks=24 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:20 A1:16
t=1800-3600 dispatch=37 observe=1 wait_for=0 advance_ticks=27 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:21 A1:16
t=3600-5400 dispatch=45 observe=0 wait_for=1 advance_ticks=28 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:23 A1:22
t=5400-7200 dispatch=35 observe=0 wait_for=3 advance_ticks=22 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:23 A1:12
t=7200-9000 dispatch=34 observe=2 wait_for=5 advance_ticks=15 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:19
t=9000-10800 dispatch=28 observe=2 wait_for=5 advance_ticks=16 get_rules=0 no_tool=0 fail=7 | dispatch balance A0:13 A1:12
t=10800-12600 dispatch=1 observe=1 wait_for=1 advance_ticks=1 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2142 S.1 compaction #1 tokens_before=120812 checkpoint_tick=2142 summary=ok (2291 chars verbatim below)
t=2142 S.1 | Plan: maintain all three outpost subsystems by running parallel resource loops. Agent 0 specializes in CryoCrystal from Z3 for FuelRods (power, shortest runway), while Agent 1 specializes in XenofloraSample from Z1 for FilterCompounds (biofilter). HeatCells from GeothermalOre in Z1 are available if thermal needs priority. Gather 2–4 inventory slots, return to Z0, process each raw slot at station 0 (30 ticks while power online), and deposit outputs immediately.
t=2142 S.1 | 
t=2142 S.1 | Map learned:
t=2142 S.1 | - Outpost Z0.
t=2142 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7 and XenofloraSample node 8, both always accessible, initially ~80 units, quality ~0.7. Agent 1 has harvested several batches; node 8 currently ~66.7.
t=2142 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10, always accessible, quality ~0.9. Agent 0 has harvested several batches; node 10 currently ~54.
t=2142 S.1 | - Z2 has GeothermalOre node 9 (~30, quality .5); Z4 has CryoCrystal node 11 (~120, quality .8). Z5 nodes are thaw-gated at 0.5, and Z6 ore is thaw-gated at 0.5; current thaw is far below those gates.
t=2142 S.1 | - No contention so far; each agent used separate nodes.
t=2142 S.1 | 
t=2142 S.1 | Current state at tick 2142:
t=2142 S.1 | - Agent 0 is in Z0, idle after depositing FuelRods; energy ~84.5. Inventory empty. Base buffers: thermal ~15.23, power ~25.34, biofilter ~23.05; all online, integrity 100.
t=2142 S.1 | - Agent 1 is in Z1, currently gathering XenofloraSample node 8; action has 15 ticks remaining. Energy ~55.6. Inventory empty at action start. Must let gather resolve, repeat to fill 2–4 slots, then move to Z0.
t=2142 S.1 | - Agent 0 has just completed another Cryo trip and deposited 3 FuelRods; remaining cryo outputs were processed/deposited in prior loops. Power is healthy enough but still prioritize it when Agent 0 next travels.
t=2142 S.1 | 
t=2142 S.1 | Important mechanics/problems: movement takes ~190 ticks Z0↔Z3 and ~268 ticks Z0↔Z1; do not issue replacement actions while moving. Paused mode requires explicit advances; advance_ticks progresses all in-flight agents. Thermal is declining fastest in absolute runway but currently remains online; avoid unnecessary long idle. Agent energy regenerates only in Z0, so allow Agent 1 to recover between trips if needed. After Agent 1’s current gather, continue gathering node 8, return, process/deposit FilterCompound. Then resume alternating Agent 0 cryo and Agent 1 xenoflora cycles.
t=4402 S.2 compaction #2 tokens_before=121223 checkpoint_tick=4402 summary=ok (1966 chars verbatim below)
t=4402 S.2 | Plan: maintain all three outpost subsystems with parallel resource loops. Agent 0 handles CryoCrystal from Z3 for FuelRods (power), while Agent 1 handles GeothermalOre from Z1 for HeatCells (thermal); Xenoflora from Z1 can be substituted for Biofilter when its buffer needs attention. Gather roughly 2–3 inventory slots, return to Z0, process each raw slot at station 0 (30 ticks while power online), and deposit goods immediately.
t=4402 S.2 | 
t=4402 S.2 | Map/resource knowledge:
t=4402 S.2 | - Outpost Z0.
t=4402 S.2 | - Z1 via R0, length 134.2, travel ~268 ticks each way. GeothermalOre node 7 and XenofloraSample node 8 are always accessible.
t=4402 S.2 | - Z3 via R3, length 94.9, travel ~190 ticks each way. CryoCrystal node 10 is always accessible.
t=4402 S.2 | - Z2 ore, Z4 cryo, and Z5/Z6 thaw-gated resources exist but are not currently needed.
t=4402 S.2 | - No contention or major fauna problems encountered. Resource nodes regenerate slowly; node 10 has been reduced but remains usable, and node 7 remains plentiful.
t=4402 S.2 | 
t=4402 S.2 | Current state around tick 4402:
t=4402 S.2 | - Agent 0 is in Z0, idle after depositing 3 FuelRods. Energy ~99.8. Inventory empty.
t=4402 S.2 | - Agent 1 is on route R0 returning from Z1 to Z0 with 2 GeothermalOre slots (10 raw total), energy ~34.5; approximately 78 route ticks remain from the last known position. Do not issue a gather/process command until Agent 1 arrives.
t=4402 S.2 | - Base integrity 100. Buffers: thermal ~12.62, power ~24.29, biofilter ~23.70; all online. Thermal is the shortest runway but has just been replenished repeatedly. Power and biofilter are also healthy.
t=4402 S.2 | - Agent 1’s low energy is acceptable because it will regenerate in Z0; avoid sending it out again until enough energy is available.
t=4402 S.2 | 
t=4402 S.2 | Next actions: advance until Agent 1 reaches Z0, process and deposit its two ore slots to restore thermal. Then continue alternating Agent 0’s Z3 CryoCrystal trips and Agent 1’s Z1 ore/xenoflora trips, prioritizing whichever buffer has the shortest runway. Keep all subsystems online; avoid idle time at the outpost except for regeneration.
t=6668 S.3 compaction #3 tokens_before=121354 checkpoint_tick=6668 summary=ok (2043 chars verbatim below)
t=6668 S.3 | Plan: maintain all three outpost subsystems with parallel resource loops. Agent 0 primarily gathers CryoCrystal from Z3 for FuelRods (power). Agent 1 primarily gathers GeothermalOre from Z1 for HeatCells (thermal), with XenofloraSample from Z1 used for FilterCompounds (biofilter) when needed. Gather 2–3 inventory slots, return to Z0, process each slot at station 0 (30 ticks while power online), and deposit goods immediately.
t=6668 S.3 | 
t=6668 S.3 | Current state at tick 6668:
t=6668 S.3 | - Agent 0 is idle in Z0, empty inventory, energy 100.
t=6668 S.3 | - Agent 1 is in Z0 processing XenofloraSample slot 0; processing has just started and will take 30 ticks. Inventory has three XenofloraSample slots (5 units each), slots 0–2. Energy ~48.4.
t=6668 S.3 | - Base integrity remains 100 and all subsystems are online:
t=6668 S.3 |   - Thermal buffer ~12.49 (shortest runway; low)
t=6668 S.3 |   - Power buffer ~27.40 (ok)
t=6668 S.3 |   - Biofilter buffer ~18.13 (low)
t=6668 S.3 | - Agent 0’s recent CryoCrystal run returned 9 raw units (5 + 4), now being processed/deposited; Z3 node 10 is nearly depleted (~2 units and regenerating slowly). Do not rely on Z3 for future trips; use Z4 node 11 instead, which remains plentiful (~120 CryoCrystal), via Z3->Z4 route or pathfinding from Z0.
t=6668 S.3 | - Z1 node 7 GeothermalOre remains plentiful (~54), and node 8 XenofloraSample remains plentiful (~53), no contention. Z2 ore ~30, Z4 cryo ~120. Thaw-gated Z5/Z6 resources remain inaccessible (<0.5 thaw).
t=6668 S.3 | - Routes are traversable; Z0->Z1 takes ~268 ticks, Z0->Z3 ~190 ticks. Movement drains substantial energy. Agent 1 previously returned from Z1 nearly exhausted but regenerated in Z0; now energy is adequate.
t=6668 S.3 | 
t=6668 S.3 | Next actions: advance Agent 1 through its 30-tick Xenoflora processing, deposit the resulting FilterCompound, process/deposit its other two Xenoflora slots. Then send Agent 1 back to Z1 for GeothermalOre or more Xenoflora as runway dictates. Send Agent 0 to Z4 for CryoCrystal instead of depleted Z3, gather 2–3 slots, return, process and deposit FuelRods. Keep thermal prioritized if its buffer approaches zero; avoid letting any subsystem go offline.
t=9161 S.4 compaction #4 tokens_before=120679 checkpoint_tick=9161 summary=ok (2282 chars verbatim below)
t=9161 S.4 | Plan: Maintain all three outpost subsystems with parallel resource loops. Thermal is currently the critical priority; power and biofilter are online but low. Agent 0 should prioritize GeothermalOre runs for HeatCells, while Agent 1 can gather XenofloraSamples for FilterCompounds when thermal has adequate runway, switching to ore if thermal approaches zero. Continue gathering 2–3 inventory slots, return to Z0, process each slot at station 0 (30 ticks while power remains online), and deposit immediately.
t=9161 S.4 | 
t=9161 S.4 | Current state at tick 9161:
t=9161 S.4 | - Agent 0 is on route R0 from Z1 to Z0, carrying one slot of 5 GeothermalOre (quality 0.7). It just completed an ore gather in Z1 and is returning.
t=9161 S.4 | - Agent 1 is in Z1 with one completed Xenoflora gather in progress/history; its current inventory/state was not directly observed after the latest concurrent advance, but it was gathering XenofloraSample node 8. It should finish/verify inventory, then return to Z0 rather than gather more due to thermal urgency.
t=9161 S.4 | - Base integrity remains 100 and all subsystems are online:
t=9161 S.4 |   - Thermal buffer ~4.34/50, critical; must deposit HeatCells soon.
t=9161 S.4 |   - Power buffer ~14.19/50, low.
t=9161 S.4 |   - Biofilter buffer ~23.62/50, low but safe.
t=9161 S.4 | - Agent 0’s return trip and subsequent processing are urgent but likely still within the thermal runway if no unnecessary travel occurs.
t=9161 S.4 | 
t=9161 S.4 | Map/resource knowledge:
t=9161 S.4 | - Z1 nodes: node 7 GeothermalOre, node 8 XenofloraSample, both plentiful and accessible, no contention now.
t=9161 S.4 | - Z4 node 11 CryoCrystal remains plentiful (~103), best source for FuelRods; Z3 node 10 is nearly depleted but slowly regenerating, so avoid relying on it.
t=9161 S.4 | - Z2 node 9 GeothermalOre is available but lower quality (~0.5), while Z5/Z6 resources remain thaw-gated and inaccessible.
t=9161 S.4 | - Travel is expensive: Z0–Z1 takes ~269 ticks each way; Z0–Z4 via Z3 takes ~369 ticks one way. Movement drains substantial energy.
t=9161 S.4 | - Previous loops successfully maintained integrity; no corruption or leviathan issues encountered.
t=9161 S.4 | 
t=9161 S.4 | Next: Let Agent 0 reach Z0, process/deposit its ore immediately (yield about 3 HeatCells). Let Agent 1 return to Z0 with its Xenoflora, process/deposit FilterCompounds afterward. Then reassess thermal; if still critical, send an agent for more ore, otherwise resume alternating ore/cryo/bio loops.

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=130) -> pending [T 19.33 P 23.91 B 19.69]
t=133 A0 advance_ticks(ticks=140) -> success [T 18.63 P 22.76 B 19.37]
t=273 A0 gather(resource_node=7) -> started [T 18.63 P 22.75 B 19.37]
t=274 A1 gather(resource_node=8) -> started STALE(arrival_bet,age=271) [T 18.62 P 22.74 B 19.37]
t=275 A0 advance_ticks(ticks=15) -> success [T 18.55 P 22.62 B 19.33]
t=290 A0 gather(resource_node=7) -> started [T 18.54 P 22.61 B 19.33]
t=291 A1 gather(resource_node=8) -> started STALE(ended,age=16) [T 18.54 P 22.60 B 19.33]
t=292 A0 advance_ticks(ticks=15) -> success [T 18.46 P 22.48 B 19.29]
t=307 A1 advance_ticks(ticks=15) -> success [T 18.39 P 22.36 B 19.26]
t=322 A0 move_to(target_zone=0) -> pending [T 18.38 P 22.35 B 19.26]
t=323 A1 move_to(target_zone=0) -> pending [T 18.38 P 22.34 B 19.25]
t=324 A0 advance_ticks(ticks=270) -> success [T 17.03 P 20.12 B 18.63]
t=594 A0 process(input_slot=0,station=0) -> started [T 17.02 P 20.12 B 18.63]
t=595 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=271) [T 17.02 P 20.11 B 18.63]
t=596 A0 advance_ticks(ticks=30) -> success [T 16.87 P 19.86 B 18.56]
t=626 A0 deposit(target=0,slot=2) -> success [T 19.86 P 19.85 B 18.56]
t=627 A1 advance_ticks(ticks=30) -> success [T 19.71 P 19.61 B 18.49]
t=657 A1 deposit(target=0,slot=2) -> success [T 19.71 P 19.60 B 20.49]
t=658 A0 process(input_slot=1,station=0) -> started [T 19.70 P 19.59 B 20.48]
t=659 A1 process(input_slot=1,station=0) -> started [T 19.70 P 19.58 B 20.48]
t=660 A0 advance_ticks(ticks=30) -> success [T 19.55 P 19.34 B 20.41]
t=690 A1 advance_ticks(ticks=30) -> success [T 19.41 P 19.11 B 20.35]
t=720 A0 deposit(target=0,slot=0) -> success [T 22.39 P 19.08 B 20.34]
t=721 A1 deposit(target=0,slot=0) -> success [T 22.39 P 19.07 B 22.34]
t=722 A0 move_to(target_zone=3) -> pending [T 22.38 P 19.06 B 22.34]
t=723 A1 move_to(target_zone=1) -> pending [T 22.38 P 19.06 B 22.33]
t=724 A0 advance_ticks(ticks=190) -> success [T 21.42 P 17.49 B 21.89]
t=914 A0 gather(resource_node=10) -> started [T 21.42 P 17.49 B 21.89]
t=915 A0 advance_ticks(ticks=15) -> success [T 21.34 P 17.36 B 21.86]
t=930 A0 gather(resource_node=10) -> started [T 21.34 P 17.35 B 21.86]
t=931 A0 advance_ticks(ticks=15) -> success [T 21.26 P 17.23 B 21.82]
t=946 A0 gather(resource_node=10) -> started [T 21.26 P 17.22 B 21.82]
t=947 A0 advance_ticks(ticks=15) -> success [T 21.18 P 17.10 B 21.78]
t=962 A0 move_to(target_zone=0) -> pending [T 21.18 P 17.09 B 21.78]
t=963 A0 advance_ticks(ticks=190) -> success [T 20.22 P 15.53 B 21.34]
t=1153 A0 process(input_slot=0,station=0) -> started [T 20.22 P 15.52 B 21.34]
t=1154 A0 advance_ticks(ticks=30) -> success [T 20.07 P 15.27 B 21.27]
t=1184 A0 deposit(target=0,slot=3) -> success [T 20.06 P 18.26 B 21.27]
t=1185 A0 process(input_slot=1,station=0) -> started [T 20.06 P 18.25 B 21.27]
t=1186 A0 advance_ticks(ticks=30) -> success [T 19.91 P 18.01 B 21.20]
t=1216 A0 deposit(target=0,slot=0) -> success [T 19.90 P 21.00 B 21.19]
t=1217 A0 process(input_slot=2,station=0) -> started [T 19.90 P 20.99 B 21.19]
t=1218 A0 advance_ticks(ticks=30) -> success [T 19.75 P 20.74 B 21.12]
t=1248 A0 deposit(target=0,slot=0) -> success [T 19.74 P 23.73 B 21.12]
t=1249 A1 observe() -> ok [T 19.74 P 23.73 B 21.12]
t=1249 A1 gather(resource_node=8) -> started [T 19.74 P 23.73 B 21.12]
t=1250 A1 advance_ticks(ticks=15) -> success [T 19.66 P 23.60 B 21.08]
t=1265 A1 gather(resource_node=8) -> started [T 19.65 P 23.59 B 21.08]
t=1266 A1 advance_ticks(ticks=15) -> success [T 19.58 P 23.47 B 21.05]
t=1281 A1 move_to(target_zone=0) -> pending [T 19.57 P 23.46 B 21.04]
t=1282 A1 advance_ticks(ticks=268) -> pending [T 18.22 P 21.25 B 20.42]
t=1550 A1 process(input_slot=0,station=0) -> started [T 18.22 P 21.24 B 20.42]
t=1551 A1 advance_ticks(ticks=30) -> success [T 18.08 P 21.02 B 20.36]
t=1581 A1 deposit(target=0,slot=2) -> success [T 18.06 P 20.98 B 22.35]
t=1582 A1 process(input_slot=1,station=0) -> started [T 18.06 P 20.98 B 22.35]
t=1583 A1 advance_ticks(ticks=30) -> success [T 17.91 P 20.73 B 22.28]
t=1613 A1 deposit(target=0,slot=0) -> success [T 17.90 P 20.72 B 24.28]
t=1614 A0 move_to(target_zone=3) -> pending [T 17.90 P 20.71 B 24.27]
t=1615 A0 advance_ticks(ticks=190) -> success [T 16.94 P 19.14 B 23.83]
t=1805 A0 gather(resource_node=10) -> started [T 16.93 P 19.13 B 23.83]
t=1806 A1 move_to(target_zone=1) -> pending [T 16.93 P 19.12 B 23.83]
t=1807 A0 advance_ticks(ticks=15) -> success [T 16.85 P 19.00 B 23.79]
t=1822 A0 gather(resource_node=10) -> started [T 16.85 P 18.99 B 23.79]
t=1823 A0 advance_ticks(ticks=15) -> success [T 16.77 P 18.87 B 23.76]
t=1838 A0 gather(resource_node=10) -> started [T 16.77 P 18.86 B 23.75]
t=1839 A0 advance_ticks(ticks=15) -> success [T 16.69 P 18.73 B 23.72]
t=1854 A0 move_to(target_zone=0) -> pending [T 16.69 P 18.72 B 23.72]
t=1855 A0 advance_ticks(ticks=190) -> success [T 15.73 P 17.15 B 23.27]
t=2045 A0 process(input_slot=0,station=0) -> started [T 15.72 P 17.14 B 23.27]
t=2046 A0 advance_ticks(ticks=30) -> success [T 15.57 P 16.89 B 23.20]
t=2076 A0 deposit(target=0,slot=3) -> success [T 15.56 P 19.88 B 23.20]
t=2077 A0 process(input_slot=1,station=0) -> started [T 15.56 P 19.88 B 23.20]
t=2078 A0 advance_ticks(ticks=30) -> success [T 15.41 P 19.63 B 23.13]
t=2108 A0 deposit(target=0,slot=0) -> success [T 15.40 P 22.62 B 23.12]
t=2109 A0 process(input_slot=2,station=0) -> started [T 15.40 P 22.61 B 23.12]
t=2110 A0 advance_ticks(ticks=30) -> success [T 15.24 P 22.36 B 23.05]
t=2140 A0 deposit(target=0,slot=0) -> success [T 15.24 P 25.35 B 23.05]
t=2141 A1 observe() -> ok [T 15.24 P 25.35 B 23.05]
t=2141 A1 gather(resource_node=8) -> started [T 15.23 P 25.34 B 23.05]
t=2142 A1 advance_ticks(ticks=15) -> success [T 15.16 P 25.22 B 23.01]
t=2157 A1 gather(resource_node=8) -> started [T 15.15 P 25.21 B 23.01]
t=2158 A1 advance_ticks(ticks=15) -> success [T 15.08 P 25.09 B 22.98]
t=2173 A1 gather(resource_node=8) -> started [T 15.07 P 25.08 B 22.97]
t=2174 A1 advance_ticks(ticks=15) -> success [T 15.00 P 24.95 B 22.94]
t=2189 A1 move_to(target_zone=0) -> pending [T 14.99 P 24.94 B 22.94]
t=2190 A1 advance_ticks(ticks=268) -> pending [T 13.63 P 22.71 B 22.31]
t=2458 A1 process(input_slot=0,station=0) -> started [T 13.62 P 22.70 B 22.31]
t=2459 A1 advance_ticks(ticks=30) -> success [T 13.47 P 22.45 B 22.24]
t=2489 A1 deposit(target=0,slot=3) -> success [T 13.47 P 22.45 B 24.24]
t=2490 A1 process(input_slot=1,station=0) -> started [T 13.46 P 22.44 B 24.23]
t=2491 A1 advance_ticks(ticks=30) -> success [T 13.31 P 22.19 B 24.16]
t=2521 A1 deposit(target=0,slot=0) -> success [T 13.30 P 22.18 B 26.16]
t=2522 A1 process(input_slot=2,station=0) -> started [T 13.30 P 22.17 B 26.16]
t=2523 A1 advance_ticks(ticks=30) -> success [T 13.15 P 21.92 B 26.09]
t=2553 A1 deposit(target=0,slot=0) -> success [T 13.14 P 21.91 B 28.09]
t=2554 A0 move_to(target_zone=3) -> pending [T 13.14 P 21.90 B 28.08]
t=2555 A0 advance_ticks(ticks=190) -> success [T 12.17 P 20.32 B 27.64]
t=2745 A0 gather(resource_node=10) -> started [T 12.16 P 20.31 B 27.64]
t=2746 A0 advance_ticks(ticks=15) -> success [T 12.09 P 20.18 B 27.60]
t=2761 A0 gather(resource_node=10) -> started [T 12.08 P 20.17 B 27.60]
t=2762 A0 advance_ticks(ticks=15) -> success [T 12.01 P 20.05 B 27.56]
t=2777 A0 gather(resource_node=10) -> started [T 12.00 P 20.04 B 27.56]
t=2778 A0 advance_ticks(ticks=15) -> success [T 11.92 P 19.91 B 27.52]
t=2793 A0 move_to(target_zone=0) -> pending [T 11.92 P 19.91 B 27.52]
t=2794 A0 advance_ticks(ticks=190) -> success [T 10.95 P 18.31 B 27.08]
t=2984 A0 process(input_slot=0,station=0) -> started [T 10.94 P 18.31 B 27.07]
t=2985 A0 advance_ticks(ticks=30) -> success [T 10.79 P 18.05 B 27.00]
t=3015 A0 deposit(target=0,slot=3) -> success [T 10.78 P 21.05 B 27.00]
t=3016 A0 process(input_slot=1,station=0) -> started [T 10.78 P 21.04 B 27.00]
t=3017 A0 advance_ticks(ticks=30) -> success [T 10.63 P 20.79 B 26.93]
t=3047 A0 deposit(target=0,slot=0) -> success [T 10.62 P 23.78 B 26.93]
t=3048 A0 process(input_slot=2,station=0) -> started [T 10.61 P 23.77 B 26.92]
t=3049 A0 advance_ticks(ticks=30) -> success [T 10.46 P 23.52 B 26.85]
t=3079 A0 deposit(target=0,slot=0) -> success [T 10.46 P 26.51 B 26.85]
t=3080 A1 move_to(target_zone=1) -> pending [T 10.45 P 26.50 B 26.85]
t=3081 A1 advance_ticks(ticks=268) -> pending [T 9.08 P 24.24 B 26.21]
t=3349 A1 gather(resource_node=7) -> started [T 9.07 P 24.24 B 26.21]
t=3350 A1 advance_ticks(ticks=15) -> success [T 8.99 P 24.11 B 26.18]
t=3365 A1 gather(resource_node=7) -> started [T 8.99 P 24.10 B 26.17]
t=3366 A1 advance_ticks(ticks=15) -> success [T 8.91 P 23.97 B 26.14]
t=3381 A1 gather(resource_node=7) -> started [T 8.91 P 23.97 B 26.14]
t=3382 A1 advance_ticks(ticks=15) -> success [T 8.83 P 23.84 B 26.10]
t=3397 A1 move_to(target_zone=0) -> pending [T 8.82 P 23.83 B 26.10]
t=3398 A1 advance_ticks(ticks=268) -> pending [T 7.44 P 21.56 B 25.46]
t=3666 A1 process(input_slot=0,station=0) -> started [T 7.44 P 21.56 B 25.46]
t=3667 A1 advance_ticks(ticks=30) -> success [T 7.28 P 21.30 B 25.39]
t=3697 A1 deposit(target=0,slot=3) -> success [T 10.28 P 21.29 B 25.39]
t=3698 A1 process(input_slot=1,station=0) -> started [T 10.27 P 21.28 B 25.38]
t=3699 A1 advance_ticks(ticks=30) -> success [T 10.12 P 21.03 B 25.31]
t=3729 A1 deposit(target=0,slot=0) -> success [T 13.11 P 21.02 B 25.31]
t=3730 A1 process(input_slot=2,station=0) -> started [T 13.11 P 21.01 B 25.31]
t=3731 A1 advance_ticks(ticks=30) -> success [T 12.95 P 20.76 B 25.24]
t=3761 A1 deposit(target=0,slot=0) -> success [T 15.95 P 20.75 B 25.23]
t=3762 A0 move_to(target_zone=3) -> pending [T 15.94 P 20.74 B 25.23]
t=3763 A1 move_to(target_zone=1) -> pending [T 15.94 P 20.73 B 25.23]
t=3764 A0 advance_ticks(ticks=190) -> success [T 14.95 P 19.12 B 24.78]
t=3954 A0 gather(resource_node=10) -> started [T 14.95 P 19.11 B 24.77]
t=3955 A0 advance_ticks(ticks=15) -> success [T 14.87 P 18.98 B 24.74]
t=3970 A0 gather(resource_node=10) -> started [T 14.86 P 18.97 B 24.74]
t=3971 A0 advance_ticks(ticks=15) -> success [T 14.78 P 18.85 B 24.70]
t=3986 A0 gather(resource_node=10) -> started [T 14.78 P 18.84 B 24.70]
t=3987 A0 advance_ticks(ticks=15) -> success [T 14.70 P 18.71 B 24.66]
t=4002 A0 move_to(target_zone=0) -> pending [T 14.70 P 18.70 B 24.66]
t=4003 A1 advance_ticks(ticks=80) -> success [T 14.28 P 18.02 B 24.47]
t=4083 A1 gather(resource_node=7) -> started [T 14.28 P 18.01 B 24.47]
t=4084 A1 advance_ticks(ticks=15) -> success [T 14.20 P 17.88 B 24.43]
t=4099 A1 gather(resource_node=7) -> started [T 14.19 P 17.87 B 24.43]
t=4100 A1 advance_ticks(ticks=15) -> success [T 14.15 P 17.80 B 24.41]
t=4115 A1 move_to(target_zone=0) -> pending [T 14.11 P 17.74 B 24.39]
t=4116 A0 advance_ticks(ticks=190) -> success [T 13.12 P 16.11 B 23.93]
t=4306 A0 process(input_slot=0,station=0) -> started [T 13.11 P 16.11 B 23.93]
t=4307 A0 advance_ticks(ticks=30) -> success [T 12.96 P 15.85 B 23.86]
t=4337 A0 deposit(target=0,slot=3) -> success [T 12.95 P 18.84 B 23.86]
t=4338 A0 process(input_slot=1,station=0) -> started [T 12.95 P 18.83 B 23.86]
t=4339 A0 advance_ticks(ticks=30) -> success [T 12.79 P 18.57 B 23.78]
t=4369 A0 deposit(target=0,slot=0) -> success [T 12.78 P 21.57 B 23.78]
t=4370 A0 process(input_slot=2,station=0) -> started [T 12.78 P 21.56 B 23.78]
t=4371 A0 advance_ticks(ticks=30) -> success [T 12.62 P 21.30 B 23.71]
t=4401 A0 deposit(target=0,slot=0) -> success [T 12.62 P 24.29 B 23.70]
t=4402 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=286) [T 12.61 P 24.28 B 23.70]
t=4403 A1 advance_ticks(ticks=30) -> success [T 12.45 P 24.03 B 23.63]
t=4433 A1 deposit(target=0,slot=2) -> success [T 15.45 P 24.02 B 23.63]
t=4434 A1 process(input_slot=1,station=0) -> started [T 15.44 P 24.01 B 23.62]
t=4435 A1 advance_ticks(ticks=30) -> success [T 15.29 P 23.75 B 23.55]
t=4465 A1 deposit(target=0,slot=0) -> success [T 18.28 P 23.74 B 23.55]
t=4466 A0 move_to(target_zone=3) -> pending [T 18.28 P 23.73 B 23.55]
t=4467 A1 move_to(target_zone=1) -> pending [T 18.27 P 23.72 B 23.54]
t=4468 A0 advance_ticks(ticks=190) -> success [T 17.27 P 22.09 B 23.09]
t=4658 A0 gather(resource_node=10) -> started [T 17.27 P 22.08 B 23.08]
t=4659 A0 advance_ticks(ticks=15) -> success [T 17.19 P 21.95 B 23.05]
t=4674 A0 gather(resource_node=10) -> started [T 17.19 P 21.94 B 23.05]
t=4675 A0 advance_ticks(ticks=15) -> success [T 17.11 P 21.81 B 23.01]
t=4690 A0 gather(resource_node=10) -> started [T 17.10 P 21.81 B 23.01]
t=4691 A0 advance_ticks(ticks=15) -> success [T 17.02 P 21.68 B 22.97]
t=4706 A0 move_to(target_zone=0) -> pending [T 17.02 P 21.67 B 22.97]
t=4707 A0 advance_ticks(ticks=190) -> success [T 16.02 P 20.03 B 22.51]
t=4897 A0 process(input_slot=0,station=0) -> started [T 16.01 P 20.02 B 22.50]
t=4898 A0 advance_ticks(ticks=30) -> success [T 15.85 P 19.76 B 22.43]
t=4928 A0 deposit(target=0,slot=3) -> success [T 15.85 P 22.75 B 22.43]
t=4929 A0 process(input_slot=1,station=0) -> started [T 15.84 P 22.74 B 22.43]
t=4930 A0 advance_ticks(ticks=30) -> success [T 15.68 P 22.48 B 22.35]
t=4960 A0 deposit(target=0,slot=0) -> success [T 15.68 P 25.47 B 22.35]
t=4961 A0 process(input_slot=2,station=0) -> started [T 15.67 P 25.46 B 22.35]
t=4962 A1 gather(resource_node=7) -> started STALE(arrival_bet,age=494) [T 15.67 P 25.45 B 22.35]
t=4963 A0 advance_ticks(ticks=30) -> success [T 15.51 P 25.19 B 22.27]
t=4993 A1 gather(resource_node=7) -> started STALE(ended,age=30) [T 15.50 P 25.19 B 22.27]
t=4994 A0 deposit(target=0,slot=0) -> success [T 15.50 P 28.18 B 22.27]
t=4995 A1 advance_ticks(ticks=15) -> success [T 15.42 P 28.05 B 22.23]
t=5010 A1 move_to(target_zone=0) -> pending [T 15.41 P 28.04 B 22.23]
t=5011 A1 wait_for(max_ticks=1000) -> success [T 13.99 P 25.70 B 21.57]
t=5280 A1 process(input_slot=0,station=0) -> started [T 13.98 P 25.69 B 21.57]
t=5281 A1 advance_ticks(ticks=30) -> success [T 13.82 P 25.43 B 21.50]
t=5311 A1 deposit(target=0,slot=2) -> success [T 16.82 P 25.42 B 21.50]
t=5312 A1 process(input_slot=1,station=0) -> started [T 16.81 P 25.41 B 21.49]
t=5313 A1 advance_ticks(ticks=30) -> success [T 16.65 P 25.15 B 21.42]
t=5343 A1 deposit(target=0,slot=0) -> success [T 19.65 P 25.14 B 21.42]
t=5344 A0 move_to(target_zone=3) -> pending [T 19.64 P 25.13 B 21.41]
t=5345 A0 advance_ticks(ticks=190) -> success [T 18.63 P 23.47 B 20.95]
t=5535 A0 gather(resource_node=10) -> started [T 18.62 P 23.46 B 20.95]
t=5536 A0 advance_ticks(ticks=15) -> success [T 18.54 P 23.33 B 20.91]
t=5551 A0 gather(resource_node=10) -> started [T 18.54 P 23.32 B 20.91]
t=5552 A0 advance_ticks(ticks=15) -> success [T 18.46 P 23.19 B 20.87]
t=5567 A0 gather(resource_node=10) -> started [T 18.45 P 23.18 B 20.87]
t=5568 A0 advance_ticks(ticks=15) -> success [T 18.37 P 23.05 B 20.83]
t=5583 A0 move_to(target_zone=0) -> pending [T 18.36 P 23.04 B 20.83]
t=5584 A0 advance_ticks(ticks=190) -> success [T 17.35 P 21.37 B 20.36]
t=5774 A0 process(input_slot=0,station=0) -> started [T 17.34 P 21.36 B 20.36]
t=5775 A0 advance_ticks(ticks=30) -> success [T 17.18 P 21.09 B 20.28]
t=5805 A0 deposit(target=0,slot=3) -> success [T 17.17 P 24.08 B 20.28]
t=5806 A0 process(input_slot=1,station=0) -> started [T 17.17 P 24.08 B 20.28]
t=5807 A0 advance_ticks(ticks=30) -> success [T 17.01 P 23.81 B 20.20]
t=5837 A0 deposit(target=0,slot=0) -> success [T 17.00 P 26.80 B 20.20]
t=5838 A0 process(input_slot=2,station=0) -> started [T 17.00 P 26.79 B 20.20]
t=5839 A0 advance_ticks(ticks=30) -> success [T 16.83 P 26.53 B 20.12]
t=5869 A0 deposit(target=0,slot=0) -> success [T 16.83 P 29.52 B 20.12]
t=5870 A0 move_to(target_zone=3) -> pending [T 16.82 P 29.51 B 20.12]
t=5871 A1 move_to(target_zone=1) -> pending [T 16.82 P 29.50 B 20.12]
t=5872 A0 advance_ticks(ticks=190) -> success [T 15.79 P 27.82 B 19.64]
t=6062 A0 gather(resource_node=10) -> started [T 15.79 P 27.81 B 19.64]
t=6063 A0 advance_ticks(ticks=15) -> success [T 15.71 P 27.68 B 19.60]
t=6078 A0 gather(resource_node=10) -> started [T 15.70 P 27.67 B 19.60]
t=6079 A0 advance_ticks(ticks=15) -> success [T 15.62 P 27.54 B 19.56]
t=6094 A0 move_to(target_zone=0) -> pending [T 15.61 P 27.53 B 19.56]
t=6095 A0 advance_ticks(ticks=190) -> success [T 14.58 P 25.84 B 19.09]
t=6285 A0 process(input_slot=0,station=0) -> started [T 14.58 P 25.83 B 19.09]
t=6286 A1 gather(resource_node=8) -> started STALE(arrival_bet,age=414) [T 14.57 P 25.82 B 19.08]
t=6287 A0 advance_ticks(ticks=30) -> success [T 14.41 P 25.55 B 19.01]
t=6317 A0 deposit(target=0,slot=2) -> success [T 14.40 P 28.54 B 19.01]
t=6318 A0 process(input_slot=1,station=0) -> started [T 14.40 P 28.53 B 19.00]
t=6319 A0 advance_ticks(ticks=30) -> success [T 14.23 P 28.26 B 18.93]
t=6349 A0 deposit(target=0,slot=0) -> success [T 14.23 P 30.26 B 18.93]
t=6350 A1 advance_ticks(ticks=15) -> success [T 14.15 P 30.12 B 18.89]
t=6365 A1 gather(resource_node=8) -> started [T 14.14 P 30.11 B 18.89]
t=6366 A1 advance_ticks(ticks=15) -> success [T 14.06 P 29.98 B 18.85]
t=6381 A1 gather(resource_node=8) -> started [T 14.05 P 29.97 B 18.85]
t=6382 A1 advance_ticks(ticks=15) -> success [T 13.97 P 29.84 B 18.81]
t=6397 A1 move_to(target_zone=0) -> pending [T 13.97 P 29.83 B 18.81]
t=6398 A1 wait_for(max_ticks=1000) -> success [T 12.50 P 27.41 B 18.13]
t=6667 A1 process(input_slot=0,station=0) -> started [T 12.49 P 27.40 B 18.13]
t=6668 A0 move_to(target_zone=4) -> pending [T 12.48 P 27.40 B 18.12]
t=6669 A1 advance_ticks(ticks=30) -> success [T 12.32 P 27.13 B 18.05]
t=6699 A1 deposit(target=0,slot=3) -> success [T 12.31 P 27.12 B 20.04]
t=6700 A1 process(input_slot=1,station=0) -> started [T 12.31 P 27.11 B 20.04]
t=6701 A1 advance_ticks(ticks=30) -> success [T 12.14 P 26.84 B 19.97]
t=6731 A1 deposit(target=0,slot=0) -> success [T 12.14 P 26.83 B 21.96]
t=6732 A1 process(input_slot=2,station=0) -> started [T 12.13 P 26.82 B 21.96]
t=6733 A1 advance_ticks(ticks=30) -> success [T 11.97 P 26.55 B 21.89]
t=6763 A1 deposit(target=0,slot=0) -> success [T 11.96 P 26.54 B 23.88]
t=6764 A0 wait_for(max_ticks=500) -> success [T 10.44 P 24.05 B 23.18]
t=7039 A0 gather(resource_node=11) -> started [T 10.44 P 24.04 B 23.18]
t=7040 A0 advance_ticks(ticks=15) -> success [T 10.36 P 23.90 B 23.14]
t=7055 A0 gather(resource_node=11) -> started [T 10.35 P 23.89 B 23.14]
t=7056 A0 advance_ticks(ticks=15) -> success [T 10.27 P 23.76 B 23.10]
t=7071 A0 gather(resource_node=11) -> started [T 10.26 P 23.75 B 23.10]
t=7072 A0 advance_ticks(ticks=15) -> success [T 10.18 P 23.61 B 23.06]
t=7087 A0 move_to(target_zone=0) -> pending [T 10.17 P 23.60 B 23.06]
t=7088 A1 move_to(target_zone=1) -> pending [T 10.17 P 23.59 B 23.06]
t=7089 A0 wait_for(max_ticks=500) -> success [T 8.11 P 20.22 B 22.11]
t=7458 A0 process(input_slot=0,station=0) -> started [T 8.10 P 20.21 B 22.11]
t=7459 A1 gather(resource_node=7) -> started STALE(arrival_bet,age=370) [T 8.10 P 20.20 B 22.11]
t=7460 A0 advance_ticks(ticks=30) -> success [T 7.93 P 19.93 B 22.03]
t=7490 A0 deposit(target=0,slot=3) -> success [T 7.93 P 21.92 B 22.03]
t=7491 A0 process(input_slot=1,station=0) -> started [T 7.92 P 21.91 B 22.02]
t=7492 A1 advance_ticks(ticks=15) -> success [T 7.84 P 21.77 B 21.98]
t=7507 A1 gather(resource_node=7) -> started [T 7.83 P 21.76 B 21.98]
t=7508 A0 advance_ticks(ticks=30) -> success [T 7.66 P 21.49 B 21.90]
t=7538 A0 deposit(target=0,slot=0) -> success [T 7.66 P 23.48 B 21.90]
t=7539 A0 process(input_slot=2,station=0) -> started [T 7.65 P 23.47 B 21.90]
t=7540 A0 advance_ticks(ticks=30) -> success [T 7.48 P 23.19 B 21.82]
t=7570 A0 deposit(target=0,slot=0) -> success [T 7.48 P 25.18 B 21.82]
t=7571 A1 observe() -> ok [T 7.48 P 25.18 B 21.82]
t=7571 A1 move_to(target_zone=0) -> pending [T 7.47 P 25.17 B 21.82]
t=7572 A1 wait_for(max_ticks=400) -> success [T 5.95 P 22.68 B 21.12]
t=7841 A1 process(input_slot=0,station=0) -> started [T 5.95 P 22.67 B 21.12]
t=7842 A1 advance_ticks(ticks=30) -> success [T 5.78 P 22.40 B 21.04]
t=7872 A1 deposit(target=0,slot=2) -> success [T 8.77 P 22.39 B 21.04]
t=7873 A1 process(input_slot=1,station=0) -> started [T 8.77 P 22.38 B 21.03]
t=7874 A1 advance_ticks(ticks=30) -> success [T 8.60 P 22.10 B 20.95]
t=7904 A1 deposit(target=0,slot=0) -> success [T 11.59 P 22.09 B 20.95]
t=7905 A0 move_to(target_zone=4) -> pending [T 11.59 P 22.08 B 20.95]
t=7906 A1 move_to(target_zone=1) -> pending [T 11.58 P 22.07 B 20.95]
t=7907 A0 wait_for(max_ticks=500) -> success [T 9.48 P 18.62 B 19.98]
t=8276 A0 gather(resource_node=11) -> started [T 9.47 P 18.61 B 19.98]
t=8277 A1 wait_for(max_ticks=300) -> success [T 9.47 P 18.61 B 19.98]
t=8277 A1 gather(resource_node=8) -> started [T 9.46 P 18.60 B 19.97]
t=8278 A0 advance_ticks(ticks=15) -> success [T 9.38 P 18.46 B 19.93]
t=8293 A0 gather(resource_node=11) -> started [T 9.37 P 18.45 B 19.93]
t=8294 A1 gather(resource_node=8) -> started STALE(ended,age=16) [T 9.37 P 18.44 B 19.93]
t=8295 A0 advance_ticks(ticks=15) -> success [T 9.28 P 18.30 B 19.89]
t=8310 A1 gather(resource_node=8) -> started STALE(ended,age=15) [T 9.28 P 18.29 B 19.89]
t=8311 A0 advance_ticks(ticks=15) -> success [T 9.19 P 18.15 B 19.85]
t=8326 A1 advance_ticks(ticks=15) -> success [T 9.10 P 18.01 B 19.81]
t=8341 A0 move_to(target_zone=0) -> pending [T 9.10 P 18.00 B 19.80]
t=8342 A1 move_to(target_zone=0) -> pending [T 9.09 P 17.99 B 19.80]
t=8343 A0 wait_for(max_ticks=400) -> success [T 6.96 P 14.50 B 18.82]
t=8712 A0 process(input_slot=0,station=0) -> started [T 6.96 P 14.49 B 18.82]
t=8713 A0 advance_ticks(ticks=30) -> success [T 6.78 P 14.20 B 18.74]
t=8743 A0 deposit(target=0,slot=2) -> success [T 6.78 P 16.19 B 18.74]
t=8744 A0 process(input_slot=1,station=0) -> started [T 6.77 P 16.18 B 18.73]
t=8745 A0 advance_ticks(ticks=30) -> success [T 6.60 P 15.90 B 18.65]
t=8775 A0 deposit(target=0,slot=0) -> success [T 6.59 P 17.89 B 18.65]
t=8776 A1 observe() -> ok [T 6.59 P 17.89 B 18.65]
t=8776 A1 process(input_slot=0,station=0) -> started [T 6.58 P 17.88 B 18.65]
t=8777 A1 advance_ticks(ticks=30) -> success [T 6.41 P 17.59 B 18.57]
t=8807 A1 deposit(target=0,slot=3) -> success [T 6.40 P 17.58 B 20.57]
t=8808 A1 process(input_slot=1,station=0) -> started [T 6.40 P 17.57 B 20.56]
t=8809 A1 advance_ticks(ticks=30) -> success [T 6.22 P 17.29 B 20.48]
t=8839 A1 deposit(target=0,slot=0) -> success [T 6.22 P 17.28 B 22.48]
t=8840 A1 process(input_slot=2,station=0) -> started [T 6.21 P 17.27 B 22.48]
t=8841 A1 advance_ticks(ticks=30) -> success [T 6.04 P 16.98 B 22.40]
t=8871 A1 deposit(target=0,slot=0) -> success [T 6.03 P 16.97 B 24.39]
t=8872 A1 move_to(target_zone=1) -> pending [T 6.02 P 16.96 B 24.39]
t=8873 A0 move_to(target_zone=1) -> pending [T 6.02 P 16.95 B 24.39]
t=8874 A0 wait_for(max_ticks=300) -> success [T 4.44 P 14.37 B 23.66]
t=9143 A0 gather(resource_node=7) -> started [T 4.44 P 14.36 B 23.66]
t=9144 A1 gather(resource_node=8) -> started STALE(arrival_bet,age=271) [T 4.43 P 14.35 B 23.66]
t=9145 A0 advance_ticks(ticks=15) -> success [T 4.34 P 14.20 B 23.62]
t=9160 A0 move_to(target_zone=0) -> pending [T 4.34 P 14.19 B 23.62]
t=9161 A0 advance_ticks(ticks=15) -> pending [T 4.25 P 14.05 B 23.57]
t=9176 A1 observe() -> ok [T 4.25 P 14.05 B 23.57]
t=9176 A1 move_to(target_zone=0) -> pending [T 4.24 P 14.04 B 23.57]
t=9177 A0 wait_for(max_ticks=400) -> success [T 2.75 P 11.59 B 22.88]
t=9430 A0 process(input_slot=0,station=0) -> started [T 2.74 P 11.58 B 22.88]
t=9431 A0 advance_ticks(ticks=30) -> success [T 2.56 P 11.29 B 22.80]
t=9461 A0 deposit(target=0,slot=1) -> success [T 5.56 P 11.28 B 22.80]
t=9462 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=285) [T 5.55 P 11.27 B 22.79]
t=9463 A1 advance_ticks(ticks=30) -> success [T 5.37 P 10.97 B 22.71]
t=9493 A1 deposit(target=0,slot=1) -> success [T 5.37 P 10.96 B 24.71]
t=9494 A0 move_to(target_zone=1) -> pending [T 5.36 P 10.95 B 24.71]
t=9495 A1 move_to(target_zone=1) -> pending [T 5.36 P 10.94 B 24.70]
t=9496 A0 advance_ticks(ticks=269) -> success [T 3.75 P 8.31 B 23.96]
t=9765 A0 gather(resource_node=7) -> started [T 3.74 P 8.30 B 23.96]
t=9766 A1 gather(resource_node=7) -> started STALE(arrival_bet,age=270) [T 3.74 P 8.29 B 23.96]
t=9767 A0 advance_ticks(ticks=15) -> success [T 3.65 P 8.14 B 23.92]
t=9782 A1 advance_ticks(ticks=15) -> success [T 3.56 P 7.99 B 23.88]
t=9797 A0 move_to(target_zone=0) -> pending [T 3.55 P 7.98 B 23.87]
t=9798 A1 move_to(target_zone=0) -> pending [T 3.55 P 7.97 B 23.87]
t=9799 A0 wait_for(max_ticks=300) -> success [T 1.81 P 5.14 B 23.07]
t=10086 A0 process(input_slot=0,station=0) -> exhausted [T 1.81 P 5.13 B 23.07]
t=10087 A0 advance_ticks(ticks=30) -> exhausted [T 1.63 P 4.83 B 22.99]
t=10117 A0 process(input_slot=0,station=0) -> exhausted [T 1.62 P 4.82 B 22.99]
t=10118 A0 advance_ticks(ticks=40) -> exhausted [T 1.38 P 4.42 B 22.87]
t=10158 A0 advance_ticks(ticks=70) -> exhausted [T 0.95 P 3.72 B 22.68]
t=10228 A0 process(input_slot=0,station=0) -> started [T 0.95 P 3.71 B 22.68]
t=10229 A0 advance_ticks(ticks=30) -> success [T 0.76 P 3.41 B 22.59]
t=10259 A0 deposit(target=0,slot=1) -> success [T 3.76 P 3.40 B 22.59]
t=10260 A1 observe() -> ok [T 3.76 P 3.40 B 22.59]
t=10260 A1 process(input_slot=0,station=0) -> exhausted [T 3.75 P 3.39 B 22.59]
t=10261 A1 advance_ticks(ticks=40) -> exhausted [T 3.51 P 2.99 B 22.47]
t=10301 A1 process(input_slot=0,station=0) -> started [T 3.50 P 2.98 B 22.47]
t=10302 A1 advance_ticks(ticks=30) -> success [T 3.32 P 2.68 B 22.39]
t=10332 A1 deposit(target=0,slot=1) -> success [T 6.31 P 2.67 B 22.38]
t=10333 A0 move_to(target_zone=4) -> pending [T 6.31 P 2.66 B 22.38]
t=10334 A1 move_to(target_zone=2) -> pending [T 6.30 P 2.65 B 22.38]
t=10335 A1 wait_for(max_ticks=200) -> success [T 5.32 P 1.04 B 21.93]
t=10495 A1 gather(resource_node=9) -> started [T 5.31 P 1.03 B 21.92]
t=10496 A1 advance_ticks(ticks=15) -> success [T 5.22 P 0.88 B 21.88]
t=10511 A1 move_to(target_zone=0) -> pending [T 5.21 P 0.87 B 21.88]
t=10512 A0 wait_for(max_ticks=500) -> success [T 4.03 P 0.00 B 21.33]
t=10704 A0 gather(resource_node=11) -> started [T 4.02 P 0.00 B 21.33]
t=10705 A0 advance_ticks(ticks=15) -> success [T 3.93 P 0.00 B 21.29]
t=10720 A0 gather(resource_node=11) -> started [T 3.93 P 0.00 B 21.29]
t=10721 A0 advance_ticks(ticks=15) -> success [T 3.83 P 0.00 B 21.24]
t=10736 A0 move_to(target_zone=0) -> pending [T 3.83 P 0.00 B 21.24]
t=10737 A0 wait_for(max_ticks=500) -> pending [T 0.70 P 0.00 B 19.80]
t=11237 A0 wait_for(max_ticks=300) -> success [T 0.00 P 0.00 B 19.44]
t=11362 A1 observe() -> ok [T 0.00 P 0.00 B 19.44]
t=11362 A1 process(input_slot=0,station=0) -> started [T 0.00 P 0.00 B 19.44]
t=11363 A1 advance_ticks(ticks=60) -> finished [T 0.00 P 0.00 B 19.29]
