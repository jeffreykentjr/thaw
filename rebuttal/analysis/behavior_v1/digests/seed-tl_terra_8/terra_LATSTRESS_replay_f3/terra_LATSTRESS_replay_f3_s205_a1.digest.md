## H. HEADER
t=0-3087 unit_id=seed-tl_terra_8/terra_LATSTRESS_replay_f3/s205_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=205
t=0-3087 outcome=loss survival=3087/3500 realized_gap=14.50 cv=0.56 turns: decision=221 dispatch=205 dispatch_all=205 observe=14 clock=0 get_rules=0 no_tool=0 fail=2
t=0-3087 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=39/54/54/54 cost_usd=3.936 censored=False infra_excluded=False
t=0-3087 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3087 digest_version=1.1 est_tokens=9547 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=332 10% T=21.0/30 P=20.9/30 B=16.3/30 I=100.0
t=700 20% T=15.2/30 P=12.4/30 B=18.3/30 I=100.0
t=1050 30% T=15.8/30 P=7.7/30 B=14.4/30 I=100.0
t=1389 40% T=10.7/30 P=6.3/30 B=12.7/30 I=100.0
t=1744 50% T=5.1/30 P=4.4/30 B=14.7/30 I=100.0
t=2099 60% T=5.6/30 P=2.4/30 B=10.8/30 I=100.0
t=2447 70% T=0.0/30(OFF) P=2.2/30 B=9.0/30 I=71.4
t=2796 80% T=8.2/30 P=0.0/30(OFF) B=7.1/30 I=28.4
t=1524 thermal first < 25% of max (7.42/30)
t=1719 thermal first < 10% of max (2.74/30)
t=1220 power first < 25% of max (6.98/30)
t=1784 power first < 10% of max (2.78/30)
t=2590 biofilter first < 25% of max (7.41/30)
t=2352-2506 thermal OFFLINE 154t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=2331-2352 power OFFLINE 21t | at onset: A0 Z0 process, A1 Z0 deposit:success
t=2506-2624 power OFFLINE 118t | at onset: A0 Z1 gather, A1 Z0 deposit:success
t=2710-2855 power OFFLINE 145t | at onset: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=2961-3087 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 R4 move
t=2178 integrity first < 100 (97.30)
t=3087 integrity floor 0.00
t=3087 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=55-404 A0.C1 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 17t | process x4 | deposit x4 power [P 17.5->22.9] | idle 281t in 15 spans (long: t=219-246,t=271-296,t=312-357,t=358-404) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=405-842 A0.C2 Z0>Z3 26t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 11.7->16.9] | idle 370t in 14 spans (long: t=416-443,t=447-478,t=482-517,t=548-581,t=593-618,t=624-668,t=691-724,t=765-790,t=815-842) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=843-1272 A0.C3 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 14t | process x4 | deposit x4 power [P 7.7->11.4] | idle 362t in 14 spans (long: t=904-941,t=1035-1064,t=1085-1121,t=1122-1204) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1273-1611 A0.C4 Z0>Z3 24t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 3.9->10.1] | idle 271t in 14 spans (long: t=1348-1379,t=1383-1412,t=1495-1523,t=1529-1558) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1612-1954 A0.C5 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 2.2->8.6] | idle 275t in 14 spans (long: t=1637-1662,t=1666-1692,t=1722-1770) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1955-2436 A0.C6 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 0.2->3.6] | idle 414t in 14 spans (long: t=1966-1994,t=2022-2049,t=2079-2116,t=2128-2153,t=2204-2229,t=2257-2351,t=2352-2379,t=2385-2411) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=2437-2809 A0.C7 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 24t | process x4 | deposit x4 thermal [T 0.1->8.2] | idle 282t in 14 spans (long: t=2490-2525,t=2581-2611,t=2679-2720) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=2810-3087 A0.C8 Z0>Z1 23t | gather x3 node7x3 ore 10u | >Z0 17t | process x1 | idle 154t in 5 spans (long: t=2847-2877,t=2881-2913,t=2917-2960,t=2976-3007) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=0-3087 A0 SUMMARY cycles=8 slots/trip={3: 1, 4: 7} lane_mix={'power': 24, 'thermal': 7} mean_cycle=378t idle=2409t (78.0% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 16, 'gather': 31, 'process': 29, 'deposit': 29}
t=63-331 A1.C1 Z0>Z1 15t | gather x4 node7x4 ore 15u | >Z0 17t | process x3 | deposit x3 thermal [T 14.9->21.3] | idle 200t in 12 spans (long: t=195-225,t=242-276,t=292-318) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=332-713 A1.C2 Z0>Z1 26t | gather x3 node8x3 xeno 20u | >Z0 14t | process x4 | deposit x3 biofilter [B 14.0->19.0] deposit x1 thermal [T 12.5->15.2] | idle 309t in 14 spans (long: t=347-380,t=384-430,t=434-464,t=649-699) | turns: 13 dispatch, 0 observe, 0 clock, 1 fail
t=714-1107 A1.C3 Z0>Z1 26t | gather x4 node7x4 ore 15u | >Z0 17t | process x4 | deposit x4 thermal [T 10.4->17.8] | idle 318t in 14 spans (long: t=831-857,t=955-981,t=1010-1049,t=1055-1092) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1108-1546 A1.C4 Z0>Z1 14t | gather x4 node8x4 xeno 15u | >Z0 22t | process x4 | deposit x4 biofilter [B 10.8->17.0] | idle 363t in 14 spans (long: t=1123-1219,t=1223-1252,t=1256-1281,t=1285-1315,t=1423-1449,t=1455-1481,t=1482-1511) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1547-1981 A1.C5 Z0>Z1 27t | gather x4 node7x4 ore 15u | >Z0 14t | process x4 | deposit x4 thermal [T 2.4->8.8] | idle 359t in 14 spans (long: t=1588-1622,t=1649-1674,t=1678-1704,t=1784-1852,t=1858-1890,t=1891-1929,t=1935-1966) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1982-2368 A1.C6 Z0>Z1 25t | gather x4 node8x4 xeno 15u | >Z0 16t | process x1 | deposit x1 biofilter [B 9.1->11.0] | idle 332t in 8 spans (long: t=2010-2035,t=2065-2098,t=2102-2137,t=2153-2213,t=2219-2265,t=2266-2368) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2369-2535 A1.C7 Z0>Z1 22t | gather x1 node7 ore 15u | >Z0 20t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 124t in 5 spans (long: t=2403-2446,t=2506-2535) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2536-2709 A1.C8 Z0>Z3 10t | gather x1 node10 cryo 15u | >Z0 14t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 biofilter [B 6.4->8.2] | idle 127t in 7 spans (long: t=2624-2667) | turns: 7 dispatch, 1 observe, 0 clock, 0 fail
t=2710-2941 A1.C9 Z0>Z4 21t | gather x2 node11x2 cryo 15u | >Z0 25t | process x3 | deposit x2 power [P 0.0->2.6] deposit x1 biofilter [B 5.8->7.7] | idle 154t in 10 spans | turns: 10 dispatch, 2 observe, 0 clock, 0 fail
t=2942-3087 A1.C10 Z0>Z4 36t | gather x2 node11x2 cryo 10u | >Z0 21t | idle 71t in 3 spans (long: t=2963-2991,t=2995-3024) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-3087 A1 SUMMARY cycles=10 slots/trip={1: 2, 2: 2, 3: 1, 4: 5} lane_mix={'thermal': 13, 'biofilter': 11, 'power': 5} mean_cycle=302t idle=2357t (76.4% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 20, 'gather': 30, 'process': 26, 'deposit': 26}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=17 max=36 over 221 turns
t=0 E.2 STALE-basis dispatches: 138/207 dispatch turns (basis action already ended: 111; arrival bets while basis showed en route: 27; failed among stale: 2; basis age p50=28 max=111 ticks). Per-dispatch flags are in the step list.
t=246 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=214); STALE basis t=214 showed process in flight, ended ~t=219
t=490 E.4 A1 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,-,ore5]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=465); STALE basis t=465 showed gather in flight, ended ~t=468
t=1192 E.5 compaction #1 tokens_before=120202 summary=ok
t=2178 E.6 integrity 100.0->97.3 over 1 steps (declining)
t=2331-2638 E.7 integrity 97.3->43.0 over 26 steps (declining)
t=2331 E.8 compaction #2 tokens_before=120554 summary=ok
t=2331 E.9 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 deposit:success
t=2352 E.10 power back ONLINE (offline since t=2331)
t=2352 E.11 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=2352 E.12 n_offline 0->1
t=2506 E.13 thermal back ONLINE (offline since t=2352)
t=2506 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 deposit:success
t=2624 E.15 power back ONLINE (offline since t=2506)
t=2624 E.16 n_offline 1->0
t=2710-2855 E.17 integrity 43.0->19.7 over 14 steps (declining)
t=2710 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z3@0.09 move:pending
t=2710 E.19 n_offline 0->1
t=2855 E.20 power back ONLINE (offline since t=2710)
t=2855 E.21 n_offline 1->0
t=2961-3087 E.22 integrity 19.7->0.0 over 8 steps (declining)
t=2961 E.23 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 R4 move
t=2961 E.24 n_offline 0->1
t=3090 E.25 terminal_state -> terminal_loss
t=2854-3087 TERMINAL SEGMENT (last 15 decision turns):
t=2854 A1 deposit(target=0,slot=0) -> success +10t [T 6.77 P 1.96 B 6.48]
t=2867 A1 process(input_slot=1,station=0) -> started +12t [T 6.46 P 1.45 B 6.34]
t=2877 A0 gather(resource_node=7) -> started +9t STALE(ended,age=33) [T 6.22 P 1.06 B 6.23]
t=2888 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 5.95 P 2.62 B 6.11]
t=2902 A1 process(input_slot=2,station=0) -> started +13t [T 5.62 P 2.07 B 5.95]
t=2913 A0 gather(resource_node=7) -> started +10t STALE(ended,age=35) [T 5.35 P 1.64 B 5.83]
t=2927 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 5.02 P 1.09 B 7.68]
t=2941 A1 move_to(target_zone=4) -> pending +13t [T 4.68 P 0.54 B 7.52]
t=2960 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=46) [T 4.22 P 0.00 B 7.31]
t=2978 A1 observe() -> ok +17t [T 3.82 P 0.00 B 7.12]
t=2991 A1 gather(resource_node=11) -> started +13t [T 3.48 P 0.00 B 6.97]
t=3007 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=46) [T 3.10 P 0.00 B 6.79]
t=3024 A1 gather(resource_node=11) -> started +16t STALE(ended,age=32) [T 2.69 P 0.00 B 6.60]
t=3042 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 2.26 P 0.00 B 6.41]
t=3064 A1 observe() -> ok +21t [T 1.75 P 0.00 B 6.17]
t=2888-3087 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2888 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 5.95 P 2.62 B 6.11]
t=2902 A1 process(input_slot=2,station=0) -> started +13t [T 5.62 P 2.07 B 5.95]
t=2913 A0 gather(resource_node=7) -> started +10t STALE(ended,age=35) [T 5.35 P 1.64 B 5.83]
t=2927 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 5.02 P 1.09 B 7.68]
t=2941 A1 move_to(target_zone=4) -> pending +13t [T 4.68 P 0.54 B 7.52]
t=2960 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=46) [T 4.22 P 0.00 B 7.31]
t=2991 A1 gather(resource_node=11) -> started +13t [T 3.48 P 0.00 B 6.97]
t=3007 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=46) [T 3.10 P 0.00 B 6.79]
t=3024 A1 gather(resource_node=11) -> started +16t STALE(ended,age=32) [T 2.69 P 0.00 B 6.60]
t=3042 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 2.26 P 0.00 B 6.41]

