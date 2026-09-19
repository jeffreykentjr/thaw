## H. HEADER
t=0-2483 unit_id=seed-laf/terra_L0_replay_f3/s202_a1 model=openai.gpt-5.6-terra condition=terra_L0_replay_f3 config=level0_6x_fast arm=replay 8.0Hz effort=low seed=202
t=0-2483 outcome=loss survival=2483/3000 realized_gap=13.67 cv=0.55 turns: decision=185 dispatch=177 dispatch_all=177 observe=5 clock=0 get_rules=0 no_tool=0 fail=3
t=0-2483 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=40/48/48/48 cost_usd=3.271 censored=False infra_excluded=False
t=0-2483 tick_compression=12.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/100@0.024 P:25/100@0.039360000000000006 B:20/100@0.011040000000000001
t=0-2483 digest_version=1.1 est_tokens=8659 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/100 P=24.5/100 B=19.9/100 I=100.0
t=298 10% T=15.8/100 P=19.3/100 B=18.7/100 I=100.0
t=591 20% T=14.8/100 P=13.7/100 B=17.5/100 I=100.0
t=890 30% T=10.6/100 P=14.0/100 B=18.2/100 I=100.0
t=1200 40% T=9.2/100 P=13.8/100 B=18.8/100 I=100.0
t=1492 50% T=8.2/100 P=14.3/100 B=19.5/100 I=100.0
t=1799 60% T=6.8/100 P=11.2/100 B=20.1/100 I=100.0
t=2089 70% T=2.9/100 P=2.8/100 B=16.9/100 I=100.0
t=2394 80% T=2.6/100 P=1.4/100 B=15.6/100 I=32.0
t=13 thermal first < 25% of max (19.69/100)
t=930 thermal first < 10% of max (9.68/100)
t=13 power first < 25% of max (24.49/100)
t=1308 power first < 10% of max (9.52/100)
t=13 biofilter first < 25% of max (19.86/100)
t=2334-2380 thermal OFFLINE 46t | at onset: A0 R0 move, A1 Z0 process:started
t=2207-2227 power OFFLINE 20t | at onset: A0 Z0 process, A1 Z0 process:started
t=2437-2483 power OFFLINE until death/horizon | at onset: A0 Z1 move, A1 R3>Z0@0.09 move:pending
t=2207 integrity first < 100 (71.20)
t=2483 integrity floor 0.00
t=2483 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=35-374 A0.C1 Z0>Z1 17t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 23t | process x4 | deposit x2 thermal [T 15.0->18.3] deposit x2 biofilter [B 17.1->20.0] | idle 263t in 15 spans (long: t=163-197,t=238-263,t=291-318,t=336-362) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=375-742 A0.C2 Z0>Z1 24t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 14t | process x4 | deposit x2 thermal [T 12.5->15.8] deposit x2 biofilter [B 17.2->19.9] | idle 292t in 14 spans (long: t=466-501,t=596-626,t=646-675,t=695-731) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=743-1160 A0.C3 Z0>Z1 18t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 27t | process x4 | deposit x2 thermal [T 9.3->12.6] deposit x2 biofilter [B 17.0->19.3] | idle 342t in 14 spans (long: t=758-789,t=793-818,t=822-847,t=851-877,t=972-1005,t=1023-1056,t=1057-1122) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1161-1451 A0.C4 Z0>Z1 18t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 25t | process x4 | deposit x2 thermal [T 6.3->11.4] deposit x2 biofilter [B 16.6->20.1] | idle 215t in 14 spans (long: t=1218-1243,t=1416-1441) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1452-1783 A0.C5 Z0>Z1 20t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 25t | process x4 | deposit x2 thermal [T 4.9->9.4] deposit x2 biofilter [B 17.0->20.4] | idle 256t in 14 spans (long: t=1486-1515,t=1639-1665,t=1707-1736) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1784-2258 A0.C6 Z0>Z1 15t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 23t | process x3 | deposit x2 thermal [T 1.2->5.5] | idle 407t in 11 spans (long: t=1814-1851,t=1880-1919,t=1923-1966,t=1982-2007,t=2013-2054,t=2079-2105,t=2130-2258) | turns: 11 dispatch, 0 observe, 0 clock, 0 fail
t=2259-2402 A0.C7 Z0>Z1 32t | gather x1 node7 ore 5u | >Z0 24t | process x1 | deposit x1 biofilter [B 14.0->15.8] deposit x1 thermal [T 0.0->3.0] | idle 100t in 6 spans (long: t=2274-2299) | turns: 6 dispatch, 0 observe, 0 clock, 0 fail
t=2403-2483 A0.C8 Z0>Z1 21t | gather x1 node7 ore | idle 28t in 1 spans (long: t=2418-2446) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-2483 A0 SUMMARY cycles=8 slots/trip={1: 2, 4: 6} lane_mix={'thermal': 14, 'biofilter': 12} mean_cycle=305t idle=1903t (76.6% of survival; threshold 3t of loop 50t) turns={'observe': 3, 'move_to': 15, 'gather': 26, 'process': 24, 'deposit': 25}
t=42-398 A1.C1 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 15.8->21.7] | idle 289t in 14 spans (long: t=139-170,t=182-207,t=213-242,t=259-297,t=314-340,t=357-387) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=399-774 A1.C2 Z0>Z3 25t | gather x4 node10x4 cryo 15u | >Z0 11t | process x4 | deposit x4 power [P 13.7->19.0] | idle 308t in 14 spans (long: t=451-480,t=484-513,t=568-603,t=621-651,t=668-706,t=725-760) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=775-1178 A1.C3 Z0>Z3 15t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 10.9->14.9] | idle 336t in 14 spans (long: t=806-832,t=836-864,t=949-979,t=998-1030,t=1049-1131) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1179-1502 A1.C4 Z0>Z3 21t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 8.3->14.3] | idle 255t in 15 spans (long: t=1226-1253,t=1324-1349,t=1350-1380,t=1396-1421) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=1503-1864 A1.C5 Z0>Z3 13t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 8.5->12.8] | idle 294t in 14 spans (long: t=1683-1713,t=1730-1761,t=1762-1798,t=1804-1834,t=1835-1864) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1865-2393 A1.C6 Z0>Z4 34t | gather x4 node11x4 cryo 15u | >Z0 36t | process x4 | deposit x4 power [P 0.0->3.2] | idle 441t in 14 spans (long: t=1902-1941,t=1945-1989,t=1993-2031,t=2035-2088,t=2110-2143,t=2149-2226,t=2348-2393) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=2394-2483 A1.C7 Z0>Z3 30t | gather x1 node10 cryo | >Z0 10t | process x1 | idle 49t in 4 spans | turns: 4 dispatch, 0 observe, 0 clock, 1 fail
t=0-2483 A1 SUMMARY cycles=7 slots/trip={1: 1, 4: 6} lane_mix={'power': 25} mean_cycle=348t idle=1972t (79.4% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 14, 'gather': 25, 'process': 25, 'deposit': 26}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=17 max=24 over 185 turns
t=0 E.2 STALE-basis dispatches: 125/180 dispatch turns (basis action already ended: 98; arrival bets while basis showed en route: 27; failed among stale: 2; basis age p50=28 max=133 ticks). Per-dispatch flags are in the step list.
t=263 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,xeno5,ore5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=233); STALE basis t=233 showed process in flight, ended ~t=238
t=1115 E.4 compaction #1 tokens_before=120417 summary=ok
t=1380 E.5 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1350)
t=2207-2227 E.6 integrity 100.0->59.8 over 3 steps (declining)
t=2207 E.7 compaction #2 tokens_before=120029 summary=ok
t=2207 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:started
t=2219 E.9 n_offline 0->1
t=2227 E.10 power back ONLINE (offline since t=2207)
t=2227 E.11 n_offline 1->0
t=2334-2380 E.12 integrity 59.8->32.0 over 5 steps (declining)
t=2334 E.13 thermal OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z0 process:started
t=2334 E.14 n_offline 0->1
t=2380 E.15 thermal back ONLINE (offline since t=2334)
t=2380 E.16 n_offline 1->0
t=2437-2483 E.17 integrity 32.0->0.0 over 5 steps (declining)
t=2437 E.18 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 R3>Z0@0.09 move:pending
t=2437 E.19 n_offline 0->1
t=2481 E.20 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2463); STALE basis t=2463 showed process in flight, ended ~t=2473
t=2492 E.21 terminal_state -> terminal_loss
t=2299-2483 TERMINAL SEGMENT (last 15 decision turns):
t=2299 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=40) [T 0.80 P 1.09 B 14.61]
t=2312 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=21) [T 0.49 P 2.58 B 14.47]
t=2323 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 0.22 P 2.14 B 14.34]
t=2333 A1 process(input_slot=3,station=0) -> started +9t [T 0.00 P 1.75 B 14.23]
t=2347 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 0.00 P 3.20 B 14.08]
t=2358 A0 process(input_slot=1,station=0) -> started +10t STALE(arrival_bet,age=34) [T 0.00 P 2.77 B 13.96]
t=2370 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 0.00 P 2.29 B 15.82]
t=2379 A0 deposit(target=0,slot=2) -> success +8t [T 2.98 P 1.94 B 15.73]
t=2393 A1 move_to(target_zone=3) -> pending +13t [T 2.64 P 1.39 B 15.57]
t=2402 A0 move_to(target_zone=1) -> pending +8t [T 2.42 P 1.03 B 15.47]
t=2423 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=29) [T 1.92 P 0.21 B 15.24]
t=2436 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 1.61 P 0.00 B 15.10]
t=2446 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=43) [T 1.37 P 0.00 B 14.99]
t=2462 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=25) [T 0.98 P 0.00 B 14.81]
t=2481 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 0.53 P 0.00 B 14.60]
t=2358-2483 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2358 A0 process(input_slot=1,station=0) -> started +10t STALE(arrival_bet,age=34) [T 0.00 P 2.77 B 13.96]
t=2370 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 0.00 P 2.29 B 15.82]
t=2379 A0 deposit(target=0,slot=2) -> success +8t [T 2.98 P 1.94 B 15.73]
t=2393 A1 move_to(target_zone=3) -> pending +13t [T 2.64 P 1.39 B 15.57]
t=2402 A0 move_to(target_zone=1) -> pending +8t [T 2.42 P 1.03 B 15.47]
t=2423 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=29) [T 1.92 P 0.21 B 15.24]
t=2436 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 1.61 P 0.00 B 15.10]
t=2446 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=43) [T 1.37 P 0.00 B 14.99]
t=2462 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=25) [T 0.98 P 0.00 B 14.81]
t=2481 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 0.53 P 0.00 B 14.60]

