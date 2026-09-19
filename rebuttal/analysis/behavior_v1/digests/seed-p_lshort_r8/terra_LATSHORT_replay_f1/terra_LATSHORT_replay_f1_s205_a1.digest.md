## H. HEADER
t=0-2445 unit_id=seed-p_lshort_r8/terra_LATSHORT_replay_f1/s205_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 8.0Hz effort=low seed=205
t=0-2445 outcome=loss survival=2445/3500 realized_gap=16.19 cv=0.70 turns: decision=167 dispatch=149 dispatch_all=149 observe=17 clock=0 get_rules=0 no_tool=0 fail=1
t=0-2445 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=35/38/38/38 cost_usd=3.099 censored=False infra_excluded=False
t=0-2445 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-2445 digest_version=1.1 est_tokens=7750 compressed=none warnings=0

## M. BUFFER MILESTONES
t=11 0% T=19.7/21 P=24.6/30 B=19.9/20 I=100.0
t=340 10% T=17.8/21 P=20.6/30 B=18.2/20 I=100.0
t=686 20% T=15.5/21 P=16.0/30 B=16.4/20 I=100.0
t=1041 30% T=13.0/21 P=11.0/30 B=14.5/20 I=100.0
t=1399 40% T=4.4/21 P=5.9/30 B=16.6/20 I=100.0
t=1736 50% T=8.3/21 P=4.7/30 B=12.8/20 I=100.0
t=2099 60% T=2.6/21 P=0.0/30(OFF) B=10.8/20 I=86.0
t=1374 thermal first < 25% of max (5.02/21)
t=2005 thermal first < 10% of max (1.88/21)
t=1374 power first < 25% of max (6.92/30)
t=1787 power first < 10% of max (2.66/30)
t=2216-2251 thermal OFFLINE 35t | at onset: A0 Z0 process, A1 Z0 process:success
t=2401-2445 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1870-1885 power OFFLINE 15t | at onset: A0 Z0 move, A1 Z0 process:success
t=2040-2235 power OFFLINE 195t | at onset: A0 Z0 deposit, A1 Z0 process:started
t=2339-2445 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=1870 integrity first < 100 (97.60)
t=2445 integrity floor 0.00
t=2445 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=27-397 A0.C1 Z0>Z1 17t | gather x4 node7x2 node8x2 ore/xeno 15u | >Z0 22t | process x4 | deposit x2 thermal [T 14.9->19.2] deposit x2 biofilter [B 16.5->19.9] | idle 294t in 15 spans (long: t=55-91) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=398-790 A0.C2 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 22t | process x4 | deposit x4 thermal [T 12.0->19.8] | idle 317t in 14 spans (long: t=486-515,t=644-670,t=676-703,t=704-732,t=760-790) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=791-1233 A0.C3 Z0>Z1 27t | gather x4 node8x4 xeno 15u | >Z0 27t | process x4 | deposit x4 biofilter [B 12.8->18.5] | idle 367t in 14 spans (long: t=834-859,t=953-985,t=991-1026,t=1027-1057,t=1063-1144,t=1196-1223) | turns: 14 dispatch, 2 observe, 0 clock, 0 fail
t=1234-1626 A0.C4 Z0>Z1 14t | gather x4 node7x4 ore 15u | >Z0 20t | process x4 | deposit x4 thermal [T 3.7->12.1] | idle 317t in 14 spans (long: t=1335-1387,t=1521-1552,t=1578-1626) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1627-2113 A0.C5 Z0>Z1 88t | gather x3 node8x3 xeno 10u | >Z0 16t | process x1 | deposit x1 biofilter [B 10.5->12.3] | idle 436t in 7 spans (long: t=1642-1735,t=1739-1770,t=1774-1803,t=1807-1837,t=1853-1936,t=1963-2113) | turns: 7 dispatch, 0 observe, 0 clock, 0 fail
t=2114-2264 A0.C6 Z0>Z1 26t | gather x1 node7 ore 10u | >Z0 16t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 103t in 5 spans (long: t=2212-2250) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=2265-2445 A0.C7 Z0>Z1 27t | gather x1 node7 ore 10u | >Z0 91t | process x1 | idle 139t in 3 spans (long: t=2295-2338,t=2354-2439) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-2445 A0 SUMMARY cycles=7 slots/trip={1: 2, 3: 1, 4: 4} lane_mix={'thermal': 12, 'biofilter': 9} mean_cycle=345t idle=1973t (80.7% of survival; threshold 3t of loop 50t) turns={'observe': 8, 'move_to': 14, 'gather': 21, 'process': 19, 'deposit': 19}
t=34-409 A1.C1 Z0>Z3 10t | gather x4 node10x4 cryo 15u | >Z0 10t | process x4 | deposit x4 power [P 16.1->21.9] | idle 308t in 14 spans (long: t=45-75,t=104-129,t=264-295,t=384-409) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=410-801 A1.C2 Z0>Z3 22t | gather x4 node10x4 cryo 15u | >Z0 12t | process x4 | deposit x4 power [P 13.6->18.4] | idle 324t in 14 spans (long: t=500-527,t=658-685,t=691-717,t=718-745,t=751-776) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=802-1211 A1.C3 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 14t | process x4 | deposit x4 power [P 9.6->13.7] | idle 342t in 14 spans (long: t=813-844,t=962-999,t=1012-1040,t=1046-1125) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1212-1714 A1.C4 Z0>Z3 12t | gather x4 node10x4 cryo 20u | >Z0 14t | process x4 | deposit x4 power [P 5.2->10.1] | idle 435t in 14 spans (long: t=1270-1295,t=1323-1373,t=1428-1461,t=1539-1565,t=1571-1596,t=1597-1714) | turns: 14 dispatch, 1 observe, 0 clock, 0 fail
t=1715-1950 A1.C5 Z0>Z3 21t | gather x2 node10x2 cryo 5u | >Z0 18t | process x2 | deposit x2 power [P 0.0->4.5] | idle 190t in 8 spans (long: t=1754-1786,t=1790-1819,t=1859-1884,t=1921-1950) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1951-2098 A1.C6 Z0>Z1 26t | gather x1 node7 ore 5u | >Z0 20t | process x1 | deposit x1 thermal [T 0.4->3.0] | idle 100t in 5 spans (long: t=2050-2082) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=2099-2277 A1.C7 Z0>Z3 15t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 139t in 5 spans (long: t=2193-2234,t=2235-2277) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2278-2445 A1.C8 Z0>Z3 14t | gather x1 node10 cryo | >Z0 10t | idle 136t in 2 spans (long: t=2312-2429) | turns: 3 dispatch, 0 observe, 0 clock, 0 fail
t=0-2445 A1 SUMMARY cycles=8 slots/trip={1: 3, 2: 1, 4: 4} lane_mix={'power': 20, 'thermal': 1} mean_cycle=300t idle=1974t (80.7% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 16, 'gather': 21, 'process': 20, 'deposit': 20}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=17 max=87 over 167 turns
t=0 E.2 STALE-basis dispatches: 95/150 dispatch turns (basis action already ended: 75; arrival bets while basis showed en route: 20; failed among stale: 1; basis age p50=26 max=120 ticks). Per-dispatch flags are in the step list.
t=269 E.3 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=246); STALE basis t=246 showed process in flight, ended ~t=251
t=1119 E.4 compaction #1 tokens_before=120081 summary=ok
t=1870-1885 E.5 integrity 100.0->95.5 over 2 steps (declining)
t=1870 E.6 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z0 process:success
t=1870 E.7 n_offline 0->1
t=1885 E.8 power back ONLINE (offline since t=1870)
t=1885 E.9 n_offline 1->0
t=2040-2251 E.10 integrity 95.5->51.7 over 15 steps (declining)
t=2040 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:started
t=2040 E.12 n_offline 0->1
t=2216 E.13 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=2216 E.14 n_offline 1->2
t=2235 E.15 power back ONLINE (offline since t=2040)
t=2235 E.16 n_offline 2->1
t=2251 E.17 thermal back ONLINE (offline since t=2216)
t=2251 E.18 n_offline 1->0
t=2339-2445 E.19 integrity 51.7->0.0 over 5 steps (declining)
t=2339 E.20 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=2339 E.21 n_offline 0->1
t=2401 E.22 compaction #2 tokens_before=121253 summary=ok
t=2401 E.23 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z3 gather
t=2430 E.24 n_offline 1->2
t=2450 E.25 terminal_state -> terminal_loss
t=2139-2445 TERMINAL SEGMENT (last 15 decision turns):
t=2139 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 1.64 P 0.00 B 10.37]
t=2151 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 1.35 P 0.00 B 10.24]
t=2166 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=26) [T 0.99 P 0.00 B 10.08]
t=2182 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=30) [T 0.61 P 0.00 B 9.90]
t=2201 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=34) [T 0.15 P 0.00 B 9.69]
t=2216 A1 observe() -> ok +14t [T 0.00 P 0.00 B 9.54]
t=2234 A1 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 9.33]
t=2250 A0 deposit(target=0,slot=3) -> success +15t STALE(ended,age=48) [T 2.98 P 2.33 B 9.15]
t=2264 A0 move_to(target_zone=1) -> pending +13t [T 2.64 P 1.78 B 9.00]
t=2277 A1 move_to(target_zone=3) -> pending +12t [T 2.33 P 1.27 B 8.85]
t=2291 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=26) [T 1.99 P 0.72 B 8.70]
t=2308 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=30) [T 1.58 P 0.05 B 8.51]
t=2338 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=46) [T 0.86 P 0.00 B 8.18]
t=2429 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=120) [T 0.00 P 0.00 B 7.17]
t=2439 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=100) [T 0.00 P 0.00 B 7.06]
t=2201-2445 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2201 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=34) [T 0.15 P 0.00 B 9.69]
t=2234 A1 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 9.33]
t=2250 A0 deposit(target=0,slot=3) -> success +15t STALE(ended,age=48) [T 2.98 P 2.33 B 9.15]
t=2264 A0 move_to(target_zone=1) -> pending +13t [T 2.64 P 1.78 B 9.00]
t=2277 A1 move_to(target_zone=3) -> pending +12t [T 2.33 P 1.27 B 8.85]
t=2291 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=26) [T 1.99 P 0.72 B 8.70]
t=2308 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=30) [T 1.58 P 0.05 B 8.51]
t=2338 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=46) [T 0.86 P 0.00 B 8.18]
t=2429 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=120) [T 0.00 P 0.00 B 7.17]
t=2439 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=100) [T 0.00 P 0.00 B 7.06]

