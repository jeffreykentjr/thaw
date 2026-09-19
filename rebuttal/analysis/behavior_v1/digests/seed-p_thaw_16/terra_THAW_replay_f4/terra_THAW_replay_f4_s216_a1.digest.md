## H. HEADER
t=0-11285 unit_id=seed-p_thaw_16/terra_THAW_replay_f4/s216_a1 model=openai.gpt-5.6-terra condition=terra_THAW_replay_f4 config=thaw_econ133_1x arm=replay 16.0Hz effort=low seed=216
t=0-11285 outcome=loss survival=11285/18000 realized_gap=56.51 cv=0.82 turns: decision=348 dispatch=195 dispatch_all=195 observe=149 clock=0 get_rules=0 no_tool=0 fail=4
t=0-11285 compactions=4 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/17/36/52 cost_usd=6.437 censored=False infra_excluded=False
t=0-11285 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-11285 thaw_rate=8.33e-06 (zones requiring thaw>=0.5: Z5,Z6)
t=0-11285 digest_version=1.1 est_tokens=12041 compressed=none warnings=0

## M. BUFFER MILESTONES
t=26 0% T=19.9/50 P=24.8/50 B=19.9/50 I=100.0
t=1786 10% T=23.0/50 P=22.3/50 B=15.9/50 I=100.0
t=3590 20% T=13.8/50 P=16.2/50 B=19.6/50 I=100.0
t=5372 30% T=16.5/50 P=6.9/50 B=21.3/50 I=100.0
t=7151 40% T=18.8/50 P=12.0/50 B=18.9/50 I=100.0
t=8980 50% T=8.4/50 P=6.9/50 B=22.1/50 I=100.0
t=10797 60% T=12.5/50 P=2.7/50 B=17.1/50 I=22.6
t=3861 thermal first < 25% of max (12.43/50)
t=2966 power first < 25% of max (12.47/50)
t=5248 power first < 10% of max (4.98/50)
t=9717-10469 power OFFLINE 752t | at onset: A0 R3 move, A1 R3>Z3@0.80 move:pending
t=11146-11285 power OFFLINE until death/horizon | at onset: A0 R0 move, A1 R3>Z0@0.61 move:pending
t=9717 integrity first < 100 (97.70)
t=11285 integrity floor 0.00
t=11285 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=68-2000 A0.C1 Z0>Z1 271t | gather x4 node7x4 ore 15u | >Z0 294t | process x4 | deposit x4 thermal [T 14.9->24.3] | idle 1177t in 13 spans (long: t=1541-2000) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=2001-3723 A0.C2 Z0>Z3 208t | gather x4 node10x4 cryo 15u | >Z0 192t | process x4 | deposit x4 power [P 10.5->18.3] | idle 1125t in 13 spans (long: t=2516-2788) | turns: 14 dispatch, 14 observe, 0 clock, 0 fail
t=3724-5435 A0.C3 Z0>Z1 283t | gather x4 node8x4 xeno 15u | >Z0 287t | process x4 | deposit x4 biofilter [B 16.8->23.3] | idle 980t in 14 spans | turns: 14 dispatch, 12 observe, 0 clock, 0 fail
t=5436-7008 A0.C4 Z0>Z1 284t | gather x4 node7x4 ore 15u | >Z0 297t | process x4 | deposit x4 thermal [T 10.9->19.8] | idle 841t in 14 spans | turns: 14 dispatch, 14 observe, 0 clock, 0 fail
t=7009-8660 A0.C5 Z0>Z1 281t | gather x4 node8x4 xeno 15u | >Z0 279t | process x4 | deposit x4 biofilter [B 16.4->23.0] | idle 876t in 12 spans | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=8661-9442 A0.C6 Z0>Z1 287t | gather x4 node7x4 ore 15u | >Z0 279t | idle 129t in 3 spans | turns: 6 dispatch, 2 observe, 0 clock, 0 fail
t=9443-10894 A0.C7 Z0>Z3 ?t | ABORTED no gather | >Z0 241t | process x4 | deposit x4 thermal [T 8.0->15.0] | idle 799t in 8 spans (long: t=10089-10426) | turns: 10 dispatch, 5 observe, 0 clock, 0 fail
t=10895-11285 A0.C8 Z0>Z1 290t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-11285 A0 SUMMARY cycles=8 slots/trip={0: 2, 4: 6} lane_mix={'thermal': 12, 'power': 4, 'biofilter': 8} mean_cycle=1401t idle=5927t (52.5% of survival; threshold 25t of loop 500t) turns={'observe': 63, 'move_to': 15, 'gather': 24, 'process': 24, 'deposit': 24}
t=86-1359 A1.C1 Z0>Z3 205t | gather x4 node10x4 cryo 15u | >Z0 190t | process x4 (1 stalls) | deposit x4 power [P 18.6->26.0] | idle 642t in 11 spans | turns: 14 dispatch, 13 observe, 0 clock, 1 fail
t=1360-2876 A1.C2 Z0>Z1>Z1 396t | RETARGET t=1695>Z1 | gather x4 node8x4 xeno 15u | >Z0 294t | process x4 | deposit x4 biofilter [B 14.8->21.4] | idle 694t in 11 spans | turns: 15 dispatch, 14 observe, 0 clock, 2 fail
t=2877-4489 A1.C3 Z0>Z1 280t | gather x4 node7x4 ore 15u | >Z0 277t | process x4 | deposit x4 thermal [T 12.3->21.3] | idle 881t in 14 spans | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=4490-5679 A1.C4 Z0>Z3 216t | gather x4 node10x4 cryo 15u | >Z0 197t | process x4 | deposit x4 power [P 4.5->13.4] | idle 581t in 12 spans | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=5680-7150 A1.C5 Z0>Z3 208t | gather x4 node10x4 cryo 20u | >Z0 192t | process x4 | deposit x4 power [P 5.8->12.4] | idle 897t in 14 spans | turns: 14 dispatch, 8 observe, 0 clock, 0 fail
t=7151-8507 A1.C6 Z0>Z3 195t | gather x4 node10x4 cryo 15u | >Z0 197t | process x4 | deposit x4 power [P 3.7->11.7] | idle 761t in 14 spans | turns: 14 dispatch, 12 observe, 0 clock, 1 fail
t=8508-9566 A1.C7 Z0>Z1 271t | gather x4 node7x4 ore 15u | >Z0 285t | process x2 | deposit x2 thermal [T 6.8->11.2] | idle 342t in 6 spans | turns: 10 dispatch, 8 observe, 0 clock, 0 fail
t=9567-10681 A1.C8 Z0>Z3 199t | gather x2 node10x2 cryo 15u | >Z0 213t | process x2 | deposit x2 power [P 0.0->4.5] | idle 607t in 8 spans | turns: 8 dispatch, 9 observe, 0 clock, 0 fail
t=10682-11285 A1.C9 Z0>Z3 213t | gather x2 node10x2 cryo 19u | >Z0 225t | process x1 | idle 160t in 4 spans | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=0-11285 A1 SUMMARY cycles=9 slots/trip={2: 2, 4: 7} lane_mix={'power': 20, 'biofilter': 4, 'thermal': 8} mean_cycle=1243t idle=5565t (49.3% of survival; threshold 25t of loop 500t) turns={'observe': 86, 'move_to': 19, 'gather': 34, 'process': 30, 'deposit': 29}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=28 p90=43 max=115 over 348 turns
t=0 E.2 STALE-basis dispatches: 65/199 dispatch turns (basis action already ended: 52; arrival bets while basis showed en route: 13; failed among stale: 1; basis age p50=61 max=307 ticks). Per-dispatch flags are in the step list.
t=702 E.3 A1 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at R3>Z0@0.85; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=673)
t=1619 E.4 A1 gather(resource_node=8) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R0>Z1@0.88; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1595)
t=1651 E.5 A1 gather(resource_node=8) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R0>Z1@0.97; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1620)
t=2677 E.6 compaction #1 tokens_before=120020 summary=ok
t=5233 E.7 compaction #2 tokens_before=120943 summary=ok
t=7584 E.8 compaction #3 tokens_before=121097 summary=ok
t=7958 E.9 zone Z0 thaw_level crossed 0.5 (0.50)
t=8182 E.10 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=8106); STALE basis t=8106 showed process in flight, ended ~t=8136
t=9617 E.11 INTERRUPT A0 move_to retargeted while moving (est arrival t=9633)
t=9717-10469 E.12 integrity 100.0->22.6 over 18 steps (declining)
t=9717 E.13 power OFFLINE (buffer 0.00) | agents: A0 R3 move, A1 R3>Z3@0.80 move:pending
t=9717 E.14 n_offline 0->1
t=10394 E.15 compaction #4 tokens_before=121216 summary=ok
t=10469 E.16 power back ONLINE (offline since t=9717)
t=10469 E.17 n_offline 1->0
t=10835 E.18 zone Z2 thaw_level crossed 0.5 (0.50)
t=11005 E.19 node 10 (cryo, Z3) depleted to 0.1
t=11146-11285 E.20 integrity 22.6->0.0 over 5 steps (declining)
t=11146 E.21 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.61 move:pending
t=11146 E.22 n_offline 0->1
t=11146 E.23 zone Z5 thaw_level crossed 0.5 (0.50)
t=11285 E.24 terminal_state -> terminal_loss
t=10715-11285 TERMINAL SEGMENT (last 15 decision turns):
t=10715 A0 deposit(target=0,slot=0) -> success +17t [T 12.96 P 3.49 B 17.30]
t=10755 A0 process(input_slot=3,station=0) -> started +39t [T 12.71 P 3.09 B 17.19]
t=10797 A1 observe() -> ok +41t [T 12.45 P 2.67 B 17.07]
t=10835 A0 observe() -> ok +38t [T 12.22 P 2.28 B 16.96]
t=10866 A0 deposit(target=0,slot=0) -> success +31t [T 15.02 P 1.96 B 16.87]
t=10894 A0 move_to(target_zone=1) -> pending +27t [T 14.84 P 1.67 B 16.79]
t=10916 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=119) [T 14.71 P 1.45 B 16.73]
t=10949 A1 observe() -> ok +32t [T 14.51 P 1.12 B 16.63]
t=10969 A1 gather(resource_node=10) -> started +20t [T 14.38 P 0.90 B 16.57]
t=11005 A1 observe() -> ok +35t [T 14.16 P 0.54 B 16.47]
t=11030 A1 move_to(target_zone=0) -> pending +25t [T 14.00 P 0.28 B 16.40]
t=11146 A1 observe() -> ok +115t [T 13.27 P 0.00 B 16.07]
t=11185 A1 observe() -> ok +39t [T 13.03 P 0.00 B 15.95]
t=11212 A1 observe() -> ok +27t [T 12.86 P 0.00 B 15.88]
t=11255 A1 process(input_slot=0,station=0) -> started +43t STALE(arrival_bet,age=43) [T 12.58 P 0.00 B 15.75]
t=10613-11285 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=10613 A1 deposit(target=0,slot=0) -> success +17t [T 10.59 P 4.53 B 17.59]
t=10681 A1 move_to(target_zone=3) -> pending +67t [T 10.17 P 3.84 B 17.40]
t=10715 A0 deposit(target=0,slot=0) -> success +17t [T 12.96 P 3.49 B 17.30]
t=10755 A0 process(input_slot=3,station=0) -> started +39t [T 12.71 P 3.09 B 17.19]
t=10866 A0 deposit(target=0,slot=0) -> success +31t [T 15.02 P 1.96 B 16.87]
t=10894 A0 move_to(target_zone=1) -> pending +27t [T 14.84 P 1.67 B 16.79]
t=10916 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=119) [T 14.71 P 1.45 B 16.73]
t=10969 A1 gather(resource_node=10) -> started +20t [T 14.38 P 0.90 B 16.57]
t=11030 A1 move_to(target_zone=0) -> pending +25t [T 14.00 P 0.28 B 16.40]
t=11255 A1 process(input_slot=0,station=0) -> started +43t STALE(arrival_bet,age=43) [T 12.58 P 0.00 B 15.75]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=34 observe=28 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:14 A1:17
t=1800-3600 dispatch=30 observe=24 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:18
t=3600-5400 dispatch=32 observe=22 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:17
t=5400-7200 dispatch=36 observe=27 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:20
t=7200-9000 dispatch=35 observe=23 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:15 A1:19
t=9000-10800 dispatch=26 observe=19 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=10800-12600 dispatch=6 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:4
t=2926-3092 longest consecutive observe run: 9 turns, 166 ticks
t=1619-1651 longest same-args repeated-failure run: A1 gather(resource_node=8) x2

