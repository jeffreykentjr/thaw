## H. HEADER
t=0-1986 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s215_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=215
t=0-1986 outcome=loss survival=1986/3500 realized_gap=17.27 cv=0.50 turns: decision=143 dispatch=97 dispatch_all=97 observe=44 clock=0 get_rules=0 no_tool=0 fail=2
t=0-1986 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=24/24/24/24 cost_usd=0.243 censored=False infra_excluded=False
t=0-1986 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1986 digest_version=1.1 est_tokens=5665 compressed=none warnings=0

## M. BUFFER MILESTONES
t=11 0% T=19.7/30 P=24.6/30 B=19.9/30 I=100.0
t=346 10% T=20.7/30 P=17.4/30 B=16.2/30 I=100.0
t=700 20% T=21.2/30 P=3.4/30 B=14.3/30 I=100.0
t=1021 30% T=16.5/30 P=0.0/30(OFF) B=14.7/30 I=76.3
t=1398 40% T=7.4/30 P=6.0/30 B=12.6/30 I=54.1
t=1716 50% T=11.8/30 P=1.9/30 B=9.1/30 I=33.1
t=1398 thermal first < 25% of max (7.45/30)
t=606 power first < 25% of max (7.15/30)
t=723 power first < 10% of max (2.54/30)
t=1986 biofilter first < 25% of max (6.05/30)
t=796-835 power OFFLINE 39t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=920-1096 power OFFLINE 176t | at onset: A0 Z0 deposit, A1 Z0 deposit:success
t=1182-1246 power OFFLINE 64t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z0 deposit
t=1555-1690 power OFFLINE 135t | at onset: A0 Z3 move:success, A1 Z1 move
t=1986 power OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z1 gather:started
t=796 integrity first < 100 (98.65)
t=1986 integrity floor 0.00
t=1986 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=24-345 A0.C1 Z0>Z1 16t | gather x3 node7x3 ore 15u | >Z0 21t | process x3 | deposit x3 thermal [T 15.9->21.5] | idle 257t in 11 spans (long: t=50-79,t=83-108,t=201-250,t=251-282,t=288-313,t=314-345) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=346-1073 A0.C2 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 19t | process x4 | deposit x4 thermal [T 16.8->22.5] | idle 652t in 14 spans (long: t=421-448,t=534-587,t=611-658,t=659-687,t=693-770,t=771-1073) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=1074-1527 A0.C3 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 0.0->6.3] | idle 380t in 15 spans (long: t=1262-1293,t=1352-1388,t=1389-1527) | turns: 14 dispatch, 4 observe, 0 clock, 1 fail
t=1528-1986 A0.C4 Z0>Z3 11t | gather x3 node10x3 cryo 10u | >Z0 11t | process x2 | deposit x1 power [P 0.0->3.0] | idle 125t in 7 spans (long: t=1539-1568,t=1615-1655) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=0-1986 A0 SUMMARY cycles=4 slots/trip={3: 2, 4: 2} lane_mix={'thermal': 7, 'power': 7} mean_cycle=490t idle=1414t (71.2% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 8, 'gather': 14, 'process': 13, 'deposit': 13}
t=32-354 A1.C1 Z0>Z3 15t | gather x2 node10x2 cryo 5u | >Z0 11t | process x2 | deposit x2 power [P 14.7->17.9] | idle 277t in 8 spans (long: t=59-89,t=93-135,t=147-217,t=223-270,t=297-332) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=355-673 A1.C2 Z0>Z1 21t | gather x4 node8x4 xeno 15u | >Z0 17t | process x1 | deposit x1 biofilter [B 13.1->15.0] | idle 264t in 8 spans (long: t=496-549,t=555-635,t=636-673) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=674-938 A1.C3 Z0>Z3 14t | gather x1 node10 cryo 20u | >Z0 21t | process x3 | deposit x1 power [P 0.0->3.0] deposit x2 biofilter [B 12.5->15.8] | idle 211t in 9 spans (long: t=747-795,t=806-834,t=894-919) | turns: 9 dispatch, 7 observe, 0 clock, 0 fail
t=939-1193 A1.C4 Z0>Z3 25t | gather x1 node10 cryo 10u | >Z0 15t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 biofilter [B 13.5->15.4] | idle 207t in 8 spans (long: t=950-978,t=1017-1063,t=1144-1193) | turns: 7 dispatch, 4 observe, 0 clock, 1 fail
t=1194-1538 A1.C5 Z0>Z1 23t | gather x4 node7x4 ore 15u | >Z0 21t | process x4 | deposit x4 thermal [T 6.8->16.6] | idle 269t in 14 spans (long: t=1229-1267,t=1271-1314,t=1318-1356) | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=1539-1986 A1.C6 Z0>Z1 16t | gather x3 node8x3 xeno | idle 153t in 3 spans (long: t=1554-1630,t=1634-1668,t=1672-1715) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1986 A1 SUMMARY cycles=6 slots/trip={1: 2, 2: 1, 3: 1, 4: 2} lane_mix={'power': 4, 'biofilter': 7, 'thermal': 4} mean_cycle=325t idle=1381t (69.5% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 11, 'gather': 15, 'process': 12, 'deposit': 13}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=10 p90=15 max=26 over 143 turns
t=0 E.2 STALE-basis dispatches: 30/99 dispatch turns (basis action already ended: 26; arrival bets while basis showed en route: 4; failed among stale: 2; basis age p50=21 max=46 ticks). Per-dispatch flags are in the step list.
t=796-835 E.3 integrity 100.0->92.9 over 4 steps (declining)
t=796 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=796 E.5 n_offline 0->1
t=835 E.6 power back ONLINE (offline since t=796)
t=835 E.7 n_offline 1->0
t=920-1096 E.8 integrity 92.9->65.2 over 12 steps (declining)
t=920 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 deposit:success
t=920 E.10 n_offline 0->1
t=1055 E.11 compaction #1 tokens_before=121196 summary=ok
t=1096 E.12 power back ONLINE (offline since t=920)
t=1096 E.13 n_offline 1->0
t=1134 E.14 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1116); STALE basis t=1116 showed process in flight, ended ~t=1121
t=1182-1246 E.15 integrity 65.2->54.1 over 7 steps (declining)
t=1182 E.16 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z0 deposit
t=1182 E.17 n_offline 0->1
t=1246 E.18 power back ONLINE (offline since t=1182)
t=1246 E.19 n_offline 1->0
t=1325 E.20 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1305); STALE basis t=1305 showed process in flight, ended ~t=1310
t=1555-1690 E.21 integrity 54.1->33.1 over 12 steps (declining)
t=1555 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z3 move:success, A1 Z1 move
t=1555 E.23 n_offline 0->1
t=1690 E.24 power back ONLINE (offline since t=1555)
t=1690 E.25 n_offline 1->0
t=1986 E.26 integrity 33.1->0.0 over 1 steps (declining)
t=1986 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z1 gather:started
t=1988 E.28 terminal_state -> terminal_loss
t=1538-1986 TERMINAL SEGMENT (last 15 decision turns):
t=1538 A1 move_to(target_zone=1) -> pending +10t [T 16.06 P 0.43 B 11.01]
t=1555 A0 observe() -> ok +16t [T 15.68 P 0.00 B 10.83]
t=1568 A0 gather(resource_node=10) -> started +13t [T 15.34 P 0.00 B 10.68]
t=1579 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 15.08 P 0.00 B 10.56]
t=1591 A0 gather(resource_node=10) -> started +11t STALE(ended,age=11) [T 14.79 P 0.00 B 10.42]
t=1603 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 14.50 P 0.00 B 10.29]
t=1615 A1 observe() -> ok +11t [T 14.24 P 0.00 B 10.17]
t=1630 A1 gather(resource_node=8) -> started +15t [T 13.86 P 0.00 B 9.99]
t=1644 A0 observe() -> ok +13t [T 13.54 P 0.00 B 9.85]
t=1655 A0 process(input_slot=0,station=0) -> started +11t [T 13.26 P 0.00 B 9.72]
t=1668 A1 gather(resource_node=8) -> started +12t STALE(ended,age=37) [T 12.94 P 0.00 B 9.57]
t=1679 A0 observe() -> ok +10t [T 12.70 P 0.00 B 9.46]
t=1689 A0 deposit(target=0,slot=3) -> success +10t [T 12.44 P 2.96 B 9.34]
t=1700 A0 process(input_slot=1,station=0) -> started +10t [T 12.18 P 2.53 B 9.22]
t=1715 A1 gather(resource_node=8) -> started +14t STALE(ended,age=46) [T 11.82 P 1.94 B 9.06]
t=1568-1986 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1568 A0 gather(resource_node=10) -> started +13t [T 15.34 P 0.00 B 10.68]
t=1579 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 15.08 P 0.00 B 10.56]
t=1591 A0 gather(resource_node=10) -> started +11t STALE(ended,age=11) [T 14.79 P 0.00 B 10.42]
t=1603 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 14.50 P 0.00 B 10.29]
t=1630 A1 gather(resource_node=8) -> started +15t [T 13.86 P 0.00 B 9.99]
t=1655 A0 process(input_slot=0,station=0) -> started +11t [T 13.26 P 0.00 B 9.72]
t=1668 A1 gather(resource_node=8) -> started +12t STALE(ended,age=37) [T 12.94 P 0.00 B 9.57]
t=1689 A0 deposit(target=0,slot=3) -> success +10t [T 12.44 P 2.96 B 9.34]
t=1700 A0 process(input_slot=1,station=0) -> started +10t [T 12.18 P 2.53 B 9.22]
t=1715 A1 gather(resource_node=8) -> started +14t STALE(ended,age=46) [T 11.82 P 1.94 B 9.06]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:8
t=350-700 dispatch=21 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=700-1050 dispatch=12 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:11
t=1050-1400 dispatch=26 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:14 A1:10
t=1400-1750 dispatch=20 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:12
t=1750-2100 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=11-16 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1055 S.1 compaction #1 tokens_before=121196 checkpoint_tick=1021 summary=ok (2001 chars verbatim below)
t=1055 S.1 | Plan: maintain all three subsystem buffers by running parallel gather → return → process → deposit loops. Agent 0 primarily gathers GeothermalOre for HeatCells (thermal); Agent 1 gathers CryoCrystal for FuelRods (power), and XenofloraSample for FilterCompound (biofilter) when needed. Prioritize power because it has the shortest runway and offline processing takes 10 ticks.
t=1055 S.1 | 
t=1055 S.1 | Map/resources learned:
t=1055 S.1 | - Outpost Z0.
t=1055 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7, XenofloraSample node 8, both always accessible, roughly 60–75 units remaining after repeated harvesting; quality ~0.7.
t=1055 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, roughly 75–80 units remaining; quality ~0.9.
t=1055 S.1 | - Other nodes: Z2 ore node 9 (~30, quality .5), Z4 crystal node 11 (~120, quality .8); Z5 nodes 12/13 and Z6 node 14 are thaw-gated at 0.50 and currently inaccessible.
t=1055 S.1 | - Routes all traversable and frozen. Travel is costly in time/energy, but agents regenerate energy in Z0.
t=1055 S.1 | 
t=1055 S.1 | Current state at tick ~1021:
t=1055 S.1 | - Agent 0 is in Z0, empty inventory, idle after depositing HeatCells. Energy 100. Available process none.
t=1055 S.1 | - Agent 1 is in Z0 with CryoCrystal x5 (slot 0) and XenofloraSample x5 (slot 3); can process either. Energy ~77.
t=1055 S.1 | - Base integrity ~76.3, still okay but has suffered substantial damage from power being offline.
t=1055 S.1 | - Thermal buffer ~16.5, online; power buffer 0, offline, health ~92.1 and decaying; biofilter buffer ~14.7, online.
t=1055 S.1 | - Power went offline because crystal trips were delayed; depositing 3 FuelRods restored it briefly, but it drained again. Need immediately process Agent 1’s crystal and deposit FuelRod, even though processing now takes 10 ticks while power offline. Then continue crystal runs and deposit frequently. Do not spend time on optional tasks until power is safely refilled.
t=1055 S.1 | - Agent 1’s remaining flora can later be processed/deposited for biofilter; biofilter is currently safe. Agent 0 should next travel to Z3 for more CryoCrystal or possibly remain at base only if needed for processing.

