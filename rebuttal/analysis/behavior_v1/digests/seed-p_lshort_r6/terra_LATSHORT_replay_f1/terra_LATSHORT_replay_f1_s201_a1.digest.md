## H. HEADER
t=0-3500 unit_id=seed-p_lshort_r6/terra_LATSHORT_replay_f1/s201_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 6.0Hz effort=low seed=201
t=0-3500 outcome=win survival=3500/3500 realized_gap=11.90 cv=0.56 turns: decision=320 dispatch=288 dispatch_all=288 observe=28 clock=0 get_rules=0 no_tool=0 fail=4
t=0-3500 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=47/79/79/79 cost_usd=5.967 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-3500 digest_version=1.1 est_tokens=12454 compressed=none warnings=0

## M. BUFFER MILESTONES
t=10 0% T=19.8/21 P=24.6/30 B=19.9/20 I=100.0
t=342 10% T=19.5/21 P=20.5/30 B=16.2/20 I=100.0
t=696 20% T=14.0/21 P=18.6/30 B=18.0/20 I=100.0
t=1045 30% T=17.6/21 P=16.9/30 B=16.2/20 I=100.0
t=1395 40% T=18.2/21 P=18.1/30 B=16.3/20 I=100.0
t=1732 50% T=19.2/21 P=15.8/30 B=14.6/20 I=100.0
t=2097 60% T=19.3/21 P=11.5/30 B=12.6/20 I=100.0
t=2435 70% T=17.9/21 P=8.2/30 B=10.8/20 I=100.0
t=2793 80% T=12.3/21 P=4.1/30 B=10.9/20 I=99.8
t=3146 90% T=6.8/21 P=1.4/30 B=9.0/20 I=87.5
t=3500 100% T=4.2/21 P=1.2/30 B=5.0/20 I=68.8
t=3088 thermal first < 25% of max (5.23/21)
t=3344 thermal first < 10% of max (2.09/21)
t=2307 power first < 25% of max (7.20/30)
t=2628 power first < 10% of max (2.56/30)
t=2901-2980 power OFFLINE 79t | at onset: A0 Z0 process:started, A1 Z0 move
t=3188-3252 power OFFLINE 64t | at onset: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=3406-3460 power OFFLINE 54t | at onset: A0 Z0 move:success, A1 Z0 move
t=2695 integrity first < 100 (99.85)
t=3460 integrity floor 68.80
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=23-288 A0.C1 Z0>Z1 18t | gather x4 node7x4 ore 15u | >Z0 17t | process x4 | deposit x4 thermal [T 16.6->21.0] | idle 189t in 15 spans | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=289-528 A0.C2 Z0>Z1 15t | gather x4 node8x4 xeno 15u | >Z0 21t | process x3 | deposit x3 biofilter [B 15.2->20.0] | idle 171t in 12 spans (long: t=332-363,t=472-497) | turns: 12 dispatch, 2 observe, 0 clock, 0 fail
t=529-822 A0.C3 Z0>Z1 21t | gather x3 node7x3 ore 15u | >Z0 21t | process x4 | deposit x3 thermal [T 12.0->18.6] deposit x1 biofilter [B 17.1->19.0] | idle 222t in 13 spans (long: t=561-588,t=794-822) | turns: 13 dispatch, 1 observe, 0 clock, 0 fail
t=823-1107 A0.C4 Z0>Z1 26t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 19t | process x4 | deposit x3 thermal [T 12.6->20.2] deposit x1 biofilter [B 15.8->17.7] | idle 209t in 14 spans (long: t=838-896) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1108-1423 A0.C5 Z0>Z1 21t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 18t | process x4 | deposit x3 thermal [T 15.1->20.8] deposit x1 biofilter [B 14.8->16.7] | idle 238t in 13 spans (long: t=1132-1161,t=1165-1194,t=1198-1227,t=1362-1394) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1424-1751 A0.C6 Z0>Z1 22t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 15t | process x3 | deposit x2 thermal [T 16.6->20.5] deposit x1 biofilter [B 13.8->15.6] | idle 259t in 12 spans (long: t=1459-1485,t=1489-1514,t=1677-1751) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=1752-2050 A0.C7 Z0>Z1 18t | gather x3 node7x2 node8 ore/xeno 15u | >Z0 20t | process x4 | deposit x1 biofilter [B 12.4->14.3] deposit x3 thermal [T 13.7->21.0] | idle 227t in 13 spans (long: t=1767-1847) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=2051-2325 A0.C8 Z0>Z1 18t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 17t | process x4 | deposit x1 biofilter [B 11.4->13.2] deposit x3 thermal [T 15.9->21.0] | idle 198t in 15 spans (long: t=2080-2105,t=2136-2161) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=2326-2729 A0.C9 Z0>Z1 29t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 24t | process x3 | deposit x2 biofilter [B 9.7->12.7] deposit x1 thermal [T 14.4->17.1] | idle 335t in 12 spans (long: t=2369-2399,t=2403-2434,t=2438-2470,t=2628-2729) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=2730-3298 A0.C10 Z0>Z1 16t | gather x3 node8x2 node7 xeno/ore 15u | >Z0 14t | process x3 | deposit x1 biofilter [B 8.1->10.0] deposit x1 thermal [T 4.7->7.5] | idle 500t in 10 spans (long: t=2819-2900,t=2911-3056,t=3072-3119,t=3120-3145,t=3151-3298) | turns: 10 dispatch, 3 observe, 0 clock, 0 fail
t=3299-3500 A0.C11 Z0>Z1 16t | gather x2 node7x2 ore 10u | >Z0 25t | process x1 | deposit x2 thermal [T 0.6->4.7] | idle 136t in 6 spans (long: t=3451-3486) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=0-3500 A0 SUMMARY cycles=11 slots/trip={2: 1, 3: 3, 4: 7} lane_mix={'thermal': 26, 'biofilter': 13} mean_cycle=315t idle=2684t (76.7% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 22, 'gather': 39, 'process': 37, 'deposit': 39}
t=32-271 A1.C1 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 10t | process x3 | deposit x3 power [P 19.1->23.7] | idle 179t in 12 spans (long: t=202-228,t=234-261) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=272-576 A1.C2 Z0>Z3 17t | gather x3 node10x3 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 17.4->23.6] | idle 241t in 13 spans (long: t=345-372,t=432-461,t=483-510) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=577-931 A1.C3 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 15.7->21.6] | idle 287t in 14 spans (long: t=602-628,t=748-780,t=781-808,t=854-903) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=932-1219 A1.C4 Z0>Z3 17t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 15.8->22.4] | idle 220t in 14 spans (long: t=1079-1120) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1220-1505 A1.C5 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 16.4->23.1] | idle 218t in 14 spans (long: t=1375-1405) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1506-1879 A1.C6 Z0>Z4 29t | gather x4 node11x4 cryo 15u | >Z0 23t | process x4 | deposit x4 power [P 16.0->16.2] | idle 286t in 14 spans (long: t=1665-1700,t=1701-1731,t=1737-1769,t=1770-1839) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1880-2150 A1.C7 Z0>Z4 25t | gather x4 node11x4 cryo 15u | >Z0 27t | process x4 | deposit x4 power [P 9.3->13.7] | idle 183t in 14 spans (long: t=1932-1957) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=2151-2480 A1.C8 Z0>Z4 21t | gather x4 node11x4 cryo 15u | >Z0 28t | process x4 | deposit x4 power [P 6.4->9.3] | idle 242t in 14 spans (long: t=2211-2237,t=2241-2269,t=2291-2316,t=2429-2457) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2481-2785 A1.C9 Z0>Z4 20t | gather x4 node11x4 cryo 15u | >Z0 25t | process x4 | deposit x4 power [P 0.2->4.7] | idle 216t in 14 spans (long: t=2644-2694) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=2786-3100 A1.C10 Z0>Z4 32t | gather x4 node11x4 cryo 15u | >Z0 23t | process x5 | deposit x4 power [P 0.0->3.7] | idle 210t in 16 spans (long: t=2807-2832,t=3046-3087) | turns: 15 dispatch, 6 observe, 0 clock, 1 fail
t=3101-3314 A1.C11 Z0>Z3 19t | gather x2 node10x2 cryo 10u | >Z0 13t | process x2 | deposit x2 power [P 0.0->4.7] | idle 163t in 8 spans (long: t=3285-3314) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=3315-3500 A1.C12 Z0>Z3 18t | gather x2 node10x2 cryo 5u | >Z0 12t | process x2 | deposit x1 power [P 0.0->3.0] | idle 110t in 6 spans | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=12 slots/trip={2: 2, 3: 1, 4: 9} lane_mix={'power': 43} mean_cycle=288t idle=2555t (73.0% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 24, 'gather': 43, 'process': 44, 'deposit': 44}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=9 p90=14 max=30 over 320 turns
t=0 E.2 STALE-basis dispatches: 186/292 dispatch turns (basis action already ended: 149; arrival bets while basis showed en route: 37; failed among stale: 4; basis age p50=22 max=96 ticks). Per-dispatch flags are in the step list.
t=182 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=166); STALE basis t=166 showed process in flight, ended ~t=171
t=891 E.4 compaction #1 tokens_before=120613 summary=ok
t=1834 E.5 compaction #2 tokens_before=121402 summary=ok
t=2297 E.6 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2289); STALE basis t=2289 showed process in flight, ended ~t=2294
t=2681 E.7 compaction #3 tokens_before=120290 summary=ok
t=2695 E.8 integrity 100.0->99.8 over 1 steps (declining)
t=2714 E.9 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2705); STALE basis t=2705 showed process in flight, ended ~t=2710
t=2901-2980 E.10 integrity 99.8->87.5 over 7 steps (declining)
t=2901 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=2901 E.12 n_offline 0->1
t=2924 E.13 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2909); STALE basis t=2909 showed process in flight, ended ~t=2919
t=2980 E.14 power back ONLINE (offline since t=2901)
t=2980 E.15 n_offline 1->0
t=3188-3252 E.16 integrity 87.5->77.2 over 7 steps (declining)
t=3188 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=3188 E.18 n_offline 0->1
t=3252 E.19 power back ONLINE (offline since t=3188)
t=3252 E.20 n_offline 1->0
t=3406-3460 E.21 integrity 77.2->68.8 over 6 steps (declining)
t=3406 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=3406 E.23 n_offline 0->1
t=3460 E.24 power back ONLINE (offline since t=3406)
t=3460 E.25 n_offline 1->0
t=3505 E.26 terminal_state -> terminal_win
t=3406-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3406 A0 observe() -> ok +12t [T 0.60 P 0.00 B 6.13]
t=3418 A0 deposit(target=0,slot=0) -> success +12t [T 3.29 P 0.00 B 5.98]
t=3429 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 3.02 P 0.00 B 5.86]
t=3440 A0 process(input_slot=2,station=0) -> started +10t [T 2.76 P 0.00 B 5.74]
t=3450 A1 observe() -> ok +9t [T 2.54 P 0.00 B 5.64]
t=3459 A1 deposit(target=0,slot=2) -> success +9t [T 2.30 P 2.96 B 5.53]
t=3468 A1 process(input_slot=1,station=0) -> started +8t [T 2.09 P 2.61 B 5.43]
t=3478 A0 observe() -> ok +9t [T 1.87 P 2.25 B 5.33]
t=3486 A0 deposit(target=0,slot=0) -> success +8t [T 4.66 P 1.90 B 5.23]
t=3496 A1 observe() -> ok +9t [T 4.44 P 1.54 B 5.13]
t=3355-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3355 A0 gather(resource_node=7) -> started +11t STALE(ended,age=22) [T 1.80 P 1.87 B 6.68]
t=3367 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 1.51 P 1.39 B 6.55]
t=3380 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 1.20 P 0.88 B 6.40]
t=3393 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 0.89 P 0.37 B 6.26]
t=3418 A0 deposit(target=0,slot=0) -> success +12t [T 3.29 P 0.00 B 5.98]
t=3429 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 3.02 P 0.00 B 5.86]
t=3440 A0 process(input_slot=2,station=0) -> started +10t [T 2.76 P 0.00 B 5.74]
t=3459 A1 deposit(target=0,slot=2) -> success +9t [T 2.30 P 2.96 B 5.53]
t=3468 A1 process(input_slot=1,station=0) -> started +8t [T 2.09 P 2.61 B 5.43]
t=3486 A0 deposit(target=0,slot=0) -> success +8t [T 4.66 P 1.90 B 5.23]

