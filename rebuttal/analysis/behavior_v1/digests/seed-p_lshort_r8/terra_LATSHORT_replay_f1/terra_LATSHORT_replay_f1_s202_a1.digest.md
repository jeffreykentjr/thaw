## H. HEADER
t=0-1838 unit_id=seed-p_lshort_r8/terra_LATSHORT_replay_f1/s202_a1 model=openai.gpt-5.6-terra condition=terra_LATSHORT_replay_f1 config=latshort_1x arm=replay 8.0Hz effort=low seed=202
t=0-1838 outcome=loss survival=1838/3500 realized_gap=19.63 cv=0.74 turns: decision=116 dispatch=91 dispatch_all=91 observe=24 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1838 compactions=1 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=23/23/23/23 cost_usd=1.915 censored=False infra_excluded=False
t=0-1838 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/21@0.024 P:25/30@0.03936 B:20/20@0.01104
t=0-1838 digest_version=1.1 est_tokens=5639 compressed=none warnings=0

## M. BUFFER MILESTONES
t=13 0% T=19.7/21 P=24.5/30 B=19.9/20 I=100.0
t=342 10% T=11.8/21 P=17.5/30 B=20.0/20 I=100.0
t=689 20% T=7.5/21 P=6.9/30 B=18.0/20 I=100.0
t=1033 30% T=5.2/21 P=2.9/30 B=14.2/20 I=97.7
t=1393 40% T=2.6/21 P=2.4/30 B=10.2/20 I=80.0
t=1732 50% T=1.8/21 P=0.0/30(OFF) B=6.5/20 I=22.5
t=787 thermal first < 25% of max (5.11/21)
t=1427 thermal first < 10% of max (1.75/21)
t=678 power first < 25% of max (7.31/30)
t=873 power first < 10% of max (2.64/30)
t=1673-1685 thermal OFFLINE 12t | at onset: A0 Z0 move, A1 Z3 gather:started
t=1825-1838 thermal OFFLINE until death/horizon | at onset: A0 Z0 process, A1 Z0 deposit:success
t=943-956 power OFFLINE 13t | at onset: A0 Z0 process:success, A1 Z0 deposit
t=1209-1217 power OFFLINE 8t | at onset: A0 Z0 process, A1 Z0 process:success
t=1295-1378 power OFFLINE 83t | at onset: A0 Z1 gather:started, A1 Z3 gather
t=1459-1543 power OFFLINE 84t | at onset: A0 Z0 process:started, A1 Z3 gather
t=1673-1825 power OFFLINE 152t | at onset: A0 Z0 move, A1 Z3 gather:started
t=943 integrity first < 100 (99.55)
t=1838 integrity floor 0.00
t=1838 DEATH killing lane(s): thermal