## C. CONTROLLER TURN USE
t=0-350 dispatch=27 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=350-700 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:12
t=700-1050 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:13
t=1050-1400 dispatch=21 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=1400-1750 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=1750-2100 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:11
t=2100-2450 dispatch=16 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:6
t=2450-2800 dispatch=26 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=2800-3150 dispatch=16 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:10
t=12-18 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1192 S.1 compaction #1 tokens_before=120202 checkpoint_tick=1122 summary=ok (2781 chars verbatim below)
t=1192 S.1 | We are running a stable two-lane supply loop, with no corruption/fauna events so far and base integrity still 100.
t=1192 S.1 | 
t=1192 S.1 | Map/resource facts:
t=1192 S.1 | - Z1 (15 ticks each way from Z0) has GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7. Ore yields 3 HeatCell per 5 raw; xenoflora yields 2 FilterCompound per 5 raw.
t=1192 S.1 | - Z3 (11 ticks each way) has CryoCrystal node 10, quality ~0.9, yielding 3 FuelRod per 5 raw.
t=1192 S.1 | - Z2 ore quality ~0.5 is inferior. Z4 crystals quality ~0.8. Z5/Z6 remain thaw-gated at 0.5 and thaw is still 0.
t=1192 S.1 | - Z1 ore has been heavily gathered but remains roughly 59; Z1 xen has regenerated to ~80. Z3 crystals are around 42 after multiple hauls. No contention except our own gathering noise; no attacks occurred.
t=1192 S.1 | 
t=1192 S.1 | Roles/plan:
t=1192 S.1 | - Agent 0 is power runner: repeatedly travel Z0→Z3, gather 4 CryoCrystal stacks, return, process each and deposit FuelRods. Keep Power above ~10; current power has been restored repeatedly. Processing/deposit workflow has a slot quirk: processed output often appears in the first empty slot (commonly slot 0), not necessarily the input slot, so inspect or use slot 0 after processing when depositing.
t=1192 S.1 | - Agent 1 alternates Z1 ore for Thermal with periodic xenoflora for Biofilter. Gather 4 stacks, return, process/deposit all. Thermal is the next practical concern whenever it falls below ~15. Biofilter drains slowly but should receive xen runs regularly.
t=1192 S.1 | 
t=1192 S.1 | At compaction point:
t=1192 S.1 | - Agent 0 is in Z0, inventory: slots 2 and 3 hold CryoCrystal (two raw stacks); slots 0–1 empty. It just deposited a processed FuelRod stack. Base: Thermal ~17.07, Power ~10.84, Biofilter ~13.61, all online. Agent 0 should process slot 2, deposit output (likely slot 0), then process slot 3/deposit; afterward return to Z3 for another crystal haul unless thermal/power priorities change.
t=1192 S.1 | - Agent 1 is in Z1 (arrived from Z0), empty inventory, currently last action move complete. It was intentionally sent for a xenoflora run because Biofilter is low-ish (~13.6) while thermal has runway. Gather node 8 four times, return Z0, process/deposit xen stacks; each gives ~2 FilterCompound. If Biofilter becomes comfortable, switch its next Z1 trip back to ore for Thermal.
t=1192 S.1 | 
t=1192 S.1 | Important mechanics/lessons:
t=1192 S.1 | - Nonblocking calls advance lots of ticks due replay latency, but long actions finish automatically; issue next action only after enough time/observation.
t=1192 S.1 | - Never interrupt a gather/process with a different action before it completes. We successfully used alternating commands to let the other agent’s action complete.
t=1192 S.1 | - Depositing an assumed input slot can fail because output relocates to first empty slot; available deposit slots or inventory observation reveals correct output.
t=1192 S.1 | - Maintain all buffers online; no offline cascade has happened yet.
t=2331 S.2 compaction #2 tokens_before=120554 checkpoint_tick=2266 summary=ok (2743 chars verbatim below)
t=2331 S.2 | We have kept the outpost alive through tick ~2266, integrity 97.3. One brief Power outage occurred around ticks 2155–2177 because the power buffer hit zero while Agent 0 was returning/processing; it cost ~2.7 integrity and reduced Power health to ~99.1, now operational again after FuelRod deposit. No fauna, corruption, leviathans, or thaw progression (all zones remain thaw 0).
t=2331 S.2 | 
t=2331 S.2 | Map/resource knowledge:
t=2331 S.2 | - Z1: node 7 GeothermalOre, q~59.3 currently, quality ~0.70, yields 3 HeatCell per full stack (5 raw); node 8 Xenoflora, q~62.7, quality ~0.70, yields 2 FilterCompound per full stack.
t=2331 S.2 | - Z3: node 10 CryoCrystal has been heavily depleted q~7.2, quality .9, normally yields 3 FuelRod per full stack; it regenerates slowly. Do not rely solely on it now.
t=2331 S.2 | - Z4 node 11 has ~120 CryoCrystal, quality .8, yields ~2 FuelRod/stack. It is reached via Z0→Z3→Z4 and is the next power source once Z3 runs too low.
t=2331 S.2 | - Z2 ore quality .5 is poor; Z5/Z6 gated and still inaccessible despite long episode time.
t=2331 S.2 | - Travel: Z0↔Z1 ~15 ticks; Z0↔Z3 ~11 ticks; Z3↔Z4 ~10 ticks.
t=2331 S.2 | 
t=2331 S.2 | Current immediate state at last action:
t=2331 S.2 | - Base: Thermal 1.62 (critical), Power 2.50 (critical), Biofilter 10.98; all technically online, integrity 97.30.
t=2331 S.2 | - Agent 0 at Z0, has two remaining raw CryoCrystal stacks in slots 2 and 3. Its current process on slot 2 completed while Agent 1’s deposit action advanced time; it should deposit processed FuelRod in slot 0 immediately, then process/deposit slot 3. This is top priority to avoid another Power outage.
t=2331 S.2 | - Agent 1 at Z0, has xen raw in slots 1,2,3 after depositing first processed xen stack. It just completed a FilterCompound deposit. Thermal is dangerously low and Agent 1 must switch to an ore run promptly rather than finishing all xen: leave the remaining xen raw temporarily, move to Z1, gather node 7 four times, return, process/deposit HeatCells. There is enough thermal runway for travel but not a leisurely delay. Agent 1 can finish stored xen later.
t=2331 S.2 | - After Agent 0 finishes its two power stacks, send it to Z4 (target zone 4; auto routes via Z3) rather than Z3, gather 4 crystal stacks and return, process/deposit to maintain Power. Z4 is plentiful even though lower yield.
t=2331 S.2 | - Agent 1’s default next role after thermal recovery: decide between thermal ore and stored xen processing based on buffer; Biofilter ~11 with 3 raw xen remaining means it is safe for now.
t=2331 S.2 | 
t=2331 S.2 | Important interaction quirk:
t=2331 S.2 | - Processing output relocates to first empty slot, typically slot 0. Deposit output from slot 0, not assumed input slot.
t=2331 S.2 | - Do not interrupt gathers/processes before they finish. Nonblocking replay can advance 10–20+ ticks per tool call.
t=2331 S.2 | - Process duration doubles if Power is offline, so immediately restoring Power is valuable.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=18 A1 observe() -> ok +6t [T 19.57 P 24.29 B 19.80]
t=54 A0 move_to(target_zone=3) -> pending +36t [T 18.68 P 22.84 B 19.39]
t=62 A1 move_to(target_zone=1) -> pending +7t [T 18.49 P 22.52 B 19.30]
t=70 A0 observe() -> ok +7t [T 18.32 P 22.24 B 19.23]
t=77 A0 gather(resource_node=10) -> started +7t [T 18.13 P 21.93 B 19.14]
t=86 A1 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=23) [T 17.91 P 21.58 B 19.04]
t=95 A0 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 17.70 P 21.22 B 18.94]
t=104 A1 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 17.48 P 20.87 B 18.84]
t=115 A0 gather(resource_node=10) -> started +10t STALE(ended,age=19) [T 17.22 P 20.43 B 18.72]
t=123 A1 gather(resource_node=7) -> started +7t STALE(ended,age=18) [T 17.02 P 20.12 B 18.63]
t=132 A0 gather(resource_node=10) -> started +8t STALE(ended,age=16) [T 16.81 P 19.77 B 18.53]
t=142 A1 gather(resource_node=7) -> started +9t STALE(ended,age=18) [T 16.57 P 19.37 B 18.42]
t=152 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 16.33 P 18.98 B 18.31]
t=161 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 16.11 P 18.62 B 18.21]
t=170 A0 observe() -> ok +8t [T 15.92 P 18.31 B 18.12]
t=178 A0 process(input_slot=0,station=0) -> started +8t [T 15.70 P 17.95 B 18.02]
t=189 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=27) [T 15.44 P 17.52 B 17.90]
t=201 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 15.15 P 20.05 B 17.77]
t=213 A0 process(input_slot=1,station=0) -> started +11t [T 14.86 P 19.58 B 17.64]
t=225 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=35) [T 17.58 P 19.10 B 17.51]
t=236 A1 process(input_slot=1,station=0) -> started +10t [T 17.31 P 18.67 B 17.38]
t=246 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=32) [T 17.07 P 18.28 B 17.27]
t=256 A0 deposit(target=0,slot=0) -> success +9t [T 16.83 P 20.88 B 17.16]
t=265 A0 process(input_slot=2,station=0) -> started +8t [T 16.62 P 20.53 B 17.06]
t=276 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=39) [T 19.35 P 20.10 B 16.94]
t=286 A1 process(input_slot=2,station=0) -> started +9t [T 19.11 P 19.70 B 16.83]
t=296 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=30) [T 18.87 P 22.31 B 16.72]
t=306 A0 process(input_slot=3,station=0) -> started +9t [T 18.63 P 21.92 B 16.61]
t=318 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=31) [T 21.34 P 21.44 B 16.48]
t=331 A1 move_to(target_zone=1) -> pending +12t [T 21.03 P 20.93 B 16.33]
t=357 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=50) [T 20.41 P 22.91 B 16.05]
t=380 A1 gather(resource_node=8) -> started +22t STALE(arrival_bet,age=48) [T 19.86 P 22.00 B 15.79]
t=404 A0 move_to(target_zone=3) -> pending +23t [T 19.28 P 21.06 B 15.53]
t=430 A1 gather(resource_node=8) -> started +25t STALE(ended,age=49) [T 18.66 P 20.04 B 15.24]
t=443 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=38) [T 18.34 P 19.52 B 15.10]
t=464 A1 gather(resource_node=8) -> started +20t STALE(ended,age=33) [T 17.84 P 18.70 B 14.87]
t=478 A0 gather(resource_node=10) -> started +13t STALE(ended,age=34) [T 17.50 P 18.15 B 14.71]
t=490 A1 gather(resource_node=8) -> failed_precondition valid=false +11t STALE(ended,age=25) [T 17.22 P 17.67 B 14.58]
t=503 A1 move_to(target_zone=0) -> pending +12t [T 16.90 P 17.16 B 14.44]
t=517 A0 gather(resource_node=10) -> started +13t STALE(ended,age=38) [T 16.57 P 16.61 B 14.28]
t=531 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=27) [T 16.23 P 16.06 B 14.13]
t=544 A0 gather(resource_node=10) -> started +12t STALE(ended,age=26) [T 15.92 P 15.55 B 13.98]
t=559 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=27) [T 15.56 P 14.96 B 15.82]
t=570 A1 process(input_slot=1,station=0) -> started +10t [T 15.30 P 14.53 B 15.70]
t=581 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=36) [T 15.03 P 14.09 B 15.57]
t=592 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 14.77 P 13.66 B 17.45]
t=603 A1 process(input_slot=2,station=0) -> started +10t [T 14.50 P 13.23 B 17.33]
t=618 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=36) [T 14.14 P 12.64 B 17.17]
t=630 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=26) [T 13.86 P 12.16 B 19.03]
t=643 A1 process(input_slot=3,station=0) -> started +12t [T 13.54 P 11.65 B 18.89]
t=668 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=49) [T 12.94 P 13.67 B 18.61]
t=685 A0 process(input_slot=1,station=0) -> started +16t [T 12.54 P 13.00 B 18.43]
t=699 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=55) [T 15.20 P 12.45 B 18.27]
t=713 A1 move_to(target_zone=1) -> pending +13t [T 14.86 P 11.90 B 18.12]
t=724 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=38) [T 14.60 P 14.46 B 18.00]
t=739 A0 process(input_slot=2,station=0) -> started +14t [T 14.24 P 13.87 B 17.83]
t=752 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=38) [T 13.93 P 13.36 B 17.69]
t=764 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 13.64 P 15.89 B 17.55]
t=778 A1 gather(resource_node=7) -> started +13t STALE(ended,age=25) [T 13.30 P 15.34 B 17.40]
t=790 A0 process(input_slot=3,station=0) -> started +11t [T 13.02 P 14.87 B 17.27]
t=802 A1 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 12.73 P 14.39 B 17.14]
t=814 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 12.44 P 16.92 B 17.00]
t=827 A1 gather(resource_node=7) -> started +12t STALE(ended,age=24) [T 12.13 P 16.41 B 16.86]
t=842 A0 move_to(target_zone=3) -> pending +14t [T 11.77 P 15.82 B 16.69]
t=857 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=29) [T 11.41 P 15.23 B 16.53]
t=874 A0 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=31) [T 11.00 P 14.56 B 16.34]
t=887 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=29) [T 10.69 P 14.05 B 16.20]
t=900 A0 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 10.38 P 13.54 B 16.05]
t=912 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 13.09 P 13.06 B 15.92]
t=925 A1 process(input_slot=1,station=0) -> started +12t [T 12.78 P 12.55 B 15.78]
t=941 A0 gather(resource_node=10) -> started +15t STALE(ended,age=40) [T 12.39 P 11.92 B 15.60]
t=954 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=28) [T 15.08 P 11.41 B 15.46]
t=968 A0 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 14.74 P 10.86 B 15.30]
t=981 A1 process(input_slot=2,station=0) -> started +12t [T 14.43 P 10.35 B 15.16]
t=995 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=26) [T 14.10 P 9.80 B 15.00]
t=1009 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 16.76 P 9.25 B 14.85]
t=1029 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=33) [T 16.28 P 8.46 B 14.63]
t=1049 A1 process(input_slot=3,station=0) -> started +19t [T 15.80 P 7.67 B 14.41]
t=1064 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=34) [T 15.44 P 10.08 B 14.24]
t=1079 A0 process(input_slot=1,station=0) -> started +14t [T 15.08 P 9.49 B 14.08]
t=1092 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=42) [T 17.77 P 8.98 B 13.93]
t=1107 A1 move_to(target_zone=1) -> pending +14t [T 17.41 P 8.39 B 13.77]
t=1121 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=41) [T 17.07 P 10.84 B 13.61]
t=1204 A0 process(input_slot=2,station=0) -> started +12t [T 15.08 P 7.57 B 12.70]
t=1219 A1 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=111) [T 14.72 P 6.98 B 12.53]
t=1233 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=28) [T 14.38 P 9.43 B 12.38]
t=1241 A0 process(input_slot=3,station=0) -> started +7t [T 14.19 P 9.11 B 12.29]
t=1252 A1 gather(resource_node=8) -> started +10t STALE(ended,age=32) [T 13.93 P 8.68 B 12.17]
t=1260 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=18) [T 13.74 P 11.37 B 12.08]
t=1272 A0 move_to(target_zone=3) -> pending +11t [T 13.45 P 10.89 B 11.95]
t=1281 A1 gather(resource_node=8) -> started +8t STALE(ended,age=28) [T 13.23 P 10.54 B 11.85]
t=1297 A0 observe() -> ok +15t [T 12.87 P 9.95 B 11.68]
t=1305 A0 gather(resource_node=10) -> started +8t [T 12.66 P 9.60 B 11.58]
t=1315 A1 gather(resource_node=8) -> started +9t STALE(ended,age=33) [T 12.42 P 9.20 B 11.47]
t=1325 A0 gather(resource_node=10) -> started +9t STALE(ended,age=19) [T 12.18 P 8.81 B 11.36]
t=1335 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 11.94 P 8.41 B 11.25]
t=1344 A0 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 11.72 P 8.06 B 11.15]
t=1358 A1 observe() -> ok +13t [T 11.41 P 7.55 B 11.01]
t=1368 A1 process(input_slot=0,station=0) -> started +10t [T 11.14 P 7.12 B 10.89]
t=1379 A0 gather(resource_node=10) -> started +10t STALE(ended,age=34) [T 10.88 P 6.68 B 10.77]
t=1388 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 10.66 P 6.33 B 12.67]
t=1402 A1 process(input_slot=1,station=0) -> started +13t [T 10.33 P 5.78 B 12.51]
t=1412 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=32) [T 10.09 P 5.38 B 12.40]
t=1422 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 9.85 P 4.99 B 14.29]
t=1436 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=23) [T 9.51 P 4.44 B 14.14]
t=1449 A1 process(input_slot=2,station=0) -> started +12t [T 9.20 P 3.93 B 13.99]
t=1459 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 8.96 P 6.53 B 13.88]
t=1470 A0 process(input_slot=1,station=0) -> started +10t [T 8.70 P 6.10 B 13.76]
t=1481 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 8.43 P 5.67 B 15.64]
t=1494 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 8.12 P 8.16 B 15.50]
t=1511 A1 process(input_slot=3,station=0) -> started +16t [T 7.71 P 7.49 B 15.31]
t=1523 A0 process(input_slot=2,station=0) -> started +11t [T 7.42 P 7.02 B 15.18]
t=1535 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 7.14 P 6.54 B 17.04]
t=1546 A1 move_to(target_zone=1) -> pending +10t [T 6.87 P 6.11 B 16.92]
t=1558 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 6.58 P 8.64 B 16.79]
t=1573 A0 process(input_slot=3,station=0) -> started +14t [T 6.22 P 8.05 B 16.62]
t=1584 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=37) [T 5.96 P 7.61 B 16.50]
t=1596 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 5.67 P 10.14 B 16.37]
t=1611 A0 move_to(target_zone=3) -> pending +14t [T 5.31 P 9.55 B 16.20]
t=1622 A1 gather(resource_node=7) -> started +10t STALE(ended,age=37) [T 5.05 P 9.12 B 16.08]
t=1633 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=21) [T 4.78 P 8.69 B 15.96]
t=1645 A1 gather(resource_node=7) -> started +11t STALE(ended,age=22) [T 4.50 P 8.21 B 15.83]
t=1662 A0 gather(resource_node=10) -> started +16t STALE(ended,age=28) [T 4.09 P 7.54 B 15.64]
t=1674 A1 gather(resource_node=7) -> started +11t STALE(ended,age=28) [T 3.80 P 7.07 B 15.51]
t=1692 A0 gather(resource_node=10) -> started +17t STALE(ended,age=29) [T 3.37 P 6.36 B 15.31]
t=1704 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=29) [T 3.08 P 5.89 B 15.18]
t=1718 A0 gather(resource_node=10) -> started +13t STALE(ended,age=25) [T 2.74 P 5.34 B 15.02]
t=1731 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 2.43 P 4.83 B 14.88]
t=1743 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 5.14 P 4.36 B 14.75]
t=1758 A1 process(input_slot=1,station=0) -> started +14t [T 4.78 P 3.77 B 14.58]
t=1770 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=51) [T 4.50 P 3.29 B 14.45]
t=1783 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 7.18 P 2.78 B 14.31]
t=1798 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 6.82 P 2.19 B 14.14]
t=1823 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=24) [T 6.22 P 4.21 B 13.86]
t=1838 A0 process(input_slot=1,station=0) -> started +14t [T 5.86 P 3.62 B 13.70]
t=1852 A1 process(input_slot=2,station=0) -> started +13t [T 5.53 P 3.07 B 13.54]
t=1865 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 5.22 P 5.55 B 13.40]
t=1878 A0 process(input_slot=2,station=0) -> started +12t [T 4.90 P 5.04 B 13.26]
t=1890 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=37) [T 7.62 P 4.57 B 13.12]
t=1901 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 7.35 P 7.14 B 13.00]
t=1916 A0 process(input_slot=3,station=0) -> started +14t [T 6.99 P 6.55 B 12.84]
t=1929 A1 process(input_slot=3,station=0) -> started +12t [T 6.68 P 6.04 B 12.69]
t=1941 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 6.39 P 8.56 B 12.56]
t=1954 A0 move_to(target_zone=3) -> pending +12t [T 6.08 P 8.05 B 12.42]
t=1966 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 8.79 P 7.58 B 12.28]
t=1981 A1 move_to(target_zone=1) -> pending +14t [T 8.43 P 6.99 B 12.12]
t=1994 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=39) [T 8.12 P 6.48 B 11.98]
t=2006 A1 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=24) [T 7.83 P 6.00 B 11.84]
t=2018 A0 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 7.54 P 5.53 B 11.71]
t=2035 A1 gather(resource_node=8) -> started +16t STALE(ended,age=28) [T 7.14 P 4.86 B 11.52]
t=2049 A0 gather(resource_node=10) -> started +13t STALE(ended,age=30) [T 6.80 P 4.31 B 11.37]
t=2061 A1 gather(resource_node=8) -> started +11t STALE(ended,age=25) [T 6.51 P 3.84 B 11.24]
t=2075 A0 gather(resource_node=10) -> started +13t STALE(ended,age=25) [T 6.18 P 3.29 B 11.08]
t=2098 A1 gather(resource_node=8) -> started +22t STALE(ended,age=36) [T 5.62 P 2.38 B 10.83]
t=2116 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=40) [T 5.19 P 1.67 B 10.63]
t=2137 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=38) [T 4.69 P 0.85 B 10.40]
t=2153 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=36) [T 4.30 P 0.22 B 10.22]
t=2177 A0 deposit(target=0,slot=0) -> success +23t STALE(ended,age=23) [T 3.73 P 2.96 B 9.96]
t=2198 A0 process(input_slot=1,station=0) -> started +20t [T 3.22 P 2.13 B 9.72]
t=2213 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=75) [T 2.86 P 1.54 B 9.56]
t=2229 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=30) [T 2.48 P 3.91 B 9.38]
t=2251 A0 process(input_slot=2,station=0) -> started +21t [T 1.95 P 3.05 B 9.14]
t=2265 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=51) [T 1.62 P 2.50 B 10.98]
t=2351 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=99) [T 0.00 P 2.96 B 10.03]
t=2368 A1 move_to(target_zone=1) -> pending +16t [T 0.00 P 2.29 B 9.85]
t=2379 A0 process(input_slot=3,station=0) -> started +10t [T 0.00 P 1.86 B 9.73]
t=2391 A0 observe() -> ok +11t [T 0.00 P 1.43 B 9.60]
t=2399 A1 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=30) [T 0.00 P 1.07 B 9.50]
t=2411 A0 deposit(target=0,slot=0) -> success +11t [T 0.00 P 3.60 B 9.37]
t=2436 A0 move_to(target_zone=1) -> pending +24t [T 0.00 P 2.62 B 9.10]
t=2446 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=46) [T 0.00 P 2.22 B 8.99]
t=2458 A0 observe() -> ok +11t [T 0.00 P 1.79 B 8.86]
t=2466 A0 gather(resource_node=7) -> started +8t [T 0.00 P 1.43 B 8.76]
t=2476 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=29) [T 0.00 P 1.04 B 8.65]
t=2486 A0 gather(resource_node=7) -> started +9t STALE(ended,age=19) [T 0.00 P 0.65 B 8.54]
t=2496 A1 observe() -> ok +9t [T 0.00 P 0.29 B 8.44]
t=2505 A1 deposit(target=0,slot=0) -> success +9t [T 2.98 P 0.00 B 8.33]
t=2525 A0 gather(resource_node=7) -> started +19t STALE(ended,age=38) [T 2.50 P 0.00 B 8.11]
t=2535 A1 move_to(target_zone=3) -> pending +9t [T 2.26 P 0.00 B 8.00]
t=2545 A0 gather(resource_node=7) -> started +9t STALE(ended,age=19) [T 2.02 P 0.00 B 7.89]
t=2554 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=18) [T 1.80 P 0.00 B 7.79]
t=2565 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=19) [T 1.54 P 0.00 B 7.67]
t=2575 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 1.30 P 0.00 B 7.56]
t=2590 A1 observe() -> ok +14t [T 0.96 P 0.00 B 7.41]
t=2599 A1 process(input_slot=0,station=0) -> started +9t [T 0.72 P 0.00 B 7.30]
t=2611 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=45) [T 0.43 P 0.00 B 7.16]
t=2623 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 0.14 P 2.96 B 7.03]
t=2637 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=25) [T 2.98 P 2.41 B 6.88]
t=2656 A0 process(input_slot=1,station=0) -> started +18t [T 2.52 P 1.66 B 6.67]
t=2667 A1 process(input_slot=1,station=0) -> started +10t [T 2.26 P 1.23 B 6.55]
t=2678 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 4.99 P 0.80 B 6.42]
t=2697 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=29) [T 4.54 P 0.05 B 8.21]
t=2709 A1 move_to(target_zone=4) -> pending +11t [T 4.25 P 0.00 B 8.08]
t=2720 A0 process(input_slot=2,station=0) -> started +10t [T 3.98 P 0.00 B 7.96]
t=2731 A1 observe() -> ok +10t [T 3.74 P 0.00 B 7.85]
t=2741 A1 gather(resource_node=11) -> started +10t [T 3.48 P 0.00 B 7.73]
t=2752 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 6.22 P 0.00 B 7.61]
t=2762 A1 gather(resource_node=11) -> started +9t STALE(ended,age=20) [T 5.98 P 0.00 B 7.50]
t=2774 A0 process(input_slot=3,station=0) -> started +11t [T 5.69 P 0.00 B 7.36]
t=2784 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 5.45 P 0.00 B 7.25]
t=2795 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 8.18 P 0.00 B 7.13]
t=2809 A0 move_to(target_zone=1) -> pending +13t [T 7.85 P 0.00 B 6.98]
t=2820 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 7.58 P 0.00 B 6.86]
t=2833 A1 observe() -> ok +12t [T 7.30 P 0.00 B 6.72]
t=2843 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=33) [T 7.03 P 0.00 B 6.60]
t=2854 A1 deposit(target=0,slot=0) -> success +10t [T 6.77 P 1.96 B 6.48]
t=2867 A1 process(input_slot=1,station=0) -> started +12t [T 6.46 P 1.45 B 6.34]
t=2877 A0 gather(resource_node=7) -> started +9t STALE(ended,age=33) [T 6.22 P 1.06 B 6.23]
t=2888 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 5.95 P 2.62 B 6.11]
t=2902 A1 process(input_slot=2,station=0) -> started +13t [T 5.62 P 2.07 B 5.95]
t=2913 A0 gather(resource_node=7) -> started +10t STALE(ended,age=35) [T 5.35 P 1.64 B 5.83]
t=2927 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 5.02 P 1.09 B 7.68]
t=2941 A1 move_to(target_zone=4) -> pending +13t [T 4.68 P 0.54 B 7.52]
t=2960 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=46) [T 4.22 P 0.00 B 7.31]
t=2978 A1 observe() -> ok +17t [T 3.82 P 0.00 B 7.12]
t=2991 A1 gather(resource_node=11) -> started +13t [T 3.48 P 0.00 B 6.97]
t=3007 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=46) [T 3.10 P 0.00 B 6.79]
t=3024 A1 gather(resource_node=11) -> started +16t STALE(ended,age=32) [T 2.69 P 0.00 B 6.60]
t=3042 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 2.26 P 0.00 B 6.41]
t=3064 A1 observe() -> ok +21t [T 1.75 P 0.00 B 6.17]