## C. CONTROLLER TURN USE
t=0-350 dispatch=34 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:17 A1:16
t=350-700 dispatch=31 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:14
t=700-1050 dispatch=31 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:15
t=1050-1400 dispatch=32 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:16
t=1400-1750 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:15
t=1750-2100 dispatch=31 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:16
t=2100-2450 dispatch=33 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:16 A1:16
t=2450-2800 dispatch=29 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:16
t=2800-3150 dispatch=23 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:16
t=3150-3500 dispatch=20 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:13
t=3226-3242 longest consecutive observe run: 3 turns, 16 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=891 S.1 compaction #1 tokens_before=120613 checkpoint_tick=849 summary=ok (2402 chars verbatim below)
t=891 S.1 | Two-agent endurance plan: maintain parallel supply lanes. Agent 0 is the thermal/bio lane via Z1; Agent 1 is the power lane via Z3. Gather four slots when possible, return to Z0, process/deposit quickly. Thermal and power are the priority; bio has much slower drain and is currently healthy.
t=891 S.1 | 
t=891 S.1 | Map/resources learned:
t=891 S.1 | - Z1 (route R0 from Z0, ~15 ticks): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.70. Ore is partly depleted but regenerates; recent ore around 59, xeno around 72.
t=891 S.1 | - Z3 (R3 from Z0, ~11 ticks): CryoCrystal node 10, always accessible, quality ~0.90. It was harvested heavily and recently around 42, but regenerates.
t=891 S.1 | - Z2 ore is low quality (~0.50), avoid unless necessary.
t=891 S.1 | - Z4 crystal exists (quality ~0.8) but farther; Z5/Z6 gated at thaw>=0.5 and thaw has remained 0.00 so far.
t=891 S.1 | - No corruption, fauna, or leviathan issues encountered. All routes traversable/frozen.
t=891 S.1 | 
t=891 S.1 | Current approximate base at tick 849:
t=891 S.1 | Integrity 100, all online.
t=891 S.1 | Thermal buffer ~16.34/21.
t=891 S.1 | Power ~18.58/30.
t=891 S.1 | Biofilter ~18.36/20.
t=891 S.1 | No subsystems ever went offline.
t=891 S.1 | 
t=891 S.1 | Current agents:
t=891 S.1 | - Agent 0: arrived in Z1, empty inventory, energy ~80.5. Last action shown as completed move. It should gather GeothermalOre node 7 repeatedly (up to 4 slots) and return to Z0; thermal is safe but should be topped before it gets low. It can take xeno only if bio begins falling, but bio is currently fine.
t=891 S.1 | - Agent 1: in Z0, full energy, processing CryoCrystal in slot 2 (started tick 849, 5 ticks). Inventory: slots 2 and 3 are raw CryoCrystal; slots 0/1 empty. After current process completes, deposit output (normally ends up slot 0 due free slot), process remaining slot 3, deposit, then travel to Z3 for another full crystal load.
t=891 S.1 | 
t=891 S.1 | Important processing detail: processed output often appears in the first free inventory slot, not necessarily the input slot. Check depositable slots or use slot 0 after processing when a free slot exists. Earlier an attempted deposit of input slot failed for this reason.
t=891 S.1 | 
t=891 S.1 | Next actions:
t=891 S.1 | 1. Let/observe Agent 1 finish current processing, deposit slot 0, process slot 3, deposit; then send Agent 1 to Z3.
t=891 S.1 | 2. Command Agent 0 to gather ore node 7 three or four times, then return to Z0. Process/deposit ore to restore thermal toward cap.
t=891 S.1 | 3. Continue alternating: Agent 1 crystal/power; Agent 0 ore/thermal. Use Agent 0 for xeno only occasionally to keep bio near cap.
t=1834 S.2 compaction #2 tokens_before=121402 checkpoint_tick=1770 summary=ok (2712 chars verbatim below)
t=1834 S.2 | Two-agent endurance strategy remains stable: keep Agent 0 on thermal/bio supply from Z1 and Agent 1 on power supply, now primarily from Z4 due depletion of Z3. All systems have stayed online and integrity remains 100.
t=1834 S.2 | 
t=1834 S.2 | Map/resource facts:
t=1834 S.2 | - Z1: GeothermalOre node 7, Xenoflora node 8, always accessible, quality ~0.70. Ore has been heavily used but regenerates. At latest observation: ore ~30.85, xeno ~76.33. Z1 is 15 ticks from outpost via R0.
t=1834 S.2 | - Z3 Cryo node 10, q~0.9, has been heavily depleted but regenerating (~22.03). Avoid as main lane now.
t=1834 S.2 | - Z4 Cryo node 11, q~0.8, abundant ~105.46 and regenerates; accessed via Z0->Z3->Z4, ~21 ticks outbound/return. Each 5 crystal at q .8 processes to 2 FuelRods, unlike Z3’s 3 at q .9.
t=1834 S.2 | - Z2 ore is poor q~0.5. Z5/6 still inaccessible (thaw remains 0). No fauna/corruption/leviathan events or route problems.
t=1834 S.2 | - Processing outputs commonly appear in slot 0 if there is a spare slot. For full raw inventory, output replaces input slot. Always use available-action/inventory display after process if uncertain.
t=1834 S.2 | 
t=1834 S.2 | Current state at tick ~1770:
t=1834 S.2 | - Base: Integrity 100; thermal ~18.24/21, power ~16.33/30, bio ~14.19/20, all online. Power is priority in runway terms, then thermal; bio needs occasional xeno loads.
t=1834 S.2 | - Agent 0: in Z1, energy ~80.55, inventory contains one leftover raw GeothermalOre in slot 2 (mistakenly traveled out with it). Last action move completed. It should gather node 7 in remaining 3 empty slots, ideally gather xeno in one slot if bio is around/below 15, then return Z0. Do not forget existing slot 2 raw ore; process/deposit it with the rest upon return.
t=1834 S.2 | - Agent 1: at Z0, energy 100, inventory raw CryoCrystal (q .8) slots 2 and 3; slots 0/1 empty. Last action was successful deposit of 2 FuelRods from prior processed slot. It should process slot 2, deposit slot 0 (2 FuelRods), process slot 3, deposit; then dispatch to Z4 for a four-slot crystal load. Power is 16.3 but two raw loads will restore 8 points and is safe.
t=1834 S.2 | 
t=1834 S.2 | Immediate next commands:
t=1834 S.2 | 1. Agent 1 process input slot 2 at station 0; after completion deposit output slot 0; then process slot 3 and deposit.
t=1834 S.2 | 2. Agent 0 gather ore node 7 (fills next open slot); repeat until three empty slots filled. Given bio ~14.2, make the final gathered slot Xenoflora node 8 if three ore plus existing ore is enough thermal (it is).
t=1834 S.2 | 3. Send Agent 0 back to Z0, process/deposit raw items, prioritizing xeno if bio approaches ~13; then thermal. Send Agent 1 to Z4 once its inventory is clear.
t=1834 S.2 | 4. Maintain recurrence: Agent 0 Z1 3 ore + 1 xeno loads; Agent 1 Z4 4 crystal loads. Agent 1’s long Z4 transit is okay because power runway is ~400 ticks at this buffer, but process/deposit promptly on return.
t=2681 S.3 compaction #3 tokens_before=120290 checkpoint_tick=2639 summary=ok (2383 chars verbatim below)
t=2681 S.3 | Endurance remains stable: integrity has stayed 100 and all subsystems online. The only danger is allowing power to reach zero while Agent 1 is returning; current immediate load will prevent that.
t=2681 S.3 | 
t=2681 S.3 | Roles / recurring plan:
t=2681 S.3 | - Agent 0: Z1 supply lane for thermal and bio. Gather mixed loads, ideally 2 GeothermalOre + 2 Xenoflora when bio is below ~12, otherwise 3 ore + 1 xeno. Return Z0, process/deposit xeno first if bio is low, then ore. Output slot behavior: with spare capacity, processed item goes into an empty slot; with full raw inventory it replaces input slot. Check inventory/available actions if unsure.
t=2681 S.3 | - Agent 1: Z4 CryoCrystal lane. Four 5-unit crystals at q=.8 become 2 FuelRods each (8 total/load), enough for the long travel. Process/deposit all raw slots immediately upon return, then redeploy to Z4.
t=2681 S.3 | 
t=2681 S.3 | Map/resource facts:
t=2681 S.3 | - Z1 ore node 7 q~.70, currently depleted but regenerating, last about 11.5; can still gather two full 5-unit slots and then partial/regen. Xeno node 8 q~.70, abundant ~75.
t=2681 S.3 | - Z4 crystal node 11 q~.80, still ample ~66 and regenerating. Preferred power lane.
t=2681 S.3 | - Z3 crystal q~.9 but only ~41 currently; Z2 ore q~.5. Do not switch unless necessary.
t=2681 S.3 | - Z5/6 thaw gates remain inaccessible since all thaw displays stay 0.
t=2681 S.3 | - No threats, corruption, leviathans, or route failures observed.
t=2681 S.3 | 
t=2681 S.3 | Current snapshot approx tick 2639:
t=2681 S.3 | - Base integrity 100. Thermal 16.01/21, power 2.13/30 (critical but online), bio 12.60/20.
t=2681 S.3 | - Agent 1 at Z0, energy ~60, full inventory four raw CryoCrystal q .8 slots 0–3. A process on slot 0 was just dispatched at t2639; normal processing duration 5 ticks since power remains online. Next: deposit processed output (likely slot 0 because full raw replaces input) immediately to add 2 FuelRods, then process/deposit slots 1,2,3. This saves power before zero. After clear, send to Z4.
t=2681 S.3 | - Agent 0 at Z0, energy 100, raw GeothermalOre q .7 in slot 2 only. It just deposited a xeno output and is idle. It can process/deposit this ore, then go Z1. But Agent 1’s power processing/deposits are higher priority. Bio is safe around 12.6; thermal safe around 16.
t=2681 S.3 | 
t=2681 S.3 | Important mechanics:
t=2681 S.3 | - Z1↔Z0 takes ~15 ticks; Z0↔Z3↔Z4 ~21 ticks one way.
t=2681 S.3 | - Do not interrupt movement with commands; observe only if needed.
t=2681 S.3 | - Power runway currently only ~50 ticks, but Agent 1 is already at base with four crystals, so first deposit is urgent and sufficient.

