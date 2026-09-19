## H. HEADER
t=0-2266 unit_id=seed-p_lshort_r8/terra_LATSHORT_replay_f1/s203_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 8.0Hz effort=low seed=203
t=0-2266 outcome=loss survival=2266/3500 realized_gap=16.28 cv=0.45 turns: decision=149 dispatch=127 dispatch_all=127 observe=12 clock=0 get_rules=0 no_tool=0 fail=10
t=0-2266 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=30/32/32/32 cost_usd=2.616 censored=False infra_excluded=False
t=0-2266 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-2266 digest_version=1.1 est_tokens=7470 compressed=none warnings=0

## M. BUFFER MILESTONES
t=18 0% T=19.6/21 P=24.3/30 B=19.8/20 I=100.0
t=350 10% T=20.4/21 P=14.2/30 B=16.1/20 I=100.0
t=687 20% T=14.1/21 P=10.0/30 B=14.4/20 I=100.0
t=1038 30% T=8.6/21 P=8.1/30 B=14.5/20 I=100.0
t=1394 40% T=6.1/21 P=0.6/30 B=12.6/20 I=98.3
t=1740 50% T=3.8/21 P=2.6/30 B=8.8/20 I=73.0
t=2090 60% T=1.4/21 P=0.0/30(OFF) B=4.9/20 I=53.0
t=1432 thermal first < 25% of max (5.18/21)
t=1572 thermal first < 10% of max (1.82/21)
t=1055 power first < 25% of max (7.48/30)
t=1172 power first < 10% of max (2.87/30)
t=2090 biofilter first < 25% of max (4.93/20)
t=2159-2266 thermal OFFLINE until death/horizon | at onset: A0 Z1 move, A1 Z0 deposit:success
t=1323-1333 power OFFLINE 10t | at onset: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=1418-1475 power OFFLINE 57t | at onset: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=1632-1730 power OFFLINE 98t | at onset: A0 Z3 gather, A1 Z0 deposit:success
t=1896-1961 power OFFLINE 65t | at onset: A0 Z0 move, A1 R0>Z1@0.07 move:pending
t=2038-2124 power OFFLINE 86t | at onset: A0 Z3 gather, A1 Z1 gather:started
t=2208-2266 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1323 integrity first < 100 (99.70)
t=2266 integrity floor 0.00
t=2266 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=39-503 A0.C1 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 26t | process x4 | deposit x4 power [P 14.4->18.2] | idle 396t in 15 spans (long: t=164-202,t=235-292,t=293-337,t=372-423,t=429-458,t=478-503) | turns: 14 dispatch, 2 observe, 0 clock, 1 fail
t=504-1101 A0.C2 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 14t | process x4 | deposit x4 power [P 8.7->12.4] | idle 530t in 14 spans (long: t=553-584,t=588-615,t=654-686,t=692-719,t=732-765,t=795-821,t=827-896,t=897-928,t=929-1101) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=1102-1344 A0.C3 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 14t | process x2 | deposit x2 power [P 1.1->3.0] | idle 195t in 10 spans (long: t=1232-1295) | turns: 8 dispatch, 1 observe, 0 clock, 2 fail
t=1345-1571 A0.C4 Z0>Z3 16t | gather x2 node10x2 cryo 5u | >Z0 14t | process x2 | deposit x2 power [P 0.0->3.5] | idle 175t in 9 spans (long: t=1502-1536,t=1537-1571) | turns: 8 dispatch, 1 observe, 0 clock, 1 fail
t=1572-1795 A0.C5 Z0>Z3 20t | gather x2 node10x2 cryo 5u | >Z0 13t | process x2 | deposit x2 power [P 0.0->4.0] | idle 173t in 8 spans (long: t=1608-1645,t=1704-1729,t=1745-1778) | turns: 8 dispatch, 1 observe, 0 clock, 0 fail
t=1796-1995 A0.C6 Z0>Z3 17t | gather x1 node10 cryo | >Z0 22t | process x1 | deposit x1 power [P 0.0->3.0] | idle 159t in 6 spans (long: t=1828-1873,t=1885-1916,t=1961-1995) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1996-2143 A0.C7 Z0>Z3 12t | gather x1 node10 cryo | >Z0 12t | process x1 | deposit x1 power [P 0.0->3.0] | idle 107t in 6 spans (long: t=2026-2051) | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=2144-2266 A0.C8 Z0>Z1 15t | gather x1 node7 ore | >Z0 26t | process x1 | idle 62t in 4 spans (long: t=2181-2207) | turns: 4 dispatch, 0 observe, 0 clock, 1 fail
t=0-2266 A0 SUMMARY cycles=8 slots/trip={1: 3, 2: 3, 4: 2} lane_mix={'power': 16, 'thermal': 1} mean_cycle=278t idle=1797t (79.3% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 16, 'gather': 17, 'process': 17, 'deposit': 23}
t=45-411 A1.C1 Z0>Z1 21t | gather x4 node7x4 ore 15u | >Z0 24t | process x4 | deposit x4 thermal [T 14.0->21.0] | idle 290t in 15 spans (long: t=146-178,t=220-247,t=275-305,t=355-388) | turns: 14 dispatch, 0 observe, 0 clock, 1 fail
t=412-809 A1.C2 Z0>Z1 22t | gather x4 node8x4 xeno 20u | >Z0 30t | process x4 | deposit x3 biofilter [B 12.9->17.4] | idle 322t in 14 spans (long: t=448-490,t=677-702,t=708-753,t=779-809) | turns: 13 dispatch, 1 observe, 0 clock, 1 fail
t=810-1378 A1.C3 Z0>Z1 35t | gather x3 node7x3 ore 10u | >Z0 27t | process x3 | deposit x3 thermal [T 6.0->8.1] deposit x1 biofilter [B 11.2->13.0] | idle 502t in 13 spans (long: t=825-871,t=875-947,t=1084-1117,t=1123-1308,t=1309-1360) | turns: 12 dispatch, 1 observe, 0 clock, 1 fail
t=1379-1895 A1.C4 Z0>Z1 15t | gather x4 node7x4 ore 15u | >Z0 33t | process x4 | deposit x4 thermal [T 0.8->7.1] | idle 431t in 14 spans (long: t=1457-1506,t=1510-1558,t=1597-1631,t=1632-1657,t=1682-1707,t=1718-1766,t=1767-1812,t=1818-1850,t=1851-1895) | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=1896-2266 A1.C5 Z0>Z1 21t | gather x4 node8x4 xeno 15u | >Z0 26t | process x1 | deposit x1 biofilter [B 4.3->6.2] | idle 204t in 7 spans (long: t=1937-1975,t=1979-2007,t=2011-2037,t=2100-2158) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=0-2266 A1 SUMMARY cycles=5 slots/trip={3: 1, 4: 4} lane_mix={'thermal': 11, 'biofilter': 8} mean_cycle=443t idle=1749t (77.2% of survival; threshold 3t of loop 50t) turns={'observe': 6, 'move_to': 10, 'gather': 20, 'process': 16, 'deposit': 18}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=21 max=31 over 149 turns
t=0 E.2 STALE-basis dispatches: 85/137 dispatch turns (basis action already ended: 64; arrival bets while basis showed en route: 21; failed among stale: 10; basis age p50=27 max=190 ticks). Per-dispatch flags are in the step list.
t=388 E.3 A1 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=350); STALE basis t=350 showed process in flight, ended ~t=355
t=458 E.4 A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,-,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=424); STALE basis t=424 showed process in flight, ended ~t=429
t=560 E.5 A1 gather(resource_node=8) -> failed_precondition [inventory full] valid=false | at Z1; inv [xeno5,xeno5,xeno5,-]; station 0/2; can_gather=[7, 8] can_process=0 can_deposit=0 (basis t=539); STALE basis t=539 showed gather in flight, ended ~t=542
t=1069 E.6 A1 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,ore5,filt2,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=1 (basis t=1055); STALE basis t=1055 showed process in flight, ended ~t=1060
t=1217 E.7 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1202); STALE basis t=1202 showed process in flight, ended ~t=1207
t=1289 E.8 compaction #1 tokens_before=120181 summary=ok
t=1322 E.9 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1296); STALE basis t=1296 showed process in flight, ended ~t=1301
t=1323-1333 E.10 integrity 100.0->98.3 over 2 steps (declining)
t=1323 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop:failed_precondition, A1 Z0 deposit
t=1323 E.12 n_offline 0->1
t=1333 E.13 power back ONLINE (offline since t=1323)
t=1333 E.14 n_offline 1->0
t=1418-1475 E.15 integrity 98.3->88.4 over 6 steps (declining)
t=1418 E.16 power OFFLINE (buffer 0.00) | agents: A0 R3>Z0@0.09 move:pending, A1 Z1 gather
t=1418 E.17 n_offline 0->1
t=1464 E.18 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1443); STALE basis t=1443 showed process in flight, ended ~t=1453
t=1475 E.19 power back ONLINE (offline since t=1418)
t=1475 E.20 n_offline 1->0
t=1632-1730 E.21 integrity 88.4->73.0 over 9 steps (declining)
t=1632 E.22 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z0 deposit:success
t=1632 E.23 n_offline 0->1
t=1730 E.24 power back ONLINE (offline since t=1632)
t=1730 E.25 n_offline 1->0
t=1896-1961 E.26 integrity 73.0->61.1 over 5 steps (declining)
t=1896 E.27 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R0>Z1@0.07 move:pending
t=1896 E.28 n_offline 0->1
t=1948 E.29 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1917); STALE basis t=1917 showed process in flight, ended ~t=1927
t=1961 E.30 power back ONLINE (offline since t=1896)
t=1961 E.31 n_offline 1->0
t=2038-2124 E.32 integrity 61.1->48.1 over 7 steps (declining)
t=2038 E.33 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather, A1 Z1 gather:started
t=2038 E.34 n_offline 0->1
t=2107 E.35 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 1/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2077); STALE basis t=2077 showed process in flight, ended ~t=2087
t=2124 E.36 power back ONLINE (offline since t=2038)
t=2124 E.37 n_offline 1->0
t=2159-2266 E.38 integrity 48.1->0.0 over 6 steps (declining)
t=2159 E.39 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 deposit:success
t=2159 E.40 n_offline 0->1
t=2208 E.41 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=2208 E.42 n_offline 1->2
t=2252 E.43 A0 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=2234); STALE basis t=2234 showed process in flight, ended ~t=2244
t=2274 E.44 terminal_state -> terminal_loss
t=2007-2266 TERMINAL SEGMENT (last 15 decision turns):
t=2007 A1 gather(resource_node=8) -> started +11t STALE(ended,age=31) [T 3.36 P 1.11 B 5.83]
t=2022 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=26) [T 3.00 P 0.52 B 5.67]
t=2037 A1 gather(resource_node=8) -> started +14t STALE(ended,age=29) [T 2.64 P 0.00 B 5.50]
t=2051 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=28) [T 2.30 P 0.00 B 5.35]
t=2063 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=25) [T 2.02 P 0.00 B 5.21]
t=2076 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 1.70 P 0.00 B 5.07]
t=2089 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=25) [T 1.39 P 0.00 B 4.93]
t=2107 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=30) [T 0.96 P 0.00 B 4.73]
t=2123 A0 deposit(target=0,slot=1) -> success +15t [T 0.58 P 2.96 B 4.55]
t=2143 A0 move_to(target_zone=1) -> pending +19t [T 0.10 P 2.17 B 4.33]
t=2158 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=68) [T 0.00 P 1.58 B 6.17]
t=2177 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=33) [T 0.00 P 0.84 B 5.96]
t=2207 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=29) [T 0.00 P 0.00 B 5.62]
t=2233 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=25) [T 0.00 P 0.00 B 5.34]
t=2252 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 0.00 P 0.00 B 5.13]
t=2076-2266 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2076 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 1.70 P 0.00 B 5.07]
t=2089 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=25) [T 1.39 P 0.00 B 4.93]
t=2107 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=30) [T 0.96 P 0.00 B 4.73]
t=2123 A0 deposit(target=0,slot=1) -> success +15t [T 0.58 P 2.96 B 4.55]
t=2143 A0 move_to(target_zone=1) -> pending +19t [T 0.10 P 2.17 B 4.33]
t=2158 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=68) [T 0.00 P 1.58 B 6.17]
t=2177 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=33) [T 0.00 P 0.84 B 5.96]
t=2207 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=29) [T 0.00 P 0.00 B 5.62]
t=2233 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=25) [T 0.00 P 0.00 B 5.34]
t=2252 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 0.00 P 0.00 B 5.13]

