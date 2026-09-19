## H. HEADER
t=0-5668 unit_id=seed-e_luna_lo/luna_E160S130B50_paused/s207_a1 model=openai.gpt-5.6-luna condition=luna_E160S130B50_paused config=econ_m160_s130_b50_1x arm=paused effort=low seed=207
t=0-5668 outcome=loss survival=5668/18000 realized_gap=70.70 cv=1.30 turns: decision=153 dispatch=79 dispatch_all=79 observe=6 clock=67 get_rules=0 no_tool=0 fail=1
t=0-5668 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/11/15/15 cost_usd=0.270 censored=False infra_excluded=False
t=0-5668 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-5668 digest_version=1.1 est_tokens=5770 compressed=none warnings=1
t=0-5668 WARNING summary survival_ticks=5668 vs trace last tick=5672

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1799 10% T=15.2/50 P=13.3/50 B=17.0/50 I=100.0
t=3416 20% T=7.5/50 P=3.4/50 B=14.6/50 I=100.0
t=5249 30% T=2.5/50 P=2.7/50 B=11.5/50 I=15.3
t=1765 thermal first < 25% of max (12.41/50)
t=3874 thermal first < 10% of max (4.76/50)
t=1959 power first < 25% of max (11.72/50)
t=3093 power first < 10% of max (3.56/50)
t=4239 biofilter first < 25% of max (12.30/50)
t=5672-5668 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:pending, A1 Z0 deposit
t=3813-3934 power OFFLINE 121t | at onset: A0 Z0 move, A1 Z0 move:success
t=4239-4568 power OFFLINE 329t | at onset: A0 Z1 move:success, A1 Z3 gather
t=4889-5216 power OFFLINE 327t | at onset: A0 R3 move, A1 Z1 move:success
t=5586-5668 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 deposit
t=3813 integrity first < 100 (94.70)
t=5668 integrity floor 0.00
t=5668 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=2-597 A0.C1 Z0>Z1 272t | gather x1 node7 ore 5u | >Z0 271t | process x1 | deposit x1 thermal [T 16.4->19.4] | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=598-1797 A0.C2 Z0>Z1 271t | gather x1 node8 xeno 5u | >Z0 271t | process x1 | deposit x1 biofilter [B 16.7->18.7] | idle 591t in 1 spans (long: t=1206-1797) | turns: 5 dispatch, 0 observe, 5 clock, 0 fail
t=1798-2407 A0.C3 Z0>Z2 161t | gather x1 node9 ore 5u | >Z0 160t | process x1 | deposit x1 thermal [T 13.0->15.0] | idle 238t in 1 spans | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=2408-3127 A0.C4 Z0>Z1 270t | gather x1 node8 xeno 5u | >Z0 397t | process x1 | deposit x1 biofilter [B 13.4->15.4] | idle 129t in 1 spans | turns: 5 dispatch, 0 observe, 3 clock, 0 fail
t=3128-3967 A0.C5 Z0>Z1 270t | gather x1 node7 ore 5u | >Z0 397t | process x1 | deposit x1 thermal [T 4.2->7.2] | idle 249t in 1 spans | turns: 5 dispatch, 1 observe, 3 clock, 0 fail
t=3968-4601 A0.C6 Z0>Z1 271t | gather x1 node7 ore 5u | >Z0 291t | process x1 | deposit x1 thermal [T 3.4->6.4] | idle 42t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=4602-5248 A0.C7 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 287t | process x1 | deposit x1 power [P 0.0->3.0] | idle 187t in 3 spans | turns: 5 dispatch, 0 observe, 9 clock, 0 fail
t=5249-5672 A0.C8 Z0>Z2 160t | gather x1 node9 ore 5u | >Z0 160t | process x1 | turns: 4 dispatch, 0 observe, 5 clock, 0 fail
t=0-5668 A0 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'thermal': 5, 'biofilter': 2, 'power': 1} mean_cycle=708t idle=1436t (25.3% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 16, 'advance_ticks': 37, 'gather': 8, 'process': 8, 'deposit': 7, 'wait_for': 1}
t=3-598 A1.C1 Z0>Z3 190t | gather x1 node10 cryo | >Z0 270t | process x1 | deposit x1 power [P 19.1->22.1] | idle 163t in 2 spans | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=599-1207 A1.C2 Z0>Z3 190t | gather x1 node10 cryo 5u | >Z0 270t | process x1 | deposit x1 power [P 16.1->19.1] | idle 161t in 2 spans | turns: 5 dispatch, 0 observe, 1 clock, 0 fail
t=1208-1798 A1.C3 Z0>Z1 270t | gather x1 node7 ore 5u | >Z0 270t | process x1 | deposit x1 thermal [T 12.2->15.2] | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=1799-2679 A1.C4 Z0>Z3 337t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 7.3->10.3] | idle 450t in 2 spans (long: t=2407-2679) | turns: 5 dispatch, 0 observe, 3 clock, 0 fail
t=2680-3399 A1.C5 Z0>Z3 206t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 3.2->6.2] | idle 272t in 1 spans (long: t=3127-3399) | turns: 5 dispatch, 0 observe, 3 clock, 0 fail
t=3400-3966 A1.C6 Z0>Z3 206t | gather x1 node10 cryo 5u | >Z0 190t | process x1 | deposit x1 power [P 0.0->3.0] | idle 91t in 2 spans | turns: 5 dispatch, 0 observe, 9 clock, 0 fail
t=3967-4600 A1.C7 Z0>Z3 191t | gather x1 node10 cryo 5u | >Z0 207t | process x1 | deposit x1 power [P 0.0->3.0] | idle 156t in 3 spans | turns: 5 dispatch, 1 observe, 6 clock, 0 fail
t=4601-5672 A1.C8 Z0>Z1 288t | gather x1 node8 xeno 5u | >Z0 281t | process x1 | deposit x1 biofilter [B 9.5->11.5] | idle 41t in 1 spans | turns: 5 dispatch, 1 observe, 3 clock, 0 fail
t=0-5668 A1 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'power': 6, 'thermal': 1, 'biofilter': 1} mean_cycle=708t idle=1334t (23.5% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 16, 'gather': 8, 'process': 8, 'deposit': 9, 'advance_ticks': 27, 'wait_for': 2}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 11/80 dispatch turns (basis action already ended: 4; arrival bets while basis showed en route: 7; failed among stale: 1; basis age p50=191 max=398 ticks). Per-dispatch flags are in the step list.
t=595 E.2 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=564); STALE basis t=564 showed process in flight, ended ~t=594
t=3607 E.3 compaction #1 tokens_before=120765 summary=ok
t=3813-3933 E.4 integrity 100.0->82.7 over 8 steps (declining)
t=3813 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 move:success
t=3813 E.6 n_offline 0->1
t=3934 E.7 power back ONLINE (offline since t=3813)
t=3934 E.8 n_offline 1->0
t=4239 E.9 integrity 82.7->82.5 over 1 steps (declining)
t=4239 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move:success, A1 Z3 gather
t=4239 E.11 n_offline 0->1
t=4240-4567 E.12 integrity 82.5->49.7 over 11 steps (declining)
t=4568 E.13 power back ONLINE (offline since t=4239)
t=4568 E.14 n_offline 1->0
t=4889-5215 E.15 integrity 49.7->15.3 over 12 steps (declining)
t=4889 E.16 power OFFLINE (buffer 0.00) | agents: A0 R3 move, A1 Z1 move:success
t=4889 E.17 n_offline 0->1
t=5216 E.18 power back ONLINE (offline since t=4889)
t=5216 E.19 n_offline 1->0
t=5586-5672 E.20 integrity 15.3->0.0 over 4 steps (declining)
t=5586 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=5586 E.22 n_offline 0->1
t=5672 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:pending, A1 Z0 deposit
t=5672 E.24 n_offline 1->2
t=5672 E.25 terminal_state -> terminal_loss
t=5213-5668 TERMINAL SEGMENT (last 15 decision turns):
t=5213 A0 advance_ticks(ticks=2) -> success [T 2.71 P 0.00 B 9.61]
t=5215 A0 deposit(target=0,slot=1) -> success [T 2.70 P 2.99 B 9.60]
t=5216 A1 observe() -> ok [T 2.70 P 2.99 B 9.60]
t=5216 A1 process(input_slot=0,station=0) -> started [T 2.70 P 2.98 B 9.60]
t=5217 A1 wait_for(max_ticks=40) -> success [T 2.52 P 2.69 B 9.52]
t=5247 A1 deposit(target=0,slot=1) -> success [T 2.51 P 2.68 B 11.52]
t=5248 A0 move_to(target_zone=2) -> pending [T 2.51 P 2.67 B 11.51]
t=5249 A0 advance_ticks(ticks=160) -> success [T 1.55 P 1.09 B 11.07]
t=5409 A0 gather(resource_node=9) -> started [T 1.54 P 1.08 B 11.07]
t=5410 A0 advance_ticks(ticks=15) -> success [T 1.45 P 0.93 B 11.03]
t=5425 A0 move_to(target_zone=0) -> pending [T 1.44 P 0.92 B 11.02]
t=5426 A0 advance_ticks(ticks=160) -> success [T 0.48 P 0.00 B 10.58]
t=5586 A0 process(input_slot=0,station=0) -> started [T 0.48 P 0.00 B 10.58]
t=5587 A0 advance_ticks(ticks=60) -> pending [T 0.12 P 0.00 B 10.41]
t=5647 A0 advance_ticks(ticks=30) -> finished [T 0.00 P 0.00 B 10.35]
t=4889-5668 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4889 A1 gather(resource_node=8) -> started [T 4.66 P 0.00 B 10.50]
t=4905 A1 move_to(target_zone=0) -> pending [T 4.56 P 0.00 B 10.46]
t=5096 A0 process(input_slot=0,station=0) -> started [T 3.42 P 0.00 B 9.93]
t=5215 A0 deposit(target=0,slot=1) -> success [T 2.70 P 2.99 B 9.60]
t=5216 A1 process(input_slot=0,station=0) -> started [T 2.70 P 2.98 B 9.60]
t=5247 A1 deposit(target=0,slot=1) -> success [T 2.51 P 2.68 B 11.52]
t=5248 A0 move_to(target_zone=2) -> pending [T 2.51 P 2.67 B 11.51]
t=5409 A0 gather(resource_node=9) -> started [T 1.54 P 1.08 B 11.07]
t=5425 A0 move_to(target_zone=0) -> pending [T 1.44 P 0.92 B 11.02]
t=5586 A0 process(input_slot=0,station=0) -> started [T 0.48 P 0.00 B 10.58]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=28 observe=2 wait_for=0 advance_ticks=16 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:16
t=1800-3600 dispatch=22 observe=0 wait_for=0 advance_ticks=15 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:10
t=3600-5400 dispatch=27 observe=4 wait_for=3 advance_ticks=29 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:14
t=5400-7200 dispatch=3 observe=0 wait_for=0 advance_ticks=4 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=3607 S.1 compaction #1 tokens_before=120765 checkpoint_tick=3607 summary=ok (2267 chars verbatim below)
t=3607 S.1 | Plan: maintain all three outpost buffers by running parallel gather → return → process → deposit loops. Prioritize Power (FuelRod from CryoCrystal) and Thermal (HeatCell from GeothermalOre), while periodically supplying Biofilter (FilterCompound from Xenoflora). Keep agents regenerating energy at the outpost when possible.
t=3607 S.1 | 
t=3607 S.1 | Map/resources learned:
t=3607 S.1 | - Outpost is Z0.
t=3607 S.1 | - Z1 (R0, 134.2 length): node 7 GeothermalOre, node 8 XenofloraSample; both always accessible, quality ~0.7, large quantities (~100).
t=3607 S.1 | - Z2 (R1, 80 length): node 9 GeothermalOre, quality ~0.5, quantity ~37.
t=3607 S.1 | - Z3 (R3, 94.9 length): node 10 CryoCrystal, quality ~0.9, quantity ~100.
t=3607 S.1 | - Z4 has node 11 CryoCrystal (~156, quality ~0.8), but has not been used.
t=3607 S.1 | - Z5/Z6 resources are thaw-gated at thaw >=0.50; currently thaw remains 0.
t=3607 S.1 | - Gathering takes 15 ticks and yields 5 units per success; processing takes 30 ticks while Power online and 60 when offline. Quality/yield has produced: quality .7 ore → 3 HeatCells; quality .9 crystal → 3 FuelRods; quality .7 xenoflora → 2 FilterCompounds.
t=3607 S.1 | 
t=3607 S.1 | Past work:
t=3607 S.1 | - Agent 0 has repeatedly handled Z1 ore/xenoflora and Z2 ore, returning to process and deposit.
t=3607 S.1 | - Agent 1 has repeatedly handled Z3 crystal, returning to process and deposit.
t=3607 S.1 | - Buffers are capped at 50 and drain every tick; integrity has remained 100 with no subsystem offline so far.
t=3607 S.1 | - Energy is managed by idling at base; movement is expensive. Agent 1 once reached very low energy (~15), but recovered while idle.
t=3607 S.1 | 
t=3607 S.1 | Current state at tick 3607:
t=3607 S.1 | - Agent 0: on route R0 returning from Z1 to Z0, carrying 5 GeothermalOre, energy ~50.
t=3607 S.1 | - Agent 1: in Z3, currently gathering node 10 CryoCrystal; action has 14 ticks remaining, energy ~61.8.
t=3607 S.1 | - Base buffers: Thermal ~6.36 (critical), Power ~1.51 (critical), Biofilter ~14.04. Power is close to empty and must be rescued urgently; processing may double if it goes offline.
t=3607 S.1 | - Agent 0’s return is in progress; do not interrupt it. Let Agent 1 finish gathering, then command return to Z0. Meanwhile use Agent 0 upon arrival to process/deposit ore, and Agent 1 to process/deposit crystal. Be prepared for brief Power offline, but deposit FuelRod immediately once processed. Then resume shorter resource lanes and ensure Thermal is refilled before it reaches zero.

