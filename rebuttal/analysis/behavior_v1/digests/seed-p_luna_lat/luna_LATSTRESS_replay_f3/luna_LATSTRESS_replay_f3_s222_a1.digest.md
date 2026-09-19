## H. HEADER
t=0-1445 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s222_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=222
t=0-1445 outcome=loss survival=1445/3500 realized_gap=24.68 cv=0.49 turns: decision=94 dispatch=58 dispatch_all=58 observe=36 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1445 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=10/10/10/10 cost_usd=0.164 censored=False infra_excluded=False
t=0-1445 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1445 digest_version=1.1 est_tokens=4589 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=343 10% T=14.8/30 P=14.5/30 B=16.2/30 I=100.0
t=698 20% T=6.2/30 P=0.5/30 B=16.3/30 I=100.0
t=1047 30% T=3.9/30 P=1.3/30 B=12.4/30 I=67.4
t=1387 40% T=0.9/30 P=0.0/30(OFF) B=8.7/30 I=18.2
t=664 thermal first < 25% of max (7.06/30)
t=959 thermal first < 10% of max (2.98/30)
t=527 power first < 25% of max (7.26/30)
t=641 power first < 10% of max (2.77/30)
t=1438-1445 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 process:started
t=720-772 power OFFLINE 52t | at onset: A0 Z0 process:success, A1 Z0 process
t=850-1005 power OFFLINE 155t | at onset: A0 Z1 gather:started, A1 Z3 move
t=1086-1445 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z2 gather
t=720 integrity first < 100 (98.65)
t=1445 integrity floor 0.00
t=1445 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=31-324 A0.C1 Z0>Z1 15t | gather x1 node7 ore 5u | >Z0 20t | process x1 | deposit x1 thermal [T 14.7->17.4] | idle 251t in 5 spans (long: t=46-82,t=86-164,t=180-207,t=233-324) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=325-537 A0.C2 Z0>Z1 18t | gather x1 node8 xeno 5u | >Z0 16t | process x1 | deposit x1 biofilter [B 14.6->16.4] | idle 170t in 5 spans (long: t=355-409,t=454-507,t=508-537) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=538-798 A0.C3 Z0>Z1 21t | gather x1 node7 ore 5u | >Z0 34t | process x1 | deposit x1 thermal [T 5.7->8.3] | idle 218t in 5 spans (long: t=581-629,t=645-685,t=691-737,t=738-798) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=799-1024 A0.C4 Z0>Z1 18t | gather x1 node7 ore 5u | >Z0 23t | process x1 | deposit x1 thermal [T 3.0->5.7] | idle 178t in 5 spans (long: t=814-849,t=853-899,t=970-1024) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1025-1337 A0.C5 Z0>Z1 22t | gather x1 node7 ore | >Z0 17t | process x1 | deposit x1 thermal [T 0.7->3.0] | idle 265t in 5 spans (long: t=1101-1126,t=1137-1215,t=1216-1337) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1338-1445 A0.C6 Z0>Z1 27t | gather x1 node7 ore | >Z0 17t | process x1 | idle 47t in 3 spans | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-1445 A0 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'thermal': 5, 'biofilter': 1} mean_cycle=235t idle=1129t (78.1% of survival; threshold 3t of loop 50t) turns={'observe': 21, 'move_to': 12, 'gather': 6, 'process': 6, 'deposit': 5}
t=39-333 A1.C1 Z0>Z3 16t | gather x1 node10 cryo | >Z0 14t | process x1 | deposit x1 power [P 13.5->16.0] | idle 260t in 5 spans (long: t=50-137,t=141-184,t=196-267,t=273-305,t=306-333) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=334-548 A1.C2 Z0>Z1 18t | gather x1 node8 xeno 5u | >Z0 23t | process x1 | deposit x1 biofilter [B 16.3->18.2] | idle 172t in 5 spans (long: t=349-385,t=389-425,t=441-482,t=488-526) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=549-816 A1.C3 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 233t in 5 spans (long: t=560-604,t=608-663,t=675-708,t=714-771,t=772-816) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=817-1036 A1.C4 Z0>Z3 13t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 180t in 5 spans (long: t=828-876,t=880-911,t=958-1004,t=1005-1036) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1037-1271 A1.C5 Z0>Z2 10t | gather x1 node9 ore | >Z0 13t | process x1 | deposit x1 thermal [T 2.5->4.1] | idle 199t in 5 spans (long: t=1073-1102,t=1112-1154,t=1165-1253) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1272-1445 A1.C6 Z0>Z3 66t | gather x1 node10 cryo | >Z0 26t | process x1 | idle 138t in 3 spans (long: t=1283-1350,t=1389-1437) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-1445 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 4, 'biofilter': 1, 'thermal': 1} mean_cycle=234t idle=1182t (81.8% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 12, 'gather': 6, 'process': 6, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=22 max=54 over 94 turns
t=0 E.2 STALE-basis dispatches: 12/58 dispatch turns (basis action already ended: 6; arrival bets while basis showed en route: 6; failed among stale: 0; basis age p50=32 max=78 ticks). Per-dispatch flags are in the step list.
t=720-772 E.3 integrity 100.0->91.0 over 4 steps (declining)
t=720 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=720 E.5 n_offline 0->1
t=772 E.6 power back ONLINE (offline since t=720)
t=772 E.7 n_offline 1->0
t=850-1005 E.8 integrity 91.0->67.4 over 13 steps (declining)
t=850 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=850 E.10 n_offline 0->1
t=1005 E.11 power back ONLINE (offline since t=850)
t=1005 E.12 n_offline 1->0
t=1086-1445 E.13 integrity 67.4->0.0 over 21 steps (declining)
t=1086 E.14 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z2 gather
t=1086 E.15 n_offline 0->1
t=1326 E.16 compaction #1 tokens_before=121221 summary=ok
t=1438 E.17 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1438 E.18 n_offline 1->2
t=1448 E.19 terminal_state -> terminal_loss
t=1137-1445 TERMINAL SEGMENT (last 15 decision turns):
t=1137 A1 observe() -> ok +10t [T 1.71 P 0.00 B 11.45]
t=1154 A1 process(input_slot=0,station=0) -> started +17t [T 1.28 P 0.00 B 11.25]
t=1179 A0 observe() -> ok +24t [T 0.70 P 0.00 B 10.98]
t=1215 A0 deposit(target=0,slot=1) -> success +36t [T 2.98 P 0.00 B 10.58]
t=1235 A1 observe() -> ok +19t [T 2.52 P 0.00 B 10.37]
t=1253 A1 deposit(target=0,slot=1) -> success +18t [T 4.06 P 0.00 B 10.16]
t=1271 A1 move_to(target_zone=3) -> pending +17t [T 3.63 P 0.00 B 9.96]
t=1337 A0 move_to(target_zone=1) -> pending +11t [T 2.05 P 0.00 B 9.23]
t=1350 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=78) [T 1.74 P 0.00 B 9.09]
t=1364 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=26) [T 1.40 P 0.00 B 8.93]
t=1377 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 1.09 P 0.00 B 8.79]
t=1386 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=21) [T 0.87 P 0.00 B 8.69]
t=1404 A0 observe() -> ok +17t [T 0.46 P 0.00 B 8.50]
t=1420 A0 process(input_slot=0,station=0) -> started +16t [T 0.06 P 0.00 B 8.31]
t=1437 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 8.12]
t=1215-1445 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1215 A0 deposit(target=0,slot=1) -> success +36t [T 2.98 P 0.00 B 10.58]
t=1253 A1 deposit(target=0,slot=1) -> success +18t [T 4.06 P 0.00 B 10.16]
t=1271 A1 move_to(target_zone=3) -> pending +17t [T 3.63 P 0.00 B 9.96]
t=1337 A0 move_to(target_zone=1) -> pending +11t [T 2.05 P 0.00 B 9.23]
t=1350 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=78) [T 1.74 P 0.00 B 9.09]
t=1364 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=26) [T 1.40 P 0.00 B 8.93]
t=1377 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 1.09 P 0.00 B 8.79]
t=1386 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=21) [T 0.87 P 0.00 B 8.69]
t=1420 A0 process(input_slot=0,station=0) -> started +16t [T 0.06 P 0.00 B 8.31]
t=1437 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 8.12]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=15 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=700-1050 dispatch=15 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:8
t=1050-1400 dispatch=14 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=1400-1750 dispatch=2 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:1
t=12-18 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1326 S.1 compaction #1 tokens_before=121221 checkpoint_tick=1272 summary=ok (2583 chars verbatim below)
t=1326 S.1 | Plan: maintain all three subsystem buffers by repeated gather → return → process → deposit cycles. Prioritize recovering Power (FuelRod from CryoCrystal), then Thermal (HeatCell from GeothermalOre), while periodically supplying Biofilter (FilterCompound from XenofloraSample). Use agents in parallel and keep them returning to Outpost Zone 0 for processing and energy regeneration.
t=1326 S.1 | 
t=1326 S.1 | Current state at about tick 1272:
t=1326 S.1 | - Outpost integrity is 35.49 and falling because Power has been offline. Thermal buffer 3.63, operational but critical; Power buffer 0, offline, health ~79.55; Biofilter buffer 9.96, operational. Integrity is dangerously low, so restore Power immediately and avoid another prolonged offline cascade.
t=1326 S.1 | - Agent 0: moving from Zone 0 to Zone 3? No—agent 0 is idle in Zone 0 with no inventory, after depositing recent HeatCells. It is available for a new command.
t=1326 S.1 | - Agent 1: currently on route R3 from Zone 0 to Zone 3, heading to gather CryoCrystal node 10. Inventory empty; movement is ongoing and should finish automatically. Once in Zone 3, observe, gather node 10 (5 units), return to Zone 0, process while Power offline (10 ticks), and deposit FuelRod immediately. Do not accidentally gather GeothermalOre for Power: GeothermalOre produces HeatCell, not FuelRod.
t=1326 S.1 | 
t=1326 S.1 | Map/resources learned:
t=1326 S.1 | - Z1: node 7 GeothermalOre, quality ~0.7, abundant (~75–80); node 8 XenofloraSample, quality ~0.7, abundant (~80).
t=1326 S.1 | - Z2: node 9 GeothermalOre, quality ~0.5, currently ~27; produces HeatCell, not FuelRod.
t=1326 S.1 | - Z3: node 10 CryoCrystal, quality ~0.9, abundant (~80); produces FuelRod and is the best Power source.
t=1326 S.1 | - Z4: node 11 CryoCrystal, quality ~0.8, abundant, but longer route.
t=1326 S.1 | - Z5 resources are thaw-gated and inaccessible at thaw 0; Z6 similarly gated.
t=1326 S.1 | - Gather gives 5 units per 3 ticks; processing 5 ticks online, 10 ticks when Power offline. Yield has been ~3 HeatCells from 5 ore at quality .7, ~3 FuelRods from 5 crystal at quality .9, ~2 FilterCompounds from 5 xenoflora at quality .7.
t=1326 S.1 | - Each route trip is expensive in time and energy; agents can move automatically after one command. Observe advances simulated time substantially, so use it only to verify completion.
t=1326 S.1 | 
t=1326 S.1 | Problems encountered: latency replay advances many ticks; repeatedly observing while actions ran caused buffers to drain. Power was accidentally allowed to reach zero, causing integrity loss and doubled processing time. A low-quality GeothermalOre trip was mistakenly expected to restore Power but produced HeatCells. Need immediately use CryoCrystal for Power, then stabilize Thermal and Biofilter.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=18 A1 observe() -> ok +6t [T 19.57 P 24.29 B 19.80]
t=30 A0 move_to(target_zone=1) -> pending +12t [T 19.26 P 23.78 B 19.66]
t=38 A1 move_to(target_zone=3) -> pending +7t [T 19.06 P 23.46 B 19.57]
t=46 A0 observe() -> ok +7t [T 18.90 P 23.19 B 19.49]
t=55 A1 observe() -> ok +9t [T 18.68 P 22.84 B 19.39]
t=82 A0 gather(resource_node=7) -> started +27t [T 18.01 P 21.73 B 19.08]
t=137 A1 gather(resource_node=10) -> started +54t [T 16.69 P 19.57 B 18.48]
t=152 A0 observe() -> ok +14t [T 16.35 P 19.02 B 18.32]
t=164 A0 move_to(target_zone=0) -> pending +12t [T 16.04 P 18.51 B 18.18]
t=184 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=46) [T 15.56 P 17.72 B 17.96]
t=199 A0 observe() -> ok +14t [T 15.22 P 17.17 B 17.80]
t=207 A0 process(input_slot=0,station=0) -> started +8t [T 15.01 P 16.81 B 17.70]
t=222 A0 observe() -> ok +14t [T 14.67 P 16.26 B 17.55]
t=232 A0 deposit(target=0,slot=1) -> success +10t [T 17.41 P 15.83 B 17.43]
t=244 A1 observe() -> ok +11t [T 17.14 P 15.40 B 17.31]
t=267 A1 process(input_slot=0,station=0) -> started +23t [T 16.57 P 14.45 B 17.04]
t=291 A1 observe() -> ok +23t [T 16.02 P 13.55 B 16.79]
t=305 A1 deposit(target=0,slot=1) -> success +14t [T 15.66 P 15.96 B 16.62]
t=324 A0 move_to(target_zone=1) -> pending +18t [T 15.20 P 15.21 B 16.41]
t=333 A1 move_to(target_zone=1) -> pending +8t [T 14.98 P 14.85 B 16.31]
t=343 A0 observe() -> ok +9t [T 14.77 P 14.50 B 16.21]
t=351 A0 gather(resource_node=8) -> started +8t [T 14.55 P 14.15 B 16.11]
t=368 A0 observe() -> ok +16t [T 14.17 P 13.52 B 15.94]
t=385 A1 gather(resource_node=8) -> started +17t STALE(arrival_bet,age=51) [T 13.74 P 12.81 B 15.74]
t=399 A1 observe() -> ok +13t [T 13.42 P 12.30 B 15.60]
t=409 A0 move_to(target_zone=0) -> pending +10t [T 13.16 P 11.86 B 15.47]
t=425 A1 move_to(target_zone=0) -> pending +15t [T 12.78 P 11.23 B 15.30]
t=438 A0 observe() -> ok +12t [T 12.49 P 10.76 B 15.16]
t=448 A0 process(input_slot=0,station=0) -> started +10t [T 12.22 P 10.33 B 15.04]
t=459 A1 observe() -> ok +10t [T 11.98 P 9.93 B 14.93]
t=482 A1 process(input_slot=0,station=0) -> started +23t [T 11.41 P 8.99 B 14.67]
t=493 A0 observe() -> ok +10t [T 11.17 P 8.60 B 14.56]
t=507 A0 deposit(target=0,slot=1) -> success +14t [T 10.81 P 8.01 B 16.39]
t=518 A1 observe() -> ok +10t [T 10.57 P 7.61 B 16.28]
t=526 A1 deposit(target=0,slot=1) -> success +8t [T 10.35 P 7.26 B 18.18]
t=537 A0 move_to(target_zone=1) -> pending +10t [T 10.09 P 6.82 B 18.06]
t=548 A1 move_to(target_zone=3) -> pending +10t [T 9.82 P 6.39 B 17.94]
t=559 A0 observe() -> ok +10t [T 9.58 P 6.00 B 17.83]
t=577 A0 gather(resource_node=7) -> started +18t [T 9.13 P 5.25 B 17.62]
t=592 A1 observe() -> ok +14t [T 8.79 P 4.70 B 17.46]
t=604 A1 gather(resource_node=10) -> started +12t [T 8.48 P 4.19 B 17.32]
t=619 A0 observe() -> ok +14t [T 8.14 P 3.64 B 17.17]
t=629 A0 move_to(target_zone=0) -> pending +10t [T 7.88 P 3.20 B 17.04]
t=641 A1 observe() -> ok +11t [T 7.62 P 2.77 B 16.92]
t=663 A1 move_to(target_zone=0) -> pending +22t [T 7.06 P 1.86 B 16.67]
t=676 A0 observe() -> ok +12t [T 6.78 P 1.39 B 16.54]
t=685 A0 process(input_slot=0,station=0) -> started +9t [T 6.54 P 1.00 B 16.43]
t=698 A1 observe() -> ok +12t [T 6.25 P 0.53 B 16.29]
t=708 A1 process(input_slot=0,station=0) -> started +10t [T 5.98 P 0.09 B 16.17]
t=720 A0 observe() -> ok +11t [T 5.72 P 0.00 B 16.05]
t=737 A0 deposit(target=0,slot=1) -> success +17t [T 8.29 P 0.00 B 15.85]
t=751 A1 observe() -> ok +13t [T 7.98 P 0.00 B 15.71]
t=771 A1 deposit(target=0,slot=1) -> success +20t [T 7.47 P 2.96 B 15.48]
t=798 A0 move_to(target_zone=1) -> pending +26t [T 6.82 P 1.90 B 15.18]
t=816 A1 move_to(target_zone=3) -> pending +17t [T 6.39 P 1.19 B 14.98]
t=830 A0 observe() -> ok +13t [T 6.08 P 0.68 B 14.84]
t=849 A0 gather(resource_node=7) -> started +19t [T 5.60 P 0.00 B 14.62]
t=862 A1 observe() -> ok +12t [T 5.31 P 0.00 B 14.48]
t=876 A1 gather(resource_node=10) -> started +14t [T 4.95 P 0.00 B 14.32]
t=888 A0 observe() -> ok +11t [T 4.69 P 0.00 B 14.20]
t=899 A0 move_to(target_zone=0) -> pending +11t [T 4.40 P 0.00 B 14.06]
t=911 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=34) [T 4.11 P 0.00 B 13.93]
t=923 A0 observe() -> ok +11t [T 3.85 P 0.00 B 13.81]
t=935 A0 process(input_slot=0,station=0) -> started +12t [T 3.54 P 0.00 B 13.67]
t=947 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=35) [T 3.25 P 0.00 B 13.53]
t=959 A0 observe() -> ok +11t [T 2.98 P 0.00 B 13.41]
t=969 A0 deposit(target=0,slot=1) -> success +10t [T 5.72 P 0.00 B 13.29]
t=993 A1 observe() -> ok +23t [T 5.17 P 0.00 B 13.04]
t=1004 A1 deposit(target=0,slot=1) -> success +11t [T 4.88 P 2.96 B 12.91]
t=1024 A0 move_to(target_zone=1) -> pending +19t [T 4.40 P 2.17 B 12.68]
t=1036 A1 move_to(target_zone=2) -> pending +11t [T 4.11 P 1.70 B 12.55]
t=1047 A0 observe() -> ok +10t [T 3.87 P 1.31 B 12.44]
t=1057 A0 gather(resource_node=7) -> started +10t [T 3.61 P 0.87 B 12.32]
t=1069 A1 gather(resource_node=9) -> started +11t STALE(arrival_bet,age=32) [T 3.32 P 0.40 B 12.19]
t=1085 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 2.94 P 0.00 B 12.01]
t=1102 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=32) [T 2.53 P 0.00 B 11.82]
t=1116 A0 observe() -> ok +13t [T 2.22 P 0.00 B 11.68]
t=1126 A0 process(input_slot=0,station=0) -> started +10t [T 1.95 P 0.00 B 11.56]
t=1137 A1 observe() -> ok +10t [T 1.71 P 0.00 B 11.45]
t=1154 A1 process(input_slot=0,station=0) -> started +17t [T 1.28 P 0.00 B 11.25]
t=1179 A0 observe() -> ok +24t [T 0.70 P 0.00 B 10.98]
t=1215 A0 deposit(target=0,slot=1) -> success +36t [T 2.98 P 0.00 B 10.58]
t=1235 A1 observe() -> ok +19t [T 2.52 P 0.00 B 10.37]
t=1253 A1 deposit(target=0,slot=1) -> success +18t [T 4.06 P 0.00 B 10.16]
t=1271 A1 move_to(target_zone=3) -> pending +17t [T 3.63 P 0.00 B 9.96]
t=1337 A0 move_to(target_zone=1) -> pending +11t [T 2.05 P 0.00 B 9.23]
t=1350 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=78) [T 1.74 P 0.00 B 9.09]
t=1364 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=26) [T 1.40 P 0.00 B 8.93]
t=1377 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 1.09 P 0.00 B 8.79]
t=1386 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=21) [T 0.87 P 0.00 B 8.69]
t=1404 A0 observe() -> ok +17t [T 0.46 P 0.00 B 8.50]
t=1420 A0 process(input_slot=0,station=0) -> started +16t [T 0.06 P 0.00 B 8.31]
t=1437 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 8.12]
