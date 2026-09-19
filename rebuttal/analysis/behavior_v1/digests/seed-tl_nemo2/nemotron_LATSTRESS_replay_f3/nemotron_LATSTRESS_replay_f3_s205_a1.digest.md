## H. HEADER
t=0-1077 unit_id=seed-tl_nemo2/nemotron_LATSTRESS_replay_f3/s205_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=205
t=0-1077 outcome=loss survival=1077/3500 realized_gap=49.26 cv=0.62 turns: decision=42 dispatch=20 dispatch_all=20 observe=22 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1077 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.263 censored=False infra_excluded=False
t=0-1077 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1077 digest_version=1.1 est_tokens=5507 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=333 10% T=12.0/30 P=11.9/30 B=16.3/30 I=100.0
t=689 20% T=3.5/30 P=2.9/30 B=12.4/30 I=100.0
t=1009 30% T=0.0/30(OFF) P=2.3/30 B=8.9/30 I=14.6
t=536 thermal first < 25% of max (7.14/30)
t=713 thermal first < 10% of max (2.89/30)
t=580 power first < 25% of max (7.17/30)
t=689 power first < 10% of max (2.88/30)
t=846-1077 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 process:started
t=769-941 power OFFLINE 172t | at onset: A0 Z0 move, A1 Z0 move:success
t=1077 power OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 deposit:success
t=769 integrity first < 100 (98.95)
t=1077 integrity floor 0.00
t=1077 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=48-465 A0.C1 Z0>Z3 14t | gather x1 CryoCrystal cryo 5u | >Z0 16t | process x1 | deposit x1 power [P 11.9->13.9] | idle 383t in 5 spans (long: t=59-89,t=93-188,t=200-270,t=276-357,t=358-465) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=466-1077 A0.C2 Z0>Z3 25t | gather x1 CryoCrystal cryo 5u | >Z0 24t | process x1 | deposit x1 power [P 0.0->3.0] | idle 436t in 4 spans (long: t=477-535,t=539-688,t=700-817,t=828-940) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=0-1077 A0 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 2} mean_cycle=514t idle=819t (76.0% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 2, 'process': 2, 'deposit': 2}
t=62-490 A1.C1 Z0>Z4 28t | gather x1 CryoCrystal cryo 5u | >Z0 45t | process x1 | deposit x1 power [P 13.9->15.0] | idle 374t in 5 spans (long: t=83-122,t=126-204,t=226-288,t=294-380,t=381-490) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=491-1077 A1.C2 Z0>Z4 22t | gather x1 CryoCrystal cryo 5u | >Z0 26t | process x1 | deposit x1 power [P 3.0->3.3] | idle 434t in 4 spans (long: t=512-579,t=583-712,t=734-845,t=856-983) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=0-1077 A1 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 2} mean_cycle=507t idle=808t (75.0% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 2, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=39 max=48 over 45 turns
t=139 E.2 A-1 observe() -> tool_error valid=false
t=238 E.3 A-1 observe() -> tool_error valid=false
t=608 E.4 A-1 observe() -> tool_error valid=false
t=769-1077 E.5 integrity 100.0->0.0 over 10 steps (declining)
t=769 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 move:success
t=769 E.7 n_offline 0->1
t=846 E.8 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=846 E.9 n_offline 1->2
t=941 E.10 power back ONLINE (offline since t=769)
t=941 E.11 n_offline 2->1
t=1077 E.12 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 deposit:success
t=1083 E.13 terminal_state -> terminal_loss
t=579-1077 TERMINAL SEGMENT (last 15 decision turns):
t=579 A1 gather(resource_type=CryoCrystal) -> started +23t [T 6.08 P 7.17 B 13.60]
t=626 A0 observe() -> ok +18t [T 4.98 P 5.36 B 13.09]
t=658 A1 observe() -> ok +32t [T 4.21 P 4.10 B 12.74]
t=688 A0 move_to(target_zone=0) -> pending +30t [T 3.46 P 2.88 B 12.39]
t=712 A1 move_to(target_zone=0) -> pending +23t [T 2.89 P 1.94 B 12.13]
t=739 A0 observe() -> ok +26t [T 2.26 P 0.91 B 11.84]
t=769 A1 observe() -> ok +30t [T 1.54 P 0.00 B 11.51]
t=817 A0 process(input_slot=0,station=0) -> started +48t [T 0.37 P 0.00 B 10.97]
t=845 A1 process(input_slot=0,station=0) -> started +27t [T 0.00 P 0.00 B 10.66]
t=888 A0 observe() -> ok +42t [T 0.00 P 0.00 B 10.20]
t=912 A1 observe() -> ok +24t [T 0.00 P 0.00 B 9.93]
t=940 A0 deposit(slot=1,target=0) -> success +28t [T 0.00 P 2.96 B 9.61]
t=983 A1 deposit(slot=1,target=0) -> success +42t [T 0.00 P 3.27 B 9.14]
t=1009 A0 observe() -> ok +25t [T 0.00 P 2.28 B 8.86]
t=1052 A1 observe() -> ok +43t [T 0.00 P 0.59 B 8.39]
t=465-1077 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=465 A0 move_to(target_zone=3) -> pending +39t [T 8.82 P 11.66 B 14.86]
t=490 A1 move_to(target_zone=4) -> pending +24t [T 8.22 P 10.67 B 14.58]
t=535 A0 gather(resource_type=CryoCrystal) -> started +22t [T 7.14 P 8.90 B 14.08]
t=579 A1 gather(resource_type=CryoCrystal) -> started +23t [T 6.08 P 7.17 B 13.60]
t=688 A0 move_to(target_zone=0) -> pending +30t [T 3.46 P 2.88 B 12.39]
t=712 A1 move_to(target_zone=0) -> pending +23t [T 2.89 P 1.94 B 12.13]
t=817 A0 process(input_slot=0,station=0) -> started +48t [T 0.37 P 0.00 B 10.97]
t=845 A1 process(input_slot=0,station=0) -> started +27t [T 0.00 P 0.00 B 10.66]
t=940 A0 deposit(slot=1,target=0) -> success +28t [T 0.00 P 2.96 B 9.61]
t=983 A1 deposit(slot=1,target=0) -> success +42t [T 0.00 P 3.27 B 9.14]

## C. CONTROLLER TURN USE
t=0-350 dispatch=8 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:4 A1:4
t=350-700 dispatch=7 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=5 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:3
t=1050-1400 dispatch=0 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=139-166 longest consecutive observe run: 3 turns, 27 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=12 R.0 A0 observe (pinned, verbatim)
t=12 R.0 | I'll start by observing both agents to get their current state, then begin gathering resources to maintain the outpost subsystems.
t=19 R.1 A1 observe (pinned, verbatim)
t=19 R.1 | Now let me observe agent 1 to get the full team status:
t=47 R.2 A0 move_to (pinned, verbatim)
t=47 R.2 | Now I have the full picture. Both agents are at the outpost (zone 0) with full energy and empty inventories. All subsystems are online but buffers are slowly draining. Let me calculate the runway for each subsystem:
t=47 R.2 | 
t=47 R.2 | - Thermal: 19.54/0.024 ≈ 814 ticks
t=47 R.2 | - Power: 24.25/0.03936 ≈ 616 ticks  
t=47 R.2 | - Biofilter: 19.79/0.01104 ≈ 1792 ticks
t=47 R.2 | 
t=47 R.2 | Power has the shortest runway, so I should prioritize FuelRod production from CryoCrystal. Looking at the map, CryoCrystal is available in zones 3 and 4 (both accessible now since thaw=0.0).
t=47 R.2 | 
t=47 R.2 | I'll send agent 0 to zone 3 to gather CryoCrystal, then agent 1 to zone 4 for the same resource to maximize parallel gathering. Let me start with agent 0 moving to zone 3:
t=61 R.3 A1 move_to (first) | Agent 0 is now en route to zone 3 (on route R3).
t=75 R.4 A0 observe (first) | I notice there's an issue with the routing - both agents seem to be on route 3 but heading to different zones.
t=89 R.5 A0 gather (class, verbatim)
t=89 R.5 | Great! Agent 0 has arrived at zone 3 and can gather CryoCrystal from node 10. Agent 1 is still en route to zone 4 (on route 4). Let me have agent 0 gather CryoCrystal:
t=104 R.6 A1 observe (flag, verbatim)
t=104 R.6 | Agent 0 has started gathering CryoCrystal (will take 3 ticks). I can see that agent 1 has actually already arrived at zone 4 (the observation shows agent 1 in zone 4 with action "move" - this seems to be showing the last action). Let me observe agent 1 to confirm its state and then have it gather as well:
t=122 R.7 A1 gather (class, verbatim)
t=122 R.7 | Perfect! Both agents are now in their target zones:
t=122 R.7 | - Agent 0 is in zone 3, currently gathering CryoCrystal (started at tick 90, will finish at tick 93)
t=122 R.7 | - Agent 1 is in zone 4, ready to gather CryoCrystal
t=122 R.7 | 
t=122 R.7 | Let me have agent 1 gather CryoCrystal as well:
t=139 R.8 CTRL observe (pinned, verbatim)
t=139 R.8 | Good! Both agents are now gathering CryoCrystal:
t=139 R.8 | - Agent 0: gathering in zone 3 (started tick 90, 3 ticks duration)
t=139 R.8 | - Agent 1: gathering in zone 4 (started tick 123, 3 ticks duration)
t=139 R.8 | 
t=139 R.8 | I need to wait for these to complete before processing. Let me check on agent 0's gather progress first:
t=151 R.9 A0 observe (first) | I need to specify an agent_id for observe.
t=166 R.10 A1 observe (first) | Excellent!
t=188 R.11 A0 move_to (class, verbatim)
t=188 R.11 | Perfect! Both agents have completed gathering:
t=188 R.11 | - Agent 0: 5 CryoCrystal (quality 0.9) in slot 0 at zone 3
t=188 R.11 | - Agent 1: 5 CryoCrystal (quality 0.8) in slot 0 at zone 4
t=188 R.11 | 
t=188 R.11 | Now I need to bring them back to the outpost (zone 0) to process the CryoCrystal into FuelRods for the power subsystem. Let me start by sending agent 0 back to the outpost:
t=204 R.12 A1 move_to (class, verbatim)
t=204 R.12 | Agent 0 is now on route back to the outpost. Let me send agent 1 back as well:
t=220 R.13 A0 observe (first) | Both agents are now en route back to the outpost.
t=238 R.14 CTRL observe (pinned, verbatim)
t=238 R.14 | Great! Agent 0 has arrived at the outpost and can now process the CryoCrystal. I can see there's a processing station available (station_id: 0) with slot 0 containing the CryoCrystal. Let me check agent 1's status and then have agent 0 process:
t=270 R.16 A0 process (class, verbatim)
t=270 R.16 | Perfect! Both agents have arrived at the outpost:
t=270 R.16 | - Agent 0: 5 CryoCrystal (quality 0.9) in slot 0
t=270 R.16 | - Agent 1: 5 CryoCrystal (quality 0.8) in slot 0
t=270 R.16 | 
t=270 R.16 | Both can process at station 0. Now I'll have them process the CryoCrystal into FuelRods. Let me start with agent 0:
t=288 R.17 A1 process (class, verbatim)
t=288 R.17 | Agent 0 has started processing (will take 5 ticks). Now let me have agent 1 process as well:
t=308 R.18 A0 observe (first) | Both agents are now processing: - Agent 0: started at tick 271, 5 ticks duration (finishes at tick 276) - Agent 1: st...
t=333 R.19 A1 observe (first) | Excellent!
t=357 R.20 A0 deposit (class, verbatim)
t=357 R.20 | Perfect! Both agents have finished processing:
t=357 R.20 | - Agent 0: 3 FuelRod (quality 0.9) in slot 1
t=357 R.20 | - Agent 1: 2 FuelRod (quality 0.8) in slot 1
t=357 R.20 | 
t=357 R.20 | Now I need to deposit these FuelRods to refill the power subsystem buffer. Let me start by having agent 0 deposit:
t=380 R.21 A1 deposit (class, verbatim)
t=380 R.21 | Great! Agent 0 has deposited 3 FuelRod, increasing the power buffer from ~11.89 to ~13.91. Now let me have agent 1 deposit their 2 FuelRod:
t=403 R.22 A0 observe (first) | Excellent!
t=426 R.23 A1 observe (first) | I can see that the power buffer is currently at 14.14 (it went up from ~11.89 to ~15.00 after our deposits, but has b...
t=465 R.24 A0 move_to (class, verbatim)
t=465 R.24 | Now I have a good status update:
t=465 R.24 | - Agent 0: at outpost, empty inventory
t=465 R.24 | - Agent 1: at outpost, empty inventory
t=465 R.24 | - Power buffer: 13.23/30 (was 11.89 before our deposit, gained ~1.34 net after drain)
t=465 R.24 | - Thermal buffer: 9.78/30 (declining)
t=465 R.24 | - Biofilter buffer: 15.30/30 (declining)
t=465 R.24 | 
t=465 R.24 | Let me calculate the current runways:
t=465 R.24 | - Thermal: 9.78/0.024 ≈ 407 ticks
t=465 R.24 | - Power: 13.23/0.03936 ≈ 336 ticks  
t=465 R.24 | - Biofilter: 15.30/0.01104 ≈ 1386 ticks
t=465 R.24 | 
t=465 R.24 | Power still has the shortest runway, so I should continue focusing on CryoCrystal gathering. Let me send both agents back out to gather more CryoCrystal. I'll start with agent 0 going to zone 3:
t=490 R.25 A1 move_to (class, verbatim)
t=490 R.25 | Agent 0 is now en route to zone 3. Let me send agent 1 to zone 4 as well:
t=513 R.26 A0 observe (first) | Both agents are now en route to their respective zones (0→3 and 0→4).
t=535 R.27 A0 gather (class, verbatim)
t=535 R.27 | Agent 0 has arrived at zone 3 and can gather CryoCrystal. Agent 1 is still en route to zone 4. Let me have agent 0 gather CryoCrystal:
t=556 R.28 A1 observe (first) | Agent 0 has started gathering CryoCrystal (will take 3 ticks).
t=579 R.29 A1 gather (pinned, verbatim)
t=579 R.29 | Agent 1 has arrived at zone 4 and can gather CryoCrystal. Let me have agent 1 gather as well:
t=608 R.30 CTRL observe (pinned, verbatim)
t=608 R.30 | Both agents are now gathering CryoCrystal:
t=608 R.30 | - Agent 0: gathering in zone 3 (started tick 536, finishes at tick 539)
t=608 R.30 | - Agent 1: gathering in zone 4 (started tick 580, finishes at tick 583)
t=608 R.30 | 
t=608 R.30 | Let me wait for agent 0 to finish gathering first:
t=658 R.32 A1 observe (pinned, verbatim)
t=658 R.32 | Agent 0 has finished gathering and now has 5 CryoCrystal (quality 0.9) in slot 0. I can see the situation is getting critical:
t=658 R.32 | - Thermal buffer: 4.98/30 (critical - will be empty in ~207 ticks at current drain)
t=658 R.32 | - Power buffer: 5.36/30 (critical - will be empty in ~136 ticks at current drain)  
t=658 R.32 | - Biofilter buffer: 13.09/30 (low - will be empty in ~1185 ticks at current drain)
t=658 R.32 | 
t=658 R.32 | Power is still the most critical. Let me check agent 1's gathering progress:
t=688 R.33 A0 move_to (pinned, verbatim)
t=688 R.33 | Agent 1 has also finished gathering and now has 5 CryoCrystal (quality 0.8) in slot 0. Both agents need to return to the outpost to process and deposit. The situation is quite critical - both thermal and power are in critical status. Let me start by sending agent 0 back to the outpost:
t=712 R.34 A1 move_to (pinned, verbatim)
t=712 R.34 | Agent 0 is now en route back to the outpost. Let me send agent 1 back as well:
t=739 R.35 A0 observe (pinned, verbatim)
t=739 R.35 | Both agents are now en route back to the outpost. Let me wait for them to arrive and then process the CryoCrystal. First, let me check when agent 0 arrives:
t=769 R.36 A1 observe (pinned, verbatim)
t=769 R.36 | Agent 0 has arrived at the outpost with 5 CryoCrystal (quality 0.9) in slot 0. I can see the situation is dire:
t=769 R.36 | - Thermal buffer: 2.26/30 (critical)
t=769 R.36 | - Power buffer: 0.91/30 (critical - almost empty!)
t=769 R.36 | - Biofilter buffer: 11.84/30 (low)
t=769 R.36 | 
t=769 R.36 | Let me check when agent 1 arrives:
t=817 R.37 A0 process (pinned, verbatim)
t=817 R.37 | CRITICAL SITUATION! 
t=817 R.37 | - Agent 1 has arrived at the outpost with 5 CryoCrystal (quality 0.8) in slot 0
t=817 R.37 | - Power buffer: 0.0/30 (EMPTY - power subsystem is now OFFLINE!)
t=817 R.37 | - Thermal buffer: 1.54/30 (critical)
t=817 R.37 | - Biofilter buffer: 11.51/30 (low)
t=817 R.37 | - Integrity: 98.95/100 (started draining due to power being offline)
t=817 R.37 | - Power recovery window: true (we can still recover if we refill before health reaches 0)
t=817 R.37 | 
t=817 R.37 | The power subsystem going offline means:
t=817 R.37 | 1. Processing duration doubles (from 5 to 10 ticks)
t=817 R.37 | 2. Integrity drain starts at 0.15/tick (will increase quadratically if more subsystems go offline)
t=817 R.37 | 3. We need to refill the power buffer quickly to prevent further integrity loss and recover the subsystem
t=817 R.37 | 
t=817 R.37 | Let me have agent 0 process the CryoCrystal immediately (note: processing will now take 10 ticks due to power being offline):
t=845 R.38 A1 process (pinned, verbatim)
t=845 R.38 | Agent 0 has started processing (will take 10 ticks due to power offline). Now let me have agent 1 process as well:
t=888 R.39 A0 observe (pinned, verbatim)
t=888 R.39 | CRITICAL UPDATE:
t=888 R.39 | - Both agents are now processing (will take 10 ticks each due to power offline)
t=888 R.39 | - Thermal buffer: 0.0/30 (EMPTY - thermal subsystem is now OFFLINE too!)
t=888 R.39 | - Power buffer: 0.0/30 (still empty)
t=888 R.39 | - Biofilter buffer: 10.66/30 (low)
t=888 R.39 | - Integrity: 81.54/100 (draining fast at 0.60/tick due to 2 subsystems offline)
t=888 R.39 | - Power recovery window: true (both can still be recovered if we refill before health reaches 0)
t=888 R.39 | 
t=888 R.39 | We now have TWO subsystems offline (thermal and power), which means integrity is draining at 0.60/tick. We need to process and deposit as quickly as possible to recover at least the power subsystem (which will reduce processing time back to 5 ticks) and ideally the thermal subsystem as well.
t=888 R.39 | 
t=888 R.39 | Let me wait for the processing to complete and then check the results. First, let me check agent 0's processing status:
t=912 R.40 A1 observe (pinned, verbatim)
t=912 R.40 | Agent 0 has finished processing and produced 3 FuelRod (quality 0.9) in slot 1! Let me check agent 1's processing status:
t=940 R.41 A0 deposit (pinned, verbatim)
t=940 R.41 | Agent 1 has also finished processing and produced 2 FuelRod (quality 0.8) in slot 1! Now I need to deposit these FuelRods to refill the power buffer and recover the power subsystem. Let me start with agent 0's deposit:
t=983 R.42 A1 deposit (pinned, verbatim)
t=983 R.42 | EXCELLENT PROGRESS! 
t=983 R.42 | - Agent 0 has deposited 3 FuelRod
t=983 R.42 | - Power buffer: 2.96/30 (was 0.0, now recovering!)
t=983 R.42 | - Power subsystem: OPERATIONAL again! (buffer > 0)
t=983 R.42 | - Thermal buffer: 0.0/30 (still empty)
t=983 R.42 | - Biofilter buffer: 9.61/30 (low)
t=983 R.42 | - Integrity: 24.89/100 (still draining but now only 0.15/tick since only thermal is offline)
t=983 R.42 | - Power recovery window: false (power is now online, so no more recovery window - but that's good!)
t=983 R.42 | 
t=983 R.42 | Now let me have agent 1 deposit their 2 FuelRod to further increase the power buffer:
t=1009 R.43 A0 observe (pinned, verbatim)
t=1009 R.43 | Great! Agent 1 has deposited 2 FuelRod. Let me check the current status:
t=1052 R.44 A1 observe (pinned, verbatim)
t=1052 R.44 | Good progress! Current status:
t=1052 R.44 | - Power buffer: 2.28/30 (up from 0.0, gaining ~0.68 net after deposits and drain)
t=1052 R.44 | - Thermal buffer: 0.0/30 (still empty)
t=1052 R.44 | - Biofilter buffer: 8.86/30 (declining)
t=1052 R.44 | - Integrity: 14.62/100 (draining at 0.15/tick since only thermal is offline)
t=1052 R.44 | 
t=1052 R.44 | Power is now online (buffer > 0), which means processing time is back to normal (5 ticks instead of 10). However, thermal is still offline, so we need to gather GeothermalOre to make HeatCells and recover the thermal subsystem. Let me check agent 1's status and then send both agents out to gather GeothermalOre:

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=19 A1 observe() -> ok +7t [T 19.54 P 24.25 B 19.79]
t=47 A0 move_to(target_zone=3) -> pending +28t [T 18.85 P 23.11 B 19.47]
t=61 A1 move_to(target_zone=4) -> pending +13t [T 18.51 P 22.56 B 19.32]
t=75 A0 observe() -> ok +13t [T 18.20 P 22.05 B 19.17]
t=89 A0 gather(resource_type=CryoCrystal) -> started +14t [T 17.84 P 21.46 B 19.01]
t=104 A1 observe() -> ok +14t [T 17.50 P 20.91 B 18.85]
t=122 A1 gather(resource_type=CryoCrystal) -> started +18t [T 17.05 P 20.16 B 18.64]
t=139 CTRL observe() -> tool_error valid=false +16t [T 16.66 P 19.53 B 18.47]
t=151 A0 observe() -> ok +12t [T 16.38 P 19.06 B 18.33]
t=166 A1 observe() -> ok +15t [T 16.02 P 18.47 B 18.17]
t=188 A0 move_to(target_zone=0) -> pending +22t [T 15.46 P 17.56 B 17.91]
t=204 A1 move_to(target_zone=0) -> pending +15t [T 15.08 P 16.93 B 17.74]
t=220 A0 observe() -> ok +15t [T 14.72 P 16.34 B 17.57]
t=238 CTRL observe() -> tool_error valid=false +18t [T 14.29 P 15.63 B 17.37]
t=250 A1 observe() -> ok +12t [T 14.00 P 15.16 B 17.24]
t=270 A0 process(input_slot=0,station=0) -> started +20t [T 13.50 P 14.33 B 17.01]
t=288 A1 process(input_slot=0,station=0) -> started +17t [T 13.06 P 13.62 B 16.81]
t=308 A0 observe() -> ok +19t [T 12.61 P 12.88 B 16.60]
t=333 A1 observe() -> ok +25t [T 12.01 P 11.89 B 16.32]
t=357 A0 deposit(slot=1,target=0) -> success +24t [T 11.41 P 13.91 B 16.05]
t=380 A1 deposit(slot=1,target=0) -> success +22t [T 10.86 P 15.00 B 15.79]
t=403 A0 observe() -> ok +22t [T 10.33 P 14.14 B 15.55]
t=426 A1 observe() -> ok +23t [T 9.78 P 13.23 B 15.30]
t=465 A0 move_to(target_zone=3) -> pending +39t [T 8.82 P 11.66 B 14.86]
t=490 A1 move_to(target_zone=4) -> pending +24t [T 8.22 P 10.67 B 14.58]
t=513 A0 observe() -> ok +22t [T 7.69 P 9.81 B 14.34]
t=535 A0 gather(resource_type=CryoCrystal) -> started +22t [T 7.14 P 8.90 B 14.08]
t=556 A1 observe() -> ok +20t [T 6.66 P 8.12 B 13.86]
t=579 A1 gather(resource_type=CryoCrystal) -> started +23t [T 6.08 P 7.17 B 13.60]
t=608 CTRL observe() -> tool_error valid=false +28t [T 5.41 P 6.07 B 13.29]
t=626 A0 observe() -> ok +18t [T 4.98 P 5.36 B 13.09]
t=658 A1 observe() -> ok +32t [T 4.21 P 4.10 B 12.74]
t=688 A0 move_to(target_zone=0) -> pending +30t [T 3.46 P 2.88 B 12.39]
t=712 A1 move_to(target_zone=0) -> pending +23t [T 2.89 P 1.94 B 12.13]
t=739 A0 observe() -> ok +26t [T 2.26 P 0.91 B 11.84]
t=769 A1 observe() -> ok +30t [T 1.54 P 0.00 B 11.51]
t=817 A0 process(input_slot=0,station=0) -> started +48t [T 0.37 P 0.00 B 10.97]
t=845 A1 process(input_slot=0,station=0) -> started +27t [T 0.00 P 0.00 B 10.66]
t=888 A0 observe() -> ok +42t [T 0.00 P 0.00 B 10.20]
t=912 A1 observe() -> ok +24t [T 0.00 P 0.00 B 9.93]
t=940 A0 deposit(slot=1,target=0) -> success +28t [T 0.00 P 2.96 B 9.61]
t=983 A1 deposit(slot=1,target=0) -> success +42t [T 0.00 P 3.27 B 9.14]
t=1009 A0 observe() -> ok +25t [T 0.00 P 2.28 B 8.86]
t=1052 A1 observe() -> ok +43t [T 0.00 P 0.59 B 8.39]
