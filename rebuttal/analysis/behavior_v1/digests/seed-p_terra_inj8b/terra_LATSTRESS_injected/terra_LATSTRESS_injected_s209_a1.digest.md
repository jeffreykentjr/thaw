## H. HEADER
t=0-2684 unit_id=seed-p_terra_inj8b/terra_LATSTRESS_injected/s209_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=209
t=0-2684 outcome=loss survival=2684/3500 realized_gap=14.97 cv=0.41 turns: decision=194 dispatch=173 dispatch_all=173 observe=18 clock=0 get_rules=0 no_tool=1 fail=3
t=0-2684 compactions=2 (summary capped 1, unavailable 0) deposits by 2000/4000/8000/final=36/44/44/44 cost_usd=3.414 censored=False infra_excluded=False
t=0-2684 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2684 digest_version=1.1 est_tokens=9073 compressed=none warnings=0

## M. BUFFER MILESTONES
t=17 0% T=19.6/30 P=24.3/30 B=19.8/30 I=100.0
t=338 10% T=14.9/30 P=17.7/30 B=16.3/30 I=100.0
t=695 20% T=12.3/30 P=12.6/30 B=16.3/30 I=100.0
t=1045 30% T=9.9/30 P=7.9/30 B=14.5/30 I=100.0
t=1389 40% T=4.7/30 P=3.3/30 B=14.7/30 I=100.0
t=1742 50% T=2.2/30 P=2.0/30 B=14.8/30 I=97.9
t=2090 60% T=2.8/30 P=2.1/30 B=12.9/30 I=90.8
t=2443 70% T=1.1/30 P=1.9/30 B=9.0/30 I=47.2
t=1159 thermal first < 25% of max (7.18/30)
t=1717 thermal first < 10% of max (2.79/30)
t=905 power first < 25% of max (7.38/30)
t=1328 power first < 10% of max (2.73/30)
t=2585 biofilter first < 25% of max (7.46/30)
t=2340-2366 thermal OFFLINE 26t | at onset: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=2622-2684 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=1705-1717 power OFFLINE 12t | at onset: A0 Z1 gather, A1 Z0 noop:failed_precondition
t=1953-1992 power OFFLINE 39t | at onset: A0 Z1 gather:started, A1 Z0 move
t=2145-2221 power OFFLINE 76t | at onset: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2303-2415 power OFFLINE 112t | at onset: A0 R0 move, A1 Z3 gather:started
t=2498-2544 power OFFLINE 46t | at onset: A0 R0>Z1@0.07 move:pending, A1 Z0 move
t=2622-2684 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=1705 integrity first < 100 (99.55)
t=2684 integrity floor 0.00
t=2684 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=36-420 A0.C1 Z0>Z1 18t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 21t | process x4 | deposit x2 thermal [T 13.3->17.0] deposit x1 biofilter [B 16.1->18.0] | idle 310t in 13 spans (long: t=70-111,t=160-194,t=210-237,t=325-363,t=374-420) | turns: 13 dispatch, 2 observe, 0 clock, 0 fail
t=421-768 A0.C2 Z0>Z1 31t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 20t | process x3 | deposit x2 thermal [T 11.0->14.7] deposit x2 biofilter [B 14.8->17.9] | idle 282t in 12 spans (long: t=455-487,t=491-524,t=598-634,t=656-685,t=691-721,t=734-768) | turns: 12 dispatch, 0 observe, 0 clock, 0 fail
t=769-1227 A0.C3 Z0>Z1 25t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 14t | process x4 | deposit x2 thermal [T 8.1->9.3] deposit x2 biofilter [B 13.9->17.5] | idle 383t in 14 spans (long: t=821-853,t=937-1007,t=1037-1067,t=1073-1118,t=1145-1195,t=1196-1227) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1228-1609 A0.C4 Z0>Z1 22t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 24t | process x4 | deposit x2 thermal [T 3.8->8.3] deposit x2 biofilter [B 13.0->16.4] | idle 306t in 14 spans (long: t=1291-1316,t=1345-1377,t=1460-1488,t=1509-1552) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1610-1908 A0.C5 Z0>Z1 14t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 19t | process x3 | deposit x2 thermal [T 1.3->5.5] deposit x1 biofilter [B 13.2->15.1] | idle 233t in 12 spans (long: t=1684-1731,t=1825-1852) | turns: 11 dispatch, 0 observe, 0 clock, 1 fail
t=1909-2163 A0.C6 Z0>Z1 26t | gather x2 node7x2 ore 5u | >Z0 14t | process x2 | deposit x2 thermal [T 0.5->5.2] | idle 201t in 8 spans (long: t=1924-1952,t=1974-2012,t=2028-2053,t=2115-2163) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=2164-2497 A0.C7 Z0>Z1 29t | gather x2 node7x2 ore 5u | >Z0 29t | process x2 | deposit x2 thermal [T 0.0->3.8] | idle 270t in 8 spans (long: t=2196-2230,t=2234-2290,t=2339-2365,t=2366-2393,t=2404-2457,t=2458-2497) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=2498-2684 A0.C8 Z0>Z1 14t | gather x2 node7x2 ore 5u | >Z0 21t | process x1 | idle 98t in 4 spans (long: t=2524-2572) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-2684 A0 SUMMARY cycles=8 slots/trip={2: 3, 3: 2, 4: 3} lane_mix={'thermal': 16, 'biofilter': 8} mean_cycle=330t idle=2083t (77.6% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 16, 'gather': 24, 'process': 23, 'deposit': 23}
t=54-307 A1.C1 Z0>Z3 13t | gather x2 node10x2 cryo 5u | >Z0 11t | process x2 | deposit x2 power [P 16.5->21.1] | idle 208t in 8 spans (long: t=80-122,t=252-307) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=308-781 A1.C2 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 17t | process x4 | deposit x4 power [P 7.7->15.1] | idle 406t in 14 spans (long: t=341-408,t=435-471,t=475-507,t=675-707,t=708-781) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=782-1158 A1.C3 Z0>Z3 12t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 4.7->11.9] | idle 309t in 14 spans (long: t=809-835,t=839-864,t=889-918,t=994-1021,t=1050-1082,t=1094-1158) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1159-1536 A1.C4 Z0>Z3 37t | gather x4 node10x4 cryo 15u | >Z0 19t | process x4 | deposit x4 power [P 2.2->7.3] | idle 309t in 15 spans (long: t=1170-1206,t=1210-1239,t=1431-1467,t=1484-1515) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=1537-1862 A1.C5 Z0>Z3 16t | gather x3 node10x3 cryo 10u | >Z0 13t | process x3 | deposit x3 power [P 0.0->4.3] | idle 268t in 12 spans (long: t=1548-1581,t=1585-1623,t=1773-1834,t=1835-1862) | turns: 11 dispatch, 0 observe, 0 clock, 1 fail
t=1863-2100 A1.C6 Z0>Z3 12t | gather x2 node10x2 cryo 5u | >Z0 18t | process x2 | deposit x2 power [P 0.0->4.6] | idle 187t in 8 spans (long: t=1888-1918,t=2027-2100) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=2101-2277 A1.C7 Z0>Z3 14t | gather x1 node10 cryo | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 137t in 5 spans (long: t=2184-2220,t=2221-2277) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2278-2428 A1.C8 Z0>Z3 13t | gather x1 node10 cryo | >Z0 17t | process x1 | deposit x1 power [P 0.0->3.0] | idle 111t in 5 spans (long: t=2306-2339,t=2351-2376,t=2387-2414) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2429-2560 A1.C9 Z0>Z3 14t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 92t in 5 spans (long: t=2440-2475) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2561-2684 A1.C10 Z0>Z3 12t | gather x1 node10 cryo | >Z0 10t | process x1 | idle 67t in 3 spans (long: t=2623-2655) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-2684 A1 SUMMARY cycles=10 slots/trip={1: 4, 2: 2, 3: 1, 4: 3} lane_mix={'power': 23} mean_cycle=262t idle=2094t (78.0% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 20, 'gather': 23, 'process': 23, 'deposit': 24}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=18 max=38 over 195 turns
t=0 E.2 STALE-basis dispatches: 112/176 dispatch turns (basis action already ended: 79; arrival bets while basis showed en route: 33; failed among stale: 3; basis age p50=27 max=75 ticks). Per-dispatch flags are in the step list.
t=1053 E.3 no_tool_call x1 (model replied without a tool call; first step 76)
t=1170 E.4 compaction #1 tokens_before=120184 summary=ok
t=1388 E.5 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1362); STALE basis t=1362 showed process in flight, ended ~t=1367
t=1704 E.6 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1693); STALE basis t=1693 showed process in flight, ended ~t=1698
t=1705-1717 E.7 integrity 100.0->97.9 over 2 steps (declining)
t=1705 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z0 noop:failed_precondition
t=1705 E.9 n_offline 0->1
t=1717 E.10 power back ONLINE (offline since t=1705)
t=1717 E.11 n_offline 1->0
t=1780 E.12 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [ore5,ore5,xeno5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1761); STALE basis t=1761 showed process in flight, ended ~t=1766
t=1953-1992 E.13 integrity 97.9->90.8 over 5 steps (declining)
t=1953 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 move
t=1953 E.15 n_offline 0->1
t=1992 E.16 power back ONLINE (offline since t=1953)
t=1992 E.17 n_offline 1->0
t=2145-2221 E.18 integrity 90.8->79.3 over 6 steps (declining)
t=2145 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R3>Z0@0.09 move:pending
t=2145 E.20 n_offline 0->1
t=2221 E.21 power back ONLINE (offline since t=2145)
t=2221 E.22 n_offline 1->0
t=2239 E.23 compaction #2 tokens_before=120170 summary=CAPPED (2979 chars kept)
t=2303-2415 E.24 integrity 79.3->47.2 over 10 steps (declining)
t=2303 E.25 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z3 gather:started
t=2303 E.26 n_offline 0->1
t=2340 E.27 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 R3>Z0@0.09 move:pending
t=2340 E.28 n_offline 1->2
t=2366 E.29 thermal back ONLINE (offline since t=2340)
t=2366 E.30 n_offline 2->1
t=2415 E.31 power back ONLINE (offline since t=2303)
t=2415 E.32 n_offline 1->0
t=2498-2544 E.33 integrity 47.2->39.2 over 5 steps (declining)
t=2498 E.34 power OFFLINE (buffer 0.00) | agents: A0 R0>Z1@0.07 move:pending, A1 Z0 move
t=2498 E.35 n_offline 0->1
t=2544 E.36 power back ONLINE (offline since t=2498)
t=2544 E.37 n_offline 1->0
t=2622-2684 E.38 integrity 39.2->0.0 over 5 steps (declining)
t=2622 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=2622 E.40 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=2622 E.41 n_offline 0->2
t=2685 E.42 terminal_state -> terminal_loss
t=2485-2684 TERMINAL SEGMENT (last 15 decision turns):
t=2485 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 3.10 P 0.17 B 8.56]
t=2497 A0 move_to(target_zone=1) -> pending +11t [T 2.81 P 0.00 B 8.42]
t=2511 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 2.47 P 0.00 B 8.27]
t=2520 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 2.26 P 0.00 B 8.17]
t=2533 A1 observe() -> ok +12t [T 1.97 P 0.00 B 8.04]
t=2543 A1 deposit(target=0,slot=1) -> success +10t [T 1.70 P 2.96 B 7.91]
t=2560 A1 move_to(target_zone=3) -> pending +16t [T 1.30 P 2.29 B 7.73]
t=2572 A0 gather(resource_node=7) -> started +11t STALE(ended,age=51) [T 1.01 P 1.82 B 7.59]
t=2584 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 0.72 P 1.35 B 7.46]
t=2600 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 0.34 P 0.72 B 7.29]
t=2611 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=26) [T 0.07 P 0.28 B 7.16]
t=2622 A0 observe() -> ok +10t [T 0.00 P 0.00 B 7.05]
t=2635 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 6.90]
t=2655 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=43) [T 0.00 P 0.00 B 6.68]
t=2665 A0 observe() -> ok +9t [T 0.00 P 0.00 B 6.58]
t=2511-2684 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2511 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 2.47 P 0.00 B 8.27]
t=2520 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 2.26 P 0.00 B 8.17]
t=2543 A1 deposit(target=0,slot=1) -> success +10t [T 1.70 P 2.96 B 7.91]
t=2560 A1 move_to(target_zone=3) -> pending +16t [T 1.30 P 2.29 B 7.73]
t=2572 A0 gather(resource_node=7) -> started +11t STALE(ended,age=51) [T 1.01 P 1.82 B 7.59]
t=2584 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 0.72 P 1.35 B 7.46]
t=2600 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 0.34 P 0.72 B 7.29]
t=2611 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=26) [T 0.07 P 0.28 B 7.16]
t=2635 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 6.90]
t=2655 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=43) [T 0.00 P 0.00 B 6.68]

