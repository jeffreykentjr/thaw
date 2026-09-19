## H. HEADER
t=0-3347 unit_id=seed-tl_terra_8/terra_LATSTRESS_replay_f3/s206_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=206
t=0-3347 outcome=loss survival=3347/3500 realized_gap=14.18 cv=0.47 turns: decision=242 dispatch=229 dispatch_all=229 observe=8 clock=0 get_rules=0 no_tool=0 fail=5
t=0-3347 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=39/63/63/63 cost_usd=4.482 censored=False infra_excluded=False
t=0-3347 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3347 digest_version=1.1 est_tokens=10224 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=340 10% T=14.8/30 P=20.6/30 B=20.2/30 I=100.0
t=680 20% T=15.7/30 P=16.2/30 B=18.5/30 I=100.0
t=1046 30% T=12.9/30 P=10.8/30 B=16.5/30 I=100.0
t=1390 40% T=13.6/30 P=9.3/30 B=12.7/30 I=100.0
t=1739 50% T=11.3/30 P=10.6/30 B=10.8/30 I=100.0
t=2068 60% T=9.4/30 P=9.6/30 B=9.2/30 I=100.0
t=2442 70% T=9.4/30 P=3.1/30 B=5.0/30 I=98.9
t=2793 80% T=7.0/30 P=1.4/30 B=3.2/30 I=83.0
t=3142 90% T=1.6/30 P=3.7/30 B=1.3/30 I=52.3
t=2152 thermal first < 25% of max (7.35/30)
t=3095 thermal first < 10% of max (2.72/30)
t=1214 power first < 25% of max (7.22/30)
t=2280 power first < 10% of max (1.26/30)
t=2223 biofilter first < 25% of max (7.46/30)
t=2815 biofilter first < 10% of max (2.92/30)
t=3223-3281 thermal OFFLINE 58t | at onset: A0 Z0 process:started, A1 Z0 move
t=2528-2626 power OFFLINE 98t | at onset: A0 Z4 gather:started, A1 Z1 gather
t=2838-3035 power OFFLINE 197t | at onset: A0 Z4 gather, A1 Z0 deposit:success
t=3300-3339 power OFFLINE 39t | at onset: A0 Z0 process, A1 R0>Z1@0.07 move:pending
t=3267-3347 biofilter OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 noop:failed_precondition
t=2319 integrity first < 100 (98.95)
t=3347 integrity floor 0.00
t=3347 DEATH killing lane(s): biofilter