## T. TRIP/CYCLE TABLE
t=39-392 A0.C1 Z0>Z3 19t | gather x4 node10x4 cryo 15u | >Z0 19t | process x3 | deposit x3 power [P 15.7->19.1] | idle 293t in 12 spans (long: t=50-80,t=84-109,t=186-218,t=260-310,t=326-377) | turns: 12 dispatch, 5 observe, 0 clock, 0 fail
t=393-720 A0.C2 Z0>Z2 14t | gather x2 node9x2 ore 10u | >Z0 11t | process x3 | deposit x2 thermal [T 6.2->8.6] deposit x1 power [P 6.9->9.2] | idle 279t in 10 spans (long: t=402-441,t=445-479,t=483-528,t=556-587,t=604-641,t=663-705) | turns: 10 dispatch, 4 observe, 0 clock, 0 fail
t=721-1234 A0.C3 Z0>Z3 16t | gather x4 node10x4 cryo 15u | >Z0 13t | process x4 | deposit x4 power [P 0.0->3.0] | idle 446t in 14 spans (long: t=767-800,t=804-829,t=833-884,t=896-929,t=981-1015,t=1016-1067,t=1073-1107,t=1108-1133,t=1139-1216) | turns: 14 dispatch, 3 observe, 0 clock, 0 fail
t=1235-1494 A0.C4 Z0>Z1 24t | gather x2 node7x2 ore 5u | >Z0 28t | process x2 | deposit x1 thermal [T 1.8->4.5] | idle 202t in 7 spans (long: t=1338-1392,t=1398-1436,t=1469-1494) | turns: 7 dispatch, 2 observe, 0 clock, 0 fail
t=1495-1838 A0.C5 Z0>Z1 20t | gather x1 node8 xeno | >Z0 91t | process x1 | deposit x1 thermal [T 0.0->3.0] | idle 187t in 4 spans (long: t=1533-1581,t=1597-1684,t=1685-1718) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1838 A0 SUMMARY cycles=5 slots/trip={1: 1, 2: 2, 4: 2} lane_mix={'power': 8, 'thermal': 4, 'biofilter': 1} mean_cycle=359t idle=1407t (76.6% of survival; threshold 3t of loop 50t) turns={'observe': 15, 'move_to': 10, 'gather': 13, 'process': 13, 'deposit': 12}
t=48-517 A1.C1 Z0>Z1 33t | gather x4 node8x4 xeno 15u | >Z0 15t | process x4 | deposit x4 biofilter [B 17.0->20.0] | idle 394t in 14 spans (long: t=63-94,t=165-193,t=233-280,t=298-341,t=361-426,t=427-455,t=461-505) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=518-1258 A1.C2 Z0>Z1 22t | gather x4 node7x4 ore 15u | >Z0 14t | process x4 | deposit x4 thermal [T 3.7->6.0] | idle 665t in 14 spans (long: t=533-562,t=566-611,t=615-677,t=681-736,t=740-786,t=820-860,t=878-912,t=913-990,t=996-1053,t=1054-1080,t=1086-1247) | turns: 14 dispatch, 4 observe, 0 clock, 0 fail
t=1259-1402 A1.C3 Z0>Z3 13t | gather x1 node10 cryo | >Z0 10t | process x1 | deposit x1 power [P 0.0->3.0] | idle 103t in 6 spans | turns: 5 dispatch, 0 observe, 0 clock, 1 fail
t=1403-1565 A1.C4 Z0>Z3 24t | gather x1 node10 cryo | >Z0 26t | process x1 | deposit x1 power [P 0.0->3.0] | idle 123t in 5 spans (long: t=1414-1446,t=1480-1514) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=1566-1838 A1.C5 Z0>Z3 16t | gather x1 node10 cryo | >Z0 15t | process x1 | deposit x1 power [P 0.0->3.0] | idle 220t in 4 spans (long: t=1577-1672,t=1676-1703,t=1742-1824) | turns: 5 dispatch, 0 observe, 0 clock, 0 fail
t=0-1838 A1 SUMMARY cycles=5 slots/trip={1: 3, 4: 2} lane_mix={'biofilter': 4, 'thermal': 4, 'power': 3} mean_cycle=357t idle=1505t (81.9% of survival; threshold 3t of loop 50t) turns={'observe': 9, 'move_to': 10, 'gather': 11, 'process': 11, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=13 p90=19 max=92 over 116 turns
t=0 E.2 STALE-basis dispatches: 45/92 dispatch turns (basis action already ended: 29; arrival bets while basis showed en route: 16; failed among stale: 1; basis age p50=33 max=106 ticks). Per-dispatch flags are in the step list.
t=943-956 E.3 integrity 100.0->97.7 over 2 steps (declining)
t=943 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:success, A1 Z0 deposit
t=943 E.5 n_offline 0->1
t=956 E.6 power back ONLINE (offline since t=943)
t=956 E.7 n_offline 1->0
t=1209-1217 E.8 integrity 97.7->92.8 over 2 steps (declining)
t=1209 E.9 compaction #1 tokens_before=120647 summary=ok
t=1209 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 process:success
t=1217 E.11 power back ONLINE (offline since t=1209)
t=1295-1378 E.12 integrity 92.8->80.0 over 7 steps (declining)
t=1295 E.13 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z3 gather
t=1295 E.14 n_offline 0->1
t=1366 E.15 A1 deposit(target=0,slot=0) -> failed_precondition [slot is empty] valid=false | at Z0; inv [cryo5,-,-,-]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=1333); STALE basis t=1333 showed process in flight, ended ~t=1343
t=1378 E.16 power back ONLINE (offline since t=1295)
t=1378 E.17 n_offline 1->0
t=1459-1543 E.18 integrity 80.0->66.7 over 6 steps (declining)
t=1459 E.19 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z3 gather
t=1459 E.20 n_offline 0->1
t=1543 E.21 power back ONLINE (offline since t=1459)
t=1543 E.22 n_offline 1->0
t=1673-1838 E.23 integrity 66.7->0.0 over 7 steps (declining)
t=1673 E.24 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z3 gather:started
t=1673 E.25 power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 Z3 gather:started
t=1673 E.26 n_offline 0->2
t=1685 E.27 thermal back ONLINE (offline since t=1673)
t=1685 E.28 n_offline 2->1
t=1825 E.29 power back ONLINE (offline since t=1673)
t=1825 E.30 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 process, A1 Z0 deposit:success
t=1843 E.31 terminal_state -> terminal_loss
t=1446-1838 TERMINAL SEGMENT (last 15 decision turns):
t=1446 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 4.27 P 0.24 B 9.60]
t=1458 A0 process(input_slot=1,station=0) -> started +11t [T 3.98 P 0.00 B 9.47]
t=1468 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 3.74 P 0.00 B 9.36]
t=1494 A0 move_to(target_zone=1) -> pending +25t STALE(ended,age=35) [T 3.12 P 0.00 B 9.07]
t=1514 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=45) [T 2.64 P 0.00 B 8.85]
t=1529 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=34) [T 2.28 P 0.00 B 8.68]
t=1542 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=27) [T 1.97 P 2.96 B 8.54]
t=1565 A1 move_to(target_zone=3) -> pending +22t [T 1.42 P 2.06 B 8.29]
t=1581 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=51) [T 1.03 P 1.43 B 8.11]
t=1672 A1 gather(resource_node=10) -> started +90t STALE(arrival_bet,age=106) [T 0.00 P 0.00 B 7.11]
t=1684 A0 deposit(target=0,slot=0) -> success +11t STALE(arrival_bet,age=102) [T 2.98 P 0.00 B 6.97]
t=1703 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=30) [T 2.52 P 0.00 B 6.76]
t=1718 A0 process(input_slot=1,station=0) -> started +14t [T 2.16 P 0.00 B 6.60]
t=1731 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 1.85 P 0.00 B 6.45]
t=1824 A1 deposit(target=0,slot=1) -> success +92t STALE(ended,age=92) [T 0.00 P 2.96 B 5.43]
t=1529-1838 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1529 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=34) [T 2.28 P 0.00 B 8.68]
t=1542 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=27) [T 1.97 P 2.96 B 8.54]
t=1565 A1 move_to(target_zone=3) -> pending +22t [T 1.42 P 2.06 B 8.29]
t=1581 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=51) [T 1.03 P 1.43 B 8.11]
t=1672 A1 gather(resource_node=10) -> started +90t STALE(arrival_bet,age=106) [T 0.00 P 0.00 B 7.11]
t=1684 A0 deposit(target=0,slot=0) -> success +11t STALE(arrival_bet,age=102) [T 2.98 P 0.00 B 6.97]
t=1703 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=30) [T 2.52 P 0.00 B 6.76]
t=1718 A0 process(input_slot=1,station=0) -> started +14t [T 2.16 P 0.00 B 6.60]
t=1731 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 1.85 P 0.00 B 6.45]
t=1824 A1 deposit(target=0,slot=1) -> success +92t STALE(ended,age=92) [T 0.00 P 2.96 B 5.43]