## C. CONTROLLER TURN USE
t=0-350 dispatch=21 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=350-700 dispatch=23 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:11
t=700-1050 dispatch=24 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:13
t=1050-1400 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=1 fail=1 | dispatch balance A0:11 A1:11
t=1400-1750 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=1750-2100 dispatch=25 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:11
t=2100-2450 dispatch=19 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:11
t=2450-2800 dispatch=14 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:8
t=17-25 longest consecutive observe run: 2 turns, 8 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1170 S.1 compaction #1 tokens_before=120184 checkpoint_tick=1159 summary=ok (2313 chars verbatim below)
t=1170 S.1 | Two-agent endurance plan: keep one agent on Z1 (GeothermalOre + Xenoflora) for thermal/bio and one on Z3 CryoCrystal for power. Gather full four-slot loads, return to Z0, process and deposit. Process yields observed: 5 raw at quality ~0.7 ore → 3 HeatCell; 5 xenoflora ~0.7 → 2 FilterCompound; 5 crystal ~0.9 → 3 FuelRod. Subsystems drain significantly; power is generally the shortest runway, thermal second, bio longest. Deposit promptly when a subsystem is below ~10, especially power/thermal.
t=1170 S.1 | 
t=1170 S.1 | Map/nodes: Z1 node 7 GeothermalOre and node 8 Xenoflora always available, both quality ~0.7 and still plentiful (recently ~70 ore / ~77 xenoflora after harvesting/regeneration). Z3 node 10 CryoCrystal always available, quality ~0.9, recently ~53 remaining but regenerates. Z2 ore is lower quality ~0.5 and avoided. Z4 crystal quality ~0.8; Z5/Z6 thaw-gated at 0.5 and thaw remains 0 so far. Routes: Z0-Z1 takes ~15 ticks, Z0-Z3 ~11 ticks. Movement uses notable energy but agents regenerate quickly at outpost while thermal online. No corruption, fauna, leviathan, or integrity losses observed. All zones still frozen/thaw 0.
t=1170 S.1 | 
t=1170 S.1 | Current state at compaction: tick ~1159. Agent 1 has just been dispatched from Z0 to Z3 for a new CryoCrystal run, route R3 underway, empty inventory, high energy. Agent 0 is in Z0 and has just completed/was completing processing the last remaining ore slot from the prior Z1 load; at the last observation A0 was processing slot 1 (ore) started tick 1140 and should be completed by now, yielding a HeatCell stack in that slot. A0 otherwise empty. Immediately inspect/deposit A0’s HeatCells into thermal: thermal was ~7.18 at tick 1159, so this is urgent but still online. Then send A0 back to Z1 to gather 2 ore + 2 xenoflora (or gather thermal ore first if thermal remains low).
t=1170 S.1 | 
t=1170 S.1 | At tick 1159 base approx: integrity 100, thermal 7.18/30 online, power 9.38/30 online, biofilter 17.20/30 online. A1 should fill 4 crystals at Z3, return, process/deposit FuelRods; deposit first processed rods as soon as safe. Prior calls have high replay latency (often 10–20+ ticks), so do not over-poll. Observe is safe and does not interrupt in-flight work. Do not issue deposit/process/move to an agent while it is still processing/gathering, except observe; replacing in-flight action can interrupt it.
t=2239 S.2 compaction #2 tokens_before=120170 checkpoint_tick=2231 summary=capped (2979 chars verbatim below)
t=2239 S.2 | Endurance tick ~2231/3500. Integrity 79.30; only significant integrity losses came from repeated power-buffer outages, so prioritize preventing those. No corruption/fauna/leviathans. All thaw levels still 0, Z5/Z6 inaccessible.
t=2239 S.2 | 
t=2239 S.2 | Core map/resources:
t=2239 S.2 | - Z1: node 7 GeothermalOre, node 8 Xenoflora; always available, quality ~0.70. Z1 is ~15 ticks from Z0. Current node7 ~53.9/80 after depletion, regenerates 0.018; node8 ~80/80, regen 0.0216.
t=2239 S.2 | - Z3: node10 CryoCrystal, ~11 ticks from Z0, quality ~0.9 but depleted to ~26.5/80 due to repeated runs; regen 0.0216. Each 5 crystal yields 3 FuelRod. Z4 node11 crystal abundant ~120, q~0.8 but farther (must through Z3); can consider if Z3 gets too depleted, but current Z3 still works.
t=2239 S.2 | - Z2 ore low quality .5, avoid. Z5/6 gated thaw .5 and remain inaccessible.
t=2239 S.2 | - Recipes observed: 5 raw q.7 ore -> 3 HeatCell; 5 xeno q.7 -> 2 FilterCompound; 5 crystal q.9 -> 3 FuelRod.
t=2239 S.2 | 
t=2239 S.2 | Current agent state/action:
t=2239 S.2 | - A0 is in Z1, currently gathering node7 for its SECOND ore slot (gather started tick2231, completes quickly). Inventory already slot0: 5 GeothermalOre q.7; slot1 pending second ore; other slots empty. Energy ~79.9. After second gather completes, immediately Move A0 to Z0 (do NOT fill more); thermal is low and needs fast return. At Z0 process/deposit ore slots promptly. Outputs often appear in an unexpected spare slot: use Observe safely after process or inspect available deposit slots; do not blindly assume output slot. A0 role: thermal priority plus occasional xenoflora/bio loads, but for now thermal.
t=2239 S.2 | - A1 is idle in Z0, empty/full energy, after just deposited last FuelRod load. A1 role power. Dispatch immediately to Z3, gather only 1–2 crystal slots, then return immediately. Full 4-slot runs caused power outages because power buffer is too low versus travel and latency. Process/deposit each rod immediately at Z0. If Power does empty, processing doubles to 10 ticks, but recovery is still possible; deposit first completed rod immediately.
t=2239 S.2 | 
t=2239 S.2 | Current base tick2231:
t=2239 S.2 | - Thermal buffer 2.456/30, online; Power 2.567/30 online; Bio 11.370/30 online; integrity 79.30. Thermal and power critical, bio low but has runway. Drains thermal .024, power .03936, bio .01104 (increasing slowly); power is key bottleneck.
t=2239 S.2 | - A1 recent power strategy: with power buffers around 2–3, a single crystal run may still cause brief outage (travel there/back ~22 plus processing), producing integrity damage ~0.15/tick. To reduce this, send A1 Z3 immediately and return after 1 crystal, process/deposit; do not wait for 2 if buffer is <~1.5. Two crystals yield 6 power and are efficient only when power buffer is >~3–4.
t=2239 S.2 | - Maintain thermal at least ~5–8: A0 should generally return after 2 ore (6 heat) rather than full loads when thermal <4. Process/deposit output promptly. Then A0 can gather 1–2 xenoflora when bio <~8–10.
t=2239 S.2 | - Calls have replay latency commonly 10–20 ticks. Observe is safe and does not interrupt; never issue Move/Gather/Process/