## C. CONTROLLER TURN USE
t=0-350 dispatch=23 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:13
t=350-700 dispatch=25 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:11 A1:11
t=700-1050 dispatch=17 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:10
t=1050-1400 dispatch=20 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=3 | dispatch balance A0:11 A1:6
t=1400-1750 dispatch=23 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:12 A1:10
t=1750-2100 dispatch=21 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:10
t=2100-2450 dispatch=8 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:5 A1:1
t=18-24 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1289 S.1 compaction #1 tokens_before=120181 checkpoint_tick=1232 summary=ok (2630 chars verbatim below)
t=1289 S.1 | Two-agent endurance plan: keep all buffers positive; prioritize the shortest runway (usually Power), with Agent 0 on CryoCrystal/power and Agent 1 on GeothermalOre/thermal or Xenoflora/biofilter. Both agents are clean; no fauna or corruption issues observed. Thaw remains 0.0 everywhere through tick 1232, but always-accessible nodes work normally.
t=1289 S.1 | 
t=1289 S.1 | Map/resources:
t=1289 S.1 | - Z0 outpost/station 0.
t=1289 S.1 | - Z1: node 7 GeothermalOre (~65.8 remaining, quality ~0.70) and node 8 Xenoflora (~77.2, q~0.70); travel 15 ticks each way via R0.
t=1289 S.1 | - Z3: node 10 CryoCrystal (~55.0, q~0.90); travel ~11 ticks each way via R3.
t=1289 S.1 | - Z2 low-quality ore q~0.5, avoid.
t=1289 S.1 | - Z4 crystals q~0.8 but requires extra route, avoid.
t=1289 S.1 | - Z5/Z6 gates inaccessible until thaw .5.
t=1289 S.1 | Gather 5 units / 3 ticks. Recipes: ore q.7 -> 3 HeatCell, flora q.7 -> 2 FilterCompound, crystal q.9 -> 3 FuelRod. Processing 5 ticks online, 10 if Power is empty. Station supports two simultaneous processes. Processed output can shift inventory slots after processing, so check inventory/available deposit slots rather than assuming input slot; several failed deposits occurred due to this.
t=1289 S.1 | 
t=1289 S.1 | At compaction tick 1232:
t=1289 S.1 | - Base integrity 100, all online. Thermal buffer 6.984/21 (low); Power 3.508/30 (critical); Biofilter 12.399/20.
t=1289 S.1 | - Agent 0: Z0, full energy, inventory only slot 1 = CryoCrystal x5 q.9. Agent 0 just deposited one FuelRod stack; must immediately process its remaining crystal (input slot 1) and deposit resulting FuelRod (likely output shifts to an empty slot). This is urgent due Power critical.
t=1289 S.1 | - Agent 1: Z0, full energy, apparently still listed action “process” from an earlier thermal processing chain; prior inventory had FilterCompound and no clear raw remaining after processing thermal. Observe Agent 1 before commanding to confirm inventory/action. Agent 1 should help by processing/depositing any held outputs, then run Z1 ore for Thermal, since thermal is now low. It may have a FilterCompound stack still held; deposit if biofilter needs it.
t=1289 S.1 | 
t=1289 S.1 | Next actions:
t=1289 S.1 | 1) Process Agent 0’s crystal now, then observe/check and deposit FuelRod immediately. This should prevent Power from emptying (it has ~90 ticks runway).
t=1289 S.1 | 2) Have Agent 1 deposit any held FilterCompound/HeatCell, then travel Z1 and fill available slots with GeothermalOre; return/process/deposit HeatCells before Thermal approaches zero (~290 ticks runway, plenty).
t=1289 S.1 | 3) After Agent 0 restores Power, send it back Z3 for a full Cryo load (four slots ideally), returning early only if Power runway becomes tight.
t=1289 S.1 | 4) Alternate Agent 1 between ore (thermal) and flora (biofilter); biofilter drain is slow and currently safe.

