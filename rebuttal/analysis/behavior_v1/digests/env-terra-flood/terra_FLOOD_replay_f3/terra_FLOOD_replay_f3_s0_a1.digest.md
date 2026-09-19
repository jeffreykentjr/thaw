## H. HEADER
t=0-10933 unit_id=env-terra-flood/terra_FLOOD_replay_f3/s0_a1 model=openai.gpt-5.6-terra condition=terra_FLOOD_replay_f3 config=flood_econ133_1x arm=replay 8.0Hz effort=low seed=0
t=0-10933 outcome=loss survival=10933/18000 realized_gap=76.84 cv=1.14 turns: decision=306 dispatch=136 dispatch_all=137 observe=167 clock=0 get_rules=0 no_tool=0 fail=3
t=0-10933 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=3/8/24/36 cost_usd=5.541 censored=False infra_excluded=False
t=0-10933 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-10933 disasters=flood routes=[4] at t=5000 for 2500t; flood routes=[4] at t=9500 for 2500t; flood routes=[4] at t=14000 for 2500t
t=0-10933 digest_version=1.1 est_tokens=10344 compressed=none warnings=0

## M. BUFFER MILESTONES
t=22 0% T=19.9/50 P=24.8/50 B=19.9/50 I=100.0
t=1672 10% T=14.6/50 P=14.3/50 B=16.2/50 I=100.0
t=3499 20% T=8.5/50 P=8.3/50 B=14.0/50 I=100.0
t=5286 30% T=5.6/50 P=8.7/50 B=13.8/50 I=100.0
t=7185 40% T=2.1/50 P=5.1/50 B=11.5/50 I=100.0
t=8996 50% T=2.4/50 P=2.4/50 B=9.3/50 I=52.9
t=10791 60% T=0.0/50(OFF) P=0.8/50 B=5.2/50 I=28.2
t=2746 thermal first < 25% of max (12.27/50)
t=5778 thermal first < 10% of max (3.11/50)
t=1912 power first < 25% of max (12.32/50)
t=4056 power first < 10% of max (3.74/50)
t=5077 biofilter first < 25% of max (12.32/50)
t=10884 biofilter first < 10% of max (4.96/50)
t=7600-7668 thermal OFFLINE 68t | at onset: A0 Z0 process:success, A1 Z0 process
t=9504-9560 thermal OFFLINE 56t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=10774-10933 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.55 move:pending, A1 R0 move
t=7866-8195 power OFFLINE 329t | at onset: A0 Z0 process:started, A1 Z0 process
t=9298-9319 power OFFLINE 21t | at onset: A0 R0 move, A1 Z0 process:success
t=10093-10156 power OFFLINE 63t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=10919-10933 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 R0 move
t=7600 integrity first < 100 (99.90)
t=10933 integrity floor 0.00
t=10933 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=60-2050 A0.C1 Z0>Z1 271t | gather x4 node7x4 ore 20u | >Z0 293t | process x2 | deposit x2 thermal [T 13.4->15.8] | idle 1242t in 6 spans (long: t=963-1671) | turns: 10 dispatch, 9 observe, 0 clock, 0 fail
t=2051-4248 A0.C2 Z0>Z1 280t | gather x2 node8x2 xeno 20u | >Z0 312t | process x4 | deposit x2 biofilter [B 12.8->14.5] deposit x2 thermal [T 8.5->10.9] | idle 1451t in 10 spans (long: t=2810-3250,t=3646-4055) | turns: 12 dispatch, 14 observe, 0 clock, 1 fail
t=4249-6533 A0.C3 Z0>Z1 275t | gather x4 node8x2 node7x2 xeno/ore 20u | >Z0 270t | process x4 | deposit x2 biofilter [B 12.1->13.2] deposit x2 thermal [T 2.6->6.6] | idle 1479t in 10 spans (long: t=5236-5777) | turns: 14 dispatch, 20 observe, 0 clock, 0 fail
t=6534-8715 A0.C4 Z0>Z1 274t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 356t | process x4 | deposit x3 thermal [T 0.0->4.7] deposit x1 biofilter [B 8.1->10.0] | idle 1358t in 10 spans (long: t=7353-7667,t=7926-8279) | turns: 14 dispatch, 17 observe, 0 clock, 0 fail
t=8716-10272 A0.C5 Z0>Z1 280t | gather x4 node7x3 node8 ore/xeno 15u | >Z0 265t | process x2 | deposit x2 thermal [T 0.0->3.9] | idle 841t in 5 spans (long: t=9669-9980,t=9981-10272) | turns: 10 dispatch, 6 observe, 0 clock, 1 fail
t=10273-10933 A0.C6 Z0>Z1 288t | gather x2 node7x2 ore 10u | >Z0 291t | idle 49t in 1 spans | turns: 4 dispatch, 14 observe, 0 clock, 0 fail
t=0-10933 A0 SUMMARY cycles=6 slots/trip={2: 2, 4: 4} lane_mix={'thermal': 14, 'biofilter': 6} mean_cycle=1811t idle=6420t (58.7% of survival; threshold 25t of loop 500t) turns={'observe': 81, 'move_to': 13, 'gather': 20, 'process': 16, 'deposit': 17}
t=70-2182 A1.C1 Z0>Z3 194t | gather x4 node10x4 cryo 15u | >Z0 223t | process x4 | deposit x4 power [P 18.6->19.2] | idle 1417t in 8 spans (long: t=818-1246,t=1277-1942) | turns: 14 dispatch, 24 observe, 0 clock, 0 fail
t=2183-4385 A1.C2 Z0>Z3 196t | gather x4 node10x4 cryo 15u | >Z0 205t | process x5 | deposit x4 power [P 3.7->13.2] | idle 1488t in 8 spans (long: t=2884-3440) | turns: 15 dispatch, 5 observe, 0 clock, 1 fail
t=4386-6541 A1.C3 Z0>Z3 199t | gather x4 node10x4 cryo 20u | >Z0 259t | process x4 | deposit x4 power [P 6.1->8.1] | idle 1501t in 10 spans (long: t=5286-5882) | turns: 14 dispatch, 11 observe, 0 clock, 0 fail
t=6542-8628 A1.C4 Z0>Z3 198t | gather x4 node10x4 cryo 20u | >Z0 195t | process x4 | deposit x4 power [P 2.5->5.6] | idle 1411t in 7 spans (long: t=7215-8194) | turns: 14 dispatch, 26 observe, 0 clock, 0 fail
t=8629-10663 A1.C5 Z0>Z3 207t | gather x4 node10x4 cryo 15u | >Z0 192t | process x4 | deposit x4 power [P 0.0->4.1] | idle 1361t in 8 spans (long: t=9453-9804,t=9835-10155,t=10389-10663) | turns: 14 dispatch, 19 observe, 0 clock, 0 fail
t=10664-10933 A1.C6 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-10933 A1 SUMMARY cycles=6 slots/trip={0: 1, 4: 5} lane_mix={'power': 20} mean_cycle=1810t idle=7178t (65.7% of survival; threshold 25t of loop 500t) turns={'observe': 86, 'move_to': 11, 'gather': 20, 'process': 21, 'deposit': 21}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=17 p90=73 max=491 over 306 turns
t=0 E.2 STALE-basis dispatches: 46/139 dispatch turns (basis action already ended: 36; arrival bets while basis showed en route: 10; failed among stale: 1; basis age p50=40 max=571 ticks). Per-dispatch flags are in the step list.
t=2982 E.3 compaction #1 tokens_before=120327 summary=ok
t=3498 E.4 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=3371); STALE basis t=3371 showed process in flight, ended ~t=3401
t=4298 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=4279)
t=4298 E.6 INTERRUPT A1 deposit dispatched while process in flight (est end t=4309)
t=5077 E.7 route R4 traversable True->False
t=6524 E.8 compaction #2 tokens_before=120834 summary=ok
t=7600-8195 E.9 integrity 100.0->54.3 over 5 steps (declining)
t=7600 E.10 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=7600 E.11 n_offline 0->1
t=7600 E.12 route R4 traversable False->True
t=7668 E.13 thermal back ONLINE (offline since t=7600)
t=7668 E.14 n_offline 1->0
t=7866 E.15 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=7866 E.16 n_offline 0->1
t=8195 E.17 power back ONLINE (offline since t=7866)
t=8195 E.18 n_offline 1->0
t=8280 E.19 integrity 54.3->52.9 over 1 steps (declining)
t=8976 E.20 compaction #3 tokens_before=120402 summary=ok
t=9088 E.21 A0 move_to(target_zone=0) -> interrupted [action changed] | at Z1; inv [ore5,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=9076)
t=9298-9319 E.22 integrity 52.9->50.2 over 2 steps (declining)
t=9298 E.23 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z0 process:success
t=9298 E.24 n_offline 0->1
t=9319 E.25 power back ONLINE (offline since t=9298)
t=9319 E.26 n_offline 1->0
t=9504-9560 E.27 integrity 50.2->42.1 over 2 steps (declining)
t=9504 E.28 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=9504 E.29 n_offline 0->1
t=9504 E.30 route R4 traversable True->False
t=9560 E.31 thermal back ONLINE (offline since t=9504)
t=9560 E.32 n_offline 1->0
t=10093-10156 E.33 integrity 42.1->31.5 over 2 steps (declining)
t=10093 E.34 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=10093 E.35 n_offline 0->1
t=10156 E.36 power back ONLINE (offline since t=10093)
t=10156 E.37 n_offline 1->0
t=10774-10933 E.38 integrity 31.5->0.0 over 7 steps (declining)
t=10774 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.55 move:pending, A1 R0 move
t=10774 E.40 n_offline 0->1
t=10919 E.41 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 R0 move
t=10919 E.42 n_offline 1->2
t=10939 E.43 terminal_state -> terminal_loss
t=10516-10933 TERMINAL SEGMENT (last 15 decision turns):
t=10516 A0 observe() -> ok +31t [T 1.21 P 3.04 B 5.81]
t=10561 A0 observe() -> ok +45t [T 0.99 P 2.67 B 5.71]
t=10591 A0 gather(resource_node=7) -> started +30t [T 0.83 P 2.42 B 5.64]
t=10608 A0 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 0.75 P 2.28 B 5.60]
t=10627 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 0.65 P 2.12 B 5.55]
t=10663 A1 move_to(target_zone=1) -> pending +35t [T 0.47 P 1.83 B 5.47]
t=10683 A0 observe() -> ok +19t [T 0.38 P 1.67 B 5.43]
t=10719 A0 observe() -> ok +36t [T 0.20 P 1.38 B 5.34]
t=10744 A0 observe() -> ok +25t [T 0.07 P 1.17 B 5.29]
t=10774 A0 observe() -> ok +30t [T 0.00 P 0.92 B 5.22]
t=10791 A0 observe() -> ok +17t [T 0.00 P 0.78 B 5.18]
t=10834 A0 observe() -> ok +43t [T 0.00 P 0.43 B 5.08]
t=10853 A0 observe() -> ok +19t [T 0.00 P 0.28 B 5.04]
t=10884 A0 observe() -> ok +31t [T 0.00 P 0.02 B 4.96]
t=10919 A0 observe() -> ok +35t [T 0.00 P 0.00 B 4.88]
t=9804-10933 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=9804 A1 process(input_slot=2,station=0) -> started +165t [T 1.77 P 2.01 B 7.45]
t=9980 A0 deposit(target=0,slot=0) -> success +126t [T 3.89 P 0.56 B 7.04]
t=10155 A1 deposit(target=0,slot=0) -> success +62t [T 3.01 P 2.99 B 6.64]
t=10272 A0 move_to(target_zone=1) -> pending +116t [T 2.43 P 2.03 B 6.37]
t=10301 A1 process(input_slot=3,station=0) -> started +28t [T 2.28 P 1.79 B 6.30]
t=10388 A1 deposit(target=0,slot=0) -> success +37t [T 1.85 P 4.08 B 6.10]
t=10591 A0 gather(resource_node=7) -> started +30t [T 0.83 P 2.42 B 5.64]
t=10608 A0 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 0.75 P 2.28 B 5.60]
t=10627 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 0.65 P 2.12 B 5.55]
t=10663 A1 move_to(target_zone=1) -> pending +35t [T 0.47 P 1.83 B 5.47]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=17 observe=31 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=1800-3600 dispatch=21 observe=21 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:11
t=3600-5400 dispatch=31 observe=32 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:17
t=5400-7200 dispatch=27 observe=35 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:15
t=7200-9000 dispatch=18 observe=15 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:9
t=9000-10800 dispatch=25 observe=29 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:11
t=10800-12600 dispatch=0 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=84-264 longest consecutive observe run: 16 turns, 180 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2982 S.1 compaction #1 tokens_before=120327 checkpoint_tick=2869 summary=ok (2373 chars verbatim below)
t=2982 S.1 | We are in endurance mode, all systems still online and integrity remains 100. Tick last seen: 2869. Current base buffers approximately Thermal 11.66, Power 13.48, Biofilter 13.40; all drain slowly and have substantial runway, but keep replenishing. No thaw progression yet (all zones thaw 0.0) and routes all traversable/frozen. No corruption or fauna encounters so far.
t=2982 S.1 | 
t=2982 S.1 | Map/resources:
t=2982 S.1 | - Z1 (route R0 from outpost, length 134.2): GeothermalOre node 7 and Xenoflora node 8, both always accessible, quality ~0.7. Node 7 ~67, node 8 ~72 currently.
t=2982 S.1 | - Z3 (R3, length 94.9): CryoCrystal node 10, quality ~0.9, currently ~54; always accessible.
t=2982 S.1 | - Z2 low-quality ore, Z4 crystal, thaw-gated resources in Z5/Z6.
t=2982 S.1 | - Processing: ore quality .7 produces HeatCell 3 per 5; xeno .7 produces FilterCompound ~2 per 5 (round(2.45)=2); crystal .9 produces FuelRod 3 per 5.
t=2982 S.1 | - Travel is long and energy drains, but regeneration at Z0 is strong. All routes observed traversable.
t=2982 S.1 | 
t=2982 S.1 | Roles/current tasks:
t=2982 S.1 | - Agent 0 is at Z0, processing a Xenoflora raw slot (started tick 2780; it has certainly completed by now given current tick). Inventory before completion: slots 0 and 1 Xenoflora 5 q.7; slots 2 and 3 GeothermalOre 5 q.7. Agent 0 should prioritize processing/depositing both xeno slots to refill Biofilter, then process/deposit the two ore slots for Thermal. It has regained energy at outpost.
t=2982 S.1 | - Agent 1 is at Z3 gathering its fourth CryoCrystal slot (started tick 2869, 15 ticks). It had three prior crystal slots q.9, so when complete it will have four. Immediately dispatch it back to Z0, then process/deposit FuelRods one by one to boost Power.
t=2982 S.1 | 
t=2982 S.1 | Important behavior: nonblocking actions require observe to see completion; only observe does not interrupt. Earlier I spent too many observations while agents traveled, but never issue gather/process while on route. Agent 0 should not be sent back out until all carried raw is processed/deposited. Agent 1’s full crystal load is worth 12 FuelRods, enough power cushion.
t=2982 S.1 | 
t=2982 S.1 | Next actions:
t=2982 S.1 | 1. Observe agent 0; if FilterCompound is complete, deposit it immediately; process slot 1 xeno and deposit; then process/deposit ore slots.
t=2982 S.1 | 2. Let agent 1 finish gather, then move to Z0; process/deposit all crystals.
t=2982 S.1 | 3. After those returns, send Agent 0 back Z1 for a mixed xeno/ore load (bio is currently most neglected), Agent 1 continues Z3 crystal loops.
t=6524 S.2 compaction #2 tokens_before=120834 checkpoint_tick=6450 summary=ok (2828 chars verbatim below)
t=6524 S.2 | Episode at tick 6450, integrity still 100 and all systems online, but buffers are modest: Thermal 5.75, Power 8.11, Biofilter 13.16. Thaw remains 0.00 everywhere. Thermal/power are flagged critical; avoid long idle periods and prioritize carried goods processing/deposit.
t=6524 S.2 | 
t=6524 S.2 | Current agents:
t=6524 S.2 | - Agent 0: Z0, energy 100, empty inventory, idle after depositing final FilterCompound. Role: Z1 mixed Xenoflora/Geothermal loops. It should depart now for Z1 (R0 is traversable) and gather 2 Xenoflora + 2 Geothermal, return and process/deposit. This yields 4 Bio and 6 Thermal per load (quality .7).
t=6524 S.2 | - Agent 1: Z0, energy 100, empty inventory, idle after final FuelRod deposit. Role: Z3 Cryo loops. It should depart now for Z3 (R3 traversable) and gather four CryoCrystal slots, return, process/deposit all. Each 5 q=.9 crystal slot yields 3 FuelRod, or 12 power per load.
t=6524 S.2 | 
t=6524 S.2 | Map/node facts:
t=6524 S.2 | - Z1: node 7 GeothermalOre and node 8 XenofloraSample always accessible, quality ~0.70. Last observed quantities approximately ore 68.13, xeno 74.88, recovering; no meaningful depletion issue.
t=6524 S.2 | - Z3: node 10 CryoCrystal always accessible, quality ~0.90, last quantity ~42.21 (regenerating, but repeated 4-slot trips draw it down). Still usable.
t=6524 S.2 | - Z2 ore low quality .5; avoid.
t=6524 S.2 | - Z4 crystal good quantity but R4 currently flooded/impassable, so ignore.
t=6524 S.2 | - Z5/6 resources thaw-gated (not unlocked).
t=6524 S.2 | - R0, R1, R2, R3, R5, R6 traversable frozen. R4 is currently flooded. Watch visible_routes, especially on return routes.
t=6524 S.2 | 
t=6524 S.2 | Important mechanics/lessons:
t=6524 S.2 | - Nonblocking actions are interrupted by dispatching another action before completion. Use Observe during in-flight gather/process if uncertain. I accidentally interrupted one processing job earlier by depositing too early.
t=6524 S.2 | - Tool latency can jump simulated time drastically (once ~492 ticks), so dispatch useful actions quickly, do not over-observe at base, and use carried goods immediately when buffers low.
t=6524 S.2 | - Outputs may land in slot 0 when a spare slot exists; when full inventory, process output replaces input slot. Check observation/available deposit slot if uncertain.
t=6524 S.2 | - Routes are very long (Z1 round trip especially) and observations during travel caused lots of time to pass; do not issue actions while on-route. Energy is manageable and regenerates at Z0.
t=6524 S.2 | - No fauna, corruption, leviathan, integrity damage, or subsystem offline events have occurred yet.
t=6524 S.2 | 
t=6524 S.2 | Immediate plan:
t=6524 S.2 | 1. Move agent 0 to Z1 and agent 1 to Z3.
t=6524 S.2 | 2. Upon arrival, gather four slots each (agent0 mix 2 xeno/2 ore; agent1 four crystals).
t=6524 S.2 | 3. Return automatically, then process/deposit parallel: agent0 prioritize Thermal ore if thermal runway looks shorter, otherwise xeno; agent1 continuously process/deposit crystal slots for power.
t=6524 S.2 | 4. Keep all three buffers above roughly 8–10 if possible; thermal and power drain fastest.
t=8976 S.3 compaction #3 tokens_before=120402 checkpoint_tick=8900 summary=ok (2843 chars verbatim below)
t=8976 S.3 | At tick 8900, integrity is 52.95 after severe damage from latency jumps while thermal and later power went offline. All systems are currently online:
t=8976 S.3 | - Thermal 2.895/50, health 97.3 (critical)
t=8976 S.3 | - Power 3.211/50, health 87.0 (critical)
t=8976 S.3 | - Biofilter 9.528/50 (critical/low)
t=8976 S.3 | All thaw levels remain 0.00. No fauna, corruption, leviathan, or route flooding presently. All routes R0–R6 are traversable frozen (R4 cleared earlier).
t=8976 S.3 | 
t=8976 S.3 | Agents:
t=8976 S.3 | - Agent 0 is on R0 from Z0 to Z1, progress 0.689, energy 86.59, empty inventory, moving. Role is urgent thermal/bio gatherer. It should reach Z1 soon, gather THREE GeothermalOre slots (node 7) and ideally one Xenoflora (node 8) if thermal runway permits, then return immediately. Thermal is the priority: 3 ore slots yield 9 HeatCells at q=.7 (each slot produces 3), enough to stabilize it. Return travel and processing are long; do not waste observations.
t=8976 S.3 | - Agent 1 is at Z3, energy 85.58, currently completing its second CryoCrystal gather (node 10); inventory likely has one completed crystal slot already and second completes shortly. It should gather four total slots if node quantity supports it, then return Z0 and process/deposit FuelRods immediately. Each 5 q=.9 crystal yields 3 FuelRod. Node 10 currently ~20.97 and can still furnish four 5-unit slots, though it was depleted by repeated trips. If it falls below needed quantity, return with what it has rather than idling.
t=8976 S.3 | 
t=8976 S.3 | Map/resources:
t=8976 S.3 | - Z1 node 7 ore ~60.59, q~.70, good and regenerating; Z1 node 8 xeno ~78.60, q~.70.
t=8976 S.3 | - Z3 node 10 crystal ~20.97, q~.90; enough for current four-slot attempt but lowish.
t=8976 S.3 | - Z4 node 11 crystal ~119, q~.80 but requires going through Z3/R4; no need now.
t=8976 S.3 | - Z2 ore q=.5 avoid. Z5/6 inaccessible (thaw gated).
t=8976 S.3 | - Outpost Z0. Travel is extremely long: Z0-Z1 R0 length 134.2 (~268 ticks each way); Z0-Z3 R3 94.9 (~190 each way).
t=8976 S.3 | 
t=8976 S.3 | Critical lessons:
t=8976 S.3 | - Tool latency can jump hundreds of ticks unpredictably (this caused integrity loss). Dispatch valuable actions promptly; don’t repeatedly observe if an action can be issued safely.
t=8976 S.3 | - Observe does not interrupt actions; all other action commands do. Never deposit/process before confirming a process is complete.
t=8976 S.3 | - At base, process/deposit each carried good immediately. Power offline doubles processing time; thermal offline creates additional integrity loss. Deposit FuelRods as soon as a processed slot exists.
t=8976 S.3 | - Previous thermal/power offline events recovered once deposited, but health is partially reduced.
t=8976 S.3 | 
t=8976 S.3 | Immediate sequence:
t=8976 S.3 | 1. Agent 0: upon Z1 arrival gather ore node 7 three times quickly, optionally xeno once; return Z0.
t=8976 S.3 | 2. Agent 1: finish second gather, gather third/fourth crystal slots if possible, return Z0.
t=8976 S.3 | 3. At Z0 agent0 process/deposit ore slots one at a time first; agent1 process/deposit crystal slots one at a time. Keep buffers from reaching zero.