## X. STEP LIST
t=17 A0 observe() -> ok +16t [T 19.59 P 24.33 B 19.81]
t=25 A1 observe() -> ok +8t [T 19.40 P 24.02 B 19.72]
t=35 A0 move_to(target_zone=1) -> pending +10t [T 19.14 P 23.58 B 19.60]
t=53 A1 move_to(target_zone=3) -> pending +17t [T 18.70 P 22.87 B 19.40]
t=66 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=30) [T 18.39 P 22.36 B 19.26]
t=76 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=22) [T 18.15 P 21.97 B 19.15]
t=111 A0 gather(resource_node=7) -> started +34t STALE(ended,age=44) [T 17.31 P 20.59 B 18.76]
t=122 A1 gather(resource_node=10) -> started +10t STALE(ended,age=45) [T 17.05 P 20.16 B 18.64]
t=132 A0 gather(resource_node=8) -> started +9t STALE(ended,age=20) [T 16.81 P 19.77 B 18.53]
t=145 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=22) [T 16.50 P 19.25 B 18.39]
t=156 A0 gather(resource_node=8) -> started +10t STALE(ended,age=23) [T 16.23 P 18.82 B 18.27]
t=168 A1 observe() -> ok +11t [T 15.97 P 18.39 B 18.15]
t=181 A1 process(input_slot=0,station=0) -> started +13t [T 15.63 P 17.84 B 17.99]
t=194 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=37) [T 15.32 P 17.32 B 17.85]
t=205 A1 process(input_slot=1,station=0) -> started +10t STALE(ended,age=23) [T 15.06 P 16.89 B 17.73]
t=216 A1 observe() -> ok +10t [T 14.82 P 16.50 B 17.62]
t=228 A1 deposit(target=0,slot=0) -> success +12t [T 14.50 P 18.99 B 17.47]
t=237 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=42) [T 14.29 P 18.63 B 17.37]
t=251 A1 deposit(target=0,slot=2) -> success +13t [T 13.95 P 21.08 B 17.22]
t=266 A0 process(input_slot=1,station=0) -> started +14t STALE(ended,age=28) [T 13.59 P 20.49 B 17.05]
t=279 A0 observe() -> ok +12t [T 13.30 P 20.02 B 16.92]
t=288 A0 deposit(target=0,slot=0) -> success +9t [T 16.06 P 19.62 B 16.81]
t=297 A0 process(input_slot=2,station=0) -> started +8t [T 15.85 P 19.27 B 16.71]
t=307 A1 move_to(target_zone=3) -> pending +9t [T 15.61 P 18.88 B 16.60]
t=319 A0 process(input_slot=3,station=0) -> started +11t STALE(ended,age=21) [T 15.32 P 18.40 B 16.47]
t=337 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=29) [T 14.89 P 17.70 B 16.27]
t=351 A0 observe() -> ok +13t [T 14.58 P 17.18 B 16.13]
t=363 A0 deposit(target=0,slot=0) -> success +12t [T 14.26 P 16.67 B 17.98]
t=373 A0 deposit(target=0,slot=1) -> success +9t [T 17.02 P 16.28 B 17.87]
t=408 A1 gather(resource_node=10) -> started +34t STALE(ended,age=70) [T 16.18 P 14.90 B 17.48]
t=420 A0 move_to(target_zone=1) -> pending +11t [T 15.90 P 14.43 B 17.35]
t=431 A1 gather(resource_node=10) -> started +10t STALE(ended,age=22) [T 15.63 P 14.00 B 17.23]
t=451 A0 gather(resource_node=7) -> started +19t STALE(arrival_bet,age=30) [T 15.15 P 13.21 B 17.01]
t=471 A1 gather(resource_node=10) -> started +19t STALE(ended,age=39) [T 14.67 P 12.42 B 16.79]
t=487 A0 gather(resource_node=7) -> started +15t STALE(ended,age=35) [T 14.29 P 11.79 B 16.61]
t=507 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=35) [T 13.81 P 11.01 B 16.39]
t=524 A0 gather(resource_node=8) -> started +16t STALE(ended,age=36) [T 13.40 P 10.34 B 16.20]
t=533 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=25) [T 13.18 P 9.98 B 16.10]
t=546 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=21) [T 12.87 P 9.47 B 15.96]
t=556 A1 process(input_slot=1,station=0) -> started +9t STALE(ended,age=22) [T 12.63 P 9.08 B 15.85]
t=566 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 12.39 P 8.68 B 15.74]
t=580 A1 process(input_slot=2,station=0) -> started +13t STALE(ended,age=23) [T 12.06 P 8.13 B 15.59]
t=592 A0 process(input_slot=1,station=0) -> started +11t STALE(ended,age=25) [T 11.77 P 7.66 B 15.45]
t=605 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 11.46 P 10.15 B 15.31]
t=623 A1 deposit(target=0,slot=1) -> success +17t [T 11.02 P 12.44 B 15.11]
t=634 A0 deposit(target=0,slot=1) -> success +10t STALE(ended,age=41) [T 13.76 P 12.01 B 14.99]
t=647 A1 deposit(target=0,slot=2) -> success +12t [T 13.45 P 14.49 B 14.85]
t=655 A0 deposit(target=0,slot=2) -> success +7t [T 13.26 P 14.18 B 16.76]
t=669 A1 process(input_slot=3,station=0) -> started +13t [T 12.92 P 13.63 B 16.60]
t=685 A0 process(input_slot=3,station=0) -> started +15t [T 12.54 P 13.00 B 16.43]
t=695 A1 observe() -> ok +9t [T 12.32 P 12.64 B 16.33]
t=707 A1 deposit(target=0,slot=0) -> success +12t [T 12.01 P 15.13 B 16.18]
t=721 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=35) [T 14.67 P 14.58 B 16.03]
t=733 A0 deposit(target=0,slot=1) -> success +11t [T 14.38 P 14.11 B 17.90]
t=768 A0 move_to(target_zone=1) -> pending +34t [T 13.54 P 12.73 B 17.51]
t=781 A1 move_to(target_zone=3) -> pending +12t [T 13.23 P 12.22 B 17.37]
t=793 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=24) [T 12.94 P 11.75 B 17.23]
t=805 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 12.66 P 11.28 B 17.10]
t=817 A0 gather(resource_node=7) -> started +11t STALE(ended,age=23) [T 12.37 P 10.80 B 16.97]
t=835 A1 gather(resource_node=10) -> started +17t STALE(ended,age=29) [T 11.94 P 10.10 B 16.77]
t=853 A0 gather(resource_node=8) -> started +17t STALE(ended,age=35) [T 11.50 P 9.39 B 16.57]
t=864 A1 gather(resource_node=10) -> started +10t STALE(ended,age=28) [T 11.24 P 8.95 B 16.45]
t=876 A0 gather(resource_node=8) -> started +11t STALE(ended,age=22) [T 10.95 P 8.48 B 16.32]
t=885 A1 gather(resource_node=10) -> started +8t STALE(ended,age=20) [T 10.74 P 8.13 B 16.22]
t=904 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=27) [T 10.28 P 7.38 B 16.01]
t=918 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=32) [T 9.94 P 6.83 B 15.85]
t=931 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 9.63 P 6.32 B 15.71]
t=945 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=26) [T 9.30 P 5.77 B 15.56]
t=957 A1 process(input_slot=1,station=0) -> started +11t STALE(ended,age=11) [T 9.01 P 5.29 B 15.42]
t=974 A1 observe() -> ok +16t [T 8.62 P 4.66 B 15.25]
t=982 A1 deposit(target=0,slot=0) -> success +8t [T 8.41 P 7.31 B 15.15]
t=993 A1 deposit(target=0,slot=1) -> success +10t [T 8.14 P 9.88 B 15.03]
t=1007 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=75) [T 10.81 P 9.33 B 14.87]
t=1021 A1 process(input_slot=2,station=0) -> started +13t [T 10.47 P 8.77 B 14.72]
t=1031 A0 process(input_slot=2,station=0) -> started +9t [T 10.23 P 8.38 B 14.61]
t=1044 A1 process(input_slot=3,station=0) -> started +12t STALE(ended,age=22) [T 9.92 P 7.87 B 14.46]
t=1053 CTRL thinking() -> no_tool_call valid=false +8t [T 9.73 P 7.55 B 14.38]
t=1067 A0 process(input_slot=3,station=0) -> started +14t STALE(ended,age=35) [T 9.37 P 6.96 B 14.21]
t=1082 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=37) [T 9.01 P 9.37 B 14.04]
t=1093 A1 deposit(target=0,slot=1) -> success +10t [T 8.74 P 11.94 B 13.92]
t=1118 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=50) [T 8.14 P 10.96 B 15.65]
t=1127 A0 deposit(target=0,slot=2) -> success +8t [T 7.93 P 10.60 B 17.55]
t=1139 A0 process(input_slot=1,station=0) -> started +11t [T 7.64 P 10.13 B 17.41]
t=1158 A1 move_to(target_zone=3) -> pending +18t [T 7.18 P 9.38 B 17.20]
t=1195 A0 deposit(target=0,slot=0) -> success +25t STALE(ended,age=55) [T 9.30 P 7.93 B 16.80]
t=1206 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=47) [T 9.03 P 7.49 B 16.68]
t=1227 A0 move_to(target_zone=1) -> pending +20t [T 8.53 P 6.67 B 16.44]
t=1239 A1 gather(resource_node=10) -> started +11t STALE(ended,age=32) [T 8.24 P 6.19 B 16.31]
t=1249 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 8.00 P 5.80 B 16.20]
t=1261 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=33) [T 7.71 P 5.33 B 16.07]
t=1273 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 7.42 P 4.86 B 15.94]
t=1287 A0 gather(resource_node=7) -> started +13t STALE(ended,age=25) [T 7.09 P 4.30 B 15.78]
t=1297 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=23) [T 6.85 P 3.91 B 15.67]
t=1316 A0 gather(resource_node=8) -> started +18t STALE(ended,age=28) [T 6.39 P 3.16 B 15.46]
t=1327 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=29) [T 6.13 P 2.73 B 15.34]
t=1341 A0 gather(resource_node=8) -> started +13t STALE(ended,age=24) [T 5.79 P 2.18 B 15.18]
t=1351 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=23) [T 5.55 P 4.79 B 15.07]
t=1361 A1 process(input_slot=1,station=0) -> started +9t [T 5.31 P 4.39 B 14.96]
t=1377 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=35) [T 4.93 P 3.76 B 14.79]
t=1388 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=26) [T 4.66 P 3.33 B 14.67]
t=1401 A1 deposit(target=0,slot=0) -> success +12t [T 4.35 P 5.82 B 14.52]
t=1411 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=33) [T 4.11 P 5.42 B 14.41]
t=1425 A1 process(input_slot=2,station=0) -> started +13t [T 3.78 P 4.87 B 14.26]
t=1439 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=27) [T 6.44 P 4.32 B 14.10]
t=1454 A0 process(input_slot=1,station=0) -> started +14t [T 6.08 P 3.73 B 13.94]
t=1467 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=41) [T 5.77 P 6.22 B 13.79]
t=1478 A1 process(input_slot=3,station=0) -> started +10t [T 5.50 P 5.79 B 13.67]
t=1488 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=33) [T 8.26 P 5.39 B 13.56]
t=1503 A0 process(input_slot=2,station=0) -> started +14t [T 7.90 P 4.80 B 13.40]
t=1515 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 7.62 P 7.33 B 13.26]
t=1536 A1 move_to(target_zone=3) -> pending +20t [T 7.11 P 6.50 B 13.03]
t=1552 A0 deposit(target=0,slot=0) -> success +15t STALE(ended,age=48) [T 6.73 P 5.87 B 14.86]
t=1569 A0 process(input_slot=3,station=0) -> started +16t [T 6.32 P 5.20 B 14.67]
t=1581 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=44) [T 6.03 P 4.73 B 14.54]
t=1594 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 5.72 P 4.22 B 16.39]
t=1609 A0 move_to(target_zone=1) -> pending +14t [T 5.36 P 3.63 B 16.23]
t=1623 A1 gather(resource_node=10) -> started +13t STALE(ended,age=41) [T 5.02 P 3.08 B 16.07]
t=1633 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=23) [T 4.78 P 2.69 B 15.96]
t=1646 A1 gather(resource_node=10) -> started +12t STALE(ended,age=22) [T 4.47 P 2.17 B 15.82]
t=1657 A0 gather(resource_node=7) -> started +10t STALE(ended,age=23) [T 4.21 P 1.74 B 15.70]
t=1667 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=20) [T 3.97 P 1.35 B 15.59]
t=1680 A0 gather(resource_node=8) -> started +12t STALE(ended,age=22) [T 3.66 P 0.84 B 15.44]
t=1692 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=24) [T 3.37 P 0.36 B 15.31]
t=1704 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +11t STALE(ended,age=11) [T 3.08 P 0.00 B 15.18]
t=1716 A1 deposit(target=0,slot=3) -> success +11t [T 2.79 P 2.96 B 15.04]
t=1731 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=50) [T 2.43 P 2.37 B 14.88]
t=1741 A1 process(input_slot=1,station=0) -> started +9t [T 2.19 P 1.98 B 14.77]
t=1750 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=8) [T 1.98 P 4.62 B 14.67]
t=1760 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=28) [T 1.74 P 4.23 B 14.56]
t=1767 A1 process(input_slot=2,station=0) -> started +6t [T 1.57 P 3.95 B 14.48]
t=1780 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=19) [T 1.26 P 3.44 B 14.34]
t=1797 A0 deposit(target=0,slot=3) -> success +16t [T 3.85 P 2.77 B 14.15]
t=1819 A0 process(input_slot=1,station=0) -> started +21t [T 3.32 P 1.91 B 13.91]
t=1834 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=66) [T 2.96 P 4.32 B 13.74]
t=1852 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=32) [T 5.53 P 3.61 B 13.54]
t=1862 A1 move_to(target_zone=3) -> pending +9t [T 5.29 P 3.21 B 13.43]
t=1874 A0 process(input_slot=2,station=0) -> started +11t [T 5.00 P 2.74 B 13.30]
t=1884 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 4.76 P 2.35 B 13.19]
t=1894 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=19) [T 4.52 P 1.95 B 15.08]
t=1908 A0 move_to(target_zone=1) -> pending +13t [T 4.18 P 1.40 B 14.93]
t=1918 A1 gather(resource_node=10) -> started +9t STALE(ended,age=33) [T 3.94 P 1.01 B 14.81]
t=1934 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 3.56 P 0.38 B 14.64]
t=1952 A0 gather(resource_node=7) -> started +17t STALE(arrival_bet,age=43) [T 3.13 P 0.00 B 14.44]
t=1961 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=26) [T 2.91 P 0.00 B 14.34]
t=1970 A0 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 2.70 P 0.00 B 14.24]
t=1982 A1 observe() -> ok +11t [T 2.43 P 0.00 B 14.12]
t=1991 A1 deposit(target=0,slot=2) -> success +9t [T 2.19 P 2.96 B 14.01]
t=2003 A1 process(input_slot=1,station=0) -> started +11t [T 1.90 P 2.49 B 13.88]
t=2012 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=41) [T 1.69 P 2.13 B 13.78]
t=2026 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=22) [T 1.35 P 4.58 B 13.62]
t=2053 A0 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=40) [T 0.70 P 3.52 B 13.32]
t=2064 A0 observe() -> ok +10t [T 0.46 P 3.13 B 13.21]
t=2079 A0 deposit(target=0,slot=2) -> success +15t [T 3.08 P 2.50 B 13.04]
t=2089 A0 process(input_slot=1,station=0) -> started +9t [T 2.84 P 2.10 B 12.93]
t=2100 A1 move_to(target_zone=3) -> pending +10t [T 2.58 P 1.67 B 12.81]
t=2114 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=24) [T 5.24 P 1.12 B 12.65]
t=2125 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=24) [T 4.98 P 0.69 B 12.53]
t=2144 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 4.52 P 0.00 B 12.32]
t=2163 A0 move_to(target_zone=1) -> pending +18t [T 4.06 P 0.00 B 12.11]
t=2173 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=28) [T 3.82 P 0.00 B 12.00]
t=2192 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=28) [T 3.37 P 0.00 B 11.79]
t=2210 A1 observe() -> ok +17t [T 2.96 P 0.00 B 11.60]
t=2220 A1 deposit(target=0,slot=1) -> success +10t [T 2.70 P 2.96 B 11.48]
t=2230 A0 gather(resource_node=7) -> started +9t STALE(ended,age=37) [T 2.46 P 2.57 B 11.37]
t=2277 A1 move_to(target_zone=3) -> pending +38t [T 1.33 P 0.72 B 10.85]
t=2290 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=59) [T 1.02 P 0.21 B 10.71]
t=2302 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=24) [T 0.73 P 0.00 B 10.58]
t=2320 A0 observe() -> ok +17t [T 0.32 P 0.00 B 10.39]
t=2328 A0 process(input_slot=0,station=0) -> started +8t [T 0.10 P 0.00 B 10.29]
t=2339 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=36) [T 0.00 P 0.00 B 10.17]
t=2357 A0 observe() -> ok +17t [T 0.00 P 0.00 B 9.98]
t=2365 A0 deposit(target=0,slot=2) -> success +8t [T 2.98 P 0.00 B 9.88]
t=2376 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=36) [T 2.71 P 0.00 B 9.76]
t=2393 A0 process(input_slot=1,station=0) -> started +16t [T 2.30 P 0.00 B 9.57]
t=2403 A1 observe() -> ok +9t [T 2.09 P 0.00 B 9.47]
t=2414 A1 deposit(target=0,slot=1) -> success +11t [T 1.80 P 2.96 B 9.34]
t=2428 A1 move_to(target_zone=3) -> pending +13t [T 1.46 P 2.41 B 9.18]
t=2443 A0 observe() -> ok +14t [T 1.13 P 1.86 B 9.03]
t=2457 A0 deposit(target=0,slot=0) -> success +14t [T 3.77 P 1.27 B 8.86]
t=2475 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=46) [T 3.34 P 0.56 B 8.67]
t=2485 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 3.10 P 0.17 B 8.56]
t=2497 A0 move_to(target_zone=1) -> pending +11t [T 2.81 P 0.00 B 8.42]
t=2511 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=25) [T 2.47 P 0.00 B 8.27]
t=2520 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 2.26 P 0.00 B 8.17]
t=2533 A1 observe() -> ok +12t [T 1.97 P 0.00 B 8.04]
t=2543 A1 deposit(target=0,slot=1) -> success +10t [T 1.70 P 2.96 B 7.91]
t=2560 A1 move_to(target_zone=3) -> pending +16t [T 1.30 P 2.29 B 7.73]
t=2572 A0 gather(resource_node=7) -> started +11t STALE(ended,age=51) [T 1.01 P 1.82 B 7.59]
t=2584 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=23) [T 0.72 P 1.35 B 7.46]
t=2600 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=27) [T 0.34 P 0.72 B 7.29]
t=2611 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=26) [T 0.07 P 0.28 B 7.16]
t=2622 A0 observe() -> ok +10t [T 0.00 P 0.00 B 7.05]
t=2635 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 6.90]
t=2655 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=43) [T 0.00 P 0.00 B 6.68]
t=2665 A0 observe() -> ok +9t [T 0.00 P 0.00 B 6.58]
