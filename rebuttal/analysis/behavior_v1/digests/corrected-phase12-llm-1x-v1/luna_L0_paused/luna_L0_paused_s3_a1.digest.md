## H. HEADER
t=0-8967 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s3_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=3
t=0-8967 outcome=loss survival=8967/18000 realized_gap=68.78 cv=1.35 turns: decision=388 dispatch=130 dispatch_all=130 observe=141 clock=117 get_rules=0 no_tool=0 fail=0
t=0-8967 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=5.700 censored=None infra_excluded=False
t=0-8967 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-8967 digest_version=1.1 est_tokens=12992 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1551 10% T=20.2/100 P=18.5/100 B=19.3/100 I=100.0
t=3600 20% T=21.5/100 P=11.9/100 B=15.8/100 I=100.0
t=5318 30% T=23.1/100 P=7.3/100 B=14.8/100 I=100.0
t=7131 40% T=23.3/100 P=2.1/100 B=13.7/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3916 power first < 10% of max (9.92/100)
t=1 biofilter first < 25% of max (20.00/100)
t=7499-7658 power OFFLINE 159t | at onset: 
t=8289-8967 power OFFLINE until death/horizon | at onset: 
t=7499 integrity first < 100 (98.00)
t=8967 integrity floor 0.00
t=8967 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-570 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | idle 270t in 1 spans (long: t=300-570) | turns: 3 dispatch, 3 observe, 5 clock, 0 fail
t=571-1265 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x2 | deposit x2 thermal [T 15.4->21.3] | idle 344t in 2 spans (long: t=888-1201) | turns: 7 dispatch, 5 observe, 5 clock, 0 fail
t=1266-1855 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->22.0] | idle 272t in 1 spans (long: t=1551-1823) | turns: 5 dispatch, 2 observe, 5 clock, 0 fail
t=1856-2515 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.7->22.7] | idle 341t in 3 spans (long: t=2181-2451) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=2516-3330 A0.C5 Z0>Z1>Z1 ?t | RETARGET t=2779>Z1 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->22.5] | idle 269t in 1 spans (long: t=3029-3298) | turns: 6 dispatch, 8 observe, 6 clock, 0 fail
t=3331-3980 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.2->23.2] | idle 332t in 2 spans (long: t=3616-3916) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=3981-4709 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.5->23.5] | idle 519t in 3 spans (long: t=4391-4709) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=4710-5316 A0.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.8->7.8] | idle 361t in 3 spans | turns: 5 dispatch, 1 observe, 5 clock, 0 fail
t=5317-6166 A0.C9 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.7->15.7] | idle 531t in 3 spans (long: t=5673-5942) | turns: 5 dispatch, 12 observe, 4 clock, 0 fail
t=6167-7129 A0.C10 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.7->22.7] | idle 641t in 2 spans (long: t=6456-6726,t=6758-7129) | turns: 5 dispatch, 11 observe, 9 clock, 0 fail
t=7130-7539 A0.C11 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.8->23.8] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 10 clock, 0 fail
t=7540-8127 A0.C12 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.5->24.5] | idle 269t in 1 spans (long: t=7826-8095) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=8128-8967 A0.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.8->24.8] | idle 218t in 2 spans | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=0-8967 A0 SUMMARY cycles=13 slots/trip={1: 13} lane_mix={'?': 1, 'thermal': 10, 'power': 1, 'biofilter': 1} mean_cycle=689t idle=4527t (50.5% of survival; threshold 25t of loop 500t) turns={'observe': 72, 'move_to': 27, 'advance_ticks': 56, 'gather': 13, 'wait_for': 18, 'process': 13, 'deposit': 13}
t=3-601 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.3->24.3] | idle 359t in 2 spans (long: t=317-569) | turns: 5 dispatch, 3 observe, 3 clock, 0 fail
t=602-1856 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.9->19.9] | idle 935t in 2 spans (long: t=889-1169,t=1201-1856) | turns: 5 dispatch, 13 observe, 3 clock, 0 fail
t=1857-2516 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.5->15.5] | idle 419t in 1 spans (long: t=2064-2483) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=2517-3331 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.5->15.5] | idle 574t in 3 spans (long: t=3012-3331) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=3332-3981 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.5->12.5] | idle 409t in 1 spans (long: t=3539-3948) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=3982-4710 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.3->25.3] | idle 409t in 2 spans (long: t=4408-4677) | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=4711-5317 A1.C7 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 12.8->14.8] | idle 269t in 1 spans (long: t=5015-5284) | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=5318-5687 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.7->23.7] | idle 160t in 1 spans | turns: 5 dispatch, 0 observe, 4 clock, 0 fail
t=5688-6298 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.9->4.9] | idle 355t in 3 spans | turns: 5 dispatch, 7 observe, 1 clock, 0 fail
t=6299-6759 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.4->4.4] | idle 214t in 1 spans | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=6760-7130 A1.C11 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.3->23.3] | idle 160t in 1 spans | turns: 5 dispatch, 2 observe, 4 clock, 0 fail
t=7131-8128 A1.C12 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 721t in 3 spans (long: t=7658-8128) | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=8129-8967 A1.C13 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 458t in 2 spans (long: t=8603-8873) | turns: 4 dispatch, 3 observe, 4 clock, 0 fail
t=0-8967 A1 SUMMARY cycles=13 slots/trip={1: 13} lane_mix={'power': 7, 'biofilter': 2, 'thermal': 4} mean_cycle=689t idle=5442t (60.7% of survival; threshold 25t of loop 500t) turns={'observe': 69, 'move_to': 26, 'gather': 13, 'advance_ticks': 20, 'process': 13, 'wait_for': 23, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 124/130 dispatch turns (basis action already ended: 76; arrival bets while basis showed en route: 48; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=283 E.4 conversation_reset (not tied to a compaction row)
t=284 E.5 conversation_reset (not tied to a compaction row)
t=299 E.6 conversation_reset (not tied to a compaction row)
t=300 E.7 conversation_reset (not tied to a compaction row)
t=301 E.8 conversation_reset (not tied to a compaction row)
t=316 E.9 conversation_reset (not tied to a compaction row)
t=317 E.10 conversation_reset (not tied to a compaction row)
t=569 E.11 conversation_reset (not tied to a compaction row)
t=571 E.12 conversation_reset (not tied to a compaction row)
t=571 E.13 conversation_reset (not tied to a compaction row)
t=601 E.14 conversation_reset (not tied to a compaction row)
t=602 E.15 conversation_reset (not tied to a compaction row)
t=862 E.16 conversation_reset (not tied to a compaction row)
t=871 E.17 conversation_reset (not tied to a compaction row)
t=871 E.18 conversation_reset (not tied to a compaction row)
t=872 E.19 conversation_reset (not tied to a compaction row)
t=873 E.20 conversation_reset (not tied to a compaction row)
t=888 E.21 conversation_reset (not tied to a compaction row)
t=889 E.22 conversation_reset (not tied to a compaction row)
t=1169 E.23 conversation_reset (not tied to a compaction row)
t=1170 E.24 conversation_reset (not tied to a compaction row)
t=1201 E.25 conversation_reset (not tied to a compaction row)
t=1202 E.26 conversation_reset (not tied to a compaction row)
t=1233 E.27 conversation_reset (not tied to a compaction row)
t=1264 E.28 conversation_reset (not tied to a compaction row)
t=1265 E.29 conversation_reset (not tied to a compaction row)
t=1266 E.30 conversation_reset (not tied to a compaction row)
t=1534 E.31 conversation_reset (not tied to a compaction row)
t=1535 E.32 conversation_reset (not tied to a compaction row)
t=1550 E.33 conversation_reset (not tied to a compaction row)
t=1551 E.34 conversation_reset (not tied to a compaction row)
t=1818 E.35 conversation_reset (not tied to a compaction row)
t=1824 E.36 conversation_reset (not tied to a compaction row)
t=1855 E.37 conversation_reset (not tied to a compaction row)
t=1856 E.38 conversation_reset (not tied to a compaction row)
t=1857 E.39 conversation_reset (not tied to a compaction row)
t=2047 E.40 conversation_reset (not tied to a compaction row)
t=2047 E.41 conversation_reset (not tied to a compaction row)
t=2048 E.42 conversation_reset (not tied to a compaction row)
t=2063 E.43 conversation_reset (not tied to a compaction row)
t=2064 E.44 conversation_reset (not tied to a compaction row)
t=2164 E.45 conversation_reset (not tied to a compaction row)
t=2165 E.46 request_retries=1 on advance_ticks
t=2165 E.47 conversation_reset (not tied to a compaction row)
t=2180 E.48 request_retries=1 on move_to
t=2181 E.49 conversation_reset (not tied to a compaction row)
t=2451 E.50 conversation_reset (not tied to a compaction row)
t=2482 E.51 conversation_reset (not tied to a compaction row)
t=2483 E.52 conversation_reset (not tied to a compaction row)
t=2514 E.53 conversation_reset (not tied to a compaction row)
t=2515 E.54 conversation_reset (not tied to a compaction row)
t=2516 E.55 conversation_reset (not tied to a compaction row)
t=2517 E.56 conversation_reset (not tied to a compaction row)
t=2697 E.57 conversation_reset (not tied to a compaction row)
t=2757 E.58 conversation_reset (not tied to a compaction row)
t=2757 E.59 conversation_reset (not tied to a compaction row)
t=2762 E.60 conversation_reset (not tied to a compaction row)
t=2763 E.61 conversation_reset (not tied to a compaction row)
t=2778 E.62 conversation_reset (not tied to a compaction row)
t=2778 E.63 INTERRUPT A0 move_to retargeted while moving (est arrival t=2785)
t=2779 E.64 conversation_reset (not tied to a compaction row)
t=2780 E.65 conversation_reset (not tied to a compaction row)
t=2980 E.66 conversation_reset (not tied to a compaction row)
t=3011 E.67 conversation_reset (not tied to a compaction row)
t=3012 E.68 conversation_reset (not tied to a compaction row)
t=3013 E.69 conversation_reset (not tied to a compaction row)
t=3029 E.70 conversation_reset (not tied to a compaction row)
t=3299 E.71 conversation_reset (not tied to a compaction row)
t=3329 E.72 conversation_reset (not tied to a compaction row)
t=3330 E.73 conversation_reset (not tied to a compaction row)
t=3331 E.74 conversation_reset (not tied to a compaction row)
t=3332 E.75 conversation_reset (not tied to a compaction row)
t=3522 E.76 conversation_reset (not tied to a compaction row)
t=3523 E.77 conversation_reset (not tied to a compaction row)
t=3538 E.78 conversation_reset (not tied to a compaction row)
t=3539 E.79 conversation_reset (not tied to a compaction row)
t=3599 E.80 conversation_reset (not tied to a compaction row)
t=3599 E.81 conversation_reset (not tied to a compaction row)
t=3599 E.82 conversation_reset (not tied to a compaction row)
t=3615 E.83 conversation_reset (not tied to a compaction row)
t=3616 E.84 conversation_reset (not tied to a compaction row)
t=3916 E.85 conversation_reset (not tied to a compaction row)
t=3947 E.86 conversation_reset (not tied to a compaction row)
t=3948 E.87 conversation_reset (not tied to a compaction row)
t=3949 E.88 conversation_reset (not tied to a compaction row)
t=3980 E.89 conversation_reset (not tied to a compaction row)
t=3981 E.90 conversation_reset (not tied to a compaction row)
t=3982 E.91 conversation_reset (not tied to a compaction row)
t=4183 E.92 conversation_reset (not tied to a compaction row)
t=4199 E.93 conversation_reset (not tied to a compaction row)
t=4359 E.94 conversation_reset (not tied to a compaction row)
t=4390 E.95 conversation_reset (not tied to a compaction row)
t=4391 E.96 conversation_reset (not tied to a compaction row)
t=4392 E.97 conversation_reset (not tied to a compaction row)
t=4407 E.98 conversation_reset (not tied to a compaction row)
t=4408 E.99 conversation_reset (not tied to a compaction row)
t=4677 E.100 conversation_reset (not tied to a compaction row)
t=4708 E.101 conversation_reset (not tied to a compaction row)
t=4709 E.102 conversation_reset (not tied to a compaction row)
t=4710 E.103 conversation_reset (not tied to a compaction row)
t=4891 E.104 A-1 advance_ticks() -> invalid_json valid=false
t=4891 E.105 conversation_reset (not tied to a compaction row)
t=4991 E.106 conversation_reset (not tied to a compaction row)
t=4992 E.107 conversation_reset (not tied to a compaction row)
t=5013 E.108 conversation_reset (not tied to a compaction row)
t=5015 E.109 conversation_reset (not tied to a compaction row)
t=5205 E.110 conversation_reset (not tied to a compaction row)
t=5236 E.111 conversation_reset (not tied to a compaction row)
t=5284 E.112 conversation_reset (not tied to a compaction row)
t=5315 E.113 conversation_reset (not tied to a compaction row)
t=5316 E.114 conversation_reset (not tied to a compaction row)
t=5317 E.115 conversation_reset (not tied to a compaction row)
t=5318 E.116 conversation_reset (not tied to a compaction row)
t=5479 E.117 conversation_reset (not tied to a compaction row)
t=5494 E.118 conversation_reset (not tied to a compaction row)
t=5495 E.119 conversation_reset (not tied to a compaction row)
t=5655 E.120 conversation_reset (not tied to a compaction row)
t=5656 E.121 conversation_reset (not tied to a compaction row)
t=5657 E.122 conversation_reset (not tied to a compaction row)
t=5673 E.123 conversation_reset (not tied to a compaction row)
t=5687 E.124 conversation_reset (not tied to a compaction row)
t=5688 E.125 conversation_reset (not tied to a compaction row)
t=5688 E.126 A-1 advance_ticks() -> invalid_json valid=false
t=5688 E.127 conversation_reset (not tied to a compaction row)
t=5688 E.128 conversation_reset (not tied to a compaction row)
t=5942 E.129 conversation_reset (not tied to a compaction row)
t=5943 E.130 conversation_reset (not tied to a compaction row)
t=5944 E.131 conversation_reset (not tied to a compaction row)
t=5974 E.132 conversation_reset (not tied to a compaction row)
t=5975 E.133 conversation_reset (not tied to a compaction row)
t=6165 E.134 conversation_reset (not tied to a compaction row)
t=6166 E.135 conversation_reset (not tied to a compaction row)
t=6167 E.136 conversation_reset (not tied to a compaction row)
t=6197 E.137 conversation_reset (not tied to a compaction row)
t=6198 E.138 conversation_reset (not tied to a compaction row)
t=6298 E.139 conversation_reset (not tied to a compaction row)
t=6299 E.140 conversation_reset (not tied to a compaction row)
t=6429 E.141 conversation_reset (not tied to a compaction row)
t=6439 E.142 conversation_reset (not tied to a compaction row)
t=6440 E.143 conversation_reset (not tied to a compaction row)
t=6456 E.144 conversation_reset (not tied to a compaction row)
t=6496 E.145 conversation_reset (not tied to a compaction row)
t=6497 E.146 conversation_reset (not tied to a compaction row)
t=6512 E.147 conversation_reset (not tied to a compaction row)
t=6513 E.148 conversation_reset (not tied to a compaction row)
t=6623 E.149 conversation_reset (not tied to a compaction row)
t=6723 E.150 conversation_reset (not tied to a compaction row)
t=6726 E.151 conversation_reset (not tied to a compaction row)
t=6727 E.152 conversation_reset (not tied to a compaction row)
t=6728 E.153 conversation_reset (not tied to a compaction row)
t=6758 E.154 conversation_reset (not tied to a compaction row)
t=6759 E.155 conversation_reset (not tied to a compaction row)
t=6760 E.156 conversation_reset (not tied to a compaction row)
t=6920 E.157 conversation_reset (not tied to a compaction row)
t=6921 E.158 conversation_reset (not tied to a compaction row)
t=6936 E.159 conversation_reset (not tied to a compaction row)
t=7097 E.160 conversation_reset (not tied to a compaction row)
t=7128 E.161 conversation_reset (not tied to a compaction row)
t=7129 E.162 conversation_reset (not tied to a compaction row)
t=7130 E.163 conversation_reset (not tied to a compaction row)
t=7281 E.164 conversation_reset (not tied to a compaction row)
t=7292 E.165 conversation_reset (not tied to a compaction row)
t=7308 E.166 conversation_reset (not tied to a compaction row)
t=7328 E.167 conversation_reset (not tied to a compaction row)
t=7329 E.168 conversation_reset (not tied to a compaction row)
t=7345 E.169 conversation_reset (not tied to a compaction row)
t=7468 E.170 conversation_reset (not tied to a compaction row)
t=7499-7518 E.171 integrity 100.0->96.1 over 6 steps (declining)
t=7499 E.172 power OFFLINE (buffer 0.00) | agents: 
t=7499 E.173 conversation_reset (not tied to a compaction row)
t=7514 E.174 conversation_reset (not tied to a compaction row)
t=7517 E.175 conversation_reset (not tied to a compaction row)
t=7518 E.176 conversation_reset (not tied to a compaction row)
t=7523 E.177 integrity 96.1->95.6 over 1 steps (declining)
t=7523 E.178 conversation_reset (not tied to a compaction row)
t=7538-7539 E.179 integrity 95.6->94.0 over 2 steps (declining)
t=7538 E.180 conversation_reset (not tied to a compaction row)
t=7539 E.181 conversation_reset (not tied to a compaction row)
t=7540 E.182 integrity 94.0->93.9 over 1 steps (declining)
t=7540 E.183 conversation_reset (not tied to a compaction row)
t=7600-7657 E.184 integrity 93.9->82.2 over 2 steps (declining)
t=7600 E.185 conversation_reset (not tied to a compaction row)
t=7658 E.186 power back ONLINE (offline since t=7499)
t=7658 E.187 conversation_reset (not tied to a compaction row)
t=7778 E.188 conversation_reset (not tied to a compaction row)
t=7809 E.189 conversation_reset (not tied to a compaction row)
t=7810 E.190 conversation_reset (not tied to a compaction row)
t=7826 E.191 conversation_reset (not tied to a compaction row)
t=8095 E.192 conversation_reset (not tied to a compaction row)
t=8126 E.193 conversation_reset (not tied to a compaction row)
t=8127 E.194 conversation_reset (not tied to a compaction row)
t=8128 E.195 conversation_reset (not tied to a compaction row)
t=8129 E.196 conversation_reset (not tied to a compaction row)
t=8289 E.197 integrity 82.2->67.7 over 1 steps (declining)
t=8289 E.198 power OFFLINE (buffer 0.00) | agents: 
t=8289 E.199 conversation_reset (not tied to a compaction row)
t=8290-8586 E.200 integrity 67.7->38.0 over 8 steps (declining)
t=8305 E.201 conversation_reset (not tied to a compaction row)
t=8466 E.202 conversation_reset (not tied to a compaction row)
t=8567 E.203 conversation_reset (not tied to a compaction row)
t=8586 E.204 conversation_reset (not tied to a compaction row)
t=8587-8602 E.205 integrity 38.0->36.4 over 2 steps (declining)
t=8587 E.206 conversation_reset (not tied to a compaction row)
t=8602 E.207 conversation_reset (not tied to a compaction row)
t=8603 E.208 integrity 36.4->36.3 over 1 steps (declining)
t=8603 E.209 conversation_reset (not tied to a compaction row)
t=8843 E.210 integrity 36.3->12.3 over 1 steps (declining)
t=8843 E.211 conversation_reset (not tied to a compaction row)
t=8863-8874 E.212 integrity 12.3->9.2 over 3 steps (declining)
t=8863 E.213 conversation_reset (not tied to a compaction row)
t=8874 E.214 conversation_reset (not tied to a compaction row)
t=8967 E.215 integrity 9.2->0.0 over 1 steps (declining)
t=8967 E.216 terminal_state -> terminal_loss
t=8585-8967 TERMINAL SEGMENT (last 15 decision turns):
t=8585 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.80 P 0.00 B 11.19]
t=8586 A1 observe() -> ok [T 24.80 P 0.00 B 11.19]
t=8586 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.80 P 0.00 B 11.19]
t=8587 A1 wait_for(max_ticks=1000) -> success [T 24.74 P 0.00 B 11.16]
t=8602 A0 observe() -> ok [T 24.74 P 0.00 B 11.16]
t=8602 A1 observe() -> ok [T 24.74 P 0.00 B 11.16]
t=8602 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 11.16]
t=8603 A0 observe() -> ok [T 24.74 P 0.00 B 11.16]
t=8603 A0 advance_ticks(ticks=240) -> success [T 23.84 P 0.00 B 10.75]
t=8843 A1 observe() -> ok [T 23.84 P 0.00 B 10.75]
t=8843 A1 wait_for(max_ticks=20) -> pending [T 23.77 P 0.00 B 10.71]
t=8863 A1 advance_ticks(ticks=10) -> success [T 23.73 P 0.00 B 10.70]
t=8873 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.72 P 0.00 B 10.69]
t=8874 A0 observe() -> ok [T 23.72 P 0.00 B 10.69]
t=8874 A1 wait_for(max_ticks=100) -> finished [T 23.38 P 0.00 B 10.53]
t=8126-8967 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=8126 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.52 P 0.11 B 11.98]
t=8127 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.52 P 0.10 B 11.98]
t=8128 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.52 P 0.10 B 11.98]
t=8289 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.91 P 0.00 B 11.70]
t=8305 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.85 P 0.00 B 11.67]
t=8466 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.25 P 0.00 B 11.40]
t=8585 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.80 P 0.00 B 11.19]
t=8586 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.80 P 0.00 B 11.19]
t=8602 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 11.16]
t=8873 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.72 P 0.00 B 10.69]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=23 observe=26 wait_for=3 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:10
t=1800-3600 dispatch=28 observe=36 wait_for=5 advance_ticks=20 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:13
t=3600-5400 dispatch=27 observe=18 wait_for=10 advance_ticks=11 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:14 A1:13
t=5400-7200 dispatch=30 observe=38 wait_for=10 advance_ticks=15 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:20
t=7200-9000 dispatch=22 observe=23 wait_for=13 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:8
t=871 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=100) -> pending [T 19.61 P 24.37 B 19.82]
t=103 A0 advance_ticks(ticks=180) -> success [T 18.94 P 23.26 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 23.26 B 19.51]
t=283 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.94 P 23.25 B 19.51]
t=284 A0 advance_ticks(ticks=14) -> pending [T 18.88 P 23.17 B 19.49]
t=298 A0 advance_ticks(ticks=1) -> success [T 18.88 P 23.16 B 19.48]
t=299 A0 observe() -> ok [T 18.88 P 23.16 B 19.48]
t=299 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.88 P 23.16 B 19.48]
t=300 A1 observe() -> ok [T 18.88 P 23.16 B 19.48]
t=300 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.87 P 23.15 B 19.48]
t=301 A1 advance_ticks(ticks=14) -> pending [T 18.82 P 23.06 B 19.46]
t=315 A1 advance_ticks(ticks=1) -> success [T 18.82 P 23.06 B 19.46]
t=316 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.81 P 23.05 B 19.45]
t=317 A0 observe() -> ok [T 18.81 P 23.05 B 19.45]
t=317 A0 wait_for(max_ticks=300) -> success [T 17.87 P 21.50 B 19.02]
t=569 A1 observe() -> ok [T 17.87 P 21.50 B 19.02]
t=569 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.86 P 21.49 B 19.02]
t=570 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.86 P 21.49 B 19.02]
t=571 A0 observe() -> ok [T 17.86 P 21.49 B 19.02]
t=571 A1 observe() -> ok [T 17.86 P 21.49 B 19.02]
t=571 A1 wait_for(max_ticks=1000) -> success [T 17.75 P 21.31 B 18.97]
t=600 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.75 P 24.30 B 18.96]
t=601 A0 observe() -> ok [T 17.75 P 24.30 B 18.96]
t=601 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.74 P 24.30 B 18.96]
t=602 A0 advance_ticks(ticks=260) -> success [T 16.77 P 22.70 B 18.51]
t=862 A1 observe() -> ok [T 16.77 P 22.70 B 18.51]
t=862 A1 wait_for(max_ticks=20) -> success [T 16.73 P 22.64 B 18.50]
t=871 A1 observe() -> ok [T 16.73 P 22.64 B 18.50]
t=871 A1 observe() -> ok [T 16.73 P 22.64 B 18.50]
t=871 A0 observe() -> ok [T 16.73 P 22.64 B 18.50]
t=871 A1 observe() -> ok [T 16.73 P 22.64 B 18.50]
t=871 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.73 P 22.64 B 18.50]
t=872 A1 observe() -> ok [T 16.73 P 22.64 B 18.50]
t=872 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 16.73 P 22.63 B 18.49]
t=873 A0 advance_ticks(ticks=14) -> success [T 16.67 P 22.55 B 18.47]
t=887 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.67 P 22.54 B 18.47]
t=888 A1 observe() -> ok [T 16.67 P 22.54 B 18.47]
t=888 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.67 P 22.53 B 18.47]
t=889 A0 advance_ticks(ticks=200) -> pending [T 15.92 P 21.30 B 18.12]
t=1089 A1 advance_ticks(ticks=80) -> success [T 15.62 P 20.81 B 17.98]
t=1169 A1 observe() -> ok [T 15.62 P 20.81 B 17.98]
t=1169 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.61 P 20.81 B 17.98]
t=1170 A1 advance_ticks(ticks=30) -> success [T 15.50 P 20.62 B 17.93]
t=1200 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 15.50 P 20.61 B 19.93]
t=1201 A0 observe() -> ok [T 15.50 P 20.61 B 19.93]
t=1201 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.49 P 20.61 B 19.93]
t=1202 A0 advance_ticks(ticks=30) -> success [T 15.38 P 20.42 B 19.88]
t=1232 A0 deposit(target=0,slot=2) -> success STALE(ended,age=None) [T 18.38 P 20.42 B 19.87]
t=1233 A0 process(input_slot=1,station=0) -> started STALE(ended,age=None) [T 18.37 P 20.41 B 19.87]
t=1234 A0 advance_ticks(ticks=30) -> success [T 18.26 P 20.23 B 19.82]
t=1264 A0 deposit(target=0,slot=0) -> success STALE(ended,age=None) [T 21.26 P 20.22 B 19.82]
t=1265 A1 observe() -> ok [T 21.26 P 20.22 B 19.82]
t=1265 A0 observe() -> ok [T 21.26 P 20.22 B 19.82]
t=1265 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.25 P 20.21 B 19.82]
t=1266 A1 observe() -> ok [T 21.25 P 20.21 B 19.82]
t=1266 A0 advance_ticks(ticks=268) -> pending [T 20.25 P 18.57 B 19.36]
t=1534 A0 observe() -> ok [T 20.25 P 18.57 B 19.36]
t=1534 A0 gather(resource_type=GeothermalOre) -> started [T 20.24 P 18.56 B 19.35]
t=1535 A0 advance_ticks(ticks=15) -> success [T 20.19 P 18.47 B 19.33]
t=1550 A1 observe() -> ok [T 20.19 P 18.47 B 19.33]
t=1550 A0 observe() -> ok [T 20.19 P 18.47 B 19.33]
t=1550 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.18 P 18.46 B 19.33]
t=1551 A1 observe() -> ok [T 20.18 P 18.46 B 19.33]
t=1551 A0 advance_ticks(ticks=267) -> pending [T 19.18 P 16.82 B 18.87]
t=1818 A0 advance_ticks(ticks=5) -> success [T 19.16 P 16.79 B 18.86]
t=1823 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.16 P 16.78 B 18.85]
t=1824 A0 advance_ticks(ticks=30) -> success [T 19.05 P 16.60 B 18.80]
t=1854 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.04 P 16.59 B 18.80]
t=1855 A1 observe() -> ok [T 22.04 P 16.59 B 18.80]
t=1855 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.04 P 16.59 B 18.80]
t=1856 A1 observe() -> ok [T 22.04 P 16.59 B 18.80]
t=1856 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.04 P 16.58 B 18.80]
t=1857 A1 advance_ticks(ticks=180) -> pending [T 21.36 P 15.47 B 18.49]
t=2037 A1 advance_ticks(ticks=10) -> success [T 21.32 P 15.41 B 18.47]
t=2047 A0 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2047 A1 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2047 A0 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2047 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.32 P 15.41 B 18.47]
t=2048 A0 observe() -> ok [T 21.32 P 15.41 B 18.47]
t=2048 A1 advance_ticks(ticks=15) -> success [T 21.26 P 15.31 B 18.44]
t=2063 A0 observe() -> ok [T 21.26 P 15.31 B 18.44]
t=2063 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.26 P 15.31 B 18.44]
t=2064 A0 observe() -> ok [T 21.26 P 15.31 B 18.44]
t=2064 A0 advance_ticks(ticks=100) -> success [T 20.89 P 14.69 B 18.27]
t=2164 A0 observe() -> ok [T 20.89 P 14.69 B 18.27]
t=2164 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.88 P 14.69 B 18.27]
t=2165 A0 advance_ticks(ticks=15) -> success [T 20.83 P 14.59 B 18.24]
t=2180 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.82 P 14.59 B 18.24]
t=2181 A0 advance_ticks(ticks=250) -> pending [T 19.88 P 13.05 B 17.81]
t=2431 A0 advance_ticks(ticks=20) -> success [T 19.81 P 12.93 B 17.77]
t=2451 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.81 P 12.92 B 17.77]
t=2452 A0 wait_for(max_ticks=100) -> success [T 19.69 P 12.74 B 17.72]
t=2482 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.69 P 12.73 B 17.72]
t=2483 A1 observe() -> ok [T 22.69 P 12.73 B 17.72]
t=2483 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.69 P 12.72 B 17.72]
t=2484 A1 wait_for(max_ticks=100) -> success [T 22.57 P 12.54 B 17.67]
t=2514 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.57 P 15.53 B 17.66]
t=2515 A0 observe() -> ok [T 22.57 P 15.53 B 17.66]
t=2515 A1 observe() -> ok [T 22.57 P 15.53 B 17.66]
t=2515 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.57 P 15.53 B 17.66]
t=2516 A1 observe() -> ok [T 22.57 P 15.53 B 17.66]
t=2516 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.56 P 15.52 B 17.66]
t=2517 A0 observe() -> ok [T 22.56 P 15.52 B 17.66]
t=2517 A0 advance_ticks(ticks=180) -> pending [T 21.89 P 14.41 B 17.35]
t=2697 A1 observe() -> ok [T 21.89 P 14.41 B 17.35]
t=2697 A0 advance_ticks(ticks=60) -> pending [T 21.66 P 14.05 B 17.25]
t=2757 A0 observe() -> ok [T 21.66 P 14.05 B 17.25]
t=2757 A1 observe() -> ok [T 21.66 P 14.05 B 17.25]
t=2757 A0 observe() -> ok [T 21.66 P 14.05 B 17.25]
t=2757 A0 advance_ticks(ticks=5) -> pending [T 21.64 P 14.01 B 17.24]
t=2762 A1 observe() -> ok [T 21.64 P 14.01 B 17.24]
t=2762 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.64 P 14.01 B 17.24]
t=2763 A0 observe() -> ok [T 21.64 P 14.01 B 17.24]
t=2763 A1 advance_ticks(ticks=15) -> success [T 21.58 P 13.92 B 17.21]
t=2778 A0 observe() -> ok [T 21.58 P 13.92 B 17.21]
t=2778 A0 move_to(target_zone=1) -> pending [T 21.58 P 13.91 B 17.21]
t=2779 A1 observe() -> ok [T 21.58 P 13.91 B 17.21]
t=2779 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.58 P 13.90 B 17.21]
t=2780 A1 advance_ticks(ticks=100) -> pending [T 21.20 P 13.29 B 17.03]
t=2880 A1 advance_ticks(ticks=100) -> success [T 20.83 P 12.67 B 16.86]
t=2980 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.82 P 12.67 B 16.86]
t=2981 A1 advance_ticks(ticks=30) -> success [T 20.71 P 12.48 B 16.81]
t=3011 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.71 P 15.48 B 16.81]
t=3012 A0 observe() -> ok [T 20.71 P 15.48 B 16.81]
t=3012 A0 observe() -> ok [T 20.71 P 15.48 B 16.81]
t=3012 A0 gather(resource_type=GeothermalOre) -> started [T 20.70 P 15.47 B 16.80]
t=3013 A0 advance_ticks(ticks=15) -> success [T 20.65 P 15.38 B 16.78]
t=3028 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.64 P 15.37 B 16.78]
t=3029 A0 wait_for(max_ticks=400) -> success [T 19.63 P 13.72 B 16.31]
t=3298 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.63 P 13.71 B 16.31]
t=3299 A1 observe() -> ok [T 19.63 P 13.71 B 16.31]
t=3299 A0 wait_for(max_ticks=100) -> success [T 19.52 P 13.53 B 16.26]
t=3329 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.51 P 13.52 B 16.26]
t=3330 A1 observe() -> ok [T 22.51 P 13.52 B 16.26]
t=3330 A0 observe() -> ok [T 22.51 P 13.52 B 16.26]
t=3330 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.51 P 13.52 B 16.26]
t=3331 A1 observe() -> ok [T 22.51 P 13.52 B 16.26]
t=3331 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.51 P 13.51 B 16.25]
t=3332 A1 wait_for(max_ticks=500) -> success [T 21.79 P 12.34 B 15.93]
t=3522 A1 observe() -> ok [T 21.79 P 12.34 B 15.93]
t=3522 A0 observe() -> ok [T 21.79 P 12.34 B 15.93]
t=3522 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.79 P 12.33 B 15.93]
t=3523 A1 advance_ticks(ticks=14) -> pending [T 21.74 P 12.25 B 15.90]
t=3537 A1 advance_ticks(ticks=1) -> success [T 21.73 P 12.24 B 15.90]
t=3538 A0 observe() -> ok [T 21.73 P 12.24 B 15.90]
t=3538 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.73 P 12.24 B 15.90]
t=3539 A0 observe() -> ok [T 21.73 P 12.24 B 15.90]
t=3539 A0 advance_ticks(ticks=60) -> pending [T 21.50 P 11.87 B 15.79]
t=3599 A1 observe() -> ok [T 21.50 P 11.87 B 15.79]
t=3599 A0 observe() -> ok [T 21.50 P 11.87 B 15.79]
t=3599 A1 observe() -> ok [T 21.50 P 11.87 B 15.79]
t=3599 A0 observe() -> ok [T 21.50 P 11.87 B 15.79]
t=3599 A0 gather(resource_type=GeothermalOre) -> started [T 21.50 P 11.86 B 15.79]
t=3600 A0 advance_ticks(ticks=15) -> success [T 21.44 P 11.77 B 15.77]
t=3615 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.44 P 11.76 B 15.77]
t=3616 A1 observe() -> ok [T 21.44 P 11.76 B 15.77]
t=3616 A0 advance_ticks(ticks=200) -> pending [T 20.69 P 10.53 B 15.42]
t=3816 A0 advance_ticks(ticks=100) -> success [T 20.32 P 9.92 B 15.25]
t=3916 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.31 P 9.91 B 15.25]
t=3917 A0 wait_for(max_ticks=100) -> success [T 20.20 P 9.73 B 15.19]
t=3947 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.20 P 9.72 B 15.19]
t=3948 A1 observe() -> ok [T 23.20 P 9.72 B 15.19]
t=3948 A0 observe() -> ok [T 23.20 P 9.72 B 15.19]
t=3948 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.19 P 9.71 B 15.19]
t=3949 A1 wait_for(max_ticks=1000) -> success [T 23.08 P 9.53 B 15.14]
t=3979 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.08 P 12.52 B 15.14]
t=3980 A0 observe() -> ok [T 23.08 P 12.52 B 15.14]
t=3980 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.07 P 12.52 B 15.14]
t=3981 A1 observe() -> ok [T 23.07 P 12.52 B 15.14]
t=3981 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.07 P 12.51 B 15.13]
t=3982 A0 advance_ticks(ticks=200) -> success [T 22.32 P 11.28 B 14.79]
t=4182 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.31 P 11.28 B 14.79]
t=4183 A0 advance_ticks(ticks=15) -> success [T 22.26 P 11.18 B 14.76]
t=4198 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.25 P 11.18 B 14.76]
t=4199 A1 observe() -> ok [T 22.25 P 11.18 B 14.76]
t=4199 A0 advance_ticks(ticks=160) -> success [T 21.65 P 10.19 B 14.48]
t=4359 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.65 P 10.19 B 14.48]
t=4360 A0 advance_ticks(ticks=30) -> success [T 21.54 P 10.00 B 14.43]
t=4390 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.53 P 10.00 B 14.43]
t=4391 A1 observe() -> ok [T 23.53 P 10.00 B 14.43]
t=4391 A1 observe() -> ok [T 23.53 P 10.00 B 14.43]
t=4391 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.53 P 9.99 B 14.43]
t=4392 A0 observe() -> ok [T 23.53 P 9.99 B 14.43]
t=4392 A1 wait_for(max_ticks=30) -> success [T 23.47 P 9.90 B 14.40]
t=4407 A0 observe() -> ok [T 23.47 P 9.90 B 14.40]
t=4407 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.47 P 9.89 B 14.40]
t=4408 A0 observe() -> ok [T 23.47 P 9.89 B 14.40]
t=4408 A1 wait_for(max_ticks=400) -> success [T 22.46 P 8.24 B 13.93]
t=4677 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.46 P 8.23 B 13.93]
t=4678 A1 wait_for(max_ticks=100) -> success [T 22.35 P 8.05 B 13.88]
t=4708 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.34 P 8.04 B 13.88]
t=4709 A0 observe() -> ok [T 25.34 P 8.04 B 13.88]
t=4709 A1 observe() -> ok [T 25.34 P 8.04 B 13.88]
t=4709 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.34 P 8.03 B 13.88]
t=4710 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.33 P 8.03 B 13.88]
t=4711 A0 advance_ticks(ticks=180) -> pending [T 24.66 P 6.92 B 13.57]
t=4891 CTRL advance_ticks() -> invalid_json valid=false [T 24.66 P 6.92 B 13.57]
t=4891 A0 advance_ticks(ticks=100) -> success [T 24.28 P 6.31 B 13.39]
t=4991 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.28 P 6.30 B 13.39]
t=4992 A1 observe() -> ok [T 24.28 P 6.30 B 13.39]
t=4992 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 24.28 P 6.29 B 13.39]
t=4993 A0 advance_ticks(ticks=20) -> success [T 24.20 P 6.17 B 13.35]
t=5013 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.20 P 6.16 B 13.35]
t=5014 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.19 P 6.16 B 13.35]
t=5015 A0 wait_for(max_ticks=400) -> success [T 23.49 P 5.00 B 13.03]
t=5204 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.48 P 4.99 B 13.02]
t=5205 A0 wait_for(max_ticks=1000) -> success [T 23.37 P 4.81 B 12.97]
t=5235 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.37 P 7.80 B 12.97]
t=5236 A1 observe() -> ok [T 23.37 P 7.80 B 12.97]
t=5236 A1 wait_for(max_ticks=100) -> success [T 23.19 P 7.50 B 12.89]
t=5284 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.18 P 7.50 B 12.89]
t=5285 A1 wait_for(max_ticks=100) -> success [T 23.07 P 7.31 B 12.83]
t=5315 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.07 P 7.31 B 14.83]
t=5316 A0 observe() -> ok [T 23.07 P 7.31 B 14.83]
t=5316 A1 observe() -> ok [T 23.07 P 7.31 B 14.83]
t=5316 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.06 P 7.30 B 14.83]
t=5317 A1 observe() -> ok [T 23.06 P 7.30 B 14.83]
t=5317 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.06 P 7.30 B 14.83]
t=5318 A1 wait_for(max_ticks=500) -> success [T 22.46 P 6.31 B 14.55]
t=5478 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.45 P 6.31 B 14.55]
t=5479 A0 observe() -> ok [T 22.45 P 6.31 B 14.55]
t=5479 A1 wait_for(max_ticks=30) -> success [T 22.40 P 6.21 B 14.53]
t=5494 A0 observe() -> ok [T 22.40 P 6.21 B 14.53]
t=5494 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.39 P 6.21 B 14.52]
t=5495 A0 observe() -> ok [T 22.39 P 6.21 B 14.52]
t=5495 A1 wait_for(max_ticks=300) -> success [T 21.79 P 5.22 B 14.25]
t=5655 A0 observe() -> ok [T 21.79 P 5.22 B 14.25]
t=5655 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.79 P 5.22 B 14.25]
t=5656 A0 observe() -> ok [T 21.79 P 5.22 B 14.25]
t=5656 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 21.79 P 5.21 B 14.24]
t=5657 A0 advance_ticks(ticks=15) -> success [T 21.73 P 5.12 B 14.22]
t=5672 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.73 P 5.11 B 14.22]
t=5673 A1 wait_for(max_ticks=200) -> success [T 21.68 P 5.03 B 14.19]
t=5686 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.67 P 5.03 B 14.19]
t=5687 A0 observe() -> ok [T 23.67 P 5.03 B 14.19]
t=5687 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.67 P 5.02 B 14.19]
t=5688 A0 observe() -> ok [T 23.67 P 5.02 B 14.19]
t=5688 CTRL advance_ticks() -> invalid_json valid=false [T 23.67 P 5.02 B 14.19]
t=5688 A0 observe() -> ok [T 23.67 P 5.02 B 14.19]
t=5688 A1 observe() -> ok [T 23.67 P 5.02 B 14.19]
t=5688 A0 observe() -> ok [T 23.67 P 5.02 B 14.19]
t=5688 A0 wait_for(max_ticks=500) -> success [T 22.72 P 3.46 B 13.75]
t=5942 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.71 P 3.45 B 13.75]
t=5943 A1 observe() -> ok [T 22.71 P 3.45 B 13.75]
t=5943 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.71 P 3.45 B 13.75]
t=5944 A0 observe() -> ok [T 22.71 P 3.45 B 13.75]
t=5944 A0 wait_for(max_ticks=100) -> success [T 22.60 P 3.27 B 13.70]
t=5973 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.60 P 3.26 B 15.70]
t=5974 A1 observe() -> ok [T 22.60 P 3.26 B 15.70]
t=5974 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.59 P 3.25 B 15.70]
t=5975 A0 observe() -> ok [T 22.59 P 3.25 B 15.70]
t=5975 A0 advance_ticks(ticks=190) -> success [T 21.88 P 2.09 B 15.37]
t=6165 A1 observe() -> ok [T 21.88 P 2.09 B 15.37]
t=6165 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.88 P 2.08 B 15.37]
t=6166 A0 observe() -> ok [T 21.88 P 2.08 B 15.37]
t=6166 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.87 P 2.07 B 15.36]
t=6167 A1 observe() -> ok [T 21.87 P 2.07 B 15.36]
t=6167 A1 advance_ticks(ticks=30) -> success [T 21.76 P 1.89 B 15.31]
t=6197 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.76 P 4.88 B 15.31]
t=6198 A0 observe() -> ok [T 21.76 P 4.88 B 15.31]
t=6198 A1 observe() -> ok [T 21.76 P 4.88 B 15.31]
t=6198 A0 advance_ticks(ticks=100) -> pending [T 21.38 P 4.27 B 15.14]
t=6298 A1 observe() -> ok [T 21.38 P 4.27 B 15.14]
t=6298 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.38 P 4.26 B 15.14]
t=6299 A0 observe() -> ok [T 21.38 P 4.26 B 15.14]
t=6299 A0 advance_ticks(ticks=130) -> pending [T 20.89 P 3.46 B 14.91]
t=6429 A0 advance_ticks(ticks=10) -> success [T 20.85 P 3.40 B 14.89]
t=6439 A0 observe() -> ok [T 20.85 P 3.40 B 14.89]
t=6439 A0 observe() -> ok [T 20.85 P 3.40 B 14.89]
t=6439 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.85 P 3.39 B 14.89]
t=6440 A0 advance_ticks(ticks=15) -> success [T 20.79 P 3.30 B 14.87]
t=6455 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.79 P 3.30 B 14.87]
t=6456 A1 observe() -> ok [T 20.79 P 3.30 B 14.87]
t=6456 A0 advance_ticks(ticks=40) -> pending [T 20.64 P 3.05 B 14.80]
t=6496 A1 observe() -> ok [T 20.64 P 3.05 B 14.80]
t=6496 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.64 P 3.04 B 14.79]
t=6497 A1 advance_ticks(ticks=14) -> pending [T 20.58 P 2.96 B 14.77]
t=6511 A1 advance_ticks(ticks=1) -> success [T 20.58 P 2.95 B 14.77]
t=6512 A0 observe() -> ok [T 20.58 P 2.95 B 14.77]
t=6512 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.58 P 2.95 B 14.77]
t=6513 A0 observe() -> ok [T 20.58 P 2.95 B 14.77]
t=6513 A0 advance_ticks(ticks=110) -> pending [T 20.16 P 2.27 B 14.58]
t=6623 A1 observe() -> ok [T 20.16 P 2.27 B 14.58]
t=6623 A0 advance_ticks(ticks=100) -> pending [T 19.79 P 1.65 B 14.40]
t=6723 A1 observe() -> ok [T 19.79 P 1.65 B 14.40]
t=6723 A0 advance_ticks(ticks=3) -> success [T 19.78 P 1.64 B 14.40]
t=6726 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.77 P 1.63 B 14.40]
t=6727 A1 observe() -> ok [T 19.77 P 1.63 B 14.40]
t=6727 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.77 P 1.62 B 14.40]
t=6728 A0 observe() -> ok [T 19.77 P 1.62 B 14.40]
t=6728 A0 wait_for(max_ticks=40) -> success [T 19.66 P 1.45 B 14.35]
t=6757 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.66 P 1.44 B 14.34]
t=6758 A1 observe() -> ok [T 22.66 P 1.44 B 14.34]
t=6758 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.65 P 4.43 B 14.34]
t=6759 A0 observe() -> ok [T 22.65 P 4.43 B 14.34]
t=6759 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.65 P 4.43 B 14.34]
t=6760 A0 observe() -> ok [T 22.65 P 4.43 B 14.34]
t=6760 A1 wait_for(max_ticks=300) -> success [T 22.05 P 3.44 B 14.06]
t=6920 A1 observe() -> ok [T 22.05 P 3.44 B 14.06]
t=6920 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.05 P 3.44 B 14.06]
t=6921 A0 observe() -> ok [T 22.05 P 3.44 B 14.06]
t=6921 A1 wait_for(max_ticks=30) -> success [T 21.99 P 3.34 B 14.04]
t=6936 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.99 P 3.34 B 14.04]
t=6937 A1 wait_for(max_ticks=200) -> success [T 21.39 P 2.35 B 13.76]
t=7097 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.38 P 2.35 B 13.76]
t=7098 A1 wait_for(max_ticks=100) -> success [T 21.27 P 2.16 B 13.71]
t=7128 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.27 P 2.16 B 13.70]
t=7129 A0 observe() -> ok [T 23.27 P 2.16 B 13.70]
t=7129 A1 observe() -> ok [T 23.27 P 2.16 B 13.70]
t=7129 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.26 P 2.15 B 13.70]
t=7130 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.26 P 2.15 B 13.70]
t=7131 A0 advance_ticks(ticks=150) -> pending [T 22.70 P 1.22 B 13.44]
t=7281 A0 advance_ticks(ticks=10) -> success [T 22.66 P 1.16 B 13.42]
t=7291 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.66 P 1.16 B 13.42]
t=7292 A0 advance_ticks(ticks=15) -> success [T 22.60 P 1.06 B 13.40]
t=7307 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.60 P 1.06 B 13.40]
t=7308 A1 observe() -> ok [T 22.60 P 1.06 B 13.40]
t=7308 A1 advance_ticks(ticks=20) -> success [T 22.52 P 0.93 B 13.36]
t=7328 A0 observe() -> ok [T 22.52 P 0.93 B 13.36]
t=7328 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.52 P 0.93 B 13.36]
t=7329 A1 wait_for(max_ticks=30) -> success [T 22.46 P 0.84 B 13.33]
t=7344 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.46 P 0.83 B 13.33]
t=7345 A0 observe() -> ok [T 22.46 P 0.83 B 13.33]
t=7345 A0 wait_for(max_ticks=300) -> success [T 22.00 P 0.07 B 13.12]
t=7468 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.99 P 0.07 B 13.12]
t=7469 A0 advance_ticks(ticks=30) -> pending [T 21.88 P 0.00 B 13.07]
t=7499 A0 advance_ticks(ticks=10) -> pending [T 21.84 P 0.00 B 13.05]
t=7509 A0 advance_ticks(ticks=5) -> pending [T 21.82 P 0.00 B 13.04]
t=7514 A0 advance_ticks(ticks=2) -> pending [T 21.82 P 0.00 B 13.04]
t=7516 A0 advance_ticks(ticks=1) -> success [T 21.81 P 0.00 B 13.04]
t=7517 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.81 P 0.00 B 13.03]
t=7518 A1 observe() -> ok [T 23.81 P 0.00 B 13.03]
t=7518 A0 observe() -> ok [T 23.81 P 0.00 B 13.03]
t=7518 A0 advance_ticks(ticks=5) -> success [T 23.79 P 0.00 B 13.02]
t=7523 A1 observe() -> ok [T 23.79 P 0.00 B 13.02]
t=7523 A1 advance_ticks(ticks=15) -> success [T 23.73 P 0.00 B 13.00]
t=7538 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.73 P 0.00 B 13.00]
t=7539 A0 observe() -> ok [T 23.73 P 0.00 B 13.00]
t=7539 A1 observe() -> ok [T 23.73 P 0.00 B 13.00]
t=7539 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.73 P 0.00 B 13.00]
t=7540 A1 observe() -> ok [T 23.73 P 0.00 B 13.00]
t=7540 A1 advance_ticks(ticks=60) -> pending [T 23.50 P 0.00 B 12.89]
t=7600 A1 wait_for(max_ticks=100) -> success [T 23.29 P 0.00 B 12.79]
t=7657 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.28 P 2.99 B 12.79]
t=7658 A0 observe() -> ok [T 23.28 P 2.99 B 12.79]
t=7658 A0 advance_ticks(ticks=120) -> pending [T 22.83 P 2.26 B 12.58]
t=7778 A0 wait_for(max_ticks=1000) -> success [T 22.72 P 2.07 B 12.53]
t=7809 A0 observe() -> ok [T 22.72 P 2.07 B 12.53]
t=7809 A1 observe() -> ok [T 22.72 P 2.07 B 12.53]
t=7809 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.71 P 2.06 B 12.53]
t=7810 A0 wait_for(max_ticks=30) -> success [T 22.66 P 1.97 B 12.50]
t=7825 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.65 P 1.96 B 12.50]
t=7826 A1 observe() -> ok [T 22.65 P 1.96 B 12.50]
t=7826 A0 wait_for(max_ticks=400) -> success [T 21.64 P 0.31 B 12.04]
t=8095 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.64 P 0.30 B 12.04]
t=8096 A0 wait_for(max_ticks=100) -> success [T 21.53 P 0.12 B 11.98]
t=8126 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.52 P 0.11 B 11.98]
t=8127 A1 observe() -> ok [T 24.52 P 0.11 B 11.98]
t=8127 A0 observe() -> ok [T 24.52 P 0.11 B 11.98]
t=8127 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.52 P 0.10 B 11.98]
t=8128 A1 observe() -> ok [T 24.52 P 0.10 B 11.98]
t=8128 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.52 P 0.10 B 11.98]
t=8129 A0 advance_ticks(ticks=160) -> success [T 23.92 P 0.00 B 11.70]
t=8289 A0 observe() -> ok [T 23.92 P 0.00 B 11.70]
t=8289 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.91 P 0.00 B 11.70]
t=8290 A0 wait_for(max_ticks=30) -> success [T 23.86 P 0.00 B 11.68]
t=8305 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.85 P 0.00 B 11.67]
t=8306 A0 advance_ticks(ticks=160) -> success [T 23.25 P 0.00 B 11.40]
t=8466 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.25 P 0.00 B 11.40]
t=8467 A0 wait_for(max_ticks=100) -> pending [T 22.88 P 0.00 B 11.22]
t=8567 A0 wait_for(max_ticks=50) -> success [T 22.81 P 0.00 B 11.19]
t=8585 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.80 P 0.00 B 11.19]
t=8586 A1 observe() -> ok [T 24.80 P 0.00 B 11.19]
t=8586 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.80 P 0.00 B 11.19]
t=8587 A1 wait_for(max_ticks=1000) -> success [T 24.74 P 0.00 B 11.16]
t=8602 A0 observe() -> ok [T 24.74 P 0.00 B 11.16]
t=8602 A1 observe() -> ok [T 24.74 P 0.00 B 11.16]
t=8602 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.74 P 0.00 B 11.16]
t=8603 A0 observe() -> ok [T 24.74 P 0.00 B 11.16]
t=8603 A0 advance_ticks(ticks=240) -> success [T 23.84 P 0.00 B 10.75]
t=8843 A1 observe() -> ok [T 23.84 P 0.00 B 10.75]
t=8843 A1 wait_for(max_ticks=20) -> pending [T 23.77 P 0.00 B 10.71]
t=8863 A1 advance_ticks(ticks=10) -> success [T 23.73 P 0.00 B 10.70]
t=8873 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.72 P 0.00 B 10.69]
t=8874 A0 observe() -> ok [T 23.72 P 0.00 B 10.69]
t=8874 A1 wait_for(max_ticks=100) -> finished [T 23.38 P 0.00 B 10.53]
