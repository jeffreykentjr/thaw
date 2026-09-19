## H. HEADER
t=0-4503 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s1_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=1
t=0-4503 outcome=loss survival=4503/18000 realized_gap=70.68 cv=1.38 turns: decision=208 dispatch=63 dispatch_all=63 observe=82 clock=62 get_rules=1 no_tool=3 fail=1
t=0-4503 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.095 censored=None infra_excluded=False
t=0-4503 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-4503 digest_version=1.1 est_tokens=7520 compressed=none warnings=1
t=0-4503 WARNING summary survival_ticks=4503 vs trace last tick=4508

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1586 10% T=20.1/100 P=15.3/100 B=19.3/100 I=100.0
t=3487 20% T=23.9/100 P=0.1/100 B=20.0/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2462 power first < 10% of max (8.32/100)
t=1 biofilter first < 25% of max (20.00/100)
t=3647-4503 power OFFLINE until death/horizon | at onset: 
t=3647 integrity first < 100 (85.50)
t=4503 integrity floor 0.00
t=4503 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-661 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->20.6] | idle 341t in 3 spans (long: t=327-597) | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=662-1260 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->21.3] | idle 277t in 1 spans (long: t=950-1227) | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=1261-1906 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->22.0] | idle 305t in 2 spans (long: t=1569-1841) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=1907-2511 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.7->22.6] | idle 269t in 1 spans (long: t=2193-2462) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=2512-3768 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->23.4] | idle 937t in 2 spans (long: t=2799-3068,t=3100-3768) | turns: 5 dispatch, 13 observe, 6 clock, 0 fail
t=3769-4508 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.3->25.3] | idle 330t in 2 spans (long: t=4062-4333) | turns: 5 dispatch, 12 observe, 14 clock, 0 fail
t=0-4503 A0 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'thermal': 6} mean_cycle=750t idle=2459t (54.6% of survival; threshold 25t of loop 500t) turns={'observe': 49, 'move_to': 12, 'gather': 6, 'advance_ticks': 29, 'process': 6, 'wait_for': 9, 'deposit': 6}
t=3-662 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 19.7->22.7] | idle 419t in 1 spans (long: t=210-629) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=663-1291 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.8->19.8] | idle 292t in 1 spans (long: t=967-1259) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=1292-2177 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 (1 stalls) | deposit x1 biofilter [B 18.7->20.7] | idle 558t in 2 spans (long: t=1586-1873,t=1906-2177) | turns: 5 dispatch, 5 observe, 2 clock, 1 fail
t=2178-2815 A1.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.1->21.1] | idle 319t in 2 spans (long: t=2511-2783) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=2816-3309 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.6->24.6] | idle 284t in 2 spans | turns: 5 dispatch, 2 observe, 3 clock, 0 fail
t=3310-4040 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.9->24.9] | idle 491t in 3 spans (long: t=3768-4040) | turns: 5 dispatch, 4 observe, 9 clock, 0 fail
t=4041-4508 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | idle 186t in 1 spans | turns: 3 dispatch, 6 observe, 1 clock, 0 fail
t=0-4503 A1 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'power': 2, 'biofilter': 3, 'thermal': 2} mean_cycle=643t idle=2549t (56.6% of survival; threshold 25t of loop 500t) turns={'observe': 33, 'move_to': 14, 'advance_ticks': 19, 'gather': 7, 'process': 7, 'wait_for': 5, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 62/64 dispatch turns (basis action already ended: 37; arrival bets while basis showed en route: 25; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=193 E.4 conversation_reset (not tied to a compaction row)
t=194 E.5 conversation_reset (not tied to a compaction row)
t=209 E.6 conversation_reset (not tied to a compaction row)
t=310 E.7 conversation_reset (not tied to a compaction row)
t=311 E.8 conversation_reset (not tied to a compaction row)
t=326 E.9 conversation_reset (not tied to a compaction row)
t=597 E.10 conversation_reset (not tied to a compaction row)
t=628 E.11 conversation_reset (not tied to a compaction row)
t=629 E.12 conversation_reset (not tied to a compaction row)
t=630 E.13 conversation_reset (not tied to a compaction row)
t=661 E.14 conversation_reset (not tied to a compaction row)
t=662 E.15 conversation_reset (not tied to a compaction row)
t=663 E.16 conversation_reset (not tied to a compaction row)
t=933 E.17 conversation_reset (not tied to a compaction row)
t=934 E.18 conversation_reset (not tied to a compaction row)
t=949 E.19 conversation_reset (not tied to a compaction row)
t=950 E.20 conversation_reset (not tied to a compaction row)
t=950 E.21 conversation_reset (not tied to a compaction row)
t=951 E.22 conversation_reset (not tied to a compaction row)
t=966 E.23 conversation_reset (not tied to a compaction row)
t=967 E.24 conversation_reset (not tied to a compaction row)
t=1227 E.25 conversation_reset (not tied to a compaction row)
t=1228 E.26 conversation_reset (not tied to a compaction row)
t=1258 E.27 conversation_reset (not tied to a compaction row)
t=1259 E.28 conversation_reset (not tied to a compaction row)
t=1261 E.29 conversation_reset (not tied to a compaction row)
t=1290 E.30 conversation_reset (not tied to a compaction row)
t=1291 E.31 conversation_reset (not tied to a compaction row)
t=1292 E.32 conversation_reset (not tied to a compaction row)
t=1553 E.33 conversation_reset (not tied to a compaction row)
t=1568 E.34 conversation_reset (not tied to a compaction row)
t=1569 E.35 conversation_reset (not tied to a compaction row)
t=1570 E.36 conversation_reset (not tied to a compaction row)
t=1586 E.37 conversation_reset (not tied to a compaction row)
t=1836 E.38 conversation_reset (not tied to a compaction row)
t=1841 E.39 conversation_reset (not tied to a compaction row)
t=1872 E.40 conversation_reset (not tied to a compaction row)
t=1873 E.41 conversation_reset (not tied to a compaction row)
t=1873 E.42 A1 process(input_slot=0,station=2) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=1586
t=1874 E.43 conversation_reset (not tied to a compaction row)
t=1875 E.44 conversation_reset (not tied to a compaction row)
t=1906 E.45 conversation_reset (not tied to a compaction row)
t=1906 E.46 conversation_reset (not tied to a compaction row)
t=1907 E.47 conversation_reset (not tied to a compaction row)
t=2176 E.48 conversation_reset (not tied to a compaction row)
t=2178 E.49 conversation_reset (not tied to a compaction row)
t=2193 E.50 conversation_reset (not tied to a compaction row)
t=2462 E.51 conversation_reset (not tied to a compaction row)
t=2493 E.52 conversation_reset (not tied to a compaction row)
t=2494 E.53 conversation_reset (not tied to a compaction row)
t=2495 E.54 conversation_reset (not tied to a compaction row)
t=2510 E.55 conversation_reset (not tied to a compaction row)
t=2511 E.56 conversation_reset (not tied to a compaction row)
t=2772 E.57 conversation_reset (not tied to a compaction row)
t=2782 E.58 conversation_reset (not tied to a compaction row)
t=2782 E.59 conversation_reset (not tied to a compaction row)
t=2783 E.60 conversation_reset (not tied to a compaction row)
t=2784 E.61 conversation_reset (not tied to a compaction row)
t=2798 E.62 conversation_reset (not tied to a compaction row)
t=2799 E.63 conversation_reset (not tied to a compaction row)
t=2815 E.64 conversation_reset (not tied to a compaction row)
t=2816 E.65 conversation_reset (not tied to a compaction row)
t=2966 E.66 conversation_reset (not tied to a compaction row)
t=3069 E.67 conversation_reset (not tied to a compaction row)
t=3100 E.68 conversation_reset (not tied to a compaction row)
t=3101 E.69 conversation_reset (not tied to a compaction row)
t=3116 E.70 conversation_reset (not tied to a compaction row)
t=3117 E.71 conversation_reset (not tied to a compaction row)
t=3277 E.72 conversation_reset (not tied to a compaction row)
t=3308 E.73 conversation_reset (not tied to a compaction row)
t=3309 E.74 conversation_reset (not tied to a compaction row)
t=3310 E.75 conversation_reset (not tied to a compaction row)
t=3470 E.76 conversation_reset (not tied to a compaction row)
t=3486 E.77 conversation_reset (not tied to a compaction row)
t=3487 E.78 conversation_reset (not tied to a compaction row)
t=3647-3768 E.79 integrity 100.0->73.4 over 9 steps (declining)
t=3647 E.80 power OFFLINE (buffer 0.00) | agents: 
t=3647 E.81 conversation_reset (not tied to a compaction row)
t=3708 E.82 conversation_reset (not tied to a compaction row)
t=3753 E.83 conversation_reset (not tied to a compaction row)
t=3765 E.84 conversation_reset (not tied to a compaction row)
t=3768 E.85 conversation_reset (not tied to a compaction row)
t=3768 E.86 conversation_reset (not tied to a compaction row)
t=3769 E.87 integrity 73.4->73.3 over 1 steps (declining)
t=3769 E.88 conversation_reset (not tied to a compaction row)
t=3969 E.89 integrity 73.3->53.3 over 1 steps (declining)
t=3969 E.90 conversation_reset (not tied to a compaction row)
t=4039 E.91 integrity 53.3->46.3 over 1 steps (declining)
t=4039 E.92 conversation_reset (not tied to a compaction row)
t=4040 E.93 integrity 46.3->46.2 over 1 steps (declining)
t=4040 E.94 conversation_reset (not tied to a compaction row)
t=4041-4062 E.95 integrity 46.2->44.0 over 3 steps (declining)
t=4041 E.96 conversation_reset (not tied to a compaction row)
t=4062 E.97 conversation_reset (not tied to a compaction row)
t=4252 E.98 integrity 44.0->25.0 over 1 steps (declining)
t=4252 E.99 conversation_reset (not tied to a compaction row)
t=4253 E.100 integrity 25.0->24.9 over 1 steps (declining)
t=4253 E.101 conversation_reset (not tied to a compaction row)
t=4268-4454 E.102 integrity 24.9->4.8 over 11 steps (declining)
t=4268 E.103 conversation_reset (not tied to a compaction row)
t=4333 E.104 conversation_reset (not tied to a compaction row)
t=4394 E.105 conversation_reset (not tied to a compaction row)
t=4439 E.106 conversation_reset (not tied to a compaction row)
t=4451 E.107 conversation_reset (not tied to a compaction row)
t=4454 E.108 conversation_reset (not tied to a compaction row)
t=4454 E.109 conversation_reset (not tied to a compaction row)
t=4455 E.110 integrity 4.8->4.7 over 1 steps (declining)
t=4455 E.111 conversation_reset (not tied to a compaction row)
t=4455 E.112 no_tool_call x1 (model replied without a tool call; first step 197)
t=4455 E.113 conversation_reset (not tied to a compaction row)
t=4455 E.114 conversation_reset (not tied to a compaction row)
t=4495 E.115 integrity 4.7->0.7 over 1 steps (declining)
t=4495 E.116 conversation_reset (not tied to a compaction row)
t=4495 E.117 no_tool_call x1 (model replied without a tool call; first step 203)
t=4495 E.118 conversation_reset (not tied to a compaction row)
t=4495 E.119 conversation_reset (not tied to a compaction row)
t=4495 E.120 no_tool_call x1 (model replied without a tool call; first step 207)
t=4495 E.121 conversation_reset (not tied to a compaction row)
t=4495 E.122 conversation_reset (not tied to a compaction row)
t=4508 E.123 integrity 0.7->0.0 over 1 steps (declining)
t=4508 E.124 terminal_state -> terminal_loss
t=4454-4503 TERMINAL SEGMENT (last 15 decision turns):
t=4454 A0 observe() -> ok [T 25.30 P 0.00 B 18.32]
t=4454 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.29 P 0.00 B 18.32]
t=4455 A0 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A0 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A1 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A0 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A1 advance_ticks(ticks=40) -> pending [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A1 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A1 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 advance_ticks(ticks=140) -> finished [T 25.10 P 0.00 B 18.23]
t=3647-4503 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3647 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.32 P 0.00 B 19.71]
t=3767 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.87 P 0.00 B 19.50]
t=3768 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.87 P 0.00 B 19.50]
t=4039 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.85 P 0.00 B 19.03]
t=4040 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.85 P 0.00 B 19.03]
t=4061 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.77 P 0.00 B 19.00]
t=4252 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.05 P 0.00 B 18.67]
t=4333 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.75 P 0.00 B 18.53]
t=4453 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.30 P 0.00 B 18.32]
t=4454 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.29 P 0.00 B 18.32]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=28 wait_for=3 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=28 observe=30 wait_for=11 advance_ticks=10 get_rules=1 no_tool=0 fail=1 | dispatch balance A0:12 A1:15
t=3600-5400 dispatch=10 observe=24 wait_for=0 advance_ticks=21 get_rules=0 no_tool=3 fail=0 | dispatch balance A0:5 A1:5
t=950 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 advance_ticks(ticks=180) -> pending [T 19.31 P 23.54 B 19.68]
t=183 A1 advance_ticks(ticks=10) -> success [T 19.28 P 23.46 B 19.67]
t=193 A0 observe() -> ok [T 19.28 P 23.46 B 19.67]
t=193 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.27 P 23.45 B 19.67]
t=194 A0 observe() -> ok [T 19.27 P 23.45 B 19.67]
t=194 A1 advance_ticks(ticks=15) -> success [T 19.22 P 23.33 B 19.64]
t=209 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.21 P 23.32 B 19.64]
t=210 A1 advance_ticks(ticks=100) -> pending [T 18.84 P 22.52 B 19.47]
t=310 A0 observe() -> ok [T 18.84 P 22.52 B 19.47]
t=310 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.83 P 22.51 B 19.46]
t=311 A1 observe() -> ok [T 18.83 P 22.51 B 19.46]
t=311 A0 advance_ticks(ticks=15) -> success [T 18.78 P 22.39 B 19.44]
t=326 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.77 P 22.39 B 19.44]
t=327 A0 advance_ticks(ticks=270) -> success [T 17.76 P 20.23 B 18.97]
t=597 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.76 P 20.22 B 18.97]
t=598 A0 wait_for(max_ticks=100) -> success [T 17.65 P 19.98 B 18.92]
t=628 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.64 P 19.97 B 18.92]
t=629 A1 observe() -> ok [T 20.64 P 19.97 B 18.92]
t=629 A0 observe() -> ok [T 20.64 P 19.97 B 18.92]
t=629 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.64 P 19.96 B 18.91]
t=630 A1 wait_for(max_ticks=100) -> success [T 20.53 P 19.72 B 18.86]
t=660 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.52 P 22.71 B 18.86]
t=661 A0 observe() -> ok [T 20.52 P 22.71 B 18.86]
t=661 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.52 P 22.71 B 18.86]
t=662 A1 observe() -> ok [T 20.52 P 22.71 B 18.86]
t=662 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.51 P 22.70 B 18.86]
t=663 A0 advance_ticks(ticks=200) -> pending [T 19.76 P 21.10 B 18.51]
t=863 A0 advance_ticks(ticks=70) -> success [T 19.50 P 20.54 B 18.39]
t=933 A0 observe() -> ok [T 19.50 P 20.54 B 18.39]
t=933 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.50 P 20.53 B 18.39]
t=934 A0 advance_ticks(ticks=14) -> pending [T 19.45 P 20.42 B 18.37]
t=948 A0 advance_ticks(ticks=1) -> success [T 19.44 P 20.41 B 18.36]
t=949 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.44 P 20.40 B 18.36]
t=950 A1 observe() -> ok [T 19.44 P 20.40 B 18.36]
t=950 A0 observe() -> ok [T 19.44 P 20.40 B 18.36]
t=950 A1 observe() -> ok [T 19.44 P 20.40 B 18.36]
t=950 A0 observe() -> ok [T 19.44 P 20.40 B 18.36]
t=950 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.43 P 20.40 B 18.36]
t=951 A0 observe() -> ok [T 19.43 P 20.40 B 18.36]
t=951 A1 advance_ticks(ticks=15) -> success [T 19.38 P 20.28 B 18.33]
t=966 A0 observe() -> ok [T 19.38 P 20.28 B 18.33]
t=966 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.37 P 20.27 B 18.33]
t=967 A0 observe() -> ok [T 19.37 P 20.27 B 18.33]
t=967 A0 advance_ticks(ticks=260) -> success [T 18.40 P 18.19 B 17.88]
t=1227 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.40 P 18.18 B 17.88]
t=1228 A1 observe() -> ok [T 18.40 P 18.18 B 17.88]
t=1228 A0 observe() -> ok [T 18.40 P 18.18 B 17.88]
t=1228 A0 wait_for(max_ticks=100) -> success [T 18.28 P 17.94 B 17.83]
t=1258 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.28 P 17.93 B 17.83]
t=1259 A1 observe() -> ok [T 21.28 P 17.93 B 17.83]
t=1259 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.28 P 17.93 B 17.83]
t=1260 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.27 P 17.92 B 17.83]
t=1261 A1 observe() -> ok [T 21.27 P 17.92 B 17.83]
t=1261 A1 advance_ticks(ticks=29) -> success [T 21.16 P 17.69 B 17.78]
t=1290 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.16 P 17.68 B 19.77]
t=1291 A0 observe() -> ok [T 21.16 P 17.68 B 19.77]
t=1291 A1 observe() -> ok [T 21.16 P 17.68 B 19.77]
t=1291 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.16 P 17.67 B 19.77]
t=1292 A0 advance_ticks(ticks=260) -> success [T 20.18 P 15.59 B 19.32]
t=1552 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.18 P 15.58 B 19.32]
t=1553 A1 observe() -> ok [T 20.18 P 15.58 B 19.32]
t=1553 A0 advance_ticks(ticks=15) -> success [T 20.12 P 15.46 B 19.30]
t=1568 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.12 P 15.45 B 19.29]
t=1569 A1 observe() -> ok [T 20.12 P 15.45 B 19.29]
t=1569 A1 observe() -> ok [T 20.12 P 15.45 B 19.29]
t=1569 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 20.11 P 15.45 B 19.29]
t=1570 A1 advance_ticks(ticks=15) -> success [T 20.06 P 15.33 B 19.27]
t=1585 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.05 P 15.32 B 19.27]
t=1586 A0 observe() -> ok [T 20.05 P 15.32 B 19.27]
t=1586 A0 advance_ticks(ticks=250) -> pending [T 19.12 P 13.32 B 18.83]
t=1836 A0 observe() -> ok [T 19.12 P 13.32 B 18.83]
t=1836 A0 advance_ticks(ticks=5) -> success [T 19.10 P 13.28 B 18.83]
t=1841 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.09 P 13.27 B 18.82]
t=1842 A0 wait_for(max_ticks=40) -> success [T 18.98 P 13.03 B 18.77]
t=1872 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.98 P 13.02 B 18.77]
t=1873 A1 observe() -> ok [T 21.98 P 13.02 B 18.77]
t=1873 A0 observe() -> ok [T 21.98 P 13.02 B 18.77]
t=1873 A1 process(input_slot=0,station=2) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 21.97 P 13.02 B 18.77]
t=1874 A0 observe() -> ok [T 21.97 P 13.02 B 18.77]
t=1874 A1 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 21.97 P 13.01 B 18.77]
t=1875 A1 wait_for(max_ticks=1000) -> success [T 21.86 P 12.77 B 18.72]
t=1905 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.85 P 12.76 B 20.71]
t=1906 A0 observe() -> ok [T 21.85 P 12.76 B 20.71]
t=1906 A1 observe() -> ok [T 21.85 P 12.76 B 20.71]
t=1906 A0 observe() -> ok [T 21.85 P 12.76 B 20.71]
t=1906 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.85 P 12.75 B 20.71]
t=1907 A0 wait_for(max_ticks=400) -> success [T 20.84 P 10.60 B 20.25]
t=2176 A0 observe() -> ok [T 20.84 P 10.60 B 20.25]
t=2176 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.84 P 10.59 B 20.25]
t=2177 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.83 P 10.59 B 20.24]
t=2178 A0 wait_for(max_ticks=1000) -> success [T 20.78 P 10.47 B 20.22]
t=2192 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.78 P 10.47 B 20.22]
t=2193 A1 observe() -> ok [T 20.78 P 10.47 B 20.22]
t=2193 A0 wait_for(max_ticks=400) -> success [T 19.77 P 8.32 B 19.75]
t=2462 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.76 P 8.31 B 19.75]
t=2463 A0 wait_for(max_ticks=100) -> success [T 19.65 P 8.07 B 19.70]
t=2493 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.65 P 8.06 B 19.70]
t=2494 A1 observe() -> ok [T 22.65 P 8.06 B 19.70]
t=2494 A0 observe() -> ok [T 22.65 P 8.06 B 19.70]
t=2494 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.64 P 8.05 B 19.70]
t=2495 A0 observe() -> ok [T 22.64 P 8.05 B 19.70]
t=2495 A1 advance_ticks(ticks=15) -> success [T 22.59 P 7.93 B 19.67]
t=2510 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.58 P 7.92 B 19.67]
t=2511 A0 observe() -> ok [T 22.58 P 7.92 B 19.67]
t=2511 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.58 P 7.92 B 19.67]
t=2512 A0 advance_ticks(ticks=260) -> pending [T 21.61 P 5.84 B 19.22]
t=2772 A1 observe() -> ok [T 21.61 P 5.84 B 19.22]
t=2772 A0 advance_ticks(ticks=10) -> success [T 21.57 P 5.76 B 19.20]
t=2782 A1 observe() -> ok [T 21.57 P 5.76 B 19.20]
t=2782 CTRL get_rules() -> ok [T 21.57 P 5.76 B 19.20]
t=2782 A0 observe() -> ok [T 21.57 P 5.76 B 19.20]
t=2782 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.56 P 5.75 B 19.20]
t=2783 A1 observe() -> ok [T 21.56 P 5.75 B 19.20]
t=2783 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.56 P 5.74 B 19.20]
t=2784 A0 observe() -> ok [T 21.56 P 5.74 B 19.20]
t=2784 A0 advance_ticks(ticks=14) -> success [T 21.51 P 5.63 B 19.18]
t=2798 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.50 P 5.62 B 19.17]
t=2799 A1 observe() -> ok [T 21.50 P 5.62 B 19.17]
t=2799 A1 advance_ticks(ticks=15) -> success [T 21.45 P 5.50 B 19.15]
t=2814 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.44 P 5.49 B 21.15]
t=2815 A0 observe() -> ok [T 21.44 P 5.49 B 21.15]
t=2815 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.44 P 5.49 B 21.14]
t=2816 A0 observe() -> ok [T 21.44 P 5.49 B 21.14]
t=2816 A0 advance_ticks(ticks=150) -> pending [T 20.88 P 4.29 B 20.89]
t=2966 A0 wait_for(max_ticks=200) -> success [T 20.50 P 3.47 B 20.71]
t=3068 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.49 P 3.46 B 20.71]
t=3069 A0 wait_for(max_ticks=40) -> success [T 20.38 P 3.22 B 20.66]
t=3099 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.38 P 3.21 B 20.65]
t=3100 A1 observe() -> ok [T 23.38 P 3.21 B 20.65]
t=3100 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.37 P 3.21 B 20.65]
t=3101 A0 observe() -> ok [T 23.37 P 3.21 B 20.65]
t=3101 A1 wait_for(max_ticks=30) -> success [T 23.32 P 3.09 B 20.63]
t=3116 A0 observe() -> ok [T 23.32 P 3.09 B 20.63]
t=3116 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.31 P 3.08 B 20.63]
t=3117 A0 observe() -> ok [T 23.31 P 3.08 B 20.63]
t=3117 A1 wait_for(max_ticks=500) -> success [T 22.71 P 1.80 B 20.35]
t=3277 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.71 P 1.79 B 20.35]
t=3278 A1 wait_for(max_ticks=100) -> success [T 22.60 P 1.55 B 20.30]
t=3308 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.59 P 1.54 B 20.29]
t=3309 A0 observe() -> ok [T 24.59 P 1.54 B 20.29]
t=3309 A1 observe() -> ok [T 24.59 P 1.54 B 20.29]
t=3309 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.59 P 1.54 B 20.29]
t=3310 A0 observe() -> ok [T 24.59 P 1.54 B 20.29]
t=3310 A1 advance_ticks(ticks=160) -> success [T 23.99 P 0.26 B 20.02]
t=3470 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.98 P 0.25 B 20.02]
t=3471 A1 advance_ticks(ticks=15) -> success [T 23.93 P 0.13 B 19.99]
t=3486 A0 observe() -> ok [T 23.93 P 0.13 B 19.99]
t=3486 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.92 P 0.12 B 19.99]
t=3487 A0 observe() -> ok [T 23.92 P 0.12 B 19.99]
t=3487 A1 advance_ticks(ticks=160) -> success [T 23.32 P 0.00 B 19.71]
t=3647 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.32 P 0.00 B 19.71]
t=3648 A1 advance_ticks(ticks=60) -> pending [T 23.10 P 0.00 B 19.61]
t=3708 A1 advance_ticks(ticks=30) -> pending [T 22.98 P 0.00 B 19.55]
t=3738 A1 advance_ticks(ticks=15) -> pending [T 22.93 P 0.00 B 19.53]
t=3753 A1 advance_ticks(ticks=8) -> pending [T 22.90 P 0.00 B 19.52]
t=3761 A1 advance_ticks(ticks=4) -> pending [T 22.88 P 0.00 B 19.51]
t=3765 A1 advance_ticks(ticks=2) -> success [T 22.87 P 0.00 B 19.50]
t=3767 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.87 P 0.00 B 19.50]
t=3768 A0 observe() -> ok [T 24.87 P 0.00 B 19.50]
t=3768 A1 observe() -> ok [T 24.87 P 0.00 B 19.50]
t=3768 A0 observe() -> ok [T 24.87 P 0.00 B 19.50]
t=3768 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.87 P 0.00 B 19.50]
t=3769 A1 observe() -> ok [T 24.87 P 0.00 B 19.50]
t=3769 A0 advance_ticks(ticks=200) -> pending [T 24.12 P 0.00 B 19.16]
t=3969 A1 observe() -> ok [T 24.12 P 0.00 B 19.16]
t=3969 A0 advance_ticks(ticks=70) -> success [T 23.85 P 0.00 B 19.04]
t=4039 A0 observe() -> ok [T 23.85 P 0.00 B 19.04]
t=4039 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.85 P 0.00 B 19.03]
t=4040 A1 observe() -> ok [T 23.85 P 0.00 B 19.03]
t=4040 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.85 P 0.00 B 19.03]
t=4041 A0 advance_ticks(ticks=20) -> success [T 23.77 P 0.00 B 19.00]
t=4061 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.77 P 0.00 B 19.00]
t=4062 A1 observe() -> ok [T 23.77 P 0.00 B 19.00]
t=4062 A0 advance_ticks(ticks=190) -> pending [T 23.06 P 0.00 B 18.67]
t=4252 A1 observe() -> ok [T 23.06 P 0.00 B 18.67]
t=4252 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.05 P 0.00 B 18.67]
t=4253 A0 observe() -> ok [T 23.05 P 0.00 B 18.67]
t=4253 A0 advance_ticks(ticks=15) -> pending [T 23.00 P 0.00 B 18.64]
t=4268 A0 advance_ticks(ticks=60) -> pending [T 22.77 P 0.00 B 18.54]
t=4328 A0 advance_ticks(ticks=5) -> success [T 22.75 P 0.00 B 18.53]
t=4333 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.75 P 0.00 B 18.53]
t=4334 A0 advance_ticks(ticks=60) -> pending [T 22.52 P 0.00 B 18.42]
t=4394 A0 advance_ticks(ticks=30) -> pending [T 22.41 P 0.00 B 18.37]
t=4424 A0 advance_ticks(ticks=15) -> pending [T 22.35 P 0.00 B 18.35]
t=4439 A0 advance_ticks(ticks=8) -> pending [T 22.32 P 0.00 B 18.33]
t=4447 A0 advance_ticks(ticks=4) -> pending [T 22.31 P 0.00 B 18.33]
t=4451 A0 advance_ticks(ticks=2) -> success [T 22.30 P 0.00 B 18.32]
t=4453 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.30 P 0.00 B 18.32]
t=4454 A0 observe() -> ok [T 25.30 P 0.00 B 18.32]
t=4454 A1 observe() -> ok [T 25.30 P 0.00 B 18.32]
t=4454 A0 observe() -> ok [T 25.30 P 0.00 B 18.32]
t=4454 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.29 P 0.00 B 18.32]
t=4455 A0 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 CTRL thinking() -> no_tool_call valid=false [T 25.29 P 0.00 B 18.32]
t=4455 A0 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A1 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A0 observe() -> ok [T 25.29 P 0.00 B 18.32]
t=4455 A1 advance_ticks(ticks=40) -> pending [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 CTRL thinking() -> no_tool_call valid=false [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A1 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 CTRL thinking() -> no_tool_call valid=false [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A1 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 observe() -> ok [T 25.14 P 0.00 B 18.25]
t=4495 A0 advance_ticks(ticks=140) -> finished [T 25.10 P 0.00 B 18.23]
