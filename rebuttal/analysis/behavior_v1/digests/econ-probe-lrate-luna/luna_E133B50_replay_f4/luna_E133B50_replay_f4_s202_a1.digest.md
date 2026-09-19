## H. HEADER
t=0-7139 unit_id=econ-probe-lrate-luna/luna_E133B50_replay_f4/s202_a1 model=openai.gpt-5.6-luna condition=luna_E133B50_replay_f4 config=econ_m133_b50_1x arm=replay 16.0Hz effort=low seed=202
t=0-7139 outcome=loss survival=7139/18000 realized_gap=78.98 cv=0.93 turns: decision=284 dispatch=90 dispatch_all=90 observe=194 clock=0 get_rules=0 no_tool=0 fail=0
t=0-7139 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=3/9/20/20 cost_usd=0.503 censored=False infra_excluded=False
t=0-7139 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-7139 digest_version=1.1 est_tokens=8503 compressed=none warnings=0

## M. BUFFER MILESTONES
t=25 0% T=19.9/50 P=24.8/50 B=19.9/50 I=100.0
t=1790 10% T=14.1/50 P=13.3/50 B=17.9/50 I=100.0
t=3583 20% T=8.1/50 P=4.6/50 B=15.8/50 I=100.0
t=5388 30% T=5.1/50 P=0.0/50(OFF) B=13.6/50 I=85.6
t=2119 thermal first < 25% of max (12.41/50)
t=4237 thermal first < 10% of max (4.82/50)
t=1902 power first < 25% of max (12.40/50)
t=3558 power first < 10% of max (4.83/50)
t=6404-6423 thermal OFFLINE 19t | at onset: A0 Z0 process:success, A1 Z3 move
t=7038-7139 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z0 process:pending
t=5251-5730 power OFFLINE 479t | at onset: A0 Z0 process:success, A1 Z3 gather
t=6831-7082 power OFFLINE 251t | at onset: A0 R0 move, A1 R3>Z0@0.76 move:pending
t=5251 integrity first < 100 (99.30)
t=7139 integrity floor 0.00
t=7139 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=53-2138 A0.C1 Z0>Z1 288t | gather x1 node7 ore 5u | >Z0 269t | process x1 | deposit x1 thermal [T 16.0->18.9] | idle 1479t in 4 spans (long: t=814-2138) | turns: 5 dispatch, 23 observe, 0 clock, 0 fail
t=2139-3510 A0.C2 Z0>Z1 272t | gather x2 node7 node8 ore/xeno 5u | >Z0 291t | process x2 | deposit x1 thermal [T 8.6->11.4] deposit x1 biofilter [B 15.1->17.1] | idle 695t in 6 spans (long: t=3003-3510) | turns: 8 dispatch, 16 observe, 0 clock, 0 fail
t=3511-4493 A0.C3 Z0>Z1 293t | gather x2 node7 node8 ore/xeno 10u | >Z0 277t | process x2 | deposit x1 thermal [T 4.3->7.2] deposit x1 biofilter [B 13.8->15.8] | idle 263t in 4 spans | turns: 8 dispatch, 10 observe, 0 clock, 0 fail
t=4494-5603 A0.C4 Z0>Z1 285t | gather x2 node7 node8 ore/xeno 5u | >Z0 274t | process x2 | deposit x1 thermal [T 2.7->5.5] deposit x1 biofilter [B 13.3->15.3] | idle 440t in 7 spans | turns: 8 dispatch, 14 observe, 0 clock, 0 fail
t=5604-6706 A0.C5 Z0>Z1 287t | gather x2 node7 node8 ore/xeno 5u | >Z0 291t | process x2 | deposit x1 thermal [T 0.0->3.0] deposit x1 biofilter [B 13.1->15.0] | idle 426t in 5 spans | turns: 8 dispatch, 9 observe, 0 clock, 0 fail
t=6707-7139 A0.C6 Z0>Z1 280t | ABORTED no gather | turns: 1 dispatch, 2 observe, 0 clock, 0 fail
t=0-7139 A0 SUMMARY cycles=6 slots/trip={0: 1, 1: 1, 2: 4} lane_mix={'thermal': 5, 'biofilter': 4} mean_cycle=1180t idle=3303t (46.3% of survival; threshold 25t of loop 500t) turns={'observe': 75, 'move_to': 11, 'gather': 9, 'process': 9, 'deposit': 9}
t=65-835 A1.C1 Z0>Z3 202t | gather x1 node10 cryo | >Z0 211t | process x1 | deposit x1 power [P 19.7->22.6] | idle 321t in 4 spans | turns: 5 dispatch, 13 observe, 0 clock, 0 fail
t=836-1636 A1.C2 Z0>Z1 276t | gather x1 node8 xeno | >Z0 287t | process x1 | deposit x1 biofilter [B 16.4->18.3] | idle 213t in 5 spans | turns: 5 dispatch, 22 observe, 0 clock, 0 fail
t=1637-2236 A1.C3 Z0>Z3 213t | gather x1 node10 cryo | >Z0 198t | process x1 | deposit x1 power [P 10.0->12.8] | idle 128t in 3 spans | turns: 5 dispatch, 10 observe, 0 clock, 0 fail
t=2237-3049 A1.C4 Z0>Z3 192t | gather x1 node10 cryo | >Z0 189t | process x1 | deposit x1 power [P 8.4->11.2] | idle 323t in 2 spans (long: t=2779-3049) | turns: 5 dispatch, 10 observe, 0 clock, 0 fail
t=3050-4255 A1.C5 Z0>Z3 190t | gather x2 node10x2 cryo 10u | >Z0 207t | process x2 | deposit x2 power [P 3.0->8.6] | idle 705t in 7 spans (long: t=3828-4255) | turns: 8 dispatch, 21 observe, 0 clock, 0 fail
t=4256-4900 A1.C6 Z0>Z3 197t | gather x2 node10x2 cryo 5u | >Z0 244t | process x1 | deposit x1 power [P 0.4->3.2] | idle 196t in 5 spans | turns: 6 dispatch, 9 observe, 0 clock, 0 fail
t=4901-6081 A1.C7 Z0>Z3 210t | gather x2 node10x2 cryo 10u | >Z0 194t | process x3 | deposit x3 power [P 0.0->7.3] | idle 599t in 8 spans | turns: 10 dispatch, 15 observe, 0 clock, 0 fail
t=6082-7139 A1.C8 Z0>Z3 259t | gather x4 node10x4 cryo 20u | >Z0 240t | process x1 | deposit x1 power [P 0.0->3.0] | idle 447t in 5 spans | turns: 8 dispatch, 18 observe, 0 clock, 0 fail
t=0-7139 A1 SUMMARY cycles=8 slots/trip={1: 4, 2: 3, 4: 1} lane_mix={'power': 13, 'biofilter': 1} mean_cycle=883t idle=2932t (41.1% of survival; threshold 25t of loop 500t) turns={'observe': 119, 'move_to': 16, 'gather': 14, 'process': 11, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=32 max=57 over 284 turns
t=0 E.2 STALE-basis dispatches: 20/90 dispatch turns (basis action already ended: 13; arrival bets while basis showed en route: 7; failed among stale: 0; basis age p50=56 max=128 ticks). Per-dispatch flags are in the step list.
t=2119 E.3 compaction #1 tokens_before=120555 summary=ok
t=4237 E.4 compaction #2 tokens_before=120415 summary=ok
t=5251-5730 E.5 integrity 100.0->51.5 over 20 steps (declining)
t=5251 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z3 gather
t=5251 E.7 n_offline 0->1
t=5730 E.8 power back ONLINE (offline since t=5251)
t=5730 E.9 n_offline 1->0
t=6318 E.10 compaction #3 tokens_before=120144 summary=ok
t=6404-6423 E.11 integrity 51.5->49.3 over 2 steps (declining)
t=6404 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z3 move
t=6404 E.13 n_offline 0->1
t=6423 E.14 thermal back ONLINE (offline since t=6404)
t=6423 E.15 n_offline 1->0
t=6831-7139 E.16 integrity 49.3->0.0 over 13 steps (declining)
t=6831 E.17 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 R3>Z0@0.76 move:pending
t=6831 E.18 n_offline 0->1
t=7038 E.19 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 process:pending
t=7038 E.20 n_offline 1->2
t=7082 E.21 power back ONLINE (offline since t=6831)
t=7082 E.22 n_offline 2->1
t=7142 E.23 terminal_state -> terminal_loss
t=6753-7139 TERMINAL SEGMENT (last 15 decision turns):
t=6753 A0 observe() -> ok +21t [T 1.34 P 0.60 B 14.47]
t=6785 A1 observe() -> ok +32t [T 1.18 P 0.34 B 14.39]
t=6810 A1 observe() -> ok +25t [T 1.06 P 0.14 B 14.34]
t=6831 A1 observe() -> ok +21t [T 0.95 P 0.00 B 14.29]
t=6851 A1 observe() -> ok +20t [T 0.85 P 0.00 B 14.24]
t=6870 A1 observe() -> ok +19t [T 0.76 P 0.00 B 14.20]
t=6926 A1 process(input_slot=0,station=0) -> started +56t STALE(arrival_bet,age=56) [T 0.47 P 0.00 B 14.07]
t=6949 A1 observe() -> ok +22t [T 0.36 P 0.00 B 14.02]
t=6967 A1 observe() -> ok +18t [T 0.27 P 0.00 B 13.97]
t=6987 A1 observe() -> ok +20t [T 0.17 P 0.00 B 13.93]
t=7008 A1 observe() -> ok +21t [T 0.07 P 0.00 B 13.88]
t=7038 A1 observe() -> ok +30t [T 0.00 P 0.00 B 13.81]
t=7061 A1 observe() -> ok +23t [T 0.00 P 0.00 B 13.76]
t=7081 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.99 B 13.71]
t=7122 A0 observe() -> ok +40t [T 0.00 P 2.66 B 13.62]
t=6438-7139 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=6438 A0 process(input_slot=1,station=0) -> started +15t [T 2.91 P 3.18 B 13.19]
t=6457 A1 gather(resource_node=10) -> started +18t [T 2.82 P 3.02 B 13.14]
t=6504 A0 deposit(target=0,slot=0) -> success +17t [T 2.58 P 2.64 B 15.04]
t=6538 A1 gather(resource_node=10) -> started +16t [T 2.41 P 2.36 B 14.96]
t=6577 A1 gather(resource_node=10) -> started +20t [T 2.22 P 2.04 B 14.87]
t=6647 A1 gather(resource_node=10) -> started +47t [T 1.87 P 1.46 B 14.71]
t=6686 A1 move_to(target_zone=0) -> pending +18t [T 1.67 P 1.14 B 14.62]
t=6706 A0 move_to(target_zone=1) -> pending +19t [T 1.57 P 0.98 B 14.57]
t=6926 A1 process(input_slot=0,station=0) -> started +56t STALE(arrival_bet,age=56) [T 0.47 P 0.00 B 14.07]
t=7081 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.99 B 13.71]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=16 observe=62 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:11
t=1800-3600 dispatch=22 observe=50 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:13
t=3600-5400 dispatch=28 observe=39 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=5400-7200 dispatch=24 observe=43 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:14
t=854-1112 longest consecutive observe run: 14 turns, 258 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2119 S.1 compaction #1 tokens_before=120555 checkpoint_tick=2055 summary=ok (1871 chars verbatim below)
t=2119 S.1 | Plan: maintain all three subsystem buffers by repeatedly gathering resources, returning to the outpost, processing, and depositing. Prioritize Power (FuelRod) because its buffer has the shortest runway, while periodically supplying Thermal (HeatCell) and Biofilter (FilterCompound). Movement is slow and consumes many simulator ticks, so use agents in parallel and observe only to advance in-flight actions.
t=2119 S.1 | 
t=2119 S.1 | Map/resources learned:
t=2119 S.1 | - Outpost is Z0; no resources there.
t=2119 S.1 | - Z1 is accessible immediately: node 7 GeothermalOre (~quality 0.7), node 8 XenofloraSample (~quality 0.7).
t=2119 S.1 | - Z3 is accessible immediately: node 10 CryoCrystal (~quality 0.9).
t=2119 S.1 | - Z2 has lower-quality GeothermalOre (node 9, ~0.5); Z4 has CryoCrystal (node 11, ~0.8).
t=2119 S.1 | - Z5 nodes 12/13 and Z6 node 14 are thaw-gated at thaw ≥0.5 and currently inaccessible.
t=2119 S.1 | - Resources regenerate, so no serious depletion or contention encountered.
t=2119 S.1 | 
t=2119 S.1 | Completed supply runs:
t=2119 S.1 | - Agent 1 gathered 5 CryoCrystal at Z3, processed to 3 FuelRod, deposited them.
t=2119 S.1 | - Agent 0 gathered 5 GeothermalOre at Z1, processed to 3 HeatCell, deposited them.
t=2119 S.1 | - Agent 1 gathered 5 XenofloraSample at Z1, processed to 2 FilterCompound, deposited them.
t=2119 S.1 | All agents remain clean and have adequate energy.
t=2119 S.1 | 
t=2119 S.1 | Current state (around tick 2055):
t=2119 S.1 | - Agent 0 is idle in Z0 at full energy.
t=2119 S.1 | - Agent 1 is returning from Z3 to Z0 with 5 CryoCrystal in slot 0; route R3 progress ~0.606, heading Z0. Do not interrupt movement. Once Agent 1 arrives, process slot 0 at station 0, then deposit the resulting FuelRod.
t=2119 S.1 | - Buffers approximately: Thermal 12.7, Power 11.15, Biofilter 17.27; all online, integrity 100. Power remains the priority. After the current FuelRod run, send Agent 1 back to Z3 for another crystal load or use Z4 if appropriate. Agent 0 can later make another Z1 ore run for thermal, but avoid unnecessary simultaneous long travel if buffers are safe.
t=4237 S.2 compaction #2 tokens_before=120415 checkpoint_tick=4130 summary=ok (2054 chars verbatim below)
t=4237 S.2 | Plan: Maintain all three subsystem buffers through repeated gather → return → process → deposit cycles. Prioritize Power (FuelRod) because it has the shortest runway, while keeping Thermal and Biofilter from reaching zero. Use agents in parallel and avoid interrupting in-flight actions; observes advance time but are necessary to wait for movement/processing.
t=4237 S.2 | 
t=4237 S.2 | Map/resources:
t=4237 S.2 | - Outpost Z0.
t=4237 S.2 | - Z1: GeothermalOre node 7 (quality ~0.7) and XenofloraSample node 8 (quality ~0.7), both always accessible.
t=4237 S.2 | - Z2: GeothermalOre node 9 (quality ~0.5), accessible.
t=4237 S.2 | - Z3: CryoCrystal node 10 (quality ~0.9), accessible; used repeatedly for FuelRod.
t=4237 S.2 | - Z4: CryoCrystal node 11 (quality ~0.8), accessible but not yet needed.
t=4237 S.2 | - Z5 nodes 12/13 and Z6 node 14 remain thaw-gated (thaw still 0.0), inaccessible.
t=4237 S.2 | - Resource regeneration is adequate; no contention or serious depletion. Gathered quantities are replenishing.
t=4237 S.2 | 
t=4237 S.2 | Recent completed supplies:
t=4237 S.2 | - Several FuelRod deposits from Z3, including the latest run: two 5-unit CryoCrystal slots processed into 3 FuelRod each and both deposited.
t=4237 S.2 | - Agent 0 recently gathered 5 GeothermalOre and 5 XenofloraSample at Z1 and is returning to Z0.
t=4237 S.2 | - Prior HeatCell and FilterCompound deposits have kept Thermal/Biofilter online.
t=4237 S.2 | 
t=4237 S.2 | Current state around tick 4130:
t=4237 S.2 | - Agent 0: on route R0 from Z1 to Z0, progress ~0.417, carrying 5 GeothermalOre (slot 0) and 5 XenofloraSample (slot 1). Do not interrupt; once at Z0 process ore, deposit HeatCell, process xenoflora, deposit FilterCompound.
t=4237 S.2 | - Agent 1: idle in Z0, full energy, empty inventory. Keep it regenerating or send it to Z3 for another CryoCrystal run after Agent 0’s thermal/bio supplies are secured.
t=4237 S.2 | - Buffers: Thermal ~5.35 (critical), Power ~6.13 (critical), Biofilter ~14.50 (low), integrity 100, all online. Thermal is now urgent; Agent 0’s ore must be processed promptly after arrival. Power has enough runway for the current return and processing, but then Agent 1 should make another FuelRod run.
t=4237 S.2 | - Agents remain clean and healthy. No leviathans/fauna issues encountered.
t=6318 S.3 compaction #3 tokens_before=120144 checkpoint_tick=6237 summary=ok (2069 chars verbatim below)
t=6318 S.3 | Plan: Maintain all three subsystem buffers via parallel gather → return → process → deposit loops. Prioritize Thermal when critical, then Power (shortest runway), while keeping Biofilter supplied. Avoid interrupting in-flight actions; observations advance time but are needed to wait for completion.
t=6318 S.3 | 
t=6318 S.3 | Map/resources learned:
t=6318 S.3 | - Outpost Z0.
t=6318 S.3 | - Z1: GeothermalOre node 7 and XenofloraSample node 8, quality ~0.7, always accessible.
t=6318 S.3 | - Z2: GeothermalOre node 9, quality ~0.5, always accessible.
t=6318 S.3 | - Z3: CryoCrystal node 10, quality ~0.9, always accessible; primary FuelRod source.
t=6318 S.3 | - Z4: CryoCrystal node 11, quality ~0.8, accessible.
t=6318 S.3 | - Z5 nodes 12 (Xenoflora) and 13 (CryoCrystal), and Z6 node 14 (GeothermalOre), remain thaw-gated and inaccessible (thaw 0.0).
t=6318 S.3 | - Nodes regenerate adequately; no meaningful depletion or contention.
t=6318 S.3 | 
t=6318 S.3 | Recent strategy/actions:
t=6318 S.3 | - Agent 0 handles Thermal/Biofilter supplies from Z1. It gathered 5 GeothermalOre + 5 XenofloraSample and is currently returning from Z1 to Z0 on route R0, progress ~0.701, carrying both slots. Do not interrupt. On arrival, process ore first and deposit HeatCells immediately, then process/deposit Xenoflora.
t=6318 S.3 | - Agent 1 handles Power from Z3. It recently completed a 15-unit CryoCrystal run, processing/depositing three batches of 3 FuelRod; Power is currently online with buffer ~4.83. Agent 1 is traveling from Z0 toward Z3 on route R3, progress ~0.69, empty inventory, intended to gather another full run.
t=6318 S.3 | 
t=6318 S.3 | Current base at tick ~6237:
t=6318 S.3 | - Integrity 100, all subsystems online.
t=6318 S.3 | - Thermal buffer ~0.82 (extremely critical; likely reaches zero before Agent 0 returns, but avoid cascade by processing promptly).
t=6318 S.3 | - Power buffer ~4.83, health ~83.8.
t=6318 S.3 | - Biofilter ~13.65.
t=6318 S.3 | Agents clean and healthy. Integrity previously fell to ~51 during a prolonged Power outage caused by returning/processing delays, but recovered no integrity; it remains ~51 now despite current status display, so protect against another outage. Next action should be observing Agent 0 until it reaches Z0, then process slot 0 and deposit HeatCell immediately.

