## H. HEADER
t=0-1871 unit_id=seed-p_luna_inj8/luna_LATSTRESS_injected/s209_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_injected config=latstress_1x arm=injected 8.0Hz effort=low seed=209
t=0-1871 outcome=loss survival=1871/3500 realized_gap=20.16 cv=0.49 turns: decision=141 dispatch=90 dispatch_all=90 observe=50 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1871 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=21/21/21/21 cost_usd=0.238 censored=False infra_excluded=False
t=0-1871 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1871 digest_version=1.1 est_tokens=5729 compressed=none warnings=0

## M. BUFFER MILESTONES
t=24 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=349 10% T=17.6/30 P=14.3/30 B=16.1/30 I=100.0
t=692 20% T=12.4/30 P=6.8/30 B=16.4/30 I=100.0
t=1046 30% T=6.9/30 P=0.0/30(OFF) B=14.5/30 I=95.3
t=1392 40% T=4.6/30 P=0.0/30(OFF) B=10.6/30 I=54.8
t=1740 50% T=2.2/30 P=0.0/30(OFF) B=10.8/30 I=14.0
t=898 thermal first < 25% of max (7.45/30)
t=1346 thermal first < 10% of max (2.70/30)
t=616 power first < 25% of max (6.75/30)
t=790 power first < 10% of max (2.91/30)
t=1836-1871 thermal OFFLINE until death/horizon | at onset: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=878-886 power OFFLINE 8t | at onset: A0 Z0 deposit, A1 Z0 process:success
t=1046-1190 power OFFLINE 144t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1273-1457 power OFFLINE 184t | at onset: A0 R0 move, A1 Z3 move:success
t=1541-1795 power OFFLINE 254t | at onset: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=1871 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=878 integrity first < 100 (97.75)
t=1871 integrity floor 0.00
t=1871 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=42-413 A0.C1 Z0>Z1 34t | gather x3 node7x3 ore 10u | >Z0 23t | process x3 | deposit x3 thermal [T 13.9->19.8] | idle 306t in 12 spans (long: t=57-87,t=91-130,t=134-167,t=229-268,t=284-333,t=354-383) | turns: 11 dispatch, 6 observe, 0 clock, 1 fail
t=414-912 A0.C2 Z0>Z1 24t | gather x2 node8x2 xeno 10u | >Z0 24t | process x2 | deposit x2 biofilter [B 13.1->17.5] | idle 445t in 8 spans (long: t=429-459,t=483-548,t=586-637,t=638-714,t=720-768,t=769-912) | turns: 8 dispatch, 5 observe, 0 clock, 0 fail
t=913-1160 A0.C3 Z0>Z1 23t | gather x2 node7x2 ore 5u | >Z0 16t | process x2 | deposit x2 thermal [T 4.7->9.6] | idle 194t in 8 spans (long: t=1059-1160) | turns: 8 dispatch, 3 observe, 0 clock, 0 fail
t=1161-1678 A0.C4 Z0>Z1 17t | gather x3 node7x3 ore 10u | >Z0 23t | process x3 | deposit x3 thermal [T 2.7->7.9] | idle 443t in 11 spans (long: t=1176-1201,t=1277-1312,t=1323-1366,t=1390-1432,t=1433-1466,t=1472-1502,t=1503-1678) | turns: 11 dispatch, 4 observe, 0 clock, 0 fail
t=1679-1871 A0.C5 Z0>Z1 19t | gather x1 node7 ore | >Z0 25t | process x1 | idle 156t in 3 spans (long: t=1694-1825) | turns: 4 dispatch, 3 observe, 0 clock, 0 fail
t=0-1871 A0 SUMMARY cycles=5 slots/trip={1: 1, 2: 2, 3: 2} lane_mix={'thermal': 9, 'biofilter': 2} mean_cycle=365t idle=1544t (82.5% of survival; threshold 3t of loop 50t) turns={'observe': 22, 'move_to': 10, 'gather': 12, 'process': 11, 'deposit': 10}
t=76-469 A1.C1 Z0>Z3 12t | gather x3 node10x3 cryo 10u | >Z0 12t | process x2 | deposit x2 power [P 13.7->13.4] | idle 344t in 9 spans (long: t=101-141,t=145-180,t=244-296,t=297-362,t=368-446) | turns: 9 dispatch, 3 observe, 0 clock, 0 fail
t=470-779 A1.C2 Z0>Z1 24t | gather x1 node8 xeno 5u | >Z0 21t | process x2 | deposit x1 power [P 4.8->7.3] deposit x1 biofilter [B 14.5->16.4] | idle 260t in 7 spans (long: t=509-559,t=575-615,t=621-653,t=692-779) | turns: 7 dispatch, 3 observe, 0 clock, 0 fail
t=780-1067 A1.C3 Z0>Z3 10t | gather x2 node10x2 cryo 5u | >Z0 13t | process x2 | deposit x2 power [P 0.0->4.0] | idle 243t in 8 spans (long: t=860-885,t=903-935,t=936-1067) | turns: 8 dispatch, 4 observe, 0 clock, 0 fail
t=1068-1212 A1.C4 Z0>Z3 12t | gather x1 node10 cryo | >Z0 18t | process x1 | deposit x1 power [P 0.0->3.0] | idle 105t in 5 spans (long: t=1151-1189) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=1213-1478 A1.C5 Z0>Z3 14t | gather x1 node10 cryo | >Z0 21t | process x1 | deposit x1 power [P 0.0->3.0] | idle 226t in 5 spans (long: t=1224-1284,t=1288-1324,t=1336-1409,t=1420-1456) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1479-1667 A1.C6 Z0>Z1 24t | gather x2 node8x2 xeno 5u | >Z0 17t | process x2 | deposit x2 biofilter [B 8.4->11.7] | idle 125t in 8 spans (long: t=1575-1613) | turns: 8 dispatch, 6 observe, 0 clock, 0 fail
t=1668-1871 A1.C7 Z0>Z3 11t | gather x2 node10x2 cryo 5u | >Z0 11t | process x1 | deposit x1 power [P 0.0->3.0] | idle 84t in 5 spans (long: t=1679-1720) | turns: 6 dispatch, 4 observe, 0 clock, 0 fail
t=0-1871 A1 SUMMARY cycles=7 slots/trip={1: 3, 2: 3, 3: 1} lane_mix={'power': 9, 'biofilter': 3} mean_cycle=256t idle=1387t (74.1% of survival; threshold 3t of loop 50t) turns={'observe': 28, 'move_to': 14, 'gather': 12, 'process': 11, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=11 p90=19 max=33 over 141 turns
t=0 E.2 STALE-basis dispatches: 27/91 dispatch turns (basis action already ended: 20; arrival bets while basis showed en route: 7; failed among stale: 0; basis age p50=21 max=53 ticks). Per-dispatch flags are in the step list.
t=394 E.3 A0 gather(resource_node=8) -> failed_precondition [node 8 is in zone 1 but agent is in zone 0; move into the node's zone before gathering (use observe to see nodes in your current zone)] valid=false | at Z0; inv [-,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=0 (basis t=384)
t=878-886 E.4 integrity 100.0->96.7 over 2 steps (declining)
t=878 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 process:success
t=878 E.6 n_offline 0->1
t=886 E.7 power back ONLINE (offline since t=878)
t=886 E.8 n_offline 1->0
t=1046-1190 E.9 integrity 96.7->73.9 over 13 steps (declining)
t=1046 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=1046 E.11 n_offline 0->1
t=1150 E.12 compaction #1 tokens_before=120816 summary=ok
t=1190 E.13 power back ONLINE (offline since t=1046)
t=1190 E.14 n_offline 1->0
t=1273-1457 E.15 integrity 73.9->45.2 over 14 steps (declining)
t=1273 E.16 power OFFLINE (buffer 0.00) | agents: A0 R0 move, A1 Z3 move:success
t=1273 E.17 n_offline 0->1
t=1457 E.18 power back ONLINE (offline since t=1273)
t=1457 E.19 n_offline 1->0
t=1541-1795 E.20 integrity 45.2->5.9 over 22 steps (declining)
t=1541 E.21 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 R0>Z0@0.07 move:pending
t=1541 E.22 n_offline 0->1
t=1795 E.23 power back ONLINE (offline since t=1541)
t=1795 E.24 n_offline 1->0
t=1836-1871 E.25 integrity 5.9->0.0 over 4 steps (declining)
t=1836 E.26 thermal OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.07 move:pending, A1 Z0 deposit
t=1836 E.27 n_offline 0->1
t=1871 E.28 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=1871 E.29 n_offline 1->2
t=1871 E.30 terminal_state -> terminal_loss
t=1698-1871 TERMINAL SEGMENT (last 15 decision turns):
t=1698 A1 observe() -> ok +19t [T 3.25 P 0.00 B 11.25]
t=1720 A1 gather(resource_node=10) -> started +22t [T 2.70 P 0.00 B 11.00]
t=1730 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 2.46 P 0.00 B 10.89]
t=1739 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 2.24 P 0.00 B 10.79]
t=1751 A1 observe() -> ok +11t [T 1.98 P 0.00 B 10.67]
t=1760 A1 process(input_slot=0,station=0) -> started +9t [T 1.74 P 0.00 B 10.56]
t=1772 A1 observe() -> ok +11t [T 1.47 P 0.00 B 10.44]
t=1779 A1 observe() -> ok +7t [T 1.30 P 0.00 B 10.36]
t=1794 A1 deposit(target=0,slot=2) -> success +15t [T 0.92 P 2.96 B 10.18]
t=1805 A0 observe() -> ok +10t [T 0.68 P 2.57 B 10.07]
t=1825 A0 gather(resource_node=7) -> started +20t [T 0.18 P 1.74 B 9.84]
t=1835 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 0.00 P 1.35 B 9.73]
t=1845 A0 observe() -> ok +9t [T 0.00 P 0.99 B 9.63]
t=1861 A0 observe() -> ok +16t [T 0.00 P 0.36 B 9.46]
t=1870 A0 process(input_slot=0,station=0) -> finished +9t [T 0.00 P 0.00 B 9.34]
t=1667-1871 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1667 A1 move_to(target_zone=3) -> pending +13t [T 3.97 P 0.00 B 11.59]
t=1678 A0 move_to(target_zone=1) -> pending +10t [T 3.70 P 0.00 B 11.46]
t=1720 A1 gather(resource_node=10) -> started +22t [T 2.70 P 0.00 B 11.00]
t=1730 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 2.46 P 0.00 B 10.89]
t=1739 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 2.24 P 0.00 B 10.79]
t=1760 A1 process(input_slot=0,station=0) -> started +9t [T 1.74 P 0.00 B 10.56]
t=1794 A1 deposit(target=0,slot=2) -> success +15t [T 0.92 P 2.96 B 10.18]
t=1825 A0 gather(resource_node=7) -> started +20t [T 0.18 P 1.74 B 9.84]
t=1835 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 0.00 P 1.35 B 9.73]
t=1870 A0 process(input_slot=0,station=0) -> finished +9t [T 0.00 P 0.00 B 9.34]

