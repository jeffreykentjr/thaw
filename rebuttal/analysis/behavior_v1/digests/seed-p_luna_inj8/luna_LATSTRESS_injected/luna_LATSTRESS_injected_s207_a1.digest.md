## H. HEADER
t=0-1921 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s207_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=207
t=0-1921 outcome=loss survival=1921/3500 realized_gap=15.62 cv=0.50 turns: decision=140 dispatch=108 dispatch_all=108 observe=19 clock=0 get_rules=0 no_tool=0 fail=13
t=0-1921 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=27/27/27/27 cost_usd=0.251 censored=False infra_excluded=False
t=0-1921 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1921 digest_version=1.1 est_tokens=7044 compressed=none warnings=0

## M. BUFFER MILESTONES
t=18 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=341 10% T=17.8/30 P=14.6/30 B=16.2/30 I=100.0
t=691 20% T=15.4/30 P=9.8/30 B=12.4/30 I=100.0
t=1041 30% T=7.0/30 P=2.6/30 B=14.5/30 I=86.3
t=1387 40% T=2.7/30 P=0.0/30(OFF) B=16.7/30 I=55.7
t=1741 50% T=1.4/30 P=0.5/30 B=12.8/30 I=13.9
t=1032 thermal first < 25% of max (7.23/30)
t=1376 thermal first < 10% of max (2.98/30)
t=756 power first < 25% of max (7.24/30)
t=865 power first < 10% of max (2.95/30)
t=1502-1677 thermal OFFLINE 175t | at onset: A0 Z0 process, A1 Z0 move:success
t=949-1032 power OFFLINE 83t | at onset: A0 Z0 process:started, A1 Z0 move
t=1111-1161 power OFFLINE 50t | at onset: A0 Z0 noop, A1 Z0 process:started
t=1237-1429 power OFFLINE 192t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 process
t=1765-1789 power OFFLINE 24t | at onset: A0 Z0 process:started, A1 Z0 process
t=1877-1921 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=949 integrity first < 100 (98.65)
t=1921 integrity floor 0.00
t=1921 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=40-484 A0.C1 Z0>Z1 20t | gather x4 node7x4 ore 15u | >Z0 41t | process x4 (1 stalls) | deposit x3 thermal [T 14.4->19.9] | idle 368t in 15 spans (long: t=181-223,t=249-297,t=308-340,t=381-434,t=440-484) | turns: 13 dispatch, 2 observe, 0 clock, 2 fail
t=485-815 A0.C2 Z0>Z1 16t | gather x3 node8x3 xeno 10u | >Z0 30t | process x2 | deposit x1 thermal [T 12.9->15.4] deposit x2 biofilter [B 12.4->17.2] | idle 271t in 11 spans (long: t=500-527,t=559-584,t=624-657,t=663-690,t=709-755) | turns: 10 dispatch, 2 observe, 0 clock, 1 fail
t=816-1236 A0.C3 Z0>Z2 12t | gather x2 node9x2 ore 10u | >Z0 23t | process x3 | deposit x2 thermal [T 3.4->6.9] deposit x1 biofilter [B 12.6->14.5] | idle 366t in 11 spans (long: t=825-851,t=893-932,t=972-1189) | turns: 10 dispatch, 1 observe, 0 clock, 1 fail
t=1237-1642 A0.C4 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 13t | process x5 | deposit x4 power [P 0.0->5.5] | idle 319t in 15 spans (long: t=1248-1300,t=1468-1514,t=1515-1559,t=1612-1642) | turns: 15 dispatch, 0 observe, 0 clock, 1 fail
t=1643-1921 A0.C5 Z0>Z1 22t | gather x4 node7x4 ore 15u | >Z0 23t | process x5 | deposit x3 thermal [T 0.3->7.2] | idle 182t in 15 spans (long: t=1658-1690) | turns: 14 dispatch, 1 observe, 0 clock, 3 fail
t=0-1921 A0 SUMMARY cycles=5 slots/trip={2: 1, 3: 1, 4: 3} lane_mix={'thermal': 10, 'biofilter': 3, 'power': 4} mean_cycle=375t idle=1506t (78.4% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 10, 'gather': 17, 'process': 20, 'deposit': 23}
t=48-500 A1.C1 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 28t | process x4 (2 stalls) | deposit x4 power [P 12.4->18.5] | idle 382t in 17 spans (long: t=59-88,t=190-263,t=280-318,t=332-359,t=365-393,t=471-500) | turns: 14 dispatch, 0 observe, 0 clock, 3 fail
t=501-807 A1.C2 Z0>Z1 27t | gather x3 node8x3 xeno 10u | >Z0 18t | process x2 | deposit x1 biofilter [B 14.0->15.9] | idle 249t in 9 spans (long: t=516-541,t=545-571,t=636-669,t=675-721,t=736-773,t=779-807) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=808-1040 A1.C3 Z0>Z3 20t | gather x1 node10 cryo 5u | >Z0 26t | process x1 | deposit x1 power [P 0.0->3.0] | idle 193t in 5 spans (long: t=845-906,t=918-996) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1041-1375 A1.C4 Z0>Z3 14t | gather x1 node10 cryo 5u | >Z0 12t | process x2 | deposit x1 power [P 0.0->3.0] deposit x2 biofilter [B 14.2->17.9] | idle 287t in 8 spans (long: t=1121-1160,t=1185-1261,t=1273-1375) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=1376-1536 A1.C5 Z0>Z3 11t | gather x1 node10 cryo | >Z0 12t | idle 133t in 3 spans (long: t=1404-1450,t=1462-1536) | turns: 3 dispatch, 1 observe, 0 clock, 0 fail
t=1537-1921 A1.C6 Z0>Z1 23t | gather x2 node7x2 ore 10u | >Z0 18t | process x2 | deposit x1 thermal [T 0.0->3.0] deposit x1 power [P 0.0->3.0] | idle 198t in 8 spans (long: t=1582-1624,t=1677-1740,t=1746-1778) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=0-1921 A1 SUMMARY cycles=6 slots/trip={1: 3, 2: 1, 3: 1, 4: 1} lane_mix={'power': 7, 'biofilter': 3, 'thermal': 2} mean_cycle=311t idle=1442t (75.1% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 12, 'gather': 12, 'deposit': 14, 'process': 13}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=39 over 140 turns
t=0 E.2 STALE-basis dispatches: 65/121 dispatch turns (basis action already ended: 54; arrival bets while basis showed en route: 11; failed among stale: 12; basis age p50=23 max=84 ticks). Per-dispatch flags are in the step list.
t=263 E.3 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=179); STALE basis t=179 showed move in flight, ended ~t=190
t=297 E.4 A0 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,heat3,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=249)
t=318 E.5 A1 process(input_slot=0,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [cryo5,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=275); STALE basis t=275 showed process in flight, ended ~t=280
t=370 E.6 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=341); STALE basis t=341 showed process in flight, ended ~t=346
t=393 E.7 A1 process(input_slot=1,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=360); STALE basis t=360 showed process in flight, ended ~t=365
t=721 E.8 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=670); STALE basis t=670 showed process in flight, ended ~t=675
t=785 E.9 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=756); STALE basis t=756 showed process in flight, ended ~t=761
t=949-1032 E.10 integrity 100.0->86.3 over 7 steps (declining)
t=949 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=949 E.12 n_offline 0->1
t=971 E.13 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,heat2,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=949); STALE basis t=949 showed process in flight, ended ~t=959
t=1032 E.14 power back ONLINE (offline since t=949)
t=1032 E.15 n_offline 1->0
t=1111-1161 E.16 integrity 86.3->78.4 over 4 steps (declining)
t=1111 E.17 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z0 process:started
t=1111 E.18 n_offline 0->1
t=1161 E.19 power back ONLINE (offline since t=1111)
t=1161 E.20 n_offline 1->0
t=1174 E.21 compaction #1 tokens_before=121314 summary=ok
t=1237-1429 E.22 integrity 78.4->49.6 over 14 steps (declining)
t=1237 E.23 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 process
t=1237 E.24 n_offline 0->1
t=1429 E.25 power back ONLINE (offline since t=1237)
t=1429 E.26 n_offline 1->0
t=1502-1677 E.27 integrity 49.6->13.9 over 14 steps (declining)
t=1502 E.28 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 move:success
t=1502 E.29 n_offline 0->1
t=1589 E.30 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,fuel3,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=1560); STALE basis t=1560 showed process in flight, ended ~t=1565
t=1677 E.31 thermal back ONLINE (offline since t=1502)
t=1677 E.32 n_offline 1->0
t=1765-1789 E.33 integrity 13.9->8.5 over 3 steps (declining)
t=1765 E.34 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=1765 E.35 n_offline 0->1
t=1778 E.36 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,ore5,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1741); STALE basis t=1741 showed process in flight, ended ~t=1746
t=1789 E.37 power back ONLINE (offline since t=1765)
t=1789 E.38 n_offline 1->0
t=1820 E.39 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1809); STALE basis t=1809 showed process in flight, ended ~t=1814
t=1862 E.40 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1853); STALE basis t=1853 showed process in flight, ended ~t=1858
t=1877-1921 E.41 integrity 8.5->0.0 over 5 steps (declining)
t=1877 E.42 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1877 E.43 n_offline 0->1
t=1900 E.44 A0 deposit(target=0,slot=3) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1889); STALE basis t=1889 showed process in flight, ended ~t=1899
t=1923 E.45 terminal_state -> terminal_loss
t=1740-1921 TERMINAL SEGMENT (last 15 decision turns):
t=1740 A1 process(input_slot=0,station=0) -> started +12t [T 1.44 P 0.45 B 12.78]
t=1751 A0 observe() -> ok +10t [T 1.20 P 0.06 B 12.67]
t=1764 A0 process(input_slot=0,station=0) -> started +13t [T 0.86 P 0.00 B 12.51]
t=1778 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=37) [T 0.53 P 0.00 B 12.36]
t=1788 A1 deposit(target=0,slot=1) -> success +9t [T 0.29 P 2.96 B 12.25]
t=1797 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=32) [T 3.07 P 2.61 B 12.15]
t=1808 A0 process(input_slot=1,station=0) -> started +10t [T 2.81 P 2.17 B 12.03]
t=1820 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 2.52 P 1.70 B 11.90]
t=1841 A0 deposit(target=0,slot=0) -> success +20t [T 5.02 P 0.87 B 11.66]
t=1852 A0 process(input_slot=2,station=0) -> started +10t [T 4.75 P 0.44 B 11.54]
t=1862 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 4.51 P 0.05 B 11.43]
t=1876 A0 deposit(target=0,slot=0) -> success +13t [T 7.18 P 0.00 B 11.28]
t=1888 A0 process(input_slot=3,station=0) -> started +11t [T 6.89 P 0.00 B 11.15]
t=1900 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 6.60 P 0.00 B 11.01]
t=1913 A0 process(input_slot=3,station=0) -> started +12t [T 6.29 P 0.00 B 10.87]
t=1797-1921 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1797 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=32) [T 3.07 P 2.61 B 12.15]
t=1808 A0 process(input_slot=1,station=0) -> started +10t [T 2.81 P 2.17 B 12.03]
t=1820 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 2.52 P 1.70 B 11.90]
t=1841 A0 deposit(target=0,slot=0) -> success +20t [T 5.02 P 0.87 B 11.66]
t=1852 A0 process(input_slot=2,station=0) -> started +10t [T 4.75 P 0.44 B 11.54]
t=1862 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 4.51 P 0.05 B 11.43]
t=1876 A0 deposit(target=0,slot=0) -> success +13t [T 7.18 P 0.00 B 11.28]
t=1888 A0 process(input_slot=3,station=0) -> started +11t [T 6.89 P 0.00 B 11.15]
t=1900 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 6.60 P 0.00 B 11.01]
t=1913 A0 process(input_slot=3,station=0) -> started +12t [T 6.29 P 0.00 B 10.87]