## X. STEP LIST
t=10 A0 observe() -> ok +9t [T 19.76 P 24.61 B 19.89]
t=15 A1 observe() -> ok +5t [T 19.64 P 24.41 B 19.83]
t=22 A0 move_to(target_zone=1) -> pending +7t [T 19.45 P 24.09 B 19.75]
t=31 A1 move_to(target_zone=3) -> pending +8t [T 19.23 P 23.74 B 19.65]
t=41 A0 observe() -> ok +9t [T 19.02 P 23.39 B 19.55]
t=47 A0 gather(resource_node=7) -> started +6t [T 18.85 P 23.11 B 19.47]
t=54 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=22) [T 18.68 P 22.84 B 19.39]
t=61 A0 gather(resource_node=7) -> started +6t STALE(ended,age=13) [T 18.51 P 22.56 B 19.32]
t=71 A1 gather(resource_node=10) -> started +9t STALE(ended,age=16) [T 18.27 P 22.17 B 19.21]
t=78 A0 gather(resource_node=7) -> started +6t STALE(ended,age=16) [T 18.10 P 21.89 B 19.13]
t=88 A1 gather(resource_node=10) -> started +9t STALE(ended,age=16) [T 17.86 P 21.50 B 19.02]
t=95 A0 gather(resource_node=7) -> started +6t STALE(ended,age=16) [T 17.70 P 21.22 B 18.94]
t=102 A1 gather(resource_node=10) -> started +6t STALE(ended,age=13) [T 17.53 P 20.95 B 18.86]
t=108 A0 move_to(target_zone=0) -> pending +5t STALE(ended,age=12) [T 17.38 P 20.71 B 18.80]
t=115 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=12) [T 17.22 P 20.43 B 18.72]
t=126 A0 observe() -> ok +10t [T 16.98 P 20.04 B 18.61]
t=134 A0 process(input_slot=0,station=0) -> started +8t [T 16.76 P 19.69 B 18.51]
t=141 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=25) [T 16.59 P 19.41 B 18.43]
t=149 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=14) [T 19.40 P 19.10 B 18.34]
t=157 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 19.21 P 21.78 B 18.26]
t=165 A0 process(input_slot=1,station=0) -> started +7t [T 19.02 P 21.47 B 18.17]
t=172 A1 process(input_slot=1,station=0) -> started +6t [T 18.85 P 21.19 B 18.09]
t=182 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=16) [T 18.61 P 20.80 B 17.98]
t=191 A0 deposit(target=0,slot=0) -> success +8t [T 20.98 P 20.44 B 17.88]
t=201 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=28) [T 20.74 P 23.05 B 17.77]
t=213 A0 process(input_slot=2,station=0) -> started +11t [T 20.45 P 22.58 B 17.64]
t=228 A1 process(input_slot=2,station=0) -> started +14t [T 20.09 P 21.99 B 17.47]
t=237 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=23) [T 20.98 P 21.63 B 17.37]
t=251 A0 process(input_slot=3,station=0) -> started +13t [T 20.64 P 21.08 B 17.22]
t=261 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=32) [T 20.40 P 23.69 B 17.11]
t=271 A1 move_to(target_zone=3) -> pending +9t [T 20.16 P 23.29 B 17.00]
t=280 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=28) [T 20.98 P 22.94 B 16.90]
t=288 A0 move_to(target_zone=1) -> pending +7t [T 20.78 P 22.62 B 16.81]
t=295 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=23) [T 20.62 P 22.35 B 16.73]
t=304 A0 observe() -> ok +8t [T 20.42 P 22.03 B 16.64]
t=311 A0 gather(resource_node=8) -> started +7t [T 20.23 P 21.72 B 16.56]
t=320 A1 gather(resource_node=10) -> started +8t STALE(ended,age=24) [T 20.02 P 21.37 B 16.46]
t=328 A0 gather(resource_node=8) -> started +7t STALE(ended,age=16) [T 19.82 P 21.05 B 16.37]
t=341 A1 gather(resource_node=10) -> started +12t STALE(ended,age=20) [T 19.51 P 20.54 B 16.22]
t=363 A0 gather(resource_node=8) -> started +21t STALE(ended,age=34) [T 18.98 P 19.67 B 15.98]
t=372 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=30) [T 18.77 P 19.32 B 15.88]
t=381 A0 gather(resource_node=8) -> started +8t STALE(ended,age=17) [T 18.55 P 18.96 B 15.78]
t=392 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 18.29 P 18.53 B 15.66]
t=403 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=30) [T 18.02 P 18.10 B 15.54]
t=414 A0 observe() -> ok +10t [T 17.78 P 17.70 B 15.43]
t=422 A0 process(input_slot=0,station=0) -> started +8t [T 17.57 P 17.35 B 15.33]
t=431 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=27) [T 17.35 P 20.00 B 15.23]
t=441 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 17.11 P 19.60 B 17.12]
t=450 A0 process(input_slot=1,station=0) -> started +8t [T 16.90 P 19.25 B 17.02]
t=461 A1 process(input_slot=1,station=0) -> started +10t [T 16.63 P 18.82 B 16.90]
t=471 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 16.39 P 18.42 B 18.79]
t=482 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 16.13 P 20.99 B 18.67]
t=497 A0 process(input_slot=2,station=0) -> started +14t [T 15.77 P 20.40 B 18.50]
t=510 A1 process(input_slot=2,station=0) -> started +12t [T 15.46 P 19.89 B 18.36]
t=519 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=21) [T 15.24 P 19.53 B 19.99]
t=528 A0 move_to(target_zone=1) -> pending +8t [T 15.02 P 19.18 B 19.89]
t=539 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=28) [T 14.76 P 21.75 B 19.77]
t=549 A1 process(input_slot=3,station=0) -> started +9t [T 14.52 P 21.35 B 19.66]
t=557 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=28) [T 14.33 P 21.04 B 19.57]
t=567 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=17) [T 14.09 P 23.64 B 19.46]
t=576 A1 move_to(target_zone=3) -> pending +8t [T 13.87 P 23.29 B 19.36]
t=588 A0 gather(resource_node=7) -> started +11t STALE(ended,age=30) [T 13.58 P 22.82 B 19.23]
t=598 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 13.34 P 22.42 B 19.12]
t=607 A0 gather(resource_node=7) -> started +8t STALE(ended,age=18) [T 13.13 P 22.07 B 19.02]
t=616 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 12.91 P 21.71 B 18.92]
t=628 A1 gather(resource_node=10) -> started +11t STALE(ended,age=29) [T 12.62 P 21.24 B 18.79]
t=638 A0 observe() -> ok +9t [T 12.41 P 20.89 B 18.69]
t=646 A0 process(input_slot=0,station=0) -> started +8t [T 12.19 P 20.53 B 18.59]
t=656 A1 gather(resource_node=10) -> started +9t STALE(ended,age=27) [T 11.95 P 20.14 B 18.48]
t=673 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=26) [T 14.54 P 19.47 B 18.29]
t=684 A1 gather(resource_node=10) -> started +10t STALE(ended,age=27) [T 14.28 P 19.04 B 18.17]
t=695 A0 process(input_slot=1,station=0) -> started +10t [T 14.02 P 18.61 B 18.05]
t=706 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 13.75 P 18.17 B 17.92]
t=715 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 16.54 P 17.82 B 17.83]
t=725 A0 process(input_slot=2,station=0) -> started +9t [T 16.30 P 17.42 B 17.71]
t=742 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=35) [T 15.89 P 16.76 B 17.53]
t=754 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=28) [T 18.60 P 16.28 B 17.39]
t=768 A0 process(input_slot=3,station=0) -> started +13t [T 18.26 P 15.73 B 17.24]
t=780 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=37) [T 17.98 P 18.26 B 17.11]
t=793 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 17.66 P 17.75 B 18.96]
t=808 A1 process(input_slot=1,station=0) -> started +14t [T 17.30 P 17.16 B 18.80]
t=822 A0 move_to(target_zone=1) -> pending +13t [T 16.97 P 16.61 B 18.64]
t=834 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 16.68 P 19.13 B 18.51]
t=848 A1 process(input_slot=2,station=0) -> started +13t [T 16.34 P 18.58 B 18.36]
t=896 A0 gather(resource_node=7) -> started +5t STALE(arrival_bet,age=73) [T 15.19 P 16.69 B 17.83]
t=903 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=54) [T 15.02 P 19.42 B 17.75]
t=909 A1 process(input_slot=3,station=0) -> started +5t [T 14.88 P 19.18 B 17.68]
t=916 A0 gather(resource_node=7) -> started +6t STALE(ended,age=19) [T 14.71 P 18.91 B 17.61]
t=924 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=14) [T 14.52 P 21.59 B 17.52]
t=931 A1 move_to(target_zone=3) -> pending +6t [T 14.35 P 21.32 B 17.44]
t=939 A0 gather(resource_node=7) -> started +7t STALE(ended,age=22) [T 14.16 P 21.00 B 17.35]
t=948 A0 gather(resource_node=8) -> started +8t STALE(ended,age=8) [T 13.94 P 20.65 B 17.25]
t=964 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=32) [T 13.56 P 20.02 B 17.08]
t=971 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=22) [T 13.39 P 19.74 B 17.00]
t=979 A1 gather(resource_node=10) -> started +7t STALE(ended,age=14) [T 13.20 P 19.43 B 16.91]
t=990 A1 gather(resource_node=10) -> started +10t STALE(ended,age=10) [T 12.94 P 18.99 B 16.79]
t=998 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=26) [T 12.74 P 18.68 B 16.70]
t=1006 A1 gather(resource_node=10) -> started +7t STALE(ended,age=15) [T 12.55 P 18.36 B 16.61]
t=1013 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=14) [T 15.38 P 18.09 B 16.54]
t=1021 A0 process(input_slot=1,station=0) -> started +7t [T 15.19 P 17.77 B 16.45]
t=1028 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=21) [T 15.02 P 17.50 B 16.37]
t=1035 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 17.86 P 17.22 B 16.29]
t=1044 A0 process(input_slot=2,station=0) -> started +8t [T 17.64 P 16.87 B 16.19]
t=1053 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=24) [T 17.42 P 16.51 B 16.09]
t=1062 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 20.21 P 16.16 B 15.99]
t=1070 A0 process(input_slot=3,station=0) -> started +7t [T 20.02 P 15.85 B 15.91]
t=1078 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=24) [T 19.82 P 18.53 B 15.82]
t=1093 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=22) [T 19.46 P 17.94 B 17.65]
t=1107 A0 move_to(target_zone=1) -> pending +13t [T 19.13 P 17.39 B 17.50]
t=1120 A1 process(input_slot=1,station=0) -> started +12t [T 18.82 P 16.88 B 17.35]
t=1128 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=20) [T 18.62 P 16.56 B 17.27]
t=1135 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=14) [T 18.46 P 19.29 B 17.19]
t=1152 A1 process(input_slot=2,station=0) -> started +16t [T 18.05 P 18.62 B 17.00]
t=1161 A0 gather(resource_node=7) -> started +8t STALE(ended,age=32) [T 17.83 P 18.26 B 16.90]
t=1170 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 17.62 P 20.91 B 16.80]
t=1185 A1 process(input_slot=3,station=0) -> started +14t [T 17.26 P 20.32 B 16.64]
t=1194 A0 gather(resource_node=7) -> started +8t STALE(ended,age=32) [T 17.04 P 19.96 B 16.54]
t=1209 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=23) [T 16.68 P 22.37 B 16.37]
t=1219 A1 move_to(target_zone=3) -> pending +9t [T 16.44 P 21.98 B 16.26]
t=1227 A0 gather(resource_node=8) -> started +7t STALE(ended,age=32) [T 16.25 P 21.67 B 16.17]
t=1235 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=15) [T 16.06 P 21.35 B 16.08]
t=1243 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=15) [T 15.86 P 21.04 B 16.00]
t=1252 A1 gather(resource_node=10) -> started +8t STALE(ended,age=16) [T 15.65 P 20.68 B 15.90]
t=1261 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=17) [T 15.43 P 20.33 B 15.80]
t=1276 A1 gather(resource_node=10) -> started +14t STALE(ended,age=23) [T 15.07 P 19.74 B 15.63]
t=1286 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=24) [T 17.83 P 19.34 B 15.52]
t=1298 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 17.54 P 18.87 B 15.39]
t=1308 A0 process(input_slot=1,station=0) -> started +9t [T 17.30 P 18.48 B 15.28]
t=1320 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 17.02 P 18.01 B 15.15]
t=1329 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=20) [T 19.80 P 17.65 B 15.05]
t=1338 A0 process(input_slot=3,station=0) -> started +8t [T 19.58 P 17.30 B 14.95]
t=1349 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=28) [T 19.32 P 16.86 B 14.83]
t=1361 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 19.03 P 16.39 B 16.69]
t=1374 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 18.72 P 18.88 B 16.55]
t=1394 A0 process(input_slot=2,station=0) -> started +19t [T 18.24 P 18.09 B 16.33]
t=1405 A1 process(input_slot=1,station=0) -> started +10t [T 17.98 P 17.66 B 16.21]
t=1414 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 20.76 P 17.31 B 16.11]
t=1423 A0 move_to(target_zone=1) -> pending +8t [T 20.54 P 16.95 B 16.01]
t=1432 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=26) [T 20.33 P 19.60 B 15.91]
t=1445 A1 process(input_slot=2,station=0) -> started +12t [T 20.02 P 19.09 B 15.77]
t=1455 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=31) [T 19.78 P 18.69 B 15.66]
t=1464 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 19.56 P 21.34 B 15.56]
t=1473 A1 process(input_slot=3,station=0) -> started +8t [T 19.34 P 20.98 B 15.46]
t=1485 A0 gather(resource_node=7) -> started +11t STALE(ended,age=29) [T 19.06 P 20.51 B 15.32]
t=1495 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=21) [T 18.82 P 23.12 B 15.21]
t=1505 A1 move_to(target_zone=4) -> pending +9t [T 18.58 P 22.72 B 15.10]
t=1514 A0 gather(resource_node=7) -> started +8t STALE(ended,age=28) [T 18.36 P 22.37 B 15.00]
t=1524 A0 gather(resource_node=8) -> started +9t STALE(ended,age=9) [T 18.12 P 21.98 B 14.89]
t=1534 A1 gather(resource_node=11) -> started +9t STALE(arrival_bet,age=28) [T 17.88 P 21.58 B 14.78]
t=1543 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 17.66 P 21.23 B 14.68]
t=1558 A1 gather(resource_node=11) -> started +14t STALE(ended,age=23) [T 17.30 P 20.64 B 14.52]
t=1569 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=25) [T 17.04 P 20.20 B 14.40]
t=1586 A1 gather(resource_node=11) -> started +16t STALE(ended,age=27) [T 16.63 P 19.54 B 14.21]
t=1596 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=26) [T 19.39 P 19.14 B 14.10]
t=1606 A1 gather(resource_node=11) -> started +9t STALE(ended,age=19) [T 19.15 P 18.75 B 13.99]
t=1616 A0 process(input_slot=3,station=0) -> started +9t [T 18.91 P 18.35 B 13.88]
t=1626 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 18.67 P 17.96 B 13.77]
t=1638 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 18.38 P 17.49 B 15.64]
t=1649 A0 process(input_slot=1,station=0) -> started +10t [T 18.12 P 17.06 B 15.51]
t=1659 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=32) [T 17.88 P 16.66 B 15.40]
t=1676 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=26) [T 20.47 P 15.99 B 15.22]
t=1700 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=40) [T 19.90 P 17.05 B 14.95]
t=1731 A1 process(input_slot=1,station=0) -> started +30t [T 19.15 P 15.83 B 14.61]
t=1751 A0 move_to(target_zone=1) -> pending +19t [T 18.67 P 15.04 B 14.39]
t=1769 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=37) [T 18.24 P 16.33 B 14.19]
t=1839 A1 process(input_slot=2,station=0) -> started +5t [T 16.56 P 13.58 B 13.42]
t=1847 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=95) [T 16.37 P 13.26 B 13.33]
t=1854 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=14) [T 16.20 P 14.99 B 13.25]
t=1859 A1 process(input_slot=3,station=0) -> started +4t [T 16.08 P 14.79 B 13.20]
t=1867 A0 gather(resource_node=7) -> started +7t STALE(ended,age=19) [T 15.89 P 14.48 B 13.11]
t=1873 A1 deposit(target=0,slot=0) -> success +5t STALE(ended,age=13) [T 15.74 P 16.24 B 13.04]
t=1879 A1 move_to(target_zone=4) -> pending +5t [T 15.60 P 16.00 B 12.97]
t=1886 A0 gather(resource_node=8) -> started +6t STALE(ended,age=18) [T 15.43 P 15.73 B 12.90]
t=1893 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=6) [T 15.26 P 15.45 B 12.82]
t=1905 A1 observe() -> ok +11t [T 15.00 P 15.02 B 12.70]
t=1913 A1 gather(resource_node=11) -> started +8t [T 14.78 P 14.66 B 12.60]
t=1921 A0 process(input_slot=3,station=0) -> started +7t STALE(arrival_bet,age=27) [T 14.59 P 14.35 B 12.51]
t=1928 A1 gather(resource_node=11) -> started +6t STALE(ended,age=14) [T 14.42 P 14.07 B 12.43]
t=1937 A0 deposit(target=0,slot=3) -> success +8t STALE(ended,age=15) [T 14.21 P 13.72 B 14.33]
t=1946 A0 process(input_slot=0,station=0) -> started +8t [T 13.99 P 13.37 B 14.24]
t=1957 A1 gather(resource_node=11) -> started +10t STALE(ended,age=28) [T 13.73 P 12.93 B 14.11]
t=1972 A0 deposit(target=0,slot=3) -> success +14t STALE(ended,age=25) [T 16.37 P 12.34 B 13.95]
t=1982 A1 gather(resource_node=11) -> started +9t STALE(ended,age=24) [T 16.13 P 11.95 B 13.84]
t=1991 A0 process(input_slot=1,station=0) -> started +8t [T 15.91 P 11.59 B 13.74]
t=2000 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=17) [T 15.70 P 11.24 B 13.64]
t=2009 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 18.48 P 10.89 B 13.54]
t=2018 A0 process(input_slot=2,station=0) -> started +8t [T 18.26 P 10.53 B 13.44]
t=2027 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 20.98 P 10.18 B 13.34]
t=2041 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=40) [T 20.64 P 9.63 B 13.19]
t=2050 A0 move_to(target_zone=1) -> pending +8t [T 20.42 P 9.27 B 13.09]
t=2059 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 20.21 P 10.92 B 12.99]
t=2068 A1 process(input_slot=1,station=0) -> started +8t [T 19.99 P 10.56 B 12.89]
t=2076 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=25) [T 19.80 P 10.25 B 12.80]
t=2087 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=18) [T 19.54 P 11.82 B 12.68]
t=2096 A1 process(input_slot=2,station=0) -> started +8t [T 19.32 P 11.46 B 12.58]
t=2105 A0 gather(resource_node=7) -> started +8t STALE(ended,age=28) [T 19.10 P 11.11 B 12.48]
t=2114 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 18.89 P 12.75 B 12.38]
t=2122 A1 process(input_slot=3,station=0) -> started +7t [T 18.70 P 12.44 B 12.29]
t=2132 A0 gather(resource_node=8) -> started +9t STALE(ended,age=26) [T 18.46 P 12.05 B 12.18]
t=2140 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 18.26 P 13.73 B 12.09]
t=2150 A1 move_to(target_zone=4) -> pending +9t [T 18.02 P 13.34 B 11.98]
t=2161 A0 gather(resource_node=7) -> started +10t STALE(ended,age=28) [T 17.76 P 12.90 B 11.86]
t=2171 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 17.52 P 12.51 B 11.75]
t=2179 A1 gather(resource_node=11) -> started +7t STALE(arrival_bet,age=28) [T 17.33 P 12.20 B 11.66]
t=2188 A1 gather(resource_node=11) -> started +8t STALE(ended,age=8) [T 17.11 P 11.84 B 11.56]
t=2197 A0 process(input_slot=2,station=0) -> started +8t STALE(arrival_bet,age=25) [T 16.90 P 11.49 B 11.46]
t=2207 A1 gather(resource_node=11) -> started +9t STALE(ended,age=18) [T 16.66 P 11.09 B 11.35]
t=2218 A0 deposit(target=0,slot=2) -> success +10t STALE(ended,age=20) [T 16.39 P 10.66 B 13.23]
t=2228 A0 process(input_slot=0,station=0) -> started +9t [T 16.15 P 10.27 B 13.12]
t=2237 A1 gather(resource_node=11) -> started +8t STALE(ended,age=29) [T 15.94 P 9.91 B 13.02]
t=2247 A0 deposit(target=0,slot=2) -> success +9t STALE(ended,age=18) [T 18.70 P 9.52 B 12.91]
t=2259 A0 process(input_slot=1,station=0) -> started +11t [T 18.41 P 9.05 B 12.78]
t=2269 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=31) [T 18.17 P 8.65 B 12.67]
t=2277 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 20.98 P 8.34 B 12.58]
t=2288 A0 process(input_slot=3,station=0) -> started +10t [T 20.71 P 7.90 B 12.46]
t=2297 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 20.50 P 7.55 B 12.36]
t=2306 A0 deposit(target=0,slot=0) -> success +8t [T 20.98 P 7.20 B 12.26]
t=2316 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=46) [T 20.74 P 6.80 B 12.15]
t=2325 A0 move_to(target_zone=1) -> pending +8t [T 20.52 P 6.45 B 12.05]
t=2334 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=17) [T 20.30 P 8.09 B 11.95]
t=2354 A1 process(input_slot=1,station=0) -> started +19t [T 19.82 P 7.31 B 11.73]
t=2365 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=39) [T 19.56 P 6.87 B 11.61]
t=2374 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 19.34 P 8.52 B 11.51]
t=2385 A1 process(input_slot=2,station=0) -> started +10t [T 19.08 P 8.09 B 11.39]
t=2399 A0 gather(resource_node=8) -> started +13t STALE(ended,age=33) [T 18.74 P 7.54 B 11.23]
t=2409 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 18.50 P 9.14 B 11.12]
t=2423 A1 process(input_slot=3,station=0) -> started +13t [T 18.17 P 8.59 B 10.97]
t=2434 A0 gather(resource_node=7) -> started +10t STALE(ended,age=34) [T 17.90 P 8.16 B 10.85]
t=2457 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=33) [T 17.35 P 9.25 B 10.59]
t=2470 A0 gather(resource_node=8) -> started +12t STALE(ended,age=35) [T 17.04 P 8.74 B 10.45]
t=2480 A1 move_to(target_zone=4) -> pending +9t [T 16.80 P 8.35 B 10.34]
t=2489 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 16.58 P 7.99 B 10.24]
t=2501 A1 observe() -> ok +11t [T 16.32 P 7.56 B 10.12]
t=2513 A1 gather(resource_node=11) -> started +12t [T 16.01 P 7.05 B 9.98]
t=2526 A0 process(input_slot=1,station=0) -> started +12t STALE(arrival_bet,age=36) [T 15.70 P 6.54 B 9.83]
t=2536 A1 gather(resource_node=11) -> started +9t STALE(ended,age=22) [T 15.46 P 6.14 B 9.72]
t=2546 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=19) [T 15.22 P 5.75 B 11.61]
t=2557 A1 gather(resource_node=11) -> started +10t STALE(ended,age=20) [T 14.95 P 5.32 B 11.49]
t=2569 A0 process(input_slot=0,station=0) -> started +11t [T 14.66 P 4.84 B 11.36]
t=2579 A1 gather(resource_node=11) -> started +9t STALE(ended,age=21) [T 14.42 P 4.45 B 11.25]
t=2592 A0 deposit(target=0,slot=1) -> success +12t STALE(ended,age=22) [T 17.11 P 3.94 B 11.10]
t=2602 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 16.87 P 3.55 B 10.99]
t=2613 A0 process(input_slot=3,station=0) -> started +10t [T 16.61 P 3.11 B 10.87]
t=2627 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 16.27 P 2.56 B 12.72]
t=2638 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 16.01 P 2.13 B 12.60]
t=2688 A1 observe() -> ok +7t [T 14.83 P 0.20 B 12.05]
t=2694 A1 deposit(target=0,slot=0) -> success +6t [T 14.66 P 1.96 B 11.98]
t=2704 A1 process(input_slot=1,station=0) -> started +9t [T 14.42 P 1.57 B 11.87]
t=2714 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 14.18 P 1.17 B 11.76]
t=2721 A1 deposit(target=0,slot=0) -> success +6t [T 14.02 P 2.90 B 11.68]
t=2729 A0 move_to(target_zone=1) -> pending +7t [T 13.82 P 2.58 B 11.59]
t=2738 A1 process(input_slot=2,station=0) -> started +8t [T 13.61 P 2.23 B 11.49]
t=2745 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=6) [T 13.44 P 3.95 B 11.41]
t=2756 A0 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=26) [T 13.18 P 3.52 B 11.29]
t=2764 A1 process(input_slot=3,station=0) -> started +7t [T 12.98 P 3.21 B 11.20]
t=2770 A0 gather(resource_node=8) -> started +5t STALE(ended,age=13) [T 12.84 P 2.97 B 11.14]
t=2777 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=12) [T 12.67 P 4.69 B 11.06]
t=2785 A1 move_to(target_zone=4) -> pending +7t [T 12.48 P 4.38 B 10.97]
t=2792 A0 gather(resource_node=7) -> started +6t STALE(ended,age=21) [T 12.31 P 4.10 B 10.90]
t=2803 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 12.05 P 3.67 B 10.77]
t=2818 A1 observe() -> ok +14t [T 11.71 P 3.12 B 10.62]
t=2832 A1 gather(resource_node=11) -> started +14t [T 11.35 P 2.53 B 10.45]
t=2845 A1 gather(resource_node=11) -> started +12t STALE(ended,age=12) [T 11.04 P 2.02 B 10.31]
t=2857 A1 gather(resource_node=11) -> started +11t STALE(ended,age=11) [T 10.75 P 1.54 B 10.18]
t=2868 A1 gather(resource_node=11) -> started +10t STALE(ended,age=10) [T 10.49 P 1.11 B 10.06]
t=2877 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 10.27 P 0.76 B 9.96]
t=2900 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=96) [T 9.72 P 0.00 B 9.70]
t=2908 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=30) [T 9.53 P 0.00 B 9.62]
t=2924 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 9.14 P 0.00 B 9.44]
t=2945 A1 process(input_slot=0,station=0) -> started +20t [T 8.64 P 0.00 B 9.21]
t=2956 A1 observe() -> ok +10t [T 8.40 P 0.00 B 9.10]
t=2969 A1 observe() -> ok +13t [T 8.09 P 0.00 B 8.95]
t=2979 A1 deposit(target=0,slot=0) -> success +10t [T 7.82 P 1.96 B 8.83]
t=2988 A1 process(input_slot=1,station=0) -> started +8t [T 7.61 P 1.61 B 8.73]
t=2997 A1 observe() -> ok +8t [T 7.42 P 1.29 B 8.64]
t=3004 A1 deposit(target=0,slot=0) -> success +7t [T 7.22 P 2.98 B 8.56]
t=3016 A1 process(input_slot=2,station=0) -> started +11t [T 6.94 P 2.50 B 8.42]
t=3025 A1 observe() -> ok +8t [T 6.74 P 2.19 B 8.33]
t=3032 A1 deposit(target=0,slot=0) -> success +7t [T 6.55 P 3.87 B 8.25]
t=3040 A1 process(input_slot=3,station=0) -> started +7t [T 6.36 P 3.56 B 8.16]
t=3048 A0 observe() -> ok +7t [T 6.19 P 3.28 B 8.08]
t=3056 A0 deposit(target=0,slot=0) -> success +8t [T 5.98 P 2.93 B 9.98]
t=3066 A0 process(input_slot=2,station=0) -> started +9t [T 5.74 P 2.54 B 9.87]
t=3075 A1 observe() -> ok +8t [T 5.54 P 2.22 B 9.78]
t=3087 A1 deposit(target=0,slot=0) -> success +12t [T 5.23 P 3.71 B 9.64]
t=3100 A1 move_to(target_zone=3) -> pending +12t [T 4.92 P 3.20 B 9.50]
t=3109 A0 observe() -> ok +8t [T 4.73 P 2.88 B 9.41]
t=3119 A0 deposit(target=0,slot=0) -> success +10t [T 7.46 P 2.45 B 9.29]
t=3134 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=33) [T 7.10 P 1.86 B 9.12]
t=3145 A0 process(input_slot=3,station=0) -> started +10t [T 6.84 P 1.43 B 9.00]
t=3159 A1 gather(resource_node=10) -> started +13t STALE(ended,age=24) [T 6.50 P 0.88 B 8.84]
t=3178 A1 observe() -> ok +18t [T 6.07 P 0.17 B 8.65]
t=3187 A1 move_to(target_zone=0) -> pending +9t [T 5.83 P 0.00 B 8.53]
t=3201 A0 observe() -> ok +13t [T 5.52 P 0.00 B 8.39]
t=3216 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=28) [T 5.14 P 0.00 B 8.21]
t=3226 A1 observe() -> ok +9t [T 4.92 P 0.00 B 8.12]
t=3234 A1 observe() -> ok +8t [T 4.73 P 0.00 B 8.03]
t=3242 A1 observe() -> ok +8t [T 4.54 P 0.00 B 7.94]
t=3251 A1 deposit(target=0,slot=2) -> success +9t [T 4.30 P 2.96 B 7.83]
t=3261 A1 process(input_slot=1,station=0) -> started +9t [T 4.06 P 2.57 B 7.72]
t=3276 A1 observe() -> ok +14t [T 3.72 P 2.02 B 7.56]
t=3284 A1 deposit(target=0,slot=0) -> success +8t [T 3.50 P 4.66 B 7.46]
t=3298 A0 move_to(target_zone=1) -> pending +13t [T 3.17 P 4.11 B 7.31]
t=3314 A1 move_to(target_zone=3) -> pending +15t [T 2.78 P 3.48 B 7.13]
t=3332 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=33) [T 2.35 P 2.77 B 6.93]
t=3343 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=28) [T 2.09 P 2.34 B 6.81]
t=3355 A0 gather(resource_node=7) -> started +11t STALE(ended,age=22) [T 1.80 P 1.87 B 6.68]
t=3367 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 1.51 P 1.39 B 6.55]
t=3380 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 1.20 P 0.88 B 6.40]
t=3393 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 0.89 P 0.37 B 6.26]
t=3406 A0 observe() -> ok +12t [T 0.60 P 0.00 B 6.13]
t=3418 A0 deposit(target=0,slot=0) -> success +12t [T 3.29 P 0.00 B 5.98]
t=3429 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 3.02 P 0.00 B 5.86]
t=3440 A0 process(input_slot=2,station=0) -> started +10t [T 2.76 P 0.00 B 5.74]
t=3450 A1 observe() -> ok +9t [T 2.54 P 0.00 B 5.64]
t=3459 A1 deposit(target=0,slot=2) -> success +9t [T 2.30 P 2.96 B 5.53]
t=3468 A1 process(input_slot=1,station=0) -> started +8t [T 2.09 P 2.61 B 5.43]
t=3478 A0 observe() -> ok +9t [T 1.87 P 2.25 B 5.33]
t=3486 A0 deposit(target=0,slot=0) -> success +8t [T 4.66 P 1.90 B 5.23]
t=3496 A1 observe() -> ok +9t [T 4.44 P 1.54 B 5.13]
