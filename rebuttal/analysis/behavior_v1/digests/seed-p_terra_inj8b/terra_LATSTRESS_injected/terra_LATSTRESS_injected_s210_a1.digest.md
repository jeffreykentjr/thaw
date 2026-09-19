## H. HEADER
t=0-2250 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s210_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=210
t=0-2250 outcome=loss survival=2250/3500 realized_gap=17.79 cv=0.42 turns: decision=164 dispatch=124 dispatch_all=124 observe=40 clock=0 get_rules=0 no_tool=0 fail=0
t=0-2250 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=27/29/29/29 cost_usd=3.016 censored=False infra_excluded=False
t=0-2250 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2250 digest_version=1.1 est_tokens=6897 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=338 10% T=14.9/30 P=14.7/30 B=16.3/30 I=100.0
t=690 20% T=9.4/30 P=9.8/30 B=16.4/30 I=100.0
t=1046 30% T=9.9/30 P=7.8/30 B=12.5/30 I=100.0
t=1398 40% T=4.4/30 P=0.9/30 B=10.6/30 I=96.4
t=1746 50% T=2.4/30 P=0.0/30(OFF) B=8.7/30 I=68.5
t=2086 60% T=3.6/30 P=0.0/30(OFF) B=5.0/30 I=18.8
t=771 thermal first < 25% of max (7.50/30)
t=1465 thermal first < 10% of max (2.84/30)
t=761 power first < 25% of max (7.05/30)
t=1169 power first < 10% of max (2.99/30)
t=1869 biofilter first < 25% of max (7.37/30)
t=1855-1988 thermal OFFLINE 133t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 move
t=2246-2250 thermal OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 process:success
t=1255-1269 power OFFLINE 14t | at onset: A0 Z0 process:success, A1 Z0 move
t=1436-1465 power OFFLINE 29t | at onset: A0 Z0 process:started, A1 Z0 move
t=1543-1652 power OFFLINE 109t | at onset: A0 Z3 gather:started, A1 Z0 process
t=1735-1845 power OFFLINE 110t | at onset: A0 Z3 gather:started, A1 Z0 deposit
t=1999-2141 power OFFLINE 142t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z1 gather
t=2222-2250 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 process
t=1255 integrity first < 100 (98.35)
t=2250 integrity floor 0.00
t=2250 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=34-517 A0.C1 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 14.8->17.1] | idle 416t in 14 spans (long: t=68-109,t=134-161,t=227-276,t=291-350,t=366-415,t=437-504) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=518-1029 A0.C2 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 5.7->9.0] | idle 444t in 14 spans (long: t=529-584,t=588-628,t=632-668,t=750-806,t=807-847,t=853-890,t=916-949,t=965-1015) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=1030-1326 A0.C3 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 10t | process x2 | deposit x2 power [P 0.0->4.0] | idle 251t in 8 spans (long: t=1041-1116,t=1120-1168,t=1172-1219,t=1286-1317) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1327-1500 A0.C4 Z0>Z3 20t | gather x1 node10 cryo | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 134t in 5 spans (long: t=1338-1373,t=1409-1435,t=1465-1500) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1501-1677 A0.C5 Z0>Z3 20t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 137t in 5 spans (long: t=1512-1542,t=1546-1575,t=1622-1651,t=1652-1677) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1678-1854 A0.C6 Z0>Z3 15t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 137t in 5 spans (long: t=1689-1734,t=1796-1844) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1855-1998 A0.C7 Z0>Z1 14t | gather x1 node7 ore | >Z0 31t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 101t in 5 spans (long: t=1886-1921,t=1958-1987) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1999-2159 A0.C8 Z0>Z3 14t | gather x1 node10 cryo | >Z0 20t | process x1 | deposit x1 power [P 0.0->3.0] | idle 121t in 5 spans (long: t=2052-2085,t=2096-2140) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2160-2250 A0.C9 Z0>Z1 14t | gather x1 node7 ore | >Z0 24t | idle 42t in 2 spans (long: t=2189-2221) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2250 A0 SUMMARY cycles=9 slots/trip={1: 6, 2: 1, 4: 2} lane_mix={'power': 14, 'thermal': 2} mean_cycle=245t idle=1783t (79.2% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 18, 'gather': 16, 'process': 15, 'deposit': 15}
t=45-555 A1.C1 Z0>Z1 20t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 23t | process x4 | deposit x2 thermal [T 12.9->16.9] deposit x2 biofilter [B 15.1->18.0] | idle 435t in 14 spans (long: t=88-119,t=214-245,t=251-306,t=332-380,t=399-477,t=495-540) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=556-1080 A1.C2 Z0>Z1 15t | gather x4 node7x4 ore 15u | >Z0 14t | process x4 | deposit x4 thermal [T 7.5->12.4] | idle 449t in 14 spans (long: t=571-615,t=619-652,t=784-823,t=829-872,t=873-922,t=928-980,t=997-1066) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=1081-1358 A1.C3 Z0>Z1 21t | gather x2 node8x2 xeno 5u | >Z0 25t | process x1 | deposit x1 biofilter [B 9.3->11.1] | idle 231t in 6 spans (long: t=1096-1154,t=1158-1185,t=1189-1229,t=1245-1297,t=1303-1346) | turns: 6 dispatch, 1 observe, 0 clock, 0 fail
t=1359-1594 A1.C4 Z0>Z1 15t | gather x1 node7 ore 5u | >Z0 16t | process x2 | deposit x1 thermal [T 2.5->5.3] deposit x1 biofilter [B 8.8->10.7] | idle 181t in 7 spans (long: t=1391-1419,t=1460-1487,t=1488-1520,t=1526-1562,t=1563-1594) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=1595-1745 A1.C5 Z0>Z1 17t | gather x1 node7 ore | >Z0 26t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 108t in 5 spans (long: t=1629-1666) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1746-1933 A1.C6 Z0>Z3 11t | gather x1 node10 cryo | >Z0 23t | process x1 | deposit x1 power [P 1.0->3.4] | idle 153t in 5 spans (long: t=1773-1807,t=1819-1868,t=1874-1908) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1934-2106 A1.C7 Z0>Z1 19t | gather x1 node7 ore | >Z0 20t | process x1 | deposit x1 thermal [T 1.2->4.0] | idle 125t in 5 spans (long: t=1964-2012,t=2043-2071,t=2072-2106) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=2107-2250 A1.C8 Z0>Z1 34t | gather x1 node8 xeno | >Z0 30t | process x1 | idle 61t in 3 spans (long: t=2122-2148) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-2250 A1 SUMMARY cycles=8 slots/trip={1: 5, 2: 1, 4: 2} lane_mix={'thermal': 9, 'biofilter': 5, 'power': 1} mean_cycle=275t idle=1743t (77.5% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 16, 'gather': 15, 'process': 15, 'deposit': 14}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=19 max=34 over 164 turns
t=0 E.2 STALE-basis dispatches: 57/124 dispatch turns (basis action already ended: 31; arrival bets while basis showed en route: 26; failed among stale: 0; basis age p50=30 max=73 ticks). Per-dispatch flags are in the step list.
t=1146 E.3 compaction #1 tokens_before=120102 summary=ok
t=1255-1269 E.4 integrity 100.0->96.4 over 2 steps (declining)
t=1255 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 move
t=1255 E.6 n_offline 0->1
t=1269 E.7 power back ONLINE (offline since t=1255)
t=1269 E.8 n_offline 1->0
t=1436-1465 E.9 integrity 96.4->89.8 over 4 steps (declining)
t=1436 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=1436 E.11 n_offline 0->1
t=1465 E.12 power back ONLINE (offline since t=1436)
t=1465 E.13 n_offline 1->0
t=1543-1652 E.14 integrity 89.8->73.1 over 9 steps (declining)
t=1543 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 process
t=1543 E.16 n_offline 0->1
t=1652 E.17 power back ONLINE (offline since t=1543)
t=1652 E.18 n_offline 1->0
t=1721-2141 E.19 integrity 73.1->10.7 over 32 steps (declining)
t=1735 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 deposit
t=1735 E.21 n_offline 0->1
t=1845 E.22 power back ONLINE (offline since t=1735)
t=1845 E.23 n_offline 1->0
t=1855 E.24 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 move
t=1855 E.25 n_offline 0->1
t=1988 E.26 thermal back ONLINE (offline since t=1855)
t=1988 E.27 n_offline 1->0
t=1999 E.28 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z1 gather
t=1999 E.29 n_offline 0->1
t=2141 E.30 power back ONLINE (offline since t=1999)
t=2141 E.31 n_offline 1->0
t=2222-2250 E.32 integrity 10.7->0.0 over 3 steps (declining)
t=2222 E.33 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 process
t=2222 E.34 n_offline 0->1
t=2246 E.35 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:success
t=2246 E.36 n_offline 1->2
t=2256 E.37 terminal_state -> terminal_loss
t=2040-2250 TERMINAL SEGMENT (last 15 decision turns):
t=2040 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=17) [T 1.70 P 0.00 B 5.47]
t=2049 A1 observe() -> ok +8t [T 1.51 P 0.00 B 5.38]
t=2061 A1 observe() -> ok +12t [T 1.22 P 0.00 B 5.25]
t=2071 A1 deposit(target=0,slot=1) -> success +10t [T 3.96 P 0.00 B 5.13]
t=2085 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=44) [T 3.62 P 0.00 B 4.97]
t=2106 A1 move_to(target_zone=1) -> pending +20t [T 3.12 P 0.00 B 4.74]
t=2120 A0 observe() -> ok +13t [T 2.81 P 0.00 B 4.60]
t=2140 A0 deposit(target=0,slot=1) -> success +20t [T 2.30 P 2.96 B 4.36]
t=2148 A1 gather(resource_node=8) -> started +7t STALE(arrival_bet,age=41) [T 2.11 P 2.65 B 4.28]
t=2159 A0 move_to(target_zone=1) -> pending +10t [T 1.85 P 2.21 B 4.15]
t=2173 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=24) [T 1.51 P 1.66 B 4.00]
t=2185 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 1.22 P 1.19 B 3.87]
t=2203 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=29) [T 0.79 P 0.48 B 3.67]
t=2221 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=35) [T 0.36 P 0.00 B 3.47]
t=2246 A1 observe() -> ok +24t [T 0.00 P 0.00 B 3.20]
t=2071-2250 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2071 A1 deposit(target=0,slot=1) -> success +10t [T 3.96 P 0.00 B 5.13]
t=2085 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=44) [T 3.62 P 0.00 B 4.97]
t=2106 A1 move_to(target_zone=1) -> pending +20t [T 3.12 P 0.00 B 4.74]
t=2140 A0 deposit(target=0,slot=1) -> success +20t [T 2.30 P 2.96 B 4.36]
t=2148 A1 gather(resource_node=8) -> started +7t STALE(arrival_bet,age=41) [T 2.11 P 2.65 B 4.28]
t=2159 A0 move_to(target_zone=1) -> pending +10t [T 1.85 P 2.21 B 4.15]
t=2173 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=24) [T 1.51 P 1.66 B 4.00]
t=2185 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 1.22 P 1.19 B 3.87]
t=2203 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=29) [T 0.79 P 0.48 B 3.67]
t=2221 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=35) [T 0.36 P 0.00 B 3.47]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:9
t=350-700 dispatch=19 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=700-1050 dispatch=19 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=1050-1400 dispatch=19 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=1400-1750 dispatch=20 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:11
t=1750-2100 dispatch=21 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=2100-2450 dispatch=8 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=13-20 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1146 S.1 compaction #1 tokens_before=120102 checkpoint_tick=1117 summary=ok (2457 chars verbatim below)
t=1146 S.1 | We are in endurance mode, tick ~1117/3500, base integrity remains 100 and all systems online. Thaw levels have stayed 0.0 so far; only always-accessible nodes used. No fauna, leviathans, flooding, or corruption observed.
t=1146 S.1 | 
t=1146 S.1 | Map/resource strategy:
t=1146 S.1 | - Agent 0 is the dedicated Power lane: Z0 ↔ Z3, harvesting CryoCrystal node 10 (quality ~0.9, currently ~62.7 remaining) and processing to FuelRods, 3 rods per 5-unit raw slot. Travel is ~11 ticks each way; use four gathers per trip.
t=1146 S.1 | - Agent 1 is the Thermal/Bio lane: Z0 ↔ Z1, harvesting GeothermalOre node 7 and Xenoflora node 8 (both ~0.7 quality). Ore yields 3 HeatCells per slot, xenoflora yields 2 FilterCompounds per slot. Use mostly ore when thermal needs help, but next Agent 1 trip should prioritize xenoflora because Biofilter is becoming the lowest reserve.
t=1146 S.1 | - Z1 node 7 is around 68.4 remaining, node 8 ~79.7; neither is critically depleted. Z3 node 10 ~62.7.
t=1146 S.1 | - Other available but unused: Z2 low-quality ore; Z4 crystals. Z5/Z6 thaw-gated at 0.5 and currently inaccessible.
t=1146 S.1 | 
t=1146 S.1 | Current base at tick 1117:
t=1146 S.1 | - Thermal buffer 11.19/30, Power 5.03/30 (critical but online), Biofilter 11.67/30. All health 100, integrity 100.
t=1146 S.1 | - Power drain is the fastest, so Agent 0 must return/process/deposit promptly. Deposit processed goods immediately rather than holding them once a subsystem is low. Processing was always 5 ticks because Power never actually went offline.
t=1146 S.1 | - Thermal and Bio drain slower; keep each above ~10 where possible.
t=1146 S.1 | 
t=1146 S.1 | Current agents:
t=1146 S.1 | - Agent 0: at Z3, clean, energy 86.24, empty inventory before action; has just started a CryoCrystal gather on node 10 (3 ticks). Continue gathering node 10 until four slots, then move to Z0, process/deposit all FuelRods. Power is only ~5, but enough runway for return (~11), process/deposit. Deposit first finished FuelRod immediately.
t=1146 S.1 | - Agent 1: at Z1, clean, energy 80.55, idle after travel, inventory empty. Next observe first if needed, then gather Xenoflora node 8 four times (Bio is low); return Z0, process/deposit FilterCompounds. If thermal drops near bio or below ~8, mix in 1–2 ore slots instead.
t=1146 S.1 | 
t=1146 S.1 | Important mechanics learned:
t=1146 S.1 | - Need observe in a new zone to get actionable node IDs.
t=1146 S.1 | - Station ID and outpost target are both 0.
t=1146 S.1 | - Station supports both agents concurrently (two processing slots).
t=1146 S.1 | - Gather/process commands are nonblocking and complete automatically; command only after prior action completed, otherwise replacement could interrupt.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=20 A1 observe() -> ok +7t [T 19.52 P 24.21 B 19.78]
t=33 A0 move_to(target_zone=3) -> pending +13t [T 19.18 P 23.66 B 19.62]
t=44 A1 move_to(target_zone=1) -> pending +10t [T 18.92 P 23.23 B 19.50]
t=52 A0 observe() -> ok +7t [T 18.75 P 22.95 B 19.43]
t=64 A0 gather(resource_node=10) -> started +12t [T 18.44 P 22.44 B 19.28]
t=75 A1 observe() -> ok +10t [T 18.20 P 22.05 B 19.17]
t=84 A1 gather(resource_node=7) -> started +9t [T 17.96 P 21.65 B 19.06]
t=109 A0 gather(resource_node=10) -> started +24t STALE(ended,age=44) [T 17.36 P 20.67 B 18.79]
t=119 A1 gather(resource_node=7) -> started +9t STALE(ended,age=34) [T 17.12 P 20.28 B 18.68]
t=130 A0 gather(resource_node=10) -> started +10t STALE(ended,age=20) [T 16.86 P 19.84 B 18.55]
t=146 A1 gather(resource_node=8) -> started +15t STALE(ended,age=26) [T 16.47 P 19.21 B 18.38]
t=161 A0 gather(resource_node=10) -> started +14t STALE(ended,age=30) [T 16.11 P 18.62 B 18.21]
t=171 A1 gather(resource_node=8) -> started +9t STALE(ended,age=24) [T 15.87 P 18.23 B 18.10]
t=188 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=26) [T 15.46 P 17.56 B 17.91]
t=198 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=26) [T 15.22 P 17.17 B 17.80]
t=212 A0 observe() -> ok +13t [T 14.91 P 16.66 B 17.66]
t=221 A0 process(input_slot=0,station=0) -> started +9t [T 14.67 P 16.26 B 17.55]
t=235 A1 observe() -> ok +13t [T 14.36 P 15.75 B 17.41]
t=245 A1 process(input_slot=0,station=0) -> started +10t [T 14.10 P 15.32 B 17.28]
t=258 A0 observe() -> ok +12t [T 13.81 P 14.85 B 17.15]
t=276 A0 deposit(target=0,slot=0) -> success +18t [T 13.35 P 17.10 B 16.94]
t=285 A0 process(input_slot=1,station=0) -> started +8t [T 13.14 P 16.74 B 16.84]
t=295 A1 observe() -> ok +9t [T 12.92 P 16.39 B 16.74]
t=306 A1 deposit(target=0,slot=0) -> success +11t [T 15.63 P 15.92 B 16.61]
t=326 A1 process(input_slot=1,station=0) -> started +19t [T 15.15 P 15.13 B 16.39]
t=338 A0 observe() -> ok +11t [T 14.89 P 14.70 B 16.27]
t=350 A0 deposit(target=0,slot=0) -> success +12t [T 14.58 P 17.18 B 16.13]
t=360 A0 process(input_slot=2,station=0) -> started +9t [T 14.34 P 16.79 B 16.01]
t=372 A1 observe() -> ok +11t [T 14.07 P 16.36 B 15.89]
t=380 A1 deposit(target=0,slot=0) -> success +8t [T 16.86 P 16.00 B 15.79]
t=393 A1 process(input_slot=2,station=0) -> started +12t [T 16.54 P 15.49 B 15.65]
t=409 A0 observe() -> ok +15t [T 16.18 P 14.90 B 15.48]
t=415 A0 deposit(target=0,slot=0) -> success +6t [T 16.02 P 17.63 B 15.41]
t=431 A0 process(input_slot=3,station=0) -> started +15t [T 15.63 P 17.00 B 15.23]
t=443 A1 observe() -> ok +11t [T 15.37 P 16.56 B 15.11]
t=477 A1 deposit(target=0,slot=0) -> success +34t [T 14.53 P 15.19 B 16.72]
t=489 A1 process(input_slot=3,station=0) -> started +11t [T 14.24 P 14.71 B 16.59]
t=497 A0 observe() -> ok +7t [T 14.07 P 14.44 B 16.51]
t=504 A0 deposit(target=0,slot=0) -> success +7t [T 13.88 P 17.12 B 16.42]
t=517 A0 move_to(target_zone=3) -> pending +12t [T 13.57 P 16.61 B 16.28]
t=528 A1 observe() -> ok +10t [T 13.33 P 16.22 B 16.17]
t=540 A1 deposit(target=0,slot=0) -> success +12t [T 13.02 P 15.71 B 18.03]
t=555 A1 move_to(target_zone=1) -> pending +14t [T 12.66 P 15.12 B 17.86]
t=571 A0 observe() -> ok +15t [T 12.30 P 14.53 B 17.70]
t=584 A0 gather(resource_node=10) -> started +13t [T 11.96 P 13.97 B 17.54]
t=595 A1 observe() -> ok +10t [T 11.72 P 13.58 B 17.43]
t=615 A1 gather(resource_node=7) -> started +20t [T 11.22 P 12.75 B 17.20]
t=628 A0 gather(resource_node=10) -> started +12t STALE(ended,age=43) [T 10.90 P 12.24 B 17.06]
t=652 A1 gather(resource_node=7) -> started +23t STALE(ended,age=36) [T 10.33 P 11.30 B 16.79]
t=668 A0 gather(resource_node=10) -> started +15t STALE(ended,age=39) [T 9.94 P 10.67 B 16.61]
t=680 A1 gather(resource_node=7) -> started +11t STALE(ended,age=27) [T 9.66 P 10.20 B 16.48]
t=689 A0 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 9.44 P 9.84 B 16.38]
t=706 A1 gather(resource_node=7) -> started +16t STALE(ended,age=25) [T 9.03 P 9.17 B 16.19]
t=717 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=27) [T 8.77 P 8.74 B 16.07]
t=730 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=23) [T 8.46 P 8.23 B 15.93]
t=744 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 8.12 P 7.68 B 15.78]
t=760 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=29) [T 7.74 P 7.05 B 15.60]
t=771 A1 observe() -> ok +10t [T 7.50 P 6.65 B 15.49]
t=783 A1 deposit(target=0,slot=0) -> success +12t [T 10.18 P 6.14 B 15.34]
t=794 A0 observe() -> ok +10t [T 9.94 P 5.75 B 15.23]
t=806 A0 deposit(target=0,slot=0) -> success +12t [T 9.63 P 8.24 B 15.09]
t=823 A1 process(input_slot=1,station=0) -> started +16t [T 9.22 P 7.57 B 14.90]
t=847 A0 process(input_slot=1,station=0) -> started +23t [T 8.65 P 6.62 B 14.64]
t=858 A1 observe() -> ok +10t [T 8.41 P 6.23 B 14.53]
t=872 A1 deposit(target=0,slot=0) -> success +14t [T 11.05 P 5.64 B 14.36]
t=882 A0 observe() -> ok +9t [T 10.83 P 5.28 B 14.26]
t=890 A0 deposit(target=0,slot=0) -> success +8t [T 10.62 P 7.93 B 14.16]
t=910 A0 process(input_slot=2,station=0) -> started +19t [T 10.14 P 7.14 B 13.94]
t=922 A1 process(input_slot=2,station=0) -> started +11t [T 9.85 P 6.67 B 13.81]
t=940 A0 observe() -> ok +17t [T 9.44 P 6.00 B 13.62]
t=949 A0 deposit(target=0,slot=0) -> success +9t [T 9.20 P 8.61 B 13.51]
t=959 A0 process(input_slot=3,station=0) -> started +9t [T 8.96 P 8.21 B 13.40]
t=969 A1 observe() -> ok +9t [T 8.74 P 7.86 B 13.30]
t=980 A1 deposit(target=0,slot=0) -> success +11t [T 11.46 P 7.39 B 13.17]
t=991 A1 process(input_slot=3,station=0) -> started +10t [T 11.19 P 6.95 B 13.05]
t=1003 A0 observe() -> ok +11t [T 10.93 P 6.52 B 12.93]
t=1015 A0 deposit(target=0,slot=0) -> success +12t [T 10.62 P 9.01 B 12.78]
t=1029 A0 move_to(target_zone=3) -> pending +13t [T 10.28 P 8.46 B 12.63]
t=1046 A1 observe() -> ok +16t [T 9.90 P 7.83 B 12.45]
t=1066 A1 deposit(target=0,slot=0) -> success +20t [T 12.39 P 7.00 B 12.22]
t=1080 A1 move_to(target_zone=1) -> pending +13t [T 12.06 P 6.45 B 12.07]
t=1102 A0 observe() -> ok +21t [T 11.55 P 5.63 B 11.83]
t=1116 A0 gather(resource_node=10) -> started +14t [T 11.19 P 5.03 B 11.67]
t=1154 A1 gather(resource_node=8) -> started +8t STALE(arrival_bet,age=73) [T 10.28 P 3.54 B 11.25]
t=1168 A0 gather(resource_node=10) -> started +13t STALE(ended,age=51) [T 9.94 P 2.99 B 11.09]
t=1185 A1 gather(resource_node=8) -> started +16t STALE(ended,age=30) [T 9.54 P 2.32 B 10.91]
t=1219 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=50) [T 8.72 P 0.98 B 10.53]
t=1229 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=43) [T 8.48 P 0.59 B 10.42]
t=1238 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=18) [T 8.26 P 0.23 B 10.32]
t=1255 A0 observe() -> ok +16t [T 7.88 P 0.00 B 10.15]
t=1268 A0 deposit(target=0,slot=2) -> success +13t [T 7.54 P 2.96 B 9.99]
t=1280 A0 process(input_slot=1,station=0) -> started +11t [T 7.26 P 2.49 B 9.86]
t=1297 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=67) [T 6.85 P 1.82 B 9.67]
t=1308 A0 observe() -> ok +10t [T 6.61 P 1.43 B 9.56]
t=1317 A0 deposit(target=0,slot=0) -> success +9t [T 6.37 P 4.03 B 9.45]
t=1326 A0 move_to(target_zone=3) -> pending +8t [T 6.15 P 3.68 B 9.35]
t=1336 A1 observe() -> ok +9t [T 5.94 P 3.32 B 9.25]
t=1346 A1 deposit(target=0,slot=2) -> success +10t [T 5.67 P 2.89 B 11.13]
t=1358 A1 move_to(target_zone=1) -> pending +11t [T 5.38 P 2.42 B 11.00]
t=1373 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=46) [T 5.02 P 1.83 B 10.83]
t=1387 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=28) [T 4.69 P 1.28 B 10.68]
t=1397 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=23) [T 4.45 P 0.88 B 10.57]
t=1419 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=31) [T 3.92 P 0.02 B 10.32]
t=1435 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=37) [T 3.54 P 0.00 B 10.15]
t=1449 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=29) [T 3.20 P 0.00 B 9.99]
t=1458 A0 observe() -> ok +8t [T 3.01 P 0.00 B 9.90]
t=1464 A0 deposit(target=0,slot=1) -> success +6t [T 2.84 P 2.96 B 9.83]
t=1479 A1 observe() -> ok +14t [T 2.50 P 2.41 B 9.67]
t=1487 A1 deposit(target=0,slot=2) -> success +8t [T 5.29 P 2.06 B 9.57]
t=1500 A0 move_to(target_zone=3) -> pending +12t [T 4.98 P 1.54 B 9.43]
t=1520 A1 process(input_slot=1,station=0) -> started +19t [T 4.50 P 0.76 B 9.21]
t=1542 A0 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=41) [T 3.97 P 0.00 B 8.97]
t=1555 A1 observe() -> ok +12t [T 3.68 P 0.00 B 8.83]
t=1562 A1 deposit(target=0,slot=0) -> success +7t [T 3.49 P 0.00 B 10.74]
t=1575 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=32) [T 3.18 P 0.00 B 10.60]
t=1594 A1 move_to(target_zone=1) -> pending +18t [T 2.72 P 0.00 B 10.39]
t=1611 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=35) [T 2.31 P 0.00 B 10.20]
t=1625 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=30) [T 1.98 P 0.00 B 10.05]
t=1636 A0 observe() -> ok +10t [T 1.74 P 0.00 B 9.94]
t=1651 A0 deposit(target=0,slot=1) -> success +15t [T 1.35 P 2.96 B 9.76]
t=1666 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=40) [T 0.99 P 2.37 B 9.60]
t=1677 A0 move_to(target_zone=3) -> pending +10t [T 0.73 P 1.94 B 9.48]
t=1692 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=25) [T 0.37 P 1.35 B 9.31]
t=1707 A1 observe() -> ok +14t [T 0.03 P 0.80 B 9.16]
t=1720 A1 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.24 B 9.00]
t=1734 A0 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=56) [T 2.64 P 0.00 B 8.85]
t=1745 A1 move_to(target_zone=3) -> pending +10t [T 2.38 P 0.00 B 8.72]
t=1756 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 2.11 P 0.00 B 8.60]
t=1769 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=23) [T 1.80 P 0.00 B 8.46]
t=1785 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=28) [T 1.42 P 0.00 B 8.28]
t=1807 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=37) [T 0.89 P 0.00 B 8.04]
t=1831 A0 observe() -> ok +23t [T 0.34 P 0.00 B 7.79]
t=1844 A0 deposit(target=0,slot=1) -> success +13t [T 0.00 P 2.96 B 7.63]
t=1854 A0 move_to(target_zone=1) -> pending +9t [T 0.00 P 2.57 B 7.52]
t=1868 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=60) [T 0.00 P 2.02 B 7.37]
t=1882 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=27) [T 0.00 P 1.46 B 7.21]
t=1895 A1 observe() -> ok +12t [T 0.00 P 0.99 B 7.08]
t=1908 A1 deposit(target=0,slot=1) -> success +13t [T 0.00 P 3.44 B 6.93]
t=1921 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=38) [T 0.00 P 2.93 B 6.78]
t=1933 A1 move_to(target_zone=1) -> pending +11t [T 0.00 P 2.46 B 6.65]
t=1952 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=30) [T 0.00 P 1.71 B 6.44]
t=1960 A1 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=26) [T 0.00 P 1.39 B 6.35]
t=1974 A0 observe() -> ok +13t [T 0.00 P 0.88 B 6.21]
t=1987 A0 deposit(target=0,slot=1) -> success +13t [T 2.98 P 0.33 B 6.05]
t=1998 A0 move_to(target_zone=3) -> pending +10t [T 2.71 P 0.00 B 5.93]
t=2012 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=51) [T 2.38 P 0.00 B 5.78]
t=2022 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=23) [T 2.14 P 0.00 B 5.67]
t=2032 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 1.90 P 0.00 B 5.56]
t=2040 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=17) [T 1.70 P 0.00 B 5.47]
t=2049 A1 observe() -> ok +8t [T 1.51 P 0.00 B 5.38]
t=2061 A1 observe() -> ok +12t [T 1.22 P 0.00 B 5.25]
t=2071 A1 deposit(target=0,slot=1) -> success +10t [T 3.96 P 0.00 B 5.13]
t=2085 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=44) [T 3.62 P 0.00 B 4.97]
t=2106 A1 move_to(target_zone=1) -> pending +20t [T 3.12 P 0.00 B 4.74]
t=2120 A0 observe() -> ok +13t [T 2.81 P 0.00 B 4.60]
t=2140 A0 deposit(target=0,slot=1) -> success +20t [T 2.30 P 2.96 B 4.36]
t=2148 A1 gather(resource_node=8) -> started +7t STALE(arrival_bet,age=41) [T 2.11 P 2.65 B 4.28]
t=2159 A0 move_to(target_zone=1) -> pending +10t [T 1.85 P 2.21 B 4.15]
t=2173 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=24) [T 1.51 P 1.66 B 4.00]
t=2185 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=25) [T 1.22 P 1.19 B 3.87]
t=2203 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=29) [T 0.79 P 0.48 B 3.67]
t=2221 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=35) [T 0.36 P 0.00 B 3.47]
t=2246 A1 observe() -> ok +24t [T 0.00 P 0.00 B 3.20]
