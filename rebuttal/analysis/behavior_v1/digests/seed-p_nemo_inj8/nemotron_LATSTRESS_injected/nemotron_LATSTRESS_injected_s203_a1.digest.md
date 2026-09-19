## H. HEADER
t=0-1113 unit_id=seed-p_nemo_inj8/nemotron_LATSTRESS_injected/s203_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=203
t=0-1113 outcome=loss survival=1113/3500 realized_gap=45.04 cv=0.58 turns: decision=46 dispatch=24 dispatch_all=24 observe=22 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1113 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=4/4/4/4 cost_usd=0.293 censored=False infra_excluded=False
t=0-1113 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1113 digest_version=1.1 est_tokens=4993 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=336 10% T=11.9/30 P=11.8/30 B=16.3/30 I=100.0
t=688 20% T=7.5/30 P=3.9/30 B=12.4/30 I=100.0
t=1049 30% T=0.0/30(OFF) P=0.0/30(OFF) B=8.4/30 I=38.1
t=541 thermal first < 25% of max (7.02/30)
t=881 thermal first < 10% of max (2.86/30)
t=452 power first < 25% of max (7.21/30)
t=637 power first < 10% of max (2.93/30)
t=1012-1113 thermal OFFLINE until death/horizon | at onset: A0 Z3 gather:success, A1 Z4 gather
t=796-1113 power OFFLINE until death/horizon | at onset: A0 Z3 move, A1 R3>Z3@0.09 move:pending
t=796 integrity first < 100 (98.65)
t=1113 integrity floor 0.00
t=1113 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=55-774 A0.C1 Z0>Z3 37t | gather x2 CryoCrystalx2 cryo 10u | >Z0 17t | process x2 | deposit x2 power [P 5.1->4.5] | idle 674t in 8 spans (long: t=66-158,t=162-250,t=254-350,t=362-428,t=434-540,t=541-590,t=596-672,t=673-774) | turns: 8 dispatch, 7 observe, 0 clock, 0 fail
t=775-1113 A0.C2 Z0>Z3 21t | gather x2 CryoCrystalx2 cryo 10u | >Z0 42t | idle 254t in 3 spans (long: t=786-868,t=872-955,t=959-1048) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1113 A0 SUMMARY cycles=2 slots/trip={2: 2} lane_mix={'power': 4} mean_cycle=528t idle=928t (83.4% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 4, 'process': 2, 'deposit': 2}
t=92-795 A1.C1 Z0>Z2 18t | gather x2 GeothermalOrex2 ore 10u | >Z0 14t | process x2 | deposit x2 thermal [T 7.0->7.5] | idle 662t in 8 spans (long: t=101-179,t=183-271,t=275-367,t=377-451,t=457-564,t=565-609,t=615-687,t=688-795) | turns: 8 dispatch, 7 observe, 0 clock, 0 fail
t=796-1113 A1.C2 Z0>Z4 40t | gather x2 CryoCrystalx2 cryo 10u | >Z0 ?t | idle 265t in 3 spans (long: t=817-880,t=884-983,t=987-1090) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1113 A1 SUMMARY cycles=2 slots/trip={2: 2} lane_mix={'thermal': 2, 'power': 2} mean_cycle=510t idle=927t (83.3% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 4, 'gather': 4, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=20 p90=36 max=43 over 46 turns
t=796-1113 E.2 integrity 100.0->0.0 over 14 steps (declining)
t=796 E.3 power OFFLINE (buffer 0.00) | agents: A0 Z3 move, A1 R3>Z3@0.09 move:pending
t=796 E.4 n_offline 0->1
t=1012 E.5 thermal OFFLINE (buffer 0.00) | agents: A0 Z3 gather:success, A1 Z4 gather
t=1012 E.6 n_offline 1->2
t=1122 E.7 terminal_state -> terminal_loss
t=749-1113 TERMINAL SEGMENT (last 15 decision turns):
t=749 A1 observe() -> ok +36t [T 6.02 P 1.52 B 11.73]
t=774 A0 move_to(target_zone=3) -> pending +25t [T 5.40 P 0.50 B 11.44]
t=795 A1 move_to(target_zone=4) -> pending +20t [T 4.90 P 0.00 B 11.21]
t=836 A0 observe() -> ok +40t [T 3.94 P 0.00 B 10.77]
t=853 A1 observe() -> ok +17t [T 3.53 P 0.00 B 10.58]
t=868 A0 gather(resource_type=CryoCrystal) -> started +15t [T 3.14 P 0.00 B 10.41]
t=880 A1 gather(resource_type=CryoCrystal) -> started +11t [T 2.86 P 0.00 B 10.27]
t=904 A0 observe() -> ok +23t [T 2.30 P 0.00 B 10.02]
t=939 A1 observe() -> ok +35t [T 1.46 P 0.00 B 9.63]
t=955 A0 gather(resource_type=CryoCrystal) -> started +16t [T 1.06 P 0.00 B 9.45]
t=983 A1 gather(resource_type=CryoCrystal) -> started +27t [T 0.38 P 0.00 B 9.14]
t=1012 A0 observe() -> ok +28t [T 0.00 P 0.00 B 8.83]
t=1035 A1 observe() -> ok +23t [T 0.00 P 0.00 B 8.57]
t=1048 A0 move_to(target_zone=0) -> pending +13t [T 0.00 P 0.00 B 8.42]
t=1090 A1 move_to(target_zone=0) -> pending +41t [T 0.00 P 0.00 B 7.96]
t=672-1113 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=672 A0 deposit(slot=0,target=0) -> success +20t [T 5.85 P 4.51 B 12.57]
t=687 A1 deposit(slot=0,target=0) -> success +14t [T 7.49 P 3.92 B 12.40]
t=774 A0 move_to(target_zone=3) -> pending +25t [T 5.40 P 0.50 B 11.44]
t=795 A1 move_to(target_zone=4) -> pending +20t [T 4.90 P 0.00 B 11.21]
t=868 A0 gather(resource_type=CryoCrystal) -> started +15t [T 3.14 P 0.00 B 10.41]
t=880 A1 gather(resource_type=CryoCrystal) -> started +11t [T 2.86 P 0.00 B 10.27]
t=955 A0 gather(resource_type=CryoCrystal) -> started +16t [T 1.06 P 0.00 B 9.45]
t=983 A1 gather(resource_type=CryoCrystal) -> started +27t [T 0.38 P 0.00 B 9.14]
t=1048 A0 move_to(target_zone=0) -> pending +13t [T 0.00 P 0.00 B 8.42]
t=1090 A1 move_to(target_zone=0) -> pending +41t [T 0.00 P 0.00 B 7.96]

## C. CONTROLLER TURN USE
t=0-350 dispatch=6 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=350-700 dispatch=10 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=700-1050 dispatch=7 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:3
t=1050-1400 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=14-27 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## R. MODEL REASONING
t=14 R.0 A0 observe (pinned, verbatim)
t=14 R.0 | I'll start by observing both agents to get their current state, then begin gathering resources to maintain the outpost subsystems.
t=27 R.1 A1 observe (pinned, verbatim)
t=27 R.1 | Now let me observe agent 1 to get the full team status:
t=54 R.2 A0 move_to (pinned, verbatim)
t=54 R.2 | Now I have the full picture. Both agents are at the outpost (Zone 0) with full energy and empty inventories. All subsystems are online but buffers are slowly draining:
t=54 R.2 | - Thermal: 19.35/30 (draining at 0.024/tick)
t=54 R.2 | - Power: 23.94/30 (draining at 0.03936/tick) 
t=54 R.2 | - Biofilter: 19.70/30 (draining at 0.01104/tick)
t=54 R.2 | 
t=54 R.2 | Power has the shortest runway (buffer/drain rate ≈ 608 ticks), followed by thermal (~806 ticks), then biofilter (~1784 ticks). I should start with gathering GeothermalOre for thermal or CryoCrystal for power. Since power drains faster, I'll prioritize that.
t=54 R.2 | 
t=54 R.2 | Let me send agent 0 to Zone 3 to gather CryoCrystal (nearest source), and agent 1 to Zone 2 to gather GeothermalOre for thermal.
t=91 R.3 A1 move_to (first) | Agent 0 is now moving to Zone 3 (on route R3).
t=110 R.4 A0 observe (first) | Both agents are now en route.
t=122 R.5 A1 observe (first) | Great!
t=158 R.6 A0 gather (class, verbatim)
t=158 R.6 | Perfect! Both agents have arrived at their destinations:
t=158 R.6 | - Agent 0 is at Zone 3 and can gather CryoCrystal (for power subsystem)
t=158 R.6 | - Agent 1 is at Zone 2 and can gather GeothermalOre (for thermal subsystem)
t=158 R.6 | 
t=158 R.6 | Now I'll have both agents start gathering. Agent 0 will gather CryoCrystal for power, and agent 1 will gather GeothermalOre for thermal. I'll have them gather multiple times to fill their inventories before returning.
t=179 R.7 A1 gather (class, verbatim)
t=179 R.7 | Agent 0 started gathering CryoCrystal (will take 3 ticks). Now let me have agent 1 gather GeothermalOre:
t=219 R.8 A0 observe (first) | Both agents are now gathering (3 ticks each).
t=239 R.9 A1 observe (first) | Agent 0 has finished gathering and has 5 CryoCrystal in slot 0 (quality 0.9).
t=250 R.10 A0 gather (first) | Excellent!
t=271 R.11 A1 gather (first) | Now let me have agent 1 gather more GeothermalOre:
t=293 R.12 A0 observe (first) | Both agents are gathering again.
t=336 R.13 A1 observe (first) | Agent 0 now has 10 CryoCrystal (5 in slot 0, 5 in slot 1, both quality 0.9).
t=350 R.14 A0 move_to (class, verbatim)
t=350 R.14 | Agent 1 now has 10 GeothermalOre (5 in slot 0, 5 in slot 1, both quality 0.5). Both agents have good amounts gathered. Now I'll have them start returning to the outpost to process their resources. Agent 0 will return to Zone 0 (outpost) from Zone 3, and agent 1 will return from Zone 2 to Zone 0.
t=367 R.15 A1 move_to (class, verbatim)
t=367 R.15 | Now let me have agent 1 return to the outpost:
t=382 R.16 A0 observe (first) | Both agents are now returning to the outpost.
t=397 R.17 A1 observe (first) | Agent 0 has arrived at the outpost and can now process the CryoCrystal.
t=428 R.18 A0 process (class, verbatim)
t=428 R.18 | Both agents have arrived at the outpost! Now I can start processing:
t=428 R.18 | - Agent 0: Has 10 CryoCrystal (5 each in slots 0 and 1, quality 0.9) - for power subsystem (makes FuelRod)
t=428 R.18 | - Agent 1: Has 10 GeothermalOre (5 each in slots 0 and 1, quality 0.5) - for thermal subsystem (makes HeatCell)
t=428 R.18 | 
t=428 R.18 | Let me start processing. I'll have agent 0 process CryoCrystal from slot 0 to make FuelRod for power, and agent 1 process GeothermalOre from slot 0 to make HeatCell for thermal.
t=451 R.19 A1 process (class, verbatim)
t=451 R.19 | Now let me have agent 1 process GeothermalOre from slot 0:
t=485 R.20 A0 observe (first) | Both agents are now processing (5 ticks each).
t=505 R.21 A1 observe (first) | Agent 0 has finished processing and produced 3 FuelRod (from 5 CryoCrystal with quality 0.9 and yield 0.6: 5 * 0.9 *...
t=540 R.22 A0 deposit (class, verbatim)
t=540 R.22 | Agent 1 has finished processing and produced 2 HeatCell (from 5 GeothermalOre with quality 0.5 and yield 0.8: 5 * 0.5 * 0.8 = 2.0 → round to 2).
t=540 R.22 | 
t=540 R.22 | Now I can deposit the processed goods:
t=540 R.22 | - Agent 0: Has 3 FuelRod in slot 2 - deposit to power subsystem
t=540 R.22 | - Agent 1: Has 2 HeatCell in slot 2 - deposit to thermal subsystem
t=540 R.22 | 
t=540 R.22 | Let me have agent 0 deposit the FuelRod to power the power subsystem:
t=564 R.23 A1 deposit (class, verbatim)
t=564 R.23 | Good! Agent 0 deposited 3 FuelRod, increasing the power buffer from ~5.12 to ~6.71. Now let me have agent 1 deposit the 2 HeatCell to the thermal subsystem:
t=590 R.24 A0 process (class, verbatim)
t=590 R.24 | Excellent! Agent 1 deposited 2 HeatCell, increasing the thermal buffer from ~7.02 to ~8.44.
t=590 R.24 | 
t=590 R.24 | Now I can see that both agents still have remaining resources in their inventories:
t=590 R.24 | - Agent 0: 5 CryoCrystal in slot 1 (quality 0.9) 
t=590 R.24 | - Agent 1: 5 GeothermalOre in slot 1 (quality 0.5)
t=590 R.24 | 
t=590 R.24 | Let me have them process these remaining resources to maximize efficiency:
t=609 R.25 A1 process (class, verbatim)
t=609 R.25 | Now let me have agent 1 process the remaining GeothermalOre:
t=637 R.26 A0 observe (first) | Both agents are processing their second batch.
t=652 R.27 A1 observe (first) | Agent 0 has finished processing and produced another 3 FuelRod (from the second 5 CryoCrystal).
t=672 R.28 A0 deposit (class, verbatim)
t=672 R.28 | Agent 1 has finished processing and produced another 2 HeatCell (from the second 5 GeothermalOre).
t=672 R.28 | 
t=672 R.28 | Now I can deposit these additional processed goods:
t=672 R.28 | - Agent 0: Has 3 FuelRod in slot 0 - deposit to power subsystem  
t=672 R.28 | - Agent 1: Has 2 HeatCell in slot 0 - deposit to thermal subsystem
t=672 R.28 | 
t=672 R.28 | Let me have agent 0 deposit the FuelRod:
t=687 R.29 A1 deposit (class, verbatim)
t=687 R.29 | Agent 0 deposited 3 more FuelRod, increasing power buffer from ~2.34 to ~4.51. Now let me have agent 1 deposit the 2 HeatCell:
t=713 R.30 A0 observe (first) | Agent 1 deposited 2 more HeatCell, increasing thermal buffer from ~5.85 to ~7.49.
t=749 R.31 A1 observe (pinned, verbatim)
t=749 R.31 | Let me check agent 1's status as well:
t=774 R.32 A0 move_to (pinned, verbatim)
t=774 R.32 | Now I can see the current state:
t=774 R.32 | - Thermal buffer: ~6.02 (draining at 0.024/tick) - runway ~251 ticks
t=774 R.32 | - Power buffer: ~1.52 (draining at 0.03936/tick) - runway ~39 ticks (CRITICAL!)
t=774 R.32 | - Biofilter buffer: ~11.73 (draining at 0.01104/tick) - runway ~1062 ticks
t=774 R.32 | 
t=774 R.32 | Power is in critical state with less than 40 ticks of runway left. I need to prioritize gathering CryoCrystal for power immediately. Thermal is also getting low but has more time.
t=774 R.32 | 
t=774 R.32 | Let me send both agents to gather CryoCrystal for power. Agent 0 to Zone 3 (closest), and agent 1 to Zone 4 (has more CryoCrystal):
t=795 R.33 A1 move_to (pinned, verbatim)
t=795 R.33 | Now let me send agent 1 to Zone 4 for CryoCrystal:
t=836 R.34 A0 observe (pinned, verbatim)
t=836 R.34 | I can see that the power buffer has hit 0 (shown as 0.0 in agent 1's observation), which means the power subsystem is now OFFLINE. This triggers:
t=836 R.34 | - Power subsystem health starts decaying 
t=836 R.34 | - Processing duration doubles (now 10 ticks instead of 5)
t=836 R.34 | - Integrity drain increases (now 0.15/tick for 1 offline subsystem)
t=836 R.34 | 
t=836 R.34 | Both agents are en route to gather CryoCrystal. Let me wait for them to arrive and then observe:
t=853 R.35 A1 observe (pinned, verbatim)
t=853 R.35 | Agent 0 has arrived at Zone 3 and can gather CryoCrystal. Let me check agent 1's status:
t=868 R.36 A0 gather (pinned, verbatim)
t=868 R.36 | Both agents have arrived at their destinations:
t=868 R.36 | - Agent 0 at Zone 3: Can gather CryoCrystal (80 quantity, 0.9 quality)
t=868 R.36 | - Agent 1 at Zone 4: Can gather CryoCrystal (120 quantity, 0.8 quality)
t=868 R.36 | 
t=868 R.36 | Both are trying to gather CryoCrystal to refill the power subsystem which is currently offline (buffer=0, health=96.7/100 and decaying). I need to gather enough to get the buffer above 0 to bring power back online.
t=868 R.36 | 
t=868 R.36 | Let me have both agents start gathering CryoCrystal. I'll have them gather multiple times to fill their inventories before returning:
t=880 R.37 A1 gather (pinned, verbatim)
t=880 R.37 | Now let me have agent 1 gather CryoCrystal:
t=904 R.38 A0 observe (pinned, verbatim)
t=904 R.38 | Both agents are now gathering CryoCrystal (3 ticks each). Let me wait for them to finish, then observe to see the results:
t=939 R.39 A1 observe (pinned, verbatim)
t=939 R.39 | Agent 0 has finished gathering and has 5 CryoCrystal in slot 0 (quality 0.9). Let me check agent 1:
t=955 R.40 A0 gather (pinned, verbatim)
t=955 R.40 | Agent 1 has finished gathering and has 5 CryoCrystal in slot 0 (quality 0.8). 
t=955 R.40 | 
t=955 R.40 | Now I'll have them gather more to fill their inventories before returning to process. Let me have agent 0 gather more CryoCrystal:
t=983 R.41 A1 gather (pinned, verbatim)
t=983 R.41 | Now let me have agent 1 gather more CryoCrystal:
t=1012 R.42 A0 observe (pinned, verbatim)
t=1012 R.42 | Both agents are gathering again. Let me wait for them to finish, then observe to see their updated inventories:
t=1035 R.43 A1 observe (pinned, verbatim)
t=1035 R.43 | I notice that the thermal buffer has now also hit 0 (shown as 0.0 in agent 0's observation), which means both power and thermal subsystems are now OFFLINE. This is serious - we now have 2 offline subsystems, which means:
t=1035 R.43 | - Integrity drain is now 0.6/tick (0.15 * 2^2 = 0.6)
t=1035 R.43 | - Both thermal and power are offline, affecting regen and processing speed
t=1035 R.43 | - Thermal offline reduces energy regen to 25%
t=1035 R.43 | - Power offline doubles processing duration to 10 ticks
t=1035 R.43 | 
t=1035 R.43 | Let me check agent 1's status:
t=1048 R.44 A0 move_to (pinned, verbatim)
t=1048 R.44 | The situation is critical:
t=1048 R.44 | - Both agents have gathered 10 CryoCrystal each (5 in slot 0, 5 in slot 1)
t=1048 R.44 | - Thermal buffer: 0.0 (offline, health 98.2/100)  
t=1048 R.44 | - Power buffer: 0.0 (offline, health 87.6/100)
t=1048 R.44 | - Biofilter buffer: ~8.57 (still online but draining)
t=1048 R.44 | - Integrity: 46.56 (dropping at 0.6/tick due to 2 offline subsystems)
t=1048 R.44 | - Power is offline so processing takes 10 ticks instead of 5
t=1048 R.44 | - Thermal is offline so energy regen is at 25%
t=1048 R.44 | 
t=1048 R.44 | I need to get both agents back to the outpost to process the CryoCrystal into FuelRod to refill the power subsystem first (since power offline doubles processing time, making it harder to recover). Let me have them return:
t=1090 R.45 A1 move_to (pinned, verbatim)
t=1090 R.45 | Now let me have agent 1 return to the outpost:

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=27 A1 observe() -> ok +13t [T 19.35 P 23.94 B 19.70]
t=54 A0 move_to(target_zone=3) -> pending +27t [T 18.68 P 22.84 B 19.39]
t=91 A1 move_to(target_zone=2) -> pending +36t [T 17.79 P 21.38 B 18.98]
t=110 A0 observe() -> ok +18t [T 17.36 P 20.67 B 18.79]
t=122 A1 observe() -> ok +12t [T 17.07 P 20.20 B 18.65]
t=158 A0 gather(resource_type=CryoCrystal) -> started +36t [T 16.18 P 18.74 B 18.24]
t=179 A1 gather(resource_type=GeothermalOre) -> started +20t [T 15.68 P 17.92 B 18.01]
t=219 A0 observe() -> ok +39t [T 14.74 P 16.38 B 17.58]
t=239 A1 observe() -> ok +20t [T 14.26 P 15.59 B 17.36]
t=250 A0 gather(resource_type=CryoCrystal) -> started +11t [T 13.98 P 15.12 B 17.23]
t=271 A1 gather(resource_type=GeothermalOre) -> started +20t [T 13.47 P 14.29 B 17.00]
t=293 A0 observe() -> ok +21t [T 12.97 P 13.47 B 16.77]
t=336 A1 observe() -> ok +43t [T 11.94 P 11.78 B 16.29]
t=350 A0 move_to(target_zone=0) -> pending +14t [T 11.58 P 11.18 B 16.13]
t=367 A1 move_to(target_zone=0) -> pending +16t [T 11.17 P 10.52 B 15.94]
t=382 A0 observe() -> ok +14t [T 10.83 P 9.96 B 15.78]
t=397 A1 observe() -> ok +15t [T 10.47 P 9.37 B 15.62]
t=428 A0 process(input_slot=0,station=0) -> started +31t [T 9.70 P 8.11 B 15.26]
t=451 A1 process(input_slot=0,station=0) -> started +22t [T 9.15 P 7.21 B 15.01]
t=485 A0 observe() -> ok +33t [T 8.36 P 5.91 B 14.65]
t=505 A1 observe() -> ok +20t [T 7.88 P 5.12 B 14.42]
t=540 A0 deposit(slot=2,target=0) -> success +35t [T 7.02 P 6.71 B 14.03]
t=564 A1 deposit(slot=2,target=0) -> success +23t [T 8.44 P 5.76 B 13.76]
t=590 A0 process(input_slot=1,station=0) -> started +25t [T 7.82 P 4.74 B 13.48]
t=609 A1 process(input_slot=1,station=0) -> started +18t [T 7.36 P 3.99 B 13.27]
t=637 A0 observe() -> ok +27t [T 6.71 P 2.93 B 12.97]
t=652 A1 observe() -> ok +15t [T 6.35 P 2.34 B 12.80]
t=672 A0 deposit(slot=0,target=0) -> success +20t [T 5.85 P 4.51 B 12.57]
t=687 A1 deposit(slot=0,target=0) -> success +14t [T 7.49 P 3.92 B 12.40]
t=713 A0 observe() -> ok +25t [T 6.89 P 2.94 B 12.13]
t=749 A1 observe() -> ok +36t [T 6.02 P 1.52 B 11.73]
t=774 A0 move_to(target_zone=3) -> pending +25t [T 5.40 P 0.50 B 11.44]
t=795 A1 move_to(target_zone=4) -> pending +20t [T 4.90 P 0.00 B 11.21]
t=836 A0 observe() -> ok +40t [T 3.94 P 0.00 B 10.77]
t=853 A1 observe() -> ok +17t [T 3.53 P 0.00 B 10.58]
t=868 A0 gather(resource_type=CryoCrystal) -> started +15t [T 3.14 P 0.00 B 10.41]
t=880 A1 gather(resource_type=CryoCrystal) -> started +11t [T 2.86 P 0.00 B 10.27]
t=904 A0 observe() -> ok +23t [T 2.30 P 0.00 B 10.02]
t=939 A1 observe() -> ok +35t [T 1.46 P 0.00 B 9.63]
t=955 A0 gather(resource_type=CryoCrystal) -> started +16t [T 1.06 P 0.00 B 9.45]
t=983 A1 gather(resource_type=CryoCrystal) -> started +27t [T 0.38 P 0.00 B 9.14]
t=1012 A0 observe() -> ok +28t [T 0.00 P 0.00 B 8.83]
t=1035 A1 observe() -> ok +23t [T 0.00 P 0.00 B 8.57]
t=1048 A0 move_to(target_zone=0) -> pending +13t [T 0.00 P 0.00 B 8.42]
t=1090 A1 move_to(target_zone=0) -> pending +41t [T 0.00 P 0.00 B 7.96]
