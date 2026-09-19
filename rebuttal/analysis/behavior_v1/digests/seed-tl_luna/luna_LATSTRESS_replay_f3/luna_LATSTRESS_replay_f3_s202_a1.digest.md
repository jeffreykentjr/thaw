## H. HEADER
t=0-1910 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s202_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=202
t=0-1910 outcome=loss survival=1910/3500 realized_gap=16.08 cv=0.55 turns: decision=131 dispatch=94 dispatch_all=96 observe=25 clock=0 get_rules=0 no_tool=0 fail=12
t=0-1910 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=22/22/22/22 cost_usd=0.216 censored=False infra_excluded=False
t=0-1910 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1910 digest_version=1.1 est_tokens=6271 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=342 10% T=17.8/30 P=17.5/30 B=16.2/30 I=100.0
t=691 20% T=15.4/30 P=12.8/30 B=16.4/30 I=100.0
t=1044 30% T=6.9/30 P=4.9/30 B=14.5/30 I=100.0
t=1396 40% T=10.5/30 P=0.0/30(OFF) B=10.6/30 I=65.8
t=1714 50% T=2.9/30 P=0.0/30(OFF) B=7.1/30 I=63.7
t=1022 thermal first < 25% of max (7.47/30)
t=1714 thermal first < 10% of max (2.86/30)
t=987 power first < 25% of max (7.15/30)
t=1102 power first < 10% of max (2.63/30)
t=1684 biofilter first < 25% of max (7.41/30)
t=1910 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 move
t=1178-1406 power OFFLINE 228t | at onset: A0 Z0 process, A1 R3>Z3@0.09 move:pending
t=1714-1910 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 move
t=1178 integrity first < 100 (98.50)
t=1910 integrity floor 0.00
t=1910 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=26-370 A0.C1 Z0>Z1 14t | gather x4 node7x4 ore 20u | >Z0 19t | process x4 | deposit x3 thermal [T 13.8->20.6] | idle 270t in 14 spans (long: t=52-85,t=89-117,t=156-189) | turns: 13 dispatch, 3 observe, 0 clock, 1 fail
t=371-804 A0.C2 Z0>Z1 25t | gather x3 node8x3 xeno 15u | >Z0 17t | process x3 (1 stalls) | deposit x3 biofilter [B 13.3->17.9] deposit x1 thermal [T 14.1->16.8] | idle 366t in 14 spans (long: t=413-445,t=471-497,t=529-564,t=570-606,t=635-669,t=680-713,t=737-804) | turns: 12 dispatch, 3 observe, 0 clock, 2 fail
t=805-1518 A0.C3 Z0>Z1 36t | gather x4 node7x4 ore 20u | >Z0 22t | process x5 | deposit x4 thermal [T 6.1->12.2] | idle 620t in 17 spans (long: t=820-863,t=919-963,t=1049-1089,t=1107-1166,t=1242-1306,t=1327-1518) | turns: 15 dispatch, 3 observe, 0 clock, 2 fail
t=1519-1910 A0.C4 Z0>Z1 23t | gather x4 node8x4 xeno 20u | >Z0 23t | process x1 | idle 146t in 7 spans (long: t=1627-1713) | turns: 7 dispatch, 2 observe, 0 clock, 1 fail
t=0-1910 A0 SUMMARY cycles=4 slots/trip={3: 1, 4: 3} lane_mix={'thermal': 8, 'biofilter': 7} mean_cycle=470t idle=1402t (73.4% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 8, 'gather': 19, 'process': 14, 'deposit': 12}
t=33-382 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 20u | >Z0 18t | process x4 | deposit x3 power [P 14.4->19.8] | idle 282t in 14 spans (long: t=62-99,t=166-200) | turns: 13 dispatch, 1 observe, 0 clock, 1 fail
t=383-875 A1.C2 Z0>Z3 13t | gather x3 node10x3 cryo 10u | >Z0 19t | process x3 | deposit x4 power [P 8.6->12.9] | idle 435t in 12 spans (long: t=394-430,t=485-530,t=542-589,t=595-657,t=658-690,t=707-775,t=797-840,t=841-875) | turns: 12 dispatch, 5 observe, 0 clock, 0 fail
t=876-1177 A1.C3 Z0>Z3 13t | ABORTED no gather | >Z0 10t | process x0 (1 stalls) | idle 277t in 3 spans (long: t=887-1055,t=1079-1177) | turns: 2 dispatch, 1 observe, 0 clock, 1 fail
t=1178-1530 A1.C4 Z0>Z3 10t | gather x4 node10x4 cryo 20u | >Z0 10t | process x4 | deposit x4 power [P 0.0->8.0] | idle 276t in 16 spans (long: t=1189-1242,t=1308-1343,t=1371-1405) | turns: 14 dispatch, 5 observe, 0 clock, 3 fail
t=1531-1910 A1.C5 Z0>Z3 11t | gather x4 node10x4 cryo 20u | >Z0 14t | idle 124t in 6 spans (long: t=1542-1623) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=0-1910 A1 SUMMARY cycles=5 slots/trip={0: 1, 3: 1, 4: 3} lane_mix={'power': 15} mean_cycle=375t idle=1394t (73.0% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 10, 'gather': 18, 'process': 14, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=16 max=47 over 131 turns
t=0 E.2 STALE-basis dispatches: 50/106 dispatch turns (basis action already ended: 43; arrival bets while basis showed en route: 7; failed among stale: 10; basis age p50=20 max=179 ticks). Per-dispatch flags are in the step list.
t=155 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=137); STALE basis t=137 showed gather in flight, ended ~t=140
t=165 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=146); STALE basis t=146 showed gather in flight, ended ~t=149
t=497 E.5 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,heat3,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=468); STALE basis t=468 showed gather in flight, ended ~t=471
t=669 E.6 A0 process(input_slot=2,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,filt2,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=635)
t=986 E.7 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=964); STALE basis t=964 showed gather in flight, ended ~t=967
t=1055 E.8 A1 process(input_slot=0,station=0) -> failed_precondition [out of range: 94.9 > 10.0] valid=false | at Z3; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=876); STALE basis t=876 showed move in flight, ended ~t=887
t=1143 E.9 compaction #1 tokens_before=120482 summary=ok
t=1178-1406 E.10 integrity 100.0->64.4 over 19 steps (declining)
t=1178 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z3@0.09 move:pending
t=1178 E.12 n_offline 0->1
t=1287 E.13 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1272); STALE basis t=1272 showed gather in flight, ended ~t=1275
t=1306 E.14 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1232); STALE basis t=1232 showed process in flight, ended ~t=1242
t=1355 E.15 A1 process(input_slot=1,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1344); STALE basis t=1344 showed process in flight, ended ~t=1354
t=1370 E.16 A1 process(input_slot=0,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1356)
t=1406 E.17 power back ONLINE (offline since t=1178)
t=1406 E.18 n_offline 1->0
t=1599 E.19 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=1586); STALE basis t=1586 showed gather in flight, ended ~t=1589
t=1671 E.20 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=1662); STALE basis t=1662 showed gather in flight, ended ~t=1665
t=1714-1910 E.21 integrity 64.4->0.0 over 2 steps (declining)
t=1714 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1714 E.23 n_offline 0->1
t=1910 E.24 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1915 E.25 terminal_state -> terminal_loss
t=1542-1910 TERMINAL SEGMENT (last 15 decision turns):
t=1542 A0 observe() -> ok +11t [T 6.99 P 6.61 B 8.98]
t=1552 A0 gather(resource_node=8) -> started +10t [T 6.73 P 6.17 B 8.86]
t=1562 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 6.49 P 5.78 B 8.74]
t=1575 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 6.18 P 5.27 B 8.60]
t=1585 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 5.94 P 4.88 B 8.49]
t=1599 A0 gather(resource_node=8) -> failed_precondition valid=false +13t STALE(ended,age=13) [T 5.60 P 4.32 B 8.34]
t=1611 A0 move_to(target_zone=0) -> pending +11t [T 5.31 P 3.85 B 8.20]
t=1623 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=92) [T 5.02 P 3.38 B 8.07]
t=1634 A1 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 4.76 P 2.95 B 7.95]
t=1648 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 4.42 P 2.40 B 7.80]
t=1661 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 4.11 P 1.88 B 7.65]
t=1671 A1 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 3.87 P 1.49 B 7.54]
t=1683 A1 move_to(target_zone=0) -> pending +11t [T 3.58 P 1.02 B 7.41]
t=1698 A0 observe() -> ok +14t [T 3.25 P 0.47 B 7.25]
t=1713 A0 process(input_slot=0,station=0) -> started +15t [T 2.86 P 0.00 B 7.08]
t=1585-1910 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1585 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 5.94 P 4.88 B 8.49]
t=1599 A0 gather(resource_node=8) -> failed_precondition valid=false +13t STALE(ended,age=13) [T 5.60 P 4.32 B 8.34]
t=1611 A0 move_to(target_zone=0) -> pending +11t [T 5.31 P 3.85 B 8.20]
t=1623 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=92) [T 5.02 P 3.38 B 8.07]
t=1634 A1 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 4.76 P 2.95 B 7.95]
t=1648 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 4.42 P 2.40 B 7.80]
t=1661 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 4.11 P 1.88 B 7.65]
t=1671 A1 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 3.87 P 1.49 B 7.54]
t=1683 A1 move_to(target_zone=0) -> pending +11t [T 3.58 P 1.02 B 7.41]
t=1713 A0 process(input_slot=0,station=0) -> started +15t [T 2.86 P 0.00 B 7.08]

