## H. HEADER
t=0-3500 unit_id=seed-p_lshort_r6/terra_LATSHORT_replay_f1/s203_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 6.0Hz effort=low seed=203
t=0-3500 outcome=win survival=3500/3500 realized_gap=12.18 cv=0.64 turns: decision=315 dispatch=280 dispatch_all=280 observe=29 clock=0 get_rules=0 no_tool=0 fail=6
t=0-3500 compactions=3 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=48/76/76/76 cost_usd=5.804 censored=False infra_excluded=False
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-3500 digest_version=1.1 est_tokens=12571 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/21 P=24.6/30 B=19.9/20 I=100.0
t=341 10% T=17.8/21 P=23.6/30 B=20.0/20 I=100.0
t=697 20% T=15.3/21 P=21.6/30 B=20.0/20 I=100.0
t=1049 30% T=9.8/21 P=13.7/30 B=18.1/20 I=100.0
t=1397 40% T=10.5/21 P=18.0/30 B=19.7/20 I=100.0
t=1746 50% T=8.1/21 P=16.3/30 B=19.1/20 I=100.0
t=2098 60% T=5.6/21 P=10.4/30 B=18.6/20 I=100.0
t=2449 70% T=6.2/21 P=4.6/30 B=19.4/20 I=100.0
t=2789 80% T=4.1/21 P=0.0/30(OFF) B=16.9/20 I=97.0
t=3148 90% T=1.4/21 P=2.0/30 B=12.9/20 I=62.2
t=3500 100% T=4.3/21 P=0.0/30(OFF) B=9.0/20 I=34.7
t=1865 thermal first < 25% of max (5.24/21)
t=2747 thermal first < 10% of max (2.07/21)
t=2382 power first < 25% of max (7.24/30)
t=2697 power first < 10% of max (2.85/30)
t=3211-3252 thermal OFFLINE 41t | at onset: A0 Z0 move, A1 Z0 deposit:success
t=3382-3432 thermal OFFLINE 50t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=2778-2856 power OFFLINE 78t | at onset: A0 Z0 process:started, A1 Z0 move
t=2968-3123 power OFFLINE 155t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z3 gather
t=3432-3500 power OFFLINE until death/horizon | at onset: A0 Z0 deposit:success, A1 Z3 gather
t=2778 integrity first < 100 (98.65)
t=3500 integrity floor 34.65
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=36-365 A0.C1 Z0>Z1 15t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 20t | process x4 | deposit x2 thermal [T 14.4->18.7] deposit x2 biofilter [B 17.3->20.0] | idle 252t in 16 spans (long: t=51-77,t=163-188,t=214-243,t=264-295) | turns: 14 dispatch, 2 observe, 0 clock, 2 fail
t=366-707 A0.C2 Z0>Z1 14t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 19t | process x4 | deposit x2 thermal [T 13.1->16.0] deposit x2 biofilter [B 17.0->20.0] | idle 266t in 14 spans (long: t=572-622,t=639-665) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=708-1117 A0.C3 Z0>Z1 16t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 32t | process x4 | deposit x2 thermal [T 7.8->12.1] deposit x2 biofilter [B 16.2->19.4] | idle 334t in 14 spans (long: t=737-768,t=772-801,t=830-906,t=922-949,t=955-1016) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1118-1375 A0.C4 Z0>Z1 20t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 17t | process x4 | deposit x2 thermal [T 8.3->12.2] deposit x2 biofilter [B 17.6->20.0] | idle 182t in 14 spans (long: t=1327-1352) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1376-1680 A0.C5 Z0>Z1 21t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 24t | process x4 | deposit x2 thermal [T 7.6->11.3] deposit x2 biofilter [B 17.9->20.0] | idle 229t in 14 spans (long: t=1639-1666) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1681-1979 A0.C6 Z0>Z1 22t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 19t | process x4 | deposit x2 thermal [T 5.2->9.4] deposit x2 biofilter [B 17.5->20.0] | idle 223t in 14 spans (long: t=1807-1857) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1980-2220 A0.C7 Z0>Z1 15t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 20t | process x4 | deposit x2 thermal [T 5.6->10.1] deposit x2 biofilter [B 18.4->20.0] | idle 165t in 14 spans | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2221-2578 A0.C8 Z0>Z1 25t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 19t | process x4 | deposit x2 thermal [T 5.1->9.0] deposit x2 biofilter [B 17.8->20.0] | idle 282t in 14 spans (long: t=2287-2317,t=2478-2506,t=2507-2578) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2579-2967 A0.C9 Z0>Z1 20t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 28t | process x3 | deposit x2 thermal [T 1.7->5.0] | idle 319t in 11 spans (long: t=2626-2668,t=2702-2761,t=2788-2874,t=2875-2933,t=2939-2967) | turns: 10 dispatch, 2 observe, 0 clock, 1 fail
t=2968-3147 A0.C10 Z0>Z1 18t | gather x1 node7 ore | >Z0 16t | process x1 | deposit x1 thermal [T 0.6->3.4] | idle 132t in 5 spans (long: t=3068-3147) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=3148-3268 A0.C11 Z0>Z1 16t | gather x1 node7 ore | >Z0 17t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 78t in 5 spans (long: t=3225-3251) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=3269-3500 A0.C12 Z0>Z1 20t | gather x3 node7x3 ore 15u | >Z0 21t | process x2 | deposit x2 thermal [T 0.0->4.5] | idle 160t in 9 spans (long: t=3302-3337,t=3464-3491) | turns: 9 dispatch, 5 observe, 0 clock, 1 fail
t=0-3500 A0 SUMMARY cycles=12 slots/trip={1: 2, 3: 2, 4: 8} lane_mix={'thermal': 23, 'biofilter': 17} mean_cycle=288t idle=2622t (74.9% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 24, 'gather': 41, 'process': 39, 'deposit': 41}
t=21-284 A1.C1 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 18.4->26.1] | idle 196t in 14 spans (long: t=239-267) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=285-654 A1.C2 Z0>Z3 11t | gather x4 node10x4 cryo 20u | >Z0 17t | process x4 | deposit x4 power [P 15.4->23.6] | idle 301t in 15 spans (long: t=324-356,t=383-409,t=509-538,t=558-587,t=603-644) | turns: 14 dispatch, 1 observe, 0 clock, 1 fail
t=655-1101 A1.C3 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 13.3->18.2] | idle 379t in 14 spans (long: t=691-723,t=750-790,t=843-938,t=965-1024) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1102-1360 A1.C4 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 15t | process x4 | deposit x4 power [P 13.5->20.1] | idle 191t in 14 spans (long: t=1314-1343) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1361-1655 A1.C5 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 18t | process x4 | deposit x4 power [P 13.7->20.3] | idle 227t in 14 spans | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1656-1994 A1.C6 Z0>Z4 25t | gather x4 node11x4 cryo 15u | >Z0 31t | process x4 | deposit x4 power [P 11.3->14.8] | idle 251t in 14 spans (long: t=1801-1864) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1995-2306 A1.C7 Z0>Z4 28t | gather x4 node11x4 cryo 15u | >Z0 29t | process x4 | deposit x4 power [P 8.5->10.7] | idle 224t in 14 spans (long: t=2193-2230) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2307-2589 A1.C8 Z0>Z4 22t | gather x4 node11x4 cryo 15u | >Z0 24t | process x4 | deposit x4 power [P 3.2->7.9] | idle 195t in 14 spans (long: t=2372-2405) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=2590-2919 A1.C9 Z0>Z4 33t | gather x2 node11x2 cryo 5u | >Z0 24t | process x3 | deposit x2 power [P 0.0->2.2] | idle 247t in 10 spans (long: t=2611-2653,t=2684-2753,t=2829-2855,t=2869-2899) | turns: 9 dispatch, 2 observe, 0 clock, 1 fail
t=2920-3327 A1.C10 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 0.0->4.2] | idle 335t in 14 spans (long: t=2949-2976,t=3040-3089,t=3211-3278,t=3284-3318) | turns: 14 dispatch, 6 observe, 0 clock, 0 fail
t=3328-3500 A1.C11 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 12t | idle 94t in 3 spans (long: t=3357-3393,t=3397-3441) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-3500 A1 SUMMARY cycles=11 slots/trip={2: 2, 4: 9} lane_mix={'power': 40} mean_cycle=315t idle=2640t (75.4% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 22, 'gather': 41, 'process': 39, 'deposit': 39}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=9 p90=14 max=68 over 315 turns
t=0 E.2 STALE-basis dispatches: 180/286 dispatch turns (basis action already ended: 144; arrival bets while basis showed en route: 36; failed among stale: 6; basis age p50=21 max=100 ticks). Per-dispatch flags are in the step list.
t=295 E.3 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=259); STALE basis t=259 showed process in flight, ended ~t=264
t=330 E.4 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=314); STALE basis t=314 showed process in flight, ended ~t=319
t=425 E.5 A1 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=410); STALE basis t=410 showed gather in flight, ended ~t=413
t=1010 E.6 compaction #1 tokens_before=120818 summary=ok
t=1852 E.7 compaction #2 tokens_before=120976 summary=ok
t=2747 E.8 compaction #3 tokens_before=121385 summary=ok
t=2761 E.9 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,xeno5,ore5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2697); STALE basis t=2697 showed process in flight, ended ~t=2702
t=2778-2856 E.10 integrity 100.0->87.1 over 7 steps (declining)
t=2778 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 move
t=2778 E.12 n_offline 0->1
t=2806 E.13 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=2789); STALE basis t=2789 showed process in flight, ended ~t=2799
t=2856 E.14 power back ONLINE (offline since t=2778)
t=2856 E.15 n_offline 1->0
t=2968-3123 E.16 integrity 87.1->62.2 over 17 steps (declining)
t=2968 E.17 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z3 gather
t=2968 E.18 n_offline 0->1
t=3123 E.19 power back ONLINE (offline since t=2968)
t=3123 E.20 n_offline 1->0
t=3211-3252 E.21 integrity 62.2->55.7 over 4 steps (declining)
t=3211 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 deposit:success
t=3211 E.23 n_offline 0->1
t=3252 E.24 thermal back ONLINE (offline since t=3211)
t=3252 E.25 n_offline 1->0
t=3372 E.26 A0 gather(resource_node=7) -> failed_precondition [inventory full] valid=false | at Z1; inv [filt2,ore5,ore5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=3364); STALE basis t=3364 showed gather in flight, ended ~t=3367
t=3382-3500 E.27 integrity 55.7->34.7 over 12 steps (declining)
t=3382 E.28 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=3382 E.29 n_offline 0->1
t=3432 E.30 thermal back ONLINE (offline since t=3382)
t=3432 E.31 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z3 gather
t=3501 E.32 terminal_state -> terminal_win
t=3393-3500 TERMINAL SEGMENT (last 10 decision turns):
t=3393 A1 gather(resource_node=10) -> started +11t STALE(ended,age=39) [T 0.00 P 1.29 B 10.20]
t=3403 A0 observe() -> ok +9t [T 0.00 P 0.94 B 10.10]
t=3412 A0 process(input_slot=1,station=0) -> started +9t [T 0.00 P 0.55 B 9.99]
t=3421 A0 observe() -> ok +8t [T 0.00 P 0.23 B 9.90]
t=3431 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 9.78]
t=3441 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=47) [T 2.74 P 0.00 B 9.67]
t=3453 A0 process(input_slot=2,station=0) -> started +11t [T 2.45 P 0.00 B 9.53]
t=3465 A0 observe() -> ok +11t [T 2.18 P 0.00 B 9.41]
t=3482 A0 observe() -> ok +17t [T 1.78 P 0.00 B 9.23]
t=3491 A0 deposit(target=0,slot=1) -> success +9t [T 4.54 P 0.00 B 9.11]
t=3353-3500 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3353 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=25) [T 0.53 P 2.87 B 10.64]
t=3363 A0 gather(resource_node=7) -> started +9t STALE(ended,age=25) [T 0.29 P 2.47 B 10.53]
t=3372 A0 gather(resource_node=7) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 0.07 P 2.12 B 10.43]
t=3381 A0 move_to(target_zone=0) -> pending +8t [T 0.00 P 1.77 B 10.33]
t=3393 A1 gather(resource_node=10) -> started +11t STALE(ended,age=39) [T 0.00 P 1.29 B 10.20]
t=3412 A0 process(input_slot=1,station=0) -> started +9t [T 0.00 P 0.55 B 9.99]
t=3431 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 9.78]
t=3441 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=47) [T 2.74 P 0.00 B 9.67]
t=3453 A0 process(input_slot=2,station=0) -> started +11t [T 2.45 P 0.00 B 9.53]
t=3491 A0 deposit(target=0,slot=1) -> success +9t [T 4.54 P 0.00 B 9.11]

