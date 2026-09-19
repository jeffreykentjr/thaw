## H. HEADER
t=0-2207 unit_id=seed-p_lshort_r8/terra_LATSHORT_replay_f1/s204_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 8.0Hz effort=low seed=204
t=0-2207 outcome=loss survival=2207/3500 realized_gap=18.26 cv=0.67 turns: decision=146 dispatch=117 dispatch_all=117 observe=27 clock=0 get_rules=0 no_tool=0 fail=2
t=0-2207 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=29/30/30/30 cost_usd=2.543 censored=False infra_excluded=False
t=0-2207 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-2207 digest_version=1.1 est_tokens=6353 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/21 P=24.4/30 B=19.8/20 I=100.0
t=340 10% T=14.8/21 P=14.6/30 B=16.2/20 I=100.0
t=697 20% T=12.3/21 P=9.6/30 B=14.3/20 I=100.0
t=1042 30% T=10.0/21 P=8.0/30 B=14.5/20 I=100.0
t=1392 40% T=4.6/21 P=0.2/30 B=10.6/20 I=100.0
t=1733 50% T=0.0/21(OFF) P=3.0/30 B=10.9/20 I=68.6
t=2094 60% T=0.4/21 P=0.0/30(OFF) B=6.9/20 I=25.9
t=1278 thermal first < 25% of max (4.33/21)
t=1630 thermal first < 10% of max (1.88/21)
t=766 power first < 25% of max (6.85/30)
t=1278 power first < 10% of max (1.70/30)
t=1719-1783 thermal OFFLINE 64t | at onset: A0 R0 move, A1 Z0 deposit:success
t=1913-1986 thermal OFFLINE 73t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=2116-2207 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z0 process:success
t=1410-1455 power OFFLINE 45t | at onset: A0 Z0 process:success, A1 Z0 move
t=1540-1658 power OFFLINE 118t | at onset: A0 Z0 deposit, A1 Z3 gather:started
t=1986-2128 power OFFLINE 142t | at onset: A0 Z0 deposit:success, A1 Z3 gather
t=2207 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1410 integrity first < 100 (98.05)
t=2207 integrity floor 0.00
t=2207 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=32-504 A0.C1 Z0>Z1 17t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 22t | process x4 | deposit x3 thermal [T 13.1->18.6] deposit x1 biofilter [B 15.2->17.1] | idle 397t in 14 spans (long: t=66-110,t=114-153,t=157-199,t=262-297,t=298-329,t=335-366,t=445-504) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=505-965 A0.C2 Z0>Z1 25t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 32t | process x4 | deposit x2 thermal [T 9.5->14.6] deposit x2 biofilter [B 12.1->15.8] | idle 385t in 14 spans (long: t=545-571,t=667-696,t=702-743,t=749-834,t=927-965) | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=966-1629 A0.C3 Z0>Z1 19t | gather x4 node7x2 node8x2 ore/xeno 20u | >Z0 109t | process x4 | deposit x2 thermal [T 2.6->6.6] deposit x2 biofilter [B 9.2->12.1] | idle 583t in 14 spans (long: t=1031-1061,t=1092-1177,t=1193-1321,t=1327-1356,t=1382-1432,t=1433-1486,t=1492-1528,t=1529-1554,t=1565-1618) | turns: 14 dispatch, 5 observe, 0 clock, 0 fail
t=1630-1826 A0.C4 Z0>Z1 28t | gather x1 node7 ore | >Z0 27t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 153t in 6 spans (long: t=1645-1684,t=1738-1769,t=1783-1826) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1827-2080 A0.C5 Z0>Z1 17t | gather x1 node7 ore | >Z0 16t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 211t in 5 spans (long: t=1868-1912,t=1950-1985,t=1986-2080) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2081-2207 A0.C6 Z0>Z1 35t | gather x1 node7 ore 5u | >Z0 ?t | idle 86t in 2 spans (long: t=2096-2149,t=2153-2186) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=0-2207 A0 SUMMARY cycles=6 slots/trip={1: 3, 4: 3} lane_mix={'thermal': 10, 'biofilter': 5} mean_cycle=362t idle=1815t (82.2% of survival; threshold 3t of loop 50t) turns={'observe': 16, 'move_to': 12, 'gather': 15, 'process': 14, 'deposit': 15}
t=39-517 A1.C1 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 12.9->18.0] | idle 411t in 14 spans (long: t=50-87,t=91-137,t=141-187,t=245-270,t=276-318,t=345-394,t=424-456,t=482-517) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=518-984 A1.C2 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 6.1->11.5] | idle 399t in 14 spans (long: t=529-557,t=589-614,t=675-722,t=728-765,t=771-797,t=813-873,t=904-938,t=953-984) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=985-1335 A1.C3 Z0>Z3 15t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x2 power [P 4.5->3.5] | idle 304t in 9 spans (long: t=1016-1041,t=1045-1076,t=1167-1307,t=1308-1335) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=1336-1475 A1.C4 Z0>Z3 12t | gather x1 node10 cryo | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 100t in 5 spans | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1476-1928 A1.C5 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 0.0->3.0] | idle 380t in 14 spans (long: t=1615-1657,t=1676-1718,t=1719-1750,t=1756-1808,t=1809-1843,t=1849-1897,t=1898-1928) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=1929-2207 A1.C6 Z0>Z3 16t | gather x3 node10x3 cryo 15u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 152t in 6 spans (long: t=1962-2006,t=2034-2061) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=0-2207 A1 SUMMARY cycles=6 slots/trip={1: 1, 2: 1, 3: 1, 4: 3} lane_mix={'power': 18} mean_cycle=360t idle=1746t (79.1% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 12, 'gather': 18, 'process': 16, 'deposit': 17}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=20 max=33 over 146 turns
t=0 E.2 STALE-basis dispatches: 61/119 dispatch turns (basis action already ended: 43; arrival bets while basis showed en route: 18; failed among stale: 2; basis age p50=28 max=143 ticks). Per-dispatch flags are in the step list.
t=1130 E.3 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1103); STALE basis t=1103 showed process in flight, ended ~t=1108
t=1278 E.4 compaction #1 tokens_before=120153 summary=ok
t=1410-1455 E.5 integrity 100.0->91.4 over 5 steps (declining)
t=1410 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 move
t=1410 E.7 n_offline 0->1
t=1455 E.8 power back ONLINE (offline since t=1410)
t=1455 E.9 n_offline 1->0
t=1540-1658 E.10 integrity 91.4->72.4 over 10 steps (declining)
t=1540 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z3 gather:started
t=1540 E.12 n_offline 0->1
t=1658 E.13 power back ONLINE (offline since t=1540)
t=1658 E.14 n_offline 1->0
t=1719-1783 E.15 integrity 72.4->61.2 over 5 steps (declining)
t=1719 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z0 deposit:success
t=1719 E.17 n_offline 0->1
t=1769 E.18 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1733); STALE basis t=1733 showed process in flight, ended ~t=1738
t=1783 E.19 thermal back ONLINE (offline since t=1719)
t=1783 E.20 n_offline 1->0
t=1898-2207 E.21 integrity 61.2->0.0 over 19 steps (declining)
t=1913 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1913 E.23 n_offline 0->1
t=1986 E.24 thermal back ONLINE (offline since t=1913)
t=1986 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 gather
t=2116 E.26 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 process:success
t=2116 E.27 n_offline 1->2
t=2128 E.28 power back ONLINE (offline since t=1986)
t=2128 E.29 n_offline 2->1
t=2207 E.30 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=2216 E.31 terminal_state -> terminal_loss
t=1944-2207 TERMINAL SEGMENT (last 15 decision turns):
t=1944 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=31) [T 0.00 P 1.11 B 8.53]
t=1958 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=29) [T 0.00 P 0.56 B 8.37]
t=1971 A0 observe() -> ok +12t [T 0.00 P 0.09 B 8.24]
t=1985 A0 deposit(target=0,slot=1) -> success +14t [T 2.98 P 0.00 B 8.08]
t=2006 A1 gather(resource_node=10) -> started +20t STALE(ended,age=47) [T 2.47 P 0.00 B 7.84]
t=2030 A1 gather(resource_node=10) -> started +23t STALE(ended,age=23) [T 1.90 P 0.00 B 7.58]
t=2049 A1 observe() -> ok +18t [T 1.46 P 0.00 B 7.38]
t=2061 A1 move_to(target_zone=0) -> pending +12t [T 1.15 P 0.00 B 7.24]
t=2080 A0 move_to(target_zone=1) -> pending +18t [T 0.70 P 0.00 B 7.03]
t=2093 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=31) [T 0.38 P 0.00 B 6.88]
t=2116 A1 observe() -> ok +22t [T 0.00 P 0.00 B 6.64]
t=2127 A1 deposit(target=0,slot=3) -> success +11t [T 0.00 P 2.96 B 6.51]
t=2149 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=68) [T 0.00 P 2.09 B 6.26]
t=2172 A0 observe() -> ok +22t [T 0.00 P 1.23 B 6.02]
t=2186 A0 move_to(target_zone=0) -> pending +14t [T 0.00 P 0.64 B 5.86]
t=1958-2207 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1958 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=29) [T 0.00 P 0.56 B 8.37]
t=1985 A0 deposit(target=0,slot=1) -> success +14t [T 2.98 P 0.00 B 8.08]
t=2006 A1 gather(resource_node=10) -> started +20t STALE(ended,age=47) [T 2.47 P 0.00 B 7.84]
t=2030 A1 gather(resource_node=10) -> started +23t STALE(ended,age=23) [T 1.90 P 0.00 B 7.58]
t=2061 A1 move_to(target_zone=0) -> pending +12t [T 1.15 P 0.00 B 7.24]
t=2080 A0 move_to(target_zone=1) -> pending +18t [T 0.70 P 0.00 B 7.03]
t=2093 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=31) [T 0.38 P 0.00 B 6.88]
t=2127 A1 deposit(target=0,slot=3) -> success +11t [T 0.00 P 2.96 B 6.51]
t=2149 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=68) [T 0.00 P 2.09 B 6.26]
t=2186 A0 move_to(target_zone=0) -> pending +14t [T 0.00 P 0.64 B 5.86]

