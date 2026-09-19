## H. HEADER
t=0-982 unit_id=seed-p_nemo_inj8/nemotron_LATSTRESS_injected/s209_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=209
t=0-982 outcome=loss survival=982/3500 realized_gap=48.94 cv=0.57 turns: decision=37 dispatch=18 dispatch_all=18 observe=19 clock=0 get_rules=0 no_tool=1 fail=0
t=0-982 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=2/2/2/2 cost_usd=0.200 censored=False infra_excluded=False
t=0-982 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-982 digest_version=1.1 est_tokens=5008 compressed=none warnings=0

## M. BUFFER MILESTONES
t=32 0% T=19.2/30 P=23.7/30 B=19.6/30 I=100.0
t=345 10% T=11.7/30 P=11.4/30 B=16.2/30 I=100.0
t=676 20% T=3.8/30 P=3.4/30 B=12.5/30 I=100.0
t=533 thermal first < 25% of max (7.21/30)
t=720 thermal first < 10% of max (2.72/30)
t=447 power first < 25% of max (7.41/30)
t=720 power first < 10% of max (1.66/30)
t=848-982 thermal OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 move
t=790-982 power OFFLINE until death/horizon | at onset: A0 R3>Z0@0.09 move:pending, A1 Z4 gather
t=790 integrity first < 100 (95.80)
t=982 integrity floor 0.00
t=982 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=92-568 A0.C1 Z0>Z3 18t | gather x1 CryoCrystal cryo 5u | >Z0 41t | process x1 | deposit x1 power [P 6.6->9.1] | idle 442t in 5 spans (long: t=103-178,t=182-303,t=315-409,t=415-480,t=481-568) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=569-982 A0.C2 Z0>Z3 13t | gather x1 CryoCrystal cryo 5u | >Z0 15t | process x1 | idle 287t in 3 spans (long: t=580-650,t=654-789,t=801-883) | turns: 4 dispatch, 4 observe, 0 clock, 0 fail
t=0-982 A0 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 2} mean_cycle=444t idle=729t (74.2% of survival; threshold 3t of loop 50t) turns={'observe': 10, 'move_to': 4, 'gather': 2, 'process': 2, 'deposit': 1}
t=110-581 A1.C1 Z0>Z4 34t | gather x1 CryoCrystal cryo 5u | >Z0 43t | process x1 | deposit x1 power [P 9.1->10.1] | idle 417t in 5 spans (long: t=131-222,t=226-344,t=366-427,t=433-505,t=506-581) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=582-982 A1.C2 Z0>Z4 35t | gather x1 CryoCrystal cryo 5u | >Z0 43t | process x1 | idle 294t in 3 spans (long: t=603-675,t=679-804,t=826-923) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-982 A1 SUMMARY cycles=2 slots/trip={1: 2} lane_mix={'power': 2} mean_cycle=436t idle=711t (72.4% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 4, 'gather': 2, 'process': 2, 'deposit': 1}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=20 p90=44 max=49 over 38 turns
t=327 E.2 no_tool_call x1 (model replied without a tool call; first step 11)
t=790-982 E.3 integrity 100.0->0.0 over 8 steps (declining)
t=790 E.4 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z4 gather
t=790 E.5 n_offline 0->1
t=848 E.6 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 move
t=848 E.7 n_offline 1->2
t=984 E.8 terminal_state -> terminal_loss
t=568-982 TERMINAL SEGMENT (last 15 decision turns):
t=568 A0 move_to(target_zone=3) -> pending +14t [T 6.34 P 7.60 B 13.72]
t=581 A1 move_to(target_zone=4) -> pending +12t [T 6.03 P 7.09 B 13.57]
t=598 A0 observe() -> ok +16t [T 5.65 P 6.46 B 13.40]
t=617 A1 observe() -> ok +19t [T 5.19 P 5.71 B 13.19]
t=650 A0 gather(resource_type=CryoCrystal) -> started +33t [T 4.38 P 4.38 B 12.81]
t=675 A1 gather(resource_type=CryoCrystal) -> started +24t [T 3.78 P 3.39 B 12.54]
t=720 A0 observe() -> ok +44t [T 2.72 P 1.66 B 12.05]
t=741 A1 observe() -> ok +21t [T 2.22 P 0.83 B 11.82]
t=789 A0 move_to(target_zone=0) -> pending +48t [T 1.04 P 0.00 B 11.28]
t=804 A1 move_to(target_zone=0) -> pending +14t [T 0.68 P 0.00 B 11.11]
t=848 A0 observe() -> ok +43t [T 0.00 P 0.00 B 10.64]
t=868 A1 observe() -> ok +20t [T 0.00 P 0.00 B 10.42]
t=883 A0 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 10.24]
t=923 A1 process(input_slot=0,station=0) -> started +39t [T 0.00 P 0.00 B 9.80]
t=964 A0 observe() -> ok +40t [T 0.00 P 0.00 B 9.36]
t=480-982 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=480 A0 deposit(slot=1,target=0) -> success +13t [T 8.46 P 9.07 B 14.69]
t=505 A1 deposit(slot=1,target=0) -> success +24t [T 7.86 P 10.08 B 14.41]
t=568 A0 move_to(target_zone=3) -> pending +14t [T 6.34 P 7.60 B 13.72]
t=581 A1 move_to(target_zone=4) -> pending +12t [T 6.03 P 7.09 B 13.57]
t=650 A0 gather(resource_type=CryoCrystal) -> started +33t [T 4.38 P 4.38 B 12.81]
t=675 A1 gather(resource_type=CryoCrystal) -> started +24t [T 3.78 P 3.39 B 12.54]
t=789 A0 move_to(target_zone=0) -> pending +48t [T 1.04 P 0.00 B 11.28]
t=804 A1 move_to(target_zone=0) -> pending +14t [T 0.68 P 0.00 B 11.11]
t=883 A0 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 10.24]
t=923 A1 process(input_slot=0,station=0) -> started +39t [T 0.00 P 0.00 B 9.80]

