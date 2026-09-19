## H. HEADER
t=0-1954 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s202_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=202
t=0-1954 outcome=loss survival=1954/3500 realized_gap=16.88 cv=0.46 turns: decision=144 dispatch=98 dispatch_all=98 observe=31 clock=0 get_rules=0 no_tool=0 fail=15
t=0-1954 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=26/26/26/26 cost_usd=0.245 censored=False infra_excluded=False
t=0-1954 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1954 digest_version=1.1 est_tokens=6778 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=348 10% T=17.6/30 P=14.3/30 B=16.2/30 I=100.0
t=694 20% T=15.3/30 P=9.7/30 B=16.3/30 I=100.0
t=1046 30% T=9.9/30 P=1.0/30 B=14.5/30 I=91.6
t=1400 40% T=10.4/30 P=0.0/30(OFF) B=10.5/30 I=65.2
t=1747 50% T=2.1/30 P=4.7/30 B=10.7/30 I=41.0
t=1532 thermal first < 25% of max (7.23/30)
t=1712 thermal first < 10% of max (2.91/30)
t=762 power first < 25% of max (7.01/30)
t=874 power first < 10% of max (2.60/30)
t=1836-1917 thermal OFFLINE 81t | at onset: A0 Z1 gather:started, A1 Z0 deposit
t=948-997 power OFFLINE 49t | at onset: A0 Z0 move, A1 Z0 move:success
t=1090-1103 power OFFLINE 13t | at onset: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=1264-1562 power OFFLINE 298t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1878-1954 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=948 integrity first < 100 (98.80)
t=1954 integrity floor 0.00
t=1954 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=44-462 A0.C1 Z0>Z1 22t | gather x4 node7x4 ore 20u | >Z0 18t | process x4 | deposit x3 thermal [T 13.6->19.6] | idle 341t in 16 spans (long: t=108-136,t=140-165,t=218-251,t=353-378,t=412-462) | turns: 13 dispatch, 1 observe, 0 clock, 3 fail
t=463-761 A0.C2 Z0>Z1 19t | gather x3 node8x3 xeno 15u | >Z0 23t | process x3 | deposit x1 thermal [T 15.0->17.8] deposit x3 biofilter [B 13.2->17.9] | idle 229t in 16 spans (long: t=552-592,t=649-681) | turns: 12 dispatch, 3 observe, 0 clock, 4 fail
t=762-1263 A0.C3 Z0>Z1 19t | gather x4 node7x4 ore 15u | >Z0 23t | process x4 | deposit x4 thermal [T 8.1->14.0] | idle 419t in 16 spans (long: t=777-809,t=813-859,t=863-901,t=940-974,t=1061-1112,t=1137-1165,t=1166-1212,t=1218-1247) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=1264-1774 A0.C4 Z0>Z1 25t | gather x4 node8x4 xeno 15u | >Z0 16t | process x3 | deposit x3 biofilter [B 9.7->12.6] | idle 437t in 12 spans (long: t=1362-1455,t=1466-1498,t=1499-1655,t=1661-1699,t=1717-1758) | turns: 12 dispatch, 7 observe, 0 clock, 0 fail
t=1775-1954 A0.C5 Z0>Z1 16t | gather x3 node7x3 ore 15u | >Z0 15t | process x2 | deposit x1 thermal [T 0.0->3.0] | idle 104t in 7 spans (long: t=1888-1916) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=0-1954 A0 SUMMARY cycles=5 slots/trip={3: 2, 4: 3} lane_mix={'thermal': 11, 'biofilter': 7} mean_cycle=381t idle=1530t (78.3% of survival; threshold 3t of loop 50t) turns={'observe': 20, 'move_to': 10, 'gather': 20, 'process': 16, 'deposit': 22}
t=56-748 A1.C1 Z0>Z3 10t | gather x4 node10x4 cryo 20u | >Z0 11t | process x4 (1 stalls) | deposit x4 power [P 13.3->10.6] | idle 621t in 18 spans (long: t=93-120,t=149-179,t=183-220,t=271-306,t=307-366,t=372-423,t=459-547,t=575-656,t=670-748) | turns: 14 dispatch, 0 observe, 0 clock, 4 fail
t=749-1274 A1.C2 Z0>Z3 13t | gather x3 node10x3 cryo 10u | >Z0 15t | process x3 | deposit x3 power [P 0.0->3.0] | idle 462t in 13 spans (long: t=760-794,t=798-828,t=832-873,t=898-961,t=997-1027,t=1033-1089,t=1131-1187,t=1188-1274) | turns: 11 dispatch, 3 observe, 0 clock, 2 fail
t=1275-1954 A1.C3 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 25t | process x4 | deposit x4 power [P 0.0->5.0] | idle 392t in 13 spans (long: t=1286-1372,t=1432-1519,t=1530-1561,t=1644-1670,t=1676-1738) | turns: 14 dispatch, 7 observe, 0 clock, 0 fail
t=0-1954 A1 SUMMARY cycles=3 slots/trip={3: 1, 4: 2} lane_mix={'power': 11} mean_cycle=632t idle=1475t (75.5% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 6, 'gather': 12, 'process': 12, 'deposit': 15}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=30 over 144 turns
t=0 E.2 STALE-basis dispatches: 50/113 dispatch turns (basis action already ended: 45; arrival bets while basis showed en route: 5; failed among stale: 15; basis age p50=24 max=93 ticks). Per-dispatch flags are in the step list.
t=190 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=166); STALE basis t=166 showed gather in flight, ended ~t=169
t=220 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=180); STALE basis t=180 showed gather in flight, ended ~t=183
t=321 E.5 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=296); STALE basis t=296 showed process in flight, ended ~t=301
t=378 E.6 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=348); STALE basis t=348 showed process in flight, ended ~t=353
t=423 E.7 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=367); STALE basis t=367 showed process in flight, ended ~t=372
t=525 E.8 A0 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [heat3,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=518); STALE basis t=518 showed gather in flight, ended ~t=521
t=547 E.9 A1 process(input_slot=2,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=454); STALE basis t=454 showed process in flight, ended ~t=459
t=615 E.10 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=605); STALE basis t=605 showed process in flight, ended ~t=610
t=656 E.11 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=570); STALE basis t=570 showed process in flight, ended ~t=575
t=681 E.12 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=644); STALE basis t=644 showed process in flight, ended ~t=649
t=719 E.13 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=707); STALE basis t=707 showed process in flight, ended ~t=712
t=948-997 E.14 integrity 100.0->91.6 over 5 steps (declining)
t=948 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 move:success
t=948 E.16 n_offline 0->1
t=984 E.17 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=962); STALE basis t=962 showed process in flight, ended ~t=972
t=997 E.18 power back ONLINE (offline since t=948)
t=997 E.19 n_offline 1->0
t=1045 E.20 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1018); STALE basis t=1018 showed process in flight, ended ~t=1023
t=1089 E.21 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1028); STALE basis t=1028 showed process in flight, ended ~t=1033
t=1090-1103 E.22 integrity 91.6->87.1 over 2 steps (declining)
t=1090 E.23 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 noop:failed_precondition
t=1090 E.24 n_offline 0->1
t=1103 E.25 power back ONLINE (offline since t=1090)
t=1103 E.26 n_offline 1->0
t=1136 E.27 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1113); STALE basis t=1113 showed process in flight, ended ~t=1118
t=1148 E.28 compaction #1 tokens_before=120364 summary=ok
t=1188 E.29 integrity 87.1->85.7 over 1 steps (declining)
t=1264-1562 E.30 integrity 85.7->41.0 over 25 steps (declining)
t=1264 E.31 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 deposit
t=1264 E.32 n_offline 0->1
t=1562 E.33 power back ONLINE (offline since t=1264)
t=1562 E.34 n_offline 1->0
t=1836-1954 E.35 integrity 41.0->0.0 over 11 steps (declining)
t=1836 E.36 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 deposit
t=1836 E.37 n_offline 0->1
t=1878 E.38 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1878 E.39 n_offline 1->2
t=1917 E.40 thermal back ONLINE (offline since t=1836)
t=1917 E.41 n_offline 2->1
t=1958 E.42 terminal_state -> terminal_loss
t=1758-1954 TERMINAL SEGMENT (last 15 decision turns):
t=1758 A0 deposit(target=0,slot=0) -> success +11t [T 1.78 P 4.21 B 12.58]
t=1774 A0 move_to(target_zone=1) -> pending +15t [T 1.40 P 3.58 B 12.40]
t=1791 A0 observe() -> ok +16t [T 1.02 P 2.95 B 12.23]
t=1801 A0 gather(resource_node=7) -> started +10t [T 0.75 P 2.51 B 12.11]
t=1811 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 0.51 P 2.12 B 12.00]
t=1835 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.00 P 1.18 B 11.73]
t=1847 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.70 B 11.60]
t=1855 A0 observe() -> ok +7t [T 0.00 P 0.43 B 11.52]
t=1863 A0 observe() -> ok +8t [T 0.00 P 0.11 B 11.43]
t=1877 A0 process(input_slot=0,station=0) -> started +14t [T 0.00 P 0.00 B 11.27]
t=1886 A0 observe() -> ok +8t [T 0.00 P 0.00 B 11.18]
t=1898 A0 observe() -> ok +12t [T 0.00 P 0.00 B 11.05]
t=1916 A0 deposit(target=0,slot=0) -> success +18t [T 2.98 P 0.00 B 10.84]
t=1934 A0 process(input_slot=1,station=0) -> started +17t [T 2.54 P 0.00 B 10.64]
t=1949 A0 observe() -> ok +14t [T 2.21 P 0.00 B 10.48]
t=1738-1954 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1738 A1 deposit(target=0,slot=0) -> success +10t [T 2.26 P 4.99 B 10.80]
t=1758 A0 deposit(target=0,slot=0) -> success +11t [T 1.78 P 4.21 B 12.58]
t=1774 A0 move_to(target_zone=1) -> pending +15t [T 1.40 P 3.58 B 12.40]
t=1801 A0 gather(resource_node=7) -> started +10t [T 0.75 P 2.51 B 12.11]
t=1811 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 0.51 P 2.12 B 12.00]
t=1835 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.00 P 1.18 B 11.73]
t=1847 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.70 B 11.60]
t=1877 A0 process(input_slot=0,station=0) -> started +14t [T 0.00 P 0.00 B 11.27]
t=1916 A0 deposit(target=0,slot=0) -> success +18t [T 2.98 P 0.00 B 10.84]
t=1934 A0 process(input_slot=1,station=0) -> started +17t [T 2.54 P 0.00 B 10.64]