## C. CONTROLLER TURN USE
t=0-350 dispatch=32 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:14 A1:16
t=350-700 dispatch=29 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:14
t=700-1050 dispatch=19 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=1050-1400 dispatch=39 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:19 A1:20
t=1400-1750 dispatch=32 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:15
t=1750-2100 dispatch=33 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:16
t=2100-2450 dispatch=32 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:18 A1:14
t=2450-2800 dispatch=25 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:13
t=2800-3150 dispatch=22 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:8 A1:13
t=3150-3500 dispatch=23 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:9
t=3100-3115 longest consecutive observe run: 3 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1010 S.1 compaction #1 tokens_before=120818 checkpoint_tick=960 summary=ok (2498 chars verbatim below)
t=1010 S.1 | We are running a stable two-lane supply loop at tick ~960, all subsystems online, integrity 100. Thaw remains 0.0 everywhere despite elapsed time.
t=1010 S.1 | 
t=1010 S.1 | Plan:
t=1010 S.1 | - Agent 0 handles Z1 mixed GeothermalOre + Xenoflora: gather four slots alternating ore, flora (2 each), return Z0, process/deposit all. This supplies HeatCells and FilterCompounds.
t=1010 S.1 | - Agent 1 handles Z3 CryoCrystal: fill 4 slots, return Z0, process/deposit FuelRods, then repeat. Power has the fastest drain and must receive frequent deposits.
t=1010 S.1 | - Always deposit output immediately once a processing run completes. Outputs can move to a different empty slot / lowest free slot, so observe inventory before selecting deposit slot if uncertain.
t=1010 S.1 | 
t=1010 S.1 | Map/resources:
t=1010 S.1 | - Z1 nodes: Ore node 7 and flora node 8, both always accessible, quality ~0.7. They have been harvested repeatedly; latest rough quantities during last runs were ore ~63–66 and flora ~65–68, with regeneration. Still usable.
t=1010 S.1 | - Z3 node 10 CryoCrystal always accessible, quality ~0.9. Heavily harvested; latest quantity ~40 and regenerates. Still usable. Z4 crystal node 11 is large (~120, q~0.8) if Z3 depletes, but requires additional travel via Z3.
t=1010 S.1 | - Z2 ore q~30 but poor q~0.5, not preferred.
t=1010 S.1 | - Z5/Z6 thaw-gated and inaccessible.
t=1010 S.1 | 
t=1010 S.1 | Current state at last observation/action:
t=1010 S.1 | - Tick 960.
t=1010 S.1 | - Base: thermal buffer ~8.96/21 (low but online), power ~14.21/30 (low but online), bio ~17.09/20. No offline failures yet.
t=1010 S.1 | - Agent 0 is at Z0, processing an ore in slot 0 from a full mixed Z1 load. It started around tick 950, completes around 955; by now it should be done and produce HeatCell (likely slot 0 due no open slots). Immediately deposit that HeatCell to urgently refill thermal, then process its remaining flora/ore/flora and deposit outputs.
t=1010 S.1 | - Agent 1 is at Z0, processing CryoCrystal slot 1; it began tick 960 and completes ~965, producing FuelRod. Inventory before start: slot0 empty, slots1–3 raw crystals; slot0 was deposited already. After completion deposit FuelRod (likely slot0), then process slots 2 and 3 and deposit. Power is low, so prioritize FuelRod deposit after each completed process.
t=1010 S.1 | - Both agents have high energy, no corruption/leviathan threats.
t=1010 S.1 | 
t=1010 S.1 | Problems:
t=1010 S.1 | - Tool latency occasionally advanced many ticks, so avoid redundant observes but use observe to confirm slot layout after long elapsed intervals.
t=1010 S.1 | - Attempting deposit from original raw-slot index often failed because processing output shifts/replaces into an empty low slot. Check availability or infer slot0.
t=1852 S.2 compaction #2 tokens_before=120976 checkpoint_tick=1811 summary=ok (2202 chars verbatim below)
t=1852 S.2 | At tick 1811, integrity remains 100 and all three subsystems are online, but thermal and power are relatively low: thermal 6.54/21, power 13.72/30, biofilter 18.40/20. No corruption, fauna, or thaw changes (all thaw levels still 0).
t=1852 S.2 | 
t=1852 S.2 | Stable plan:
t=1852 S.2 | - Agent 0 is the mixed Z1 lane: gather four slots alternating GeothermalOre node 7 and Xenoflora node 8 (2 ore, 2 flora), return Z0, process and deposit each output immediately. Ore yields ~3 HeatCell per 5 raw at q~0.7; flora yields ~2 FilterCompound.
t=1852 S.2 | - Agent 1 is power lane. Initially Z3 node 10 q~0.9, but this was depleted down to ~10–18. Switched agent 1 to Z4 node 11, CryoCrystal q~0.8, huge/resilient q~100–120. Four full slots yield ~2 FuelRods each (instead of 3 from Z3), but supply is adequate. Route to Z4 is Z0->Z3->Z4 and return is long; prioritize deposits and fill all four slots.
t=1852 S.2 | 
t=1852 S.2 | Current status:
t=1852 S.2 | - Agent 0 is IN Z0, energy 64 (regenerating), with full raw inventory:
t=1852 S.2 |   slot0 GeothermalOre 5 q0.7,
t=1852 S.2 |   slot1 Xenoflora 5 q0.7,
t=1852 S.2 |   slot2 GeothermalOre 5 q0.7,
t=1852 S.2 |   slot3 Xenoflora 5 q0.7.
t=1852 S.2 |   It just completed travel at tick 1811. Immediately process slot0 and deposit output (slot0 is normally the output location after processing) because thermal is only ~6.5. Then process/deposit flora slot1, ore slot2, flora slot3. Deposit promptly.
t=1852 S.2 | - Agent 1 is IN Z0, energy 55.6, inventory likely four raw Z4 CryoCrystals q0.8 (it completed return from Z4). It needs process slot0 then deposit FuelRod; process each remaining slot and deposit. Power is low-ish but has enough runway. Outputs appear in empty low slot0 after processing; deposit slot0.
t=1852 S.2 | 
t=1852 S.2 | Important operational notes:
t=1852 S.2 | - Processing takes 5 ticks; deposit is instant, but API latency often advances 8–20 ticks, so usually issue actions directly rather than excessive observes. Confirm inventory only if a deposit fails.
t=1852 S.2 | - Never issue gather/deposit while agent is on a route.
t=1852 S.2 | - Node 7/8 Z1 now around q51 and q57 respectively, regenerating; still adequate. Node 11 Z4 around q103 and regenerates, preferred for power. Z3 node10 is depleted but regenerates slowly; avoid it now.
t=1852 S.2 | - After clearing current loads, send A0 back to Z1; send A1 back to Z4 (target_zone=4 automatically routes via Z3).
t=2747 S.3 compaction #3 tokens_before=121385 checkpoint_tick=2697 summary=ok (2851 chars verbatim below)
t=2747 S.3 | At tick 2697, integrity is still 100 and all subsystems online, but thermal and power are both critical/low: thermal 3.27/21, power 2.85/30, biofilter 17.89/20. No corruption, fauna, thaw, or route hazards observed; all thaw levels remain 0.
t=2747 S.3 | 
t=2747 S.3 | Roles / strategy:
t=2747 S.3 | - Agent 0 operates Z1 mixed thermal/bio lane: alternating node 7 GeothermalOre and node 8 Xenoflora. Both quality ~0.7, each 5 raw yields 3 HeatCells or 2 FilterCompounds.
t=2747 S.3 | - Agent 1 operates Z4 power lane: node 11 CryoCrystal quality ~0.8, each 5 raw yields 2 FuelRods. Route is long (Z0→Z3→Z4), so normally fill all four slots, but power critically low requires frequent processing/deposit immediately upon return.
t=2747 S.3 | 
t=2747 S.3 | Current status:
t=2747 S.3 | - A0 is IN Z0, energy 72.4, inventory:
t=2747 S.3 |   slot0 GeothermalOre 5 q0.7,
t=2747 S.3 |   slot1 Xenoflora 5 q0.7,
t=2747 S.3 |   slot2 GeothermalOre 5 q0.7,
t=2747 S.3 |   slot3 empty.
t=2747 S.3 |   It has just STARTED processing slot0 at tick 2697 (5 ticks remaining). As soon as completed, deposit output from slot0 immediately: thermal is only ~3.3 and must be rescued. Then process/deposit slot2 (ore) promptly; process/deposit flora slot1 too afterward. Do not leave Z0 again until thermal is materially safer.
t=2747 S.3 | - A1 is IN Z4, energy 72.5, inventory likely two completed raw CryoCrystal slots (slot0, slot1) after gathers. It last issued its second gather and it should be complete. Power is critically low (~2.85), so DO NOT gather 3rd/4th slot: immediately `move_to(target_zone=0)` after checking it is in-zone/completed. On arrival, process slot0 and deposit immediately, then slot1. This is urgent; even one deposit gives only +2 FuelRod, but prevents power lapse.
t=2747 S.3 | 
t=2747 S.3 | Operational behavior:
t=2747 S.3 | - API replay latency is variable and can jump 10–30 ticks. Always use direct commands with minimal observations. Long action completion usually occurs by the subsequent command.
t=2747 S.3 | - Outputs place in the first empty slot, normally slot0. Deposit slot0.
t=2747 S.3 | - Since power buffer risks zero, it can go offline during return; processing then doubles to 10 ticks, but can still be recovered. Avoid any unnecessary delay, especially on A1.
t=2747 S.3 | - Thermal also has ~136 ticks runway at current nominal drain, but A0’s processing and immediate deposit should stabilize it.
t=2747 S.3 | - Once A0 finishes its remaining current inventory, likely send it back Z1 only after thermal buffer reaches roughly 9–12. Once A1 deposits the two crystal slots, decide whether to process full return load before going Z4 again; power should ideally be raised above ~10–12 before another roundtrip.
t=2747 S.3 | 
t=2747 S.3 | Nodes:
t=2747 S.3 | - Z1 node7 currently ~37 (regens 0.018), node8 ~51 (regens 0.0216): adequate but repeatedly depleted; alternating is good.
t=2747 S.3 | - Z4 node11 currently ~74 (regens 0.024): adequate, preferred for power.
t=2747 S.3 | - Z3 node10 ~37 q0.9 but was formerly depleted and is lower total; avoid except emergency.
t=2747 S.3 | - Z2 ore quality ~0.5 (poor). Z5/Z6 remain inaccessible due thaw gate.

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=13 A1 observe() -> ok +4t [T 19.69 P 24.49 B 19.86]
t=20 A1 move_to(target_zone=3) -> pending +7t [T 19.50 P 24.17 B 19.77]
t=35 A0 move_to(target_zone=1) -> pending +14t [T 19.14 P 23.58 B 19.60]
t=41 A1 gather(resource_node=10) -> started +5t STALE(arrival_bet,age=20) [T 18.99 P 23.35 B 19.54]
t=51 A0 observe() -> ok +9t [T 18.78 P 22.99 B 19.44]
t=67 A1 gather(resource_node=10) -> started +16t STALE(ended,age=25) [T 18.37 P 22.32 B 19.25]
t=77 A0 gather(resource_node=7) -> started +9t [T 18.13 P 21.93 B 19.14]
t=86 A1 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 17.91 P 21.58 B 19.04]
t=95 A0 gather(resource_node=8) -> started +8t STALE(ended,age=17) [T 17.70 P 21.22 B 18.94]
t=103 A1 gather(resource_node=10) -> started +7t STALE(ended,age=16) [T 17.50 P 20.91 B 18.85]
t=110 A0 gather(resource_node=7) -> started +6t STALE(ended,age=14) [T 17.34 P 20.63 B 18.77]
t=117 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=13) [T 17.17 P 20.36 B 18.70]
t=124 A0 gather(resource_node=8) -> started +6t STALE(ended,age=13) [T 17.00 P 20.08 B 18.62]
t=131 A1 observe() -> ok +6t [T 16.86 P 19.84 B 18.55]
t=137 A1 process(input_slot=0,station=0) -> started +6t [T 16.69 P 19.57 B 18.48]
t=147 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=22) [T 16.45 P 19.17 B 18.37]
t=157 A1 process(input_slot=1,station=0) -> started +9t STALE(ended,age=19) [T 16.21 P 18.78 B 18.26]
t=168 A0 observe() -> ok +10t [T 15.97 P 18.39 B 18.15]
t=176 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 15.75 P 21.03 B 18.05]
t=188 A0 process(input_slot=0,station=0) -> started +11t [T 15.46 P 20.56 B 17.91]
t=198 A1 process(input_slot=2,station=0) -> started +9t [T 15.22 P 20.17 B 17.80]
t=208 A0 process(input_slot=1,station=0) -> started +9t STALE(ended,age=19) [T 14.98 P 19.77 B 17.69]
t=217 A1 observe() -> ok +8t [T 14.79 P 19.46 B 17.60]
t=224 A1 deposit(target=0,slot=0) -> success +7t [T 14.60 P 22.14 B 17.52]
t=233 A1 process(input_slot=3,station=0) -> started +8t [T 14.38 P 21.79 B 17.42]
t=243 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=34) [T 17.14 P 21.40 B 17.31]
t=251 A0 deposit(target=0,slot=1) -> success +7t [T 16.95 P 21.08 B 19.22]
t=258 A0 process(input_slot=2,station=0) -> started +6t [T 16.78 P 20.81 B 19.14]
t=267 A1 deposit(target=0,slot=1) -> success +8t STALE(ended,age=33) [T 16.57 P 23.45 B 19.04]
t=275 A1 deposit(target=0,slot=0) -> success +7t [T 16.38 P 26.14 B 18.95]
t=284 A1 move_to(target_zone=3) -> pending +8t [T 16.16 P 25.78 B 18.85]
t=295 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +10t STALE(ended,age=36) [T 15.90 P 25.35 B 18.73]
t=304 A0 deposit(target=0,slot=0) -> success +8t [T 18.68 P 25.00 B 18.63]
t=313 A0 process(input_slot=3,station=0) -> started +8t [T 18.46 P 24.64 B 18.53]
t=320 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=35) [T 18.30 P 24.37 B 18.46]
t=330 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +9t STALE(ended,age=16) [T 18.06 P 23.97 B 18.35]
t=340 A0 deposit(target=0,slot=0) -> success +9t [T 17.82 P 23.58 B 19.99]
t=356 A1 gather(resource_node=10) -> started +15t STALE(ended,age=35) [T 17.43 P 22.95 B 19.81]
t=365 A0 move_to(target_zone=1) -> pending +8t [T 17.22 P 22.59 B 19.71]
t=379 A1 gather(resource_node=10) -> started +13t STALE(ended,age=22) [T 16.88 P 22.04 B 19.56]
t=399 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=33) [T 16.40 P 21.26 B 19.34]
t=409 A1 gather(resource_node=10) -> started +9t STALE(ended,age=29) [T 16.16 P 20.86 B 19.23]
t=417 A0 gather(resource_node=8) -> started +7t STALE(ended,age=17) [T 15.97 P 20.55 B 19.14]
t=425 A1 gather(resource_node=10) -> failed_precondition valid=false +7t STALE(ended,age=15) [T 15.78 P 20.23 B 19.05]
t=436 A1 move_to(target_zone=0) -> pending +10t [T 15.51 P 19.80 B 18.93]
t=445 A0 gather(resource_node=7) -> started +8t STALE(ended,age=27) [T 15.30 P 19.45 B 18.83]
t=454 A1 observe() -> ok +8t [T 15.10 P 19.13 B 18.74]
t=462 A1 process(input_slot=0,station=0) -> started +8t [T 14.89 P 18.78 B 18.64]
t=473 A0 gather(resource_node=8) -> started +10t STALE(ended,age=27) [T 14.62 P 18.34 B 18.52]
t=484 A1 process(input_slot=1,station=0) -> started +10t STALE(ended,age=21) [T 14.36 P 17.91 B 18.40]
t=493 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=19) [T 14.14 P 17.56 B 18.30]
t=503 A1 process(input_slot=2,station=0) -> started +9t STALE(ended,age=18) [T 13.90 P 17.16 B 18.19]
t=513 A0 observe() -> ok +9t [T 13.69 P 16.81 B 18.09]
t=526 A0 process(input_slot=0,station=0) -> started +13t [T 13.35 P 16.26 B 17.94]
t=538 A1 process(input_slot=3,station=0) -> started +11t STALE(ended,age=34) [T 13.06 P 15.78 B 17.80]
t=547 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=20) [T 15.85 P 15.43 B 17.70]
t=557 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=18) [T 15.61 P 18.04 B 17.59]
t=566 A0 process(input_slot=1,station=0) -> started +8t [T 15.39 P 17.68 B 17.49]
t=587 A1 deposit(target=0,slot=1) -> success +20t [T 14.89 P 19.86 B 17.26]
t=602 A1 deposit(target=0,slot=2) -> success +14t [T 14.53 P 22.27 B 17.10]
t=613 A0 observe() -> ok +10t [T 14.29 P 21.87 B 16.99]
t=622 A0 deposit(target=0,slot=0) -> success +9t [T 14.05 P 21.48 B 18.88]
t=633 A0 process(input_slot=2,station=0) -> started +10t [T 13.78 P 21.05 B 18.75]
t=644 A1 deposit(target=0,slot=3) -> success +10t [T 13.52 P 23.61 B 18.63]
t=654 A1 move_to(target_zone=3) -> pending +9t [T 13.28 P 23.22 B 18.52]
t=665 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 16.02 P 22.79 B 18.40]
t=676 A0 process(input_slot=3,station=0) -> started +10t [T 15.75 P 22.35 B 18.28]
t=687 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=32) [T 15.49 P 21.92 B 18.16]
t=696 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 15.27 P 21.57 B 19.99]
t=707 A0 move_to(target_zone=1) -> pending +10t [T 15.01 P 21.13 B 19.87]
t=723 A1 gather(resource_node=10) -> started +15t STALE(ended,age=35) [T 14.62 P 20.50 B 19.69]
t=733 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=25) [T 14.38 P 20.11 B 19.58]
t=746 A1 gather(resource_node=10) -> started +12t STALE(ended,age=22) [T 14.07 P 19.60 B 19.44]
t=768 A0 gather(resource_node=8) -> started +21t STALE(ended,age=34) [T 13.54 P 18.73 B 19.19]
t=790 A1 gather(resource_node=10) -> started +21t STALE(ended,age=43) [T 13.02 P 17.87 B 18.95]
t=801 A0 gather(resource_node=7) -> started +10t STALE(ended,age=32) [T 12.75 P 17.43 B 18.83]
t=815 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=24) [T 12.42 P 16.88 B 18.68]
t=826 A0 gather(resource_node=8) -> started +10t STALE(ended,age=24) [T 12.15 P 16.45 B 18.55]
t=837 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 11.89 P 16.02 B 18.43]
t=906 A0 move_to(target_zone=0) -> pending +68t STALE(ended,age=79) [T 10.23 P 13.30 B 17.67]
t=938 A1 deposit(target=0,slot=0) -> success +31t STALE(ended,age=100) [T 9.46 P 15.04 B 17.32]
t=949 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=42) [T 9.20 P 14.61 B 17.20]
t=959 A1 process(input_slot=1,station=0) -> started +9t [T 8.96 P 14.21 B 17.09]
t=1016 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=66) [T 10.59 P 11.97 B 16.46]
t=1024 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=64) [T 10.40 P 14.66 B 16.37]
t=1031 A0 process(input_slot=1,station=0) -> started +6t [T 10.23 P 14.38 B 16.29]
t=1037 A1 process(input_slot=2,station=0) -> started +5t [T 10.09 P 14.14 B 16.22]
t=1048 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=16) [T 9.82 P 13.71 B 18.10]
t=1055 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=17) [T 9.66 P 16.44 B 18.03]
t=1065 A0 process(input_slot=2,station=0) -> started +9t [T 9.42 P 16.04 B 17.92]
t=1072 A1 process(input_slot=3,station=0) -> started +6t [T 9.25 P 15.77 B 17.84]
t=1079 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 12.08 P 15.49 B 17.76]
t=1087 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=14) [T 11.89 P 18.18 B 17.67]
t=1094 A0 process(input_slot=3,station=0) -> started +6t [T 11.72 P 17.90 B 17.60]
t=1101 A1 move_to(target_zone=3) -> pending +6t [T 11.55 P 17.63 B 17.52]
t=1109 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=14) [T 11.36 P 17.31 B 19.43]
t=1117 A0 move_to(target_zone=1) -> pending +7t [T 11.17 P 17.00 B 19.34]
t=1125 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=23) [T 10.98 P 16.68 B 19.25]
t=1137 A1 gather(resource_node=10) -> started +11t STALE(ended,age=11) [T 10.69 P 16.21 B 19.12]
t=1146 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=28) [T 10.47 P 15.85 B 19.02]
t=1154 A1 gather(resource_node=10) -> started +7t STALE(ended,age=16) [T 10.28 P 15.54 B 18.93]
t=1161 A0 gather(resource_node=8) -> started +6t STALE(ended,age=14) [T 10.11 P 15.26 B 18.86]
t=1169 A1 gather(resource_node=10) -> started +7t STALE(ended,age=14) [T 9.92 P 14.95 B 18.77]
t=1176 A0 gather(resource_node=7) -> started +6t STALE(ended,age=14) [T 9.75 P 14.67 B 18.69]
t=1184 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=14) [T 9.56 P 14.36 B 18.60]
t=1191 A0 gather(resource_node=8) -> started +6t STALE(ended,age=14) [T 9.39 P 14.08 B 18.52]
t=1199 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=7) [T 9.20 P 13.77 B 18.44]
t=1207 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=22) [T 9.01 P 13.45 B 18.35]
t=1216 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 8.79 P 16.10 B 18.25]
t=1224 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=24) [T 8.60 P 15.78 B 18.16]
t=1238 A1 process(input_slot=1,station=0) -> started +13t [T 8.26 P 15.23 B 18.01]
t=1248 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 11.02 P 14.84 B 17.90]
t=1258 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 10.78 P 17.45 B 17.78]
t=1266 A0 process(input_slot=1,station=0) -> started +7t [T 10.59 P 17.13 B 17.70]
t=1274 A1 process(input_slot=2,station=0) -> started +7t [T 10.40 P 16.82 B 17.61]
t=1282 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 10.21 P 16.50 B 19.52]
t=1289 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=14) [T 10.04 P 19.23 B 19.44]
t=1298 A0 process(input_slot=2,station=0) -> started +8t [T 9.82 P 18.87 B 19.34]
t=1308 A1 process(input_slot=3,station=0) -> started +9t [T 9.58 P 18.48 B 19.23]
t=1326 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=27) [T 12.15 P 17.77 B 19.03]
t=1343 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=34) [T 11.74 P 20.10 B 18.85]
t=1352 A0 process(input_slot=3,station=0) -> started +8t [T 11.53 P 19.75 B 18.75]
t=1360 A1 move_to(target_zone=3) -> pending +7t [T 11.34 P 19.43 B 18.66]
t=1367 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=14) [T 11.17 P 19.16 B 19.99]
t=1375 A0 move_to(target_zone=1) -> pending +7t [T 10.98 P 18.84 B 19.90]
t=1382 A1 gather(resource_node=10) -> started +6t STALE(arrival_bet,age=21) [T 10.81 P 18.57 B 19.82]
t=1396 A1 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 10.47 P 18.01 B 19.67]
t=1407 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=31) [T 10.21 P 17.58 B 19.55]
t=1423 A1 gather(resource_node=10) -> started +15t STALE(ended,age=26) [T 9.82 P 16.95 B 19.37]
t=1433 A0 gather(resource_node=8) -> started +9t STALE(ended,age=25) [T 9.58 P 16.56 B 19.26]
t=1441 A1 gather(resource_node=10) -> started +7t STALE(ended,age=17) [T 9.39 P 16.24 B 19.17]
t=1453 A0 gather(resource_node=7) -> started +11t STALE(ended,age=19) [T 9.10 P 15.77 B 19.04]
t=1463 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 8.86 P 15.38 B 18.93]
t=1472 A0 gather(resource_node=8) -> started +8t STALE(ended,age=18) [T 8.65 P 15.02 B 18.83]
t=1481 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 8.43 P 14.67 B 18.73]
t=1493 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=29) [T 8.14 P 14.20 B 18.60]
t=1505 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=23) [T 7.86 P 13.72 B 18.47]
t=1515 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=21) [T 7.62 P 16.33 B 18.36]
t=1523 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 10.42 P 16.02 B 18.27]
t=1531 A1 process(input_slot=1,station=0) -> started +7t [T 10.23 P 15.70 B 18.18]
t=1542 A0 process(input_slot=1,station=0) -> started +10t [T 9.97 P 15.27 B 18.06]
t=1555 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 9.66 P 17.76 B 17.91]
t=1565 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 9.42 P 17.36 B 19.80]
t=1577 A1 process(input_slot=2,station=0) -> started +11t [T 9.13 P 16.89 B 19.67]
t=1590 A0 process(input_slot=2,station=0) -> started +12t [T 8.82 P 16.38 B 19.53]
t=1602 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 8.53 P 18.91 B 19.39]
t=1611 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=20) [T 11.31 P 18.55 B 19.30]
t=1621 A1 process(input_slot=3,station=0) -> started +9t [T 11.07 P 18.16 B 19.18]
t=1633 A0 process(input_slot=3,station=0) -> started +11t [T 10.78 P 17.69 B 19.05]
t=1644 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 10.52 P 20.25 B 18.93]
t=1655 A1 move_to(target_zone=4) -> pending +10t [T 10.26 P 19.82 B 18.81]
t=1666 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=32) [T 9.99 P 19.39 B 19.99]
t=1680 A0 move_to(target_zone=1) -> pending +13t [T 9.66 P 18.84 B 19.83]
t=1691 A1 gather(resource_node=11) -> started +10t STALE(arrival_bet,age=35) [T 9.39 P 18.40 B 19.71]
t=1702 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=21) [T 9.13 P 17.97 B 19.59]
t=1712 A1 gather(resource_node=11) -> started +9t STALE(ended,age=20) [T 8.89 P 17.58 B 19.48]
t=1722 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 8.65 P 17.18 B 19.37]
t=1731 A1 gather(resource_node=11) -> started +8t STALE(ended,age=18) [T 8.43 P 16.83 B 19.27]
t=1745 A0 gather(resource_node=7) -> started +13t STALE(ended,age=22) [T 8.10 P 16.28 B 19.12]
t=1756 A1 gather(resource_node=11) -> started +10t STALE(ended,age=24) [T 7.83 P 15.84 B 19.00]
t=1765 A0 gather(resource_node=8) -> started +8t STALE(ended,age=19) [T 7.62 P 15.49 B 18.90]
t=1779 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=22) [T 7.28 P 14.94 B 18.74]
t=1791 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=25) [T 6.99 P 14.47 B 18.61]
t=1811 A0 observe() -> ok +19t [T 6.54 P 13.72 B 18.40]
t=1857 A0 process(input_slot=0,station=0) -> started +5t [T 5.41 P 11.87 B 17.88]
t=1864 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=84) [T 5.24 P 11.59 B 17.80]
t=1871 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=13) [T 8.07 P 11.32 B 17.73]
t=1879 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=14) [T 7.88 P 13.00 B 17.64]
t=1887 A0 process(input_slot=1,station=0) -> started +7t [T 7.69 P 12.69 B 17.55]
t=1894 A1 process(input_slot=1,station=0) -> started +6t [T 7.52 P 12.41 B 17.47]
t=1902 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=14) [T 7.33 P 12.10 B 19.38]
t=1915 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=20) [T 7.02 P 13.59 B 19.24]
t=1924 A0 process(input_slot=2,station=0) -> started +8t [T 6.80 P 13.23 B 19.14]
t=1930 A1 process(input_slot=2,station=0) -> started +5t [T 6.66 P 13.00 B 19.07]
t=1940 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=15) [T 9.42 P 12.60 B 18.96]
t=1947 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=16) [T 9.25 P 14.33 B 18.89]
t=1954 A0 process(input_slot=3,station=0) -> started +6t [T 9.08 P 14.05 B 18.81]
t=1962 A1 process(input_slot=3,station=0) -> started +7t [T 8.89 P 13.74 B 18.72]
t=1970 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 8.70 P 13.42 B 19.99]
t=1979 A0 move_to(target_zone=1) -> pending +8t [T 8.48 P 13.07 B 19.89]
t=1987 A1 deposit(target=0,slot=0) -> success +7t STALE(ended,age=24) [T 8.29 P 14.75 B 19.80]
t=1994 A1 move_to(target_zone=4) -> pending +6t [T 8.12 P 14.48 B 19.72]
t=2002 A0 gather(resource_node=7) -> started +7t STALE(arrival_bet,age=22) [T 7.93 P 14.16 B 19.64]
t=2013 A0 gather(resource_node=8) -> started +10t STALE(ended,age=10) [T 7.66 P 13.73 B 19.51]
t=2022 A0 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 7.45 P 13.37 B 19.41]
t=2030 A1 gather(resource_node=11) -> started +7t STALE(arrival_bet,age=35) [T 7.26 P 13.06 B 19.33]
t=2038 A0 gather(resource_node=8) -> started +7t STALE(ended,age=15) [T 7.06 P 12.74 B 19.24]
t=2046 A1 gather(resource_node=11) -> started +7t STALE(ended,age=15) [T 6.87 P 12.43 B 19.15]
t=2061 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=22) [T 6.51 P 11.84 B 18.98]
t=2071 A1 gather(resource_node=11) -> started +9t STALE(ended,age=24) [T 6.27 P 11.45 B 18.87]
t=2081 A1 gather(resource_node=11) -> started +9t STALE(ended,age=9) [T 6.03 P 11.05 B 18.76]
t=2089 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=27) [T 5.84 P 10.74 B 18.68]
t=2097 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=15) [T 5.65 P 10.42 B 18.59]
t=2105 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=15) [T 8.46 P 10.11 B 18.50]
t=2115 A0 process(input_slot=1,station=0) -> started +9t [T 8.22 P 9.71 B 18.39]
t=2126 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 7.95 P 9.28 B 19.99]
t=2135 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=37) [T 7.74 P 8.93 B 19.89]
t=2145 A0 process(input_slot=2,station=0) -> started +9t [T 7.50 P 8.53 B 19.78]
t=2155 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 7.26 P 10.14 B 19.67]
t=2163 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=17) [T 10.06 P 9.82 B 19.58]
t=2173 A1 process(input_slot=1,station=0) -> started +9t [T 9.82 P 9.43 B 19.47]
t=2181 A0 process(input_slot=3,station=0) -> started +7t [T 9.63 P 9.12 B 19.38]
t=2192 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=18) [T 9.37 P 10.68 B 19.26]
t=2210 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=28) [T 8.94 P 9.97 B 19.99]
t=2220 A0 move_to(target_zone=1) -> pending +9t [T 8.70 P 9.58 B 19.88]
t=2230 A1 process(input_slot=2,station=0) -> started +9t [T 8.46 P 9.19 B 19.77]
t=2245 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=24) [T 8.10 P 8.60 B 19.60]
t=2254 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=23) [T 7.88 P 10.24 B 19.50]
t=2264 A0 gather(resource_node=8) -> started +9t STALE(ended,age=18) [T 7.64 P 9.85 B 19.39]
t=2273 A1 process(input_slot=3,station=0) -> started +8t [T 7.42 P 9.50 B 19.29]
t=2283 A0 gather(resource_node=7) -> started +9t STALE(ended,age=18) [T 7.18 P 9.10 B 19.18]
t=2293 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 6.94 P 10.71 B 19.07]
t=2306 A1 move_to(target_zone=4) -> pending +12t [T 6.63 P 10.20 B 18.93]
t=2317 A0 gather(resource_node=8) -> started +10t STALE(ended,age=33) [T 6.37 P 9.76 B 18.81]
t=2328 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=10) [T 6.10 P 9.33 B 18.69]
t=2347 A1 gather(resource_node=11) -> started +18t STALE(arrival_bet,age=40) [T 5.65 P 8.58 B 18.48]
t=2357 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=28) [T 5.41 P 8.19 B 18.37]
t=2368 A1 gather(resource_node=11) -> started +10t STALE(ended,age=20) [T 5.14 P 7.76 B 18.24]
t=2381 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 7.83 P 7.24 B 18.10]
t=2395 A0 process(input_slot=1,station=0) -> started +13t [T 7.50 P 6.69 B 17.95]
t=2405 A1 gather(resource_node=11) -> started +9t STALE(ended,age=36) [T 7.26 P 6.30 B 17.84]
t=2416 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 6.99 P 5.87 B 19.71]
t=2427 A1 gather(resource_node=11) -> started +10t STALE(ended,age=21) [T 6.73 P 5.43 B 19.59]
t=2438 A0 process(input_slot=2,station=0) -> started +10t [T 6.46 P 5.00 B 19.47]
t=2448 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 6.22 P 4.61 B 19.36]
t=2459 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 8.96 P 4.17 B 19.24]
t=2472 A0 process(input_slot=3,station=0) -> started +12t [T 8.65 P 3.66 B 19.10]
t=2483 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=34) [T 8.38 P 3.23 B 18.98]
t=2494 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 8.12 P 4.80 B 18.85]
t=2506 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=33) [T 7.83 P 4.32 B 19.99]
t=2516 A1 process(input_slot=1,station=0) -> started +9t [T 7.59 P 3.93 B 19.88]
t=2525 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 7.38 P 5.58 B 19.78]
t=2534 A1 process(input_slot=2,station=0) -> started +8t [T 7.16 P 5.22 B 19.68]
t=2545 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 6.90 P 6.79 B 19.56]
t=2557 A1 process(input_slot=3,station=0) -> started +11t [T 6.61 P 6.32 B 19.43]
t=2567 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=9) [T 6.37 P 7.92 B 19.32]
t=2578 A0 move_to(target_zone=1) -> pending +10t [T 6.10 P 7.49 B 19.19]
t=2589 A1 move_to(target_zone=4) -> pending +10t [T 5.84 P 7.06 B 19.07]
t=2598 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=19) [T 5.62 P 6.70 B 18.97]
t=2607 A0 gather(resource_node=8) -> started +8t STALE(ended,age=8) [T 5.41 P 6.35 B 18.87]
t=2622 A0 gather(resource_node=7) -> started +14t STALE(ended,age=14) [T 5.05 P 5.76 B 18.71]
t=2653 A1 gather(resource_node=11) -> started +30t STALE(arrival_bet,age=63) [T 4.30 P 4.54 B 18.37]
t=2668 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=45) [T 3.94 P 3.95 B 18.20]
t=2680 A1 gather(resource_node=11) -> started +11t STALE(ended,age=26) [T 3.66 P 3.48 B 18.07]
t=2696 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=27) [T 3.27 P 2.85 B 17.89]
t=2753 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=72) [T 1.90 P 0.60 B 17.26]
t=2761 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +7t STALE(ended,age=64) [T 1.71 P 0.29 B 17.17]
t=2768 A0 deposit(target=0,slot=3) -> success +6t [T 4.54 P 0.01 B 17.10]
t=2777 A0 process(input_slot=2,station=0) -> started +8t [T 4.33 P 0.00 B 17.00]
t=2788 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=34) [T 4.06 P 0.00 B 16.88]
t=2806 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +17t STALE(ended,age=17) [T 3.63 P 0.00 B 16.68]
t=2818 A1 process(input_slot=0,station=0) -> started +11t [T 3.34 P 0.00 B 16.54]
t=2834 A0 observe() -> ok +15t [T 2.98 P 0.00 B 16.38]
t=2845 A1 observe() -> ok +11t [T 2.72 P 0.00 B 16.26]
t=2855 A1 deposit(target=0,slot=2) -> success +10t [T 2.46 P 1.96 B 16.14]
t=2863 A1 process(input_slot=1,station=0) -> started +7t [T 2.26 P 1.65 B 16.05]
t=2874 A0 deposit(target=0,slot=0) -> success +10t [T 5.00 P 1.21 B 15.93]
t=2889 A1 observe() -> ok +14t [T 4.66 P 0.66 B 15.77]
t=2899 A1 deposit(target=0,slot=0) -> success +10t [T 4.40 P 2.23 B 15.65]
t=2919 A1 move_to(target_zone=3) -> pending +19t [T 3.92 P 1.44 B 15.43]
t=2933 A0 process(input_slot=1,station=0) -> started +13t [T 3.58 P 0.89 B 15.27]
t=2945 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=25) [T 3.30 P 0.42 B 15.14]
t=2956 A0 observe() -> ok +10t [T 3.06 P 0.02 B 15.03]
t=2967 A0 move_to(target_zone=1) -> pending +11t [T 2.77 P 0.00 B 14.90]
t=2976 A1 gather(resource_node=10) -> started +8t STALE(ended,age=30) [T 2.55 P 0.00 B 14.80]
t=2986 A0 observe() -> ok +9t [T 2.34 P 0.00 B 14.70]
t=2995 A0 gather(resource_node=7) -> started +9t [T 2.10 P 0.00 B 14.59]
t=3003 A1 gather(resource_node=10) -> started +7t STALE(ended,age=26) [T 1.90 P 0.00 B 14.50]
t=3012 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=16) [T 1.69 P 0.00 B 14.40]
t=3019 A1 gather(resource_node=10) -> started +6t STALE(ended,age=15) [T 1.52 P 0.00 B 14.33]
t=3028 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 1.30 P 0.00 B 14.23]
t=3036 A0 process(input_slot=1,station=0) -> started +7t STALE(arrival_bet,age=23) [T 1.11 P 0.00 B 14.14]
t=3045 A0 observe() -> ok +8t [T 0.92 P 0.00 B 14.05]
t=3059 A0 observe() -> ok +14t [T 0.58 P 0.00 B 13.90]
t=3067 A0 deposit(target=0,slot=2) -> success +8t [T 3.37 P 0.00 B 13.80]
t=3089 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=60) [T 2.84 P 0.00 B 13.55]
t=3100 A1 observe() -> ok +10t [T 2.60 P 0.00 B 13.44]
t=3107 A1 observe() -> ok +7t [T 2.43 P 0.00 B 13.37]
t=3115 A1 observe() -> ok +8t [T 2.24 P 0.00 B 13.28]
t=3122 A1 deposit(target=0,slot=0) -> success +7t [T 2.05 P 2.96 B 13.19]
t=3136 A1 process(input_slot=1,station=0) -> started +13t [T 1.71 P 2.41 B 13.03]
t=3147 A0 move_to(target_zone=1) -> pending +10t [T 1.45 P 1.98 B 12.91]
t=3156 A1 observe() -> ok +8t [T 1.26 P 1.66 B 12.82]
t=3163 A1 deposit(target=0,slot=0) -> success +7t [T 1.06 P 4.35 B 12.74]
t=3175 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=27) [T 0.78 P 3.87 B 12.60]
t=3184 A1 process(input_slot=2,station=0) -> started +8t [T 0.56 P 3.52 B 12.50]
t=3193 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=17) [T 0.34 P 3.17 B 12.40]
t=3203 A1 observe() -> ok +9t [T 0.13 P 2.81 B 12.31]
t=3210 A1 deposit(target=0,slot=0) -> success +7t [T 0.00 P 5.50 B 12.22]
t=3219 A0 process(input_slot=1,station=0) -> started +8t STALE(arrival_bet,age=25) [T 0.00 P 5.14 B 12.12]
t=3235 A0 observe() -> ok +15t [T 0.00 P 4.55 B 11.95]
t=3251 A0 deposit(target=0,slot=2) -> success +16t [T 2.98 P 3.88 B 11.76]
t=3268 A0 move_to(target_zone=1) -> pending +16t [T 2.57 P 3.21 B 11.58]
t=3278 A1 process(input_slot=3,station=0) -> started +9t [T 2.33 P 2.82 B 11.47]
t=3289 A0 observe() -> ok +10t [T 2.09 P 2.43 B 11.36]
t=3298 A0 gather(resource_node=7) -> started +9t [T 1.85 P 2.03 B 11.25]
t=3309 A1 observe() -> ok +10t [T 1.61 P 1.64 B 11.14]
t=3318 A1 deposit(target=0,slot=0) -> success +9t [T 1.37 P 4.25 B 11.02]
t=3327 A1 move_to(target_zone=3) -> pending +8t [T 1.15 P 3.89 B 10.93]
t=3337 A0 gather(resource_node=7) -> started +9t STALE(ended,age=38) [T 0.91 P 3.50 B 10.81]
t=3353 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=25) [T 0.53 P 2.87 B 10.64]
t=3363 A0 gather(resource_node=7) -> started +9t STALE(ended,age=25) [T 0.29 P 2.47 B 10.53]
t=3372 A0 gather(resource_node=7) -> failed_precondition valid=false +8t STALE(ended,age=8) [T 0.07 P 2.12 B 10.43]
t=3381 A0 move_to(target_zone=0) -> pending +8t [T 0.00 P 1.77 B 10.33]
t=3393 A1 gather(resource_node=10) -> started +11t STALE(ended,age=39) [T 0.00 P 1.29 B 10.20]
t=3403 A0 observe() -> ok +9t [T 0.00 P 0.94 B 10.10]
t=3412 A0 process(input_slot=1,station=0) -> started +9t [T 0.00 P 0.55 B 9.99]
t=3421 A0 observe() -> ok +8t [T 0.00 P 0.23 B 9.90]
t=3431 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 9.78]
t=3441 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=47) [T 2.74 P 0.00 B 9.67]
t=3453 A0 process(input_slot=2,station=0) -> started +11t [T 2.45 P 0.00 B 9.53]
t=3465 A0 observe() -> ok +11t [T 2.18 P 0.00 B 9.41]
t=3482 A0 observe() -> ok +17t [T 1.78 P 0.00 B 9.23]
t=3491 A0 deposit(target=0,slot=1) -> success +9t [T 4.54 P 0.00 B 9.11]
