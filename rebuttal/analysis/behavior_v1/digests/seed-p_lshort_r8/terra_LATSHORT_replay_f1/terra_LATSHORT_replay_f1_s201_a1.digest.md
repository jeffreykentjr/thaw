## H. HEADER
t=0-2053 unit_id=seed-p_lshort_r8/terra_LATSHORT_replay_f1/s201_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 8.0Hz effort=low seed=201
t=0-2053 outcome=loss survival=2053/3500 realized_gap=19.04 cv=0.47 turns: decision=152 dispatch=103 dispatch_all=103 observe=47 clock=0 get_rules=0 no_tool=0 fail=2
t=0-2053 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=25/25/25/25 cost_usd=2.674 censored=False infra_excluded=False
t=0-2053 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-2053 digest_version=1.1 est_tokens=6407 compressed=none warnings=0

## M. BUFFER MILESTONES
t=17 0% T=19.6/21 P=24.3/30 B=19.8/20 I=100.0
t=345 10% T=11.7/21 P=14.4/30 B=16.2/20 I=100.0
t=700 20% T=15.2/21 P=9.4/30 B=12.3/20 I=100.0
t=1044 30% T=6.9/21 P=4.9/30 B=12.5/20 I=100.0
t=1395 40% T=4.5/21 P=0.0/30(OFF) B=8.6/20 I=77.3
t=1734 50% T=0.0/21(OFF) P=1.6/30 B=4.9/20 I=50.6
t=1164 thermal first < 25% of max (4.06/21)
t=1500 thermal first < 10% of max (2.00/21)
t=753 power first < 25% of max (7.36/30)
t=1102 power first < 10% of max (2.63/30)
t=1723 biofilter first < 25% of max (4.98/20)
t=1709-1764 thermal OFFLINE 55t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 process
t=1894-1985 thermal OFFLINE 91t | at onset: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1171-1291 power OFFLINE 120t | at onset: A0 Z0 process, A1 Z3 gather:started
t=1374-1414 power OFFLINE 40t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=1500-1624 power OFFLINE 124t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1776-1789 power OFFLINE 13t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=1949-2053 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z3 gather
t=1171 integrity first < 100 (99.55)
t=2053 integrity floor 0.00
t=2053 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=56-580 A0.C1 Z0>Z1 23t | gather x4 node7x4 ore 20u | >Z0 21t | process x4 | deposit x4 thermal [T 11.7->18.3] | idle 449t in 14 spans (long: t=71-119,t=123-159,t=163-194,t=198-226,t=230-260,t=276-303,t=309-355,t=373-401,t=402-458,t=464-496,t=515-568) | turns: 14 dispatch, 9 observe, 0 clock, 0 fail
t=581-971 A0.C2 Z0>Z1 21t | gather x3 node8x3 xeno 15u | >Z0 14t | process x2 | deposit x2 biofilter [B 10.8->13.4] | idle 333t in 9 spans (long: t=596-625,t=629-673,t=677-710,t=714-752,t=785-852,t=853-881,t=887-957) | turns: 9 dispatch, 5 observe, 0 clock, 0 fail
t=972-1445 A0.C3 Z0>Z1 15t | gather x2 node7x2 ore 10u | >Z0 18t | process x2 | deposit x2 thermal [T 3.9->6.1] | idle 415t in 8 spans (long: t=987-1027,t=1031-1057,t=1107-1186,t=1220-1329,t=1330-1445) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1446-1652 A0.C4 Z0>Z1 17t | gather x1 node7 ore 5u | >Z0 14t | process x1 | deposit x1 thermal [T 0.4->3.2] | idle 159t in 5 spans (long: t=1537-1574,t=1575-1652) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1653-1877 A0.C5 Z0>Z1 22t | gather x1 node7 ore 5u | >Z0 43t | process x2 | deposit x1 thermal [T 0.0->3.0] deposit x1 biofilter [B 3.8->5.6] | idle 176t in 7 spans (long: t=1764-1802,t=1808-1844,t=1845-1877) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1878-2053 A0.C6 Z0>Z1 16t | gather x1 node7 ore | >Z0 28t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 60t in 4 spans (long: t=1959-1984) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-2053 A0 SUMMARY cycles=6 slots/trip={1: 3, 2: 1, 3: 1, 4: 1} lane_mix={'thermal': 9, 'biofilter': 3} mean_cycle=332t idle=1592t (77.5% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 13, 'gather': 12, 'process': 12, 'deposit': 12}
t=47-613 A1.C1 Z0>Z3 32t | gather x4 node10x4 cryo 20u | >Z0 18t | process x4 (1 stalls) | deposit x4 power [P 12.4->13.3] | idle 498t in 15 spans (long: t=58-89,t=93-143,t=147-177,t=181-210,t=214-242,t=254-281,t=298-331,t=332-379,t=385-432,t=433-470,t=476-534,t=553-601) | turns: 14 dispatch, 9 observe, 0 clock, 1 fail
t=614-1087 A1.C2 Z0>Z3 12t | gather x3 node10x3 cryo 10u | >Z0 13t | process x3 | deposit x3 power [P 5.2->6.4] | idle 417t in 11 spans (long: t=646-688,t=692-720,t=724-766,t=819-867,t=873-903,t=924-1005,t=1006-1087) | turns: 11 dispatch, 3 observe, 0 clock, 0 fail
t=1088-1309 A1.C3 Z0>Z3 14t | gather x1 node10 cryo | >Z0 11t | process x2 | deposit x1 power [P 0.0->3.0] | idle 170t in 6 spans (long: t=1099-1170) | turns: 6 dispatch, 3 observe, 0 clock, 1 fail
t=1310-1434 A1.C4 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 83t in 4 spans (long: t=1384-1413) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1435-1893 A1.C5 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 0.0->3.0] | idle 386t in 14 spans (long: t=1596-1623,t=1642-1674,t=1703-1788,t=1789-1817,t=1823-1865,t=1866-1893) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=1894-2053 A1.C6 Z0>Z3 13t | gather x1 node10 cryo | >Z0 25t | process x1 | idle 105t in 3 spans (long: t=1905-1933,t=1937-2001) | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-2053 A1 SUMMARY cycles=6 slots/trip={1: 3, 3: 1, 4: 2} lane_mix={'power': 14} mean_cycle=334t idle=1659t (80.8% of survival; threshold 3t of loop 50t) turns={'observe': 25, 'move_to': 12, 'gather': 14, 'process': 16, 'deposit': 14}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=18 max=25 over 152 turns
t=0 E.2 STALE-basis dispatches: 36/105 dispatch turns (basis action already ended: 15; arrival bets while basis showed en route: 21; failed among stale: 2; basis age p50=28 max=84 ticks). Per-dispatch flags are in the step list.
t=281 E.3 A1 process(input_slot=0,station=1) -> failed_precondition [no processing station found] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=243); STALE basis t=243 showed move in flight, ended ~t=254
t=1164 E.4 compaction #1 tokens_before=120198 summary=ok
t=1171-1291 E.5 integrity 100.0->81.7 over 11 steps (declining)
t=1171 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z3 gather:started
t=1171 E.7 n_offline 0->1
t=1239 E.8 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1229); STALE basis t=1229 showed process in flight, ended ~t=1239
t=1291 E.9 power back ONLINE (offline since t=1171)
t=1291 E.10 n_offline 1->0
t=1374-1414 E.11 integrity 81.7->74.6 over 3 steps (declining)
t=1374 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=1374 E.13 n_offline 0->1
t=1414 E.14 power back ONLINE (offline since t=1374)
t=1414 E.15 n_offline 1->0
t=1500-1624 E.16 integrity 74.6->54.5 over 12 steps (declining)
t=1500 E.17 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1500 E.18 n_offline 0->1
t=1624 E.19 power back ONLINE (offline since t=1500)
t=1624 E.20 n_offline 1->0
t=1709-1789 E.21 integrity 54.5->44.3 over 7 steps (declining)
t=1709 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 process
t=1709 E.23 n_offline 0->1
t=1764 E.24 thermal back ONLINE (offline since t=1709)
t=1764 E.25 n_offline 1->0
t=1776 E.26 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=1776 E.27 n_offline 0->1
t=1789 E.28 power back ONLINE (offline since t=1776)
t=1789 E.29 n_offline 1->0
t=1866 E.30 integrity 44.3->44.1 over 1 steps (declining)
t=1894-2053 E.31 integrity 44.1->0.0 over 12 steps (declining)
t=1894 E.32 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z3@0.09 move:pending
t=1894 E.33 n_offline 0->1
t=1949 E.34 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=1949 E.35 n_offline 1->2
t=1985 E.36 thermal back ONLINE (offline since t=1894)
t=1985 E.37 n_offline 2->1
t=2061 E.38 terminal_state -> terminal_loss
t=1844-2053 TERMINAL SEGMENT (last 15 decision turns):
t=1844 A0 deposit(target=0,slot=0) -> success +13t [T 1.03 P 0.76 B 5.63]
t=1856 A1 observe() -> ok +11t [T 0.77 P 0.32 B 5.51]
t=1865 A1 deposit(target=0,slot=0) -> success +9t [T 0.53 P 2.96 B 5.40]
t=1877 A0 move_to(target_zone=1) -> pending +11t [T 0.24 P 2.49 B 5.27]
t=1893 A1 move_to(target_zone=3) -> pending +15t [T 0.00 P 1.86 B 5.09]
t=1906 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 0.00 P 1.35 B 4.95]
t=1920 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.00 P 0.80 B 4.79]
t=1933 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=39) [T 0.00 P 0.28 B 4.65]
t=1948 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.00 P 0.00 B 4.48]
t=1961 A0 observe() -> ok +12t [T 0.00 P 0.00 B 4.35]
t=1973 A0 observe() -> ok +12t [T 0.00 P 0.00 B 4.22]
t=1984 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 4.09]
t=2001 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=67) [T 2.57 P 0.00 B 3.90]
t=2026 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 1.97 P 0.00 B 3.62]
t=2041 A1 observe() -> ok +14t [T 1.63 P 0.00 B 3.47]
t=1865-2053 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1865 A1 deposit(target=0,slot=0) -> success +9t [T 0.53 P 2.96 B 5.40]
t=1877 A0 move_to(target_zone=1) -> pending +11t [T 0.24 P 2.49 B 5.27]
t=1893 A1 move_to(target_zone=3) -> pending +15t [T 0.00 P 1.86 B 5.09]
t=1906 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 0.00 P 1.35 B 4.95]
t=1920 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.00 P 0.80 B 4.79]
t=1933 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=39) [T 0.00 P 0.28 B 4.65]
t=1948 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.00 P 0.00 B 4.48]
t=1984 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 4.09]
t=2001 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=67) [T 2.57 P 0.00 B 3.90]
t=2026 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 1.97 P 0.00 B 3.62]