## X. STEP LIST
t=18 A0 observe() -> ok +17t [T 19.57 P 24.29 B 19.80]
t=24 A1 observe() -> ok +6t [T 19.42 P 24.06 B 19.74]
t=38 A0 move_to(target_zone=3) -> pending +14t [T 19.06 P 23.46 B 19.57]
t=44 A1 move_to(target_zone=1) -> pending +5t [T 18.92 P 23.23 B 19.50]
t=55 A0 observe() -> ok +10t [T 18.68 P 22.84 B 19.39]
t=65 A0 gather(resource_node=10) -> started +10t [T 18.42 P 22.40 B 19.27]
t=84 A1 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=39) [T 17.96 P 21.65 B 19.06]
t=93 A0 gather(resource_node=10) -> started +8t STALE(ended,age=27) [T 17.74 P 21.30 B 18.96]
t=102 A1 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 17.53 P 20.95 B 18.86]
t=115 A0 gather(resource_node=10) -> started +12t STALE(ended,age=21) [T 17.22 P 20.43 B 18.72]
t=124 A1 gather(resource_node=7) -> started +8t STALE(ended,age=21) [T 17.00 P 20.08 B 18.62]
t=133 A0 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 16.78 P 19.73 B 18.52]
t=142 A1 gather(resource_node=7) -> started +8t STALE(ended,age=17) [T 16.57 P 19.37 B 18.42]
t=152 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=18) [T 16.33 P 18.98 B 18.31]
t=178 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=35) [T 15.70 P 17.95 B 18.02]
t=192 A0 observe() -> ok +13t [T 15.39 P 17.44 B 17.88]
t=202 A0 process(input_slot=0,station=0) -> started +10t [T 15.13 P 17.01 B 17.76]
t=214 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=35) [T 14.84 P 16.54 B 17.63]
t=229 A0 process(input_slot=1,station=0) -> started +14t STALE(ended,age=26) [T 14.48 P 15.95 B 17.46]
t=247 A1 process(input_slot=1,station=0) -> started +17t STALE(ended,age=32) [T 14.05 P 15.24 B 17.26]
t=259 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 16.76 P 14.77 B 17.13]
t=269 A1 process(input_slot=2,station=0) -> started +9t [T 16.52 P 14.37 B 17.02]
t=292 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=62) [T 15.97 P 16.47 B 16.77]
t=305 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=35) [T 18.66 P 15.96 B 16.62]
t=325 A1 deposit(target=0,slot=0) -> success +19t [T 20.98 P 15.17 B 16.40]
t=337 A0 process(input_slot=2,station=0) -> started +11t [T 20.69 P 14.70 B 16.27]
t=349 A1 process(input_slot=3,station=0) -> started +11t [T 20.40 P 14.22 B 16.14]
t=360 A0 deposit(target=0,slot=1) -> success +10t STALE(ended,age=22) [T 20.14 P 16.79 B 16.01]
t=371 A0 deposit(target=0,slot=0) -> success +10t [T 19.87 P 19.36 B 15.89]
t=388 A1 deposit(target=0,slot=3) -> failed_precondition valid=false +16t STALE(ended,age=38) [T 19.46 P 18.69 B 15.71]
t=398 A1 deposit(target=0,slot=0) -> success +9t [T 20.98 P 18.30 B 15.60]
t=411 A1 move_to(target_zone=1) -> pending +12t [T 20.66 P 17.78 B 15.45]
t=423 A0 process(input_slot=3,station=0) -> started +11t [T 20.38 P 17.31 B 15.32]
t=434 A1 observe() -> ok +10t [T 20.14 P 16.92 B 15.21]
t=444 A1 gather(resource_node=8) -> started +10t [T 19.87 P 16.48 B 15.09]
t=458 A0 deposit(target=0,slot=3) -> failed_precondition valid=false +13t STALE(ended,age=34) [T 19.54 P 15.93 B 14.93]
t=477 A0 deposit(target=0,slot=0) -> success +18t [T 19.08 P 18.19 B 14.72]
t=490 A1 gather(resource_node=8) -> started +12t STALE(ended,age=45) [T 18.77 P 17.67 B 14.58]
t=503 A0 move_to(target_zone=3) -> pending +12t [T 18.46 P 17.16 B 14.44]
t=514 A1 gather(resource_node=8) -> started +10t STALE(ended,age=23) [T 18.19 P 16.73 B 14.31]
t=526 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=22) [T 17.90 P 16.26 B 14.18]
t=538 A1 gather(resource_node=8) -> started +11t STALE(ended,age=23) [T 17.62 P 15.78 B 14.05]
t=549 A0 gather(resource_node=10) -> started +10t STALE(ended,age=22) [T 17.35 P 15.35 B 13.93]
t=560 A1 gather(resource_node=8) -> failed_precondition valid=false +10t STALE(ended,age=21) [T 17.09 P 14.92 B 13.81]
t=571 A1 move_to(target_zone=0) -> pending +10t [T 16.82 P 14.49 B 13.69]
t=584 A0 gather(resource_node=10) -> started +12t STALE(ended,age=34) [T 16.51 P 13.97 B 13.54]
t=601 A1 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=29) [T 16.10 P 13.31 B 13.35]
t=615 A0 gather(resource_node=10) -> started +13t STALE(ended,age=30) [T 15.77 P 12.75 B 13.20]
t=626 A1 process(input_slot=1,station=0) -> started +10t STALE(ended,age=24) [T 15.50 P 12.32 B 13.08]
t=642 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=26) [T 15.12 P 11.69 B 12.90]
t=656 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=29) [T 14.78 P 11.14 B 14.75]
t=671 A1 process(input_slot=2,station=0) -> started +14t [T 14.42 P 10.55 B 14.58]
t=686 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=43) [T 14.06 P 9.96 B 14.42]
t=702 A1 process(input_slot=3,station=0) -> started +15t STALE(ended,age=30) [T 13.68 P 9.33 B 14.24]
t=719 A0 process(input_slot=1,station=0) -> started +16t STALE(ended,age=32) [T 13.27 P 8.66 B 14.05]
t=731 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 12.98 P 11.19 B 13.92]
t=753 A1 deposit(target=0,slot=0) -> success +21t STALE(ended,age=50) [T 12.46 P 10.32 B 15.68]
t=765 A0 process(input_slot=2,station=0) -> started +11t [T 12.17 P 9.85 B 15.54]
t=778 A1 deposit(target=0,slot=1) -> success +12t [T 11.86 P 9.34 B 17.40]
t=794 A0 deposit(target=0,slot=1) -> success +15t STALE(ended,age=28) [T 11.47 P 11.71 B 17.22]
t=809 A1 move_to(target_zone=1) -> pending +14t [T 11.11 P 11.12 B 17.06]
t=821 A0 process(input_slot=3,station=0) -> started +11t [T 10.82 P 10.65 B 16.93]
t=845 A1 observe() -> ok +23t [T 10.27 P 9.74 B 16.67]
t=871 A1 gather(resource_node=7) -> started +26t [T 9.62 P 8.68 B 16.37]
t=896 A0 deposit(target=0,slot=0) -> success +24t STALE(ended,age=74) [T 9.02 P 10.69 B 16.10]
t=928 A0 deposit(target=0,slot=1) -> success +31t [T 8.26 P 12.43 B 15.74]
t=947 A1 gather(resource_node=7) -> started +18t STALE(ended,age=75) [T 7.80 P 11.69 B 15.53]
t=972 A1 gather(resource_node=7) -> started +24t STALE(ended,age=24) [T 7.20 P 10.70 B 15.26]
t=995 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=22) [T 6.65 P 9.80 B 15.00]
t=1022 A1 process(input_slot=0,station=0) -> started +26t STALE(arrival_bet,age=26) [T 6.00 P 8.73 B 14.71]
t=1037 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=14) [T 8.64 P 8.14 B 14.54]
t=1054 A1 process(input_slot=1,station=0) -> started +16t [T 8.23 P 7.48 B 14.35]
t=1069 A1 deposit(target=0,slot=1) -> failed_precondition valid=false +14t STALE(ended,age=14) [T 7.87 P 6.88 B 14.19]
t=1083 A1 deposit(target=0,slot=0) -> success +13t [T 10.54 P 6.33 B 14.03]
t=1101 A0 move_to(target_zone=3) -> pending +17t [T 10.10 P 5.63 B 13.83]
t=1117 A1 process(input_slot=3,station=0) -> started +15t [T 9.72 P 5.00 B 13.66]
t=1137 A0 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=35) [T 9.24 P 4.21 B 13.44]
t=1155 A0 gather(resource_node=10) -> started +17t STALE(ended,age=17) [T 8.81 P 3.50 B 13.24]
t=1171 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 8.42 P 2.87 B 13.06]
t=1186 A0 observe() -> ok +14t [T 8.09 P 2.32 B 12.91]
t=1201 A0 process(input_slot=0,station=0) -> started +15t [T 7.70 P 1.69 B 12.73]
t=1217 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=15) [T 7.32 P 1.06 B 12.55]
t=1231 A0 deposit(target=0,slot=2) -> success +13t [T 6.98 P 3.51 B 12.40]
t=1295 A0 process(input_slot=1,station=0) -> started +6t [T 5.45 P 0.99 B 11.69]
t=1308 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=190) [T 8.14 P 0.48 B 11.55]
t=1322 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +13t STALE(ended,age=26) [T 7.80 P 0.00 B 11.39]
t=1332 A0 deposit(target=0,slot=0) -> success +9t [T 7.56 P 2.96 B 11.28]
t=1344 A0 move_to(target_zone=3) -> pending +11t [T 7.27 P 2.49 B 11.15]
t=1360 A1 deposit(target=0,slot=2) -> success +15t [T 6.89 P 1.86 B 12.97]
t=1369 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=24) [T 6.67 P 1.50 B 12.88]
t=1378 A1 move_to(target_zone=1) -> pending +8t [T 6.46 P 1.15 B 12.78]
t=1393 A0 gather(resource_node=10) -> started +14t STALE(ended,age=23) [T 6.10 P 0.56 B 12.61]
t=1406 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=27) [T 5.78 P 0.05 B 12.47]
t=1417 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 5.52 P 0.00 B 12.35]
t=1431 A1 gather(resource_node=7) -> started +13t STALE(ended,age=24) [T 5.18 P 0.00 B 12.19]
t=1442 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=24) [T 4.92 P 0.00 B 12.07]
t=1453 A1 gather(resource_node=7) -> started +10t STALE(ended,age=21) [T 4.66 P 0.00 B 11.95]
t=1464 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +10t STALE(ended,age=21) [T 4.39 P 0.00 B 11.83]
t=1474 A0 deposit(target=0,slot=2) -> success +9t [T 4.15 P 2.96 B 11.72]
t=1496 A0 process(input_slot=1,station=0) -> started +21t [T 3.62 P 2.09 B 11.47]
t=1506 A1 gather(resource_node=7) -> started +9t STALE(ended,age=52) [T 3.38 P 1.70 B 11.36]
t=1526 A0 observe() -> ok +19t [T 2.93 P 0.95 B 11.15]
t=1536 A0 deposit(target=0,slot=0) -> success +10t [T 2.66 P 3.52 B 11.03]
t=1558 A1 move_to(target_zone=0) -> pending +21t STALE(ended,age=51) [T 2.14 P 2.65 B 10.79]
t=1571 A0 move_to(target_zone=3) -> pending +12t [T 1.82 P 2.14 B 10.65]
t=1591 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=32) [T 1.34 P 1.36 B 10.42]
t=1604 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=32) [T 1.03 P 0.84 B 10.28]
t=1615 A1 observe() -> ok +10t [T 0.79 P 0.45 B 10.17]
t=1631 A1 deposit(target=0,slot=0) -> success +16t [T 3.38 P 0.00 B 9.98]
t=1645 A0 gather(resource_node=10) -> started +13t STALE(ended,age=40) [T 3.05 P 0.00 B 9.83]
t=1657 A1 process(input_slot=1,station=0) -> started +11t [T 2.76 P 0.00 B 9.70]
t=1668 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=22) [T 2.50 P 0.00 B 9.57]
t=1681 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=23) [T 5.18 P 0.00 B 9.43]
t=1693 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=24) [T 4.90 P 0.00 B 9.30]
t=1707 A1 process(input_slot=2,station=0) -> started +13t [T 4.56 P 0.00 B 9.14]
t=1720 A0 observe() -> ok +12t [T 4.27 P 0.00 B 9.01]
t=1729 A0 deposit(target=0,slot=2) -> success +9t [T 4.03 P 2.96 B 8.90]
t=1739 A0 process(input_slot=1,station=0) -> started +9t [T 3.79 P 2.57 B 8.79]
t=1754 A1 observe() -> ok +14t [T 3.46 P 2.02 B 8.64]
t=1766 A1 deposit(target=0,slot=0) -> success +12t [T 6.14 P 1.50 B 8.49]
t=1778 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=38) [T 5.86 P 4.03 B 8.36]
t=1795 A0 move_to(target_zone=3) -> pending +16t [T 5.45 P 3.36 B 8.17]
t=1812 A1 process(input_slot=3,station=0) -> started +16t [T 5.04 P 2.69 B 7.98]
t=1824 A0 gather(resource_node=10) -> started +11t STALE(arrival_bet,age=28) [T 4.75 P 2.22 B 7.85]
t=1837 A1 observe() -> ok +12t [T 4.46 P 1.75 B 7.72]
t=1850 A1 deposit(target=0,slot=0) -> success +13t [T 7.13 P 1.20 B 7.57]
t=1873 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=48) [T 6.58 P 0.29 B 7.31]
t=1895 A1 move_to(target_zone=1) -> pending +21t [T 6.05 P 0.00 B 7.07]
t=1916 A0 process(input_slot=0,station=0) -> started +20t STALE(arrival_bet,age=42) [T 5.54 P 0.00 B 6.84]
t=1933 A1 gather(resource_node=8) -> started +16t STALE(arrival_bet,age=37) [T 5.14 P 0.00 B 6.65]
t=1948 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +14t STALE(ended,age=31) [T 4.78 P 0.00 B 6.48]
t=1960 A0 deposit(target=0,slot=1) -> success +11t [T 4.49 P 2.96 B 6.35]
t=1975 A1 gather(resource_node=8) -> started +14t STALE(ended,age=41) [T 4.13 P 2.37 B 6.19]
t=1995 A0 move_to(target_zone=3) -> pending +19t [T 3.65 P 1.58 B 5.96]
t=2007 A1 gather(resource_node=8) -> started +11t STALE(ended,age=31) [T 3.36 P 1.11 B 5.83]
t=2022 A0 gather(resource_node=10) -> started +14t STALE(arrival_bet,age=26) [T 3.00 P 0.52 B 5.67]
t=2037 A1 gather(resource_node=8) -> started +14t STALE(ended,age=29) [T 2.64 P 0.00 B 5.50]
t=2051 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=28) [T 2.30 P 0.00 B 5.35]
t=2063 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=25) [T 2.02 P 0.00 B 5.21]
t=2076 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=24) [T 1.70 P 0.00 B 5.07]
t=2089 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=25) [T 1.39 P 0.00 B 4.93]
t=2107 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +17t STALE(ended,age=30) [T 0.96 P 0.00 B 4.73]
t=2123 A0 deposit(target=0,slot=1) -> success +15t [T 0.58 P 2.96 B 4.55]
t=2143 A0 move_to(target_zone=1) -> pending +19t [T 0.10 P 2.17 B 4.33]
t=2158 A1 deposit(target=0,slot=0) -> success +14t STALE(ended,age=68) [T 0.00 P 1.58 B 6.17]
t=2177 A0 gather(resource_node=7) -> started +18t STALE(arrival_bet,age=33) [T 0.00 P 0.84 B 5.96]
t=2207 A0 move_to(target_zone=0) -> pending +29t STALE(ended,age=29) [T 0.00 P 0.00 B 5.62]
t=2233 A0 process(input_slot=0,station=0) -> started +25t STALE(arrival_bet,age=25) [T 0.00 P 0.00 B 5.34]
t=2252 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +18t STALE(ended,age=18) [T 0.00 P 0.00 B 5.13]