## S. COMPACTION SUMMARIES
t=2677 S.1 compaction #1 tokens_before=120020 checkpoint_tick=2501 summary=ok (3054 chars verbatim below)
t=2677 S.1 | We are in endurance Thaw, latency replay/nonblocking. Objective survive 18,000 ticks; no subsystems have gone offline. Current tick ~2501, integrity 100. Buffers around Thermal 19.4, Power 16.35, Biofilter 18.21, all online. Drains are slow enough, but keep buffers supplied.
t=2677 S.1 | 
t=2677 S.1 | Map/resource facts:
t=2677 S.1 | - Z1 has GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7.
t=2677 S.1 | - Z3 has CryoCrystal node 10 always accessible, quality ~0.9.
t=2677 S.1 | - Z2 ore quality ~0.5; avoid unless needed.
t=2677 S.1 | - Z4 crystal ~0.8; farther.
t=2677 S.1 | - Z5 resources and Z6 ore gated thaw 0.50, still far below.
t=2677 S.1 | - Routes: Z0-Z1 is 134.2 (268 ticks one-way); Z0-Z3 is 94.9 (190 ticks).
t=2677 S.1 | - Processing station ID is 0, outpost target ID is 0. I initially tried station 1 and got failure.
t=2677 S.1 | - Output: 5×0.7 xenoflora yields 2 FilterCompound; 5×0.7 ore yields 3 HeatCell; 5×0.9 crystal yields 3 FuelRod.
t=2677 S.1 | 
t=2677 S.1 | Roles/current state:
t=2677 S.1 | - Agent 0 is in Z3, clean, energy ~85.6, currently on its THIRD CryoCrystal gather (node 10) with 15 ticks remaining. Inventory already has two raw CryoCrystal slots (5 units, quality .9 each), third gathering. Plan: gather fourth crystal, then move to Z0, process/deposit all for power. Do not interrupt gathering with another action until completion. Full 4 slots gives ~12 power.
t=2677 S.1 | - Agent 1 is in Z0, clean, energy 100, processing third Xenoflora raw slot (started tick 2474) with 4 raw xenoflora originally; it has processed/deposited two, and has raw slots 2 and 3 remaining. Plan: when third completes, deposit FilterCompound, process/deposit slot 3. This raises bio by four more. Then either remain/recharge or obtain another bio batch from Z1 when needed.
t=2677 S.1 | 
t=2677 S.1 | Recent history:
t=2677 S.1 | - Agent 0 first fetched/processed 4 ore, raising thermal from ~15 to ~24, then departed Z3 for crystals.
t=2677 S.1 | - Agent 1 first fetched/processed 4 crystals, bringing power to ~26, then fetched/processed bio batch. It deposited two FilterCompound already; bio climbed from ~15 to ~18.
t=2677 S.1 | - Power is now lowest runway (~2000 ticks), so Agent 0 crystal delivery is priority. Thermal ~3900 ticks, bio ~7800 ticks.
t=2677 S.1 | - Failed gather attempts while agent was nearly at destination interrupted/stalled movement because gather on-route fails; avoid guessing arrival. Use `observe` to advance time and inspect location; only gather when `IN ZONE` / can_gather lists node. Movement usually continues during observe.
t=2677 S.1 | - Gather/process are blocking but nonblocking dispatch: do not issue replacement commands before action completes; observe safely waits.
t=2677 S.1 | 
t=2677 S.1 | Immediate next commands:
t=2677 S.1 | 1. Observe agent 0 or agent 1 to let current actions advance; do not replace them prematurely.
t=2677 S.1 | 2. Once A1 third process done: deposit slot 0, process raw slot 3, then later deposit.
t=2677 S.1 | 3. Once A0 third gather done: issue gather node 10 for fourth; after done issue move_to Z0. Observe during travel. At Z0 process/deposit crystals sequentially.
t=2677 S.1 | 4. Continue parallel lanes: A0 power crystals, A1 bio xenoflora. Later thermal ore is needed after thermal falls closer to ~10; Z1 supports ore and xeno but agents may share sequentially.
t=5233 S.2 compaction #2 tokens_before=120943 checkpoint_tick=5098 summary=ok (2349 chars verbatim below)
t=5233 S.2 | We are at tick ~5098, integrity 100, no subsystem has ever gone offline. Current buffers: Thermal ~17.95, Power ~6.28 (critical but online), Biofilter ~20.02. Power is urgent, but Agent 1 is already returning with a full crystal load and should arrive at Z0 around tick 5240, then needs 4× process/deposit (each 30 ticks while power stays online). Estimated power loss until first deposit is only ~1.5–2, so safe.
t=5233 S.2 | 
t=5233 S.2 | Map/resource facts:
t=5233 S.2 | - Z1: GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7. These are depleted/recovering around 54 ore and 52 xeno, still usable.
t=5233 S.2 | - Z3: CryoCrystal node 10 always accessible, quality ~0.9. It was depleted by repeated full batches and is ~37 units, but enough for current full batch / recovering.
t=5233 S.2 | - Z2 ore quality ~0.5, avoid.
t=5233 S.2 | - Z4 crystal ~0.8, plentiful (~120), farther via Z3; use only if node10 becomes low.
t=5233 S.2 | - Z5/Z6 high quality resources gate at thaw .5 and are still far from unlock (current thaw about .12).
t=5233 S.2 | - Route Z0–Z1 268 ticks; Z0–Z3 190 ticks.
t=5233 S.2 | - station=0, outpost target=0.
t=5233 S.2 | - Full batch yields: 4 xeno slots gives 8 FilterCompound; 4 ore slots gives 12 HeatCell; 4 crystal slots gives 12 FuelRod.
t=5233 S.2 | 
t=5233 S.2 | Current agents:
t=5233 S.2 | - Agent 0 is at Z0, energy 100, clean. Inventory: slot0 FilterCompound×2, slot3 raw Xenoflora×5, slots1/2 empty. Its third xeno process completed tick 5035. Immediate command: deposit A0 slot0, then process raw slot3 and deposit output when done. This will keep bio high.
t=5233 S.2 | - Agent 1 is ON route R3 from Z3 to Z0, returning full 4 raw CryoCrystal slots (all 5, q .9), energy ~81.4, clean. Do not interrupt movement. Arrival about tick 5240. Then process/deposit crystals sequentially for power. Use observe to check it has arrived before processing; previous attempted action on route can fail/stall movement.
t=5233 S.2 | 
t=5233 S.2 | Recent logistics pattern:
t=5233 S.2 | - A0 has been the bio/Xenoflora carrier, currently finishing a full batch.
t=5233 S.2 | - A1 was thermal/Ore then switched to Power/Crystal because power became shortest runway. Continue A1 on power crystal batches after delivery, unless thermal becomes lower.
t=5233 S.2 | - Thermal has a 4-slot ore batch fully delivered recently; enough runway. Once A1 finishes power batch, reassess. Likely send A0 or A1 for thermal/bio based on buffers.
t=5233 S.2 | - Any long travel requires observe polling only; gather/process actions must never be replaced prematurely.
t=7584 S.3 compaction #3 tokens_before=121097 checkpoint_tick=7451 summary=ok (2335 chars verbatim below)
t=7584 S.3 | We are at tick ~7451, integrity remains 100 and no subsystem has ever gone offline. Current buffers: Thermal 17.15, Power 9.29, Biofilter 18.13; all online but status low/critical. Thaw is progressing but Z5/Z6 remain gated (<0.5), so continue using Z1 and Z3.
t=7584 S.3 | 
t=7584 S.3 | Roles/plan:
t=7584 S.3 | - Agent 0 is bio/Xenoflora carrier from Z1 node 8. It has just completed its second Xenoflora gather and is currently in Z1 with inventory likely slot0 Xenoflora×5 and slot1 Xenoflora×5 (verify via observe before next gather). Continue up to four xeno gathers, then move back Z0, process/deposit each. Four Z1 xeno slots at q~0.7 yield 8 FilterCompound total. Bio is currently ~18, enough runway for full round trip, but do not delay return excessively after four slots.
t=7584 S.3 | - Agent 1 is power/CryoCrystal carrier from Z3 node 10. At tick 7451 it is in Z3, inventory slot0 CryoCrystal×5 q~.9, other slots empty, and ready for its second gather. Immediately command `gather(agent1,node10)`, then repeat to fill four slots if resource permits, move to Z0, process/deposit sequentially. Four crystal slots produce 12 FuelRod. Current crystal node 10 is lowish (~20.7) but enough for four gathers only narrowly (regens); if it gets too low, use Z4 node11 (plentiful ~120, q~.8) via Z3–Z4, but longer route.
t=7584 S.3 | - After completing A0 bio batch and A1 power batch, reassess buffers. Thermal has just been substantially replenished from last ore batch and is less urgent. In general send A0 for bio and A1 for power unless thermal becomes shortest runway; Z1 ore q~.7 produces 3 HeatCell per raw slot (12/full batch). Avoid Z2 ore q~.5.
t=7584 S.3 | 
t=7584 S.3 | Map/logistics:
t=7584 S.3 | - Z0–Z1 route R0 is 268 ticks each way; Z0–Z3 R3 is 190 each way. Do not interrupt movements; use Observe only while traveling.
t=7584 S.3 | - Processing station=0, outpost target=0.
t=7584 S.3 | - Node7 Z1 GeothermalOre approx 41 and regenerating; node8 Z1 Xenoflora approx 50 after A0 harvesting, regenerating.
t=7584 S.3 | - Node10 Z3 Cryo approx 20.7 now, quality .9; node11 Z4 Cryo approx120 q.8.
t=7584 S.3 | - Z5 crystal/xeno and Z6 ore inaccessible until thaw .5.
t=7584 S.3 | - Outpost zone has started “thawing” but routes still traversable; agents remain clean, no fauna or leviathans observed.
t=7584 S.3 | 
t=7584 S.3 | Action cautions:
t=7584 S.3 | - Gather/process are nonblocking and must not be replaced. Observe to confirm they complete.
t=7584 S.3 | - Deposit instantly as soon as outputs are available, especially power.
t=10394 S.4 compaction #4 tokens_before=121216 checkpoint_tick=10244 summary=ok (2667 chars verbatim below)
t=10394 S.4 | At tick 10244, integrity has fallen to 45.0 because Power is offline; Thermal and Biofilter remain online. Power health 81.67, so recovery is still easy once FuelRods arrive. All agents clean; no fauna/leviathan incidents.
t=10394 S.4 | 
t=10394 S.4 | Current base:
t=10394 S.4 | - Thermal buffer 9.85 (critical, online)
t=10394 S.4 | - Power buffer 0, offline; health 81.67; integrity drains ~0.1/tick
t=10394 S.4 | - Biofilter buffer 18.63 (online)
t=10394 S.4 | - Integrity 45.0
t=10394 S.4 | 
t=10394 S.4 | Critical immediate plan:
t=10394 S.4 | 1. Agent 1 is at Z0, currently processing CryoCrystal slot0 while power is offline (therefore 60 ticks). At tick 10244 it has 34 ticks remaining, so complete around 10278. It will produce FuelRod×3 in slot0. Immediately `deposit(agent1,target=0,slot=0)` to restore Power, stopping integrity loss. Do NOT delay this.
t=10394 S.4 | 2. Then process/deposit Agent 1’s remaining CryoCrystal slot1 for another 3 FuelRods. It also has GeothermalOre in slots2/3 that can later be processed/deposited for thermal.
t=10394 S.4 | 3. Agent 0 is at Z0 idle after depositing a HeatCell batch. Inventory: slots1,2,3 each GeothermalOre×5 q~0.7; slot0 empty. Use it to process/deposit ore batches (while Power recovery is urgent, avoid interfering only if needed; processing is parallel per agent). Thermal is currently sufficient but continue replenishment.
t=10394 S.4 | 
t=10394 S.4 | Agent states:
t=10394 S.4 | - A0: Z0, energy ~99.6, clean, inventory [empty, ore5 q.7, ore5 q.7, ore5 q.7], idle. It had accidentally traveled Z0→Z3 with a completely full ore inventory, could not gather crystals, then returned. This caused the power outage.
t=10394 S.4 | - A1: Z0, energy 87.7, clean, inventory [Cryo5 q.9 processing, Cryo5 q.9, Ore5 q.7, Ore5 q.7]. Processing slot0 started t10193, 60 ticks offline; at t10244 remaining34.
t=10394 S.4 | 
t=10394 S.4 | Map/resources/logistics:
t=10394 S.4 | - Z1 node7 ore q~9.6 (heavily depleted; q .7, produces 3 HeatCells per raw slot); node8 xeno q~50.
t=10394 S.4 | - Z3 node10 Cryo q~5.8 after harvesting (q .9, produces 3 FuelRods/slot); Z4 node11 abundant Cryo ~120 q~.8, accessed via Z3–Z4 but extra travel.
t=10394 S.4 | - Z5/6 gated resources remain inaccessible at thaw <.5 locally (Z5 ~.43, Z6 ~.32).
t=10394 S.4 | - Z0–Z1 is 268 ticks each way; Z0–Z3 is190 each way.
t=10394 S.4 | - Both routes still traversable, zones increasingly thawed/biosphere active.
t=10394 S.4 | - With resource depletion, next power trip should likely be Z4 rather than Z3; ensure carrier has empty slots before leaving.
t=10394 S.4 | 
t=10394 S.4 | After immediate power repair:
t=10394 S.4 | - Rebuild buffers substantially: prioritize Power (shortest drain), then Thermal, Bio.
t=10394 S.4 | - A0 process its 3 ore slots/deposit thermal.
t=10394 S.4 | - A1 process crystal slot1/deposit, then its ores.
t=10394 S.4 | - Next expedition: use A1 (or whichever has empty slots) toward Z3/Z4 for a full crystal batch; avoid the prior full-inventory error. A0 likely should resume xeno from Z1 once Bio needs it.