## X. STEP LIST
t=25 A0 observe() -> ok +24t [T 19.88 P 24.80 B 19.94]
t=37 A1 observe() -> ok +12t [T 19.82 P 24.70 B 19.91]
t=52 A0 move_to(target_zone=1) -> pending +15t [T 19.74 P 24.57 B 19.88]
t=64 A1 move_to(target_zone=3) -> pending +11t [T 19.68 P 24.47 B 19.85]
t=85 A0 observe() -> ok +20t [T 19.58 P 24.30 B 19.80]
t=98 A1 observe() -> ok +13t [T 19.51 P 24.20 B 19.77]
t=132 A0 observe() -> ok +34t [T 19.34 P 23.92 B 19.70]
t=152 A1 observe() -> ok +20t [T 19.24 P 23.75 B 19.65]
t=171 A0 observe() -> ok +19t [T 19.15 P 23.60 B 19.61]
t=187 A1 observe() -> ok +16t [T 19.07 P 23.47 B 19.57]
t=209 A0 observe() -> ok +22t [T 18.96 P 23.29 B 19.52]
t=224 A1 observe() -> ok +15t [T 18.88 P 23.16 B 19.48]
t=240 A0 observe() -> ok +16t [T 18.80 P 23.03 B 19.45]
t=253 A1 observe() -> ok +13t [T 18.74 P 22.93 B 19.42]
t=267 A1 observe() -> ok +14t [T 18.67 P 22.81 B 19.39]
t=284 A1 gather(resource_node=10) -> started +17t [T 18.58 P 22.66 B 19.34]
t=301 A0 observe() -> ok +16t [T 18.50 P 22.53 B 19.31]
t=318 A0 observe() -> ok +17t [T 18.41 P 22.39 B 19.27]
t=341 A0 observe() -> ok +23t [T 18.30 P 22.20 B 19.22]
t=357 A0 gather(resource_node=7) -> started +16t [T 18.21 P 22.06 B 19.18]
t=380 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=95) [T 18.10 P 21.88 B 19.12]
t=400 A0 observe() -> ok +19t [T 18.00 P 21.72 B 19.08]
t=416 A0 move_to(target_zone=0) -> pending +16t [T 17.92 P 21.58 B 19.04]
t=437 A1 observe() -> ok +20t [T 17.82 P 21.42 B 18.99]
t=472 A0 observe() -> ok +35t [T 17.64 P 21.13 B 18.91]
t=491 A1 observe() -> ok +19t [T 17.55 P 20.97 B 18.87]
t=515 A0 observe() -> ok +24t [T 17.43 P 20.78 B 18.82]
t=532 A1 observe() -> ok +17t [T 17.34 P 20.64 B 18.78]
t=550 A0 observe() -> ok +18t [T 17.25 P 20.49 B 18.73]
t=569 A1 observe() -> ok +19t [T 17.16 P 20.33 B 18.69]
t=592 A1 observe() -> ok +23t [T 17.04 P 20.15 B 18.64]
t=611 A1 process(input_slot=0,station=0) -> started +19t [T 16.94 P 19.98 B 18.59]
t=629 A0 observe() -> ok +17t [T 16.86 P 19.84 B 18.55]
t=647 A1 observe() -> ok +18t [T 16.77 P 19.69 B 18.51]
t=662 A1 deposit(target=0,slot=1) -> success +15t [T 16.69 P 22.56 B 18.47]
t=686 A0 observe() -> ok +23t [T 16.57 P 22.38 B 18.42]
t=705 A0 process(input_slot=0,station=0) -> started +19t [T 16.47 P 22.21 B 18.38]
t=743 A1 observe() -> ok +37t [T 16.29 P 21.91 B 18.29]
t=792 A0 observe() -> ok +49t [T 16.04 P 21.51 B 18.18]
t=813 A0 deposit(target=0,slot=1) -> success +21t [T 18.93 P 21.33 B 18.13]
t=835 A1 move_to(target_zone=1) -> pending +21t [T 18.82 P 21.15 B 18.08]
t=854 A1 observe() -> ok +18t [T 18.73 P 21.00 B 18.04]
t=878 A0 observe() -> ok +24t [T 18.61 P 20.80 B 17.98]
t=898 A1 observe() -> ok +20t [T 18.51 P 20.64 B 17.93]
t=916 A1 observe() -> ok +18t [T 18.42 P 20.49 B 17.89]
t=939 A1 observe() -> ok +23t [T 18.31 P 20.30 B 17.84]
t=954 A1 observe() -> ok +15t [T 18.23 P 20.18 B 17.81]
t=973 A1 observe() -> ok +19t [T 18.14 P 20.02 B 17.76]
t=990 A0 observe() -> ok +17t [T 18.05 P 19.88 B 17.72]
t=1010 A1 observe() -> ok +20t [T 17.95 P 19.72 B 17.68]
t=1029 A1 observe() -> ok +19t [T 17.86 P 19.56 B 17.63]
t=1047 A1 observe() -> ok +18t [T 17.77 P 19.41 B 17.59]
t=1065 A1 observe() -> ok +18t [T 17.68 P 19.27 B 17.55]
t=1084 A1 observe() -> ok +19t [T 17.58 P 19.11 B 17.51]
t=1112 A1 observe() -> ok +28t [T 17.44 P 18.88 B 17.44]
t=1138 A1 gather(resource_node=8) -> started +26t [T 17.31 P 18.66 B 17.38]
t=1196 A0 observe() -> ok +57t [T 17.02 P 18.19 B 17.25]
t=1226 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=87) [T 16.87 P 17.94 B 17.18]
t=1255 A0 observe() -> ok +28t [T 16.73 P 17.71 B 17.11]
t=1281 A1 observe() -> ok +26t [T 16.60 P 17.50 B 17.05]
t=1310 A1 observe() -> ok +29t [T 16.45 P 17.26 B 16.99]
t=1336 A1 observe() -> ok +26t [T 16.32 P 17.05 B 16.93]
t=1364 A1 observe() -> ok +28t [T 16.18 P 16.82 B 16.86]
t=1392 A1 observe() -> ok +28t [T 16.04 P 16.59 B 16.80]
t=1411 A1 observe() -> ok +19t [T 15.95 P 16.43 B 16.75]
t=1464 A1 observe() -> ok +53t [T 15.68 P 16.00 B 16.63]
t=1490 A1 observe() -> ok +26t [T 15.55 P 15.78 B 16.57]
t=1514 A1 observe() -> ok +24t [T 15.43 P 15.59 B 16.52]
t=1537 A1 process(input_slot=0,station=0) -> started +23t [T 15.31 P 15.39 B 16.46]
t=1561 A0 observe() -> ok +23t [T 15.20 P 15.20 B 16.41]
t=1585 A1 observe() -> ok +24t [T 15.08 P 15.00 B 16.35]
t=1606 A1 deposit(target=0,slot=1) -> success +21t [T 14.97 P 14.82 B 18.30]
t=1636 A1 move_to(target_zone=3) -> pending +29t [T 14.82 P 14.58 B 18.23]
t=1692 A0 observe() -> ok +55t [T 14.54 P 14.13 B 18.11]
t=1718 A1 observe() -> ok +26t [T 14.41 P 13.91 B 18.05]
t=1742 A1 observe() -> ok +24t [T 14.29 P 13.72 B 17.99]
t=1765 A1 observe() -> ok +23t [T 14.18 P 13.53 B 17.94]
t=1790 A1 observe() -> ok +25t [T 14.05 P 13.32 B 17.88]
t=1823 A1 observe() -> ok +33t [T 13.89 P 13.05 B 17.81]
t=1850 A1 observe() -> ok +27t [T 13.75 P 12.83 B 17.74]
t=1871 A1 gather(resource_node=10) -> started +21t [T 13.64 P 12.65 B 17.69]
t=1902 A0 observe() -> ok +30t [T 13.49 P 12.40 B 17.62]
t=1940 A1 move_to(target_zone=0) -> pending +38t STALE(ended,age=68) [T 13.30 P 12.08 B 17.54]
t=1970 A0 observe() -> ok +29t [T 13.15 P 11.85 B 17.47]
t=1993 A1 observe() -> ok +23t [T 13.04 P 11.66 B 17.42]
t=2026 A1 observe() -> ok +33t [T 12.87 P 11.39 B 17.34]
t=2055 A1 observe() -> ok +29t [T 12.73 P 11.15 B 17.27]
t=2138 A0 move_to(target_zone=1) -> pending +19t [T 12.31 P 10.46 B 17.08]
t=2162 A1 process(input_slot=0,station=0) -> started +23t STALE(arrival_bet,age=107) [T 12.19 P 10.26 B 17.02]
t=2195 A1 observe() -> ok +32t [T 12.03 P 10.00 B 16.95]
t=2216 A1 deposit(target=0,slot=1) -> success +21t [T 11.92 P 12.82 B 16.90]
t=2236 A1 move_to(target_zone=3) -> pending +19t [T 11.82 P 12.66 B 16.85]
t=2255 A0 observe() -> ok +18t [T 11.73 P 12.51 B 16.81]
t=2273 A1 observe() -> ok +18t [T 11.64 P 12.36 B 16.77]
t=2301 A0 observe() -> ok +28t [T 11.50 P 12.13 B 16.71]
t=2318 A1 observe() -> ok +17t [T 11.41 P 11.99 B 16.67]
t=2335 A0 observe() -> ok +17t [T 11.33 P 11.85 B 16.63]
t=2354 A0 observe() -> ok +19t [T 11.23 P 11.70 B 16.59]
t=2371 A0 observe() -> ok +17t [T 11.15 P 11.56 B 16.55]
t=2388 A0 observe() -> ok +17t [T 11.06 P 11.42 B 16.51]
t=2411 A0 observe() -> ok +23t [T 10.95 P 11.23 B 16.45]
t=2428 A0 gather(resource_node=7) -> started +17t [T 10.86 P 11.08 B 16.41]
t=2446 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=128) [T 10.77 P 10.94 B 16.37]
t=2470 A0 observe() -> ok +23t [T 10.65 P 10.75 B 16.32]
t=2491 A0 gather(resource_node=8) -> started +21t [T 10.54 P 10.57 B 16.27]
t=2515 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=68) [T 10.42 P 10.37 B 16.21]
t=2535 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=43) [T 10.32 P 10.21 B 16.17]
t=2556 A1 observe() -> ok +20t [T 10.22 P 10.04 B 16.12]
t=2574 A1 observe() -> ok +18t [T 10.13 P 9.89 B 16.08]
t=2592 A0 observe() -> ok +18t [T 10.04 P 9.75 B 16.04]
t=2614 A1 observe() -> ok +22t [T 9.93 P 9.57 B 15.99]
t=2632 A1 observe() -> ok +18t [T 9.84 P 9.42 B 15.95]
t=2651 A1 observe() -> ok +19t [T 9.75 P 9.26 B 15.90]
t=2683 A1 observe() -> ok +32t [T 9.59 P 9.00 B 15.83]
t=2705 A1 observe() -> ok +22t [T 9.48 P 8.82 B 15.78]
t=2723 A1 process(input_slot=0,station=0) -> started +18t [T 9.38 P 8.66 B 15.73]
t=2744 A0 observe() -> ok +20t [T 9.28 P 8.50 B 15.69]
t=2762 A1 observe() -> ok +18t [T 9.19 P 8.35 B 15.65]
t=2778 A1 deposit(target=0,slot=1) -> success +16t [T 9.11 P 11.21 B 15.61]
t=2802 A0 observe() -> ok +23t [T 8.99 P 11.02 B 15.55]
t=2827 A0 observe() -> ok +25t [T 8.87 P 10.82 B 15.50]
t=2845 A0 process(input_slot=0,station=0) -> started +18t [T 8.77 P 10.66 B 15.45]
t=2865 A0 observe() -> ok +19t [T 8.68 P 10.51 B 15.41]
t=2884 A0 observe() -> ok +19t [T 8.58 P 10.35 B 15.37]
t=2924 A0 deposit(target=0,slot=2) -> success +40t [T 11.38 P 10.02 B 15.27]
t=2946 A0 process(input_slot=1,station=0) -> started +21t [T 11.27 P 9.84 B 15.22]
t=2966 A0 observe() -> ok +19t [T 11.17 P 9.68 B 15.18]
t=2985 A0 observe() -> ok +19t [T 11.08 P 9.52 B 15.13]
t=3002 A0 deposit(target=0,slot=0) -> success +17t [T 10.99 P 9.38 B 17.09]
t=3049 A1 move_to(target_zone=3) -> pending +46t [T 10.75 P 8.99 B 16.98]
t=3081 A1 observe() -> ok +31t [T 10.60 P 8.74 B 16.91]
t=3105 A1 observe() -> ok +24t [T 10.48 P 8.54 B 16.86]
t=3137 A1 observe() -> ok +32t [T 10.32 P 8.28 B 16.78]
t=3159 A1 observe() -> ok +22t [T 10.21 P 8.10 B 16.73]
t=3177 A1 observe() -> ok +18t [T 10.12 P 7.95 B 16.69]
t=3197 A1 observe() -> ok +20t [T 10.02 P 7.79 B 16.65]
t=3219 A1 observe() -> ok +22t [T 9.91 P 7.61 B 16.60]
t=3240 A1 observe() -> ok +21t [T 9.80 P 7.43 B 16.55]
t=3266 A1 gather(resource_node=10) -> started +26t [T 9.67 P 7.21 B 16.49]
t=3294 A1 observe() -> ok +27t [T 9.53 P 6.99 B 16.42]
t=3347 A1 gather(resource_node=10) -> started +53t [T 9.26 P 6.55 B 16.30]
t=3371 A1 observe() -> ok +23t [T 9.15 P 6.36 B 16.25]
t=3397 A1 move_to(target_zone=0) -> pending +26t [T 9.01 P 6.14 B 16.18]
t=3427 A1 observe() -> ok +29t [T 8.87 P 5.90 B 16.12]
t=3449 A1 observe() -> ok +22t [T 8.76 P 5.72 B 16.07]
t=3480 A1 observe() -> ok +31t [T 8.60 P 5.46 B 16.00]
t=3510 A0 move_to(target_zone=1) -> pending +30t [T 8.45 P 5.21 B 15.92]
t=3536 A1 observe() -> ok +25t [T 8.32 P 5.01 B 15.87]
t=3558 A1 observe() -> ok +22t [T 8.21 P 4.83 B 15.82]
t=3583 A1 observe() -> ok +25t [T 8.09 P 4.62 B 15.76]
t=3605 A1 observe() -> ok +22t [T 7.98 P 4.44 B 15.71]
t=3634 A1 process(input_slot=0,station=0) -> started +29t [T 7.83 P 4.19 B 15.64]
t=3658 A1 observe() -> ok +23t [T 7.71 P 4.01 B 15.59]
t=3683 A1 observe() -> ok +25t [T 7.59 P 3.80 B 15.53]
t=3706 A1 process(input_slot=1,station=0) -> started +23t [T 7.47 P 3.60 B 15.47]
t=3732 A1 observe() -> ok +25t [T 7.34 P 3.40 B 15.42]
t=3778 A1 observe() -> ok +46t [T 7.11 P 3.02 B 15.31]
t=3803 A1 deposit(target=0,slot=0) -> success +25t [T 6.98 P 5.81 B 15.25]
t=3827 A1 deposit(target=0,slot=2) -> success +23t [T 6.86 P 8.61 B 15.19]
t=3852 A0 observe() -> ok +24t [T 6.74 P 8.41 B 15.14]
t=3876 A0 gather(resource_node=7) -> started +24t [T 6.62 P 8.21 B 15.08]
t=3904 A0 observe() -> ok +27t [T 6.48 P 7.99 B 15.02]
t=3943 A0 gather(resource_node=8) -> started +39t [T 6.28 P 7.66 B 14.93]
t=3988 A0 observe() -> ok +44t [T 6.06 P 7.30 B 14.83]
t=4018 A0 move_to(target_zone=0) -> pending +30t [T 5.91 P 7.05 B 14.76]
t=4045 A0 observe() -> ok +26t [T 5.78 P 6.83 B 14.70]
t=4077 A0 observe() -> ok +32t [T 5.62 P 6.57 B 14.62]
t=4103 A0 observe() -> ok +26t [T 5.49 P 6.36 B 14.56]
t=4130 A0 observe() -> ok +27t [T 5.35 P 6.13 B 14.50]
t=4255 A1 move_to(target_zone=3) -> pending +18t [T 4.72 P 5.10 B 14.21]
t=4296 A0 observe() -> ok +40t [T 4.52 P 4.77 B 14.12]
t=4311 A0 process(input_slot=0,station=0) -> started +15t [T 4.44 P 4.64 B 14.08]
t=4331 A1 observe() -> ok +19t [T 4.35 P 4.49 B 14.04]
t=4349 A0 observe() -> ok +18t [T 4.26 P 4.34 B 14.00]
t=4364 A0 deposit(target=0,slot=2) -> success +15t [T 7.18 P 4.21 B 13.96]
t=4382 A0 process(input_slot=1,station=0) -> started +17t [T 7.09 P 4.06 B 13.92]
t=4399 A1 observe() -> ok +16t [T 7.01 P 3.93 B 13.88]
t=4418 A0 observe() -> ok +19t [T 6.91 P 3.77 B 13.84]
t=4435 A0 deposit(target=0,slot=0) -> success +17t [T 6.82 P 3.63 B 15.80]
t=4453 A1 observe() -> ok +17t [T 6.74 P 3.49 B 15.76]
t=4472 A1 gather(resource_node=10) -> started +19t [T 6.64 P 3.32 B 15.71]
t=4493 A0 move_to(target_zone=1) -> pending +20t [T 6.53 P 3.15 B 15.66]
t=4515 A1 gather(resource_node=10) -> started +21t STALE(ended,age=42) [T 6.42 P 2.97 B 15.61]
t=4534 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 6.33 P 2.81 B 15.57]
t=4567 A0 observe() -> ok +32t [T 6.17 P 2.55 B 15.49]
t=4597 A1 observe() -> ok +30t [T 6.02 P 2.31 B 15.43]
t=4618 A0 observe() -> ok +21t [T 5.91 P 2.13 B 15.38]
t=4636 A1 observe() -> ok +18t [T 5.82 P 1.99 B 15.34]
t=4653 A1 observe() -> ok +17t [T 5.74 P 1.85 B 15.30]
t=4677 A0 observe() -> ok +24t [T 5.62 P 1.65 B 15.24]
t=4695 A1 observe() -> ok +18t [T 5.53 P 1.50 B 15.20]
t=4722 A1 observe() -> ok +27t [T 5.39 P 1.28 B 15.14]
t=4778 A1 process(input_slot=0,station=0) -> started +56t STALE(arrival_bet,age=56) [T 5.11 P 0.81 B 15.01]
t=4805 A0 gather(resource_node=7) -> started +26t STALE(arrival_bet,age=128) [T 4.97 P 0.59 B 14.94]
t=4830 A1 observe() -> ok +24t [T 4.85 P 0.39 B 14.89]
t=4854 A1 deposit(target=0,slot=2) -> success +24t [T 4.73 P 3.19 B 14.83]
t=4879 A0 gather(resource_node=8) -> started +24t STALE(ended,age=73) [T 4.60 P 2.98 B 14.77]
t=4900 A1 move_to(target_zone=3) -> pending +20t [T 4.50 P 2.81 B 14.73]
t=4926 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=46) [T 4.37 P 2.60 B 14.67]
t=4947 A1 observe() -> ok +20t [T 4.27 P 2.44 B 14.62]
t=4982 A0 observe() -> ok +35t [T 4.09 P 2.15 B 14.54]
t=5006 A1 observe() -> ok +24t [T 3.97 P 1.95 B 14.48]
t=5031 A0 observe() -> ok +25t [T 3.85 P 1.75 B 14.43]
t=5051 A1 observe() -> ok +20t [T 3.75 P 1.58 B 14.38]
t=5071 A0 observe() -> ok +20t [T 3.65 P 1.42 B 14.34]
t=5089 A1 observe() -> ok +18t [T 3.56 P 1.27 B 14.29]
t=5110 A1 gather(resource_node=10) -> started +21t STALE(arrival_bet,age=21) [T 3.45 P 1.09 B 14.24]
t=5132 A0 observe() -> ok +21t [T 3.34 P 0.92 B 14.20]
t=5156 A0 observe() -> ok +24t [T 3.22 P 0.72 B 14.14]
t=5178 A0 observe() -> ok +22t [T 3.11 P 0.54 B 14.09]
t=5200 A0 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=22) [T 3.00 P 0.35 B 14.04]
t=5229 A1 gather(resource_node=10) -> started +28t STALE(ended,age=118) [T 2.85 P 0.11 B 13.97]
t=5251 A0 observe() -> ok +21t [T 2.75 P 0.00 B 13.92]
t=5297 A0 deposit(target=0,slot=2) -> success +46t [T 5.51 P 0.00 B 13.81]
t=5332 A1 move_to(target_zone=0) -> pending +34t STALE(ended,age=102) [T 5.34 P 0.00 B 13.73]
t=5365 A0 process(input_slot=1,station=0) -> started +32t [T 5.17 P 0.00 B 13.66]
t=5388 A1 observe() -> ok +22t [T 5.06 P 0.00 B 13.61]
t=5410 A0 observe() -> ok +22t [T 4.95 P 0.00 B 13.56]
t=5437 A0 observe() -> ok +27t [T 4.82 P 0.00 B 13.49]
t=5458 A1 observe() -> ok +21t [T 4.71 P 0.00 B 13.45]
t=5484 A0 observe() -> ok +26t [T 4.58 P 0.00 B 13.39]
t=5506 A0 observe() -> ok +22t [T 4.47 P 0.00 B 13.33]
t=5526 A0 deposit(target=0,slot=0) -> success +20t [T 4.37 P 0.00 B 15.29]
t=5549 A1 observe() -> ok +22t [T 4.26 P 0.00 B 15.24]
t=5577 A1 process(input_slot=0,station=0) -> started +28t [T 4.11 P 0.00 B 15.17]
t=5603 A0 move_to(target_zone=1) -> pending +25t [T 3.98 P 0.00 B 15.11]
t=5625 A1 observe() -> ok +21t [T 3.88 P 0.00 B 15.06]
t=5649 A0 observe() -> ok +24t [T 3.76 P 0.00 B 15.01]
t=5671 A1 observe() -> ok +22t [T 3.65 P 0.00 B 14.96]
t=5691 A1 observe() -> ok +20t [T 3.55 P 0.00 B 14.91]
t=5709 A1 observe() -> ok +18t [T 3.46 P 0.00 B 14.87]
t=5729 A1 deposit(target=0,slot=3) -> success +20t [T 3.35 P 2.99 B 14.82]
t=5766 A1 process(input_slot=1,station=0) -> started +36t [T 3.17 P 2.69 B 14.73]
t=5792 A1 observe() -> ok +25t [T 3.04 P 2.48 B 14.68]
t=5816 A1 observe() -> ok +24t [T 2.92 P 2.29 B 14.62]
t=5843 A1 deposit(target=0,slot=0) -> success +27t [T 2.78 P 5.06 B 14.56]
t=5867 A1 process(input_slot=2,station=0) -> started +23t [T 2.66 P 4.86 B 14.50]
t=5891 A1 observe() -> ok +23t [T 2.55 P 4.67 B 14.45]
t=5914 A1 observe() -> ok +23t [T 2.43 P 4.48 B 14.40]
t=5935 A1 deposit(target=0,slot=0) -> success +21t [T 2.32 P 7.30 B 14.35]
t=5966 A0 observe() -> ok +30t [T 2.17 P 7.06 B 14.28]
t=5991 A0 gather(resource_node=7) -> started +25t [T 2.04 P 6.84 B 14.22]
t=6016 A0 gather(resource_node=8) -> started +24t STALE(ended,age=24) [T 1.92 P 6.64 B 14.16]
t=6049 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=32) [T 1.75 P 6.37 B 14.08]
t=6081 A1 move_to(target_zone=3) -> pending +31t [T 1.59 P 6.11 B 14.01]
t=6108 A0 observe() -> ok +26t [T 1.46 P 5.89 B 13.95]
t=6138 A0 observe() -> ok +30t [T 1.31 P 5.65 B 13.88]
t=6173 A0 observe() -> ok +35t [T 1.14 P 5.36 B 13.80]
t=6212 A1 observe() -> ok +39t [T 0.94 P 5.04 B 13.71]
t=6237 A0 observe() -> ok +25t [T 0.82 P 4.83 B 13.65]
t=6341 A0 observe() -> ok +23t [T 0.30 P 3.98 B 13.41]
t=6361 A0 process(input_slot=0,station=0) -> started +20t [T 0.19 P 3.81 B 13.37]
t=6386 A1 observe() -> ok +24t [T 0.07 P 3.61 B 13.31]
t=6404 A0 observe() -> ok +18t [T 0.00 P 3.46 B 13.27]
t=6422 A0 deposit(target=0,slot=2) -> success +18t [T 3.00 P 3.31 B 13.23]
t=6438 A0 process(input_slot=1,station=0) -> started +15t [T 2.91 P 3.18 B 13.19]
t=6457 A1 gather(resource_node=10) -> started +18t [T 2.82 P 3.02 B 13.14]
t=6487 A0 observe() -> ok +29t [T 2.67 P 2.78 B 13.08]
t=6504 A0 deposit(target=0,slot=0) -> success +17t [T 2.58 P 2.64 B 15.04]
t=6522 A1 observe() -> ok +17t [T 2.50 P 2.50 B 15.00]
t=6538 A1 gather(resource_node=10) -> started +16t [T 2.41 P 2.36 B 14.96]
t=6557 A1 observe() -> ok +18t [T 2.32 P 2.21 B 14.92]
t=6577 A1 gather(resource_node=10) -> started +20t [T 2.22 P 2.04 B 14.87]
t=6600 A1 observe() -> ok +22t [T 2.11 P 1.86 B 14.82]
t=6647 A1 gather(resource_node=10) -> started +47t [T 1.87 P 1.46 B 14.71]
t=6668 A1 observe() -> ok +20t [T 1.77 P 1.30 B 14.66]
t=6686 A1 move_to(target_zone=0) -> pending +18t [T 1.67 P 1.14 B 14.62]
t=6706 A0 move_to(target_zone=1) -> pending +19t [T 1.57 P 0.98 B 14.57]
t=6732 A1 observe() -> ok +25t [T 1.45 P 0.78 B 14.51]
t=6753 A0 observe() -> ok +21t [T 1.34 P 0.60 B 14.47]
t=6785 A1 observe() -> ok +32t [T 1.18 P 0.34 B 14.39]
t=6810 A1 observe() -> ok +25t [T 1.06 P 0.14 B 14.34]
t=6831 A1 observe() -> ok +21t [T 0.95 P 0.00 B 14.29]
t=6851 A1 observe() -> ok +20t [T 0.85 P 0.00 B 14.24]
t=6870 A1 observe() -> ok +19t [T 0.76 P 0.00 B 14.20]
t=6926 A1 process(input_slot=0,station=0) -> started +56t STALE(arrival_bet,age=56) [T 0.47 P 0.00 B 14.07]
t=6949 A1 observe() -> ok +22t [T 0.36 P 0.00 B 14.02]
t=6967 A1 observe() -> ok +18t [T 0.27 P 0.00 B 13.97]
t=6987 A1 observe() -> ok +20t [T 0.17 P 0.00 B 13.93]
t=7008 A1 observe() -> ok +21t [T 0.07 P 0.00 B 13.88]
t=7038 A1 observe() -> ok +30t [T 0.00 P 0.00 B 13.81]
t=7061 A1 observe() -> ok +23t [T 0.00 P 0.00 B 13.76]
t=7081 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.99 B 13.71]
t=7122 A0 observe() -> ok +40t [T 0.00 P 2.66 B 13.62]
