## H. HEADER
t=0-1125 unit_id=seed-p_nemo_inj8/nemotron_LATSTRESS_injected/s207_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=207
t=0-1125 outcome=loss survival=1125/3500 realized_gap=45.29 cv=0.51 turns: decision=46 dispatch=22 dispatch_all=22 observe=24 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1125 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.295 censored=False infra_excluded=False
t=0-1125 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1125 digest_version=1.1 est_tokens=5702 compressed=none warnings=0

## M. BUFFER MILESTONES
t=28 0% T=19.3/30 P=23.9/30 B=19.7/30 I=100.0
t=345 10% T=11.7/30 P=11.4/30 B=16.2/30 I=100.0
t=680 20% T=5.7/30 P=1.2/30 B=12.5/30 I=100.0
t=1039 30% T=0.6/30 P=0.0/30(OFF) B=8.5/30 I=39.9
t=616 thermal first < 25% of max (7.22/30)
t=797 thermal first < 10% of max (2.87/30)
t=449 power first < 25% of max (7.33/30)
t=647 power first < 10% of max (2.53/30)
t=1125 biofilter first < 25% of max (7.48/30)
t=942-983 thermal OFFLINE 41t | at onset: A0 Z0 process, A1 Z0 process:success
t=1076-1125 thermal OFFLINE until death/horizon | at onset: A0 Z3 move, A1 R1>Z2@0.11 move:pending
t=714-958 power OFFLINE 244t | at onset: A0 Z3 gather, A1 Z2 gather:success
t=1039-1125 power OFFLINE until death/horizon | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=714 integrity first < 100 (99.55)
t=1125 integrity floor 0.00
t=1125 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=125-573 A0.C1 Z0>Z3 41t | gather x1 node10 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 7.3->9.4] | idle 414t in 5 spans (long: t=136-201,t=205-330,t=342-402,t=408-471,t=472-573) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=574-1038 A0.C2 Z0>Z3 24t | gather x1 node10 cryo 5u | >Z0 19t | process x1 | deposit x1 power [P 0.0->3.0] | idle 425t in 5 spans (long: t=585-664,t=668-741,t=753-845,t=856-957,t=958-1038) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1039-1125 A0.C3 Z0>Z3 37t | ABORTED no gather | turns: 1 dispatch, 1 observe, 0 clock, 0 fail
t=0-1125 A0 SUMMARY cycles=3 slots/trip={0: 1, 1: 2} lane_mix={'power': 2} mean_cycle=333t idle=839t (74.6% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 5, 'gather': 2, 'process': 2, 'deposit': 2}
t=166-597 A1.C1 Z0>Z2 19t | gather x1 node9 ore 5u | >Z0 13t | process x1 | deposit x1 thermal [T 8.7->9.9] | idle 401t in 5 spans (long: t=175-263,t=267-344,t=354-418,t=424-504,t=505-597) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=598-1075 A1.C2 Z0>Z2 18t | gather x1 node9 ore 5u | >Z0 14t | process x1 | deposit x1 thermal [T 0.0->2.0] | idle 442t in 5 spans (long: t=607-679,t=683-760,t=770-866,t=877-982,t=983-1075) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1076-1125 A1.C3 Z0>Z2 25t | ABORTED no gather | turns: 1 dispatch, 1 observe, 0 clock, 0 fail
t=0-1125 A1 SUMMARY cycles=3 slots/trip={0: 1, 1: 2} lane_mix={'thermal': 2} mean_cycle=319t idle=843t (74.9% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 5, 'gather': 2, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=47 max=49 over 46 turns
t=714-983 E.2 integrity 100.0->40.8 over 11 steps (declining)
t=714 E.3 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z2 gather:success
t=714 E.4 n_offline 0->1
t=942 E.5 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=942 E.6 n_offline 1->2
t=958 E.7 power back ONLINE (offline since t=714)
t=958 E.8 n_offline 2->1
t=983 E.9 thermal back ONLINE (offline since t=942)
t=983 E.10 n_offline 1->0
t=1039-1125 E.11 integrity 40.8->0.0 over 5 steps (declining)
t=1039 E.12 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=1039 E.13 n_offline 0->1
t=1076 E.14 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 R1>Z2@0.11 move:pending
t=1076 E.15 n_offline 1->2
t=1134 E.16 terminal_state -> terminal_loss
t=760-1125 TERMINAL SEGMENT (last 15 decision turns):
t=760 A1 move_to(target_zone=0) -> pending +18t [T 3.74 P 0.00 B 11.60]
t=775 A0 observe() -> ok +14t [T 3.40 P 0.00 B 11.44]
t=797 A1 observe() -> ok +22t [T 2.87 P 0.00 B 11.20]
t=845 A0 process(input_slot=0,station=0) -> started +48t [T 1.70 P 0.00 B 10.66]
t=866 A1 process(input_slot=0,station=0) -> started +20t [T 1.19 P 0.00 B 10.43]
t=895 A0 observe() -> ok +28t [T 0.52 P 0.00 B 10.12]
t=942 A1 observe() -> ok +47t [T 0.00 P 0.00 B 9.60]
t=957 A0 deposit(slot=1,target=0) -> success +15t [T 0.00 P 2.96 B 9.42]
t=982 A1 deposit(slot=1,target=0) -> success +24t [T 1.98 P 1.98 B 9.15]
t=1003 A0 observe() -> ok +20t [T 1.50 P 1.19 B 8.93]
t=1016 A1 observe() -> ok +13t [T 1.18 P 0.68 B 8.78]
t=1038 A0 move_to(target_zone=3) -> pending +22t [T 0.63 P 0.00 B 8.53]
t=1075 A1 move_to(target_zone=2) -> pending +36t [T 0.00 P 0.00 B 8.12]
t=1101 A0 observe() -> ok +25t [T 0.00 P 0.00 B 7.85]
t=1124 A1 observe() -> ok +23t [T 0.00 P 0.00 B 7.59]
t=664-1125 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=664 A0 gather(resource_node=10) -> started +17t [T 6.04 P 1.83 B 12.66]
t=679 A1 gather(resource_node=9) -> started +14t [T 5.68 P 1.24 B 12.49]
t=741 A0 move_to(target_zone=0) -> pending +27t [T 4.19 P 0.00 B 11.81]
t=760 A1 move_to(target_zone=0) -> pending +18t [T 3.74 P 0.00 B 11.60]
t=845 A0 process(input_slot=0,station=0) -> started +48t [T 1.70 P 0.00 B 10.66]
t=866 A1 process(input_slot=0,station=0) -> started +20t [T 1.19 P 0.00 B 10.43]
t=957 A0 deposit(slot=1,target=0) -> success +15t [T 0.00 P 2.96 B 9.42]
t=982 A1 deposit(slot=1,target=0) -> success +24t [T 1.98 P 1.98 B 9.15]
t=1038 A0 move_to(target_zone=3) -> pending +22t [T 0.63 P 0.00 B 8.53]
t=1075 A1 move_to(target_zone=2) -> pending +36t [T 0.00 P 0.00 B 8.12]

## C. CONTROLLER TURN USE
t=0-350 dispatch=6 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=350-700 dispatch=8 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=7 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=1050-1400 dispatch=1 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=28-76 longest consecutive observe run: 2 turns, 48 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=28 R.0 A0 observe (pinned, verbatim)
t=28 R.0 | I'll start by observing both agents to get their current state, then begin gathering resources to maintain the outpost subsystems.
t=76 R.1 A1 observe (pinned, verbatim)
t=76 R.1 | Now let me observe agent 1 to get the full team status:
t=124 R.2 A0 move_to (pinned, verbatim)
t=124 R.2 | Now I have the full picture. Both agents are at the outpost (Zone 0) with full energy and empty inventories. Looking at the base status:
t=124 R.2 | 
t=124 R.2 | - Thermal buffer: ~18.18/30 (draining at 0.024/tick) → runway: ~757 ticks
t=124 R.2 | - Power buffer: ~22.01/30 (draining at 0.03936/tick) → runway: ~559 ticks  
t=124 R.2 | - Biofilter buffer: ~19.16/30 (draining at 0.01104/tick) → runway: ~1735 ticks
t=124 R.2 | 
t=124 R.2 | Power has the shortest runway, so I should prioritize gathering CryoCrystal to make FuelRods for the power subsystem. Since all zones are currently frozen (thaw=0.0), I can access:
t=124 R.2 | - Zone 1: GeothermalOre and XenofloraSample
t=124 R.2 | - Zone 2: GeothermalOre  
t=124 R.2 | - Zone 3: CryoCrystal
t=124 R.2 | - Zone 4: CryoCrystal
t=124 R.2 | 
t=124 R.2 | I'll send agent 0 to Zone 3 to gather CryoCrystal for power, and agent 1 to Zone 2 to gather GeothermalOre for thermal (as secondary priority). Let me start by moving agent 0 to Zone 3:
t=165 R.3 A1 move_to (first) | Agent 0 is now en route to Zone 3 (on route R3).
t=185 R.4 A0 observe (first) | Good, both agents are now en route.
t=201 R.5 A0 gather (class, verbatim)
t=201 R.5 | Great! Agent 0 has reached Zone 3 and can gather CryoCrystal (node_id: 10) with good quality (0.9). Agent 1 is still en route to Zone 2. Let me have agent 0 start gathering CryoCrystal for the power subsystem:
t=214 R.6 A1 observe (first) | Agent 0 has started gathering CryoCrystal (will take 3 ticks).
t=263 R.7 A1 gather (class, verbatim)
t=263 R.7 | Excellent! Agent 1 has reached Zone 2 and can gather GeothermalOre (node_id: 9) with quality 0.5. Agent 0 is still gathering CryoCrystal in Zone 3. Let me have agent 1 start gathering GeothermalOre for the thermal subsystem:
t=286 R.8 A0 observe (first) | Both agents are now gathering resources.
t=303 R.9 A1 observe (first) | Great!
t=330 R.10 A0 move_to (class, verbatim)
t=330 R.10 | Perfect! Both agents have completed gathering:
t=330 R.10 | - Agent 0: 5 CryoCrystal (quality 0.9) in Zone 3 - for power subsystem (FuelRod)
t=330 R.10 | - Agent 1: 5 GeothermalOre (quality 0.5) in Zone 2 - for thermal subsystem (HeatCell)
t=330 R.10 | 
t=330 R.10 | Now I need to have both agents return to the outpost (Zone 0) to process and deposit their resources. Let me start by sending agent 0 back to the outpost:
t=344 R.11 A1 move_to (class, verbatim)
t=344 R.11 | Agent 0 is now on route back to the outpost. Let me send agent 1 back as well:
t=358 R.12 A0 observe (first) | Both agents are now en route back to the outpost.
t=379 R.13 A1 observe (first) | Excellent!
t=402 R.14 A0 process (class, verbatim)
t=402 R.14 | Perfect! Both agents have reached the outpost:
t=402 R.14 | - Agent 0: Has 5 CryoCrystal (quality 0.9) in slot 0 - ready to process into FuelRod for power
t=402 R.14 | - Agent 1: Has 5 GeothermalOre (quality 0.5) in slot 0 - ready to process into HeatCell for thermal
t=402 R.14 | 
t=402 R.14 | Both can process at station 0. Let me start processing for both agents. First, agent 0 processes CryoCrystal to FuelRod:
t=418 R.15 A1 process (class, verbatim)
t=418 R.15 | Agent 0 has started processing the CryoCrystal (will take 5 ticks). Now let me have agent 1 process the GeothermalOre:
t=437 R.16 A0 observe (first) | Both agents are now processing: - Agent 0: Processing 5 CryoCrystal (quality 0.9) → FuelRod for power subsystem (5 ti...
t=449 R.17 A1 observe (first) | Great!
t=471 R.18 A0 deposit (class, verbatim)
t=471 R.18 | Perfect! Both agents have completed processing:
t=471 R.18 | - Agent 0: 3 FuelRod (quality 0.9) in slot 1 - for power subsystem
t=471 R.18 | - Agent 1: 2 HeatCell (quality 0.5) in slot 1 - for thermal subsystem
t=471 R.18 | 
t=471 R.18 | Now I need to deposit these processed goods into their respective subsystems. Let me start by having agent 0 deposit the FuelRod for power:
t=504 R.19 A1 deposit (class, verbatim)
t=504 R.19 | Excellent! Agent 0 has deposited 3 FuelRod, increasing the power buffer from ~7.33 to ~9.42. Now let me have agent 1 deposit the HeatCell for thermal:
t=531 R.20 A0 observe (first) | Perfect!
t=549 R.21 A1 observe (first) | I can see that after our deposit actions: - Thermal buffer: ~9.26/30 (was ~8.67 before deposit, gained ~0.59 from 2 H...
t=573 R.22 A0 move_to (class, verbatim)
t=573 R.22 | Now I have a clear picture. The buffers are:
t=573 R.22 | - Thermal: ~8.82/30 (draining at 0.024/tick) → runway: ~367 ticks
t=573 R.22 | - Power: ~6.39/30 (draining at 0.03936/tick) → runway: ~162 ticks  
t=573 R.22 | - Biofilter: ~13.94/30 (draining at 0.01104/tick) → runway: ~1262 ticks
t=573 R.22 | 
t=573 R.22 | Power still has the shortest runway by far, so I should continue focusing on gathering CryoCrystal for FuelRod production. Thermal is also getting low and needs attention. Let me send both agents back out to gather more resources - agent 0 to Zone 3 for CryoCrystal (power) and agent 1 to Zone 2 for GeothermalOre (thermal).
t=573 R.22 | 
t=573 R.22 | First, let me send agent 0 to Zone 3:
t=597 R.23 A1 move_to (class, verbatim)
t=597 R.23 | Agent 0 is now en route to Zone 3. Let me send agent 1 to Zone 2:
t=616 R.24 A0 observe (first) | Both agents are now en route - agent 0 to Zone 3 (route 3) and agent 1 to Zone 2 (route 1).
t=647 R.25 A1 observe (first) | Agent 0 has reached Zone 3 and can gather CryoCrystal.
t=664 R.26 A0 gather (class, verbatim)
t=664 R.26 | Both agents have reached their destinations:
t=664 R.26 | - Agent 0: Zone 3, can gather CryoCrystal (node_id: 10) 
t=664 R.26 | - Agent 1: Zone 2, can gather GeothermalOre (node_id: 9)
t=664 R.26 | 
t=664 R.26 | Power is critically low (~2.53/30) and thermal is also getting low (~6.47/30). Let me start gathering - agent 0 will gather CryoCrystal for power and agent 1 will gather GeothermalOre for thermal:
t=679 R.27 A1 gather (class, verbatim)
t=679 R.27 | Agent 0 has started gathering CryoCrystal. Now let me have agent 1 gather GeothermalOre:
t=701 R.28 A0 observe (first) | Both agents are now gathering: - Agent 0: Gathering CryoCrystal in Zone 3 (for power subsystem) - Agent 1: Gathering...
t=714 R.29 A1 observe (pinned, verbatim)
t=714 R.29 | Agent 0 has completed gathering 5 CryoCrystal (quality 0.9). Let me check agent 1's progress:
t=741 R.30 A0 move_to (flag, verbatim)
t=741 R.30 | Great! Both agents have completed gathering:
t=741 R.30 | - Agent 0: 5 CryoCrystal (quality 0.9) in Zone 3 - for power subsystem
t=741 R.30 | - Agent 1: 5 GeothermalOre (quality 0.5) in Zone 2 - for thermal subsystem
t=741 R.30 | 
t=741 R.30 | I can see that the power buffer has reached 0.0 and the power subsystem is now OFFLINE (health: 99.85/100, status: critical). This means processing will now take 2x longer (10 ticks instead of 5). The thermal subsystem is also critical at ~4.86/30.
t=741 R.30 | 
t=741 R.30 | Now I need to have both agents return to the outpost to process and deposit their resources. Let me start by sending agent 0 back to the outpost:
t=760 R.31 A1 move_to (pinned, verbatim)
t=760 R.31 | Agent 0 is now en route back to the outpost. Let me send agent 1 back as well:
t=775 R.32 A0 observe (pinned, verbatim)
t=775 R.32 | Both agents are now en route back to the outpost. Agent 0 is on route 3 and agent 1 is on route 1. I need to wait for them to reach Zone 0 before processing. Let me check on agent 0's progress:
t=797 R.33 A1 observe (pinned, verbatim)
t=797 R.33 | Agent 0 has reached the outpost and can process the CryoCrystal. Let me check agent 1's progress:
t=845 R.34 A0 process (pinned, verbatim)
t=845 R.34 | Both agents have reached the outpost:
t=845 R.34 | - Agent 0: 5 CryoCrystal (quality 0.9) in slot 0 - for power subsystem (now offline, so processing will take 10 ticks)
t=845 R.34 | - Agent 1: 5 GeothermalOre (quality 0.5) in slot 0 - for thermal subsystem (also critical)
t=845 R.34 | 
t=845 R.34 | Since the power subsystem is offline, processing will take 2x longer (10 ticks instead of 5). Let me start processing for both agents. First, agent 0 processes CryoCrystal to FuelRod:
t=866 R.35 A1 process (pinned, verbatim)
t=866 R.35 | Agent 0 has started processing the CryoCrystal (will take 10 ticks due to power being offline). Now let me have agent 1 process the GeothermalOre (this should take normal 5 ticks since thermal is still online):
t=895 R.36 A0 observe (pinned, verbatim)
t=895 R.36 | Interesting - it looks like agent 1's processing also started with 10 ticks remaining, which suggests that the thermal subsystem might also be considered offline or there's some other factor affecting processing time. Let me check the current status to see what's happening with the subsystems. Both agents are now processing:
t=895 R.36 | - Agent 0: Processing 5 CryoCrystal (quality 0.9) → FuelRod for power subsystem (10 ticks due to power offline)
t=895 R.36 | - Agent 1: Processing 5 GeothermalOre (quality 0.5) → HeatCell for thermal subsystem (showing 10 ticks, possibly due to system stress)
t=895 R.36 | 
t=895 R.36 | Let me wait for processing to complete and then check the results. First, let me check agent 0's processing progress:
t=942 R.37 A1 observe (pinned, verbatim)
t=942 R.37 | Agent 0 has completed processing and now has 3 FuelRod (quality 0.9) in slot 1, ready to deposit for the power subsystem. Let me check agent 1's processing progress:
t=957 R.38 A0 deposit (pinned, verbatim)
t=957 R.38 | Perfect! Both agents have completed processing:
t=957 R.38 | - Agent 0: 3 FuelRod (quality 0.9) in slot 1 - for power subsystem
t=957 R.38 | - Agent 1: 2 HeatCell (quality 0.5) in slot 1 - for thermal subsystem
t=957 R.38 | 
t=957 R.38 | I can see that both power and thermal subsystems are now OFFLINE (buffers at 0.0), and integrity has dropped significantly to ~53.6 due to having 2 subsystems offline (0.60/tick drain). The biofilter is still online but low at ~9.60/30.
t=957 R.38 | 
t=957 R.38 | Now I need to deposit these processed goods. Let me start by having agent 0 deposit the FuelRod for power:
t=982 R.39 A1 deposit (pinned, verbatim)
t=982 R.39 | Great! Agent 0 has deposited 3 FuelRod, bringing the power buffer from 0.0 to ~2.96 and bringing the power subsystem back ONLINE (health: 87.70/100, status: critical but recovering). Now let me have agent 1 deposit the HeatCell for thermal:
t=1003 R.40 A0 observe (pinned, verbatim)
t=1003 R.40 | Excellent! Agent 1 has deposited 2 HeatCell, bringing the thermal buffer from 0.0 to ~1.98 and bringing the thermal subsystem back ONLINE (health: 96.70/100, status: critical but recovering).
t=1003 R.40 | 
t=1003 R.40 | Now both power and thermal subsystems are back online, which should reduce the integrity drain. Let me check the current status to see how we're doing:
t=1016 R.41 A1 observe (pinned, verbatim)
t=1016 R.41 | I can see that after our deposits:
t=1016 R.41 | - Thermal buffer: ~1.50/30 (still critical but recovering)
t=1016 R.41 | - Power buffer: ~1.19/30 (still critical but recovering)  
t=1016 R.41 | - Biofilter buffer: ~8.93/30 (low but still okay)
t=1016 R.41 | - Integrity: ~40.83 (still declining but slower now that both subsystems are online)
t=1016 R.41 | 
t=1016 R.41 | The situation is still precarious - all three subsystems are low, with thermal and power being critical. I need to continue gathering resources to keep them from dropping back to zero. Let me check agent 1's status as well:
t=1038 R.42 A0 move_to (pinned, verbatim)
t=1038 R.42 | The situation is still quite dire:
t=1038 R.42 | - Thermal: ~1.18/30 (critical)
t=1038 R.42 | - Power: ~0.68/30 (critical) 
t=1038 R.42 | - Biofilter: ~8.78/30 (low but stable)
t=1038 R.42 | - Integrity: ~40.83
t=1038 R.42 | 
t=1038 R.42 | Both thermal and power are still in critical condition and need immediate attention. Power has the shortest runway, so I should continue focusing on CryoCrystal for power, but I also need to keep thermal from dropping back to zero.
t=1038 R.42 | 
t=1038 R.42 | Let me send both agents out again to gather more resources - agent 0 to Zone 3 for CryoCrystal (power) and agent 1 to Zone 2 for GeothermalOre (thermal).
t=1038 R.42 | 
t=1038 R.42 | First, agent 0 to Zone 3:
t=1075 R.43 A1 move_to (pinned, verbatim)
t=1075 R.43 | Agent 0 is now en route to Zone 3. Let me send agent 1 to Zone 2:
t=1101 R.44 A0 observe (pinned, verbatim)
t=1101 R.44 | Both agents are now en route - agent 0 to Zone 3 (route 3) and agent 1 to Zone 2 (route 1). I can see that during transit, both thermal and power buffers have dropped to 0.0 again, making both subsystems offline, which has increased the integrity drain to 0.60/tick (from 2 offline subsystems).
t=1101 R.44 | 
t=1101 R.44 | I need to wait for them to reach their destinations before gathering. Let me check on agent 0's progress:
t=1124 R.45 A1 observe (pinned, verbatim)
t=1124 R.45 | Agent 0 has reached Zone 3 and can gather CryoCrystal. Let me check agent 1's progress:

## X. STEP LIST
t=28 A0 observe() -> ok +27t [T 19.33 P 23.90 B 19.69]
t=76 A1 observe() -> ok +48t [T 18.18 P 22.01 B 19.16]
t=124 A0 move_to(target_zone=3) -> pending +48t [T 17.00 P 20.08 B 18.62]
t=165 A1 move_to(target_zone=2) -> pending +40t [T 16.02 P 18.47 B 18.17]
t=185 A0 observe() -> ok +19t [T 15.56 P 17.72 B 17.96]
t=201 A0 gather(resource_node=10) -> started +16t [T 15.15 P 17.05 B 17.77]
t=214 A1 observe() -> ok +12t [T 14.86 P 16.58 B 17.64]
t=263 A1 gather(resource_node=9) -> started +49t [T 13.66 P 14.61 B 17.09]
t=286 A0 observe() -> ok +22t [T 13.14 P 13.74 B 16.84]
t=303 A1 observe() -> ok +17t [T 12.73 P 13.07 B 16.65]
t=330 A0 move_to(target_zone=0) -> pending +27t [T 12.06 P 11.97 B 16.35]
t=344 A1 move_to(target_zone=0) -> pending +13t [T 11.72 P 11.42 B 16.19]
t=358 A0 observe() -> ok +13t [T 11.41 P 10.91 B 16.05]
t=379 A1 observe() -> ok +21t [T 10.90 P 10.08 B 15.82]
t=402 A0 process(input_slot=0,station=0) -> started +23t [T 10.33 P 9.14 B 15.55]
t=418 A1 process(input_slot=0,station=0) -> started +15t [T 9.94 P 8.51 B 15.37]
t=437 A0 observe() -> ok +18t [T 9.51 P 7.80 B 15.18]
t=449 A1 observe() -> ok +12t [T 9.22 P 7.33 B 15.04]
t=471 A0 deposit(slot=1,target=0) -> success +22t [T 8.67 P 9.42 B 14.79]
t=504 A1 deposit(slot=1,target=0) -> success +32t [T 9.88 P 8.12 B 14.42]
t=531 A0 observe() -> ok +26t [T 9.26 P 7.10 B 14.14]
t=549 A1 observe() -> ok +18t [T 8.82 P 6.39 B 13.94]
t=573 A0 move_to(target_zone=3) -> pending +24t [T 8.22 P 5.41 B 13.66]
t=597 A1 move_to(target_zone=2) -> pending +23t [T 7.65 P 4.46 B 13.40]
t=616 A0 observe() -> ok +18t [T 7.22 P 3.75 B 13.20]
t=647 A1 observe() -> ok +31t [T 6.47 P 2.53 B 12.86]
t=664 A0 gather(resource_node=10) -> started +17t [T 6.04 P 1.83 B 12.66]
t=679 A1 gather(resource_node=9) -> started +14t [T 5.68 P 1.24 B 12.49]
t=701 A0 observe() -> ok +21t [T 5.18 P 0.41 B 12.26]
t=714 A1 observe() -> ok +13t [T 4.86 P 0.00 B 12.12]
t=741 A0 move_to(target_zone=0) -> pending +27t [T 4.19 P 0.00 B 11.81]
t=760 A1 move_to(target_zone=0) -> pending +18t [T 3.74 P 0.00 B 11.60]
t=775 A0 observe() -> ok +14t [T 3.40 P 0.00 B 11.44]
t=797 A1 observe() -> ok +22t [T 2.87 P 0.00 B 11.20]
t=845 A0 process(input_slot=0,station=0) -> started +48t [T 1.70 P 0.00 B 10.66]
t=866 A1 process(input_slot=0,station=0) -> started +20t [T 1.19 P 0.00 B 10.43]
t=895 A0 observe() -> ok +28t [T 0.52 P 0.00 B 10.12]
t=942 A1 observe() -> ok +47t [T 0.00 P 0.00 B 9.60]
t=957 A0 deposit(slot=1,target=0) -> success +15t [T 0.00 P 2.96 B 9.42]
t=982 A1 deposit(slot=1,target=0) -> success +24t [T 1.98 P 1.98 B 9.15]
t=1003 A0 observe() -> ok +20t [T 1.50 P 1.19 B 8.93]
t=1016 A1 observe() -> ok +13t [T 1.18 P 0.68 B 8.78]
t=1038 A0 move_to(target_zone=3) -> pending +22t [T 0.63 P 0.00 B 8.53]
t=1075 A1 move_to(target_zone=2) -> pending +36t [T 0.00 P 0.00 B 8.12]
t=1101 A0 observe() -> ok +25t [T 0.00 P 0.00 B 7.85]
t=1124 A1 observe() -> ok +23t [T 0.00 P 0.00 B 7.59]