## C. CONTROLLER TURN USE
t=0-350 dispatch=22 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:11 A1:8
t=350-700 dispatch=23 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:9 A1:12
t=700-1050 dispatch=20 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:9 A1:8
t=1050-1400 dispatch=19 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:8
t=1400-1750 dispatch=24 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:9
t=1750-2100 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance A0:8 A1:1
t=18-29 longest consecutive observe run: 2 turns, 11 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1174 S.1 compaction #1 tokens_before=121314 checkpoint_tick=1161 summary=ok (2327 chars verbatim below)
t=1174 S.1 | Plan: Maintain all three subsystem buffers by running parallel resource loops. Thermal uses HeatCell from GeothermalOre; Power uses FuelRod from CryoCrystal; Biofilter uses FilterCompound from XenofloraSample. Power is the most urgent subsystem, followed by thermal; biofilter is currently healthy enough. Keep agents gathering in accessible early lanes, return full inventories to process/deposit, and avoid letting buffers reach zero.
t=1174 S.1 | 
t=1174 S.1 | Map/resource knowledge:
t=1174 S.1 | - Outpost Z0.
t=1174 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, ~70–80 quantity initially and regenerating.
t=1174 S.1 | - Z2 via R1 (80): GeothermalOre node 9, always accessible, initially ~30; currently ~22 remaining after several gathers.
t=1174 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, ~70–80 remaining.
t=1174 S.1 | - Z4 has CryoCrystal node 11 (~120), accessible but farther via Z3.
t=1174 S.1 | - Z5 nodes are thaw-gated at 0.50; Z6 ore is also thaw-gated at 0.50. Current thaw remains 0.00, so do not use them.
t=1174 S.1 | - No leviathans or corruption encountered.
t=1174 S.1 | 
t=1174 S.1 | Current roles/tasks:
t=1174 S.1 | - Agent 0 is at Z0, idle, inventory: XenofloraSample x5 (slot 3). It also has no other goods. It should process this sample into FilterCompound, then deposit it; after that prioritize a crystal run if Power is low.
t=1174 S.1 | - Agent 1 is at Z0, idle, inventory: FilterCompound x2 (slot 0), XenofloraSample x5 (slot 2). It just deposited FuelRod x3, restoring Power buffer to ~2.96. It should deposit its FilterCompound, process the remaining xenoflora if desired, then immediately gather more CryoCrystal from Z3 for Power.
t=1174 S.1 | 
t=1174 S.1 | Base at tick ~1161: integrity ~78.4; Thermal buffer ~4.14 (critical but online), Power buffer ~2.96 (online after recovery, critical), Biofilter ~13.18 (low but online). Integrity fell substantially while Power was offline; avoid another outage. Power offline doubles processing to 10 ticks, so process fuel promptly while Power is online. Depositing HeatCell from low-quality ore produced only 2–3 units and does not help Power; the earlier Z2 ore run was mistakenly prioritized for Power.
t=1174 S.1 | 
t=1174 S.1 | Known pitfalls: Deposit must target the correct processed item slot; attempting to deposit raw crystal/ore fails. Process calls can take 10 ticks when Power is offline. Observe does not interrupt in-flight actions but consumes replayed ticks; use sparingly.