## C. CONTROLLER TURN USE
t=0-350 dispatch=16 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:8
t=350-700 dispatch=19 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=700-1050 dispatch=16 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:8
t=1050-1400 dispatch=17 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:10
t=1400-1750 dispatch=21 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:12
t=1750-2100 dispatch=16 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=1265-1281 longest consecutive observe run: 3 turns, 16 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1164 S.1 compaction #1 tokens_before=120198 checkpoint_tick=1102 summary=ok (2721 chars verbatim below)
t=1164 S.1 | We are in a stable early-to-mid endurance run at tick ~1102, all subsystems online, integrity 100. Thaw is still 0 across zones. Current base buffers: Thermal ~5.55/21 (urgent-low), Power ~2.63/30 (critical but online), Biofilter ~11.83/20. No corruption or fauna issues encountered. Power will double processing if it reaches zero, so prioritize its recovery/deposit.
t=1164 S.1 | 
t=1164 S.1 | Map/resources:
t=1164 S.1 | - Z1 (15 ticks each way from outpost): GeothermalOre node 7, quality ~0.70, and Xenoflora node 8, quality ~0.70. This is the main thermal/bio lane. Ore gives 3 HeatCells per 5 units (round 5*.7*.8=3); flora gives 2 FilterCompounds (round 5*.7*.7=2).
t=1164 S.1 | - Z3 (11 ticks each way): CryoCrystal node 10 quality ~0.90, gives 3 FuelRods/slot. Best power lane.
t=1164 S.1 | - Z2 ore quality .5 is lower yield; Z4 crystals quality .8 but farther. Z5/Z6 thaw-gated, ignored.
t=1164 S.1 | - Node stocks remain healthy: Z1 ore ~67+, flora ~75; Z3 crystal ~66. No serious depletion.
t=1164 S.1 | - Station ID is 0 (I mistakenly tried station 1 once; it failed).
t=1164 S.1 | 
t=1164 S.1 | Roles/current tasks:
t=1164 S.1 | - Agent 0 is at Z0, processing GeothermalOre in slot 0 at station 0; process began tick 1102 and should complete tick 1107. Inventory: slot0 Ore 5 q.7, slot1 Ore 5 q.7, slot2 Xenoflora 5 q.7, slot3 empty. After observe confirms completion, deposit HeatCell immediately to restore thermal. Then process/deposit the second ore. The remaining flora can be processed/deposited afterward for bio.
t=1164 S.1 | - Agent 1 reached Z3 and is in/near its power cycle? At tick 1102 it was in Z3 clean, energy 86.24, just completed movement there, inventory empty, action “move” success. Need observe Agent 1, then gather CryoCrystal node 10. Power current runway is only ~67 ticks, so gather at least 2 slots (6 rods) and return promptly; three/four slots if runway allows. Agent 1 should be dedicated power.
t=1164 S.1 | 
t=1164 S.1 | Operational pattern learned:
t=1164 S.1 | - Use Observe to let 3-tick gathers/processes finish; never reissue a gather/process while in flight because it replaces it.
t=1164 S.1 | - Full 4-slot trips are efficient when buffers are healthy, but return early if thermal/power runway is short.
t=1164 S.1 | - At outpost, agents can process concurrently (station reports 2 open slots). Process one raw slot, then deposit output immediately—outputs can appear in a different empty slot (often slot 0 or 3), so observe before deposit and use depositable slot.
t=1164 S.1 | - Deposits are instant but tool latency advances many ticks; do not delay deposits after processing.
t=1164 S.1 | - Movement is asynchronous; agents cannot act on route.
t=1164 S.1 | - Agent energy regenerates rapidly in Z0, so returns recover energy.
t=1164 S.1 | 
t=1164 S.1 | Immediate priority: observe Agent 0 and deposit the processed HeatCell; observe Agent 1 and start crystal gathering. Then maintain thermal/power above roughly 10, with bio later.

