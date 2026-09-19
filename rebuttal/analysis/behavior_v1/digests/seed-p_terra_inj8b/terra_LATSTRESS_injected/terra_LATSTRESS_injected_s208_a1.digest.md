## H. HEADER
t=0-3001 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s208_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=208
t=0-3001 outcome=loss survival=3001/3500 realized_gap=14.23 cv=0.40 turns: decision=219 dispatch=204 dispatch_all=204 observe=11 clock=0 get_rules=0 no_tool=0 fail=4
t=0-3001 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=38/51/51/51 cost_usd=3.890 censored=False infra_excluded=False
t=0-3001 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3001 digest_version=1.1 est_tokens=10031 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=342 10% T=17.8/30 P=14.5/30 B=16.2/30 I=100.0
t=695 20% T=12.3/30 P=9.6/30 B=18.3/30 I=100.0
t=1038 30% T=13.1/30 P=8.1/30 B=14.5/30 I=100.0
t=1392 40% T=10.6/30 P=0.2/30 B=18.6/30 I=100.0
t=1742 50% T=11.2/30 P=3.2/30 B=14.8/30 I=92.9
t=2091 60% T=5.8/30 P=1.8/30 B=16.9/30 I=91.7
t=2447 70% T=3.3/30 P=0.0/30(OFF) B=13.0/30 I=67.9
t=2784 80% T=1.2/30 P=0.0/30(OFF) B=9.3/30 I=40.1
t=1523 thermal first < 25% of max (7.45/30)
t=2466 thermal first < 10% of max (2.82/30)
t=1065 power first < 25% of max (7.08/30)
t=1330 power first < 10% of max (2.65/30)
t=2944 biofilter first < 25% of max (7.50/30)
t=2839-2859 thermal OFFLINE 20t | at onset: A0 Z0 process:success, A1 Z0 process
t=2984-3001 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 process
t=1402-1435 power OFFLINE 33t | at onset: A0 Z0 move, A1 Z1 gather:started
t=2147-2188 power OFFLINE 41t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2264-2365 power OFFLINE 101t | at onset: A0 Z0 noop, A1 Z3 gather:started
t=2447-2479 power OFFLINE 32t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2562-2707 power OFFLINE 145t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2784-2887 power OFFLINE 103t | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2972-3001 power OFFLINE until death/horizon | at onset: A0 Z0 move, A1 Z0 process:started
t=1402 integrity first < 100 (99.25)
t=3001 integrity floor 0.00
t=3001 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=38-420 A0.C1 Z0>Z1 27t | gather x4 node7x4 ore 15u | >Z0 14t | process x3 | deposit x3 thermal [T 13.7->19.4] | idle 313t in 13 spans (long: t=53-82,t=86-112,t=116-149,t=153-187,t=274-301,t=342-375) | turns: 12 dispatch, 2 observe, 0 clock, 1 fail
t=421-793 A0.C2 Z0>Z1 16t | gather x3 node8x3 xeno 15u | >Z0 29t | process x4 | deposit x3 biofilter [B 13.5->18.3] deposit x1 thermal [T 11.0->13.6] | idle 301t in 13 spans (long: t=451-478,t=482-518,t=628-655,t=661-694,t=695-737,t=765-793) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=794-1050 A0.C3 Z0>Z1 25t | gather x4 node7x4 ore 15u | >Z0 20t | process x2 | deposit x2 thermal [T 8.5->13.1] | idle 195t in 10 spans (long: t=809-835,t=892-920,t=1010-1037) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=1051-1294 A0.C4 Z0>Z3 14t | gather x2 node10x2 cryo 15u | >Z0 12t | process x4 | deposit x2 power [P 3.5->7.5] deposit x2 thermal [T 8.4->13.3] | idle 184t in 12 spans (long: t=1079-1104) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=1295-1522 A0.C5 Z0>Z3 25t | gather x3 node10x3 cryo 10u | >Z0 10t | process x3 | deposit x3 power [P 0.0->6.0] | idle 166t in 11 spans | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1523-1761 A0.C6 Z0>Z3 14t | gather x3 node10x3 cryo 10u | >Z0 14t | process x3 | deposit x3 power [P 0.0->5.9] | idle 182t in 11 spans (long: t=1578-1612) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=1762-2040 A0.C7 Z0>Z3 19t | gather x3 node10x3 cryo 10u | >Z0 15t | process x3 | deposit x3 power [P 0.2->4.5] | idle 222t in 11 spans (long: t=1812-1839,t=1989-2022) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=2041-2322 A0.C8 Z0>Z1 25t | gather x2 node7x2 ore 5u | >Z0 21t | process x2 | deposit x2 thermal [T 3.5->6.8] | idle 222t in 9 spans (long: t=2081-2113,t=2117-2146,t=2200-2228,t=2252-2299) | turns: 8 dispatch, 0 observe, 0 clock, 1 fail
t=2323-2733 A0.C9 Z0>Z1 24t | gather x2 node7x2 ore 5u | >Z0 19t | process x2 | deposit x2 thermal [T 2.5->7.2] | idle 352t in 8 spans (long: t=2350-2404,t=2408-2446,t=2533-2733) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=2734-2909 A0.C10 Z0>Z1 22t | gather x1 node7 ore | >Z0 22t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 128t in 5 spans (long: t=2825-2858,t=2859-2909) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2910-3001 A0.C11 Z0>Z1 15t | gather x1 node7 ore | >Z0 17t | process x1 | idle 38t in 3 spans | turns: 4 dispatch, 1 observe, 0 clock, 0 fail
t=0-3001 A0 SUMMARY cycles=11 slots/trip={1: 2, 2: 3, 3: 4, 4: 2} lane_mix={'thermal': 14, 'biofilter': 3, 'power': 11} mean_cycle=268t idle=2303t (76.7% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 22, 'gather': 28, 'process': 28, 'deposit': 29}
t=48-499 A1.C1 Z0>Z3 17t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 14.2->17.7] | idle 384t in 14 spans (long: t=59-94,t=98-134,t=165-201,t=321-353,t=354-387,t=393-436,t=437-464) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=500-911 A1.C2 Z0>Z3 19t | gather x4 node10x4 cryo 15u | >Z0 20t | process x4 | deposit x4 power [P 9.6->13.7] | idle 344t in 14 spans (long: t=589-615,t=619-646,t=684-709,t=710-750,t=756-781,t=782-818,t=824-849) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=912-1368 A1.C3 Z0>Z1 19t | gather x4 node8x4 xeno 15u | >Z0 23t | process x4 | deposit x4 biofilter [B 13.8->19.2] | idle 381t in 14 spans (long: t=982-1020,t=1024-1064,t=1093-1118,t=1145-1193,t=1194-1232,t=1238-1265,t=1266-1319) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1369-1741 A1.C4 Z0>Z1 23t | gather x4 node7x4 ore 15u | >Z0 15t | process x3 | deposit x3 thermal [T 6.2->12.3] | idle 304t in 12 spans (long: t=1426-1460,t=1464-1498,t=1502-1536,t=1657-1696,t=1697-1741) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=1742-2103 A1.C5 Z0>Z1 20t | gather x3 node8x3 xeno 15u | >Z0 28t | process x4 | deposit x3 biofilter [B 12.9->16.9] deposit x1 thermal [T 5.9->8.7] | idle 290t in 13 spans (long: t=1795-1822,t=1826-1854,t=1870-1895,t=1970-2009,t=2015-2052) | turns: 13 dispatch, 0 observe, 0 clock, 0 fail
t=2104-2238 A1.C6 Z0>Z3 10t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 95t in 5 spans (long: t=2188-2238) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2239-2386 A1.C7 Z0>Z3 13t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 108t in 5 spans (long: t=2267-2311) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2387-2518 A1.C8 Z0>Z3 18t | gather x1 node10 cryo | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 92t in 5 spans (long: t=2479-2518) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2519-2720 A1.C9 Z0>Z3 14t | gather x1 node10 cryo | >Z0 37t | process x3 | deposit x1 power [P 0.0->3.0] | idle 139t in 9 spans (long: t=2626-2651,t=2662-2706) | turns: 8 dispatch, 3 observe, 0 clock, 2 fail
t=2721-2899 A1.C10 Z0>Z3 13t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 139t in 5 spans (long: t=2746-2771,t=2816-2886) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2900-3001 A1.C11 Z0>Z3 10t | gather x1 node10 cryo | >Z0 11t | process x1 | idle 44t in 3 spans | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-3001 A1 SUMMARY cycles=11 slots/trip={1: 6, 3: 1, 4: 4} lane_mix={'power': 14, 'biofilter': 7, 'thermal': 4} mean_cycle=268t idle=2320t (77.3% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 23, 'gather': 25, 'process': 27, 'deposit': 26}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=17 max=35 over 219 turns
t=0 E.2 STALE-basis dispatches: 143/208 dispatch turns (basis action already ended: 103; arrival bets while basis showed en route: 40; failed among stale: 4; basis age p50=26 max=57 ticks). Per-dispatch flags are in the step list.
t=328 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=302); STALE basis t=302 showed process in flight, ended ~t=307
t=1174 E.4 compaction #1 tokens_before=120871 summary=ok
t=1402-1435 E.5 integrity 100.0->94.4 over 4 steps (declining)
t=1402 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z1 gather:started
t=1402 E.7 n_offline 0->1
t=1435 E.8 power back ONLINE (offline since t=1402)
t=1435 E.9 n_offline 1->0
t=1673 E.10 integrity 94.4->92.9 over 1 steps (declining)
t=1909 E.11 integrity 92.9->91.7 over 1 steps (declining)
t=2147-2188 E.12 integrity 91.7->84.1 over 4 steps (declining)
t=2147 E.13 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2147 E.14 n_offline 0->1
t=2188 E.15 power back ONLINE (offline since t=2147)
t=2188 E.16 n_offline 1->0
t=2213 E.17 compaction #2 tokens_before=120340 summary=ok
t=2251 E.18 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2229); STALE basis t=2229 showed process in flight, ended ~t=2234
t=2264-2365 E.19 integrity 84.1->68.9 over 7 steps (declining)
t=2264 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z3 gather:started
t=2264 E.21 n_offline 0->1
t=2365 E.22 power back ONLINE (offline since t=2264)
t=2365 E.23 n_offline 1->0
t=2447-2479 E.24 integrity 68.9->63.2 over 4 steps (declining)
t=2447 E.25 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2447 E.26 n_offline 0->1
t=2479 E.27 power back ONLINE (offline since t=2447)
t=2479 E.28 n_offline 1->0
t=2562-2707 E.29 integrity 63.2->40.4 over 11 steps (declining)
t=2562 E.30 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2562 E.31 n_offline 0->1
t=2586 E.32 A1 deposit(target=0,slot=1) -> failed_precondition [agent is on a route; must be in a zone to deposit] valid=false | at R3>Z0@0.95; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2572); STALE basis t=2572 showed process in flight, ended ~t=2582
t=2625 E.33 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2610); STALE basis t=2610 showed process in flight, ended ~t=2620
t=2707 E.34 power back ONLINE (offline since t=2562)
t=2707 E.35 n_offline 1->0
t=2784-2887 E.36 integrity 40.4->13.6 over 7 steps (declining)
t=2784 E.37 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 move
t=2784 E.38 n_offline 0->1
t=2839 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 process
t=2839 E.40 n_offline 1->2
t=2859 E.41 thermal back ONLINE (offline since t=2839)
t=2859 E.42 n_offline 2->1
t=2887 E.43 power back ONLINE (offline since t=2784)
t=2887 E.44 n_offline 1->0
t=2972-3001 E.45 integrity 13.6->0.0 over 4 steps (declining)
t=2972 E.46 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:started
t=2972 E.47 n_offline 0->1
t=2984 E.48 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 process
t=2984 E.49 n_offline 1->2
t=3006 E.50 terminal_state -> terminal_loss
t=2805-3001 TERMINAL SEGMENT (last 15 decision turns):
t=2805 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=33) [T 0.66 P 0.00 B 9.02]
t=2814 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=30) [T 0.44 P 0.00 B 8.92]
t=2839 A0 observe() -> ok +24t [T 0.00 P 0.00 B 8.66]
t=2858 A0 deposit(target=0,slot=1) -> success +19t [T 2.98 P 0.00 B 8.44]
t=2869 A1 observe() -> ok +10t [T 2.74 P 0.00 B 8.33]
t=2886 A1 deposit(target=0,slot=1) -> success +17t [T 2.30 P 2.96 B 8.13]
t=2899 A1 move_to(target_zone=3) -> pending +12t [T 1.99 P 2.45 B 7.98]
t=2909 A0 move_to(target_zone=1) -> pending +9t [T 1.75 P 2.06 B 7.87]
t=2924 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=24) [T 1.39 P 1.46 B 7.71]
t=2936 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=26) [T 1.10 P 0.99 B 7.58]
t=2943 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=18) [T 0.94 P 0.72 B 7.50]
t=2954 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=17) [T 0.67 P 0.28 B 7.38]
t=2971 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=27) [T 0.26 P 0.00 B 7.19]
t=2983 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 7.06]
t=2996 A0 observe() -> ok +12t [T 0.00 P 0.00 B 6.92]
t=2858-3001 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2858 A0 deposit(target=0,slot=1) -> success +19t [T 2.98 P 0.00 B 8.44]
t=2886 A1 deposit(target=0,slot=1) -> success +17t [T 2.30 P 2.96 B 8.13]
t=2899 A1 move_to(target_zone=3) -> pending +12t [T 1.99 P 2.45 B 7.98]
t=2909 A0 move_to(target_zone=1) -> pending +9t [T 1.75 P 2.06 B 7.87]
t=2924 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=24) [T 1.39 P 1.46 B 7.71]
t=2936 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=26) [T 1.10 P 0.99 B 7.58]
t=2943 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=18) [T 0.94 P 0.72 B 7.50]
t=2954 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=17) [T 0.67 P 0.28 B 7.38]
t=2971 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=27) [T 0.26 P 0.00 B 7.19]
t=2983 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 7.06]