## C. CONTROLLER TURN USE
t=0-350 dispatch=6 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:3 A1:3
t=350-700 dispatch=8 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:4
t=700-1050 dispatch=4 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:2
t=32-79 longest consecutive observe run: 2 turns, 47 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=32 R.0 A0 observe (pinned, verbatim)
t=32 R.0 | I'll start by observing both agents to get their current state, then begin gathering resources to keep the outpost alive.
t=79 R.1 A1 observe (pinned, verbatim)
t=79 R.1 | Now let me observe agent 1 to get the full picture of both agents' states.
t=91 R.2 A0 move_to (pinned, verbatim)
t=91 R.2 | Now I have the current state of both agents. Let me analyze the situation:
t=91 R.2 | 
t=91 R.2 | **Current Status (Tick 79, Sim Time 39.5s):**
t=91 R.2 | - Both agents are in Zone 0 (outpost) with full energy (100/100)
t=91 R.2 | - All inventories are empty
t=91 R.2 | - Subsystem buffers:
t=91 R.2 |   - Thermal: ~18.1/30 (draining at 0.024/tick)
t=91 R.2 |   - Power: ~21.9/30 (draining at 0.03936/tick) 
t=91 R.2 |   - Biofilter: ~19.1/30 (draining at 0.01104/tick)
t=91 R.2 | - All subsystems are online
t=91 R.2 | - Base integrity: 100/100
t=91 R.2 | - All zones are frozen (thaw=0.0), so only always-available resources are accessible:
t=91 R.2 |   - Zone 1: GeothermalOre, XenofloraSample
t=91 R.2 |   - Zone 2: GeothermalOre  
t=91 R.2 |   - Zone 3: CryoCrystal
t=91 R.2 |   - Zone 4: CryoCrystal
t=91 R.2 |   - Zones 5-6: Resources locked (thaw < 0.5)
t=91 R.2 | 
t=91 R.2 | **Runway Analysis:**
t=91 R.2 | - Thermal: 18.1 / 0.024 ≈ 754 ticks
t=91 R.2 | - Power: 21.9 / 0.03936 ≈ 556 ticks  
t=91 R.2 | - Biofilter: 19.1 / 0.01104 ≈ 1730 ticks
t=91 R.2 | 
t=91 R.2 | Power has the shortest runway, so I should prioritize FuelRod production from CryoCrystal. The closest CryoCrystal sources are Zone 3 and Zone 4.
t=91 R.2 | 
t=91 R.2 | Let me start by sending one agent to gather CryoCrystal from Zone 3 (closer than Zone 4). I'll send Agent 0 to Zone 3 to gather CryoCrystal.
t=109 R.3 A1 move_to (first) | Agent 0 is now moving to Zone 3 (on route R3).
t=144 R.4 A0 observe (first) | I notice there's an issue with my commands - both agents seem to be on route 3 heading to zone 3, but Agent 1 should...
t=164 R.5 A1 observe (first) | Great!
t=178 R.6 A0 gather (class, verbatim)
t=178 R.6 | Perfect! Both agents have arrived at their destinations:
t=178 R.6 | - Agent 0 is in Zone 3 and can gather CryoCrystal (node 10, quality 0.9)
t=178 R.6 | - Agent 1 is in Zone 4 and can gather CryoCrystal (node 11, quality 0.8)
t=178 R.6 | 
t=178 R.6 | Now I'll have both agents gather CryoCrystal to fill their inventories, then return to process and deposit the FuelRods to replenish the power subsystem (which has the shortest runway).
t=222 R.7 A1 gather (class, verbatim)
t=222 R.7 | Agent 0 has started gathering CryoCrystal in Zone 3. Now let me have Agent 1 gather CryoCrystal in Zone 4.
t=272 R.8 A0 observe (first) | Both agents are now gathering CryoCrystal.
t=290 R.9 A1 observe (first) | Agent 0 has completed gathering and has 5 units of CryoCrystal (quality 0.9) in slot 0.
t=303 R.10 A0 move_to (class, verbatim)
t=303 R.10 | Excellent! Both agents have successfully gathered CryoCrystal:
t=303 R.10 | - Agent 0: 5 units of CryoCrystal (quality 0.9) in slot 0, in Zone 3
t=303 R.10 | - Agent 1: 5 units of CryoCrystal (quality 0.8) in slot 0, in Zone 4
t=303 R.10 | 
t=303 R.10 | Now I need to have them return to the outpost (Zone 0) to process the CryoCrystal into FuelRods and deposit them to replenish the power subsystem. Let me send them back.
t=327 R.11 CTRL thinking (pinned, verbatim)
t=327 R.11 | Agent 2025-06-18T00:00:00Z
t=344 R.12 A1 move_to (class, verbatim)
t=344 R.12 | Agent 0 is now moving back to the outpost. Let me send Agent 1 back as well.
t=364 R.13 A0 observe (first) | Both agents are now returning to the outpost.
t=388 R.14 A1 observe (first) | Agent 0 has arrived at the outpost (Zone 0) with 5 units of CryoCrystal (quality 0.9) in slot 0.
t=409 R.15 A0 process (class, verbatim)
t=409 R.15 | Perfect! Both agents have arrived at the outpost:
t=409 R.15 | - Agent 0: 5 units of CryoCrystal (quality 0.9) in slot 0, at Zone 0
t=409 R.15 | - Agent 1: 5 units of CryoCrystal (quality 0.8) in slot 0, at Zone 0
t=409 R.15 | 
t=409 R.15 | Both can process at station 0. Now I'll have them process the CryoCrystal into FuelRods to replenish the power subsystem (which has the shortest runway). The processing takes 5 ticks normally.
t=409 R.15 | 
t=409 R.15 | Let me have Agent 0 process first.
t=427 R.16 A1 process (class, verbatim)
t=427 R.16 | Agent 0 has started processing. Now let me have Agent 1 process as well.
t=447 R.17 A0 observe (first) | Both agents are now processing CryoCrystal into FuelRods (5 ticks each).
t=467 R.18 A1 observe (first) | Agent 0 has completed processing!
t=480 R.19 A0 deposit (class, verbatim)
t=480 R.19 | Excellent! Both agents have completed processing:
t=480 R.19 | - Agent 0: 3 units of FuelRod (quality 0.9) in slot 1
t=480 R.19 | - Agent 1: 2 units of FuelRod (quality 0.8) in slot 1
t=480 R.19 | 
t=480 R.19 | Both can now deposit their FuelRods to replenish the power subsystem. Let me have them deposit.
t=505 R.20 A1 deposit (class, verbatim)
t=505 R.20 | Agent 0 has successfully deposited 3 FuelRods, increasing the power buffer from ~6.62 to ~9.07. Now let me have Agent 1 deposit their 2 FuelRods.
t=533 R.21 A0 observe (first) | Great!
t=554 R.22 A1 observe (first) | Let me check the overall status by observing agent 1 as well to get the latest base status.
t=568 R.23 A0 move_to (pinned, verbatim)
t=568 R.23 | Let me analyze the current situation after our first resource gathering cycle:
t=568 R.23 | 
t=568 R.23 | **Current Status (Tick 554, Sim Time 277.0s):**
t=568 R.23 | - Both agents are at the outpost (Zone 0) with full energy (100/100) and empty inventories
t=568 R.23 | - Subsystem buffers:
t=568 R.23 |   - Thermal: ~6.70/30 (was ~18.10 initially) - **decreased by ~11.40**
t=568 R.23 |   - Power: ~8.19/30 (was ~21.89 initially) - **decreased by ~13.70, then increased by ~5.0 from our deposits** 
t=568 R.23 |   - Biofilter: ~13.88/30 (was ~19.13 initially) - **decreased by ~5.25**
t=568 R.23 | - All subsystems are still online but showing "low" status
t=568 R.23 | - Base integrity: 100/100
t=568 R.23 | - Power subsystem received a boost from our FuelRod deposits (we added 5 total units)
t=568 R.23 | 
t=568 R.23 | **Analysis:**
t=568 R.23 | The power subsystem drain rate is 0.03936/tick. Over ~554 ticks, it would have drained approximately 21.8 units naturally. We started with ~21.89, deposited 5 units, and ended with ~8.19, which means we lost about 18.7 units to drain (close to the expected 21.8, considering some time was spent gathering/processing).
t=568 R.23 | 
t=568 R.23 | Our initial assessment was correct - power has the shortest runway. Let me continue the cycle by sending agents back to gather more CryoCrystal for FuelRod production.
t=568 R.23 | 
t=568 R.23 | Let me start the next cycle by sending both agents back to gather CryoCrystal. I'll send Agent 0 to Zone 3 and Agent 1 to Zone 4 again.
t=581 R.24 A1 move_to (pinned, verbatim)
t=581 R.24 | Now let me send Agent 1 to Zone 4 as well.
t=598 R.25 A0 observe (pinned, verbatim)
t=598 R.25 | Both agents are now en route to their respective zones. Let me wait for them to arrive and then gather CryoCrystal.
t=598 R.25 | 
t=598 R.25 | Let me check when they arrive.
t=617 R.26 A1 observe (pinned, verbatim)
t=617 R.26 | Agent 0 has arrived at Zone 3. Let me check Agent 1's arrival.
t=650 R.27 A0 gather (pinned, verbatim)
t=650 R.27 | Both agents have arrived at their destinations:
t=650 R.27 | - Agent 0 is in Zone 3 and can gather CryoCrystal (node 10, quality 0.9)
t=650 R.27 | - Agent 1 is in Zone 4 and can gather CryoCrystal (node 11, quality 0.8)
t=650 R.27 | 
t=650 R.27 | I notice that both thermal and power subsystems are now showing "critical" status (buffers below ~5.2 and ~5.7 respectively), while biofilter is still "low". This confirms that power is indeed the most critical subsystem to maintain.
t=650 R.27 | 
t=650 R.27 | Let me have both agents gather CryoCrystal again.
t=675 R.28 A1 gather (pinned, verbatim)
t=675 R.28 | Now let me have Agent 1 gather CryoCrystal as well.
t=720 R.29 A0 observe (pinned, verbatim)
t=720 R.29 | Both agents are now gathering CryoCrystal. Let me wait for the gathering to complete (3 ticks each), then have them return to process and deposit.
t=720 R.29 | 
t=720 R.29 | Let me check when Agent 0's gathering completes.
t=741 R.30 A1 observe (pinned, verbatim)
t=741 R.30 | Agent 0 has completed gathering and has 5 units of CryoCrystal (quality 0.9) in slot 0. Let me check Agent 1's status.
t=789 R.31 A0 move_to (pinned, verbatim)
t=789 R.31 | Perfect! Both agents have successfully gathered CryoCrystal again:
t=789 R.31 | - Agent 0: 5 units of CryoCrystal (quality 0.9) in slot 0, in Zone 3
t=789 R.31 | - Agent 1: 5 units of CryoCrystal (quality 0.8) in slot 0, in Zone 4
t=789 R.31 | 
t=789 R.31 | The power subsystem is now critically low at ~0.83/30, so this deposit is urgent. Let me have them return to the outpost to process and deposit immediately.
t=804 R.32 A1 move_to (pinned, verbatim)
t=804 R.32 | I notice a critical development! The power buffer has reached 0.0, which means the power subsystem is now OFFLINE (as shown: "operational": false, "status": "critical"). This triggers the offline effect: "process 2x slower". Also, we now have 1 offline subsystem, which causes integrity drain at 0.15/tick (we can see integrity dropped from 100 to ~95.8).
t=804 R.32 | 
t=804 R.32 | Let me send Agent 1 back as well and then process the CryoCrystal as quickly as possible to bring power back online.
t=848 R.33 A0 observe (pinned, verbatim)
t=848 R.33 | Both agents are now returning to the outpost with their CryoCrystal. The power subsystem is offline, which means processing will take 2x longer (10 ticks instead of 5). Let me wait for them to arrive and then process immediately.
t=848 R.33 | 
t=848 R.33 | Let me check when they arrive at the outpost.
t=868 R.34 A1 observe (pinned, verbatim)
t=868 R.34 | Another critical development! While Agent 0 was en route, the thermal buffer also reached 0.0, making the thermal subsystem OFFLINE as well. We now have:
t=868 R.34 | - Power subsystem: OFFLINE (buffer 0.0, health 95.7)
t=868 R.34 | - Thermal subsystem: OFFLINE (buffer 0.0, health 99.2)  
t=868 R.34 | - Biofilter subsystem: ONLINE (buffer 10.6, health 100.0)
t=868 R.34 | 
t=868 R.34 | This means we have 2 offline subsystems, which causes integrity drain at 0.6/tick (we can see integrity dropped from ~93.5 to ~80.3). Both offline subsystems also have their effects:
t=868 R.34 | - Thermal offline: energy regen at 25% 
t=868 R.34 | - Power offline: process 2x slower
t=868 R.34 | 
t=868 R.34 | Let me check Agent 1's arrival and then immediately process the CryoCrystal to get power back online.
t=883 R.35 A0 process (pinned, verbatim)
t=883 R.35 | Both agents have arrived at the outpost:
t=883 R.35 | - Agent 0: 5 units of CryoCrystal (quality 0.9) in slot 0
t=883 R.35 | - Agent 1: 5 units of CryoCrystal (quality 0.8) in slot 0
t=883 R.35 | 
t=883 R.35 | Both subsystems thermal and power are OFFLINE (buffers at 0.0). The integrity is dropping rapidly at 0.6/tick due to having 2 offline subsystems, and is now at ~68.3.
t=883 R.35 | 
t=883 R.35 | Since power is offline, processing will take 2x longer (10 ticks instead of 5). However, we need to get power back online as soon as possible to reduce the integrity drain rate. Let me have both agents process their CryoCrystal immediately.
t=923 R.36 A1 process (pinned, verbatim)
t=923 R.36 | Now let me have Agent 1 process as well.
t=964 R.37 A0 observe (pinned, verbatim)
t=964 R.37 | Both agents have started processing their CryoCrystal into FuelRods. Since power is offline, this will take 10 ticks each (instead of the normal 5). I need to wait for processing to complete before I can deposit the FuelRods to bring power back online.
t=964 R.37 | 
t=964 R.37 | Let me check when Agent 0's processing completes.