## C. CONTROLLER TURN USE
t=0-350 dispatch=21 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:10
t=350-700 dispatch=18 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:8
t=700-1050 dispatch=18 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:7
t=1050-1400 dispatch=18 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:9 A1:8
t=1400-1750 dispatch=16 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:9
t=1750-2100 dispatch=1 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A1:1
t=13-19 longest consecutive observe run: 2 turns, 6 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=1209 S.1 compaction #1 tokens_before=120647 checkpoint_tick=1147 summary=ok (2506 chars verbatim below)
t=1209 S.1 | We are at tick 1147, integrity 97.75. All zones remain thaw 0.0; no threats/corruption observed.
t=1209 S.1 | 
t=1209 S.1 | Plan: maintain a close depot loop, prioritize whichever buffer has shortest runway. Power repeatedly approached zero due to slow crystal travel, so immediately deposit processed FuelRods whenever available. Thermal is low but agent 1 has been processing a stockpile of high-quality-enough ore. Biofilter has a comparatively long runway and will need a Xenoflora trip soon.
t=1209 S.1 | 
t=1209 S.1 | Current state:
t=1209 S.1 | - Agent 0: at Z0, full energy, processing its final CryoCrystal slot (started tick 1134; should already be complete or nearly complete). Its inventory before process was one CryoCrystal in slot 3; it should produce 3 FuelRods. Processed/deposited three prior crystal slots already. When done, deposit FuelRod immediately; then agent 0 should go to Z1 for Xenoflora or Z3 for crystals depending buffer status.
t=1209 S.1 | - Agent 1: at Z0, full energy, idle with HeatCell x3 in slot 0, ready to deposit immediately. Deposit it now. Then empty inventory; can be sent to Z1 for Xenoflora (node 8) after deposit, because Biofilter is now the least replenished supply lane; alternatively run more ore only if Thermal remains urgent.
t=1209 S.1 | 
t=1209 S.1 | Base at tick 1147:
t=1209 S.1 | - Thermal 5.47/21, online, low.
t=1209 S.1 | - Power 1.44/30, online, critical, health 99.25 (was briefly offline and cost ~2.25 integrity total). Agent 0 FuelRod output must be deposited urgently.
t=1209 S.1 | - Biofilter 12.91/20, online.
t=1209 S.1 | - All subsystem drain rates as initial config; power drain ~0.0394/tick, thermal 0.024, bio 0.011.
t=1209 S.1 | - Deposit agent 1 HeatCell immediately (thermal +3), then deposit agent 0 FuelRod immediately (+3 power).
t=1209 S.1 | 
t=1209 S.1 | Map/resources:
t=1209 S.1 | - Z1 (route Z0-Z1, ~15 ticks one way): GeothermalOre node 7, quality ~0.7, currently ~70 quantity; Xenoflora node 8, quality ~0.7, ~80 quantity. Both always accessible. This is the main thermal/bio lane.
t=1209 S.1 | - Z2 (9 ticks): ore quality ~0.5, around 26 quantity: poor yield (2 HeatCells/slot), avoid except emergency.
t=1209 S.1 | - Z3 (11 ticks): CryoCrystal node 10, quality ~0.9, ~63 quantity: 3 FuelRods per slot; primary power lane.
t=1209 S.1 | - Z4 crystals quality .8 but farther; avoid.
t=1209 S.1 | - Z5/Z6 still gated at thaw .5.
t=1209 S.1 | No fauna or corruption incidents so far.
t=1209 S.1 | 
t=1209 S.1 | Important operating pattern: four gathered slots at Z3 make 12 FuelRods; four ore slots at Z1 make 12 HeatCells; four Xenoflora slots yield 8 FilterCompounds. Processing station accepts two concurrent agents. Do not let power empty: deposit FuelRods as each processed instead of waiting for batch completion.