## C. CONTROLLER TURN USE
t=0-350 dispatch=26 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:12 A1:12
t=350-700 dispatch=22 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:9
t=700-1050 dispatch=15 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:5
t=1050-1400 dispatch=21 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=5 | dispatch balance A0:8 A1:8
t=1400-1750 dispatch=22 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:7 A1:13
t=1750-2100 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=13-18 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1143 S.1 compaction #1 tokens_before=120482 checkpoint_tick=1102 summary=ok (2594 chars verbatim below)
t=1143 S.1 | Plan: Maintain all three subsystem buffers by running parallel resource loops, prioritizing power because it has the shortest runway, while ensuring thermal and biofilter never empty. Agents gather remotely, return to Zone 0, process raw resources, then deposit goods.
t=1143 S.1 | 
t=1143 S.1 | Roles:
t=1143 S.1 | - Agent 0: Primarily thermal/power support. Repeatedly gathered GeothermalOre in Z1 (node 7), processed it into HeatCells, and deposited them. Recently returned to Z0 with four GeothermalOre stacks (5 each); currently processing slot 1 at station 0, action started at tick 1102, with slots 2–3 still raw.
t=1143 S.1 | - Agent 1: Primarily power support using CryoCrystal in Z3 (node 10), processed it into FuelRods, and deposited them. It is currently in Z0, empty inventory, idle after returning; last movement from Z3 completed successfully.
t=1143 S.1 | 
t=1143 S.1 | Map/resource knowledge:
t=1143 S.1 | - Outpost is Z0.
t=1143 S.1 | - Z1 is accessible immediately: node 7 GeothermalOre and node 8 XenofloraSample, both quality ~0.7, quantity roughly 55–80 and regenerating. Z1 is also suitable for biofilter runs via node 8.
t=1143 S.1 | - Z3 node 10 CryoCrystal is accessible immediately, quality ~0.9, quantity roughly 60–80 and regenerating. Z4 has more CryoCrystal but is farther.
t=1143 S.1 | - Z2 has lower-quality GeothermalOre (~0.5). Z5/Z6 resources are thaw-gated at thaw ≥0.5 and currently inaccessible.
t=1143 S.1 | - Routes: Z0–Z1 length 134.2; Z0–Z3 length 94.9; both traversable frozen.
t=1143 S.1 | - Gathering takes 3 ticks and yields up to 5 units per inventory slot. Four-slot inventories work well for trips.
t=1143 S.1 | 
t=1143 S.1 | Problems:
t=1143 S.1 | - Never issue gather when inventory is full; this caused failed-precondition actions several times.
t=1143 S.1 | - Processing/depositing requires being in Z0 and within station/outpost range; attempted to process while Agent 1 was still in Z3 and got out-of-range failure.
t=1143 S.1 | - Inference latency advances many ticks, so avoid redundant observes.
t=1143 S.1 | - Power buffer is now critical (~2.63), thermal low (~8.55), biofilter okay (~13.83), all still online. Processing takes 5 ticks while power remains online, but will double if power empties.
t=1143 S.1 | 
t=1143 S.1 | Next:
t=1143 S.1 | 1. Let Agent 0’s current process finish, then process slots 2 and 3 rapidly and deposit each HeatCell. This should refill thermal and preserve power.
t=1143 S.1 | 2. Once Agent 1 is available, send it to Z3, gather four CryoCrystal slots, return, process and deposit FuelRods. Do not delay: power is near empty.
t=1143 S.1 | 3. After power is stabilized, send Agent 0 to Z1 for XenofloraSample node 8, process FilterCompound, and deposit to maintain biofilter.
t=1143 S.1 | 4. Keep alternating trips, with four gathers per trip when runway permits; monitor buffers but avoid unnecessary observations.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=18 A1 observe() -> ok +5t [T 19.57 P 24.29 B 19.80]
t=25 A0 move_to(target_zone=1) -> pending +7t [T 19.38 P 23.98 B 19.71]
t=32 A1 move_to(target_zone=3) -> pending +6t [T 19.21 P 23.70 B 19.64]
t=40 A0 observe() -> ok +7t [T 19.04 P 23.43 B 19.56]
t=48 A0 gather(resource_node=7) -> started +8t [T 18.82 P 23.07 B 19.46]
t=58 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=25) [T 18.58 P 22.68 B 19.35]
t=69 A0 observe() -> ok +10t [T 18.34 P 22.28 B 19.24]
t=78 A1 observe() -> ok +9t [T 18.13 P 21.93 B 19.14]
t=85 A0 gather(resource_node=7) -> started +7t [T 17.94 P 21.62 B 19.05]
t=99 A1 gather(resource_node=10) -> started +13t [T 17.60 P 21.06 B 18.90]
t=117 A0 gather(resource_node=7) -> started +17t STALE(ended,age=31) [T 17.17 P 20.36 B 18.70]
t=127 A1 gather(resource_node=10) -> started +9t STALE(ended,age=27) [T 16.93 P 19.96 B 18.59]
t=136 A0 gather(resource_node=7) -> started +8t STALE(ended,age=18) [T 16.71 P 19.61 B 18.49]
t=145 A1 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 16.50 P 19.25 B 18.39]
t=155 A0 gather(resource_node=7) -> failed_precondition valid=false +9t STALE(ended,age=18) [T 16.26 P 18.86 B 18.28]
t=165 A1 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=19) [T 16.02 P 18.47 B 18.17]
t=189 A0 move_to(target_zone=0) -> pending +23t [T 15.44 P 17.52 B 17.90]
t=200 A1 move_to(target_zone=0) -> pending +10t [T 15.18 P 17.09 B 17.78]
t=209 A0 observe() -> ok +8t [T 14.98 P 16.77 B 17.69]
t=218 A0 process(input_slot=0,station=0) -> started +9t [T 14.74 P 16.38 B 17.58]
t=234 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=33) [T 14.36 P 15.75 B 17.41]
t=246 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=27) [T 14.07 P 15.28 B 17.27]
t=259 A1 process(input_slot=1,station=0) -> started +12t STALE(ended,age=24) [T 13.76 P 14.77 B 17.13]
t=269 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 16.52 P 14.37 B 17.02]
t=279 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 16.28 P 16.98 B 16.91]
t=290 A0 process(input_slot=2,station=0) -> started +10t [T 16.02 P 16.55 B 16.79]
t=299 A1 process(input_slot=2,station=0) -> started +8t [T 15.80 P 16.19 B 16.69]
t=310 A0 deposit(target=0,slot=1) -> success +10t STALE(ended,age=19) [T 18.54 P 15.76 B 16.57]
t=318 A1 deposit(target=0,slot=1) -> success +7t STALE(ended,age=18) [T 18.34 P 18.44 B 16.48]
t=331 A0 process(input_slot=3,station=0) -> started +12t [T 18.03 P 17.93 B 16.33]
t=341 A1 process(input_slot=3,station=0) -> started +9t [T 17.79 P 17.54 B 16.22]
t=351 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 20.55 P 17.15 B 16.11]
t=360 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 20.34 P 19.79 B 16.01]
t=370 A0 move_to(target_zone=1) -> pending +9t [T 20.10 P 19.40 B 15.90]
t=382 A1 move_to(target_zone=3) -> pending +11t [T 19.81 P 18.93 B 15.77]
t=396 A0 observe() -> ok +13t [T 19.50 P 18.41 B 15.63]
t=409 A0 gather(resource_node=8) -> started +13t [T 19.16 P 17.86 B 15.47]
t=418 A1 observe() -> ok +8t [T 18.97 P 17.55 B 15.39]
t=430 A1 gather(resource_node=10) -> started +12t [T 18.66 P 17.04 B 15.24]
t=445 A0 gather(resource_node=8) -> started +14t STALE(ended,age=35) [T 18.30 P 16.45 B 15.08]
t=456 A1 gather(resource_node=10) -> started +10t STALE(ended,age=25) [T 18.03 P 16.01 B 14.95]
t=467 A0 gather(resource_node=8) -> started +10t STALE(ended,age=21) [T 17.77 P 15.58 B 14.83]
t=481 A1 gather(resource_node=10) -> started +13t STALE(ended,age=24) [T 17.43 P 15.03 B 14.68]
t=497 A0 gather(resource_node=8) -> failed_precondition valid=false +15t STALE(ended,age=29) [T 17.05 P 14.40 B 14.50]
t=513 A0 move_to(target_zone=0) -> pending +15t [T 16.66 P 13.77 B 14.33]
t=530 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=48) [T 16.26 P 13.10 B 14.14]
t=550 A0 observe() -> ok +19t [T 15.80 P 12.35 B 13.93]
t=564 A0 process(input_slot=0,station=0) -> started +14t [T 15.44 P 11.76 B 13.76]
t=575 A1 observe() -> ok +10t [T 15.20 P 11.37 B 13.65]
t=589 A1 process(input_slot=0,station=0) -> started +14t [T 14.84 P 10.78 B 13.49]
t=606 A0 process(input_slot=2,station=0) -> started +16t STALE(ended,age=41) [T 14.43 P 10.11 B 13.30]
t=620 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 14.10 P 9.56 B 15.14]
t=634 A0 deposit(target=0,slot=1) -> success +13t [T 16.76 P 9.01 B 14.99]
t=646 A1 observe() -> ok +11t [T 16.50 P 8.57 B 14.87]
t=657 A1 deposit(target=0,slot=0) -> success +11t [T 16.21 P 11.10 B 14.74]
t=669 A0 process(input_slot=2,station=0) -> failed_precondition valid=false +11t [T 15.92 P 10.63 B 14.60]
t=679 A0 deposit(target=0,slot=2) -> success +9t [T 15.68 P 10.24 B 16.49]
t=690 A1 deposit(target=0,slot=1) -> success +10t [T 15.42 P 12.80 B 16.37]
t=701 A1 process(input_slot=2,station=0) -> started +10t [T 15.15 P 12.37 B 16.25]
t=713 A0 process(input_slot=3,station=0) -> started +11t [T 14.86 P 11.90 B 16.12]
t=726 A0 observe() -> ok +12t [T 14.58 P 11.42 B 15.99]
t=736 A0 deposit(target=0,slot=0) -> success +10t [T 14.31 P 10.99 B 17.86]
t=749 A1 observe() -> ok +12t [T 14.02 P 10.52 B 17.73]
t=775 A1 deposit(target=0,slot=0) -> success +26t [T 13.38 P 12.46 B 17.43]
t=791 A1 process(input_slot=3,station=0) -> started +15t [T 12.99 P 11.83 B 17.26]
t=804 A0 move_to(target_zone=1) -> pending +12t [T 12.68 P 11.32 B 17.11]
t=817 A1 observe() -> ok +12t [T 12.39 P 10.84 B 16.98]
t=840 A1 deposit(target=0,slot=0) -> success +23t [T 11.82 P 12.90 B 16.72]
t=863 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=58) [T 11.26 P 11.99 B 16.46]
t=875 A1 move_to(target_zone=3) -> pending +11t [T 10.98 P 11.52 B 16.33]
t=888 A0 gather(resource_node=7) -> started +12t STALE(ended,age=24) [T 10.66 P 11.01 B 16.19]
t=915 A0 gather(resource_node=7) -> started +26t STALE(ended,age=26) [T 10.02 P 9.95 B 15.89]
t=963 A0 gather(resource_node=7) -> started +47t STALE(ended,age=47) [T 8.86 P 8.06 B 15.36]
t=986 A0 gather(resource_node=7) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 8.31 P 7.15 B 15.10]
t=1009 A0 move_to(target_zone=0) -> pending +22t [T 7.76 P 6.25 B 14.85]
t=1022 A0 observe() -> ok +12t [T 7.47 P 5.77 B 14.72]
t=1032 A0 observe() -> ok +10t [T 7.23 P 5.38 B 14.61]
t=1043 A0 process(input_slot=0,station=0) -> started +11t [T 6.94 P 4.91 B 14.47]
t=1055 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +11t STALE(arrival_bet,age=179) [T 6.66 P 4.44 B 14.34]
t=1067 A1 move_to(target_zone=0) -> pending +11t [T 6.37 P 3.96 B 14.21]
t=1078 A0 observe() -> ok +10t [T 6.13 P 3.57 B 14.10]
t=1089 A0 deposit(target=0,slot=0) -> success +11t [T 8.84 P 3.10 B 13.97]
t=1101 A0 process(input_slot=1,station=0) -> started +11t [T 8.55 P 2.63 B 13.83]
t=1153 A1 observe() -> ok +10t [T 7.33 P 0.62 B 13.27]
t=1166 A0 process(input_slot=2,station=0) -> started +13t STALE(ended,age=64) [T 6.99 P 0.07 B 13.12]
t=1177 A1 move_to(target_zone=3) -> pending +10t [T 6.73 P 0.00 B 13.00]
t=1187 A0 process(input_slot=3,station=0) -> started +9t STALE(ended,age=20) [T 6.49 P 0.00 B 12.88]
t=1203 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=15) [T 9.10 P 0.00 B 12.71]
t=1212 A0 deposit(target=0,slot=1) -> success +8t [T 11.89 P 0.00 B 12.61]
t=1231 A0 process(input_slot=3,station=0) -> started +18t [T 11.43 P 0.00 B 12.40]
t=1242 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=64) [T 11.17 P 0.00 B 12.28]
t=1252 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 10.93 P 0.00 B 12.17]
t=1263 A1 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 10.66 P 0.00 B 12.05]
t=1271 A1 gather(resource_node=10) -> started +7t STALE(ended,age=7) [T 10.47 P 0.00 B 11.96]
t=1287 A1 gather(resource_node=10) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 10.09 P 0.00 B 11.78]
t=1296 A1 move_to(target_zone=0) -> pending +8t [T 9.87 P 0.00 B 11.68]
t=1306 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +9t STALE(ended,age=74) [T 9.63 P 0.00 B 11.57]
t=1326 A0 deposit(target=0,slot=0) -> success +19t [T 12.15 P 0.00 B 11.35]
t=1343 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=46) [T 11.74 P 0.00 B 11.16]
t=1355 A1 process(input_slot=1,station=0) -> interrupted +11t STALE(ended,age=11) [T 11.46 P 0.00 B 11.03]
t=1370 A1 process(input_slot=0,station=0) -> interrupted +14t [T 11.10 P 0.00 B 10.86]
t=1386 A1 observe() -> ok +15t [T 10.74 P 0.00 B 10.70]
t=1396 A1 observe() -> ok +10t [T 10.50 P 0.00 B 10.59]
t=1405 A1 deposit(target=0,slot=0) -> success +9t [T 10.26 P 2.96 B 10.48]
t=1422 A1 process(input_slot=1,station=0) -> started +16t [T 9.85 P 2.29 B 10.29]
t=1433 A1 observe() -> ok +10t [T 9.61 P 1.90 B 10.18]
t=1443 A1 deposit(target=0,slot=0) -> success +10t [T 9.34 P 4.46 B 10.06]
t=1452 A1 process(input_slot=2,station=0) -> started +8t [T 9.13 P 4.11 B 9.96]
t=1463 A1 observe() -> ok +10t [T 8.89 P 3.72 B 9.85]
t=1472 A1 deposit(target=0,slot=0) -> success +9t [T 8.65 P 6.32 B 9.74]
t=1484 A1 process(input_slot=3,station=0) -> started +11t [T 8.36 P 5.85 B 9.61]
t=1493 A1 observe() -> ok +8t [T 8.17 P 5.54 B 9.52]
t=1505 A1 deposit(target=0,slot=0) -> success +12t [T 7.86 P 8.02 B 9.37]
t=1518 A0 move_to(target_zone=1) -> pending +12t [T 7.54 P 7.51 B 9.23]
t=1530 A1 move_to(target_zone=3) -> pending +11t [T 7.26 P 7.04 B 9.10]
t=1542 A0 observe() -> ok +11t [T 6.99 P 6.61 B 8.98]
t=1552 A0 gather(resource_node=8) -> started +10t [T 6.73 P 6.17 B 8.86]
t=1562 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 6.49 P 5.78 B 8.74]
t=1575 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 6.18 P 5.27 B 8.60]
t=1585 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 5.94 P 4.88 B 8.49]
t=1599 A0 gather(resource_node=8) -> failed_precondition valid=false +13t STALE(ended,age=13) [T 5.60 P 4.32 B 8.34]
t=1611 A0 move_to(target_zone=0) -> pending +11t [T 5.31 P 3.85 B 8.20]
t=1623 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=92) [T 5.02 P 3.38 B 8.07]
t=1634 A1 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 4.76 P 2.95 B 7.95]
t=1648 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 4.42 P 2.40 B 7.80]
t=1661 A1 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 4.11 P 1.88 B 7.65]
t=1671 A1 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 3.87 P 1.49 B 7.54]
t=1683 A1 move_to(target_zone=0) -> pending +11t [T 3.58 P 1.02 B 7.41]
t=1698 A0 observe() -> ok +14t [T 3.25 P 0.47 B 7.25]
t=1713 A0 process(input_slot=0,station=0) -> started +15t [T 2.86 P 0.00 B 7.08]
