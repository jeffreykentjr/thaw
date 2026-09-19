## H. HEADER
t=0-1891 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s207_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=207
t=0-1891 outcome=loss survival=1891/3500 realized_gap=20.00 cv=0.42 turns: decision=134 dispatch=91 dispatch_all=91 observe=43 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1891 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=21/21/21/21 cost_usd=0.222 censored=False infra_excluded=False
t=0-1891 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1891 digest_version=1.1 est_tokens=5446 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=345 10% T=11.7/30 P=17.4/30 B=18.2/30 I=100.0
t=692 20% T=9.4/30 P=9.8/30 B=16.4/30 I=100.0
t=1047 30% T=6.9/30 P=4.8/30 B=12.4/30 I=100.0
t=1389 40% T=4.7/30 P=0.0/30(OFF) B=8.7/30 I=78.2
t=1743 50% T=2.4/30 P=0.0/30(OFF) B=6.8/30 I=43.0
t=906 thermal first < 25% of max (7.26/30)
t=1459 thermal first < 10% of max (2.98/30)
t=840 power first < 25% of max (6.94/30)
t=955 power first < 10% of max (2.41/30)
t=1502 biofilter first < 25% of max (7.42/30)
t=1709-1720 thermal OFFLINE 11t | at onset: A0 Z0 process:success, A1 Z0 process
t=1856-1891 thermal OFFLINE until death/horizon | at onset: A0 Z1 move:success, A1 Z0 move
t=1172-1272 power OFFLINE 100t | at onset: A0 Z0 process:success, A1 Z0 move
t=1356-1525 power OFFLINE 169t | at onset: A0 Z1 gather, A1 Z3 gather:started
t=1677-1891 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 R0 move
t=1172 integrity first < 100 (99.40)
t=1891 integrity floor 0.00
t=1891 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=36-312 A0.C1 Z0>Z3 20t | gather x2 node10x2 cryo 10u | >Z0 15t | process x2 | deposit x2 power [P 15.8->19.2] | idle 231t in 8 spans (long: t=69-109,t=113-172,t=184-209,t=215-247,t=262-299) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=313-754 A0.C2 Z0>Z1 21t | gather x3 node7x3 ore 10u | >Z0 14t | process x3 | deposit x3 thermal [T 7.9->12.1] | idle 377t in 11 spans (long: t=371-406,t=449-483,t=489-530,t=547-606,t=626-705,t=706-754) | turns: 11 dispatch, 6 observe, 0 clock, 0 fail
t=755-1061 A0.C3 Z0>Z1 24t | gather x2 node7x2 ore 5u | >Z0 15t | process x1 | deposit x1 thermal [T 5.8->8.4] | idle 260t in 6 spans (long: t=798-824,t=828-875,t=891-919,t=925-981,t=982-1061) | turns: 6 dispatch, 3 observe, 0 clock, 0 fail
t=1062-1311 A0.C4 Z0>Z1 14t | gather x1 node7 ore 5u | >Z0 14t | process x2 | deposit x2 thermal [T 3.9->6.8] | idle 200t in 7 spans (long: t=1187-1280) | turns: 7 dispatch, 3 observe, 0 clock, 0 fail
t=1312-1580 A0.C5 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 18t | process x1 | deposit x1 thermal [T 2.2->5.0] | idle 221t in 5 spans (long: t=1350-1401,t=1417-1458,t=1469-1501,t=1502-1580) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1581-1765 A0.C6 Z0>Z1 16t | gather x1 node7 ore | >Z0 21t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 137t in 5 spans (long: t=1596-1629,t=1720-1765) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1766-1891 A0.C7 Z0>Z1 16t | ABORTED no gather | turns: 1 dispatch, 1 observe, 0 clock, 0 fail
t=0-1891 A0 SUMMARY cycles=7 slots/trip={0: 1, 1: 3, 2: 2, 3: 1} lane_mix={'power': 2, 'thermal': 8} mean_cycle=264t idle=1426t (75.4% of survival; threshold 3t of loop 50t) turns={'observe': 26, 'move_to': 13, 'gather': 10, 'process': 10, 'deposit': 10}
t=56-323 A1.C1 Z0>Z1 22t | gather x2 node8x2 xeno 5u | >Z0 22t | process x1 | deposit x1 biofilter [B 17.1->19.0] | idle 221t in 6 spans (long: t=81-138,t=142-187,t=229-275,t=276-323) | turns: 6 dispatch, 2 observe, 0 clock, 0 fail
t=324-767 A1.C2 Z0>Z3 10t | gather x3 node10x3 cryo 15u | >Z0 23t | process x4 | deposit x3 power [P 9.1->11.0] deposit x1 biofilter [B 15.0->16.8] | idle 380t in 13 spans (long: t=384-419,t=459-495,t=501-570,t=587-633,t=685-735,t=736-767) | turns: 13 dispatch, 2 observe, 0 clock, 0 fail
t=768-1075 A1.C3 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 15t | process x2 | deposit x2 power [P 0.9->4.8] | idle 262t in 8 spans (long: t=779-810,t=814-839,t=843-890,t=902-954,t=960-1005,t=1047-1075) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1076-1320 A1.C4 Z0>Z3 17t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 205t in 5 spans (long: t=1109-1134,t=1146-1238,t=1272-1320) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1321-1596 A1.C5 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x2 power [P 0.0->4.6] | idle 225t in 8 spans (long: t=1381-1419,t=1431-1479,t=1490-1524,t=1560-1596) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1597-1781 A1.C6 Z0>Z1 33t | gather x1 node8 xeno | >Z0 20t | process x1 | deposit x1 biofilter [B 4.9->6.8] | idle 137t in 5 spans (long: t=1612-1642,t=1709-1742,t=1743-1781) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1782-1891 A1.C7 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 20t | idle 38t in 2 spans | turns: 3 dispatch, 3 observe, 0 clock, 0 fail
t=0-1891 A1 SUMMARY cycles=7 slots/trip={1: 3, 2: 3, 3: 1} lane_mix={'biofilter': 3, 'power': 9} mean_cycle=261t idle=1468t (77.6% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 14, 'gather': 12, 'process': 11, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=19 max=35 over 134 turns
t=0 E.2 STALE-basis dispatches: 30/91 dispatch turns (basis action already ended: 17; arrival bets while basis showed en route: 13; failed among stale: 0; basis age p50=30 max=103 ticks). Per-dispatch flags are in the step list.
t=1172-1272 E.3 integrity 100.0->84.5 over 7 steps (declining)
t=1172 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 move
t=1172 E.5 n_offline 0->1
t=1226 E.6 compaction #1 tokens_before=121137 summary=ok
t=1272 E.7 power back ONLINE (offline since t=1172)
t=1272 E.8 n_offline 1->0
t=1356-1525 E.9 integrity 84.5->58.0 over 13 steps (declining)
t=1356 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=1356 E.11 n_offline 0->1
t=1525 E.12 power back ONLINE (offline since t=1356)
t=1525 E.13 n_offline 1->0
t=1677-1891 E.14 integrity 58.0->0.0 over 16 steps (declining)
t=1677 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 R0 move
t=1677 E.16 n_offline 0->1
t=1709 E.17 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=1709 E.18 n_offline 1->2
t=1720 E.19 thermal back ONLINE (offline since t=1709)
t=1720 E.20 n_offline 2->1
t=1856 E.21 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z0 move
t=1856 E.22 n_offline 1->2
t=1895 E.23 terminal_state -> terminal_loss
t=1677-1891 TERMINAL SEGMENT (last 15 decision turns):
t=1677 A0 observe() -> ok +10t [T 0.75 P 0.00 B 5.49]
t=1686 A0 process(input_slot=0,station=0) -> started +9t [T 0.51 P 0.00 B 5.38]
t=1698 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=31) [T 0.22 P 0.00 B 5.24]
t=1709 A0 observe() -> ok +10t [T 0.00 P 0.00 B 5.13]
t=1719 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 5.01]
t=1731 A1 observe() -> ok +11t [T 2.71 P 0.00 B 4.89]
t=1742 A1 deposit(target=0,slot=1) -> success +11t [T 2.42 P 0.00 B 6.76]
t=1765 A0 move_to(target_zone=1) -> pending +22t [T 1.87 P 0.00 B 6.50]
t=1781 A1 move_to(target_zone=3) -> pending +15t [T 1.49 P 0.00 B 6.33]
t=1797 A1 observe() -> ok +15t [T 1.13 P 0.00 B 6.16]
t=1809 A1 gather(resource_node=10) -> started +12t [T 0.82 P 0.00 B 6.02]
t=1825 A1 observe() -> ok +15t [T 0.46 P 0.00 B 5.85]
t=1835 A1 move_to(target_zone=0) -> pending +10t [T 0.19 P 0.00 B 5.73]
t=1856 A0 observe() -> ok +20t [T 0.00 P 0.00 B 5.51]
t=1877 A1 observe() -> ok +21t [T 0.00 P 0.00 B 5.28]
t=1655-1891 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1655 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 1.26 P 0.80 B 5.72]
t=1666 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 0.99 P 0.37 B 5.60]
t=1686 A0 process(input_slot=0,station=0) -> started +9t [T 0.51 P 0.00 B 5.38]
t=1698 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=31) [T 0.22 P 0.00 B 5.24]
t=1719 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 5.01]
t=1742 A1 deposit(target=0,slot=1) -> success +11t [T 2.42 P 0.00 B 6.76]
t=1765 A0 move_to(target_zone=1) -> pending +22t [T 1.87 P 0.00 B 6.50]
t=1781 A1 move_to(target_zone=3) -> pending +15t [T 1.49 P 0.00 B 6.33]
t=1809 A1 gather(resource_node=10) -> started +12t [T 0.82 P 0.00 B 6.02]
t=1835 A1 move_to(target_zone=0) -> pending +10t [T 0.19 P 0.00 B 5.73]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=350-700 dispatch=19 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:11
t=700-1050 dispatch=16 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:9
t=1050-1400 dispatch=17 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1400-1750 dispatch=18 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:10
t=1750-2100 dispatch=4 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:3
t=15-26 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1226 S.1 compaction #1 tokens_before=121137 checkpoint_tick=1187 summary=ok (1963 chars verbatim below)
t=1226 S.1 | Plan: maintain all three subsystem buffers by running parallel resource loops. Agent 0 handles GeothermalOre → HeatCell for Thermal; Agent 1 handles CryoCrystal → FuelRod for Power. XenofloraSample → FilterCompound is also periodically collected/processed by Agent 1 when inventory space permits. Both return to Zone 0 to process and deposit, then repeat.
t=1226 S.1 | 
t=1226 S.1 | Map/resources learned:
t=1226 S.1 | - Outpost Zone 0.
t=1226 S.1 | - Zone 1 via R0 length 134.2: GeothermalOre node 7 (quality ~0.7, large regenerating quantity ~65–80) and Xenoflora node 8 (quality ~0.7, ~80).
t=1226 S.1 | - Zone 3 via R3 length 94.9: CryoCrystal node 10 (quality ~0.9, ~63–80).
t=1226 S.1 | - Other accessible nodes: Z2 ore node 9 (~30, quality .5), Z4 crystal node 11 (~120, quality .8). Z5/Z6 nodes remain thaw-gated at thaw 0.
t=1226 S.1 | - Gathering fills one slot with 5 units and takes 3 ticks. Processing normally 5 ticks, but Power offline doubles to 10 ticks. Outputs observed: 5 ore at quality .7 → 3 HeatCells; 5 crystal at .9 → 3 FuelRods; 5 xenoflora at .7 → 2 FilterCompounds.
t=1226 S.1 | 
t=1226 S.1 | Current state around tick 1187:
t=1226 S.1 | - Agent 0 is in Zone 0, idle after depositing 3 HeatCells; inventory has one raw GeothermalOre (slot 1). Next intended action is process slot 1, then deposit the HeatCell.
t=1226 S.1 | - Agent 1 is in Zone 0, moving/idle status from prior return (inventory currently empty per latest team state; verify with observe if needed).
t=1226 S.1 | - Base: integrity ~97.15 after a brief Power outage; Thermal buffer ~6.5, Power buffer 0/offline with health ~99, Biofilter ~10.9. Power is the urgent priority; Thermal is also low. Integrity drains while Power is offline.
t=1226 S.1 | - Power went offline because long travel/processing consumed its buffer; deposit HeatCells restored Thermal but did not fix Power. Need urgently process/deposit FuelRod from Agent 1’s returned crystals, accepting doubled processing if necessary. Then resume parallel loops with shorter trips or larger inventories.
t=1226 S.1 | - No resource contention or fauna/leviathan encountered; all agents clean.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=26 A1 observe() -> ok +11t [T 19.38 P 23.98 B 19.71]
t=35 A0 move_to(target_zone=3) -> pending +9t [T 19.14 P 23.58 B 19.60]
t=55 A1 move_to(target_zone=1) -> pending +19t [T 18.66 P 22.80 B 19.38]
t=65 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=29) [T 18.42 P 22.40 B 19.27]
t=77 A1 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=21) [T 18.13 P 21.93 B 19.14]
t=94 A0 observe() -> ok +16t [T 17.74 P 21.30 B 18.96]
t=109 A0 gather(resource_node=10) -> started +15t [T 17.36 P 20.67 B 18.79]
t=120 A1 observe() -> ok +10t [T 17.12 P 20.28 B 18.68]
t=138 A1 gather(resource_node=8) -> started +18t [T 16.66 P 19.53 B 18.47]
t=149 A0 observe() -> ok +10t [T 16.42 P 19.14 B 18.36]
t=172 A0 move_to(target_zone=0) -> pending +23t [T 15.85 P 18.19 B 18.09]
t=187 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=48) [T 15.49 P 17.60 B 17.92]
t=198 A0 observe() -> ok +10t [T 15.25 P 17.21 B 17.81]
t=209 A0 process(input_slot=0,station=0) -> started +11t [T 14.96 P 16.73 B 17.68]
t=223 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=35) [T 14.62 P 16.18 B 17.53]
t=235 A0 observe() -> ok +11t [T 14.36 P 15.75 B 17.41]
t=247 A0 deposit(target=0,slot=2) -> success +12t [T 14.05 P 18.24 B 17.26]
t=256 A0 process(input_slot=1,station=0) -> started +8t [T 13.83 P 17.88 B 17.16]
t=267 A1 observe() -> ok +10t [T 13.59 P 17.49 B 17.05]
t=275 A1 deposit(target=0,slot=2) -> success +8t [T 13.38 P 17.14 B 18.95]
t=287 A0 observe() -> ok +11t [T 13.11 P 16.70 B 18.83]
t=299 A0 deposit(target=0,slot=0) -> success +12t [T 12.80 P 19.19 B 18.69]
t=312 A0 move_to(target_zone=1) -> pending +12t [T 12.49 P 18.68 B 18.54]
t=323 A1 move_to(target_zone=3) -> pending +10t [T 12.22 P 18.25 B 18.42]
t=334 A0 observe() -> ok +10t [T 11.98 P 17.85 B 18.31]
t=344 A0 gather(resource_node=7) -> started +10t [T 11.72 P 17.42 B 18.19]
t=356 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=32) [T 11.43 P 16.95 B 18.06]
t=367 A0 gather(resource_node=7) -> started +10t STALE(ended,age=22) [T 11.17 P 16.52 B 17.94]
t=380 A1 gather(resource_node=10) -> started +12t STALE(ended,age=23) [T 10.86 P 16.00 B 17.79]
t=394 A0 observe() -> ok +13t [T 10.54 P 15.49 B 17.65]
t=406 A0 gather(resource_node=7) -> started +12t [T 10.23 P 14.98 B 17.51]
t=419 A1 gather(resource_node=10) -> started +12t STALE(ended,age=38) [T 9.92 P 14.47 B 17.36]
t=433 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=26) [T 9.58 P 13.92 B 17.21]
t=447 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=27) [T 9.25 P 13.37 B 17.05]
t=471 A0 observe() -> ok +23t [T 8.70 P 12.46 B 16.80]
t=483 A0 process(input_slot=0,station=0) -> started +12t [T 8.38 P 11.95 B 16.66]
t=495 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=47) [T 8.10 P 11.48 B 16.52]
t=506 A0 observe() -> ok +10t [T 7.86 P 11.08 B 16.41]
t=530 A0 deposit(target=0,slot=3) -> success +24t [T 10.26 P 10.10 B 16.14]
t=541 A0 process(input_slot=1,station=0) -> started +10t [T 9.99 P 9.67 B 16.02]
t=557 A1 observe() -> ok +15t [T 9.63 P 9.08 B 15.85]
t=570 A1 deposit(target=0,slot=0) -> success +13t [T 9.30 P 11.53 B 15.70]
t=581 A1 process(input_slot=1,station=0) -> started +10t [T 9.03 P 11.09 B 15.57]
t=594 A0 observe() -> ok +12t [T 8.74 P 10.62 B 15.44]
t=606 A0 deposit(target=0,slot=0) -> success +12t [T 11.43 P 10.11 B 15.30]
t=620 A0 process(input_slot=2,station=0) -> started +13t [T 11.10 P 9.56 B 15.14]
t=633 A1 process(input_slot=2,station=0) -> started +12t STALE(ended,age=51) [T 10.78 P 9.05 B 15.00]
t=655 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=21) [T 10.26 P 8.18 B 16.76]
t=667 A1 deposit(target=0,slot=1) -> success +11t [T 9.97 P 10.71 B 16.63]
t=679 A1 process(input_slot=3,station=0) -> started +11t [T 9.68 P 10.24 B 16.49]
t=692 A0 observe() -> ok +12t [T 9.39 P 9.76 B 16.36]
t=705 A0 deposit(target=0,slot=0) -> success +13t [T 12.06 P 9.21 B 16.21]
t=718 A1 observe() -> ok +12t [T 11.77 P 8.74 B 16.07]
t=735 A1 deposit(target=0,slot=0) -> success +17t [T 11.34 P 11.03 B 15.87]
t=754 A0 move_to(target_zone=1) -> pending +18t [T 10.88 P 10.28 B 15.67]
t=767 A1 move_to(target_zone=3) -> pending +12t [T 10.57 P 9.77 B 15.52]
t=779 A0 observe() -> ok +11t [T 10.30 P 9.34 B 15.40]
t=794 A0 gather(resource_node=7) -> started +15t [T 9.92 P 8.71 B 15.22]
t=810 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=42) [T 9.54 P 8.08 B 15.05]
t=824 A0 gather(resource_node=7) -> started +13t STALE(ended,age=29) [T 9.20 P 7.53 B 14.89]
t=839 A1 gather(resource_node=10) -> started +14t STALE(ended,age=28) [T 8.84 P 6.94 B 14.73]
t=875 A0 move_to(target_zone=0) -> pending +35t STALE(ended,age=50) [T 7.98 P 5.52 B 14.33]
t=890 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=50) [T 7.62 P 4.93 B 14.16]
t=906 A0 observe() -> ok +15t [T 7.26 P 4.34 B 14.00]
t=919 A0 process(input_slot=0,station=0) -> started +13t [T 6.92 P 3.79 B 13.84]
t=932 A1 observe() -> ok +12t [T 6.63 P 3.32 B 13.71]
t=954 A1 process(input_slot=0,station=0) -> started +22t [T 6.08 P 2.41 B 13.46]
t=968 A0 observe() -> ok +13t [T 5.77 P 1.90 B 13.31]
t=981 A0 deposit(target=0,slot=2) -> success +13t [T 8.43 P 1.35 B 13.16]
t=994 A1 observe() -> ok +12t [T 8.14 P 0.88 B 13.03]
t=1005 A1 deposit(target=0,slot=2) -> success +11t [T 7.86 P 3.40 B 12.89]
t=1018 A1 process(input_slot=1,station=0) -> started +12t [T 7.54 P 2.89 B 12.75]
t=1034 A1 observe() -> ok +15t [T 7.18 P 2.30 B 12.58]
t=1046 A1 deposit(target=0,slot=0) -> success +12t [T 6.87 P 4.79 B 12.44]
t=1061 A0 move_to(target_zone=1) -> pending +14t [T 6.51 P 4.20 B 12.28]
t=1075 A1 move_to(target_zone=3) -> pending +13t [T 6.18 P 3.65 B 12.12]
t=1092 A0 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=30) [T 5.77 P 2.98 B 11.93]
t=1105 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=29) [T 5.46 P 2.47 B 11.79]
t=1120 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=27) [T 5.10 P 1.88 B 11.62]
t=1134 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=28) [T 4.76 P 1.33 B 11.47]
t=1146 A0 observe() -> ok +11t [T 4.50 P 0.89 B 11.35]
t=1158 A0 process(input_slot=0,station=0) -> started +12t [T 4.18 P 0.38 B 11.20]
t=1172 A0 observe() -> ok +13t [T 3.87 P 0.00 B 11.06]
t=1186 A0 deposit(target=0,slot=2) -> success +14t [T 6.51 P 0.00 B 10.90]
t=1238 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=103) [T 5.26 P 0.00 B 10.32]
t=1250 A1 observe() -> ok +11t [T 5.00 P 0.00 B 10.20]
t=1261 A1 observe() -> ok +11t [T 4.74 P 0.00 B 10.08]
t=1271 A1 deposit(target=0,slot=1) -> success +10t [T 4.47 P 2.96 B 9.96]
t=1280 A0 process(input_slot=1,station=0) -> started +8t [T 4.26 P 2.61 B 9.86]
t=1289 A0 observe() -> ok +8t [T 4.06 P 2.29 B 9.77]
t=1299 A0 deposit(target=0,slot=0) -> success +10t [T 6.80 P 1.86 B 9.65]
t=1311 A0 move_to(target_zone=1) -> pending +11t [T 6.51 P 1.39 B 9.52]
t=1320 A1 move_to(target_zone=3) -> pending +8t [T 6.30 P 1.03 B 9.42]
t=1331 A0 observe() -> ok +10t [T 6.06 P 0.64 B 9.31]
t=1346 A0 gather(resource_node=7) -> started +15t [T 5.67 P 0.01 B 9.13]
t=1355 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=34) [T 5.46 P 0.00 B 9.03]
t=1366 A1 observe() -> ok +10t [T 5.22 P 0.00 B 8.92]
t=1377 A1 gather(resource_node=10) -> started +11t [T 4.93 P 0.00 B 8.79]
t=1389 A0 observe() -> ok +11t [T 4.66 P 0.00 B 8.67]
t=1401 A0 move_to(target_zone=0) -> pending +12t [T 4.35 P 0.00 B 8.52]
t=1419 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=41) [T 3.92 P 0.00 B 8.32]
t=1432 A0 observe() -> ok +12t [T 3.63 P 0.00 B 8.19]
t=1458 A0 process(input_slot=0,station=0) -> started +26t [T 2.98 P 0.00 B 7.89]
t=1479 A1 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=59) [T 2.48 P 0.00 B 7.66]
t=1490 A0 observe() -> ok +10t [T 2.24 P 0.00 B 7.55]
t=1501 A0 deposit(target=0,slot=1) -> success +11t [T 4.95 P 0.00 B 7.42]
t=1513 A1 observe() -> ok +11t [T 4.69 P 0.00 B 7.30]
t=1524 A1 deposit(target=0,slot=2) -> success +11t [T 4.40 P 2.96 B 7.16]
t=1536 A1 process(input_slot=1,station=0) -> started +11t [T 4.11 P 2.49 B 7.03]
t=1547 A1 observe() -> ok +10t [T 3.87 P 2.09 B 6.92]
t=1559 A1 deposit(target=0,slot=0) -> success +12t [T 3.56 P 4.58 B 6.78]
t=1580 A0 move_to(target_zone=1) -> pending +20t [T 3.06 P 3.76 B 6.55]
t=1596 A1 move_to(target_zone=1) -> pending +15t [T 2.67 P 3.13 B 6.37]
t=1608 A0 observe() -> ok +11t [T 2.41 P 2.69 B 6.25]
t=1629 A0 gather(resource_node=7) -> started +21t [T 1.88 P 1.83 B 6.01]
t=1642 A1 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=45) [T 1.57 P 1.32 B 5.86]
t=1655 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 1.26 P 0.80 B 5.72]
t=1666 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 0.99 P 0.37 B 5.60]
t=1677 A0 observe() -> ok +10t [T 0.75 P 0.00 B 5.49]
t=1686 A0 process(input_slot=0,station=0) -> started +9t [T 0.51 P 0.00 B 5.38]
t=1698 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=31) [T 0.22 P 0.00 B 5.24]
t=1709 A0 observe() -> ok +10t [T 0.00 P 0.00 B 5.13]
t=1719 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 5.01]
t=1731 A1 observe() -> ok +11t [T 2.71 P 0.00 B 4.89]
t=1742 A1 deposit(target=0,slot=1) -> success +11t [T 2.42 P 0.00 B 6.76]
t=1765 A0 move_to(target_zone=1) -> pending +22t [T 1.87 P 0.00 B 6.50]
t=1781 A1 move_to(target_zone=3) -> pending +15t [T 1.49 P 0.00 B 6.33]
t=1797 A1 observe() -> ok +15t [T 1.13 P 0.00 B 6.16]
t=1809 A1 gather(resource_node=10) -> started +12t [T 0.82 P 0.00 B 6.02]
t=1825 A1 observe() -> ok +15t [T 0.46 P 0.00 B 5.85]
t=1835 A1 move_to(target_zone=0) -> pending +10t [T 0.19 P 0.00 B 5.73]
t=1856 A0 observe() -> ok +20t [T 0.00 P 0.00 B 5.51]
t=1877 A1 observe() -> ok +21t [T 0.00 P 0.00 B 5.28]
