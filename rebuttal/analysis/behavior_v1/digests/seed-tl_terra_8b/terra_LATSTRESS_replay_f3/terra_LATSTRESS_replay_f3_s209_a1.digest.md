## H. HEADER
t=0-2299 unit_id=seed-tl_terra_8b/terra_LATSTRESS_replay_f3/s209_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=209
t=0-2299 outcome=loss survival=2299/3500 realized_gap=16.24 cv=0.43 turns: decision=156 dispatch=135 dispatch_all=135 observe=16 clock=0 get_rules=0 no_tool=0 fail=5
t=0-2299 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=29/32/32/32 cost_usd=2.817 censored=False infra_excluded=False
t=0-2299 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2299 digest_version=1.1 est_tokens=7413 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=339 10% T=20.9/30 P=14.7/30 B=16.3/30 I=100.0
t=689 20% T=15.5/30 P=9.9/30 B=18.4/30 I=100.0
t=1041 30% T=7.0/30 P=8.0/30 B=16.5/30 I=100.0
t=1393 40% T=7.6/30 P=0.0/30(OFF) B=14.6/30 I=77.6
t=1747 50% T=2.6/30 P=1.5/30 B=12.7/30 I=49.6
t=2084 60% T=0.6/30 P=2.7/30 B=9.0/30 I=28.6
t=1026 thermal first < 25% of max (7.38/30)
t=1592 thermal first < 10% of max (2.79/30)
t=754 power first < 25% of max (7.32/30)
t=865 power first < 10% of max (2.95/30)
t=2229 biofilter first < 25% of max (7.39/30)
t=1709-1733 thermal OFFLINE 24t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=2115-2149 thermal OFFLINE 34t | at onset: A0 Z3 move, A1 Z0 process:started
t=2275-2299 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z0 move
t=1290-1411 power OFFLINE 121t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=1501-1552 power OFFLINE 51t | at onset: A0 Z0 move, A1 Z0 deposit:success
t=1636-1709 power OFFLINE 73t | at onset: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1797-1925 power OFFLINE 128t | at onset: A0 Z3 gather:started, A1 Z0 deposit
t=2166-2275 power OFFLINE 109t | at onset: A0 Z3 gather:started, A1 Z0 deposit
t=1290 integrity first < 100 (93.10)
t=2299 integrity floor 0.00
t=2299 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=35-351 A0.C1 Z0>Z1 22t | gather x4 node7x4 ore 20u | >Z0 20t | process x3 | deposit x3 thermal [T 14.6->20.9] | idle 246t in 14 spans (long: t=190-216,t=306-338) | turns: 12 dispatch, 2 observe, 0 clock, 2 fail
t=352-675 A0.C2 Z0>Z1 24t | gather x3 node8x3 xeno 15u | >Z0 15t | process x4 | deposit x3 biofilter [B 14.5->19.3] deposit x1 thermal [T 13.4->16.1] | idle 252t in 13 spans (long: t=390-417,t=444-472,t=633-660) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=676-1012 A0.C3 Z0>Z3 13t | gather x3 node10x3 cryo 10u | >Z0 12t | process x3 | deposit x3 power [P 2.4->9.8] | idle 280t in 11 spans (long: t=707-753,t=757-788,t=792-822,t=834-864,t=870-896,t=918-952) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1013-1224 A0.C4 Z0>Z1 28t | gather x2 node8x2 xeno 5u | >Z0 17t | process x1 | deposit x1 biofilter [B 15.0->16.7] | idle 165t in 6 spans (long: t=1072-1105,t=1150-1200) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=1225-1429 A0.C5 Z0>Z3 73t | gather x1 node10 cryo 5u | >Z0 21t | process x1 | deposit x1 power [P 0.0->3.0] | idle 165t in 5 spans (long: t=1236-1306,t=1310-1345) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1430-1580 A0.C6 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 111t in 5 spans (long: t=1455-1481,t=1522-1551,t=1552-1580) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=1581-1758 A0.C7 Z0>Z3 11t | gather x1 node10 cryo 5u | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 138t in 5 spans (long: t=1657-1708,t=1709-1758) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=1759-2101 A0.C8 Z0>Z3 20t | gather x3 node10x3 cryo 15u | >Z0 15t | process x3 | deposit x3 power [P 0.0->4.2] | idle 281t in 11 spans (long: t=1770-1796,t=1800-1832,t=1925-1957,t=1963-1989,t=2010-2046,t=2047-2101) | turns: 11 dispatch, 1 observe, 0 clock, 0 fail
t=2102-2299 A0.C9 Z0>Z3 13t | gather x3 node10x3 cryo 15u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 126t in 6 spans (long: t=2130-2165) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=0-2299 A0 SUMMARY cycles=9 slots/trip={1: 3, 2: 1, 3: 4, 4: 1} lane_mix={'thermal': 4, 'biofilter': 5, 'power': 12} mean_cycle=251t idle=1764t (76.7% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 18, 'gather': 22, 'process': 18, 'deposit': 19}
t=43-487 A1.C1 Z0>Z3 14t | gather x4 node10x4 cryo 20u | >Z0 10t | process x4 | deposit x4 power [P 15.1->19.0] | idle 376t in 15 spans (long: t=150-183,t=232-264,t=265-310,t=316-362,t=457-487) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=488-771 A1.C2 Z0>Z1 33t | gather x2 node8x2 xeno 5u | >Z0 28t | process x1 | deposit x1 biofilter [B 18.1->19.9] | idle 236t in 7 spans (long: t=503-560,t=564-598,t=602-647,t=663-688,t=730-771) | turns: 6 dispatch, 0 observe, 0 clock, 1 fail
t=772-981 A1.C3 Z0>Z3 17t | gather x1 node10 cryo 5u | >Z0 30t | process x1 | deposit x1 power [P 3.5->6.0] | idle 174t in 6 spans (long: t=846-878,t=884-926,t=939-981) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=982-1530 A1.C4 Z0>Z1 15t | gather x3 node7x3 ore 15u | >Z0 22t | process x4 | deposit x3 thermal [T 4.2->7.6] deposit x1 biofilter [B 13.6->15.4] | idle 467t in 13 spans (long: t=997-1025,t=1029-1055,t=1087-1122,t=1176-1297,t=1308-1333,t=1365-1392,t=1393-1440,t=1446-1500,t=1501-1530) | turns: 13 dispatch, 3 observe, 0 clock, 0 fail
t=1531-1871 A1.C5 Z0>Z1 21t | gather x3 node7x3 ore 10u | >Z0 25t | process x3 | deposit x2 thermal [T 0.0->4.9] | idle 267t in 10 spans (long: t=1651-1677,t=1688-1732,t=1752-1778,t=1779-1816,t=1827-1871) | turns: 10 dispatch, 2 observe, 0 clock, 0 fail
t=1872-2022 A1.C6 Z0>Z1 19t | ABORTED no gather | >Z0 17t | deposit x1 thermal [T 0.6->3.2] | idle 102t in 2 spans (long: t=1887-1940,t=1973-2022) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=2023-2180 A1.C7 Z0>Z1 24t | gather x1 node7 ore | >Z0 18t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 115t in 5 spans (long: t=2038-2063,t=2120-2148,t=2149-2180) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2181-2299 A1.C8 Z0>Z1 29t | gather x1 node7 ore | >Z0 15t | process x1 | idle 76t in 3 spans (long: t=2196-2228,t=2232-2259) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-2299 A1 SUMMARY cycles=8 slots/trip={0: 1, 1: 3, 2: 1, 3: 2, 4: 1} lane_mix={'power': 5, 'biofilter': 2, 'thermal': 8} mean_cycle=281t idle=1813t (78.9% of survival; threshold 3t of loop 50t) turns={'observe': 7, 'move_to': 16, 'gather': 16, 'process': 15, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=18 max=29 over 156 turns
t=0 E.2 STALE-basis dispatches: 89/140 dispatch turns (basis action already ended: 59; arrival bets while basis showed en route: 30; failed among stale: 5; basis age p50=31 max=81 ticks). Per-dispatch flags are in the step list.
t=160 E.3 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=135); STALE basis t=135 showed gather in flight, ended ~t=138
t=183 E.4 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=147); STALE basis t=147 showed gather in flight, ended ~t=150
t=276 E.5 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=252); STALE basis t=252 showed process in flight, ended ~t=257
t=717 E.6 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [xeno5,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=689); STALE basis t=689 showed process in flight, ended ~t=694
t=926 E.7 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,xeno5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=879); STALE basis t=879 showed process in flight, ended ~t=884
t=1290-1411 E.8 integrity 100.0->75.1 over 13 steps (declining)
t=1290 E.9 compaction #1 tokens_before=121342 summary=ok
t=1290 E.10 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=1298 E.11 n_offline 0->1
t=1411 E.12 power back ONLINE (offline since t=1290)
t=1411 E.13 n_offline 1->0
t=1501-1552 E.14 integrity 75.1->65.3 over 5 steps (declining)
t=1501 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=1501 E.16 n_offline 0->1
t=1552 E.17 power back ONLINE (offline since t=1501)
t=1552 E.18 n_offline 1->0
t=1636-1733 E.19 integrity 65.3->49.6 over 8 steps (declining)
t=1636 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R0>Z0@0.07 move:pending
t=1636 E.21 n_offline 0->1
t=1709 E.22 power back ONLINE (offline since t=1636)
t=1709 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=1733 E.24 thermal back ONLINE (offline since t=1709)
t=1733 E.25 n_offline 1->0
t=1797-1925 E.26 integrity 49.6->28.6 over 9 steps (declining)
t=1797 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 deposit
t=1797 E.28 n_offline 0->1
t=1925 E.29 power back ONLINE (offline since t=1797)
t=1925 E.30 n_offline 1->0
t=2115-2299 E.31 integrity 28.6->0.0 over 14 steps (declining)
t=2115 E.32 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 Z0 process:started
t=2115 E.33 n_offline 0->1
t=2149 E.34 thermal back ONLINE (offline since t=2115)
t=2149 E.35 n_offline 1->0
t=2166 E.36 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z0 deposit
t=2166 E.37 n_offline 0->1
t=2275 E.38 power back ONLINE (offline since t=2166)
t=2275 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 move
t=2302 E.40 terminal_state -> terminal_loss
t=2083-2299 TERMINAL SEGMENT (last 15 decision turns):
t=2083 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 0.55 P 2.70 B 8.99]
t=2101 A0 move_to(target_zone=3) -> pending +17t [T 0.12 P 1.99 B 8.79]
t=2114 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=30) [T 0.00 P 1.48 B 8.65]
t=2126 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 0.00 P 1.01 B 8.52]
t=2138 A1 observe() -> ok +11t [T 0.00 P 0.58 B 8.40]
t=2148 A1 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.14 B 8.28]
t=2165 A0 gather(resource_node=10) -> started +16t STALE(ended,age=38) [T 2.57 P 0.00 B 8.09]
t=2180 A1 move_to(target_zone=1) -> pending +14t [T 2.21 P 0.00 B 7.92]
t=2193 A0 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 1.90 P 0.00 B 7.78]
t=2209 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 1.51 P 0.00 B 7.60]
t=2228 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=47) [T 1.06 P 0.00 B 7.39]
t=2243 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=33) [T 0.70 P 0.00 B 7.23]
t=2259 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 0.31 P 0.00 B 7.05]
t=2274 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=30) [T 0.00 P 2.96 B 6.88]
t=2292 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=32) [T 0.00 P 2.25 B 6.69]
t=2148-2299 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2148 A1 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.14 B 8.28]
t=2165 A0 gather(resource_node=10) -> started +16t STALE(ended,age=38) [T 2.57 P 0.00 B 8.09]
t=2180 A1 move_to(target_zone=1) -> pending +14t [T 2.21 P 0.00 B 7.92]
t=2193 A0 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 1.90 P 0.00 B 7.78]
t=2209 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 1.51 P 0.00 B 7.60]
t=2228 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=47) [T 1.06 P 0.00 B 7.39]
t=2243 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=33) [T 0.70 P 0.00 B 7.23]
t=2259 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 0.31 P 0.00 B 7.05]
t=2274 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=30) [T 0.00 P 2.96 B 6.88]
t=2292 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=32) [T 0.00 P 2.25 B 6.69]