## C. CONTROLLER TURN USE
t=0-350 dispatch=25 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:12
t=350-700 dispatch=26 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=700-1050 dispatch=23 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:12
t=1050-1400 dispatch=24 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:12
t=1400-1750 dispatch=18 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:8
t=1750-2100 dispatch=18 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:13
t=2100-2450 dispatch=16 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:7
t=11-17 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1119 S.1 compaction #1 tokens_before=120081 checkpoint_tick=1058 summary=ok (2553 chars verbatim below)
t=1119 S.1 | We are in endurance mode with 2 agents, latency replay/nonblocking. Objective is maintain three buffers. All zones remain frozen/thaw 0 at tick 1058, no fauna/leviathans/corruption observed. Integrity has stayed 100; no subsystem has gone offline.
t=1119 S.1 | 
t=1119 S.1 | Map/resources:
t=1119 S.1 | - Z1 (route 0 from Z0, ~15 ticks) has GeothermalOre node 7 and Xenoflora node 8, quality ~0.7. Ore was harvested heavily; current ~68/80 and regenerating. Flora current ~65/80 and regenerating.
t=1119 S.1 | - Z3 (route 3, ~11 ticks) has CryoCrystal node 10, quality ~0.9. It has been harvested heavily, current ~41/80 but regenerates. Z4 has a larger crystal node but requires extra route travel; have not used.
t=1119 S.1 | - Z2 ore quality ~0.5. Z5/Z6 resources still thaw-gated (thaw 0).
t=1119 S.1 | Recipes/yields: 5 raw @.7 -> 3 HeatCell or 2 FilterCompound; 5 crystal @.9 -> 3 FuelRod. Process output tends to relocate to first empty slot (usually slot 0), so deposit that slot, not necessarily input slot.
t=1119 S.1 | 
t=1119 S.1 | Current tick 1058:
t=1119 S.1 | - Base: integrity 100. Thermal 12.61/21, Power 10.36/30 (lowest/runway priority), Biofilter 14.32/20. All online.
t=1119 S.1 | - Agent 0 is in Z0, clean/full energy, inventory: slots 1,2,3 XenofloraSample x5 q.7; slot0 empty. It just started processing slot1 at tick1058 (5 ticks). This is in flight: do not interrupt. Its role has shifted toward biofilter, though thermal is now relatively low too.
t=1119 S.1 | - Agent 1 is in Z0, clean/full energy, inventory: slots1,2,3 CryoCrystal x5 q.9; slot0 empty. It started processing slot1 at tick1041 and should have completed long ago; it has not yet been deposited. Its role is power and is urgent.
t=1119 S.1 | - Two processing stations/open slots allow agents to process concurrently.
t=1119 S.1 | 
t=1119 S.1 | Immediate plan:
t=1119 S.1 | 1. Let actions finish safely with observe if needed; Agent1 should have FuelRod output in slot0, immediately deposit slot0 to lift Power. Agent0 should then have FilterCompound output in slot0; deposit it.
t=1119 S.1 | 2. Continue processing/depositing remaining Agent1 crystals repeatedly, prioritizing Power buffer back toward 25–30. Process Agent0 flora in parallel and deposit bio outputs toward cap.
t=1119 S.1 | 3. After inventories empty, send Agent1 Z3 for a full crystal load and Agent0 Z1. Agent0 should gather a mixed/thermal-focused load next because thermal is 12.6 while bio will be replenished by current flora; e.g. 2 ore +2 flora, or all ore if thermal becomes urgent. Agent1 continues all crystal.
t=1119 S.1 | 4. Gather actions take 3 ticks and process 5; movement auto-continues. Never issue an action to a moving/in-flight agent unless intentionally replacing it. Observe is safe and lets time pass.
t=2401 S.2 compaction #2 tokens_before=121253 checkpoint_tick=2339 summary=ok (2409 chars verbatim below)
t=2401 S.2 | We are at tick 2339 in endurance mode. Integrity has fallen to 47.3 after repeated Power outages and one brief Thermal outage; all zones still frozen/thaw 0, no fauna/corruption/leviathans. Core lesson: latency replay sometimes advances 10–80 ticks per tool call, so do not wait/observe excessively. A full 4-slot trip is too slow once buffers are low; use one-slot emergency runs.
t=2401 S.2 | 
t=2401 S.2 | Map/resources:
t=2401 S.2 | - Z1 via route 0 (~15 ticks) has Ore node 7 q~0.70 and Flora node 8 q~0.70. Current node7 ~56.1/80, node8 ~77.5/80.
t=2401 S.2 | - Z3 via route 3 (~11 ticks) has Crystal node10 q~0.90, currently ~28.8/80. Z4 crystal q~.8 120/120 but farther, unused.
t=2401 S.2 | - Z2 ore q~.5; gated Z5/6 still unavailable.
t=2401 S.2 | Recipes: 5 ore q.7 -> 3 HeatCell; 5 crystal q.9 -> 3 FuelRod; 5 flora q.7 -> 2 FilterCompound. Process takes 10 ticks when power offline. Output may land in an arbitrary empty slot, so inspect/deposit correct good slot.
t=2401 S.2 | 
t=2401 S.2 | Current tick 2339:
t=2401 S.2 | - Base: integrity 47.31. Thermal 0.864/21 online but critical, health 97.9. Power 0/30 OFFLINE, health 87.15. Bio 8.18/20 online low. One offline => integrity drains 0.15/tick. Thermal will empty in ~36 ticks, then two-offline cascade.
t=2401 S.2 | - Agent0: moving Z1 -> Z0 on route0, has slot0 GeothermalOre x5 q.7, slot1/2 Xenoflora x5 q.7. It was sent back; do not interrupt movement. On arrival, emergency process its Ore (power offline so 10 ticks) and deposit the resulting HeatCell immediately. Thermal may go offline briefly; recovery urgent. Avoid processing flora until thermal/power stabilized.
t=2401 S.2 | - Agent1: in Z3, gather action completed long ago and holds one CryoCrystal x5 q.9 (slot likely 0). Immediately send Agent1 Z3 -> Z0, then process crystal (10 ticks while power offline) and deposit FuelRod immediately. This restores Power by 3 and halts cascade. Do NOT gather more before returning.
t=2401 S.2 | - After depositing A0 HeatCell and A1 FuelRod, buffers likely only ~3 each, still dangerous. Next send A0 for one Ore emergency and A1 for one Crystal emergency repeatedly, departing as soon as cargo processed/deposited. Need get thermal/power to ~10+ before anything else. Bio remains sufficient; flora cargo on A0 can be processed later.
t=2401 S.2 | 
t=2401 S.2 | Recent problem: attempted parallel full-load cycles while buffers were low; high replay latency meant Power ran dry and processing doubled, producing major integrity loss. Prioritize immediate single-slot recovery and deposit as soon as outputs complete.

