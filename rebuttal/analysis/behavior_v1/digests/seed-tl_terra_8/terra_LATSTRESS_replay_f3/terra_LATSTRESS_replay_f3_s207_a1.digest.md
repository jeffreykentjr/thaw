## H. HEADER
t=0-2400 unit_id=seed-tl_terra_8/terra_LATSTRESS_replay_f3/s207_a1 model=openai.gpt-5.6-terra condition=terra_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=207
t=0-2400 outcome=loss survival=2400/3500 realized_gap=16.44 cv=0.54 turns: decision=165 dispatch=138 dispatch_all=138 observe=24 clock=0 get_rules=0 no_tool=0 fail=3
t=0-2400 compactions=2 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=32/35/35/35 cost_usd=3.097 censored=False infra_excluded=False
t=0-2400 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-2400 digest_version=1.1 est_tokens=7797 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.7/30 P=24.4/30 B=19.8/30 I=100.0
t=333 10% T=12.0/30 P=17.9/30 B=18.3/30 I=100.0
t=691 20% T=11.4/30 P=9.8/30 B=18.4/30 I=100.0
t=1041 30% T=9.0/30 P=8.0/30 B=14.5/30 I=100.0
t=1392 40% T=9.6/30 P=3.2/30 B=12.6/30 I=100.0
t=1735 50% T=7.4/30 P=1.7/30 B=8.8/30 I=100.0
t=2100 60% T=1.6/30 P=0.0/30(OFF) B=4.8/30 I=74.5
t=1482 thermal first < 25% of max (7.43/30)
t=2070 thermal first < 10% of max (2.32/30)
t=1056 power first < 25% of max (7.44/30)
t=1412 power first < 10% of max (2.42/30)
t=1858 biofilter first < 25% of max (7.49/30)
t=2169-2196 thermal OFFLINE 27t | at onset: A0 Z0 deposit:success, A1 Z0 process
t=2333-2400 thermal OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z1 gather
t=1779-1803 power OFFLINE 24t | at onset: A0 Z0 process:started, A1 Z1 gather
t=1960-2169 power OFFLINE 209t | at onset: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=2258-2400 power OFFLINE until death/horizon | at onset: A0 Z3 gather:started, A1 Z1 move
t=1779 integrity first < 100 (99.85)
t=2400 integrity floor 0.00
t=2400 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=32-273 A0.C1 Z0>Z3 16t | gather x4 node10x4 cryo 20u | >Z0 14t | process x2 | deposit x2 power [P 17.4->21.0] | idle 186t in 12 spans | turns: 10 dispatch, 2 observe, 0 clock, 2 fail
t=274-560 A0.C2 Z0>Z1 24t | gather x2 node7x2 ore 15u | >Z0 14t | process x4 | deposit x2 thermal [T 10.0->14.8] deposit x2 power [P 11.5->15.4] | idle 219t in 12 spans (long: t=289-316,t=336-365,t=398-430) | turns: 12 dispatch, 1 observe, 0 clock, 0 fail
t=561-910 A0.C3 Z0>Z3 14t | gather x4 node10x4 cryo 15u | >Z0 15t | process x4 | deposit x4 power [P 7.7->13.8] | idle 282t in 14 spans (long: t=622-651,t=655-690,t=792-819,t=844-870) | turns: 14 dispatch, 0 observe, 0 clock, 0 fail
t=911-1255 A0.C4 Z0>Z3 14t | gather x3 node10x3 cryo 10u | >Z0 18t | process x3 | deposit x3 power [P 3.8->8.9] | idle 287t in 12 spans (long: t=967-996,t=1083-1154,t=1208-1246) | turns: 11 dispatch, 2 observe, 0 clock, 1 fail
t=1256-1664 A0.C5 Z0>Z3 11t | gather x4 node10x4 cryo 15u | >Z0 16t | process x4 | deposit x4 power [P 0.9->4.9] | idle 341t in 14 spans (long: t=1267-1292,t=1296-1329,t=1333-1368,t=1500-1541,t=1572-1629) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=1665-1959 A0.C6 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 25t | process x2 | deposit x2 power [P 0.0->3.8] | idle 249t in 8 spans (long: t=1689-1714,t=1718-1753,t=1822-1857,t=1858-1959) | turns: 8 dispatch, 2 observe, 0 clock, 0 fail
t=1960-2210 A0.C7 Z0>Z3 51t | gather x1 node10 cryo | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 211t in 5 spans (long: t=1971-2031,t=2035-2069,t=2110-2168,t=2169-2210) | turns: 5 dispatch, 1 observe, 0 clock, 0 fail
t=2211-2402 A0.C8 Z0>Z3 29t | gather x1 node10 cryo | >Z0 21t | process x1 | idle 94t in 3 spans (long: t=2222-2257,t=2261-2291,t=2303-2332) | turns: 4 dispatch, 0 observe, 0 clock, 0 fail
t=0-2400 A0 SUMMARY cycles=8 slots/trip={1: 2, 2: 2, 3: 1, 4: 3} lane_mix={'power': 19, 'thermal': 2} mean_cycle=295t idle=1869t (77.9% of survival; threshold 3t of loop 50t) turns={'observe': 13, 'move_to': 16, 'gather': 22, 'process': 21, 'deposit': 22}
t=39-286 A1.C1 Z0>Z1 20t | gather x4 node8x4 xeno 15u | >Z0 19t | process x1 | deposit x1 biofilter [B 17.6->19.5] | idle 193t in 8 spans (long: t=132-161,t=197-223,t=224-286) | turns: 8 dispatch, 0 observe, 0 clock, 0 fail
t=287-639 A1.C2 Z0>Z1>Z2 30t | RETARGET t=351>Z2 | gather x1 node9 ore 15u | >Z0 13t | process x3 | deposit x1 thermal [T 14.4->16.1] deposit x2 biofilter [B 15.8->19.1] | idle 279t in 10 spans (long: t=302-350,t=383-417,t=427-453,t=459-495,t=496-534,t=540-574,t=575-607) | turns: 10 dispatch, 0 observe, 0 clock, 0 fail
t=640-924 A1.C3 Z0>Z1 26t | gather x3 node7x3 ore 15u | >Z0 23t | process x2 | deposit x2 thermal [T 8.3->12.8] | idle 227t in 9 spans (long: t=705-730,t=734-768,t=832-857,t=883-924) | turns: 9 dispatch, 1 observe, 0 clock, 0 fail
t=925-1318 A1.C4 Z0>Z1 26t | gather x2 node7x2 ore 15u | >Z0 31t | process x4 | deposit x3 thermal [T 8.7->12.4] deposit x1 biofilter [B 11.6->13.5] | idle 326t in 12 spans (long: t=954-979,t=983-1009,t=1070-1175,t=1181-1219,t=1235-1275) | turns: 12 dispatch, 3 observe, 0 clock, 0 fail
t=1319-1618 A1.C5 Z0>Z1 23t | gather x2 node7x2 ore 5u | >Z0 23t | process x2 | deposit x2 thermal [T 6.7->10.5] | idle 246t in 8 spans (long: t=1384-1427,t=1443-1481,t=1487-1520,t=1537-1605) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1619-2239 A1.C6 Z0>Z1 24t | gather x3 node7x2 node8 ore/xeno 10u | >Z0 22t | process x3 | deposit x2 thermal [T 3.7->3.0] deposit x1 biofilter [B 4.8->6.6] | idle 546t in 11 spans (long: t=1634-1674,t=1702-1734,t=1738-1835,t=1877-1925,t=1926-2010,t=2021-2117,t=2147-2195,t=2196-2239) | turns: 11 dispatch, 3 observe, 0 clock, 0 fail
t=2240-2402 A1.C7 Z0>Z1 18t | gather x1 node7 ore | idle 57t in 1 spans (long: t=2255-2312) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-2400 A1 SUMMARY cycles=7 slots/trip={1: 2, 2: 2, 3: 2, 4: 1} lane_mix={'biofilter': 5, 'thermal': 11} mean_cycle=337t idle=1874t (78.1% of survival; threshold 3t of loop 50t) turns={'observe': 11, 'move_to': 14, 'gather': 16, 'process': 15, 'deposit': 15}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=12 p90=18 max=50 over 165 turns
t=0 E.2 STALE-basis dispatches: 79/141 dispatch turns (basis action already ended: 55; arrival bets while basis showed en route: 24; failed among stale: 3; basis age p50=28 max=100 ticks). Per-dispatch flags are in the step list.
t=138 E.3 A0 gather(resource_node=10) -> failed_precondition [inventory full] valid=false | at Z3; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[10] can_process=0 can_deposit=0 (basis t=121); STALE basis t=121 showed gather in flight, ended ~t=124
t=237 E.4 A0 deposit(target=0,slot=1) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,cryo5,cryo5,cryo5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=215); STALE basis t=215 showed process in flight, ended ~t=220
t=1082 E.5 A0 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,cryo5,cryo5,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1056); STALE basis t=1056 showed process in flight, ended ~t=1061
t=1148 E.6 compaction #1 tokens_before=120859 summary=ok
t=1779-1803 E.7 integrity 100.0->96.4 over 3 steps (declining)
t=1779 E.8 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z1 gather
t=1779 E.9 n_offline 0->1
t=1803 E.10 power back ONLINE (offline since t=1779)
t=1803 E.11 n_offline 1->0
t=1960-2196 E.12 integrity 96.4->59.3 over 12 steps (declining)
t=1960 E.13 power OFFLINE (buffer 0.00) | agents: A0 R3>Z3@0.09 move:pending, A1 Z0 deposit
t=1960 E.14 n_offline 0->1
t=2169 E.15 power back ONLINE (offline since t=1960)
t=2169 E.16 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 deposit:success, A1 Z0 process
t=2196 E.17 thermal back ONLINE (offline since t=2169)
t=2196 E.18 n_offline 1->0
t=2258-2402 E.19 integrity 59.3->0.0 over 5 steps (declining)
t=2258 E.20 power OFFLINE (buffer 0.00) | agents: A0 Z3 gather:started, A1 Z1 move
t=2258 E.21 n_offline 0->1
t=2333 E.22 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z1 gather
t=2333 E.23 n_offline 1->2
t=2402 E.24 compaction #2 tokens_before=121333 summary=ok
t=2402 E.25 terminal_state -> terminal_loss
t=2069-2400 TERMINAL SEGMENT (last 15 decision turns):
t=2069 A0 move_to(target_zone=0) -> pending +37t STALE(ended,age=37) [T 2.32 P 0.00 B 5.15]
t=2083 A1 observe() -> ok +13t [T 2.01 P 0.00 B 5.00]
t=2099 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=29) [T 1.60 P 0.00 B 4.82]
t=2117 A1 deposit(target=0,slot=0) -> success +17t [T 1.17 P 0.00 B 6.62]
t=2136 A1 process(input_slot=1,station=0) -> started +18t [T 0.71 P 0.00 B 6.41]
t=2150 A0 observe() -> ok +13t [T 0.40 P 0.00 B 6.26]
t=2168 A0 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 6.05]
t=2182 A1 observe() -> ok +13t [T 0.00 P 2.45 B 5.91]
t=2195 A1 deposit(target=0,slot=0) -> success +13t [T 2.98 P 1.90 B 5.76]
t=2210 A0 move_to(target_zone=3) -> pending +14t [T 2.62 P 1.31 B 5.59]
t=2239 A1 move_to(target_zone=1) -> pending +28t [T 1.92 P 0.17 B 5.27]
t=2257 A0 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=46) [T 1.49 P 0.00 B 5.07]
t=2291 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 0.67 P 0.00 B 4.70]
t=2312 A1 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=72) [T 0.17 P 0.00 B 4.46]
t=2332 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=40) [T 0.00 P 0.00 B 4.24]
t=2117-2400 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2117 A1 deposit(target=0,slot=0) -> success +17t [T 1.17 P 0.00 B 6.62]
t=2136 A1 process(input_slot=1,station=0) -> started +18t [T 0.71 P 0.00 B 6.41]
t=2168 A0 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 6.05]
t=2195 A1 deposit(target=0,slot=0) -> success +13t [T 2.98 P 1.90 B 5.76]
t=2210 A0 move_to(target_zone=3) -> pending +14t [T 2.62 P 1.31 B 5.59]
t=2239 A1 move_to(target_zone=1) -> pending +28t [T 1.92 P 0.17 B 5.27]
t=2257 A0 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=46) [T 1.49 P 0.00 B 5.07]
t=2291 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 0.67 P 0.00 B 4.70]
t=2312 A1 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=72) [T 0.17 P 0.00 B 4.46]
t=2332 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=40) [T 0.00 P 0.00 B 4.24]