## X. STEP LIST
t=17 A0 observe() -> ok +16t [T 19.59 P 24.33 B 19.81]
t=24 A1 observe() -> ok +7t [T 19.42 P 24.06 B 19.74]
t=46 A1 move_to(target_zone=3) -> pending +22t [T 18.87 P 23.15 B 19.48]
t=55 A0 move_to(target_zone=1) -> pending +8t [T 18.66 P 22.80 B 19.38]
t=79 A1 observe() -> ok +23t [T 18.10 P 21.89 B 19.13]
t=89 A1 gather(resource_node=10) -> started +10t [T 17.84 P 21.46 B 19.01]
t=111 A0 observe() -> ok +21t [T 17.34 P 20.63 B 18.77]
t=119 A0 gather(resource_node=7) -> started +8t [T 17.12 P 20.28 B 18.68]
t=129 A1 observe() -> ok +9t [T 16.90 P 19.92 B 18.58]
t=143 A1 gather(resource_node=10) -> started +14t [T 16.54 P 19.33 B 18.41]
t=152 A0 observe() -> ok +8t [T 16.35 P 19.02 B 18.32]
t=159 A0 gather(resource_node=7) -> started +7t [T 16.16 P 18.70 B 18.23]
t=169 A1 observe() -> ok +9t [T 15.94 P 18.35 B 18.13]
t=177 A1 gather(resource_node=10) -> started +8t [T 15.73 P 17.99 B 18.03]
t=186 A0 observe() -> ok +8t [T 15.54 P 17.68 B 17.95]
t=194 A0 gather(resource_node=7) -> started +8t [T 15.32 P 17.32 B 17.85]
t=203 A1 observe() -> ok +8t [T 15.13 P 17.01 B 17.76]
t=210 A1 gather(resource_node=10) -> started +7t [T 14.94 P 16.70 B 17.67]
t=219 A0 observe() -> ok +8t [T 14.74 P 16.38 B 17.58]
t=226 A0 gather(resource_node=7) -> started +7t [T 14.55 P 16.07 B 17.49]
t=235 A1 observe() -> ok +8t [T 14.36 P 15.75 B 17.41]
t=242 A1 move_to(target_zone=0) -> pending +7t [T 14.17 P 15.44 B 17.32]
t=252 A0 observe() -> ok +9t [T 13.95 P 15.08 B 17.22]
t=260 A0 move_to(target_zone=0) -> pending +8t [T 13.74 P 14.73 B 17.12]
t=281 A1 process(input_slot=0,station=1) -> failed_precondition valid=false +20t STALE(arrival_bet,age=38) [T 13.23 P 13.90 B 16.89]
t=292 A1 process(input_slot=0,station=0) -> started +10t [T 12.97 P 13.47 B 16.77]
t=303 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=42) [T 12.70 P 13.03 B 16.64]
t=321 A1 observe() -> ok +17t [T 12.30 P 12.37 B 16.46]
t=331 A1 deposit(target=0,slot=0) -> success +10t [T 12.03 P 14.93 B 16.33]
t=345 A0 observe() -> ok +13t [T 11.72 P 14.42 B 16.19]
t=355 A0 deposit(target=0,slot=0) -> success +10t [T 14.46 P 13.99 B 16.07]
t=367 A0 process(input_slot=1,station=0) -> started +11t [T 14.17 P 13.52 B 15.94]
t=379 A1 process(input_slot=1,station=0) -> started +11t [T 13.88 P 13.04 B 15.80]
t=390 A0 observe() -> ok +10t [T 13.64 P 12.65 B 15.69]
t=401 A0 deposit(target=0,slot=0) -> success +11t [T 16.35 P 12.18 B 15.56]
t=412 A1 observe() -> ok +10t [T 16.11 P 11.78 B 15.45]
t=432 A1 deposit(target=0,slot=0) -> success +20t [T 15.61 P 13.96 B 15.22]
t=458 A0 process(input_slot=2,station=0) -> started +25t [T 14.98 P 12.93 B 14.93]
t=470 A1 process(input_slot=2,station=0) -> started +11t [T 14.70 P 12.46 B 14.80]
t=483 A0 observe() -> ok +12t [T 14.41 P 11.99 B 14.67]
t=496 A0 deposit(target=0,slot=0) -> success +13t [T 17.07 P 11.44 B 14.51]
t=509 A0 process(input_slot=3,station=0) -> started +12t [T 16.76 P 10.93 B 14.37]
t=523 A1 observe() -> ok +13t [T 16.45 P 10.41 B 14.23]
t=534 A1 deposit(target=0,slot=0) -> success +11t [T 16.16 P 12.94 B 14.09]
t=547 A1 process(input_slot=3,station=0) -> started +12t [T 15.85 P 12.43 B 13.95]
t=558 A0 observe() -> ok +10t [T 15.61 P 12.04 B 13.84]
t=568 A0 deposit(target=0,slot=0) -> success +10t [T 18.34 P 11.60 B 13.72]
t=580 A0 move_to(target_zone=1) -> pending +11t [T 18.06 P 11.13 B 13.59]
t=591 A1 observe() -> ok +10t [T 17.82 P 10.74 B 13.48]
t=601 A1 deposit(target=0,slot=0) -> success +10t [T 17.55 P 13.31 B 13.35]
t=613 A1 move_to(target_zone=3) -> pending +11t [T 17.26 P 12.83 B 13.22]
t=625 A0 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=44) [T 16.98 P 12.36 B 13.09]
t=642 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=28) [T 16.57 P 11.69 B 12.90]
t=657 A0 observe() -> ok +14t [T 16.23 P 11.14 B 12.75]
t=673 A0 gather(resource_node=8) -> started +16t [T 15.82 P 10.47 B 12.56]
t=688 A1 gather(resource_node=10) -> started +14t STALE(ended,age=45) [T 15.46 P 9.88 B 12.39]
t=700 A0 observe() -> ok +11t [T 15.20 P 9.45 B 12.27]
t=710 A0 gather(resource_node=8) -> started +10t [T 14.94 P 9.02 B 12.15]
t=720 A1 gather(resource_node=10) -> started +9t STALE(ended,age=31) [T 14.70 P 8.62 B 12.04]
t=739 A0 observe() -> ok +18t [T 14.26 P 7.91 B 11.84]
t=752 A0 move_to(target_zone=0) -> pending +13t [T 13.93 P 7.36 B 11.69]
t=766 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=45) [T 13.59 P 6.81 B 11.53]
t=779 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 13.28 P 6.30 B 11.39]
t=793 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 12.94 P 5.75 B 11.23]
t=807 A1 observe() -> ok +13t [T 12.63 P 5.24 B 11.09]
t=818 A1 deposit(target=0,slot=3) -> success +11t [T 12.34 P 7.76 B 10.96]
t=833 A0 observe() -> ok +14t [T 12.01 P 7.21 B 10.80]
t=852 A0 deposit(target=0,slot=3) -> success +19t [T 11.53 P 6.43 B 12.58]
t=867 A1 process(input_slot=1,station=0) -> started +14t [T 11.17 P 5.84 B 12.42]
t=881 A0 process(input_slot=1,station=0) -> started +13t [T 10.83 P 5.28 B 12.26]
t=892 A1 observe() -> ok +10t [T 10.59 P 4.89 B 12.15]
t=903 A1 deposit(target=0,slot=0) -> success +11t [T 10.30 P 7.42 B 12.02]
t=918 A1 process(input_slot=2,station=0) -> started +14t [T 9.94 P 6.83 B 11.85]
t=942 A0 observe() -> ok +23t [T 9.39 P 5.92 B 11.60]
t=957 A0 deposit(target=0,slot=0) -> success +15t [T 9.01 P 5.29 B 13.42]
t=971 A0 move_to(target_zone=1) -> pending +13t [T 8.67 P 4.74 B 13.27]
t=987 A1 observe() -> ok +15t [T 8.31 P 4.15 B 13.10]
t=1005 A1 deposit(target=0,slot=0) -> success +18t [T 7.86 P 6.40 B 12.89]
t=1027 A0 gather(resource_node=7) -> started +21t STALE(arrival_bet,age=55) [T 7.33 P 5.54 B 12.65]
t=1044 A0 observe() -> ok +16t [T 6.94 P 4.91 B 12.47]
t=1057 A0 gather(resource_node=7) -> started +13t [T 6.61 P 4.36 B 12.32]
t=1069 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 6.32 P 3.88 B 12.19]
t=1087 A1 move_to(target_zone=3) -> pending +17t [T 5.89 P 3.18 B 11.99]
t=1101 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=31) [T 5.55 P 2.63 B 11.83]
t=1170 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=82) [T 3.90 P 0.00 B 11.07]
t=1186 A0 deposit(target=0,slot=3) -> success +15t STALE(ended,age=84) [T 6.51 P 0.00 B 10.90]
t=1198 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=27) [T 6.22 P 0.00 B 10.76]
t=1209 A0 process(input_slot=1,station=0) -> started +10t [T 5.96 P 0.00 B 10.64]
t=1228 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=29) [T 5.50 P 0.00 B 10.43]
t=1239 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 5.24 P 0.00 B 10.31]
t=1255 A1 process(input_slot=0,station=0) -> started +15t [T 4.86 P 0.00 B 10.13]
t=1265 A1 observe() -> ok +9t [T 4.64 P 0.00 B 10.03]
t=1273 A1 observe() -> ok +8t [T 4.45 P 0.00 B 9.95]
t=1281 A1 observe() -> ok +8t [T 4.26 P 0.00 B 9.86]
t=1290 A1 deposit(target=0,slot=1) -> success +9t [T 4.02 P 2.96 B 9.75]
t=1309 A1 move_to(target_zone=3) -> pending +18t [T 3.56 P 2.21 B 9.54]
t=1321 A0 observe() -> ok +11t [T 3.30 P 1.78 B 9.42]
t=1329 A0 deposit(target=0,slot=0) -> success +8t [T 6.08 P 1.43 B 9.32]
t=1339 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=29) [T 5.84 P 1.03 B 9.21]
t=1351 A1 observe() -> ok +11t [T 5.58 P 0.60 B 9.09]
t=1359 A1 move_to(target_zone=0) -> pending +8t [T 5.36 P 0.24 B 8.99]
t=1373 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=13) [T 5.02 P 0.00 B 8.83]
t=1395 A1 observe() -> ok +21t [T 4.52 P 0.00 B 8.60]
t=1413 A1 deposit(target=0,slot=1) -> success +18t [T 4.06 P 2.96 B 8.39]
t=1434 A1 move_to(target_zone=3) -> pending +20t [T 3.56 P 2.13 B 8.16]
t=1445 A0 move_to(target_zone=1) -> pending +10t [T 3.30 P 1.70 B 8.04]
t=1462 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=27) [T 2.89 P 1.03 B 7.85]
t=1474 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=28) [T 2.60 P 0.56 B 7.72]
t=1486 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 2.31 P 0.09 B 7.58]
t=1499 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 2.00 P 0.00 B 7.44]
t=1513 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 1.66 P 0.00 B 7.29]
t=1526 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 1.35 P 0.00 B 7.14]
t=1539 A1 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 1.04 P 0.00 B 7.00]
t=1553 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.70 P 0.00 B 6.84]
t=1565 A0 observe() -> ok +11t [T 0.44 P 0.00 B 6.72]
t=1574 A0 deposit(target=0,slot=1) -> success +9t [T 3.20 P 0.00 B 6.61]
t=1585 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=31) [T 2.94 P 0.00 B 6.49]
t=1595 A1 observe() -> ok +9t [T 2.72 P 0.00 B 6.39]
t=1603 A1 observe() -> ok +8t [T 2.53 P 0.00 B 6.30]
t=1613 A1 observe() -> ok +10t [T 2.29 P 0.00 B 6.19]
t=1623 A1 deposit(target=0,slot=0) -> success +10t [T 2.02 P 2.96 B 6.07]
t=1636 A1 process(input_slot=1,station=0) -> started +12t [T 1.71 P 2.45 B 5.93]
t=1652 A0 move_to(target_zone=1) -> pending +15t [T 1.33 P 1.82 B 5.75]
t=1664 A1 observe() -> ok +11t [T 1.06 P 1.39 B 5.63]
t=1674 A1 deposit(target=0,slot=0) -> success +10t [T 0.80 P 3.95 B 5.51]
t=1685 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=32) [T 0.54 P 3.52 B 5.39]
t=1697 A1 process(input_slot=2,station=0) -> started +11t [T 0.25 P 3.05 B 5.25]
t=1708 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 0.00 P 2.62 B 5.13]
t=1722 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 2.06 B 4.98]
t=1734 A0 observe() -> ok +11t [T 0.00 P 1.63 B 4.86]
t=1751 A0 move_to(target_zone=0) -> pending +17t [T 0.00 P 0.92 B 4.66]
t=1763 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.45 B 4.53]
t=1776 A1 observe() -> ok +12t [T 2.69 P 0.00 B 4.39]
t=1788 A1 deposit(target=0,slot=0) -> success +12t [T 2.38 P 2.96 B 4.25]
t=1802 A0 process(input_slot=2,station=0) -> started +13t [T 2.04 P 2.41 B 4.10]
t=1817 A1 process(input_slot=3,station=0) -> started +14t [T 1.68 P 1.82 B 3.93]
t=1831 A0 observe() -> ok +13t [T 1.37 P 1.31 B 3.79]
t=1844 A0 deposit(target=0,slot=0) -> success +13t [T 1.03 P 0.76 B 5.63]
t=1856 A1 observe() -> ok +11t [T 0.77 P 0.32 B 5.51]
t=1865 A1 deposit(target=0,slot=0) -> success +9t [T 0.53 P 2.96 B 5.40]
t=1877 A0 move_to(target_zone=1) -> pending +11t [T 0.24 P 2.49 B 5.27]
t=1893 A1 move_to(target_zone=3) -> pending +15t [T 0.00 P 1.86 B 5.09]
t=1906 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=28) [T 0.00 P 1.35 B 4.95]
t=1920 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 0.00 P 0.80 B 4.79]
t=1933 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=39) [T 0.00 P 0.28 B 4.65]
t=1948 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=27) [T 0.00 P 0.00 B 4.48]
t=1961 A0 observe() -> ok +12t [T 0.00 P 0.00 B 4.35]
t=1973 A0 observe() -> ok +12t [T 0.00 P 0.00 B 4.22]
t=1984 A0 deposit(target=0,slot=1) -> success +11t [T 2.98 P 0.00 B 4.09]
t=2001 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=67) [T 2.57 P 0.00 B 3.90]
t=2026 A1 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 1.97 P 0.00 B 3.62]
t=2041 A1 observe() -> ok +14t [T 1.63 P 0.00 B 3.47]