## X. STEP LIST
t=26 A0 observe() -> ok +25t [T 19.87 P 24.79 B 19.94]
t=39 A1 observe() -> ok +13t [T 19.80 P 24.68 B 19.91]
t=67 A0 move_to(target_zone=1) -> pending +28t [T 19.66 P 24.44 B 19.84]
t=85 A1 move_to(target_zone=3) -> pending +17t [T 19.57 P 24.29 B 19.80]
t=112 A0 observe() -> ok +26t [T 19.44 P 24.08 B 19.74]
t=141 A1 observe() -> ok +29t [T 19.29 P 23.84 B 19.68]
t=168 A0 observe() -> ok +27t [T 19.16 P 23.62 B 19.61]
t=191 A1 observe() -> ok +23t [T 19.04 P 23.43 B 19.56]
t=210 A1 observe() -> ok +19t [T 18.95 P 23.28 B 19.52]
t=225 A0 observe() -> ok +15t [T 18.87 P 23.15 B 19.48]
t=245 A1 observe() -> ok +20t [T 18.77 P 22.99 B 19.44]
t=270 A1 observe() -> ok +25t [T 18.65 P 22.79 B 19.38]
t=290 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=20) [T 18.54 P 22.61 B 19.33]
t=314 A0 observe() -> ok +23t [T 18.43 P 22.42 B 19.28]
t=338 A1 gather(resource_node=10) -> started +24t STALE(ended,age=47) [T 18.30 P 22.22 B 19.22]
t=364 A0 gather(resource_node=7) -> started +25t STALE(arrival_bet,age=50) [T 18.17 P 22.01 B 19.16]
t=396 A1 gather(resource_node=10) -> started +31t STALE(ended,age=57) [T 18.01 P 21.74 B 19.09]
t=426 A0 gather(resource_node=7) -> started +29t STALE(ended,age=61) [T 17.86 P 21.50 B 19.02]
t=460 A1 gather(resource_node=10) -> started +33t STALE(ended,age=63) [T 17.69 P 21.22 B 18.94]
t=484 A0 gather(resource_node=7) -> started +23t STALE(ended,age=57) [T 17.57 P 21.02 B 18.88]
t=512 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=51) [T 17.43 P 20.79 B 18.82]
t=544 A0 gather(resource_node=7) -> started +31t STALE(ended,age=59) [T 17.27 P 20.53 B 18.75]
t=569 A1 observe() -> ok +24t [T 17.15 P 20.33 B 18.69]
t=589 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=44) [T 17.05 P 20.16 B 18.64]
t=612 A1 observe() -> ok +22t [T 16.94 P 19.98 B 18.59]
t=643 A1 observe() -> ok +31t [T 16.78 P 19.72 B 18.52]
t=673 A1 observe() -> ok +30t [T 16.63 P 19.48 B 18.45]
t=702 A1 process(input_slot=0,station=1) -> failed_precondition valid=false +29t [T 16.48 P 19.23 B 18.38]
t=725 A1 process(input_slot=0,station=0) -> started +22t [T 16.37 P 19.04 B 18.33]
t=776 A1 observe() -> ok +50t [T 16.12 P 18.63 B 18.21]
t=803 A1 deposit(target=0,slot=0) -> success +27t [T 15.97 P 21.40 B 18.15]
t=829 A1 process(input_slot=1,station=0) -> started +25t [T 15.84 P 21.18 B 18.09]
t=853 A0 observe() -> ok +23t [T 15.73 P 21.00 B 18.04]
t=883 A0 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=30) [T 15.57 P 20.74 B 17.96]
t=933 A1 observe() -> ok +49t [T 15.33 P 20.34 B 17.85]
t=964 A1 deposit(target=0,slot=0) -> success +31t [T 15.17 P 23.07 B 17.78]
t=1018 A0 observe() -> ok +53t [T 14.90 P 22.64 B 17.65]
t=1041 A0 deposit(target=0,slot=0) -> success +23t [T 17.78 P 22.44 B 17.60]
t=1072 A1 process(input_slot=2,station=0) -> started +30t [T 17.62 P 22.18 B 17.53]
t=1098 A0 process(input_slot=1,station=0) -> started +25t [T 17.49 P 21.97 B 17.47]
t=1121 A1 observe() -> ok +22t [T 17.38 P 21.79 B 17.42]
t=1145 A1 deposit(target=0,slot=0) -> success +24t [T 17.26 P 24.58 B 17.36]
t=1177 A1 process(input_slot=3,station=0) -> started +31t [T 17.10 P 24.32 B 17.28]
t=1205 A0 observe() -> ok +27t [T 16.96 P 24.10 B 17.22]
t=1246 A0 deposit(target=0,slot=0) -> success +41t [T 19.75 P 23.75 B 17.13]
t=1281 A0 process(input_slot=2,station=0) -> started +34t [T 19.57 P 23.46 B 17.04]
t=1311 A1 observe() -> ok +29t [T 19.43 P 23.22 B 16.98]
t=1336 A1 deposit(target=0,slot=0) -> success +25t [T 19.30 P 26.01 B 16.92]
t=1359 A1 move_to(target_zone=1) -> pending +22t [T 19.18 P 25.82 B 16.86]
t=1394 A0 observe() -> ok +34t [T 19.01 P 25.54 B 16.78]
t=1434 A0 deposit(target=0,slot=0) -> success +40t [T 21.80 P 25.20 B 16.69]
t=1461 A0 process(input_slot=3,station=0) -> started +26t [T 21.67 P 24.98 B 16.63]
t=1489 A1 observe() -> ok +27t [T 21.53 P 24.75 B 16.56]
t=1515 A0 observe() -> ok +26t [T 21.40 P 24.54 B 16.50]
t=1540 A0 deposit(target=0,slot=0) -> success +25t [T 24.27 P 24.32 B 16.44]
t=1570 A1 observe() -> ok +29t [T 24.12 P 24.08 B 16.38]
t=1595 A1 observe() -> ok +25t [T 24.00 P 23.88 B 16.32]
t=1619 A1 gather(resource_node=8) -> failed_precondition valid=false +24t [T 23.87 P 23.67 B 16.26]
t=1651 A1 gather(resource_node=8) -> failed_precondition valid=false +31t [T 23.71 P 23.41 B 16.19]
t=1694 A1 move_to(target_zone=1) -> pending +42t [T 23.49 P 23.05 B 16.09]
t=1756 A1 observe() -> ok +61t [T 23.19 P 22.54 B 15.95]
t=1785 A1 gather(resource_node=8) -> started +29t [T 23.03 P 22.30 B 15.88]
t=1813 A1 gather(resource_node=8) -> started +27t STALE(ended,age=27) [T 22.89 P 22.06 B 15.81]
t=1840 A1 gather(resource_node=8) -> started +26t STALE(ended,age=26) [T 22.76 P 21.84 B 15.75]
t=1878 A1 gather(resource_node=8) -> started +37t STALE(ended,age=37) [T 22.56 P 21.53 B 15.66]
t=1914 A1 move_to(target_zone=0) -> pending +35t STALE(ended,age=35) [T 22.38 P 21.23 B 15.58]
t=1950 A1 observe() -> ok +35t [T 22.21 P 20.94 B 15.49]
t=2000 A0 move_to(target_zone=3) -> pending +50t [T 21.95 P 20.51 B 15.38]
t=2035 A1 observe() -> ok +34t [T 21.78 P 20.23 B 15.30]
t=2081 A1 observe() -> ok +46t [T 21.54 P 19.85 B 15.19]
t=2114 A1 observe() -> ok +33t [T 21.38 P 19.58 B 15.11]
t=2143 A1 observe() -> ok +29t [T 21.23 P 19.34 B 15.05]
t=2176 A1 observe() -> ok +33t [T 21.06 P 19.06 B 14.97]
t=2208 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=32) [T 20.89 P 18.79 B 14.89]
t=2236 A0 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=235) [T 20.75 P 18.55 B 14.83]
t=2268 A1 observe() -> ok +31t [T 20.59 P 18.30 B 14.75]
t=2324 A1 deposit(target=0,slot=0) -> success +56t [T 20.31 P 17.82 B 16.62]
t=2354 A1 process(input_slot=1,station=0) -> started +29t [T 20.15 P 17.57 B 16.55]
t=2388 A0 gather(resource_node=10) -> started +33t STALE(ended,age=151) [T 19.98 P 17.29 B 16.47]
t=2415 A1 observe() -> ok +26t [T 19.85 P 17.07 B 16.41]
t=2445 A1 deposit(target=0,slot=0) -> success +30t [T 19.69 P 16.81 B 18.34]
t=2473 A1 process(input_slot=2,station=0) -> started +27t [T 19.55 P 16.58 B 18.27]
t=2500 A0 gather(resource_node=10) -> started +26t STALE(ended,age=111) [T 19.41 P 16.35 B 18.21]
t=2690 A1 observe() -> ok +13t [T 18.45 P 14.78 B 17.77]
t=2710 A1 deposit(target=0,slot=0) -> success +20t [T 18.34 P 14.60 B 19.72]
t=2741 A1 process(input_slot=3,station=0) -> started +30t [T 18.18 P 14.34 B 19.64]
t=2766 A0 observe() -> ok +24t [T 18.06 P 14.14 B 19.59]
t=2788 A0 gather(resource_node=10) -> started +22t [T 17.94 P 13.95 B 19.53]
t=2811 A1 observe() -> ok +22t [T 17.83 P 13.76 B 19.48]
t=2828 A1 deposit(target=0,slot=0) -> success +17t [T 17.74 P 13.61 B 21.44]
t=2876 A1 move_to(target_zone=1) -> pending +47t [T 17.49 P 13.21 B 21.33]
t=2899 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=110) [T 17.38 P 13.02 B 21.27]
t=2926 A0 observe() -> ok +26t [T 17.24 P 12.80 B 21.21]
t=2945 A0 observe() -> ok +19t [T 17.15 P 12.64 B 21.17]
t=2966 A0 observe() -> ok +21t [T 17.04 P 12.47 B 21.12]
t=2984 A0 observe() -> ok +18t [T 16.95 P 12.31 B 21.08]
t=3003 A0 observe() -> ok +19t [T 16.85 P 12.15 B 21.03]
t=3022 A0 observe() -> ok +19t [T 16.75 P 12.00 B 20.99]
t=3041 A0 observe() -> ok +19t [T 16.66 P 11.84 B 20.94]
t=3061 A0 observe() -> ok +20t [T 16.55 P 11.67 B 20.89]
t=3092 A0 observe() -> ok +31t [T 16.39 P 11.41 B 20.82]
t=3132 A0 process(input_slot=0,station=0) -> started +40t [T 16.18 P 11.06 B 20.72]
t=3157 A1 observe() -> ok +24t [T 16.06 P 10.86 B 20.67]
t=3176 A1 gather(resource_node=7) -> started +19t [T 15.96 P 10.69 B 20.62]
t=3198 A0 observe() -> ok +21t [T 15.85 P 10.52 B 20.57]
t=3245 A0 deposit(target=0,slot=0) -> success +47t [T 15.60 P 13.11 B 20.46]
t=3273 A1 gather(resource_node=7) -> started +27t STALE(ended,age=96) [T 15.46 P 12.88 B 20.39]
t=3311 A0 process(input_slot=1,station=0) -> started +37t [T 15.27 P 12.56 B 20.30]
t=3340 A1 gather(resource_node=7) -> started +28t STALE(ended,age=66) [T 15.12 P 12.31 B 20.23]
t=3367 A0 observe() -> ok +26t [T 14.98 P 12.09 B 20.17]
t=3454 A0 deposit(target=0,slot=0) -> success +87t [T 14.53 P 14.35 B 19.96]
t=3479 A1 gather(resource_node=7) -> started +24t STALE(ended,age=138) [T 14.40 P 14.14 B 19.90]
t=3500 A0 process(input_slot=2,station=0) -> started +20t [T 14.29 P 13.96 B 19.85]
t=3528 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=48) [T 14.15 P 13.72 B 19.79]
t=3559 A0 observe() -> ok +30t [T 13.99 P 13.47 B 19.72]
t=3589 A0 deposit(target=0,slot=0) -> success +30t [T 13.83 P 16.21 B 19.64]
t=3614 A0 process(input_slot=3,station=0) -> started +24t [T 13.71 P 16.00 B 19.58]
t=3671 A0 observe() -> ok +56t [T 13.42 P 15.52 B 19.45]
t=3697 A0 deposit(target=0,slot=0) -> success +26t [T 13.28 P 18.29 B 19.39]
t=3723 A0 move_to(target_zone=1) -> pending +25t [T 13.14 P 18.07 B 19.33]
t=3753 A1 observe() -> ok +29t [T 12.99 P 17.83 B 19.26]
t=3779 A1 observe() -> ok +26t [T 12.86 P 17.61 B 19.19]
t=3806 A1 observe() -> ok +27t [T 12.72 P 17.38 B 19.13]
t=3832 A1 process(input_slot=0,station=0) -> started +26t [T 12.58 P 17.15 B 19.07]
t=3861 A1 observe() -> ok +28t [T 12.43 P 16.91 B 19.00]
t=3888 A1 observe() -> ok +27t [T 12.29 P 16.68 B 18.93]
t=3910 A1 deposit(target=0,slot=0) -> success +22t [T 15.17 P 16.48 B 18.88]
t=3941 A1 process(input_slot=1,station=0) -> started +30t [T 15.01 P 16.22 B 18.81]
t=3975 A0 observe() -> ok +33t [T 14.84 P 15.94 B 18.73]
t=4007 A0 observe() -> ok +32t [T 14.68 P 15.67 B 18.65]
t=4032 A0 gather(resource_node=8) -> started +25t [T 14.54 P 15.45 B 18.59]
t=4080 A1 observe() -> ok +47t [T 14.30 P 15.05 B 18.48]
t=4106 A1 deposit(target=0,slot=0) -> success +26t [T 17.16 P 14.81 B 18.41]
t=4142 A0 gather(resource_node=8) -> started +35t STALE(ended,age=109) [T 16.97 P 14.51 B 18.33]
t=4173 A1 process(input_slot=2,station=0) -> started +30t [T 16.81 P 14.24 B 18.25]
t=4200 A0 gather(resource_node=8) -> started +26t STALE(ended,age=57) [T 16.67 P 14.01 B 18.19]
t=4229 A1 observe() -> ok +28t [T 16.52 P 13.77 B 18.12]
t=4262 A1 deposit(target=0,slot=0) -> success +33t [T 19.34 P 13.48 B 18.04]
t=4299 A0 gather(resource_node=8) -> started +36t STALE(ended,age=98) [T 19.15 P 13.17 B 17.95]
t=4339 A1 process(input_slot=3,station=0) -> started +39t [T 18.94 P 12.82 B 17.85]
t=4384 A0 move_to(target_zone=0) -> pending +44t STALE(ended,age=84) [T 18.71 P 12.44 B 17.74]
t=4425 A1 observe() -> ok +40t [T 18.50 P 12.09 B 17.65]
t=4462 A1 deposit(target=0,slot=0) -> success +37t [T 21.30 P 11.77 B 17.56]
t=4489 A1 move_to(target_zone=3) -> pending +26t [T 21.16 P 11.54 B 17.49]
t=4516 A0 observe() -> ok +26t [T 21.02 P 11.31 B 17.43]
t=4546 A0 observe() -> ok +30t [T 20.86 P 11.05 B 17.36]
t=4573 A0 observe() -> ok +27t [T 20.72 P 10.82 B 17.29]
t=4605 A0 observe() -> ok +32t [T 20.55 P 10.55 B 17.21]
t=4638 A0 observe() -> ok +33t [T 20.38 P 10.26 B 17.13]
t=4672 A0 observe() -> ok +34t [T 20.20 P 9.97 B 17.05]
t=4705 A0 process(input_slot=0,station=0) -> started +33t [T 20.02 P 9.68 B 16.97]
t=4745 A1 gather(resource_node=10) -> started +39t STALE(arrival_bet,age=255) [T 19.81 P 9.33 B 16.87]
t=4768 A0 observe() -> ok +22t [T 19.70 P 9.14 B 16.82]
t=4796 A0 deposit(target=0,slot=0) -> success +28t [T 19.54 P 8.89 B 18.75]
t=4824 A1 gather(resource_node=10) -> started +27t STALE(ended,age=78) [T 19.40 P 8.65 B 18.68]
t=4853 A0 process(input_slot=1,station=0) -> started +28t [T 19.24 P 8.40 B 18.61]
t=4887 A1 gather(resource_node=10) -> started +33t STALE(ended,age=62) [T 19.06 P 8.10 B 18.53]
t=4923 A0 observe() -> ok +35t [T 18.88 P 7.80 B 18.44]
t=4951 A0 deposit(target=0,slot=0) -> success +28t [T 18.73 P 7.55 B 20.37]
t=4978 A1 gather(resource_node=10) -> started +26t STALE(ended,age=90) [T 18.58 P 7.32 B 20.31]
t=5004 A0 process(input_slot=2,station=0) -> started +25t [T 18.45 P 7.09 B 20.24]
t=5050 A1 move_to(target_zone=0) -> pending +45t STALE(ended,age=71) [T 18.20 P 6.69 B 20.13]
t=5098 A0 observe() -> ok +47t [T 17.95 P 6.28 B 20.02]
t=5247 A0 deposit(target=0,slot=0) -> success +14t [T 17.16 P 4.98 B 21.65]
t=5268 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=217) [T 17.05 P 4.79 B 21.60]
t=5284 A0 process(input_slot=3,station=0) -> started +15t [T 16.96 P 4.65 B 21.56]
t=5305 A1 observe() -> ok +20t [T 16.85 P 4.48 B 21.51]
t=5325 A1 deposit(target=0,slot=0) -> success +20t [T 16.74 P 7.30 B 21.46]
t=5356 A1 process(input_slot=1,station=0) -> started +30t [T 16.58 P 7.03 B 21.39]
t=5372 A0 observe() -> ok +15t [T 16.50 P 6.90 B 21.35]
t=5402 A0 deposit(target=0,slot=0) -> success +30t [T 16.33 P 6.62 B 23.27]
t=5435 A0 move_to(target_zone=1) -> pending +32t [T 16.16 P 6.34 B 23.19]
t=5462 A1 observe() -> ok +26t [T 16.02 P 6.11 B 23.13]
t=5487 A1 deposit(target=0,slot=0) -> success +25t [T 15.88 P 8.88 B 23.06]
t=5506 A1 process(input_slot=2,station=0) -> started +18t [T 15.78 P 8.71 B 23.02]
t=5529 A1 observe() -> ok +22t [T 15.66 P 8.52 B 22.96]
t=5548 A1 observe() -> ok +19t [T 15.56 P 8.35 B 22.92]
t=5566 A1 deposit(target=0,slot=0) -> success +18t [T 15.46 P 11.19 B 22.87]
t=5600 A1 process(input_slot=3,station=0) -> started +33t [T 15.27 P 10.89 B 22.79]
t=5621 A1 observe() -> ok +20t [T 15.17 P 10.71 B 22.74]
t=5642 A1 observe() -> ok +21t [T 15.05 P 10.53 B 22.68]
t=5661 A1 deposit(target=0,slot=0) -> success +19t [T 14.95 P 13.35 B 22.64]
t=5679 A1 move_to(target_zone=3) -> pending +17t [T 14.85 P 13.19 B 22.59]
t=5701 A0 observe() -> ok +21t [T 14.74 P 13.01 B 22.54]
t=5720 A0 observe() -> ok +19t [T 14.64 P 12.84 B 22.49]
t=5792 A0 gather(resource_node=7) -> started +72t [T 14.24 P 12.20 B 22.31]
t=5818 A0 observe() -> ok +25t [T 14.11 P 11.98 B 22.25]
t=5841 A0 gather(resource_node=7) -> started +23t [T 13.98 P 11.77 B 22.19]
t=5865 A0 observe() -> ok +23t [T 13.86 P 11.56 B 22.13]
t=5887 A0 gather(resource_node=7) -> started +22t [T 13.73 P 11.36 B 22.08]
t=5911 A1 gather(resource_node=10) -> started +23t STALE(arrival_bet,age=231) [T 13.60 P 11.15 B 22.02]
t=5938 A0 observe() -> ok +26t [T 13.46 P 10.92 B 21.95]
t=5958 A0 gather(resource_node=7) -> started +20t [T 13.35 P 10.73 B 21.90]
t=5981 A1 observe() -> ok +22t [T 13.23 P 10.54 B 21.85]
t=6002 A1 gather(resource_node=10) -> started +21t [T 13.11 P 10.34 B 21.79]
t=6024 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=65) [T 12.99 P 10.15 B 21.74]
t=6046 A1 observe() -> ok +21t [T 12.88 P 9.96 B 21.68]
t=6069 A1 gather(resource_node=10) -> started +23t [T 12.75 P 9.75 B 21.62]
t=6096 A1 observe() -> ok +26t [T 12.61 P 9.52 B 21.56]
t=6130 A1 gather(resource_node=10) -> started +34t [T 12.42 P 9.21 B 21.47]
t=6156 A1 observe() -> ok +25t [T 12.28 P 8.98 B 21.41]
t=6186 A1 move_to(target_zone=0) -> pending +30t [T 12.12 P 8.71 B 21.33]
t=6222 A0 observe() -> ok +35t [T 11.93 P 8.40 B 21.25]
t=6246 A0 observe() -> ok +24t [T 11.79 P 8.18 B 21.19]
t=6269 A0 observe() -> ok +23t [T 11.67 P 7.98 B 21.13]
t=6292 A0 observe() -> ok +23t [T 11.54 P 7.77 B 21.07]
t=6321 A0 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=29) [T 11.38 P 7.51 B 21.00]
t=6349 A0 observe() -> ok +27t [T 11.23 P 7.26 B 20.93]
t=6379 A0 observe() -> ok +30t [T 11.07 P 7.00 B 20.85]
t=6411 A1 process(input_slot=0,station=0) -> started +32t STALE(arrival_bet,age=224) [T 10.89 P 6.70 B 20.77]
t=6441 A0 deposit(target=0,slot=0) -> success +29t [T 13.73 P 6.43 B 20.69]
t=6487 A0 process(input_slot=1,station=0) -> started +45t [T 13.48 P 6.02 B 20.58]
t=6517 A1 observe() -> ok +29t [T 13.32 P 5.76 B 20.51]
t=6543 A1 deposit(target=0,slot=0) -> success +26t [T 13.17 P 8.52 B 20.44]
t=6579 A1 process(input_slot=1,station=0) -> started +35t [T 12.97 P 8.20 B 20.35]
t=6615 A0 observe() -> ok +35t [T 12.78 P 7.88 B 20.26]
t=6650 A0 deposit(target=0,slot=0) -> success +35t [T 15.58 P 7.56 B 20.17]
t=6676 A0 process(input_slot=2,station=0) -> started +25t [T 15.44 P 7.32 B 20.10]
t=6699 A1 observe() -> ok +22t [T 15.32 P 7.13 B 20.05]
t=6721 A1 deposit(target=0,slot=0) -> success +22t [T 15.19 P 9.92 B 19.99]
t=6747 A1 process(input_slot=2,station=0) -> started +25t [T 15.05 P 9.68 B 19.92]
t=6773 A0 observe() -> ok +25t [T 14.91 P 9.46 B 19.86]
t=6796 A0 deposit(target=0,slot=0) -> success +23t [T 17.78 P 9.24 B 19.80]
t=6837 A0 process(input_slot=3,station=0) -> started +40t [T 17.56 P 8.87 B 19.70]
t=6886 A1 observe() -> ok +48t [T 17.29 P 8.44 B 19.57]
t=6914 A1 deposit(target=0,slot=0) -> success +28t [T 17.13 P 11.17 B 19.50]
t=6946 A0 observe() -> ok +31t [T 16.96 P 10.89 B 19.42]
t=6976 A0 deposit(target=0,slot=0) -> success +30t [T 19.79 P 10.61 B 19.34]
t=7008 A0 move_to(target_zone=1) -> pending +31t [T 19.61 P 10.32 B 19.26]
t=7042 A1 process(input_slot=3,station=0) -> started +33t [T 19.42 P 10.01 B 19.17]
t=7074 A1 observe() -> ok +31t [T 19.25 P 9.73 B 19.10]
t=7111 A1 deposit(target=0,slot=0) -> success +37t [T 19.04 P 12.39 B 19.00]
t=7150 A1 move_to(target_zone=3) -> pending +38t [T 18.82 P 12.03 B 18.90]
t=7204 A0 observe() -> ok +53t [T 18.53 P 11.55 B 18.76]
t=7233 A0 observe() -> ok +29t [T 18.37 P 11.28 B 18.69]
t=7261 A0 observe() -> ok +28t [T 18.21 P 11.03 B 18.62]
t=7290 A0 observe() -> ok +29t [T 18.05 P 10.76 B 18.54]
t=7316 A0 gather(resource_node=8) -> started +26t [T 17.90 P 10.51 B 18.47]
t=7346 A1 observe() -> ok +29t [T 17.74 P 10.25 B 18.40]
t=7373 A1 gather(resource_node=10) -> started +27t [T 17.58 P 9.99 B 18.33]
t=7402 A0 observe() -> ok +28t [T 17.42 P 9.74 B 18.26]
t=7425 A0 gather(resource_node=8) -> started +23t [T 17.29 P 9.51 B 18.19]
t=7451 A1 observe() -> ok +25t [T 17.15 P 9.29 B 18.13]
t=7618 A1 gather(resource_node=10) -> started +34t [T 16.21 P 7.74 B 17.70]
t=7643 A0 gather(resource_node=8) -> started +24t STALE(ended,age=217) [T 16.07 P 7.51 B 17.63]
t=7667 A1 gather(resource_node=10) -> started +23t STALE(ended,age=48) [T 15.93 P 7.29 B 17.57]
t=7686 A0 gather(resource_node=8) -> started +18t STALE(ended,age=42) [T 15.82 P 7.11 B 17.52]
t=7709 A1 gather(resource_node=10) -> started +22t STALE(ended,age=41) [T 15.69 P 6.90 B 17.46]
t=7742 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=55) [T 15.51 P 6.59 B 17.37]
t=7760 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=50) [T 15.41 P 6.43 B 17.33]
t=7793 A1 observe() -> ok +32t [T 15.23 P 6.13 B 17.24]
t=7822 A1 observe() -> ok +29t [T 15.06 P 5.86 B 17.17]
t=7843 A1 observe() -> ok +21t [T 14.94 P 5.67 B 17.11]
t=7862 A1 observe() -> ok +19t [T 14.83 P 5.49 B 17.06]
t=7882 A1 observe() -> ok +20t [T 14.72 P 5.30 B 17.01]
t=7899 A1 observe() -> ok +17t [T 14.63 P 5.15 B 16.97]
t=7914 A1 observe() -> ok +15t [T 14.54 P 5.01 B 16.93]
t=7934 A1 observe() -> ok +20t [T 14.43 P 4.82 B 16.88]
t=7958 A1 observe() -> ok +24t [T 14.29 P 4.60 B 16.81]
t=7993 A1 process(input_slot=0,station=0) -> started +35t [T 14.09 P 4.26 B 16.72]
t=8022 A1 observe() -> ok +28t [T 13.93 P 4.00 B 16.65]
t=8050 A0 process(input_slot=0,station=0) -> started +28t STALE(arrival_bet,age=307) [T 13.76 P 3.73 B 16.57]
t=8083 A1 deposit(target=0,slot=0) -> success +32t STALE(ended,age=61) [T 13.57 P 6.42 B 16.48]
t=8105 A1 process(input_slot=1,station=0) -> started +21t [T 13.45 P 6.22 B 16.43]
t=8136 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=85) [T 13.27 P 5.93 B 18.34]
t=8159 A0 process(input_slot=1,station=0) -> started +22t [T 13.14 P 5.71 B 18.28]
t=8182 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=76) [T 13.01 P 5.49 B 18.22]
t=8212 A1 deposit(target=0,slot=0) -> success +29t [T 12.84 P 8.21 B 18.15]
t=8282 A1 process(input_slot=2,station=0) -> started +69t [T 12.44 P 7.56 B 17.96]
t=8310 A0 deposit(target=0,slot=0) -> success +27t STALE(ended,age=150) [T 12.28 P 7.29 B 19.89]
t=8333 A0 process(input_slot=2,station=0) -> started +22t [T 12.14 P 7.08 B 19.83]
t=8359 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=76) [T 11.99 P 9.83 B 19.76]
t=8395 A1 process(input_slot=3,station=0) -> started +35t [T 11.79 P 9.49 B 19.66]
t=8436 A0 deposit(target=0,slot=0) -> success +40t STALE(ended,age=102) [T 11.55 P 9.10 B 21.55]
t=8474 A1 deposit(target=0,slot=0) -> success +37t STALE(ended,age=78) [T 11.33 P 11.75 B 21.45]
t=8507 A1 move_to(target_zone=1) -> pending +32t [T 11.14 P 11.43 B 21.37]
t=8547 A0 process(input_slot=3,station=0) -> started +39t [T 10.91 P 11.05 B 21.26]
t=8581 A0 observe() -> ok +33t [T 10.72 P 10.74 B 21.17]
t=8630 A0 deposit(target=0,slot=0) -> success +49t [T 10.43 P 10.27 B 23.04]
t=8660 A0 move_to(target_zone=1) -> pending +29t [T 10.26 P 9.98 B 22.96]
t=8697 A1 observe() -> ok +36t [T 10.05 P 9.64 B 22.86]
t=8721 A1 observe() -> ok +24t [T 9.91 P 9.41 B 22.80]
t=8752 A1 observe() -> ok +31t [T 9.73 P 9.12 B 22.72]
t=8779 A1 observe() -> ok +27t [T 9.57 P 8.86 B 22.64]
t=8802 A1 gather(resource_node=7) -> started +23t [T 9.43 P 8.63 B 22.58]
t=8830 A1 gather(resource_node=7) -> started +27t STALE(ended,age=27) [T 9.27 P 8.36 B 22.50]
t=8862 A1 gather(resource_node=7) -> started +31t STALE(ended,age=31) [T 9.08 P 8.06 B 22.42]
t=8888 A1 gather(resource_node=7) -> started +25t STALE(ended,age=25) [T 8.93 P 7.81 B 22.35]
t=8915 A1 move_to(target_zone=0) -> pending +26t STALE(ended,age=26) [T 8.77 P 7.55 B 22.28]
t=8948 A0 observe() -> ok +32t [T 8.59 P 7.24 B 22.19]
t=8979 A0 gather(resource_node=7) -> started +31t [T 8.40 P 6.94 B 22.10]
t=9011 A0 gather(resource_node=7) -> started +31t STALE(ended,age=31) [T 8.21 P 6.63 B 22.02]
t=9041 A0 gather(resource_node=7) -> started +29t STALE(ended,age=29) [T 8.04 P 6.34 B 21.94]
t=9088 A0 gather(resource_node=7) -> started +46t STALE(ended,age=46) [T 7.76 P 5.89 B 21.81]
t=9123 A0 move_to(target_zone=0) -> pending +34t STALE(ended,age=34) [T 7.56 P 5.55 B 21.72]
t=9152 A1 observe() -> ok +28t [T 7.39 P 5.28 B 21.64]
t=9178 A1 observe() -> ok +26t [T 7.24 P 5.03 B 21.57]
t=9201 A1 observe() -> ok +23t [T 7.10 P 4.81 B 21.51]
t=9224 A1 process(input_slot=0,station=0) -> started +23t [T 6.96 P 4.58 B 21.44]
t=9259 A1 observe() -> ok +34t [T 6.76 P 4.25 B 21.35]
t=9288 A1 deposit(target=0,slot=0) -> success +29t [T 9.58 P 3.96 B 21.27]
t=9370 A1 process(input_slot=1,station=0) -> started +81t [T 9.10 P 3.16 B 21.05]
t=9403 A0 observe() -> ok +32t [T 8.91 P 2.85 B 20.96]
t=9442 A0 move_to(target_zone=3) -> pending +39t [T 8.67 P 2.46 B 20.85]
t=9521 A1 deposit(target=0,slot=0) -> success +78t STALE(ended,age=150) [T 11.20 P 1.69 B 20.63]
t=9566 A1 move_to(target_zone=3) -> pending +44t [T 10.93 P 1.25 B 20.51]
t=9617 A0 move_to(target_zone=0) -> pending +50t [T 10.63 P 0.75 B 20.37]
t=9655 A1 observe() -> ok +37t [T 10.41 P 0.39 B 20.27]
t=9717 A1 observe() -> ok +62t [T 10.04 P 0.00 B 20.10]
t=9766 A1 observe() -> ok +49t [T 9.74 P 0.00 B 19.96]
t=9812 A1 gather(resource_node=10) -> started +46t [T 9.46 P 0.00 B 19.83]
t=9858 A1 gather(resource_node=10) -> started +45t STALE(ended,age=45) [T 9.19 P 0.00 B 19.71]
t=9907 A0 process(input_slot=0,station=0) -> started +48t [T 8.89 P 0.00 B 19.57]
t=9946 A1 move_to(target_zone=0) -> pending +38t STALE(ended,age=87) [T 8.65 P 0.00 B 19.46]
t=10019 A0 observe() -> ok +72t [T 8.22 P 0.00 B 19.26]
t=10054 A0 observe() -> ok +35t [T 8.01 P 0.00 B 19.16]
t=10088 A0 deposit(target=0,slot=0) -> success +34t [T 10.80 P 0.00 B 19.07]
t=10123 A1 observe() -> ok +34t [T 10.59 P 0.00 B 18.97]
t=10160 A1 observe() -> ok +37t [T 10.37 P 0.00 B 18.87]
t=10192 A1 process(input_slot=0,station=0) -> started +32t [T 10.16 P 0.00 B 18.78]
t=10220 A1 observe() -> ok +27t [T 10.00 P 0.00 B 18.70]
t=10244 A1 observe() -> ok +24t [T 9.85 P 0.00 B 18.63]
t=10426 A0 process(input_slot=1,station=0) -> started +32t [T 8.74 P 0.00 B 18.12]
t=10451 A1 observe() -> ok +24t [T 8.59 P 0.00 B 18.05]
t=10468 A1 deposit(target=0,slot=0) -> success +17t [T 8.48 P 2.99 B 18.00]
t=10510 A1 process(input_slot=1,station=0) -> started +41t [T 8.22 P 2.57 B 17.88]
t=10533 A0 observe() -> ok +22t [T 8.09 P 2.34 B 17.82]
t=10550 A0 deposit(target=0,slot=0) -> success +17t [T 10.97 P 2.16 B 17.77]
t=10576 A0 process(input_slot=2,station=0) -> started +25t [T 10.81 P 1.90 B 17.69]
t=10596 A1 observe() -> ok +19t [T 10.70 P 1.71 B 17.64]
t=10613 A1 deposit(target=0,slot=0) -> success +17t [T 10.59 P 4.53 B 17.59]
t=10681 A1 move_to(target_zone=3) -> pending +67t [T 10.17 P 3.84 B 17.40]
t=10698 A0 observe() -> ok +16t [T 10.07 P 3.68 B 17.35]
t=10715 A0 deposit(target=0,slot=0) -> success +17t [T 12.96 P 3.49 B 17.30]
t=10755 A0 process(input_slot=3,station=0) -> started +39t [T 12.71 P 3.09 B 17.19]
t=10797 A1 observe() -> ok +41t [T 12.45 P 2.67 B 17.07]
t=10835 A0 observe() -> ok +38t [T 12.22 P 2.28 B 16.96]
t=10866 A0 deposit(target=0,slot=0) -> success +31t [T 15.02 P 1.96 B 16.87]
t=10894 A0 move_to(target_zone=1) -> pending +27t [T 14.84 P 1.67 B 16.79]
t=10916 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=119) [T 14.71 P 1.45 B 16.73]
t=10949 A1 observe() -> ok +32t [T 14.51 P 1.12 B 16.63]
t=10969 A1 gather(resource_node=10) -> started +20t [T 14.38 P 0.90 B 16.57]
t=11005 A1 observe() -> ok +35t [T 14.16 P 0.54 B 16.47]
t=11030 A1 move_to(target_zone=0) -> pending +25t [T 14.00 P 0.28 B 16.40]
t=11146 A1 observe() -> ok +115t [T 13.27 P 0.00 B 16.07]
t=11185 A1 observe() -> ok +39t [T 13.03 P 0.00 B 15.95]
t=11212 A1 observe() -> ok +27t [T 12.86 P 0.00 B 15.88]
t=11255 A1 process(input_slot=0,station=0) -> started +43t STALE(arrival_bet,age=43) [T 12.58 P 0.00 B 15.75]