## C. CONTROLLER TURN USE
t=0-350 dispatch=24 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:12 A1:9
t=350-700 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:10
t=700-1050 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:12 A1:8
t=1050-1400 dispatch=17 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=1400-1750 dispatch=21 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=1750-2100 dispatch=19 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:8
t=2100-2450 dispatch=13 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=14-22 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1290 S.1 compaction #1 tokens_before=121342 checkpoint_tick=1225 summary=ok (2369 chars verbatim below)
t=1290 S.1 | We must maintain all three buffers through 3500 ticks. Current strategy: parallel resource loops, prioritizing shortest runway. Resources:
t=1290 S.1 | - Z1: node 7 GeothermalOre (quality ~0.7), node 8 Xenoflora (quality ~0.7); route Z0–Z1 takes ~15 ticks.
t=1290 S.1 | - Z3: node 10 CryoCrystal (quality ~0.9); route Z0–Z3 takes ~11 ticks.
t=1290 S.1 | - Processing station is ID 0 at outpost Z0. Outputs often occupy the first empty inventory slot, not necessarily the input slot; always inspect/observe or use depositable slots. Ore 5q at .7 yields 3 HeatCell; crystal 5q at .9 yields 3 FuelRod; xenoflora 5q at .7 yields 2 FilterCompound.
t=1290 S.1 | - Node supplies regenerate; harvesting has noticeably depleted Z1 ore/xeno and Z3 crystal but all remain ample.
t=1290 S.1 | 
t=1290 S.1 | Current state at last action around tick 1225:
t=1290 S.1 | - Base: integrity 100; Thermal buf ~5.60 (critical), Power buf ~0.78 (about to go offline), Biofilter ~16.48. All still operational at last read, but power will empty within roughly 20 ticks.
t=1290 S.1 | - Agent 0 is ON route Z0→Z3, first edge R3 committed, carrying one XenofloraSample in slot 1. Commanded destination Z3. It was sent urgently to gather CryoCrystal because power is critical.
t=1290 S.1 | - Agent 1 is in Z0, full energy, inventory: Xenoflora slot 1 plus GeothermalOre slots 2 and 3 (slot 0 had just been processed/deposited as heat). It should process remaining ore for thermal and perhaps xenoflora while Agent 0 runs the power lane.
t=1290 S.1 | 
t=1290 S.1 | Immediate plan:
t=1290 S.1 | 1. Let Agent 0 arrive Z3 (~10 more ticks), gather CryoCrystal node 10 once, then immediately return Z0 rather than filling all slots; power likely becomes offline before return. Power offline doubles processing to 10 ticks, but a single 3-FuelRod deposit restores it if health has not decayed too far. Gather more crystals only if runway permits.
t=1290 S.1 | 2. Agent 1 process ore slots 2/3 and deposit HeatCells to prevent thermal depletion. Since power may be offline, each process takes 10 ticks. Deposit goods immediately.
t=1290 S.1 | 3. Once power restored, Agent 0/1 process remaining crystals rapidly, refill power toward 20+. Then resume balanced loops: one agent Z3 crystals, one Z1 alternating ore/xeno.
t=1290 S.1 | 4. Watch for power crossing zero: integrity drain begins with any offline subsystem, but one offline is survivable briefly. Avoid a second outage, especially thermal.
t=1290 S.1 | 5. No fauna, leviathans, flooding, thaw, or corruption encountered so far; all zones still thaw 0.00.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=22 A1 observe() -> ok +8t [T 19.47 P 24.13 B 19.76]
t=34 A0 move_to(target_zone=1) -> pending +12t [T 19.16 P 23.62 B 19.61]
t=42 A1 move_to(target_zone=3) -> pending +7t [T 18.97 P 23.31 B 19.53]
t=57 A0 observe() -> ok +14t [T 18.63 P 22.76 B 19.37]
t=70 A0 gather(resource_node=7) -> started +13t [T 18.30 P 22.21 B 19.22]
t=78 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=35) [T 18.10 P 21.89 B 19.13]
t=91 A0 gather(resource_node=7) -> started +12t STALE(ended,age=20) [T 17.79 P 21.38 B 18.98]
t=101 A1 gather(resource_node=10) -> started +9t STALE(ended,age=22) [T 17.55 P 20.99 B 18.87]
t=112 A0 gather(resource_node=7) -> started +10t STALE(ended,age=20) [T 17.29 P 20.55 B 18.75]
t=121 A1 gather(resource_node=10) -> started +8t STALE(ended,age=19) [T 17.07 P 20.20 B 18.65]
t=134 A0 gather(resource_node=7) -> started +12t STALE(ended,age=21) [T 16.76 P 19.69 B 18.51]
t=146 A1 gather(resource_node=10) -> started +11t STALE(ended,age=24) [T 16.47 P 19.21 B 18.38]
t=160 A0 gather(resource_node=7) -> failed_precondition valid=false +13t STALE(ended,age=25) [T 16.14 P 18.66 B 18.22]
t=174 A0 move_to(target_zone=0) -> pending +13t [T 15.80 P 18.11 B 18.07]
t=183 A1 gather(resource_node=10) -> failed_precondition valid=false +8t STALE(ended,age=36) [T 15.58 P 17.76 B 17.97]
t=194 A1 move_to(target_zone=0) -> pending +10t [T 15.32 P 17.32 B 17.85]
t=205 A0 observe() -> ok +10t [T 15.08 P 16.93 B 17.74]
t=216 A0 process(input_slot=0,station=0) -> started +11t [T 14.79 P 16.46 B 17.60]
t=226 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=31) [T 14.55 P 16.07 B 17.49]
t=236 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 17.31 P 15.67 B 17.38]
t=251 A0 process(input_slot=1,station=0) -> started +14t [T 16.95 P 15.08 B 17.22]
t=264 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=37) [T 16.64 P 17.57 B 17.07]
t=276 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +11t STALE(ended,age=24) [T 16.35 P 17.10 B 16.94]
t=289 A0 deposit(target=0,slot=0) -> success +12t [T 19.04 P 16.59 B 16.80]
t=300 A0 process(input_slot=2,station=0) -> started +10t [T 18.78 P 16.15 B 16.68]
t=310 A1 process(input_slot=1,station=0) -> started +9t [T 18.54 P 15.76 B 16.57]
t=338 A0 deposit(target=0,slot=0) -> success +27t STALE(ended,age=37) [T 20.86 P 14.66 B 16.26]
t=351 A0 move_to(target_zone=1) -> pending +12t [T 20.55 P 14.15 B 16.11]
t=362 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=51) [T 20.29 P 16.71 B 15.99]
t=375 A1 process(input_slot=2,station=0) -> started +12t [T 19.98 P 16.20 B 15.85]
t=386 A0 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=34) [T 19.71 P 15.77 B 15.73]
t=404 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=28) [T 19.28 P 18.06 B 15.53]
t=417 A0 gather(resource_node=8) -> started +12t STALE(ended,age=30) [T 18.97 P 17.55 B 15.39]
t=428 A1 process(input_slot=3,station=0) -> started +10t [T 18.70 P 17.11 B 15.26]
t=440 A0 gather(resource_node=8) -> started +11t STALE(ended,age=22) [T 18.42 P 16.64 B 15.13]
t=456 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=27) [T 18.03 P 19.01 B 14.95]
t=472 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=31) [T 17.65 P 18.38 B 14.78]
t=487 A1 move_to(target_zone=1) -> pending +14t [T 17.29 P 17.79 B 14.61]
t=500 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 16.98 P 17.28 B 14.47]
t=520 A0 deposit(target=0,slot=0) -> success +19t STALE(ended,age=19) [T 16.50 P 16.49 B 16.25]
t=543 A0 process(input_slot=1,station=0) -> started +22t [T 15.94 P 15.59 B 15.99]
t=560 A1 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=72) [T 15.54 P 14.92 B 15.81]
t=573 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=29) [T 15.22 P 14.41 B 17.66]
t=585 A0 process(input_slot=2,station=0) -> started +11t [T 14.94 P 13.94 B 17.53]
t=598 A1 gather(resource_node=8) -> started +12t STALE(ended,age=37) [T 14.62 P 13.42 B 17.39]
t=610 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 14.34 P 12.95 B 19.25]
t=627 A0 process(input_slot=3,station=0) -> started +16t [T 13.93 P 12.28 B 19.07]
t=647 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=48) [T 13.45 P 11.49 B 18.85]
t=660 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=32) [T 16.14 P 10.98 B 18.70]
t=675 A0 move_to(target_zone=3) -> pending +14t [T 15.78 P 10.39 B 18.54]
t=688 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=40) [T 15.46 P 9.88 B 18.39]
t=703 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=27) [T 15.10 P 9.29 B 18.23]
t=717 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=28) [T 14.77 P 8.74 B 18.07]
t=729 A1 deposit(target=0,slot=2) -> success +11t [T 14.48 P 8.27 B 19.94]
t=753 A0 gather(resource_node=10) -> started +23t STALE(ended,age=49) [T 13.90 P 7.32 B 19.68]
t=771 A1 move_to(target_zone=3) -> pending +17t [T 13.47 P 6.61 B 19.48]
t=788 A0 gather(resource_node=10) -> started +16t STALE(ended,age=34) [T 13.06 P 5.94 B 19.29]
t=807 A1 gather(resource_node=10) -> started +18t STALE(arrival_bet,age=35) [T 12.61 P 5.20 B 19.08]
t=822 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=33) [T 12.25 P 4.61 B 18.91]
t=834 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=26) [T 11.96 P 4.13 B 18.78]
t=864 A0 process(input_slot=0,station=0) -> started +29t STALE(arrival_bet,age=41) [T 11.24 P 2.95 B 18.45]
t=878 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=43) [T 10.90 P 2.40 B 18.30]
t=896 A0 deposit(target=0,slot=3) -> success +17t STALE(ended,age=31) [T 10.47 P 4.69 B 18.10]
t=912 A0 process(input_slot=1,station=0) -> started +15t [T 10.09 P 4.06 B 17.92]
t=926 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +13t STALE(ended,age=47) [T 9.75 P 3.51 B 17.77]
t=938 A1 deposit(target=0,slot=2) -> success +11t [T 9.46 P 6.04 B 17.63]
t=952 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=39) [T 9.13 P 8.49 B 17.48]
t=966 A0 process(input_slot=2,station=0) -> started +13t [T 8.79 P 7.94 B 17.32]
t=981 A1 move_to(target_zone=1) -> pending +14t [T 8.43 P 7.35 B 17.16]
t=996 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=29) [T 8.07 P 9.76 B 16.99]
t=1012 A0 move_to(target_zone=1) -> pending +15t [T 7.69 P 9.13 B 16.82]
t=1025 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=43) [T 7.38 P 8.62 B 16.67]
t=1040 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=27) [T 7.02 P 8.03 B 16.51]
t=1055 A1 gather(resource_node=7) -> started +14t STALE(ended,age=29) [T 6.66 P 7.44 B 16.34]
t=1068 A0 gather(resource_node=8) -> started +12t STALE(ended,age=27) [T 6.34 P 6.92 B 16.20]
t=1083 A1 gather(resource_node=7) -> started +14t STALE(ended,age=27) [T 5.98 P 6.33 B 16.03]
t=1105 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=36) [T 5.46 P 5.47 B 15.79]
t=1122 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=38) [T 5.05 P 4.80 B 15.60]
t=1144 A0 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=38) [T 4.52 P 3.93 B 15.36]
t=1157 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=34) [T 4.21 P 3.42 B 15.22]
t=1175 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=17) [T 6.78 P 2.71 B 15.02]
t=1200 A0 deposit(target=0,slot=2) -> success +24t STALE(ended,age=55) [T 6.18 P 1.73 B 16.74]
t=1224 A0 move_to(target_zone=3) -> pending +23t [T 5.60 P 0.78 B 16.48]
t=1297 A1 process(input_slot=2,station=0) -> started +7t [T 3.85 P 0.00 B 15.67]
t=1306 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=81) [T 3.63 P 0.00 B 15.57]
t=1324 A1 observe() -> ok +17t [T 3.22 P 0.00 B 15.38]
t=1333 A1 deposit(target=0,slot=0) -> success +9t [T 5.98 P 0.00 B 15.27]
t=1345 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=38) [T 5.70 P 0.00 B 15.14]
t=1354 A1 process(input_slot=3,station=0) -> started +8t [T 5.48 P 0.00 B 15.04]
t=1367 A0 observe() -> ok +12t [T 5.19 P 0.00 B 14.91]
t=1375 A0 process(input_slot=0,station=0) -> started +8t [T 4.98 P 0.00 B 14.81]
t=1385 A1 observe() -> ok +9t [T 4.76 P 0.00 B 14.71]
t=1392 A1 deposit(target=0,slot=0) -> success +7t [T 7.57 P 0.00 B 14.62]
t=1402 A0 observe() -> ok +9t [T 7.35 P 0.00 B 14.52]
t=1410 A0 deposit(target=0,slot=2) -> success +8t [T 7.14 P 2.96 B 14.42]
t=1429 A0 move_to(target_zone=3) -> pending +18t [T 6.68 P 2.21 B 14.21]
t=1440 A1 process(input_slot=1,station=0) -> started +10t [T 6.42 P 1.78 B 14.09]
t=1451 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=21) [T 6.15 P 1.35 B 13.97]
t=1468 A1 observe() -> ok +16t [T 5.77 P 0.72 B 13.79]
t=1481 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=29) [T 5.43 P 0.17 B 13.64]
t=1500 A1 deposit(target=0,slot=0) -> success +18t [T 4.98 P 0.00 B 15.43]
t=1511 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=29) [T 4.71 P 0.00 B 15.31]
t=1530 A1 move_to(target_zone=1) -> pending +18t [T 4.26 P 0.00 B 15.10]
t=1541 A0 observe() -> ok +10t [T 4.02 P 0.00 B 14.99]
t=1551 A0 deposit(target=0,slot=2) -> success +10t [T 3.75 P 2.96 B 14.87]
t=1563 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=32) [T 3.46 P 2.49 B 14.73]
t=1580 A0 move_to(target_zone=3) -> pending +16t [T 3.06 P 1.82 B 14.55]
t=1591 A1 gather(resource_node=7) -> started +10t STALE(ended,age=27) [T 2.79 P 1.39 B 14.42]
t=1601 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=20) [T 2.55 P 0.99 B 14.31]
t=1612 A1 gather(resource_node=7) -> started +10t STALE(ended,age=20) [T 2.29 P 0.56 B 14.19]
t=1623 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 2.02 P 0.13 B 14.07]
t=1635 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=22) [T 1.74 P 0.00 B 13.94]
t=1646 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=22) [T 1.47 P 0.00 B 13.82]
t=1661 A0 observe() -> ok +14t [T 1.14 P 0.00 B 13.66]
t=1677 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=41) [T 0.73 P 0.00 B 13.48]
t=1693 A0 observe() -> ok +15t [T 0.37 P 0.00 B 13.31]
t=1708 A0 deposit(target=0,slot=2) -> success +15t [T 0.00 P 2.96 B 13.13]
t=1720 A1 observe() -> ok +11t [T 0.00 P 2.53 B 13.01]
t=1732 A1 deposit(target=0,slot=3) -> success +12t [T 2.98 P 2.02 B 12.87]
t=1746 A1 process(input_slot=1,station=0) -> started +13t [T 2.64 P 1.46 B 12.71]
t=1758 A0 move_to(target_zone=3) -> pending +11t [T 2.35 P 0.99 B 12.58]
t=1768 A1 observe() -> ok +9t [T 2.14 P 0.64 B 12.48]
t=1778 A1 deposit(target=0,slot=0) -> success +10t [T 4.87 P 0.21 B 12.36]
t=1796 A0 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=37) [T 4.44 P 0.00 B 12.16]
t=1816 A1 process(input_slot=2,station=0) -> started +19t [T 3.96 P 0.00 B 11.94]
t=1832 A0 gather(resource_node=10) -> started +15t STALE(ended,age=35) [T 3.58 P 0.00 B 11.76]
t=1845 A0 gather(resource_node=10) -> started +12t STALE(ended,age=12) [T 3.26 P 0.00 B 11.62]
t=1856 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 3.00 P 0.00 B 11.50]
t=1871 A1 move_to(target_zone=1) -> pending +14t STALE(ended,age=54) [T 2.64 P 0.00 B 11.33]
t=1890 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=33) [T 2.18 P 0.00 B 11.12]
t=1906 A0 observe() -> ok +15t [T 1.82 P 0.00 B 10.96]
t=1924 A0 deposit(target=0,slot=0) -> success +18t [T 1.37 P 2.96 B 10.75]
t=1940 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=68) [T 0.98 P 2.33 B 10.57]
t=1957 A0 process(input_slot=2,station=0) -> started +16t [T 0.58 P 1.66 B 10.38]
t=1972 A1 deposit(target=0,slot=0) -> success +14t STALE(arrival_bet,age=31) [T 3.22 P 1.07 B 10.22]
t=1989 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=31) [T 2.81 P 3.40 B 10.03]
t=2004 A0 process(input_slot=3,station=0) -> started +14t [T 2.45 P 2.81 B 9.87]
t=2022 A1 move_to(target_zone=1) -> pending +17t [T 2.02 P 2.10 B 9.67]
t=2046 A0 deposit(target=0,slot=0) -> success +23t STALE(ended,age=41) [T 1.44 P 4.16 B 9.40]
t=2063 A1 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=40) [T 1.03 P 3.49 B 9.21]
t=2083 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 0.55 P 2.70 B 8.99]
t=2101 A0 move_to(target_zone=3) -> pending +17t [T 0.12 P 1.99 B 8.79]
t=2114 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=30) [T 0.00 P 1.48 B 8.65]
t=2126 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 0.00 P 1.01 B 8.52]
t=2138 A1 observe() -> ok +11t [T 0.00 P 0.58 B 8.40]
t=2148 A1 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.14 B 8.28]
t=2165 A0 gather(resource_node=10) -> started +16t STALE(ended,age=38) [T 2.57 P 0.00 B 8.09]
t=2180 A1 move_to(target_zone=1) -> pending +14t [T 2.21 P 0.00 B 7.92]
t=2193 A0 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 1.90 P 0.00 B 7.78]
t=2209 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 1.51 P 0.00 B 7.60]
t=2228 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=47) [T 1.06 P 0.00 B 7.39]
t=2243 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=33) [T 0.70 P 0.00 B 7.23]
t=2259 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=30) [T 0.31 P 0.00 B 7.05]
t=2274 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=30) [T 0.00 P 2.96 B 6.88]
t=2292 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=32) [T 0.00 P 2.25 B 6.69]
