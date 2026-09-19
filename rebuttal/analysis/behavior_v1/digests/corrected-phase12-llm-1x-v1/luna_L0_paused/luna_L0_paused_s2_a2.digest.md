## H. HEADER
t=0-7504 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s2_a2 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=2
t=0-7504 outcome=loss survival=7504/18000 realized_gap=64.03 cv=1.48 turns: decision=349 dispatch=117 dispatch_all=117 observe=132 clock=99 get_rules=1 no_tool=0 fail=1
t=0-7504 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=5.117 censored=None infra_excluded=False
t=0-7504 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-7504 digest_version=1.1 est_tokens=11888 compressed=none warnings=1
t=0-7504 WARNING summary survival_ticks=7504 vs trace last tick=7513

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1769 10% T=16.4/100 P=20.1/100 B=18.9/100 I=100.0
t=3600 20% T=17.5/100 P=8.9/100 B=21.8/100 I=100.0
t=5339 30% T=22.0/100 P=4.2/100 B=18.8/100 I=100.0
t=7197 40% T=22.0/100 P=0.0/100(OFF) B=17.6/100 I=30.6
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3563 power first < 10% of max (9.09/100)
t=1 biofilter first < 25% of max (20.00/100)
t=6026-6338 power OFFLINE 312t | at onset: 
t=6891-7504 power OFFLINE until death/horizon | at onset: 
t=6026 integrity first < 100 (99.00)
t=7504 integrity floor 0.00
t=7504 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-632 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->20.6] | idle 299t in 1 spans (long: t=301-600) | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=633-1378 A0.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.7->19.7] | idle 427t in 3 spans (long: t=1042-1313) | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=1379-2103 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.1->18.1] | idle 403t in 1 spans (long: t=1668-2071) | turns: 5 dispatch, 3 observe, 6 clock, 0 fail
t=2104-2759 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.3->21.3] | idle 333t in 2 spans (long: t=2393-2694) | turns: 5 dispatch, 6 observe, 7 clock, 0 fail
t=2760-3381 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.4->18.4] | idle 302t in 2 spans (long: t=3047-3317) | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=3382-4007 A0.C6 Z0>Z1>Z1 ?t | RETARGET t=3600>Z1 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.1->19.1] | idle 302t in 2 spans (long: t=3673-3943) | turns: 6 dispatch, 11 observe, 6 clock, 0 fail
t=4008-4632 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.5->8.5] | idle 385t in 2 spans (long: t=4297-4600) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=4633-5019 A0.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->20.2] | idle 177t in 1 spans | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=5020-5818 A0.C9 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.3->20.3] | idle 473t in 3 spans (long: t=5338-5607) | turns: 5 dispatch, 11 observe, 4 clock, 0 fail
t=5819-6370 A0.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 280t in 3 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=6371-7084 A0.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.4->22.4] | idle 364t in 3 spans (long: t=6691-6961) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=7085-7513 A0.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 201t in 1 spans | turns: 4 dispatch, 6 observe, 4 clock, 0 fail
t=0-7504 A0 SUMMARY cycles=12 slots/trip={1: 12} lane_mix={'thermal': 6, 'biofilter': 3, 'power': 3} mean_cycle=625t idle=3946t (52.6% of survival; threshold 25t of loop 500t) turns={'observe': 70, 'move_to': 25, 'advance_ticks': 46, 'gather': 12, 'process': 12, 'deposit': 11, 'wait_for': 14}
t=3-833 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.3->24.3] | idle 591t in 3 spans (long: t=318-568) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=834-1379 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 (1 stalls) | deposit x1 power [P 19.5->22.5] | idle 302t in 1 spans (long: t=1043-1345) | turns: 5 dispatch, 3 observe, 2 clock, 1 fail
t=1380-2104 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.4->20.4] | idle 404t in 3 spans (long: t=1769-2039) | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=2105-2760 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.7->17.7] | idle 423t in 2 spans (long: t=2394-2727) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=2761-3382 A1.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 20.2->22.2] | idle 301t in 1 spans (long: t=3048-3349) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=3383-4008 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.4->9.4] | idle 374t in 1 spans (long: t=3601-3975) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=4009-4633 A1.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.8->19.8] | idle 303t in 2 spans (long: t=4298-4568) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=4634-5338 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.1->22.0] | idle 369t in 2 spans (long: t=4987-5289) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=5339-5817 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.2->22.2] | idle 269t in 2 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=5818-6371 A1.C10 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.1->22.1] | idle 343t in 2 spans (long: t=6027-6338) | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=6372-7291 A1.C11 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.0->24.0] | idle 675t in 3 spans (long: t=6554-7083) | turns: 5 dispatch, 7 observe, 9 clock, 0 fail
t=7292-7513 A1.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | turns: 2 dispatch, 1 observe, 1 clock, 0 fail
t=0-7504 A1 SUMMARY cycles=12 slots/trip={1: 12} lane_mix={'power': 4, 'biofilter': 2, 'thermal': 6} mean_cycle=625t idle=4354t (58.0% of survival; threshold 25t of loop 500t) turns={'move_to': 23, 'observe': 62, 'wait_for': 8, 'gather': 12, 'advance_ticks': 31, 'process': 12, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 113/118 dispatch turns (basis action already ended: 68; arrival bets while basis showed en route: 45; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=0 E.2 request_retries=1 on observe
t=1 E.3 request_retries=1 on move_to
t=2 E.4 conversation_reset (not tied to a compaction row)
t=183 E.5 conversation_reset (not tied to a compaction row)
t=283 E.6 conversation_reset (not tied to a compaction row)
t=298 E.7 conversation_reset (not tied to a compaction row)
t=300 E.8 conversation_reset (not tied to a compaction row)
t=300 E.9 conversation_reset (not tied to a compaction row)
t=301 E.10 conversation_reset (not tied to a compaction row)
t=301 E.11 conversation_reset (not tied to a compaction row)
t=302 E.12 conversation_reset (not tied to a compaction row)
t=317 E.13 conversation_reset (not tied to a compaction row)
t=318 E.14 conversation_reset (not tied to a compaction row)
t=568 E.15 conversation_reset (not tied to a compaction row)
t=569 E.16 conversation_reset (not tied to a compaction row)
t=599 E.17 conversation_reset (not tied to a compaction row)
t=600 E.18 conversation_reset (not tied to a compaction row)
t=601 E.19 conversation_reset (not tied to a compaction row)
t=632 E.20 conversation_reset (not tied to a compaction row)
t=633 E.21 conversation_reset (not tied to a compaction row)
t=833 E.22 conversation_reset (not tied to a compaction row)
t=834 E.23 conversation_reset (not tied to a compaction row)
t=1025 E.24 conversation_reset (not tied to a compaction row)
t=1026 E.25 conversation_reset (not tied to a compaction row)
t=1042 E.26 conversation_reset (not tied to a compaction row)
t=1043 E.27 conversation_reset (not tied to a compaction row)
t=1313 E.28 conversation_reset (not tied to a compaction row)
t=1344 E.29 conversation_reset (not tied to a compaction row)
t=1345 E.30 conversation_reset (not tied to a compaction row)
t=1345 E.31 A1 process(input_slot=0,station=1) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=1043
t=1346 E.32 conversation_reset (not tied to a compaction row)
t=1347 E.33 conversation_reset (not tied to a compaction row)
t=1377 E.34 conversation_reset (not tied to a compaction row)
t=1378 E.35 conversation_reset (not tied to a compaction row)
t=1380 E.36 conversation_reset (not tied to a compaction row)
t=1650 E.37 conversation_reset (not tied to a compaction row)
t=1651 E.38 conversation_reset (not tied to a compaction row)
t=1652 E.39 conversation_reset (not tied to a compaction row)
t=1668 E.40 conversation_reset (not tied to a compaction row)
t=1768 E.41 conversation_reset (not tied to a compaction row)
t=1769 E.42 conversation_reset (not tied to a compaction row)
t=2040 E.43 conversation_reset (not tied to a compaction row)
t=2070 E.44 conversation_reset (not tied to a compaction row)
t=2071 E.45 conversation_reset (not tied to a compaction row)
t=2101 E.46 conversation_reset (not tied to a compaction row)
t=2103 E.47 conversation_reset (not tied to a compaction row)
t=2104 E.48 conversation_reset (not tied to a compaction row)
t=2105 E.49 conversation_reset (not tied to a compaction row)
t=2355 E.50 conversation_reset (not tied to a compaction row)
t=2356 E.51 conversation_reset (not tied to a compaction row)
t=2376 E.52 conversation_reset (not tied to a compaction row)
t=2377 E.53 conversation_reset (not tied to a compaction row)
t=2392 E.54 conversation_reset (not tied to a compaction row)
t=2393 E.55 conversation_reset (not tied to a compaction row)
t=2394 E.56 conversation_reset (not tied to a compaction row)
t=2694 E.57 conversation_reset (not tied to a compaction row)
t=2695 E.58 conversation_reset (not tied to a compaction row)
t=2726 E.59 conversation_reset (not tied to a compaction row)
t=2727 E.60 conversation_reset (not tied to a compaction row)
t=2728 E.61 conversation_reset (not tied to a compaction row)
t=2758 E.62 conversation_reset (not tied to a compaction row)
t=2759 E.63 conversation_reset (not tied to a compaction row)
t=2760 E.64 conversation_reset (not tied to a compaction row)
t=3029 E.65 conversation_reset (not tied to a compaction row)
t=3030 E.66 conversation_reset (not tied to a compaction row)
t=3031 E.67 conversation_reset (not tied to a compaction row)
t=3047 E.68 conversation_reset (not tied to a compaction row)
t=3048 E.69 conversation_reset (not tied to a compaction row)
t=3317 E.70 conversation_reset (not tied to a compaction row)
t=3318 E.71 conversation_reset (not tied to a compaction row)
t=3348 E.72 conversation_reset (not tied to a compaction row)
t=3349 E.73 conversation_reset (not tied to a compaction row)
t=3350 E.74 conversation_reset (not tied to a compaction row)
t=3380 E.75 conversation_reset (not tied to a compaction row)
t=3381 E.76 conversation_reset (not tied to a compaction row)
t=3382 E.77 conversation_reset (not tied to a compaction row)
t=3383 E.78 conversation_reset (not tied to a compaction row)
t=3563 E.79 conversation_reset (not tied to a compaction row)
t=3583 E.80 conversation_reset (not tied to a compaction row)
t=3584 E.81 conversation_reset (not tied to a compaction row)
t=3599 E.82 conversation_reset (not tied to a compaction row)
t=3599 E.83 INTERRUPT A0 move_to retargeted while moving (est arrival t=3651)
t=3600 E.84 conversation_reset (not tied to a compaction row)
t=3601 E.85 conversation_reset (not tied to a compaction row)
t=3636 E.86 conversation_reset (not tied to a compaction row)
t=3656 E.87 conversation_reset (not tied to a compaction row)
t=3657 E.88 conversation_reset (not tied to a compaction row)
t=3673 E.89 conversation_reset (not tied to a compaction row)
t=3943 E.90 conversation_reset (not tied to a compaction row)
t=3974 E.91 conversation_reset (not tied to a compaction row)
t=3975 E.92 conversation_reset (not tied to a compaction row)
t=3975 E.93 conversation_reset (not tied to a compaction row)
t=3975 E.94 conversation_reset (not tied to a compaction row)
t=3976 E.95 conversation_reset (not tied to a compaction row)
t=4006 E.96 conversation_reset (not tied to a compaction row)
t=4007 E.97 conversation_reset (not tied to a compaction row)
t=4008 E.98 conversation_reset (not tied to a compaction row)
t=4009 E.99 conversation_reset (not tied to a compaction row)
t=4209 E.100 conversation_reset (not tied to a compaction row)
t=4209 E.101 conversation_reset (not tied to a compaction row)
t=4280 E.102 conversation_reset (not tied to a compaction row)
t=4281 E.103 conversation_reset (not tied to a compaction row)
t=4297 E.104 conversation_reset (not tied to a compaction row)
t=4298 E.105 conversation_reset (not tied to a compaction row)
t=4568 E.106 conversation_reset (not tied to a compaction row)
t=4599 E.107 conversation_reset (not tied to a compaction row)
t=4600 E.108 conversation_reset (not tied to a compaction row)
t=4631 E.109 conversation_reset (not tied to a compaction row)
t=4632 E.110 conversation_reset (not tied to a compaction row)
t=4633 E.111 conversation_reset (not tied to a compaction row)
t=4634 E.112 conversation_reset (not tied to a compaction row)
t=4794 E.113 conversation_reset (not tied to a compaction row)
t=4809 E.114 conversation_reset (not tied to a compaction row)
t=4970 E.115 conversation_reset (not tied to a compaction row)
t=4971 E.116 conversation_reset (not tied to a compaction row)
t=4987 E.117 conversation_reset (not tied to a compaction row)
t=4988 E.118 conversation_reset (not tied to a compaction row)
t=5019 E.119 conversation_reset (not tied to a compaction row)
t=5020 E.120 conversation_reset (not tied to a compaction row)
t=5289 E.121 conversation_reset (not tied to a compaction row)
t=5290 E.122 conversation_reset (not tied to a compaction row)
t=5321 E.123 conversation_reset (not tied to a compaction row)
t=5322 E.124 conversation_reset (not tied to a compaction row)
t=5338 E.125 conversation_reset (not tied to a compaction row)
t=5339 E.126 conversation_reset (not tied to a compaction row)
t=5607 E.127 conversation_reset (not tied to a compaction row)
t=5608 E.128 conversation_reset (not tied to a compaction row)
t=5608 E.129 conversation_reset (not tied to a compaction row)
t=5608 E.130 conversation_reset (not tied to a compaction row)
t=5609 E.131 conversation_reset (not tied to a compaction row)
t=5624 E.132 conversation_reset (not tied to a compaction row)
t=5625 E.133 conversation_reset (not tied to a compaction row)
t=5645 E.134 conversation_reset (not tied to a compaction row)
t=5646 E.135 conversation_reset (not tied to a compaction row)
t=5786 E.136 conversation_reset (not tied to a compaction row)
t=5816 E.137 conversation_reset (not tied to a compaction row)
t=5817 E.138 conversation_reset (not tied to a compaction row)
t=5818 E.139 conversation_reset (not tied to a compaction row)
t=5819 E.140 conversation_reset (not tied to a compaction row)
t=6010 E.141 conversation_reset (not tied to a compaction row)
t=6011 E.142 conversation_reset (not tied to a compaction row)
t=6026-6027 E.143 integrity 100.0->98.9 over 2 steps (declining)
t=6026 E.144 power OFFLINE (buffer 0.00) | agents: 
t=6027 E.145 conversation_reset (not tied to a compaction row)
t=6028-6219 E.146 integrity 98.9->79.7 over 3 steps (declining)
t=6028 E.147 conversation_reset (not tied to a compaction row)
t=6219 E.148 conversation_reset (not tied to a compaction row)
t=6219 E.149 conversation_reset (not tied to a compaction row)
t=6319-6337 E.150 integrity 79.7->67.9 over 2 steps (declining)
t=6319 E.151 conversation_reset (not tied to a compaction row)
t=6338 E.152 power back ONLINE (offline since t=6026)
t=6338 E.153 conversation_reset (not tied to a compaction row)
t=6339 E.154 conversation_reset (not tied to a compaction row)
t=6369 E.155 conversation_reset (not tied to a compaction row)
t=6370 E.156 conversation_reset (not tied to a compaction row)
t=6371 E.157 conversation_reset (not tied to a compaction row)
t=6372 E.158 conversation_reset (not tied to a compaction row)
t=6522 E.159 conversation_reset (not tied to a compaction row)
t=6537 E.160 conversation_reset (not tied to a compaction row)
t=6538 E.161 conversation_reset (not tied to a compaction row)
t=6553 E.162 conversation_reset (not tied to a compaction row)
t=6554 E.163 conversation_reset (not tied to a compaction row)
t=6674 E.164 conversation_reset (not tied to a compaction row)
t=6690 E.165 conversation_reset (not tied to a compaction row)
t=6691 E.166 conversation_reset (not tied to a compaction row)
t=6891-7083 E.167 integrity 67.9->42.0 over 6 steps (declining)
t=6891 E.168 power OFFLINE (buffer 0.00) | agents: 
t=6961 E.169 conversation_reset (not tied to a compaction row)
t=7022 E.170 conversation_reset (not tied to a compaction row)
t=7083 E.171 conversation_reset (not tied to a compaction row)
t=7084 E.172 integrity 42.0->41.9 over 1 steps (declining)
t=7084 E.173 conversation_reset (not tied to a compaction row)
t=7085 E.174 integrity 41.9->41.8 over 1 steps (declining)
t=7085 E.175 conversation_reset (not tied to a compaction row)
t=7145-7204 E.176 integrity 41.8->29.9 over 7 steps (declining)
t=7145 E.177 conversation_reset (not tied to a compaction row)
t=7190 E.178 conversation_reset (not tied to a compaction row)
t=7201 E.179 conversation_reset (not tied to a compaction row)
t=7204 E.180 conversation_reset (not tied to a compaction row)
t=7274 E.181 integrity 29.9->22.9 over 1 steps (declining)
t=7274 E.182 conversation_reset (not tied to a compaction row)
t=7275 E.183 integrity 22.9->22.8 over 1 steps (declining)
t=7275 E.184 conversation_reset (not tied to a compaction row)
t=7290-7291 E.185 integrity 22.8->21.2 over 2 steps (declining)
t=7290 E.186 conversation_reset (not tied to a compaction row)
t=7291 E.187 conversation_reset (not tied to a compaction row)
t=7291 E.188 conversation_reset (not tied to a compaction row)
t=7292-7392 E.189 integrity 21.2->11.1 over 2 steps (declining)
t=7392 E.190 conversation_reset (not tied to a compaction row)
t=7492-7493 E.191 integrity 11.1->1.0 over 2 steps (declining)
t=7492 E.192 conversation_reset (not tied to a compaction row)
t=7493 E.193 conversation_reset (not tied to a compaction row)
t=7494 E.194 integrity 1.0->0.9 over 1 steps (declining)
t=7494 E.195 conversation_reset (not tied to a compaction row)
t=7513 E.196 integrity 0.9->0.0 over 1 steps (declining)
t=7513 E.197 terminal_state -> terminal_loss
t=7275-7504 TERMINAL SEGMENT (last 15 decision turns):
t=7275 A0 advance_ticks(ticks=15) -> success [T 23.66 P 0.00 B 17.43]
t=7290 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 17.43]
t=7291 A1 observe() -> ok [T 23.66 P 0.00 B 17.43]
t=7291 A0 observe() -> ok [T 23.66 P 0.00 B 17.43]
t=7291 A1 observe() -> ok [T 23.66 P 0.00 B 17.43]
t=7291 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 17.43]
t=7292 A1 advance_ticks(ticks=100) -> pending [T 23.28 P 0.00 B 17.25]
t=7392 A0 observe() -> ok [T 23.28 P 0.00 B 17.25]
t=7392 A0 advance_ticks(ticks=100) -> success [T 22.91 P 0.00 B 17.08]
t=7492 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.90 P 0.00 B 17.08]
t=7493 A1 observe() -> ok [T 22.90 P 0.00 B 17.08]
t=7493 A0 observe() -> ok [T 22.90 P 0.00 B 17.08]
t=7493 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.90 P 0.00 B 17.08]
t=7494 A0 observe() -> ok [T 22.90 P 0.00 B 17.08]
t=7494 A0 advance_ticks(ticks=60) -> finished [T 22.83 P 0.00 B 17.05]
t=6961-7504 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=6961 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.89 P 0.00 B 18.00]
t=7082 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.44 P 0.00 B 17.79]
t=7083 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.44 P 0.00 B 17.79]
t=7084 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.43 P 0.00 B 17.78]
t=7203 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.99 P 0.00 B 17.58]
t=7274 A0 gather(resource_type=CryoCrystal) -> started [T 23.72 P 0.00 B 17.46]
t=7290 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 17.43]
t=7291 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 17.43]
t=7492 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.90 P 0.00 B 17.08]
t=7493 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.90 P 0.00 B 17.08]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=27 observe=27 wait_for=1 advance_ticks=22 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=28 observe=31 wait_for=1 advance_ticks=21 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=3600-5400 dispatch=31 observe=31 wait_for=11 advance_ticks=12 get_rules=1 no_tool=0 fail=0 | dispatch balance A0:17 A1:14
t=5400-7200 dispatch=26 observe=33 wait_for=9 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=7200-9000 dispatch=6 observe=10 wait_for=0 advance_ticks=6 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=5608 longest consecutive observe run: 6 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=180) -> pending [T 19.31 P 23.87 B 19.68]
t=183 A0 advance_ticks(ticks=100) -> success [T 18.94 P 23.26 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 23.26 B 19.51]
t=283 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.94 P 23.25 B 19.51]
t=284 A0 advance_ticks(ticks=14) -> pending [T 18.88 P 23.17 B 19.49]
t=298 A0 advance_ticks(ticks=2) -> success [T 18.88 P 23.16 B 19.48]
t=300 A1 observe() -> ok [T 18.88 P 23.16 B 19.48]
t=300 A1 wait_for(max_ticks=30) -> success [T 18.88 P 23.16 B 19.48]
t=300 A0 observe() -> ok [T 18.88 P 23.16 B 19.48]
t=300 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.87 P 23.15 B 19.48]
t=301 A1 observe() -> ok [T 18.87 P 23.15 B 19.48]
t=301 A0 observe() -> ok [T 18.87 P 23.15 B 19.48]
t=301 A1 observe() -> ok [T 18.87 P 23.15 B 19.48]
t=301 A0 observe() -> ok [T 18.87 P 23.15 B 19.48]
t=301 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.87 P 23.14 B 19.48]
t=302 A1 advance_ticks(ticks=14) -> pending [T 18.82 P 23.06 B 19.46]
t=316 A1 advance_ticks(ticks=1) -> success [T 18.81 P 23.05 B 19.45]
t=317 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.81 P 23.04 B 19.45]
t=318 A0 observe() -> ok [T 18.81 P 23.04 B 19.45]
t=318 A0 advance_ticks(ticks=100) -> pending [T 18.43 P 22.43 B 19.28]
t=418 A1 advance_ticks(ticks=150) -> success [T 17.87 P 21.51 B 19.02]
t=568 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.87 P 21.50 B 19.02]
t=569 A0 observe() -> ok [T 17.87 P 21.50 B 19.02]
t=569 A1 observe() -> ok [T 17.87 P 21.50 B 19.02]
t=569 A1 advance_ticks(ticks=30) -> success [T 17.75 P 21.32 B 18.97]
t=599 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.75 P 24.31 B 18.97]
t=600 A0 observe() -> ok [T 17.75 P 24.31 B 18.97]
t=600 A1 observe() -> ok [T 17.75 P 24.31 B 18.97]
t=600 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.75 P 24.30 B 18.96]
t=601 A0 advance_ticks(ticks=30) -> success [T 17.63 P 24.12 B 18.91]
t=631 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.63 P 24.11 B 18.91]
t=632 A1 observe() -> ok [T 20.63 P 24.11 B 18.91]
t=632 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.63 P 24.11 B 18.91]
t=633 A1 observe() -> ok [T 20.63 P 24.11 B 18.91]
t=633 A0 advance_ticks(ticks=200) -> pending [T 19.88 P 22.88 B 18.56]
t=833 A1 observe() -> ok [T 19.88 P 22.88 B 18.56]
t=833 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 19.87 P 22.87 B 18.56]
t=834 A1 advance_ticks(ticks=190) -> success [T 19.16 P 21.70 B 18.23]
t=1024 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.16 P 21.70 B 18.23]
t=1025 A0 observe() -> ok [T 19.16 P 21.70 B 18.23]
t=1025 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.15 P 21.69 B 18.23]
t=1026 A0 advance_ticks(ticks=15) -> success [T 19.10 P 21.60 B 18.21]
t=1041 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.09 P 21.59 B 18.20]
t=1042 A1 observe() -> ok [T 19.09 P 21.59 B 18.20]
t=1042 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.09 P 21.59 B 18.20]
t=1043 A0 advance_ticks(ticks=190) -> pending [T 18.38 P 20.42 B 17.87]
t=1233 A0 advance_ticks(ticks=80) -> success [T 18.08 P 19.93 B 17.74]
t=1313 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.07 P 19.92 B 17.73]
t=1314 A0 advance_ticks(ticks=30) -> success [T 17.96 P 19.74 B 17.68]
t=1344 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.96 P 19.73 B 19.68]
t=1345 A1 observe() -> ok [T 17.96 P 19.73 B 19.68]
t=1345 A0 observe() -> ok [T 17.96 P 19.73 B 19.68]
t=1345 A1 process(input_slot=0,station=1) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 17.95 P 19.72 B 19.68]
t=1346 A1 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 17.95 P 19.72 B 19.68]
t=1347 A0 observe() -> ok [T 17.95 P 19.72 B 19.68]
t=1347 A1 observe() -> ok [T 17.95 P 19.72 B 19.68]
t=1347 A1 advance_ticks(ticks=30) -> success [T 17.84 P 19.53 B 19.63]
t=1377 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.83 P 22.53 B 19.62]
t=1378 A0 observe() -> ok [T 17.83 P 22.53 B 19.62]
t=1378 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.83 P 22.52 B 19.62]
t=1379 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.83 P 22.51 B 19.62]
t=1380 A0 advance_ticks(ticks=250) -> pending [T 16.89 P 20.98 B 19.19]
t=1630 A0 advance_ticks(ticks=20) -> success [T 16.81 P 20.85 B 19.15]
t=1650 A0 observe() -> ok [T 16.81 P 20.85 B 19.15]
t=1650 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.81 P 20.85 B 19.15]
t=1651 A1 observe() -> ok [T 16.81 P 20.85 B 19.15]
t=1651 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 16.81 P 20.84 B 19.15]
t=1652 A0 advance_ticks(ticks=15) -> success [T 16.75 P 20.75 B 19.13]
t=1667 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.75 P 20.74 B 19.12]
t=1668 A0 advance_ticks(ticks=100) -> pending [T 16.37 P 20.13 B 18.95]
t=1768 A1 observe() -> ok [T 16.37 P 20.13 B 18.95]
t=1768 A0 observe() -> ok [T 16.37 P 20.13 B 18.95]
t=1768 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.37 P 20.12 B 18.95]
t=1769 A1 advance_ticks(ticks=270) -> success [T 15.35 P 18.46 B 18.48]
t=2039 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.35 P 18.46 B 18.48]
t=2040 A1 advance_ticks(ticks=29) -> pending [T 15.24 P 18.28 B 18.43]
t=2069 A1 advance_ticks(ticks=1) -> success [T 15.24 P 18.27 B 18.43]
t=2070 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 15.23 P 18.26 B 20.43]
t=2071 A0 observe() -> ok [T 15.23 P 18.26 B 20.43]
t=2071 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.23 P 18.26 B 20.43]
t=2072 A0 advance_ticks(ticks=29) -> pending [T 15.12 P 18.08 B 20.38]
t=2101 A0 advance_ticks(ticks=1) -> success [T 15.12 P 18.07 B 20.38]
t=2102 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.11 P 18.07 B 20.37]
t=2103 A1 observe() -> ok [T 18.11 P 18.07 B 20.37]
t=2103 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.11 P 18.06 B 20.37]
t=2104 A1 observe() -> ok [T 18.11 P 18.06 B 20.37]
t=2104 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 18.11 P 18.06 B 20.37]
t=2105 A0 advance_ticks(ticks=250) -> pending [T 17.17 P 16.52 B 19.94]
t=2355 A0 observe() -> ok [T 17.17 P 16.52 B 19.94]
t=2355 A1 observe() -> ok [T 17.17 P 16.52 B 19.94]
t=2355 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 17.17 P 16.51 B 19.94]
t=2356 A0 observe() -> ok [T 17.17 P 16.51 B 19.94]
t=2356 A0 advance_ticks(ticks=20) -> success [T 17.09 P 16.39 B 19.90]
t=2376 A0 observe() -> ok [T 17.09 P 16.39 B 19.90]
t=2376 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 17.09 P 16.38 B 19.90]
t=2377 A0 advance_ticks(ticks=15) -> success [T 17.03 P 16.29 B 19.88]
t=2392 A1 observe() -> ok [T 17.03 P 16.29 B 19.88]
t=2392 A0 observe() -> ok [T 17.03 P 16.29 B 19.88]
t=2392 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.03 P 16.28 B 19.87]
t=2393 A1 observe() -> ok [T 17.03 P 16.28 B 19.87]
t=2393 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.02 P 16.28 B 19.87]
t=2394 A0 advance_ticks(ticks=200) -> pending [T 16.27 P 15.05 B 19.53]
t=2594 A0 advance_ticks(ticks=100) -> success [T 15.90 P 14.43 B 19.35]
t=2694 A1 observe() -> ok [T 15.90 P 14.43 B 19.35]
t=2694 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.89 P 14.43 B 19.35]
t=2695 A0 advance_ticks(ticks=29) -> pending [T 15.79 P 14.25 B 19.30]
t=2724 A0 advance_ticks(ticks=2) -> success [T 15.78 P 14.24 B 19.30]
t=2726 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 15.77 P 14.23 B 21.30]
t=2727 A1 observe() -> ok [T 15.77 P 14.23 B 21.30]
t=2727 A0 observe() -> ok [T 15.77 P 14.23 B 21.30]
t=2727 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.77 P 14.22 B 21.30]
t=2728 A1 advance_ticks(ticks=29) -> pending [T 15.66 P 14.05 B 21.25]
t=2757 A1 advance_ticks(ticks=1) -> success [T 15.66 P 14.04 B 21.24]
t=2758 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.65 P 14.03 B 21.24]
t=2759 A0 observe() -> ok [T 17.65 P 14.03 B 21.24]
t=2759 A1 observe() -> ok [T 17.65 P 14.03 B 21.24]
t=2759 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.65 P 14.03 B 21.24]
t=2760 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.65 P 14.02 B 21.24]
t=2761 A0 advance_ticks(ticks=268) -> success [T 16.64 P 12.37 B 20.78]
t=3029 A0 observe() -> ok [T 16.64 P 12.37 B 20.78]
t=3029 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.64 P 12.37 B 20.78]
t=3030 A1 observe() -> ok [T 16.64 P 12.37 B 20.78]
t=3030 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 16.63 P 12.36 B 20.77]
t=3031 A0 advance_ticks(ticks=15) -> success [T 16.58 P 12.27 B 20.75]
t=3046 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.57 P 12.26 B 20.75]
t=3047 A1 observe() -> ok [T 16.57 P 12.26 B 20.75]
t=3047 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.57 P 12.26 B 20.74]
t=3048 A1 wait_for(max_ticks=400) -> success [T 15.56 P 10.60 B 20.28]
t=3317 A0 observe() -> ok [T 15.56 P 10.60 B 20.28]
t=3317 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.56 P 10.60 B 20.28]
t=3318 A1 observe() -> ok [T 15.56 P 10.60 B 20.28]
t=3318 A0 observe() -> ok [T 15.56 P 10.60 B 20.28]
t=3318 A0 advance_ticks(ticks=30) -> success [T 15.45 P 10.41 B 20.23]
t=3348 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.44 P 10.41 B 20.23]
t=3349 A1 observe() -> ok [T 18.44 P 10.41 B 20.23]
t=3349 A0 observe() -> ok [T 18.44 P 10.41 B 20.23]
t=3349 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.44 P 10.40 B 20.22]
t=3350 A1 advance_ticks(ticks=29) -> pending [T 18.33 P 10.22 B 20.17]
t=3379 A1 advance_ticks(ticks=1) -> success [T 18.33 P 10.21 B 20.17]
t=3380 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.32 P 10.21 B 22.17]
t=3381 A0 observe() -> ok [T 18.32 P 10.21 B 22.17]
t=3381 A1 observe() -> ok [T 18.32 P 10.21 B 22.17]
t=3381 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.32 P 10.20 B 22.17]
t=3382 A1 observe() -> ok [T 18.32 P 10.20 B 22.17]
t=3382 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 18.31 P 10.20 B 22.17]
t=3383 A0 advance_ticks(ticks=180) -> pending [T 17.64 P 9.09 B 21.86]
t=3563 A1 observe() -> ok [T 17.64 P 9.09 B 21.86]
t=3563 A0 observe() -> ok [T 17.64 P 9.09 B 21.86]
t=3563 A1 advance_ticks(ticks=20) -> success [T 17.56 P 8.97 B 21.82]
t=3583 A0 observe() -> ok [T 17.56 P 8.97 B 21.82]
t=3583 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 17.56 P 8.96 B 21.82]
t=3584 A0 observe() -> ok [T 17.56 P 8.96 B 21.82]
t=3584 A1 advance_ticks(ticks=15) -> success [T 17.50 P 8.87 B 21.79]
t=3599 A0 observe() -> ok [T 17.50 P 8.87 B 21.79]
t=3599 A0 move_to(target_zone=1) -> pending [T 17.50 P 8.86 B 21.79]
t=3600 A1 observe() -> ok [T 17.50 P 8.86 B 21.79]
t=3600 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.50 P 8.86 B 21.79]
t=3601 A0 observe() -> ok [T 17.50 P 8.86 B 21.79]
t=3601 A0 advance_ticks(ticks=35) -> pending [T 17.37 P 8.64 B 21.73]
t=3636 A0 advance_ticks(ticks=20) -> success [T 17.29 P 8.52 B 21.70]
t=3656 A0 observe() -> ok [T 17.29 P 8.52 B 21.70]
t=3656 A0 gather(resource_type=GeothermalOre) -> started [T 17.29 P 8.51 B 21.69]
t=3657 A1 observe() -> ok [T 17.29 P 8.51 B 21.69]
t=3657 A0 advance_ticks(ticks=15) -> success [T 17.23 P 8.42 B 21.67]
t=3672 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.23 P 8.41 B 21.67]
t=3673 A1 observe() -> ok [T 17.23 P 8.41 B 21.67]
t=3673 A0 advance_ticks(ticks=270) -> success [T 16.21 P 6.75 B 21.20]
t=3943 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 16.21 P 6.75 B 21.20]
t=3944 A0 wait_for(max_ticks=100) -> success [T 16.10 P 6.56 B 21.15]
t=3974 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.09 P 6.56 B 21.15]
t=3975 A1 observe() -> ok [T 19.09 P 6.56 B 21.15]
t=3975 A0 observe() -> ok [T 19.09 P 6.56 B 21.15]
t=3975 CTRL get_rules() -> ok [T 19.09 P 6.56 B 21.15]
t=3975 A0 observe() -> ok [T 19.09 P 6.56 B 21.15]
t=3975 A1 observe() -> ok [T 19.09 P 6.56 B 21.15]
t=3975 A0 observe() -> ok [T 19.09 P 6.56 B 21.15]
t=3975 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.09 P 6.55 B 21.14]
t=3976 A0 observe() -> ok [T 19.09 P 6.55 B 21.14]
t=3976 A1 advance_ticks(ticks=30) -> success [T 18.98 P 6.36 B 21.09]
t=4006 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.97 P 9.36 B 21.09]
t=4007 A0 observe() -> ok [T 18.97 P 9.36 B 21.09]
t=4007 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 18.97 P 9.35 B 21.09]
t=4008 A1 observe() -> ok [T 18.97 P 9.35 B 21.09]
t=4008 A0 observe() -> ok [T 18.97 P 9.35 B 21.09]
t=4008 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.97 P 9.35 B 21.09]
t=4009 A0 advance_ticks(ticks=180) -> pending [T 18.29 P 8.24 B 20.78]
t=4189 A0 advance_ticks(ticks=20) -> success [T 18.22 P 8.12 B 20.74]
t=4209 A0 observe() -> ok [T 18.22 P 8.12 B 20.74]
t=4209 A1 observe() -> ok [T 18.22 P 8.12 B 20.74]
t=4209 A1 advance_ticks(ticks=70) -> success [T 17.95 P 7.69 B 20.62]
t=4279 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 17.95 P 7.68 B 20.62]
t=4280 A0 observe() -> ok [T 17.95 P 7.68 B 20.62]
t=4280 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 17.95 P 7.67 B 20.62]
t=4281 A0 advance_ticks(ticks=15) -> success [T 17.89 P 7.58 B 20.59]
t=4296 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.89 P 7.57 B 20.59]
t=4297 A1 observe() -> ok [T 17.89 P 7.57 B 20.59]
t=4297 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.88 P 7.57 B 20.59]
t=4298 A1 advance_ticks(ticks=260) -> pending [T 16.91 P 5.97 B 20.14]
t=4558 A1 advance_ticks(ticks=10) -> success [T 16.87 P 5.91 B 20.12]
t=4568 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 16.87 P 5.90 B 20.12]
t=4569 A1 advance_ticks(ticks=30) -> success [T 16.75 P 5.72 B 20.07]
t=4599 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.75 P 5.71 B 20.07]
t=4600 A0 observe() -> ok [T 19.75 P 5.71 B 20.07]
t=4600 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.75 P 5.71 B 20.07]
t=4601 A0 wait_for(max_ticks=40) -> success [T 19.63 P 5.52 B 20.02]
t=4631 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.63 P 8.51 B 20.01]
t=4632 A1 observe() -> ok [T 19.63 P 8.51 B 20.01]
t=4632 A0 observe() -> ok [T 19.63 P 8.51 B 20.01]
t=4632 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 19.63 P 8.51 B 20.01]
t=4633 A1 observe() -> ok [T 19.63 P 8.51 B 20.01]
t=4633 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.62 P 8.50 B 20.01]
t=4634 A0 wait_for(max_ticks=400) -> success [T 19.03 P 7.52 B 19.74]
t=4793 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.02 P 7.52 B 19.73]
t=4794 A1 observe() -> ok [T 19.02 P 7.52 B 19.73]
t=4794 A0 wait_for(max_ticks=30) -> success [T 18.97 P 7.43 B 19.71]
t=4809 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.96 P 7.42 B 19.71]
t=4810 A0 wait_for(max_ticks=300) -> success [T 18.36 P 6.44 B 19.43]
t=4970 A1 observe() -> ok [T 18.36 P 6.44 B 19.43]
t=4970 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.36 P 6.43 B 19.43]
t=4971 A1 wait_for(max_ticks=1000) -> success [T 18.30 P 6.34 B 19.40]
t=4986 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.30 P 6.33 B 19.40]
t=4987 A0 observe() -> ok [T 18.30 P 6.33 B 19.40]
t=4987 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.30 P 6.33 B 19.40]
t=4988 A0 wait_for(max_ticks=100) -> success [T 18.18 P 6.14 B 19.35]
t=5018 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.18 P 6.13 B 19.35]
t=5019 A1 observe() -> ok [T 20.18 P 6.13 B 19.35]
t=5019 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.18 P 6.13 B 19.34]
t=5020 A1 observe() -> ok [T 20.18 P 6.13 B 19.34]
t=5020 A0 wait_for(max_ticks=400) -> success [T 19.17 P 4.47 B 18.88]
t=5289 A1 observe() -> ok [T 19.17 P 4.47 B 18.88]
t=5289 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.16 P 4.47 B 18.88]
t=5290 A1 wait_for(max_ticks=1000) -> success [T 19.05 P 4.28 B 18.83]
t=5320 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.05 P 4.28 B 18.83]
t=5321 A0 observe() -> ok [T 22.05 P 4.28 B 18.83]
t=5321 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.04 P 4.27 B 18.82]
t=5322 A0 wait_for(max_ticks=30) -> success [T 21.99 P 4.18 B 18.80]
t=5337 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.98 P 4.17 B 18.80]
t=5338 A1 observe() -> ok [T 21.98 P 4.17 B 18.80]
t=5338 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.98 P 4.17 B 18.79]
t=5339 A0 observe() -> ok [T 21.98 P 4.17 B 18.79]
t=5339 A0 wait_for(max_ticks=400) -> success [T 20.97 P 2.52 B 18.33]
t=5607 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.97 P 2.51 B 18.33]
t=5608 A1 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5608 A0 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5608 A1 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5608 A0 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5608 A1 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5608 A0 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5608 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.97 P 2.51 B 18.33]
t=5609 A0 observe() -> ok [T 20.97 P 2.51 B 18.33]
t=5609 A1 advance_ticks(ticks=15) -> success [T 20.91 P 2.41 B 18.30]
t=5624 A0 observe() -> ok [T 20.91 P 2.41 B 18.30]
t=5624 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.91 P 2.41 B 18.30]
t=5625 A0 observe() -> ok [T 20.91 P 2.41 B 18.30]
t=5625 A0 advance_ticks(ticks=20) -> success [T 20.83 P 2.28 B 18.27]
t=5645 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.83 P 2.28 B 20.26]
t=5646 A1 observe() -> ok [T 20.83 P 2.28 B 20.26]
t=5646 A1 wait_for(max_ticks=300) -> success [T 20.31 P 1.42 B 20.03]
t=5785 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.30 P 1.42 B 20.02]
t=5786 A0 observe() -> ok [T 20.30 P 1.42 B 20.02]
t=5786 A1 wait_for(max_ticks=100) -> success [T 20.19 P 1.23 B 19.97]
t=5816 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.19 P 1.23 B 19.97]
t=5817 A0 observe() -> ok [T 22.19 P 1.23 B 19.97]
t=5817 A1 observe() -> ok [T 22.19 P 1.23 B 19.97]
t=5817 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.18 P 1.22 B 19.97]
t=5818 A0 observe() -> ok [T 22.18 P 1.22 B 19.97]
t=5818 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.18 P 1.21 B 19.97]
t=5819 A0 wait_for(max_ticks=300) -> success [T 21.47 P 0.05 B 19.64]
t=6009 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.46 P 0.04 B 19.64]
t=6010 A1 observe() -> ok [T 21.46 P 0.04 B 19.64]
t=6010 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.46 P 0.03 B 19.64]
t=6011 A1 wait_for(max_ticks=30) -> success [T 21.40 P 0.00 B 19.61]
t=6026 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.40 P 0.00 B 19.61]
t=6027 A0 wait_for(max_ticks=100) -> success [T 21.40 P 0.00 B 19.61]
t=6027 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.40 P 0.00 B 19.61]
t=6028 A0 wait_for(max_ticks=500) -> success [T 20.68 P 0.00 B 19.28]
t=6218 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.68 P 0.00 B 19.28]
t=6219 A0 observe() -> ok [T 20.68 P 0.00 B 19.28]
t=6219 A1 observe() -> ok [T 20.68 P 0.00 B 19.28]
t=6219 A0 observe() -> ok [T 20.68 P 0.00 B 19.28]
t=6219 A0 wait_for(max_ticks=100) -> pending [T 20.30 P 0.00 B 19.10]
t=6319 A0 wait_for(max_ticks=50) -> success [T 20.24 P 0.00 B 19.07]
t=6337 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.23 P 2.99 B 19.07]
t=6338 A1 observe() -> ok [T 20.23 P 2.99 B 19.07]
t=6338 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.23 P 2.99 B 19.07]
t=6339 A0 observe() -> ok [T 20.23 P 2.99 B 19.07]
t=6339 A1 wait_for(max_ticks=100) -> success [T 20.12 P 2.80 B 19.02]
t=6369 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.11 P 2.80 B 19.02]
t=6370 A0 observe() -> ok [T 22.11 P 2.80 B 19.02]
t=6370 A1 observe() -> ok [T 22.11 P 2.80 B 19.02]
t=6370 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.11 P 2.79 B 19.01]
t=6371 A1 observe() -> ok [T 22.11 P 2.79 B 19.01]
t=6371 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.11 P 2.78 B 19.01]
t=6372 A0 observe() -> ok [T 22.11 P 2.78 B 19.01]
t=6372 A1 advance_ticks(ticks=150) -> pending [T 21.54 P 1.86 B 18.75]
t=6522 A0 observe() -> ok [T 21.54 P 1.86 B 18.75]
t=6522 A1 advance_ticks(ticks=15) -> success [T 21.49 P 1.77 B 18.73]
t=6537 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.48 P 1.76 B 18.73]
t=6538 A0 observe() -> ok [T 21.48 P 1.76 B 18.73]
t=6538 A1 observe() -> ok [T 21.48 P 1.76 B 18.73]
t=6538 A1 advance_ticks(ticks=15) -> success [T 21.43 P 1.67 B 18.70]
t=6553 A0 observe() -> ok [T 21.43 P 1.67 B 18.70]
t=6553 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.42 P 1.67 B 18.70]
t=6554 A0 observe() -> ok [T 21.42 P 1.67 B 18.70]
t=6554 A0 advance_ticks(ticks=120) -> success [T 20.97 P 0.93 B 18.49]
t=6674 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.97 P 0.92 B 18.49]
t=6675 A0 advance_ticks(ticks=15) -> success [T 20.91 P 0.83 B 18.46]
t=6690 A1 observe() -> ok [T 20.91 P 0.83 B 18.46]
t=6690 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.91 P 0.82 B 18.46]
t=6691 A0 advance_ticks(ticks=200) -> pending [T 20.16 P 0.00 B 18.12]
t=6891 A0 advance_ticks(ticks=70) -> success [T 19.90 P 0.00 B 18.00]
t=6961 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.89 P 0.00 B 18.00]
t=6962 A0 advance_ticks(ticks=60) -> pending [T 19.67 P 0.00 B 17.89]
t=7022 A0 advance_ticks(ticks=60) -> success [T 19.44 P 0.00 B 17.79]
t=7082 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.44 P 0.00 B 17.79]
t=7083 A1 observe() -> ok [T 22.44 P 0.00 B 17.79]
t=7083 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.44 P 0.00 B 17.79]
t=7084 A0 observe() -> ok [T 22.44 P 0.00 B 17.79]
t=7084 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.43 P 0.00 B 17.78]
t=7085 A1 observe() -> ok [T 22.43 P 0.00 B 17.78]
t=7085 A1 advance_ticks(ticks=60) -> pending [T 22.21 P 0.00 B 17.68]
t=7145 A1 advance_ticks(ticks=30) -> pending [T 22.09 P 0.00 B 17.63]
t=7175 A1 advance_ticks(ticks=15) -> pending [T 22.04 P 0.00 B 17.60]
t=7190 A1 advance_ticks(ticks=7) -> pending [T 22.01 P 0.00 B 17.59]
t=7197 A1 advance_ticks(ticks=4) -> pending [T 22.00 P 0.00 B 17.58]
t=7201 A1 advance_ticks(ticks=2) -> success [T 21.99 P 0.00 B 17.58]
t=7203 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.99 P 0.00 B 17.58]
t=7204 A0 observe() -> ok [T 23.99 P 0.00 B 17.58]
t=7204 A0 advance_ticks(ticks=70) -> pending [T 23.72 P 0.00 B 17.46]
t=7274 A0 observe() -> ok [T 23.72 P 0.00 B 17.46]
t=7274 A0 gather(resource_type=CryoCrystal) -> started [T 23.72 P 0.00 B 17.46]
t=7275 A1 observe() -> ok [T 23.72 P 0.00 B 17.46]
t=7275 A0 advance_ticks(ticks=15) -> success [T 23.66 P 0.00 B 17.43]
t=7290 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 17.43]
t=7291 A1 observe() -> ok [T 23.66 P 0.00 B 17.43]
t=7291 A0 observe() -> ok [T 23.66 P 0.00 B 17.43]
t=7291 A1 observe() -> ok [T 23.66 P 0.00 B 17.43]
t=7291 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 17.43]
t=7292 A1 advance_ticks(ticks=100) -> pending [T 23.28 P 0.00 B 17.25]
t=7392 A0 observe() -> ok [T 23.28 P 0.00 B 17.25]
t=7392 A0 advance_ticks(ticks=100) -> success [T 22.91 P 0.00 B 17.08]
t=7492 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.90 P 0.00 B 17.08]
t=7493 A1 observe() -> ok [T 22.90 P 0.00 B 17.08]
t=7493 A0 observe() -> ok [T 22.90 P 0.00 B 17.08]
t=7493 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.90 P 0.00 B 17.08]
t=7494 A0 observe() -> ok [T 22.90 P 0.00 B 17.08]
t=7494 A0 advance_ticks(ticks=60) -> finished [T 22.83 P 0.00 B 17.05]