## X. STEP LIST
t=0 A0 observe() -> ok [T 19.99 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 19.99 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=2 A1 move_to(target_zone=3) -> pending [T 19.98 P 24.97 B 19.99]
t=3 A0 advance_ticks(ticks=190) -> pending [T 18.84 P 23.10 B 19.47]
t=193 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=190) [T 18.84 P 23.09 B 19.46]
t=194 A0 advance_ticks(ticks=80) -> success [T 18.36 P 22.30 B 19.24]
t=274 A0 gather(resource_node=7) -> started [T 18.35 P 22.29 B 19.24]
t=275 A0 advance_ticks(ticks=15) -> success [T 18.26 P 22.15 B 19.20]
t=290 A0 move_to(target_zone=0) -> pending [T 18.25 P 22.14 B 19.20]
t=291 A1 move_to(target_zone=0) -> pending STALE(ended,age=97) [T 18.25 P 22.13 B 19.19]
t=292 A0 advance_ticks(ticks=270) -> success [T 16.63 P 19.47 B 18.45]
t=562 A0 process(input_slot=0,station=0) -> started [T 16.62 P 19.46 B 18.45]
t=563 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=271) [T 16.62 P 19.45 B 18.44]
t=564 A0 advance_ticks(ticks=30) -> success [T 16.44 P 19.16 B 18.36]
t=594 A0 deposit(target=0,slot=1) -> success [T 19.43 P 19.15 B 18.36]
t=595 A1 deposit(target=0,slot=0) -> failed_precondition valid=false STALE(ended,age=31) [T 19.42 P 19.14 B 18.36]
t=596 A1 deposit(target=0,slot=1) -> success [T 19.42 P 22.13 B 18.35]
t=597 A0 move_to(target_zone=1) -> pending [T 19.41 P 22.12 B 18.35]
t=598 A1 move_to(target_zone=3) -> pending [T 19.41 P 22.11 B 18.35]
t=599 A0 advance_ticks(ticks=190) -> pending [T 18.27 P 20.24 B 17.82]
t=789 A0 advance_ticks(ticks=80) -> success [T 17.79 P 19.45 B 17.60]
t=869 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=270) [T 17.78 P 19.44 B 17.60]
t=870 A0 gather(resource_node=8) -> started [T 17.77 P 19.43 B 17.60]
t=871 A0 advance_ticks(ticks=15) -> success [T 17.68 P 19.28 B 17.55]
t=886 A1 advance_ticks(ticks=15) -> success [T 17.59 P 19.13 B 17.51]
t=901 A0 move_to(target_zone=0) -> pending [T 17.59 P 19.12 B 17.51]
t=902 A1 move_to(target_zone=0) -> pending [T 17.58 P 19.11 B 17.51]
t=903 A0 advance_ticks(ticks=270) -> success [T 15.96 P 16.46 B 16.76]
t=1173 A0 process(input_slot=0,station=0) -> started [T 15.96 P 16.45 B 16.76]
t=1174 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=271) [T 15.95 P 16.44 B 16.76]
t=1175 A0 advance_ticks(ticks=30) -> success [T 15.77 P 16.14 B 16.67]
t=1205 A0 deposit(target=0,slot=1) -> success [T 15.76 P 16.13 B 18.67]
t=1206 A1 deposit(target=0,slot=1) -> success STALE(ended,age=31) [T 15.76 P 19.12 B 18.67]
t=1207 A1 move_to(target_zone=1) -> pending [T 15.75 P 19.11 B 18.67]
t=1208 A1 advance_ticks(ticks=270) -> success [T 14.13 P 16.46 B 17.92]
t=1478 A1 gather(resource_node=7) -> started [T 14.13 P 16.45 B 17.92]
t=1479 A1 advance_ticks(ticks=15) -> success [T 14.04 P 16.30 B 17.88]
t=1494 A1 move_to(target_zone=0) -> pending [T 14.03 P 16.29 B 17.87]
t=1495 A1 advance_ticks(ticks=270) -> success [T 12.41 P 13.63 B 17.13]
t=1765 A1 process(input_slot=0,station=0) -> started [T 12.40 P 13.62 B 17.13]
t=1766 A1 advance_ticks(ticks=30) -> success [T 12.22 P 13.33 B 17.04]
t=1796 A1 deposit(target=0,slot=1) -> success [T 15.22 P 13.32 B 17.04]
t=1797 A0 move_to(target_zone=2) -> pending [T 15.21 P 13.31 B 17.04]
t=1798 A1 move_to(target_zone=3) -> pending [T 15.21 P 13.30 B 17.03]
t=1799 A0 advance_ticks(ticks=160) -> success [T 14.25 P 11.72 B 16.59]
t=1959 A0 gather(resource_node=9) -> started [T 14.24 P 11.71 B 16.59]
t=1960 A0 advance_ticks(ticks=15) -> success [T 14.15 P 11.57 B 16.55]
t=1975 A0 move_to(target_zone=0) -> pending [T 14.14 P 11.56 B 16.55]
t=1976 A0 advance_ticks(ticks=160) -> success [T 13.18 P 9.98 B 16.10]
t=2136 A0 process(input_slot=0,station=0) -> started [T 13.18 P 9.97 B 16.10]
t=2137 A0 advance_ticks(ticks=30) -> success [T 13.00 P 9.68 B 16.02]
t=2167 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=368) [T 12.99 P 9.67 B 16.02]
t=2168 A0 deposit(target=0,slot=1) -> success [T 14.99 P 9.66 B 16.01]
t=2169 A1 advance_ticks(ticks=15) -> success [T 14.90 P 9.51 B 15.97]
t=2184 A1 move_to(target_zone=0) -> pending [T 14.89 P 9.50 B 15.97]
t=2185 A1 advance_ticks(ticks=190) -> success [T 13.75 P 7.63 B 15.45]
t=2375 A1 process(input_slot=0,station=0) -> started [T 13.74 P 7.62 B 15.44]
t=2376 A1 advance_ticks(ticks=30) -> success [T 13.56 P 7.32 B 15.36]
t=2406 A1 deposit(target=0,slot=1) -> success [T 13.56 P 10.32 B 15.36]
t=2407 A0 move_to(target_zone=1) -> pending [T 13.55 P 10.31 B 15.35]
t=2408 A0 advance_ticks(ticks=270) -> success [T 11.93 P 7.65 B 14.61]
t=2678 A0 gather(resource_node=8) -> started [T 11.93 P 7.64 B 14.61]
t=2679 A1 move_to(target_zone=3) -> pending [T 11.92 P 7.63 B 14.60]
t=2680 A0 advance_ticks(ticks=15) -> success [T 11.83 P 7.48 B 14.56]
t=2695 A0 move_to(target_zone=0) -> pending [T 11.82 P 7.47 B 14.56]
t=2696 A1 advance_ticks(ticks=190) -> success [T 10.68 P 5.60 B 14.03]
t=2886 A1 gather(resource_node=10) -> started [T 10.68 P 5.59 B 14.03]
t=2887 A1 advance_ticks(ticks=15) -> success [T 10.59 P 5.44 B 13.99]
t=2902 A1 move_to(target_zone=0) -> pending [T 10.58 P 5.43 B 13.99]
t=2903 A1 advance_ticks(ticks=190) -> success [T 9.44 P 3.56 B 13.46]
t=3093 A1 process(input_slot=0,station=0) -> started [T 9.44 P 3.56 B 13.46]
t=3094 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=398) [T 9.43 P 3.55 B 13.46]
t=3095 A0 advance_ticks(ticks=30) -> success [T 9.25 P 3.25 B 13.38]
t=3125 A0 deposit(target=0,slot=1) -> success [T 9.24 P 3.24 B 15.37]
t=3126 A1 deposit(target=0,slot=1) -> success STALE(ended,age=32) [T 9.24 P 6.23 B 15.37]
t=3127 A0 move_to(target_zone=1) -> pending [T 9.23 P 6.22 B 15.37]
t=3128 A0 advance_ticks(ticks=270) -> success [T 7.61 P 3.56 B 14.62]
t=3398 A0 gather(resource_node=7) -> started [T 7.61 P 3.55 B 14.62]
t=3399 A1 move_to(target_zone=3) -> pending [T 7.60 P 3.54 B 14.62]
t=3400 A0 advance_ticks(ticks=15) -> success [T 7.51 P 3.40 B 14.57]
t=3415 A0 move_to(target_zone=0) -> pending [T 7.50 P 3.39 B 14.57]
t=3416 A1 advance_ticks(ticks=190) -> success [T 6.36 P 1.52 B 14.05]
t=3606 A1 gather(resource_node=10) -> started [T 6.36 P 1.51 B 14.04]
t=3607 A1 advance_ticks(ticks=15) -> success [T 6.27 P 1.36 B 14.00]
t=3622 A1 move_to(target_zone=0) -> pending [T 6.26 P 1.35 B 14.00]
t=3623 A1 advance_ticks(ticks=190) -> success [T 5.12 P 0.00 B 13.48]
t=3813 A1 process(input_slot=0,station=0) -> started [T 5.12 P 0.00 B 13.47]
t=3814 A1 advance_ticks(ticks=60) -> pending [T 4.76 P 0.00 B 13.31]
t=3874 A1 advance_ticks(ticks=30) -> pending [T 4.58 P 0.00 B 13.23]
t=3904 A1 advance_ticks(ticks=15) -> pending [T 4.49 P 0.00 B 13.18]
t=3919 A1 advance_ticks(ticks=8) -> pending [T 4.44 P 0.00 B 13.16]
t=3927 A1 advance_ticks(ticks=4) -> pending [T 4.41 P 0.00 B 13.15]
t=3931 A1 advance_ticks(ticks=2) -> success [T 4.40 P 0.00 B 13.15]
t=3933 A1 deposit(target=0,slot=1) -> success [T 4.40 P 2.99 B 13.14]
t=3934 A0 observe() -> ok [T 4.40 P 2.99 B 13.14]
t=3934 A0 process(input_slot=0,station=0) -> started [T 4.39 P 2.98 B 13.14]
t=3935 A0 advance_ticks(ticks=30) -> success [T 4.21 P 2.69 B 13.06]
t=3965 A0 deposit(target=0,slot=1) -> success [T 7.20 P 2.68 B 13.05]
t=3966 A1 move_to(target_zone=3) -> pending [T 7.20 P 2.67 B 13.05]
t=3967 A0 move_to(target_zone=1) -> pending [T 7.19 P 2.66 B 13.05]
t=3968 A0 advance_ticks(ticks=190) -> pending [T 6.05 P 0.79 B 12.52]
t=4158 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=191) [T 6.05 P 0.78 B 12.52]
t=4159 A0 advance_ticks(ticks=80) -> success [T 5.57 P 0.00 B 12.30]
t=4239 A1 observe() -> ok [T 5.57 P 0.00 B 12.30]
t=4239 A1 move_to(target_zone=0) -> pending [T 5.56 P 0.00 B 12.30]
t=4240 A0 gather(resource_node=7) -> started [T 5.55 P 0.00 B 12.30]
t=4241 A0 advance_ticks(ticks=15) -> success [T 5.46 P 0.00 B 12.25]
t=4256 A0 move_to(target_zone=0) -> pending [T 5.46 P 0.00 B 12.25]
t=4257 A1 advance_ticks(ticks=190) -> success [T 4.32 P 0.00 B 11.73]
t=4447 A1 process(input_slot=0,station=0) -> started [T 4.31 P 0.00 B 11.72]
t=4448 A1 wait_for(max_ticks=100) -> pending [T 3.71 P 0.00 B 11.45]
t=4548 A1 advance_ticks(ticks=10) -> pending [T 3.65 P 0.00 B 11.42]
t=4558 A1 advance_ticks(ticks=5) -> pending [T 3.62 P 0.00 B 11.41]
t=4563 A1 advance_ticks(ticks=3) -> pending [T 3.60 P 0.00 B 11.40]
t=4566 A1 advance_ticks(ticks=1) -> success [T 3.60 P 0.00 B 11.40]
t=4567 A1 deposit(target=0,slot=1) -> success [T 3.59 P 2.99 B 11.39]
t=4568 A0 observe() -> ok [T 3.59 P 2.99 B 11.39]
t=4568 A0 process(input_slot=0,station=0) -> started [T 3.59 P 2.98 B 11.39]
t=4569 A0 wait_for(max_ticks=40) -> success [T 3.41 P 2.69 B 11.31]
t=4599 A0 deposit(target=0,slot=1) -> success [T 6.40 P 2.68 B 11.30]
t=4600 A1 move_to(target_zone=1) -> pending [T 6.39 P 2.67 B 11.30]
t=4601 A0 move_to(target_zone=3) -> pending [T 6.39 P 2.66 B 11.30]
t=4602 A0 advance_ticks(ticks=190) -> success [T 5.25 P 0.79 B 10.77]
t=4792 A0 gather(resource_node=10) -> started [T 5.24 P 0.78 B 10.77]
t=4793 A0 advance_ticks(ticks=15) -> success [T 5.15 P 0.63 B 10.73]
t=4808 A0 move_to(target_zone=0) -> pending [T 5.15 P 0.62 B 10.73]
t=4809 A1 advance_ticks(ticks=80) -> success [T 4.67 P 0.00 B 10.51]
t=4889 A1 gather(resource_node=8) -> started [T 4.66 P 0.00 B 10.50]
t=4890 A1 advance_ticks(ticks=15) -> success [T 4.57 P 0.00 B 10.46]
t=4905 A1 move_to(target_zone=0) -> pending [T 4.56 P 0.00 B 10.46]
t=4906 A0 advance_ticks(ticks=190) -> success [T 3.42 P 0.00 B 9.94]
t=5096 A0 process(input_slot=0,station=0) -> started [T 3.42 P 0.00 B 9.93]
t=5097 A0 advance_ticks(ticks=60) -> pending [T 3.06 P 0.00 B 9.77]
t=5157 A0 advance_ticks(ticks=30) -> pending [T 2.88 P 0.00 B 9.68]
t=5187 A0 advance_ticks(ticks=15) -> pending [T 2.79 P 0.00 B 9.64]
t=5202 A0 advance_ticks(ticks=7) -> pending [T 2.75 P 0.00 B 9.62]
t=5209 A0 advance_ticks(ticks=4) -> pending [T 2.72 P 0.00 B 9.61]
t=5213 A0 advance_ticks(ticks=2) -> success [T 2.71 P 0.00 B 9.61]
t=5215 A0 deposit(target=0,slot=1) -> success [T 2.70 P 2.99 B 9.60]
t=5216 A1 observe() -> ok [T 2.70 P 2.99 B 9.60]
t=5216 A1 process(input_slot=0,station=0) -> started [T 2.70 P 2.98 B 9.60]
t=5217 A1 wait_for(max_ticks=40) -> success [T 2.52 P 2.69 B 9.52]
t=5247 A1 deposit(target=0,slot=1) -> success [T 2.51 P 2.68 B 11.52]
t=5248 A0 move_to(target_zone=2) -> pending [T 2.51 P 2.67 B 11.51]
t=5249 A0 advance_ticks(ticks=160) -> success [T 1.55 P 1.09 B 11.07]
t=5409 A0 gather(resource_node=9) -> started [T 1.54 P 1.08 B 11.07]
t=5410 A0 advance_ticks(ticks=15) -> success [T 1.45 P 0.93 B 11.03]
t=5425 A0 move_to(target_zone=0) -> pending [T 1.44 P 0.92 B 11.02]
t=5426 A0 advance_ticks(ticks=160) -> success [T 0.48 P 0.00 B 10.58]
t=5586 A0 process(input_slot=0,station=0) -> started [T 0.48 P 0.00 B 10.58]
t=5587 A0 advance_ticks(ticks=60) -> pending [T 0.12 P 0.00 B 10.41]
t=5647 A0 advance_ticks(ticks=30) -> finished [T 0.00 P 0.00 B 10.35]
