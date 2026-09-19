## H. HEADER
t=0-5628 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s9_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=9
t=0-5628 outcome=loss survival=5628/18000 realized_gap=71.71 cv=1.27 turns: decision=242 dispatch=79 dispatch_all=79 observe=82 clock=81 get_rules=0 no_tool=0 fail=0
t=0-5628 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.535 censored=None infra_excluded=False
t=0-5628 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5628 digest_version=1.1 est_tokens=8513 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1653 10% T=19.8/100 P=14.8/100 B=17.1/100 I=100.0
t=3446 20% T=22.1/100 P=6.4/100 B=16.1/100 I=100.0
t=5314 30% T=24.1/100 P=0.0/100(OFF) B=12.8/100 I=31.3
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2751 power first < 10% of max (9.01/100)
t=1 biofilter first < 25% of max (20.00/100)
t=4807-5628 power OFFLINE until death/horizon | at onset: 
t=4807 integrity first < 100 (82.00)
t=5628 integrity floor 0.00
t=5628 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-779 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.7->20.7] | idle 447t in 2 spans (long: t=300-570) | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=780-1380 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 270t in 1 spans (long: t=1078-1348) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=1381-2190 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->20.9] | idle 490t in 3 spans (long: t=1854-2126) | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=2191-2815 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->21.6] | idle 302t in 2 spans (long: t=2481-2751) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=2816-3445 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->22.2] | idle 309t in 2 spans (long: t=3104-3381) | turns: 5 dispatch, 3 observe, 7 clock, 0 fail
t=3446-3815 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.7->22.7] | idle 160t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=3816-4249 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.2->23.2] | idle 224t in 3 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=4250-5136 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.5->25.5] | idle 539t in 3 spans (long: t=4535-4807) | turns: 5 dispatch, 11 observe, 12 clock, 0 fail
t=5137-5628 A0.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.0->25.0] | idle 218t in 2 spans | turns: 5 dispatch, 0 observe, 9 clock, 0 fail
t=0-5628 A0 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'?': 1, 'thermal': 8} mean_cycle=624t idle=2959t (52.6% of survival; threshold 25t of loop 500t) turns={'observe': 39, 'move_to': 18, 'advance_ticks': 48, 'gather': 9, 'process': 9, 'deposit': 9, 'wait_for': 11}
t=3-1652 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.3->20.3] | idle 1410t in 4 spans (long: t=193-571,t=961-1652) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=1653-2191 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.5->13.5] | idle 287t in 1 spans (long: t=1871-2158) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=2192-2816 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.5->11.5] | idle 369t in 1 spans (long: t=2414-2783) | turns: 5 dispatch, 3 observe, 2 clock, 0 fail
t=2817-3816 A1.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.1->16.1] | idle 663t in 2 spans (long: t=3121-3413,t=3445-3816) | turns: 5 dispatch, 9 observe, 2 clock, 0 fail
t=3817-4250 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 193t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4251-4928 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.7->23.6] | idle 463t in 2 spans (long: t=4627-4928) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=4929-5628 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 458t in 1 spans (long: t=5136-5594) | turns: 4 dispatch, 4 observe, 3 clock, 0 fail
t=0-5628 A1 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'power': 5, 'biofilter': 1, 'thermal': 1} mean_cycle=803t idle=3843t (68.3% of survival; threshold 25t of loop 500t) turns={'observe': 43, 'move_to': 14, 'gather': 7, 'advance_ticks': 15, 'wait_for': 7, 'process': 7, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 76/79 dispatch turns (basis action already ended: 45; arrival bets while basis showed en route: 31; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=283 E.4 conversation_reset (not tied to a compaction row)
t=284 E.5 conversation_reset (not tied to a compaction row)
t=299 E.6 conversation_reset (not tied to a compaction row)
t=300 E.7 conversation_reset (not tied to a compaction row)
t=570 E.8 conversation_reset (not tied to a compaction row)
t=571 E.9 conversation_reset (not tied to a compaction row)
t=572 E.10 conversation_reset (not tied to a compaction row)
t=587 E.11 conversation_reset (not tied to a compaction row)
t=588 E.12 conversation_reset (not tied to a compaction row)
t=602 E.13 conversation_reset (not tied to a compaction row)
t=778 E.14 conversation_reset (not tied to a compaction row)
t=779 E.15 conversation_reset (not tied to a compaction row)
t=780 E.16 conversation_reset (not tied to a compaction row)
t=960 E.17 conversation_reset (not tied to a compaction row)
t=961 E.18 conversation_reset (not tied to a compaction row)
t=1061 E.19 conversation_reset (not tied to a compaction row)
t=1062 E.20 conversation_reset (not tied to a compaction row)
t=1078 E.21 conversation_reset (not tied to a compaction row)
t=1348 E.22 conversation_reset (not tied to a compaction row)
t=1379 E.23 conversation_reset (not tied to a compaction row)
t=1380 E.24 conversation_reset (not tied to a compaction row)
t=1381 E.25 conversation_reset (not tied to a compaction row)
t=1631 E.26 conversation_reset (not tied to a compaction row)
t=1651 E.27 conversation_reset (not tied to a compaction row)
t=1653 E.28 conversation_reset (not tied to a compaction row)
t=1854 E.29 conversation_reset (not tied to a compaction row)
t=1855 E.30 conversation_reset (not tied to a compaction row)
t=1871 E.31 conversation_reset (not tied to a compaction row)
t=2061 E.32 conversation_reset (not tied to a compaction row)
t=2126 E.33 conversation_reset (not tied to a compaction row)
t=2157 E.34 conversation_reset (not tied to a compaction row)
t=2158 E.35 conversation_reset (not tied to a compaction row)
t=2159 E.36 conversation_reset (not tied to a compaction row)
t=2189 E.37 conversation_reset (not tied to a compaction row)
t=2190 E.38 conversation_reset (not tied to a compaction row)
t=2191 E.39 conversation_reset (not tied to a compaction row)
t=2192 E.40 conversation_reset (not tied to a compaction row)
t=2392 E.41 conversation_reset (not tied to a compaction row)
t=2393 E.42 conversation_reset (not tied to a compaction row)
t=2413 E.43 conversation_reset (not tied to a compaction row)
t=2414 E.44 conversation_reset (not tied to a compaction row)
t=2464 E.45 conversation_reset (not tied to a compaction row)
t=2465 E.46 conversation_reset (not tied to a compaction row)
t=2481 E.47 conversation_reset (not tied to a compaction row)
t=2601 E.48 conversation_reset (not tied to a compaction row)
t=2752 E.49 conversation_reset (not tied to a compaction row)
t=2783 E.50 conversation_reset (not tied to a compaction row)
t=2784 E.51 conversation_reset (not tied to a compaction row)
t=2815 E.52 conversation_reset (not tied to a compaction row)
t=2816 E.53 conversation_reset (not tied to a compaction row)
t=3077 E.54 conversation_reset (not tied to a compaction row)
t=3087 E.55 conversation_reset (not tied to a compaction row)
t=3088 E.56 conversation_reset (not tied to a compaction row)
t=3104 E.57 conversation_reset (not tied to a compaction row)
t=3105 E.58 conversation_reset (not tied to a compaction row)
t=3121 E.59 conversation_reset (not tied to a compaction row)
t=3221 E.60 conversation_reset (not tied to a compaction row)
t=3381 E.61 conversation_reset (not tied to a compaction row)
t=3412 E.62 conversation_reset (not tied to a compaction row)
t=3413 E.63 conversation_reset (not tied to a compaction row)
t=3444 E.64 conversation_reset (not tied to a compaction row)
t=3445 E.65 conversation_reset (not tied to a compaction row)
t=3446 E.66 conversation_reset (not tied to a compaction row)
t=3606 E.67 conversation_reset (not tied to a compaction row)
t=3607 E.68 conversation_reset (not tied to a compaction row)
t=3623 E.69 conversation_reset (not tied to a compaction row)
t=3783 E.70 conversation_reset (not tied to a compaction row)
t=3814 E.71 conversation_reset (not tied to a compaction row)
t=3815 E.72 conversation_reset (not tied to a compaction row)
t=3816 E.73 conversation_reset (not tied to a compaction row)
t=3817 E.74 conversation_reset (not tied to a compaction row)
t=3977 E.75 conversation_reset (not tied to a compaction row)
t=3992 E.76 conversation_reset (not tied to a compaction row)
t=4007 E.77 conversation_reset (not tied to a compaction row)
t=4008 E.78 conversation_reset (not tied to a compaction row)
t=4023 E.79 conversation_reset (not tied to a compaction row)
t=4024 E.80 conversation_reset (not tied to a compaction row)
t=4025 E.81 conversation_reset (not tied to a compaction row)
t=4185 E.82 conversation_reset (not tied to a compaction row)
t=4216 E.83 conversation_reset (not tied to a compaction row)
t=4217 E.84 conversation_reset (not tied to a compaction row)
t=4218 E.85 conversation_reset (not tied to a compaction row)
t=4249 E.86 conversation_reset (not tied to a compaction row)
t=4250 E.87 conversation_reset (not tied to a compaction row)
t=4251 E.88 conversation_reset (not tied to a compaction row)
t=4416 E.89 conversation_reset (not tied to a compaction row)
t=4417 E.90 conversation_reset (not tied to a compaction row)
t=4432 E.91 conversation_reset (not tied to a compaction row)
t=4433 E.92 conversation_reset (not tied to a compaction row)
t=4513 E.93 conversation_reset (not tied to a compaction row)
t=4518 E.94 conversation_reset (not tied to a compaction row)
t=4519 E.95 conversation_reset (not tied to a compaction row)
t=4534 E.96 conversation_reset (not tied to a compaction row)
t=4535 E.97 conversation_reset (not tied to a compaction row)
t=4595 E.98 conversation_reset (not tied to a compaction row)
t=4626 E.99 conversation_reset (not tied to a compaction row)
t=4627 E.100 conversation_reset (not tied to a compaction row)
t=4807-4808 E.101 integrity 100.0->81.9 over 2 steps (declining)
t=4807 E.102 power OFFLINE (buffer 0.00) | agents: 
t=4807 E.103 conversation_reset (not tied to a compaction row)
t=4808 E.104 conversation_reset (not tied to a compaction row)
t=4868 E.105 integrity 81.9->75.9 over 1 steps (declining)
t=4868 E.106 conversation_reset (not tied to a compaction row)
t=4898-4928 E.107 integrity 75.9->69.9 over 6 steps (declining)
t=4898 E.108 conversation_reset (not tied to a compaction row)
t=4921 E.109 conversation_reset (not tied to a compaction row)
t=4927 E.110 conversation_reset (not tied to a compaction row)
t=4928 E.111 conversation_reset (not tied to a compaction row)
t=4929 E.112 integrity 69.9->69.8 over 1 steps (declining)
t=4929 E.113 conversation_reset (not tied to a compaction row)
t=5109 E.114 integrity 69.8->51.8 over 1 steps (declining)
t=5109 E.115 conversation_reset (not tied to a compaction row)
t=5119 E.116 integrity 51.8->50.8 over 1 steps (declining)
t=5119 E.117 conversation_reset (not tied to a compaction row)
t=5120-5136 E.118 integrity 50.8->49.1 over 3 steps (declining)
t=5120 E.119 conversation_reset (not tied to a compaction row)
t=5136 E.120 conversation_reset (not tied to a compaction row)
t=5137 E.121 integrity 49.1->49.0 over 1 steps (declining)
t=5137 E.122 conversation_reset (not tied to a compaction row)
t=5287 E.123 integrity 49.0->34.0 over 1 steps (declining)
t=5287 E.124 conversation_reset (not tied to a compaction row)
t=5297-5594 E.125 integrity 34.0->3.3 over 12 steps (declining)
t=5297 E.126 conversation_reset (not tied to a compaction row)
t=5313 E.127 conversation_reset (not tied to a compaction row)
t=5474 E.128 conversation_reset (not tied to a compaction row)
t=5575 E.129 conversation_reset (not tied to a compaction row)
t=5590 E.130 conversation_reset (not tied to a compaction row)
t=5593 E.131 conversation_reset (not tied to a compaction row)
t=5594 E.132 conversation_reset (not tied to a compaction row)
t=5595-5628 E.133 integrity 3.3->0.0 over 2 steps (declining)
t=5628 E.134 terminal_state -> terminal_loss
t=5287-5628 TERMINAL SEGMENT (last 15 decision turns):
t=5287 A0 advance_ticks(ticks=10) -> success [T 24.14 P 0.00 B 12.86]
t=5297 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.13 P 0.00 B 12.86]
t=5298 A0 wait_for(max_ticks=30) -> success [T 24.08 P 0.00 B 12.84]
t=5313 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.07 P 0.00 B 12.83]
t=5314 A0 wait_for(max_ticks=200) -> success [T 23.47 P 0.00 B 12.56]
t=5474 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.47 P 0.00 B 12.56]
t=5475 A0 wait_for(max_ticks=100) -> pending [T 23.09 P 0.00 B 12.38]
t=5575 A0 advance_ticks(ticks=10) -> pending [T 23.06 P 0.00 B 12.37]
t=5585 A0 advance_ticks(ticks=5) -> pending [T 23.04 P 0.00 B 12.36]
t=5590 A0 advance_ticks(ticks=2) -> pending [T 23.03 P 0.00 B 12.35]
t=5592 A0 advance_ticks(ticks=1) -> success [T 23.03 P 0.00 B 12.35]
t=5593 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.02 P 0.00 B 12.35]
t=5594 A1 observe() -> ok [T 25.02 P 0.00 B 12.35]
t=5594 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.02 P 0.00 B 12.35]
t=5595 A1 wait_for(max_ticks=100) -> finished [T 24.90 P 0.00 B 12.29]
t=4927-5628 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4927 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.52 P 0.00 B 13.50]
t=4928 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.52 P 0.00 B 13.50]
t=5119 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.80 P 0.00 B 13.17]
t=5135 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 13.14]
t=5136 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 13.14]
t=5297 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.13 P 0.00 B 12.86]
t=5313 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.07 P 0.00 B 12.83]
t=5474 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.47 P 0.00 B 12.56]
t=5593 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.02 P 0.00 B 12.35]
t=5594 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.02 P 0.00 B 12.35]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=18 observe=20 wait_for=1 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:6
t=1800-3600 dispatch=28 observe=24 wait_for=3 advance_ticks=22 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=3600-5400 dispatch=30 observe=37 wait_for=12 advance_ticks=21 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:17 A1:13
t=5400-7200 dispatch=3 observe=1 wait_for=2 advance_ticks=4 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:1
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=180) -> pending [T 19.31 P 23.54 B 19.68]
t=183 A0 advance_ticks(ticks=100) -> success [T 18.94 P 22.74 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 22.74 B 19.51]
t=283 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.94 P 22.73 B 19.51]
t=284 A0 advance_ticks(ticks=14) -> pending [T 18.88 P 22.62 B 19.49]
t=298 A0 advance_ticks(ticks=1) -> success [T 18.88 P 22.61 B 19.48]
t=299 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.88 P 22.60 B 19.48]
t=300 A1 observe() -> ok [T 18.88 P 22.60 B 19.48]
t=300 A0 observe() -> ok [T 18.88 P 22.60 B 19.48]
t=300 A0 advance_ticks(ticks=270) -> success [T 17.86 P 20.44 B 19.02]
t=570 A1 observe() -> ok [T 17.86 P 20.44 B 19.02]
t=570 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.86 P 20.43 B 19.02]
t=571 A1 observe() -> ok [T 17.86 P 20.43 B 19.02]
t=571 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 17.86 P 20.43 B 19.01]
t=572 A1 advance_ticks(ticks=14) -> pending [T 17.80 P 20.31 B 18.99]
t=586 A1 advance_ticks(ticks=1) -> success [T 17.80 P 20.31 B 18.99]
t=587 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.80 P 20.30 B 18.99]
t=588 A0 observe() -> ok [T 17.80 P 20.30 B 18.99]
t=588 A0 advance_ticks(ticks=13) -> success [T 17.75 P 20.19 B 18.96]
t=601 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.74 P 20.19 B 18.96]
t=602 A1 observe() -> ok [T 20.74 P 20.19 B 18.96]
t=602 A1 wait_for(max_ticks=300) -> success [T 20.08 P 18.78 B 18.66]
t=778 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.08 P 18.77 B 18.66]
t=779 A0 observe() -> ok [T 20.08 P 18.77 B 18.66]
t=779 A1 observe() -> ok [T 20.08 P 18.77 B 18.66]
t=779 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.08 P 18.76 B 18.66]
t=780 A0 advance_ticks(ticks=180) -> pending [T 19.40 P 17.32 B 18.34]
t=960 A1 observe() -> ok [T 19.40 P 17.32 B 18.34]
t=960 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.40 P 20.32 B 18.34]
t=961 A0 observe() -> ok [T 19.40 P 20.32 B 18.34]
t=961 A0 advance_ticks(ticks=100) -> success [T 19.02 P 19.52 B 18.17]
t=1061 A1 observe() -> ok [T 19.02 P 19.52 B 18.17]
t=1061 A0 observe() -> ok [T 19.02 P 19.52 B 18.17]
t=1061 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.02 P 19.51 B 18.17]
t=1062 A0 advance_ticks(ticks=15) -> success [T 18.96 P 19.39 B 18.14]
t=1077 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.96 P 19.38 B 18.14]
t=1078 A1 observe() -> ok [T 18.96 P 19.38 B 18.14]
t=1078 A0 advance_ticks(ticks=270) -> success [T 17.95 P 17.22 B 17.68]
t=1348 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.94 P 17.21 B 17.67]
t=1349 A0 advance_ticks(ticks=30) -> success [T 17.83 P 16.97 B 17.62]
t=1379 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.83 P 16.97 B 17.62]
t=1380 A1 observe() -> ok [T 20.83 P 16.97 B 17.62]
t=1380 A0 observe() -> ok [T 20.83 P 16.97 B 17.62]
t=1380 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.82 P 16.96 B 17.62]
t=1381 A1 observe() -> ok [T 20.82 P 16.96 B 17.62]
t=1381 A0 advance_ticks(ticks=250) -> pending [T 19.88 P 14.96 B 17.19]
t=1631 A0 advance_ticks(ticks=20) -> success [T 19.81 P 14.80 B 17.15]
t=1651 A0 observe() -> ok [T 19.81 P 14.80 B 17.15]
t=1651 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.81 P 14.79 B 17.15]
t=1652 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 19.80 P 14.78 B 17.15]
t=1653 A0 advance_ticks(ticks=200) -> success [T 19.05 P 13.18 B 16.80]
t=1853 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.05 P 13.18 B 16.80]
t=1854 A1 observe() -> ok [T 19.05 P 13.18 B 16.80]
t=1854 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.04 P 13.17 B 16.80]
t=1855 A1 advance_ticks(ticks=15) -> success [T 18.99 P 13.05 B 16.78]
t=1870 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.98 P 13.04 B 16.77]
t=1871 A1 advance_ticks(ticks=190) -> success [T 18.27 P 11.52 B 16.45]
t=2061 A0 observe() -> ok [T 18.27 P 11.52 B 16.45]
t=2061 A0 advance_ticks(ticks=50) -> pending [T 18.08 P 11.12 B 16.36]
t=2111 A0 advance_ticks(ticks=15) -> success [T 18.03 P 11.00 B 16.33]
t=2126 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.02 P 10.99 B 16.33]
t=2127 A0 advance_ticks(ticks=30) -> success [T 17.91 P 10.75 B 16.28]
t=2157 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.91 P 10.75 B 16.28]
t=2158 A1 observe() -> ok [T 20.91 P 10.75 B 16.28]
t=2158 A0 observe() -> ok [T 20.91 P 10.75 B 16.28]
t=2158 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.90 P 10.74 B 16.28]
t=2159 A1 advance_ticks(ticks=29) -> pending [T 20.80 P 10.51 B 16.23]
t=2188 A1 advance_ticks(ticks=1) -> success [T 20.79 P 10.50 B 16.23]
t=2189 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.79 P 13.49 B 16.22]
t=2190 A0 observe() -> ok [T 20.79 P 13.49 B 16.22]
t=2190 A1 observe() -> ok [T 20.79 P 13.49 B 16.22]
t=2190 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.78 P 13.48 B 16.22]
t=2191 A1 observe() -> ok [T 20.78 P 13.48 B 16.22]
t=2191 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.78 P 13.47 B 16.22]
t=2192 A0 advance_ticks(ticks=200) -> pending [T 20.03 P 11.88 B 15.88]
t=2392 A1 observe() -> ok [T 20.03 P 11.88 B 15.88]
t=2392 A0 observe() -> ok [T 20.03 P 11.88 B 15.88]
t=2392 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.03 P 11.87 B 15.87]
t=2393 A0 observe() -> ok [T 20.03 P 11.87 B 15.87]
t=2393 A1 advance_ticks(ticks=20) -> success [T 19.95 P 11.71 B 15.84]
t=2413 A0 observe() -> ok [T 19.95 P 11.71 B 15.84]
t=2413 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.95 P 11.70 B 15.84]
t=2414 A0 observe() -> ok [T 19.95 P 11.70 B 15.84]
t=2414 A0 advance_ticks(ticks=50) -> success [T 19.76 P 11.30 B 15.75]
t=2464 A0 observe() -> ok [T 19.76 P 11.30 B 15.75]
t=2464 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.76 P 11.29 B 15.75]
t=2465 A0 advance_ticks(ticks=15) -> success [T 19.70 P 11.17 B 15.72]
t=2480 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.70 P 11.16 B 15.72]
t=2481 A1 observe() -> ok [T 19.70 P 11.16 B 15.72]
t=2481 A0 advance_ticks(ticks=120) -> pending [T 19.25 P 10.20 B 15.51]
t=2601 A0 advance_ticks(ticks=150) -> success [T 18.68 P 9.01 B 15.26]
t=2751 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.68 P 9.00 B 15.25]
t=2752 A0 advance_ticks(ticks=30) -> success [T 18.57 P 8.76 B 15.20]
t=2782 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.56 P 8.75 B 15.20]
t=2783 A1 observe() -> ok [T 21.56 P 8.75 B 15.20]
t=2783 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.56 P 8.74 B 15.20]
t=2784 A1 advance_ticks(ticks=30) -> success [T 21.45 P 8.50 B 15.15]
t=2814 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.44 P 11.49 B 15.15]
t=2815 A0 observe() -> ok [T 21.44 P 11.49 B 15.15]
t=2815 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.44 P 11.49 B 15.14]
t=2816 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.44 P 11.48 B 15.14]
t=2817 A0 advance_ticks(ticks=260) -> pending [T 20.46 P 9.40 B 14.69]
t=3077 A0 observe() -> ok [T 20.46 P 9.40 B 14.69]
t=3077 A0 advance_ticks(ticks=10) -> success [T 20.42 P 9.32 B 14.68]
t=3087 A1 observe() -> ok [T 20.42 P 9.32 B 14.68]
t=3087 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.42 P 9.31 B 14.67]
t=3088 A0 advance_ticks(ticks=15) -> success [T 20.36 P 9.19 B 14.65]
t=3103 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.36 P 9.18 B 14.65]
t=3104 A1 observe() -> ok [T 20.36 P 9.18 B 14.65]
t=3104 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 20.36 P 9.18 B 14.65]
t=3105 A1 advance_ticks(ticks=15) -> success [T 20.30 P 9.06 B 14.62]
t=3120 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.30 P 9.05 B 14.62]
t=3121 A0 observe() -> ok [T 20.30 P 9.05 B 14.62]
t=3121 A0 advance_ticks(ticks=100) -> pending [T 19.92 P 8.25 B 14.45]
t=3221 A0 advance_ticks(ticks=100) -> pending [T 19.55 P 7.45 B 14.27]
t=3321 A0 advance_ticks(ticks=60) -> success [T 19.32 P 6.97 B 14.17]
t=3381 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.32 P 6.96 B 14.17]
t=3382 A0 wait_for(max_ticks=100) -> success [T 19.21 P 6.72 B 14.12]
t=3412 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.20 P 6.71 B 14.11]
t=3413 A1 observe() -> ok [T 22.20 P 6.71 B 14.11]
t=3413 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.20 P 6.70 B 14.11]
t=3414 A1 wait_for(max_ticks=100) -> success [T 22.09 P 6.46 B 14.06]
t=3444 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.08 P 6.46 B 16.06]
t=3445 A0 observe() -> ok [T 22.08 P 6.46 B 16.06]
t=3445 A1 observe() -> ok [T 22.08 P 6.46 B 16.06]
t=3445 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.08 P 6.45 B 16.06]
t=3446 A1 observe() -> ok [T 22.08 P 6.45 B 16.06]
t=3446 A0 wait_for(max_ticks=300) -> success [T 21.48 P 5.17 B 15.78]
t=3606 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.47 P 5.16 B 15.78]
t=3607 A1 observe() -> ok [T 21.47 P 5.16 B 15.78]
t=3607 A0 wait_for(max_ticks=100) -> success [T 21.42 P 5.04 B 15.75]
t=3622 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.41 P 5.03 B 15.75]
t=3623 A1 observe() -> ok [T 21.41 P 5.03 B 15.75]
t=3623 A0 wait_for(max_ticks=500) -> success [T 20.81 P 3.75 B 15.48]
t=3783 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.81 P 3.75 B 15.47]
t=3784 A0 wait_for(max_ticks=100) -> success [T 20.70 P 3.51 B 15.42]
t=3814 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.69 P 3.50 B 15.42]
t=3815 A1 observe() -> ok [T 22.69 P 3.50 B 15.42]
t=3815 A0 observe() -> ok [T 22.69 P 3.50 B 15.42]
t=3815 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.69 P 3.49 B 15.42]
t=3816 A1 observe() -> ok [T 22.69 P 3.49 B 15.42]
t=3816 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.69 P 3.48 B 15.42]
t=3817 A0 wait_for(max_ticks=500) -> success [T 22.09 P 2.21 B 15.14]
t=3976 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.09 P 2.20 B 15.14]
t=3977 A0 wait_for(max_ticks=30) -> success [T 22.03 P 2.08 B 15.12]
t=3992 A1 observe() -> ok [T 22.03 P 2.08 B 15.12]
t=3992 A1 wait_for(max_ticks=1000) -> success [T 21.97 P 1.96 B 15.09]
t=4007 A0 observe() -> ok [T 21.97 P 1.96 B 15.09]
t=4007 A1 observe() -> ok [T 21.97 P 1.96 B 15.09]
t=4007 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.97 P 1.96 B 15.09]
t=4008 A0 observe() -> ok [T 21.97 P 1.96 B 15.09]
t=4008 A1 wait_for(max_ticks=20) -> success [T 21.91 P 1.84 B 15.06]
t=4023 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.91 P 1.83 B 15.06]
t=4024 A0 observe() -> ok [T 21.91 P 1.83 B 15.06]
t=4024 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.91 P 1.82 B 15.06]
t=4025 A1 observe() -> ok [T 21.91 P 1.82 B 15.06]
t=4025 A0 observe() -> ok [T 21.91 P 1.82 B 15.06]
t=4025 A0 advance_ticks(ticks=160) -> success [T 21.31 P 0.54 B 14.78]
t=4185 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.30 P 0.53 B 14.78]
t=4186 A0 wait_for(max_ticks=100) -> success [T 21.19 P 0.29 B 14.73]
t=4216 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.19 P 0.28 B 14.73]
t=4217 A1 observe() -> ok [T 23.19 P 0.28 B 14.73]
t=4217 A0 observe() -> ok [T 23.19 P 0.28 B 14.73]
t=4217 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.18 P 0.28 B 14.73]
t=4218 A1 wait_for(max_ticks=1000) -> success [T 23.07 P 0.04 B 14.67]
t=4248 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.07 P 3.03 B 14.67]
t=4249 A0 observe() -> ok [T 23.07 P 3.03 B 14.67]
t=4249 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.06 P 3.02 B 14.67]
t=4250 A1 observe() -> ok [T 23.06 P 3.02 B 14.67]
t=4250 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.06 P 3.01 B 14.67]
t=4251 A1 advance_ticks(ticks=150) -> pending [T 22.50 P 1.81 B 14.41]
t=4401 A1 advance_ticks(ticks=15) -> success [T 22.44 P 1.69 B 14.38]
t=4416 A0 observe() -> ok [T 22.44 P 1.69 B 14.38]
t=4416 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.44 P 1.69 B 14.38]
t=4417 A1 advance_ticks(ticks=15) -> success [T 22.38 P 1.57 B 14.36]
t=4432 A0 observe() -> ok [T 22.38 P 1.57 B 14.36]
t=4432 A1 observe() -> ok [T 22.38 P 1.57 B 14.36]
t=4432 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.38 P 1.56 B 14.35]
t=4433 A0 observe() -> ok [T 22.38 P 1.56 B 14.35]
t=4433 A0 advance_ticks(ticks=80) -> pending [T 22.08 P 0.92 B 14.22]
t=4513 A0 advance_ticks(ticks=5) -> pending [T 22.06 P 0.88 B 14.21]
t=4518 A0 observe() -> ok [T 22.06 P 0.88 B 14.21]
t=4518 A1 observe() -> ok [T 22.06 P 0.88 B 14.21]
t=4518 A0 gather(resource_type=GeothermalOre) -> started [T 22.05 P 0.87 B 14.21]
t=4519 A0 advance_ticks(ticks=14) -> pending [T 22.00 P 0.76 B 14.18]
t=4533 A0 advance_ticks(ticks=1) -> success [T 22.00 P 0.75 B 14.18]
t=4534 A1 observe() -> ok [T 22.00 P 0.75 B 14.18]
t=4534 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.99 P 0.74 B 14.18]
t=4535 A1 observe() -> ok [T 21.99 P 0.74 B 14.18]
t=4535 A1 advance_ticks(ticks=60) -> success [T 21.77 P 0.26 B 14.07]
t=4595 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.77 P 0.25 B 14.07]
t=4596 A1 advance_ticks(ticks=30) -> success [T 21.65 P 0.01 B 14.02]
t=4626 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.65 P 0.01 B 14.02]
t=4627 A0 observe() -> ok [T 23.65 P 0.01 B 14.02]
t=4627 A1 observe() -> ok [T 23.65 P 0.01 B 14.02]
t=4627 A0 advance_ticks(ticks=180) -> success [T 22.97 P 0.00 B 13.71]
t=4807 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.97 P 0.00 B 13.71]
t=4808 A1 observe() -> ok [T 22.97 P 0.00 B 13.71]
t=4808 A0 observe() -> ok [T 22.97 P 0.00 B 13.71]
t=4808 A0 advance_ticks(ticks=60) -> pending [T 22.75 P 0.00 B 13.60]
t=4868 A0 observe() -> ok [T 22.75 P 0.00 B 13.60]
t=4868 A0 advance_ticks(ticks=30) -> pending [T 22.63 P 0.00 B 13.55]
t=4898 A0 advance_ticks(ticks=15) -> pending [T 22.58 P 0.00 B 13.53]
t=4913 A0 advance_ticks(ticks=8) -> pending [T 22.55 P 0.00 B 13.51]
t=4921 A0 advance_ticks(ticks=4) -> pending [T 22.53 P 0.00 B 13.51]
t=4925 A0 advance_ticks(ticks=2) -> success [T 22.52 P 0.00 B 13.50]
t=4927 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.52 P 0.00 B 13.50]
t=4928 A1 observe() -> ok [T 25.52 P 0.00 B 13.50]
t=4928 A0 observe() -> ok [T 25.52 P 0.00 B 13.50]
t=4928 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.52 P 0.00 B 13.50]
t=4929 A0 observe() -> ok [T 25.52 P 0.00 B 13.50]
t=4929 A0 advance_ticks(ticks=180) -> success [T 24.84 P 0.00 B 13.19]
t=5109 A1 observe() -> ok [T 24.84 P 0.00 B 13.19]
t=5109 A1 wait_for(max_ticks=20) -> success [T 24.80 P 0.00 B 13.17]
t=5119 A0 observe() -> ok [T 24.80 P 0.00 B 13.17]
t=5119 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.80 P 0.00 B 13.17]
t=5120 A1 advance_ticks(ticks=15) -> success [T 24.74 P 0.00 B 13.14]
t=5135 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 13.14]
t=5136 A0 observe() -> ok [T 24.74 P 0.00 B 13.14]
t=5136 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 13.14]
t=5137 A1 observe() -> ok [T 24.74 P 0.00 B 13.14]
t=5137 A0 advance_ticks(ticks=150) -> pending [T 24.17 P 0.00 B 12.88]
t=5287 A1 observe() -> ok [T 24.17 P 0.00 B 12.88]
t=5287 A0 advance_ticks(ticks=10) -> success [T 24.14 P 0.00 B 12.86]
t=5297 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.13 P 0.00 B 12.86]
t=5298 A0 wait_for(max_ticks=30) -> success [T 24.08 P 0.00 B 12.84]
t=5313 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.07 P 0.00 B 12.83]
t=5314 A0 wait_for(max_ticks=200) -> success [T 23.47 P 0.00 B 12.56]
t=5474 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.47 P 0.00 B 12.56]
t=5475 A0 wait_for(max_ticks=100) -> pending [T 23.09 P 0.00 B 12.38]
t=5575 A0 advance_ticks(ticks=10) -> pending [T 23.06 P 0.00 B 12.37]
t=5585 A0 advance_ticks(ticks=5) -> pending [T 23.04 P 0.00 B 12.36]
t=5590 A0 advance_ticks(ticks=2) -> pending [T 23.03 P 0.00 B 12.35]
t=5592 A0 advance_ticks(ticks=1) -> success [T 23.03 P 0.00 B 12.35]
t=5593 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.02 P 0.00 B 12.35]
t=5594 A1 observe() -> ok [T 25.02 P 0.00 B 12.35]
t=5594 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.02 P 0.00 B 12.35]
t=5595 A1 wait_for(max_ticks=100) -> finished [T 24.90 P 0.00 B 12.29]