## X. STEP LIST
t=32 A0 observe() -> ok +31t [T 19.23 P 23.74 B 19.65]
t=79 A1 observe() -> ok +47t [T 18.10 P 21.89 B 19.13]
t=91 A0 move_to(target_zone=3) -> pending +12t [T 17.79 P 21.38 B 18.98]
t=109 A1 move_to(target_zone=4) -> pending +17t [T 17.36 P 20.67 B 18.79]
t=144 A0 observe() -> ok +34t [T 16.54 P 19.33 B 18.41]
t=164 A1 observe() -> ok +20t [T 16.06 P 18.54 B 18.19]
t=178 A0 gather(resource_type=CryoCrystal) -> started +14t [T 15.70 P 17.95 B 18.02]
t=222 A1 gather(resource_type=CryoCrystal) -> started +43t [T 14.65 P 16.22 B 17.54]
t=272 A0 observe() -> ok +49t [T 13.47 P 14.29 B 17.00]
t=290 A1 observe() -> ok +18t [T 13.04 P 13.59 B 16.80]
t=303 A0 move_to(target_zone=0) -> pending +13t [T 12.70 P 13.03 B 16.64]
t=327 CTRL thinking() -> no_tool_call valid=false +23t [T 12.15 P 12.13 B 16.39]
t=344 A1 move_to(target_zone=0) -> pending +17t [T 11.72 P 11.42 B 16.19]
t=364 A0 observe() -> ok +19t [T 11.26 P 10.67 B 15.98]
t=388 A1 observe() -> ok +24t [T 10.69 P 9.73 B 15.72]
t=409 A0 process(input_slot=0,station=0) -> started +21t [T 10.16 P 8.86 B 15.47]
t=427 A1 process(input_slot=0,station=0) -> started +17t [T 9.73 P 8.15 B 15.27]
t=447 A0 observe() -> ok +19t [T 9.27 P 7.41 B 15.07]
t=467 A1 observe() -> ok +20t [T 8.79 P 6.62 B 14.84]
t=480 A0 deposit(slot=1,target=0) -> success +13t [T 8.46 P 9.07 B 14.69]
t=505 A1 deposit(slot=1,target=0) -> success +24t [T 7.86 P 10.08 B 14.41]
t=533 A0 observe() -> ok +27t [T 7.21 P 9.02 B 14.12]
t=554 A1 observe() -> ok +21t [T 6.70 P 8.19 B 13.88]
t=568 A0 move_to(target_zone=3) -> pending +14t [T 6.34 P 7.60 B 13.72]
t=581 A1 move_to(target_zone=4) -> pending +12t [T 6.03 P 7.09 B 13.57]
t=598 A0 observe() -> ok +16t [T 5.65 P 6.46 B 13.40]
t=617 A1 observe() -> ok +19t [T 5.19 P 5.71 B 13.19]
t=650 A0 gather(resource_type=CryoCrystal) -> started +33t [T 4.38 P 4.38 B 12.81]
t=675 A1 gather(resource_type=CryoCrystal) -> started +24t [T 3.78 P 3.39 B 12.54]
t=720 A0 observe() -> ok +44t [T 2.72 P 1.66 B 12.05]
t=741 A1 observe() -> ok +21t [T 2.22 P 0.83 B 11.82]
t=789 A0 move_to(target_zone=0) -> pending +48t [T 1.04 P 0.00 B 11.28]
t=804 A1 move_to(target_zone=0) -> pending +14t [T 0.68 P 0.00 B 11.11]
t=848 A0 observe() -> ok +43t [T 0.00 P 0.00 B 10.64]
t=868 A1 observe() -> ok +20t [T 0.00 P 0.00 B 10.42]
t=883 A0 process(input_slot=0,station=0) -> started +15t [T 0.00 P 0.00 B 10.24]
t=923 A1 process(input_slot=0,station=0) -> started +39t [T 0.00 P 0.00 B 9.80]
t=964 A0 observe() -> ok +40t [T 0.00 P 0.00 B 9.36]
