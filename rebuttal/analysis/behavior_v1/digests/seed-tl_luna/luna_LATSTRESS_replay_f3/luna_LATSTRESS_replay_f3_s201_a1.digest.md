## H. HEADER
t=0-1357 unit_id=seed-tl_luna/luna_LATSTRESS_replay_f3/s201_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=201
t=0-1357 outcome=loss survival=1357/3500 realized_gap=21.18 cv=0.59 turns: decision=109 dispatch=62 dispatch_all=62 observe=46 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1357 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=11/11/11/11 cost_usd=0.180 censored=False infra_excluded=False
t=0-1357 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1357 digest_version=1.1 est_tokens=4853 compressed=none warnings=0

## M. BUFFER MILESTONES
t=12 0% T=19.7/30 P=24.5/30 B=19.9/30 I=100.0
t=343 10% T=14.8/30 P=14.5/30 B=18.2/30 I=100.0
t=695 20% T=9.3/30 P=5.6/30 B=16.3/30 I=100.0
t=1043 30% T=1.0/30 P=1.9/30 B=12.5/30 I=80.9
t=771 thermal first < 25% of max (7.50/30)
t=961 thermal first < 10% of max (2.94/30)
t=584 power first < 25% of max (7.01/30)
t=824 power first < 10% of max (2.57/30)
t=1093-1165 thermal OFFLINE 72t | at onset: A0 Z0 move, A1 R3>Z3@0.09 move:pending
t=1293-1357 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 R0 move
t=898-1017 power OFFLINE 119t | at onset: A0 Z1 gather, A1 Z3 gather:started
t=1093-1253 power OFFLINE 160t | at onset: A0 Z0 move, A1 R3>Z3@0.09 move:pending
t=1340-1357 power OFFLINE until death/horizon | at onset: A0 R0>Z0@0.94 process:started, A1 Z1 gather
t=898 integrity first < 100 (98.65)
t=1357 integrity floor 0.00
t=1357 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=27-174 A0.C1 Z0>Z1 17t | gather x1 node7 ore 5u | >Z0 21t | process x1 | deposit x1 thermal [T 17.0->19.8] | idle 105t in 5 spans (long: t=55-85,t=132-174) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=175-379 A0.C2 Z0>Z1 17t | gather x1 node8 xeno 5u | >Z0 18t | process x1 | deposit x1 biofilter [B 17.0->18.9] | idle 162t in 5 spans (long: t=277-379) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=380-555 A0.C3 Z0>Z1 19t | gather x1 node7 ore 5u | >Z0 17t | process x1 | deposit x1 thermal [T 10.8->13.5] | idle 133t in 5 spans (long: t=411-451,t=485-518,t=519-555) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=556-756 A0.C4 Z0>Z3 15t | gather x1 node10 cryo 5u | >Z0 10t | process x1 | deposit x1 power [P 3.0->5.6] | idle 166t in 5 spans (long: t=587-630,t=642-674,t=695-756) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=757-1268 A0.C5 Z0>Z1 14t | gather x1 node7 ore 5u | >Z0 50t | process x2 | deposit x1 thermal [T 0.0->3.0] | idle 453t in 6 spans (long: t=772-823,t=827-1042,t=1058-1102,t=1136-1164,t=1165-1268) | turns: 6 dispatch, 5 observe, 0 clock, 1 fail
t=1269-1357 A0.C6 Z0>Z1 24t | gather x1 node7 ore 5u | >Z0 ?t | process x1 | idle 37t in 2 spans (long: t=1296-1325) | turns: 4 dispatch, 2 observe, 0 clock, 0 fail
t=0-1357 A0 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'thermal': 4, 'biofilter': 1, 'power': 1} mean_cycle=221t idle=1056t (77.8% of survival; threshold 3t of loop 50t) turns={'observe': 23, 'move_to': 12, 'gather': 6, 'process': 7, 'deposit': 6}
t=36-182 A1.C1 Z0>Z3 16t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 18.9->21.6] | idle 112t in 5 spans (long: t=63-93,t=105-147) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=183-389 A1.C2 Z0>Z4 28t | gather x1 node11 cryo 5u | >Z0 30t | process x1 | deposit x1 power [P 14.5->15.6] | idle 152t in 5 spans (long: t=204-236,t=240-294,t=340-365) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=390-570 A1.C3 Z0>Z1 18t | gather x1 node8 xeno 5u | >Z0 19t | process x1 | deposit x1 biofilter [B 16.2->18.1] | idle 138t in 5 spans (long: t=425-460,t=505-536,t=537-570) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=571-770 A1.C4 Z0>Z4 26t | gather x1 node11 cryo 5u | >Z0 23t | process x1 | deposit x1 power [P 4.5->6.1] | idle 145t in 5 spans (long: t=612-651,t=673-714,t=733-770) | turns: 5 dispatch, 4 observe, 0 clock, 0 fail
t=771-1092 A1.C5 Z0>Z3 22t | gather x1 node10 cryo 5u | >Z0 14t | process x1 | deposit x1 power [P 0.0->3.0] | idle 282t in 5 spans (long: t=782-897,t=901-946,t=985-1016,t=1017-1092) | turns: 5 dispatch, 5 observe, 0 clock, 0 fail
t=1093-1280 A1.C6 Z0>Z3 10t | gather x1 node10 cryo 5u | >Z0 13t | process x1 | deposit x1 power [P 0.0->3.0] | idle 147t in 4 spans (long: t=1104-1175,t=1217-1252,t=1253-1280) | turns: 5 dispatch, 3 observe, 0 clock, 0 fail
t=1281-1357 A1.C7 Z0>Z1 21t | gather x1 node8 xeno | idle 15t in 1 spans | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-1357 A1 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'power': 5, 'biofilter': 2} mean_cycle=188t idle=991t (73.0% of survival; threshold 3t of loop 50t) turns={'observe': 23, 'move_to': 13, 'gather': 7, 'process': 6, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=10 p90=18 max=38 over 109 turns
t=0 E.2 STALE-basis dispatches: 8/63 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 8; failed among stale: 0; basis age p50=27 max=82 ticks). Per-dispatch flags are in the step list.
t=898-1017 E.3 integrity 100.0->80.9 over 8 steps (declining)
t=898 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=898 E.5 n_offline 0->1
t=1017 E.6 power back ONLINE (offline since t=898)
t=1017 E.7 n_offline 1->0
t=1081 E.8 compaction #1 tokens_before=120770 summary=ok
t=1093-1253 E.9 integrity 80.9->23.1 over 15 steps (declining)
t=1093 E.10 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z3@0.09 move:pending
t=1093 E.11 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z3@0.09 move:pending
t=1093 E.12 n_offline 0->2
t=1112 E.13 A0 deposit(target=0,slot=0) -> failed_precondition [target does not accept this item type] valid=false | at Z0; inv [ore5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1103)
t=1112 E.14 INTERRUPT A0 deposit dispatched while process in flight (est end t=1113)
t=1165 E.15 thermal back ONLINE (offline since t=1093)
t=1165 E.16 n_offline 2->1
t=1253 E.17 power back ONLINE (offline since t=1093)
t=1253 E.18 n_offline 1->0
t=1293-1357 E.19 integrity 23.1->0.0 over 7 steps (declining)
t=1293 E.20 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 R0 move
t=1293 E.21 n_offline 0->1
t=1340 E.22 power OFFLINE (buffer 0.00) | agents: A0 R0>Z0@0.94 process:started, A1 Z1 gather
t=1340 E.23 n_offline 1->2
t=1361 E.24 terminal_state -> terminal_loss
t=1175-1357 TERMINAL SEGMENT (last 15 decision turns):
t=1175 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=82) [T 2.71 P 0.00 B 11.02]
t=1185 A1 observe() -> ok +9t [T 2.50 P 0.00 B 10.92]
t=1193 A1 move_to(target_zone=0) -> pending +8t [T 2.28 P 0.00 B 10.82]
t=1206 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=12) [T 1.97 P 0.00 B 10.68]
t=1223 A1 observe() -> ok +16t [T 1.58 P 0.00 B 10.50]
t=1243 A1 observe() -> ok +20t [T 1.10 P 0.00 B 10.28]
t=1252 A1 deposit(target=0,slot=1) -> success +9t [T 0.86 P 2.96 B 10.17]
t=1268 A0 move_to(target_zone=1) -> pending +15t [T 0.48 P 2.33 B 9.99]
t=1280 A1 move_to(target_zone=1) -> pending +11t [T 0.19 P 1.86 B 9.86]
t=1292 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=23) [T 0.00 P 1.39 B 9.73]
t=1302 A0 observe() -> ok +9t [T 0.00 P 1.03 B 9.63]
t=1311 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=30) [T 0.00 P 0.64 B 9.52]
t=1325 A0 move_to(target_zone=0) -> pending +13t [T 0.00 P 0.09 B 9.36]
t=1339 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 9.21]
t=1352 A0 observe() -> ok +12t [T 0.00 P 0.00 B 9.07]
t=1175-1357 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1175 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=82) [T 2.71 P 0.00 B 11.02]
t=1193 A1 move_to(target_zone=0) -> pending +8t [T 2.28 P 0.00 B 10.82]
t=1206 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=12) [T 1.97 P 0.00 B 10.68]
t=1252 A1 deposit(target=0,slot=1) -> success +9t [T 0.86 P 2.96 B 10.17]
t=1268 A0 move_to(target_zone=1) -> pending +15t [T 0.48 P 2.33 B 9.99]
t=1280 A1 move_to(target_zone=1) -> pending +11t [T 0.19 P 1.86 B 9.86]
t=1292 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=23) [T 0.00 P 1.39 B 9.73]
t=1311 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=30) [T 0.00 P 0.64 B 9.52]
t=1325 A0 move_to(target_zone=0) -> pending +13t [T 0.00 P 0.09 B 9.36]
t=1339 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 9.21]