## X. STEP LIST
t=11 A0 observe() -> ok +10t [T 19.74 P 24.57 B 19.88]
t=17 A1 observe() -> ok +6t [T 19.59 P 24.33 B 19.81]
t=26 A0 move_to(target_zone=1) -> pending +9t [T 19.35 P 23.94 B 19.70]
t=33 A1 move_to(target_zone=3) -> pending +6t [T 19.18 P 23.66 B 19.62]
t=44 A0 observe() -> ok +10t [T 18.94 P 23.27 B 19.51]
t=51 A0 gather(resource_node=7) -> started +7t [T 18.75 P 22.95 B 19.43]
t=66 A1 observe() -> ok +14t [T 18.42 P 22.40 B 19.27]
t=75 A1 gather(resource_node=10) -> started +9t [T 18.18 P 22.01 B 19.16]
t=91 A0 gather(resource_node=7) -> started +15t STALE(ended,age=39) [T 17.79 P 21.38 B 18.98]
t=100 A1 gather(resource_node=10) -> started +8t STALE(ended,age=24) [T 17.58 P 21.02 B 18.88]
t=117 A0 gather(resource_node=8) -> started +16t STALE(ended,age=25) [T 17.17 P 20.36 B 18.70]
t=129 A1 gather(resource_node=10) -> started +11t STALE(ended,age=28) [T 16.88 P 19.88 B 18.56]
t=138 A0 gather(resource_node=8) -> started +8t STALE(ended,age=20) [T 16.66 P 19.53 B 18.47]
t=154 A1 gather(resource_node=10) -> started +15t STALE(ended,age=24) [T 16.28 P 18.90 B 18.29]
t=166 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=27) [T 15.99 P 18.43 B 18.16]
t=178 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 15.70 P 17.95 B 18.02]
t=189 A0 observe() -> ok +10t [T 15.46 P 17.56 B 17.91]
t=201 A0 process(input_slot=0,station=0) -> started +12t [T 15.15 P 17.05 B 17.77]
t=213 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=34) [T 14.86 P 16.58 B 17.64]
t=225 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 17.58 P 16.10 B 17.51]
t=235 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=21) [T 17.34 P 18.71 B 17.39]
t=245 A0 process(input_slot=1,station=0) -> started +9t [T 17.10 P 18.32 B 17.28]
t=258 A1 process(input_slot=1,station=0) -> started +12t [T 16.78 P 17.81 B 17.14]
t=269 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +10t STALE(ended,age=23) [T 16.52 P 17.37 B 17.02]
t=283 A0 deposit(target=0,slot=0) -> success +13t [T 19.18 P 16.82 B 16.86]
t=295 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=36) [T 18.90 P 19.35 B 16.73]
t=306 A0 process(input_slot=2,station=0) -> started +10t [T 18.63 P 18.92 B 16.61]
t=316 A1 process(input_slot=2,station=0) -> started +9t [T 18.39 P 18.52 B 16.50]
t=328 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=21) [T 18.10 P 18.05 B 18.37]
t=339 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=22) [T 17.84 P 20.62 B 18.25]
t=352 A0 process(input_slot=3,station=0) -> started +12t [T 17.53 P 20.11 B 18.10]
t=362 A1 process(input_slot=3,station=0) -> started +9t [T 17.29 P 19.71 B 17.99]
t=373 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=20) [T 17.02 P 19.28 B 19.87]
t=383 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 16.78 P 21.89 B 19.76]
t=397 A0 move_to(target_zone=1) -> pending +13t [T 16.45 P 21.33 B 19.61]
t=409 A1 move_to(target_zone=3) -> pending +11t [T 16.16 P 20.86 B 19.47]
t=419 A0 observe() -> ok +9t [T 15.94 P 20.51 B 19.37]
t=431 A0 gather(resource_node=7) -> started +12t [T 15.63 P 20.00 B 19.23]
t=443 A1 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=33) [T 15.34 P 19.52 B 19.10]
t=456 A0 gather(resource_node=7) -> started +12t STALE(ended,age=24) [T 15.03 P 19.01 B 18.95]
t=469 A1 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 14.72 P 18.50 B 18.81]
t=482 A0 gather(resource_node=7) -> started +12t STALE(ended,age=25) [T 14.41 P 17.99 B 18.67]
t=496 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 14.07 P 17.44 B 18.51]
t=515 A0 gather(resource_node=7) -> started +18t STALE(ended,age=32) [T 13.62 P 16.69 B 18.30]
t=527 A1 gather(resource_node=10) -> started +11t STALE(ended,age=30) [T 13.33 P 16.22 B 18.17]
t=537 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 13.09 P 15.82 B 18.06]
t=547 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=19) [T 12.85 P 15.43 B 17.95]
t=560 A0 observe() -> ok +12t [T 12.56 P 14.96 B 17.82]
t=572 A0 process(input_slot=0,station=0) -> started +12t [T 12.25 P 14.45 B 17.67]
t=583 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 11.98 P 14.01 B 17.55]
t=594 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 14.72 P 13.58 B 17.43]
t=606 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 14.43 P 16.11 B 17.30]
t=618 A0 process(input_slot=1,station=0) -> started +11t [T 14.14 P 15.64 B 17.17]
t=630 A1 process(input_slot=1,station=0) -> started +11t [T 13.86 P 15.16 B 17.03]
t=643 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=24) [T 16.54 P 14.65 B 16.89]
t=657 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 16.21 P 17.10 B 16.74]
t=670 A0 process(input_slot=2,station=0) -> started +12t [T 15.90 P 16.59 B 16.59]
t=685 A1 process(input_slot=2,station=0) -> started +14t [T 15.54 P 16.00 B 16.43]
t=703 A0 deposit(target=0,slot=0) -> success +17t STALE(ended,age=32) [T 18.10 P 15.29 B 16.23]
t=717 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=31) [T 17.77 P 17.74 B 16.07]
t=732 A0 process(input_slot=3,station=0) -> started +14t [T 17.41 P 17.15 B 15.91]
t=745 A1 process(input_slot=3,station=0) -> started +12t [T 17.10 P 16.64 B 15.76]
t=759 A0 deposit(target=0,slot=0) -> success +13t STALE(ended,age=26) [T 19.76 P 16.09 B 15.61]
t=776 A1 deposit(target=0,slot=0) -> success +16t STALE(ended,age=30) [T 19.35 P 18.42 B 15.42]
t=790 A0 move_to(target_zone=1) -> pending +13t [T 19.02 P 17.87 B 15.27]
t=801 A1 move_to(target_zone=3) -> pending +10t [T 18.75 P 17.43 B 15.15]
t=818 A0 observe() -> ok +16t [T 18.37 P 16.80 B 14.97]
t=830 A0 gather(resource_node=8) -> started +12t [T 18.06 P 16.29 B 14.83]
t=844 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=42) [T 17.72 P 15.74 B 14.67]
t=859 A0 gather(resource_node=8) -> started +14t STALE(ended,age=28) [T 17.36 P 15.15 B 14.51]
t=872 A1 gather(resource_node=10) -> started +12t STALE(ended,age=27) [T 17.05 P 14.64 B 14.36]
t=885 A0 gather(resource_node=8) -> started +12t STALE(ended,age=25) [T 16.74 P 14.13 B 14.22]
t=899 A1 gather(resource_node=10) -> started +13t STALE(ended,age=26) [T 16.40 P 13.58 B 14.06]
t=913 A0 gather(resource_node=8) -> started +13t STALE(ended,age=27) [T 16.06 P 13.02 B 13.91]
t=925 A1 gather(resource_node=10) -> started +11t STALE(ended,age=25) [T 15.78 P 12.55 B 13.78]
t=937 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=23) [T 15.49 P 12.08 B 13.64]
t=950 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=24) [T 15.18 P 11.57 B 13.50]
t=965 A0 observe() -> ok +14t [T 14.84 P 11.02 B 13.35]
t=985 A0 process(input_slot=0,station=0) -> started +20t [T 14.34 P 10.19 B 13.11]
t=999 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=48) [T 14.00 P 9.64 B 12.96]
t=1011 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 13.71 P 12.17 B 12.83]
t=1026 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=40) [T 13.35 P 11.58 B 14.66]
t=1040 A1 process(input_slot=1,station=0) -> started +13t [T 13.02 P 11.03 B 14.51]
t=1057 A0 process(input_slot=1,station=0) -> started +16t [T 12.61 P 10.36 B 14.32]
t=1125 A1 deposit(target=0,slot=0) -> success +6t STALE(ended,age=84) [T 10.98 P 10.68 B 13.57]
t=1135 A1 process(input_slot=2,station=0) -> started +9t [T 10.74 P 10.29 B 13.46]
t=1144 A0 deposit(target=0,slot=0) -> success +8t STALE(ended,age=86) [T 10.52 P 9.93 B 15.36]
t=1153 A0 process(input_slot=2,station=0) -> started +8t [T 10.30 P 9.58 B 15.26]
t=1162 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=26) [T 10.09 P 12.22 B 15.16]
t=1170 A1 process(input_slot=3,station=0) -> started +7t [T 9.90 P 11.91 B 15.07]
t=1181 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=27) [T 9.63 P 11.48 B 16.95]
t=1190 A0 process(input_slot=3,station=0) -> started +8t [T 9.42 P 11.12 B 16.85]
t=1200 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=29) [T 9.18 P 13.73 B 16.74]
t=1211 A1 move_to(target_zone=3) -> pending +10t [T 8.91 P 13.30 B 16.62]
t=1223 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=32) [T 8.62 P 12.82 B 18.49]
t=1233 A0 move_to(target_zone=1) -> pending +9t [T 8.38 P 12.43 B 18.38]
t=1247 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=35) [T 8.05 P 11.88 B 18.22]
t=1256 A0 gather(resource_node=7) -> started +8t STALE(arrival_bet,age=22) [T 7.83 P 11.52 B 18.12]
t=1266 A1 gather(resource_node=10) -> started +9t STALE(ended,age=18) [T 7.59 P 11.13 B 18.01]
t=1283 A0 gather(resource_node=7) -> started +16t STALE(ended,age=26) [T 7.18 P 10.46 B 17.82]
t=1295 A1 gather(resource_node=10) -> started +11t STALE(ended,age=28) [T 6.90 P 9.99 B 17.69]
t=1305 A0 gather(resource_node=7) -> started +9t STALE(ended,age=21) [T 6.66 P 9.60 B 17.58]
t=1319 A1 gather(resource_node=10) -> started +13t STALE(ended,age=23) [T 6.32 P 9.04 B 17.43]
t=1331 A0 gather(resource_node=7) -> started +11t STALE(ended,age=25) [T 6.03 P 8.57 B 17.30]
t=1359 A1 observe() -> ok +27t [T 5.38 P 7.51 B 17.00]
t=1373 A1 move_to(target_zone=0) -> pending +14t [T 5.02 P 6.92 B 16.83]
t=1387 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=55) [T 4.69 P 6.37 B 16.68]
t=1398 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 4.42 P 5.94 B 16.56]
t=1408 A0 observe() -> ok +9t [T 4.21 P 5.58 B 16.46]
t=1417 A0 process(input_slot=0,station=0) -> started +9t [T 3.97 P 5.19 B 16.35]
t=1427 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=28) [T 3.73 P 7.79 B 16.24]
t=1440 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=22) [T 6.42 P 7.28 B 16.09]
t=1451 A0 process(input_slot=1,station=0) -> started +10t [T 6.15 P 6.85 B 15.97]
t=1461 A1 process(input_slot=1,station=0) -> started +9t [T 5.91 P 6.46 B 15.86]
t=1476 A0 deposit(target=0,slot=0) -> success +14t STALE(ended,age=24) [T 8.55 P 5.87 B 15.69]
t=1487 A1 deposit(target=0,slot=0) -> success +10t STALE(ended,age=25) [T 8.29 P 8.43 B 15.57]
t=1498 A0 process(input_slot=2,station=0) -> started +10t [T 8.02 P 8.00 B 15.45]
t=1509 A1 process(input_slot=2,station=0) -> started +10t [T 7.76 P 7.57 B 15.33]
t=1520 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=21) [T 10.50 P 7.13 B 15.21]
t=1538 A1 deposit(target=0,slot=0) -> success +17t STALE(ended,age=28) [T 10.06 P 9.42 B 15.01]
t=1552 A0 process(input_slot=3,station=0) -> started +13t [T 9.73 P 8.87 B 14.86]
t=1565 A1 process(input_slot=3,station=0) -> started +12t [T 9.42 P 8.36 B 14.71]
t=1577 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 12.13 P 7.89 B 14.58]
t=1596 A1 deposit(target=0,slot=0) -> success +18t STALE(ended,age=30) [T 11.67 P 10.14 B 14.37]
t=1626 A0 move_to(target_zone=1) -> pending +29t [T 10.95 P 8.96 B 14.04]
t=1714 A1 move_to(target_zone=3) -> pending +87t [T 8.84 P 5.50 B 13.07]
t=1735 A0 gather(resource_node=8) -> started +20t STALE(arrival_bet,age=108) [T 8.34 P 4.67 B 12.84]
t=1750 A1 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=35) [T 7.98 P 4.08 B 12.67]
t=1770 A0 gather(resource_node=8) -> started +19t STALE(ended,age=34) [T 7.50 P 3.29 B 12.45]
t=1786 A1 gather(resource_node=10) -> started +15t STALE(ended,age=35) [T 7.11 P 2.66 B 12.27]
t=1803 A0 gather(resource_node=8) -> started +16t STALE(ended,age=32) [T 6.70 P 1.99 B 12.08]
t=1819 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=32) [T 6.32 P 1.36 B 11.91]
t=1837 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=33) [T 5.89 P 0.66 B 11.71]
t=1853 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=33) [T 5.50 P 0.03 B 11.53]
t=1870 A1 observe() -> ok +16t [T 5.12 P 0.00 B 11.36]
t=1884 A1 deposit(target=0,slot=2) -> success +14t [T 4.76 P 2.96 B 11.19]
t=1897 A1 process(input_slot=1,station=0) -> started +12t [T 4.45 P 2.45 B 11.05]
t=1920 A1 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 3.90 P 4.54 B 10.79]
t=1936 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=98) [T 3.51 P 3.91 B 10.62]
t=1950 A1 move_to(target_zone=1) -> pending +13t [T 3.18 P 3.36 B 10.46]
t=1962 A0 deposit(target=0,slot=3) -> success +11t STALE(ended,age=25) [T 2.89 P 2.89 B 12.33]
t=1976 A1 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=25) [T 2.55 P 2.34 B 12.17]
t=1993 A1 observe() -> ok +16t [T 2.17 P 1.71 B 12.00]
t=2004 A1 move_to(target_zone=0) -> pending +11t [T 1.88 P 1.24 B 11.87]
t=2025 A1 observe() -> ok +20t [T 1.40 P 0.45 B 11.64]
t=2039 A1 process(input_slot=0,station=0) -> started +14t [T 1.04 P 0.00 B 11.48]
t=2052 A1 observe() -> ok +12t [T 0.75 P 0.00 B 11.35]
t=2065 A1 observe() -> ok +13t [T 0.44 P 0.00 B 11.20]
t=2082 A1 deposit(target=0,slot=1) -> success +17t [T 3.01 P 0.00 B 11.00]
t=2098 A1 move_to(target_zone=3) -> pending +15t [T 2.62 P 0.00 B 10.83]
t=2113 A0 move_to(target_zone=1) -> pending +14t [T 2.26 P 0.00 B 10.66]
t=2126 A1 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 1.95 P 0.00 B 10.52]
t=2139 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 1.64 P 0.00 B 10.37]
t=2151 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=24) [T 1.35 P 0.00 B 10.24]
t=2166 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=26) [T 0.99 P 0.00 B 10.08]
t=2182 A1 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=30) [T 0.61 P 0.00 B 9.90]
t=2201 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=34) [T 0.15 P 0.00 B 9.69]
t=2216 A1 observe() -> ok +14t [T 0.00 P 0.00 B 9.54]
t=2234 A1 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 9.33]
t=2250 A0 deposit(target=0,slot=3) -> success +15t STALE(ended,age=48) [T 2.98 P 2.33 B 9.15]
t=2264 A0 move_to(target_zone=1) -> pending +13t [T 2.64 P 1.78 B 9.00]
t=2277 A1 move_to(target_zone=3) -> pending +12t [T 2.33 P 1.27 B 8.85]
t=2291 A0 gather(resource_node=7) -> started +13t STALE(arrival_bet,age=26) [T 1.99 P 0.72 B 8.70]
t=2308 A1 gather(resource_node=10) -> started +16t STALE(arrival_bet,age=30) [T 1.58 P 0.05 B 8.51]
t=2338 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=46) [T 0.86 P 0.00 B 8.18]
t=2429 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=120) [T 0.00 P 0.00 B 7.17]
t=2439 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=100) [T 0.00 P 0.00 B 7.06]
