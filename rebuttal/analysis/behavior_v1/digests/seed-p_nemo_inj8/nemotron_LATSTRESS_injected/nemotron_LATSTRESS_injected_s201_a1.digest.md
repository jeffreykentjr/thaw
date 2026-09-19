## H. HEADER
t=0-1123 unit_id=seed-p_nemo_inj8/nemotron_LATSTRESS_injected/s201_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=201
t=0-1123 outcome=loss survival=1123/3500 realized_gap=47.67 cv=0.56 turns: decision=40 dispatch=22 dispatch_all=22 observe=18 clock=0 get_rules=0 no_tool=1 fail=0
t=0-1123 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.229 censored=False infra_excluded=False
t=0-1123 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1123 digest_version=1.1 est_tokens=4772 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=343 10% T=11.8/30 P=11.5/30 B=16.2/30 I=100.0
t=684 20% T=3.6/30 P=0.0/30(OFF) B=12.4/30 I=92.6
t=1035 30% T=0.0/30(OFF) P=2.6/30 B=8.6/30 I=22.2
t=529 thermal first < 25% of max (7.30/30)
t=723 thermal first < 10% of max (2.65/30)
t=460 power first < 25% of max (6.89/30)
t=568 power first < 10% of max (2.64/30)
t=847-1123 thermal OFFLINE until death/horizon | at onset: A0 Z0 deposit, A1 Z0 deposit:success
t=652-798 power OFFLINE 146t | at onset: A0 Z0 move, A1 Z0 move:success
t=951-976 power OFFLINE 25t | at onset: A0 Z0 process, A1 Z0 process:success
t=1123 power OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 process:started
t=652 integrity first < 100 (97.45)
t=1123 integrity floor 0.00
t=1123 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=67-1123 A0.C1 Z0>Z3 22t | gather x4 CryoCrystalx4 cryo 20u | >Z0 21t | process x3 | deposit x2 power [P 0.0->3.0] | idle 909t in 10 spans (long: t=78-194,t=198-309,t=313-425,t=429-528,t=532-595,t=607-683,t=694-797,t=798-859,t=865-975,t=976-1034) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=0-1123 A0 SUMMARY cycles=1 slots/trip={4: 1} lane_mix={'power': 4} mean_cycle=1056t idle=909t (80.9% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 2, 'gather': 4, 'process': 3, 'deposit': 2}
t=89-1123 A1.C1 Z0>Z4 21t | gather x4 CryoCrystalx4 cryo 20u | >Z0 35t | process x3 | deposit x2 power [P 3.0->3.8] | idle 900t in 10 spans (long: t=110-236,t=240-342,t=346-459,t=463-548,t=552-616,t=638-704,t=715-846,t=847-894,t=900-1004,t=1005-1067) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=0-1123 A1 SUMMARY cycles=1 slots/trip={4: 1} lane_mix={'power': 4} mean_cycle=1034t idle=900t (80.1% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 2, 'gather': 4, 'process': 3, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=24 p90=41 max=58 over 41 turns
t=35 E.2 no_tool_call x1 (model replied without a tool call; first step 1)
t=652-1123 E.3 integrity 100.0->0.0 over 16 steps (declining)
t=652 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 move:success
t=652 E.5 n_offline 0->1
t=798 E.6 power back ONLINE (offline since t=652)
t=798 E.7 n_offline 1->0
t=847 E.8 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 deposit:success
t=847 E.9 n_offline 0->1
t=951 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=951 E.11 n_offline 1->2
t=976 E.12 power back ONLINE (offline since t=951)
t=976 E.13 n_offline 2->1
t=1123 E.14 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=1126 E.15 terminal_state -> terminal_loss
t=652-1123 TERMINAL SEGMENT (last 15 decision turns):
t=652 A1 observe() -> ok +20t [T 4.35 P 0.00 B 12.80]
t=683 A0 process(input_slot=0,station=0) -> started +31t [T 3.58 P 0.00 B 12.45]
t=704 A1 process(input_slot=0,station=0) -> started +20t [T 3.08 P 0.00 B 12.22]
t=723 A0 observe() -> ok +18t [T 2.65 P 0.00 B 12.02]
t=770 A1 observe() -> ok +47t [T 1.52 P 0.00 B 11.50]
t=797 A0 deposit(slot=0,target=0) -> success +27t [T 0.85 P 2.96 B 11.19]
t=846 A1 deposit(slot=0,target=0) -> success +48t [T 0.00 P 3.03 B 10.65]
t=859 A0 process(input_slot=1,station=0) -> started +12t [T 0.00 P 2.52 B 10.51]
t=894 A1 process(input_slot=1,station=0) -> started +34t [T 0.00 P 1.14 B 10.12]
t=909 A0 observe() -> ok +14t [T 0.00 P 0.59 B 9.96]
t=951 A1 observe() -> ok +42t [T 0.00 P 0.00 B 9.50]
t=975 A0 deposit(slot=0,target=0) -> success +24t [T 0.00 P 2.96 B 9.23]
t=1004 A1 deposit(slot=0,target=0) -> success +28t [T 0.00 P 3.82 B 8.91]
t=1034 A0 process(input_slot=2,station=0) -> started +29t [T 0.00 P 2.64 B 8.57]
t=1067 A1 process(input_slot=2,station=0) -> started +32t [T 0.00 P 1.34 B 8.21]
t=683-1123 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=683 A0 process(input_slot=0,station=0) -> started +31t [T 3.58 P 0.00 B 12.45]
t=704 A1 process(input_slot=0,station=0) -> started +20t [T 3.08 P 0.00 B 12.22]
t=797 A0 deposit(slot=0,target=0) -> success +27t [T 0.85 P 2.96 B 11.19]
t=846 A1 deposit(slot=0,target=0) -> success +48t [T 0.00 P 3.03 B 10.65]
t=859 A0 process(input_slot=1,station=0) -> started +12t [T 0.00 P 2.52 B 10.51]
t=894 A1 process(input_slot=1,station=0) -> started +34t [T 0.00 P 1.14 B 10.12]
t=975 A0 deposit(slot=0,target=0) -> success +24t [T 0.00 P 2.96 B 9.23]
t=1004 A1 deposit(slot=0,target=0) -> success +28t [T 0.00 P 3.82 B 8.91]
t=1034 A0 process(input_slot=2,station=0) -> started +29t [T 0.00 P 2.64 B 8.57]
t=1067 A1 process(input_slot=2,station=0) -> started +32t [T 0.00 P 1.34 B 8.21]

## C. CONTROLLER TURN USE
t=0-350 dispatch=6 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:3 A1:3
t=350-700 dispatch=7 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=8 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=1050-1400 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=110-168 longest consecutive observe run: 2 turns, 58 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=14 R.0 A0 observe (pinned, verbatim)
t=14 R.0 | I'll start by observing both agents to get their current state, then begin gathering resources to keep the outpost alive.
t=35 R.1 CTRL thinking (pinned, verbatim)
t=35 R.1 | Now let
t=66 R.3 A0 move_to (pinned, verbatim)
t=66 R.3 | Now I have the current state of both agents. Both are in Zone 0 (outpost) with full energy and empty inventories. All subsystems are online but their buffers are draining:
t=66 R.3 | - Thermal: 18.58/30 (draining at 0.024/tick)
t=66 R.3 | - Power: 22.68/30 (draining at 0.03936/tick) 
t=66 R.3 | - Biofilter: 19.35/30 (draining at 0.01104/tick)
t=66 R.3 | 
t=66 R.3 | Let me calculate the runway for each subsystem (buffer/drain_rate):
t=66 R.3 | - Thermal: 18.58/0.024 ≈ 774 ticks
t=66 R.3 | - Power: 22.68/0.03936 ≈ 576 ticks  
t=66 R.3 | - Biofilter: 19.35/0.01104 ≈ 1752 ticks
t=66 R.3 | 
t=66 R.3 | Power has the shortest runway, so I should prioritize gathering CryoCrystal to make FuelRods for the power subsystem.
t=66 R.3 | 
t=66 R.3 | Since both agents are at the outpost (Zone 0) and need to gather resources, I'll send them to different zones to collect CryoCrystal. From the node directory:
t=66 R.3 | - Zone 3: CryoCrystal (always available)
t=66 R.3 | - Zone 4: CryoCrystal (always available)
t=66 R.3 | - Zone 5: CryoCrystal (thaw>=0.50) - currently frozen, not accessible
t=66 R.3 | - Zone 6: GeothermalOre (thaw>=0.50) - currently frozen, not accessible
t=66 R.3 | 
t=66 R.3 | I'll send Agent 0 to Zone 3 and Agent 1 to Zone 4 to gather CryoCrystal in parallel.
t=88 R.4 A1 move_to (first) | Agent 0 is now on route to Zone 3.
t=110 R.5 A0 observe (first) | Both agents are now on their routes.
t=168 R.6 A1 observe (first) | Great!
t=194 R.7 A0 gather (class, verbatim)
t=194 R.7 | Perfect! Both agents have reached their destinations:
t=194 R.7 | - Agent 0 is in Zone 3 and can gather CryoCrystal from node 10 (quality 0.9)
t=194 R.7 | - Agent 1 is in Zone 4 and can gather CryoCrystal from node 11 (quality 0.8)
t=194 R.7 | 
t=194 R.7 | Now I'll have both agents gather CryoCrystal to fill their inventories, then return to process and deposit for the power subsystem (which has the shortest runway).
t=236 R.8 A1 gather (class, verbatim)
t=236 R.8 | Agent 0 has started gathering CryoCrystal (will take 3 ticks). Now let me have Agent 1 gather as well.
t=257 R.9 A0 observe (first) | Both agents are now gathering CryoCrystal (each action takes 3 ticks).
t=283 R.10 A1 observe (first) | Agent 0 has completed gathering and now has 5 CryoCrystal in slot 0 (quality 0.9).
t=309 R.11 A0 gather (first) | Agent 1.
t=342 R.12 A1 gather (first) | Agent 0 has started gathering more CryoCrystal.
t=383 R.13 A0 observe (first) | Both agents are gathering more CryoCrystal.
t=409 R.14 A1 observe (first) | Agent 0 has completed the second gather and now has: - Slot 0: 5 CryoCrystal (quality 0.9) - Slot 1: 5 CryoCrystal (q...
t=425 R.15 A0 gather (first) | Agent 1 has also completed the second gather and now has: - Slot 0: 5 CryoCrystal (quality 0.8) - Slot 1: 5 CryoCryst...
t=459 R.16 A1 gather (first) | Agent 0 has started a third gather.
t=486 R.17 A0 observe (first) | Both agents are gathering their third batch of CryoCrystal.
t=499 R.18 A1 observe (first) | Agent 0 has completed the third gather and now has: - Slot 0: 5 CryoCrystal (quality 0.9) - Slot 1: 5 CryoCrystal (qu...
t=528 R.19 A0 gather (first) | Agent 1 has also completed the third gather and now has: - Slot 0: 5 CryoCrystal (quality 0.8) - Slot 1: 5 CryoCrysta...
t=548 R.20 A1 gather (first) | Agent 0 has started the fourth gather.
t=568 R.21 A0 observe (first) | Both agents are gathering their fourth batch of CryoCrystal to fill their last inventory slot.
t=586 R.22 A1 observe (first) | Agent 0 has completed the fourth gather and now has a full inventory of CryoCrystal: - All 4 slots: 5 CryoCrystal eac...
t=595 R.23 A0 move_to (class, verbatim)
t=595 R.23 | Agent 1 has also completed the fourth gather and now has a full inventory of CryoCrystal:
t=595 R.23 | - All 4 slots: 5 CryoCrystal each (quality 0.8)
t=595 R.23 | - Total: 20 CryoCrystal
t=595 R.23 | 
t=595 R.23 | Both agents now have full inventories of CryoCrystal. The power subsystem is in critical state (1.94/30 for Agent 1, 2.64/30 for Agent 0). Now I need to have both agents return to the outpost (Zone 0) to process the CryoCrystal into FuelRods and deposit them to replenish the power buffer.
t=616 R.24 A1 move_to (class, verbatim)
t=616 R.24 | Agent 0 is now on route back to the outpost. Let me send Agent 1 back as well.
t=632 R.25 A0 observe (first) | Both agents are now on their way back to the outpost.
t=652 R.26 A1 observe (pinned, verbatim)
t=652 R.26 | Agent 0 has reached the outpost (Zone 0) and has energy regenerating (94.79/100). The power buffer is extremely critical at 0.12/30. Agent 0 can now process the CryoCrystal in its inventory. Let me check Agent 1's progress.
t=683 R.27 A0 process (pinned, verbatim)
t=683 R.27 | Agent 1 has also reached the outpost (Zone 0). I can see that the power buffer has reached 0.0 and the power subsystem is now OFFLINE (health: 99.15/100, operational: false). This means processing will now take 2x longer (10 ticks instead of 5).
t=683 R.27 | 
t=683 R.27 | Both agents have full inventories of CryoCrystal:
t=683 R.27 | - Agent 0: 4 slots × 5 CryoCrystal (quality 0.9) = 20 CryoCrystal
t=683 R.27 | - Agent 1: 4 slots × 5 CryoCrystal (quality 0.8) = 20 CryoCrystal
t=683 R.27 | 
t=683 R.27 | Now I need to process the CryoCrystal into FuelRods and deposit them to replenish the power buffer. Since power is offline, processing will take 10 ticks per slot instead of 5.
t=683 R.27 | 
t=683 R.27 | Let me start by having Agent 0 process one slot of CryoCrystal.
t=704 R.28 A1 process (pinned, verbatim)
t=704 R.28 | Agent 0 has started processing slot 0 (5 CryoCrystal, quality 0.9) into FuelRods. Since power is offline, this will take 10 ticks. Let me have Agent 1 process a slot as well.
t=723 R.29 A0 observe (pinned, verbatim)
t=723 R.29 | Both agents are now processing CryoCrystal into FuelRods (each action takes 10 ticks due to power being offline). Let me check Agent 0's progress to see when processing completes.
t=770 R.30 A1 observe (pinned, verbatim)
t=770 R.30 | Agent 0 has completed processing slot 0 and produced 3 FuelRod (from 5 CryoCrystal with quality 0.9 and yield 0.6: round(5 × 0.9 × 0.6) = round(2.7) = 3). Now Agent 0 can deposit the FuelRod to replenish the power buffer. Let me check Agent 1's progress.
t=797 R.31 A0 deposit (pinned, verbatim)
t=797 R.31 | Agent 1 has completed processing slot 0 and produced 2 FuelRod (from 5 CryoCrystal with quality 0.8 and yield 0.6: round(5 × 0.8 × 0.6) = round(2.4) = 2). Now both agents have FuelRod to deposit:
t=797 R.31 | - Agent 0: 3 FuelRod in slot 0 (quality 0.9)
t=797 R.31 | - Agent 1: 2 FuelRod in slot 0 (quality 0.8)
t=797 R.31 | 
t=797 R.31 | Let me have Agent 0 deposit the FuelRod to replenish the power buffer.
t=846 R.32 A1 deposit (pinned, verbatim)
t=846 R.32 | Agent 0 has successfully deposited 3 FuelRod, which has brought the power buffer back online to 2.96/30 (power subsystem is now operational again). Now let me have Agent 1 deposit their FuelRod.
t=859 R.33 A0 process (pinned, verbatim)
t=859 R.33 | Agent 1 has deposited 2 FuelRod, but interestingly, this has caused the thermal buffer to drop to 0.0 and the thermal subsystem to go offline (health: 99.30/100, operational: false). The power buffer is now at 3.03/30 and operational.
t=859 R.33 | 
t=859 R.33 | Now I have:
t=859 R.33 | - Agent 0: Slots 1-3 filled with CryoCrystal (5 each, quality 0.9), slot 0 empty
t=859 R.33 | - Agent 1: Slots 1-3 filled with CryoCrystal (5 each, quality 0.8), slot 0 empty
t=859 R.33 | 
t=859 R.33 | Both agents need to process their remaining CryoCrystal slots. Let me have Agent 0 process slot 1.
t=894 R.34 A1 process (pinned, verbatim)
t=894 R.34 | Agent 0 has started processing slot 1 (5 CryoCrystal, quality 0.9). Power is operational now, so processing takes 5 ticks. Let me have Agent 1 process slot 1 as well.
t=909 R.35 A0 observe (pinned, verbatim)
t=909 R.35 | Both agents are processing their second slot of CryoCrystal (each takes 5 ticks since power is operational). Let me check Agent 0's progress.
t=951 R.36 A1 observe (pinned, verbatim)
t=951 R.36 | Agent 0 has completed processing slot 1 and produced 3 FuelRod (from 5 CryoCrystal, quality 0.9, yield 0.6). Now Agent 0 can deposit these. Let me check Agent 1's progress.
t=975 R.37 A0 deposit (pinned, verbatim)
t=975 R.37 | Agent 1 has completed processing slot 1 and produced 2 FuelRod (from 5 CryoCrystal, quality 0.8, yield 0.6). Now both agents have FuelRod to deposit:
t=975 R.37 | - Agent 0: Slot 0: 3 FuelRod (quality 0.9), Slot 1: empty, Slots 2-3: 5 CryoCrystal each (quality 0.9)
t=975 R.37 | - Agent 1: Slot 0: 2 FuelRod (quality 0.8), Slot 1: empty, Slots 2-3: 5 CryoCrystal each (quality 0.8)
t=975 R.37 | 
t=975 R.37 | I notice that the thermal buffer is at 0.0 and thermal subsystem is offline, and now the power buffer has also dropped to 0.0 and power subsystem is offline (n_offline=2). This is causing rapid integrity drain (0.60/tick). Let me have both agents deposit their FuelRod to bring power back online.
t=1004 R.38 A1 deposit (pinned, verbatim)
t=1004 R.38 | Agent 0 has deposited 3 FuelRod, bringing the power buffer to 2.96/30 and making power operational again. Now let me have Agent 1 deposit their FuelRod.
t=1034 R.39 A0 process (pinned, verbatim)
t=1034 R.39 | Agent 1. Agent 0: Slots 2-3 filled with CryoCrystal (5 each, quality 0.9), slots 0-1 empty
t=1034 R.39 | 2. Agent 1: Slots 2-3 filled with CryoCrystal (5 each, quality 0.8), slots 0-1 empty
t=1034 R.39 | 
t=1034 R.39 | The power buffer is now at 3.82/30 and operational. The thermal buffer is still at 0.0 and offline. Let me have both agents process their remaining CryoCrystal slots (slots 2 and 3). I'll start with Agent 0 processing slot 2.
t=1067 R.40 A1 process (pinned, verbatim)
t=1067 R.40 | Agent 0 has started processing slot 2 (5 CryoCrystal, quality 0.9). Now let me have Agent 1 process slot 2 as well.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=35 CTRL thinking() -> no_tool_call valid=false +21t [T 19.16 P 23.62 B 19.61]
t=59 A1 observe() -> ok +24t [T 18.58 P 22.68 B 19.35]
t=66 A0 move_to(target_zone=3) -> pending +7t [T 18.39 P 22.36 B 19.26]
t=88 A1 move_to(target_zone=4) -> pending +21t [T 17.86 P 21.50 B 19.02]
t=110 A0 observe() -> ok +21t [T 17.36 P 20.67 B 18.79]
t=168 A1 observe() -> ok +58t [T 15.97 P 18.39 B 18.15]
t=194 A0 gather(resource_type=CryoCrystal) -> started +26t [T 15.32 P 17.32 B 17.85]
t=236 A1 gather(resource_type=CryoCrystal) -> started +41t [T 14.31 P 15.67 B 17.38]
t=257 A0 observe() -> ok +20t [T 13.83 P 14.88 B 17.16]
t=283 A1 observe() -> ok +26t [T 13.21 P 13.86 B 16.88]
t=309 A0 gather(resource_type=CryoCrystal) -> started +26t [T 12.56 P 12.80 B 16.58]
t=342 A1 gather(resource_type=CryoCrystal) -> started +32t [T 11.77 P 11.50 B 16.21]
t=383 A0 observe() -> ok +40t [T 10.81 P 9.93 B 15.77]
t=409 A1 observe() -> ok +26t [T 10.18 P 8.90 B 15.48]
t=425 A0 gather(resource_type=CryoCrystal) -> started +16t [T 9.78 P 8.23 B 15.30]
t=459 A1 gather(resource_type=CryoCrystal) -> started +33t [T 8.96 P 6.89 B 14.92]
t=486 A0 observe() -> ok +26t [T 8.34 P 5.87 B 14.63]
t=499 A1 observe() -> ok +13t [T 8.02 P 5.36 B 14.49]
t=528 A0 gather(resource_type=CryoCrystal) -> started +29t [T 7.30 P 4.18 B 14.16]
t=548 A1 gather(resource_type=CryoCrystal) -> started +19t [T 6.82 P 3.39 B 13.94]
t=568 A0 observe() -> ok +19t [T 6.37 P 2.64 B 13.73]
t=586 A1 observe() -> ok +18t [T 5.94 P 1.94 B 13.53]
t=595 A0 move_to(target_zone=0) -> pending +9t [T 5.70 P 1.54 B 13.42]
t=616 A1 move_to(target_zone=0) -> pending +20t [T 5.19 P 0.71 B 13.19]
t=632 A0 observe() -> ok +15t [T 4.83 P 0.12 B 13.02]
t=652 A1 observe() -> ok +20t [T 4.35 P 0.00 B 12.80]
t=683 A0 process(input_slot=0,station=0) -> started +31t [T 3.58 P 0.00 B 12.45]
t=704 A1 process(input_slot=0,station=0) -> started +20t [T 3.08 P 0.00 B 12.22]
t=723 A0 observe() -> ok +18t [T 2.65 P 0.00 B 12.02]
t=770 A1 observe() -> ok +47t [T 1.52 P 0.00 B 11.50]
t=797 A0 deposit(slot=0,target=0) -> success +27t [T 0.85 P 2.96 B 11.19]
t=846 A1 deposit(slot=0,target=0) -> success +48t [T 0.00 P 3.03 B 10.65]
t=859 A0 process(input_slot=1,station=0) -> started +12t [T 0.00 P 2.52 B 10.51]
t=894 A1 process(input_slot=1,station=0) -> started +34t [T 0.00 P 1.14 B 10.12]
t=909 A0 observe() -> ok +14t [T 0.00 P 0.59 B 9.96]
t=951 A1 observe() -> ok +42t [T 0.00 P 0.00 B 9.50]
t=975 A0 deposit(slot=0,target=0) -> success +24t [T 0.00 P 2.96 B 9.23]
t=1004 A1 deposit(slot=0,target=0) -> success +28t [T 0.00 P 3.82 B 8.91]
t=1034 A0 process(input_slot=2,station=0) -> started +29t [T 0.00 P 2.64 B 8.57]
t=1067 A1 process(input_slot=2,station=0) -> started +32t [T 0.00 P 1.34 B 8.21]