## C. CONTROLLER TURN USE
t=0-350 dispatch=19 observe=17 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=350-700 dispatch=19 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:9
t=700-1050 dispatch=10 observe=9 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:7
t=1050-1400 dispatch=15 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:7 A1:7
t=1136-1154 longest consecutive observe run: 3 turns, 18 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1081 S.1 compaction #1 tokens_before=120770 checkpoint_tick=1043 summary=ok (2261 chars verbatim below)
t=1081 S.1 | Plan: maintain all three outpost buffers by running parallel gather → return → process → deposit loops. Prioritize the shortest runway, especially Power, then Thermal, while keeping Biofilter above zero. Use one agent on GeothermalOre (HeatCells) and the other on CryoCrystal (FuelRods), with Xenoflora (FilterCompound) runs as needed.
t=1081 S.1 | 
t=1081 S.1 | Map/resources learned:
t=1081 S.1 | - Outpost Z0 has no resources or gathering nodes.
t=1081 S.1 | - Z1 via R0 (134.2 units) has node 7 GeothermalOre, quality ~0.7, and node 8 XenofloraSample, quality ~0.7; both always accessible and rapidly regenerate. Typical gather yields 5 raw units.
t=1081 S.1 | - Z3 via R3 (94.9) has node 10 CryoCrystal, quality ~0.9, always accessible.
t=1081 S.1 | - Z4 via Z0→Z3→R4 (90) has node 11 CryoCrystal, quality ~0.8, always accessible but longer travel.
t=1081 S.1 | - Z2 has lower-quality GeothermalOre (~0.5); Z5/Z6 resources are thaw-gated at thaw 0.5 and currently inaccessible.
t=1081 S.1 | - Processing yield from 5 units: Z1 ore → ~3 HeatCells, Z1 xenoflora → ~2 FilterCompounds, Z3 high-quality crystal → ~3 FuelRods, Z4 crystal → ~2 FuelRods.
t=1081 S.1 | 
t=1081 S.1 | Agent roles/current state:
t=1081 S.1 | - Agent 0: currently on R0 returning from Z1 to Z0, carrying 5 GeothermalOre (quality 0.7). Commanded destination Z0; do not interrupt until arrival. Intended next actions: process at station 0, then deposit HeatCells.
t=1081 S.1 | - Agent 1: in Z0, idle, full energy, empty inventory. Intended next role is immediate resource run, preferably GeothermalOre or CryoCrystal depending buffers.
t=1081 S.1 | 
t=1081 S.1 | Problems encountered:
t=1081 S.1 | - Latency replay advances many ticks; excessive observes caused large time loss.
t=1081 S.1 | - Power buffer reached zero and went offline; processing doubled to 10 ticks and health began decaying. It was recently restored to ~1.94, but is fragile.
t=1081 S.1 | - Thermal is critically low at ~0.97 and still online; it may hit zero during Agent 0’s return/process. Biofilter is low but stable (~12.5).
t=1081 S.1 | - Integrity fell from 100 to ~80.95 due to Power offline; one offline subsystem is survivable but must avoid a second offline cascade.
t=1081 S.1 | 
t=1081 S.1 | Next: let Agent 0 arrive, process/deposit HeatCells immediately. Then use Agent 1 for the shortest needed resource, likely another GeothermalOre run for Thermal while Agent 0 can gather CryoCrystal for Power if safe. Minimize observes and never replace in-flight actions.

