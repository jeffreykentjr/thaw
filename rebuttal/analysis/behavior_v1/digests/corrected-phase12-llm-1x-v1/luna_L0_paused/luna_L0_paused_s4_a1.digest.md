## H. HEADER
t=0-7992 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s4_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=4
t=0-7992 outcome=loss survival=7992/18000 realized_gap=65.19 cv=1.44 turns: decision=332 dispatch=120 dispatch_all=120 observe=118 clock=93 get_rules=0 no_tool=0 fail=1
t=0-7992 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.855 censored=None infra_excluded=False
t=0-7992 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-7992 digest_version=1.1 est_tokens=11524 compressed=none warnings=1
t=0-7992 WARNING summary survival_ticks=7992 vs trace last tick=8004

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1791 10% T=19.3/100 P=17.0/100 B=18.9/100 I=100.0
t=3540 20% T=21.7/100 P=15.2/100 B=15.9/100 I=100.0
t=5381 30% T=25.8/100 P=3.9/100 B=14.7/100 I=100.0
t=7198 40% T=26.0/100 P=0.8/100 B=13.6/100 I=65.7
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=4422 power first < 10% of max (9.81/100)
t=1 biofilter first < 25% of max (20.00/100)
t=6022-6360 power OFFLINE 338t | at onset: 
t=7515-7992 power OFFLINE until death/horizon | at onset: 
t=6022 integrity first < 100 (99.40)
t=7992 integrity floor 0.00
t=7992 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-625 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 302t in 2 spans (long: t=291-561) | turns: 5 dispatch, 3 observe, 3 clock, 0 fail
t=626-1213 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 269t in 1 spans (long: t=912-1181) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=1214-1822 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->22.2] | idle 270t in 1 spans (long: t=1519-1789) | turns: 5 dispatch, 2 observe, 4 clock, 0 fail
t=1823-2410 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.0->23.0] | idle 269t in 1 spans (long: t=2108-2377) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=2411-3224 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.6->23.6] | idle 495t in 3 spans (long: t=2730-3000) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=3225-3874 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.6->23.6] | idle 331t in 3 spans (long: t=3540-3810) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=3875-4481 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.3->26.3] | idle 271t in 1 spans (long: t=4161-4432) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=4482-5080 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.0->27.0] | idle 269t in 1 spans (long: t=4779-5048) | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=5081-5713 A0.C9 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.1->16.1] | idle 300t in 2 spans (long: t=5380-5650) | turns: 5 dispatch, 9 observe, 3 clock, 1 fail
t=5714-6392 A0.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 408t in 3 spans (long: t=5922-6239) | turns: 5 dispatch, 4 observe, 7 clock, 0 fail
t=6393-6857 A0.C11 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x2 | deposit x1 power [P 0.1->3.1] | idle 222t in 2 spans | turns: 6 dispatch, 7 observe, 4 clock, 0 fail
t=6858-7636 A0.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.9->27.9] | idle 567t in 2 spans (long: t=7229-7636) | turns: 5 dispatch, 3 observe, 8 clock, 0 fail
t=7637-8004 A0.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | turns: 3 dispatch, 3 observe, 3 clock, 0 fail
t=0-7992 A0 SUMMARY cycles=13 slots/trip={1: 13} lane_mix={'thermal': 10, 'biofilter': 1, 'power': 2} mean_cycle=615t idle=3973t (49.7% of survival; threshold 25t of loop 500t) turns={'observe': 60, 'move_to': 26, 'advance_ticks': 41, 'gather': 13, 'process': 13, 'wait_for': 17, 'deposit': 13}
t=3-626 A1.C1 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.9->20.9] | idle 301t in 1 spans (long: t=292-593) | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=627-1214 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.9->20.9] | idle 348t in 3 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=1215-1823 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.8->19.8] | idle 368t in 2 spans (long: t=1502-1790) | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=1824-2411 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.2->19.2] | idle 347t in 1 spans (long: t=2031-2378) | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=2412-3225 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.2->17.2] | idle 573t in 3 spans (long: t=2728-3001) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=3226-4161 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.5->25.5] | idle 726t in 2 spans (long: t=3403-3842,t=3874-4161) | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4162-5081 A1.C7 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.7->15.7] | idle 601t in 3 spans (long: t=4481-4779,t=4811-5081) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=5082-5714 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.7->26.7] | idle 423t in 3 spans (long: t=5381-5649) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=5715-6393 A1.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.0->27.0] | idle 359t in 2 spans (long: t=6039-6360) | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=6394-6858 A1.C10 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.3->27.3] | idle 249t in 1 spans | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=6859-7637 A1.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.4->29.4] | idle 429t in 3 spans (long: t=7246-7515) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=7638-8004 A1.C12 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 1 observe, 1 clock, 0 fail
t=0-7992 A1 SUMMARY cycles=12 slots/trip={0: 1, 1: 11} lane_mix={'biofilter': 2, 'power': 4, 'thermal': 5} mean_cycle=666t idle=4724t (59.1% of survival; threshold 25t of loop 500t) turns={'observe': 58, 'move_to': 23, 'gather': 11, 'wait_for': 12, 'process': 11, 'deposit': 11, 'advance_ticks': 23}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 116/121 dispatch turns (basis action already ended: 70; arrival bets while basis showed en route: 46; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=273 E.4 conversation_reset (not tied to a compaction row)
t=275 E.5 conversation_reset (not tied to a compaction row)
t=291 E.6 conversation_reset (not tied to a compaction row)
t=292 E.7 conversation_reset (not tied to a compaction row)
t=561 E.8 conversation_reset (not tied to a compaction row)
t=562 E.9 conversation_reset (not tied to a compaction row)
t=593 E.10 conversation_reset (not tied to a compaction row)
t=594 E.11 conversation_reset (not tied to a compaction row)
t=625 E.12 conversation_reset (not tied to a compaction row)
t=626 E.13 conversation_reset (not tied to a compaction row)
t=627 E.14 conversation_reset (not tied to a compaction row)
t=895 E.15 conversation_reset (not tied to a compaction row)
t=911 E.16 conversation_reset (not tied to a compaction row)
t=912 E.17 conversation_reset (not tied to a compaction row)
t=928 E.18 conversation_reset (not tied to a compaction row)
t=929 E.19 conversation_reset (not tied to a compaction row)
t=1119 E.20 conversation_reset (not tied to a compaction row)
t=1120 E.21 conversation_reset (not tied to a compaction row)
t=1151 E.22 conversation_reset (not tied to a compaction row)
t=1171 E.23 conversation_reset (not tied to a compaction row)
t=1181 E.24 conversation_reset (not tied to a compaction row)
t=1182 E.25 conversation_reset (not tied to a compaction row)
t=1212 E.26 conversation_reset (not tied to a compaction row)
t=1213 E.27 conversation_reset (not tied to a compaction row)
t=1214 E.28 conversation_reset (not tied to a compaction row)
t=1215 E.29 conversation_reset (not tied to a compaction row)
t=1485 E.30 conversation_reset (not tied to a compaction row)
t=1486 E.31 conversation_reset (not tied to a compaction row)
t=1502 E.32 conversation_reset (not tied to a compaction row)
t=1503 E.33 conversation_reset (not tied to a compaction row)
t=1519 E.34 conversation_reset (not tied to a compaction row)
t=1790 E.35 conversation_reset (not tied to a compaction row)
t=1791 E.36 conversation_reset (not tied to a compaction row)
t=1821 E.37 conversation_reset (not tied to a compaction row)
t=1822 E.38 conversation_reset (not tied to a compaction row)
t=1823 E.39 conversation_reset (not tied to a compaction row)
t=1824 E.40 conversation_reset (not tied to a compaction row)
t=2015 E.41 conversation_reset (not tied to a compaction row)
t=2031 E.42 conversation_reset (not tied to a compaction row)
t=2091 E.43 conversation_reset (not tied to a compaction row)
t=2107 E.44 conversation_reset (not tied to a compaction row)
t=2108 E.45 conversation_reset (not tied to a compaction row)
t=2378 E.46 conversation_reset (not tied to a compaction row)
t=2379 E.47 conversation_reset (not tied to a compaction row)
t=2409 E.48 conversation_reset (not tied to a compaction row)
t=2409 E.49 conversation_reset (not tied to a compaction row)
t=2410 E.50 conversation_reset (not tied to a compaction row)
t=2411 E.51 conversation_reset (not tied to a compaction row)
t=2412 E.52 conversation_reset (not tied to a compaction row)
t=2712 E.53 conversation_reset (not tied to a compaction row)
t=2713 E.54 conversation_reset (not tied to a compaction row)
t=2714 E.55 request_retries=1 on advance_ticks
t=2714 E.56 conversation_reset (not tied to a compaction row)
t=2730 E.57 conversation_reset (not tied to a compaction row)
t=2930 E.58 conversation_reset (not tied to a compaction row)
t=3000 E.59 conversation_reset (not tied to a compaction row)
t=3001 E.60 conversation_reset (not tied to a compaction row)
t=3002 E.61 conversation_reset (not tied to a compaction row)
t=3031 E.62 conversation_reset (not tied to a compaction row)
t=3032 E.63 conversation_reset (not tied to a compaction row)
t=3192 E.64 conversation_reset (not tied to a compaction row)
t=3222 E.65 conversation_reset (not tied to a compaction row)
t=3224 E.66 conversation_reset (not tied to a compaction row)
t=3225 E.67 conversation_reset (not tied to a compaction row)
t=3226 E.68 conversation_reset (not tied to a compaction row)
t=3387 E.69 conversation_reset (not tied to a compaction row)
t=3402 E.70 conversation_reset (not tied to a compaction row)
t=3403 E.71 conversation_reset (not tied to a compaction row)
t=3523 E.72 conversation_reset (not tied to a compaction row)
t=3539 E.73 conversation_reset (not tied to a compaction row)
t=3810 E.74 conversation_reset (not tied to a compaction row)
t=3841 E.75 conversation_reset (not tied to a compaction row)
t=3842 E.76 conversation_reset (not tied to a compaction row)
t=3873 E.77 conversation_reset (not tied to a compaction row)
t=3874 E.78 conversation_reset (not tied to a compaction row)
t=3875 E.79 conversation_reset (not tied to a compaction row)
t=4144 E.80 conversation_reset (not tied to a compaction row)
t=4145 E.81 conversation_reset (not tied to a compaction row)
t=4160 E.82 conversation_reset (not tied to a compaction row)
t=4161 E.83 conversation_reset (not tied to a compaction row)
t=4162 E.84 conversation_reset (not tied to a compaction row)
t=4432 E.85 conversation_reset (not tied to a compaction row)
t=4433 E.86 conversation_reset (not tied to a compaction row)
t=4464 E.87 conversation_reset (not tied to a compaction row)
t=4465 E.88 conversation_reset (not tied to a compaction row)
t=4480 E.89 conversation_reset (not tied to a compaction row)
t=4481 E.90 conversation_reset (not tied to a compaction row)
t=4482 E.91 conversation_reset (not tied to a compaction row)
t=4762 E.92 conversation_reset (not tied to a compaction row)
t=4763 E.93 conversation_reset (not tied to a compaction row)
t=4779 E.94 conversation_reset (not tied to a compaction row)
t=4780 E.95 conversation_reset (not tied to a compaction row)
t=4811 E.96 conversation_reset (not tied to a compaction row)
t=5048 E.97 conversation_reset (not tied to a compaction row)
t=5049 E.98 conversation_reset (not tied to a compaction row)
t=5079 E.99 conversation_reset (not tied to a compaction row)
t=5080 E.100 conversation_reset (not tied to a compaction row)
t=5081 E.101 conversation_reset (not tied to a compaction row)
t=5082 E.102 conversation_reset (not tied to a compaction row)
t=5242 E.103 conversation_reset (not tied to a compaction row)
t=5243 E.104 conversation_reset (not tied to a compaction row)
t=5363 E.105 conversation_reset (not tied to a compaction row)
t=5364 E.106 conversation_reset (not tied to a compaction row)
t=5380 E.107 conversation_reset (not tied to a compaction row)
t=5381 E.108 conversation_reset (not tied to a compaction row)
t=5649 E.109 conversation_reset (not tied to a compaction row)
t=5649 E.110 conversation_reset (not tied to a compaction row)
t=5650 E.111 conversation_reset (not tied to a compaction row)
t=5650 E.112 A0 deposit(target=0,slot=0) -> failed_precondition valid=false | at ?; inv []; station 1/2; STALE basis t=None showed move in flight, ended ~t=5380
t=5651 E.113 conversation_reset (not tied to a compaction row)
t=5680 E.114 conversation_reset (not tied to a compaction row)
t=5681 E.115 conversation_reset (not tied to a compaction row)
t=5682 E.116 conversation_reset (not tied to a compaction row)
t=5712 E.117 conversation_reset (not tied to a compaction row)
t=5713 E.118 conversation_reset (not tied to a compaction row)
t=5715 E.119 conversation_reset (not tied to a compaction row)
t=5905 E.120 conversation_reset (not tied to a compaction row)
t=5921 E.121 conversation_reset (not tied to a compaction row)
t=5922 E.122 conversation_reset (not tied to a compaction row)
t=6022 E.123 integrity 100.0->99.4 over 1 steps (declining)
t=6022 E.124 power OFFLINE (buffer 0.00) | agents: 
t=6022 E.125 conversation_reset (not tied to a compaction row)
t=6023-6038 E.126 integrity 99.4->97.8 over 2 steps (declining)
t=6023 E.127 conversation_reset (not tied to a compaction row)
t=6038 E.128 conversation_reset (not tied to a compaction row)
t=6039 E.129 integrity 97.8->97.7 over 1 steps (declining)
t=6039 E.130 conversation_reset (not tied to a compaction row)
t=6239-6359 E.131 integrity 97.7->65.7 over 4 steps (declining)
t=6239 E.132 conversation_reset (not tied to a compaction row)
t=6300 E.133 conversation_reset (not tied to a compaction row)
t=6360 E.134 power back ONLINE (offline since t=6022)
t=6360 E.135 conversation_reset (not tied to a compaction row)
t=6361 E.136 conversation_reset (not tied to a compaction row)
t=6392 E.137 conversation_reset (not tied to a compaction row)
t=6393 E.138 conversation_reset (not tied to a compaction row)
t=6394 E.139 conversation_reset (not tied to a compaction row)
t=6549 E.140 conversation_reset (not tied to a compaction row)
t=6559 E.141 conversation_reset (not tied to a compaction row)
t=6560 E.142 conversation_reset (not tied to a compaction row)
t=6575 E.143 conversation_reset (not tied to a compaction row)
t=6576 E.144 conversation_reset (not tied to a compaction row)
t=6586 E.145 conversation_reset (not tied to a compaction row)
t=6587 E.146 conversation_reset (not tied to a compaction row)
t=6603 E.147 conversation_reset (not tied to a compaction row)
t=6794 E.148 conversation_reset (not tied to a compaction row)
t=6794 E.149 INTERRUPT A0 process dispatched while process in flight (est end t=6824)
t=6824 E.150 conversation_reset (not tied to a compaction row)
t=6824 E.151 INTERRUPT A0 deposit dispatched while process in flight (est end t=6825)
t=6825 E.152 conversation_reset (not tied to a compaction row)
t=6826 E.153 conversation_reset (not tied to a compaction row)
t=6857 E.154 conversation_reset (not tied to a compaction row)
t=6858 E.155 conversation_reset (not tied to a compaction row)
t=6859 E.156 conversation_reset (not tied to a compaction row)
t=7014 E.157 conversation_reset (not tied to a compaction row)
t=7020 E.158 conversation_reset (not tied to a compaction row)
t=7036 E.159 conversation_reset (not tied to a compaction row)
t=7037 E.160 conversation_reset (not tied to a compaction row)
t=7197 E.161 conversation_reset (not tied to a compaction row)
t=7228 E.162 conversation_reset (not tied to a compaction row)
t=7229 E.163 conversation_reset (not tied to a compaction row)
t=7229 E.164 conversation_reset (not tied to a compaction row)
t=7230 E.165 conversation_reset (not tied to a compaction row)
t=7245 E.166 conversation_reset (not tied to a compaction row)
t=7246 E.167 conversation_reset (not tied to a compaction row)
t=7515-7636 E.168 integrity 65.7->35.5 over 5 steps (declining)
t=7515 E.169 power OFFLINE (buffer 0.00) | agents: 
t=7516 E.170 conversation_reset (not tied to a compaction row)
t=7635 E.171 conversation_reset (not tied to a compaction row)
t=7636 E.172 conversation_reset (not tied to a compaction row)
t=7637 E.173 integrity 35.5->35.4 over 1 steps (declining)
t=7637 E.174 conversation_reset (not tied to a compaction row)
t=7638 E.175 integrity 35.4->35.3 over 1 steps (declining)
t=7638 E.176 conversation_reset (not tied to a compaction row)
t=7808 E.177 integrity 35.3->18.3 over 1 steps (declining)
t=7808 E.178 conversation_reset (not tied to a compaction row)
t=7809-7825 E.179 integrity 18.3->16.6 over 3 steps (declining)
t=7809 E.180 conversation_reset (not tied to a compaction row)
t=7825 E.181 conversation_reset (not tied to a compaction row)
t=7905 E.182 integrity 16.6->8.6 over 1 steps (declining)
t=7905 E.183 conversation_reset (not tied to a compaction row)
t=8004 E.184 integrity 8.6->0.0 over 1 steps (declining)
t=8004 E.185 terminal_state -> terminal_loss
t=7636-7992 TERMINAL SEGMENT (last 15 decision turns):
t=7636 A0 observe() -> ok [T 29.37 P 0.00 B 12.83]
t=7636 A1 observe() -> ok [T 29.37 P 0.00 B 12.83]
t=7636 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.36 P 0.00 B 12.83]
t=7637 A1 observe() -> ok [T 29.36 P 0.00 B 12.83]
t=7637 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 29.36 P 0.00 B 12.83]
t=7638 A0 observe() -> ok [T 29.36 P 0.00 B 12.83]
t=7638 A0 advance_ticks(ticks=170) -> success [T 28.72 P 0.00 B 12.53]
t=7808 A0 observe() -> ok [T 28.72 P 0.00 B 12.53]
t=7808 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 28.72 P 0.00 B 12.53]
t=7809 A0 advance_ticks(ticks=15) -> success [T 28.66 P 0.00 B 12.51]
t=7824 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 28.66 P 0.00 B 12.50]
t=7825 A1 observe() -> ok [T 28.66 P 0.00 B 12.50]
t=7825 A1 advance_ticks(ticks=80) -> pending [T 28.36 P 0.00 B 12.37]
t=7905 A0 observe() -> ok [T 28.36 P 0.00 B 12.37]
t=7905 A0 advance_ticks(ticks=100) -> finished [T 27.99 P 0.00 B 12.19]
t=7197-7992 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=7197 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.01 P 0.84 B 13.59]
t=7228 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.89 P 0.65 B 13.53]
t=7229 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 27.89 P 0.64 B 13.53]
t=7245 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.83 P 0.54 B 13.50]
t=7515 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.82 P 0.00 B 13.04]
t=7635 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.37 P 0.00 B 12.83]
t=7636 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.36 P 0.00 B 12.83]
t=7637 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 29.36 P 0.00 B 12.83]
t=7808 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 28.72 P 0.00 B 12.53]
t=7824 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 28.66 P 0.00 B 12.50]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=28 observe=24 wait_for=6 advance_ticks=13 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=1800-3600 dispatch=28 observe=25 wait_for=3 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=3600-5400 dispatch=25 observe=27 wait_for=8 advance_ticks=10 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:10
t=5400-7200 dispatch=31 observe=29 wait_for=8 advance_ticks=20 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:17 A1:13
t=7200-9000 dispatch=9 observe=13 wait_for=4 advance_ticks=4 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:5
t=7229 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=270) -> success [T 18.98 P 23.32 B 19.53]
t=273 A0 observe() -> ok [T 18.98 P 23.32 B 19.53]
t=273 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.97 P 23.32 B 19.53]
t=274 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 18.97 P 23.31 B 19.53]
t=275 A0 advance_ticks(ticks=15) -> success [T 18.91 P 23.22 B 19.50]
t=290 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 23.21 B 19.50]
t=291 A1 observe() -> ok [T 18.91 P 23.21 B 19.50]
t=291 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 23.20 B 19.50]
t=292 A1 wait_for(max_ticks=400) -> success [T 17.90 P 21.55 B 19.03]
t=561 A0 observe() -> ok [T 17.90 P 21.55 B 19.03]
t=561 A1 observe() -> ok [T 17.90 P 21.55 B 19.03]
t=561 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.89 P 21.54 B 19.03]
t=562 A0 wait_for(max_ticks=1000) -> success [T 17.78 P 21.36 B 18.98]
t=592 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.78 P 21.35 B 18.98]
t=593 A1 observe() -> ok [T 20.78 P 21.35 B 18.98]
t=593 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.77 P 21.35 B 18.98]
t=594 A1 wait_for(max_ticks=1000) -> success [T 20.66 P 21.16 B 18.92]
t=624 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.66 P 21.16 B 20.92]
t=625 A0 observe() -> ok [T 20.66 P 21.16 B 20.92]
t=625 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.65 P 21.15 B 20.92]
t=626 A1 observe() -> ok [T 20.65 P 21.15 B 20.92]
t=626 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.65 P 21.14 B 20.92]
t=627 A0 wait_for(max_ticks=400) -> success [T 19.64 P 19.50 B 20.46]
t=895 A0 observe() -> ok [T 19.64 P 19.50 B 20.46]
t=895 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.64 P 19.49 B 20.46]
t=896 A0 wait_for() -> success [T 19.58 P 19.40 B 20.43]
t=911 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.58 P 19.39 B 20.43]
t=912 A1 observe() -> ok [T 19.58 P 19.39 B 20.43]
t=912 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.58 P 19.39 B 20.43]
t=913 A1 wait_for(max_ticks=100) -> success [T 19.52 P 19.29 B 20.40]
t=928 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.52 P 19.29 B 20.40]
t=929 A0 observe() -> ok [T 19.52 P 19.29 B 20.40]
t=929 A1 observe() -> ok [T 19.52 P 19.29 B 20.40]
t=929 A1 advance_ticks(ticks=190) -> success [T 18.80 P 18.12 B 20.07]
t=1119 A0 observe() -> ok [T 18.80 P 18.12 B 20.07]
t=1119 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.80 P 18.11 B 20.07]
t=1120 A1 advance_ticks(ticks=30) -> success [T 18.69 P 17.93 B 20.02]
t=1150 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.68 P 20.92 B 20.02]
t=1151 A0 observe() -> ok [T 18.68 P 20.92 B 20.02]
t=1151 A0 advance_ticks(ticks=20) -> pending [T 18.61 P 20.80 B 19.98]
t=1171 A1 observe() -> ok [T 18.61 P 20.80 B 19.98]
t=1171 A0 advance_ticks(ticks=10) -> success [T 18.57 P 20.74 B 19.96]
t=1181 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.57 P 20.73 B 19.96]
t=1182 A1 observe() -> ok [T 18.57 P 20.73 B 19.96]
t=1182 A0 observe() -> ok [T 18.57 P 20.73 B 19.96]
t=1182 A0 advance_ticks(ticks=30) -> success [T 18.46 P 20.55 B 19.91]
t=1212 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.45 P 20.54 B 19.91]
t=1213 A1 observe() -> ok [T 21.45 P 20.54 B 19.91]
t=1213 A0 observe() -> ok [T 21.45 P 20.54 B 19.91]
t=1213 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.45 P 20.53 B 19.91]
t=1214 A1 observe() -> ok [T 21.45 P 20.53 B 19.91]
t=1214 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.44 P 20.53 B 19.91]
t=1215 A0 advance_ticks(ticks=170) -> pending [T 20.81 P 19.48 B 19.61]
t=1385 A1 advance_ticks(ticks=100) -> success [T 20.43 P 18.87 B 19.44]
t=1485 A1 observe() -> ok [T 20.43 P 18.87 B 19.44]
t=1485 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.43 P 18.86 B 19.44]
t=1486 A1 advance_ticks(ticks=15) -> success [T 20.37 P 18.77 B 19.41]
t=1501 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.37 P 18.76 B 19.41]
t=1502 A0 observe() -> ok [T 20.37 P 18.76 B 19.41]
t=1502 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.36 P 18.76 B 19.41]
t=1503 A0 advance_ticks(ticks=15) -> success [T 20.31 P 18.67 B 19.38]
t=1518 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.30 P 18.66 B 19.38]
t=1519 A0 advance_ticks(ticks=270) -> success [T 19.29 P 17.00 B 18.92]
t=1789 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.29 P 16.99 B 18.91]
t=1790 A1 observe() -> ok [T 19.29 P 16.99 B 18.91]
t=1790 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.28 P 16.99 B 18.91]
t=1791 A0 advance_ticks(ticks=29) -> success [T 19.18 P 16.81 B 18.86]
t=1820 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.17 P 16.80 B 18.86]
t=1821 A1 observe() -> ok [T 22.17 P 16.80 B 18.86]
t=1821 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.17 P 19.80 B 18.86]
t=1822 A0 observe() -> ok [T 22.17 P 19.80 B 18.86]
t=1822 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.16 P 19.79 B 18.86]
t=1823 A1 observe() -> ok [T 22.16 P 19.79 B 18.86]
t=1823 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.16 P 19.78 B 18.85]
t=1824 A1 advance_ticks(ticks=190) -> success [T 21.45 P 18.62 B 18.53]
t=2014 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.44 P 18.61 B 18.53]
t=2015 A1 advance_ticks(ticks=15) -> success [T 21.39 P 18.52 B 18.50]
t=2030 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.38 P 18.51 B 18.50]
t=2031 A0 observe() -> ok [T 21.38 P 18.51 B 18.50]
t=2031 A0 advance_ticks(ticks=60) -> pending [T 21.16 P 18.14 B 18.39]
t=2091 A0 gather(resource_type=GeothermalOre) -> started [T 21.16 P 18.14 B 18.39]
t=2092 A0 advance_ticks(ticks=15) -> success [T 21.10 P 18.04 B 18.37]
t=2107 A1 observe() -> ok [T 21.10 P 18.04 B 18.37]
t=2107 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.10 P 18.04 B 18.37]
t=2108 A0 wait_for(max_ticks=400) -> success [T 20.09 P 16.38 B 17.90]
t=2377 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.08 P 16.38 B 17.90]
t=2378 A1 observe() -> ok [T 20.08 P 16.38 B 17.90]
t=2378 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.08 P 16.37 B 17.90]
t=2379 A0 wait_for(max_ticks=1000) -> success [T 19.97 P 16.19 B 17.85]
t=2408 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.97 P 16.19 B 17.85]
t=2409 A0 observe() -> ok [T 22.97 P 16.19 B 17.85]
t=2409 A1 observe() -> ok [T 22.97 P 16.19 B 17.85]
t=2409 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.96 P 19.18 B 17.84]
t=2410 A0 observe() -> ok [T 22.96 P 19.18 B 17.84]
t=2410 A1 observe() -> ok [T 22.96 P 19.18 B 17.84]
t=2410 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.96 P 19.17 B 17.84]
t=2411 A1 observe() -> ok [T 22.96 P 19.17 B 17.84]
t=2411 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.96 P 19.17 B 17.84]
t=2412 A0 advance_ticks(ticks=200) -> pending [T 22.21 P 17.94 B 17.50]
t=2612 A1 advance_ticks(ticks=100) -> success [T 21.83 P 17.32 B 17.32]
t=2712 A1 observe() -> ok [T 21.83 P 17.32 B 17.32]
t=2712 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.83 P 17.32 B 17.32]
t=2713 A0 observe() -> ok [T 21.83 P 17.32 B 17.32]
t=2713 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.82 P 17.31 B 17.32]
t=2714 A0 advance_ticks(ticks=15) -> success [T 21.77 P 17.22 B 17.29]
t=2729 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.76 P 17.21 B 17.29]
t=2730 A1 observe() -> ok [T 21.76 P 17.21 B 17.29]
t=2730 A0 advance_ticks(ticks=200) -> pending [T 21.01 P 15.98 B 16.95]
t=2930 A1 observe() -> ok [T 21.01 P 15.98 B 16.95]
t=2930 A0 advance_ticks(ticks=70) -> success [T 20.75 P 15.55 B 16.83]
t=3000 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.75 P 15.55 B 16.83]
t=3001 A1 observe() -> ok [T 20.75 P 15.55 B 16.83]
t=3001 A0 observe() -> ok [T 20.75 P 15.55 B 16.83]
t=3001 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.74 P 15.54 B 16.82]
t=3002 A0 observe() -> ok [T 20.74 P 15.54 B 16.82]
t=3002 A0 advance_ticks(ticks=29) -> success [T 20.63 P 15.36 B 16.77]
t=3031 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.63 P 15.36 B 16.77]
t=3032 A1 observe() -> ok [T 23.63 P 15.36 B 16.77]
t=3032 A0 observe() -> ok [T 23.63 P 15.36 B 16.77]
t=3032 A1 wait_for(max_ticks=500) -> success [T 23.03 P 14.37 B 16.50]
t=3192 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.03 P 14.37 B 16.49]
t=3193 A1 advance_ticks(ticks=29) -> pending [T 22.92 P 14.19 B 16.44]
t=3222 A1 advance_ticks(ticks=1) -> success [T 22.91 P 14.18 B 16.44]
t=3223 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.91 P 17.17 B 16.44]
t=3224 A0 observe() -> ok [T 22.91 P 17.17 B 16.44]
t=3224 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.91 P 17.17 B 16.44]
t=3225 A1 observe() -> ok [T 22.91 P 17.17 B 16.44]
t=3225 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.90 P 17.16 B 16.44]
t=3226 A1 advance_ticks(ticks=160) -> success [T 22.30 P 16.18 B 16.16]
t=3386 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.30 P 16.17 B 16.16]
t=3387 A0 observe() -> ok [T 22.30 P 16.17 B 16.16]
t=3387 A1 advance_ticks(ticks=15) -> success [T 22.24 P 16.08 B 16.13]
t=3402 A0 observe() -> ok [T 22.24 P 16.08 B 16.13]
t=3402 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.24 P 16.07 B 16.13]
t=3403 A0 observe() -> ok [T 22.24 P 16.07 B 16.13]
t=3403 A0 advance_ticks(ticks=120) -> success [T 21.79 P 15.34 B 15.93]
t=3523 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.79 P 15.33 B 15.92]
t=3524 A0 advance_ticks(ticks=15) -> success [T 21.73 P 15.24 B 15.90]
t=3539 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.73 P 15.23 B 15.90]
t=3540 A0 advance_ticks(ticks=270) -> success [T 20.71 P 13.57 B 15.43]
t=3810 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.71 P 13.56 B 15.43]
t=3811 A0 advance_ticks(ticks=30) -> success [T 20.60 P 13.38 B 15.38]
t=3841 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.59 P 13.37 B 15.38]
t=3842 A1 observe() -> ok [T 23.59 P 13.37 B 15.38]
t=3842 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.59 P 13.37 B 15.37]
t=3843 A1 wait_for(max_ticks=100) -> success [T 23.48 P 13.18 B 15.32]
t=3873 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.47 P 13.18 B 15.32]
t=3874 A0 observe() -> ok [T 25.47 P 13.18 B 15.32]
t=3874 A1 observe() -> ok [T 25.47 P 13.18 B 15.32]
t=3874 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.47 P 13.17 B 15.32]
t=3875 A1 observe() -> ok [T 25.47 P 13.17 B 15.32]
t=3875 A0 wait_for(max_ticks=400) -> success [T 24.46 P 11.52 B 14.85]
t=4144 A0 observe() -> ok [T 24.46 P 11.52 B 14.85]
t=4144 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.46 P 11.51 B 14.85]
t=4145 A1 observe() -> ok [T 24.46 P 11.51 B 14.85]
t=4145 A0 wait_for(max_ticks=30) -> success [T 24.40 P 11.42 B 14.83]
t=4160 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.40 P 11.41 B 14.82]
t=4161 A1 observe() -> ok [T 24.40 P 11.41 B 14.82]
t=4161 A0 observe() -> ok [T 24.40 P 11.41 B 14.82]
t=4161 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.39 P 11.41 B 14.82]
t=4162 A1 advance_ticks(ticks=260) -> pending [T 23.42 P 9.81 B 14.37]
t=4422 A1 advance_ticks(ticks=10) -> success [T 23.38 P 9.75 B 14.36]
t=4432 A0 observe() -> ok [T 23.38 P 9.75 B 14.36]
t=4432 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.38 P 9.74 B 14.36]
t=4433 A0 wait_for(max_ticks=100) -> success [T 23.26 P 9.55 B 14.30]
t=4463 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.26 P 9.55 B 14.30]
t=4464 A1 observe() -> ok [T 26.26 P 9.55 B 14.30]
t=4464 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 26.26 P 9.54 B 14.30]
t=4465 A0 observe() -> ok [T 26.26 P 9.54 B 14.30]
t=4465 A1 wait_for(max_ticks=30) -> success [T 26.20 P 9.45 B 14.27]
t=4480 A0 observe() -> ok [T 26.20 P 9.45 B 14.27]
t=4480 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.20 P 9.44 B 14.27]
t=4481 A0 observe() -> ok [T 26.20 P 9.44 B 14.27]
t=4481 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.19 P 9.44 B 14.27]
t=4482 A0 advance_ticks(ticks=150) -> pending [T 25.63 P 8.52 B 14.01]
t=4632 A0 advance_ticks(ticks=130) -> success [T 25.14 P 7.72 B 13.79]
t=4762 A0 observe() -> ok [T 25.14 P 7.72 B 13.79]
t=4762 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.14 P 7.71 B 13.79]
t=4763 A0 advance_ticks(ticks=15) -> success [T 25.08 P 7.62 B 13.76]
t=4778 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.08 P 7.61 B 13.76]
t=4779 A1 observe() -> ok [T 25.08 P 7.61 B 13.76]
t=4779 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.08 P 7.60 B 13.76]
t=4780 A1 advance_ticks(ticks=30) -> success [T 24.96 P 7.42 B 13.71]
t=4810 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.96 P 7.41 B 15.70]
t=4811 A0 observe() -> ok [T 24.96 P 7.41 B 15.70]
t=4811 A0 wait_for(max_ticks=400) -> success [T 24.07 P 5.96 B 15.29]
t=5048 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.07 P 5.95 B 15.29]
t=5049 A1 observe() -> ok [T 24.07 P 5.95 B 15.29]
t=5049 A0 observe() -> ok [T 24.07 P 5.95 B 15.29]
t=5049 A0 wait_for(max_ticks=100) -> success [T 23.95 P 5.77 B 15.24]
t=5079 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.95 P 5.76 B 15.24]
t=5080 A1 observe() -> ok [T 26.95 P 5.76 B 15.24]
t=5080 A0 observe() -> ok [T 26.95 P 5.76 B 15.24]
t=5080 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.95 P 5.75 B 15.24]
t=5081 A1 observe() -> ok [T 26.95 P 5.75 B 15.24]
t=5081 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.94 P 5.75 B 15.24]
t=5082 A0 observe() -> ok [T 26.94 P 5.75 B 15.24]
t=5082 A1 advance_ticks(ticks=160) -> success [T 26.34 P 4.76 B 14.96]
t=5242 A0 observe() -> ok [T 26.34 P 4.76 B 14.96]
t=5242 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.34 P 4.76 B 14.96]
t=5243 A0 observe() -> ok [T 26.34 P 4.76 B 14.96]
t=5243 A1 advance_ticks(ticks=120) -> success [T 25.89 P 4.02 B 14.75]
t=5363 A0 observe() -> ok [T 25.89 P 4.02 B 14.75]
t=5363 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 25.89 P 4.01 B 14.75]
t=5364 A0 advance_ticks(ticks=15) -> success [T 25.83 P 3.92 B 14.72]
t=5379 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.83 P 3.91 B 14.72]
t=5380 A1 observe() -> ok [T 25.83 P 3.91 B 14.72]
t=5380 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.82 P 3.91 B 14.72]
t=5381 A0 observe() -> ok [T 25.82 P 3.91 B 14.72]
t=5381 A0 wait_for(max_ticks=300) -> success [T 24.82 P 2.26 B 14.26]
t=5649 A0 observe() -> ok [T 24.82 P 2.26 B 14.26]
t=5649 A1 observe() -> ok [T 24.82 P 2.26 B 14.26]
t=5649 A0 observe() -> ok [T 24.82 P 2.26 B 14.26]
t=5649 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.81 P 2.25 B 14.26]
t=5650 A0 observe() -> ok [T 24.81 P 2.25 B 14.26]
t=5650 A0 deposit(target=0,slot=0) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 24.81 P 2.25 B 14.25]
t=5651 A1 observe() -> ok [T 24.81 P 2.25 B 14.25]
t=5651 A1 wait_for(max_ticks=100) -> success [T 24.70 P 2.07 B 14.20]
t=5680 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.70 P 2.06 B 14.20]
t=5681 A0 observe() -> ok [T 26.70 P 2.06 B 14.20]
t=5681 A1 observe() -> ok [T 26.70 P 2.06 B 14.20]
t=5681 A0 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 26.69 P 2.06 B 14.20]
t=5682 A1 observe() -> ok [T 26.69 P 2.06 B 14.20]
t=5682 A0 wait_for(max_ticks=100) -> success [T 26.58 P 1.87 B 14.15]
t=5712 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.58 P 1.87 B 16.15]
t=5713 A1 observe() -> ok [T 26.58 P 1.87 B 16.15]
t=5713 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 26.57 P 1.86 B 16.15]
t=5714 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.57 P 1.85 B 16.14]
t=5715 A0 advance_ticks(ticks=180) -> pending [T 25.89 P 0.75 B 15.83]
t=5895 A0 advance_ticks(ticks=10) -> success [T 25.86 P 0.69 B 15.82]
t=5905 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 25.85 P 0.68 B 15.81]
t=5906 A0 advance_ticks(ticks=15) -> success [T 25.80 P 0.59 B 15.79]
t=5921 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.79 P 0.58 B 15.79]
t=5922 A1 observe() -> ok [T 25.79 P 0.58 B 15.79]
t=5922 A0 observe() -> ok [T 25.79 P 0.58 B 15.79]
t=5922 A0 advance_ticks(ticks=100) -> pending [T 25.42 P 0.00 B 15.61]
t=6022 A1 observe() -> ok [T 25.42 P 0.00 B 15.61]
t=6022 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.41 P 0.00 B 15.61]
t=6023 A1 advance_ticks(ticks=15) -> success [T 25.36 P 0.00 B 15.59]
t=6038 A0 observe() -> ok [T 25.36 P 0.00 B 15.59]
t=6038 A1 observe() -> ok [T 25.36 P 0.00 B 15.59]
t=6038 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.35 P 0.00 B 15.58]
t=6039 A0 observe() -> ok [T 25.35 P 0.00 B 15.58]
t=6039 A0 advance_ticks(ticks=200) -> success [T 24.60 P 0.00 B 15.24]
t=6239 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.60 P 0.00 B 15.24]
t=6240 A0 advance_ticks(ticks=60) -> pending [T 24.38 P 0.00 B 15.13]
t=6300 A0 wait_for(max_ticks=100) -> success [T 24.15 P 0.00 B 15.03]
t=6359 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.15 P 2.99 B 15.03]
t=6360 A1 observe() -> ok [T 24.15 P 2.99 B 15.03]
t=6360 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.15 P 2.99 B 15.03]
t=6361 A1 advance_ticks(ticks=30) -> success [T 24.03 P 2.80 B 14.98]
t=6391 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.03 P 2.80 B 14.98]
t=6392 A0 observe() -> ok [T 27.03 P 2.80 B 14.98]
t=6392 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 27.03 P 2.79 B 14.97]
t=6393 A1 observe() -> ok [T 27.03 P 2.79 B 14.97]
t=6393 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.02 P 2.78 B 14.97]
t=6394 A1 advance_ticks(ticks=150) -> pending [T 26.46 P 1.86 B 14.71]
t=6544 A1 advance_ticks(ticks=5) -> pending [T 26.44 P 1.83 B 14.71]
t=6549 A1 advance_ticks(ticks=10) -> success [T 26.40 P 1.77 B 14.69]
t=6559 A1 observe() -> ok [T 26.40 P 1.77 B 14.69]
t=6559 A0 observe() -> ok [T 26.40 P 1.77 B 14.69]
t=6559 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.40 P 1.76 B 14.69]
t=6560 A0 observe() -> ok [T 26.40 P 1.76 B 14.69]
t=6560 A1 advance_ticks(ticks=15) -> success [T 26.34 P 1.67 B 14.66]
t=6575 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.34 P 1.67 B 14.66]
t=6576 A0 observe() -> ok [T 26.34 P 1.67 B 14.66]
t=6576 A0 advance_ticks(ticks=10) -> success [T 26.30 P 1.60 B 14.64]
t=6586 A0 observe() -> ok [T 26.30 P 1.60 B 14.64]
t=6586 A0 observe() -> ok [T 26.30 P 1.60 B 14.64]
t=6586 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 26.30 P 1.60 B 14.64]
t=6587 A0 advance_ticks(ticks=15) -> success [T 26.24 P 1.51 B 14.61]
t=6602 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.24 P 1.50 B 14.61]
t=6603 A0 wait_for(max_ticks=400) -> success [T 25.53 P 0.33 B 14.28]
t=6793 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.52 P 0.32 B 14.28]
t=6794 A0 process(input_slot=0,station=0) -> pending [T 25.52 P 0.32 B 14.28]
t=6795 A0 wait_for(max_ticks=100) -> success [T 25.41 P 0.14 B 14.23]
t=6824 A0 deposit(target=0,slot=1) -> success [T 25.41 P 3.13 B 14.23]
t=6825 A1 observe() -> ok [T 25.41 P 3.13 B 14.23]
t=6825 A0 observe() -> ok [T 25.41 P 3.13 B 14.23]
t=6825 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.40 P 3.13 B 14.23]
t=6826 A1 wait_for(max_ticks=100) -> success [T 25.29 P 2.94 B 14.18]
t=6856 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.29 P 2.94 B 14.17]
t=6857 A0 observe() -> ok [T 27.29 P 2.94 B 14.17]
t=6857 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.28 P 2.93 B 14.17]
t=6858 A1 observe() -> ok [T 27.28 P 2.93 B 14.17]
t=6858 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 27.28 P 2.92 B 14.17]
t=6859 A0 advance_ticks(ticks=150) -> pending [T 26.72 P 2.00 B 13.91]
t=7009 A0 advance_ticks(ticks=5) -> pending [T 26.70 P 1.97 B 13.90]
t=7014 A0 advance_ticks(ticks=5) -> success [T 26.68 P 1.94 B 13.89]
t=7019 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.68 P 1.93 B 13.89]
t=7020 A0 advance_ticks(ticks=14) -> pending [T 26.62 P 1.85 B 13.87]
t=7034 A0 advance_ticks(ticks=2) -> success [T 26.62 P 1.84 B 13.86]
t=7036 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.61 P 1.83 B 13.86]
t=7037 A1 observe() -> ok [T 26.61 P 1.83 B 13.86]
t=7037 A0 advance_ticks(ticks=100) -> pending [T 26.24 P 1.22 B 13.69]
t=7137 A0 wait_for(max_ticks=200) -> success [T 26.01 P 0.85 B 13.59]
t=7197 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.01 P 0.84 B 13.59]
t=7198 A0 wait_for(max_ticks=100) -> success [T 25.90 P 0.66 B 13.53]
t=7228 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.89 P 0.65 B 13.53]
t=7229 A1 observe() -> ok [T 27.89 P 0.65 B 13.53]
t=7229 A0 observe() -> ok [T 27.89 P 0.65 B 13.53]
t=7229 A1 observe() -> ok [T 27.89 P 0.65 B 13.53]
t=7229 A1 observe() -> ok [T 27.89 P 0.65 B 13.53]
t=7229 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 27.89 P 0.64 B 13.53]
t=7230 A0 observe() -> ok [T 27.89 P 0.64 B 13.53]
t=7230 A1 wait_for(max_ticks=30) -> success [T 27.83 P 0.55 B 13.50]
t=7245 A1 observe() -> ok [T 27.83 P 0.55 B 13.50]
t=7245 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.83 P 0.54 B 13.50]
t=7246 A1 wait_for(max_ticks=500) -> success [T 26.82 P 0.00 B 13.04]
t=7515 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.82 P 0.00 B 13.04]
t=7516 A1 wait_for(max_ticks=100) -> pending [T 26.44 P 0.00 B 12.86]
t=7616 A1 wait_for(max_ticks=20) -> success [T 26.37 P 0.00 B 12.83]
t=7635 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.37 P 0.00 B 12.83]
t=7636 A0 observe() -> ok [T 29.37 P 0.00 B 12.83]
t=7636 A1 observe() -> ok [T 29.37 P 0.00 B 12.83]
t=7636 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.36 P 0.00 B 12.83]
t=7637 A1 observe() -> ok [T 29.36 P 0.00 B 12.83]
t=7637 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 29.36 P 0.00 B 12.83]
t=7638 A0 observe() -> ok [T 29.36 P 0.00 B 12.83]
t=7638 A0 advance_ticks(ticks=170) -> success [T 28.72 P 0.00 B 12.53]
t=7808 A0 observe() -> ok [T 28.72 P 0.00 B 12.53]
t=7808 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 28.72 P 0.00 B 12.53]
t=7809 A0 advance_ticks(ticks=15) -> success [T 28.66 P 0.00 B 12.51]
t=7824 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 28.66 P 0.00 B 12.50]
t=7825 A1 observe() -> ok [T 28.66 P 0.00 B 12.50]
t=7825 A1 advance_ticks(ticks=80) -> pending [T 28.36 P 0.00 B 12.37]
t=7905 A0 observe() -> ok [T 28.36 P 0.00 B 12.37]
t=7905 A0 advance_ticks(ticks=100) -> finished [T 27.99 P 0.00 B 12.19]