## X. STEP LIST
t=13 A0 observe() -> ok +12t [T 19.69 P 24.49 B 19.86]
t=19 A1 observe() -> ok +6t [T 19.54 P 24.25 B 19.79]
t=38 A0 move_to(target_zone=3) -> pending +19t [T 19.06 P 23.46 B 19.57]
t=47 A1 move_to(target_zone=1) -> pending +8t [T 18.85 P 23.11 B 19.47]
t=58 A0 observe() -> ok +10t [T 18.61 P 22.72 B 19.36]
t=80 A0 gather(resource_node=10) -> started +22t [T 18.06 P 21.81 B 19.11]
t=94 A1 gather(resource_node=8) -> started +13t STALE(arrival_bet,age=46) [T 17.72 P 21.26 B 18.95]
t=109 A0 gather(resource_node=10) -> started +14t STALE(ended,age=28) [T 17.36 P 20.67 B 18.79]
t=120 A1 gather(resource_node=8) -> started +10t STALE(ended,age=25) [T 17.10 P 20.24 B 18.66]
t=134 A0 gather(resource_node=10) -> started +13t STALE(ended,age=24) [T 16.76 P 19.69 B 18.51]
t=144 A1 gather(resource_node=8) -> started +9t STALE(ended,age=23) [T 16.52 P 19.29 B 18.40]
t=153 A0 gather(resource_node=10) -> started +8t STALE(ended,age=18) [T 16.30 P 18.94 B 18.30]
t=161 A1 gather(resource_node=8) -> started +7t STALE(ended,age=16) [T 16.11 P 18.62 B 18.21]
t=174 A0 move_to(target_zone=0) -> pending +12t STALE(ended,age=20) [T 15.80 P 18.11 B 18.07]
t=193 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=31) [T 15.34 P 17.36 B 17.86]
t=209 A0 observe() -> ok +15t [T 14.98 P 16.77 B 17.69]
t=218 A0 process(input_slot=0,station=0) -> started +9t [T 14.74 P 16.38 B 17.58]
t=227 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=33) [T 14.53 P 16.03 B 17.48]
t=237 A0 observe() -> ok +9t [T 14.31 P 15.67 B 17.38]
t=244 A0 deposit(target=0,slot=0) -> success +7t [T 14.12 P 18.36 B 17.30]
t=254 A0 process(input_slot=1,station=0) -> started +9t [T 13.88 P 17.96 B 17.18]
t=268 A1 observe() -> ok +13t [T 13.57 P 17.45 B 17.04]
t=280 A1 deposit(target=0,slot=0) -> success +12t [T 13.26 P 16.94 B 18.90]
t=292 A1 process(input_slot=1,station=0) -> started +11t [T 12.97 P 16.47 B 18.77]
t=302 A0 observe() -> ok +9t [T 12.75 P 16.11 B 18.67]
t=310 A0 deposit(target=0,slot=0) -> success +8t [T 12.54 P 18.76 B 18.57]
t=320 A0 process(input_slot=2,station=0) -> started +9t [T 12.30 P 18.37 B 18.46]
t=330 A1 observe() -> ok +9t [T 12.08 P 18.01 B 18.36]
t=341 A1 deposit(target=0,slot=0) -> success +11t [T 11.79 P 17.54 B 19.99]
t=355 A1 process(input_slot=2,station=0) -> started +13t [T 11.46 P 16.99 B 19.83]
t=366 A0 observe() -> ok +10t [T 11.22 P 16.59 B 19.72]
t=377 A0 deposit(target=0,slot=0) -> success +11t [T 10.93 P 19.12 B 19.59]
t=392 A0 move_to(target_zone=2) -> pending +14t [T 10.57 P 18.53 B 19.43]
t=407 A1 observe() -> ok +14t [T 10.23 P 17.98 B 19.27]
t=426 A1 deposit(target=0,slot=0) -> success +19t [T 9.75 P 17.19 B 19.99]
t=441 A0 gather(resource_node=9) -> started +14t STALE(arrival_bet,age=48) [T 9.39 P 16.60 B 19.82]
t=455 A1 process(input_slot=3,station=0) -> started +13t [T 9.06 P 16.05 B 19.67]
t=479 A0 gather(resource_node=9) -> started +23t STALE(ended,age=37) [T 8.48 P 15.11 B 19.40]
t=492 A1 observe() -> ok +12t [T 8.19 P 14.63 B 19.27]
t=505 A1 deposit(target=0,slot=0) -> success +13t [T 7.86 P 14.08 B 19.99]
t=517 A1 move_to(target_zone=1) -> pending +11t [T 7.57 P 13.61 B 19.86]
t=528 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=48) [T 7.30 P 13.18 B 19.74]
t=540 A0 observe() -> ok +11t [T 7.04 P 12.75 B 19.61]
t=550 A0 process(input_slot=0,station=0) -> started +10t [T 6.78 P 12.31 B 19.49]
t=562 A1 gather(resource_node=7) -> started +11t STALE(arrival_bet,age=44) [T 6.49 P 11.84 B 19.36]
t=576 A0 observe() -> ok +13t [T 6.18 P 11.33 B 19.22]
t=587 A0 deposit(target=0,slot=2) -> success +11t [T 7.89 P 10.86 B 19.08]
t=598 A0 process(input_slot=1,station=0) -> started +10t [T 7.62 P 10.42 B 18.96]
t=611 A1 gather(resource_node=7) -> started +12t STALE(ended,age=48) [T 7.31 P 9.91 B 18.82]
t=630 A0 observe() -> ok +18t [T 6.88 P 9.20 B 18.62]
t=641 A0 deposit(target=0,slot=0) -> success +11t [T 8.59 P 8.73 B 18.49]
t=657 A0 process(input_slot=3,station=0) -> started +15t [T 8.21 P 8.10 B 18.31]
t=677 A1 gather(resource_node=7) -> started +19t STALE(ended,age=65) [T 7.73 P 7.31 B 18.09]
t=689 A0 observe() -> ok +11t [T 7.46 P 6.88 B 17.97]
t=705 A0 deposit(target=0,slot=0) -> success +16t [T 7.06 P 9.21 B 17.78]
t=720 A0 move_to(target_zone=3) -> pending +14t [T 6.70 P 8.62 B 17.62]
t=736 A1 gather(resource_node=7) -> started +15t STALE(ended,age=58) [T 6.31 P 7.99 B 17.44]
t=749 A0 gather(resource_node=10) -> started +12t STALE(arrival_bet,age=28) [T 6.00 P 7.48 B 17.30]
t=763 A0 gather(resource_node=10) -> started +13t STALE(ended,age=13) [T 5.66 P 6.93 B 17.14]
t=786 A1 move_to(target_zone=0) -> pending +22t STALE(ended,age=49) [T 5.11 P 6.02 B 16.89]
t=800 A0 gather(resource_node=10) -> started +13t STALE(ended,age=36) [T 4.78 P 5.47 B 16.73]
t=814 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=27) [T 4.44 P 4.92 B 16.58]
t=829 A0 gather(resource_node=10) -> started +14t STALE(ended,age=28) [T 4.08 P 4.33 B 16.41]
t=844 A1 observe() -> ok +14t [T 3.74 P 3.78 B 16.26]
t=860 A1 deposit(target=0,slot=0) -> success +16t [T 6.34 P 3.11 B 16.07]
t=872 A1 process(input_slot=1,station=0) -> started +11t [T 6.05 P 2.64 B 15.94]
t=884 A0 move_to(target_zone=0) -> pending +11t STALE(ended,age=54) [T 5.76 P 2.17 B 15.80]
t=898 A1 observe() -> ok +13t [T 5.45 P 1.65 B 15.66]
t=912 A1 deposit(target=0,slot=0) -> success +14t [T 8.09 P 1.06 B 15.50]
t=929 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=44) [T 7.68 P 0.40 B 15.31]
t=943 A0 observe() -> ok +13t [T 7.37 P 0.00 B 15.16]
t=955 A0 deposit(target=0,slot=0) -> success +12t [T 7.06 P 2.96 B 15.02]
t=975 A0 process(input_slot=1,station=0) -> started +19t [T 6.58 P 2.17 B 14.80]
t=990 A1 process(input_slot=2,station=0) -> started +14t [T 6.22 P 1.58 B 14.63]
t=1004 A0 observe() -> ok +13t [T 5.90 P 1.07 B 14.49]
t=1015 A0 deposit(target=0,slot=0) -> success +11t [T 5.62 P 3.60 B 14.36]
t=1033 A1 observe() -> ok +17t [T 5.21 P 2.93 B 14.17]
t=1053 A1 deposit(target=0,slot=0) -> success +20t [T 7.70 P 2.10 B 13.94]
t=1067 A0 process(input_slot=2,station=0) -> started +13t [T 7.37 P 1.55 B 13.78]
t=1080 A1 process(input_slot=3,station=0) -> started +12t [T 7.06 P 1.04 B 13.64]
t=1094 A0 observe() -> ok +13t [T 6.74 P 0.53 B 13.50]
t=1107 A0 deposit(target=0,slot=0) -> success +13t [T 6.41 P 2.98 B 13.34]
t=1133 A0 process(input_slot=3,station=0) -> started +25t [T 5.78 P 1.95 B 13.06]
t=1147 A1 observe() -> ok +13t [T 5.47 P 1.44 B 12.91]
t=1216 A0 deposit(target=0,slot=0) -> success +7t STALE(ended,age=82) [T 3.79 P 2.96 B 12.14]
t=1234 A0 move_to(target_zone=1) -> pending +17t [T 3.36 P 2.25 B 11.94]
t=1247 A1 deposit(target=0,slot=0) -> success +12t [T 6.05 P 1.74 B 11.80]
t=1258 A1 move_to(target_zone=3) -> pending +10t [T 5.78 P 1.31 B 11.68]
t=1271 A0 gather(resource_node=7) -> started +12t STALE(arrival_bet,age=36) [T 5.47 P 0.80 B 11.53]
t=1285 A1 gather(resource_node=10) -> started +13t STALE(arrival_bet,age=26) [T 5.14 P 0.24 B 11.38]
t=1294 A0 gather(resource_node=7) -> started +8t STALE(ended,age=22) [T 4.92 P 0.00 B 11.28]
t=1312 A1 move_to(target_zone=0) -> pending +17t STALE(ended,age=26) [T 4.49 P 0.00 B 11.08]
t=1322 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=27) [T 4.25 P 0.00 B 10.97]
t=1332 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=19) [T 4.01 P 0.00 B 10.86]
t=1351 A0 observe() -> ok +18t [T 3.58 P 0.00 B 10.66]
t=1366 A1 deposit(target=0,slot=0) -> failed_precondition valid=false +15t STALE(ended,age=33) [T 3.19 P 0.00 B 10.48]
t=1377 A1 deposit(target=0,slot=1) -> success +10t [T 2.93 P 2.96 B 10.36]
t=1392 A0 process(input_slot=0,station=0) -> started +14t [T 2.57 P 2.37 B 10.20]
t=1402 A1 move_to(target_zone=3) -> pending +9t [T 2.33 P 1.98 B 10.09]
t=1427 A0 observe() -> ok +24t [T 1.75 P 1.03 B 9.82]
t=1436 A0 deposit(target=0,slot=2) -> success +9t [T 4.51 P 0.64 B 9.71]
t=1446 A1 gather(resource_node=10) -> started +9t STALE(arrival_bet,age=43) [T 4.27 P 0.24 B 9.60]
t=1458 A0 process(input_slot=1,station=0) -> started +11t [T 3.98 P 0.00 B 9.47]
t=1468 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=21) [T 3.74 P 0.00 B 9.36]
t=1494 A0 move_to(target_zone=1) -> pending +25t STALE(ended,age=35) [T 3.12 P 0.00 B 9.07]
t=1514 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=45) [T 2.64 P 0.00 B 8.85]
t=1529 A0 gather(resource_node=8) -> started +14t STALE(arrival_bet,age=34) [T 2.28 P 0.00 B 8.68]
t=1542 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=27) [T 1.97 P 2.96 B 8.54]
t=1565 A1 move_to(target_zone=3) -> pending +22t [T 1.42 P 2.06 B 8.29]
t=1581 A0 move_to(target_zone=0) -> pending +15t STALE(ended,age=51) [T 1.03 P 1.43 B 8.11]
t=1672 A1 gather(resource_node=10) -> started +90t STALE(arrival_bet,age=106) [T 0.00 P 0.00 B 7.11]
t=1684 A0 deposit(target=0,slot=0) -> success +11t STALE(arrival_bet,age=102) [T 2.98 P 0.00 B 6.97]
t=1703 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=30) [T 2.52 P 0.00 B 6.76]
t=1718 A0 process(input_slot=1,station=0) -> started +14t [T 2.16 P 0.00 B 6.60]
t=1731 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=27) [T 1.85 P 0.00 B 6.45]
t=1824 A1 deposit(target=0,slot=1) -> success +92t STALE(ended,age=92) [T 0.00 P 2.96 B 5.43]
