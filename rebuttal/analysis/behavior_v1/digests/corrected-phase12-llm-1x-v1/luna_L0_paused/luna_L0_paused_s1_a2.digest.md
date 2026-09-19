## H. HEADER
t=0-7016 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s1_a2 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=1
t=0-7016 outcome=loss survival=7016/18000 realized_gap=70.55 cv=1.30 turns: decision=306 dispatch=98 dispatch_all=98 observe=118 clock=90 get_rules=0 no_tool=0 fail=0
t=0-7016 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.475 censored=None infra_excluded=False
t=0-7016 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-7016 digest_version=1.1 est_tokens=10391 compressed=none warnings=1
t=0-7016 WARNING summary survival_ticks=7016 vs trace last tick=7021

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1707 10% T=19.6/100 P=17.5/100 B=19.1/100 I=100.0
t=3481 20% T=23.9/100 P=9.6/100 B=16.0/100 I=100.0
t=5365 30% T=23.9/100 P=1.0/100 B=16.7/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3449 power first < 10% of max (9.79/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5581-6467 power OFFLINE 886t | at onset: 
t=7021-7016 power OFFLINE until death/horizon | at onset: 
t=5581 integrity first < 100 (94.70)
t=7016 integrity floor 0.00
t=7016 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-606 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.7->20.7] | idle 282t in 1 spans (long: t=292-574) | turns: 5 dispatch, 6 observe, 7 clock, 0 fail
t=607-1505 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 572t in 2 spans (long: t=901-1171,t=1203-1505) | turns: 5 dispatch, 3 observe, 6 clock, 0 fail
t=1506-2173 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->20.9] | idle 332t in 2 spans (long: t=1824-2124) | turns: 5 dispatch, 2 observe, 5 clock, 0 fail
t=2174-3110 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 604t in 2 spans (long: t=2473-2774,t=2807-3110) | turns: 5 dispatch, 10 observe, 10 clock, 0 fail
t=3111-3930 A0.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.5->17.5] | idle 501t in 3 spans (long: t=3467-3736) | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=3931-4599 A0.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.1->18.1] | idle 350t in 2 spans (long: t=4217-4534) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=4600-5582 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.6->24.5] | idle 664t in 2 spans (long: t=4886-5155,t=5187-5582) | turns: 5 dispatch, 11 observe, 7 clock, 0 fail
t=5583-6467 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.5->25.5] | idle 537t in 3 spans (long: t=5868-6137) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=6468-7021 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 91t in 2 spans | turns: 3 dispatch, 4 observe, 3 clock, 0 fail
t=0-7016 A0 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'thermal': 7, 'biofilter': 2} mean_cycle=779t idle=3933t (56.1% of survival; threshold 25t of loop 500t) turns={'observe': 60, 'move_to': 18, 'advance_ticks': 41, 'gather': 9, 'process': 8, 'wait_for': 10, 'deposit': 8}
t=3-607 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.8->24.8] | idle 350t in 2 spans (long: t=225-492) | turns: 5 dispatch, 9 observe, 2 clock, 0 fail
t=608-1506 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.4->19.4] | idle 572t in 2 spans (long: t=900-1203,t=1204-1473) | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=1507-2473 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.9->15.9] | idle 710t in 2 spans (long: t=1697-2156,t=2173-2424) | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=2474-3111 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.3->23.3] | idle 302t in 2 spans (long: t=2808-3078) | turns: 5 dispatch, 9 observe, 2 clock, 0 fail
t=3112-3768 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.0->23.9] | idle 447t in 2 spans (long: t=3481-3768) | turns: 5 dispatch, 2 observe, 4 clock, 0 fail
t=3769-4201 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.5->23.5] | idle 223t in 2 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=4202-4598 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.8->23.8] | idle 182t in 1 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=4599-5187 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 338t in 2 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=5188-5868 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.1->25.1] | idle 471t in 3 spans (long: t=5582-5868) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=5869-6468 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 329t in 3 spans | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=6469-7021 A1.C11 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.3->25.3] | idle 166t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=0-7016 A1 SUMMARY cycles=11 slots/trip={1: 11} lane_mix={'power': 4, 'biofilter': 1, 'thermal': 6} mean_cycle=637t idle=4090t (58.3% of survival; threshold 25t of loop 500t) turns={'observe': 58, 'move_to': 22, 'advance_ticks': 26, 'gather': 11, 'process': 11, 'deposit': 11, 'wait_for': 13}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 95/98 dispatch turns (basis action already ended: 57; arrival bets while basis showed en route: 38; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 request_retries=2 on observe
t=1 E.3 conversation_reset (not tied to a compaction row)
t=3 E.4 conversation_reset (not tied to a compaction row)
t=193 E.5 conversation_reset (not tied to a compaction row)
t=194 E.6 conversation_reset (not tied to a compaction row)
t=224 E.7 conversation_reset (not tied to a compaction row)
t=225 E.8 conversation_reset (not tied to a compaction row)
t=275 E.9 conversation_reset (not tied to a compaction row)
t=276 E.10 conversation_reset (not tied to a compaction row)
t=291 E.11 conversation_reset (not tied to a compaction row)
t=292 E.12 conversation_reset (not tied to a compaction row)
t=492 E.13 conversation_reset (not tied to a compaction row)
t=523 E.14 conversation_reset (not tied to a compaction row)
t=524 E.15 conversation_reset (not tied to a compaction row)
t=574 E.16 conversation_reset (not tied to a compaction row)
t=575 E.17 conversation_reset (not tied to a compaction row)
t=605 E.18 conversation_reset (not tied to a compaction row)
t=606 E.19 conversation_reset (not tied to a compaction row)
t=607 E.20 conversation_reset (not tied to a compaction row)
t=608 E.21 conversation_reset (not tied to a compaction row)
t=883 E.22 conversation_reset (not tied to a compaction row)
t=884 E.23 conversation_reset (not tied to a compaction row)
t=885 E.24 conversation_reset (not tied to a compaction row)
t=901 E.25 conversation_reset (not tied to a compaction row)
t=1071 E.26 conversation_reset (not tied to a compaction row)
t=1171 E.27 conversation_reset (not tied to a compaction row)
t=1171 E.28 request_retries=1 on process
t=1172 E.29 request_retries=2 on advance_ticks
t=1172 E.30 conversation_reset (not tied to a compaction row)
t=1203 E.31 conversation_reset (not tied to a compaction row)
t=1204 E.32 conversation_reset (not tied to a compaction row)
t=1473 E.33 conversation_reset (not tied to a compaction row)
t=1504 E.34 conversation_reset (not tied to a compaction row)
t=1505 E.35 conversation_reset (not tied to a compaction row)
t=1506 E.36 conversation_reset (not tied to a compaction row)
t=1507 E.37 conversation_reset (not tied to a compaction row)
t=1807 E.38 conversation_reset (not tied to a compaction row)
t=1808 E.39 conversation_reset (not tied to a compaction row)
t=1824 E.40 conversation_reset (not tied to a compaction row)
t=2125 E.41 conversation_reset (not tied to a compaction row)
t=2156 E.42 conversation_reset (not tied to a compaction row)
t=2157 E.43 conversation_reset (not tied to a compaction row)
t=2173 E.44 conversation_reset (not tied to a compaction row)
t=2174 E.45 conversation_reset (not tied to a compaction row)
t=2274 E.46 conversation_reset (not tied to a compaction row)
t=2424 E.47 conversation_reset (not tied to a compaction row)
t=2425 E.48 conversation_reset (not tied to a compaction row)
t=2456 E.49 conversation_reset (not tied to a compaction row)
t=2457 E.50 conversation_reset (not tied to a compaction row)
t=2472 E.51 conversation_reset (not tied to a compaction row)
t=2473 E.52 conversation_reset (not tied to a compaction row)
t=2474 E.53 conversation_reset (not tied to a compaction row)
t=2674 E.54 conversation_reset (not tied to a compaction row)
t=2774 E.55 conversation_reset (not tied to a compaction row)
t=2775 E.56 conversation_reset (not tied to a compaction row)
t=2775 E.57 conversation_reset (not tied to a compaction row)
t=2776 E.58 conversation_reset (not tied to a compaction row)
t=2791 E.59 conversation_reset (not tied to a compaction row)
t=2807 E.60 conversation_reset (not tied to a compaction row)
t=2808 E.61 conversation_reset (not tied to a compaction row)
t=3068 E.62 conversation_reset (not tied to a compaction row)
t=3078 E.63 conversation_reset (not tied to a compaction row)
t=3079 E.64 conversation_reset (not tied to a compaction row)
t=3108 E.65 conversation_reset (not tied to a compaction row)
t=3110 E.66 conversation_reset (not tied to a compaction row)
t=3110 E.67 conversation_reset (not tied to a compaction row)
t=3111 E.68 conversation_reset (not tied to a compaction row)
t=3112 E.69 conversation_reset (not tied to a compaction row)
t=3273 E.70 conversation_reset (not tied to a compaction row)
t=3288 E.71 conversation_reset (not tied to a compaction row)
t=3289 E.72 conversation_reset (not tied to a compaction row)
t=3449 E.73 conversation_reset (not tied to a compaction row)
t=3450 E.74 conversation_reset (not tied to a compaction row)
t=3451 E.75 conversation_reset (not tied to a compaction row)
t=3467 E.76 conversation_reset (not tied to a compaction row)
t=3480 E.77 conversation_reset (not tied to a compaction row)
t=3481 E.78 conversation_reset (not tied to a compaction row)
t=3737 E.79 conversation_reset (not tied to a compaction row)
t=3768 E.80 conversation_reset (not tied to a compaction row)
t=3769 E.81 conversation_reset (not tied to a compaction row)
t=3769 E.82 conversation_reset (not tied to a compaction row)
t=3929 E.83 conversation_reset (not tied to a compaction row)
t=3930 E.84 conversation_reset (not tied to a compaction row)
t=3931 E.85 conversation_reset (not tied to a compaction row)
t=3946 E.86 conversation_reset (not tied to a compaction row)
t=4107 E.87 conversation_reset (not tied to a compaction row)
t=4137 E.88 conversation_reset (not tied to a compaction row)
t=4138 E.89 conversation_reset (not tied to a compaction row)
t=4198 E.90 conversation_reset (not tied to a compaction row)
t=4200 E.91 conversation_reset (not tied to a compaction row)
t=4201 E.92 conversation_reset (not tied to a compaction row)
t=4202 E.93 conversation_reset (not tied to a compaction row)
t=4217 E.94 conversation_reset (not tied to a compaction row)
t=4367 E.95 conversation_reset (not tied to a compaction row)
t=4368 E.96 conversation_reset (not tied to a compaction row)
t=4383 E.97 conversation_reset (not tied to a compaction row)
t=4384 E.98 conversation_reset (not tied to a compaction row)
t=4534 E.99 conversation_reset (not tied to a compaction row)
t=4565 E.100 conversation_reset (not tied to a compaction row)
t=4566 E.101 conversation_reset (not tied to a compaction row)
t=4567 E.102 conversation_reset (not tied to a compaction row)
t=4597 E.103 conversation_reset (not tied to a compaction row)
t=4598 E.104 conversation_reset (not tied to a compaction row)
t=4599 E.105 conversation_reset (not tied to a compaction row)
t=4600 E.106 conversation_reset (not tied to a compaction row)
t=4780 E.107 conversation_reset (not tied to a compaction row)
t=4800 E.108 conversation_reset (not tied to a compaction row)
t=4801 E.109 conversation_reset (not tied to a compaction row)
t=4817 E.110 conversation_reset (not tied to a compaction row)
t=4869 E.111 conversation_reset (not tied to a compaction row)
t=4870 E.112 request_retries=1 on wait_for
t=4870 E.113 conversation_reset (not tied to a compaction row)
t=4886 E.114 request_retries=1 on observe
t=4886 E.115 conversation_reset (not tied to a compaction row)
t=4886 E.116 request_retries=2 on advance_ticks
t=5006 E.117 request_retries=2 on process
t=5006 E.118 conversation_reset (not tied to a compaction row)
t=5037 E.119 conversation_reset (not tied to a compaction row)
t=5038 E.120 conversation_reset (not tied to a compaction row)
t=5155 E.121 conversation_reset (not tied to a compaction row)
t=5186 E.122 conversation_reset (not tied to a compaction row)
t=5187 E.123 conversation_reset (not tied to a compaction row)
t=5188 E.124 conversation_reset (not tied to a compaction row)
t=5338 E.125 conversation_reset (not tied to a compaction row)
t=5348 E.126 conversation_reset (not tied to a compaction row)
t=5349 E.127 conversation_reset (not tied to a compaction row)
t=5364 E.128 conversation_reset (not tied to a compaction row)
t=5365 E.129 conversation_reset (not tied to a compaction row)
t=5525 E.130 conversation_reset (not tied to a compaction row)
t=5581-5582 E.131 integrity 100.0->94.6 over 2 steps (declining)
t=5581 E.132 power OFFLINE (buffer 0.00) | agents: 
t=5581 E.133 conversation_reset (not tied to a compaction row)
t=5582 E.134 conversation_reset (not tied to a compaction row)
t=5583-5851 E.135 integrity 94.6->67.7 over 2 steps (declining)
t=5583 E.136 conversation_reset (not tied to a compaction row)
t=5851 E.137 conversation_reset (not tied to a compaction row)
t=5852-5868 E.138 integrity 67.7->66.0 over 3 steps (declining)
t=5852 E.139 conversation_reset (not tied to a compaction row)
t=5868 E.140 conversation_reset (not tied to a compaction row)
t=5869 E.141 integrity 66.0->65.9 over 1 steps (declining)
t=5869 E.142 conversation_reset (not tied to a compaction row)
t=6137-6138 E.143 integrity 65.9->39.0 over 2 steps (declining)
t=6137 E.144 conversation_reset (not tied to a compaction row)
t=6138 E.145 conversation_reset (not tied to a compaction row)
t=6138 E.146 conversation_reset (not tied to a compaction row)
t=6139-6155 E.147 integrity 39.0->37.3 over 3 steps (declining)
t=6154 E.148 conversation_reset (not tied to a compaction row)
t=6155 E.149 conversation_reset (not tied to a compaction row)
t=6255-6261 E.150 integrity 37.3->26.7 over 3 steps (declining)
t=6260 E.151 conversation_reset (not tied to a compaction row)
t=6261 E.152 conversation_reset (not tied to a compaction row)
t=6345-6466 E.153 integrity 26.7->6.2 over 6 steps (declining)
t=6345 E.154 conversation_reset (not tied to a compaction row)
t=6446 E.155 conversation_reset (not tied to a compaction row)
t=6461 E.156 conversation_reset (not tied to a compaction row)
t=6467 E.157 power back ONLINE (offline since t=5581)
t=6467 E.158 conversation_reset (not tied to a compaction row)
t=6468 E.159 conversation_reset (not tied to a compaction row)
t=6469 E.160 conversation_reset (not tied to a compaction row)
t=6629 E.161 conversation_reset (not tied to a compaction row)
t=6630 E.162 conversation_reset (not tied to a compaction row)
t=6646 E.163 conversation_reset (not tied to a compaction row)
t=6796 E.164 conversation_reset (not tied to a compaction row)
t=6797 E.165 conversation_reset (not tied to a compaction row)
t=6812 E.166 conversation_reset (not tied to a compaction row)
t=6842 E.167 conversation_reset (not tied to a compaction row)
t=6843 E.168 conversation_reset (not tied to a compaction row)
t=6844 E.169 conversation_reset (not tied to a compaction row)
t=6845 E.170 conversation_reset (not tied to a compaction row)
t=7021 E.171 integrity 6.2->0.0 over 1 steps (declining)
t=7021 E.172 power OFFLINE (buffer 0.00) | agents: 
t=7021 E.173 terminal_state -> terminal_loss
t=6646-7016 TERMINAL SEGMENT (last 15 decision turns):
t=6646 A0 advance_ticks(ticks=150) -> success [T 23.52 P 0.97 B 14.28]
t=6796 A0 observe() -> ok [T 23.52 P 0.97 B 14.28]
t=6796 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.51 P 0.96 B 14.28]
t=6797 A0 advance_ticks(ticks=15) -> success [T 23.46 P 0.87 B 14.25]
t=6812 A1 observe() -> ok [T 23.46 P 0.87 B 14.25]
t=6812 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.45 P 0.87 B 14.25]
t=6813 A0 advance_ticks(ticks=29) -> success [T 23.34 P 0.69 B 14.20]
t=6842 A1 observe() -> ok [T 23.34 P 0.69 B 14.20]
t=6842 A1 advance_ticks(ticks=1) -> success [T 23.34 P 0.68 B 14.20]
t=6843 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.34 P 0.68 B 14.20]
t=6844 A0 observe() -> ok [T 25.34 P 0.68 B 14.20]
t=6844 A1 observe() -> ok [T 25.34 P 0.68 B 14.20]
t=6844 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.33 P 0.67 B 14.20]
t=6845 A1 observe() -> ok [T 25.33 P 0.67 B 14.20]
t=6845 A1 advance_ticks(ticks=200) -> finished [T 24.67 P 0.00 B 13.89]
t=6345-7016 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=6345 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.20 P 0.00 B 15.06]
t=6466 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.75 P 2.99 B 14.85]
t=6467 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.75 P 2.99 B 14.85]
t=6468 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.74 P 2.98 B 14.84]
t=6629 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.14 P 1.99 B 14.57]
t=6645 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.08 P 1.89 B 14.54]
t=6796 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.51 P 0.96 B 14.28]
t=6812 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.45 P 0.87 B 14.25]
t=6843 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.34 P 0.68 B 14.20]
t=6844 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.33 P 0.67 B 14.20]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=22 observe=27 wait_for=2 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:11
t=1800-3600 dispatch=26 observe=32 wait_for=3 advance_ticks=20 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:14
t=3600-5400 dispatch=30 observe=37 wait_for=11 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:18
t=5400-7200 dispatch=20 observe=22 wait_for=7 advance_ticks=13 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:12
t=2775 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 advance_ticks(ticks=190) -> success [T 19.28 P 23.81 B 19.67]
t=193 A1 observe() -> ok [T 19.28 P 23.81 B 19.67]
t=193 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.27 P 23.81 B 19.67]
t=194 A0 observe() -> ok [T 19.27 P 23.81 B 19.67]
t=194 A0 advance_ticks(ticks=30) -> pending [T 19.16 P 23.62 B 19.61]
t=224 A1 observe() -> ok [T 19.16 P 23.62 B 19.61]
t=224 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.16 P 23.62 B 19.61]
t=225 A0 observe() -> ok [T 19.16 P 23.62 B 19.61]
t=225 A0 advance_ticks(ticks=30) -> pending [T 19.04 P 23.43 B 19.56]
t=255 A0 advance_ticks(ticks=20) -> success [T 18.97 P 23.31 B 19.53]
t=275 A0 observe() -> ok [T 18.97 P 23.31 B 19.53]
t=275 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.97 P 23.30 B 19.52]
t=276 A1 observe() -> ok [T 18.97 P 23.30 B 19.52]
t=276 A0 advance_ticks(ticks=15) -> success [T 18.91 P 23.21 B 19.50]
t=291 A1 observe() -> ok [T 18.91 P 23.21 B 19.50]
t=291 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 23.20 B 19.50]
t=292 A0 advance_ticks(ticks=200) -> pending [T 18.16 P 21.97 B 19.15]
t=492 A1 observe() -> ok [T 18.16 P 21.97 B 19.15]
t=492 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.15 P 21.97 B 19.15]
t=493 A1 advance_ticks(ticks=30) -> success [T 18.04 P 21.78 B 19.10]
t=523 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.04 P 24.78 B 19.10]
t=524 A0 observe() -> ok [T 18.04 P 24.78 B 19.10]
t=524 A1 observe() -> ok [T 18.04 P 24.78 B 19.10]
t=524 A0 advance_ticks(ticks=50) -> success [T 17.85 P 24.47 B 19.01]
t=574 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.84 P 24.46 B 19.01]
t=575 A1 observe() -> ok [T 17.84 P 24.46 B 19.01]
t=575 A0 observe() -> ok [T 17.84 P 24.46 B 19.01]
t=575 A0 wait_for(max_ticks=40) -> success [T 17.73 P 24.28 B 18.96]
t=605 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.73 P 24.27 B 18.96]
t=606 A1 observe() -> ok [T 20.73 P 24.27 B 18.96]
t=606 A0 observe() -> ok [T 20.73 P 24.27 B 18.96]
t=606 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.72 P 24.27 B 18.95]
t=607 A1 observe() -> ok [T 20.72 P 24.27 B 18.95]
t=607 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.72 P 24.26 B 18.95]
t=608 A0 advance_ticks(ticks=250) -> pending [T 19.78 P 22.72 B 18.52]
t=858 A0 advance_ticks(ticks=25) -> success [T 19.69 P 22.57 B 18.48]
t=883 A1 observe() -> ok [T 19.69 P 22.57 B 18.48]
t=883 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.69 P 22.56 B 18.48]
t=884 A1 observe() -> ok [T 19.69 P 22.56 B 18.48]
t=884 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.68 P 22.56 B 18.47]
t=885 A0 advance_ticks(ticks=15) -> success [T 19.63 P 22.47 B 18.45]
t=900 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.62 P 22.46 B 18.45]
t=901 A0 advance_ticks(ticks=170) -> pending [T 18.98 P 21.41 B 18.15]
t=1071 A1 observe() -> ok [T 18.98 P 21.41 B 18.15]
t=1071 A0 observe() -> ok [T 18.98 P 21.41 B 18.15]
t=1071 A0 advance_ticks(ticks=100) -> success [T 18.61 P 20.80 B 17.98]
t=1171 A1 observe() -> ok [T 18.61 P 20.80 B 17.98]
t=1171 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.61 P 20.79 B 17.98]
t=1172 A0 advance_ticks(ticks=30) -> success [T 18.49 P 20.61 B 17.93]
t=1202 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.49 P 20.60 B 17.93]
t=1203 A1 observe() -> ok [T 21.49 P 20.60 B 17.93]
t=1203 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.49 P 20.60 B 17.92]
t=1204 A0 observe() -> ok [T 21.49 P 20.60 B 17.92]
t=1204 A1 wait_for(max_ticks=400) -> success [T 20.48 P 18.94 B 17.46]
t=1473 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.47 P 18.94 B 17.46]
t=1474 A1 advance_ticks(ticks=30) -> success [T 20.36 P 18.75 B 17.41]
t=1504 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.36 P 18.75 B 19.41]
t=1505 A0 observe() -> ok [T 20.36 P 18.75 B 19.41]
t=1505 A1 observe() -> ok [T 20.36 P 18.75 B 19.41]
t=1505 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.35 P 18.74 B 19.40]
t=1506 A1 observe() -> ok [T 20.35 P 18.74 B 19.40]
t=1506 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.35 P 18.73 B 19.40]
t=1507 A0 advance_ticks(ticks=200) -> pending [T 19.60 P 17.50 B 19.06]
t=1707 A0 advance_ticks(ticks=100) -> success [T 19.22 P 16.89 B 18.88]
t=1807 A0 observe() -> ok [T 19.22 P 16.89 B 18.88]
t=1807 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.22 P 16.88 B 18.88]
t=1808 A0 advance_ticks(ticks=15) -> success [T 19.16 P 16.79 B 18.86]
t=1823 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.16 P 16.78 B 18.85]
t=1824 A0 advance_ticks(ticks=300) -> success [T 18.04 P 14.94 B 18.34]
t=2124 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.03 P 14.93 B 18.34]
t=2125 A0 advance_ticks(ticks=30) -> success [T 17.92 P 14.75 B 18.28]
t=2155 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.92 P 14.74 B 18.28]
t=2156 A1 observe() -> ok [T 20.92 P 14.74 B 18.28]
t=2156 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.91 P 14.74 B 18.28]
t=2157 A1 advance_ticks(ticks=15) -> success [T 20.86 P 14.64 B 18.25]
t=2172 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.85 P 14.64 B 18.25]
t=2173 A0 observe() -> ok [T 20.85 P 14.64 B 18.25]
t=2173 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.85 P 14.63 B 18.25]
t=2174 A0 advance_ticks(ticks=100) -> pending [T 20.47 P 14.02 B 18.08]
t=2274 A1 observe() -> ok [T 20.47 P 14.02 B 18.08]
t=2274 A0 observe() -> ok [T 20.47 P 14.02 B 18.08]
t=2274 A0 advance_ticks(ticks=150) -> pending [T 19.91 P 13.09 B 17.82]
t=2424 A1 observe() -> ok [T 19.91 P 13.09 B 17.82]
t=2424 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.91 P 13.09 B 17.82]
t=2425 A1 advance_ticks(ticks=30) -> success [T 19.79 P 12.90 B 17.77]
t=2455 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.79 P 15.90 B 17.77]
t=2456 A0 observe() -> ok [T 19.79 P 15.90 B 17.77]
t=2456 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.79 P 15.89 B 17.76]
t=2457 A0 advance_ticks(ticks=14) -> pending [T 19.73 P 15.80 B 17.74]
t=2471 A0 advance_ticks(ticks=1) -> success [T 19.73 P 15.80 B 17.74]
t=2472 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.73 P 15.79 B 17.74]
t=2473 A1 observe() -> ok [T 19.73 P 15.79 B 17.74]
t=2473 A0 observe() -> ok [T 19.73 P 15.79 B 17.74]
t=2473 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.72 P 15.79 B 17.73]
t=2474 A1 advance_ticks(ticks=200) -> pending [T 18.97 P 14.56 B 17.39]
t=2674 A0 observe() -> ok [T 18.97 P 14.56 B 17.39]
t=2674 A1 observe() -> ok [T 18.97 P 14.56 B 17.39]
t=2674 A0 advance_ticks(ticks=100) -> success [T 18.60 P 13.94 B 17.22]
t=2774 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.59 P 13.93 B 17.22]
t=2775 A1 observe() -> ok [T 18.59 P 13.93 B 17.22]
t=2775 A0 observe() -> ok [T 18.59 P 13.93 B 17.22]
t=2775 A1 observe() -> ok [T 18.59 P 13.93 B 17.22]
t=2775 A0 observe() -> ok [T 18.59 P 13.93 B 17.22]
t=2775 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.59 P 13.93 B 17.21]
t=2776 A0 observe() -> ok [T 18.59 P 13.93 B 17.21]
t=2776 A0 advance_ticks(ticks=15) -> pending [T 18.53 P 13.84 B 17.19]
t=2791 A0 advance_ticks(ticks=15) -> success [T 18.48 P 13.74 B 17.16]
t=2806 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.47 P 13.74 B 17.16]
t=2807 A1 observe() -> ok [T 21.47 P 13.74 B 17.16]
t=2807 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.47 P 13.73 B 17.16]
t=2808 A0 observe() -> ok [T 21.47 P 13.73 B 17.16]
t=2808 A0 advance_ticks(ticks=260) -> success [T 20.50 P 12.13 B 16.71]
t=3068 A1 observe() -> ok [T 20.50 P 12.13 B 16.71]
t=3068 A0 advance_ticks(ticks=10) -> success [T 20.46 P 12.07 B 16.69]
t=3078 A1 observe() -> ok [T 20.46 P 12.07 B 16.69]
t=3078 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.45 P 12.07 B 16.69]
t=3079 A0 advance_ticks(ticks=29) -> success [T 20.35 P 11.89 B 16.64]
t=3108 A1 observe() -> ok [T 20.35 P 11.89 B 16.64]
t=3108 A1 advance_ticks(ticks=1) -> success [T 20.34 P 11.88 B 16.64]
t=3109 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.34 P 11.87 B 16.64]
t=3110 A0 observe() -> ok [T 23.34 P 11.87 B 16.64]
t=3110 A1 observe() -> ok [T 23.34 P 11.87 B 16.64]
t=3110 A0 observe() -> ok [T 23.34 P 11.87 B 16.64]
t=3110 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.33 P 11.87 B 16.64]
t=3111 A1 observe() -> ok [T 23.33 P 11.87 B 16.64]
t=3111 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.33 P 11.86 B 16.63]
t=3112 A1 advance_ticks(ticks=160) -> success [T 22.73 P 10.88 B 16.36]
t=3272 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.73 P 10.87 B 16.36]
t=3273 A0 observe() -> ok [T 22.73 P 10.87 B 16.36]
t=3273 A1 advance_ticks(ticks=15) -> success [T 22.67 P 10.78 B 16.33]
t=3288 A0 observe() -> ok [T 22.67 P 10.78 B 16.33]
t=3288 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.67 P 10.77 B 16.33]
t=3289 A0 observe() -> ok [T 22.67 P 10.77 B 16.33]
t=3289 A1 wait_for(max_ticks=300) -> success [T 22.07 P 9.79 B 16.05]
t=3449 A0 observe() -> ok [T 22.07 P 9.79 B 16.05]
t=3449 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.06 P 9.78 B 16.05]
t=3450 A0 observe() -> ok [T 22.06 P 9.78 B 16.05]
t=3450 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.06 P 9.78 B 16.05]
t=3451 A0 wait_for(max_ticks=30) -> success [T 22.00 P 9.69 B 16.02]
t=3466 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.00 P 9.68 B 16.02]
t=3467 A1 observe() -> ok [T 22.00 P 9.68 B 16.02]
t=3467 A1 advance_ticks(ticks=13) -> success [T 21.95 P 9.60 B 16.00]
t=3480 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.95 P 9.59 B 16.00]
t=3481 A0 observe() -> ok [T 23.95 P 9.59 B 16.00]
t=3481 A0 wait_for(max_ticks=500) -> success [T 22.99 P 8.02 B 15.56]
t=3736 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.99 P 8.02 B 15.56]
t=3737 A0 advance_ticks(ticks=30) -> success [T 22.87 P 7.83 B 15.50]
t=3767 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.87 P 7.83 B 17.50]
t=3768 A1 observe() -> ok [T 22.87 P 7.83 B 17.50]
t=3768 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.87 P 7.82 B 17.50]
t=3769 A0 observe() -> ok [T 22.87 P 7.82 B 17.50]
t=3769 A1 observe() -> ok [T 22.87 P 7.82 B 17.50]
t=3769 A0 observe() -> ok [T 22.87 P 7.82 B 17.50]
t=3769 A1 advance_ticks(ticks=160) -> success [T 22.27 P 6.84 B 17.23]
t=3929 A1 observe() -> ok [T 22.27 P 6.84 B 17.23]
t=3929 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.26 P 6.83 B 17.22]
t=3930 A0 observe() -> ok [T 22.26 P 6.83 B 17.22]
t=3930 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.26 P 6.83 B 17.22]
t=3931 A1 wait_for(max_ticks=1000) -> success [T 22.21 P 6.74 B 17.20]
t=3945 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.20 P 6.73 B 17.20]
t=3946 A1 wait_for(max_ticks=500) -> success [T 21.60 P 5.75 B 16.92]
t=4106 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.60 P 5.74 B 16.92]
t=4107 A0 observe() -> ok [T 21.60 P 5.74 B 16.92]
t=4107 A1 wait_for(max_ticks=100) -> success [T 21.49 P 5.56 B 16.87]
t=4137 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.48 P 5.55 B 16.86]
t=4138 A0 observe() -> ok [T 23.48 P 5.55 B 16.86]
t=4138 A1 observe() -> ok [T 23.48 P 5.55 B 16.86]
t=4138 A0 advance_ticks(ticks=60) -> pending [T 23.26 P 5.18 B 16.76]
t=4198 A1 observe() -> ok [T 23.26 P 5.18 B 16.76]
t=4198 A0 advance_ticks(ticks=2) -> success [T 23.25 P 5.17 B 16.76]
t=4200 A1 observe() -> ok [T 23.25 P 5.17 B 16.76]
t=4200 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 23.25 P 5.16 B 16.76]
t=4201 A1 observe() -> ok [T 23.25 P 5.16 B 16.76]
t=4201 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.24 P 5.16 B 16.75]
t=4202 A0 advance_ticks(ticks=14) -> success [T 23.19 P 5.07 B 16.73]
t=4216 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.19 P 5.07 B 16.73]
t=4217 A1 observe() -> ok [T 23.19 P 5.07 B 16.73]
t=4217 A1 advance_ticks(ticks=150) -> success [T 22.62 P 4.14 B 16.47]
t=4367 A0 observe() -> ok [T 22.62 P 4.14 B 16.47]
t=4367 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.62 P 4.14 B 16.47]
t=4368 A1 advance_ticks(ticks=14) -> pending [T 22.57 P 4.05 B 16.44]
t=4382 A1 advance_ticks(ticks=1) -> success [T 22.56 P 4.05 B 16.44]
t=4383 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.56 P 4.04 B 16.44]
t=4384 A0 observe() -> ok [T 22.56 P 4.04 B 16.44]
t=4384 A1 observe() -> ok [T 22.56 P 4.04 B 16.44]
t=4384 A0 advance_ticks(ticks=150) -> success [T 22.00 P 3.12 B 16.18]
t=4534 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.99 P 3.11 B 16.18]
t=4535 A0 advance_ticks(ticks=30) -> success [T 21.88 P 2.93 B 16.13]
t=4565 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.88 P 2.92 B 18.13]
t=4566 A1 observe() -> ok [T 21.88 P 2.92 B 18.13]
t=4566 A0 observe() -> ok [T 21.88 P 2.92 B 18.13]
t=4566 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.87 P 2.91 B 18.13]
t=4567 A0 observe() -> ok [T 21.87 P 2.91 B 18.13]
t=4567 A1 advance_ticks(ticks=30) -> success [T 21.76 P 2.73 B 18.07]
t=4597 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.76 P 2.72 B 18.07]
t=4598 A0 observe() -> ok [T 23.76 P 2.72 B 18.07]
t=4598 A1 observe() -> ok [T 23.76 P 2.72 B 18.07]
t=4598 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.75 P 2.72 B 18.07]
t=4599 A0 observe() -> ok [T 23.75 P 2.72 B 18.07]
t=4599 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.75 P 2.71 B 18.07]
t=4600 A0 advance_ticks(ticks=180) -> pending [T 23.08 P 1.60 B 17.76]
t=4780 A1 observe() -> ok [T 23.08 P 1.60 B 17.76]
t=4780 A1 advance_ticks(ticks=20) -> success [T 23.00 P 1.48 B 17.72]
t=4800 A0 observe() -> ok [T 23.00 P 1.48 B 17.72]
t=4800 A1 observe() -> ok [T 23.00 P 1.48 B 17.72]
t=4800 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.00 P 1.47 B 17.72]
t=4801 A1 wait_for(max_ticks=30) -> success [T 22.94 P 1.38 B 17.70]
t=4816 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.94 P 1.38 B 17.69]
t=4817 A0 observe() -> ok [T 22.94 P 1.38 B 17.69]
t=4817 A0 wait_for(max_ticks=400) -> success [T 22.74 P 1.06 B 17.60]
t=4869 A0 observe() -> ok [T 22.74 P 1.06 B 17.60]
t=4869 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.74 P 1.05 B 17.60]
t=4870 A0 wait_for(max_ticks=30) -> success [T 22.68 P 0.96 B 17.58]
t=4885 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.68 P 0.95 B 17.58]
t=4886 A1 observe() -> ok [T 22.68 P 0.95 B 17.58]
t=4886 A1 advance_ticks(ticks=120) -> pending [T 22.23 P 0.21 B 17.37]
t=5006 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.22 P 0.21 B 17.37]
t=5007 A1 wait_for(max_ticks=100) -> success [T 22.11 P 0.02 B 17.31]
t=5037 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.11 P 3.02 B 17.31]
t=5038 A0 observe() -> ok [T 22.11 P 3.02 B 17.31]
t=5038 A0 advance_ticks(ticks=100) -> pending [T 21.73 P 2.40 B 17.14]
t=5138 A0 wait_for(max_ticks=100) -> success [T 21.67 P 2.30 B 17.11]
t=5155 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.67 P 2.29 B 17.11]
t=5156 A0 wait_for(max_ticks=100) -> success [T 21.55 P 2.11 B 17.06]
t=5186 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.55 P 2.10 B 17.06]
t=5187 A1 observe() -> ok [T 24.55 P 2.10 B 17.06]
t=5187 A0 observe() -> ok [T 24.55 P 2.10 B 17.06]
t=5187 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.55 P 2.09 B 17.05]
t=5188 A0 observe() -> ok [T 24.55 P 2.09 B 17.05]
t=5188 A0 advance_ticks(ticks=150) -> success [T 23.98 P 1.17 B 16.80]
t=5338 A1 observe() -> ok [T 23.98 P 1.17 B 16.80]
t=5338 A1 advance_ticks(ticks=10) -> success [T 23.95 P 1.11 B 16.78]
t=5348 A0 observe() -> ok [T 23.95 P 1.11 B 16.78]
t=5348 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.94 P 1.10 B 16.78]
t=5349 A0 observe() -> ok [T 23.94 P 1.10 B 16.78]
t=5349 A1 wait_for(max_ticks=30) -> success [T 23.89 P 1.01 B 16.75]
t=5364 A0 observe() -> ok [T 23.89 P 1.01 B 16.75]
t=5364 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.88 P 1.01 B 16.75]
t=5365 A0 observe() -> ok [T 23.88 P 1.01 B 16.75]
t=5365 A1 wait_for(max_ticks=500) -> success [T 23.28 P 0.02 B 16.47]
t=5525 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.28 P 0.02 B 16.47]
t=5526 A1 wait_for(max_ticks=100) -> success [T 23.07 P 0.00 B 16.38]
t=5581 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.07 P 0.00 B 16.38]
t=5582 A0 observe() -> ok [T 25.07 P 0.00 B 16.38]
t=5582 A1 observe() -> ok [T 25.07 P 0.00 B 16.38]
t=5582 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.06 P 0.00 B 16.37]
t=5583 A0 advance_ticks(ticks=268) -> pending [T 24.06 P 0.00 B 15.91]
t=5851 A0 observe() -> ok [T 24.06 P 0.00 B 15.91]
t=5851 A1 observe() -> ok [T 24.06 P 0.00 B 15.91]
t=5851 A0 gather(resource_type=GeothermalOre) -> started [T 24.06 P 0.00 B 15.91]
t=5852 A0 wait_for(max_ticks=30) -> success [T 24.00 P 0.00 B 15.88]
t=5867 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.00 P 0.00 B 15.88]
t=5868 A1 observe() -> ok [T 24.00 P 0.00 B 15.88]
t=5868 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.99 P 0.00 B 15.88]
t=5869 A0 observe() -> ok [T 23.99 P 0.00 B 15.88]
t=5869 A0 wait_for(max_ticks=400) -> success [T 22.99 P 0.00 B 15.42]
t=6137 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.98 P 0.00 B 15.42]
t=6138 A1 observe() -> ok [T 22.98 P 0.00 B 15.42]
t=6138 A0 observe() -> ok [T 22.98 P 0.00 B 15.42]
t=6138 A1 observe() -> ok [T 22.98 P 0.00 B 15.42]
t=6138 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.98 P 0.00 B 15.41]
t=6139 A1 wait_for(max_ticks=30) -> success [T 22.92 P 0.00 B 15.39]
t=6154 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.92 P 0.00 B 15.39]
t=6155 A0 observe() -> ok [T 22.92 P 0.00 B 15.39]
t=6155 A0 wait_for(max_ticks=100) -> pending [T 22.54 P 0.00 B 15.21]
t=6255 A0 advance_ticks(ticks=5) -> success [T 22.53 P 0.00 B 15.21]
t=6260 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.52 P 0.00 B 15.20]
t=6261 A1 observe() -> ok [T 25.52 P 0.00 B 15.20]
t=6261 A0 observe() -> ok [T 25.52 P 0.00 B 15.20]
t=6261 A1 wait_for(max_ticks=300) -> success [T 25.21 P 0.00 B 15.06]
t=6345 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.20 P 0.00 B 15.06]
t=6346 A1 wait_for(max_ticks=100) -> pending [T 24.83 P 0.00 B 14.88]
t=6446 A1 advance_ticks(ticks=10) -> pending [T 24.79 P 0.00 B 14.87]
t=6456 A1 advance_ticks(ticks=5) -> pending [T 24.77 P 0.00 B 14.86]
t=6461 A1 advance_ticks(ticks=5) -> success [T 24.75 P 0.00 B 14.85]
t=6466 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.75 P 2.99 B 14.85]
t=6467 A0 observe() -> ok [T 24.75 P 2.99 B 14.85]
t=6467 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.75 P 2.99 B 14.85]
t=6468 A1 observe() -> ok [T 24.75 P 2.99 B 14.85]
t=6468 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.74 P 2.98 B 14.84]
t=6469 A1 advance_ticks(ticks=150) -> pending [T 24.18 P 2.06 B 14.59]
t=6619 A1 advance_ticks(ticks=10) -> success [T 24.14 P 2.00 B 14.57]
t=6629 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.14 P 1.99 B 14.57]
t=6630 A0 observe() -> ok [T 24.14 P 1.99 B 14.57]
t=6630 A1 advance_ticks(ticks=15) -> success [T 24.08 P 1.90 B 14.54]
t=6645 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.08 P 1.89 B 14.54]
t=6646 A0 observe() -> ok [T 24.08 P 1.89 B 14.54]
t=6646 A0 advance_ticks(ticks=150) -> success [T 23.52 P 0.97 B 14.28]
t=6796 A0 observe() -> ok [T 23.52 P 0.97 B 14.28]
t=6796 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.51 P 0.96 B 14.28]
t=6797 A0 advance_ticks(ticks=15) -> success [T 23.46 P 0.87 B 14.25]
t=6812 A1 observe() -> ok [T 23.46 P 0.87 B 14.25]
t=6812 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.45 P 0.87 B 14.25]
t=6813 A0 advance_ticks(ticks=29) -> success [T 23.34 P 0.69 B 14.20]
t=6842 A1 observe() -> ok [T 23.34 P 0.69 B 14.20]
t=6842 A1 advance_ticks(ticks=1) -> success [T 23.34 P 0.68 B 14.20]
t=6843 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.34 P 0.68 B 14.20]
t=6844 A0 observe() -> ok [T 25.34 P 0.68 B 14.20]
t=6844 A1 observe() -> ok [T 25.34 P 0.68 B 14.20]
t=6844 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.33 P 0.67 B 14.20]
t=6845 A1 observe() -> ok [T 25.33 P 0.67 B 14.20]
t=6845 A1 advance_ticks(ticks=200) -> finished [T 24.67 P 0.00 B 13.89]
