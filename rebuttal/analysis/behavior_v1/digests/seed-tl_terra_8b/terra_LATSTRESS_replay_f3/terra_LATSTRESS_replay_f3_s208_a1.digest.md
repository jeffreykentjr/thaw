## H. HEADER
t=0-3107 unit_id=seed-tl_terra_8b/terra_LATSTRESS_replay_f3/s208_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=208
t=0-3107 outcome=loss survival=3107/3500 realized_gap=15.13 cv=0.63 turns: decision=219 dispatch=200 dispatch_all=200 observe=16 clock=0 get_rules=0 no_tool=0 fail=3
t=0-3107 compactions=2 (summary capped 1, unavailable 0) deposits by 2000/4000/8000/final=40/52/52/52 cost_usd=3.879 censored=False infra_excluded=False
t=0-3107 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3107 digest_version=1.1 est_tokens=9845 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=350 10% T=20.6/30 P=17.2/30 B=16.1/30 I=100.0
t=680 20% T=21.7/30 P=16.2/30 B=14.5/30 I=100.0
t=1039 30% T=22.1/30 P=8.1/30 B=14.5/30 I=100.0
t=1391 40% T=19.6/30 P=6.3/30 B=10.6/30 I=100.0
t=1734 50% T=20.4/30 P=4.7/30 B=8.9/30 I=100.0
t=2094 60% T=14.7/30 P=2.6/30 B=6.9/30 I=100.0
t=2435 70% T=9.6/30 P=0.0/30(OFF) B=3.1/30 I=73.9
t=2791 80% T=7.0/30 P=0.0/30(OFF) B=1.2/30 I=54.7
t=2522 thermal first < 25% of max (7.47/30)
t=2970 thermal first < 10% of max (2.72/30)
t=1066 power first < 25% of max (7.04/30)
t=2094 power first < 10% of max (2.58/30)
t=1865 biofilter first < 25% of max (7.41/30)
t=2455 biofilter first < 10% of max (2.90/30)
t=3090-3107 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z3 gather
t=2337-2465 power OFFLINE 128t | at onset: A0 Z0 deposit:success, A1 Z3 move
t=2617-2669 power OFFLINE 52t | at onset: A0 Z0 process:started, A1 Z0 move
t=2751-2815 power OFFLINE 64t | at onset: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=2900-2970 power OFFLINE 70t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=3047-3107 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=3090-3107 biofilter OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z3 gather
t=2337 integrity first < 100 (88.60)
t=3107 integrity floor 0.00
t=3107 DEATH killing lane(s): thermal, power, biofilter

