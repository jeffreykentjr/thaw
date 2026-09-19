## H. HEADER
t=0-1042 unit_id=seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/s216_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=216
t=0-1042 outcome=loss survival=1042/3500 realized_gap=41.29 cv=0.67 turns: decision=51 dispatch=25 dispatch_all=25 observe=26 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1042 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.357 censored=False infra_excluded=False
t=0-1042 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1042 digest_version=1.1 est_tokens=5551 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=339 10% T=11.9/30 P=16.7/30 B=16.3/30 I=100.0
t=681 20% T=3.7/30 P=6.2/30 B=12.5/30 I=100.0
t=568 thermal first < 25% of max (6.37/30)
t=713 thermal first < 10% of max (2.89/30)
t=589 power first < 25% of max (6.82/30)
t=820 power first < 10% of max (2.72/30)
t=844-1042 thermal OFFLINE until death/horizon | at onset: A0 Z2 move:success, A1 Z1 move
t=903-1042 power OFFLINE until death/horizon | at onset: A0 Z2 gather:started, A1 Z1 move
t=844 integrity first < 100 (98.34)
t=1042 integrity floor 0.00
t=1042 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=38-322 A0.C1 Z0>Z3 10t | gather x1 CryoCrystal cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 16.1->18.4] | idle 250t in 5 spans (long: t=74-131,t=143-183,t=189-244,t=245-322) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=323-795 A0.C2 Z0>Z3 16t | gather x1 CryoCrystal cryo 5u | >Z0 23t | process x1 | deposit x1 power [P 4.1->6.2] | idle 438t in 5 spans (long: t=334-388,t=392-463,t=475-588,t=594-680,t=681-795) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=796-1042 A0.C3 Z0>Z2 24t | gather x1 GeothermalOre ore 5u | >Z0 ?t | idle 219t in 2 spans (long: t=805-902,t=906-1028) | turns: 3 dispatch, 2 observe, 0 clock, 0 fail
t=0-1042 A0 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 2, 'thermal': 1} mean_cycle=334t idle=907t (87.0% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 6, 'gather': 3, 'process': 2, 'deposit': 2}
t=48-338 A1.C1 Z0>Z4 23t | gather x1 CryoCrystal cryo 5u | >Z0 27t | process x1 | deposit x1 power [P 18.4->19.7] | idle 236t in 5 spans (long: t=69-94,t=98-142,t=164-197,t=203-260,t=261-338) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=339-819 A1.C2 Z0>Z4 33t | gather x1 CryoCrystal cryo 5u | >Z0 22t | process x1 | deposit x1 power [P 6.2->6.9] | idle 426t in 5 spans (long: t=360-406,t=410-486,t=508-609,t=615-712,t=713-819) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=820-1042 A1.C3 Z0>Z1 24t | gather x1 GeothermalOre ore | idle 96t in 1 spans (long: t=835-931) | turns: 2 dispatch, 2 observe, 0 clock, 0 fail
t=0-1042 A1 SUMMARY cycles=3 slots/trip={1: 3} lane_mix={'power': 2, 'thermal': 1} mean_cycle=331t idle=758t (72.7% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 5, 'gather': 3, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=18 p90=31 max=59 over 51 turns
t=844-1042 E.2 integrity 100.0->0.0 over 8 steps (declining)
t=844 E.3 thermal OFFLINE (buffer 0.00) | agents: A0 Z2 move:success, A1 Z1 move
t=844 E.4 n_offline 0->1
t=903 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z2 gather:started, A1 Z1 move
t=903 E.6 n_offline 1->2
t=1049 E.7 terminal_state -> terminal_loss
t=637-1042 TERMINAL SEGMENT (last 15 decision turns):
t=637 A0 observe() -> ok +27t [T 4.71 P 4.93 B 12.97]
t=657 A1 observe() -> ok +20t [T 4.23 P 4.14 B 12.75]
t=680 A0 deposit(slot=1,target=0) -> success +23t [T 3.66 P 6.20 B 12.48]
t=712 A1 deposit(slot=1,target=0) -> success +31t [T 2.89 P 6.94 B 12.13]
t=735 A0 observe() -> ok +22t [T 2.36 P 6.07 B 11.89]
t=756 A1 observe() -> ok +21t [T 1.86 P 5.24 B 11.65]
t=795 A0 move_to(target_zone=2) -> pending +39t [T 0.90 P 3.67 B 11.21]
t=819 A1 move_to(target_zone=1) -> pending +23t [T 0.32 P 2.72 B 10.95]
t=844 A0 observe() -> ok +24t [T 0.00 P 1.78 B 10.68]
t=870 A1 observe() -> ok +26t [T 0.00 P 0.76 B 10.40]
t=902 A0 gather(resource_type=GeothermalOre) -> started +32t [T 0.00 P 0.00 B 10.03]
t=931 A1 gather(resource_type=GeothermalOre) -> started +28t [T 0.00 P 0.00 B 9.71]
t=957 A0 observe() -> ok +25t [T 0.00 P 0.00 B 9.43]
t=993 A1 observe() -> ok +36t [T 0.00 P 0.00 B 9.04]
t=1028 A0 move_to(target_zone=0) -> pending +35t [T 0.00 P 0.00 B 8.64]
t=486-1042 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=486 A1 move_to(target_zone=0) -> pending +22t [T 8.31 P 10.83 B 14.62]
t=588 A0 process(input_slot=0,station=0) -> started +20t [T 5.86 P 6.82 B 13.50]
t=609 A1 process(input_slot=0,station=0) -> started +20t [T 5.36 P 5.99 B 13.27]
t=680 A0 deposit(slot=1,target=0) -> success +23t [T 3.66 P 6.20 B 12.48]
t=712 A1 deposit(slot=1,target=0) -> success +31t [T 2.89 P 6.94 B 12.13]
t=795 A0 move_to(target_zone=2) -> pending +39t [T 0.90 P 3.67 B 11.21]
t=819 A1 move_to(target_zone=1) -> pending +23t [T 0.32 P 2.72 B 10.95]
t=902 A0 gather(resource_type=GeothermalOre) -> started +32t [T 0.00 P 0.00 B 10.03]
t=931 A1 gather(resource_type=GeothermalOre) -> started +28t [T 0.00 P 0.00 B 9.71]
t=1028 A0 move_to(target_zone=0) -> pending +35t [T 0.00 P 0.00 B 8.64]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=7 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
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
t=37 R.2 A0 move_to (pinned, verbatim)
t=37 R.2 | Now I have the initial state. Both agents are at the outpost (zone 0) with full energy and empty inventories. All subsystems are online with buffers:
t=37 R.2 | - Thermal: 19.64/30 (draining at 0.024/tick)
t=37 R.2 | - Power: 24.41/30 (draining at 0.03936/tick) 
t=37 R.2 | - Biofilter: 19.83/30 (draining at 0.01104/tick)
t=37 R.2 | 
t=37 R.2 | Let me calculate the runway for each subsystem (buffer/drain rate):
t=37 R.2 | - Thermal: 19.64/0.024 ≈ 818 ticks
t=37 R.2 | - Power: 24.41/0.03936 ≈ 620 ticks  
t=37 R.2 | - Biofilter: 19.83/0.01104 ≈ 1796 ticks
t=37 R.2 | 
t=37 R.2 | Power has the shortest runway, so I should prioritize gathering CryoCrystal for FuelRod production. The closest CryoCrystal sources are:
t=37 R.2 | - Zone 2: GeothermalOre only
t=37 R.2 | - Zone 3: CryoCrystal (always accessible)
t=37 R.2 | - Zone 4: CryoCrystal (always accessible)
t=37 R.2 | - Zone 5: CryoCrystal (thaw >= 0.50, currently frozen)
t=37 R.2 | - Zone 6: GeothermalOre (thaw >= 0.50, currently frozen)
t=37 R.2 | 
t=37 R.2 | Zone 3 is the closest at 94.9 units from outpost via route R0. Let me send agent 0 to gather CryoCrystal from zone 3:
t=47 R.3 A1 move_to (first) | Agent 0 is now moving to zone 3 (on route R3).
t=60 R.4 A0 observe (flag, verbatim)
t=60 R.4 | I notice there's an issue - agent 1 is incorrectly on route 3 heading to zone 3 when I sent them to zone 4. Let me check the current state and correct this. Actually, looking more carefully, it seems the system auto-pathfinds and agent 1 is taking route 3 (Z0<->Z3) but wants to go to zone 4, which would require going through zone 3 first then taking route R4 (Z3<->Z4). This is actually correct pathfinding.
t=60 R.4 | 
t=60 R.4 | Let me wait for them to reach their destinations and then gather. Let me check agent 0's progress first:
t=70 R.5 A0 gather (class, verbatim)
t=70 R.5 | Great! Agent 0 has reached zone 3 and can gather CryoCrystal. Let me have them start gathering to fill their inventory:
t=81 R.6 A1 observe (flag, verbatim)
t=81 R.6 | Agent 0 has started gathering CryoCrystal (will take 3 ticks). Let me check agent 1's status - they should have reached zone 4 by now:
t=94 R.7 A1 gather (class, verbatim)
t=94 R.7 | Good! Agent 1 has reached zone 4 and can gather CryoCrystal. I notice that zone 3's thaw level shows as 0.6499999 (which seems like a display error - it should still be 0.0 based on the initial conditions and short time elapsed). Both agents are now in position to gather CryoCrystal.
t=94 R.7 | 
t=94 R.7 | Let me have agent 1 start gathering as well:
t=107 R.8 A0 observe (first) | Both agents are now gathering CryoCrystal (each will take 3 ticks).
t=117 R.9 A1 observe (first) | Excellent!
t=131 R.10 A0 move_to (class, verbatim)
t=131 R.10 | Perfect! Both agents have gathered CryoCrystal:
t=131 R.10 | - Agent 0: 5 CryoCrystal (quality 0.9) in zone 3
t=131 R.10 | - Agent 1: 5 CryoCrystal (quality 0.8) in zone 4
t=131 R.10 | 
t=131 R.10 | Now I need to have them return to the outpost (zone 0) to process these into FuelRods and deposit them to replenish the power subsystem. Let me send agent 0 back first:
t=142 R.11 A1 move_to (class, verbatim)
t=142 R.11 | Now let me send agent 1 back to the outpost as well:
t=157 R.12 A0 observe (first) | Both agents are now returning to the outpost.
t=170 R.13 A1 observe (first) | Great!
t=183 R.14 A0 process (class, verbatim)
t=183 R.14 | Perfect! Both agents have reached the outpost and have CryoCrystal ready to process. Now I'll have them process their CryoCrystal into FuelRods. Let me start with agent 0 processing their CryoCrystal from slot 0:
t=197 R.15 A1 process (class, verbatim)
t=197 R.15 | Now let me have agent 1 process their CryoCrystal as well:
t=211 R.16 A0 observe (first) | Both agents are now processing their CryoCrystal into FuelRods (each will take 5 ticks).
t=226 R.17 A1 observe (first) | Excellent!
t=244 R.18 A0 deposit (class, verbatim)
t=244 R.18 | Perfect! Agent 1 has also finished processing and produced 2 FuelRods (from 5 CryoCrystal with quality 0.8 and yield 0.6: 5 * 0.8 * 0.6 = 2.4 → rounds to 2).
t=244 R.18 | 
t=244 R.18 | Now I need to have both agents deposit their FuelRods to replenish the power subsystem. Let me start with agent 0 depositing their FuelRods from slot 1:
t=260 R.19 A1 deposit (class, verbatim)
t=260 R.19 | Great! Agent 0 has deposited 3 FuelRods, increasing the power buffer from ~16.70 to ~18.36. Now let me have agent 1 deposit their 2 FuelRods:
t=276 R.20 A0 observe (first) | Excellent!
t=295 R.21 A1 observe (first) | Let me check the current state to see our progress.
t=322 R.22 A0 move_to (class, verbatim)
t=322 R.22 | Looking at the current state from both observations:
t=322 R.22 | - Thermal: ~13.10/30 (declining steadily)
t=322 R.22 | - Power: ~18.76/30 (recovered from initial ~24.41, but still below starting)
t=322 R.22 | - Biofilter: ~16.85/30 (declining steadily)
t=322 R.22 | 
t=322 R.22 | All three subsystems are declining over time, with power being the focus of our recent efforts. Let me calculate the current run rates:
t=322 R.22 | - Thermal drain: ~0.024/tick → 13.10/0.024 ≈ 546 ticks remaining
t=322 R.22 | - Power drain: ~0.03936/tick → 18.76/0.03936 ≈ 477 ticks remaining  
t=322 R.22 | - Biofilter drain: ~0.01104/tick → 16.85/0.01104 ≈ 1526 ticks remaining
t=322 R.22 | 
t=322 R.22 | Power still has the shortest runway, so I should continue focusing on CryoCrystal gathering for FuelRod production. However, I should also start thinking about balancing - thermal is declining faster than biofilter.
t=322 R.22 | 
t=322 R.22 | Let me send both agents out again to gather more CryoCrystal. I'll send agent 0 to zone 3 and agent 1 to zone 4 again:
t=338 R.23 A1 move_to (class, verbatim)
t=338 R.23 | Now let me send agent 1 to zone 4:
t=355 R.24 A0 observe (first) | Both agents are now en route to their respective zones.
t=372 R.25 A1 observe (first) | Agent 0 has arrived at zone 3.
t=388 R.26 A0 gather (class, verbatim)
t=388 R.26 | Both agents have arrived at their destinations. Now let me have them gather CryoCrystal. Starting with agent 0:
t=406 R.27 A1 gather (class, verbatim)
t=406 R.27 | Now let me have agent 1 gather CryoCrystal as well:
t=424 R.28 A0 observe (first) | Both agents are now gathering CryoCrystal (each will take 3 ticks).
t=442 R.29 A1 observe (first) | Agent 0 has finished gathering and has 5 CryoCrystal (quality 0.9).
t=463 R.30 A0 move_to (class, verbatim)
t=463 R.30 | Perfect! Both agents have gathered CryoCrystal again:
t=463 R.30 | - Agent 0: 5 CryoCrystal (quality 0.9) in zone 3
t=463 R.30 | - Agent 1: 5 CryoCrystal (quality 0.8) in zone 4
t=463 R.30 | 
t=463 R.30 | Now I need to have them return to the outpost to process and deposit. Let me send agent 0 back first:
t=486 R.31 A1 move_to (class, verbatim)
t=486 R.31 | Now let me send agent 1 back to the outpost:
t=509 R.32 A0 observe (first) | Both agents are now returning to the outpost.
t=568 R.33 A1 observe (first) | Agent 0 has arrived at the outpost with CryoCrystal.
t=588 R.34 A0 process (class, verbatim)
t=588 R.34 | Both agents have arrived at the outpost with CryoCrystal. Now let me have them process their CryoCrystal into FuelRods. Starting with agent 0:
t=609 R.35 A1 process (class, verbatim)
t=609 R.35 | Now let me have agent 1 process their CryoCrystal:
t=637 R.36 A0 observe (pinned, verbatim)
t=637 R.36 | Both agents are now processing their CryoCrystal into FuelRods (each will take 5 ticks). Let me wait for the processing to complete and then check the results:
t=657 R.37 A1 observe (pinned, verbatim)
t=657 R.37 | Agent 0 has finished processing and produced 3 FuelRods. Let me check agent 1's result:
t=680 R.38 A0 deposit (pinned, verbatim)
t=680 R.38 | Agent 1 has also finished processing and produced 2 FuelRods. Now I need to have both agents deposit their FuelRods to replenish the critically low power subsystem. Let me start with agent 0 depositing their 3 FuelRods:
t=712 R.39 A1 deposit (pinned, verbatim)
t=712 R.39 | Agent 0 has deposited 3 FuelRods, increasing the power buffer from ~4.93 to ~6.20. Now let me have agent 1 deposit their 2 FuelRods:
t=735 R.40 A0 observe (pinned, verbatim)
t=735 R.40 | Agent 1 has deposited 2 FuelRods, increasing the power buffer from ~6.20 to ~6.94. Let me check the current status to see how we're doing:
t=756 R.41 A1 observe (pinned, verbatim)
t=756 R.41 | Let me check agent 1's status as well to get the current state:
t=795 R.42 A0 move_to (pinned, verbatim)
t=795 R.42 | Looking at the current state from both observations:
t=795 R.42 | - Thermal: ~2.11/30 (critical - very low)
t=795 R.42 | - Power: ~5.66/30 (critical - very low, just recovered from critical)
t=795 R.42 | - Biofilter: ~11.77/30 (low but stable)
t=795 R.42 | 
t=795 R.42 | All three subsystems are now in critical or low states. Thermal is critically low at ~2.11, power just recovered to ~5.66 from critical, and biofilter is declining but still OK at ~11.77.
t=795 R.42 | 
t=795 R.42 | Let me calculate the current run rates:
t=795 R.42 | - Thermal drain: ~0.024/tick → 2.11/0.024 ≈ 88 ticks remaining (CRITICAL)
t=795 R.42 | - Power drain: ~0.03936/tick → 5.66/0.03936 ≈ 144 ticks remaining (CRITICAL)  
t=795 R.42 | - Biofilter drain: ~0.01104/tick → 11.77/0.01104 ≈ 1066 ticks remaining
t=795 R.42 | 
t=795 R.42 | Thermal now has the shortest runway and is in critical status. I need to shift focus to gathering GeothermalOre for HeatCell production to save the thermal subsystem. The closest GeothermalOre sources are:
t=795 R.42 | - Zone 1: GeothermalOre (always accessible)
t=795 R.42 | - Zone 2: GeothermalOre (always accessible) 
t=795 R.42 | - Zone 6: GeothermalOre (thaw >= 0.50, currently frozen)
t=795 R.42 | 
t=795 R.42 | Zone 2 is the closest at 80.0 units from outpost via route R1. Let me send both agents to gather GeothermalOre. Starting with agent 0 to zone 2:
t=819 R.43 A1 move_to (pinned, verbatim)
t=819 R.43 | Now let me send agent 1 to zone 1 to gather GeothermalOre as well:
t=844 R.44 A0 observe (pinned, verbatim)
t=844 R.44 | Both agents are now en route to gather GeothermalOre. Let me wait for them to arrive and then gather. Let me check agent 0's arrival at zone 2 first:
t=870 R.45 A1 observe (pinned, verbatim)
t=870 R.45 | Agent 0 has arrived at zone 2 and can see the GeothermalOre node. Importantly, I notice that the thermal buffer has reached 0.0, making the thermal subsystem OFFLINE (health is 99.45 but buffer is 0). This triggers the offline effect: energy regen at 25%. Let me check agent 1's arrival at zone 1:
t=902 R.46 A0 gather (pinned, verbatim)
t=902 R.46 | Both agents have arrived at their destinations:
t=902 R.46 | - Agent 0 at zone 2: Thermal subsystem is OFFLINE (buffer 0.0, health 99.45), power is critical (buffer 1.78), biofilter low (10.68)
t=902 R.46 | - Agent 1 at zone 1: Thermal subsystem is OFFLINE (buffer 0.0, health 98.15), power is critical (buffer 0.76), biofilter low (10.40)
t=902 R.46 | 
t=902 R.46 | Both thermal and power subsystems are now offline (buffers at 0), which explains the integrity dropping to ~96.37 (from 100) due to the quadratic drain: 0.15 * 2^2 = 0.60 per tick.
t=902 R.46 | 
t=902 R.46 | Now I need to gather GeothermalOre to produce HeatCells and restore the thermal subsystem. Let me have both agents gather GeothermalOre. Starting with agent 0 at zone 2:
t=931 R.47 A1 gather (pinned, verbatim)
t=931 R.47 | I notice that while agent 0 was gathering, the power buffer dropped to 0.0 as well (making both thermal and power offline), which increased the integrity drain to 0.60 per tick (0.15 * 2^2). Now let me have agent 1 gather GeothermalOre from zone 1:
t=957 R.48 A0 observe (pinned, verbatim)
t=957 R.48 | Both agents are now gathering GeothermalOre (each will take 3 ticks). Let me wait for them to finish gathering and then check their results:
t=993 R.49 A1 observe (pinned, verbatim)
t=993 R.49 | Agent 0 has finished gathering and has 5 GeothermalOre (quality 0.5). Let me check agent 1's result:
t=1028 R.50 A0 move_to (pinned, verbatim)
t=1028 R.50 | Perfect! Both agents have gathered GeothermalOre:
t=1028 R.50 | - Agent 0: 5 GeothermalOre (quality 0.5) in zone 2
t=1028 R.50 | - Agent 1: 5 GeothermalOre (quality 0.7) in zone 1
t=1028 R.50 | 
t=1028 R.50 | The integrity has dropped significantly to ~39.36 due to both thermal and power being offline (0.60 per tick drain). Now I need to have both agents return to the outpost to process the GeothermalOre into HeatCells and restore the thermal subsystem. Let me send agent 0 back first:

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=15 A1 observe() -> ok +6t [T 19.64 P 24.41 B 19.83]
t=37 A0 move_to(target_zone=3) -> pending +22t [T 19.09 P 23.50 B 19.58]
t=47 A1 move_to(target_zone=4) -> pending +9t [T 18.85 P 23.11 B 19.47]
t=60 A0 observe() -> ok +12t [T 18.56 P 22.64 B 19.34]
t=70 A0 gather(resource_type=CryoCrystal) -> started +10t [T 18.30 P 22.21 B 19.22]
t=81 A1 observe() -> ok +10t [T 18.06 P 21.81 B 19.11]
t=94 A1 gather(resource_type=CryoCrystal) -> started +13t [T 17.72 P 21.26 B 18.95]
t=107 A0 observe() -> ok +12t [T 17.43 P 20.79 B 18.82]
t=117 A1 observe() -> ok +10t [T 17.19 P 20.39 B 18.71]
t=131 A0 move_to(target_zone=0) -> pending +14t [T 16.83 P 19.80 B 18.54]
t=142 A1 move_to(target_zone=0) -> pending +10t [T 16.57 P 19.37 B 18.42]
t=157 A0 observe() -> ok +14t [T 16.23 P 18.82 B 18.27]
t=170 A1 observe() -> ok +13t [T 15.92 P 18.31 B 18.12]
t=183 A0 process(input_slot=0,station=0) -> started +13t [T 15.58 P 17.76 B 17.97]
t=197 A1 process(input_slot=0,station=0) -> started +13t [T 15.25 P 17.21 B 17.81]
t=211 A0 observe() -> ok +13t [T 14.94 P 16.70 B 17.67]
t=226 A1 observe() -> ok +15t [T 14.58 P 16.10 B 17.51]
t=244 A0 deposit(slot=1,target=0) -> success +18t [T 14.12 P 18.36 B 17.30]
t=260 A1 deposit(slot=1,target=0) -> success +15t [T 13.74 P 19.73 B 17.12]
t=276 A0 observe() -> ok +15t [T 13.38 P 19.14 B 16.95]
t=295 A1 observe() -> ok +19t [T 12.92 P 18.39 B 16.74]
t=322 A0 move_to(target_zone=3) -> pending +27t [T 12.25 P 17.29 B 16.43]
t=338 A1 move_to(target_zone=4) -> pending +15t [T 11.86 P 16.66 B 16.26]
t=355 A0 observe() -> ok +16t [T 11.48 P 16.03 B 16.08]
t=372 A1 observe() -> ok +17t [T 11.07 P 15.36 B 15.89]
t=388 A0 gather(resource_type=CryoCrystal) -> started +16t [T 10.66 P 14.69 B 15.71]
t=406 A1 gather(resource_type=CryoCrystal) -> started +17t [T 10.23 P 13.98 B 15.51]
t=424 A0 observe() -> ok +17t [T 9.82 P 13.31 B 15.32]
t=442 A1 observe() -> ok +18t [T 9.39 P 12.60 B 15.12]
t=463 A0 move_to(target_zone=0) -> pending +21t [T 8.86 P 11.74 B 14.88]
t=486 A1 move_to(target_zone=0) -> pending +22t [T 8.31 P 10.83 B 14.62]
t=509 A0 observe() -> ok +22t [T 7.78 P 9.97 B 14.38]
t=568 A1 observe() -> ok +59t [T 6.37 P 7.64 B 13.73]
t=588 A0 process(input_slot=0,station=0) -> started +20t [T 5.86 P 6.82 B 13.50]
t=609 A1 process(input_slot=0,station=0) -> started +20t [T 5.36 P 5.99 B 13.27]
t=637 A0 observe() -> ok +27t [T 4.71 P 4.93 B 12.97]
t=657 A1 observe() -> ok +20t [T 4.23 P 4.14 B 12.75]
t=680 A0 deposit(slot=1,target=0) -> success +23t [T 3.66 P 6.20 B 12.48]
t=712 A1 deposit(slot=1,target=0) -> success +31t [T 2.89 P 6.94 B 12.13]
t=735 A0 observe() -> ok +22t [T 2.36 P 6.07 B 11.89]
t=756 A1 observe() -> ok +21t [T 1.86 P 5.24 B 11.65]
t=795 A0 move_to(target_zone=2) -> pending +39t [T 0.90 P 3.67 B 11.21]
t=819 A1 move_to(target_zone=1) -> pending +23t [T 0.32 P 2.72 B 10.95]
t=844 A0 observe() -> ok +24t [T 0.00 P 1.78 B 10.68]
t=870 A1 observe() -> ok +26t [T 0.00 P 0.76 B 10.40]
t=902 A0 gather(resource_type=GeothermalOre) -> started +32t [T 0.00 P 0.00 B 10.03]
t=931 A1 gather(resource_type=GeothermalOre) -> started +28t [T 0.00 P 0.00 B 9.71]
t=957 A0 observe() -> ok +25t [T 0.00 P 0.00 B 9.43]
t=993 A1 observe() -> ok +36t [T 0.00 P 0.00 B 9.04]
t=1028 A0 move_to(target_zone=0) -> pending +35t [T 0.00 P 0.00 B 8.64]
