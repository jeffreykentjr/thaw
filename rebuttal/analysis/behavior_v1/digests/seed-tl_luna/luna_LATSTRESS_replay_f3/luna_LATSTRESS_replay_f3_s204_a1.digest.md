## H. HEADER
t=0-1851 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s204_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=204
t=0-1851 outcome=loss survival=1851/3500 realized_gap=19.15 cv=0.54 turns: decision=128 dispatch=86 dispatch_all=87 observe=33 clock=0 get_rules=0 no_tool=0 fail=9
t=0-1851 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=21/21/21/21 cost_usd=0.213 censored=False infra_excluded=False
t=0-1851 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1851 digest_version=1.1 est_tokens=6167 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=349 10% T=17.6/30 P=14.3/30 B=16.1/30 I=100.0
t=698 20% T=9.2/30 P=0.5/30 B=20.3/30 I=100.0
t=1034 30% T=7.2/30 P=0.3/30 B=16.6/30 I=96.1
t=1389 40% T=4.7/30 P=0.0/30(OFF) B=12.7/30 I=55.3
t=1745 50% T=2.4/30 P=0.0/30(OFF) B=10.7/30 I=11.2
t=786 thermal first < 25% of max (7.14/30)
t=1233 thermal first < 10% of max (2.41/30)
t=525 power first < 25% of max (7.34/30)
t=641 power first < 10% of max (2.77/30)
t=1586-1598 thermal OFFLINE 12t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=1851 thermal OFFLINE until death/horizon | at onset: A0 Z0 noop, A1 Z0 process:started
t=714-738 power OFFLINE 24t | at onset: A0 Z0 process:success, A1 Z1 move
t=1053-1310 power OFFLINE 257t | at onset: A0 Z1 gather:started, A1 Z3 move
t=1389-1573 power OFFLINE 184t | at onset: A0 Z0 deposit, A1 Z1 gather:success
t=1661-1817 power OFFLINE 156t | at onset: A0 Z0 deposit:success, A1 Z0 deposit
t=714 integrity first < 100 (99.55)
t=1851 integrity floor 0.00
t=1851 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=31-553 A0.C1 Z0>Z1 19t | gather x2 node7x2 ore 10u | >Z0 22t | process x2 | deposit x2 thermal [T 14.3->18.9] | idle 469t in 8 spans (long: t=96-138,t=154-202,t=208-246,t=265-293,t=294-553) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=554-992 A0.C2 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 15t | process x4 | deposit x4 power [P 0.0->7.6] | idle 371t in 14 spans (long: t=565-590,t=668-697,t=703-737,t=849-992) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=993-1400 A0.C3 Z0>Z1 16t | gather x2 node7x2 ore 5u | >Z0 31t | process x2 | deposit x2 thermal [T 1.3->5.2] | idle 347t in 10 spans (long: t=1008-1033,t=1085-1181,t=1192-1277,t=1288-1327,t=1368-1400) | turns: 8 dispatch, 3 observe, 0 clock, 2 fail
t=1401-1851 A0.C4 Z0>Z1 20t | gather x2 node7x2 ore 5u | >Z0 20t | process x2 (1 stalls) | deposit x2 thermal [T 0.0->4.5] | idle 228t in 10 spans (long: t=1433-1462,t=1466-1491,t=1507-1535,t=1546-1585,t=1598-1631,t=1661-1689) | turns: 8 dispatch, 1 observe, 0 clock, 3 fail
t=0-1851 A0 SUMMARY cycles=4 slots/trip={2: 3, 4: 1} lane_mix={'thermal': 6, 'power': 4} mean_cycle=454t idle=1415t (76.4% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 8, 'gather': 10, 'process': 11, 'deposit': 14}
t=40-269 A1.C1 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 16.6->19.2] | idle 195t in 5 spans (long: t=77-114,t=126-175,t=181-223,t=224-269) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=270-567 A1.C2 Z0>Z1 24t | gather x4 node8x4 xeno 20u | >Z0 22t | process x4 | deposit x4 biofilter [B 15.3->22.2] | idle 221t in 15 spans (long: t=285-313,t=525-567) | turns: 14 dispatch, 5 observe, 0 clock, 1 fail
t=568-1008 A1.C3 Z0>Z1 23t | gather x2 node7x2 ore 5u | >Z0 15t | process x2 | deposit x2 thermal [T 3.3->8.6] | idle 387t in 8 spans (long: t=583-874,t=974-1008) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1009-1343 A1.C4 Z0>Z3 14t | gather x2 node10x2 cryo 5u | >Z0 16t | process x1 | deposit x1 power [P 0.0->3.0] | idle 290t in 7 spans (long: t=1020-1120,t=1163-1264,t=1310-1343) | turns: 6 dispatch, 2 observe, 0 clock, 1 fail
t=1344-1674 A1.C5 Z0>Z1 24t | gather x2 node8x2 xeno 10u | >Z0 14t | process x2 | deposit x1 power [P 0.0->3.0] deposit x1 biofilter [B 10.4->12.1] | idle 267t in 8 spans (long: t=1380-1420,t=1424-1477,t=1493-1523,t=1573-1618,t=1619-1674) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1675-1851 A1.C6 Z0>Z3 15t | gather x2 node10x2 cryo 10u | >Z0 11t | process x2 | deposit x1 power [P 0.0->3.0] | idle 108t in 7 spans (long: t=1770-1799) | turns: 7 dispatch, 3 observe, 0 clock, 2 fail
t=0-1851 A1 SUMMARY cycles=6 slots/trip={1: 1, 2: 4, 4: 1} lane_mix={'power': 5, 'biofilter': 6, 'thermal': 2} mean_cycle=301t idle=1468t (79.3% of survival; threshold 3t of loop 50t) turns={'observe': 18, 'move_to': 12, 'gather': 14, 'process': 13, 'deposit': 13}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=19 max=31 over 128 turns
t=0 E.2 STALE-basis dispatches: 35/95 dispatch turns (basis action already ended: 29; arrival bets while basis showed en route: 6; failed among stale: 6; basis age p50=16 max=56 ticks). Per-dispatch flags are in the step list.
t=370 E.3 A1 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=360); STALE basis t=360 showed gather in flight, ended ~t=363
t=714-738 E.4 integrity 100.0->96.1 over 2 steps (declining)
t=714 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z1 move
t=714 E.6 n_offline 0->1
t=738 E.7 power back ONLINE (offline since t=714)
t=738 E.8 n_offline 1->0
t=1053-1310 E.9 integrity 96.1->55.9 over 16 steps (declining)
t=1053 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 move
t=1053 E.11 n_offline 0->1
t=1233 E.12 compaction #1 tokens_before=121280 summary=ok
t=1277 E.13 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1194)
t=1298 E.14 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1265); STALE basis t=1265 showed process in flight, ended ~t=1275
t=1310 E.15 power back ONLINE (offline since t=1053)
t=1310 E.16 n_offline 1->0
t=1354 E.17 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1328); STALE basis t=1328 showed process in flight, ended ~t=1333
t=1389-1598 E.18 integrity 55.9->25.7 over 15 steps (declining)
t=1389 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z1 gather:success
t=1389 E.20 n_offline 0->1
t=1573 E.21 power back ONLINE (offline since t=1389)
t=1573 E.22 n_offline 1->0
t=1585 E.23 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1536); STALE basis t=1536 showed process in flight, ended ~t=1546
t=1586 E.24 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=1586 E.25 n_offline 0->1
t=1598 E.26 thermal back ONLINE (offline since t=1586)
t=1598 E.27 n_offline 1->0
t=1646 E.28 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1632); STALE basis t=1632 showed process in flight, ended ~t=1637
t=1661-1817 E.29 integrity 25.7->0.5 over 13 steps (declining)
t=1661 E.30 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 deposit
t=1661 E.31 n_offline 0->1
t=1689 E.32 A0 process(input_slot=2,station=0) -> failed_precondition [input slot does not contain a raw resource] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=1661)
t=1769 E.33 A1 process(input_slot=1,station=0) -> interrupted [target changed] | at Z0; inv [cryo5,cryo5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1757); STALE basis t=1757 showed process in flight, ended ~t=1767
t=1799 E.34 A1 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [cryo5,cryo5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1782)
t=1817 E.35 power back ONLINE (offline since t=1661)
t=1817 E.36 n_offline 1->0
t=1851 E.37 integrity 0.5->0.0 over 1 steps (declining)
t=1851 E.38 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z0 process:started
t=1852 E.39 terminal_state -> terminal_loss
t=1646-1851 TERMINAL SEGMENT (last 15 decision turns):
t=1646 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 1.80 P 0.05 B 11.82]
t=1660 A0 deposit(target=0,slot=0) -> success +13t [T 4.46 P 0.00 B 11.66]
t=1674 A1 move_to(target_zone=3) -> pending +13t [T 4.13 P 0.00 B 11.51]
t=1689 A0 process(input_slot=2,station=0) -> failed_precondition valid=false +14t [T 3.77 P 0.00 B 11.34]
t=1702 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 3.46 P 0.00 B 11.20]
t=1713 A1 observe() -> ok +10t [T 3.22 P 0.00 B 11.09]
t=1722 A1 gather(resource_node=10) -> started +9t [T 2.98 P 0.00 B 10.98]
t=1733 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 2.71 P 0.00 B 10.86]
t=1745 A1 observe() -> ok +11t [T 2.45 P 0.00 B 10.74]
t=1756 A1 process(input_slot=0,station=0) -> started +11t [T 2.16 P 0.00 B 10.60]
t=1769 A1 process(input_slot=1,station=0) -> interrupted +12t STALE(ended,age=12) [T 1.85 P 0.00 B 10.46]
t=1782 A1 observe() -> ok +12t [T 1.56 P 0.00 B 10.33]
t=1799 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t [T 1.13 P 0.00 B 10.13]
t=1816 A1 deposit(target=0,slot=3) -> success +16t [T 0.72 P 2.96 B 9.94]
t=1830 A1 process(input_slot=2,station=0) -> started +13t [T 0.38 P 2.41 B 9.79]
t=1674-1851 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1674 A1 move_to(target_zone=3) -> pending +13t [T 4.13 P 0.00 B 11.51]
t=1689 A0 process(input_slot=2,station=0) -> failed_precondition valid=false +14t [T 3.77 P 0.00 B 11.34]
t=1702 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 3.46 P 0.00 B 11.20]
t=1722 A1 gather(resource_node=10) -> started +9t [T 2.98 P 0.00 B 10.98]
t=1733 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 2.71 P 0.00 B 10.86]
t=1756 A1 process(input_slot=0,station=0) -> started +11t [T 2.16 P 0.00 B 10.60]
t=1769 A1 process(input_slot=1,station=0) -> interrupted +12t STALE(ended,age=12) [T 1.85 P 0.00 B 10.46]
t=1799 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t [T 1.13 P 0.00 B 10.13]
t=1816 A1 deposit(target=0,slot=3) -> success +16t [T 0.72 P 2.96 B 9.94]
t=1830 A1 process(input_slot=2,station=0) -> started +13t [T 0.38 P 2.41 B 9.79]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=350-700 dispatch=19 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:11
t=700-1050 dispatch=17 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1050-1400 dispatch=16 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:6 A1:7
t=1400-1750 dispatch=21 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:8 A1:10
t=1750-2100 dispatch=5 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A1:3
t=13-20 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1233 S.1 compaction #1 tokens_before=121280 checkpoint_tick=1194 summary=ok (2532 chars verbatim below)
t=1233 S.1 | Plan: Maintain all three subsystem buffers through repeated gather → return → process → deposit cycles. Prioritize the shortest runway, especially Power and Thermal, while keeping Biofilter supplied. Agents work in parallel on different resource lanes.
t=1233 S.1 | 
t=1233 S.1 | Map/resources learned:
t=1233 S.1 | - Outpost Z0; accessible resource zones include Z1 (GeothermalOre node 7, XenofloraSample node 8), Z2 (GeothermalOre node 9), Z3 (CryoCrystal node 10), and Z4 (CryoCrystal node 11). Z5/Z6 resources are thaw-gated at 0.50 and currently inaccessible.
t=1233 S.1 | - Z0–Z1 route R0 length 134.2; Z0–Z3 route R3 length 94.9. All routes currently traversable/frozen.
t=1233 S.1 | - Z1 nodes regenerate and remain plentiful. Node 7 ore quality ~0.7; node 8 xenoflora quality ~0.7. Z3 node 10 crystal quality ~0.9. Gather yields 5 raw units per successful gather, filling one inventory slot.
t=1233 S.1 | - Processing yields: 5 ore → 3 HeatCells, 5 crystal → 3 FuelRods, 5 xenoflora → 2 FilterCompounds at quality ~0.7–0.9.
t=1233 S.1 | 
t=1233 S.1 | Current state around tick 1194:
t=1233 S.1 | - Agent 0 is at Z0, processing two gathered GeothermalOre slots. Process is in flight with 4 ticks remaining; power is offline, so this process takes 10 ticks. After completion, process slot 1 and deposit both HeatCell outputs immediately.
t=1233 S.1 | - Agent 1 is at Z0, idle/moving finished, with no inventory. Previously gathered and deposited xenoflora and ore; role can next gather either ore from Z1 or crystal from Z3, but currently Thermal is more urgent.
t=1233 S.1 | - Base: integrity ~73.15; Thermal buffer ~3.34 (critical but online), Power buffer 0 and offline (health ~91), Biofilter ~14.82 (low but online). One offline subsystem causes ~0.15/tick integrity loss; prolonged delays have already cost integrity. Power recovery is the immediate priority, followed by Thermal.
t=1233 S.1 | 
t=1233 S.1 | Problems encountered:
t=1233 S.1 | - Inference latency advances many ticks; unnecessary observes and travel caused Power to empty and integrity to fall.
t=1233 S.1 | - Processing while Power offline doubles duration.
t=1233 S.1 | - Gathering with full inventory failed once; must return once slots are full.
t=1233 S.1 | - Deposit/process only when agent is in Z0; movement is automatic and should not be reissued mid-route.
t=1233 S.1 | 
t=1233 S.1 | Next actions:
t=1233 S.1 | 1. Let Agent 0’s current process finish; process its second ore slot and deposit both HeatCell outputs.
t=1233 S.1 | 2. Send Agent 1 to Z3 for CryoCrystal, gather 2–4 slots, return Z0, process while Power is offline, and deposit FuelRods to restore Power. Avoid lengthy detours.
t=1233 S.1 | 3. Once Power is restored, replenish Thermal with more ore and keep Biofilter above zero with periodic xenoflora runs from Z1.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=20 A1 observe() -> ok +7t [T 19.52 P 24.21 B 19.78]
t=30 A0 move_to(target_zone=1) -> pending +10t [T 19.26 P 23.78 B 19.66]
t=39 A1 move_to(target_zone=3) -> pending +8t [T 19.04 P 23.43 B 19.56]
t=50 A0 observe() -> ok +10t [T 18.80 P 23.03 B 19.45]
t=64 A0 gather(resource_node=7) -> started +14t [T 18.44 P 22.44 B 19.28]
t=73 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=33) [T 18.22 P 22.09 B 19.18]
t=83 A0 observe() -> ok +9t [T 18.01 P 21.73 B 19.08]
t=92 A0 gather(resource_node=7) -> started +9t [T 17.77 P 21.34 B 18.97]
t=103 A1 observe() -> ok +10t [T 17.53 P 20.95 B 18.86]
t=114 A1 move_to(target_zone=0) -> pending +11t [T 17.24 P 20.47 B 18.73]
t=126 A0 observe() -> ok +11t [T 16.98 P 20.04 B 18.61]
t=138 A0 move_to(target_zone=0) -> pending +12t [T 16.66 P 19.53 B 18.47]
t=161 A1 observe() -> ok +22t [T 16.14 P 18.66 B 18.22]
t=175 A1 process(input_slot=0,station=0) -> started +14t [T 15.78 P 18.07 B 18.06]
t=192 A0 observe() -> ok +16t [T 15.39 P 17.44 B 17.88]
t=202 A0 process(input_slot=0,station=0) -> started +10t [T 15.13 P 17.01 B 17.76]
t=214 A1 observe() -> ok +11t [T 14.86 P 16.58 B 17.64]
t=223 A1 deposit(target=0,slot=1) -> success +9t [T 14.62 P 19.18 B 17.53]
t=236 A0 observe() -> ok +12t [T 14.34 P 18.71 B 17.39]
t=246 A0 deposit(target=0,slot=2) -> success +10t [T 17.07 P 18.28 B 17.27]
t=259 A0 process(input_slot=1,station=0) -> started +12t [T 16.76 P 17.77 B 17.13]
t=269 A1 move_to(target_zone=1) -> pending +9t [T 16.52 P 17.37 B 17.02]
t=281 A0 observe() -> ok +11t [T 16.26 P 16.94 B 16.90]
t=293 A0 deposit(target=0,slot=0) -> success +12t [T 18.94 P 16.43 B 16.75]
t=313 A1 gather(resource_node=8) -> started +19t STALE(arrival_bet,age=43) [T 18.46 P 15.64 B 16.53]
t=324 A1 observe() -> ok +10t [T 18.22 P 15.25 B 16.42]
t=333 A1 gather(resource_node=8) -> started +9t [T 17.98 P 14.85 B 16.31]
t=348 A1 gather(resource_node=8) -> started +14t STALE(ended,age=14) [T 17.62 P 14.26 B 16.15]
t=359 A1 gather(resource_node=8) -> started +10t STALE(ended,age=10) [T 17.36 P 13.83 B 16.03]
t=370 A1 gather(resource_node=8) -> failed_precondition valid=false +10t STALE(ended,age=10) [T 17.10 P 13.40 B 15.90]
t=379 A1 move_to(target_zone=0) -> pending +8t [T 16.88 P 13.04 B 15.80]
t=391 A1 observe() -> ok +11t [T 16.62 P 12.61 B 15.68]
t=402 A1 observe() -> ok +11t [T 16.35 P 12.18 B 15.56]
t=414 A1 process(input_slot=0,station=0) -> started +12t [T 16.04 P 11.67 B 15.42]
t=425 A1 observe() -> ok +10t [T 15.80 P 11.27 B 15.31]
t=433 A1 deposit(target=0,slot=0) -> success +8t [T 15.58 P 10.92 B 17.21]
t=445 A1 process(input_slot=1,station=0) -> started +11t [T 15.30 P 10.45 B 17.08]
t=456 A1 process(input_slot=2,station=0) -> started +10t STALE(ended,age=10) [T 15.03 P 10.01 B 16.95]
t=470 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 14.70 P 9.46 B 18.80]
t=484 A1 deposit(target=0,slot=1) -> success +13t [T 14.36 P 8.91 B 20.65]
t=497 A1 process(input_slot=3,station=0) -> started +12t [T 14.05 P 8.40 B 20.50]
t=513 A1 observe() -> ok +15t [T 13.69 P 7.81 B 20.34]
t=524 A1 deposit(target=0,slot=0) -> success +11t [T 13.40 P 7.34 B 22.20]
t=553 A0 move_to(target_zone=3) -> pending +28t [T 12.70 P 6.19 B 21.88]
t=567 A1 move_to(target_zone=1) -> pending +13t [T 12.37 P 5.64 B 21.73]
t=580 A0 observe() -> ok +12t [T 12.08 P 5.17 B 21.60]
t=590 A0 gather(resource_node=10) -> started +10t [T 11.82 P 4.74 B 21.48]
t=611 A0 gather(resource_node=10) -> started +20t STALE(ended,age=20) [T 11.31 P 3.91 B 21.24]
t=624 A0 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 11.00 P 3.40 B 21.10]
t=640 A0 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 10.62 P 2.77 B 20.92]
t=656 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 10.23 P 2.14 B 20.75]
t=672 A0 observe() -> ok +15t [T 9.87 P 1.55 B 20.58]
t=697 A0 process(input_slot=0,station=0) -> started +25t [T 9.25 P 0.53 B 20.29]
t=714 A0 observe() -> ok +16t [T 8.86 P 0.00 B 20.12]
t=737 A0 deposit(target=0,slot=0) -> success +23t [T 8.29 P 2.96 B 19.85]
t=751 A0 process(input_slot=1,station=0) -> started +13t [T 7.95 P 2.41 B 19.70]
t=769 A0 process(input_slot=2,station=0) -> started +17t STALE(ended,age=17) [T 7.52 P 1.70 B 19.50]
t=785 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=15) [T 7.14 P 4.07 B 19.32]
t=801 A0 deposit(target=0,slot=1) -> success +15t [T 6.75 P 6.44 B 19.15]
t=822 A0 process(input_slot=3,station=0) -> started +20t [T 6.25 P 5.62 B 18.91]
t=839 A0 observe() -> ok +16t [T 5.86 P 4.99 B 18.74]
t=848 A0 deposit(target=0,slot=0) -> success +9t [T 5.62 P 7.59 B 18.63]
t=861 A1 observe() -> ok +12t [T 5.34 P 7.12 B 18.49]
t=874 A1 gather(resource_node=7) -> started +13t [T 5.00 P 6.57 B 18.34]
t=891 A1 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 4.59 P 5.90 B 18.15]
t=905 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 4.26 P 5.35 B 18.00]
t=921 A1 observe() -> ok +15t [T 3.90 P 4.76 B 17.83]
t=933 A1 process(input_slot=0,station=0) -> started +12t [T 3.58 P 4.25 B 17.69]
t=944 A1 process(input_slot=1,station=0) -> started +10t STALE(ended,age=10) [T 3.32 P 3.81 B 17.57]
t=958 A1 deposit(target=0,slot=2) -> success +13t STALE(ended,age=13) [T 5.98 P 3.26 B 17.41]
t=973 A1 deposit(target=0,slot=0) -> success +14t [T 8.62 P 2.67 B 17.25]
t=992 A0 move_to(target_zone=1) -> pending +18t [T 8.17 P 1.92 B 17.04]
t=1008 A1 move_to(target_zone=3) -> pending +15t [T 7.78 P 1.29 B 16.86]
t=1023 A0 observe() -> ok +14t [T 7.45 P 0.74 B 16.71]
t=1033 A0 gather(resource_node=7) -> started +10t [T 7.18 P 0.31 B 16.58]
t=1052 A0 gather(resource_node=7) -> started +18t STALE(ended,age=18) [T 6.73 P 0.00 B 16.38]
t=1069 A0 move_to(target_zone=0) -> pending +16t STALE(ended,age=16) [T 6.32 P 0.00 B 16.19]
t=1101 A1 observe() -> ok +31t [T 5.58 P 0.00 B 15.85]
t=1120 A1 gather(resource_node=10) -> started +19t [T 5.10 P 0.00 B 15.62]
t=1136 A1 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 4.71 P 0.00 B 15.45]
t=1151 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=14) [T 4.35 P 0.00 B 15.28]
t=1168 A0 observe() -> ok +16t [T 3.97 P 0.00 B 15.11]
t=1181 A0 process(input_slot=0,station=0) -> started +13t [T 3.63 P 0.00 B 14.95]
t=1194 A0 observe() -> ok +12t [T 3.34 P 0.00 B 14.82]
t=1251 A1 observe() -> ok +18t [T 1.98 P 0.00 B 14.19]
t=1264 A1 process(input_slot=0,station=0) -> started +13t [T 1.64 P 0.00 B 14.03]
t=1277 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +12t [T 1.33 P 0.00 B 13.89]
t=1287 A0 deposit(target=0,slot=2) -> success +9t [T 4.09 P 0.00 B 13.78]
t=1298 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=33) [T 3.82 P 0.00 B 13.66]
t=1309 A1 deposit(target=0,slot=2) -> success +10t [T 3.56 P 2.96 B 13.54]
t=1327 A0 process(input_slot=1,station=0) -> started +17t [T 3.13 P 2.25 B 13.34]
t=1343 A1 move_to(target_zone=1) -> pending +15t [T 2.74 P 1.62 B 13.16]
t=1354 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=26) [T 2.48 P 1.19 B 13.04]
t=1367 A0 deposit(target=0,slot=0) -> success +12t [T 5.17 P 0.68 B 12.90]
t=1376 A1 gather(resource_node=8) -> started +8t STALE(arrival_bet,age=32) [T 4.95 P 0.32 B 12.80]
t=1389 A1 observe() -> ok +12t [T 4.66 P 0.00 B 12.67]
t=1400 A0 move_to(target_zone=1) -> pending +11t [T 4.38 P 0.00 B 12.53]
t=1420 A1 gather(resource_node=8) -> started +19t [T 3.90 P 0.00 B 12.31]
t=1429 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=28) [T 3.68 P 0.00 B 12.21]
t=1445 A0 observe() -> ok +15t [T 3.32 P 0.00 B 12.05]
t=1462 A0 gather(resource_node=7) -> started +17t [T 2.89 P 0.00 B 11.85]
t=1477 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=56) [T 2.53 P 0.00 B 11.68]
t=1491 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=28) [T 2.19 P 0.00 B 11.53]
t=1512 A1 observe() -> ok +20t [T 1.71 P 0.00 B 11.31]
t=1523 A1 process(input_slot=1,station=0) -> started +11t [T 1.42 P 0.00 B 11.18]
t=1535 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=43) [T 1.14 P 0.00 B 11.04]
t=1549 A1 process(input_slot=0,station=0) -> started +13t STALE(ended,age=25) [T 0.80 P 0.00 B 10.89]
t=1572 A1 deposit(target=0,slot=3) -> success +22t STALE(ended,age=22) [T 0.25 P 2.96 B 10.63]
t=1585 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=49) [T 0.00 P 2.45 B 10.49]
t=1597 A0 deposit(target=0,slot=2) -> success +11t [T 2.98 P 1.98 B 10.36]
t=1618 A1 deposit(target=0,slot=1) -> success +20t [T 2.47 P 1.15 B 12.13]
t=1631 A0 process(input_slot=1,station=0) -> started +12t [T 2.16 P 0.64 B 11.98]
t=1646 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 1.80 P 0.05 B 11.82]
t=1660 A0 deposit(target=0,slot=0) -> success +13t [T 4.46 P 0.00 B 11.66]
t=1674 A1 move_to(target_zone=3) -> pending +13t [T 4.13 P 0.00 B 11.51]
t=1689 A0 process(input_slot=2,station=0) -> failed_precondition valid=false +14t [T 3.77 P 0.00 B 11.34]
t=1702 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 3.46 P 0.00 B 11.20]
t=1713 A1 observe() -> ok +10t [T 3.22 P 0.00 B 11.09]
t=1722 A1 gather(resource_node=10) -> started +9t [T 2.98 P 0.00 B 10.98]
t=1733 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 2.71 P 0.00 B 10.86]
t=1745 A1 observe() -> ok +11t [T 2.45 P 0.00 B 10.74]
t=1756 A1 process(input_slot=0,station=0) -> started +11t [T 2.16 P 0.00 B 10.60]
t=1769 A1 process(input_slot=1,station=0) -> interrupted +12t STALE(ended,age=12) [T 1.85 P 0.00 B 10.46]
t=1782 A1 observe() -> ok +12t [T 1.56 P 0.00 B 10.33]
t=1799 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +17t [T 1.13 P 0.00 B 10.13]
t=1816 A1 deposit(target=0,slot=3) -> success +16t [T 0.72 P 2.96 B 9.94]
t=1830 A1 process(input_slot=2,station=0) -> started +13t [T 0.38 P 2.41 B 9.79]