## T. TRIP/CYCLE TABLE
t=34-372 A0.C1 Z0>Z1 19t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 18t | process x4 | deposit x3 thermal [T 15.1->21.1] deposit x1 biofilter [B 16.1->18.0] | idle 262t in 15 spans (long: t=111-141,t=231-258,t=286-328) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=373-725 A0.C2 Z0>Z1 21t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 20t | process x4 | deposit x3 thermal [T 15.9->22.4] deposit x1 biofilter [B 14.5->16.2] | idle 277t in 14 spans (long: t=410-441,t=591-623,t=669-710) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=726-1065 A0.C3 Z0>Z1 26t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 14t | process x4 | deposit x3 thermal [T 16.3->22.1] deposit x1 biofilter [B 13.1->15.0] | idle 264t in 14 spans (long: t=808-833,t=837-864,t=1039-1065) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1066-1484 A0.C4 Z0>Z1 87t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 20t | process x4 | deposit x3 thermal [T 14.6->21.9] deposit x1 biofilter [B 9.8->11.7] | idle 343t in 14 spans (long: t=1081-1175,t=1179-1206,t=1210-1246,t=1250-1280,t=1333-1360) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1485-1893 A0.C5 Z0>Z1 21t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 21t | process x4 | deposit x3 thermal [T 16.5->21.5] deposit x1 biofilter [B 7.4->9.2] | idle 333t in 14 spans (long: t=1518-1549,t=1553-1584,t=1688-1719,t=1720-1753,t=1759-1813,t=1832-1879) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1894-2738 A0.C6 Z0>Z1 26t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 17t | process x5 | deposit x3 thermal [T 12.0->8.9] deposit x1 biofilter [B 2.6->4.5] | idle 752t in 16 spans (long: t=1936-1980,t=1984-2009,t=2013-2045,t=2049-2076,t=2092-2192,t=2198-2253,t=2254-2359,t=2379-2416,t=2427-2493,t=2494-2545,t=2551-2589,t=2590-2616,t=2622-2713) | turns: 15 dispatch, 3 observe, 0 clock, 1 fail
t=2739-2925 A0.C7 Z0>Z1 24t | gather x1 node8 xeno | >Z0 24t | process x1 | deposit x1 biofilter [B 0.5->2.4] | idle 144t in 5 spans (long: t=2832-2861,t=2862-2925) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2926-3107 A0.C8 Z0>Z1 32t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 30t | process x1 | idle 120t in 5 spans (long: t=2941-2989) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-3107 A0 SUMMARY cycles=8 slots/trip={1: 1, 3: 1, 4: 6} lane_mix={'thermal': 20, 'biofilter': 8} mean_cycle=383t idle=2495t (80.3% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 16, 'gather': 28, 'process': 27, 'deposit': 27}
t=42-429 A1.C1 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 16.1->20.5] | idle 320t in 14 spans (long: t=53-78,t=125-151,t=208-237,t=254-315,t=316-349,t=355-383) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=430-846 A1.C2 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 13.7->16.8] | idle 349t in 14 spans (long: t=520-546,t=609-637,t=643-679,t=680-738,t=764-791,t=817-846) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=847-1271 A1.C3 Z0>Z3 18t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 4.6->11.5] | idle 357t in 14 spans (long: t=907-943,t=947-982,t=986-1025,t=1057-1152) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1272-1573 A1.C4 Z0>Z3 26t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 4.1->11.5] | idle 234t in 14 spans (long: t=1321-1348,t=1352-1380,t=1384-1410) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1574-1957 A1.C5 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 3.4->8.4] | idle 316t in 14 spans (long: t=1598-1625,t=1650-1703,t=1707-1733,t=1804-1838,t=1839-1864,t=1870-1905) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1958-2208 A1.C6 Z0>Z4 23t | gather x2 node11x2 cryo 5u | >Z0 31t | process x2 | deposit x2 power [P 1.1->3.1] | idle 184t in 9 spans (long: t=2000-2026,t=2030-2062,t=2084-2110,t=2182-2208) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=2209-2534 A1.C7 Z0>Z3 45t | gather x2 node10x2 cryo 5u | >Z0 20t | process x2 | deposit x2 power [P 0.0->3.7] | idle 275t in 8 spans (long: t=2220-2347,t=2408-2434,t=2481-2521) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=2535-2687 A1.C8 Z0>Z3 11t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 113t in 5 spans (long: t=2564-2603,t=2641-2668) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=2688-2839 A1.C9 Z0>Z3 13t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 112t in 5 spans (long: t=2699-2724,t=2785-2814) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2840-3002 A1.C10 Z0>Z3 11t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 123t in 4 spans (long: t=2910-2969,t=2970-3002) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=3003-3107 A1.C11 Z0>Z3 14t | gather x2 node10x2 cryo | idle 53t in 2 spans (long: t=3014-3046) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-3107 A1 SUMMARY cycles=11 slots/trip={1: 3, 2: 3, 4: 5} lane_mix={'power': 29} mean_cycle=278t idle=2436t (78.4% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 21, 'gather': 29, 'process': 27, 'deposit': 28}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=18 max=44 over 219 turns
t=0 E.2 STALE-basis dispatches: 133/203 dispatch turns (basis action already ended: 100; arrival bets while basis showed en route: 33; failed among stale: 3; basis age p50=28 max=138 ticks). Per-dispatch flags are in the step list.
t=258 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=226); STALE basis t=226 showed process in flight, ended ~t=231
t=1127 E.4 compaction #1 tokens_before=120352 summary=ok
t=2131 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2111); STALE basis t=2111 showed process in flight, ended ~t=2116
t=2337-2465 E.6 integrity 100.0->69.5 over 10 steps (declining)
t=2337 E.7 compaction #2 tokens_before=121311 summary=CAPPED (3026 chars kept)
t=2337 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 move
t=2348 E.9 n_offline 0->1
t=2378 E.10 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2360); STALE basis t=2360 showed process in flight, ended ~t=2370
t=2465 E.11 power back ONLINE (offline since t=2337)
t=2465 E.12 n_offline 1->0
t=2617-2669 E.13 integrity 69.5->61.7 over 5 steps (declining)
t=2617 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=2617 E.15 n_offline 0->1
t=2669 E.16 power back ONLINE (offline since t=2617)
t=2669 E.17 n_offline 1->0
t=2751-2815 E.18 integrity 61.7->51.2 over 6 steps (declining)
t=2751 E.19 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.09 move:pending
t=2751 E.20 n_offline 0->1
t=2815 E.21 power back ONLINE (offline since t=2751)
t=2815 E.22 n_offline 1->0
t=2900-2970 E.23 integrity 51.2->39.4 over 4 steps (declining)
t=2900 E.24 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=2900 E.25 n_offline 0->1
t=2970 E.26 power back ONLINE (offline since t=2900)
t=2970 E.27 n_offline 1->0
t=3047-3107 E.28 integrity 39.4->0.0 over 5 steps (declining)
t=3047 E.29 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=3047 E.30 n_offline 0->1
t=3090 E.31 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=3090 E.32 biofilter OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=3090 E.33 n_offline 1->3
t=3107 E.34 terminal_state -> terminal_loss
t=2861-3107 TERMINAL SEGMENT (last 15 decision turns):
t=2861 A0 deposit(target=0,slot=1) -> success +10t [T 5.31 P 1.11 B 2.40]
t=2873 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=33) [T 5.02 P 0.64 B 2.27]
t=2887 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 4.69 P 0.09 B 2.12]
t=2899 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=11) [T 4.40 P 0.00 B 1.98]
t=2925 A0 move_to(target_zone=1) -> pending +25t [T 3.78 P 0.00 B 1.70]
t=2958 A1 observe() -> ok +32t [T 3.01 P 0.00 B 1.34]
t=2969 A1 deposit(target=0,slot=1) -> success +11t [T 2.72 P 2.96 B 1.21]
t=2989 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=63) [T 2.24 P 2.17 B 0.99]
t=3002 A1 move_to(target_zone=3) -> pending +12t [T 1.93 P 1.66 B 0.85]
t=3016 A0 gather(resource_node=7) -> started +13t STALE(ended,age=26) [T 1.59 P 1.11 B 0.69]
t=3033 A0 gather(resource_node=8) -> started +16t STALE(ended,age=16) [T 1.18 P 0.44 B 0.51]
t=3046 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=43) [T 0.87 P 0.00 B 0.36]
t=3059 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 0.56 P 0.00 B 0.22]
t=3071 A1 gather(resource_node=10) -> started +11t STALE(ended,age=24) [T 0.27 P 0.00 B 0.09]
t=3089 A0 process(input_slot=2,station=0) -> started +17t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 0.00]
t=2925-3107 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2925 A0 move_to(target_zone=1) -> pending +25t [T 3.78 P 0.00 B 1.70]
t=2969 A1 deposit(target=0,slot=1) -> success +11t [T 2.72 P 2.96 B 1.21]
t=2989 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=63) [T 2.24 P 2.17 B 0.99]
t=3002 A1 move_to(target_zone=3) -> pending +12t [T 1.93 P 1.66 B 0.85]
t=3016 A0 gather(resource_node=7) -> started +13t STALE(ended,age=26) [T 1.59 P 1.11 B 0.69]
t=3033 A0 gather(resource_node=8) -> started +16t STALE(ended,age=16) [T 1.18 P 0.44 B 0.51]
t=3046 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=43) [T 0.87 P 0.00 B 0.36]
t=3059 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 0.56 P 0.00 B 0.22]
t=3071 A1 gather(resource_node=10) -> started +11t STALE(ended,age=24) [T 0.27 P 0.00 B 0.09]
t=3089 A0 process(input_slot=2,station=0) -> started +17t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 0.00]