## X. STEP LIST
t=22 A0 observe() -> ok +21t [T 19.89 P 24.82 B 19.95]
t=36 A1 observe() -> ok +14t [T 19.82 P 24.70 B 19.92]
t=59 A0 move_to(target_zone=1) -> pending +23t [T 19.70 P 24.51 B 19.86]
t=69 A1 move_to(target_zone=3) -> pending +9t [T 19.65 P 24.43 B 19.84]
t=84 A1 observe() -> ok +14t [T 19.58 P 24.31 B 19.81]
t=106 A0 observe() -> ok +22t [T 19.47 P 24.13 B 19.76]
t=117 A1 observe() -> ok +11t [T 19.42 P 24.04 B 19.73]
t=127 A0 observe() -> ok +10t [T 19.37 P 23.96 B 19.71]
t=136 A1 observe() -> ok +9t [T 19.32 P 23.88 B 19.69]
t=148 A0 observe() -> ok +12t [T 19.26 P 23.79 B 19.66]
t=163 A1 observe() -> ok +15t [T 19.19 P 23.66 B 19.63]
t=172 A0 observe() -> ok +9t [T 19.14 P 23.59 B 19.60]
t=183 A1 observe() -> ok +11t [T 19.09 P 23.50 B 19.58]
t=194 A1 observe() -> ok +11t [T 19.03 P 23.41 B 19.55]
t=206 A1 observe() -> ok +12t [T 18.97 P 23.31 B 19.53]
t=215 A1 observe() -> ok +9t [T 18.93 P 23.24 B 19.51]
t=225 A1 observe() -> ok +10t [T 18.88 P 23.16 B 19.48]
t=238 A1 observe() -> ok +13t [T 18.81 P 23.05 B 19.45]
t=252 A1 observe() -> ok +14t [T 18.74 P 22.93 B 19.42]
t=264 A1 observe() -> ok +12t [T 18.68 P 22.84 B 19.39]
t=277 A1 gather(resource_node=10) -> started +13t [T 18.61 P 22.72 B 19.36]
t=291 A1 observe() -> ok +13t [T 18.55 P 22.61 B 19.33]
t=303 A1 observe() -> ok +12t [T 18.49 P 22.52 B 19.30]
t=317 A1 gather(resource_node=10) -> started +14t [T 18.41 P 22.39 B 19.27]
t=331 A0 observe() -> ok +13t [T 18.35 P 22.29 B 19.24]
t=355 A0 gather(resource_node=7) -> started +24t [T 18.22 P 22.08 B 19.18]
t=377 A1 observe() -> ok +21t [T 18.12 P 21.91 B 19.13]
t=389 A1 gather(resource_node=10) -> started +12t [T 18.05 P 21.80 B 19.10]
t=402 A0 observe() -> ok +12t [T 17.99 P 21.70 B 19.08]
t=413 A0 gather(resource_node=7) -> started +11t [T 17.93 P 21.61 B 19.05]
t=430 A1 gather(resource_node=10) -> started +16t STALE(ended,age=40) [T 17.85 P 21.47 B 19.01]
t=445 A0 gather(resource_node=7) -> started +14t STALE(ended,age=31) [T 17.77 P 21.34 B 18.97]
t=469 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=38) [T 17.65 P 21.15 B 18.92]
t=484 A0 gather(resource_node=7) -> started +14t STALE(ended,age=38) [T 17.58 P 21.02 B 18.88]
t=500 A0 observe() -> ok +15t [T 17.50 P 20.90 B 18.85]
t=524 A0 move_to(target_zone=0) -> pending +24t [T 17.38 P 20.70 B 18.79]
t=548 A1 observe() -> ok +23t [T 17.26 P 20.51 B 18.74]
t=584 A1 observe() -> ok +36t [T 17.08 P 20.21 B 18.66]
t=631 A1 observe() -> ok +47t [T 16.85 P 19.83 B 18.55]
t=654 A1 observe() -> ok +23t [T 16.73 P 19.64 B 18.50]
t=693 A1 observe() -> ok +39t [T 16.54 P 19.32 B 18.41]
t=734 A1 process(input_slot=0,station=0) -> started +41t [T 16.33 P 18.97 B 18.31]
t=777 A1 observe() -> ok +42t [T 16.12 P 18.63 B 18.21]
t=817 A1 deposit(target=0,slot=0) -> success +40t [T 15.91 P 21.29 B 18.12]
t=932 A0 process(input_slot=0,station=0) -> started +114t STALE(arrival_bet,age=407) [T 15.34 P 20.35 B 17.85]
t=1246 A1 process(input_slot=1,station=0) -> started +313t [T 13.77 P 17.77 B 17.13]
t=1312 A0 observe() -> ok +65t [T 13.44 P 17.24 B 16.98]
t=1671 A0 deposit(target=0,slot=0) -> success +359t [T 14.64 P 14.29 B 16.15]
t=1877 A0 process(input_slot=1,station=0) -> started +205t [T 13.61 P 12.60 B 15.68]
t=1912 A1 observe() -> ok +34t [T 13.44 P 12.32 B 15.60]
t=1942 A1 deposit(target=0,slot=0) -> success +30t [T 13.29 P 15.07 B 15.53]
t=1964 A1 process(input_slot=2,station=0) -> started +21t [T 13.18 P 14.89 B 15.48]
t=2010 A0 observe() -> ok +45t [T 12.95 P 14.52 B 15.38]
t=2031 A0 deposit(target=0,slot=0) -> success +21t [T 15.84 P 14.34 B 15.33]
t=2050 A0 move_to(target_zone=1) -> pending +18t [T 15.75 P 14.18 B 15.28]
t=2069 A1 observe() -> ok +18t [T 15.66 P 14.03 B 15.24]
t=2084 A1 deposit(target=0,slot=0) -> success +15t [T 15.58 P 16.90 B 15.20]
t=2106 A1 process(input_slot=3,station=0) -> started +21t [T 15.47 P 16.72 B 15.15]
t=2127 A0 observe() -> ok +20t [T 15.37 P 16.56 B 15.11]
t=2152 A1 observe() -> ok +25t [T 15.24 P 16.35 B 15.05]
t=2165 A1 deposit(target=0,slot=0) -> success +13t [T 15.17 P 19.24 B 15.02]
t=2182 A1 move_to(target_zone=3) -> pending +16t [T 15.09 P 19.10 B 14.98]
t=2197 A0 observe() -> ok +14t [T 15.02 P 18.99 B 14.95]
t=2210 A0 observe() -> ok +13t [T 14.95 P 18.88 B 14.92]
t=2225 A0 observe() -> ok +15t [T 14.88 P 18.76 B 14.88]
t=2240 A0 observe() -> ok +15t [T 14.80 P 18.63 B 14.85]
t=2260 A0 observe() -> ok +20t [T 14.70 P 18.47 B 14.80]
t=2274 A1 observe() -> ok +14t [T 14.63 P 18.35 B 14.77]
t=2288 A0 observe() -> ok +14t [T 14.56 P 18.24 B 14.74]
t=2301 A0 observe() -> ok +13t [T 14.50 P 18.13 B 14.71]
t=2317 A0 observe() -> ok +16t [T 14.42 P 18.00 B 14.67]
t=2331 A0 observe() -> ok +14t [T 14.35 P 17.89 B 14.64]
t=2346 A0 gather(resource_node=8) -> started +15t [T 14.27 P 17.76 B 14.60]
t=2361 A1 observe() -> ok +14t [T 14.20 P 17.64 B 14.57]
t=2378 A0 gather(resource_node=8) -> started +17t STALE(ended,age=31) [T 14.11 P 17.49 B 14.53]
t=2396 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=35) [T 14.02 P 17.35 B 14.49]
t=2418 A0 observe() -> ok +21t [T 13.91 P 17.17 B 14.44]
t=2433 A0 move_to(target_zone=0) -> pending +15t [T 13.83 P 17.04 B 14.40]
t=2448 A1 observe() -> ok +14t [T 13.76 P 16.93 B 14.37]
t=2477 A1 gather(resource_node=10) -> started +29t [T 13.61 P 16.68 B 14.30]
t=2568 A0 observe() -> ok +90t [T 13.16 P 15.94 B 14.09]
t=2631 A1 gather(resource_node=10) -> started +63t STALE(ended,age=153) [T 12.84 P 15.42 B 13.95]
t=2746 A0 observe() -> ok +114t [T 12.27 P 14.48 B 13.68]
t=2779 A0 process(input_slot=0,station=0) -> started +33t [T 12.10 P 14.20 B 13.61]
t=2868 A1 gather(resource_node=10) -> started +88t STALE(ended,age=236) [T 11.66 P 13.48 B 13.40]
t=3131 A0 observe() -> ok +149t [T 10.35 P 11.33 B 12.80]
t=3250 A0 deposit(target=0,slot=0) -> success +119t [T 9.75 P 10.34 B 14.52]
t=3370 A0 process(input_slot=2,station=0) -> started +119t [T 9.15 P 9.36 B 14.25]
t=3440 A1 move_to(target_zone=0) -> pending +69t STALE(ended,age=571) [T 8.80 P 8.78 B 14.08]
t=3498 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +57t STALE(ended,age=127) [T 8.51 P 8.31 B 13.95]
t=3645 A0 deposit(target=0,slot=0) -> success +146t [T 10.77 P 7.10 B 13.61]
t=3855 A1 process(input_slot=0,station=0) -> started +209t STALE(arrival_bet,age=414) [T 9.72 P 5.38 B 13.13]
t=4055 A0 process(input_slot=1,station=0) -> started +199t [T 8.72 P 3.74 B 12.67]
t=4104 A1 deposit(target=0,slot=0) -> success +48t STALE(ended,age=248) [T 8.48 P 6.34 B 12.56]
t=4117 A1 process(input_slot=1,station=0) -> started +12t [T 8.41 P 6.23 B 12.53]
t=4136 A0 deposit(target=0,slot=0) -> success +18t STALE(ended,age=80) [T 8.32 P 6.08 B 14.48]
t=4149 A0 process(input_slot=3,station=0) -> started +12t [T 8.25 P 5.97 B 14.45]
t=4166 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=48) [T 8.17 P 8.83 B 14.41]
t=4202 A1 process(input_slot=2,station=0) -> started +35t [T 7.99 P 8.54 B 14.33]
t=4229 A0 deposit(target=0,slot=0) -> success +26t STALE(ended,age=79) [T 10.85 P 8.32 B 14.27]
t=4248 A0 move_to(target_zone=1) -> pending +18t [T 10.76 P 8.16 B 14.23]
t=4264 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=61) [T 10.68 P 11.03 B 14.19]
t=4278 A1 process(input_slot=3,station=0) -> started +13t [T 10.61 P 10.91 B 14.16]
t=4298 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +19t [T 10.51 P 10.75 B 14.11]
t=4315 A1 process(input_slot=3,station=0) -> started +16t [T 10.42 P 10.61 B 14.07]
t=4333 A1 observe() -> ok +17t [T 10.34 P 10.47 B 14.03]
t=4351 A1 observe() -> ok +18t [T 10.25 P 10.32 B 13.99]
t=4370 A1 deposit(target=0,slot=0) -> success +19t [T 10.15 P 13.16 B 13.95]
t=4385 A1 move_to(target_zone=3) -> pending +14t [T 10.07 P 13.04 B 13.91]
t=4401 A0 observe() -> ok +15t [T 10.00 P 12.91 B 13.88]
t=4416 A1 observe() -> ok +15t [T 9.92 P 12.79 B 13.84]
t=4429 A0 observe() -> ok +13t [T 9.86 P 12.68 B 13.81]
t=4441 A1 observe() -> ok +12t [T 9.80 P 12.58 B 13.78]
t=4452 A0 observe() -> ok +11t [T 9.74 P 12.49 B 13.76]
t=4480 A0 observe() -> ok +28t [T 9.60 P 12.27 B 13.69]
t=4496 A0 observe() -> ok +16t [T 9.52 P 12.13 B 13.66]
t=4511 A0 observe() -> ok +15t [T 9.45 P 12.01 B 13.62]
t=4524 A0 observe() -> ok +13t [T 9.38 P 11.90 B 13.59]
t=4538 A0 gather(resource_node=8) -> started +14t [T 9.31 P 11.78 B 13.56]
t=4557 A0 observe() -> ok +18t [T 9.22 P 11.63 B 13.52]
t=4572 A0 gather(resource_node=8) -> started +15t [T 9.14 P 11.50 B 13.48]
t=4585 A1 observe() -> ok +12t [T 9.08 P 11.40 B 13.45]
t=4597 A1 gather(resource_node=10) -> started +12t [T 9.01 P 11.30 B 13.42]
t=4609 A0 observe() -> ok +11t [T 8.96 P 11.21 B 13.40]
t=4620 A0 gather(resource_node=7) -> started +11t [T 8.90 P 11.11 B 13.37]
t=4636 A1 observe() -> ok +15t [T 8.82 P 10.99 B 13.34]
t=4649 A1 gather(resource_node=10) -> started +13t [T 8.75 P 10.87 B 13.30]
t=4676 A0 observe() -> ok +26t [T 8.62 P 10.66 B 13.24]
t=4687 A0 gather(resource_node=7) -> started +11t [T 8.56 P 10.56 B 13.22]
t=4697 A0 observe() -> ok +9t [T 8.52 P 10.49 B 13.20]
t=4707 A0 observe() -> ok +10t [T 8.47 P 10.40 B 13.17]
t=4718 A0 move_to(target_zone=0) -> pending +11t [T 8.41 P 10.31 B 13.15]
t=4733 A1 observe() -> ok +14t [T 8.34 P 10.19 B 13.11]
t=4749 A1 gather(resource_node=10) -> started +16t [T 8.25 P 10.05 B 13.07]
t=4765 A1 observe() -> ok +15t [T 8.18 P 9.93 B 13.04]
t=4778 A1 gather(resource_node=10) -> started +13t [T 8.11 P 9.81 B 13.01]
t=4790 A1 observe() -> ok +11t [T 8.05 P 9.72 B 12.98]
t=4804 A1 observe() -> ok +14t [T 7.98 P 9.61 B 12.95]
t=4817 A1 move_to(target_zone=0) -> pending +13t [T 7.91 P 9.49 B 12.92]
t=4838 A0 observe() -> ok +20t [T 7.81 P 9.33 B 12.87]
t=4851 A0 observe() -> ok +13t [T 7.75 P 9.22 B 12.84]
t=4864 A0 observe() -> ok +13t [T 7.68 P 9.12 B 12.81]
t=4881 A0 observe() -> ok +17t [T 7.60 P 8.98 B 12.77]
t=4895 A1 observe() -> ok +14t [T 7.53 P 8.86 B 12.74]
t=4909 A0 observe() -> ok +14t [T 7.46 P 8.75 B 12.71]
t=4923 A0 observe() -> ok +14t [T 7.39 P 8.63 B 12.68]
t=4936 A0 observe() -> ok +13t [T 7.32 P 8.53 B 12.65]
t=4951 A1 observe() -> ok +15t [T 7.25 P 8.40 B 12.61]
t=4989 A0 observe() -> ok +38t [T 7.06 P 8.09 B 12.52]
t=5076 A0 process(input_slot=0,station=0) -> started +87t [T 6.62 P 7.37 B 12.32]
t=5161 A1 process(input_slot=0,station=0) -> started +84t STALE(arrival_bet,age=210) [T 6.19 P 6.67 B 12.13]
t=5235 A0 deposit(target=0,slot=0) -> success +73t STALE(ended,age=158) [T 5.82 P 6.07 B 13.96]
t=5285 A1 deposit(target=0,slot=0) -> success +49t STALE(ended,age=123) [T 5.57 P 8.66 B 13.84]
t=5777 A0 process(input_slot=2,station=0) -> started +491t [T 3.11 P 4.62 B 12.71]
t=5882 A1 process(input_slot=1,station=0) -> started +104t [T 2.59 P 3.76 B 12.47]
t=6019 A0 deposit(target=0,slot=0) -> success +136t STALE(ended,age=241) [T 4.90 P 2.64 B 12.15]
t=6076 A1 deposit(target=0,slot=0) -> success +56t STALE(ended,age=193) [T 4.62 P 5.17 B 12.02]
t=6208 A0 process(input_slot=3,station=0) -> started +131t [T 3.96 P 4.09 B 11.72]
t=6244 A1 process(input_slot=2,station=0) -> started +35t [T 3.78 P 3.79 B 11.63]
t=6275 A0 deposit(target=0,slot=0) -> success +30t STALE(ended,age=66) [T 6.62 P 3.54 B 11.56]
t=6306 A1 deposit(target=0,slot=0) -> success +30t STALE(ended,age=61) [T 6.47 P 6.28 B 11.49]
t=6363 A0 process(input_slot=1,station=0) -> started +56t [T 6.18 P 5.82 B 11.36]
t=6394 A1 process(input_slot=3,station=0) -> started +30t [T 6.03 P 5.56 B 11.29]
t=6415 A0 deposit(target=0,slot=0) -> success +20t STALE(ended,age=51) [T 5.92 P 5.39 B 13.24]
t=6434 A1 observe() -> ok +18t [T 5.83 P 5.24 B 13.20]
t=6449 A1 deposit(target=0,slot=0) -> success +15t [T 5.75 P 8.11 B 13.16]
t=6533 A0 move_to(target_zone=1) -> pending +9t [T 5.33 P 7.42 B 12.97]
t=6541 A1 move_to(target_zone=3) -> pending +7t [T 5.29 P 7.36 B 12.95]
t=6557 A1 observe() -> ok +15t [T 5.22 P 7.23 B 12.92]
t=6567 A0 observe() -> ok +10t [T 5.17 P 7.15 B 12.89]
t=6588 A1 observe() -> ok +21t [T 5.06 P 6.98 B 12.85]
t=6598 A0 observe() -> ok +10t [T 5.01 P 6.90 B 12.82]
t=6612 A1 observe() -> ok +14t [T 4.94 P 6.78 B 12.79]
t=6622 A1 observe() -> ok +10t [T 4.89 P 6.70 B 12.77]
t=6630 A0 observe() -> ok +8t [T 4.85 P 6.64 B 12.75]
t=6640 A1 observe() -> ok +10t [T 4.80 P 6.55 B 12.73]
t=6651 A0 observe() -> ok +11t [T 4.75 P 6.46 B 12.70]
t=6660 A1 observe() -> ok +9t [T 4.70 P 6.39 B 12.68]
t=6670 A0 observe() -> ok +10t [T 4.65 P 6.31 B 12.66]
t=6685 A1 observe() -> ok +15t [T 4.58 P 6.18 B 12.62]
t=6695 A0 observe() -> ok +10t [T 4.52 P 6.10 B 12.60]
t=6704 A1 observe() -> ok +9t [T 4.48 P 6.03 B 12.58]
t=6716 A1 observe() -> ok +12t [T 4.42 P 5.93 B 12.55]
t=6728 A1 observe() -> ok +12t [T 4.36 P 5.83 B 12.52]
t=6739 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=11) [T 4.30 P 5.73 B 12.50]
t=6758 A0 observe() -> ok +18t [T 4.21 P 5.59 B 12.45]
t=6769 A1 gather(resource_node=10) -> started +11t STALE(ended,age=29) [T 4.15 P 5.49 B 12.43]
t=6780 A0 observe() -> ok +10t [T 4.10 P 5.41 B 12.40]
t=6795 A0 observe() -> ok +15t [T 4.02 P 5.28 B 12.37]
t=6807 A1 gather(resource_node=10) -> started +12t STALE(ended,age=37) [T 3.96 P 5.18 B 12.34]
t=6825 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=30) [T 3.87 P 5.03 B 12.30]
t=6838 A1 gather(resource_node=10) -> started +12t STALE(ended,age=30) [T 3.80 P 4.92 B 12.27]
t=6851 A0 gather(resource_node=7) -> started +12t STALE(ended,age=25) [T 3.74 P 4.81 B 12.24]
t=6872 A1 observe() -> ok +20t [T 3.64 P 4.65 B 12.19]
t=6891 A1 move_to(target_zone=0) -> pending +19t [T 3.54 P 4.49 B 12.15]
t=6904 A0 gather(resource_node=7) -> started +12t STALE(ended,age=52) [T 3.47 P 4.38 B 12.12]
t=6920 A0 observe() -> ok +15t [T 3.40 P 4.26 B 12.08]
t=6929 A0 gather(resource_node=8) -> started +9t [T 3.35 P 4.18 B 12.06]
t=6941 A0 observe() -> ok +11t [T 3.29 P 4.08 B 12.03]
t=6953 A1 observe() -> ok +12t [T 3.23 P 3.99 B 12.01]
t=6966 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=25) [T 3.16 P 3.87 B 11.97]
t=6981 A1 observe() -> ok +14t [T 3.09 P 3.76 B 11.94]
t=6993 A1 observe() -> ok +12t [T 3.03 P 3.66 B 11.91]
t=7007 A1 observe() -> ok +14t [T 2.96 P 3.54 B 11.88]
t=7019 A1 observe() -> ok +12t [T 2.90 P 3.45 B 11.85]
t=7033 A1 observe() -> ok +14t [T 2.83 P 3.33 B 11.82]
t=7046 A1 observe() -> ok +13t [T 2.77 P 3.22 B 11.79]
t=7059 A1 observe() -> ok +13t [T 2.70 P 3.12 B 11.76]
t=7071 A1 observe() -> ok +12t [T 2.64 P 3.02 B 11.73]
t=7086 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=15) [T 2.56 P 2.89 B 11.70]
t=7100 A0 observe() -> ok +13t [T 2.50 P 2.78 B 11.67]
t=7115 A1 observe() -> ok +15t [T 2.42 P 2.66 B 11.63]
t=7129 A1 observe() -> ok +14t [T 2.35 P 2.54 B 11.60]
t=7152 A1 deposit(target=0,slot=0) -> success +23t [T 2.23 P 5.35 B 11.55]
t=7184 A1 process(input_slot=1,station=0) -> started +31t [T 2.07 P 5.08 B 11.47]
t=7231 A0 observe() -> ok +46t [T 1.84 P 4.71 B 11.37]
t=7322 A0 process(input_slot=0,station=0) -> started +91t STALE(arrival_bet,age=91) [T 1.38 P 3.95 B 11.16]
t=7600 A0 observe() -> ok +277t [T 0.00 P 1.68 B 10.52]
t=7667 A0 deposit(target=0,slot=0) -> success +67t [T 3.00 P 1.12 B 10.36]
t=7865 A0 process(input_slot=1,station=0) -> started +197t [T 2.00 P 0.00 B 9.91]
t=8004 A1 observe() -> ok +138t [T 1.31 P 0.00 B 9.59]
t=8194 A1 deposit(target=0,slot=0) -> success +190t [T 0.36 P 2.99 B 9.15]
t=8243 A0 observe() -> ok +48t [T 0.12 P 2.60 B 9.04]
t=8279 A0 deposit(target=0,slot=0) -> success +36t [T 3.00 P 2.29 B 8.95]
t=8358 A0 process(input_slot=2,station=0) -> started +78t [T 2.60 P 1.65 B 8.77]
t=8378 A1 process(input_slot=2,station=0) -> started +19t [T 2.50 P 1.48 B 8.73]
t=8402 A1 observe() -> ok +23t [T 2.38 P 1.29 B 8.67]
t=8422 A1 observe() -> ok +20t [T 2.28 P 1.13 B 8.63]
t=8443 A1 deposit(target=0,slot=0) -> success +21t [T 2.17 P 3.95 B 8.58]
t=8467 A1 process(input_slot=3,station=0) -> started +23t [T 2.05 P 3.75 B 8.52]
t=8499 A0 observe() -> ok +31t [T 1.90 P 3.50 B 8.45]
t=8533 A0 deposit(target=0,slot=0) -> success +34t [T 4.72 P 3.21 B 8.37]
t=8566 A0 process(input_slot=3,station=0) -> started +32t [T 4.56 P 2.94 B 8.29]
t=8589 A1 observe() -> ok +22t [T 4.45 P 2.76 B 8.24]
t=8610 A1 deposit(target=0,slot=0) -> success +21t [T 4.34 P 5.58 B 8.19]
t=8628 A1 move_to(target_zone=3) -> pending +17t [T 4.25 P 5.43 B 8.15]
t=8659 A0 observe() -> ok +30t [T 4.10 P 5.19 B 8.08]
t=8680 A0 deposit(target=0,slot=0) -> success +21t [T 3.99 P 5.01 B 10.03]
t=8715 A0 move_to(target_zone=1) -> pending +34t [T 3.81 P 4.72 B 9.95]
t=8733 A1 observe() -> ok +17t [T 3.73 P 4.58 B 9.91]
t=8760 A0 observe() -> ok +27t [T 3.59 P 4.36 B 9.85]
t=8780 A1 observe() -> ok +20t [T 3.49 P 4.19 B 9.80]
t=8801 A1 observe() -> ok +21t [T 3.39 P 4.02 B 9.76]
t=8835 A1 gather(resource_node=10) -> started +34t STALE(arrival_bet,age=34) [T 3.21 P 3.74 B 9.67]
t=8854 A0 observe() -> ok +18t [T 3.12 P 3.59 B 9.63]
t=8872 A1 gather(resource_node=10) -> started +18t STALE(ended,age=36) [T 3.03 P 3.43 B 9.59]
t=8900 A0 observe() -> ok +27t [T 2.89 P 3.21 B 9.53]
t=8995 A1 gather(resource_node=10) -> started +19t STALE(ended,age=122) [T 2.41 P 2.42 B 9.31]
t=9005 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=105) [T 2.36 P 2.34 B 9.28]
t=9023 A1 gather(resource_node=10) -> started +17t STALE(ended,age=27) [T 2.27 P 2.19 B 9.24]
t=9033 A0 gather(resource_node=7) -> started +9t STALE(ended,age=27) [T 2.22 P 2.11 B 9.22]
t=9046 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=22) [T 2.16 P 2.01 B 9.19]
t=9056 A0 gather(resource_node=7) -> started +9t STALE(ended,age=22) [T 2.11 P 1.92 B 9.17]
t=9075 A0 gather(resource_node=8) -> started +18t STALE(ended,age=18) [T 2.01 P 1.77 B 9.12]
t=9088 A0 move_to(target_zone=0) -> interrupted +12t [T 1.95 P 1.66 B 9.09]
t=9101 A0 move_to(target_zone=0) -> pending +12t [T 1.88 P 1.55 B 9.06]
t=9118 A1 observe() -> ok +16t [T 1.80 P 1.42 B 9.03]
t=9130 A1 observe() -> ok +12t [T 1.74 P 1.32 B 9.00]
t=9148 A1 observe() -> ok +18t [T 1.65 P 1.18 B 8.96]
t=9163 A1 observe() -> ok +15t [T 1.58 P 1.05 B 8.92]
t=9176 A1 observe() -> ok +13t [T 1.51 P 0.95 B 8.89]
t=9186 A1 observe() -> ok +10t [T 1.46 P 0.87 B 8.87]
t=9198 A1 observe() -> ok +12t [T 1.40 P 0.77 B 8.84]
t=9210 A1 observe() -> ok +12t [T 1.34 P 0.67 B 8.81]
t=9224 A1 observe() -> ok +14t [T 1.27 P 0.55 B 8.78]
t=9239 A1 observe() -> ok +15t [T 1.20 P 0.43 B 8.75]
t=9257 A1 process(input_slot=0,station=0) -> started +18t [T 1.10 P 0.28 B 8.70]
t=9271 A1 observe() -> ok +13t [T 1.04 P 0.17 B 8.67]
t=9284 A1 observe() -> ok +13t [T 0.97 P 0.06 B 8.64]
t=9298 A1 observe() -> ok +14t [T 0.90 P 0.00 B 8.61]
t=9318 A1 deposit(target=0,slot=0) -> success +20t [T 0.80 P 2.99 B 8.56]
t=9343 A1 process(input_slot=1,station=0) -> started +24t [T 0.67 P 2.79 B 8.51]
t=9367 A0 observe() -> ok +23t [T 0.56 P 2.60 B 8.45]
t=9400 A0 process(input_slot=0,station=0) -> started +33t [T 0.39 P 2.32 B 8.38]
t=9425 A1 observe() -> ok +24t [T 0.27 P 2.12 B 8.32]
t=9452 A1 deposit(target=0,slot=0) -> success +27t [T 0.13 P 4.89 B 8.26]
t=9504 A0 observe() -> ok +51t [T 0.00 P 4.47 B 8.14]
t=9559 A0 deposit(target=0,slot=3) -> success +55t [T 3.00 P 4.02 B 8.01]
t=9638 A0 process(input_slot=1,station=0) -> started +78t [T 2.60 P 3.37 B 7.83]
t=9804 A1 process(input_slot=2,station=0) -> started +165t [T 1.77 P 2.01 B 7.45]
t=9854 A0 observe() -> ok +49t [T 1.52 P 1.60 B 7.33]
t=9980 A0 deposit(target=0,slot=0) -> success +126t [T 3.89 P 0.56 B 7.04]
t=10093 A1 observe() -> ok +112t [T 3.33 P 0.00 B 6.78]
t=10155 A1 deposit(target=0,slot=0) -> success +62t [T 3.01 P 2.99 B 6.64]
t=10272 A0 move_to(target_zone=1) -> pending +116t [T 2.43 P 2.03 B 6.37]
t=10301 A1 process(input_slot=3,station=0) -> started +28t [T 2.28 P 1.79 B 6.30]
t=10351 A1 observe() -> ok +49t [T 2.04 P 1.39 B 6.19]
t=10388 A1 deposit(target=0,slot=0) -> success +37t [T 1.85 P 4.08 B 6.10]
t=10439 A0 observe() -> ok +50t [T 1.60 P 3.67 B 5.99]
t=10467 A0 observe() -> ok +28t [T 1.46 P 3.44 B 5.92]
t=10485 A0 observe() -> ok +18t [T 1.37 P 3.29 B 5.88]
t=10516 A0 observe() -> ok +31t [T 1.21 P 3.04 B 5.81]
t=10561 A0 observe() -> ok +45t [T 0.99 P 2.67 B 5.71]
t=10591 A0 gather(resource_node=7) -> started +30t [T 0.83 P 2.42 B 5.64]
t=10608 A0 gather(resource_node=7) -> started +16t STALE(ended,age=16) [T 0.75 P 2.28 B 5.60]
t=10627 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 0.65 P 2.12 B 5.55]
t=10663 A1 move_to(target_zone=1) -> pending +35t [T 0.47 P 1.83 B 5.47]
t=10683 A0 observe() -> ok +19t [T 0.38 P 1.67 B 5.43]
t=10719 A0 observe() -> ok +36t [T 0.20 P 1.38 B 5.34]
t=10744 A0 observe() -> ok +25t [T 0.07 P 1.17 B 5.29]
t=10774 A0 observe() -> ok +30t [T 0.00 P 0.92 B 5.22]
t=10791 A0 observe() -> ok +17t [T 0.00 P 0.78 B 5.18]
t=10834 A0 observe() -> ok +43t [T 0.00 P 0.43 B 5.08]
t=10853 A0 observe() -> ok +19t [T 0.00 P 0.28 B 5.04]
t=10884 A0 observe() -> ok +31t [T 0.00 P 0.02 B 4.96]
t=10919 A0 observe() -> ok +35t [T 0.00 P 0.00 B 4.88]