## X. STEP LIST
t=18 A0 observe() -> ok +17t [T 19.57 P 24.29 B 19.80]
t=29 A1 observe() -> ok +11t [T 19.30 P 23.86 B 19.68]
t=39 A0 move_to(target_zone=1) -> pending +10t [T 19.04 P 23.43 B 19.56]
t=47 A1 move_to(target_zone=3) -> pending +7t [T 18.85 P 23.11 B 19.47]
t=60 A0 observe() -> ok +12t [T 18.56 P 22.64 B 19.34]
t=70 A0 gather(resource_node=7) -> started +10t [T 18.30 P 22.21 B 19.22]
t=88 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=40) [T 17.86 P 21.50 B 19.02]
t=97 A0 gather(resource_node=7) -> started +8t STALE(ended,age=26) [T 17.65 P 21.14 B 18.92]
t=107 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 17.41 P 20.75 B 18.81]
t=120 A0 gather(resource_node=7) -> started +12t STALE(ended,age=22) [T 17.10 P 20.24 B 18.66]
t=134 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 16.76 P 19.69 B 18.51]
t=144 A0 gather(resource_node=7) -> started +9t STALE(ended,age=23) [T 16.52 P 19.29 B 18.40]
t=155 A1 gather(resource_node=10) -> started +10t STALE(ended,age=20) [T 16.26 P 18.86 B 18.28]
t=165 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 16.02 P 18.47 B 18.17]
t=178 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=22) [T 15.70 P 17.95 B 18.02]
t=207 A0 observe() -> ok +28t [T 15.03 P 16.85 B 17.71]
t=223 A0 process(input_slot=0,station=0) -> started +16t [T 14.62 P 16.18 B 17.53]
t=234 A0 process(input_slot=1,station=0) -> started +10t STALE(ended,age=10) [T 14.36 P 15.75 B 17.41]
t=248 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 17.02 P 15.20 B 17.25]
t=263 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(arrival_bet,age=84) [T 16.66 P 14.61 B 17.09]
t=274 A1 process(input_slot=0,station=0) -> started +10t [T 16.40 P 14.18 B 16.96]
t=297 A0 process(input_slot=1,station=0) -> failed_precondition valid=false +22t [T 15.85 P 13.27 B 16.71]
t=307 A0 deposit(target=0,slot=1) -> success +9t [T 18.61 P 12.88 B 16.60]
t=318 A1 process(input_slot=0,station=0) -> failed_precondition valid=false +10t STALE(ended,age=43) [T 18.34 P 12.44 B 16.48]
t=331 A1 deposit(target=0,slot=0) -> success +12t [T 18.03 P 14.93 B 16.33]
t=340 A0 process(input_slot=2,station=0) -> started +8t [T 17.82 P 14.58 B 16.24]
t=359 A1 process(input_slot=1,station=0) -> started +18t [T 17.36 P 13.83 B 16.03]
t=370 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=29) [T 17.10 P 13.40 B 15.90]
t=380 A0 deposit(target=0,slot=0) -> success +9t [T 19.86 P 13.00 B 15.79]
t=393 A1 process(input_slot=1,station=0) -> failed_precondition valid=false +12t STALE(ended,age=33) [T 19.54 P 12.49 B 15.65]
t=405 A1 deposit(target=0,slot=0) -> success +11t [T 19.26 P 15.02 B 15.52]
t=424 A1 process(input_slot=2,station=0) -> started +18t [T 18.80 P 14.27 B 15.31]
t=434 A0 process(input_slot=3,station=0) -> started +9t [T 18.56 P 13.88 B 15.20]
t=448 A1 process(input_slot=3,station=0) -> started +13t STALE(ended,age=23) [T 18.22 P 13.33 B 15.04]
t=461 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 17.91 P 15.82 B 14.90]
t=470 A1 deposit(target=0,slot=1) -> success +8t [T 17.70 P 18.46 B 14.80]
t=484 A0 move_to(target_zone=1) -> pending +13t STALE(ended,age=49) [T 17.36 P 17.91 B 14.65]
t=500 A1 move_to(target_zone=1) -> pending +15t [T 16.98 P 17.28 B 14.47]
t=514 A0 observe() -> ok +13t [T 16.66 P 16.77 B 14.33]
t=527 A0 gather(resource_node=8) -> started +13t [T 16.33 P 16.22 B 14.17]
t=541 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=40) [T 15.99 P 15.67 B 14.02]
t=555 A0 gather(resource_node=8) -> started +13t STALE(ended,age=27) [T 15.66 P 15.12 B 13.86]
t=571 A1 gather(resource_node=8) -> started +15t STALE(ended,age=29) [T 15.27 P 14.49 B 13.69]
t=584 A0 gather(resource_node=8) -> started +12t STALE(ended,age=28) [T 14.96 P 13.97 B 13.54]
t=596 A1 gather(resource_node=8) -> started +11t STALE(ended,age=24) [T 14.67 P 13.50 B 13.41]
t=608 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 14.38 P 13.03 B 13.28]
t=620 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 14.10 P 12.56 B 13.14]
t=639 A0 observe() -> ok +18t [T 13.66 P 11.85 B 12.95]
t=657 A0 process(input_slot=1,station=0) -> started +18t [T 13.21 P 11.10 B 12.74]
t=669 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=48) [T 12.92 P 10.63 B 12.60]
t=690 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=32) [T 15.42 P 9.80 B 12.37]
t=708 A0 deposit(target=0,slot=1) -> success +17t [T 14.98 P 9.09 B 14.17]
t=721 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=51) [T 14.67 P 8.58 B 14.03]
t=735 A1 deposit(target=0,slot=3) -> success +13t [T 14.34 P 8.03 B 15.87]
t=755 A0 process(input_slot=2,station=0) -> started +19t [T 13.86 P 7.24 B 15.65]
t=773 A1 process(input_slot=1,station=0) -> started +17t [T 13.42 P 6.54 B 15.46]
t=785 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=29) [T 13.14 P 6.06 B 15.32]
t=796 A0 deposit(target=0,slot=0) -> success +10t [T 12.87 P 5.63 B 17.20]
t=807 A1 move_to(target_zone=3) -> pending +10t STALE(ended,age=33) [T 12.61 P 5.20 B 17.08]
t=815 A0 move_to(target_zone=2) -> pending +7t [T 12.42 P 4.88 B 16.99]
t=828 A1 observe() -> ok +12t [T 12.13 P 4.41 B 16.86]
t=841 A1 gather(resource_node=10) -> started +13t [T 11.79 P 3.86 B 16.70]
t=851 A0 gather(resource_node=9) -> started +9t STALE(arrival_bet,age=35) [T 11.55 P 3.47 B 16.59]
t=864 A0 gather(resource_node=9) -> started +12t STALE(ended,age=12) [T 11.24 P 2.95 B 16.45]
t=883 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 10.78 P 2.21 B 16.24]
t=906 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=64) [T 10.23 P 1.30 B 15.99]
t=916 A0 observe() -> ok +9t [T 10.02 P 0.95 B 15.89]
t=932 A0 process(input_slot=0,station=0) -> started +16t [T 9.61 P 0.28 B 15.70]
t=948 A0 process(input_slot=1,station=0) -> started +15t STALE(ended,age=15) [T 9.22 P 0.00 B 15.52]
t=971 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +22t STALE(ended,age=22) [T 8.67 P 0.00 B 15.27]
t=987 A1 observe() -> ok +15t [T 8.31 P 0.00 B 15.10]
t=996 A1 process(input_slot=1,station=0) -> started +9t [T 8.07 P 0.00 B 14.99]
t=1008 A1 observe() -> ok +11t [T 7.81 P 0.00 B 14.87]
t=1018 A1 observe() -> ok +10t [T 7.57 P 0.00 B 14.76]
t=1031 A1 deposit(target=0,slot=3) -> success +13t [T 7.23 P 2.96 B 14.61]
t=1040 A1 move_to(target_zone=3) -> pending +8t [T 7.02 P 2.61 B 14.51]
t=1055 A1 observe() -> ok +14t [T 6.68 P 2.06 B 14.35]
t=1065 A1 gather(resource_node=10) -> started +10t [T 6.42 P 1.62 B 14.23]
t=1084 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 5.96 P 0.87 B 14.02]
t=1097 A1 observe() -> ok +12t [T 5.67 P 0.40 B 13.89]
t=1110 A1 process(input_slot=1,station=0) -> started +13t [T 5.34 P 0.00 B 13.73]
t=1124 A1 observe() -> ok +13t [T 5.02 P 0.00 B 13.59]
t=1138 A1 observe() -> ok +14t [T 4.69 P 0.00 B 13.44]
t=1160 A1 deposit(target=0,slot=3) -> success +22t [T 4.14 P 2.96 B 13.18]
t=1179 A1 process(input_slot=2,station=0) -> started +5t [T 3.68 P 2.21 B 12.97]
t=1189 A0 process(input_slot=3,station=0) -> started +9t [T 3.44 P 1.82 B 12.86]
t=1201 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 5.15 P 1.35 B 12.73]
t=1210 A0 deposit(target=0,slot=2) -> success +8t [T 6.94 P 0.99 B 12.63]
t=1226 A0 deposit(target=0,slot=1) -> success +15t [T 6.55 P 0.36 B 14.45]
t=1236 A0 move_to(target_zone=3) -> pending +9t [T 6.31 P 0.00 B 14.34]
t=1249 A1 observe() -> ok +12t [T 6.02 P 0.00 B 14.21]
t=1261 A1 deposit(target=0,slot=0) -> success +12t [T 5.71 P 0.00 B 16.07]
t=1272 A1 deposit(target=0,slot=1) -> success +10t [T 5.45 P 0.00 B 17.95]
t=1300 A0 gather(resource_node=10) -> started +27t STALE(arrival_bet,age=63) [T 4.78 P 0.00 B 17.64]
t=1316 A0 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 4.39 P 0.00 B 17.46]
t=1333 A0 gather(resource_node=10) -> started +16t STALE(ended,age=16) [T 3.98 P 0.00 B 17.27]
t=1352 A0 gather(resource_node=10) -> started +18t STALE(ended,age=18) [T 3.53 P 0.00 B 17.06]
t=1362 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 3.29 P 0.00 B 16.95]
t=1375 A1 move_to(target_zone=3) -> pending +12t [T 2.98 P 0.00 B 16.81]
t=1386 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=23) [T 2.71 P 0.00 B 16.69]
t=1400 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=24) [T 2.38 P 0.00 B 16.53]
t=1415 A0 process(input_slot=1,station=0) -> started +14t STALE(ended,age=28) [T 2.02 P 0.00 B 16.37]
t=1428 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=12) [T 1.70 P 2.96 B 16.22]
t=1438 A0 process(input_slot=1,station=0) -> started +9t [T 1.46 P 2.57 B 16.11]
t=1450 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=49) [T 1.18 P 2.09 B 15.98]
t=1462 A0 process(input_slot=2,station=0) -> started +11t STALE(ended,age=23) [T 0.89 P 1.62 B 15.85]
t=1502 A1 observe() -> ok +39t [T 0.00 P 0.09 B 15.42]
t=1514 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=51) [T 0.00 P 2.96 B 15.27]
t=1536 A1 move_to(target_zone=1) -> pending +21t [T 0.00 P 2.09 B 15.03]
t=1559 A0 process(input_slot=3,station=0) -> started +22t [T 0.00 P 1.19 B 14.78]
t=1571 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=34) [T 0.00 P 0.72 B 14.65]
t=1578 A1 gather(resource_node=7) -> started +6t STALE(ended,age=6) [T 0.00 P 0.44 B 14.57]
t=1589 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +10t STALE(ended,age=29) [T 0.00 P 0.01 B 14.45]
t=1600 A0 deposit(target=0,slot=0) -> success +10t [T 0.00 P 2.96 B 14.33]
t=1611 A0 deposit(target=0,slot=1) -> success +10t [T 0.00 P 5.53 B 14.20]
t=1624 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=45) [T 0.00 P 5.02 B 14.06]
t=1642 A0 move_to(target_zone=1) -> pending +17t [T 0.00 P 4.31 B 13.86]
t=1654 A1 process(input_slot=1,station=0) -> started +11t STALE(arrival_bet,age=29) [T 0.00 P 3.84 B 13.73]
t=1665 A1 observe() -> ok +10t [T 0.00 P 3.44 B 13.62]
t=1676 A1 deposit(target=0,slot=3) -> success +11t [T 2.98 P 2.97 B 13.49]
t=1690 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=47) [T 2.64 P 2.42 B 13.33]
t=1700 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 2.40 P 2.02 B 13.22]
t=1711 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 2.14 P 1.59 B 13.10]
t=1718 A0 gather(resource_node=7) -> started +6t STALE(ended,age=6) [T 1.97 P 1.32 B 13.02]
t=1727 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 1.75 P 0.96 B 12.92]
t=1740 A1 process(input_slot=0,station=0) -> started +12t [T 1.44 P 0.45 B 12.78]
t=1751 A0 observe() -> ok +10t [T 1.20 P 0.06 B 12.67]
t=1764 A0 process(input_slot=0,station=0) -> started +13t [T 0.86 P 0.00 B 12.51]
t=1778 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=37) [T 0.53 P 0.00 B 12.36]
t=1788 A1 deposit(target=0,slot=1) -> success +9t [T 0.29 P 2.96 B 12.25]
t=1797 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=32) [T 3.07 P 2.61 B 12.15]
t=1808 A0 process(input_slot=1,station=0) -> started +10t [T 2.81 P 2.17 B 12.03]
t=1820 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 2.52 P 1.70 B 11.90]
t=1841 A0 deposit(target=0,slot=0) -> success +20t [T 5.02 P 0.87 B 11.66]
t=1852 A0 process(input_slot=2,station=0) -> started +10t [T 4.75 P 0.44 B 11.54]
t=1862 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +9t STALE(ended,age=9) [T 4.51 P 0.05 B 11.43]
t=1876 A0 deposit(target=0,slot=0) -> success +13t [T 7.18 P 0.00 B 11.28]
t=1888 A0 process(input_slot=3,station=0) -> started +11t [T 6.89 P 0.00 B 11.15]
t=1900 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 6.60 P 0.00 B 11.01]
t=1913 A0 process(input_slot=3,station=0) -> started +12t [T 6.29 P 0.00 B 10.87]