## T. TRIP/CYCLE TABLE
t=34-406 A0.C1 Z0>Z3 20t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 (1 stalls) | deposit x4 power [P 17.1->21.9] | idle 303t in 16 spans (long: t=175-210,t=230-262,t=274-300,t=329-360) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=407-739 A0.C2 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 10t | process x3 | deposit x3 power [P 14.8->18.3] | idle 272t in 12 spans (long: t=576-601,t=626-664,t=670-702,t=703-739) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=740-1100 A0.C3 Z0>Z3 15t | gather x3 node10x3 cryo 15u | >Z0 13t | process x3 | deposit x3 power [P 9.7->12.2] | idle 304t in 11 spans (long: t=751-790,t=848-880,t=937-1000,t=1030-1059) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1101-1411 A0.C4 Z0>Z3 64t | gather x3 node10x3 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 5.1->11.9] | idle 247t in 13 spans (long: t=1112-1173,t=1328-1356,t=1372-1400) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=1412-1738 A0.C5 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 21t | process x4 | deposit x4 power [P 4.6->11.3] | idle 259t in 14 spans (long: t=1446-1482,t=1681-1720) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1739-2067 A0.C6 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 3.4->10.2] | idle 261t in 14 spans (long: t=1750-1786,t=1790-1828,t=1860-1887) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2068-2441 A0.C7 Z0>Z4 35t | gather x4 node11x4 cryo 15u | >Z0 65t | process x4 | deposit x4 power [P 0.2->3.5] | idle 286t in 14 spans (long: t=2089-2117,t=2121-2151,t=2244-2297) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2442-2792 A0.C8 Z0>Z4 21t | gather x4 node11x4 cryo 15u | >Z0 36t | process x4 | deposit x4 power [P 0.0->2.0] | idle 258t in 14 spans (long: t=2568-2595,t=2662-2691,t=2721-2752) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2793-3347 A0.C9 Z0>Z4 22t | gather x4 node11x4 cryo 15u | >Z0 35t | process x3 | deposit x3 power [P 3.0->2.0] | idle 466t in 11 spans (long: t=2829-2870,t=2962-3094,t=3168-3222,t=3228-3338) | turns: 12 dispatch, 1 observe, 0 clock, 0 fail
t=0-3347 A0 SUMMARY cycles=9 slots/trip={3: 2, 4: 7} lane_mix={'power': 34} mean_cycle=367t idle=2656t (79.4% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 18, 'gather': 34, 'process': 34, 'deposit': 34}
t=41-417 A1.C1 Z0>Z1 21t | gather x4 node8x2 node7x2 xeno/ore 15u | >Z0 19t | process x4 | deposit x2 biofilter [B 17.5->20.2] deposit x2 thermal [T 13.4->16.5] | idle 301t in 14 spans (long: t=187-237,t=257-285,t=286-312,t=340-371) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=418-771 A1.C2 Z0>Z1 16t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 26t | process x4 | deposit x2 thermal [T 12.2->16.7] deposit x2 biofilter [B 16.7->19.7] | idle 278t in 14 spans (long: t=680-724) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=772-1164 A1.C3 Z0>Z1 19t | gather x3 node7x3 ore 10u | >Z0 28t | process x3 | deposit x3 thermal [T 9.2->15.2] | idle 327t in 12 spans (long: t=832-866,t=1016-1045,t=1074-1164) | turns: 11 dispatch, 0 observe, 0 clock, 1 fail
t=1165-1472 A1.C4 Z0>Z1 20t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 23t | process x4 | deposit x3 thermal [T 9.2->15.9] deposit x1 biofilter [B 12.1->13.8] | idle 232t in 14 spans (long: t=1306-1333,t=1395-1421,t=1437-1462) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1473-1958 A1.C5 Z0>Z1 21t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 21t | process x4 | deposit x3 thermal [T 9.8->14.1] deposit x1 biofilter [B 10.3->12.0] | idle 410t in 14 spans (long: t=1507-1532,t=1536-1562,t=1589-1623,t=1660-1686,t=1710-1751,t=1776-1813,t=1814-1841,t=1869-1958) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1959-2462 A1.C6 Z0>Z1 28t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 30t | process x4 | deposit x3 thermal [T 4.3->10.3] deposit x1 biofilter [B 5.0->6.9] | idle 428t in 14 spans (long: t=1974-2000,t=2004-2038,t=2042-2102,t=2106-2137,t=2180-2209,t=2215-2287,t=2311-2353,t=2354-2385) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2463-2855 A1.C7 Z0>Z1 24t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 18t | process x4 | deposit x3 thermal [T 4.1->9.7] deposit x1 biofilter [B 2.8->4.7] | idle 317t in 14 spans (long: t=2522-2560,t=2623-2649,t=2675-2705,t=2711-2739,t=2740-2766,t=2772-2803) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2856-3109 A1.C8 Z0>Z3 15t | gather x2 node10x2 cryo 5u | >Z0 11t | process x3 | deposit x2 power [P 0.0->4.3] | idle 191t in 10 spans (long: t=3004-3034,t=3078-3109) | turns: 9 dispatch, 3 observe, 0 clock, 1 fail
t=3110-3299 A1.C9 Z0>Z1 32t | gather x2 node7x2 ore 5u | >Z0 20t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 142t in 7 spans (long: t=3125-3155,t=3159-3184) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=3300-3347 A1.C10 Z0>Z1 18t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-3347 A1 SUMMARY cycles=10 slots/trip={0: 1, 2: 2, 3: 1, 4: 6} lane_mix={'biofilter': 8, 'thermal': 21, 'power': 2} mean_cycle=330t idle=2626t (78.5% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 19, 'gather': 31, 'process': 31, 'deposit': 33}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=34 over 242 turns
t=0 E.2 STALE-basis dispatches: 160/234 dispatch turns (basis action already ended: 125; arrival bets while basis showed en route: 35; failed among stale: 5; basis age p50=26 max=153 ticks). Per-dispatch flags are in the step list.
t=159 E.3 A0 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=141); STALE basis t=141 showed move in flight, ended ~t=152
t=262 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=225); STALE basis t=225 showed process in flight, ended ~t=230
t=948 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=922); STALE basis t=922 showed process in flight, ended ~t=927
t=1157 E.6 compaction #1 tokens_before=120547 summary=ok
t=2280 E.7 compaction #2 tokens_before=121225 summary=ok
t=2319 E.8 integrity 100.0->98.9 over 1 steps (declining)
t=2528-2626 E.9 integrity 98.9->83.3 over 7 steps (declining)
t=2528 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z4 gather:started, A1 Z1 gather
t=2528 E.11 n_offline 0->1
t=2626 E.12 power back ONLINE (offline since t=2528)
t=2626 E.13 n_offline 1->0
t=2780 E.14 integrity 83.3->83.0 over 1 steps (declining)
t=2838-3035 E.15 integrity 83.0->52.3 over 15 steps (declining)
t=2838 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z4 gather, A1 Z0 deposit:success
t=2838 E.17 n_offline 0->1
t=2975 E.18 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2960); STALE basis t=2960 showed process in flight, ended ~t=2970
t=3035 E.19 power back ONLINE (offline since t=2838)
t=3035 E.20 n_offline 1->0
t=3223-3347 E.21 integrity 52.3->0.0 over 8 steps (declining)
t=3223 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=3223 E.23 n_offline 0->1
t=3266 E.24 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=3237); STALE basis t=3237 showed process in flight, ended ~t=3242
t=3267 E.25 biofilter OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 noop:failed_precondition
t=3267 E.26 n_offline 1->2
t=3281 E.27 thermal back ONLINE (offline since t=3223)
t=3281 E.28 n_offline 2->1
t=3300 E.29 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R0>Z1@0.07 move:pending
t=3300 E.30 n_offline 1->2
t=3339 E.31 power back ONLINE (offline since t=3300)
t=3339 E.32 n_offline 2->1
t=3348 E.33 terminal_state -> terminal_loss
t=3094-3347 TERMINAL SEGMENT (last 15 decision turns):
t=3094 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=153) [T 2.72 P 3.60 B 1.83]
t=3109 A1 move_to(target_zone=1) -> pending +14t [T 2.36 P 3.01 B 1.67]
t=3122 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=27) [T 2.05 P 4.50 B 1.52]
t=3141 A0 process(input_slot=1,station=0) -> started +18t [T 1.59 P 3.75 B 1.31]
t=3155 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=45) [T 1.26 P 3.20 B 1.16]
t=3167 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 0.97 P 4.73 B 1.03]
t=3184 A1 gather(resource_node=7) -> started +16t STALE(ended,age=28) [T 0.56 P 4.06 B 0.84]
t=3202 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 0.13 P 3.35 B 0.64]
t=3222 A0 process(input_slot=2,station=0) -> started +19t [T 0.00 P 2.56 B 0.42]
t=3236 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=33) [T 0.00 P 2.01 B 0.26]
t=3266 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +29t STALE(ended,age=29) [T 0.00 P 0.83 B 0.00]
t=3280 A1 deposit(target=0,slot=2) -> success +13t [T 2.98 P 0.28 B 0.00]
t=3299 A1 move_to(target_zone=1) -> pending +18t [T 2.52 P 0.00 B 0.00]
t=3318 A0 observe() -> ok +18t [T 2.09 P 0.00 B 0.00]
t=3338 A0 deposit(target=0,slot=0) -> success +20t [T 1.58 P 1.96 B 0.00]
t=3155-3347 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3155 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=45) [T 1.26 P 3.20 B 1.16]
t=3167 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 0.97 P 4.73 B 1.03]
t=3184 A1 gather(resource_node=7) -> started +16t STALE(ended,age=28) [T 0.56 P 4.06 B 0.84]
t=3202 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 0.13 P 3.35 B 0.64]
t=3222 A0 process(input_slot=2,station=0) -> started +19t [T 0.00 P 2.56 B 0.42]
t=3236 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=33) [T 0.00 P 2.01 B 0.26]
t=3266 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +29t STALE(ended,age=29) [T 0.00 P 0.83 B 0.00]
t=3280 A1 deposit(target=0,slot=2) -> success +13t [T 2.98 P 0.28 B 0.00]
t=3299 A1 move_to(target_zone=1) -> pending +18t [T 2.52 P 0.00 B 0.00]
t=3338 A0 deposit(target=0,slot=0) -> success +20t [T 1.58 P 1.96 B 0.00]

