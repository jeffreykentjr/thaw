## H. HEADER
t=0-1137 unit_id=seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/s211_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=211
t=0-1137 outcome=loss survival=1137/3500 realized_gap=35.14 cv=0.60 turns: decision=55 dispatch=30 dispatch_all=30 observe=25 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1137 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=6/6/6/6 cost_usd=0.417 censored=False infra_excluded=False
t=0-1137 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1137 digest_version=1.1 est_tokens=5444 compressed=none warnings=0

## M. BUFFER MILESTONES
t=10 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=339 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=694 20% T=3.3/30 P=12.7/30 B=12.3/30 I=100.0
t=1025 30% T=0.0/30(OFF) P=0.0/30(OFF) B=8.7/30 I=67.0
t=545 thermal first < 25% of max (6.92/30)
t=730 thermal first < 10% of max (2.48/30)
t=457 power first < 25% of max (7.01/30)
t=944 power first < 10% of max (2.84/30)
t=1137 biofilter first < 25% of max (7.40/30)
t=857-1137 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:success, A1 Z1 gather
t=1025-1137 power OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z1 gather
t=857 integrity first < 100 (96.38)
t=1137 integrity floor 0.00
t=1137 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=37-729 A0.C1 Z0>Z3 28t | gather x3 CryoCrystalx3 cryo 15u | >Z0 16t | process x3 | deposit x3 power [P 3.5->11.7] | idle 636t in 11 spans (long: t=48-90,t=94-138,t=142-190,t=194-254,t=266-321,t=327-398,t=404-479,t=485-573,t=574-619,t=620-667,t=668-729) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=730-1137 A0.C2 Z0>Z1 23t | gather x3 GeothermalOrex3 ore | idle 271t in 3 spans (long: t=745-805,t=809-918,t=922-1024) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1137 A0 SUMMARY cycles=2 slots/trip={3: 2} lane_mix={'power': 3, 'thermal': 3} mean_cycle=550t idle=907t (79.8% of survival; threshold 3t of loop 50t) turns={'observe': 12, 'move_to': 3, 'gather': 6, 'process': 3, 'deposit': 3}
t=46-752 A1.C1 Z0>Z4 30t | gather x3 CryoCrystalx3 cryo 15u | >Z0 33t | process x3 | deposit x3 power [P 5.4->12.7] | idle 630t in 11 spans (long: t=67-101,t=105-150,t=154-207,t=211-270,t=292-338,t=344-416,t=422-499,t=505-595,t=596-642,t=643-693,t=694-752) | turns: 11 dispatch, 8 observe, 0 clock, 0 fail
t=753-1137 A1.C2 Z0>Z1 26t | gather x3 GeothermalOrex3 ore | idle 279t in 3 spans (long: t=768-830,t=834-943,t=947-1055) | turns: 4 dispatch, 4 observe, 0 clock, 0 fail
t=0-1137 A1 SUMMARY cycles=2 slots/trip={3: 2} lane_mix={'power': 3, 'thermal': 3} mean_cycle=545t idle=909t (79.9% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 3, 'gather': 6, 'process': 3, 'deposit': 3}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=20 p90=28 max=35 over 55 turns
t=0 E.2 STALE-basis dispatches: 1/30 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=75 max=75 ticks). Per-dispatch flags are in the step list.
t=857-1137 E.3 integrity 100.0->0.0 over 11 steps (declining)
t=857 E.4 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:success, A1 Z1 gather
t=857 E.5 n_offline 0->1
t=1025 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z1 gather
t=1025 E.7 n_offline 1->2
t=1141 E.8 terminal_state -> terminal_loss
t=729-1137 TERMINAL SEGMENT (last 15 decision turns):
t=729 A0 move_to(target_zone=1) -> pending +35t [T 2.48 P 11.27 B 11.94]
t=752 A1 move_to(target_zone=1) -> pending +22t [T 1.93 P 10.36 B 11.69]
t=779 A1 observe() -> ok +26t [T 1.30 P 9.34 B 11.40]
t=805 A0 gather(resource_type=GeothermalOre) -> started +26t STALE(arrival_bet,age=75) [T 0.66 P 8.28 B 11.10]
t=830 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.06 P 7.29 B 10.83]
t=857 A0 observe() -> ok +26t [T 0.00 P 6.27 B 10.54]
t=888 A1 observe() -> ok +31t [T 0.00 P 5.05 B 10.20]
t=918 A0 gather(resource_type=GeothermalOre) -> started +30t [T 0.00 P 3.83 B 9.85]
t=943 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.00 P 2.84 B 9.58]
t=970 A0 observe() -> ok +26t [T 0.00 P 1.82 B 9.29]
t=995 A1 observe() -> ok +25t [T 0.00 P 0.84 B 9.02]
t=1024 A0 gather(resource_type=GeothermalOre) -> started +29t [T 0.00 P 0.00 B 8.68]
t=1055 A1 gather(resource_type=GeothermalOre) -> started +30t [T 0.00 P 0.00 B 8.34]
t=1083 A0 observe() -> ok +27t [T 0.00 P 0.00 B 8.04]
t=1111 A1 observe() -> ok +28t [T 0.00 P 0.00 B 7.73]
t=667-1137 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=667 A0 deposit(slot=3,target=0) -> success +24t [T 3.97 P 11.71 B 12.63]
t=693 A1 deposit(slot=3,target=0) -> success +25t [T 3.34 P 12.68 B 12.34]
t=729 A0 move_to(target_zone=1) -> pending +35t [T 2.48 P 11.27 B 11.94]
t=752 A1 move_to(target_zone=1) -> pending +22t [T 1.93 P 10.36 B 11.69]
t=805 A0 gather(resource_type=GeothermalOre) -> started +26t STALE(arrival_bet,age=75) [T 0.66 P 8.28 B 11.10]
t=830 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.06 P 7.29 B 10.83]
t=918 A0 gather(resource_type=GeothermalOre) -> started +30t [T 0.00 P 3.83 B 9.85]
t=943 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.00 P 2.84 B 9.58]
t=1024 A0 gather(resource_type=GeothermalOre) -> started +29t [T 0.00 P 0.00 B 8.68]
t=1055 A1 gather(resource_type=GeothermalOre) -> started +30t [T 0.00 P 0.00 B 8.34]