## C. CONTROLLER TURN USE
t=0-350 dispatch=22 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:11 A1:8
t=350-700 dispatch=25 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=7 | dispatch balance A0:12 A1:6
t=700-1050 dispatch=22 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:11 A1:8
t=1050-1400 dispatch=20 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:11 A1:7
t=1400-1750 dispatch=15 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:10
t=1750-2100 dispatch=9 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9
t=1464-1481 longest consecutive observe run: 3 turns, 17 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1148 S.1 compaction #1 tokens_before=120364 checkpoint_tick=1137 summary=ok (2324 chars verbatim below)
t=1148 S.1 | Plan: run continuous gather → return → process → deposit loops, assigning Agent 0 primarily to GeothermalOre/HeatCells and Xenoflora/FilterCompound, and Agent 1 primarily to CryoCrystal/FuelRods. Prioritize Power when its buffer is low, while keeping Thermal and Biofilter supplied.
t=1148 S.1 | 
t=1148 S.1 | Map knowledge:
t=1148 S.1 | - Outpost Z0.
t=1148 S.1 | - Z1 via R0 (134.2): GeothermalOre node 7 and XenofloraSample node 8, both always accessible, quality ~0.7.
t=1148 S.1 | - Z3 via R3 (94.9): CryoCrystal node 10, always accessible, quality ~0.9.
t=1148 S.1 | - Other accessible resources: Z2 ore node 9 (~0.5), Z4 crystal node 11 (~0.8). Z5 nodes 12/13 and Z6 node 14 require thaw ≥0.5; currently all zones remain thaw 0.0.
t=1148 S.1 | - Resources regenerate, so depletion is temporary. No contention problems occurred.
t=1148 S.1 | 
t=1148 S.1 | Current base/state at tick ~1137:
t=1148 S.1 | - Integrity ~87.1; one prior Power-offline cascade caused integrity loss, but Power is currently online and recovering (buffer ~1.62/30, health ~95.7).
t=1148 S.1 | - Thermal buffer ~10.7/30, online but low.
t=1148 S.1 | - Biofilter ~13.45/30, online but low.
t=1148 S.1 | - Agent 0: Z0, energy 100, inventory: slot 0 HeatCell x3, slots 1–2 empty, slot 3 raw GeothermalOre x5. Last action was an attempted deposit from empty slot 2 (failed); available process slot 3 and deposit slot 0.
t=1148 S.1 | - Agent 1: Z0, energy 100, inventory: slot 0 FuelRod x3, slot 1 empty, slot 2 CryoCrystal raw x5, slot 3 empty. Agent 1’s last process action is likely complete or nearly complete; deposit FuelRod from slot 0 immediately, then process slot 2.
t=1148 S.1 | 
t=1148 S.1 | Problems encountered:
t=1148 S.1 | - Nonblocking actions continue automatically; issuing another action to the same agent can replace an in-flight task.
t=1148 S.1 | - Depositing/processing before completion often failed due to empty slot. Observe or use another agent to advance time.
t=1148 S.1 | - Power reached zero once because travel and processing delays exceeded its runway; processing doubled to 10 ticks and integrity drained at 0.15/tick. Avoid long trips while Power buffer is low.
t=1148 S.1 | 
t=1148 S.1 | Next actions:
t=1148 S.1 | 1. Agent 1 deposit slot 0 FuelRod immediately to restore Power.
t=1148 S.1 | 2. Agent 0 deposit slot 0 HeatCell, then process/deposit remaining ore slot 3.
t=1148 S.1 | 3. Process Agent 1’s remaining CryoCrystal slot 2 and deposit resulting FuelRod.
t=1148 S.1 | 4. Once buffers stabilize, send Agent 0 to Z1 for Xenoflora or ore and Agent 1 to Z3 for CryoCrystal, using shorter trips/partial loads if Power runway is low.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=29 A1 observe() -> ok +15t [T 19.30 P 23.86 B 19.68]
t=43 A0 move_to(target_zone=1) -> pending +14t [T 18.94 P 23.27 B 19.51]
t=55 A1 move_to(target_zone=3) -> pending +11t [T 18.66 P 22.80 B 19.38]
t=66 A0 observe() -> ok +10t [T 18.42 P 22.40 B 19.27]
t=79 A0 gather(resource_node=7) -> started +13t [T 18.08 P 21.85 B 19.12]
t=89 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=33) [T 17.84 P 21.46 B 19.01]
t=104 A0 gather(resource_node=7) -> started +14t STALE(ended,age=24) [T 17.48 P 20.87 B 18.84]
t=120 A1 gather(resource_node=10) -> started +15t STALE(ended,age=30) [T 17.10 P 20.24 B 18.66]
t=136 A0 gather(resource_node=7) -> started +15t STALE(ended,age=31) [T 16.71 P 19.61 B 18.49]
t=145 A1 gather(resource_node=10) -> started +8t STALE(ended,age=24) [T 16.50 P 19.25 B 18.39]
t=165 A0 gather(resource_node=7) -> started +19t STALE(ended,age=28) [T 16.02 P 18.47 B 18.17]
t=179 A1 gather(resource_node=10) -> started +13t STALE(ended,age=33) [T 15.68 P 17.92 B 18.01]
t=190 A0 gather(resource_node=7) -> failed_precondition valid=false +10t STALE(ended,age=24) [T 15.42 P 17.48 B 17.89]
t=202 A0 move_to(target_zone=0) -> pending +11t [T 15.13 P 17.01 B 17.76]
t=220 A1 gather(resource_node=10) -> failed_precondition valid=false +17t STALE(ended,age=40) [T 14.70 P 16.30 B 17.56]
t=240 A1 move_to(target_zone=0) -> pending +19t [T 14.22 P 15.51 B 17.34]
t=251 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=48) [T 13.95 P 15.08 B 17.22]
t=265 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=24) [T 13.62 P 14.53 B 17.06]
t=279 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 16.28 P 13.98 B 16.91]
t=295 A0 process(input_slot=1,station=0) -> started +15t [T 15.90 P 13.35 B 16.73]
t=306 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=40) [T 15.63 P 15.92 B 16.61]
t=321 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +14t STALE(ended,age=25) [T 15.27 P 15.33 B 16.45]
t=338 A0 deposit(target=0,slot=0) -> success +16t [T 17.86 P 14.66 B 16.26]
t=347 A0 process(input_slot=2,station=0) -> started +8t [T 17.65 P 14.30 B 16.16]
t=366 A1 process(input_slot=1,station=0) -> started +18t [T 17.19 P 13.55 B 15.95]
t=378 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=30) [T 16.90 P 13.08 B 15.82]
t=390 A0 deposit(target=0,slot=0) -> success +11t [T 19.62 P 12.61 B 15.68]
t=406 A0 process(input_slot=3,station=0) -> started +15t [T 19.23 P 11.98 B 15.51]
t=423 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +16t STALE(ended,age=56) [T 18.82 P 11.31 B 15.32]
t=441 A1 deposit(target=0,slot=0) -> success +17t [T 18.39 P 13.60 B 15.12]
t=453 A1 process(input_slot=2,station=0) -> started +11t [T 18.10 P 13.13 B 14.99]
t=462 A0 move_to(target_zone=1) -> pending +8t STALE(ended,age=55) [T 17.89 P 12.78 B 14.89]
t=473 A0 observe() -> ok +10t [T 17.65 P 12.38 B 14.78]
t=482 A0 observe() -> ok +9t [T 17.43 P 12.03 B 14.68]
t=490 A0 gather(resource_node=8) -> started +8t [T 17.22 P 11.67 B 14.58]
t=504 A0 gather(resource_node=8) -> started +13t STALE(ended,age=13) [T 16.88 P 11.12 B 14.42]
t=517 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 16.57 P 10.61 B 14.28]
t=525 A0 gather(resource_node=8) -> failed_precondition valid=false +7t STALE(ended,age=7) [T 16.38 P 10.30 B 14.19]
t=536 A0 move_to(target_zone=0) -> pending +10t [T 16.11 P 9.86 B 14.07]
t=547 A1 process(input_slot=2,station=0) -> failed_precondition valid=false +10t STALE(ended,age=93) [T 15.85 P 9.43 B 13.95]
t=559 A1 deposit(target=0,slot=0) -> success +11t [T 15.56 P 11.96 B 13.82]
t=569 A1 process(input_slot=3,station=0) -> started +9t [T 15.32 P 11.56 B 13.71]
t=583 A0 observe() -> ok +13t [T 15.01 P 11.05 B 13.56]
t=592 A0 deposit(target=0,slot=0) -> success +9t [T 17.77 P 10.66 B 13.45]
t=604 A0 process(input_slot=1,station=0) -> started +11t [T 17.48 P 10.19 B 13.32]
t=615 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 17.22 P 9.75 B 13.20]
t=631 A0 deposit(target=0,slot=0) -> success +15t [T 16.83 P 9.12 B 15.02]
t=643 A0 process(input_slot=2,station=0) -> started +11t [T 16.54 P 8.65 B 14.89]
t=656 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +12t STALE(ended,age=86) [T 16.23 P 8.14 B 14.75]
t=669 A1 deposit(target=0,slot=0) -> success +12t [T 15.92 P 10.63 B 14.60]
t=681 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +11t STALE(ended,age=37) [T 15.63 P 10.16 B 14.47]
t=693 A0 deposit(target=0,slot=0) -> success +11t [T 15.34 P 9.68 B 16.34]
t=706 A0 process(input_slot=3,station=0) -> started +12t [T 15.03 P 9.17 B 16.19]
t=719 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +12t STALE(ended,age=12) [T 14.72 P 8.66 B 16.05]
t=736 A0 deposit(target=0,slot=0) -> success +16t [T 14.31 P 7.99 B 17.86]
t=748 A1 move_to(target_zone=3) -> pending +11t [T 14.02 P 7.52 B 17.73]
t=761 A0 move_to(target_zone=1) -> pending +12t [T 13.71 P 7.01 B 17.59]
t=771 A0 observe() -> ok +9t [T 13.50 P 6.65 B 17.49]
t=781 A1 observe() -> ok +10t [T 13.26 P 6.26 B 17.38]
t=794 A1 gather(resource_node=10) -> started +13t [T 12.92 P 5.71 B 17.22]
t=809 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=38) [T 12.56 P 5.12 B 17.06]
t=828 A1 gather(resource_node=10) -> started +18t STALE(ended,age=33) [T 12.10 P 4.37 B 16.85]
t=859 A0 gather(resource_node=7) -> started +30t STALE(ended,age=49) [T 11.36 P 3.15 B 16.51]
t=873 A1 gather(resource_node=10) -> started +13t STALE(ended,age=44) [T 11.02 P 2.60 B 16.35]
t=886 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 10.71 P 2.09 B 16.21]
t=901 A0 gather(resource_node=7) -> started +14t STALE(ended,age=41) [T 10.35 P 1.50 B 16.04]
t=912 A0 gather(resource_node=7) -> started +10t STALE(ended,age=10) [T 10.09 P 1.06 B 15.92]
t=924 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 9.80 P 0.59 B 15.79]
t=948 A1 observe() -> ok +23t [T 9.25 P 0.00 B 15.53]
t=961 A1 process(input_slot=0,station=0) -> started +13t [T 8.91 P 0.00 B 15.38]
t=974 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=49) [T 8.60 P 0.00 B 15.24]
t=984 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +9t STALE(ended,age=22) [T 8.36 P 0.00 B 15.13]
t=996 A1 deposit(target=0,slot=3) -> success +11t [T 8.07 P 2.96 B 14.99]
t=1009 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=34) [T 10.76 P 2.45 B 14.85]
t=1017 A0 process(input_slot=1,station=0) -> started +7t [T 10.57 P 2.13 B 14.76]
t=1027 A1 process(input_slot=1,station=0) -> started +9t [T 10.33 P 1.74 B 14.65]
t=1045 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +17t STALE(ended,age=27) [T 9.90 P 1.03 B 14.45]
t=1060 A0 deposit(target=0,slot=0) -> success +14t [T 12.54 P 0.44 B 14.29]
t=1089 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +28t STALE(ended,age=61) [T 11.84 P 0.00 B 13.97]
t=1102 A1 deposit(target=0,slot=0) -> success +12t [T 11.53 P 2.96 B 13.82]
t=1112 A0 process(input_slot=2,station=0) -> started +9t [T 11.29 P 2.57 B 13.71]
t=1125 A1 process(input_slot=2,station=0) -> started +12t [T 10.98 P 2.06 B 13.57]
t=1136 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=23) [T 10.71 P 1.62 B 13.45]
t=1165 A0 deposit(target=0,slot=0) -> success +17t [T 13.02 P 0.48 B 13.13]
t=1178 A1 observe() -> ok +12t [T 12.73 P 0.01 B 13.00]
t=1187 A1 deposit(target=0,slot=0) -> success +9t [T 12.49 P 2.96 B 12.88]
t=1212 A0 process(input_slot=3,station=0) -> started +24t [T 11.89 P 1.98 B 12.61]
t=1223 A0 observe() -> ok +10t [T 11.65 P 1.58 B 12.50]
t=1247 A0 deposit(target=0,slot=0) -> success +24t [T 14.05 P 0.60 B 12.22]
t=1263 A0 move_to(target_zone=1) -> pending +15t [T 13.66 P 0.00 B 12.05]
t=1274 A1 move_to(target_zone=3) -> pending +10t [T 13.40 P 0.00 B 11.92]
t=1289 A0 observe() -> ok +14t [T 13.06 P 0.00 B 11.77]
t=1298 A0 gather(resource_node=8) -> started +9t [T 12.82 P 0.00 B 11.66]
t=1306 A0 gather(resource_node=8) -> started +7t STALE(ended,age=7) [T 12.63 P 0.00 B 11.57]
t=1317 A0 gather(resource_node=8) -> started +10t STALE(ended,age=10) [T 12.37 P 0.00 B 11.45]
t=1330 A0 gather(resource_node=8) -> started +12t STALE(ended,age=12) [T 12.06 P 0.00 B 11.31]
t=1346 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 11.67 P 0.00 B 11.13]
t=1363 A1 observe() -> ok +16t [T 11.29 P 0.00 B 10.95]
t=1372 A1 gather(resource_node=10) -> started +9t [T 11.05 P 0.00 B 10.84]
t=1381 A1 gather(resource_node=10) -> started +8t STALE(ended,age=8) [T 10.83 P 0.00 B 10.74]
t=1399 A1 gather(resource_node=10) -> started +17t STALE(ended,age=17) [T 10.40 P 0.00 B 10.54]
t=1409 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 10.16 P 0.00 B 10.43]
t=1420 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 9.90 P 0.00 B 10.31]
t=1446 A0 observe() -> ok +25t [T 9.30 P 0.00 B 10.04]
t=1455 A0 process(input_slot=0,station=0) -> started +9t [T 9.06 P 0.00 B 9.93]
t=1464 A0 observe() -> ok +8t [T 8.86 P 0.00 B 9.84]
t=1472 A0 observe() -> ok +8t [T 8.67 P 0.00 B 9.75]
t=1481 A0 observe() -> ok +9t [T 8.46 P 0.00 B 9.65]
t=1498 A0 deposit(target=0,slot=0) -> success +17t [T 8.02 P 0.00 B 11.45]
t=1512 A1 observe() -> ok +13t [T 7.71 P 0.00 B 11.31]
t=1519 A1 process(input_slot=0,station=0) -> started +7t [T 7.52 P 0.00 B 11.22]
t=1532 A1 observe() -> ok +12t [T 7.23 P 0.00 B 11.09]
t=1543 A1 observe() -> ok +11t [T 6.97 P 0.00 B 10.97]
t=1561 A1 deposit(target=0,slot=0) -> success +18t [T 6.51 P 2.96 B 10.76]
t=1571 A1 process(input_slot=1,station=0) -> started +9t [T 6.27 P 2.57 B 10.65]
t=1583 A1 observe() -> ok +11t [T 6.01 P 2.13 B 10.52]
t=1597 A1 deposit(target=0,slot=0) -> success +14t [T 5.65 P 4.54 B 10.36]
t=1613 A1 process(input_slot=2,station=0) -> started +15t [T 5.26 P 3.91 B 10.18]
t=1622 A1 observe() -> ok +8t [T 5.07 P 3.60 B 10.09]
t=1643 A1 deposit(target=0,slot=0) -> success +21t [T 4.54 P 5.73 B 9.85]
t=1655 A0 process(input_slot=1,station=0) -> started +11t [T 4.26 P 5.26 B 9.72]
t=1670 A1 process(input_slot=3,station=0) -> started +14t [T 3.90 P 4.67 B 9.55]
t=1689 A0 observe() -> ok +18t [T 3.46 P 3.96 B 9.35]
t=1699 A0 deposit(target=0,slot=0) -> success +10t [T 3.20 P 3.53 B 11.23]
t=1711 A0 process(input_slot=2,station=0) -> started +11t [T 2.91 P 3.06 B 11.10]
t=1728 A1 observe() -> ok +16t [T 2.53 P 2.43 B 10.92]
t=1738 A1 deposit(target=0,slot=0) -> success +10t [T 2.26 P 4.99 B 10.80]
t=1747 A0 observe() -> ok +8t [T 2.07 P 4.68 B 10.71]
t=1758 A0 deposit(target=0,slot=0) -> success +11t [T 1.78 P 4.21 B 12.58]
t=1774 A0 move_to(target_zone=1) -> pending +15t [T 1.40 P 3.58 B 12.40]
t=1791 A0 observe() -> ok +16t [T 1.02 P 2.95 B 12.23]
t=1801 A0 gather(resource_node=7) -> started +10t [T 0.75 P 2.51 B 12.11]
t=1811 A0 gather(resource_node=7) -> started +9t STALE(ended,age=9) [T 0.51 P 2.12 B 12.00]
t=1835 A0 gather(resource_node=7) -> started +23t STALE(ended,age=23) [T 0.00 P 1.18 B 11.73]
t=1847 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 0.00 P 0.70 B 11.60]
t=1855 A0 observe() -> ok +7t [T 0.00 P 0.43 B 11.52]
t=1863 A0 observe() -> ok +8t [T 0.00 P 0.11 B 11.43]
t=1877 A0 process(input_slot=0,station=0) -> started +14t [T 0.00 P 0.00 B 11.27]
t=1886 A0 observe() -> ok +8t [T 0.00 P 0.00 B 11.18]
t=1898 A0 observe() -> ok +12t [T 0.00 P 0.00 B 11.05]
t=1916 A0 deposit(target=0,slot=0) -> success +18t [T 2.98 P 0.00 B 10.84]
t=1934 A0 process(input_slot=1,station=0) -> started +17t [T 2.54 P 0.00 B 10.64]
t=1949 A0 observe() -> ok +14t [T 2.21 P 0.00 B 10.48]
