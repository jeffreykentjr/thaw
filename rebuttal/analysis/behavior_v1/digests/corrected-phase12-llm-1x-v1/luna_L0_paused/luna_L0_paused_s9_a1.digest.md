## H. HEADER
t=0-6528 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s9_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=9
t=0-6528 outcome=loss survival=6528/18000 realized_gap=73.49 cv=1.36 turns: decision=268 dispatch=89 dispatch_all=89 observe=105 clock=74 get_rules=0 no_tool=0 fail=0
t=0-6528 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.915 censored=None infra_excluded=False
t=0-6528 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-6528 digest_version=1.1 est_tokens=9261 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1761 10% T=22.4/100 P=17.2/100 B=19.0/100 I=100.0
t=3550 20% T=24.7/100 P=6.2/100 B=17.9/100 I=100.0
t=5258 30% T=25.3/100 P=0.0/100(OFF) B=16.9/100 I=78.2
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2928 power first < 10% of max (9.99/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5119-5858 power OFFLINE 739t | at onset: 
t=6348-6528 power OFFLINE until death/horizon | at onset: 
t=5119 integrity first < 100 (92.10)
t=6528 integrity floor 0.00
t=6528 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-1135 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.7->20.7] | idle 797t in 2 spans (long: t=306-575,t=607-1135) | turns: 5 dispatch, 14 observe, 6 clock, 0 fail
t=1136-1760 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->22.5] | idle 303t in 2 spans (long: t=1425-1696) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=1761-2929 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.2->23.2] | idle 848t in 2 spans (long: t=2048-2317,t=2350-2929) | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=2930-3549 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.8->24.8] | idle 301t in 2 spans (long: t=3216-3485) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=3550-4158 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.3->25.3] | idle 399t in 2 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=4159-4780 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.2->25.2] | idle 302t in 2 spans (long: t=4446-4716) | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4781-5859 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.0->26.0] | idle 730t in 3 spans (long: t=5257-5535,t=5596-5858) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=5860-6528 A0.C8 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | idle 321t in 1 spans (long: t=6147-6468) | turns: 4 dispatch, 6 observe, 3 clock, 0 fail
t=0-6528 A0 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'?': 1, 'thermal': 6, 'biofilter': 1} mean_cycle=815t idle=4001t (61.3% of survival; threshold 25t of loop 500t) turns={'observe': 55, 'move_to': 16, 'advance_ticks': 19, 'gather': 8, 'wait_for': 14, 'process': 8, 'deposit': 7}
t=3-539 A1.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 21.7->24.7] | idle 296t in 2 spans | turns: 5 dispatch, 3 observe, 2 clock, 0 fail
t=540-1136 A1.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.7->21.7] | idle 269t in 1 spans (long: t=834-1103) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=1137-2318 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.0->19.0] | idle 860t in 2 spans (long: t=1426-1728,t=1760-2318) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=2319-2930 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.0->24.0] | idle 280t in 1 spans (long: t=2617-2897) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=2931-3727 A1.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.9->17.9] | idle 478t in 2 spans (long: t=3217-3517) | turns: 5 dispatch, 6 observe, 1 clock, 0 fail
t=3728-4159 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.4->5.4] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4160-4781 A1.C7 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.8->17.8] | idle 301t in 1 spans (long: t=4447-4748) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=4782-5257 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.4->25.4] | idle 219t in 2 spans | turns: 5 dispatch, 1 observe, 5 clock, 0 fail
t=5258-5860 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 321t in 2 spans (long: t=5475-5736) | turns: 5 dispatch, 4 observe, 7 clock, 0 fail
t=5861-6528 A1.C10 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.7->25.7] | idle 366t in 3 spans | turns: 5 dispatch, 4 observe, 8 clock, 0 fail
t=0-6528 A1 SUMMARY cycles=10 slots/trip={1: 10} lane_mix={'?': 1, 'thermal': 4, 'biofilter': 3, 'power': 2} mean_cycle=652t idle=3580t (54.8% of survival; threshold 25t of loop 500t) turns={'observe': 50, 'move_to': 20, 'gather': 10, 'advance_ticks': 30, 'process': 10, 'deposit': 10, 'wait_for': 11}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 87/89 dispatch turns (basis action already ended: 51; arrival bets while basis showed en route: 36; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=193 E.4 conversation_reset (not tied to a compaction row)
t=274 E.5 conversation_reset (not tied to a compaction row)
t=289 E.6 conversation_reset (not tied to a compaction row)
t=305 E.7 conversation_reset (not tied to a compaction row)
t=306 E.8 conversation_reset (not tied to a compaction row)
t=307 E.9 conversation_reset (not tied to a compaction row)
t=507 E.10 conversation_reset (not tied to a compaction row)
t=508 E.11 conversation_reset (not tied to a compaction row)
t=539 E.12 conversation_reset (not tied to a compaction row)
t=540 E.13 conversation_reset (not tied to a compaction row)
t=575 E.14 conversation_reset (not tied to a compaction row)
t=576 E.15 conversation_reset (not tied to a compaction row)
t=606 E.16 conversation_reset (not tied to a compaction row)
t=607 E.17 conversation_reset (not tied to a compaction row)
t=607 E.18 conversation_reset (not tied to a compaction row)
t=607 E.19 conversation_reset (not tied to a compaction row)
t=807 E.20 conversation_reset (not tied to a compaction row)
t=817 E.21 conversation_reset (not tied to a compaction row)
t=818 E.22 conversation_reset (not tied to a compaction row)
t=833 E.23 conversation_reset (not tied to a compaction row)
t=834 E.24 conversation_reset (not tied to a compaction row)
t=1103 E.25 conversation_reset (not tied to a compaction row)
t=1134 E.26 conversation_reset (not tied to a compaction row)
t=1135 E.27 conversation_reset (not tied to a compaction row)
t=1136 E.28 conversation_reset (not tied to a compaction row)
t=1137 E.29 conversation_reset (not tied to a compaction row)
t=1407 E.30 conversation_reset (not tied to a compaction row)
t=1407 E.31 conversation_reset (not tied to a compaction row)
t=1409 E.32 conversation_reset (not tied to a compaction row)
t=1425 E.33 conversation_reset (not tied to a compaction row)
t=1426 E.34 conversation_reset (not tied to a compaction row)
t=1696 E.35 conversation_reset (not tied to a compaction row)
t=1697 E.36 conversation_reset (not tied to a compaction row)
t=1728 E.37 conversation_reset (not tied to a compaction row)
t=1729 E.38 conversation_reset (not tied to a compaction row)
t=1759 E.39 conversation_reset (not tied to a compaction row)
t=1760 E.40 conversation_reset (not tied to a compaction row)
t=1761 E.41 conversation_reset (not tied to a compaction row)
t=2021 E.42 conversation_reset (not tied to a compaction row)
t=2031 E.43 conversation_reset (not tied to a compaction row)
t=2032 E.44 conversation_reset (not tied to a compaction row)
t=2046 E.45 conversation_reset (not tied to a compaction row)
t=2047 E.46 conversation_reset (not tied to a compaction row)
t=2048 E.47 conversation_reset (not tied to a compaction row)
t=2317 E.48 conversation_reset (not tied to a compaction row)
t=2318 E.49 conversation_reset (not tied to a compaction row)
t=2319 E.50 conversation_reset (not tied to a compaction row)
t=2349 E.51 conversation_reset (not tied to a compaction row)
t=2350 E.52 conversation_reset (not tied to a compaction row)
t=2601 E.53 conversation_reset (not tied to a compaction row)
t=2616 E.54 conversation_reset (not tied to a compaction row)
t=2617 E.55 conversation_reset (not tied to a compaction row)
t=2757 E.56 conversation_reset (not tied to a compaction row)
t=2897 E.57 conversation_reset (not tied to a compaction row)
t=2928 E.58 conversation_reset (not tied to a compaction row)
t=2929 E.59 conversation_reset (not tied to a compaction row)
t=2930 E.60 conversation_reset (not tied to a compaction row)
t=2931 E.61 conversation_reset (not tied to a compaction row)
t=3199 E.62 conversation_reset (not tied to a compaction row)
t=3200 E.63 conversation_reset (not tied to a compaction row)
t=3215 E.64 conversation_reset (not tied to a compaction row)
t=3217 E.65 conversation_reset (not tied to a compaction row)
t=3486 E.66 conversation_reset (not tied to a compaction row)
t=3515 E.67 conversation_reset (not tied to a compaction row)
t=3517 E.68 conversation_reset (not tied to a compaction row)
t=3517 E.69 conversation_reset (not tied to a compaction row)
t=3518 E.70 conversation_reset (not tied to a compaction row)
t=3548 E.71 conversation_reset (not tied to a compaction row)
t=3549 E.72 conversation_reset (not tied to a compaction row)
t=3550 E.73 conversation_reset (not tied to a compaction row)
t=3710 E.74 conversation_reset (not tied to a compaction row)
t=3726 E.75 conversation_reset (not tied to a compaction row)
t=3727 E.76 conversation_reset (not tied to a compaction row)
t=3887 E.77 conversation_reset (not tied to a compaction row)
t=3888 E.78 conversation_reset (not tied to a compaction row)
t=3919 E.79 conversation_reset (not tied to a compaction row)
t=3920 E.80 conversation_reset (not tied to a compaction row)
t=3935 E.81 conversation_reset (not tied to a compaction row)
t=3936 E.82 conversation_reset (not tied to a compaction row)
t=4126 E.83 conversation_reset (not tied to a compaction row)
t=4127 E.84 conversation_reset (not tied to a compaction row)
t=4157 E.85 conversation_reset (not tied to a compaction row)
t=4158 E.86 conversation_reset (not tied to a compaction row)
t=4159 E.87 conversation_reset (not tied to a compaction row)
t=4160 E.88 conversation_reset (not tied to a compaction row)
t=4428 E.89 conversation_reset (not tied to a compaction row)
t=4429 E.90 conversation_reset (not tied to a compaction row)
t=4430 E.91 conversation_reset (not tied to a compaction row)
t=4446 E.92 conversation_reset (not tied to a compaction row)
t=4447 E.93 conversation_reset (not tied to a compaction row)
t=4716 E.94 conversation_reset (not tied to a compaction row)
t=4747 E.95 conversation_reset (not tied to a compaction row)
t=4748 E.96 conversation_reset (not tied to a compaction row)
t=4749 E.97 conversation_reset (not tied to a compaction row)
t=4779 E.98 conversation_reset (not tied to a compaction row)
t=4780 E.99 conversation_reset (not tied to a compaction row)
t=4781 E.100 conversation_reset (not tied to a compaction row)
t=4782 E.101 conversation_reset (not tied to a compaction row)
t=4943 E.102 conversation_reset (not tied to a compaction row)
t=4958 E.103 conversation_reset (not tied to a compaction row)
t=4959 E.104 conversation_reset (not tied to a compaction row)
t=5119-5240 E.105 integrity 100.0->80.0 over 5 steps (declining)
t=5119 E.106 power OFFLINE (buffer 0.00) | agents: 
t=5120 E.107 conversation_reset (not tied to a compaction row)
t=5239 E.108 conversation_reset (not tied to a compaction row)
t=5240 E.109 conversation_reset (not tied to a compaction row)
t=5241-5257 E.110 integrity 80.0->78.3 over 3 steps (declining)
t=5256 E.111 conversation_reset (not tied to a compaction row)
t=5257 E.112 conversation_reset (not tied to a compaction row)
t=5258-5458 E.113 integrity 78.3->58.2 over 4 steps (declining)
t=5438 E.114 conversation_reset (not tied to a compaction row)
t=5458 E.115 conversation_reset (not tied to a compaction row)
t=5459-5475 E.116 integrity 58.2->56.5 over 3 steps (declining)
t=5459 E.117 conversation_reset (not tied to a compaction row)
t=5475 E.118 conversation_reset (not tied to a compaction row)
t=5535-5536 E.119 integrity 56.5->50.4 over 2 steps (declining)
t=5535 E.120 conversation_reset (not tied to a compaction row)
t=5536 E.121 conversation_reset (not tied to a compaction row)
t=5736-5857 E.122 integrity 50.4->18.3 over 5 steps (declining)
t=5737 E.123 conversation_reset (not tied to a compaction row)
t=5847 E.124 conversation_reset (not tied to a compaction row)
t=5858 E.125 power back ONLINE (offline since t=5119)
t=5858 E.126 conversation_reset (not tied to a compaction row)
t=5859 E.127 conversation_reset (not tied to a compaction row)
t=5860 E.128 conversation_reset (not tied to a compaction row)
t=5861 E.129 conversation_reset (not tied to a compaction row)
t=6011 E.130 conversation_reset (not tied to a compaction row)
t=6129 E.131 conversation_reset (not tied to a compaction row)
t=6130 E.132 conversation_reset (not tied to a compaction row)
t=6131 E.133 conversation_reset (not tied to a compaction row)
t=6147 E.134 conversation_reset (not tied to a compaction row)
t=6148 E.135 conversation_reset (not tied to a compaction row)
t=6348 E.136 integrity 18.3->17.9 over 1 steps (declining)
t=6348 E.137 power OFFLINE (buffer 0.00) | agents: 
t=6348 E.138 conversation_reset (not tied to a compaction row)
t=6349 E.139 integrity 17.9->17.8 over 1 steps (declining)
t=6349 E.140 conversation_reset (not tied to a compaction row)
t=6409-6468 E.141 integrity 17.8->5.9 over 7 steps (declining)
t=6409 E.142 conversation_reset (not tied to a compaction row)
t=6454 E.143 conversation_reset (not tied to a compaction row)
t=6465 E.144 conversation_reset (not tied to a compaction row)
t=6468 E.145 conversation_reset (not tied to a compaction row)
t=6469 E.146 integrity 5.9->5.8 over 1 steps (declining)
t=6469 E.147 conversation_reset (not tied to a compaction row)
t=6528 E.148 integrity 5.8->0.0 over 1 steps (declining)
t=6528 E.149 terminal_state -> terminal_loss
t=6348-6528 TERMINAL SEGMENT (last 15 decision turns):
t=6348 A0 observe() -> ok [T 24.20 P 0.00 B 15.05]
t=6348 A1 observe() -> ok [T 24.20 P 0.00 B 15.05]
t=6348 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.19 P 0.00 B 15.05]
t=6349 A0 observe() -> ok [T 24.19 P 0.00 B 15.05]
t=6349 A1 advance_ticks(ticks=60) -> pending [T 23.97 P 0.00 B 14.95]
t=6409 A1 advance_ticks(ticks=30) -> pending [T 23.85 P 0.00 B 14.90]
t=6439 A1 advance_ticks(ticks=15) -> pending [T 23.80 P 0.00 B 14.87]
t=6454 A1 advance_ticks(ticks=7) -> pending [T 23.77 P 0.00 B 14.86]
t=6461 A1 advance_ticks(ticks=4) -> pending [T 23.76 P 0.00 B 14.85]
t=6465 A1 advance_ticks(ticks=2) -> success [T 23.75 P 0.00 B 14.85]
t=6467 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.75 P 0.00 B 14.85]
t=6468 A0 observe() -> ok [T 25.75 P 0.00 B 14.85]
t=6468 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.74 P 0.00 B 14.85]
t=6469 A1 observe() -> ok [T 25.74 P 0.00 B 14.85]
t=6469 A1 advance_ticks(ticks=59) -> finished [T 25.52 P 0.00 B 14.74]
t=5858-6528 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5858 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.03 P 2.99 B 15.90]
t=5859 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.03 P 2.98 B 15.90]
t=5860 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.02 P 2.98 B 15.89]
t=6129 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.01 P 1.32 B 15.43]
t=6130 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 25.01 P 1.31 B 15.43]
t=6146 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.95 P 1.22 B 15.40]
t=6147 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.95 P 1.21 B 15.40]
t=6348 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.19 P 0.00 B 15.05]
t=6467 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.75 P 0.00 B 14.85]
t=6468 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.74 P 0.00 B 14.85]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=35 wait_for=4 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:15
t=1800-3600 dispatch=20 observe=27 wait_for=6 advance_ticks=11 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:10
t=3600-5400 dispatch=28 observe=26 wait_for=13 advance_ticks=5 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:16
t=5400-7200 dispatch=15 observe=17 wait_for=2 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:9
t=607 longest consecutive observe run: 6 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=190) -> pending [T 19.28 P 23.81 B 19.67]
t=193 A0 observe() -> ok [T 19.28 P 23.81 B 19.67]
t=193 A0 advance_ticks(ticks=80) -> success [T 18.98 P 23.32 B 19.53]
t=273 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.97 P 23.32 B 19.53]
t=274 A0 advance_ticks(ticks=15) -> success [T 18.92 P 23.22 B 19.50]
t=289 A1 observe() -> ok [T 18.92 P 23.22 B 19.50]
t=289 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=None) [T 18.91 P 23.22 B 19.50]
t=290 A1 advance_ticks(ticks=15) -> success [T 18.86 P 23.12 B 19.47]
t=305 A0 observe() -> ok [T 18.86 P 23.12 B 19.47]
t=305 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.85 P 23.12 B 19.47]
t=306 A1 observe() -> ok [T 18.85 P 23.12 B 19.47]
t=306 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.85 P 23.11 B 19.47]
t=307 A0 advance_ticks(ticks=200) -> pending [T 18.10 P 21.88 B 19.13]
t=507 A0 observe() -> ok [T 18.10 P 21.88 B 19.13]
t=507 A1 observe() -> ok [T 18.10 P 21.88 B 19.13]
t=507 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.10 P 21.88 B 19.12]
t=508 A1 advance_ticks(ticks=30) -> success [T 17.98 P 21.69 B 19.07]
t=538 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.98 P 24.69 B 19.07]
t=539 A0 observe() -> ok [T 17.98 P 24.69 B 19.07]
t=539 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.98 P 24.68 B 19.07]
t=540 A0 observe() -> ok [T 17.98 P 24.68 B 19.07]
t=540 A0 wait_for(max_ticks=400) -> success [T 17.84 P 24.46 B 19.01]
t=575 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.84 P 24.46 B 19.01]
t=576 A1 observe() -> ok [T 17.84 P 24.46 B 19.01]
t=576 A0 observe() -> ok [T 17.84 P 24.46 B 19.01]
t=576 A0 wait_for(max_ticks=40) -> success [T 17.73 P 24.27 B 18.96]
t=606 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.72 P 24.27 B 18.95]
t=607 A1 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A0 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A1 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A0 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A1 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A0 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A1 advance_ticks(ticks=200) -> pending [T 19.97 P 23.04 B 18.61]
t=807 A0 observe() -> ok [T 19.97 P 23.04 B 18.61]
t=807 A1 advance_ticks(ticks=10) -> success [T 19.94 P 22.98 B 18.59]
t=817 A1 observe() -> ok [T 19.94 P 22.98 B 18.59]
t=817 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.93 P 22.97 B 18.59]
t=818 A0 observe() -> ok [T 19.93 P 22.97 B 18.59]
t=818 A1 advance_ticks(ticks=15) -> success [T 19.88 P 22.88 B 18.56]
t=833 A0 observe() -> ok [T 19.88 P 22.88 B 18.56]
t=833 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.87 P 22.87 B 18.56]
t=834 A0 observe() -> ok [T 19.87 P 22.87 B 18.56]
t=834 A1 wait_for(max_ticks=400) -> success [T 18.86 P 21.22 B 18.10]
t=1103 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.86 P 21.21 B 18.10]
t=1104 A1 wait_for(max_ticks=1000) -> success [T 18.75 P 21.03 B 18.04]
t=1134 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.74 P 21.02 B 18.04]
t=1135 A0 observe() -> ok [T 21.74 P 21.02 B 18.04]
t=1135 A1 observe() -> ok [T 21.74 P 21.02 B 18.04]
t=1135 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.74 P 21.01 B 18.04]
t=1136 A1 observe() -> ok [T 21.74 P 21.01 B 18.04]
t=1136 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.74 P 21.01 B 18.04]
t=1137 A0 advance_ticks(ticks=260) -> pending [T 20.76 P 19.41 B 17.59]
t=1397 A0 advance_ticks(ticks=10) -> success [T 20.72 P 19.35 B 17.57]
t=1407 A0 observe() -> ok [T 20.72 P 19.35 B 17.57]
t=1407 A1 observe() -> ok [T 20.72 P 19.35 B 17.57]
t=1407 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.72 P 19.34 B 17.57]
t=1408 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 20.72 P 19.34 B 17.57]
t=1409 A0 advance_ticks(ticks=15) -> success [T 20.66 P 19.24 B 17.54]
t=1424 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.66 P 19.24 B 17.54]
t=1425 A1 observe() -> ok [T 20.66 P 19.24 B 17.54]
t=1425 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.65 P 19.23 B 17.54]
t=1426 A1 advance_ticks(ticks=250) -> pending [T 19.72 P 17.69 B 17.11]
t=1676 A1 advance_ticks(ticks=20) -> success [T 19.64 P 17.57 B 17.08]
t=1696 A0 observe() -> ok [T 19.64 P 17.57 B 17.08]
t=1696 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.64 P 17.56 B 17.07]
t=1697 A0 advance_ticks(ticks=30) -> success [T 19.52 P 17.38 B 17.02]
t=1727 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.52 P 17.37 B 17.02]
t=1728 A1 observe() -> ok [T 22.52 P 17.37 B 17.02]
t=1728 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.52 P 17.37 B 17.02]
t=1729 A0 observe() -> ok [T 22.52 P 17.37 B 17.02]
t=1729 A1 advance_ticks(ticks=30) -> success [T 22.40 P 17.18 B 16.97]
t=1759 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.40 P 17.18 B 18.97]
t=1760 A0 observe() -> ok [T 22.40 P 17.18 B 18.97]
t=1760 A1 observe() -> ok [T 22.40 P 17.18 B 18.97]
t=1760 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.40 P 17.17 B 18.96]
t=1761 A1 observe() -> ok [T 22.40 P 17.17 B 18.96]
t=1761 A0 advance_ticks(ticks=260) -> pending [T 21.42 P 15.57 B 18.52]
t=2021 A0 advance_ticks(ticks=10) -> success [T 21.38 P 15.51 B 18.50]
t=2031 A0 observe() -> ok [T 21.38 P 15.51 B 18.50]
t=2031 A1 observe() -> ok [T 21.38 P 15.51 B 18.50]
t=2031 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.38 P 15.50 B 18.50]
t=2032 A1 observe() -> ok [T 21.38 P 15.50 B 18.50]
t=2032 A0 advance_ticks(ticks=14) -> pending [T 21.33 P 15.42 B 18.47]
t=2046 A0 advance_ticks(ticks=1) -> success [T 21.32 P 15.41 B 18.47]
t=2047 A1 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2047 A0 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2047 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.32 P 15.41 B 18.47]
t=2048 A1 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2048 A0 wait_for(max_ticks=400) -> success [T 20.31 P 13.75 B 18.00]
t=2317 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.31 P 13.75 B 18.00]
t=2318 A1 observe() -> ok [T 20.31 P 13.75 B 18.00]
t=2318 A0 observe() -> ok [T 20.31 P 13.75 B 18.00]
t=2318 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.30 P 13.74 B 18.00]
t=2319 A0 observe() -> ok [T 20.30 P 13.74 B 18.00]
t=2319 A0 advance_ticks(ticks=30) -> success [T 20.19 P 13.55 B 17.95]
t=2349 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.19 P 13.55 B 17.95]
t=2350 A1 observe() -> ok [T 23.19 P 13.55 B 17.95]
t=2350 A1 advance_ticks(ticks=250) -> success [T 22.25 P 12.01 B 17.52]
t=2600 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.25 P 12.01 B 17.52]
t=2601 A0 observe() -> ok [T 22.25 P 12.01 B 17.52]
t=2601 A1 advance_ticks(ticks=15) -> success [T 22.19 P 11.91 B 17.49]
t=2616 A0 observe() -> ok [T 22.19 P 11.91 B 17.49]
t=2616 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.19 P 11.91 B 17.49]
t=2617 A0 observe() -> ok [T 22.19 P 11.91 B 17.49]
t=2617 A1 advance_ticks(ticks=140) -> pending [T 21.66 P 11.05 B 17.25]
t=2757 A0 observe() -> ok [T 21.66 P 11.05 B 17.25]
t=2757 A1 advance_ticks(ticks=140) -> success [T 21.14 P 10.18 B 17.00]
t=2897 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.13 P 10.18 B 17.00]
t=2898 A1 wait_for(max_ticks=100) -> success [T 21.02 P 9.99 B 16.95]
t=2928 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.02 P 9.99 B 16.95]
t=2929 A0 observe() -> ok [T 24.02 P 9.99 B 16.95]
t=2929 A1 observe() -> ok [T 24.02 P 9.99 B 16.95]
t=2929 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.01 P 9.98 B 16.95]
t=2930 A1 observe() -> ok [T 24.01 P 9.98 B 16.95]
t=2930 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.01 P 9.98 B 16.95]
t=2931 A0 wait_for(max_ticks=400) -> success [T 23.00 P 8.33 B 16.48]
t=3199 A0 observe() -> ok [T 23.00 P 8.33 B 16.48]
t=3199 A1 observe() -> ok [T 23.00 P 8.33 B 16.48]
t=3199 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.00 P 8.32 B 16.48]
t=3200 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 23.00 P 8.31 B 16.48]
t=3201 A0 wait_for(max_ticks=100) -> success [T 22.94 P 8.23 B 16.46]
t=3215 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.94 P 8.22 B 16.45]
t=3216 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.94 P 8.22 B 16.45]
t=3217 A0 wait_for(max_ticks=500) -> success [T 21.93 P 6.57 B 15.99]
t=3485 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.93 P 6.56 B 15.99]
t=3486 A1 observe() -> ok [T 21.93 P 6.56 B 15.99]
t=3486 A0 advance_ticks(ticks=29) -> pending [T 21.82 P 6.38 B 15.94]
t=3515 A0 advance_ticks(ticks=1) -> success [T 21.82 P 6.38 B 15.94]
t=3516 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.81 P 6.37 B 15.94]
t=3517 A0 observe() -> ok [T 24.81 P 6.37 B 15.94]
t=3517 A1 observe() -> ok [T 24.81 P 6.37 B 15.94]
t=3517 A0 observe() -> ok [T 24.81 P 6.37 B 15.94]
t=3517 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.81 P 6.37 B 15.93]
t=3518 A0 observe() -> ok [T 24.81 P 6.37 B 15.93]
t=3518 A1 advance_ticks(ticks=30) -> success [T 24.70 P 6.18 B 15.88]
t=3548 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.69 P 6.17 B 17.88]
t=3549 A0 observe() -> ok [T 24.69 P 6.17 B 17.88]
t=3549 A1 observe() -> ok [T 24.69 P 6.17 B 17.88]
t=3549 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.69 P 6.17 B 17.88]
t=3550 A1 observe() -> ok [T 24.69 P 6.17 B 17.88]
t=3550 A0 wait_for(max_ticks=300) -> success [T 24.09 P 5.18 B 17.60]
t=3710 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.08 P 5.18 B 17.60]
t=3711 A0 wait_for(max_ticks=100) -> success [T 24.03 P 5.09 B 17.58]
t=3726 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.02 P 5.08 B 17.57]
t=3727 A1 observe() -> ok [T 24.02 P 5.08 B 17.57]
t=3727 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 24.02 P 5.07 B 17.57]
t=3728 A0 wait_for(max_ticks=500) -> success [T 23.42 P 4.10 B 17.30]
t=3887 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.42 P 4.09 B 17.30]
t=3888 A1 observe() -> ok [T 23.42 P 4.09 B 17.30]
t=3888 A0 wait_for(max_ticks=100) -> success [T 23.31 P 3.91 B 17.24]
t=3918 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.30 P 3.90 B 17.24]
t=3919 A1 observe() -> ok [T 25.30 P 3.90 B 17.24]
t=3919 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 25.30 P 3.89 B 17.24]
t=3920 A0 observe() -> ok [T 25.30 P 3.89 B 17.24]
t=3920 A1 wait_for(max_ticks=30) -> success [T 25.24 P 3.80 B 17.22]
t=3935 A0 observe() -> ok [T 25.24 P 3.80 B 17.22]
t=3935 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.24 P 3.79 B 17.21]
t=3936 A0 observe() -> ok [T 25.24 P 3.79 B 17.21]
t=3936 A1 wait_for(max_ticks=500) -> success [T 24.53 P 2.63 B 16.89]
t=4126 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.52 P 2.62 B 16.88]
t=4127 A0 observe() -> ok [T 24.52 P 2.62 B 16.88]
t=4127 A1 observe() -> ok [T 24.52 P 2.62 B 16.88]
t=4127 A1 wait_for(max_ticks=100) -> success [T 24.41 P 2.44 B 16.83]
t=4157 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.41 P 5.43 B 16.83]
t=4158 A0 observe() -> ok [T 24.41 P 5.43 B 16.83]
t=4158 A1 observe() -> ok [T 24.41 P 5.43 B 16.83]
t=4158 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.40 P 5.42 B 16.83]
t=4159 A1 observe() -> ok [T 24.40 P 5.42 B 16.83]
t=4159 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.40 P 5.42 B 16.83]
t=4160 A0 wait_for(max_ticks=400) -> success [T 23.40 P 3.77 B 16.36]
t=4428 A0 observe() -> ok [T 23.40 P 3.77 B 16.36]
t=4428 A1 observe() -> ok [T 23.40 P 3.77 B 16.36]
t=4428 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.39 P 3.76 B 16.36]
t=4429 A1 observe() -> ok [T 23.39 P 3.76 B 16.36]
t=4429 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 23.39 P 3.76 B 16.36]
t=4430 A0 advance_ticks(ticks=15) -> success [T 23.33 P 3.66 B 16.34]
t=4445 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.33 P 3.66 B 16.33]
t=4446 A1 observe() -> ok [T 23.33 P 3.66 B 16.33]
t=4446 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.32 P 3.65 B 16.33]
t=4447 A1 wait_for(max_ticks=400) -> success [T 22.32 P 2.00 B 15.87]
t=4716 A0 observe() -> ok [T 22.32 P 2.00 B 15.87]
t=4716 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.31 P 1.99 B 15.87]
t=4717 A0 wait_for(max_ticks=100) -> success [T 22.20 P 1.81 B 15.81]
t=4747 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.20 P 1.80 B 15.81]
t=4748 A1 observe() -> ok [T 25.20 P 1.80 B 15.81]
t=4748 A0 observe() -> ok [T 25.20 P 1.80 B 15.81]
t=4748 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.19 P 1.79 B 15.81]
t=4749 A0 observe() -> ok [T 25.19 P 1.79 B 15.81]
t=4749 A1 wait_for(max_ticks=100) -> success [T 25.08 P 1.61 B 15.76]
t=4779 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.08 P 1.60 B 17.76]
t=4780 A0 observe() -> ok [T 25.08 P 1.60 B 17.76]
t=4780 A1 observe() -> ok [T 25.08 P 1.60 B 17.76]
t=4780 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.07 P 1.60 B 17.76]
t=4781 A1 observe() -> ok [T 25.07 P 1.60 B 17.76]
t=4781 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 25.07 P 1.59 B 17.75]
t=4782 A1 advance_ticks(ticks=160) -> success [T 24.47 P 0.61 B 17.48]
t=4942 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.46 P 0.60 B 17.48]
t=4943 A0 observe() -> ok [T 24.46 P 0.60 B 17.48]
t=4943 A1 advance_ticks(ticks=15) -> success [T 24.41 P 0.51 B 17.45]
t=4958 A0 observe() -> ok [T 24.41 P 0.51 B 17.45]
t=4958 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.40 P 0.50 B 17.45]
t=4959 A1 wait_for(max_ticks=400) -> success [T 23.80 P 0.00 B 17.17]
t=5119 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.80 P 0.00 B 17.17]
t=5120 A1 advance_ticks(ticks=59) -> pending [T 23.58 P 0.00 B 17.07]
t=5179 A1 wait_for(max_ticks=100) -> success [T 23.35 P 0.00 B 16.97]
t=5239 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.35 P 0.00 B 16.96]
t=5240 A0 observe() -> ok [T 25.35 P 0.00 B 16.96]
t=5240 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.35 P 0.00 B 16.96]
t=5241 A0 wait_for(max_ticks=30) -> success [T 25.29 P 0.00 B 16.94]
t=5256 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.29 P 0.00 B 16.94]
t=5257 A1 observe() -> ok [T 25.29 P 0.00 B 16.94]
t=5257 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.28 P 0.00 B 16.93]
t=5258 A1 advance_ticks(ticks=180) -> pending [T 24.61 P 0.00 B 16.62]
t=5438 A1 advance_ticks(ticks=20) -> success [T 24.54 P 0.00 B 16.59]
t=5458 A1 observe() -> ok [T 24.53 P 0.00 B 16.59]
t=5458 A0 observe() -> ok [T 24.53 P 0.00 B 16.59]
t=5458 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.53 P 0.00 B 16.59]
t=5459 A1 advance_ticks(ticks=15) -> success [T 24.47 P 0.00 B 16.56]
t=5474 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.47 P 0.00 B 16.56]
t=5475 A0 observe() -> ok [T 24.47 P 0.00 B 16.56]
t=5475 A0 advance_ticks(ticks=60) -> success [T 24.24 P 0.00 B 16.46]
t=5535 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.24 P 0.00 B 16.45]
t=5536 A1 observe() -> ok [T 24.24 P 0.00 B 16.45]
t=5536 A1 advance_ticks(ticks=200) -> success [T 23.49 P 0.00 B 16.11]
t=5736 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.49 P 0.00 B 16.11]
t=5737 A1 wait_for(max_ticks=100) -> pending [T 23.11 P 0.00 B 15.94]
t=5837 A1 advance_ticks(ticks=10) -> pending [T 23.07 P 0.00 B 15.92]
t=5847 A1 advance_ticks(ticks=10) -> success [T 23.04 P 0.00 B 15.90]
t=5857 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.03 P 2.99 B 15.90]
t=5858 A0 observe() -> ok [T 23.03 P 2.99 B 15.90]
t=5858 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.03 P 2.99 B 15.90]
t=5859 A1 observe() -> ok [T 26.03 P 2.99 B 15.90]
t=5859 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.03 P 2.98 B 15.90]
t=5860 A1 observe() -> ok [T 26.03 P 2.98 B 15.90]
t=5860 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.02 P 2.98 B 15.89]
t=5861 A0 observe() -> ok [T 26.02 P 2.98 B 15.89]
t=5861 A0 advance_ticks(ticks=150) -> pending [T 25.46 P 2.05 B 15.64]
t=6011 A0 wait_for(max_ticks=300) -> success [T 25.02 P 1.33 B 15.43]
t=6129 A1 observe() -> ok [T 25.02 P 1.33 B 15.43]
t=6129 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.01 P 1.32 B 15.43]
t=6130 A0 observe() -> ok [T 25.01 P 1.32 B 15.43]
t=6130 A0 observe() -> ok [T 25.01 P 1.32 B 15.43]
t=6130 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 25.01 P 1.31 B 15.43]
t=6131 A0 advance_ticks(ticks=15) -> success [T 24.95 P 1.22 B 15.40]
t=6146 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.95 P 1.22 B 15.40]
t=6147 A1 observe() -> ok [T 24.95 P 1.22 B 15.40]
t=6147 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.95 P 1.21 B 15.40]
t=6148 A1 advance_ticks(ticks=200) -> success [T 24.20 P 0.00 B 15.05]
t=6348 A0 observe() -> ok [T 24.20 P 0.00 B 15.05]
t=6348 A1 observe() -> ok [T 24.20 P 0.00 B 15.05]
t=6348 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.19 P 0.00 B 15.05]
t=6349 A0 observe() -> ok [T 24.19 P 0.00 B 15.05]
t=6349 A1 advance_ticks(ticks=60) -> pending [T 23.97 P 0.00 B 14.95]
t=6409 A1 advance_ticks(ticks=30) -> pending [T 23.85 P 0.00 B 14.90]
t=6439 A1 advance_ticks(ticks=15) -> pending [T 23.80 P 0.00 B 14.87]
t=6454 A1 advance_ticks(ticks=7) -> pending [T 23.77 P 0.00 B 14.86]
t=6461 A1 advance_ticks(ticks=4) -> pending [T 23.76 P 0.00 B 14.85]
t=6465 A1 advance_ticks(ticks=2) -> success [T 23.75 P 0.00 B 14.85]
t=6467 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.75 P 0.00 B 14.85]
t=6468 A0 observe() -> ok [T 25.75 P 0.00 B 14.85]
t=6468 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.74 P 0.00 B 14.85]
t=6469 A1 observe() -> ok [T 25.74 P 0.00 B 14.85]
t=6469 A1 advance_ticks(ticks=59) -> finished [T 25.52 P 0.00 B 14.74]