## X. STEP LIST
t=12 A0 observe() -> ok +11t [T 19.71 P 24.53 B 19.87]
t=18 A1 observe() -> ok +6t [T 19.57 P 24.29 B 19.80]
t=26 A0 move_to(target_zone=1) -> pending +8t [T 19.35 P 23.94 B 19.70]
t=35 A1 move_to(target_zone=3) -> pending +8t [T 19.14 P 23.58 B 19.60]
t=44 A0 observe() -> ok +8t [T 18.94 P 23.27 B 19.51]
t=51 A0 gather(resource_node=7) -> started +7t [T 18.75 P 22.95 B 19.43]
t=59 A1 gather(resource_node=10) -> started +7t STALE(arrival_bet,age=23) [T 18.56 P 22.64 B 19.34]
t=69 A0 observe() -> ok +9t [T 18.34 P 22.28 B 19.24]
t=76 A1 observe() -> ok +7t [T 18.18 P 22.01 B 19.16]
t=85 A0 move_to(target_zone=0) -> pending +9t [T 17.94 P 21.62 B 19.05]
t=93 A1 move_to(target_zone=0) -> pending +7t [T 17.74 P 21.30 B 18.96]
t=107 A0 observe() -> ok +13t [T 17.43 P 20.79 B 18.82]
t=114 A0 process(input_slot=0,station=0) -> started +7t [T 17.24 P 20.47 B 18.73]
t=123 A0 observe() -> ok +8t [T 17.05 P 20.16 B 18.64]
t=131 A0 deposit(target=0,slot=1) -> success +8t [T 19.83 P 19.80 B 18.54]
t=140 A1 observe() -> ok +8t [T 19.64 P 19.49 B 18.45]
t=147 A1 process(input_slot=0,station=0) -> started +7t [T 19.45 P 19.17 B 18.37]
t=155 A1 observe() -> ok +7t [T 19.28 P 18.90 B 18.29]
t=162 A1 deposit(target=0,slot=1) -> success +7t [T 19.09 P 21.58 B 18.20]
t=174 A0 move_to(target_zone=1) -> pending +11t [T 18.80 P 21.11 B 18.07]
t=182 A1 move_to(target_zone=4) -> pending +7t [T 18.61 P 20.80 B 17.98]
t=192 A0 observe() -> ok +9t [T 18.39 P 20.44 B 17.88]
t=199 A0 gather(resource_node=8) -> started +7t [T 18.20 P 20.13 B 17.79]
t=211 A0 observe() -> ok +11t [T 17.94 P 19.70 B 17.67]
t=218 A0 move_to(target_zone=0) -> pending +7t [T 17.74 P 19.38 B 17.58]
t=227 A1 observe() -> ok +8t [T 17.55 P 19.07 B 17.49]
t=236 A1 gather(resource_node=11) -> started +9t [T 17.31 P 18.67 B 17.38]
t=249 A0 observe() -> ok +12t [T 17.02 P 18.20 B 17.25]
t=258 A0 process(input_slot=0,station=0) -> started +9t [T 16.78 P 17.81 B 17.14]
t=268 A0 observe() -> ok +9t [T 16.57 P 17.45 B 17.04]
t=276 A0 deposit(target=0,slot=1) -> success +8t [T 16.35 P 17.10 B 18.94]
t=286 A1 observe() -> ok +9t [T 16.14 P 16.74 B 18.84]
t=294 A1 move_to(target_zone=0) -> pending +8t [T 15.92 P 16.39 B 18.74]
t=325 A1 observe() -> ok +30t [T 15.20 P 15.21 B 18.41]
t=334 A1 process(input_slot=0,station=0) -> started +9t [T 14.96 P 14.81 B 18.30]
t=343 A1 observe() -> ok +8t [T 14.77 P 14.50 B 18.21]
t=365 A1 deposit(target=0,slot=1) -> success +22t [T 14.22 P 15.59 B 17.96]
t=379 A0 move_to(target_zone=1) -> pending +13t [T 13.88 P 15.04 B 17.80]
t=389 A1 move_to(target_zone=1) -> pending +9t [T 13.64 P 14.65 B 17.69]
t=399 A0 observe() -> ok +9t [T 13.42 P 14.30 B 17.60]
t=407 A0 gather(resource_node=7) -> started +8t [T 13.21 P 13.94 B 17.50]
t=421 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=31) [T 12.87 P 13.39 B 17.34]
t=432 A0 observe() -> ok +10t [T 12.63 P 13.00 B 17.23]
t=442 A1 observe() -> ok +10t [T 12.39 P 12.60 B 17.12]
t=451 A0 move_to(target_zone=0) -> pending +9t [T 12.15 P 12.21 B 17.01]
t=460 A1 move_to(target_zone=0) -> pending +8t [T 11.94 P 11.86 B 16.91]
t=469 A0 observe() -> ok +8t [T 11.74 P 11.54 B 16.82]
t=479 A0 process(input_slot=0,station=0) -> started +10t [T 11.48 P 11.11 B 16.70]
t=491 A1 observe() -> ok +11t [T 11.22 P 10.67 B 16.58]
t=499 A1 process(input_slot=0,station=0) -> started +8t [T 11.00 P 10.32 B 16.48]
t=509 A0 observe() -> ok +9t [T 10.78 P 9.97 B 16.38]
t=518 A0 deposit(target=0,slot=1) -> success +9t [T 13.54 P 9.57 B 16.27]
t=528 A1 observe() -> ok +9t [T 13.33 P 9.22 B 16.17]
t=536 A1 deposit(target=0,slot=1) -> success +8t [T 13.11 P 8.86 B 18.07]
t=555 A0 move_to(target_zone=3) -> pending +18t [T 12.66 P 8.12 B 17.86]
t=570 A1 move_to(target_zone=4) -> pending +14t [T 12.30 P 7.53 B 17.70]
t=583 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=27) [T 11.98 P 7.01 B 17.55]
t=597 A1 observe() -> ok +13t [T 11.67 P 6.50 B 17.41]
t=608 A1 gather(resource_node=11) -> started +11t [T 11.38 P 6.03 B 17.28]
t=619 A0 observe() -> ok +10t [T 11.14 P 5.64 B 17.17]
t=630 A0 move_to(target_zone=0) -> pending +11t [T 10.86 P 5.16 B 17.03]
t=641 A1 observe() -> ok +10t [T 10.62 P 4.77 B 16.92]
t=651 A1 move_to(target_zone=0) -> pending +10t [T 10.35 P 4.34 B 16.80]
t=663 A0 observe() -> ok +11t [T 10.09 P 3.90 B 16.68]
t=674 A0 process(input_slot=0,station=0) -> started +11t [T 9.80 P 3.43 B 16.55]
t=685 A0 observe() -> ok +10t [T 9.56 P 3.04 B 16.44]
t=694 A0 deposit(target=0,slot=1) -> success +9t [T 9.32 P 5.64 B 16.33]
t=705 A1 observe() -> ok +10t [T 9.08 P 5.25 B 16.22]
t=714 A1 process(input_slot=0,station=0) -> started +9t [T 8.84 P 4.86 B 16.11]
t=723 A1 observe() -> ok +8t [T 8.65 P 4.54 B 16.02]
t=732 A1 deposit(target=0,slot=1) -> success +9t [T 8.41 P 6.15 B 15.91]
t=756 A0 move_to(target_zone=1) -> pending +23t [T 7.83 P 5.20 B 15.64]
t=770 A1 move_to(target_zone=3) -> pending +13t [T 7.50 P 4.65 B 15.49]
t=793 A0 observe() -> ok +22t [T 6.97 P 3.79 B 15.25]
t=823 A0 gather(resource_node=7) -> started +30t [T 6.22 P 2.57 B 14.90]
t=859 A1 observe() -> ok +35t [T 5.38 P 1.19 B 14.52]
t=897 A1 gather(resource_node=10) -> started +38t [T 4.45 P 0.00 B 14.09]
t=922 A1 observe() -> ok +24t [T 3.87 P 0.00 B 13.82]
t=946 A1 move_to(target_zone=0) -> pending +24t [T 3.27 P 0.00 B 13.55]
t=961 A1 observe() -> ok +14t [T 2.94 P 0.00 B 13.39]
t=974 A1 process(input_slot=0,station=0) -> started +13t [T 2.60 P 0.00 B 13.24]
t=990 A1 observe() -> ok +15t [T 2.24 P 0.00 B 13.07]
t=1004 A1 observe() -> ok +14t [T 1.90 P 0.00 B 12.92]
t=1016 A1 deposit(target=0,slot=1) -> success +12t [T 1.59 P 2.96 B 12.77]
t=1031 A0 observe() -> ok +14t [T 1.26 P 2.41 B 12.62]
t=1042 A0 move_to(target_zone=0) -> pending +11t [T 0.97 P 1.94 B 12.49]
t=1092 A1 move_to(target_zone=3) -> pending +11t [T 0.00 P 0.00 B 11.93]
t=1102 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=59) [T 0.00 P 0.00 B 11.82]
t=1112 A0 deposit(target=0,slot=0) -> failed_precondition valid=false +9t [T 0.00 P 0.00 B 11.71]
t=1125 A0 process(input_slot=0,station=0) -> started +12t [T 0.00 P 0.00 B 11.57]
t=1136 A0 observe() -> ok +10t [T 0.00 P 0.00 B 11.46]
t=1143 A0 observe() -> ok +7t [T 0.00 P 0.00 B 11.38]
t=1154 A0 observe() -> ok +11t [T 0.00 P 0.00 B 11.26]
t=1164 A0 deposit(target=0,slot=1) -> success +10t [T 2.98 P 0.00 B 11.14]
t=1175 A1 gather(resource_node=10) -> started +10t STALE(arrival_bet,age=82) [T 2.71 P 0.00 B 11.02]
t=1185 A1 observe() -> ok +9t [T 2.50 P 0.00 B 10.92]
t=1193 A1 move_to(target_zone=0) -> pending +8t [T 2.28 P 0.00 B 10.82]
t=1206 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=12) [T 1.97 P 0.00 B 10.68]
t=1223 A1 observe() -> ok +16t [T 1.58 P 0.00 B 10.50]
t=1243 A1 observe() -> ok +20t [T 1.10 P 0.00 B 10.28]
t=1252 A1 deposit(target=0,slot=1) -> success +9t [T 0.86 P 2.96 B 10.17]
t=1268 A0 move_to(target_zone=1) -> pending +15t [T 0.48 P 2.33 B 9.99]
t=1280 A1 move_to(target_zone=1) -> pending +11t [T 0.19 P 1.86 B 9.86]
t=1292 A0 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=23) [T 0.00 P 1.39 B 9.73]
t=1302 A0 observe() -> ok +9t [T 0.00 P 1.03 B 9.63]
t=1311 A1 gather(resource_node=8) -> started +9t STALE(arrival_bet,age=30) [T 0.00 P 0.64 B 9.52]
t=1325 A0 move_to(target_zone=0) -> pending +13t [T 0.00 P 0.09 B 9.36]
t=1339 A0 process(input_slot=0,station=0) -> started +13t [T 0.00 P 0.00 B 9.21]
t=1352 A0 observe() -> ok +12t [T 0.00 P 0.00 B 9.07]
