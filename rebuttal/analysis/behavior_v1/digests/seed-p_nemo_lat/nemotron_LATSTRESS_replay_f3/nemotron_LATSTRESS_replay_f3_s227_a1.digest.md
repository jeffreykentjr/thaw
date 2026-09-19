## H. HEADER
t=0-1042 unit_id=seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/s227_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=227
t=0-1042 outcome=loss survival=1042/3500 realized_gap=38.46 cv=0.62 turns: decision=54 dispatch=27 dispatch_all=27 observe=27 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1042 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.397 censored=False infra_excluded=False
t=0-1042 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1042 digest_version=1.1 est_tokens=5756 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=343 10% T=11.8/30 P=16.5/30 B=16.2/30 I=100.0
t=700 20% T=3.2/30 P=7.4/30 B=12.3/30 I=100.0
t=533 thermal first < 25% of max (7.21/30)
t=723 thermal first < 10% of max (2.65/30)
t=574 power first < 25% of max (7.41/30)
t=826 power first < 10% of max (2.49/30)
t=851-1042 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z2 gather
t=912-1042 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z2 gather
t=851 integrity first < 100 (97.28)
t=1042 integrity floor 0.00
t=1042 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=31-308 A0.C1 Z0>Z3 18t | gather x1 CryoCrystal cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 15.8->18.0] | idle 243t in 5 spans (long: t=42-70,t=74-134,t=146-190,t=196-253,t=254-308) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=309-699 A0.C2 Z0>Z3 18t | gather x1 CryoCrystal cryo 5u | >Z0 18t | process x1 | deposit x1 power [P 6.6->8.4] | idle 356t in 5 spans (long: t=320-377,t=381-454,t=466-532,t=538-623,t=624-699) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=700-1042 A0.C3 Z0>Z1 23t | gather x1 GeothermalOre ore 5u | >Z0 25t | process x1 | idle 295t in 3 spans (long: t=715-800,t=804-911,t=927-1030) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1042 A0 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 2, 'thermal': 1} mean_cycle=336t idle=894t (85.8% of survival; threshold 3t of loop 50t) turns={'observe': 14, 'move_to': 6, 'gather': 3, 'process': 3, 'deposit': 2}
t=40-326 A1.C1 Z0>Z4 31t | gather x1 CryoCrystal cryo 5u | >Z0 25t | process x1 | deposit x1 power [P 18.0->19.4] | idle 232t in 5 spans (long: t=61-96,t=100-147,t=169-204,t=210-269,t=270-326) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=327-722 A1.C2 Z0>Z4 31t | gather x1 CryoCrystal cryo 5u | >Z0 38t | process x1 | deposit x1 power [P 8.4->9.5] | idle 341t in 5 spans (long: t=348-395,t=399-472,t=494-552,t=558-647,t=648-722) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=723-1042 A1.C3 Z0>Z2 23t | gather x1 GeothermalOre ore 5u | >Z0 32t | idle 200t in 2 spans (long: t=732-825,t=829-936) | turns: 3 dispatch, 3 observe, 0 clock, 0 fail
t=0-1042 A1 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 2, 'thermal': 1} mean_cycle=333t idle=773t (74.2% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 6, 'gather': 3, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=17 p90=28 max=35 over 54 turns
t=851-1042 E.2 integrity 100.0->0.0 over 8 steps (declining)
t=851 E.3 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z2 gather
t=851 E.4 n_offline 0->1
t=912 E.5 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z2 gather
t=912 E.6 n_offline 1->2
t=1051 E.7 terminal_state -> terminal_loss
t=647-1042 TERMINAL SEGMENT (last 15 decision turns):
t=647 A1 deposit(slot=1,target=0) -> success +23t [T 4.45 P 9.49 B 12.85]
t=670 A0 observe() -> ok +22t [T 3.92 P 8.63 B 12.60]
t=699 A0 move_to(target_zone=1) -> pending +29t [T 3.20 P 7.45 B 12.27]
t=722 A1 move_to(target_zone=2) -> pending +22t [T 2.65 P 6.54 B 12.02]
t=746 A0 observe() -> ok +23t [T 2.10 P 5.64 B 11.76]
t=772 A1 observe() -> ok +26t [T 1.47 P 4.61 B 11.48]
t=800 A0 gather(resource_type=GeothermalOre) -> started +28t [T 0.78 P 3.47 B 11.16]
t=825 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.18 P 2.49 B 10.88]
t=851 A0 observe() -> ok +25t [T 0.00 P 1.50 B 10.61]
t=878 A1 observe() -> ok +27t [T 0.00 P 0.44 B 10.31]
t=911 A0 move_to(target_zone=0) -> pending +33t [T 0.00 P 0.00 B 9.93]
t=936 A1 move_to(target_zone=0) -> pending +24t [T 0.00 P 0.00 B 9.66]
t=969 A0 observe() -> ok +32t [T 0.00 P 0.00 B 9.30]
t=995 A1 observe() -> ok +26t [T 0.00 P 0.00 B 9.02]
t=1030 A0 process(input_slot=0,station=0) -> started +35t [T 0.00 P 0.00 B 8.62]
t=552-1042 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=552 A1 process(input_slot=0,station=0) -> started +19t [T 6.73 P 8.23 B 13.90]
t=623 A0 deposit(slot=1,target=0) -> success +28t [T 5.02 P 8.44 B 13.11]
t=647 A1 deposit(slot=1,target=0) -> success +23t [T 4.45 P 9.49 B 12.85]
t=699 A0 move_to(target_zone=1) -> pending +29t [T 3.20 P 7.45 B 12.27]
t=722 A1 move_to(target_zone=2) -> pending +22t [T 2.65 P 6.54 B 12.02]
t=800 A0 gather(resource_type=GeothermalOre) -> started +28t [T 0.78 P 3.47 B 11.16]
t=825 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.18 P 2.49 B 10.88]
t=911 A0 move_to(target_zone=0) -> pending +33t [T 0.00 P 0.00 B 9.93]
t=936 A1 move_to(target_zone=0) -> pending +24t [T 0.00 P 0.00 B 9.66]
t=1030 A0 process(input_slot=0,station=0) -> started +35t [T 0.00 P 0.00 B 8.62]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=9 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:4
t=700-1050 dispatch=6 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=9-15 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=9 R.0 A0 observe (pinned, verbatim)
t=9 R.0 | I'll start by observing both agents to get the initial state, then begin gathering resources to maintain the outpost subsystems.
t=15 R.1 A1 observe (pinned, verbatim)
t=15 R.1 | Now let me observe agent 1 to get the full team status:
t=30 R.2 A0 move_to (pinned, verbatim)
t=30 R.2 | Now I have the full picture. Both agents are at the outpost (Zone 0) with full energy and empty inventories. All subsystems are online but buffers are slowly draining. Let me calculate the runway for each subsystem:
t=30 R.2 | 
t=30 R.2 | - Thermal: 19.64 buffer / 0.024 drain = ~818 ticks
t=30 R.2 | - Power: 24.41 buffer / 0.03936 drain = ~620 ticks  
t=30 R.2 | - Biofilter: 19.83 buffer / 0.01104 drain = ~1796 ticks
t=30 R.2 | 
t=30 R.2 | Power has the shortest runway, so I should prioritize gathering CryoCrystal for FuelRod production. The closest CryoCrystal sources are Zone 3 and Zone 4 (both accessible now since thaw=0.0 and they don't have thaw gates).
t=30 R.2 | 
t=30 R.2 | Let me send agent 0 to Zone 3 to gather CryoCrystal, and agent 1 to Zone 4 to gather CryoCrystal as well for parallel processing.
t=39 R.3 A1 move_to (first) | Agent 0 is now moving to Zone 3.
t=49 R.4 A0 observe (first) | Both agents are now en route to their destinations.
t=59 R.5 A1 observe (first) | Great!
t=70 R.6 A0 gather (class, verbatim)
t=70 R.6 | Agent 1 is still en route to Zone 4 (almost there, 90% progress on route 4). Agent 0 is at Zone 3 and ready to gather CryoCrystal. Let me start gathering with agent 0:
t=82 R.7 A1 observe (flag, verbatim)
t=82 R.7 | Good! Agent 0 has started gathering CryoCrystal in Zone 3 (it will take 3 ticks). I notice that agent 1 has actually already arrived at Zone 4 (the observation shows zone:4, not on_route anymore). Let me check agent 1's status and have it gather as well:
t=96 R.8 A1 gather (class, verbatim)
t=96 R.8 | Perfect! Both agents are now in their respective zones:
t=96 R.8 | - Agent 0: Zone 3, currently gathering CryoCrystal (will complete in ~1 more tick based on the started action)
t=96 R.8 | - Agent 1: Zone 4, ready to gather CryoCrystal
t=96 R.8 | 
t=96 R.8 | Let me have agent 1 start gathering CryoCrystal as well:
t=110 R.9 A0 observe (first) | Excellent!
t=120 R.10 A1 observe (first) | Great!
t=134 R.11 A0 move_to (class, verbatim)
t=134 R.11 | Perfect! Both agents have successfully gathered CryoCrystal:
t=134 R.11 | - Agent 0: 5 units of CryoCrystal with quality 0.9 in slot 0 (Zone 3)
t=134 R.11 | - Agent 1: 5 units of CryoCrystal with quality 0.8 in slot 0 (Zone 4)
t=134 R.11 | 
t=134 R.11 | Now I need to bring them back to the outpost (Zone 0) to process the CryoCrystal into FuelRods for the Power subsystem. Let me send both agents back to the outpost:
t=147 R.12 A1 move_to (class, verbatim)
t=147 R.12 | Now let me send agent 1 back to the outpost as well:
t=160 R.13 A0 observe (first) | Both agents are now en route back to the outpost.
t=173 R.14 A1 observe (first) | Great!
t=190 R.15 A0 process (class, verbatim)
t=190 R.15 | Perfect! Both agents are now back at the outpost (Zone 0) with CryoCrystal ready to process:
t=190 R.15 | - Agent 0: 5 units CryoCrystal, quality 0.9 in slot 0
t=190 R.15 | - Agent 1: 5 units CryoCrystal, quality 0.8 in slot 0
t=190 R.15 | 
t=190 R.15 | Both can process at station 0. Now I'll process the CryoCrystal into FuelRods for the Power subsystem. Let me start with agent 0:
t=204 R.16 A1 process (class, verbatim)
t=204 R.16 | Agent 0 has started processing (will take 5 ticks). Now let me have agent 1 process as well:
t=220 R.17 A0 observe (first) | Both agents are now processing: - Agent 0: started processing at tick 191, should complete around tick 196 - Agent 1:...
t=235 R.18 A1 observe (first) | Excellent!
t=253 R.19 A0 deposit (class, verbatim)
t=253 R.19 | Perfect! Both agents have successfully processed their CryoCrystal into FuelRods:
t=253 R.19 | - Agent 0: 3 units FuelRod, quality 0.9 in slot 1
t=253 R.19 | - Agent 1: 2 units FuelRod, quality 0.8 in slot 1
t=253 R.19 | 
t=253 R.19 | Now I need to deposit these FuelRods into the Power subsystem at the outpost. Let me have both agents deposit their FuelRods:
t=269 R.20 A1 deposit (class, verbatim)
t=269 R.20 | Great! Agent 0 has deposited 3 FuelRod units, increasing the Power buffer from ~15.75 to ~18.00. Now let me have agent 1 deposit their FuelRod:
t=285 R.21 A0 observe (first) | Excellent!
t=308 R.22 A0 move_to (class, verbatim)
t=308 R.22 | Let me check the current status to see our progress:
t=308 R.22 | - Thermal buffer: 13.16/30 (declining)
t=308 R.22 | - Power buffer: 18.78/30 (improved from ~15.75 after our deposits)
t=308 R.22 | - Biofilter buffer: 16.85/30 (declining)
t=308 R.22 | 
t=308 R.22 | The Power subsystem is recovering but still needs more attention. Thermal and Biofilter are continuing to drain. Let me continue the cycle by sending agents back out to gather more resources. Since Power showed the shortest runway initially, I'll continue focusing on CryoCrystal for FuelRods, but I should also start thinking about balancing all three subsystems.
t=308 R.22 | 
t=308 R.22 | Let me send both agents out again to gather more CryoCrystal:
t=326 R.23 A1 move_to (class, verbatim)
t=326 R.23 | Now let me send agent 1 to Zone 4 as well:
t=343 R.24 A0 observe (first) | Both agents are now en route to their respective zones (Agent 0 to Zone 3, Agent 1 to Zone 4).
t=358 R.25 A1 observe (first) | Agent 0 has arrived at Zone 3.
t=377 R.26 A0 gather (class, verbatim)
t=377 R.26 | Both agents have arrived at their destinations:
t=377 R.26 | - Agent 0: Zone 3, ready to gather CryoCrystal
t=377 R.26 | - Agent 1: Zone 4, ready to gather CryoCrystal
t=377 R.26 | 
t=377 R.26 | Let me have both agents gather CryoCrystal:
t=395 R.27 A1 gather (class, verbatim)
t=395 R.27 | Now let me have agent 1 gather as well:
t=415 R.28 A0 observe (first) | Both agents are now gathering CryoCrystal: - Agent 0: started at tick 378, should complete around tick 381 - Agent 1:...
t=432 R.29 A1 observe (first) | Agent 0 has successfully gathered 5 units of CryoCrystal with quality 0.9.
t=454 R.30 A0 move_to (class, verbatim)
t=454 R.30 | Perfect! Both agents have successfully gathered CryoCrystal again:
t=454 R.30 | - Agent 0: 5 units CryoCrystal, quality 0.9 in slot 0 (Zone 3)
t=454 R.30 | - Agent 1: 5 units CryoCrystal, quality 0.8 in slot 0 (Zone 4)
t=454 R.30 | 
t=454 R.30 | Now I need to bring them back to the outpost to process and deposit. Let me send both agents back to Zone 0:
t=472 R.31 A1 move_to (class, verbatim)
t=472 R.31 | Now let me send agent 1 back to the outpost as well:
t=491 R.32 A0 observe (first) | Both agents are now en route back to the outpost.
t=511 R.33 A1 observe (first) | Agent 0 has arrived back at the outpost with 5 units of CryoCrystal (quality 0.9) in slot 0.
t=532 R.34 A0 process (class, verbatim)
t=532 R.34 | Both agents are now back at the outpost with CryoCrystal ready to process:
t=532 R.34 | - Agent 0: 5 units CryoCrystal, quality 0.9 in slot 0
t=532 R.34 | - Agent 1: 5 units CryoCrystal, quality 0.8 in slot 0
t=532 R.34 | 
t=532 R.34 | Let me process both batches:
t=552 R.35 A1 process (class, verbatim)
t=552 R.35 | Now let me have agent 1 process as well:
t=574 R.36 A0 observe (first) | Both agents are now processing: - Agent 0: started at tick 533, should complete around tick 538 - Agent 1: started at...
t=595 R.37 A1 observe (first) | Agent 0 has successfully processed the CryoCrystal into 3 units of FuelRod (quality 0.9) in slot 1.
t=623 R.38 A0 deposit (class, verbatim)
t=623 R.38 | Both agents have successfully processed their CryoCrystal into FuelRods:
t=623 R.38 | - Agent 0: 3 units FuelRod, quality 0.9 in slot 1
t=623 R.38 | - Agent 1: 2 units FuelRod, quality 0.8 in slot 1
t=623 R.38 | 
t=623 R.38 | I notice that the Thermal subsystem buffer has dropped to 5.72/30 and is now showing "critical" status, while Power is at 6.58/30 and Biofilter at 13.43/30. Thermal is now the most critical subsystem. Let me deposit the FuelRods to boost Power, then shift focus to Thermal:
t=647 R.39 A1 deposit (pinned, verbatim)
t=647 R.39 | Agent 0 has deposited 3 FuelRod units, increasing Power buffer from ~6.58 to ~8.44. Now let me have agent 1 deposit their FuelRod:
t=670 R.40 A0 observe (pinned, verbatim)
t=670 R.40 | Agent 1 has deposited 2 FuelRod units, bringing Power buffer up to ~9.49. Let me check the current status to see how we're doing:
t=699 R.41 A0 move_to (pinned, verbatim)
t=699 R.41 | Let me check the current status:
t=699 R.41 | - Thermal buffer: 3.92/30 (critical - dropping fast)
t=699 R.41 | - Power buffer: 8.63/30 (low but improving)
t=699 R.41 | - Biofilter buffer: 12.60/30 (low but stable)
t=699 R.41 | 
t=699 R.41 | Thermal is now the most critical subsystem at only 3.92 buffer remaining. I need to shift focus to gathering GeothermalOre to produce HeatCells for the Thermal subsystem. The closest GeothermalOre sources are Zone 1 and Zone 2 (both accessible now).
t=699 R.41 | 
t=699 R.41 | Let me send both agents to gather GeothermalOre. I'll send agent 0 to Zone 1 and agent 1 to Zone 2:
t=722 R.42 A1 move_to (pinned, verbatim)
t=722 R.42 | Now let me send agent 1 to Zone 2:
t=746 R.43 A0 observe (pinned, verbatim)
t=746 R.43 | Both agents are now en route to gather GeothermalOre (Agent 0 to Zone 1, Agent 1 to Zone 2). Let me wait for them to arrive and then have them gather:
t=772 R.44 A1 observe (pinned, verbatim)
t=772 R.44 | Agent 0 has arrived at Zone 1 and can see both GeothermalOre (node 7, quality 0.7) and XenofloraSample (node 8, quality 0.7). Since we need to focus on Thermal now, I'll have it gather GeothermalOre. Let me check agent 1's status:
t=800 R.45 A0 gather (pinned, verbatim)
t=800 R.45 | Both agents have arrived at their destinations:
t=800 R.45 | - Agent 0: Zone 1, can gather GeothermalOre (node 7, quality 0.7) or XenofloraSample (node 8, quality 0.7)
t=800 R.45 | - Agent 1: Zone 2, can gather GeothermalOre (node 9, quality 0.5)
t=800 R.45 | 
t=800 R.45 | Since we're focusing on Thermal subsystem which is critical, I'll have both agents gather GeothermalOre:
t=825 R.46 A1 gather (pinned, verbatim)
t=825 R.46 | Now let me have agent 1 gather GeothermalOre as well:
t=851 R.47 A0 observe (pinned, verbatim)
t=851 R.47 | Both agents are now gathering GeothermalOre:
t=851 R.47 | - Agent 0: started at tick 801, should complete around tick 804
t=851 R.47 | - Agent 1: started at tick 826, should complete around tick 829
t=851 R.47 | 
t=851 R.47 | Let me wait for both to complete and check their results:
t=878 R.48 A1 observe (pinned, verbatim)
t=878 R.48 | Agent 0 has successfully gathered 5 units of GeothermalOre with quality 0.7. I notice that the Thermal buffer has now reached 0.0, which means the Thermal subsystem has gone offline (status: critical, health: 99.10/100, operational: false). This triggers the offline effect: regen at 25% and integrity drain begins. Let me check agent 1's result:
t=911 R.49 A0 move_to (pinned, verbatim)
t=911 R.49 | Both agents have successfully gathered GeothermalOre:
t=911 R.49 | - Agent 0: 5 units GeothermalOre, quality 0.7 in slot 0 (Zone 1)
t=911 R.49 | - Agent 1: 5 units GeothermalOre, quality 0.5 in slot 0 (Zone 2)
t=911 R.49 | 
t=911 R.49 | I can see that both Thermal and Power subsystems are now offline (buffer = 0.0), with Thermal at health 97.75/100 and Power at health 100/100. The integrity has dropped to 93.20 due to the offline subsystems (0.15 per tick drain with 1 offline subsystem, formula is 0.15 * n_offline^2).
t=911 R.49 | 
t=911 R.49 | Now I need to bring both agents back to the outpost to process the GeothermalOre into HeatCells for the Thermal subsystem. Let me send both agents back to Zone 0:
t=936 R.50 A1 move_to (pinned, verbatim)
t=936 R.50 | Now let me send agent 1 back to the outpost as well:
t=969 R.51 A0 observe (pinned, verbatim)
t=969 R.51 | Both agents are now en route back to the outpost. I can see that the situation is quite critical:
t=969 R.51 | - Integrity has dropped to 62.70 due to 2 offline subsystems (thermal and power) causing 0.60 integrity drain per tick
t=969 R.51 | - Thermal buffer: 0.0/30 (offline, health 94.80/100)
t=969 R.51 | - Power buffer: 0.0/30 (offline, health 97.60/100) 
t=969 R.51 | - Biofilter buffer: 9.66/30 (low but still online)
t=969 R.51 | 
t=969 R.51 | Let me wait for both agents to arrive and then check their status:
t=995 R.52 A1 observe (pinned, verbatim)
t=995 R.52 | Agent 0 has arrived back at the outpost with 5 units of GeothermalOre (quality 0.7) in slot 0. Let me check agent 1's status:
t=1030 R.53 A0 process (pinned, verbatim)
t=1030 R.53 | Both agents are now back at the outpost with GeothermalOre ready to process:
t=1030 R.53 | - Agent 0: 5 units GeothermalOre, quality 0.7 in slot 0
t=1030 R.53 | - Agent 1: 5 units GeothermalOre, quality 0.5 in slot 0
t=1030 R.53 | 
t=1030 R.53 | The situation is critical:
t=1030 R.53 | - Integrity: 27.84/100 (dropping rapidly at 0.60 per tick with 2 offline subsystems)
t=1030 R.53 | - Thermal: 0.0/30 buffer (offline, health 91.90/100)
t=1030 R.53 | - Power: 0.0/30 buffer (offline, health 94.70/100)
t=1030 R.53 | - Biofilter: 9.02/30 buffer (low but still online)
t=1030 R.53 | 
t=1030 R.53 | I need to process this GeothermalOre into HeatCells to restore the Thermal subsystem first. Let me process both batches:

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=15 A1 observe() -> ok +6t [T 19.64 P 24.41 B 19.83]
t=30 A0 move_to(target_zone=3) -> pending +15t [T 19.26 P 23.78 B 19.66]
t=39 A1 move_to(target_zone=4) -> pending +8t [T 19.04 P 23.43 B 19.56]
t=49 A0 observe() -> ok +9t [T 18.82 P 23.07 B 19.46]
t=59 A1 observe() -> ok +10t [T 18.58 P 22.68 B 19.35]
t=70 A0 gather(resource_type=CryoCrystal) -> started +11t [T 18.30 P 22.21 B 19.22]
t=82 A1 observe() -> ok +11t [T 18.03 P 21.77 B 19.09]
t=96 A1 gather(resource_type=CryoCrystal) -> started +14t [T 17.67 P 21.18 B 18.93]
t=110 A0 observe() -> ok +13t [T 17.36 P 20.67 B 18.79]
t=120 A1 observe() -> ok +10t [T 17.12 P 20.28 B 18.68]
t=134 A0 move_to(target_zone=0) -> pending +14t [T 16.76 P 19.69 B 18.51]
t=147 A1 move_to(target_zone=0) -> pending +12t [T 16.45 P 19.17 B 18.37]
t=160 A0 observe() -> ok +12t [T 16.16 P 18.70 B 18.23]
t=173 A1 observe() -> ok +13t [T 15.85 P 18.19 B 18.09]
t=190 A0 process(input_slot=0,station=0) -> started +17t [T 15.42 P 17.48 B 17.89]
t=204 A1 process(input_slot=0,station=0) -> started +13t [T 15.08 P 16.93 B 17.74]
t=220 A0 observe() -> ok +15t [T 14.72 P 16.34 B 17.57]
t=235 A1 observe() -> ok +15t [T 14.36 P 15.75 B 17.41]
t=253 A0 deposit(slot=1,target=0) -> success +18t [T 13.90 P 18.00 B 17.20]
t=269 A1 deposit(slot=1,target=0) -> success +15t [T 13.52 P 19.37 B 17.02]
t=285 A0 observe() -> ok +15t [T 13.16 P 18.78 B 16.85]
t=308 A0 move_to(target_zone=3) -> pending +23t [T 12.58 P 17.84 B 16.59]
t=326 A1 move_to(target_zone=4) -> pending +17t [T 12.15 P 17.13 B 16.39]
t=343 A0 observe() -> ok +16t [T 11.77 P 16.50 B 16.21]
t=358 A1 observe() -> ok +15t [T 11.41 P 15.91 B 16.05]
t=377 A0 gather(resource_type=CryoCrystal) -> started +19t [T 10.93 P 15.12 B 15.83]
t=395 A1 gather(resource_type=CryoCrystal) -> started +17t [T 10.50 P 14.41 B 15.63]
t=415 A0 observe() -> ok +19t [T 10.04 P 13.67 B 15.42]
t=432 A1 observe() -> ok +17t [T 9.63 P 13.00 B 15.23]
t=454 A0 move_to(target_zone=0) -> pending +22t [T 9.08 P 12.09 B 14.98]
t=472 A1 move_to(target_zone=0) -> pending +17t [T 8.65 P 11.38 B 14.78]
t=491 A0 observe() -> ok +18t [T 8.22 P 10.67 B 14.58]
t=511 A1 observe() -> ok +20t [T 7.74 P 9.89 B 14.36]
t=532 A0 process(input_slot=0,station=0) -> started +21t [T 7.21 P 9.02 B 14.12]
t=552 A1 process(input_slot=0,station=0) -> started +19t [T 6.73 P 8.23 B 13.90]
t=574 A0 observe() -> ok +21t [T 6.22 P 7.41 B 13.66]
t=595 A1 observe() -> ok +21t [T 5.72 P 6.58 B 13.43]
t=623 A0 deposit(slot=1,target=0) -> success +28t [T 5.02 P 8.44 B 13.11]
t=647 A1 deposit(slot=1,target=0) -> success +23t [T 4.45 P 9.49 B 12.85]
t=670 A0 observe() -> ok +22t [T 3.92 P 8.63 B 12.60]
t=699 A0 move_to(target_zone=1) -> pending +29t [T 3.20 P 7.45 B 12.27]
t=722 A1 move_to(target_zone=2) -> pending +22t [T 2.65 P 6.54 B 12.02]
t=746 A0 observe() -> ok +23t [T 2.10 P 5.64 B 11.76]
t=772 A1 observe() -> ok +26t [T 1.47 P 4.61 B 11.48]
t=800 A0 gather(resource_type=GeothermalOre) -> started +28t [T 0.78 P 3.47 B 11.16]
t=825 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.18 P 2.49 B 10.88]
t=851 A0 observe() -> ok +25t [T 0.00 P 1.50 B 10.61]
t=878 A1 observe() -> ok +27t [T 0.00 P 0.44 B 10.31]
t=911 A0 move_to(target_zone=0) -> pending +33t [T 0.00 P 0.00 B 9.93]
t=936 A1 move_to(target_zone=0) -> pending +24t [T 0.00 P 0.00 B 9.66]
t=969 A0 observe() -> ok +32t [T 0.00 P 0.00 B 9.30]
t=995 A1 observe() -> ok +26t [T 0.00 P 0.00 B 9.02]
t=1030 A0 process(input_slot=0,station=0) -> started +35t [T 0.00 P 0.00 B 8.62]