## C. CONTROLLER TURN USE
t=0-350 dispatch=20 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:9
t=350-700 dispatch=25 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:12
t=700-1050 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:12
t=1050-1400 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:10
t=1400-1750 dispatch=28 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:16 A1:12
t=1750-2100 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=2100-2450 dispatch=24 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:13
t=2450-2800 dispatch=22 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:7 A1:13
t=2800-3150 dispatch=12 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=12-27 longest consecutive observe run: 2 turns, 15 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1174 S.1 compaction #1 tokens_before=120871 checkpoint_tick=1164 summary=ok (2372 chars verbatim below)
t=1174 S.1 | We are in endurance Thaw, tick ~1164/3500. Objective is simply keep all three buffers nonzero; no integrity loss so far and agents remain clean. Thaw remains 0.0 everywhere, no threats or corruption observed.
t=1174 S.1 | 
t=1174 S.1 | Map/resource facts:
t=1174 S.1 | - Z1 is 15 ticks from Z0 (route 0) and contains GeothermalOre node 7 and Xenoflora node 8, each quality ~0.70, broadly renewable. Harvesting there creates noise but no attacks so far.
t=1174 S.1 | - Z3 is ~11 ticks from Z0 (route 3) and CryoCrystal node 10, quality ~0.90.
t=1174 S.1 | - Z2 ore quality .5; ignore. Z4 crystal .8. Z5/Z6 are thaw-gated and still inaccessible.
t=1174 S.1 | - 5 raw at q .7 produces 3 HeatCell or 2 FilterCompound. 5 crystal q .9 produces 3 FuelRod.
t=1174 S.1 | - Processing with any spare slot outputs in the first empty slot (often slot 0), not necessarily the input slot. If full it replaces input slot. Verify output slot before deposit.
t=1174 S.1 | - Process takes 5 while power online; power becomes doubled processing at buffer 0, so preserve it.
t=1174 S.1 | 
t=1174 S.1 | Current state after latest action:
t=1174 S.1 | - Base: integrity 100; thermal ~10.06/30, power ~6.18/30, biofilter ~15.15/30; all online but thermal/power low.
t=1174 S.1 | - Agent 0: Z0, energy ~95, inventory: slot1 CryoCrystal 5 q.9; slot2 GeothermalOre 5 q.7; slot3 GeothermalOre 5 q.7; slot0 empty. Last action deposited 3 FuelRod, so idle and able to process. A0 should immediately process crystal slot1 then deposit its FuelRod to protect power, then process/deposit ore slots 2/3 to rebuild thermal.
t=1174 S.1 | - Agent 1: Z0, energy 100, currently processing Xenoflora (last submitted process input slot1). Inventory before process had slots1,2,3 Xenoflora each 5 q.7, slot0 empty; process result will likely appear in slot0. A1 should deposit slot0 after completion, then process/deposit remaining xenoflora slots (use slot0 output). This protects biofilter.
t=1174 S.1 | 
t=1174 S.1 | Near-term plan:
t=1174 S.1 | 1. Prioritize A0’s remaining crystal -> FuelRod and deposit before power gets near zero.
t=1174 S.1 | 2. Then A0 processes/deposits two ores, raising thermal by 6.
t=1174 S.1 | 3. A1 finishes/deposits all three remaining xeno samples, raising biofilter by 6.
t=1174 S.1 | 4. Resume loops: assign one agent to Z3 crystals when power lower; other to Z1 ore or xeno based on shortest runway. Travel is expensive, so fill four slots normally, but return early if power runway threatens.
t=1174 S.1 | 5. Maintain roughly buffers 15–25 rather than waiting at critical. Avoid excessive observes because latency advances many ticks.
t=2213 S.2 compaction #2 tokens_before=120340 checkpoint_tick=2200 summary=ok (2346 chars verbatim below)
t=2213 S.2 | We are at tick ~2200/3500. Integrity is 84.1 after several short power-off incidents; all subsystems currently online. No corruption/fauna/thaw changes observed; thaw is still 0.0 everywhere.
t=2213 S.2 | 
t=2213 S.2 | Current state:
t=2213 S.2 | - Base: Thermal 6.20/30 (low), Power 2.49/30 (critical), Biofilter 15.71/30 (ok). Power health ~94.7 but online. Thermal health 100.
t=2213 S.2 | - Agent 0: Z0, energy ~94, inventory slot1 = GeothermalOre 5 q0.7. Just deposited a processed ore (3 HeatCell); idle and can process slot1. Immediate task: process slot1 then deposit 3 HeatCell to shore thermal.
t=2213 S.2 | - Agent 1: Z0, energy 100, empty inventory, idle after depositing 3 FuelRod. It should immediately leave for Z3 to gather crystals because power’s remaining buffer is only ~2.5.
t=2213 S.2 | 
t=2213 S.2 | Map and resource facts:
t=2213 S.2 | - Z1: route 0 from Z0, ~15 ticks one way. GeothermalOre node 7 q~0.70 and Xenoflora node 8 q~0.70. Both renew. Current ore approx 48/80, xeno approx 68/80.
t=2213 S.2 | - Z3: route 3 from Z0, ~11 ticks one way. CryoCrystal node 10 q~0.9, but it is heavily depleted from repeated trips, currently ~25/80; still sufficient for 5-unit gathers and regens 0.0216/tick.
t=2213 S.2 | - Z4 has plentiful crystal node 11 (~120/120 q .8) but requires travel Z0-Z3-Z4; consider switching to it if Z3 becomes scarce. Z5/Z6 remain gated (thaw zero).
t=2213 S.2 | - 5 raw: ore q.7 -> 3 HeatCell; xeno q.7 -> 2 FilterCompound; crystal q.9 -> 3 FuelRod.
t=2213 S.2 | 
t=2213 S.2 | Operational play:
t=2213 S.2 | - Process action is 5 ticks online, 10 while power is off. Output often appears in first empty slot; when full it replaces input. Always inspect/use output slot correctly.
t=2213 S.2 | - We repeatedly let power reach zero while distant crystal runs occurred; each caused ~1.5–3 integrity loss before FuelRod deposit. Preserve power earlier: dispatch crystals at power ~6+, return after 2–3 crystal slots rather than filling 4 if it risks outage.
t=2213 S.2 | - Thermal also came close (3.5) but no thermal outage; A0’s current ore fixes it.
t=2213 S.2 | - Assign A0 thermal/ore for now, A1 power/crystal. Biofilter 15+ safe; collect xeno only after power/thermal are buffered.
t=2213 S.2 | - Once A0 processes/deposits remaining ore, send A0 to Z1 to refill ore or xeno as needed. A1 should go Z3 now, gather 2–3 crystal slots, return immediately, process/deposit first FuelRod before power hits zero. If Z3 node gets too low, route A1 through Z3 to Z4 for q.8 crystal (likely 2 FuelRod per 5 raw, worse yield but abundant).

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=27 A1 observe() -> ok +15t [T 19.35 P 23.94 B 19.70]
t=37 A0 move_to(target_zone=1) -> pending +10t [T 19.09 P 23.50 B 19.58]
t=47 A1 move_to(target_zone=3) -> pending +9t [T 18.85 P 23.11 B 19.47]
t=65 A0 observe() -> ok +17t [T 18.44 P 22.44 B 19.28]
t=82 A0 gather(resource_node=7) -> started +17t [T 18.01 P 21.73 B 19.08]
t=94 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=46) [T 17.72 P 21.26 B 18.95]
t=112 A0 gather(resource_node=7) -> started +17t STALE(ended,age=29) [T 17.29 P 20.55 B 18.75]
t=134 A1 gather(resource_node=10) -> started +21t STALE(ended,age=39) [T 16.76 P 19.69 B 18.51]
t=149 A0 gather(resource_node=7) -> started +14t STALE(ended,age=36) [T 16.40 P 19.10 B 18.34]
t=161 A1 gather(resource_node=10) -> started +11t STALE(ended,age=26) [T 16.11 P 18.62 B 18.21]
t=187 A0 gather(resource_node=7) -> started +25t STALE(ended,age=37) [T 15.49 P 17.60 B 17.92]
t=201 A1 gather(resource_node=10) -> started +13t STALE(ended,age=39) [T 15.15 P 17.05 B 17.77]
t=214 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=26) [T 14.84 P 16.54 B 17.63]
t=228 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=26) [T 14.50 P 15.99 B 17.47]
t=239 A0 observe() -> ok +10t [T 14.26 P 15.59 B 17.36]
t=249 A0 process(input_slot=0,station=0) -> started +10t [T 14.00 P 15.16 B 17.24]
t=261 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=32) [T 13.71 P 14.69 B 17.11]
t=273 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 16.42 P 14.22 B 16.98]
t=291 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=29) [T 15.99 P 16.51 B 16.78]
t=301 A0 process(input_slot=1,station=0) -> started +9t [T 15.75 P 16.11 B 16.67]
t=315 A1 process(input_slot=1,station=0) -> started +13t [T 15.42 P 15.56 B 16.51]
t=328 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +12t STALE(ended,age=26) [T 15.10 P 15.05 B 16.37]
t=341 A0 deposit(target=0,slot=0) -> success +12t [T 17.79 P 14.54 B 16.22]
t=353 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=37) [T 17.50 P 17.07 B 16.09]
t=375 A0 process(input_slot=2,station=0) -> started +21t [T 16.98 P 16.20 B 15.85]
t=387 A1 process(input_slot=2,station=0) -> started +11t [T 16.69 P 15.73 B 15.72]
t=398 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 19.42 P 15.30 B 15.60]
t=420 A0 move_to(target_zone=1) -> pending +21t [T 18.90 P 14.43 B 15.35]
t=436 A1 deposit(target=0,slot=0) -> success +15t STALE(ended,age=48) [T 18.51 P 16.80 B 15.18]
t=447 A0 gather(resource_node=8) -> started +10t STALE(arrival_bet,age=26) [T 18.25 P 16.37 B 15.05]
t=464 A1 process(input_slot=3,station=0) -> started +16t [T 17.84 P 15.70 B 14.87]
t=478 A0 gather(resource_node=8) -> started +13t STALE(ended,age=30) [T 17.50 P 15.15 B 14.71]
t=490 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 17.22 P 17.67 B 14.58]
t=499 A1 move_to(target_zone=3) -> pending +8t [T 17.00 P 17.32 B 14.48]
t=518 A0 gather(resource_node=8) -> started +18t STALE(ended,age=39) [T 16.54 P 16.57 B 14.27]
t=533 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=33) [T 16.18 P 15.98 B 14.10]
t=546 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=27) [T 15.87 P 15.47 B 13.96]
t=558 A1 gather(resource_node=10) -> started +11t STALE(ended,age=24) [T 15.58 P 15.00 B 13.83]
t=575 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=28) [T 15.18 P 14.33 B 13.64]
t=585 A1 gather(resource_node=10) -> started +9t STALE(ended,age=26) [T 14.94 P 13.94 B 13.53]
t=597 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 14.65 P 13.46 B 15.40]
t=606 A0 process(input_slot=1,station=0) -> started +8t [T 14.43 P 13.11 B 15.30]
t=615 A1 gather(resource_node=10) -> started +8t STALE(ended,age=29) [T 14.22 P 12.75 B 15.20]
t=627 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=20) [T 13.93 P 12.28 B 17.07]
t=646 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=30) [T 13.47 P 11.53 B 16.86]
t=655 A0 process(input_slot=2,station=0) -> started +8t [T 13.26 P 11.18 B 16.76]
t=667 A1 observe() -> ok +11t [T 12.99 P 10.75 B 16.64]
t=678 A1 process(input_slot=0,station=0) -> started +11t [T 12.70 P 10.27 B 16.50]
t=694 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=38) [T 12.32 P 9.64 B 18.33]
t=709 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=30) [T 11.96 P 12.05 B 18.16]
t=737 A0 process(input_slot=3,station=0) -> started +27t [T 11.29 P 10.95 B 17.85]
t=750 A1 process(input_slot=1,station=0) -> started +12t [T 10.98 P 10.44 B 17.71]
t=764 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 13.64 P 9.89 B 17.55]
t=781 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=30) [T 13.23 P 12.22 B 17.37]
t=793 A0 move_to(target_zone=1) -> pending +11t [T 12.94 P 11.75 B 17.23]
t=818 A1 process(input_slot=2,station=0) -> started +24t [T 12.34 P 10.76 B 16.96]
t=835 A0 gather(resource_node=7) -> started +16t STALE(arrival_bet,age=41) [T 11.94 P 10.10 B 16.77]
t=849 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=30) [T 11.60 P 12.54 B 16.62]
t=860 A0 gather(resource_node=7) -> started +10t STALE(ended,age=24) [T 11.34 P 12.11 B 16.49]
t=874 A1 process(input_slot=3,station=0) -> started +13t [T 11.00 P 11.56 B 16.34]
t=888 A0 gather(resource_node=7) -> started +13t STALE(ended,age=27) [T 10.66 P 11.01 B 16.19]
t=897 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=22) [T 10.45 P 13.65 B 16.09]
t=911 A1 move_to(target_zone=1) -> pending +13t [T 10.11 P 13.10 B 15.93]
t=920 A0 gather(resource_node=7) -> started +8t STALE(ended,age=31) [T 9.90 P 12.75 B 15.83]
t=930 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=18) [T 9.66 P 12.36 B 15.72]
t=946 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=25) [T 9.27 P 11.73 B 15.55]
t=956 A1 gather(resource_node=8) -> started +9t STALE(ended,age=25) [T 9.03 P 11.33 B 15.43]
t=966 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 8.79 P 10.94 B 15.32]
t=978 A1 gather(resource_node=8) -> started +11t STALE(ended,age=21) [T 8.50 P 10.47 B 15.19]
t=989 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 11.24 P 10.03 B 15.07]
t=1004 A0 process(input_slot=1,station=0) -> started +14t [T 10.88 P 9.44 B 14.91]
t=1020 A1 gather(resource_node=8) -> started +15t STALE(ended,age=41) [T 10.50 P 8.81 B 14.73]
t=1037 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=32) [T 13.09 P 8.14 B 14.54]
t=1050 A0 move_to(target_zone=3) -> pending +12t [T 12.78 P 7.63 B 14.40]
t=1064 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=43) [T 12.44 P 7.08 B 14.24]
t=1075 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=24) [T 12.18 P 6.65 B 14.12]
t=1087 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=22) [T 11.89 P 6.18 B 13.99]
t=1104 A0 gather(resource_node=10) -> started +16t STALE(ended,age=28) [T 11.48 P 5.51 B 13.80]
t=1118 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=30) [T 11.14 P 4.96 B 15.65]
t=1127 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=22) [T 10.93 P 4.60 B 15.55]
t=1139 A1 process(input_slot=1,station=0) -> started +11t [T 10.64 P 4.13 B 15.41]
t=1154 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=26) [T 10.28 P 3.54 B 15.25]
t=1163 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 10.06 P 6.18 B 15.15]
t=1184 A0 process(input_slot=1,station=0) -> started +10t [T 9.56 P 5.36 B 14.92]
t=1193 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=53) [T 9.34 P 5.00 B 16.82]
t=1207 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=22) [T 9.01 P 7.45 B 16.66]
t=1219 A0 process(input_slot=2,station=0) -> started +11t [T 8.72 P 6.98 B 16.53]
t=1232 A1 process(input_slot=2,station=0) -> started +12t [T 8.41 P 6.47 B 16.39]
t=1242 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=22) [T 11.17 P 6.08 B 16.28]
t=1253 A0 process(input_slot=3,station=0) -> started +10t [T 10.90 P 5.64 B 16.16]
t=1265 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=32) [T 10.62 P 5.17 B 18.02]
t=1279 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=25) [T 13.28 P 4.62 B 17.87]
t=1294 A0 move_to(target_zone=3) -> pending +14t [T 12.92 P 4.03 B 17.70]
t=1319 A1 process(input_slot=3,station=0) -> started +24t [T 12.32 P 3.04 B 17.43]
t=1329 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=34) [T 12.08 P 2.65 B 17.32]
t=1343 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=23) [T 11.74 P 2.10 B 19.16]
t=1356 A0 gather(resource_node=10) -> started +12t STALE(ended,age=26) [T 11.43 P 1.59 B 19.02]
t=1368 A1 move_to(target_zone=1) -> pending +11t [T 11.14 P 1.12 B 18.89]
t=1379 A0 gather(resource_node=10) -> started +10t STALE(ended,age=22) [T 10.88 P 0.68 B 18.77]
t=1391 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 10.59 P 0.21 B 18.63]
t=1401 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=32) [T 10.35 P 0.00 B 18.52]
t=1414 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=22) [T 10.04 P 0.00 B 18.38]
t=1422 A1 gather(resource_node=7) -> started +7t STALE(ended,age=20) [T 9.85 P 0.00 B 18.29]
t=1434 A0 deposit(target=0,slot=3) -> success +11t STALE(ended,age=19) [T 9.56 P 2.96 B 18.16]
t=1445 A0 process(input_slot=1,station=0) -> started +10t [T 9.30 P 2.53 B 18.04]
t=1460 A1 gather(resource_node=7) -> started +14t STALE(ended,age=37) [T 8.94 P 1.94 B 17.87]
t=1471 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=25) [T 8.67 P 4.50 B 17.75]
t=1486 A0 process(input_slot=2,station=0) -> started +14t [T 8.31 P 3.91 B 17.58]
t=1498 A1 gather(resource_node=7) -> started +11t STALE(ended,age=37) [T 8.02 P 3.44 B 17.45]
t=1510 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 7.74 P 5.97 B 17.32]
t=1522 A0 move_to(target_zone=3) -> pending +11t [T 7.45 P 5.50 B 17.19]
t=1536 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=37) [T 7.11 P 4.95 B 17.03]
t=1551 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=28) [T 6.75 P 4.36 B 16.87]
t=1560 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=23) [T 6.54 P 4.00 B 16.77]
t=1574 A0 gather(resource_node=10) -> started +13t STALE(ended,age=22) [T 6.20 P 3.45 B 16.61]
t=1585 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=24) [T 8.94 P 3.02 B 16.49]
t=1601 A1 process(input_slot=1,station=0) -> started +15t [T 8.55 P 2.39 B 16.31]
t=1612 A0 gather(resource_node=10) -> started +10t STALE(ended,age=37) [T 8.29 P 1.95 B 16.19]
t=1626 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 10.95 P 1.40 B 16.04]
t=1637 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=24) [T 10.69 P 0.97 B 15.92]
t=1651 A1 process(input_slot=2,station=0) -> started +13t [T 10.35 P 0.42 B 15.76]
t=1661 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=23) [T 10.11 P 0.03 B 15.65]
t=1672 A0 deposit(target=0,slot=3) -> success +10t STALE(ended,age=10) [T 9.85 P 2.96 B 15.53]
t=1685 A0 process(input_slot=1,station=0) -> started +12t [T 9.54 P 2.45 B 15.39]
t=1696 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=44) [T 12.27 P 2.02 B 15.27]
t=1706 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 12.03 P 4.62 B 15.16]
t=1728 A0 process(input_slot=2,station=0) -> started +21t [T 11.50 P 3.76 B 14.91]
t=1741 A1 move_to(target_zone=1) -> pending +12t [T 11.19 P 3.24 B 14.77]
t=1750 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=21) [T 10.98 P 5.89 B 14.67]
t=1761 A0 move_to(target_zone=3) -> pending +10t [T 10.71 P 5.46 B 14.55]
t=1770 A1 gather(resource_node=8) -> started +8t STALE(arrival_bet,age=28) [T 10.50 P 5.10 B 14.45]
t=1780 A0 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=18) [T 10.26 P 4.71 B 14.34]
t=1791 A1 gather(resource_node=8) -> started +10t STALE(ended,age=20) [T 9.99 P 4.28 B 14.22]
t=1808 A0 gather(resource_node=10) -> started +16t STALE(ended,age=27) [T 9.58 P 3.61 B 14.03]
t=1822 A1 gather(resource_node=8) -> started +13t STALE(ended,age=30) [T 9.25 P 3.06 B 13.87]
t=1839 A0 gather(resource_node=10) -> started +16t STALE(ended,age=30) [T 8.84 P 2.39 B 13.69]
t=1854 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=31) [T 8.48 P 1.80 B 13.52]
t=1867 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=27) [T 8.17 P 1.29 B 13.38]
t=1882 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=14) [T 7.81 P 0.70 B 13.21]
t=1895 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=40) [T 7.50 P 0.18 B 13.07]
t=1908 A0 deposit(target=0,slot=3) -> success +12t STALE(ended,age=25) [T 7.18 P 2.96 B 12.93]
t=1923 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=27) [T 6.82 P 2.37 B 14.76]
t=1933 A0 process(input_slot=1,station=0) -> started +9t [T 6.58 P 1.98 B 14.65]
t=1945 A1 process(input_slot=3,station=0) -> started +11t [T 6.30 P 1.50 B 14.52]
t=1960 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=26) [T 5.94 P 3.91 B 14.35]
t=1969 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=23) [T 8.72 P 3.56 B 14.25]
t=1983 A0 process(input_slot=2,station=0) -> started +13t [T 8.38 P 3.01 B 14.10]
t=2009 A1 process(input_slot=1,station=0) -> started +25t [T 7.76 P 1.99 B 13.81]
t=2022 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=38) [T 7.45 P 4.47 B 13.67]
t=2040 A0 move_to(target_zone=1) -> pending +17t [T 7.02 P 3.77 B 13.47]
t=2052 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=42) [T 6.73 P 3.29 B 15.34]
t=2065 A1 process(input_slot=2,station=0) -> started +12t [T 6.42 P 2.78 B 15.19]
t=2077 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=36) [T 6.13 P 2.31 B 15.06]
t=2090 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 5.82 P 1.80 B 16.92]
t=2103 A1 move_to(target_zone=3) -> pending +12t [T 5.50 P 1.29 B 16.77]
t=2113 A0 gather(resource_node=7) -> started +9t STALE(ended,age=35) [T 5.26 P 0.89 B 16.66]
t=2126 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=22) [T 4.95 P 0.38 B 16.52]
t=2135 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 4.74 P 0.03 B 16.42]
t=2146 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=32) [T 4.47 P 0.00 B 16.30]
t=2157 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 4.21 P 0.00 B 16.18]
t=2167 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=20) [T 3.97 P 0.00 B 16.07]
t=2187 A1 deposit(target=0,slot=1) -> success +19t STALE(ended,age=29) [T 3.49 P 2.96 B 15.85]
t=2199 A0 deposit(target=0,slot=2) -> success +11t STALE(ended,age=31) [T 6.20 P 2.49 B 15.71]
t=2228 A0 process(input_slot=1,station=0) -> started +15t [T 5.50 P 1.35 B 15.39]
t=2238 A1 move_to(target_zone=3) -> pending +9t [T 5.26 P 0.95 B 15.28]
t=2251 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +12t STALE(ended,age=22) [T 4.95 P 0.44 B 15.14]
t=2263 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 4.66 P 0.00 B 15.01]
t=2299 A0 deposit(target=0,slot=0) -> success +35t [T 6.80 P 0.00 B 14.61]
t=2311 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=47) [T 6.51 P 0.00 B 14.48]
t=2322 A0 move_to(target_zone=1) -> pending +10t [T 6.25 P 0.00 B 14.35]
t=2332 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=20) [T 6.01 P 0.00 B 14.24]
t=2346 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=23) [T 5.67 P 0.00 B 14.09]
t=2364 A1 deposit(target=0,slot=1) -> success +17t STALE(ended,age=31) [T 5.24 P 2.96 B 13.89]
t=2386 A1 move_to(target_zone=3) -> pending +21t [T 4.71 P 2.09 B 13.65]
t=2404 A0 gather(resource_node=7) -> started +17t STALE(ended,age=57) [T 4.28 P 1.39 B 13.45]
t=2419 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=32) [T 3.92 P 0.80 B 13.28]
t=2435 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 3.54 P 0.17 B 13.11]
t=2446 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=41) [T 3.27 P 0.00 B 12.99]
t=2455 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=19) [T 3.06 P 0.00 B 12.89]
t=2465 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=18) [T 2.82 P 0.00 B 12.78]
t=2478 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=22) [T 2.50 P 2.96 B 12.63]
t=2489 A0 deposit(target=0,slot=2) -> success +10t STALE(ended,age=23) [T 5.24 P 2.53 B 12.51]
t=2504 A0 process(input_slot=1,station=0) -> started +14t [T 4.88 P 1.94 B 12.35]
t=2518 A1 move_to(target_zone=3) -> pending +13t [T 4.54 P 1.39 B 12.19]
t=2532 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 7.21 P 0.84 B 12.04]
t=2549 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=30) [T 6.80 P 0.17 B 11.85]
t=2561 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=11) [T 6.51 P 0.00 B 11.72]
t=2571 A1 process(input_slot=0,station=0) -> started +9t [T 6.27 P 0.00 B 11.61]
t=2586 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 5.91 P 0.00 B 11.44]
t=2598 A1 move_to(target_zone=0) -> pending +11t [T 5.62 P 0.00 B 11.31]
t=2609 A1 process(input_slot=0,station=0) -> started +10t [T 5.36 P 0.00 B 11.19]
t=2625 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 4.98 P 0.00 B 11.01]
t=2634 A1 observe() -> ok +8t [T 4.78 P 0.00 B 10.92]
t=2651 A1 process(input_slot=0,station=0) -> started +17t [T 4.35 P 0.00 B 10.72]
t=2665 A1 observe() -> ok +13t [T 4.04 P 0.00 B 10.58]
t=2689 A1 observe() -> ok +24t [T 3.46 P 0.00 B 10.31]
t=2706 A1 deposit(target=0,slot=1) -> success +17t [T 3.03 P 2.96 B 10.12]
t=2720 A1 move_to(target_zone=3) -> pending +13t [T 2.70 P 2.41 B 9.96]
t=2733 A0 move_to(target_zone=1) -> pending +12t [T 2.38 P 1.90 B 9.82]
t=2742 A1 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=21) [T 2.17 P 1.54 B 9.72]
t=2755 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=21) [T 1.86 P 1.03 B 9.57]
t=2771 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=28) [T 1.47 P 0.40 B 9.40]
t=2783 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=27) [T 1.18 P 0.00 B 9.27]
t=2805 A1 process(input_slot=0,station=0) -> started +21t STALE(arrival_bet,age=33) [T 0.66 P 0.00 B 9.02]
t=2814 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=30) [T 0.44 P 0.00 B 8.92]
t=2839 A0 observe() -> ok +24t [T 0.00 P 0.00 B 8.66]
t=2858 A0 deposit(target=0,slot=1) -> success +19t [T 2.98 P 0.00 B 8.44]
t=2869 A1 observe() -> ok +10t [T 2.74 P 0.00 B 8.33]
t=2886 A1 deposit(target=0,slot=1) -> success +17t [T 2.30 P 2.96 B 8.13]
t=2899 A1 move_to(target_zone=3) -> pending +12t [T 1.99 P 2.45 B 7.98]
t=2909 A0 move_to(target_zone=1) -> pending +9t [T 1.75 P 2.06 B 7.87]
t=2924 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=24) [T 1.39 P 1.46 B 7.71]
t=2936 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=26) [T 1.10 P 0.99 B 7.58]
t=2943 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=18) [T 0.94 P 0.72 B 7.50]
t=2954 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=17) [T 0.67 P 0.28 B 7.38]
t=2971 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=27) [T 0.26 P 0.00 B 7.19]
t=2983 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=28) [T 0.00 P 0.00 B 7.06]
t=2996 A0 observe() -> ok +12t [T 0.00 P 0.00 B 6.92]
