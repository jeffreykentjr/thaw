## H. HEADER
t=0-1854 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s216_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=216
t=0-1854 outcome=loss survival=1854/3500 realized_gap=22.07 cv=0.58 turns: decision=137 dispatch=83 dispatch_all=83 observe=54 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1854 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=18/18/18/18 cost_usd=0.240 censored=False infra_excluded=False
t=0-1854 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1854 digest_version=1.1 est_tokens=5583 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=342 10% T=20.8/30 P=17.5/30 B=16.2/30 I=100.0
t=699 20% T=18.2/30 P=6.5/30 B=12.3/30 I=100.0
t=1044 30% T=15.9/30 P=0.0/30(OFF) B=8.5/30 I=84.4
t=1399 40% T=7.4/30 P=1.9/30 B=6.6/30 I=46.7
t=1747 50% T=2.1/30 P=0.0/30(OFF) B=4.7/30 I=13.1
t=1399 thermal first < 25% of max (7.42/30)
t=1726 thermal first < 10% of max (2.58/30)
t=598 power first < 25% of max (7.46/30)
t=889 power first < 10% of max (2.01/30)
t=1144 biofilter first < 25% of max (7.37/30)
t=1726 biofilter first < 10% of max (2.95/30)
t=1840-1854 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=948-1106 power OFFLINE 158t | at onset: A0 Z0 process:started, A1 Z0 move
t=1207-1372 power OFFLINE 165t | at onset: A0 Z1 gather, A1 Z3 move:success
t=1455-1561 power OFFLINE 106t | at onset: A0 R0 move, A1 Z3 gather:success
t=1644-1761 power OFFLINE 117t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1840-1854 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=948 integrity first < 100 (98.80)
t=1854 integrity floor 0.00
t=1854 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=30-341 A0.C1 Z0>Z1 14t | gather x3 node7x3 ore 10u | >Z0 17t | process x3 | deposit x3 thermal [T 15.1->21.1] | idle 248t in 11 spans (long: t=82-122,t=179-213,t=230-264,t=292-328) | turns: 11 dispatch, 6 observe, 0 clock, 0 fail
t=342-765 A0.C2 Z0>Z1 21t | gather x3 node7x3 ore 10u | >Z0 35t | process x3 | deposit x3 thermal [T 15.7->20.1] | idle 359t in 11 spans (long: t=376-420,t=424-457,t=485-524,t=530-575,t=594-626,t=627-686,t=692-744) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=766-1143 A0.C3 Z0>Z1 23t | gather x1 node7 ore | >Z0 28t | process x1 | deposit x1 thermal [T 13.8->16.3] | idle 330t in 5 spans (long: t=804-860,t=876-947,t=958-1028,t=1029-1143) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1144-1389 A0.C4 Z0>Z1 14t | gather x1 node8 xeno 5u | >Z0 16t | process x1 | deposit x1 biofilter [B 5.3->7.2] | idle 199t in 5 spans (long: t=1176-1282,t=1343-1389) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1390-1576 A0.C5 Z0>Z1 19t | gather x1 node7 ore | >Z0 16t | process x1 | deposit x1 thermal [T 4.8->7.0] | idle 139t in 5 spans (long: t=1421-1446,t=1491-1541,t=1542-1576) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1577-1775 A0.C6 Z0>Z1 21t | gather x1 node8 xeno | >Z0 21t | process x1 | deposit x1 biofilter [B 2.9->4.8] | idle 151t in 5 spans (long: t=1610-1643,t=1659-1684,t=1695-1735,t=1736-1775) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1776-1854 A0.C7 Z0>Z1 22t | gather x2 node7x2 ore 5u | >Z0 ?t | idle 40t in 3 spans | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1854 A0 SUMMARY cycles=7 slots/trip={1: 4, 2: 1, 3: 2} lane_mix={'thermal': 10, 'biofilter': 2} mean_cycle=260t idle=1466t (79.1% of survival; threshold 3t of loop 50t) turns={'observe': 29, 'move_to': 14, 'gather': 12, 'process': 10, 'deposit': 10}
t=36-352 A1.C1 Z0>Z3 16t | gather x2 node10x2 cryo 10u | >Z0 18t | process x2 | deposit x2 power [P 15.7->18.9] | idle 271t in 8 spans (long: t=66-109,t=113-155,t=167-193,t=199-244,t=245-277,t=307-352) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=353-776 A1.C2 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 7.5->8.7] | idle 378t in 8 spans (long: t=364-391,t=395-436,t=440-504,t=516-546,t=552-607,t=608-650,t=656-718,t=719-776) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=777-1128 A1.C3 Z0>Z3 12t | gather x1 node10 cryo | >Z0 31t | process x1 | deposit x1 power [P 0.0->3.0] | idle 312t in 5 spans (long: t=788-830,t=834-888,t=900-1059,t=1070-1105) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1129-1398 A1.C4 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 230t in 5 spans (long: t=1140-1253,t=1257-1298,t=1338-1371,t=1372-1398) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1399-1587 A1.C5 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 149t in 5 spans (long: t=1508-1560,t=1561-1587) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1588-1786 A1.C6 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 159t in 5 spans (long: t=1599-1629,t=1633-1664,t=1676-1706,t=1717-1760,t=1761-1786) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1787-1854 A1.C7 Z0>Z3 11t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1854 A1 SUMMARY cycles=7 slots/trip={0: 1, 1: 4, 2: 2} lane_mix={'power': 8} mean_cycle=259t idle=1499t (80.9% of survival; threshold 3t of loop 50t) turns={'observe': 25, 'move_to': 13, 'gather': 8, 'process': 8, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=10 p90=20 max=35 over 137 turns
t=0 E.2 STALE-basis dispatches: 16/83 dispatch turns (basis action already ended: 11; arrival bets while basis showed en route: 5; failed among stale: 0; basis age p50=34 max=67 ticks). Per-dispatch flags are in the step list.
t=948-1106 E.3 integrity 100.0->75.2 over 9 steps (declining)
t=948 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=948 E.5 n_offline 0->1
t=1106 E.6 power back ONLINE (offline since t=948)
t=1106 E.7 n_offline 1->0
t=1207-1372 E.8 integrity 75.2->46.7 over 14 steps (declining)
t=1207 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 move:success
t=1207 E.10 n_offline 0->1
t=1246 E.11 compaction #1 tokens_before=120575 summary=ok
t=1372 E.12 power back ONLINE (offline since t=1207)
t=1372 E.13 n_offline 1->0
t=1455-1561 E.14 integrity 46.7->29.8 over 9 steps (declining)
t=1455 E.15 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z3 gather:success
t=1455 E.16 n_offline 0->1
t=1561 E.17 power back ONLINE (offline since t=1455)
t=1561 E.18 n_offline 1->0
t=1644-1761 E.19 integrity 29.8->11.2 over 11 steps (declining)
t=1644 E.20 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1644 E.21 n_offline 0->1
t=1761 E.22 power back ONLINE (offline since t=1644)
t=1761 E.23 n_offline 1->0
t=1840-1854 E.24 integrity 11.2->0.0 over 3 steps (declining)
t=1840 E.25 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=1840 E.26 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 move
t=1840 E.27 n_offline 0->2
t=1860 E.28 terminal_state -> terminal_loss
t=1676-1854 TERMINAL SEGMENT (last 15 decision turns):
t=1676 A0 observe() -> ok +11t [T 3.78 P 0.00 B 3.50]
t=1684 A0 process(input_slot=0,station=0) -> started +8t [T 3.56 P 0.00 B 3.40]
t=1697 A1 observe() -> ok +12t [T 3.27 P 0.00 B 3.27]
t=1706 A1 process(input_slot=0,station=0) -> started +9t [T 3.03 P 0.00 B 3.15]
t=1726 A0 observe() -> ok +19t [T 2.58 P 0.00 B 2.95]
t=1735 A0 deposit(target=0,slot=1) -> success +9t [T 2.34 P 0.00 B 4.83]
t=1747 A1 observe() -> ok +11t [T 2.07 P 0.00 B 4.71]
t=1760 A1 deposit(target=0,slot=1) -> success +13t [T 1.74 P 2.96 B 4.56]
t=1775 A0 move_to(target_zone=1) -> pending +14t [T 1.38 P 2.37 B 4.39]
t=1786 A1 move_to(target_zone=3) -> pending +10t [T 1.11 P 1.94 B 4.27]
t=1798 A0 observe() -> ok +11t [T 0.85 P 1.50 B 4.15]
t=1807 A0 gather(resource_node=7) -> started +9t [T 0.61 P 1.11 B 4.04]
t=1827 A0 gather(resource_node=7) -> started +19t STALE(ended,age=19) [T 0.13 P 0.32 B 3.82]
t=1839 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.00 B 3.69]
t=1851 A0 observe() -> ok +11t [T 0.00 P 0.00 B 3.57]
t=1664-1854 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1664 A1 move_to(target_zone=0) -> pending +9t [T 4.04 P 0.00 B 3.62]
t=1684 A0 process(input_slot=0,station=0) -> started +8t [T 3.56 P 0.00 B 3.40]
t=1706 A1 process(input_slot=0,station=0) -> started +9t [T 3.03 P 0.00 B 3.15]
t=1735 A0 deposit(target=0,slot=1) -> success +9t [T 2.34 P 0.00 B 4.83]
t=1760 A1 deposit(target=0,slot=1) -> success +13t [T 1.74 P 2.96 B 4.56]
t=1775 A0 move_to(target_zone=1) -> pending +14t [T 1.38 P 2.37 B 4.39]
t=1786 A1 move_to(target_zone=3) -> pending +10t [T 1.11 P 1.94 B 4.27]
t=1807 A0 gather(resource_node=7) -> started +9t [T 0.61 P 1.11 B 4.04]
t=1827 A0 gather(resource_node=7) -> started +19t STALE(ended,age=19) [T 0.13 P 0.32 B 3.82]
t=1839 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.00 B 3.69]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:8
t=350-700 dispatch=16 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=700-1050 dispatch=10 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:4
t=1050-1400 dispatch=14 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=1400-1750 dispatch=17 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1750-2100 dispatch=6 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=15-20 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1246 S.1 compaction #1 tokens_before=120575 checkpoint_tick=1207 summary=ok (2344 chars verbatim below)
t=1246 S.1 | Plan: maintain all subsystem buffers by running parallel resource loops, prioritizing Power (shortest runway), then Thermal and Biofilter. Agents gather remotely, return to Zone 0, process and deposit goods. Avoid unnecessary observations because replay latency advances time.
t=1246 S.1 | 
t=1246 S.1 | Roles:
t=1246 S.1 | - Agent 0: primarily GeothermalOre from Z1 (node 7) for HeatCells; recently switched to XenofloraSample (node 8) for FilterCompound. Current task is an in-progress gather at Z1 (likely node 8), inventory should contain one XenofloraSample when complete.
t=1246 S.1 | - Agent 1: CryoCrystal from Z3 (node 10) for FuelRods. Currently in Z3, idle and ready to gather node 10; no inventory yet.
t=1246 S.1 | 
t=1246 S.1 | Map/resources learned:
t=1246 S.1 | - Outpost Z0.
t=1246 S.1 | - Z1 via R0 length 134.2: GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7, large regenerating quantities (~60–80).
t=1246 S.1 | - Z3 via R3 length 94.9: CryoCrystal node 10, always accessible, quality ~0.9, ~75–80 quantity.
t=1246 S.1 | - Z2 has lower-quality ore node 9; Z4 has crystal node 11; Z5 resources gated at thaw 0.5; Z6 ore gated at thaw 0.5. All zones currently thaw=0.
t=1246 S.1 | - No contention or fauna/leviathan encountered.
t=1246 S.1 | 
t=1246 S.1 | Problems:
t=1246 S.1 | - Processing takes 5 ticks online but 10 ticks when Power is offline.
t=1246 S.1 | - Power buffer repeatedly fell to zero due to long travel/processing loop. It is currently offline: buffer 0, health ~90.45, causing integrity to fall; integrity is ~71.35. Thermal ~12.0, Biofilter ~6.67; both online but declining.
t=1246 S.1 | - Previous loads were 3 gathers per agent, producing 3 goods each batch. Deposits successfully restored Thermal and Power temporarily. Agent 0’s current Xenoflora switch is intended to restore Biofilter while Agent 1 resumes Power supply.
t=1246 S.1 | - At least one raw unit was lost/processed state ambiguity due to long latency, so always observe before issuing a new command to avoid replacing an in-flight action.
t=1246 S.1 | 
t=1246 S.1 | Next:
t=1246 S.1 | 1. Observe Agent 0 after its current gather completes; return it to Z0 with Xenoflora (possibly gather a second slot only if runway permits).
t=1246 S.1 | 2. Command Agent 1 to gather CryoCrystal node 10, ideally 2 slots, then return Z0.
t=1246 S.1 | 3. Process/deposit FuelRods immediately to recover Power, even with doubled 10-tick processing; deposit FilterCompound next to restore Biofilter and stop integrity cascade.
t=1246 S.1 | 4. Continue alternating shorter loops, keeping agents near Z0 when buffers are low.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=20 A1 observe() -> ok +5t [T 19.52 P 24.21 B 19.78]
t=29 A0 move_to(target_zone=1) -> pending +9t [T 19.28 P 23.82 B 19.67]
t=35 A1 move_to(target_zone=3) -> pending +5t [T 19.14 P 23.58 B 19.60]
t=44 A0 observe() -> ok +8t [T 18.94 P 23.27 B 19.51]
t=51 A0 gather(resource_node=7) -> started +7t [T 18.75 P 22.95 B 19.43]
t=62 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=26) [T 18.49 P 22.52 B 19.30]
t=71 A0 observe() -> ok +8t [T 18.30 P 22.21 B 19.22]
t=78 A0 gather(resource_node=7) -> started +7t [T 18.10 P 21.89 B 19.13]
t=90 A1 observe() -> ok +11t [T 17.84 P 21.46 B 19.01]
t=109 A1 gather(resource_node=10) -> started +19t [T 17.36 P 20.67 B 18.79]
t=122 A0 gather(resource_node=7) -> started +12t STALE(ended,age=43) [T 17.05 P 20.16 B 18.64]
t=132 A1 observe() -> ok +9t [T 16.83 P 19.80 B 18.54]
t=146 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=23) [T 16.47 P 19.21 B 18.38]
t=155 A1 move_to(target_zone=0) -> pending +8t [T 16.26 P 18.86 B 18.28]
t=164 A0 observe() -> ok +8t [T 16.06 P 18.54 B 18.19]
t=173 A0 process(input_slot=0,station=0) -> started +9t [T 15.82 P 18.15 B 18.08]
t=186 A1 observe() -> ok +12t [T 15.54 P 17.68 B 17.95]
t=193 A1 process(input_slot=0,station=0) -> started +7t [T 15.34 P 17.36 B 17.86]
t=203 A0 observe() -> ok +9t [T 15.13 P 17.01 B 17.76]
t=213 A0 deposit(target=0,slot=3) -> success +10t [T 17.86 P 16.58 B 17.64]
t=224 A0 process(input_slot=1,station=0) -> started +10t [T 17.60 P 16.14 B 17.52]
t=236 A1 observe() -> ok +11t [T 17.34 P 15.71 B 17.39]
t=244 A1 deposit(target=0,slot=2) -> success +8t [T 17.12 P 18.36 B 17.30]
t=255 A0 observe() -> ok +10t [T 16.88 P 17.96 B 17.18]
t=264 A0 deposit(target=0,slot=0) -> success +9t [T 19.64 P 17.57 B 17.07]
t=277 A1 process(input_slot=1,station=0) -> started +12t [T 19.33 P 17.06 B 16.93]
t=286 A0 process(input_slot=2,station=0) -> started +8t [T 19.11 P 16.70 B 16.83]
t=297 A1 observe() -> ok +10t [T 18.87 P 16.31 B 16.72]
t=306 A1 deposit(target=0,slot=0) -> success +9t [T 18.63 P 18.92 B 16.61]
t=319 A0 observe() -> ok +12t [T 18.34 P 18.44 B 16.48]
t=328 A0 deposit(target=0,slot=0) -> success +9t [T 21.10 P 18.05 B 16.37]
t=341 A0 move_to(target_zone=1) -> pending +12t [T 20.79 P 17.54 B 16.22]
t=352 A1 move_to(target_zone=3) -> pending +10t [T 20.53 P 17.11 B 16.10]
t=363 A0 observe() -> ok +10t [T 20.29 P 16.71 B 15.99]
t=372 A0 gather(resource_node=7) -> started +9t [T 20.05 P 16.32 B 15.88]
t=391 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=38) [T 19.59 P 15.57 B 15.67]
t=402 A0 observe() -> ok +10t [T 19.35 P 15.18 B 15.56]
t=420 A0 gather(resource_node=7) -> started +18t [T 18.90 P 14.43 B 15.35]
t=436 A1 gather(resource_node=10) -> started +15t STALE(ended,age=44) [T 18.51 P 13.80 B 15.18]
t=447 A0 observe() -> ok +10t [T 18.27 P 13.41 B 15.07]
t=457 A0 gather(resource_node=7) -> started +10t [T 18.01 P 12.97 B 14.94]
t=469 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 17.72 P 12.50 B 14.81]
t=504 A1 move_to(target_zone=0) -> pending +34t STALE(ended,age=67) [T 16.88 P 11.12 B 14.42]
t=515 A0 observe() -> ok +10t [T 16.64 P 10.73 B 14.31]
t=524 A0 process(input_slot=0,station=0) -> started +9t [T 16.40 P 10.34 B 14.20]
t=535 A1 observe() -> ok +10t [T 16.16 P 9.94 B 14.09]
t=546 A1 process(input_slot=0,station=0) -> started +11t [T 15.87 P 9.47 B 13.96]
t=556 A0 observe() -> ok +9t [T 15.66 P 9.12 B 13.86]
t=575 A0 deposit(target=0,slot=3) -> success +19t [T 18.18 P 8.33 B 13.64]
t=588 A0 process(input_slot=1,station=0) -> started +12t [T 17.86 P 7.82 B 13.50]
t=598 A1 observe() -> ok +9t [T 17.65 P 7.46 B 13.40]
t=607 A1 deposit(target=0,slot=2) -> success +9t [T 17.41 P 10.07 B 13.29]
t=617 A0 observe() -> ok +9t [T 17.19 P 9.71 B 13.19]
t=626 A0 deposit(target=0,slot=0) -> success +9t [T 19.95 P 9.32 B 13.08]
t=639 A1 observe() -> ok +12t [T 19.66 P 8.85 B 12.95]
t=650 A1 process(input_slot=1,station=0) -> started +11t [T 19.38 P 8.38 B 12.81]
t=669 A0 observe() -> ok +18t [T 18.94 P 7.67 B 12.61]
t=686 A0 process(input_slot=2,station=0) -> started +17t [T 18.51 P 6.96 B 12.42]
t=699 A1 observe() -> ok +12t [T 18.22 P 6.49 B 12.28]
t=718 A1 deposit(target=0,slot=0) -> success +19t [T 17.74 P 8.70 B 12.06]
t=731 A0 observe() -> ok +12t [T 17.46 P 8.23 B 11.93]
t=744 A0 deposit(target=0,slot=0) -> success +13t [T 20.12 P 7.68 B 11.78]
t=765 A0 move_to(target_zone=1) -> pending +20t [T 19.62 P 6.85 B 11.54]
t=776 A1 move_to(target_zone=3) -> pending +10t [T 19.35 P 6.42 B 11.42]
t=789 A0 observe() -> ok +12t [T 19.06 P 5.94 B 11.29]
t=800 A0 gather(resource_node=7) -> started +11t [T 18.78 P 5.47 B 11.16]
t=830 A1 gather(resource_node=10) -> started +29t STALE(arrival_bet,age=53) [T 18.06 P 4.29 B 10.83]
t=860 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=59) [T 17.34 P 3.11 B 10.49]
t=888 A1 move_to(target_zone=0) -> pending +27t STALE(ended,age=57) [T 16.66 P 2.01 B 10.19]
t=920 A0 observe() -> ok +31t [T 15.92 P 0.79 B 9.84]
t=947 A0 process(input_slot=0,station=0) -> started +27t [T 15.25 P 0.00 B 9.53]
t=983 A1 observe() -> ok +35t [T 14.41 P 0.00 B 9.15]
t=1009 A0 observe() -> ok +26t [T 13.78 P 0.00 B 8.86]
t=1028 A0 deposit(target=0,slot=1) -> success +19t [T 16.30 P 0.00 B 8.64]
t=1044 A1 observe() -> ok +15t [T 15.94 P 0.00 B 8.47]
t=1059 A1 process(input_slot=0,station=0) -> started +15t [T 15.56 P 0.00 B 8.30]
t=1075 A1 observe() -> ok +15t [T 15.20 P 0.00 B 8.13]
t=1089 A1 observe() -> ok +14t [T 14.86 P 0.00 B 7.98]
t=1105 A1 deposit(target=0,slot=1) -> success +16t [T 14.46 P 2.96 B 7.79]
t=1128 A1 move_to(target_zone=3) -> pending +22t [T 13.90 P 2.06 B 7.54]
t=1143 A0 move_to(target_zone=1) -> pending +14t [T 13.54 P 1.46 B 7.37]
t=1158 A0 observe() -> ok +14t [T 13.21 P 0.91 B 7.22]
t=1172 A0 gather(resource_node=8) -> started +14t [T 12.85 P 0.32 B 7.05]
t=1207 A1 observe() -> ok +34t [T 12.03 P 0.00 B 6.67]
t=1253 A1 gather(resource_node=10) -> started +7t [T 10.90 P 0.00 B 6.16]
t=1262 A0 observe() -> ok +8t [T 10.71 P 0.00 B 6.07]
t=1282 A0 move_to(target_zone=0) -> pending +20t [T 10.21 P 0.00 B 5.84]
t=1291 A1 observe() -> ok +8t [T 10.02 P 0.00 B 5.75]
t=1298 A1 move_to(target_zone=0) -> pending +7t [T 9.82 P 0.00 B 5.66]
t=1308 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=25) [T 9.58 P 0.00 B 5.55]
t=1318 A1 observe() -> ok +9t [T 9.37 P 0.00 B 5.45]
t=1327 A1 process(input_slot=0,station=0) -> started +9t [T 9.13 P 0.00 B 5.34]
t=1336 A0 observe() -> ok +8t [T 8.94 P 0.00 B 5.25]
t=1342 A0 deposit(target=0,slot=1) -> success +6t [T 8.77 P 0.00 B 7.17]
t=1351 A1 observe() -> ok +8t [T 8.58 P 0.00 B 7.09]
t=1371 A1 deposit(target=0,slot=1) -> success +20t [T 8.07 P 2.96 B 6.85]
t=1389 A0 move_to(target_zone=1) -> pending +17t [T 7.64 P 2.25 B 6.65]
t=1398 A1 move_to(target_zone=3) -> pending +8t [T 7.42 P 1.90 B 6.56]
t=1409 A0 observe() -> ok +10t [T 7.18 P 1.50 B 6.44]
t=1417 A0 gather(resource_node=7) -> started +8t [T 6.97 P 1.15 B 6.35]
t=1426 A1 observe() -> ok +8t [T 6.78 P 0.84 B 6.26]
t=1434 A1 gather(resource_node=10) -> started +8t [T 6.56 P 0.48 B 6.16]
t=1446 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=28) [T 6.27 P 0.01 B 6.03]
t=1455 A1 observe() -> ok +8t [T 6.08 P 0.00 B 5.94]
t=1462 A1 move_to(target_zone=0) -> pending +7t [T 5.89 P 0.00 B 5.85]
t=1471 A0 observe() -> ok +8t [T 5.70 P 0.00 B 5.76]
t=1480 A0 process(input_slot=0,station=0) -> started +9t [T 5.46 P 0.00 B 5.65]
t=1497 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=34) [T 5.05 P 0.00 B 5.46]
t=1508 A0 observe() -> ok +10t [T 4.81 P 0.00 B 5.35]
t=1541 A0 deposit(target=0,slot=1) -> success +33t [T 6.99 P 0.00 B 4.98]
t=1551 A1 observe() -> ok +9t [T 6.78 P 0.00 B 4.88]
t=1560 A1 deposit(target=0,slot=1) -> success +9t [T 6.54 P 2.96 B 4.77]
t=1576 A0 move_to(target_zone=1) -> pending +15t [T 6.15 P 2.33 B 4.59]
t=1587 A1 move_to(target_zone=3) -> pending +10t [T 5.89 P 1.90 B 4.47]
t=1598 A0 observe() -> ok +10t [T 5.65 P 1.50 B 4.36]
t=1606 A0 gather(resource_node=8) -> started +8t [T 5.43 P 1.15 B 4.26]
t=1614 A1 observe() -> ok +7t [T 5.26 P 0.87 B 4.18]
t=1629 A1 gather(resource_node=10) -> started +15t [T 4.88 P 0.24 B 4.00]
t=1643 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=36) [T 4.54 P 0.00 B 3.85]
t=1655 A1 observe() -> ok +11t [T 4.28 P 0.00 B 3.73]
t=1664 A1 move_to(target_zone=0) -> pending +9t [T 4.04 P 0.00 B 3.62]
t=1676 A0 observe() -> ok +11t [T 3.78 P 0.00 B 3.50]
t=1684 A0 process(input_slot=0,station=0) -> started +8t [T 3.56 P 0.00 B 3.40]
t=1697 A1 observe() -> ok +12t [T 3.27 P 0.00 B 3.27]
t=1706 A1 process(input_slot=0,station=0) -> started +9t [T 3.03 P 0.00 B 3.15]
t=1726 A0 observe() -> ok +19t [T 2.58 P 0.00 B 2.95]
t=1735 A0 deposit(target=0,slot=1) -> success +9t [T 2.34 P 0.00 B 4.83]
t=1747 A1 observe() -> ok +11t [T 2.07 P 0.00 B 4.71]
t=1760 A1 deposit(target=0,slot=1) -> success +13t [T 1.74 P 2.96 B 4.56]
t=1775 A0 move_to(target_zone=1) -> pending +14t [T 1.38 P 2.37 B 4.39]
t=1786 A1 move_to(target_zone=3) -> pending +10t [T 1.11 P 1.94 B 4.27]
t=1798 A0 observe() -> ok +11t [T 0.85 P 1.50 B 4.15]
t=1807 A0 gather(resource_node=7) -> started +9t [T 0.61 P 1.11 B 4.04]
t=1827 A0 gather(resource_node=7) -> started +19t STALE(ended,age=19) [T 0.13 P 0.32 B 3.82]
t=1839 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.00 B 3.69]
t=1851 A0 observe() -> ok +11t [T 0.00 P 0.00 B 3.57]
