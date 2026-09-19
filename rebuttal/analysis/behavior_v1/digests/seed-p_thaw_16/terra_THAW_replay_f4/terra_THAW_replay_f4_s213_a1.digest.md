## H. HEADER
t=0-11695 unit_id=seed-p_thaw_16/terra_THAW_replay_f4/s213_a1 model=openai.gpt-5.6-terra condition=terra_THAW_replay_f4 config=thaw_econ133_1x arm=replay 16.0Hz effort=low seed=213
t=0-11695 outcome=loss survival=11695/18000 realized_gap=54.81 cv=0.86 turns: decision=402 dispatch=208 dispatch_all=208 observe=191 clock=0 get_rules=0 no_tool=0 fail=3
t=0-11695 compactions=5 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=7/22/42/53 cost_usd=7.608 censored=False infra_excluded=False
t=0-11695 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-11695 thaw_rate=8.33e-06 (zones requiring thaw>=0.5: Z5,Z6)
t=0-11695 digest_version=1.1 est_tokens=13779 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.9/50 P=24.8/50 B=19.9/50 I=100.0
t=1800 10% T=17.0/50 P=22.2/50 B=15.8/50 I=100.0
t=3592 20% T=16.8/50 P=25.2/50 B=15.6/50 I=100.0
t=5400 30% T=16.3/50 P=27.7/50 B=15.3/50 I=100.0
t=7195 40% T=12.6/50 P=23.6/50 B=18.8/50 I=100.0
t=8985 50% T=14.4/50 P=12.9/50 B=20.1/50 I=100.0
t=10778 60% T=9.6/50 P=2.0/50 B=17.1/50 I=72.2
t=6126 thermal first < 25% of max (12.45/50)
t=11533 thermal first < 10% of max (4.83/50)
t=8715 power first < 25% of max (12.47/50)
t=10013 power first < 10% of max (4.86/50)
t=4918 biofilter first < 25% of max (12.46/50)
t=10513-10778 power OFFLINE 265t | at onset: A0 R3>Z0@0.56 move:pending, A1 R0 move
t=11006-11695 power OFFLINE until death/horizon | at onset: A0 Z5 move:success, A1 Z0 process
t=10513 integrity first < 100 (98.60)
t=11695 integrity floor 0.00
t=11695 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=72-1169 A0.C1 Z0>Z1 294t | gather x4 node7x4 ore 15u | >Z0 277t | process x2 | deposit x2 thermal [T 15.4->20.5] | idle 403t in 8 spans | turns: 10 dispatch, 5 observe, 0 clock, 0 fail
t=1170-2539 A0.C2 Z0>Z1 291t | gather x2 node8x2 xeno 15u | >Z0 286t | process x4 | deposit x2 biofilter [B 15.6->19.2] deposit x2 thermal [T 14.8->19.4] | idle 651t in 10 spans | turns: 12 dispatch, 17 observe, 0 clock, 0 fail
t=2540-3982 A0.C3 Z0>Z1 300t | gather x4 node7x4 ore 15u | >Z0 293t | process x4 | deposit x4 thermal [T 14.6->23.9] | idle 668t in 12 spans | turns: 14 dispatch, 10 observe, 0 clock, 0 fail
t=3983-5540 A0.C4 Z0>Z1 271t | gather x4 node8x4 xeno 15u | >Z0 283t | process x4 | deposit x4 biofilter [B 12.2->19.0] | idle 783t in 12 spans | turns: 14 dispatch, 8 observe, 0 clock, 0 fail
t=5541-6860 A0.C5 Z0>Z1 286t | gather x4 node8x2 node7x2 xeno/ore 15u | >Z0 271t | process x4 | deposit x2 thermal [T 11.5->16.3] deposit x2 biofilter [B 16.1->19.7] | idle 495t in 8 spans | turns: 14 dispatch, 10 observe, 0 clock, 0 fail
t=6861-8294 A0.C6 Z0>Z1 283t | gather x4 node7x4 ore 20u | >Z0 272t | process x4 | deposit x4 thermal [T 9.8->18.6] | idle 581t in 8 spans (long: t=7993-8252) | turns: 14 dispatch, 17 observe, 0 clock, 0 fail
t=8295-8984 A0.C7 Z0>Z3 212t | gather x1 node10 cryo | >Z0 206t | process x1 | deposit x1 power [P 10.5->13.2] | idle 260t in 5 spans | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=8985-10149 A0.C8 Z0>Z1 297t | gather x4 node7x4 ore 20u | >Z0 283t | process x2 | deposit x2 thermal [T 8.7->13.6] | idle 477t in 9 spans | turns: 10 dispatch, 12 observe, 0 clock, 0 fail
t=10150-10823 A0.C9 Z0>Z3 189t | gather x1 node10 cryo 14u | >Z0 198t | process x1 | deposit x1 power [P 0.0->2.0] | idle 194t in 4 spans | turns: 5 dispatch, 12 observe, 0 clock, 0 fail
t=10824-11695 A0.C10 Z0>Z5 182t | gather x2 node13x2 cryo 20u | >Z0 274t | process x1 | idle 365t in 4 spans | turns: 5 dispatch, 10 observe, 0 clock, 0 fail
t=0-11695 A0 SUMMARY cycles=10 slots/trip={1: 2, 2: 2, 4: 6} lane_mix={'thermal': 18, 'biofilter': 8, 'power': 4} mean_cycle=1161t idle=4877t (41.7% of survival; threshold 25t of loop 500t) turns={'observe': 106, 'move_to': 20, 'gather': 30, 'process': 27, 'deposit': 26}
t=85-1232 A1.C1 Z0>Z3 202t | gather x4 node10x4 cryo 15u | >Z0 193t | process x4 | deposit x4 power [P 18.8->27.2] | idle 513t in 12 spans | turns: 14 dispatch, 12 observe, 0 clock, 1 fail
t=1233-2662 A1.C2 Z0>Z3 228t | gather x4 node10x4 cryo 15u | >Z0 190t | process x4 | deposit x4 power [P 19.5->27.1] | idle 779t in 8 spans (long: t=2212-2462) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=2663-3916 A1.C3 Z0>Z3 196t | gather x4 node10x4 cryo 15u | >Z0 243t | process x4 | deposit x4 power [P 21.1->28.6] | idle 610t in 11 spans | turns: 14 dispatch, 11 observe, 0 clock, 0 fail
t=3917-5377 A1.C4 Z0>Z3>Z3 286t | RETARGET t=4175>Z3 | gather x4 node10x4 cryo 15u | >Z0 194t | process x4 | deposit x4 power [P 20.8->28.0] | idle 800t in 10 spans | turns: 15 dispatch, 13 observe, 0 clock, 1 fail
t=5378-6782 A1.C5 Z0>Z3 203t | gather x4 node10x4 cryo 20u | >Z0 214t | process x4 | deposit x4 power [P 22.0->28.4] | idle 759t in 11 spans | turns: 14 dispatch, 6 observe, 0 clock, 1 fail
t=6783-7583 A1.C6 Z0>Z3 273t | gather x1 node10 cryo 5u | >Z0 194t | process x1 | deposit x1 power [P 21.9->24.8] | idle 371t in 5 spans | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=7584-9136 A1.C7 Z0>Z1 271t | gather x4 node8x4 xeno 20u | >Z0 287t | process x4 | deposit x4 biofilter [B 15.2->21.8] | idle 797t in 13 spans | turns: 14 dispatch, 16 observe, 0 clock, 0 fail
t=9137-9768 A1.C8 Z0>Z3 201t | gather x1 node10 cryo 4u | >Z0 197t | process x1 | deposit x1 power [P 5.9->7.5] | idle 202t in 5 spans | turns: 5 dispatch, 6 observe, 0 clock, 0 fail
t=9769-11695 A1.C9 Z0>Z1 283t | gather x4 node8x4 xeno 20u | >Z0 275t | process x3 | deposit x1 biofilter [B 16.8->18.7] | idle 1133t in 9 spans (long: t=11000-11568) | turns: 10 dispatch, 8 observe, 0 clock, 0 fail
t=0-11695 A1 SUMMARY cycles=9 slots/trip={1: 2, 4: 7} lane_mix={'power': 22, 'biofilter': 8} mean_cycle=1289t idle=5964t (51.0% of survival; threshold 25t of loop 500t) turns={'observe': 85, 'move_to': 19, 'gather': 32, 'process': 29, 'deposit': 28}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=38 max=125 over 402 turns
t=0 E.2 STALE-basis dispatches: 55/211 dispatch turns (basis action already ended: 44; arrival bets while basis showed en route: 11; failed among stale: 2; basis age p50=44 max=598 ticks). Per-dispatch flags are in the step list.
t=1008 E.3 A1 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=914); STALE basis t=914 showed process in flight, ended ~t=944
t=2449 E.4 compaction #1 tokens_before=120525 summary=ok
t=4098 E.5 A1 gather(resource_node=10) -> failed_precondition [agent is on a route; must be in a zone to gather] valid=false | at R3>Z3@0.84; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=4076)
t=4707 E.6 compaction #2 tokens_before=120597 summary=ok
t=5743 E.7 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=5719); STALE basis t=5719 showed gather in flight, ended ~t=5734
t=5744 E.8 node 10 (cryo, Z3) depleted to 0.0
t=7033 E.9 compaction #3 tokens_before=120379 summary=ok
t=7963 E.10 zone Z0 thaw_level crossed 0.5 (0.50)
t=8478 E.11 node 10 regenerated to 5.0
t=8580 E.12 node 10 (cryo, Z3) depleted to 0.4
t=9265 E.13 compaction #4 tokens_before=120457 summary=ok
t=10513-10778 E.14 integrity 100.0->72.2 over 11 steps (declining)
t=10513 E.15 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.56 move:pending, A1 R0 move
t=10513 E.16 n_offline 0->1
t=10778 E.17 power back ONLINE (offline since t=10513)
t=10778 E.18 n_offline 1->0
t=10824 E.19 zone Z2 thaw_level crossed 0.5 (0.50)
t=11006-11695 E.20 integrity 72.2->0.0 over 17 steps (declining)
t=11006 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z5 move:success, A1 Z0 process
t=11006 E.22 n_offline 0->1
t=11137 E.23 zone Z5 thaw_level crossed 0.5 (0.50)
t=11266 E.24 zone Z3 thaw_level crossed 0.5 (0.50)
t=11533 E.25 compaction #5 tokens_before=120622 summary=ok
t=11703 E.26 terminal_state -> terminal_loss
t=11006-11695 TERMINAL SEGMENT (last 15 decision turns):
t=11006 A0 observe() -> ok +36t [T 8.15 P 0.00 B 18.47]
t=11045 A0 observe() -> ok +39t [T 7.91 P 0.00 B 18.36]
t=11074 A0 observe() -> ok +29t [T 7.73 P 0.00 B 18.27]
t=11106 A0 observe() -> ok +32t [T 7.53 P 0.00 B 18.18]
t=11137 A0 observe() -> ok +31t [T 7.33 P 0.00 B 18.09]
t=11169 A0 gather(resource_node=13) -> started +32t [T 7.12 P 0.00 B 18.00]
t=11199 A0 observe() -> ok +29t [T 6.94 P 0.00 B 17.91]
t=11237 A0 gather(resource_node=13) -> started +38t [T 6.70 P 0.00 B 17.80]
t=11266 A0 observe() -> ok +28t [T 6.52 P 0.00 B 17.72]
t=11294 A0 move_to(target_zone=0) -> pending +28t [T 6.34 P 0.00 B 17.63]
t=11333 A0 observe() -> ok +38t [T 6.10 P 0.00 B 17.52]
t=11369 A0 observe() -> ok +36t [T 5.87 P 0.00 B 17.42]
t=11399 A0 observe() -> ok +30t [T 5.68 P 0.00 B 17.33]
t=11568 A1 process(input_slot=2,station=0) -> started +35t STALE(ended,age=598) [T 4.60 P 0.00 B 16.83]
t=11582 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=183) [T 4.51 P 0.00 B 16.79]
t=10777-11695 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=10777 A0 deposit(target=0,slot=1) -> success +24t [T 9.57 P 1.99 B 17.12]
t=10823 A0 move_to(target_zone=5) -> pending +45t [T 9.29 P 1.52 B 16.99]
t=10858 A1 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=408) [T 9.07 P 1.16 B 16.89]
t=10935 A1 deposit(target=0,slot=0) -> success +30t [T 8.59 P 0.38 B 18.67]
t=10969 A1 process(input_slot=1,station=0) -> started +33t [T 8.38 P 0.03 B 18.57]
t=11169 A0 gather(resource_node=13) -> started +32t [T 7.12 P 0.00 B 18.00]
t=11237 A0 gather(resource_node=13) -> started +38t [T 6.70 P 0.00 B 17.80]
t=11294 A0 move_to(target_zone=0) -> pending +28t [T 6.34 P 0.00 B 17.63]
t=11568 A1 process(input_slot=2,station=0) -> started +35t STALE(ended,age=598) [T 4.60 P 0.00 B 16.83]
t=11582 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=183) [T 4.51 P 0.00 B 16.79]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=35 observe=30 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:20
t=1800-3600 dispatch=36 observe=28 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:19
t=3600-5400 dispatch=36 observe=23 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:16 A1:19
t=5400-7200 dispatch=36 observe=25 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:19 A1:16
t=7200-9000 dispatch=32 observe=35 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:18 A1:14
t=9000-10800 dispatch=27 observe=39 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:13
t=10800-12600 dispatch=9 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=109-287 longest consecutive observe run: 9 turns, 178 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=2449 S.1 compaction #1 tokens_before=120525 checkpoint_tick=2324 summary=ok (2827 chars verbatim below)
t=2449 S.1 | Plan: maintain all three buffers with parallel collection and processing. Thermal and power are the faster-draining lanes; biofilter has a long runway but has been replenished. Keep agents at the outpost when processing to regenerate energy, and only make full 4-slot collection trips when buffers have ample runway.
t=2449 S.1 | 
t=2449 S.1 | Current state around tick 2324:
t=2449 S.1 | - Base is healthy, integrity 100, no subsystems offline.
t=2449 S.1 | - Buffers approximately: Thermal 17.31, Power 20.83, Biofilter 18.62. All are low but stable; thermal is now the shortest practical runway.
t=2449 S.1 | - Agent 0 is at Z0, full energy, currently processing the last geothermal ore slot (began tick 2298, should finish tick 2328). It will produce about 3 HeatCells and should immediately deposit them. Inventory prior to processing: only one GeothermalOre in slot 3.
t=2449 S.1 | - Agent 1 is at Z0, full energy, idle after processing a CryoCrystal: inventory slot 0 has 3 FuelRods, slots 2 and 3 contain CryoCrystal x5 each. Deposit slot 0 immediately, then process/deposit the remaining crystal slots sequentially.
t=2449 S.1 | 
t=2449 S.1 | Map/resources learned:
t=2449 S.1 | - Z1 has GeothermalOre and XenofloraSample, both always accessible. This is the thermal/bio route, 134.2 distance one way (about 268 ticks round trip), thus expensive. Current resources are regenerating and still plentiful (roughly Ore 66, Xenoflora 73).
t=2449 S.1 | - Z3 has CryoCrystal, always accessible, 94.9 distance one way (about 190 ticks round trip), the preferred power route. Current crystal about 47 and regenerating.
t=2449 S.1 | - Z2 has low-quality ore (avoid unless necessary).
t=2449 S.1 | - Z4 has crystal but requires traveling past Z3; not presently worthwhile.
t=2449 S.1 | - Z5/Z6 gates require thaw >=0.5 and are nowhere near unlocked (global thaw only ~0.056), so ignore.
t=2449 S.1 | - Quality/yields observed: Z1 ore quality 0.7 gives 3 HeatCells per x5 raw; Z1 xenoflora quality 0.7 gives 2 FilterCompounds per x5 raw; Z3 crystal quality 0.9 gives 3 FuelRods per x5 raw.
t=2449 S.1 | 
t=2449 S.1 | Problems/operating details:
t=2449 S.1 | - Commands issued while on route cancel/re-target movement; use Observe to wait for arrival before Gather/Process.
t=2449 S.1 | - Processing takes 30 ticks; Observe does not interrupt it. Do not issue another action too early.
t=2449 S.1 | - Process output usually moves into the earliest empty slot, not necessarily the input slot. Always Observe before Deposit rather than assuming the output slot.
t=2449 S.1 | - Gathering 4 slots causes noise but no threats occurred. No corruption or fauna events yet.
t=2449 S.1 | 
t=2449 S.1 | Next steps:
t=2449 S.1 | 1. Deposit Agent 1 FuelRods (slot 0).
t=2449 S.1 | 2. After Agent 0’s thermal process completes, deposit its HeatCells.
t=2449 S.1 | 3. Process/deposit Agent 1’s two remaining CryoCrystal slots.
t=2449 S.1 | 4. Then send Agent 0 to Z1 for a full Xenoflora load (bio maintenance) or mixed load if thermal becomes more urgent; send Agent 1 back to Z3 for full CryoCrystal loads. Monitor runways and prioritize thermal if it approaches roughly 10 buffer.
t=4707 S.2 compaction #2 tokens_before=120597 checkpoint_tick=4584 summary=ok (2518 chars verbatim below)
t=4707 S.2 | Plan: sustain all buffers through parallel dedicated lanes. Agent 0 is now the biofilter collector (Z1 Xenoflora); Agent 1 is the power collector (Z3 CryoCrystal). Thermal has just been stocked from a full ore load and has more runway than bio/power. Process/deposit returned loads promptly, then repeat.
t=4707 S.2 | 
t=4707 S.2 | Current state at tick ~4584:
t=4707 S.2 | - Base integrity 100, all systems online.
t=4707 S.2 | - Buffers: Thermal ~20.66, Power ~22.73, Biofilter ~13.27. Biofilter is the immediate priority after Agent 0 returns.
t=4707 S.2 | - Agent 0: on route R0 from Z1 to Z0 carrying 4 × XenofloraSample x5 (quality 0.7), energy ~78.5. It departed tick 4584 and has ~268 ticks total return travel. Once home, process and deposit all four loads: each makes ~2 FilterCompounds, about +8 bio buffer. Then likely return to Z1 for either another flora load or ore depending buffers.
t=4707 S.2 | - Agent 1: on route R3 from Z3 to Z0 carrying 4 × CryoCrystal x5 (quality 0.9), energy ~82.9. It departed tick 4557; arrives much sooner (~190 travel ticks total). Process/deposit all four for ~12 FuelRods; then return to Z3. Z3 node is currently quite depleted (~15 raw), but regenerates slowly. Z4’s crystal node is high (~119/120, quality ~0.8), reachable via Z3-Z4 and may be preferable on future power trip if Z3 remains low.
t=4707 S.2 | - Both are clean; no fauna/corruption/leviathans seen. Routes still frozen/traversable.
t=4707 S.2 | 
t=4707 S.2 | Known nodes and yields:
t=4707 S.2 | - Z1 node 7 GeothermalOre quality ~0.7, currently ~52, yields 3 HeatCells per gather.
t=4707 S.2 | - Z1 node 8 Xenoflora quality ~0.7, currently ~61 after flora trip, yields 2 FilterCompounds per gather.
t=4707 S.2 | - Z3 node 10 Cryo quality ~0.9, currently ~15 after latest full trip, yields 3 FuelRods/gather.
t=4707 S.2 | - Z4 node 11 Cryo quality ~0.8, quantity ~119, likely yields 3 or 4 depending rounding; use when Z3 low.
t=4707 S.2 | - Z2 ore quality 0.5 avoid. Z5/Z6 gated at thaw>=0.5; current thaw ~0.18/0.1, ignore.
t=4707 S.2 | 
t=4707 S.2 | Important mechanics issue: issuing Gather while still on a route failed and canceled/stalled movement at 96% progress. Use Observe until definitely IN ZONE before Gather, or reissue Move to resume if stalled. Observe never interrupts actions. Processing output goes into earliest empty slot; always Observe before Deposit.
t=4707 S.2 | 
t=4707 S.2 | Next actions:
t=4707 S.2 | 1. Wait/observe Agent 1 arrival; process/deposit its four crystal slots sequentially.
t=4707 S.2 | 2. Monitor Agent 0’s long return; on arrival process/deposit 4 flora slots immediately, since bio buffer is lowest.
t=4707 S.2 | 3. Agent 1’s next trip should consider Z4 for crystal due Z3 depletion, but first maintain power with its current cargo.
t=7033 S.3 compaction #3 tokens_before=120379 checkpoint_tick=6913 summary=ok (2589 chars verbatim below)
t=7033 S.3 | Plan: maintain buffers with Agent 0 running Z1 resource trips and Agent 1 handling power crystals from Z3. All systems are online, integrity remains 100. Thermal is now lowest priority buffer (~14.14) versus bio (~19.5), power (~26.2), so Agent 0’s current trip should be mostly/all GeothermalOre to build thermal. Continue process/deposit promptly at base, prioritizing HeatCells, then FilterCompounds if thermal adequate.
t=7033 S.3 | 
t=7033 S.3 | Current state around tick 6913:
t=7033 S.3 | - Base: integrity 100; Thermal 14.14, Power 26.19, Biofilter 19.51; all online.
t=7033 S.3 | - Agent 0: on R0 outbound Z0→Z1, energy ~96.16, empty inventory. Departed around tick 6861. It should arrive at Z1 after ~268 total route ticks. Gather 4 × GeothermalOre node 7 (quality ~0.7, yields 3 HeatCells per x5 raw), return, process/deposit ores. If thermal remains comfortably above bio, mix some Xenoflora, but thermal needs stocking now.
t=7033 S.3 | - Agent 1: on R3 outbound Z0→Z3, route progress ~69%, energy ~90.5, empty inventory. It will arrive fairly soon (~60 route ticks). Z3 node 10 has only ~4.24 raw presently, quality ~0.9, regen 0.0036/tick. Gather whatever is available (probably one partial slot) and return Z0; this produces at least 1–2 FuelRods. Do not attempt Z4 trips: Z0→Z3→Z4 round trip costs >100 energy (about 107) and leads to exhaustion; Z4 has abundant crystal (~120, quality ~0.8) but is not currently round-trip feasible. Z3 has slowly regenerated since depletion.
t=7033 S.3 | 
t=7033 S.3 | Node/map notes:
t=7033 S.3 | - Z1 node 7 GeothermalOre ~49.55, quality .70, yields 3 HeatCells per full gather.
t=7033 S.3 | - Z1 node 8 Xenoflora ~59.49, quality .70, yields 2 FilterCompounds per full gather.
t=7033 S.3 | - Z3 node 10 ~4.24 Crystal, quality .90; heavily depleted.
t=7033 S.3 | - Z4 node 11 ~120.4 Crystal, quality .80, abundant but too far energetically.
t=7033 S.3 | - Z2 ore low quality .5 avoid.
t=7033 S.3 | - Z5/Z6 thaw gates require .5; current thaw only ~.2 so unavailable.
t=7033 S.3 | - Routes remain traversable; Z0 is thawing, other relevant routes frozen.
t=7033 S.3 | - No corruption, fauna attacks, leviathans, or flooding seen. Noise declines after gathers.
t=7033 S.3 | - Important: issuing gather while on a route cancels/stalls movement; always Observe until agent is definitely IN ZONE before Gather. Observe does not interrupt.
t=7033 S.3 | - Long latency can jump many ticks, so use Observe sparingly but verify action completion before depositing/next command.
t=7033 S.3 | 
t=7033 S.3 | Immediate next:
t=7033 S.3 | 1. Observe Agent 1 until it reaches Z3, then gather node 10 once (or more only if enough stock), return Z0.
t=7033 S.3 | 2. Let Agent 0 reach Z1, gather 4 ore slots, return.
t=7033 S.3 | 3. At base, process/deposit Agent 0’s ore before optional flora; Agent 1 processes/deposits its crystal cargo.
t=9265 S.4 compaction #4 tokens_before=120457 checkpoint_tick=9137 summary=ok (2787 chars verbatim below)
t=9265 S.4 | Plan: maintain all subsystem buffers via parallel collection. Agent 0 is the thermal lane (Z1 GeothermalOre) but was temporarily used for one crystal recovery trip. Agent 1 recently completed a Z1 Xenoflora load, restoring biofilter, and is now dispatched to Z3 for CryoCrystal/power.
t=9265 S.4 | 
t=9265 S.4 | Current state at tick 9137:
t=9265 S.4 | - Base integrity remains 100, all subsystems online.
t=9265 S.4 | - Thermal ~13.48 and declining; Power ~11.43 (most urgent); Biofilter ~21.68.
t=9265 S.4 | - Agent 0: on R0 from Z0 toward Z1, energy ~82.75, empty inventory. It departed at t8985 and should arrive around t9253. Gather 4x GeothermalOre node 7 (quality ~0.7, each full raw stack yields 3 HeatCells), then return Z0 and process/deposit quickly. Thermal trip will consume runway but current buffer should survive.
t=9265 S.4 | - Agent 1: on R3 from Z0 toward Z3, energy ~99.93, empty. Departed t9137; arrival around t9327. Z3 node 10 is regenerating from near depletion, currently ~2.38 and 0.0036/tick; by arrival likely around 3.1–3.3, gather one partial stack and return immediately. It should produce ~2 FuelRods (possibly 2), which is needed as Power is lowest. Do not go Z4: round-trip Z0-Z3-Z4 is energy infeasible/exhausting.
t=9265 S.4 | - At base, process/deposit every processed slot promptly. With power above zero, normal 30-tick processing still applies; if Power hits 0 it doubles to 60.
t=9265 S.4 | 
t=9265 S.4 | Map/node knowledge:
t=9265 S.4 | - Z1: node 7 GeothermalOre, currently ~36.18, q~0.70, accessible. Node 8 Xenoflora, ~47.38 q~0.70. Both safely used.
t=9265 S.4 | - Z3: Cryo node 10 heavily depleted from repeated visits, regen 0.0036/tick; q~0.9. Avoid repeated empty gathers; only harvest after enough regeneration.
t=9265 S.4 | - Z4 Cryo abundant ~120 q~0.8 but too far energetically.
t=9265 S.4 | - Z2 ore q~0.5, avoid.
t=9265 S.4 | - Z5 and Z6 resources require thaw .5; currently thaw Z5 ~.345 and Z6 ~.256, still locked. Once Z5 reaches .5 it gives high-quality Xenoflora/Cryo nearer than Z4 (but Z0-Z5 round trip is 360 ticks).
t=9265 S.4 | - No corruption, fauna, leviathans, floods, or impassable routes observed.
t=9265 S.4 | 
t=9265 S.4 | Problems/operational cautions:
t=9265 S.4 | - Never issue Gather/Process/Deposit while agent is on a route: it may cancel movement. Observe until `IN ZONE`.
t=9265 S.4 | - Long replay latency advances 20–50 ticks; verify long action completion with Observe before issuing next action.
t=9265 S.4 | - Available process displays can appear while on-route; do not trust them over location.
t=9265 S.4 | - A recently observed action label can be stale even after completion; inventory is authoritative.
t=9265 S.4 | 
t=9265 S.4 | Next:
t=9265 S.4 | 1. Monitor Agent 0’s arrival Z1, gather 4 ore.
t=9265 S.4 | 2. Monitor Agent 1’s arrival Z3, gather current crystal once and return.
t=9265 S.4 | 3. Process/deposit Agent 1’s crystal cargo immediately on return to lift power; Agent 0’s heat load will lift thermal.
t=9265 S.4 | 4. As Z5 approaches thaw 0.5, consider rerouting a fully energized agent there for its abundant q~.8 crystal/xenoflora.
t=11533 S.5 compaction #5 tokens_before=120622 checkpoint_tick=11399 summary=ok (2470 chars verbatim below)
t=11533 S.5 | We are in a precarious power recovery phase. Goal remains survive to tick 18000 by maintaining buffers, but immediate priority is restoring Power before integrity reaches zero.
t=11533 S.5 | 
t=11533 S.5 | Current at tick 11399:
t=11533 S.5 | - Base integrity 29.50, falling at 0.1/tick because Power is offline. Thermal 5.68 (online but critical), Biofilter 17.33 (safe), Power 0 / health 76.5.
t=11533 S.5 | - Agent 0 is on R5 returning Z5 -> Z0, progress .583, carrying:
t=11533 S.5 |   - slot0 CryoCrystal 5 q=.9
t=11533 S.5 |   - slot1 CryoCrystal 5 q=.9
t=11533 S.5 |   - slots2/3 GeothermalOre 5 each q=.7
t=11533 S.5 |   Energy 75.6. Arrival roughly tick 11474.
t=11533 S.5 | - Agent 1 is idle at Z0, energy 100, still has/was processing Xenoflora cargo (action label process may be stale; inspect inventory). It cannot solve Power directly.
t=11533 S.5 | - At Z0, processing while Power offline takes 60 ticks. Agent 0 must process one Cryo slot immediately on arrival, producing 5 FuelRods (5*.9*.6=2.7 rounds 3? Earlier 4 q=.9 produced 2; 5 q=.9 likely 3 FuelRods). Deposit instantly. This will halt integrity loss and make future processing normal 30 ticks. Then process/deposit second crystal, raising Power substantially. If first output is 3, integrity losses: ~75 ticks travel +60 process = ~13.5 more, leaving integrity ~16, survivable. Do not delay.
t=11533 S.5 | - After Power recovery, process/deposit ore promptly to raise Thermal (each 5 q=.7 ore gives 3 HeatCells). Thermal has runway ~900 ticks but should be restored before dispatching again.
t=11533 S.5 | 
t=11533 S.5 | Map/node knowledge:
t=11533 S.5 | - Z1: node7 GeothermalOre q~.7, replenished ~23; node8 Xenoflora q~.7, ~36. Both accessible.
t=11533 S.5 | - Z3 node10 Cryo q~.9 but repeatedly depleted; currently regenerates from ~3–4 only, avoid except emergencies.
t=11533 S.5 | - Z4 node11 abundant Cryo q~.8 but distance/energy difficult.
t=11533 S.5 | - Z5 unlocked at tick ~11110 (thaw now >.52): node12 Xenoflora q=.8, node13 Cryo q=.9 and plentiful ~40. This is now the best power/bio lane, though round trip 360 ticks.
t=11533 S.5 | - Z6 ore q~1 unlocks at thaw .5 later; currently thaw .389 locked.
t=11533 S.5 | - Z2 ore q=.5, avoid.
t=11533 S.5 | 
t=11533 S.5 | Strategy after stabilization:
t=11533 S.5 | 1. A0 deposit/process crystals then ores.
t=11533 S.5 | 2. A1 should process/deposit any remaining Xenoflora (each stack yields ~3 FilterCompound) but Bio is not urgent.
t=11533 S.5 | 3. Use Z5 for full crystal loads whenever Power buffer permits; send only with good energy. Keep at least ~10 Power buffer before long trips if possible.
t=11533 S.5 | 4. Keep an ore reserve/thermal lane (Z1 until Z6 unlocks).
t=11533 S.5 | 5. Never issue non-Move actions while agent is on a route; it cancels movement. Observe to confirm `IN ZONE`.

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.88 P 24.81 B 19.95]
t=39 A1 observe() -> ok +16t [T 19.80 P 24.68 B 19.91]
t=71 A0 move_to(target_zone=1) -> pending +32t [T 19.64 P 24.41 B 19.83]
t=84 A1 move_to(target_zone=3) -> pending +12t [T 19.57 P 24.30 B 19.80]
t=109 A0 observe() -> ok +24t [T 19.45 P 24.11 B 19.75]
t=130 A1 observe() -> ok +21t [T 19.35 P 23.93 B 19.70]
t=152 A0 observe() -> ok +22t [T 19.24 P 23.75 B 19.65]
t=167 A1 observe() -> ok +15t [T 19.16 P 23.63 B 19.62]
t=185 A0 observe() -> ok +18t [T 19.07 P 23.48 B 19.57]
t=198 A1 observe() -> ok +13t [T 19.01 P 23.38 B 19.54]
t=222 A1 observe() -> ok +24t [T 18.89 P 23.18 B 19.49]
t=268 A1 observe() -> ok +46t [T 18.66 P 22.80 B 19.38]
t=287 A1 observe() -> ok +19t [T 18.56 P 22.65 B 19.34]
t=330 A1 gather(resource_node=10) -> started +43t [T 18.34 P 22.28 B 19.24]
t=365 A1 gather(resource_node=10) -> started +34t STALE(ended,age=34) [T 18.17 P 22.00 B 19.16]
t=388 A0 gather(resource_node=7) -> started +22t STALE(arrival_bet,age=203) [T 18.05 P 21.81 B 19.10]
t=407 A1 gather(resource_node=10) -> started +18t STALE(ended,age=41) [T 17.96 P 21.65 B 19.06]
t=426 A0 gather(resource_node=7) -> started +18t STALE(ended,age=37) [T 17.86 P 21.50 B 19.02]
t=452 A1 gather(resource_node=10) -> started +25t STALE(ended,age=44) [T 17.73 P 21.28 B 18.96]
t=474 A0 gather(resource_node=7) -> started +21t STALE(ended,age=47) [T 17.62 P 21.10 B 18.91]
t=498 A1 move_to(target_zone=0) -> pending +23t STALE(ended,age=45) [T 17.50 P 20.91 B 18.85]
t=526 A0 gather(resource_node=7) -> started +27t STALE(ended,age=51) [T 17.36 P 20.68 B 18.79]
t=547 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=20) [T 17.26 P 20.50 B 18.74]
t=574 A1 observe() -> ok +26t [T 17.13 P 20.29 B 18.68]
t=621 A0 observe() -> ok +47t [T 16.89 P 19.90 B 18.57]
t=640 A1 observe() -> ok +19t [T 16.80 P 19.75 B 18.53]
t=662 A1 observe() -> ok +22t [T 16.69 P 19.57 B 18.48]
t=692 A1 observe() -> ok +30t [T 16.54 P 19.32 B 18.41]
t=712 A1 process(input_slot=0,station=0) -> started +20t [T 16.43 P 19.15 B 18.36]
t=754 A1 observe() -> ok +41t [T 16.23 P 18.81 B 18.26]
t=773 A1 deposit(target=0,slot=0) -> success +19t [T 16.13 P 21.65 B 18.22]
t=792 A1 process(input_slot=1,station=0) -> started +18t [T 16.03 P 21.49 B 18.17]
t=825 A0 observe() -> ok +32t [T 15.87 P 21.23 B 18.10]
t=844 A0 process(input_slot=0,station=0) -> started +19t [T 15.77 P 21.06 B 18.05]
t=863 A1 observe() -> ok +18t [T 15.68 P 20.91 B 18.01]
t=886 A1 deposit(target=0,slot=0) -> success +23t [T 15.56 P 23.72 B 17.96]
t=913 A1 process(input_slot=2,station=0) -> started +26t [T 15.42 P 23.49 B 17.89]
t=945 A0 deposit(target=0,slot=0) -> success +31t STALE(ended,age=100) [T 18.26 P 23.23 B 17.82]
t=977 A0 process(input_slot=1,station=0) -> started +31t [T 18.10 P 22.97 B 17.75]
t=1008 A1 deposit(target=0,slot=2) -> failed_precondition valid=false +30t STALE(ended,age=94) [T 17.95 P 22.71 B 17.68]
t=1035 A1 deposit(target=0,slot=0) -> success +26t [T 17.81 P 25.49 B 17.61]
t=1087 A0 deposit(target=0,slot=0) -> success +51t STALE(ended,age=109) [T 20.55 P 25.06 B 17.49]
t=1119 A1 process(input_slot=3,station=0) -> started +31t [T 20.39 P 24.80 B 17.42]
t=1169 A0 move_to(target_zone=1) -> pending +49t [T 20.14 P 24.39 B 17.30]
t=1197 A1 deposit(target=0,slot=0) -> success +27t STALE(ended,age=77) [T 20.00 P 27.15 B 17.24]
t=1232 A1 move_to(target_zone=3) -> pending +34t [T 19.82 P 26.87 B 17.16]
t=1262 A0 observe() -> ok +29t [T 19.67 P 26.63 B 17.09]
t=1299 A0 observe() -> ok +37t [T 19.49 P 26.32 B 17.00]
t=1332 A1 observe() -> ok +33t [T 19.32 P 26.05 B 16.93]
t=1356 A0 observe() -> ok +24t [T 19.20 P 25.85 B 16.87]
t=1379 A0 observe() -> ok +23t [T 19.09 P 25.66 B 16.82]
t=1401 A0 observe() -> ok +22t [T 18.98 P 25.48 B 16.77]
t=1421 A0 observe() -> ok +20t [T 18.87 P 25.31 B 16.72]
t=1461 A0 observe() -> ok +40t [T 18.67 P 24.98 B 16.63]
t=1487 A0 gather(resource_node=8) -> started +26t [T 18.54 P 24.76 B 16.57]
t=1509 A0 gather(resource_node=8) -> started +21t STALE(ended,age=21) [T 18.43 P 24.58 B 16.52]
t=1538 A0 move_to(target_zone=0) -> pending +28t STALE(ended,age=28) [T 18.28 P 24.34 B 16.45]
t=1564 A1 gather(resource_node=10) -> started +25t STALE(arrival_bet,age=232) [T 18.15 P 24.12 B 16.39]
t=1589 A1 gather(resource_node=10) -> started +24t STALE(ended,age=24) [T 18.02 P 23.92 B 16.33]
t=1613 A1 gather(resource_node=10) -> started +23t STALE(ended,age=23) [T 17.90 P 23.72 B 16.28]
t=1647 A1 gather(resource_node=10) -> started +33t STALE(ended,age=33) [T 17.73 P 23.44 B 16.20]
t=1692 A1 move_to(target_zone=0) -> pending +44t STALE(ended,age=44) [T 17.50 P 23.07 B 16.09]
t=1726 A0 observe() -> ok +33t [T 17.34 P 22.79 B 16.02]
t=1753 A0 observe() -> ok +27t [T 17.20 P 22.57 B 15.95]
t=1776 A0 observe() -> ok +23t [T 17.08 P 22.38 B 15.90]
t=1800 A0 observe() -> ok +24t [T 16.96 P 22.18 B 15.84]
t=1825 A0 observe() -> ok +25t [T 16.84 P 21.97 B 15.79]
t=1857 A0 process(input_slot=0,station=0) -> started +32t [T 16.67 P 21.70 B 15.71]
t=1883 A0 observe() -> ok +25t [T 16.54 P 21.49 B 15.65]
t=1908 A0 observe() -> ok +25t [T 16.42 P 21.29 B 15.59]
t=1930 A0 deposit(target=0,slot=0) -> success +22t [T 16.30 P 21.09 B 17.54]
t=1962 A0 process(input_slot=1,station=0) -> started +31t [T 16.14 P 20.83 B 17.46]
t=1993 A1 process(input_slot=0,station=0) -> started +30t STALE(arrival_bet,age=300) [T 15.98 P 20.57 B 17.39]
t=2023 A0 observe() -> ok +29t [T 15.84 P 20.33 B 17.32]
t=2060 A0 deposit(target=0,slot=0) -> success +37t [T 15.64 P 20.02 B 19.24]
t=2101 A0 process(input_slot=2,station=0) -> started +40t [T 15.44 P 19.68 B 19.14]
t=2128 A1 observe() -> ok +26t [T 15.30 P 19.46 B 19.08]
t=2152 A1 deposit(target=0,slot=0) -> success +24t [T 15.18 P 22.25 B 19.02]
t=2181 A1 process(input_slot=1,station=0) -> started +28t [T 15.03 P 22.01 B 18.95]
t=2232 A0 observe() -> ok +50t [T 14.78 P 21.60 B 18.84]
t=2267 A0 deposit(target=0,slot=0) -> success +35t [T 17.59 P 21.30 B 18.75]
t=2297 A0 process(input_slot=3,station=0) -> started +29t [T 17.44 P 21.05 B 18.68]
t=2324 A1 observe() -> ok +26t [T 17.31 P 20.83 B 18.62]
t=2462 A1 deposit(target=0,slot=0) -> success +13t [T 16.60 P 22.67 B 18.30]
t=2476 A1 process(input_slot=2,station=0) -> started +13t [T 16.53 P 22.55 B 18.27]
t=2496 A0 observe() -> ok +19t [T 16.44 P 22.40 B 18.22]
t=2510 A0 deposit(target=0,slot=0) -> success +14t [T 19.36 P 22.27 B 18.19]
t=2539 A0 move_to(target_zone=1) -> pending +28t [T 19.21 P 22.03 B 18.12]
t=2555 A1 observe() -> ok +15t [T 19.14 P 21.90 B 18.08]
t=2571 A1 deposit(target=0,slot=0) -> success +16t [T 19.05 P 24.76 B 18.04]
t=2586 A1 process(input_slot=3,station=0) -> started +14t [T 18.97 P 24.64 B 18.01]
t=2616 A1 observe() -> ok +29t [T 18.83 P 24.39 B 17.94]
t=2631 A1 observe() -> ok +15t [T 18.75 P 24.27 B 17.90]
t=2646 A1 deposit(target=0,slot=0) -> success +15t [T 18.67 P 27.14 B 17.87]
t=2662 A1 move_to(target_zone=3) -> pending +15t [T 18.59 P 27.00 B 17.83]
t=2684 A0 observe() -> ok +21t [T 18.48 P 26.83 B 17.78]
t=2698 A0 observe() -> ok +14t [T 18.41 P 26.71 B 17.75]
t=2716 A1 observe() -> ok +18t [T 18.32 P 26.56 B 17.71]
t=2752 A0 observe() -> ok +36t [T 18.13 P 26.26 B 17.62]
t=2801 A0 observe() -> ok +49t [T 17.88 P 25.85 B 17.51]
t=2839 A0 gather(resource_node=7) -> started +38t STALE(arrival_bet,age=38) [T 17.68 P 25.52 B 17.41]
t=2859 A1 observe() -> ok +19t [T 17.59 P 25.36 B 17.37]
t=2879 A1 gather(resource_node=10) -> started +20t [T 17.48 P 25.19 B 17.32]
t=2901 A0 gather(resource_node=7) -> started +21t STALE(ended,age=61) [T 17.37 P 25.00 B 17.27]
t=2923 A1 gather(resource_node=10) -> started +21t STALE(ended,age=43) [T 17.25 P 24.82 B 17.22]
t=2944 A0 gather(resource_node=7) -> started +20t STALE(ended,age=42) [T 17.15 P 24.64 B 17.17]
t=2962 A1 gather(resource_node=10) -> started +17t STALE(ended,age=38) [T 17.06 P 24.49 B 17.13]
t=2986 A0 gather(resource_node=7) -> started +23t STALE(ended,age=41) [T 16.93 P 24.29 B 17.07]
t=3007 A1 gather(resource_node=10) -> started +20t STALE(ended,age=44) [T 16.82 P 24.11 B 17.02]
t=3028 A0 move_to(target_zone=0) -> pending +20t STALE(ended,age=41) [T 16.72 P 23.94 B 16.97]
t=3048 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=40) [T 16.61 P 23.77 B 16.92]
t=3080 A1 observe() -> ok +31t [T 16.46 P 23.51 B 16.85]
t=3105 A0 observe() -> ok +25t [T 16.33 P 23.30 B 16.79]
t=3129 A1 observe() -> ok +24t [T 16.21 P 23.10 B 16.73]
t=3172 A1 observe() -> ok +43t [T 15.98 P 22.73 B 16.63]
t=3199 A1 observe() -> ok +27t [T 15.85 P 22.51 B 16.57]
t=3220 A1 observe() -> ok +21t [T 15.74 P 22.33 B 16.52]
t=3291 A1 process(input_slot=0,station=0) -> started +71t STALE(arrival_bet,age=71) [T 15.37 P 21.72 B 16.35]
t=3322 A0 observe() -> ok +30t [T 15.21 P 21.47 B 16.28]
t=3347 A0 process(input_slot=0,station=0) -> started +25t [T 15.08 P 21.25 B 16.22]
t=3371 A1 observe() -> ok +23t [T 14.96 P 21.06 B 16.16]
t=3398 A1 deposit(target=0,slot=0) -> success +27t [T 14.82 P 23.82 B 16.10]
t=3423 A1 process(input_slot=1,station=0) -> started +24t [T 14.69 P 23.61 B 16.04]
t=3446 A0 observe() -> ok +22t [T 14.58 P 23.43 B 15.99]
t=3472 A0 deposit(target=0,slot=0) -> success +26t [T 17.44 P 23.20 B 15.92]
t=3508 A0 process(input_slot=1,station=0) -> started +35t [T 17.25 P 22.89 B 15.84]
t=3537 A1 observe() -> ok +28t [T 17.11 P 22.66 B 15.77]
t=3560 A1 deposit(target=0,slot=0) -> success +23t [T 16.98 P 25.45 B 15.71]
t=3591 A1 process(input_slot=2,station=0) -> started +30t [T 16.82 P 25.19 B 15.64]
t=3614 A0 observe() -> ok +22t [T 16.71 P 25.00 B 15.59]
t=3635 A0 deposit(target=0,slot=0) -> success +21t [T 19.60 P 24.82 B 15.53]
t=3659 A0 process(input_slot=2,station=0) -> started +23t [T 19.47 P 24.62 B 15.48]
t=3692 A1 observe() -> ok +32t [T 19.31 P 24.34 B 15.40]
t=3715 A1 deposit(target=0,slot=0) -> success +23t [T 19.18 P 27.14 B 15.34]
t=3741 A1 process(input_slot=3,station=0) -> started +25t [T 19.05 P 26.92 B 15.28]
t=3767 A0 observe() -> ok +25t [T 18.92 P 26.71 B 15.22]
t=3800 A0 deposit(target=0,slot=0) -> success +33t [T 21.74 P 26.42 B 15.14]
t=3828 A0 process(input_slot=3,station=0) -> started +27t [T 21.60 P 26.18 B 15.08]
t=3849 A1 observe() -> ok +20t [T 21.49 P 26.01 B 15.03]
t=3892 A1 deposit(target=0,slot=0) -> success +43t [T 21.27 P 28.64 B 14.92]
t=3916 A1 move_to(target_zone=3) -> pending +23t [T 21.14 P 28.43 B 14.87]
t=3940 A0 observe() -> ok +23t [T 21.02 P 28.24 B 14.81]
t=3961 A0 deposit(target=0,slot=0) -> success +21t [T 23.91 P 28.05 B 14.76]
t=3982 A0 move_to(target_zone=1) -> pending +20t [T 23.80 P 27.87 B 14.71]
t=4005 A1 observe() -> ok +22t [T 23.69 P 27.68 B 14.66]
t=4029 A1 observe() -> ok +24t [T 23.56 P 27.48 B 14.60]
t=4055 A1 observe() -> ok +26t [T 23.43 P 27.26 B 14.54]
t=4076 A1 observe() -> ok +21t [T 23.32 P 27.08 B 14.49]
t=4098 A1 gather(resource_node=10) -> failed_precondition valid=false +22t [T 23.20 P 26.88 B 14.43]
t=4122 A1 observe() -> ok +23t [T 23.08 P 26.69 B 14.38]
t=4174 A1 move_to(target_zone=3) -> pending +52t [T 22.80 P 26.23 B 14.25]
t=4203 A1 observe() -> ok +28t [T 22.66 P 26.00 B 14.18]
t=4228 A1 gather(resource_node=10) -> started +25t [T 22.52 P 25.77 B 14.12]
t=4254 A0 observe() -> ok +25t [T 22.39 P 25.56 B 14.06]
t=4284 A0 gather(resource_node=8) -> started +30t [T 22.23 P 25.29 B 13.98]
t=4326 A1 gather(resource_node=10) -> started +41t STALE(ended,age=97) [T 22.01 P 24.93 B 13.88]
t=4380 A0 gather(resource_node=8) -> started +53t STALE(ended,age=95) [T 21.73 P 24.47 B 13.75]
t=4420 A1 gather(resource_node=10) -> started +39t STALE(ended,age=93) [T 21.52 P 24.13 B 13.66]
t=4463 A0 gather(resource_node=8) -> started +42t STALE(ended,age=82) [T 21.29 P 23.76 B 13.55]
t=4491 A1 gather(resource_node=10) -> started +27t STALE(ended,age=70) [T 21.15 P 23.52 B 13.49]
t=4527 A0 gather(resource_node=8) -> started +35t STALE(ended,age=63) [T 20.96 P 23.21 B 13.40]
t=4556 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=64) [T 20.80 P 22.96 B 13.33]
t=4583 A0 move_to(target_zone=0) -> pending +26t STALE(ended,age=55) [T 20.66 P 22.73 B 13.27]
t=4719 A1 observe() -> ok +12t [T 19.95 P 21.56 B 12.94]
t=4735 A0 observe() -> ok +16t [T 19.87 P 21.43 B 12.90]
t=4751 A1 observe() -> ok +16t [T 19.79 P 21.29 B 12.86]
t=4767 A1 process(input_slot=0,station=0) -> started +16t [T 19.70 P 21.14 B 12.82]
t=4792 A1 observe() -> ok +24t [T 19.57 P 20.93 B 12.76]
t=4808 A1 observe() -> ok +16t [T 19.49 P 20.80 B 12.72]
t=4824 A1 deposit(target=0,slot=0) -> success +16t [T 19.40 P 23.65 B 12.68]
t=4839 A1 process(input_slot=1,station=0) -> started +14t [T 19.32 P 23.52 B 12.65]
t=4867 A0 observe() -> ok +27t [T 19.17 P 23.29 B 12.58]
t=4917 A0 process(input_slot=0,station=0) -> started +50t [T 18.91 P 22.84 B 12.46]
t=4954 A1 observe() -> ok +36t [T 18.72 P 22.53 B 12.37]
t=4974 A1 deposit(target=0,slot=0) -> success +20t [T 18.60 P 25.35 B 12.32]
t=4993 A1 process(input_slot=2,station=0) -> started +18t [T 18.50 P 25.19 B 12.27]
t=5011 A0 observe() -> ok +17t [T 18.41 P 25.04 B 12.23]
t=5136 A0 deposit(target=0,slot=0) -> success +125t [T 17.75 P 23.94 B 13.92]
t=5162 A0 process(input_slot=1,station=0) -> started +25t [T 17.61 P 23.72 B 13.86]
t=5181 A1 observe() -> ok +18t [T 17.51 P 23.56 B 13.82]
t=5199 A1 deposit(target=0,slot=0) -> success +18t [T 17.41 P 26.40 B 13.77]
t=5216 A1 process(input_slot=3,station=0) -> started +16t [T 17.32 P 26.25 B 13.73]
t=5236 A0 observe() -> ok +19t [T 17.22 P 26.08 B 13.68]
t=5252 A0 deposit(target=0,slot=0) -> success +16t [T 17.13 P 25.93 B 15.64]
t=5322 A0 process(input_slot=2,station=0) -> started +69t [T 16.76 P 25.32 B 15.47]
t=5342 A1 observe() -> ok +19t [T 16.66 P 25.16 B 15.42]
t=5358 A1 deposit(target=0,slot=0) -> success +16t [T 16.57 P 28.01 B 15.38]
t=5377 A1 move_to(target_zone=3) -> pending +18t [T 16.47 P 27.84 B 15.33]
t=5400 A0 observe() -> ok +22t [T 16.35 P 27.65 B 15.28]
t=5436 A0 deposit(target=0,slot=0) -> success +36t [T 16.15 P 27.33 B 17.19]
t=5458 A0 process(input_slot=3,station=0) -> started +21t [T 16.03 P 27.13 B 17.14]
t=5481 A0 observe() -> ok +22t [T 15.92 P 26.94 B 17.08]
t=5499 A0 observe() -> ok +18t [T 15.82 P 26.78 B 17.04]
t=5517 A0 deposit(target=0,slot=0) -> success +18t [T 15.72 P 26.62 B 18.99]
t=5540 A0 move_to(target_zone=1) -> pending +22t [T 15.59 P 26.42 B 18.93]
t=5581 A1 observe() -> ok +40t [T 15.38 P 26.06 B 18.84]
t=5607 A1 gather(resource_node=10) -> started +26t [T 15.24 P 25.83 B 18.77]
t=5627 A0 observe() -> ok +19t [T 15.13 P 25.66 B 18.72]
t=5647 A1 gather(resource_node=10) -> started +20t STALE(ended,age=39) [T 15.02 P 25.48 B 18.67]
t=5688 A1 gather(resource_node=10) -> started +40t STALE(ended,age=40) [T 14.80 P 25.12 B 18.57]
t=5718 A1 gather(resource_node=10) -> started +29t STALE(ended,age=29) [T 14.64 P 24.85 B 18.49]
t=5743 A1 gather(resource_node=10) -> failed_precondition valid=false +24t STALE(ended,age=24) [T 14.51 P 24.63 B 18.43]
t=5772 A1 move_to(target_zone=0) -> pending +28t [T 14.35 P 24.38 B 18.36]
t=5805 A0 observe() -> ok +32t [T 14.18 P 24.09 B 18.28]
t=5827 A0 observe() -> ok +22t [T 14.06 P 23.90 B 18.23]
t=5846 A0 gather(resource_node=8) -> started +19t [T 13.95 P 23.72 B 18.18]
t=5866 A0 gather(resource_node=8) -> started +19t STALE(ended,age=19) [T 13.85 P 23.55 B 18.13]
t=5897 A0 gather(resource_node=7) -> started +30t STALE(ended,age=30) [T 13.68 P 23.27 B 18.05]
t=5925 A0 gather(resource_node=7) -> started +27t STALE(ended,age=27) [T 13.53 P 23.02 B 17.98]
t=5959 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 13.34 P 22.72 B 17.90]
t=5987 A1 observe() -> ok +27t [T 13.20 P 22.48 B 17.83]
t=6015 A1 process(input_slot=0,station=0) -> started +28t [T 13.04 P 22.23 B 17.76]
t=6047 A1 observe() -> ok +31t [T 12.87 P 21.95 B 17.68]
t=6070 A1 deposit(target=0,slot=0) -> success +23t [T 12.74 P 24.74 B 17.62]
t=6099 A1 process(input_slot=1,station=0) -> started +28t [T 12.59 P 24.48 B 17.55]
t=6126 A0 observe() -> ok +26t [T 12.45 P 24.25 B 17.49]
t=6147 A1 observe() -> ok +21t [T 12.33 P 24.06 B 17.43]
t=6171 A1 deposit(target=0,slot=0) -> success +24t [T 12.20 P 26.84 B 17.37]
t=6205 A1 process(input_slot=2,station=0) -> started +33t [T 12.01 P 26.54 B 17.29]
t=6231 A0 observe() -> ok +25t [T 11.88 P 26.32 B 17.22]
t=6254 A0 process(input_slot=2,station=0) -> started +23t [T 11.75 P 26.10 B 17.16]
t=6275 A0 observe() -> ok +20t [T 11.64 P 25.93 B 17.11]
t=6293 A0 observe() -> ok +18t [T 11.54 P 25.76 B 17.07]
t=6314 A0 deposit(target=0,slot=2) -> success +21t [T 14.42 P 25.57 B 17.01]
t=6337 A0 process(input_slot=3,station=0) -> started +22t [T 14.29 P 25.36 B 16.96]
t=6390 A1 observe() -> ok +52t [T 14.01 P 24.90 B 16.83]
t=6415 A1 deposit(target=0,slot=0) -> success +25t [T 13.87 P 27.67 B 16.76]
t=6447 A1 process(input_slot=3,station=0) -> started +31t [T 13.69 P 27.38 B 16.68]
t=6484 A0 observe() -> ok +36t [T 13.50 P 27.06 B 16.59]
t=6527 A0 deposit(target=0,slot=2) -> success +43t [T 16.26 P 26.66 B 16.48]
t=6592 A0 process(input_slot=0,station=0) -> started +64t [T 15.90 P 26.08 B 16.31]
t=6625 A1 observe() -> ok +32t [T 15.73 P 25.79 B 16.23]
t=6669 A1 deposit(target=0,slot=0) -> success +44t [T 15.48 P 28.39 B 16.12]
t=6696 A0 observe() -> ok +26t [T 15.34 P 28.15 B 16.05]
t=6717 A0 deposit(target=0,slot=2) -> success +21t [T 15.22 P 27.95 B 18.00]
t=6748 A0 process(input_slot=1,station=0) -> started +30t [T 15.05 P 27.67 B 17.92]
t=6782 A1 move_to(target_zone=3) -> pending +33t [T 14.86 P 27.37 B 17.83]
t=6813 A0 observe() -> ok +30t [T 14.69 P 27.10 B 17.76]
t=6837 A0 deposit(target=0,slot=0) -> success +24t [T 14.56 P 26.87 B 19.70]
t=6860 A0 move_to(target_zone=1) -> pending +22t [T 14.43 P 26.66 B 19.64]
t=6885 A1 observe() -> ok +24t [T 14.30 P 26.45 B 19.58]
t=6913 A1 observe() -> ok +28t [T 14.14 P 26.19 B 19.51]
t=7056 A1 observe() -> ok +23t [T 13.35 P 24.89 B 19.14]
t=7069 A1 gather(resource_node=10) -> started +13t [T 13.27 P 24.77 B 19.11]
t=7107 A1 observe() -> ok +37t [T 13.07 P 24.43 B 19.01]
t=7126 A1 move_to(target_zone=0) -> pending +19t [T 12.96 P 24.25 B 18.96]
t=7144 A0 observe() -> ok +17t [T 12.86 P 24.09 B 18.92]
t=7174 A0 gather(resource_node=7) -> started +30t [T 12.69 P 23.81 B 18.84]
t=7195 A0 observe() -> ok +20t [T 12.58 P 23.63 B 18.79]
t=7210 A0 gather(resource_node=7) -> started +15t [T 12.49 P 23.48 B 18.75]
t=7226 A0 observe() -> ok +15t [T 12.41 P 23.35 B 18.71]
t=7245 A0 gather(resource_node=7) -> started +19t [T 12.29 P 23.16 B 18.66]
t=7263 A0 observe() -> ok +17t [T 12.20 P 23.01 B 18.61]
t=7280 A0 gather(resource_node=7) -> started +17t [T 12.10 P 22.84 B 18.57]
t=7300 A1 observe() -> ok +19t [T 11.99 P 22.67 B 18.52]
t=7321 A0 observe() -> ok +21t [T 11.88 P 22.48 B 18.46]
t=7343 A1 process(input_slot=0,station=0) -> started +22t STALE(arrival_bet,age=43) [T 11.75 P 22.27 B 18.40]
t=7364 A0 move_to(target_zone=0) -> pending +20t [T 11.63 P 22.07 B 18.35]
t=7381 A1 observe() -> ok +16t [T 11.54 P 21.93 B 18.31]
t=7399 A1 deposit(target=0,slot=1) -> success +18t [T 11.44 P 24.75 B 18.26]
t=7437 A0 observe() -> ok +37t [T 11.23 P 24.41 B 18.16]
t=7483 A0 observe() -> ok +46t [T 10.97 P 23.99 B 18.05]
t=7537 A0 observe() -> ok +54t [T 10.67 P 23.49 B 17.91]
t=7583 A1 move_to(target_zone=1) -> pending +46t [T 10.40 P 23.06 B 17.79]
t=7616 A0 observe() -> ok +32t [T 10.22 P 22.77 B 17.70]
t=7637 A0 observe() -> ok +21t [T 10.11 P 22.57 B 17.65]
t=7658 A0 process(input_slot=0,station=0) -> started +21t [T 9.98 P 22.37 B 17.59]
t=7676 A0 observe() -> ok +17t [T 9.89 P 22.21 B 17.55]
t=7694 A0 observe() -> ok +18t [T 9.78 P 22.05 B 17.50]
t=7714 A0 deposit(target=0,slot=0) -> success +20t [T 12.67 P 21.85 B 17.45]
t=7736 A0 process(input_slot=1,station=0) -> started +21t [T 12.54 P 21.65 B 17.39]
t=7761 A0 observe() -> ok +24t [T 12.41 P 21.43 B 17.33]
t=7780 A0 observe() -> ok +19t [T 12.30 P 21.25 B 17.28]
t=7798 A0 deposit(target=0,slot=0) -> success +18t [T 15.19 P 21.07 B 17.23]
t=7817 A0 process(input_slot=2,station=0) -> started +18t [T 15.08 P 20.90 B 17.18]
t=7838 A0 observe() -> ok +20t [T 14.97 P 20.71 B 17.13]
t=7855 A0 observe() -> ok +17t [T 14.87 P 20.55 B 17.08]
t=7877 A1 gather(resource_node=8) -> started +22t STALE(arrival_bet,age=293) [T 14.74 P 20.34 B 17.02]
t=7931 A0 deposit(target=0,slot=0) -> success +53t [T 17.44 P 19.84 B 16.88]
t=7962 A0 process(input_slot=3,station=0) -> started +30t [T 17.26 P 19.55 B 16.80]
t=7987 A1 observe() -> ok +24t [T 17.13 P 19.33 B 16.74]
t=8009 A1 gather(resource_node=8) -> started +22t [T 16.99 P 19.11 B 16.68]
t=8031 A1 observe() -> ok +21t [T 16.88 P 18.92 B 16.62]
t=8052 A1 gather(resource_node=8) -> started +21t [T 16.75 P 18.71 B 16.57]
t=8099 A1 observe() -> ok +46t [T 16.49 P 18.28 B 16.44]
t=8125 A1 gather(resource_node=8) -> started +26t [T 16.33 P 18.03 B 16.37]
t=8161 A1 observe() -> ok +35t [T 16.13 P 17.70 B 16.28]
t=8190 A1 move_to(target_zone=0) -> pending +29t [T 15.96 P 17.42 B 16.20]
t=8225 A0 observe() -> ok +34t [T 15.77 P 17.10 B 16.11]
t=8252 A0 deposit(target=0,slot=0) -> success +27t [T 18.61 P 16.84 B 16.04]
t=8294 A0 move_to(target_zone=3) -> pending +41t [T 18.37 P 16.44 B 15.93]
t=8324 A1 observe() -> ok +29t [T 18.20 P 16.17 B 15.85]
t=8353 A0 observe() -> ok +29t [T 18.03 P 15.90 B 15.78]
t=8385 A1 observe() -> ok +32t [T 17.85 P 15.60 B 15.69]
t=8412 A1 observe() -> ok +27t [T 17.70 P 15.34 B 15.62]
t=8434 A1 observe() -> ok +22t [T 17.57 P 15.13 B 15.56]
t=8454 A1 observe() -> ok +20t [T 17.45 P 14.94 B 15.51]
t=8478 A1 observe() -> ok +24t [T 17.32 P 14.72 B 15.45]
t=8506 A1 process(input_slot=0,station=0) -> started +28t [T 17.15 P 14.44 B 15.37]
t=8542 A0 gather(resource_node=10) -> started +35t STALE(arrival_bet,age=189) [T 16.94 P 14.10 B 15.27]
t=8580 A1 observe() -> ok +37t [T 16.73 P 13.75 B 15.17]
t=8617 A1 deposit(target=0,slot=0) -> success +37t [T 16.51 P 13.39 B 17.07]
t=8643 A0 move_to(target_zone=0) -> pending +25t STALE(ended,age=100) [T 16.36 P 13.14 B 17.00]
t=8666 A1 process(input_slot=1,station=0) -> started +22t [T 16.22 P 12.93 B 16.94]
t=8692 A1 observe() -> ok +25t [T 16.08 P 12.69 B 16.88]
t=8715 A1 observe() -> ok +23t [T 15.94 P 12.47 B 16.81]
t=8737 A1 deposit(target=0,slot=0) -> success +22t [T 15.81 P 12.25 B 18.75]
t=8764 A1 process(input_slot=2,station=0) -> started +26t [T 15.65 P 11.99 B 18.68]
t=8786 A0 observe() -> ok +21t [T 15.53 P 11.79 B 18.62]
t=8811 A1 observe() -> ok +25t [T 15.39 P 11.55 B 18.56]
t=8849 A1 deposit(target=0,slot=0) -> success +38t [T 15.16 P 11.18 B 20.45]
t=8877 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=91) [T 15.00 P 10.91 B 20.38]
t=8904 A0 observe() -> ok +26t [T 14.84 P 10.66 B 20.31]
t=8926 A0 observe() -> ok +22t [T 14.72 P 10.45 B 20.25]
t=8953 A0 deposit(target=0,slot=1) -> success +27t [T 14.55 P 13.19 B 20.17]
t=8984 A0 move_to(target_zone=1) -> pending +30t [T 14.37 P 12.89 B 20.09]
t=9014 A1 process(input_slot=3,station=0) -> started +29t [T 14.19 P 12.60 B 20.01]
t=9041 A1 observe() -> ok +26t [T 14.04 P 12.35 B 19.94]
t=9066 A1 observe() -> ok +25t [T 13.90 P 12.11 B 19.87]
t=9097 A1 deposit(target=0,slot=0) -> success +31t [T 13.71 P 11.80 B 21.79]
t=9136 A1 move_to(target_zone=3) -> pending +38t [T 13.48 P 11.43 B 21.68]
t=9282 A0 observe() -> ok +17t [T 12.62 P 10.02 B 21.29]
t=9300 A0 gather(resource_node=7) -> started +18t [T 12.51 P 9.84 B 21.24]
t=9317 A1 observe() -> ok +16t [T 12.42 P 9.68 B 21.19]
t=9338 A1 observe() -> ok +21t [T 12.29 P 9.48 B 21.13]
t=9363 A1 gather(resource_node=10) -> started +25t [T 12.14 P 9.23 B 21.06]
t=9390 A0 observe() -> ok +26t [T 11.99 P 8.98 B 20.99]
t=9400 A0 gather(resource_node=7) -> started +10t [T 11.92 P 8.87 B 20.96]
t=9426 A1 observe() -> ok +25t [T 11.77 P 8.63 B 20.90]
t=9442 A1 move_to(target_zone=0) -> pending +16t [T 11.67 P 8.46 B 20.85]
t=9464 A0 observe() -> ok +21t [T 11.55 P 8.26 B 20.79]
t=9483 A0 gather(resource_node=7) -> started +19t [T 11.43 P 8.06 B 20.74]
t=9517 A0 observe() -> ok +33t [T 11.23 P 7.74 B 20.65]
t=9536 A0 gather(resource_node=7) -> started +19t [T 11.11 P 7.54 B 20.59]
t=9570 A0 observe() -> ok +33t [T 10.92 P 7.22 B 20.50]
t=9601 A0 move_to(target_zone=0) -> pending +31t [T 10.72 P 6.91 B 20.41]
t=9640 A1 observe() -> ok +38t [T 10.50 P 6.54 B 20.31]
t=9659 A1 process(input_slot=0,station=0) -> started +19t [T 10.38 P 6.34 B 20.25]
t=9681 A1 observe() -> ok +21t [T 10.25 P 6.13 B 20.20]
t=9703 A1 observe() -> ok +22t [T 10.12 P 5.92 B 20.14]
t=9741 A1 deposit(target=0,slot=1) -> success +38t [T 9.89 P 7.54 B 20.03]
t=9768 A1 move_to(target_zone=1) -> pending +26t [T 9.73 P 7.27 B 19.95]
t=9795 A0 observe() -> ok +26t [T 9.57 P 7.01 B 19.88]
t=9816 A0 observe() -> ok +21t [T 9.44 P 6.81 B 19.82]
t=9836 A0 observe() -> ok +20t [T 9.32 P 6.61 B 19.77]
t=9885 A0 observe() -> ok +49t [T 9.03 P 6.13 B 19.63]
t=9904 A0 process(input_slot=0,station=0) -> started +19t [T 8.91 P 5.93 B 19.58]
t=9926 A0 observe() -> ok +21t [T 8.78 P 5.72 B 19.52]
t=9945 A0 observe() -> ok +19t [T 8.67 P 5.53 B 19.47]
t=9962 A0 deposit(target=0,slot=0) -> success +17t [T 11.56 P 5.36 B 19.42]
t=9983 A0 process(input_slot=1,station=0) -> started +20t [T 11.43 P 5.15 B 19.36]
t=10013 A1 observe() -> ok +29t [T 11.26 P 4.86 B 19.28]
t=10034 A1 observe() -> ok +21t [T 11.13 P 4.65 B 19.22]
t=10052 A1 observe() -> ok +18t [T 11.02 P 4.47 B 19.17]
t=10072 A1 gather(resource_node=8) -> started +20t [T 10.89 P 4.26 B 19.11]
t=10095 A0 observe() -> ok +22t [T 10.76 P 4.05 B 19.05]
t=10115 A0 deposit(target=0,slot=0) -> success +20t [T 13.63 P 3.84 B 18.99]
t=10149 A0 move_to(target_zone=3) -> pending +33t [T 13.43 P 3.50 B 18.90]
t=10178 A1 observe() -> ok +28t [T 13.26 P 3.22 B 18.82]
t=10198 A1 gather(resource_node=8) -> started +20t [T 13.13 P 3.01 B 18.76]
t=10225 A1 observe() -> ok +26t [T 12.97 P 2.75 B 18.69]
t=10256 A1 gather(resource_node=8) -> started +31t [T 12.78 P 2.43 B 18.60]
t=10293 A1 observe() -> ok +36t [T 12.56 P 2.07 B 18.50]
t=10316 A1 gather(resource_node=8) -> started +23t [T 12.41 P 1.83 B 18.43]
t=10339 A0 observe() -> ok +22t [T 12.27 P 1.61 B 18.37]
t=10360 A0 gather(resource_node=10) -> started +21t [T 12.14 P 1.39 B 18.30]
t=10387 A0 observe() -> ok +26t [T 11.98 P 1.13 B 18.23]
t=10407 A0 move_to(target_zone=0) -> pending +20t [T 11.85 P 0.92 B 18.17]
t=10429 A1 observe() -> ok +21t [T 11.72 P 0.71 B 18.11]
t=10449 A1 move_to(target_zone=0) -> pending +20t [T 11.59 P 0.50 B 18.05]
t=10478 A0 observe() -> ok +28t [T 11.42 P 0.21 B 17.97]
t=10513 A0 observe() -> ok +35t [T 11.21 P 0.00 B 17.88]
t=10537 A0 observe() -> ok +24t [T 11.06 P 0.00 B 17.81]
t=10561 A0 observe() -> ok +24t [T 10.91 P 0.00 B 17.74]
t=10585 A0 observe() -> ok +24t [T 10.76 P 0.00 B 17.67]
t=10606 A0 observe() -> ok +21t [T 10.64 P 0.00 B 17.61]
t=10630 A0 process(input_slot=0,station=0) -> started +24t [T 10.48 P 0.00 B 17.54]
t=10653 A0 observe() -> ok +22t [T 10.35 P 0.00 B 17.48]
t=10683 A0 observe() -> ok +30t [T 10.16 P 0.00 B 17.39]
t=10725 A0 observe() -> ok +42t [T 9.90 P 0.00 B 17.27]
t=10753 A0 observe() -> ok +28t [T 9.73 P 0.00 B 17.19]
t=10777 A0 deposit(target=0,slot=1) -> success +24t [T 9.57 P 1.99 B 17.12]
t=10823 A0 move_to(target_zone=5) -> pending +45t [T 9.29 P 1.52 B 16.99]
t=10858 A1 process(input_slot=0,station=0) -> started +34t STALE(arrival_bet,age=408) [T 9.07 P 1.16 B 16.89]
t=10905 A1 observe() -> ok +46t [T 8.78 P 0.70 B 16.76]
t=10935 A1 deposit(target=0,slot=0) -> success +30t [T 8.59 P 0.38 B 18.67]
t=10969 A1 process(input_slot=1,station=0) -> started +33t [T 8.38 P 0.03 B 18.57]
t=11006 A0 observe() -> ok +36t [T 8.15 P 0.00 B 18.47]
t=11045 A0 observe() -> ok +39t [T 7.91 P 0.00 B 18.36]
t=11074 A0 observe() -> ok +29t [T 7.73 P 0.00 B 18.27]
t=11106 A0 observe() -> ok +32t [T 7.53 P 0.00 B 18.18]
t=11137 A0 observe() -> ok +31t [T 7.33 P 0.00 B 18.09]
t=11169 A0 gather(resource_node=13) -> started +32t [T 7.12 P 0.00 B 18.00]
t=11199 A0 observe() -> ok +29t [T 6.94 P 0.00 B 17.91]
t=11237 A0 gather(resource_node=13) -> started +38t [T 6.70 P 0.00 B 17.80]
t=11266 A0 observe() -> ok +28t [T 6.52 P 0.00 B 17.72]
t=11294 A0 move_to(target_zone=0) -> pending +28t [T 6.34 P 0.00 B 17.63]
t=11333 A0 observe() -> ok +38t [T 6.10 P 0.00 B 17.52]
t=11369 A0 observe() -> ok +36t [T 5.87 P 0.00 B 17.42]
t=11399 A0 observe() -> ok +30t [T 5.68 P 0.00 B 17.33]
t=11568 A1 process(input_slot=2,station=0) -> started +35t STALE(ended,age=598) [T 4.60 P 0.00 B 16.83]
t=11582 A0 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=183) [T 4.51 P 0.00 B 16.79]