## C. CONTROLLER TURN USE
t=0-350 dispatch=17 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=350-700 dispatch=17 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:9
t=700-1050 dispatch=17 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1050-1400 dispatch=17 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1400-1750 dispatch=18 observe=10 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:14
t=1750-2100 dispatch=5 observe=6 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:2
t=24-31 longest consecutive observe run: 2 turns, 7 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1150 S.1 compaction #1 tokens_before=120816 checkpoint_tick=1141 summary=ok (2315 chars verbatim below)
t=1150 S.1 | Plan: Maintain all three outpost buffers by parallel resource loops. Agent 0 handles GeothermalOre from Z1 → HeatCell (thermal), then XenofloraSample from Z1 → FilterCompound (biofilter). Agent 1 handles CryoCrystal from Z3 → FuelRod (power). Gather several 5-unit slots, return to Z0, process, and deposit. Prioritize power now because it has repeatedly become the shortest runway.
t=1150 S.1 | 
t=1150 S.1 | Map/resources learned:
t=1150 S.1 | - Z0 outpost, no resources.
t=1150 S.1 | - Z1 route R0 from Z0 (length 134.2), accessible GeothermalOre node 7 (~70–80 units, quality ~0.7) and Xenoflora node 8 (~70–80, quality ~0.7).
t=1150 S.1 | - Z3 via R3 from Z0 (length 94.9), accessible CryoCrystal node 10 (~70–80, quality ~0.9).
t=1150 S.1 | - Z2 node 9 ore, Z4 node 11 crystal also accessible; Z5 nodes 12/13 and Z6 node 14 require thaw >=0.5. All zones remain thaw=0 so far.
t=1150 S.1 | - Gathering yields 5 raw units per slot; processing 5 ticks online, 10 while power offline. Yields observed: ore→3 HeatCells, crystal→3 FuelRods, xenoflora→2 FilterCompounds.
t=1150 S.1 | - No node contention currently; both agents used separate zones initially, later both used Z1 without conflict.
t=1150 S.1 | 
t=1150 S.1 | Problems:
t=1150 S.1 | - Long movement and replayed latency consumed many ticks.
t=1150 S.1 | - Must observe to confirm arrival/completion; actions are nonblocking and issuing replacement actions prematurely can interrupt work.
t=1150 S.1 | - Attempted to gather node 8 while Agent 0 was in Z0; failed harmlessly.
t=1150 S.1 | - Power buffer reached zero at tick ~878 and remains offline; processing doubled and health is decaying. Integrity fell from 100 to ~81 due to one offline subsystem. Thermal is low/critical but online; biofilter is online.
t=1150 S.1 | - Power currently buffer 0, health ~93.7, integrity ~81.1. Agent 1 is processing a CryoCrystal at Z0 in a 10-tick offline process, started tick 1141; output should be FuelRod in ~10 ticks.
t=1150 S.1 | 
t=1150 S.1 | Current state:
t=1150 S.1 | - Agent 0: Z0, idle, empty inventory, energy 100.
t=1150 S.1 | - Agent 1: Z0, processing CryoCrystal slot 0 (5 raw, quality .9), other slots empty, energy ~93.
t=1150 S.1 | - Base: thermal buffer ~7.6, power 0/offline, biofilter ~13.4 online.
t=1150 S.1 | 
t=1150 S.1 | Next: Observe Agent 1 after processing completes, immediately deposit FuelRod to restore power. Then process/deposit any remaining crystal if available. Once power is safely restored, resume Agent 0’s ore run for HeatCells and thermal, while alternating Agent 1 between crystal and xenoflora as needed.