## C. CONTROLLER TURN USE
t=0-350 dispatch=26 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:12 A1:12
t=350-700 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=700-1050 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:12
t=1050-1400 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=1400-1750 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:12
t=1750-2100 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:8
t=2100-2450 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:10
t=2450-2800 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=2800-3150 dispatch=22 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:13
t=3150-3500 dispatch=10 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:3 A1:6
t=15-21 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1157 S.1 compaction #1 tokens_before=120547 checkpoint_tick=1101 summary=ok (2290 chars verbatim below)
t=1157 S.1 | We are in an endurance run at about tick 1101/3500. All subsystems have remained online and integrity is 100. Current base buffers approximately: Thermal 14.6 (low), Power 11.7 (low), Biofilter 15.8 (ok). Drains are thermal .024/tick, power .0394/tick (shortest runway), bio .011/tick. We must continue frequent gather/process/deposit loops, prioritizing power before it goes offline and keeping thermal above zero.
t=1157 S.1 | 
t=1157 S.1 | Agent 0 role: CryoCrystal/FuelRod supply. It is currently on route R3 from Z0 to Z3, heading Z3, inventory contains one leftover raw CryoCrystal in slot 3 (quality .9) because I mistakenly departed without processing it. Once in Z3, gather 3 more CryoCrystal to fill all four slots, then return Z0, process each at station 0, and deposit FuelRods to outpost target 0. A crystal stack (5, quality .9) produces 3 FuelRods. Z3 node 10 still has roughly 47 units and regenerates, so usable. Z4 also has higher crystal reserve (~120) but is farther through Z3, unnecessary currently.
t=1157 S.1 | 
t=1157 S.1 | Agent 1 role: GeothermalOre/HeatCell and Xenoflora/Filter supply. It is currently idle in Z0, empty. Send it to Z1 via R0. Gather primarily GeothermalOre node 7 first (thermal is low), ideally 2–3 stacks, then 1–2 Xenoflora node 8 if bio needs support. Return Z0, process at station 0, deposit HeatCells/FilterCompounds. Each raw 5 stack at quality .7 yields 3 HeatCells or 2 FilterCompounds. Z1 ore is around 63 and xenoflora around 80, both regenerate. No observed corruption at Z1; all agents clean.
t=1157 S.1 | 
t=1157 S.1 | Map/resources: Z0 outpost/station 0/outpost target 0. Z1 has node 7 ore and node 8 xenoflora, both always accessible. Z3 has node 10 crystal always accessible. Z2 ore is lower quality .5, avoid. Z5/Z6 gated by thaw .5; thaw has remained 0 throughout this early stage. Route durations: Z0-Z3 ~11 ticks, Z0-Z1 ~15 ticks.
t=1157 S.1 | 
t=1157 S.1 | Important mechanic learned: processed output may go into an arbitrary empty slot rather than original input (often slot 0, but once HeatCell appeared slot 3); always inspect `can_deposit` or inventory before depositing. Station ID is 0 (I initially failed with station 1). Outpost target ID is 0. Processing can run concurrently for two agents. Do not interrupt in-flight processing/gathering with moves until complete. Keep dispatching actions one tool call at a time.
t=2280 S.2 compaction #2 tokens_before=121225 checkpoint_tick=2223 summary=ok (2361 chars verbatim below)
t=2280 S.2 | Endurance run around tick 2223/3500. Integrity remains 100; all subsystems online, but buffers are currently low and require close attention: Thermal ~5.65, Power ~3.50 (critical), Biofilter ~7.46. Drains roughly thermal .024/tick, power .0394/tick, bio .011/tick. No corruption or fauna incidents yet; thaw remains 0 everywhere, gated Z5/Z6 unusable.
t=2280 S.2 | 
t=2280 S.2 | Agent 0 is the FuelRod runner. It has a full inventory of four CryoCrystal stacks (5 each, quality .8) harvested from Z4 node 11. It is currently ON route R4 from Z4 toward Z3, commanded target Z0, then will traverse R3 Z3->Z0. It must reach outpost and immediately process/deposit crystals. Each Z4 stack quality .8 yields round(5*.8*.6)=2 FuelRods, so four stacks yield 8 total; process/deposit one at a time. Power is at 3.5, and the return trip is lengthy (~21 ticks from Z4 to Z0), so process/deposit FuelRods urgently upon arrival. First deposit expected after ~route completion +5 process ticks; power may possibly briefly go offline, causing 10-tick processing, but there are four stacks. Thermal is also critical but Agent 1 has heat supply arriving sooner.
t=2280 S.2 | 
t=2280 S.2 | Agent 1 is returning/processing geothermal and xenoflora supply. It is currently in Z0, has just been processing its first GeothermalOre stack (likely completed or near completion) from a full recent load: 3 GeothermalOre stacks quality .7 and 1 Xenoflora stack quality .7. Need deposit/process them all. Each ore stack yields 3 HeatCells, each xenoflora stack yields 2 FilterCompounds. Prioritize depositing processed HeatCells promptly because thermal buffer is 5.6; then process/deposit xenoflora as bio buffer permits. It has plenty energy/recharges at Z0.
t=2280 S.2 | 
t=2280 S.2 | Map/node status: Z1 node 7 ore ~37.7 and node 8 xenoflora ~76.7, regenerating; use Agent1 loops, preferably 3 ore +1 xeno. Z3 node10 crystal is depleted down ~16.6 and regenerates slowly; stop using it for bulk. Z4 node11 crystal has ~102.5, high capacity/regeneration, use Agent0’s Z4 loops despite additional route time. Z2 ore is .5 quality, avoid. Z5/6 remain locked until thaw .5.
t=2280 S.2 | 
t=2280 S.2 | Processing station=0, outpost target=0. Processed output often appears in slot 0 rather than original input, so inspect inventory/available actions after processing before deposit. Avoid interrupting in-flight gather/process/movement. Keep Agent0 as fuel runner Z4 and Agent1 thermal/bio Z1.

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=21 A1 observe() -> ok +6t [T 19.50 P 24.17 B 19.77]
t=33 A0 move_to(target_zone=3) -> pending +12t [T 19.18 P 23.66 B 19.62]
t=40 A1 move_to(target_zone=1) -> pending +6t [T 19.02 P 23.39 B 19.55]
t=54 A0 observe() -> ok +13t [T 18.70 P 22.87 B 19.40]
t=61 A0 gather(resource_node=10) -> started +7t [T 18.51 P 22.56 B 19.32]
t=74 A1 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=33) [T 18.20 P 22.05 B 19.17]
t=84 A0 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 17.96 P 21.65 B 19.06]
t=93 A1 gather(resource_node=8) -> started +8t STALE(ended,age=18) [T 17.74 P 21.30 B 18.96]
t=103 A0 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 17.50 P 20.91 B 18.85]
t=112 A1 gather(resource_node=7) -> started +8t STALE(ended,age=18) [T 17.29 P 20.55 B 18.75]
t=121 A0 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 17.07 P 20.20 B 18.65]
t=130 A1 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 16.86 P 19.84 B 18.55]
t=140 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=18) [T 16.62 P 19.45 B 18.44]
t=150 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 16.38 P 19.06 B 18.33]
t=159 A0 process(input_slot=0,station=1) -> failed_precondition valid=false +8t STALE(arrival_bet,age=18) [T 16.16 P 18.70 B 18.23]
t=169 A0 process(input_slot=0,station=0) -> started +9t [T 15.92 P 18.31 B 18.12]
t=181 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=30) [T 15.63 P 17.84 B 17.99]
t=200 A0 observe() -> ok +18t [T 15.20 P 17.13 B 17.79]
t=210 A0 deposit(target=0,slot=0) -> success +10t [T 14.94 P 19.70 B 17.67]
t=224 A0 process(input_slot=1,station=0) -> started +13t [T 14.60 P 19.14 B 17.52]
t=237 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=55) [T 14.29 P 18.63 B 19.37]
t=251 A1 process(input_slot=2,station=0) -> started +13t [T 13.95 P 18.08 B 19.22]
t=262 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=37) [T 13.69 P 17.65 B 19.10]
t=273 A0 deposit(target=0,slot=0) -> success +10t [T 13.42 P 20.22 B 18.98]
t=285 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=33) [T 16.14 P 19.74 B 18.84]
t=300 A0 process(input_slot=2,station=0) -> started +14t [T 15.78 P 19.15 B 18.68]
t=312 A1 process(input_slot=1,station=0) -> started +11t [T 15.49 P 18.68 B 18.54]
t=328 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=27) [T 15.10 P 21.05 B 18.37]
t=339 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=26) [T 14.84 P 20.62 B 20.25]
t=360 A0 process(input_slot=3,station=0) -> started +20t [T 14.34 P 19.79 B 20.01]
t=371 A1 process(input_slot=3,station=0) -> started +10t [T 14.07 P 19.36 B 19.89]
t=383 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 13.78 P 21.89 B 19.76]
t=395 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 16.50 P 21.41 B 19.63]
t=406 A0 move_to(target_zone=3) -> pending +10t [T 16.23 P 20.98 B 19.51]
t=417 A1 move_to(target_zone=1) -> pending +10t [T 15.97 P 20.55 B 19.39]
t=433 A0 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=26) [T 15.58 P 19.92 B 19.21]
t=447 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=29) [T 15.25 P 19.37 B 19.05]
t=459 A0 gather(resource_node=10) -> started +11t STALE(ended,age=25) [T 14.96 P 18.89 B 18.92]
t=470 A1 gather(resource_node=7) -> started +10t STALE(ended,age=22) [T 14.70 P 18.46 B 18.80]
t=481 A0 gather(resource_node=10) -> started +10t STALE(ended,age=21) [T 14.43 P 18.03 B 18.68]
t=492 A1 gather(resource_node=8) -> started +10t STALE(ended,age=21) [T 14.17 P 17.60 B 18.56]
t=502 A0 gather(resource_node=10) -> started +9t STALE(ended,age=20) [T 13.93 P 17.20 B 18.45]
t=513 A1 gather(resource_node=8) -> started +10t STALE(ended,age=20) [T 13.66 P 16.77 B 18.33]
t=526 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=23) [T 13.35 P 16.26 B 18.18]
t=536 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 13.11 P 15.86 B 18.07]
t=548 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=21) [T 12.82 P 15.39 B 17.94]
t=562 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 12.49 P 14.84 B 17.78]
t=575 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 12.18 P 17.33 B 17.64]
t=589 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 14.84 P 16.78 B 17.49]
t=601 A0 process(input_slot=1,station=0) -> started +11t [T 14.55 P 16.31 B 17.35]
t=612 A1 process(input_slot=1,station=0) -> started +10t [T 14.29 P 15.87 B 17.23]
t=625 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 13.98 P 18.36 B 17.09]
t=637 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 16.69 P 17.89 B 16.96]
t=650 A1 process(input_slot=2,station=0) -> started +12t [T 16.38 P 17.38 B 16.81]
t=664 A0 process(input_slot=2,station=0) -> started +13t [T 16.04 P 16.83 B 16.66]
t=679 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=28) [T 15.68 P 16.24 B 18.49]
t=702 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=37) [T 15.13 P 18.33 B 18.24]
t=724 A1 process(input_slot=3,station=0) -> started +21t [T 14.60 P 17.46 B 18.00]
t=739 A0 move_to(target_zone=3) -> pending +14t [T 14.24 P 16.87 B 17.83]
t=754 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 13.88 P 16.28 B 19.66]
t=771 A1 move_to(target_zone=1) -> pending +16t [T 13.47 P 15.61 B 19.48]
t=790 A0 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=50) [T 13.02 P 14.87 B 19.27]
t=803 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=31) [T 12.70 P 14.35 B 19.12]
t=816 A0 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 12.39 P 13.84 B 18.98]
t=828 A1 gather(resource_node=7) -> started +11t STALE(ended,age=24) [T 12.10 P 13.37 B 18.85]
t=844 A0 gather(resource_node=10) -> started +15t STALE(ended,age=27) [T 11.72 P 12.74 B 18.67]
t=866 A1 gather(resource_node=7) -> started +21t STALE(ended,age=37) [T 11.19 P 11.87 B 18.43]
t=880 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=35) [T 10.86 P 11.32 B 18.27]
t=893 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 10.54 P 10.81 B 18.13]
t=906 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=25) [T 10.23 P 10.30 B 17.99]
t=921 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 9.87 P 9.71 B 17.82]
t=936 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 9.51 P 12.12 B 17.66]
t=948 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=26) [T 9.22 P 11.65 B 17.52]
t=960 A1 deposit(target=0,slot=3) -> success +11t [T 11.94 P 11.17 B 17.39]
t=985 A1 process(input_slot=1,station=0) -> started +24t [T 11.34 P 10.19 B 17.11]
t=1000 A0 process(input_slot=1,station=0) -> started +14t [T 10.98 P 9.60 B 16.95]
t=1015 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 13.62 P 9.01 B 16.78]
t=1029 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=28) [T 13.28 P 11.46 B 16.63]
t=1045 A1 process(input_slot=2,station=0) -> started +15t [T 12.90 P 10.83 B 16.45]
t=1059 A0 process(input_slot=2,station=0) -> started +13t [T 12.56 P 10.28 B 16.30]
t=1073 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 15.22 P 9.73 B 16.14]
t=1087 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 14.89 P 12.18 B 15.99]
t=1100 A0 move_to(target_zone=3) -> pending +12t [T 14.58 P 11.66 B 15.85]
t=1164 A1 move_to(target_zone=1) -> pending +7t [T 13.04 P 9.15 B 15.14]
t=1173 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=72) [T 12.82 P 8.79 B 15.04]
t=1184 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=19) [T 12.56 P 8.36 B 14.92]
t=1193 A0 gather(resource_node=10) -> started +8t STALE(ended,age=19) [T 12.34 P 8.00 B 14.82]
t=1204 A1 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 12.08 P 7.57 B 14.70]
t=1213 A0 gather(resource_node=10) -> started +8t STALE(ended,age=19) [T 11.86 P 7.22 B 14.60]
t=1224 A1 gather(resource_node=7) -> started +10t STALE(ended,age=19) [T 11.60 P 6.78 B 14.48]
t=1235 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 11.34 P 6.35 B 14.35]
t=1245 A1 gather(resource_node=8) -> started +9t STALE(ended,age=20) [T 11.10 P 5.96 B 14.24]
t=1257 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=21) [T 10.81 P 5.49 B 14.11]
t=1267 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 10.57 P 5.09 B 14.00]
t=1277 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 10.33 P 7.70 B 13.89]
t=1290 A0 process(input_slot=1,station=0) -> started +12t [T 10.02 P 7.19 B 13.75]
t=1300 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=32) [T 9.78 P 6.79 B 13.64]
t=1312 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 9.49 P 9.32 B 13.50]
t=1322 A0 process(input_slot=2,station=0) -> started +9t [T 9.25 P 8.93 B 13.39]
t=1333 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=32) [T 11.98 P 8.49 B 13.27]
t=1346 A1 process(input_slot=1,station=0) -> started +12t [T 11.67 P 7.98 B 13.13]
t=1356 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=33) [T 11.43 P 10.59 B 13.02]
t=1366 A0 process(input_slot=3,station=0) -> started +9t [T 11.19 P 10.19 B 12.91]
t=1376 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 13.95 P 9.80 B 12.80]
t=1389 A1 process(input_slot=2,station=0) -> started +12t [T 13.64 P 9.29 B 12.65]
t=1400 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=33) [T 13.38 P 11.86 B 12.53]
t=1411 A0 move_to(target_zone=3) -> pending +10t [T 13.11 P 11.42 B 12.41]
t=1421 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=31) [T 15.87 P 11.03 B 12.30]
t=1431 A1 process(input_slot=3,station=0) -> started +9t [T 15.63 P 10.64 B 12.19]
t=1442 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=30) [T 15.37 P 10.20 B 12.07]
t=1462 A1 deposit(target=0,slot=0) -> success +19t STALE(ended,age=30) [T 14.89 P 9.42 B 13.85]
t=1472 A1 move_to(target_zone=1) -> pending +9t [T 14.65 P 9.02 B 13.74]
t=1482 A0 gather(resource_node=10) -> started +9t STALE(ended,age=39) [T 14.41 P 8.63 B 13.63]
t=1493 A0 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 14.14 P 8.20 B 13.51]
t=1503 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=30) [T 13.90 P 7.80 B 13.40]
t=1520 A0 gather(resource_node=10) -> started +16t STALE(ended,age=26) [T 13.50 P 7.13 B 13.21]
t=1532 A1 gather(resource_node=7) -> started +11t STALE(ended,age=28) [T 13.21 P 6.66 B 13.08]
t=1541 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=20) [T 12.99 P 6.31 B 12.98]
t=1562 A1 gather(resource_node=7) -> started +20t STALE(ended,age=29) [T 12.49 P 5.48 B 12.74]
t=1574 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=32) [T 12.20 P 5.01 B 12.61]
t=1585 A1 gather(resource_node=8) -> started +10t STALE(ended,age=22) [T 11.94 P 4.57 B 12.49]
t=1596 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 11.67 P 7.14 B 12.37]
t=1611 A0 process(input_slot=1,station=0) -> started +14t [T 11.31 P 6.55 B 12.20]
t=1623 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=37) [T 11.02 P 6.08 B 12.07]
t=1634 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 10.76 P 8.65 B 11.95]
t=1644 A0 process(input_slot=2,station=0) -> started +9t [T 10.52 P 8.25 B 11.84]
t=1654 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=30) [T 10.28 P 7.86 B 11.73]
t=1665 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 10.02 P 10.43 B 11.61]
t=1675 A0 process(input_slot=3,station=0) -> started +9t [T 9.78 P 10.03 B 11.50]
t=1686 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 12.51 P 9.60 B 11.38]
t=1704 A1 process(input_slot=1,station=0) -> started +17t [T 12.08 P 8.89 B 11.18]
t=1720 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=44) [T 11.70 P 11.26 B 11.00]
t=1738 A0 move_to(target_zone=3) -> pending +17t [T 11.26 P 10.55 B 10.80]
t=1751 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=46) [T 13.95 P 10.04 B 10.66]
t=1770 A1 process(input_slot=3,station=0) -> started +18t [T 13.50 P 9.29 B 10.45]
t=1786 A0 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=47) [T 13.11 P 8.66 B 10.27]
t=1813 A1 deposit(target=0,slot=0) -> success +26t STALE(ended,age=42) [T 12.46 P 7.60 B 11.97]
t=1828 A0 gather(resource_node=10) -> started +14t STALE(ended,age=41) [T 12.10 P 7.01 B 11.81]
t=1841 A1 process(input_slot=2,station=0) -> started +12t [T 11.79 P 6.50 B 11.66]
t=1856 A0 gather(resource_node=10) -> started +14t STALE(ended,age=27) [T 11.43 P 5.91 B 11.50]
t=1868 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=26) [T 14.14 P 5.44 B 11.37]
t=1887 A0 gather(resource_node=10) -> started +18t STALE(ended,age=30) [T 13.69 P 4.69 B 11.16]
t=1900 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 13.38 P 4.18 B 11.01]
t=1919 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=18) [T 12.92 P 3.43 B 10.80]
t=1933 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 12.58 P 5.88 B 10.65]
t=1946 A0 process(input_slot=1,station=0) -> started +12t [T 12.27 P 5.37 B 10.51]
t=1958 A1 move_to(target_zone=1) -> pending +11t [T 11.98 P 4.89 B 10.37]
t=1970 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 11.70 P 7.42 B 10.24]
t=1986 A0 process(input_slot=2,station=0) -> started +15t [T 11.31 P 6.79 B 10.06]
t=2000 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=41) [T 10.98 P 6.24 B 9.91]
t=2012 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 10.69 P 8.77 B 9.78]
t=2025 A0 process(input_slot=3,station=0) -> started +12t [T 10.38 P 8.26 B 9.63]
t=2038 A1 gather(resource_node=7) -> started +12t STALE(ended,age=37) [T 10.06 P 7.74 B 9.49]
t=2053 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=27) [T 9.70 P 10.15 B 9.32]
t=2067 A0 move_to(target_zone=4) -> pending +13t [T 9.37 P 9.60 B 9.17]
t=2102 A1 gather(resource_node=7) -> started +34t STALE(ended,age=63) [T 8.53 P 8.23 B 8.78]
t=2117 A0 gather(resource_node=11) -> started +14t STALE(arrival_bet,age=49) [T 8.17 P 7.64 B 8.62]
t=2137 A1 gather(resource_node=8) -> started +19t STALE(ended,age=34) [T 7.69 P 6.85 B 8.40]
t=2151 A0 gather(resource_node=11) -> started +13t STALE(ended,age=33) [T 7.35 P 6.30 B 8.24]
t=2164 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 7.04 P 5.79 B 8.10]
t=2177 A0 gather(resource_node=11) -> started +12t STALE(ended,age=25) [T 6.73 P 5.27 B 7.96]
t=2194 A0 gather(resource_node=11) -> started +16t STALE(ended,age=16) [T 6.32 P 4.60 B 7.77]
t=2209 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=44) [T 5.96 P 4.01 B 7.60]
t=2222 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=27) [T 5.65 P 3.50 B 7.46]
t=2287 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=77) [T 7.09 P 0.94 B 6.74]
t=2297 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=74) [T 6.85 P 0.55 B 6.63]
t=2305 A1 process(input_slot=1,station=0) -> started +7t [T 6.66 P 0.24 B 6.54]
t=2318 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=20) [T 6.34 P 1.96 B 6.40]
t=2339 A0 process(input_slot=1,station=0) -> started +20t [T 5.84 P 1.13 B 6.17]
t=2353 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=47) [T 8.50 P 0.58 B 6.01]
t=2364 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=24) [T 8.24 P 2.15 B 5.89]
t=2375 A0 process(input_slot=2,station=0) -> started +10t [T 7.98 P 1.72 B 5.77]
t=2385 A1 process(input_slot=2,station=0) -> started +9t [T 7.74 P 1.32 B 5.66]
t=2393 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 7.54 P 3.01 B 5.57]
t=2402 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=16) [T 10.33 P 2.65 B 5.47]
t=2412 A0 process(input_slot=3,station=0) -> started +9t [T 10.09 P 2.26 B 5.36]
t=2422 A1 process(input_slot=3,station=0) -> started +9t [T 9.85 P 1.87 B 5.25]
t=2432 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 9.61 P 3.47 B 5.14]
t=2441 A0 move_to(target_zone=4) -> pending +8t [T 9.39 P 3.12 B 5.04]
t=2450 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=27) [T 9.18 P 2.77 B 6.94]
t=2462 A1 move_to(target_zone=1) -> pending +11t [T 8.89 P 2.29 B 6.81]
t=2474 A0 gather(resource_node=11) -> started +11t STALE(arrival_bet,age=32) [T 8.60 P 1.82 B 6.68]
t=2486 A0 gather(resource_node=11) -> started +11t STALE(ended,age=11) [T 8.31 P 1.35 B 6.54]
t=2497 A1 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=34) [T 8.05 P 0.92 B 6.42]
t=2506 A0 gather(resource_node=11) -> started +8t STALE(ended,age=19) [T 7.83 P 0.56 B 6.32]
t=2518 A1 gather(resource_node=7) -> started +11t STALE(ended,age=20) [T 7.54 P 0.09 B 6.19]
t=2527 A0 gather(resource_node=11) -> started +8t STALE(ended,age=20) [T 7.33 P 0.00 B 6.09]
t=2546 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 6.87 P 0.00 B 5.88]
t=2560 A1 gather(resource_node=7) -> started +13t STALE(ended,age=41) [T 6.54 P 0.00 B 5.73]
t=2582 A1 gather(resource_node=8) -> started +21t STALE(ended,age=21) [T 6.01 P 0.00 B 5.48]
t=2595 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=48) [T 5.70 P 0.00 B 5.34]
t=2607 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 5.41 P 0.00 B 5.21]
t=2625 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=29) [T 4.98 P 1.96 B 5.01]
t=2640 A0 process(input_slot=1,station=0) -> started +14t [T 4.62 P 1.37 B 4.84]
t=2649 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=41) [T 4.40 P 1.02 B 4.74]
t=2661 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=20) [T 4.11 P 2.54 B 4.61]
t=2674 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 6.80 P 2.03 B 4.47]
t=2691 A0 process(input_slot=2,station=0) -> started +16t [T 6.39 P 1.36 B 4.28]
t=2705 A1 process(input_slot=1,station=0) -> started +13t [T 6.06 P 0.81 B 4.13]
t=2720 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=28) [T 5.70 P 2.22 B 3.96]
t=2739 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=33) [T 8.24 P 1.47 B 3.75]
t=2752 A0 process(input_slot=3,station=0) -> started +12t [T 7.93 P 0.96 B 3.61]
t=2766 A1 process(input_slot=2,station=0) -> started +13t [T 7.59 P 0.41 B 3.45]
t=2779 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 7.28 P 1.96 B 3.31]
t=2792 A0 move_to(target_zone=4) -> pending +12t [T 6.97 P 1.45 B 3.17]
t=2803 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=36) [T 9.70 P 1.02 B 3.04]
t=2814 A1 process(input_slot=3,station=0) -> started +10t [T 9.44 P 0.58 B 2.92]
t=2825 A0 gather(resource_node=11) -> started +10t STALE(arrival_bet,age=32) [T 9.18 P 0.15 B 2.80]
t=2837 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 8.89 P 0.00 B 4.67]
t=2855 A1 move_to(target_zone=3) -> pending +17t [T 8.46 P 0.00 B 4.47]
t=2870 A0 gather(resource_node=11) -> started +14t STALE(ended,age=44) [T 8.10 P 0.00 B 4.30]
t=2885 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=29) [T 7.74 P 0.00 B 4.14]
t=2896 A0 gather(resource_node=11) -> started +10t STALE(ended,age=25) [T 7.47 P 0.00 B 4.02]
t=2907 A1 gather(resource_node=10) -> started +10t STALE(ended,age=21) [T 7.21 P 0.00 B 3.90]
t=2918 A0 gather(resource_node=11) -> started +10t STALE(ended,age=21) [T 6.94 P 0.00 B 3.77]
t=2929 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 6.68 P 0.00 B 3.65]
t=2940 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 6.42 P 0.00 B 3.53]
t=2959 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=29) [T 5.96 P 0.00 B 3.32]
t=2975 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 5.58 P 0.00 B 3.15]
t=2993 A1 process(input_slot=0,station=0) -> started +17t [T 5.14 P 0.00 B 2.95]
t=3008 A1 observe() -> ok +14t [T 4.81 P 0.00 B 2.79]
t=3022 A1 observe() -> ok +14t [T 4.47 P 0.00 B 2.64]
t=3034 A1 deposit(target=0,slot=2) -> success +12t [T 4.16 P 2.96 B 2.49]
t=3051 A1 process(input_slot=1,station=0) -> started +16t [T 3.75 P 2.29 B 2.31]
t=3064 A1 observe() -> ok +12t [T 3.46 P 1.82 B 2.17]
t=3077 A1 deposit(target=0,slot=0) -> success +13t [T 3.13 P 4.27 B 2.02]
t=3094 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=153) [T 2.72 P 3.60 B 1.83]
t=3109 A1 move_to(target_zone=1) -> pending +14t [T 2.36 P 3.01 B 1.67]
t=3122 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=27) [T 2.05 P 4.50 B 1.52]
t=3141 A0 process(input_slot=1,station=0) -> started +18t [T 1.59 P 3.75 B 1.31]
t=3155 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=45) [T 1.26 P 3.20 B 1.16]
t=3167 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 0.97 P 4.73 B 1.03]
t=3184 A1 gather(resource_node=7) -> started +16t STALE(ended,age=28) [T 0.56 P 4.06 B 0.84]
t=3202 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 0.13 P 3.35 B 0.64]
t=3222 A0 process(input_slot=2,station=0) -> started +19t [T 0.00 P 2.56 B 0.42]
t=3236 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=33) [T 0.00 P 2.01 B 0.26]
t=3266 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +29t STALE(ended,age=29) [T 0.00 P 0.83 B 0.00]
t=3280 A1 deposit(target=0,slot=2) -> success +13t [T 2.98 P 0.28 B 0.00]
t=3299 A1 move_to(target_zone=1) -> pending +18t [T 2.52 P 0.00 B 0.00]
t=3318 A0 observe() -> ok +18t [T 2.09 P 0.00 B 0.00]
t=3338 A0 deposit(target=0,slot=0) -> success +20t [T 1.58 P 1.96 B 0.00]