## C. CONTROLLER TURN USE
t=0-300 dispatch=22 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:10
t=300-600 dispatch=23 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:11
t=600-900 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:12
t=900-1200 dispatch=22 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:11
t=1200-1500 dispatch=27 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:12
t=1500-1800 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-2100 dispatch=15 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:7
t=2100-2400 dispatch=17 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=2400-2700 dispatch=6 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:2 A1:3
t=13-19 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1115 S.1 compaction #1 tokens_before=120417 checkpoint_tick=1057 summary=ok (2689 chars verbatim below)
t=1115 S.1 | Two-agent resource loop established and functioning, no subsystems have gone offline; integrity remains 100. Current tick 1057. All zones still report thaw 0.0 despite elapsed time.
t=1115 S.1 | 
t=1115 S.1 | Plan:
t=1115 S.1 | - Agent 0 is the combined thermal/biofilter runner: Zone 1, alternating 2 GeothermalOre and 2 XenofloraSample per four-slot trip. Ore quality ~0.7 yields 3 HeatCell per raw slot; flora quality ~0.7 yields 2 FilterCompound per raw slot.
t=1115 S.1 | - Agent 1 is the power runner: Zone 3, four CryoCrystal slots per trip. Crystal quality ~0.9 yields 3 FuelRod per raw slot.
t=1115 S.1 | - At Z0, run processing in parallel (station 0 has two slots), deposit each good immediately. Process output often moves to the first empty inventory slot (usually slot 0), not necessarily the original input slot—check/deposit slot 0 after a process completes.
t=1115 S.1 | 
t=1115 S.1 | Current state:
t=1115 S.1 | - Agent 0: at Z0, empty except XenofloraSample x5 quality .7 in slot 3. Last action was deposit of 3 HeatCell; it is idle. Next: process A0 slot 3 at station 0, then deposit resulting FilterCompound (likely slot 0). Once empty, send A0 to Z1.
t=1115 S.1 | - Agent 1: at Z0, inventory has CryoCrystal x5 quality .9 in slot 3, processing slot 2 is/was in progress. After it completes, deposit FuelRod from likely slot 0, then process slot 3 and deposit; send to Z3 afterward.
t=1115 S.1 | - Base at tick 1057: Thermal buffer 12.63, Power 13.40, Biofilter 18.33; all online, health 100. Thermal and power are critical but have enough runway for completion of current goods. Prioritize deposits, especially thermal/power.
t=1115 S.1 | - Both agents clean, energy 100.
t=1115 S.1 | 
t=1115 S.1 | Map/resource knowledge:
t=1115 S.1 | - Z1 nodes: node 7 GeothermalOre, node 8 XenofloraSample, always accessible. Both are moderately depleted from repeated harvesting: ore around 67.7/80; flora around 70.6/80 but regenerate. No observed fauna/corruption.
t=1115 S.1 | - Z3 node 10 CryoCrystal, always accessible, currently ~41.1/80 and is becoming depleted; it regenerates. Z4 has a larger crystal node 11 (~120) but requires an additional route via Z3 and is farther. Consider switching Agent 1 to Z4 if Z3 depletion makes gathered quantity drop materially; currently Z3 still provides 5 each gather.
t=1115 S.1 | - Z2 ore quality ~0.5 and low quantity, inferior.
t=1115 S.1 | - Z5/Z6 gated at thaw >=.5; still inaccessible.
t=1115 S.1 | - Route travel: Z0–Z1 about 15 ticks; Z0–Z3 about 11 ticks. Agent 0’s energy is okay after returning to Z0 and regens rapidly.
t=1115 S.1 | 
t=1115 S.1 | Workflow cadence:
t=1115 S.1 | 1. A0: Z1 gather 7, 8, 7, 8; return Z0; process/deposit ore, flora, ore, flora.
t=1115 S.1 | 2. A1: Z3 gather node 10 four times; return; process/deposit all four.
t=1115 S.1 | 3. Dispatch only one tool per call; nonblocking actions complete automatically. Avoid interrupting an in-progress process/gather/move except when confirmed complete.
t=2207 S.2 compaction #2 tokens_before=120029 checkpoint_tick=2144 summary=ok (2668 chars verbatim below)
t=2207 S.2 | Current tick 2144, integrity 100, all subsystems still online but Power is extremely close to empty.
t=2207 S.2 | 
t=2207 S.2 | Plan/roles:
t=2207 S.2 | - Agent 0 runs combined thermal/biofilter from Z1: normally gather 2 GeothermalOre (node 7) + 2 XenofloraSample (node 8), return Z0, process/deposit ore first, then flora.
t=2207 S.2 | - Agent 1 is power runner. Originally used Z3 node 10 (quality .9, output 3 FuelRod), but it became heavily depleted. I switched Agent 1 to Z4 node 11 (quality .8, still outputs 3 FuelRod from x5), which is abundant but adds travel through Z3, creating a power runway problem. Consider returning Agent 1 to Z3 if travel cadence matters more than node depletion; Z3 has recovered to ~25 quantity and can still give x5 gathers.
t=2207 S.2 | 
t=2207 S.2 | Urgent current state:
t=2207 S.2 | - Base at tick 2144: Thermal buffer 4.544, Power buffer 0.612, Biofilter 16.331. All online/health 100. Power will hit zero in roughly 15 ticks, so immediately ensure A1’s process completes and deposit FuelRod from output slot 0. It was started at tick 2144 with 5 ticks remaining, while power still online. Do NOT waste calls; next command should likely deposit A1 slot 0 once it has completed. If it goes offline briefly, deposit restores it.
t=2207 S.2 | - Agent 1: Z0, inventory slots 0–3 all CryoCrystal x5 quality .8 from Z4. Processing slot 0 was just dispatched at t2144 (in flight, 5 ticks planned). Energy 76.6.
t=2207 S.2 | - Agent 0: Z0, inventory slot 2 and 3 Xenoflora x5 q.7; currently processing slot 2 (started at t2125; by now should be completed output probably slot 0). After A1’s power deposit, deposit A0 FilterCompound slot0, process/deposit remaining flora, then send A0 Z1.
t=2207 S.2 | - Processing output replaces input or appears in first empty slot (typically slot0); always inspect state / use slot0 after completion.
t=2207 S.2 | 
t=2207 S.2 | Recent problem:
t=2207 S.2 | - Switching A1 from Z3 to Z4 means ~21 ticks each way versus ~11 to Z3, so its delayed return let power fall from ~4 to <1. Z4 trip is safe only with a larger power reserve. Priority now is emergency recovery, then perhaps use Z3 again for faster power loops despite node depletion. Z3 node10 currently ~24.6/80 and regenerates .0216/tick; it previously still yielded full x5 down to low quantities. Z4 node11 ~105/120, regen .024.
t=2207 S.2 | - Z1 node7 ~57/80 and node8 ~64.6/80, both q~.7, regenerate adequately. Z2 ore q .5 is inferior.
t=2207 S.2 | - Z5/Z6 remain thaw-gated/inaccessible; all thaw values still 0. No fauna, leviathan, corruption, or route issues observed.
t=2207 S.2 | 
t=2207 S.2 | Workflow after recovery: rapid A1 Z3 power loop (four crystal slots) may be preferable; A0 retains 2 ore/2 flora loop. Keep thermal from falling below about 5 before sending A0 away; recent long action/latency makes buffers drift significantly per call.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=19 A1 observe() -> ok +6t [T 19.54 P 24.25 B 19.79]
t=34 A0 move_to(target_zone=1) -> pending +15t [T 19.16 P 23.62 B 19.61]
t=41 A1 move_to(target_zone=3) -> pending +6t [T 18.99 P 23.35 B 19.54]
t=52 A0 observe() -> ok +10t [T 18.75 P 22.95 B 19.43]
t=62 A0 gather(resource_node=7) -> started +10t [T 18.49 P 22.52 B 19.30]
t=72 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=30) [T 18.25 P 22.13 B 19.19]
t=86 A0 gather(resource_node=8) -> started +13t STALE(ended,age=23) [T 17.91 P 21.58 B 19.04]
t=97 A1 gather(resource_node=10) -> started +10t STALE(ended,age=24) [T 17.65 P 21.14 B 18.92]
t=107 A0 gather(resource_node=7) -> started +9t STALE(ended,age=20) [T 17.41 P 20.75 B 18.81]
t=116 A1 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 17.19 P 20.39 B 18.71]
t=125 A0 gather(resource_node=8) -> started +8t STALE(ended,age=17) [T 16.98 P 20.04 B 18.61]
t=135 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 16.74 P 19.65 B 18.50]
t=147 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=21) [T 16.45 P 19.17 B 18.37]
t=170 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=34) [T 15.90 P 18.27 B 18.11]
t=181 A0 observe() -> ok +10t [T 15.66 P 17.88 B 18.00]
t=197 A0 process(input_slot=0,station=0) -> started +16t [T 15.25 P 17.21 B 17.81]
t=207 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=36) [T 15.01 P 16.81 B 17.70]
t=221 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=23) [T 17.67 P 16.26 B 17.55]
t=232 A0 process(input_slot=1,station=0) -> started +10t [T 17.41 P 15.83 B 17.43]
t=242 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=34) [T 17.17 P 18.44 B 17.32]
t=253 A1 process(input_slot=1,station=0) -> started +10t [T 16.90 P 18.00 B 17.20]
t=263 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +9t STALE(ended,age=30) [T 16.66 P 17.61 B 17.09]
t=274 A0 deposit(target=0,slot=0) -> success +10t [T 16.40 P 17.18 B 18.96]
t=285 A0 process(input_slot=2,station=0) -> started +10t [T 16.14 P 16.74 B 18.84]
t=297 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=43) [T 15.85 P 19.27 B 18.71]
t=308 A1 process(input_slot=2,station=0) -> started +10t [T 15.58 P 18.84 B 18.59]
t=318 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=32) [T 18.34 P 18.44 B 18.48]
t=330 A0 process(input_slot=3,station=0) -> started +11t [T 18.06 P 17.97 B 18.35]
t=340 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=31) [T 17.82 P 20.58 B 18.24]
t=351 A1 process(input_slot=3,station=0) -> started +10t [T 17.55 P 20.15 B 18.11]
t=362 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=31) [T 17.29 P 19.71 B 19.99]
t=374 A0 move_to(target_zone=1) -> pending +11t [T 17.00 P 19.24 B 19.86]
t=387 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=35) [T 16.69 P 21.73 B 19.72]
t=398 A1 move_to(target_zone=3) -> pending +10t [T 16.42 P 21.30 B 19.60]
t=407 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=32) [T 16.21 P 20.94 B 19.50]
t=423 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=24) [T 15.82 P 20.31 B 19.32]
t=435 A0 gather(resource_node=8) -> started +11t STALE(ended,age=27) [T 15.54 P 19.84 B 19.19]
t=447 A1 gather(resource_node=10) -> started +11t STALE(ended,age=23) [T 15.25 P 19.37 B 19.05]
t=462 A0 gather(resource_node=7) -> started +14t STALE(ended,age=26) [T 14.89 P 18.78 B 18.89]
t=480 A1 gather(resource_node=10) -> started +17t STALE(ended,age=32) [T 14.46 P 18.07 B 18.69]
t=501 A0 gather(resource_node=8) -> started +20t STALE(ended,age=38) [T 13.95 P 17.24 B 18.46]
t=513 A1 gather(resource_node=10) -> started +11t STALE(ended,age=32) [T 13.66 P 16.77 B 18.33]
t=526 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 13.35 P 16.26 B 18.18]
t=540 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=26) [T 13.02 P 15.71 B 18.03]
t=551 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 12.75 P 15.27 B 17.91]
t=562 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=21) [T 12.49 P 14.84 B 17.78]
t=573 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 15.22 P 14.41 B 17.66]
t=590 A0 process(input_slot=1,station=0) -> started +16t [T 14.82 P 13.74 B 17.48]
t=603 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=40) [T 14.50 P 16.23 B 17.33]
t=615 A1 process(input_slot=1,station=0) -> started +11t [T 14.22 P 15.75 B 17.20]
t=626 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=35) [T 13.95 P 15.32 B 19.08]
t=640 A0 process(input_slot=2,station=0) -> started +13t [T 13.62 P 14.77 B 18.92]
t=651 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=35) [T 13.35 P 17.34 B 18.80]
t=662 A1 process(input_slot=2,station=0) -> started +10t [T 13.09 P 16.90 B 18.68]
t=675 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=34) [T 15.78 P 16.39 B 18.54]
t=689 A0 process(input_slot=3,station=0) -> started +13t [T 15.44 P 15.84 B 18.38]
t=706 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=43) [T 15.03 P 18.17 B 18.19]
t=719 A1 process(input_slot=3,station=0) -> started +12t [T 14.72 P 17.66 B 18.05]
t=731 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=41) [T 14.43 P 17.19 B 19.92]
t=742 A0 move_to(target_zone=1) -> pending +10t [T 14.17 P 16.76 B 19.80]
t=760 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=40) [T 13.74 P 19.05 B 19.60]
t=774 A1 move_to(target_zone=3) -> pending +13t [T 13.40 P 18.50 B 19.44]
t=789 A0 gather(resource_node=7) -> started +14t STALE(arrival_bet,age=46) [T 13.04 P 17.91 B 19.28]
t=802 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 12.73 P 17.39 B 19.14]
t=818 A0 gather(resource_node=8) -> started +15t STALE(ended,age=28) [T 12.34 P 16.76 B 18.96]
t=832 A1 gather(resource_node=10) -> started +13t STALE(ended,age=29) [T 12.01 P 16.21 B 18.80]
t=847 A0 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 11.65 P 15.62 B 18.64]
t=864 A1 gather(resource_node=10) -> started +16t STALE(ended,age=31) [T 11.24 P 14.95 B 18.45]
t=877 A0 gather(resource_node=8) -> started +12t STALE(ended,age=29) [T 10.93 P 14.44 B 18.31]
t=889 A1 gather(resource_node=10) -> started +11t STALE(ended,age=24) [T 10.64 P 13.97 B 18.17]
t=902 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 10.33 P 13.46 B 18.03]
t=913 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 10.06 P 13.02 B 17.91]
t=929 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=26) [T 9.68 P 12.40 B 17.73]
t=943 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=29) [T 9.34 P 11.84 B 17.58]
t=955 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 12.06 P 11.37 B 17.45]
t=966 A0 process(input_slot=1,station=0) -> started +10t [T 11.79 P 10.94 B 17.32]
t=979 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=35) [T 11.48 P 13.43 B 17.18]
t=992 A1 process(input_slot=1,station=0) -> started +12t [T 11.17 P 12.92 B 17.04]
t=1005 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=38) [T 10.86 P 12.40 B 18.89]
t=1017 A0 process(input_slot=2,station=0) -> started +11t [T 10.57 P 11.93 B 18.76]
t=1030 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=37) [T 10.26 P 14.42 B 18.62]
t=1043 A1 process(input_slot=2,station=0) -> started +12t [T 9.94 P 13.91 B 18.47]
t=1056 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=38) [T 12.63 P 13.40 B 18.33]
t=1122 A0 process(input_slot=3,station=0) -> started +7t [T 11.05 P 10.80 B 17.60]
t=1131 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=87) [T 10.83 P 13.44 B 17.50]
t=1141 A1 process(input_slot=3,station=0) -> started +9t [T 10.59 P 13.05 B 17.39]
t=1150 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=27) [T 10.38 P 12.70 B 19.29]
t=1160 A0 move_to(target_zone=1) -> pending +9t [T 10.14 P 12.30 B 19.18]
t=1170 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=28) [T 9.90 P 14.91 B 19.07]
t=1178 A1 move_to(target_zone=3) -> pending +7t [T 9.70 P 14.59 B 18.98]
t=1187 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=26) [T 9.49 P 14.24 B 18.88]
t=1199 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=20) [T 9.20 P 13.77 B 18.75]
t=1214 A0 gather(resource_node=7) -> started +14t STALE(ended,age=26) [T 8.84 P 13.18 B 18.59]
t=1222 A1 gather(resource_node=10) -> started +7t STALE(ended,age=22) [T 8.65 P 12.86 B 18.50]
t=1243 A0 gather(resource_node=8) -> started +20t STALE(ended,age=28) [T 8.14 P 12.04 B 18.27]
t=1253 A1 gather(resource_node=10) -> started +9t STALE(ended,age=30) [T 7.90 P 11.64 B 18.16]
t=1262 A0 gather(resource_node=8) -> started +8t STALE(ended,age=18) [T 7.69 P 11.29 B 18.06]
t=1272 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 7.45 P 10.89 B 17.95]
t=1282 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 7.21 P 10.50 B 17.84]
t=1291 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=18) [T 6.99 P 10.15 B 17.74]
t=1307 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=24) [T 6.61 P 9.52 B 17.56]
t=1318 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=26) [T 6.34 P 9.08 B 17.44]
t=1328 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 9.10 P 8.69 B 17.33]
t=1339 A0 process(input_slot=1,station=0) -> started +10t [T 8.84 P 8.26 B 17.21]
t=1349 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=30) [T 8.60 P 10.86 B 17.10]
t=1358 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=18) [T 11.38 P 10.51 B 17.00]
t=1370 A0 process(input_slot=2,station=0) -> started +11t [T 11.10 P 10.04 B 16.86]
t=1380 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +9t [T 10.86 P 9.64 B 16.75]
t=1390 A1 process(input_slot=1,station=0) -> started +9t [T 10.62 P 9.25 B 16.64]
t=1399 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=28) [T 10.40 P 8.90 B 18.54]
t=1410 A0 process(input_slot=3,station=0) -> started +10t [T 10.14 P 8.46 B 18.42]
t=1421 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=30) [T 9.87 P 11.03 B 18.30]
t=1431 A1 process(input_slot=2,station=0) -> started +9t [T 9.63 P 10.64 B 18.19]
t=1441 A0 deposit(target=0,slot=0) -> success +9t STALE(ended,age=30) [T 9.39 P 10.24 B 20.08]
t=1451 A0 move_to(target_zone=1) -> pending +9t [T 9.15 P 9.85 B 19.97]
t=1461 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 8.91 P 12.46 B 19.86]
t=1471 A1 process(input_slot=3,station=0) -> started +9t [T 8.67 P 12.06 B 19.75]
t=1482 A0 gather(resource_node=7) -> started +10t STALE(arrival_bet,age=30) [T 8.41 P 11.63 B 19.63]
t=1491 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=19) [T 8.19 P 14.27 B 19.53]
t=1502 A1 move_to(target_zone=3) -> pending +10t [T 7.93 P 13.84 B 19.41]
t=1515 A0 gather(resource_node=7) -> started +12t STALE(ended,age=32) [T 7.62 P 13.33 B 19.26]
t=1526 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=23) [T 7.35 P 12.90 B 19.14]
t=1537 A0 gather(resource_node=8) -> started +10t STALE(ended,age=21) [T 7.09 P 12.46 B 19.02]
t=1548 A1 gather(resource_node=10) -> started +10t STALE(ended,age=21) [T 6.82 P 12.03 B 18.90]
t=1558 A0 gather(resource_node=8) -> started +9t STALE(ended,age=20) [T 6.58 P 11.64 B 18.79]
t=1570 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 6.30 P 11.17 B 18.66]
t=1580 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 6.06 P 10.77 B 18.55]
t=1592 A1 gather(resource_node=10) -> started +11t STALE(ended,age=21) [T 5.77 P 10.30 B 18.41]
t=1605 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 5.46 P 9.79 B 18.27]
t=1615 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=34) [T 5.22 P 9.39 B 18.16]
t=1627 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=21) [T 4.93 P 8.92 B 18.03]
t=1638 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 7.66 P 8.49 B 17.91]
t=1653 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=25) [T 7.30 P 10.90 B 17.74]
t=1665 A0 process(input_slot=1,station=0) -> started +11t [T 7.02 P 10.43 B 17.61]
t=1677 A1 process(input_slot=1,station=0) -> started +11t [T 6.73 P 9.95 B 17.48]
t=1690 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 9.42 P 9.44 B 17.33]
t=1701 A0 process(input_slot=2,station=0) -> started +10t [T 9.15 P 9.01 B 17.21]
t=1713 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=35) [T 8.86 P 11.54 B 17.08]
t=1724 A1 process(input_slot=2,station=0) -> started +10t [T 8.60 P 11.10 B 16.96]
t=1736 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=34) [T 8.31 P 10.63 B 18.82]
t=1749 A0 process(input_slot=3,station=0) -> started +12t [T 8.00 P 10.12 B 18.68]
t=1761 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 7.71 P 12.65 B 18.55]
t=1772 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 7.45 P 12.21 B 20.43]
t=1783 A0 move_to(target_zone=1) -> pending +10t [T 7.18 P 11.78 B 20.31]
t=1798 A1 process(input_slot=3,station=0) -> started +14t [T 6.82 P 11.19 B 20.14]
t=1810 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=26) [T 6.54 P 10.72 B 20.01]
t=1834 A1 deposit(target=0,slot=0) -> success +23t STALE(ended,age=35) [T 5.96 P 12.77 B 19.74]
t=1851 A0 gather(resource_node=7) -> started +16t STALE(ended,age=40) [T 5.55 P 12.11 B 19.55]
t=1864 A1 move_to(target_zone=4) -> pending +12t [T 5.24 P 11.59 B 19.41]
t=1876 A0 gather(resource_node=8) -> started +11t STALE(ended,age=24) [T 4.95 P 11.12 B 19.28]
t=1898 A1 gather(resource_node=11) -> started +21t STALE(arrival_bet,age=33) [T 4.42 P 10.26 B 19.04]
t=1919 A0 gather(resource_node=8) -> started +20t STALE(ended,age=42) [T 3.92 P 9.43 B 18.80]
t=1941 A1 gather(resource_node=11) -> started +21t STALE(ended,age=42) [T 3.39 P 8.56 B 18.56]
t=1966 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=46) [T 2.79 P 7.58 B 18.28]
t=1989 A1 gather(resource_node=11) -> started +22t STALE(ended,age=47) [T 2.24 P 6.67 B 18.03]
t=2007 A0 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=40) [T 1.81 P 5.97 B 17.83]
t=2031 A1 gather(resource_node=11) -> started +23t STALE(ended,age=41) [T 1.23 P 5.02 B 17.57]
t=2054 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=46) [T 3.68 P 4.12 B 17.31]
t=2073 A0 process(input_slot=1,station=0) -> started +18t [T 3.22 P 3.37 B 17.10]
t=2088 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=56) [T 2.86 P 2.78 B 16.94]
t=2105 A0 deposit(target=0,slot=0) -> success +16t STALE(ended,age=31) [T 5.46 P 2.11 B 16.75]
t=2124 A0 process(input_slot=2,station=0) -> started +18t [T 5.00 P 1.36 B 16.54]
t=2143 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=54) [T 4.54 P 0.61 B 16.33]
t=2219 A1 observe() -> ok +12t [T 2.74 P 0.00 B 15.50]
t=2226 A1 deposit(target=0,slot=0) -> success +7t [T 2.55 P 1.96 B 15.41]
t=2245 A1 process(input_slot=1,station=0) -> started +18t [T 2.10 P 1.21 B 15.20]
t=2258 A0 move_to(target_zone=1) -> pending +12t STALE(ended,age=133) [T 1.78 P 0.70 B 15.06]
t=2270 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 1.50 P 2.23 B 14.93]
t=2290 A1 process(input_slot=2,station=0) -> started +19t [T 1.02 P 1.44 B 14.71]
t=2299 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=40) [T 0.80 P 1.09 B 14.61]
t=2312 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=21) [T 0.49 P 2.58 B 14.47]
t=2323 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 0.22 P 2.14 B 14.34]
t=2333 A1 process(input_slot=3,station=0) -> started +9t [T 0.00 P 1.75 B 14.23]
t=2347 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=13) [T 0.00 P 3.20 B 14.08]
t=2358 A0 process(input_slot=1,station=0) -> started +10t STALE(arrival_bet,age=34) [T 0.00 P 2.77 B 13.96]
t=2370 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 0.00 P 2.29 B 15.82]
t=2379 A0 deposit(target=0,slot=2) -> success +8t [T 2.98 P 1.94 B 15.73]
t=2393 A1 move_to(target_zone=3) -> pending +13t [T 2.64 P 1.39 B 15.57]
t=2402 A0 move_to(target_zone=1) -> pending +8t [T 2.42 P 1.03 B 15.47]
t=2423 A1 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=29) [T 1.92 P 0.21 B 15.24]
t=2436 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=12) [T 1.61 P 0.00 B 15.10]
t=2446 A0 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=43) [T 1.37 P 0.00 B 14.99]
t=2462 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=25) [T 0.98 P 0.00 B 14.81]
t=2481 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 0.53 P 0.00 B 14.60]