## C. CONTROLLER TURN USE
t=0-350 dispatch=18 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:9
t=350-700 dispatch=23 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:11
t=700-1050 dispatch=21 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:11
t=1050-1400 dispatch=15 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:8
t=1400-1750 dispatch=21 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:12
t=1750-2100 dispatch=18 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:10
t=2100-2450 dispatch=3 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:1
t=15-21 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1278 S.1 compaction #1 tokens_before=120153 checkpoint_tick=1178 summary=ok (2319 chars verbatim below)
t=1278 S.1 | Two-agent endurance plan: maintain parallel supply lanes. Agent 0 runs Z0↔Z1 for GeothermalOre (thermal) and XenofloraSample (biofilter). Agent 1 runs Z0↔Z3 for CryoCrystal (power). Resource qualities are stable around Z1 ore/xeno 0.7, yielding 3 HeatCells or 2 FilterCompounds per 5 raw; Z3 crystal quality 0.9 yields 3 FuelRods per 5 raw. Full loads are usually 2 ore + 2 xeno for Agent 0, and crystals for Agent 1. Process at station 0, then deposit each processed slot at outpost target 0.
t=1278 S.1 | 
t=1278 S.1 | Map: Z1 accessible ore node 7 and xeno node 8; Z3 accessible crystal node 10. Z2 low-quality ore, Z4 crystal, and thaw-gated Z5/6 unused. No threats/corruption encountered. Thaw has stayed 0.0 thus far. Z1 resources have declined into roughly mid-60s ore and low-70s xeno but regenerate; Z3 crystal roughly low-50s to high-50s after repeated harvesting. No contention because agents use separate nodes.
t=1278 S.1 | 
t=1278 S.1 | Important action mechanics: commands can accidentally fail if depositing wrong slot after processing changes/replaces a slot. Always inspect current inventory/available deposit slots before depositing when uncertain. The output may end up in a non-obvious slot due to processing/output handling. Do not interrupt a processing action with a deposit; Observe is safe. Processing lasts 5 ticks while power online, 10 if power offline. Gather lasts 3 ticks. Movement takes ~15 ticks Z1 and ~11 ticks Z3 each way. Replayed latency causes large tick jumps, so avoid unnecessary observations but use them to avoid slot errors.
t=1278 S.1 | 
t=1278 S.1 | Current state at latest tool tick 1178: Agent 0 is ON route R0 heading Z1→Z0 with full load: slots 0,1 GeothermalOre 5@0.7; slots 2,3 Xenoflora 5@0.7. Agent 1 is IN Z0, likely just completed processing its second crystal from a 2-crystal emergency run; it needs observation before deposit to identify FuelRod slot. Base buffers: Thermal 6.73/21 (low), Power 5.63/30 (critical but online), Biofilter 13.00/20. Integrity 100, all online. Immediate priority: observe Agent 1 and deposit its completed FuelRod (expected 3) promptly, then process/deposit its remaining raw if still present. Agent 0 arrives shortly afterward; process/deposit its two ores first to restore thermal, then two xenos. Keep both at outpost until buffers recover; next runs should prioritize power and thermal before biofilter.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=21 A1 observe() -> ok +6t [T 19.50 P 24.17 B 19.77]
t=31 A0 move_to(target_zone=1) -> pending +10t [T 19.23 P 23.74 B 19.65]
t=38 A1 move_to(target_zone=3) -> pending +6t [T 19.06 P 23.46 B 19.57]
t=49 A0 observe() -> ok +10t [T 18.82 P 23.07 B 19.46]
t=62 A0 gather(resource_node=7) -> started +13t [T 18.49 P 22.52 B 19.30]
t=77 A1 observe() -> ok +14t [T 18.15 P 21.97 B 19.15]
t=87 A1 gather(resource_node=10) -> started +10t [T 17.89 P 21.54 B 19.03]
t=101 A0 observe() -> ok +13t [T 17.58 P 21.02 B 18.88]
t=110 A0 gather(resource_node=7) -> started +9t [T 17.34 P 20.63 B 18.77]
t=137 A1 gather(resource_node=10) -> started +26t STALE(ended,age=49) [T 16.69 P 19.57 B 18.48]
t=153 A0 gather(resource_node=7) -> started +15t STALE(ended,age=42) [T 16.30 P 18.94 B 18.30]
t=187 A1 gather(resource_node=10) -> started +33t STALE(ended,age=49) [T 15.49 P 17.60 B 17.92]
t=199 A0 gather(resource_node=8) -> started +11t STALE(ended,age=45) [T 15.20 P 17.13 B 17.79]
t=212 A1 gather(resource_node=10) -> started +12t STALE(ended,age=24) [T 14.89 P 16.62 B 17.65]
t=223 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 14.62 P 16.18 B 17.53]
t=233 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 14.38 P 15.79 B 17.42]
t=246 A0 observe() -> ok +12t [T 14.10 P 15.32 B 17.28]
t=256 A0 process(input_slot=0,station=0) -> started +10t [T 13.83 P 14.88 B 17.16]
t=270 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=36) [T 13.50 P 14.33 B 17.01]
t=286 A0 observe() -> ok +15t [T 13.14 P 13.74 B 16.84]
t=297 A0 deposit(target=0,slot=0) -> success +11t [T 15.85 P 13.27 B 16.71]
t=308 A1 observe() -> ok +10t [T 15.61 P 12.88 B 16.60]
t=318 A1 deposit(target=0,slot=0) -> success +10t [T 15.34 P 15.44 B 16.48]
t=329 A0 process(input_slot=1,station=0) -> started +10t [T 15.08 P 15.01 B 16.36]
t=339 A1 process(input_slot=1,station=0) -> started +9t [T 14.84 P 14.62 B 16.25]
t=354 A0 observe() -> ok +14t [T 14.50 P 14.07 B 16.09]
t=366 A0 deposit(target=0,slot=0) -> success +12t [T 17.19 P 13.55 B 15.95]
t=383 A0 process(input_slot=2,station=0) -> started +16t [T 16.78 P 12.89 B 15.76]
t=394 A1 process(input_slot=2,station=0) -> started +10t STALE(ended,age=54) [T 16.52 P 12.45 B 15.64]
t=406 A0 process(input_slot=3,station=0) -> started +11t STALE(ended,age=22) [T 16.23 P 11.98 B 15.51]
t=418 A1 process(input_slot=3,station=0) -> started +11t STALE(ended,age=23) [T 15.94 P 11.51 B 15.37]
t=431 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 18.63 P 11.00 B 15.23]
t=444 A0 deposit(target=0,slot=1) -> success +12t [T 18.32 P 10.48 B 17.09]
t=456 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=37) [T 18.03 P 13.01 B 16.95]
t=468 A1 deposit(target=0,slot=1) -> success +11t [T 17.74 P 15.54 B 16.82]
t=481 A1 deposit(target=0,slot=2) -> success +12t [T 17.43 P 18.03 B 16.68]
t=504 A0 move_to(target_zone=1) -> pending +22t [T 16.88 P 17.12 B 16.42]
t=517 A1 move_to(target_zone=3) -> pending +12t [T 16.57 P 16.61 B 16.28]
t=530 A0 observe() -> ok +12t [T 16.28 P 16.14 B 16.15]
t=541 A0 gather(resource_node=7) -> started +11t [T 15.99 P 15.67 B 16.02]
t=557 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=39) [T 15.61 P 15.04 B 15.84]
t=571 A0 gather(resource_node=7) -> started +13t STALE(ended,age=29) [T 15.27 P 14.49 B 15.69]
t=585 A1 gather(resource_node=10) -> started +13t STALE(ended,age=27) [T 14.94 P 13.94 B 15.53]
t=598 A0 gather(resource_node=8) -> started +12t STALE(ended,age=26) [T 14.62 P 13.42 B 15.39]
t=614 A1 gather(resource_node=10) -> started +15t STALE(ended,age=28) [T 14.24 P 12.79 B 15.21]
t=625 A0 gather(resource_node=8) -> started +10t STALE(ended,age=26) [T 13.98 P 12.36 B 15.09]
t=638 A1 gather(resource_node=10) -> started +12t STALE(ended,age=23) [T 13.66 P 11.85 B 14.95]
t=651 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 13.35 P 11.34 B 14.80]
t=663 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 13.06 P 10.86 B 14.67]
t=684 A0 observe() -> ok +20t [T 12.58 P 10.08 B 14.45]
t=696 A0 process(input_slot=0,station=0) -> started +12t [T 12.27 P 9.57 B 14.31]
t=722 A1 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=58) [T 11.65 P 8.54 B 14.02]
t=743 A0 process(input_slot=1,station=0) -> started +20t STALE(ended,age=46) [T 11.14 P 7.72 B 13.79]
t=765 A1 process(input_slot=1,station=0) -> started +21t STALE(ended,age=42) [T 10.62 P 6.85 B 13.54]
t=784 A0 observe() -> ok +18t [T 10.18 P 6.14 B 13.34]
t=797 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=31) [T 9.85 P 8.59 B 13.19]
t=812 A1 deposit(target=0,slot=1) -> success +14t [T 9.49 P 11.00 B 13.02]
t=834 A0 deposit(target=0,slot=0) -> success +21t [T 11.96 P 10.13 B 12.78]
t=848 A0 deposit(target=0,slot=1) -> success +13t [T 14.62 P 9.58 B 12.63]
t=859 A0 process(input_slot=2,station=0) -> started +10t [T 14.36 P 9.15 B 12.51]
t=873 A1 process(input_slot=2,station=0) -> started +13t [T 14.02 P 8.60 B 12.35]
t=886 A0 process(input_slot=3,station=0) -> started +12t STALE(ended,age=26) [T 13.71 P 8.09 B 12.21]
t=898 A1 process(input_slot=3,station=0) -> started +11t STALE(ended,age=24) [T 13.42 P 7.62 B 12.08]
t=913 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=26) [T 13.06 P 7.02 B 13.91]
t=926 A0 deposit(target=0,slot=1) -> success +12t [T 12.75 P 6.51 B 15.77]
t=938 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=39) [T 12.46 P 9.04 B 15.63]
t=952 A1 deposit(target=0,slot=1) -> success +13t [T 12.13 P 11.49 B 15.48]
t=965 A0 move_to(target_zone=1) -> pending +12t [T 11.82 P 10.98 B 15.34]
t=984 A1 move_to(target_zone=3) -> pending +18t [T 11.36 P 10.23 B 15.13]
t=999 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=33) [T 11.00 P 9.64 B 14.96]
t=1012 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 10.69 P 9.13 B 14.82]
t=1027 A0 gather(resource_node=7) -> started +14t STALE(ended,age=27) [T 10.33 P 8.54 B 14.65]
t=1041 A1 gather(resource_node=10) -> started +13t STALE(ended,age=28) [T 9.99 P 7.99 B 14.50]
t=1061 A0 gather(resource_node=8) -> started +19t STALE(ended,age=33) [T 9.51 P 7.20 B 14.28]
t=1076 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=34) [T 9.15 P 6.61 B 14.11]
t=1088 A0 gather(resource_node=8) -> started +11t STALE(ended,age=26) [T 8.86 P 6.14 B 13.98]
t=1102 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 8.53 P 5.59 B 13.82]
t=1114 A0 observe() -> ok +11t [T 8.26 P 5.15 B 13.70]
t=1130 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +16t STALE(ended,age=27) [T 7.86 P 4.48 B 13.51]
t=1147 A1 deposit(target=0,slot=2) -> success +16t [T 7.45 P 6.81 B 13.33]
t=1161 A1 process(input_slot=1,station=0) -> started +13t [T 7.11 P 6.26 B 13.17]
t=1177 A0 move_to(target_zone=0) -> pending +15t [T 6.73 P 5.63 B 13.00]
t=1287 A1 observe() -> ok +9t [T 4.11 P 1.34 B 11.79]
t=1307 A1 deposit(target=0,slot=0) -> success +20t [T 3.61 P 3.52 B 11.56]
t=1321 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=143) [T 3.27 P 2.97 B 11.41]
t=1335 A1 move_to(target_zone=3) -> pending +13t [T 2.94 P 2.41 B 11.25]
t=1348 A0 observe() -> ok +12t [T 2.65 P 1.94 B 11.12]
t=1356 A0 deposit(target=0,slot=0) -> success +8t [T 5.43 P 1.59 B 11.02]
t=1366 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=30) [T 5.19 P 1.19 B 10.91]
t=1376 A0 process(input_slot=1,station=0) -> started +9t [T 4.95 P 0.80 B 10.80]
t=1391 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=24) [T 4.59 P 0.21 B 10.63]
t=1410 A0 observe() -> ok +18t [T 4.16 P 0.00 B 10.43]
t=1420 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 3.90 P 0.00 B 10.31]
t=1432 A0 deposit(target=0,slot=0) -> success +11t [T 6.61 P 0.00 B 10.18]
t=1445 A1 observe() -> ok +12t [T 6.32 P 0.00 B 10.05]
t=1454 A1 deposit(target=0,slot=1) -> success +9t [T 6.08 P 2.96 B 9.94]
t=1475 A1 move_to(target_zone=3) -> pending +20t [T 5.58 P 2.13 B 9.71]
t=1486 A0 process(input_slot=2,station=0) -> started +10t [T 5.31 P 1.70 B 9.58]
t=1497 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=21) [T 5.05 P 1.27 B 9.46]
t=1506 A0 observe() -> ok +8t [T 4.86 P 0.95 B 9.37]
t=1518 A1 gather(resource_node=10) -> started +12t STALE(ended,age=20) [T 4.54 P 0.44 B 9.23]
t=1528 A0 deposit(target=0,slot=0) -> success +9t [T 4.30 P 0.05 B 11.12]
t=1539 A1 gather(resource_node=10) -> started +10t STALE(ended,age=20) [T 4.04 P 0.00 B 11.00]
t=1554 A0 process(input_slot=3,station=0) -> started +14t [T 3.68 P 0.00 B 10.83]
t=1567 A1 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 3.37 P 0.00 B 10.69]
t=1579 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 3.08 P 0.00 B 10.56]
t=1591 A0 observe() -> ok +11t [T 2.82 P 0.00 B 10.44]
t=1604 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=24) [T 2.48 P 0.00 B 10.28]
t=1618 A0 deposit(target=0,slot=0) -> success +13t [T 2.14 P 0.00 B 12.13]
t=1629 A0 move_to(target_zone=1) -> pending +10t [T 1.88 P 0.00 B 12.01]
t=1640 A1 observe() -> ok +10t [T 1.64 P 0.00 B 11.89]
t=1657 A1 deposit(target=0,slot=0) -> success +17t [T 1.21 P 2.96 B 11.70]
t=1670 A1 process(input_slot=1,station=0) -> started +12t [T 0.90 P 2.45 B 11.55]
t=1684 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=54) [T 0.56 P 1.90 B 11.40]
t=1695 A1 observe() -> ok +10t [T 0.32 P 1.50 B 11.29]
t=1705 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=20) [T 0.06 P 1.07 B 11.17]
t=1718 A1 deposit(target=0,slot=0) -> success +12t [T 0.00 P 3.56 B 11.02]
t=1732 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 0.00 P 3.01 B 10.87]
t=1750 A1 process(input_slot=2,station=0) -> started +17t [T 0.00 P 2.30 B 10.67]
t=1769 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=36) [T 0.00 P 1.55 B 10.46]
t=1782 A0 deposit(target=0,slot=1) -> success +12t [T 2.98 P 1.04 B 10.32]
t=1797 A1 observe() -> ok +14t [T 2.64 P 0.49 B 10.16]
t=1808 A1 deposit(target=0,slot=0) -> success +11t [T 2.35 P 3.02 B 10.03]
t=1826 A0 move_to(target_zone=1) -> pending +17t [T 1.92 P 2.31 B 9.83]
t=1843 A1 process(input_slot=3,station=0) -> started +16t [T 1.51 P 1.64 B 9.64]
t=1864 A0 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=37) [T 1.01 P 0.81 B 9.41]
t=1879 A1 observe() -> ok +14t [T 0.67 P 0.26 B 9.26]
t=1897 A1 deposit(target=0,slot=0) -> success +18t [T 0.22 P 2.96 B 9.05]
t=1912 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=47) [T 0.00 P 2.37 B 8.88]
t=1928 A1 move_to(target_zone=3) -> pending +15t [T 0.00 P 1.74 B 8.70]
t=1944 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=31) [T 0.00 P 1.11 B 8.53]
t=1958 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=29) [T 0.00 P 0.56 B 8.37]
t=1971 A0 observe() -> ok +12t [T 0.00 P 0.09 B 8.24]
t=1985 A0 deposit(target=0,slot=1) -> success +14t [T 2.98 P 0.00 B 8.08]
t=2006 A1 gather(resource_node=10) -> started +20t STALE(ended,age=47) [T 2.47 P 0.00 B 7.84]
t=2030 A1 gather(resource_node=10) -> started +23t STALE(ended,age=23) [T 1.90 P 0.00 B 7.58]
t=2049 A1 observe() -> ok +18t [T 1.46 P 0.00 B 7.38]
t=2061 A1 move_to(target_zone=0) -> pending +12t [T 1.15 P 0.00 B 7.24]
t=2080 A0 move_to(target_zone=1) -> pending +18t [T 0.70 P 0.00 B 7.03]
t=2093 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=31) [T 0.38 P 0.00 B 6.88]
t=2116 A1 observe() -> ok +22t [T 0.00 P 0.00 B 6.64]
t=2127 A1 deposit(target=0,slot=3) -> success +11t [T 0.00 P 2.96 B 6.51]
t=2149 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=68) [T 0.00 P 2.09 B 6.26]
t=2172 A0 observe() -> ok +22t [T 0.00 P 1.23 B 6.02]
t=2186 A0 move_to(target_zone=0) -> pending +14t [T 0.00 P 0.64 B 5.86]