## C. CONTROLLER TURN USE
t=0-350 dispatch=24 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:13 A1:9
t=350-700 dispatch=25 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:11
t=700-1050 dispatch=26 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:12
t=1050-1400 dispatch=22 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:11 A1:10
t=1400-1750 dispatch=21 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=1750-2100 dispatch=13 observe=4 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:4
t=2100-2450 dispatch=10 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=14-20 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1148 S.1 compaction #1 tokens_before=120859 checkpoint_tick=1083 summary=ok (2621 chars verbatim below)
t=1148 S.1 | We are in an endurance maintenance loop at about tick 1083. No subsystems have gone offline and integrity remains 100. Buffers currently approximately Thermal 11.0, Power 6.37, Biofilter 14.04; power is the most urgent, then thermal. All zones are still frozen/thaw 0.0; no fauna/leviathan/corruption issues observed.
t=1148 S.1 | 
t=1148 S.1 | Map/resources:
t=1148 S.1 | - Z1: node 7 GeothermalOre, quality ~0.7, currently ~58.8 remaining; node 8 Xenoflora, quality ~0.7, plentiful (~79.7).
t=1148 S.1 | - Z2: node 9 GeothermalOre quality ~0.5, less desirable.
t=1148 S.1 | - Z3: node 10 CryoCrystal quality ~0.9, currently ~47 remaining; this is the power lane.
t=1148 S.1 | - Z4 Cryo node 11 quality ~0.8, plentiful ~119 but longer route; unused.
t=1148 S.1 | - Z5/Z6 remain thaw-gated.
t=1148 S.1 | Routes: Z0-Z1 takes ~15 ticks, Z0-Z3 ~11 ticks, Z0-Z2 ~9 ticks; Z1-Z2 ~8. Movement is inexpensive and agents recharge rapidly in Z0.
t=1148 S.1 | 
t=1148 S.1 | Recipes/yields observed:
t=1148 S.1 | - 5 ore q0.7 -> 3 HeatCell.
t=1148 S.1 | - 5 ore q0.5 -> 2 HeatCell.
t=1148 S.1 | - 5 crystal q0.9 -> 3 FuelRod.
t=1148 S.1 | - 5 xenoflora q0.7 -> 2 FilterCompound.
t=1148 S.1 | Station ID and outpost target are both 0. Processing normally 5 ticks and station handles two concurrent jobs. Process output placement can be surprising: if processing an input slot while earlier empty slots exist, output may end up in the first empty slot, so always inspect available deposit slots or inventory before depositing. I accidentally attempted deposits into assumed slots and got harmless failed-preconditions.
t=1148 S.1 | 
t=1148 S.1 | Current agents:
t=1148 S.1 | - Agent 0 at Z0, clean/full energy. Inventory: slots 1 and 2 are raw CryoCrystal (5, q0.9 each); slot 3 is processed FuelRod (3, q0.9); slots 0 empty. The last deposit attempt incorrectly targeted slot0 and failed. IMMEDIATE NEXT: deposit agent 0 slot3 to refill power, then process remaining crystals (inputs 1/2; watch output slot), deposit each. After cleared, send agent 0 to Z3 to fill 4 crystal slots and return.
t=1148 S.1 | - Agent 1 at Z0, clean/full energy. Inventory: slots 1 and 2 raw GeothermalOre (5,q0.7); slot3 raw Xenoflora (5,q0.7); slot0 empty. Role is thermal recovery: process/deposit ore slots 1 and 2, then ideally process/deposit xenoflora for biofilter before travelling back to Z1. Send to Z1 and gather ore in available empty slots; return promptly and process/deposit heat. Avoid node contention: only one agent can gather a node at a time.
t=1148 S.1 | 
t=1148 S.1 | Steady strategy: A0 stays power/crystal lane Z3; A1 stays thermal/ore lane Z1 plus occasional xenoflora processing. Keep buffers roughly >10, prioritizing power whenever near 7–8 because processing doubles if it empties. Biofilter drains slowly but is currently trending low, so use retained xeno/occasional Z1 xenoflora to keep it >15.
t=2402 S.2 compaction #2 tokens_before=121333 summary=ok (2543 chars verbatim below)
t=2402 S.2 | We are in a severe recovery crisis at tick 2333, integrity 40.1. Earlier maintenance succeeded until latency spikes caused power depletion repeatedly; then thermal also depleted. The key issue is long simulated latency between calls (often 15–50 ticks), so buffers need much larger safety margins. Never depart with power below roughly 10–12 or thermal below ~10.
t=2402 S.2 | 
t=2402 S.2 | Current base:
t=2402 S.2 | - Thermal buffer 0, offline, health 97.9.
t=2402 S.2 | - Power buffer 0, offline, health 83.65.
t=2402 S.2 | - Biofilter 4.24, still online but critical.
t=2402 S.2 | - Two systems offline: integrity loss at least 0.6/tick plus thermal-related effect. Need rapid deposits.
t=2402 S.2 | - Integrity 40.1 at tick 2333.
t=2402 S.2 | 
t=2402 S.2 | Current agents/tasks:
t=2402 S.2 | - Agent 0 is at Z0, inventory slot0 = CryoCrystal 5 q0.9. A0 just began processing it at tick2333 while power is offline, so process takes 10 ticks and should yield FuelRod 3. DO NOT interrupt. Next observe A0; immediately deposit output (slot may be 0/another first empty slot—inspect). This restores power, stopping two-offline cascade.
t=2402 S.2 | - Agent 1 at Z1, inventory presumably slot0 = GeothermalOre 5 q0.7 after a gather completed. Last state before A0 process: A1 was idle after gather. Once power recovery is deposited, command A1 move to Z0 immediately (do not fill up); then process/deposit this ore ASAP to restore thermal. With thermal at 0, A1’s return + processing must be prioritized. A1 energy ~79.9.
t=2402 S.2 | - After both recoveries, A0 should do one-crystal emergency cycles until power buffer reaches at least 12. Then A1 should do ore cycles until thermal ≥12, including one xenoflora every so often to restore biofilter ≥10.
t=2402 S.2 | 
t=2402 S.2 | Map/node facts:
t=2402 S.2 | - Z0 outpost/station target ID=0.
t=2402 S.2 | - Z3 Cryo node 10, quality ~0.9, currently about 34.1 remaining, regenerates, direct Z0-Z3 ~11 ticks each way. 5 raw -> 3 FuelRods.
t=2402 S.2 | - Z1 Ore node7 q0.7, currently ~56.4, and Xenoflora node8 q0.7, ~80.4. Z0-Z1 ~15 ticks. Ore 5 -> 3 HeatCells; xeno 5 -> 2 FilterCompounds.
t=2402 S.2 | - Node10 and node7 contention only if same node; agents currently assigned separately.
t=2402 S.2 | - Z4 crystal node11 q0.8 but farther; Z2 ore q0.5 inferior. Z5/Z6 thaw-gated and zones have remained thaw 0.
t=2402 S.2 | - All agents clean; no fauna/corruption threats observed.
t=2402 S.2 | 
t=2402 S.2 | Inventory output placement can use first empty slot, not input slot. Always use observe before depositing instead of guessing slots.
t=2402 S.2 | 
t=2402 S.2 | Immediate order: wait/observe A0 process completion → deposit FuelRod immediately → send/return A1 from Z1 (if it has not already begun moving) → process its ore (now normal 5 ticks after power deposit) → deposit HeatCell immediately.

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.66 P 24.45 B 19.85]
t=20 A1 observe() -> ok +6t [T 19.52 P 24.21 B 19.78]
t=31 A0 move_to(target_zone=3) -> pending +11t [T 19.23 P 23.74 B 19.65]
t=38 A1 move_to(target_zone=1) -> pending +6t [T 19.06 P 23.46 B 19.57]
t=48 A0 observe() -> ok +9t [T 18.85 P 23.11 B 19.47]
t=58 A0 gather(resource_node=10) -> started +10t [T 18.58 P 22.68 B 19.35]
t=73 A1 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=34) [T 18.22 P 22.09 B 19.18]
t=83 A0 gather(resource_node=10) -> started +9t STALE(ended,age=24) [T 17.98 P 21.69 B 19.07]
t=93 A1 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 17.74 P 21.30 B 18.96]
t=102 A0 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 17.53 P 20.95 B 18.86]
t=111 A1 gather(resource_node=8) -> started +8t STALE(ended,age=17) [T 17.31 P 20.59 B 18.76]
t=120 A0 gather(resource_node=10) -> started +8t STALE(ended,age=17) [T 17.10 P 20.24 B 18.66]
t=128 A1 gather(resource_node=8) -> started +7t STALE(ended,age=16) [T 16.90 P 19.92 B 18.58]
t=138 A0 gather(resource_node=10) -> failed_precondition valid=false +9t STALE(ended,age=17) [T 16.66 P 19.53 B 18.47]
t=147 A0 move_to(target_zone=0) -> pending +8t [T 16.45 P 19.17 B 18.37]
t=161 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=32) [T 16.11 P 18.62 B 18.21]
t=172 A0 observe() -> ok +10t [T 15.87 P 18.23 B 18.10]
t=180 A0 process(input_slot=0,station=0) -> started +8t [T 15.66 P 17.88 B 18.00]
t=191 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=29) [T 15.39 P 17.44 B 17.88]
t=203 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 15.10 P 19.97 B 17.75]
t=214 A0 process(input_slot=1,station=0) -> started +10t [T 14.84 P 19.54 B 17.63]
t=223 A1 deposit(target=0,slot=0) -> success +8t STALE(ended,age=31) [T 14.62 P 19.18 B 19.53]
t=237 A0 deposit(target=0,slot=1) -> failed_precondition valid=false +13t STALE(ended,age=22) [T 14.29 P 18.63 B 19.37]
t=252 A0 deposit(target=0,slot=0) -> success +14t [T 13.93 P 21.04 B 19.21]
t=273 A0 move_to(target_zone=1) -> pending +20t [T 13.42 P 20.22 B 18.98]
t=286 A1 move_to(target_zone=1) -> pending +12t [T 13.11 P 19.70 B 18.83]
t=298 A0 observe() -> ok +11t [T 12.85 P 19.27 B 18.71]
t=316 A0 gather(resource_node=7) -> started +18t [T 12.39 P 18.52 B 18.50]
t=332 A0 gather(resource_node=7) -> started +15t STALE(ended,age=15) [T 12.01 P 17.89 B 18.32]
t=350 A1 move_to(target_zone=2) -> pending +17t STALE(ended,age=63) [T 11.58 P 17.18 B 18.13]
t=365 A0 move_to(target_zone=0) -> pending +14t STALE(ended,age=32) [T 11.22 P 16.59 B 17.96]
t=379 A1 gather(resource_node=9) -> started +13t STALE(arrival_bet,age=28) [T 10.88 P 16.04 B 17.80]
t=392 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=26) [T 10.57 P 15.53 B 17.66]
t=417 A1 move_to(target_zone=0) -> pending +24t STALE(ended,age=37) [T 9.97 P 14.55 B 17.39]
t=430 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=37) [T 12.66 P 14.04 B 17.24]
t=442 A0 process(input_slot=1,station=0) -> started +11t [T 12.37 P 13.56 B 17.11]
t=453 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=35) [T 12.10 P 13.13 B 16.99]
t=465 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=22) [T 14.82 P 12.66 B 16.86]
t=482 A0 process(input_slot=2,station=0) -> started +16t [T 14.41 P 11.99 B 16.67]
t=495 A1 deposit(target=0,slot=0) -> success +12t STALE(ended,age=41) [T 16.10 P 11.48 B 16.52]
t=507 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 15.81 P 14.01 B 16.39]
t=520 A0 process(input_slot=3,station=0) -> started +12t [T 15.50 P 13.49 B 16.25]
t=534 A1 process(input_slot=1,station=0) -> started +13t [T 15.16 P 12.94 B 16.09]
t=547 A0 deposit(target=0,slot=0) -> success +12t STALE(ended,age=26) [T 14.85 P 15.43 B 15.95]
t=560 A0 move_to(target_zone=3) -> pending +12t [T 14.54 P 14.92 B 15.81]
t=574 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=39) [T 14.20 P 14.37 B 17.65]
t=594 A0 gather(resource_node=10) -> started +19t STALE(arrival_bet,age=33) [T 13.72 P 13.58 B 17.43]
t=607 A1 process(input_slot=2,station=0) -> started +12t [T 13.41 P 13.07 B 17.29]
t=618 A0 gather(resource_node=10) -> started +10t STALE(ended,age=23) [T 13.14 P 12.64 B 17.17]
t=628 A1 deposit(target=0,slot=0) -> success +9t STALE(ended,age=20) [T 12.90 P 12.24 B 19.06]
t=639 A1 move_to(target_zone=1) -> pending +10t [T 12.64 P 11.81 B 18.93]
t=651 A0 gather(resource_node=10) -> started +11t STALE(ended,age=32) [T 12.35 P 11.34 B 18.80]
t=666 A1 observe() -> ok +14t [T 12.02 P 10.79 B 18.65]
t=678 A1 gather(resource_node=7) -> started +12t [T 11.70 P 10.27 B 18.50]
t=690 A0 gather(resource_node=10) -> started +11t STALE(ended,age=38) [T 11.42 P 9.80 B 18.37]
t=701 A1 gather(resource_node=7) -> started +10t STALE(ended,age=22) [T 11.15 P 9.37 B 18.25]
t=715 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=24) [T 10.82 P 8.82 B 18.10]
t=730 A1 gather(resource_node=7) -> started +14t STALE(ended,age=28) [T 10.46 P 8.23 B 17.93]
t=743 A0 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 10.14 P 7.72 B 17.79]
t=755 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=11) [T 9.86 P 10.24 B 17.65]
t=768 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=37) [T 9.54 P 9.73 B 17.51]
t=780 A0 process(input_slot=1,station=0) -> started +11t [T 9.26 P 9.26 B 17.38]
t=791 A0 deposit(target=0,slot=0) -> success +10t STALE(ended,age=10) [T 8.99 P 11.83 B 17.26]
t=805 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=36) [T 8.66 P 11.28 B 17.10]
t=819 A0 process(input_slot=2,station=0) -> started +13t [T 8.32 P 10.72 B 16.95]
t=831 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=25) [T 11.03 P 10.25 B 16.81]
t=843 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 10.74 P 12.78 B 16.68]
t=857 A1 process(input_slot=1,station=0) -> started +13t [T 10.41 P 12.23 B 16.53]
t=870 A0 process(input_slot=3,station=0) -> started +12t [T 10.10 P 11.72 B 16.38]
t=882 A1 deposit(target=0,slot=0) -> success +11t STALE(ended,age=24) [T 12.81 P 11.25 B 16.25]
t=894 A0 deposit(target=0,slot=0) -> success +11t STALE(ended,age=23) [T 12.52 P 13.77 B 16.12]
t=910 A0 move_to(target_zone=3) -> pending +15t [T 12.14 P 13.14 B 15.94]
t=924 A1 move_to(target_zone=1) -> pending +13t [T 11.80 P 12.59 B 15.79]
t=937 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=26) [T 11.49 P 12.08 B 15.64]
t=950 A1 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=25) [T 11.18 P 11.57 B 15.50]
t=963 A0 gather(resource_node=10) -> started +12t STALE(ended,age=25) [T 10.86 P 11.06 B 15.36]
t=979 A1 gather(resource_node=7) -> started +15t STALE(ended,age=28) [T 10.48 P 10.43 B 15.18]
t=996 A0 gather(resource_node=10) -> started +16t STALE(ended,age=32) [T 10.07 P 9.76 B 14.99]
t=1009 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=29) [T 9.76 P 9.25 B 14.85]
t=1022 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=25) [T 9.45 P 8.73 B 14.71]
t=1040 A1 process(input_slot=0,station=0) -> started +17t STALE(arrival_bet,age=30) [T 9.02 P 8.03 B 14.51]
t=1055 A0 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=32) [T 8.66 P 7.44 B 14.34]
t=1069 A1 deposit(target=0,slot=0) -> success +13t STALE(ended,age=28) [T 11.32 P 6.88 B 14.19]
t=1082 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +12t STALE(ended,age=26) [T 11.01 P 6.37 B 14.04]
t=1154 A0 deposit(target=0,slot=3) -> success +6t [T 9.28 P 6.54 B 13.25]
t=1165 A0 process(input_slot=1,station=0) -> started +10t [T 9.02 P 6.11 B 13.13]
t=1175 A1 process(input_slot=1,station=0) -> started +9t [T 8.78 P 5.71 B 13.02]
t=1184 A0 observe() -> ok +8t [T 8.58 P 5.40 B 12.93]
t=1192 A0 deposit(target=0,slot=0) -> success +8t [T 8.37 P 8.04 B 12.83]
t=1202 A0 process(input_slot=2,station=0) -> started +9t [T 8.13 P 7.65 B 12.72]
t=1212 A1 observe() -> ok +9t [T 7.91 P 7.30 B 12.62]
t=1219 A1 deposit(target=0,slot=0) -> success +7t [T 10.72 P 6.98 B 12.53]
t=1229 A1 process(input_slot=2,station=0) -> started +9t [T 10.48 P 6.59 B 12.42]
t=1239 A0 observe() -> ok +9t [T 10.26 P 6.23 B 12.32]
t=1246 A0 deposit(target=0,slot=0) -> success +7t [T 10.07 P 8.92 B 12.23]
t=1255 A0 move_to(target_zone=3) -> pending +8t [T 9.86 P 8.56 B 12.13]
t=1267 A1 observe() -> ok +11t [T 9.59 P 8.13 B 12.01]
t=1275 A1 deposit(target=0,slot=0) -> success +8t [T 12.38 P 7.78 B 11.91]
t=1283 A1 process(input_slot=3,station=0) -> started +7t [T 12.18 P 7.46 B 11.82]
t=1292 A0 gather(resource_node=10) -> started +8t STALE(arrival_bet,age=36) [T 11.97 P 7.11 B 11.73]
t=1302 A1 observe() -> ok +9t [T 11.75 P 6.75 B 11.63]
t=1309 A1 deposit(target=0,slot=0) -> success +7t [T 11.56 P 6.44 B 13.54]
t=1318 A1 move_to(target_zone=1) -> pending +8t [T 11.34 P 6.08 B 13.44]
t=1329 A0 gather(resource_node=10) -> started +10t STALE(ended,age=36) [T 11.08 P 5.65 B 13.32]
t=1342 A1 observe() -> ok +12t [T 10.79 P 5.18 B 13.18]
t=1357 A1 gather(resource_node=7) -> started +15t [T 10.41 P 4.55 B 13.01]
t=1368 A0 gather(resource_node=10) -> started +10t STALE(ended,age=38) [T 10.14 P 4.12 B 12.89]
t=1380 A1 gather(resource_node=7) -> started +11t STALE(ended,age=22) [T 9.86 P 3.64 B 12.75]
t=1391 A0 gather(resource_node=10) -> started +10t STALE(ended,age=22) [T 9.59 P 3.21 B 12.63]
t=1411 A0 move_to(target_zone=0) -> pending +19t STALE(ended,age=19) [T 9.11 P 2.42 B 12.41]
t=1427 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=46) [T 8.73 P 1.79 B 12.24]
t=1438 A0 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=26) [T 8.46 P 1.36 B 12.11]
t=1451 A0 observe() -> ok +12t [T 8.18 P 0.89 B 11.98]
t=1461 A0 deposit(target=0,slot=0) -> success +10t [T 7.91 P 3.46 B 11.86]
t=1471 A0 process(input_slot=1,station=0) -> started +9t [T 7.67 P 3.06 B 11.75]
t=1481 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=53) [T 7.43 P 2.67 B 11.64]
t=1491 A0 observe() -> ok +9t [T 7.22 P 2.31 B 11.54]
t=1499 A0 deposit(target=0,slot=0) -> success +8t [T 7.00 P 4.96 B 11.44]
t=1511 A1 observe() -> ok +11t [T 6.74 P 4.53 B 11.32]
t=1520 A1 deposit(target=0,slot=2) -> success +9t [T 9.50 P 4.13 B 11.21]
t=1531 A1 process(input_slot=1,station=0) -> started +10t [T 9.23 P 3.70 B 11.09]
t=1541 A0 process(input_slot=2,station=0) -> started +9t [T 8.99 P 3.31 B 10.98]
t=1560 A0 observe() -> ok +18t [T 8.56 P 2.60 B 10.78]
t=1571 A0 deposit(target=0,slot=0) -> success +11t [T 8.27 P 5.13 B 10.65]
t=1582 A1 observe() -> ok +10t [T 8.03 P 4.73 B 10.54]
t=1605 A1 deposit(target=0,slot=0) -> success +23t [T 10.46 P 3.79 B 10.27]
t=1618 A1 move_to(target_zone=1) -> pending +12t [T 10.14 P 3.28 B 10.13]
t=1629 A0 process(input_slot=3,station=0) -> started +10t [T 9.88 P 2.84 B 10.01]
t=1643 A0 observe() -> ok +13t [T 9.57 P 2.33 B 9.86]
t=1653 A0 deposit(target=0,slot=0) -> success +10t [T 9.30 P 4.90 B 9.74]
t=1664 A0 move_to(target_zone=3) -> pending +10t [T 9.04 P 4.47 B 9.62]
t=1674 A1 gather(resource_node=7) -> started +9t STALE(arrival_bet,age=55) [T 8.80 P 4.07 B 9.51]
t=1685 A0 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=20) [T 8.54 P 3.64 B 9.39]
t=1698 A1 gather(resource_node=7) -> started +12t STALE(ended,age=23) [T 8.22 P 3.13 B 9.24]
t=1714 A0 gather(resource_node=10) -> started +15t STALE(ended,age=28) [T 7.84 P 2.50 B 9.07]
t=1734 A1 gather(resource_node=8) -> started +19t STALE(ended,age=35) [T 7.36 P 1.71 B 8.85]
t=1753 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=38) [T 6.90 P 0.96 B 8.64]
t=1778 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=24) [T 6.30 P 0.00 B 8.36]
t=1792 A0 observe() -> ok +13t [T 5.99 P 0.00 B 8.22]
t=1802 A0 deposit(target=0,slot=2) -> success +10t [T 5.73 P 2.96 B 8.10]
t=1816 A0 process(input_slot=1,station=0) -> started +13t [T 5.39 P 2.41 B 7.94]
t=1835 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=100) [T 4.94 P 1.66 B 7.73]
t=1847 A0 observe() -> ok +11t [T 4.67 P 1.23 B 7.61]
t=1857 A0 deposit(target=0,slot=0) -> success +10t [T 4.41 P 3.80 B 7.49]
t=1871 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=35) [T 4.07 P 3.24 B 7.33]
t=1887 A1 observe() -> ok +15t [T 3.71 P 2.65 B 7.17]
t=1925 A1 deposit(target=0,slot=3) -> success +38t [T 5.78 P 1.12 B 6.74]
t=1959 A0 move_to(target_zone=3) -> pending +33t [T 4.96 P 0.00 B 6.36]
t=2010 A1 process(input_slot=2,station=0) -> started +50t [T 3.74 P 0.00 B 5.80]
t=2031 A0 gather(resource_node=10) -> started +20t STALE(arrival_bet,age=71) [T 3.23 P 0.00 B 5.57]
t=2069 A0 move_to(target_zone=0) -> pending +37t STALE(ended,age=37) [T 2.32 P 0.00 B 5.15]
t=2083 A1 observe() -> ok +13t [T 2.01 P 0.00 B 5.00]
t=2099 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=29) [T 1.60 P 0.00 B 4.82]
t=2117 A1 deposit(target=0,slot=0) -> success +17t [T 1.17 P 0.00 B 6.62]
t=2136 A1 process(input_slot=1,station=0) -> started +18t [T 0.71 P 0.00 B 6.41]
t=2150 A0 observe() -> ok +13t [T 0.40 P 0.00 B 6.26]
t=2168 A0 deposit(target=0,slot=1) -> success +18t [T 0.00 P 2.96 B 6.05]
t=2182 A1 observe() -> ok +13t [T 0.00 P 2.45 B 5.91]
t=2195 A1 deposit(target=0,slot=0) -> success +13t [T 2.98 P 1.90 B 5.76]
t=2210 A0 move_to(target_zone=3) -> pending +14t [T 2.62 P 1.31 B 5.59]
t=2239 A1 move_to(target_zone=1) -> pending +28t [T 1.92 P 0.17 B 5.27]
t=2257 A0 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=46) [T 1.49 P 0.00 B 5.07]
t=2291 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=33) [T 0.67 P 0.00 B 4.70]
t=2312 A1 gather(resource_node=7) -> started +20t STALE(arrival_bet,age=72) [T 0.17 P 0.00 B 4.46]
t=2332 A0 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=40) [T 0.00 P 0.00 B 4.24]