## C. CONTROLLER TURN USE
t=0-350 dispatch=12 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:6
t=350-700 dispatch=10 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=7 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=1050-1400 dispatch=1 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=10-16 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=10 R.0 A0 observe (pinned, verbatim)
t=10 R.0 | I'll start by observing both agents to get the current state, then begin gathering resources to keep the outpost alive.
t=16 R.1 A1 observe (pinned, verbatim)
t=16 R.1 | Now let me observe agent 1 to get the full team status:
t=36 R.2 A0 move_to (pinned, verbatim)
t=36 R.2 | Now I have the full picture. Both agents are at the outpost (Zone 0) with full energy and empty inventories. All subsystems are online but their buffers are slowly draining:
t=36 R.2 | - Thermal: 19.62/30 (draining at 0.024/tick)
t=36 R.2 | - Power: 24.37/30 (draining at 0.03936/tick) 
t=36 R.2 | - Biofilter: 19.82/30 (draining at 0.01104/tick)
t=36 R.2 | 
t=36 R.2 | Let me calculate the runway for each subsystem (buffer/drain rate):
t=36 R.2 | - Thermal: 19.62/0.024 ≈ 817 ticks
t=36 R.2 | - Power: 24.37/0.03936 ≈ 619 ticks  
t=36 R.2 | - Biofilter: 19.82/0.01104 ≈ 1795 ticks
t=36 R.2 | 
t=36 R.2 | Power has the shortest runway, so I should prioritize gathering CryoCrystal to make FuelRods for the power subsystem. CryoCrystal is available in Zones 3 and 4 (both accessible now since thaw=0.0 and they don't have thaw gates).
t=36 R.2 | 
t=36 R.2 | I'll send agent 0 to Zone 3 to gather CryoCrystal, and agent 1 to Zone 4 to gather CryoCrystal as well for parallel processing. Let me start with agent 0 moving to Zone 3:
t=45 R.3 A1 move_to (first) | Agent 0 is now on route to Zone 3.
t=65 R.4 A0 observe (flag, verbatim)
t=65 R.4 | I notice there's an issue - agent 1 seems to have taken route 3 (which goes to Zone 3) instead of going to Zone 4. Let me check the routes from the initial prompt:
t=65 R.4 | - R0: Z0<->Z1 len=134.2
t=65 R.4 | - R1: Z0<->Z2 len=80.0  
t=65 R.4 | - R2: Z1<->Z2 len=72.1
t=65 R.4 | - R3: Z0<->Z3 len=94.9
t=65 R.4 | - R4: Z3<->Z4 len=90.0
t=65 R.4 | - R5: Z0<->Z5 len=90.0
t=65 R.4 | - R6: Z5<->Z6 len=86.0
t=65 R.4 | 
t=65 R.4 | So to get to Zone 4, I need to go through Zone 3 first (route R3 to Z3, then R4 to Z4). Agent 1 is currently on route R3 heading to Zone 3, but with commanded_target_zone set to 4, so it should continue to Zone 4 after reaching Zone 3.
t=65 R.4 | 
t=65 R.4 | Let me wait a bit more for them to reach their destinations, then have them gather CryoCrystal. Let me check agent 0's progress first:
t=76 R.5 A1 observe (first) | Great!
t=90 R.6 A0 gather (class, verbatim)
t=90 R.6 | Perfect! Both agents have reached their destinations:
t=90 R.6 | - Agent 0 is in Zone 3 and can gather CryoCrystal from node_id 10 (quality 0.9)
t=90 R.6 | - Agent 1 is in Zone 4 and can gather CryoCrystal from node_id 11 (quality 0.8)
t=90 R.6 | 
t=90 R.6 | Now I'll have both agents gather CryoCrystal to fill their inventories, then process and deposit to refill the power subsystem buffers. Let me start with agent 0 gathering:
t=101 R.7 A1 gather (class, verbatim)
t=101 R.7 | Now let me have agent 1 gather CryoCrystal as well:
t=116 R.8 A0 observe (first) | Good, both gathers have started.
t=126 R.9 A1 observe (first) | Agent 0 has completed its first gather and got 5 CryoCrystal with quality 0.9 in slot 0.
t=138 R.10 A0 gather (first) | Both agents have gathered 5 CryoCrystal each.
t=150 R.11 A1 gather (first) | Now agent 1 gather again:
t=164 R.12 A0 observe (first) | Let me wait for these gathers to complete, then have them gather a third time to fill up to 3 slots each before retur...
t=176 R.13 A1 observe (first) | Agent 0 now has 2 slots filled with CryoCrystal (5 units each, quality 0.9).
t=190 R.14 A0 gather (first) | Both agents now have 2 slots filled with CryoCrystal.
t=207 R.15 A1 gather (first) | Now agent 1 gather:
t=222 R.16 A0 observe (first) | Let me wait for these gathers to complete, then check their inventories before having them return to process.
t=236 R.17 A1 observe (first) | Agent 0 now has 3 slots filled with CryoCrystal (5 units each, quality 0.9).
t=254 R.18 A0 move_to (class, verbatim)
t=254 R.18 | Perfect! Both agents now have 3 slots filled with CryoCrystal:
t=254 R.18 | - Agent 0: 3 slots × 5 units each = 15 CryoCrystal at quality 0.9
t=254 R.18 | - Agent 1: 3 slots × 5 units each = 15 CryoCrystal at quality 0.8
t=254 R.18 | 
t=254 R.18 | Now I'll have them return to the outpost (Zone 0) to process and deposit. Let me start with agent 0 moving back to Zone 0:
t=270 R.19 A1 move_to (class, verbatim)
t=270 R.19 | Now let me have agent 1 return to Zone 0 as well:
t=288 R.20 A0 observe (first) | Agent 1 is taking route 4 (Z3<->Z4) heading to Zone 3 first, then will need to go to Zone 0.
t=304 R.21 A1 observe (first) | Great!
t=321 R.22 A0 process (class, verbatim)
t=321 R.22 | Perfect! Both agents have reached the outpost and are ready to process. Now I'll have them process their CryoCrystal into FuelRods. Let me start with agent 0 processing slot 0:
t=338 R.23 A1 process (class, verbatim)
t=338 R.23 | Now let me have agent 1 process slot 0:
t=355 R.24 A0 observe (first) | Both agents have started processing.
t=376 R.25 A1 observe (first) | Excellent!
t=398 R.26 A0 process (first) | Great!
t=416 R.27 A1 process (first) | Now agent 1 process slot 1:
t=437 R.28 A0 observe (first) | Let me wait for these to complete, then process the third slots.
t=457 R.29 A1 observe (first) | Agent 0 has completed processing slot 1 and produced another 3 FuelRod.
t=479 R.30 A0 process (first) | Agent 1 has completed processing slot 1 and produced 2 FuelRod.
t=499 R.31 A1 process (first) | Now agent 1 process slot 2:
t=520 R.32 A0 observe (first) | I notice that the power buffer is getting quite low (5.32/30) and is now showing "critical" status.
t=545 R.33 A1 observe (first) | Agent 0 has completed processing slot 2 and produced 3 more FuelRod.
t=573 R.34 A0 deposit (class, verbatim)
t=573 R.34 | Agent 1 has completed processing slot 2 and produced 2 more FuelRod. Now it has:
t=573 R.34 | - Slot 0: 2 FuelRod (quality 0.8)
t=573 R.34 | - Slot 1: 2 FuelRod (quality 0.8)
t=573 R.34 | - Slot 2: empty
t=573 R.34 | - Slot 3: 2 FuelRod (quality 0.8)
t=573 R.34 | 
t=573 R.34 | The power buffer is critically low at 3.55/30. Now I'll have both agents deposit their FuelRods to refill the power buffer. Let me start with agent 0 depositing slot 0:
t=595 R.35 A1 deposit (class, verbatim)
t=595 R.35 | Good! Agent 0 deposited 3 FuelRod, increasing the power buffer from 3.55 to 5.41. Now let me have agent 1 deposit slot 0:
t=619 R.36 A0 deposit (first) | Great!
t=642 R.37 A1 deposit (first) | Agent 0 deposited 3 more FuelRod, increasing power from 6.54 to 8.60.
t=667 R.38 A0 deposit (first) | Agent 1 deposited 2 more FuelRod, increasing power from 8.60 to 9.69.
t=693 R.39 A1 deposit (first) | Agent 0 deposited 3 more FuelRod, increasing power from 9.69 to 11.71.
t=729 R.40 A0 move_to (pinned, verbatim)
t=729 R.40 | Agent 1 deposited 2 more FuelRod, increasing power from 11.71 to 12.68. Thermal is now critical at 3.34/30. 
t=729 R.40 | 
t=729 R.40 | Let me check the current status:
t=729 R.40 | - Thermal: 3.34/30 (critical) - draining at 0.024/tick
t=729 R.40 | - Power: 12.68/30 (low) - draining at 0.03936/tick  
t=729 R.40 | - Biofilter: 12.34/30 (low) - draining at 0.01104/tick
t=729 R.40 | 
t=729 R.40 | Let me calculate the current runways:
t=729 R.40 | - Thermal: 3.34/0.024 ≈ 139 ticks
t=729 R.40 | - Power: 12.68/0.03936 ≈ 322 ticks
t=729 R.40 | - Biofilter: 12.34/0.01104 ≈ 1118 ticks
t=729 R.40 | 
t=729 R.40 | Thermal now has the shortest runway and is in critical status. I should shift focus to gathering GeothermalOre to make HeatCells for the thermal subsystem. GeothermalOre is available in Zones 1, 2, and 6 (Zone 6 requires thaw>=0.50, so not yet accessible).
t=729 R.40 | 
t=729 R.40 | Let me send both agents to Zone 1 to gather GeothermalOre. Agent 0 move to Zone 1:
t=752 R.41 A1 move_to (pinned, verbatim)
t=752 R.41 | Now let me send agent 1 to Zone 1 as well:
t=779 R.42 A1 observe (pinned, verbatim)
t=779 R.42 | Both agents are currently in the outpost zone (Zone 0) with nohup python3 -u /app/agent.py > /app/logs/agent.log 2>&1 & sleep 3
t=779 R.42 | [1] 15
t=779 R.42 | Agent 0 is now in Zone 1 and can gather GeothermalOre. Let me check agent 1's progress:
t=805 R.43 A0 gather (pinned, verbatim)
t=805 R.43 | Perfect! Both agents have reached Zone 1 and can gather GeothermalOre from node_id 7 (quality 0.7) or XenofloraSample from node_id 8 (quality 0.7). Since we need to focus on thermal subsystem which is critical, I'll have them gather GeothermalOre to make HeatCells.
t=805 R.43 | 
t=805 R.43 | Let me start with agent 0 gathering GeothermalOre:
t=830 R.44 A1 gather (pinned, verbatim)
t=830 R.44 | Now let me have agent 1 gather GeothermalOre as well:
t=857 R.45 A0 observe (pinned, verbatim)
t=857 R.45 | I notice that the thermal buffer is now at 0.055892337 - essentially empty, which means the thermal subsystem is now offline. This triggers the offline effect: "regen at 25%" which means energy regeneration is reduced to 25% of normal.
t=857 R.45 | 
t=857 R.45 | Let me wait for these gathers to complete, then have the agents gather more to fill their inventories before returning to process. Let me check agent 0's progress:
t=888 R.46 A1 observe (pinned, verbatim)
t=888 R.46 | Agent 0 has completed gathering and got 5 GeothermalOre with quality 0.7 in slot 0. I can see that:
t=888 R.46 | - Thermal buffer: 0.0/30 (offline, health: 98.80/100) 
t=888 R.46 | - Power buffer: 6.27/30 (low)
t=888 R.46 | - Biofilter buffer: 10.54/30 (low)
t=888 R.46 | - Integrity: 96.38/100 (dropped due to thermal being offline)
t=888 R.46 | - n_offline: 1 (thermal subsystem)
t=888 R.46 | - Energy regen is now at 25% due to thermal offline
t=888 R.46 | 
t=888 R.46 | Let me check agent 1's progress:
t=918 R.47 A0 gather (pinned, verbatim)
t=918 R.47 | Agent 1 has also completed gathering and got 5 GeothermalOre with quality 0.7 in slot 0. Now I notice that the power buffer has dropped to 5.05/30 and is showing "critical" status, while thermal is at 0.0/30 and offline (health 97.25/100). 
t=918 R.47 | 
t=918 R.47 | Both thermal and power are now offline (n_offline=2), which explains why integrity is dropping faster (0.15 * 2^2 = 0.60 per tick minimum drain).
t=918 R.47 | 
t=918 R.47 | Let me have both agents gather more GeothermalOre to fill their inventories before returning to process. Agent 0 gather again:
t=943 R.48 A1 gather (pinned, verbatim)
t=943 R.48 | Now agent 1 gather again:
t=970 R.49 A0 observe (pinned, verbatim)
t=970 R.49 | Let me wait for these gathers to complete, then have them gather a third time to fill up to 2 slots each before returning to process. Let me check agent 0's progress:
t=995 R.50 A1 observe (pinned, verbatim)
t=995 R.50 | Agent 0 now has 2 slots filled with GeothermalOre (5 units each, quality 0.7). Let me check agent 1:
t=1024 R.51 A0 gather (pinned, verbatim)
t=1024 R.51 | Agent 1 also has 2 slots filled with GeothermalOre. Now let me have them gather one more time to fill a third slot before returning to process. Agent 0 gather:
t=1055 R.52 A1 gather (pinned, verbatim)
t=1055 R.52 | I notice that the power buffer has now reached 0.0/30 and is offline (health: 99.55/100). This means we now have 2 subsystems offline (thermal and power), which explains why the integrity drain increased to 0.60 per tick (0.15 * 2^2 = 0.60) and the power_recovery_window is now true.
t=1055 R.52 | 
t=1055 R.52 | Let me have agent 1 gather the third slot:
t=1083 R.53 A0 observe (pinned, verbatim)
t=1083 R.53 | Let me wait for these gathers to complete, then check their inventories before having them return to process. Let me check agent 0's progress:
t=1111 R.54 A1 observe (pinned, verbatim)
t=1111 R.54 | Agent 0 now has 3 slots filled with GeothermalOre (5 units each, quality 0.7). Let me check agent 1:

## X. STEP LIST
t=10 A0 observe() -> ok +9t [T 19.76 P 24.61 B 19.89]
t=16 A1 observe() -> ok +6t [T 19.62 P 24.37 B 19.82]
t=36 A0 move_to(target_zone=3) -> pending +20t [T 19.11 P 23.54 B 19.59]
t=45 A1 move_to(target_zone=4) -> pending +8t [T 18.90 P 23.19 B 19.49]
t=65 A0 observe() -> ok +19t [T 18.44 P 22.44 B 19.28]
t=76 A1 observe() -> ok +11t [T 18.18 P 22.01 B 19.16]
t=90 A0 gather(resource_type=CryoCrystal) -> started +14t [T 17.82 P 21.42 B 19.00]
t=101 A1 gather(resource_type=CryoCrystal) -> started +10t [T 17.55 P 20.99 B 18.87]
t=116 A0 observe() -> ok +14t [T 17.22 P 20.43 B 18.72]
t=126 A1 observe() -> ok +10t [T 16.98 P 20.04 B 18.61]
t=138 A0 gather(resource_type=CryoCrystal) -> started +12t [T 16.66 P 19.53 B 18.47]
t=150 A1 gather(resource_type=CryoCrystal) -> started +11t [T 16.38 P 19.06 B 18.33]
t=164 A0 observe() -> ok +13t [T 16.06 P 18.54 B 18.19]
t=176 A1 observe() -> ok +12t [T 15.78 P 18.07 B 18.06]
t=190 A0 gather(resource_type=CryoCrystal) -> started +14t [T 15.42 P 17.48 B 17.89]
t=207 A1 gather(resource_type=CryoCrystal) -> started +16t [T 15.01 P 16.81 B 17.70]
t=222 A0 observe() -> ok +14t [T 14.67 P 16.26 B 17.55]
t=236 A1 observe() -> ok +14t [T 14.34 P 15.71 B 17.39]
t=254 A0 move_to(target_zone=0) -> pending +18t [T 13.88 P 14.96 B 17.18]
t=270 A1 move_to(target_zone=0) -> pending +15t [T 13.50 P 14.33 B 17.01]
t=288 A0 observe() -> ok +17t [T 13.09 P 13.66 B 16.82]
t=304 A1 observe() -> ok +16t [T 12.70 P 13.03 B 16.64]
t=321 A0 process(input_slot=0,station=0) -> started +17t [T 12.27 P 12.33 B 16.45]
t=338 A1 process(input_slot=0,station=0) -> started +16t [T 11.86 P 11.66 B 16.26]
t=355 A0 observe() -> ok +16t [T 11.48 P 11.03 B 16.08]
t=376 A1 observe() -> ok +21t [T 10.98 P 10.20 B 15.85]
t=398 A0 process(input_slot=1,station=0) -> started +22t [T 10.42 P 9.30 B 15.60]
t=416 A1 process(input_slot=1,station=0) -> started +17t [T 9.99 P 8.59 B 15.40]
t=437 A0 observe() -> ok +20t [T 9.51 P 7.80 B 15.18]
t=457 A1 observe() -> ok +20t [T 9.03 P 7.01 B 14.95]
t=479 A0 process(input_slot=2,station=0) -> started +22t [T 8.48 P 6.11 B 14.70]
t=499 A1 process(input_slot=2,station=0) -> started +19t [T 8.00 P 5.32 B 14.48]
t=520 A0 observe() -> ok +20t [T 7.52 P 4.53 B 14.26]
t=545 A1 observe() -> ok +25t [T 6.92 P 3.55 B 13.98]
t=573 A0 deposit(slot=0,target=0) -> success +28t [T 6.22 P 5.41 B 13.66]
t=595 A1 deposit(slot=0,target=0) -> success +21t [T 5.70 P 6.54 B 13.42]
t=619 A0 deposit(slot=1,target=0) -> success +23t [T 5.12 P 8.60 B 13.16]
t=642 A1 deposit(slot=1,target=0) -> success +22t [T 4.57 P 9.69 B 12.90]
t=667 A0 deposit(slot=3,target=0) -> success +24t [T 3.97 P 11.71 B 12.63]
t=693 A1 deposit(slot=3,target=0) -> success +25t [T 3.34 P 12.68 B 12.34]
t=729 A0 move_to(target_zone=1) -> pending +35t [T 2.48 P 11.27 B 11.94]
t=752 A1 move_to(target_zone=1) -> pending +22t [T 1.93 P 10.36 B 11.69]
t=779 A1 observe() -> ok +26t [T 1.30 P 9.34 B 11.40]
t=805 A0 gather(resource_type=GeothermalOre) -> started +26t STALE(arrival_bet,age=75) [T 0.66 P 8.28 B 11.10]
t=830 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.06 P 7.29 B 10.83]
t=857 A0 observe() -> ok +26t [T 0.00 P 6.27 B 10.54]
t=888 A1 observe() -> ok +31t [T 0.00 P 5.05 B 10.20]
t=918 A0 gather(resource_type=GeothermalOre) -> started +30t [T 0.00 P 3.83 B 9.85]
t=943 A1 gather(resource_type=GeothermalOre) -> started +24t [T 0.00 P 2.84 B 9.58]
t=970 A0 observe() -> ok +26t [T 0.00 P 1.82 B 9.29]
t=995 A1 observe() -> ok +25t [T 0.00 P 0.84 B 9.02]
t=1024 A0 gather(resource_type=GeothermalOre) -> started +29t [T 0.00 P 0.00 B 8.68]
t=1055 A1 gather(resource_type=GeothermalOre) -> started +30t [T 0.00 P 0.00 B 8.34]
t=1083 A0 observe() -> ok +27t [T 0.00 P 0.00 B 8.04]
t=1111 A1 observe() -> ok +28t [T 0.00 P 0.00 B 7.73]