## C. CONTROLLER TURN USE
t=0-350 dispatch=25 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:11
t=350-700 dispatch=27 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:13
t=700-1050 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:10
t=1050-1400 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:13
t=1400-1750 dispatch=29 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:15
t=1750-2100 dispatch=22 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:12
t=2100-2450 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:9
t=2450-2800 dispatch=20 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:12
t=2800-3150 dispatch=17 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=12-18 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1127 S.1 compaction #1 tokens_before=120352 checkpoint_tick=1066 summary=ok (2536 chars verbatim below)
t=1127 S.1 | We are in a stable endurance loop at roughly tick 1066. The goal is to survive 3500 ticks. All subsystems remain online; integrity has stayed 100. No corruption, fauna, or leviathans encountered. Thaw is still 0.00 everywhere, so thaw-gated Z5/Z6 resources remain inaccessible.
t=1127 S.1 | 
t=1127 S.1 | Plan: maintain parallel supply lanes:
t=1127 S.1 | - Agent 0 handles Z1: gather three GeothermalOre + one XenofloraSample per trip, return to Z0, process/deposit. Ore yields 3 HeatCell per 5-unit, q=.7 slot; xen yields 2 FilterCompound. This keeps Thermal and Biofilter safe.
t=1127 S.1 | - Agent 1 handles Z3: gather four CryoCrystal per trip, return to Z0, process/deposit. Each crystal slot yields 3 FuelRod (q=.9). Power has the fastest drain and must be watched most closely.
t=1127 S.1 | 
t=1127 S.1 | Current state:
t=1127 S.1 | - Agent 0 is ON route R0 from Z0 to Z1, headed to Z1, energy ~98.7, empty inventory. It was dispatched at tick 1066; after arrival, gather node 7 three times and node 8 once, then return Z0.
t=1127 S.1 | - Agent 1 is at Z0, processing a CryoCrystal slot (last trip), energy ~97.8, inventory contains remaining crystals. Its active processing should soon finish; deposit output (usually appears in slot 0, even if processing input was another slot), then process/deposit remaining crystal slots one by one. After all are deposited, send it back to Z3.
t=1127 S.1 | - Base around tick 1066: Thermal 21.4/30, Power 7.0/30, Biofilter 14.2/30. All healthy/online. Prioritize Agent 1’s FuelRod processing/deposits immediately because Power is low (though enough runway). Power buffer was allowed down to ~7 without issue; do not let it reach 0 because processing doubles and integrity cascade starts.
t=1127 S.1 | 
t=1127 S.1 | Map/resources:
t=1127 S.1 | - Z1 nodes: GeothermalOre node 7 and XenofloraSample node 8, both always accessible, q~0.7. Ore has fallen to ~53 due to repeated harvesting but regens; xen ~80.
t=1127 S.1 | - Z3 CryoCrystal node 10, always accessible, q~0.9. Quantity has dropped to ~41 but regens and remains sufficient currently.
t=1127 S.1 | - Z2 Ore node9 q~0.5 but unused. Z4 crystal node11 q~0.8 but farther. Later thaw may unlock Z5 xen/crystal and Z6 q=1 ore; monitor thaw.
t=1127 S.1 | - Processing output tends to occupy first empty slot (often slot 0), not necessarily the input slot. Check/deposit slot 0 first; failed one deposit earlier from assuming output stayed in input slot.
t=1127 S.1 | 
t=1127 S.1 | Operational rhythm:
t=1127 S.1 | Use nonblocking commands; actions generally finish during replay latency. Avoid redundant observes. Process/deposit Agent 1’s crystals promptly, then Agent 0’s return inventory. Keep buffers around 15+; dispatch outbound agents once inventories are cleared.
t=2337 S.2 compaction #2 tokens_before=121311 checkpoint_tick=2254 summary=capped (3026 chars verbatim below)
t=2337 S.2 | We are at tick 2254, still alive with integrity 100 and all three subsystems technically online, but Power is extremely urgent: buffer 0.282/30 and will go offline almost immediately. Thermal 13.90, Biofilter 5.12. Thaw remains 0.00 in all zones; Z5/Z6 inaccessible. No fauna, leviathans, or corruption encountered.
t=2337 S.2 | 
t=2337 S.2 | Core plan:
t=2337 S.2 | - Agent 0 remains the thermal/bio lane: Z1 gather 3 GeothermalOre + 1 Xenoflora per trip; at outpost process/deposit all. Each ore q~0.7 gives 3 HeatCell; xen q~0.7 gives 2 FilterCompound.
t=2337 S.2 | - Agent 1 is power lane. Initially Z3 q~0.9 crystals gave 3 FuelRods, but Z3 was depleted down near 15–25. I briefly used Z4, which is full but q~0.8 and only gives 2 FuelRods per 5 raw. Return path Z4→Z3→Z0 is substantially longer and nearly caused power failure. Agent1 is now back at Z3, which has regenerated to ~26.9 q~0.9; use Z3 again.
t=2337 S.2 | 
t=2337 S.2 | Important mechanics learned:
t=2337 S.2 | - Processing output can appear in any empty slot, commonly slot 0 but after processing a later input may appear in a different free slot (example fuel output appeared slot2). Always inspect available depositable slots / inventory before depositing.
t=2337 S.2 | - Replayed latency can jump 10–45 ticks, so process/deposit Power inventory urgently. Power going offline doubles process time, worsens recovery.
t=2337 S.2 | - Node 7 Ore dropped as low as 25 but regens slowly; now ~29.4. Still viable. Node8 xen ~79.5. Z3 crystal ~26.9 and regenerating. Z4 crystal ~116 q=.8 and plentiful but worse yield/distance.
t=2337 S.2 | 
t=2337 S.2 | Current agents:
t=2337 S.2 | - Agent0 at Z0, energy 100, inventory:
t=2337 S.2 |   slot1 GeothermalOre 5 q=.7
t=2337 S.2 |   slot2 GeothermalOre 5 q=.7
t=2337 S.2 |   slot3 XenofloraSample 5 q=.7
t=2337 S.2 |   slot0 empty.
t=2337 S.2 |   It just deposited first processed HeatCell from this return. Next action should NOT prioritize Agent0 processing over Power recovery; its process actions might not prevent agent1 work (separate agents), but Power buffer is nearly 0.
t=2337 S.2 | - Agent1 at Z3, energy 86.24, empty inventory, just arrived from Z0 (action move complete), ready to gather node10. It must gather crystals rapidly, but travel back is ~11 ticks. Power will likely go offline before it returns.
t=2337 S.2 | 
t=2337 S.2 | Critical immediate tactical issue:
t=2337 S.2 | Power 0.282. There is no processed FuelRod currently at base. Agent1 needs to gather from Z3 then return/process. This will be a period of Power-offline; avoid panic, process duration will become 10 ticks. Keep it to one offline subsystem: Thermal/Bio remain buffered. Agent0 should process/deposit its xen before Biofilter reaches 0 (currently 5.1, ~450 ticks runway) and can replenish Thermal too. Once agent1 returns, process/deposit its crystals immediately and repeatedly until Power >10. At Z3 gather four slots if crystal amount permits (currently 26.9 → likely 4x5 possible); q .9 yields 3 rods each.
t=2337 S.2 | 
t=2337 S.2 | Recent exact state:
t=2337 S.2 | Base: thermal 13.9036, power .28246, biofilter 5.1163, integrity 100, all operational (Power about to offline).
t=2337 S.2 | Agent0 Z0 inventory [empty, Ore5, Ore5, Xen5], idle after deposit.
t=2337 S.2 | Agent1 Z3 empty, ready to gather node10.
t=2337 S.2 | Node quantities: Z1 node7 Ore 29.36 q.7007

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=18 A1 observe() -> ok +6t [T 19.57 P 24.29 B 19.80]
t=33 A0 move_to(target_zone=1) -> pending +15t [T 19.18 P 23.66 B 19.62]
t=41 A1 move_to(target_zone=3) -> pending +7t [T 18.99 P 23.35 B 19.54]
t=53 A0 observe() -> ok +11t [T 18.73 P 22.91 B 19.41]
t=67 A0 gather(resource_node=7) -> started +14t [T 18.37 P 22.32 B 19.25]
t=78 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=36) [T 18.10 P 21.89 B 19.13]
t=89 A0 gather(resource_node=7) -> started +10t STALE(ended,age=21) [T 17.84 P 21.46 B 19.01]
t=98 A1 gather(resource_node=10) -> started +8t STALE(ended,age=19) [T 17.62 P 21.10 B 18.91]
t=107 A0 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 17.41 P 20.75 B 18.81]
t=121 A1 gather(resource_node=10) -> started +13t STALE(ended,age=22) [T 17.07 P 20.20 B 18.65]
t=141 A0 gather(resource_node=8) -> started +19t STALE(ended,age=33) [T 16.59 P 19.41 B 18.43]
t=151 A1 gather(resource_node=10) -> started +9t STALE(ended,age=29) [T 16.35 P 19.02 B 18.32]
t=161 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 16.11 P 18.62 B 18.21]
t=170 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 15.90 P 18.27 B 18.11]
t=180 A0 observe() -> ok +9t [T 15.68 P 17.92 B 18.01]
t=191 A0 process(input_slot=0,station=0) -> started +11t [T 15.39 P 17.44 B 17.88]
t=202 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=31) [T 15.13 P 17.01 B 17.76]
t=213 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 17.86 P 16.58 B 17.64]
t=225 A0 process(input_slot=1,station=0) -> started +11t [T 17.58 P 16.10 B 17.51]
t=237 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 17.29 P 18.63 B 17.37]
t=248 A1 process(input_slot=1,station=0) -> started +10t [T 17.02 P 18.20 B 17.25]
t=258 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=32) [T 16.78 P 17.81 B 17.14]
t=268 A0 deposit(target=0,slot=0) -> success +9t [T 19.54 P 17.41 B 17.03]
t=280 A0 process(input_slot=2,station=0) -> started +11t [T 19.26 P 16.94 B 16.90]
t=315 A1 deposit(target=0,slot=0) -> success +34t STALE(ended,age=66) [T 18.42 P 18.56 B 16.51]
t=328 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=47) [T 21.10 P 18.05 B 16.37]
t=339 A0 process(input_slot=3,station=0) -> started +10t [T 20.84 P 17.62 B 16.25]
t=349 A1 process(input_slot=2,station=0) -> started +9t [T 20.60 P 17.22 B 16.14]
t=360 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 20.34 P 16.79 B 18.01]
t=372 A0 move_to(target_zone=1) -> pending +11t [T 20.05 P 16.32 B 17.88]
t=383 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=33) [T 19.78 P 18.89 B 17.76]
t=393 A1 process(input_slot=3,station=0) -> started +9t [T 19.54 P 18.49 B 17.65]
t=406 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=33) [T 19.23 P 17.98 B 17.51]
t=418 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 18.94 P 20.51 B 17.37]
t=429 A1 move_to(target_zone=3) -> pending +10t [T 18.68 P 20.08 B 17.25]
t=441 A0 gather(resource_node=7) -> started +11t STALE(ended,age=34) [T 18.39 P 19.60 B 17.12]
t=452 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=22) [T 18.13 P 19.17 B 17.00]
t=462 A0 gather(resource_node=7) -> started +9t STALE(ended,age=20) [T 17.89 P 18.78 B 16.89]
t=472 A1 gather(resource_node=10) -> started +9t STALE(ended,age=19) [T 17.65 P 18.38 B 16.78]
t=482 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 17.41 P 17.99 B 16.67]
t=493 A1 gather(resource_node=10) -> started +10t STALE(ended,age=20) [T 17.14 P 17.56 B 16.55]
t=505 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=22) [T 16.86 P 17.08 B 16.41]
t=516 A1 gather(resource_node=10) -> started +10t STALE(ended,age=22) [T 16.59 P 16.65 B 16.29]
t=526 A0 observe() -> ok +9t [T 16.38 P 16.30 B 16.19]
t=536 A0 process(input_slot=0,station=0) -> started +10t [T 16.11 P 15.86 B 16.07]
t=546 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 15.87 P 15.47 B 15.96]
t=557 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 18.61 P 15.04 B 15.84]
t=568 A0 process(input_slot=1,station=0) -> started +10t [T 18.34 P 14.60 B 15.72]
t=578 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=31) [T 18.10 P 14.21 B 15.61]
t=590 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 20.82 P 13.74 B 15.48]
t=608 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=29) [T 20.38 P 16.03 B 15.28]
t=623 A0 process(input_slot=2,station=0) -> started +14t [T 20.02 P 15.44 B 15.11]
t=637 A1 process(input_slot=1,station=0) -> started +13t [T 19.69 P 14.89 B 14.96]
t=650 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 22.38 P 14.38 B 14.81]
t=663 A0 process(input_slot=3,station=0) -> started +12t [T 22.06 P 13.86 B 14.67]
t=679 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=41) [T 21.68 P 16.24 B 14.49]
t=710 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=46) [T 20.94 P 15.02 B 16.15]
t=725 A0 move_to(target_zone=1) -> pending +14t [T 20.58 P 14.42 B 15.99]
t=738 A1 process(input_slot=2,station=0) -> started +12t [T 20.26 P 13.91 B 15.84]
t=751 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 19.95 P 13.40 B 15.70]
t=763 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 19.66 P 15.93 B 15.57]
t=778 A0 gather(resource_node=7) -> started +14t STALE(ended,age=26) [T 19.30 P 15.34 B 15.40]
t=791 A1 process(input_slot=3,station=0) -> started +12t [T 18.99 P 14.83 B 15.26]
t=804 A0 gather(resource_node=7) -> started +12t STALE(ended,age=25) [T 18.68 P 14.32 B 15.11]
t=816 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 18.39 P 16.84 B 14.98]
t=833 A0 gather(resource_node=8) -> started +16t STALE(ended,age=28) [T 17.98 P 16.17 B 14.79]
t=846 A1 move_to(target_zone=3) -> pending +12t [T 17.67 P 15.66 B 14.65]
t=864 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=30) [T 17.24 P 14.95 B 14.45]
t=878 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=31) [T 16.90 P 14.40 B 14.30]
t=890 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=25) [T 16.62 P 13.93 B 14.16]
t=903 A1 gather(resource_node=10) -> started +12t STALE(ended,age=24) [T 16.30 P 13.42 B 14.02]
t=915 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 19.02 P 12.95 B 13.89]
t=929 A0 process(input_slot=1,station=0) -> started +13t [T 18.68 P 12.40 B 13.73]
t=943 A1 gather(resource_node=10) -> started +13t STALE(ended,age=39) [T 18.34 P 11.84 B 13.58]
t=957 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 21.01 P 11.29 B 13.42]
t=970 A0 process(input_slot=3,station=0) -> started +12t [T 20.70 P 10.78 B 13.28]
t=982 A1 gather(resource_node=10) -> started +11t STALE(ended,age=38) [T 20.41 P 10.31 B 13.15]
t=995 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 20.10 P 9.80 B 15.00]
t=1010 A0 process(input_slot=2,station=0) -> started +14t [T 19.74 P 9.21 B 14.84]
t=1025 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=42) [T 19.38 P 8.62 B 14.67]
t=1038 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=27) [T 22.06 P 8.10 B 14.53]
t=1051 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=25) [T 21.75 P 7.59 B 14.39]
t=1065 A0 move_to(target_zone=1) -> pending +13t [T 21.42 P 7.04 B 14.23]
t=1152 A1 deposit(target=0,slot=0) -> success +25t STALE(ended,age=100) [T 19.33 P 6.62 B 13.27]
t=1165 A1 process(input_slot=1,station=0) -> started +12t [T 19.02 P 6.11 B 13.13]
t=1175 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=109) [T 18.78 P 5.71 B 13.02]
t=1185 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 18.54 P 8.32 B 12.91]
t=1196 A1 process(input_slot=2,station=0) -> started +10t [T 18.27 P 7.89 B 12.79]
t=1206 A0 gather(resource_node=7) -> started +9t STALE(ended,age=30) [T 18.03 P 7.49 B 12.68]
t=1226 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=29) [T 17.55 P 9.71 B 12.45]
t=1237 A1 process(input_slot=3,station=0) -> started +10t [T 17.29 P 9.27 B 12.33]
t=1246 A0 gather(resource_node=7) -> started +8t STALE(ended,age=39) [T 17.07 P 8.92 B 12.23]
t=1257 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=19) [T 16.81 P 11.49 B 12.11]
t=1271 A1 move_to(target_zone=3) -> pending +13t [T 16.47 P 10.93 B 11.96]
t=1280 A0 gather(resource_node=8) -> started +8t STALE(ended,age=33) [T 16.26 P 10.58 B 11.86]
t=1297 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 15.85 P 9.91 B 11.67]
t=1307 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=35) [T 15.61 P 9.52 B 11.56]
t=1317 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 15.37 P 9.12 B 11.45]
t=1327 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=29) [T 15.13 P 8.73 B 11.34]
t=1348 A1 gather(resource_node=10) -> started +20t STALE(ended,age=30) [T 14.62 P 7.90 B 11.11]
t=1360 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=32) [T 17.34 P 7.43 B 10.97]
t=1370 A0 process(input_slot=1,station=0) -> started +9t [T 17.10 P 7.04 B 10.86]
t=1380 A1 gather(resource_node=10) -> started +9t STALE(ended,age=31) [T 16.86 P 6.64 B 10.75]
t=1390 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 19.62 P 6.25 B 10.64]
t=1400 A0 process(input_slot=2,station=0) -> started +9t [T 19.38 P 5.86 B 10.53]
t=1410 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=29) [T 19.14 P 5.46 B 10.42]
t=1421 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 21.87 P 5.03 B 10.30]
t=1433 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=22) [T 21.58 P 4.56 B 10.17]
t=1444 A0 process(input_slot=3,station=0) -> started +10t [T 21.32 P 4.12 B 10.05]
t=1454 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 21.08 P 6.73 B 9.94]
t=1464 A1 process(input_slot=1,station=0) -> started +9t [T 20.84 P 6.34 B 9.83]
t=1474 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 20.60 P 5.94 B 11.72]
t=1484 A0 move_to(target_zone=1) -> pending +9t [T 20.36 P 5.55 B 11.61]
t=1494 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 20.12 P 8.16 B 11.50]
t=1505 A1 process(input_slot=2,station=0) -> started +10t [T 19.86 P 7.72 B 11.37]
t=1514 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=29) [T 19.64 P 7.37 B 11.27]
t=1525 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=19) [T 19.38 P 9.94 B 11.15]
t=1536 A1 process(input_slot=3,station=0) -> started +10t [T 19.11 P 9.50 B 11.03]
t=1549 A0 gather(resource_node=7) -> started +12t STALE(ended,age=34) [T 18.80 P 8.99 B 10.89]
t=1561 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 18.51 P 11.52 B 10.76]
t=1573 A1 move_to(target_zone=3) -> pending +11t [T 18.22 P 11.05 B 10.62]
t=1584 A0 gather(resource_node=7) -> started +10t STALE(ended,age=34) [T 17.96 P 10.61 B 10.50]
t=1594 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=20) [T 17.72 P 10.22 B 10.39]
t=1604 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 17.48 P 9.83 B 10.28]
t=1615 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 17.22 P 9.39 B 10.16]
t=1625 A1 gather(resource_node=10) -> started +9t STALE(ended,age=30) [T 16.98 P 9.00 B 10.05]
t=1636 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=20) [T 16.71 P 8.57 B 9.93]
t=1646 A1 gather(resource_node=10) -> started +9t STALE(ended,age=20) [T 16.47 P 8.17 B 9.82]
t=1661 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=24) [T 19.11 P 7.58 B 9.65]
t=1682 A0 process(input_slot=1,station=0) -> started +20t [T 18.61 P 6.76 B 9.42]
t=1703 A1 gather(resource_node=10) -> started +20t STALE(ended,age=56) [T 18.10 P 5.93 B 9.19]
t=1719 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=36) [T 20.72 P 5.30 B 9.01]
t=1733 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=29) [T 20.38 P 4.75 B 8.86]
t=1753 A0 process(input_slot=2,station=0) -> started +19t [T 19.90 P 3.96 B 8.64]
t=1768 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=34) [T 19.54 P 3.37 B 8.47]
t=1779 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 19.28 P 5.94 B 8.35]
t=1798 A1 process(input_slot=1,station=0) -> started +18t [T 18.82 P 5.19 B 8.14]
t=1813 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=59) [T 21.46 P 4.60 B 7.97]
t=1826 A0 process(input_slot=3,station=0) -> started +12t [T 21.15 P 4.09 B 7.83]
t=1838 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=39) [T 20.86 P 6.62 B 7.70]
t=1864 A1 process(input_slot=2,station=0) -> started +25t [T 20.24 P 5.59 B 7.41]
t=1879 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=52) [T 19.88 P 5.00 B 9.25]
t=1893 A0 move_to(target_zone=1) -> pending +13t [T 19.54 P 4.45 B 9.09]
t=1905 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=40) [T 19.26 P 6.98 B 8.96]
t=1919 A1 process(input_slot=3,station=0) -> started +13t [T 18.92 P 6.43 B 8.80]
t=1932 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=38) [T 18.61 P 5.92 B 8.66]
t=1945 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=25) [T 18.30 P 8.41 B 8.52]
t=1957 A1 move_to(target_zone=4) -> pending +11t [T 18.01 P 7.93 B 8.38]
t=1980 A0 gather(resource_node=7) -> started +22t STALE(ended,age=47) [T 17.46 P 7.03 B 8.13]
t=1996 A1 gather(resource_node=11) -> started +15t STALE(arrival_bet,age=38) [T 17.07 P 6.40 B 7.95]
t=2009 A0 gather(resource_node=7) -> started +12t STALE(ended,age=28) [T 16.76 P 5.89 B 7.81]
t=2026 A1 gather(resource_node=11) -> started +16t STALE(ended,age=29) [T 16.35 P 5.22 B 7.62]
t=2045 A0 gather(resource_node=8) -> started +18t STALE(ended,age=35) [T 15.90 P 4.47 B 7.41]
t=2062 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=35) [T 15.49 P 3.80 B 7.22]
t=2076 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=30) [T 15.15 P 3.25 B 7.07]
t=2094 A1 observe() -> ok +17t [T 14.74 P 2.58 B 6.88]
t=2110 A1 process(input_slot=0,station=0) -> started +16t [T 14.34 P 1.91 B 6.70]
t=2131 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +20t STALE(ended,age=20) [T 13.83 P 1.08 B 6.46]
t=2148 A1 deposit(target=0,slot=2) -> success +16t [T 13.42 P 2.42 B 6.28]
t=2165 A1 process(input_slot=1,station=0) -> started +16t [T 13.02 P 1.75 B 6.09]
t=2181 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=15) [T 12.63 P 3.12 B 5.91]
t=2192 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=115) [T 12.37 P 2.68 B 5.79]
t=2208 A1 move_to(target_zone=3) -> pending +15t [T 11.98 P 2.05 B 5.61]
t=2253 A0 deposit(target=0,slot=0) -> success +44t STALE(ended,age=60) [T 13.90 P 0.28 B 5.12]
t=2347 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=138) [T 11.65 P 0.00 B 4.08]
t=2359 A0 process(input_slot=1,station=0) -> started +11t [T 11.36 P 0.00 B 3.95]
t=2368 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 11.14 P 0.00 B 3.85]
t=2378 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=18) [T 10.90 P 0.00 B 3.74]
t=2396 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=27) [T 10.47 P 0.00 B 3.54]
t=2416 A0 process(input_slot=3,station=0) -> started +19t [T 9.99 P 0.00 B 3.32]
t=2434 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=37) [T 9.56 P 0.00 B 3.12]
t=2455 A1 observe() -> ok +20t [T 9.08 P 0.00 B 2.90]
t=2464 A1 deposit(target=0,slot=2) -> success +9t [T 8.84 P 2.96 B 2.79]
t=2475 A1 process(input_slot=1,station=0) -> started +10t [T 8.58 P 2.53 B 2.67]
t=2484 A0 observe() -> ok +8t [T 8.38 P 2.21 B 2.58]
t=2493 A0 deposit(target=0,slot=0) -> success +9t [T 8.14 P 1.82 B 4.47]
t=2505 A1 observe() -> ok +11t [T 7.88 P 1.39 B 4.35]
t=2521 A1 deposit(target=0,slot=0) -> success +16t [T 7.47 P 3.72 B 4.16]
t=2534 A1 move_to(target_zone=3) -> pending +12t [T 7.16 P 3.21 B 4.01]
t=2545 A0 process(input_slot=1,station=0) -> started +10t [T 6.90 P 2.77 B 3.89]
t=2560 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=25) [T 6.54 P 2.18 B 3.73]
t=2575 A0 observe() -> ok +14t [T 6.20 P 1.63 B 3.57]
t=2589 A0 deposit(target=0,slot=0) -> success +14t [T 8.84 P 1.04 B 3.41]
t=2603 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=42) [T 8.50 P 0.49 B 3.25]
t=2616 A0 process(input_slot=2,station=0) -> started +12t [T 8.19 P 0.00 B 3.11]
t=2630 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 7.86 P 0.00 B 2.95]
t=2641 A1 observe() -> ok +10t [T 7.62 P 0.00 B 2.84]
t=2650 A1 observe() -> ok +9t [T 7.40 P 0.00 B 2.74]
t=2668 A1 deposit(target=0,slot=1) -> success +18t [T 6.94 P 2.96 B 2.53]
t=2687 A1 move_to(target_zone=3) -> pending +18t [T 6.49 P 2.21 B 2.32]
t=2701 A0 observe() -> ok +13t [T 6.18 P 1.70 B 2.18]
t=2713 A0 deposit(target=0,slot=0) -> success +12t [T 8.86 P 1.19 B 2.04]
t=2724 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=36) [T 8.60 P 0.76 B 1.92]
t=2738 A0 move_to(target_zone=1) -> pending +13t [T 8.26 P 0.21 B 1.76]
t=2750 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=25) [T 7.98 P 0.00 B 1.63]
t=2762 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=23) [T 7.69 P 0.00 B 1.50]
t=2774 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=23) [T 7.40 P 0.00 B 1.36]
t=2790 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 7.02 P 0.00 B 1.19]
t=2804 A1 observe() -> ok +13t [T 6.70 P 0.00 B 1.04]
t=2814 A1 deposit(target=0,slot=1) -> success +10t [T 6.44 P 2.96 B 0.92]
t=2826 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=35) [T 6.15 P 2.49 B 0.79]
t=2839 A1 move_to(target_zone=3) -> pending +12t [T 5.84 P 1.98 B 0.65]
t=2851 A0 observe() -> ok +11t [T 5.58 P 1.54 B 0.53]
t=2861 A0 deposit(target=0,slot=1) -> success +10t [T 5.31 P 1.11 B 2.40]
t=2873 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=33) [T 5.02 P 0.64 B 2.27]
t=2887 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 4.69 P 0.09 B 2.12]
t=2899 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=11) [T 4.40 P 0.00 B 1.98]
t=2925 A0 move_to(target_zone=1) -> pending +25t [T 3.78 P 0.00 B 1.70]
t=2958 A1 observe() -> ok +32t [T 3.01 P 0.00 B 1.34]
t=2969 A1 deposit(target=0,slot=1) -> success +11t [T 2.72 P 2.96 B 1.21]
t=2989 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=63) [T 2.24 P 2.17 B 0.99]
t=3002 A1 move_to(target_zone=3) -> pending +12t [T 1.93 P 1.66 B 0.85]
t=3016 A0 gather(resource_node=7) -> started +13t STALE(ended,age=26) [T 1.59 P 1.11 B 0.69]
t=3033 A0 gather(resource_node=8) -> started +16t STALE(ended,age=16) [T 1.18 P 0.44 B 0.51]
t=3046 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=43) [T 0.87 P 0.00 B 0.36]
t=3059 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 0.56 P 0.00 B 0.22]
t=3071 A1 gather(resource_node=10) -> started +11t STALE(ended,age=24) [T 0.27 P 0.00 B 0.09]
t=3089 A0 process(input_slot=2,station=0) -> started +17t STALE(arrival_bet,age=29) [T 0.00 P 0.00 B 0.00]