## X. STEP LIST
t=11 A0 observe() -> ok +10t [T 19.74 P 24.57 B 19.88]
t=16 A1 observe() -> ok +5t [T 19.62 P 24.37 B 19.82]
t=23 A0 move_to(target_zone=1) -> pending +7t [T 19.42 P 24.06 B 19.74]
t=31 A1 move_to(target_zone=3) -> pending +7t [T 19.23 P 23.74 B 19.65]
t=40 A0 observe() -> ok +8t [T 19.04 P 23.43 B 19.56]
t=46 A0 gather(resource_node=7) -> started +6t [T 18.87 P 23.15 B 19.48]
t=55 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=23) [T 18.66 P 22.80 B 19.38]
t=65 A0 observe() -> ok +9t [T 18.44 P 22.44 B 19.28]
t=72 A1 observe() -> ok +7t [T 18.27 P 22.17 B 19.21]
t=79 A0 gather(resource_node=7) -> started +7t [T 18.08 P 21.85 B 19.12]
t=89 A1 gather(resource_node=10) -> started +9t [T 17.84 P 21.46 B 19.01]
t=98 A0 observe() -> ok +8t [T 17.65 P 21.14 B 18.92]
t=108 A0 gather(resource_node=7) -> started +10t [T 17.38 P 20.71 B 18.80]
t=118 A0 observe() -> ok +9t [T 17.17 P 20.36 B 18.70]
t=125 A0 move_to(target_zone=0) -> pending +7t [T 16.98 P 20.04 B 18.61]
t=135 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=45) [T 16.74 P 19.65 B 18.50]
t=147 A0 observe() -> ok +11t [T 16.47 P 19.21 B 18.38]
t=160 A0 process(input_slot=0,station=0) -> started +13t [T 16.14 P 18.66 B 18.22]
t=171 A0 observe() -> ok +10t [T 15.90 P 18.27 B 18.11]
t=185 A0 deposit(target=0,slot=3) -> success +14t [T 18.54 P 17.68 B 17.95]
t=195 A0 process(input_slot=1,station=0) -> started +9t [T 18.30 P 17.29 B 17.84]
t=208 A1 observe() -> ok +12t [T 18.01 P 16.81 B 17.70]
t=217 A1 process(input_slot=0,station=0) -> started +9t [T 17.77 P 16.42 B 17.59]
t=229 A0 observe() -> ok +11t [T 17.50 P 15.99 B 17.47]
t=250 A0 deposit(target=0,slot=0) -> success +21t [T 19.98 P 15.12 B 17.23]
t=262 A1 observe() -> ok +11t [T 19.71 P 14.69 B 17.11]
t=270 A1 deposit(target=0,slot=2) -> success +8t [T 19.50 P 17.33 B 17.01]
t=282 A0 process(input_slot=2,station=0) -> started +11t [T 19.21 P 16.86 B 16.88]
t=291 A1 process(input_slot=1,station=0) -> started +8t [T 18.99 P 16.51 B 16.78]
t=304 A0 observe() -> ok +12t [T 18.70 P 16.03 B 16.64]
t=313 A0 deposit(target=0,slot=0) -> success +9t [T 21.46 P 15.64 B 16.53]
t=323 A1 observe() -> ok +9t [T 21.25 P 15.29 B 16.43]
t=332 A1 deposit(target=0,slot=0) -> success +9t [T 21.01 P 17.89 B 16.32]
t=345 A0 move_to(target_zone=1) -> pending +12t [T 20.70 P 17.38 B 16.18]
t=354 A1 move_to(target_zone=1) -> pending +8t [T 20.48 P 17.03 B 16.08]
t=366 A0 observe() -> ok +11t [T 20.22 P 16.59 B 15.96]
t=375 A0 gather(resource_node=7) -> started +9t [T 19.98 P 16.20 B 15.85]
t=383 A1 gather(resource_node=8) -> started +7t STALE(arrival_bet,age=28) [T 19.78 P 15.89 B 15.76]
t=394 A0 gather(resource_node=7) -> started +10t STALE(ended,age=18) [T 19.52 P 15.45 B 15.64]
t=405 A1 gather(resource_node=8) -> started +10t STALE(ended,age=21) [T 19.26 P 15.02 B 15.52]
t=417 A0 gather(resource_node=7) -> started +11t STALE(ended,age=22) [T 18.97 P 14.55 B 15.39]
t=431 A1 gather(resource_node=8) -> started +13t STALE(ended,age=25) [T 18.63 P 14.00 B 15.23]
t=448 A0 gather(resource_node=7) -> started +16t STALE(ended,age=30) [T 18.22 P 13.33 B 15.04]
t=459 A1 gather(resource_node=8) -> started +10t STALE(ended,age=27) [T 17.96 P 12.89 B 14.92]
t=470 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 17.70 P 12.46 B 14.80]
t=480 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 17.46 P 12.07 B 14.69]
t=490 A0 observe() -> ok +9t [T 17.24 P 11.71 B 14.59]
t=497 A0 process(input_slot=0,station=0) -> started +7t [T 17.05 P 11.40 B 14.50]
t=509 A0 observe() -> ok +11t [T 16.78 P 10.97 B 14.38]
t=518 A0 deposit(target=0,slot=0) -> success +9t [T 19.54 P 10.57 B 14.27]
t=528 A0 process(input_slot=1,station=0) -> started +9t [T 19.30 P 10.18 B 14.16]
t=540 A1 observe() -> ok +11t [T 19.04 P 9.75 B 14.04]
t=549 A1 process(input_slot=0,station=0) -> started +9t [T 18.80 P 9.35 B 13.93]
t=561 A0 observe() -> ok +11t [T 18.54 P 8.92 B 13.81]
t=587 A0 deposit(target=0,slot=0) -> success +26t [T 20.89 P 7.86 B 13.51]
t=605 A0 process(input_slot=2,station=0) -> started +17t [T 20.46 P 7.15 B 13.31]
t=622 A1 observe() -> ok +16t [T 20.07 P 6.52 B 13.13]
t=635 A1 deposit(target=0,slot=0) -> success +13t [T 19.74 P 5.97 B 14.98]
t=649 A0 observe() -> ok +13t [T 19.42 P 5.46 B 14.84]
t=658 A0 deposit(target=0,slot=0) -> success +9t [T 22.18 P 5.06 B 14.72]
t=673 A1 move_to(target_zone=3) -> pending +14t [T 21.82 P 4.47 B 14.56]
t=687 A0 process(input_slot=3,station=0) -> started +13t [T 21.49 P 3.92 B 14.40]
t=700 A1 observe() -> ok +12t [T 21.20 P 3.45 B 14.27]
t=709 A1 gather(resource_node=10) -> started +9t [T 20.96 P 3.05 B 14.16]
t=723 A1 observe() -> ok +13t [T 20.65 P 2.54 B 14.02]
t=735 A1 move_to(target_zone=0) -> pending +12t [T 20.34 P 2.03 B 13.87]
t=757 A0 observe() -> ok +21t [T 19.83 P 1.20 B 13.64]
t=770 A0 deposit(target=0,slot=0) -> success +13t [T 22.50 P 0.65 B 13.49]
t=783 A1 observe() -> ok +12t [T 22.21 P 0.18 B 13.36]
t=795 A1 process(input_slot=0,station=0) -> started +12t [T 21.90 P 0.00 B 13.21]
t=810 A1 observe() -> ok +14t [T 21.56 P 0.00 B 13.06]
t=822 A1 observe() -> ok +12t [T 21.27 P 0.00 B 12.93]
t=834 A1 deposit(target=0,slot=0) -> success +12t [T 20.96 P 2.96 B 12.78]
t=848 A1 process(input_slot=1,station=0) -> started +13t [T 20.62 P 2.41 B 12.63]
t=863 A1 observe() -> ok +14t [T 20.29 P 1.86 B 12.47]
t=874 A1 deposit(target=0,slot=0) -> success +11t [T 20.00 P 1.39 B 14.34]
t=888 A1 process(input_slot=2,station=0) -> started +13t [T 19.66 P 0.84 B 14.19]
t=901 A1 observe() -> ok +12t [T 19.38 P 0.36 B 14.05]
t=919 A1 deposit(target=0,slot=0) -> success +18t [T 18.92 P 0.00 B 15.84]
t=938 A1 move_to(target_zone=3) -> pending +18t [T 18.46 P 0.00 B 15.63]
t=964 A1 observe() -> ok +25t [T 17.86 P 0.00 B 15.36]
t=978 A1 gather(resource_node=10) -> started +14t [T 17.50 P 0.00 B 15.19]
t=993 A1 observe() -> ok +14t [T 17.17 P 0.00 B 15.04]
t=1005 A1 move_to(target_zone=0) -> pending +12t [T 16.86 P 0.00 B 14.89]
t=1021 A1 observe() -> ok +15t [T 16.50 P 0.00 B 14.73]
t=1063 A1 process(input_slot=0,station=0) -> started +8t [T 15.46 P 0.00 B 14.25]
t=1073 A0 move_to(target_zone=3) -> pending +9t [T 15.22 P 0.00 B 14.14]
t=1087 A1 observe() -> ok +13t [T 14.91 P 0.00 B 14.00]
t=1095 A1 deposit(target=0,slot=1) -> success +8t [T 14.70 P 2.96 B 13.90]
t=1105 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=31) [T 14.46 P 2.57 B 13.79]
t=1115 A1 process(input_slot=3,station=0) -> started +9t [T 14.22 P 2.17 B 13.68]
t=1125 A0 gather(resource_node=10) -> started +9t STALE(ended,age=19) [T 13.98 P 1.78 B 13.57]
t=1134 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +8t STALE(ended,age=18) [T 13.76 P 1.43 B 13.47]
t=1143 A1 deposit(target=0,slot=0) -> success +8t [T 13.54 P 1.07 B 15.37]
t=1153 A0 gather(resource_node=10) -> started +9t STALE(ended,age=27) [T 13.30 P 0.68 B 15.26]
t=1162 A0 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 13.09 P 0.32 B 15.16]
t=1181 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 12.63 P 0.00 B 14.95]
t=1193 A1 move_to(target_zone=1) -> pending +11t [T 12.34 P 0.00 B 14.82]
t=1206 A0 observe() -> ok +12t [T 12.06 P 0.00 B 14.69]
t=1216 A0 process(input_slot=0,station=0) -> started +10t [T 11.79 P 0.00 B 14.56]
t=1225 A1 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=31) [T 11.58 P 0.00 B 14.47]
t=1236 A0 observe() -> ok +10t [T 11.34 P 0.00 B 14.35]
t=1245 A0 deposit(target=0,slot=0) -> success +9t [T 11.10 P 2.96 B 14.24]
t=1256 A0 process(input_slot=1,station=0) -> started +10t [T 10.83 P 2.53 B 14.12]
t=1267 A1 gather(resource_node=7) -> started +10t STALE(ended,age=41) [T 10.57 P 2.09 B 14.00]
t=1283 A0 observe() -> ok +15t [T 10.21 P 1.50 B 13.84]
t=1293 A0 deposit(target=0,slot=0) -> success +10t [T 9.94 P 4.07 B 13.71]
t=1304 A0 process(input_slot=2,station=0) -> started +10t [T 9.68 P 3.64 B 13.59]
t=1314 A1 gather(resource_node=7) -> started +9t STALE(ended,age=46) [T 9.44 P 3.24 B 13.48]
t=1325 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=20) [T 9.18 P 2.81 B 13.36]
t=1336 A0 deposit(target=0,slot=0) -> success +10t [T 8.91 P 5.38 B 13.24]
t=1346 A0 process(input_slot=3,station=0) -> started +9t [T 8.67 P 4.99 B 13.13]
t=1356 A1 gather(resource_node=7) -> started +9t STALE(ended,age=41) [T 8.43 P 4.59 B 13.02]
t=1367 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 8.17 P 4.16 B 12.90]
t=1378 A0 observe() -> ok +10t [T 7.93 P 3.77 B 12.79]
t=1388 A0 deposit(target=0,slot=0) -> success +10t [T 7.66 P 6.33 B 12.67]
t=1398 A1 observe() -> ok +9t [T 7.45 P 5.98 B 12.57]
t=1407 A1 process(input_slot=0,station=0) -> started +9t [T 7.21 P 5.58 B 12.46]
t=1423 A1 process(input_slot=1,station=0) -> started +15t STALE(ended,age=15) [T 6.82 P 4.95 B 12.28]
t=1435 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 9.54 P 4.48 B 12.15]
t=1447 A1 deposit(target=0,slot=1) -> success +11t [T 12.25 P 4.01 B 12.01]
t=1459 A1 process(input_slot=2,station=0) -> started +11t [T 11.96 P 3.54 B 11.88]
t=1470 A1 observe() -> ok +10t [T 11.72 P 3.14 B 11.77]
t=1479 A1 deposit(target=0,slot=0) -> success +9t [T 14.48 P 2.75 B 11.66]
t=1493 A1 process(input_slot=3,station=0) -> started +13t [T 14.14 P 2.20 B 11.51]
t=1505 A1 observe() -> ok +11t [T 13.88 P 1.77 B 11.39]
t=1515 A1 deposit(target=0,slot=0) -> success +10t [T 16.62 P 1.33 B 11.26]
t=1527 A0 move_to(target_zone=3) -> pending +11t [T 16.33 P 0.86 B 11.13]
t=1538 A1 move_to(target_zone=1) -> pending +10t [T 16.06 P 0.43 B 11.01]
t=1555 A0 observe() -> ok +16t [T 15.68 P 0.00 B 10.83]
t=1568 A0 gather(resource_node=10) -> started +13t [T 15.34 P 0.00 B 10.68]
t=1579 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 15.08 P 0.00 B 10.56]
t=1591 A0 gather(resource_node=10) -> started +11t STALE(ended,age=11) [T 14.79 P 0.00 B 10.42]
t=1603 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 14.50 P 0.00 B 10.29]
t=1615 A1 observe() -> ok +11t [T 14.24 P 0.00 B 10.17]
t=1630 A1 gather(resource_node=8) -> started +15t [T 13.86 P 0.00 B 9.99]
t=1644 A0 observe() -> ok +13t [T 13.54 P 0.00 B 9.85]
t=1655 A0 process(input_slot=0,station=0) -> started +11t [T 13.26 P 0.00 B 9.72]
t=1668 A1 gather(resource_node=8) -> started +12t STALE(ended,age=37) [T 12.94 P 0.00 B 9.57]
t=1679 A0 observe() -> ok +10t [T 12.70 P 0.00 B 9.46]
t=1689 A0 deposit(target=0,slot=3) -> success +10t [T 12.44 P 2.96 B 9.34]
t=1700 A0 process(input_slot=1,station=0) -> started +10t [T 12.18 P 2.53 B 9.22]
t=1715 A1 gather(resource_node=8) -> started +14t STALE(ended,age=46) [T 11.82 P 1.94 B 9.06]