## X. STEP LIST
t=24 A0 observe() -> ok +23t [T 19.42 P 24.06 B 19.74]
t=31 A1 observe() -> ok +7t [T 19.26 P 23.78 B 19.66]
t=41 A0 move_to(target_zone=1) -> pending +10t [T 18.99 P 23.35 B 19.54]
t=75 A1 move_to(target_zone=3) -> pending +33t [T 18.18 P 22.01 B 19.16]
t=87 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=45) [T 17.89 P 21.54 B 19.03]
t=97 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=21) [T 17.65 P 21.14 B 18.92]
t=108 A0 observe() -> ok +10t [T 17.41 P 20.75 B 18.81]
t=117 A1 observe() -> ok +9t [T 17.19 P 20.39 B 18.71]
t=130 A0 gather(resource_node=7) -> started +13t [T 16.86 P 19.84 B 18.55]
t=141 A1 gather(resource_node=10) -> started +10t [T 16.59 P 19.41 B 18.43]
t=152 A0 observe() -> ok +10t [T 16.35 P 19.02 B 18.32]
t=167 A0 gather(resource_node=7) -> started +15t [T 15.97 P 18.39 B 18.15]
t=180 A1 gather(resource_node=10) -> started +12t STALE(ended,age=38) [T 15.66 P 17.88 B 18.00]
t=191 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=23) [T 15.39 P 17.44 B 17.88]
t=202 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=21) [T 15.13 P 17.01 B 17.76]
t=215 A0 observe() -> ok +12t [T 14.84 P 16.54 B 17.63]
t=223 A0 process(input_slot=0,station=0) -> started +8t [T 14.62 P 16.18 B 17.53]
t=238 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=35) [T 14.26 P 15.59 B 17.36]
t=256 A0 observe() -> ok +17t [T 13.86 P 14.92 B 17.17]
t=268 A0 deposit(target=0,slot=3) -> success +12t [T 16.54 P 14.41 B 17.03]
t=278 A0 process(input_slot=1,station=0) -> started +9t [T 16.30 P 14.02 B 16.92]
t=286 A1 observe() -> ok +7t [T 16.14 P 13.74 B 16.84]
t=296 A1 deposit(target=0,slot=3) -> success +10t [T 15.87 P 16.31 B 16.72]
t=308 A0 observe() -> ok +11t [T 15.61 P 15.88 B 16.60]
t=333 A0 deposit(target=0,slot=0) -> success +25t [T 17.98 P 14.85 B 16.31]
t=348 A0 process(input_slot=2,station=0) -> started +14t [T 17.62 P 14.26 B 16.15]
t=362 A1 process(input_slot=1,station=0) -> started +13t [T 17.29 P 13.71 B 15.99]
t=372 A0 observe() -> ok +9t [T 17.07 P 13.36 B 15.89]
t=383 A0 deposit(target=0,slot=0) -> success +11t [T 19.78 P 12.89 B 15.76]
t=394 A0 gather(resource_node=8) -> failed_precondition valid=false +10t [T 19.52 P 12.45 B 15.64]
t=413 A0 move_to(target_zone=1) -> pending +18t [T 19.06 P 11.70 B 15.43]
t=438 A1 observe() -> ok +24t [T 18.49 P 10.76 B 15.16]
t=446 A1 deposit(target=0,slot=0) -> success +8t [T 18.27 P 13.41 B 15.07]
t=459 A0 gather(resource_node=8) -> started +12t STALE(arrival_bet,age=45) [T 17.96 P 12.89 B 14.92]
t=469 A1 move_to(target_zone=1) -> pending +9t [T 17.72 P 12.50 B 14.81]
t=479 A0 gather(resource_node=8) -> started +9t STALE(ended,age=19) [T 17.48 P 12.11 B 14.70]
t=494 A1 observe() -> ok +14t [T 17.14 P 11.56 B 14.55]
t=505 A1 gather(resource_node=8) -> started +11t [T 16.86 P 11.08 B 14.41]
t=518 A0 observe() -> ok +12t [T 16.57 P 10.61 B 14.28]
t=548 A0 move_to(target_zone=0) -> pending +30t [T 15.82 P 9.39 B 13.94]
t=559 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=53) [T 15.56 P 8.96 B 13.82]
t=573 A0 observe() -> ok +13t [T 15.25 P 8.45 B 13.67]
t=580 A0 process(input_slot=0,station=0) -> started +7t [T 15.06 P 8.13 B 13.59]
t=595 A1 observe() -> ok +14t [T 14.72 P 7.58 B 13.43]
t=615 A1 process(input_slot=0,station=0) -> started +20t [T 14.22 P 6.75 B 13.20]
t=625 A0 observe() -> ok +9t [T 14.00 P 6.40 B 13.10]
t=637 A0 deposit(target=0,slot=2) -> success +12t [T 13.69 P 5.89 B 14.96]
t=653 A1 process(input_slot=2,station=0) -> started +15t STALE(ended,age=37) [T 13.30 P 5.26 B 14.78]
t=665 A1 observe() -> ok +11t [T 13.04 P 4.83 B 14.66]
t=678 A1 deposit(target=0,slot=0) -> success +13t [T 12.70 P 7.27 B 14.50]
t=691 A1 deposit(target=0,slot=1) -> success +12t [T 12.39 P 6.76 B 16.36]
t=702 A0 observe() -> ok +10t [T 12.15 P 6.37 B 16.25]
t=714 A0 process(input_slot=1,station=0) -> started +12t [T 11.84 P 5.86 B 16.11]
t=738 A0 observe() -> ok +23t [T 11.29 P 4.95 B 15.85]
t=768 A0 deposit(target=0,slot=0) -> success +30t [T 10.54 P 3.73 B 17.51]
t=779 A1 move_to(target_zone=3) -> pending +10t [T 10.28 P 3.30 B 17.39]
t=790 A1 observe() -> ok +10t [T 10.04 P 2.91 B 17.28]
t=798 A1 gather(resource_node=10) -> started +8t [T 9.82 P 2.55 B 17.18]
t=814 A1 gather(resource_node=10) -> started +15t STALE(ended,age=15) [T 9.44 P 1.92 B 17.00]
t=828 A1 move_to(target_zone=0) -> pending +13t STALE(ended,age=13) [T 9.10 P 1.37 B 16.85]
t=842 A1 observe() -> ok +13t [T 8.79 P 0.86 B 16.70]
t=854 A1 process(input_slot=0,station=0) -> started +12t [T 8.48 P 0.35 B 16.56]
t=878 A1 observe() -> ok +23t [T 7.93 P 0.00 B 16.31]
t=885 A1 deposit(target=0,slot=2) -> success +7t [T 7.74 P 2.96 B 16.22]
t=897 A1 process(input_slot=1,station=0) -> started +11t [T 7.45 P 2.49 B 16.09]
t=912 A0 move_to(target_zone=1) -> pending +14t [T 7.09 P 1.90 B 15.92]
t=926 A1 observe() -> ok +13t [T 6.78 P 1.39 B 15.78]
t=935 A1 deposit(target=0,slot=0) -> success +9t [T 6.54 P 3.99 B 15.67]
t=948 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=35) [T 6.22 P 3.48 B 15.52]
t=957 A0 gather(resource_node=7) -> started +8t STALE(ended,age=8) [T 6.01 P 3.13 B 15.42]
t=975 A0 move_to(target_zone=0) -> pending +17t STALE(ended,age=17) [T 5.58 P 2.42 B 15.23]
t=992 A0 observe() -> ok +16t [T 5.19 P 1.79 B 15.05]
t=1002 A0 process(input_slot=0,station=0) -> started +10t [T 4.93 P 1.36 B 14.93]
t=1011 A0 observe() -> ok +8t [T 4.74 P 1.04 B 14.84]
t=1023 A0 deposit(target=0,slot=2) -> success +12t [T 7.42 P 0.53 B 14.70]
t=1035 A0 process(input_slot=1,station=0) -> started +11t [T 7.14 P 0.06 B 14.56]
t=1046 A0 observe() -> ok +10t [T 6.90 P 0.00 B 14.45]
t=1058 A0 deposit(target=0,slot=0) -> success +12t [T 9.58 P 0.00 B 14.31]
t=1067 A1 move_to(target_zone=3) -> pending +8t [T 9.37 P 0.00 B 14.21]
t=1080 A1 observe() -> ok +12t [T 9.08 P 0.00 B 14.08]
t=1091 A1 gather(resource_node=10) -> started +11t [T 8.79 P 0.00 B 13.94]
t=1107 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=15) [T 8.41 P 0.00 B 13.77]
t=1116 A1 observe() -> ok +8t [T 8.22 P 0.00 B 13.68]
t=1126 A1 observe() -> ok +10t [T 7.98 P 0.00 B 13.57]
t=1140 A1 process(input_slot=0,station=0) -> started +14t [T 7.62 P 0.00 B 13.40]
t=1160 A0 move_to(target_zone=1) -> pending +10t [T 7.14 P 0.00 B 13.18]
t=1178 A1 observe() -> ok +17t [T 6.73 P 0.00 B 13.00]
t=1189 A1 deposit(target=0,slot=1) -> success +11t [T 6.44 P 2.96 B 12.86]
t=1201 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=40) [T 6.15 P 2.49 B 12.73]
t=1212 A1 move_to(target_zone=3) -> pending +10t [T 5.89 P 2.06 B 12.61]
t=1226 A0 gather(resource_node=7) -> started +13t STALE(ended,age=24) [T 5.55 P 1.50 B 12.45]
t=1242 A0 gather(resource_node=7) -> started +15t STALE(ended,age=15) [T 5.17 P 0.87 B 12.28]
t=1261 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=18) [T 4.71 P 0.13 B 12.07]
t=1273 A1 observe() -> ok +11t [T 4.45 P 0.00 B 11.95]
t=1284 A1 gather(resource_node=10) -> started +11t [T 4.16 P 0.00 B 11.81]
t=1293 A0 observe() -> ok +8t [T 3.97 P 0.00 B 11.73]
t=1312 A0 process(input_slot=0,station=0) -> started +19t [T 3.49 P 0.00 B 11.50]
t=1324 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=39) [T 3.20 P 0.00 B 11.37]
t=1346 A0 observe() -> ok +21t [T 2.70 P 0.00 B 11.14]
t=1366 A0 deposit(target=0,slot=3) -> success +20t [T 5.19 P 0.00 B 10.91]
t=1379 A0 process(input_slot=1,station=0) -> started +12t [T 4.88 P 0.00 B 10.77]
t=1392 A1 observe() -> ok +12t [T 4.59 P 0.00 B 10.63]
t=1409 A1 process(input_slot=0,station=0) -> started +17t [T 4.16 P 0.00 B 10.43]
t=1423 A0 observe() -> ok +13t [T 3.85 P 0.00 B 10.29]
t=1432 A0 deposit(target=0,slot=0) -> success +9t [T 6.61 P 0.00 B 10.18]
t=1445 A1 observe() -> ok +12t [T 6.32 P 0.00 B 10.05]
t=1456 A1 deposit(target=0,slot=1) -> success +11t [T 6.03 P 2.96 B 9.92]
t=1466 A0 process(input_slot=2,station=0) -> started +9t [T 5.79 P 2.57 B 9.80]
t=1478 A1 move_to(target_zone=1) -> pending +11t [T 5.50 P 2.09 B 9.67]
t=1491 A0 observe() -> ok +12t [T 5.22 P 1.62 B 9.54]
t=1502 A0 deposit(target=0,slot=0) -> success +11t [T 7.93 P 1.15 B 9.41]
t=1514 A1 gather(resource_node=8) -> started +11t STALE(arrival_bet,age=35) [T 7.64 P 0.68 B 9.27]
t=1530 A1 gather(resource_node=8) -> started +15t STALE(ended,age=15) [T 7.26 P 0.05 B 9.10]
t=1540 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 7.02 P 0.00 B 8.99]
t=1549 A1 observe() -> ok +8t [T 6.82 P 0.00 B 8.90]
t=1558 A1 observe() -> ok +9t [T 6.61 P 0.00 B 8.80]
t=1564 A1 process(input_slot=0,station=0) -> started +6t [T 6.44 P 0.00 B 8.72]
t=1577 A1 observe() -> ok +12t [T 6.15 P 0.00 B 8.59]
t=1598 A1 observe() -> ok +21t [T 5.65 P 0.00 B 8.36]
t=1613 A1 deposit(target=0,slot=2) -> success +15t [T 5.26 P 0.00 B 10.18]
t=1623 A1 process(input_slot=1,station=0) -> started +9t [T 5.02 P 0.00 B 10.07]
t=1635 A1 observe() -> ok +11t [T 4.76 P 0.00 B 9.95]
t=1644 A1 observe() -> ok +9t [T 4.54 P 0.00 B 9.85]
t=1653 A1 deposit(target=0,slot=0) -> success +9t [T 4.30 P 0.00 B 11.74]
t=1667 A1 move_to(target_zone=3) -> pending +13t [T 3.97 P 0.00 B 11.59]
t=1678 A0 move_to(target_zone=1) -> pending +10t [T 3.70 P 0.00 B 11.46]
t=1698 A1 observe() -> ok +19t [T 3.25 P 0.00 B 11.25]
t=1720 A1 gather(resource_node=10) -> started +22t [T 2.70 P 0.00 B 11.00]
t=1730 A1 gather(resource_node=10) -> started +9t STALE(ended,age=9) [T 2.46 P 0.00 B 10.89]
t=1739 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=8) [T 2.24 P 0.00 B 10.79]
t=1751 A1 observe() -> ok +11t [T 1.98 P 0.00 B 10.67]
t=1760 A1 process(input_slot=0,station=0) -> started +9t [T 1.74 P 0.00 B 10.56]
t=1772 A1 observe() -> ok +11t [T 1.47 P 0.00 B 10.44]
t=1779 A1 observe() -> ok +7t [T 1.30 P 0.00 B 10.36]
t=1794 A1 deposit(target=0,slot=2) -> success +15t [T 0.92 P 2.96 B 10.18]
t=1805 A0 observe() -> ok +10t [T 0.68 P 2.57 B 10.07]
t=1825 A0 gather(resource_node=7) -> started +20t [T 0.18 P 1.74 B 9.84]
t=1835 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=9) [T 0.00 P 1.35 B 9.73]
t=1845 A0 observe() -> ok +9t [T 0.00 P 0.99 B 9.63]
t=1861 A0 observe() -> ok +16t [T 0.00 P 0.36 B 9.46]
t=1870 A0 process(input_slot=0,station=0) -> finished +9t [T 0.00 P 0.00 B 9.34]
