## H. HEADER
t=0-6754 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s5_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=5
t=0-6754 outcome=loss survival=6754/18000 realized_gap=64.85 cv=1.42 turns: decision=303 dispatch=100 dispatch_all=100 observe=113 clock=89 get_rules=0 no_tool=0 fail=1
t=0-6754 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.430 censored=None infra_excluded=False
t=0-6754 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-6754 digest_version=1.1 est_tokens=10347 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1730 10% T=19.5/100 P=17.2/100 B=17.0/100 I=100.0
t=3448 20% T=22.1/100 P=9.4/100 B=16.1/100 I=100.0
t=5368 30% T=18.9/100 P=0.2/100 B=16.7/100 I=98.6
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3025 power first < 10% of max (9.81/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5010-5018 power OFFLINE 8t | at onset: 
t=5401-6200 power OFFLINE 799t | at onset: 
t=6754 power OFFLINE until death/horizon | at onset: 
t=5010 integrity first < 100 (99.30)
t=6754 integrity floor 0.00
t=6754 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-884 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.7->20.7] | idle 536t in 2 spans (long: t=316-585,t=617-884) | turns: 5 dispatch, 7 observe, 8 clock, 0 fail
t=885-1522 A0.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.4->20.4] | idle 388t in 2 spans | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=1523-1984 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.4->18.4] | idle 222t in 2 spans | turns: 5 dispatch, 3 observe, 7 clock, 0 fail
t=1985-2624 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.5->17.5] | idle 319t in 2 spans (long: t=2273-2560) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=2625-3058 A0.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 9.6->12.6] | idle 190t in 1 spans | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=3059-3430 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.1->22.1] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3431-3867 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.1->9.1] | idle 190t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=3868-4542 A0.C8 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.2->18.2] | idle 354t in 2 spans (long: t=4207-4508) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=4543-5018 A0.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 219t in 1 spans | turns: 5 dispatch, 7 observe, 9 clock, 0 fail
t=5019-6200 A0.C10 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.7->20.7] | idle 968t in 2 spans (long: t=5402-6200) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=6201-6754 A0.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | turns: 3 dispatch, 1 observe, 3 clock, 0 fail
t=0-6754 A0 SUMMARY cycles=11 slots/trip={1: 11} lane_mix={'?': 1, 'power': 5, 'biofilter': 2, 'thermal': 3} mean_cycle=613t idle=3546t (52.5% of survival; threshold 25t of loop 500t) turns={'observe': 58, 'move_to': 22, 'advance_ticks': 49, 'gather': 11, 'process': 10, 'deposit': 10, 'wait_for': 11}
t=3-586 A1.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 20.7->23.7] | idle 342t in 3 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=587-1235 A1.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.4->21.4] | idle 318t in 1 spans (long: t=884-1202) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=1236-1985 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->21.6] | idle 430t in 1 spans (long: t=1522-1952) | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=1986-2625 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.2] | idle 429t in 2 spans (long: t=2290-2592) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=2626-3059 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->21.5] | idle 223t in 1 spans | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=3060-3868 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.5->17.5] | idle 490t in 3 spans (long: t=3448-3745) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=3869-4573 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 (1 stalls) | deposit x1 thermal [T 17.9->19.9] | idle 494t in 2 spans (long: t=4208-4540) | turns: 5 dispatch, 5 observe, 2 clock, 1 fail
t=4574-5019 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->20.3] | idle 236t in 3 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=5020-6471 A1.C9 Z0>Z1>Z3 ?t | RETARGET t=5403>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 912t in 5 spans (long: t=5593-5862,t=6200-6471) | turns: 6 dispatch, 6 observe, 4 clock, 0 fail
t=6472-6754 A1.C10 Z0>Z2 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-6754 A1 SUMMARY cycles=10 slots/trip={0: 1, 1: 9} lane_mix={'?': 1, 'thermal': 6, 'biofilter': 1, 'power': 1} mean_cycle=674t idle=3874t (57.4% of survival; threshold 25t of loop 500t) turns={'observe': 55, 'move_to': 20, 'gather': 9, 'advance_ticks': 23, 'process': 10, 'deposit': 9, 'wait_for': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 99/101 dispatch turns (basis action already ended: 60; arrival bets while basis showed en route: 39; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=283 E.4 conversation_reset (not tied to a compaction row)
t=284 E.5 conversation_reset (not tied to a compaction row)
t=299 E.6 conversation_reset (not tied to a compaction row)
t=315 E.7 conversation_reset (not tied to a compaction row)
t=316 E.8 conversation_reset (not tied to a compaction row)
t=317 E.9 conversation_reset (not tied to a compaction row)
t=508 E.10 conversation_reset (not tied to a compaction row)
t=537 E.11 conversation_reset (not tied to a compaction row)
t=540 E.12 conversation_reset (not tied to a compaction row)
t=580 E.13 conversation_reset (not tied to a compaction row)
t=586 E.14 conversation_reset (not tied to a compaction row)
t=587 E.15 conversation_reset (not tied to a compaction row)
t=616 E.16 conversation_reset (not tied to a compaction row)
t=617 E.17 conversation_reset (not tied to a compaction row)
t=817 E.18 conversation_reset (not tied to a compaction row)
t=867 E.19 conversation_reset (not tied to a compaction row)
t=868 E.20 conversation_reset (not tied to a compaction row)
t=884 E.21 conversation_reset (not tied to a compaction row)
t=885 E.22 conversation_reset (not tied to a compaction row)
t=1085 E.23 conversation_reset (not tied to a compaction row)
t=1101 E.24 conversation_reset (not tied to a compaction row)
t=1102 E.25 conversation_reset (not tied to a compaction row)
t=1202 E.26 conversation_reset (not tied to a compaction row)
t=1203 E.27 conversation_reset (not tied to a compaction row)
t=1234 E.28 conversation_reset (not tied to a compaction row)
t=1235 E.29 conversation_reset (not tied to a compaction row)
t=1236 E.30 conversation_reset (not tied to a compaction row)
t=1296 E.31 conversation_reset (not tied to a compaction row)
t=1327 E.32 conversation_reset (not tied to a compaction row)
t=1328 E.33 conversation_reset (not tied to a compaction row)
t=1428 E.34 conversation_reset (not tied to a compaction row)
t=1505 E.35 conversation_reset (not tied to a compaction row)
t=1506 E.36 conversation_reset (not tied to a compaction row)
t=1521 E.37 conversation_reset (not tied to a compaction row)
t=1522 E.38 conversation_reset (not tied to a compaction row)
t=1523 E.39 conversation_reset (not tied to a compaction row)
t=1713 E.40 conversation_reset (not tied to a compaction row)
t=1714 E.41 conversation_reset (not tied to a compaction row)
t=1730 E.42 conversation_reset (not tied to a compaction row)
t=1910 E.43 conversation_reset (not tied to a compaction row)
t=1921 E.44 conversation_reset (not tied to a compaction row)
t=1950 E.45 conversation_reset (not tied to a compaction row)
t=1952 E.46 conversation_reset (not tied to a compaction row)
t=1952 E.47 conversation_reset (not tied to a compaction row)
t=1953 E.48 conversation_reset (not tied to a compaction row)
t=1983 E.49 conversation_reset (not tied to a compaction row)
t=1984 E.50 conversation_reset (not tied to a compaction row)
t=1985 E.51 conversation_reset (not tied to a compaction row)
t=1986 E.52 conversation_reset (not tied to a compaction row)
t=2256 E.53 conversation_reset (not tied to a compaction row)
t=2257 E.54 conversation_reset (not tied to a compaction row)
t=2273 E.55 conversation_reset (not tied to a compaction row)
t=2274 E.56 conversation_reset (not tied to a compaction row)
t=2290 E.57 conversation_reset (not tied to a compaction row)
t=2460 E.58 conversation_reset (not tied to a compaction row)
t=2561 E.59 conversation_reset (not tied to a compaction row)
t=2592 E.60 conversation_reset (not tied to a compaction row)
t=2593 E.61 conversation_reset (not tied to a compaction row)
t=2624 E.62 conversation_reset (not tied to a compaction row)
t=2625 E.63 conversation_reset (not tied to a compaction row)
t=2626 E.64 conversation_reset (not tied to a compaction row)
t=2786 E.65 conversation_reset (not tied to a compaction row)
t=2787 E.66 conversation_reset (not tied to a compaction row)
t=2802 E.67 conversation_reset (not tied to a compaction row)
t=2803 E.68 conversation_reset (not tied to a compaction row)
t=2818 E.69 conversation_reset (not tied to a compaction row)
t=2819 E.70 conversation_reset (not tied to a compaction row)
t=2834 E.71 conversation_reset (not tied to a compaction row)
t=2835 E.72 conversation_reset (not tied to a compaction row)
t=2955 E.73 conversation_reset (not tied to a compaction row)
t=3025 E.74 conversation_reset (not tied to a compaction row)
t=3026 E.75 conversation_reset (not tied to a compaction row)
t=3027 E.76 conversation_reset (not tied to a compaction row)
t=3057 E.77 conversation_reset (not tied to a compaction row)
t=3058 E.78 conversation_reset (not tied to a compaction row)
t=3059 E.79 conversation_reset (not tied to a compaction row)
t=3060 E.80 conversation_reset (not tied to a compaction row)
t=3221 E.81 conversation_reset (not tied to a compaction row)
t=3236 E.82 conversation_reset (not tied to a compaction row)
t=3237 E.83 conversation_reset (not tied to a compaction row)
t=3237 E.84 conversation_reset (not tied to a compaction row)
t=3397 E.85 conversation_reset (not tied to a compaction row)
t=3398 E.86 conversation_reset (not tied to a compaction row)
t=3398 E.87 conversation_reset (not tied to a compaction row)
t=3429 E.88 conversation_reset (not tied to a compaction row)
t=3430 E.89 conversation_reset (not tied to a compaction row)
t=3431 E.90 conversation_reset (not tied to a compaction row)
t=3432 E.91 conversation_reset (not tied to a compaction row)
t=3448 E.92 conversation_reset (not tied to a compaction row)
t=3628 E.93 conversation_reset (not tied to a compaction row)
t=3629 E.94 conversation_reset (not tied to a compaction row)
t=3644 E.95 conversation_reset (not tied to a compaction row)
t=3645 E.96 conversation_reset (not tied to a compaction row)
t=3746 E.97 conversation_reset (not tied to a compaction row)
t=3777 E.98 conversation_reset (not tied to a compaction row)
t=3835 E.99 conversation_reset (not tied to a compaction row)
t=3866 E.100 conversation_reset (not tied to a compaction row)
t=3867 E.101 conversation_reset (not tied to a compaction row)
t=3868 E.102 conversation_reset (not tied to a compaction row)
t=3869 E.103 conversation_reset (not tied to a compaction row)
t=4029 E.104 conversation_reset (not tied to a compaction row)
t=4030 E.105 conversation_reset (not tied to a compaction row)
t=4190 E.106 conversation_reset (not tied to a compaction row)
t=4191 E.107 conversation_reset (not tied to a compaction row)
t=4207 E.108 conversation_reset (not tied to a compaction row)
t=4208 E.109 conversation_reset (not tied to a compaction row)
t=4509 E.110 conversation_reset (not tied to a compaction row)
t=4540 E.111 conversation_reset (not tied to a compaction row)
t=4540 E.112 A1 process(input_slot=0,station=1) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=4208
t=4541 E.113 conversation_reset (not tied to a compaction row)
t=4542 E.114 conversation_reset (not tied to a compaction row)
t=4543 E.115 conversation_reset (not tied to a compaction row)
t=4572 E.116 conversation_reset (not tied to a compaction row)
t=4573 E.117 conversation_reset (not tied to a compaction row)
t=4574 E.118 conversation_reset (not tied to a compaction row)
t=4724 E.119 conversation_reset (not tied to a compaction row)
t=4744 E.120 conversation_reset (not tied to a compaction row)
t=4745 E.121 conversation_reset (not tied to a compaction row)
t=4761 E.122 conversation_reset (not tied to a compaction row)
t=4762 E.123 conversation_reset (not tied to a compaction row)
t=4777 E.124 conversation_reset (not tied to a compaction row)
t=4778 E.125 conversation_reset (not tied to a compaction row)
t=4928 E.126 conversation_reset (not tied to a compaction row)
t=4948 E.127 conversation_reset (not tied to a compaction row)
t=4949 E.128 conversation_reset (not tied to a compaction row)
t=4980 E.129 conversation_reset (not tied to a compaction row)
t=4981 E.130 conversation_reset (not tied to a compaction row)
t=5010-5017 E.131 integrity 100.0->98.6 over 4 steps (declining)
t=5010 E.132 power OFFLINE (buffer 0.00) | agents: 
t=5014 E.133 conversation_reset (not tied to a compaction row)
t=5017 E.134 conversation_reset (not tied to a compaction row)
t=5018 E.135 power back ONLINE (offline since t=5010)
t=5018 E.136 conversation_reset (not tied to a compaction row)
t=5019 E.137 conversation_reset (not tied to a compaction row)
t=5020 E.138 conversation_reset (not tied to a compaction row)
t=5180 E.139 conversation_reset (not tied to a compaction row)
t=5196 E.140 conversation_reset (not tied to a compaction row)
t=5197 E.141 conversation_reset (not tied to a compaction row)
t=5367 E.142 conversation_reset (not tied to a compaction row)
t=5401-5402 E.143 integrity 98.6->97.6 over 2 steps (declining)
t=5401 E.144 power OFFLINE (buffer 0.00) | agents: 
t=5401 E.145 conversation_reset (not tied to a compaction row)
t=5402 E.146 conversation_reset (not tied to a compaction row)
t=5403 E.147 integrity 97.6->97.5 over 1 steps (declining)
t=5403 E.148 conversation_reset (not tied to a compaction row)
t=5862 E.149 integrity 97.5->51.6 over 1 steps (declining)
t=5862 E.150 conversation_reset (not tied to a compaction row)
t=5862 E.151 conversation_reset (not tied to a compaction row)
t=5863-5879 E.152 integrity 51.6->49.9 over 3 steps (declining)
t=5878 E.153 conversation_reset (not tied to a compaction row)
t=5879 E.154 conversation_reset (not tied to a compaction row)
t=6079-6199 E.155 integrity 49.9->17.9 over 3 steps (declining)
t=6080 E.156 conversation_reset (not tied to a compaction row)
t=6200 E.157 power back ONLINE (offline since t=5401)
t=6200 E.158 conversation_reset (not tied to a compaction row)
t=6201 E.159 conversation_reset (not tied to a compaction row)
t=6470 E.160 conversation_reset (not tied to a compaction row)
t=6471 E.161 conversation_reset (not tied to a compaction row)
t=6472 E.162 conversation_reset (not tied to a compaction row)
t=6487 E.163 conversation_reset (not tied to a compaction row)
t=6754 E.164 integrity 17.9->0.0 over 1 steps (declining)
t=6754 E.165 power OFFLINE (buffer 0.00) | agents: 
t=6754 E.166 terminal_state -> terminal_loss
t=5879-6754 TERMINAL SEGMENT (last 15 decision turns):
t=5879 A1 advance_ticks(ticks=200) -> success [T 18.20 P 0.00 B 15.52]
t=6079 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.20 P 0.00 B 15.52]
t=6080 A1 wait_for(max_ticks=1000) -> success [T 17.75 P 0.00 B 15.31]
t=6199 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.75 P 2.99 B 15.31]
t=6200 A0 observe() -> ok [T 17.75 P 2.99 B 15.31]
t=6200 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.75 P 2.98 B 15.31]
t=6201 A1 observe() -> ok [T 17.75 P 2.98 B 15.31]
t=6201 A0 wait_for(max_ticks=400) -> success [T 16.74 P 0.83 B 14.84]
t=6470 A0 observe() -> ok [T 16.74 P 0.83 B 14.84]
t=6470 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.73 P 0.83 B 14.84]
t=6471 A1 observe() -> ok [T 16.73 P 0.83 B 14.84]
t=6471 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 16.73 P 0.82 B 14.84]
t=6472 A0 wait_for(max_ticks=100) -> success [T 16.68 P 0.71 B 14.82]
t=6486 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.67 P 0.70 B 14.81]
t=6487 A0 wait_for(max_ticks=400) -> finished [T 15.67 P 0.00 B 14.35]
t=5401-6754 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5401 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.74 P 0.00 B 16.69]
t=5402 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.74 P 0.00 B 16.68]
t=5862 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.01 P 0.00 B 15.89]
t=5878 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.95 P 0.00 B 15.86]
t=6079 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.20 P 0.00 B 15.52]
t=6199 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.75 P 2.99 B 15.31]
t=6200 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.75 P 2.98 B 15.31]
t=6470 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.73 P 0.83 B 14.84]
t=6471 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 16.73 P 0.82 B 14.84]
t=6486 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.67 P 0.70 B 14.81]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=30 wait_for=4 advance_ticks=24 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=33 observe=42 wait_for=5 advance_ticks=20 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:18 A1:15
t=3600-5400 dispatch=32 observe=31 wait_for=3 advance_ticks=26 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:18 A1:13
t=5400-7200 dispatch=10 observe=10 wait_for=5 advance_ticks=2 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:6
t=3398 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=100) -> pending [T 19.61 P 24.18 B 19.82]
t=103 A0 advance_ticks(ticks=180) -> success [T 18.94 P 22.74 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 22.74 B 19.51]
t=283 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.94 P 22.73 B 19.51]
t=284 A0 advance_ticks(ticks=15) -> success [T 18.88 P 22.61 B 19.48]
t=299 A1 observe() -> ok [T 18.88 P 22.61 B 19.48]
t=299 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=None) [T 18.88 P 22.60 B 19.48]
t=300 A1 advance_ticks(ticks=15) -> success [T 18.82 P 22.48 B 19.46]
t=315 A0 observe() -> ok [T 18.82 P 22.48 B 19.46]
t=315 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.82 P 22.47 B 19.46]
t=316 A1 observe() -> ok [T 18.82 P 22.47 B 19.46]
t=316 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.81 P 22.47 B 19.45]
t=317 A1 advance_ticks(ticks=190) -> success [T 18.10 P 20.95 B 19.13]
t=507 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.10 P 20.94 B 19.12]
t=508 A0 observe() -> ok [T 18.10 P 20.94 B 19.12]
t=508 A1 advance_ticks(ticks=29) -> pending [T 17.99 P 20.71 B 19.07]
t=537 A1 advance_ticks(ticks=2) -> success [T 17.98 P 20.69 B 19.07]
t=539 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.98 P 23.68 B 19.07]
t=540 A0 observe() -> ok [T 17.98 P 23.68 B 19.07]
t=540 A0 advance_ticks(ticks=40) -> pending [T 17.83 P 23.36 B 19.00]
t=580 A0 advance_ticks(ticks=5) -> success [T 17.81 P 23.32 B 18.99]
t=585 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.80 P 23.31 B 18.99]
t=586 A1 observe() -> ok [T 17.80 P 23.31 B 18.99]
t=586 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.80 P 23.31 B 18.99]
t=587 A0 observe() -> ok [T 17.80 P 23.31 B 18.99]
t=587 A0 advance_ticks(ticks=29) -> success [T 17.69 P 23.07 B 18.94]
t=616 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.69 P 23.07 B 18.94]
t=617 A1 observe() -> ok [T 20.69 P 23.07 B 18.94]
t=617 A0 observe() -> ok [T 20.69 P 23.07 B 18.94]
t=617 A0 advance_ticks(ticks=200) -> success [T 19.94 P 21.47 B 18.59]
t=817 A1 observe() -> ok [T 19.94 P 21.47 B 18.59]
t=817 A0 advance_ticks(ticks=50) -> success [T 19.75 P 21.07 B 18.51]
t=867 A1 observe() -> ok [T 19.75 P 21.07 B 18.51]
t=867 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.75 P 21.06 B 18.50]
t=868 A1 advance_ticks(ticks=15) -> success [T 19.69 P 20.94 B 18.48]
t=883 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.69 P 20.93 B 18.48]
t=884 A0 observe() -> ok [T 19.69 P 20.93 B 18.48]
t=884 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 19.68 P 20.92 B 18.47]
t=885 A0 advance_ticks(ticks=100) -> pending [T 19.31 P 20.12 B 18.30]
t=985 A0 advance_ticks(ticks=100) -> success [T 18.93 P 19.32 B 18.13]
t=1085 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.93 P 19.32 B 18.13]
t=1086 A0 advance_ticks(ticks=15) -> success [T 18.87 P 19.20 B 18.10]
t=1101 A0 observe() -> ok [T 18.87 P 19.20 B 18.10]
t=1101 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.87 P 19.19 B 18.10]
t=1102 A1 observe() -> ok [T 18.87 P 19.19 B 18.10]
t=1102 A1 advance_ticks(ticks=100) -> success [T 18.49 P 18.39 B 17.93]
t=1202 A0 observe() -> ok [T 18.49 P 18.39 B 17.93]
t=1202 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.49 P 18.38 B 17.93]
t=1203 A1 advance_ticks(ticks=29) -> pending [T 18.38 P 18.15 B 17.88]
t=1232 A1 advance_ticks(ticks=2) -> success [T 18.37 P 18.13 B 17.87]
t=1234 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.37 P 18.13 B 17.87]
t=1235 A0 observe() -> ok [T 21.37 P 18.13 B 17.87]
t=1235 A1 observe() -> ok [T 21.37 P 18.13 B 17.87]
t=1235 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.37 P 18.12 B 17.87]
t=1236 A0 observe() -> ok [T 21.37 P 18.12 B 17.87]
t=1236 A0 advance_ticks(ticks=60) -> success [T 21.14 P 17.64 B 17.77]
t=1296 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.14 P 17.63 B 17.76]
t=1297 A0 wait_for(max_ticks=100) -> success [T 21.02 P 17.39 B 17.71]
t=1327 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.02 P 20.38 B 17.71]
t=1328 A1 observe() -> ok [T 21.02 P 20.38 B 17.71]
t=1328 A0 observe() -> ok [T 21.02 P 20.38 B 17.71]
t=1328 A0 advance_ticks(ticks=100) -> success [T 20.65 P 19.58 B 17.54]
t=1428 A1 observe() -> ok [T 20.65 P 19.58 B 17.54]
t=1428 A1 wait_for(max_ticks=100) -> success [T 20.36 P 18.97 B 17.41]
t=1505 A0 observe() -> ok [T 20.36 P 18.97 B 17.41]
t=1505 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.35 P 18.96 B 17.40]
t=1506 A0 observe() -> ok [T 20.35 P 18.96 B 17.40]
t=1506 A1 wait_for(max_ticks=100) -> success [T 20.30 P 18.84 B 17.38]
t=1521 A0 observe() -> ok [T 20.30 P 18.84 B 17.38]
t=1521 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.29 P 18.83 B 17.38]
t=1522 A0 observe() -> ok [T 20.29 P 18.83 B 17.38]
t=1522 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.29 P 18.82 B 17.37]
t=1523 A0 advance_ticks(ticks=180) -> pending [T 19.61 P 17.38 B 17.06]
t=1703 A0 wait_for(max_ticks=30) -> success [T 19.58 P 17.30 B 17.05]
t=1713 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.57 P 17.30 B 17.04]
t=1714 A1 observe() -> ok [T 19.57 P 17.30 B 17.04]
t=1714 A0 advance_ticks(ticks=15) -> success [T 19.52 P 17.18 B 17.02]
t=1729 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.51 P 17.17 B 17.02]
t=1730 A1 observe() -> ok [T 19.51 P 17.17 B 17.02]
t=1730 A0 advance_ticks(ticks=180) -> pending [T 18.84 P 15.73 B 16.71]
t=1910 A0 wait_for(max_ticks=100) -> success [T 18.80 P 15.65 B 16.69]
t=1920 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.80 P 15.64 B 16.69]
t=1921 A1 observe() -> ok [T 18.80 P 15.64 B 16.69]
t=1921 A0 advance_ticks(ticks=29) -> pending [T 18.69 P 15.41 B 16.64]
t=1950 A0 advance_ticks(ticks=1) -> success [T 18.68 P 15.40 B 16.64]
t=1951 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.68 P 18.39 B 16.63]
t=1952 A0 observe() -> ok [T 18.68 P 18.39 B 16.63]
t=1952 A1 observe() -> ok [T 18.68 P 18.39 B 16.63]
t=1952 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.68 P 18.38 B 16.63]
t=1953 A0 observe() -> ok [T 18.68 P 18.38 B 16.63]
t=1953 A1 observe() -> ok [T 18.68 P 18.38 B 16.63]
t=1953 A1 advance_ticks(ticks=30) -> success [T 18.56 P 18.14 B 16.58]
t=1983 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.56 P 18.14 B 16.58]
t=1984 A0 observe() -> ok [T 21.56 P 18.14 B 16.58]
t=1984 A1 observe() -> ok [T 21.56 P 18.14 B 16.58]
t=1984 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.56 P 18.13 B 16.58]
t=1985 A1 observe() -> ok [T 21.56 P 18.13 B 16.58]
t=1985 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.55 P 18.12 B 16.58]
t=1986 A0 advance_ticks(ticks=150) -> pending [T 20.99 P 16.92 B 16.32]
t=2136 A1 advance_ticks(ticks=120) -> success [T 20.54 P 15.96 B 16.11]
t=2256 A0 observe() -> ok [T 20.54 P 15.96 B 16.11]
t=2256 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 20.54 P 15.95 B 16.11]
t=2257 A0 wait_for(max_ticks=30) -> success [T 20.48 P 15.83 B 16.08]
t=2272 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.48 P 15.83 B 16.08]
t=2273 A1 observe() -> ok [T 20.48 P 15.83 B 16.08]
t=2273 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.47 P 15.82 B 16.08]
t=2274 A1 advance_ticks(ticks=15) -> success [T 20.42 P 15.70 B 16.05]
t=2289 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.41 P 15.69 B 16.05]
t=2290 A1 advance_ticks(ticks=170) -> success [T 19.78 P 14.33 B 15.76]
t=2460 A0 observe() -> ok [T 19.78 P 14.33 B 15.76]
t=2460 A0 advance_ticks(ticks=100) -> success [T 19.40 P 13.53 B 15.59]
t=2560 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.40 P 13.52 B 15.58]
t=2561 A0 wait_for(max_ticks=40) -> success [T 19.28 P 13.28 B 15.53]
t=2591 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.28 P 13.28 B 17.53]
t=2592 A1 observe() -> ok [T 19.28 P 13.28 B 17.53]
t=2592 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.28 P 13.27 B 17.53]
t=2593 A1 wait_for(max_ticks=1000) -> success [T 19.16 P 13.03 B 17.48]
t=2623 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.16 P 13.02 B 17.48]
t=2624 A0 observe() -> ok [T 21.16 P 13.02 B 17.48]
t=2624 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.16 P 13.01 B 17.47]
t=2625 A1 observe() -> ok [T 21.16 P 13.01 B 17.47]
t=2625 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.15 P 13.00 B 17.47]
t=2626 A1 wait_for(max_ticks=500) -> success [T 20.55 P 11.72 B 17.20]
t=2786 A1 observe() -> ok [T 20.55 P 11.72 B 17.20]
t=2786 A0 observe() -> ok [T 20.55 P 11.72 B 17.20]
t=2786 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.55 P 11.72 B 17.19]
t=2787 A0 observe() -> ok [T 20.55 P 11.72 B 17.19]
t=2787 A1 advance_ticks(ticks=15) -> success [T 20.49 P 11.60 B 17.17]
t=2802 A0 observe() -> ok [T 20.49 P 11.60 B 17.17]
t=2802 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.49 P 11.59 B 17.17]
t=2803 A0 observe() -> ok [T 20.49 P 11.59 B 17.17]
t=2803 A0 advance_ticks(ticks=15) -> success [T 20.43 P 11.47 B 17.14]
t=2818 A0 observe() -> ok [T 20.43 P 11.47 B 17.14]
t=2818 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.43 P 11.46 B 17.14]
t=2819 A0 advance_ticks(ticks=15) -> success [T 20.37 P 11.34 B 17.11]
t=2834 A1 observe() -> ok [T 20.37 P 11.34 B 17.11]
t=2834 A0 observe() -> ok [T 20.37 P 11.34 B 17.11]
t=2834 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.37 P 11.33 B 17.11]
t=2835 A1 observe() -> ok [T 20.37 P 11.33 B 17.11]
t=2835 A0 advance_ticks(ticks=120) -> pending [T 19.92 P 10.37 B 16.90]
t=2955 A1 observe() -> ok [T 19.92 P 10.37 B 16.90]
t=2955 A0 advance_ticks(ticks=70) -> success [T 19.66 P 9.81 B 16.78]
t=3025 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.65 P 9.81 B 16.78]
t=3026 A1 observe() -> ok [T 19.65 P 9.81 B 16.78]
t=3026 A0 observe() -> ok [T 19.65 P 9.81 B 16.78]
t=3026 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.65 P 9.80 B 16.78]
t=3027 A0 advance_ticks(ticks=29) -> success [T 19.54 P 9.57 B 16.73]
t=3056 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.54 P 12.56 B 16.73]
t=3057 A1 observe() -> ok [T 19.54 P 12.56 B 16.73]
t=3057 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.53 P 12.55 B 16.73]
t=3058 A0 observe() -> ok [T 21.53 P 12.55 B 16.73]
t=3058 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.53 P 12.54 B 16.73]
t=3059 A1 observe() -> ok [T 21.53 P 12.54 B 16.73]
t=3059 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.53 P 12.53 B 16.72]
t=3060 A0 advance_ticks(ticks=160) -> success [T 20.93 P 11.26 B 16.45]
t=3220 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.92 P 11.25 B 16.45]
t=3221 A1 observe() -> ok [T 20.92 P 11.25 B 16.45]
t=3221 A0 advance_ticks(ticks=15) -> success [T 20.87 P 11.13 B 16.42]
t=3236 A1 observe() -> ok [T 20.87 P 11.13 B 16.42]
t=3236 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.86 P 11.12 B 16.42]
t=3237 A0 observe() -> ok [T 20.86 P 11.12 B 16.42]
t=3237 A1 observe() -> ok [T 20.86 P 11.12 B 16.42]
t=3237 A0 observe() -> ok [T 20.86 P 11.12 B 16.42]
t=3237 A0 advance_ticks(ticks=160) -> success [T 20.26 P 9.84 B 16.14]
t=3397 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.26 P 9.83 B 16.14]
t=3398 A1 observe() -> ok [T 20.26 P 9.83 B 16.14]
t=3398 A0 observe() -> ok [T 20.26 P 9.83 B 16.14]
t=3398 A1 observe() -> ok [T 20.26 P 9.83 B 16.14]
t=3398 A0 observe() -> ok [T 20.26 P 9.83 B 16.14]
t=3398 A0 advance_ticks(ticks=31) -> success [T 20.14 P 9.58 B 16.09]
t=3429 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.14 P 9.58 B 16.09]
t=3430 A1 observe() -> ok [T 22.14 P 9.58 B 16.09]
t=3430 A0 observe() -> ok [T 22.14 P 9.58 B 16.09]
t=3430 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.13 P 9.57 B 16.08]
t=3431 A1 observe() -> ok [T 22.13 P 9.57 B 16.08]
t=3431 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.13 P 9.56 B 16.08]
t=3432 A1 advance_ticks(ticks=15) -> success [T 22.07 P 9.44 B 16.06]
t=3447 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.07 P 9.43 B 16.05]
t=3448 A0 observe() -> ok [T 22.07 P 9.43 B 16.05]
t=3448 A0 advance_ticks(ticks=180) -> success [T 21.40 P 7.99 B 15.74]
t=3628 A0 observe() -> ok [T 21.40 P 7.99 B 15.74]
t=3628 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.39 P 7.99 B 15.74]
t=3629 A0 advance_ticks(ticks=14) -> pending [T 21.34 P 7.87 B 15.72]
t=3643 A0 advance_ticks(ticks=1) -> success [T 21.34 P 7.87 B 15.72]
t=3644 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.33 P 7.86 B 15.71]
t=3645 A1 observe() -> ok [T 21.33 P 7.86 B 15.71]
t=3645 A1 advance_ticks(ticks=100) -> success [T 20.96 P 7.07 B 15.54]
t=3745 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.95 P 7.05 B 15.54]
t=3746 A1 advance_ticks(ticks=30) -> success [T 20.84 P 6.81 B 15.49]
t=3776 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.84 P 6.80 B 17.49]
t=3777 A0 observe() -> ok [T 20.84 P 6.80 B 17.49]
t=3777 A0 wait_for(max_ticks=100) -> success [T 20.62 P 6.34 B 17.39]
t=3835 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.62 P 6.33 B 17.39]
t=3836 A0 wait_for(max_ticks=100) -> success [T 20.50 P 6.09 B 17.33]
t=3866 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.50 P 9.08 B 17.33]
t=3867 A1 observe() -> ok [T 20.50 P 9.08 B 17.33]
t=3867 A0 observe() -> ok [T 20.50 P 9.08 B 17.33]
t=3867 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.50 P 9.07 B 17.33]
t=3868 A1 observe() -> ok [T 20.50 P 9.07 B 17.33]
t=3868 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.49 P 9.07 B 17.33]
t=3869 A0 observe() -> ok [T 20.49 P 9.07 B 17.33]
t=3869 A0 advance_ticks(ticks=160) -> pending [T 19.89 P 7.79 B 17.05]
t=4029 A1 observe() -> ok [T 19.89 P 7.79 B 17.05]
t=4029 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.89 P 7.78 B 17.05]
t=4030 A0 observe() -> ok [T 19.89 P 7.78 B 17.05]
t=4030 A1 advance_ticks(ticks=160) -> success [T 19.29 P 6.50 B 16.77]
t=4190 A0 observe() -> ok [T 19.29 P 6.50 B 16.77]
t=4190 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.28 P 6.49 B 16.77]
t=4191 A0 advance_ticks(ticks=15) -> success [T 19.23 P 6.37 B 16.75]
t=4206 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.22 P 6.36 B 16.75]
t=4207 A1 observe() -> ok [T 19.22 P 6.36 B 16.75]
t=4207 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.22 P 6.36 B 16.74]
t=4208 A0 advance_ticks(ticks=300) -> success [T 18.10 P 3.96 B 16.23]
t=4508 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.09 P 3.95 B 16.22]
t=4509 A0 advance_ticks(ticks=30) -> success [T 17.98 P 3.71 B 16.17]
t=4539 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.98 P 3.70 B 18.17]
t=4540 A1 observe() -> ok [T 17.98 P 3.70 B 18.17]
t=4540 A1 process(input_slot=0,station=1) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 17.97 P 3.69 B 18.17]
t=4541 A0 observe() -> ok [T 17.97 P 3.69 B 18.17]
t=4541 A1 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 17.97 P 3.69 B 18.17]
t=4542 A0 observe() -> ok [T 17.97 P 3.69 B 18.17]
t=4542 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 17.96 P 3.68 B 18.17]
t=4543 A1 observe() -> ok [T 17.96 P 3.68 B 18.17]
t=4543 A1 advance_ticks(ticks=29) -> success [T 17.86 P 3.45 B 18.12]
t=4572 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.85 P 3.44 B 18.11]
t=4573 A0 observe() -> ok [T 19.85 P 3.44 B 18.11]
t=4573 A1 observe() -> ok [T 19.85 P 3.44 B 18.11]
t=4573 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 19.85 P 3.43 B 18.11]
t=4574 A0 observe() -> ok [T 19.85 P 3.43 B 18.11]
t=4574 A0 advance_ticks(ticks=150) -> pending [T 19.29 P 2.23 B 17.85]
t=4724 A0 advance_ticks(ticks=20) -> success [T 19.21 P 2.07 B 17.82]
t=4744 A0 observe() -> ok [T 19.21 P 2.07 B 17.82]
t=4744 A1 observe() -> ok [T 19.21 P 2.07 B 17.82]
t=4744 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.21 P 2.06 B 17.82]
t=4745 A0 advance_ticks(ticks=15) -> success [T 19.15 P 1.94 B 17.79]
t=4760 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.15 P 1.93 B 17.79]
t=4761 A1 observe() -> ok [T 19.15 P 1.93 B 17.79]
t=4761 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.14 P 1.93 B 17.79]
t=4762 A1 advance_ticks(ticks=14) -> pending [T 19.09 P 1.82 B 17.76]
t=4776 A1 advance_ticks(ticks=1) -> success [T 19.09 P 1.81 B 17.76]
t=4777 A0 observe() -> ok [T 19.09 P 1.81 B 17.76]
t=4777 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.08 P 1.80 B 17.76]
t=4778 A0 observe() -> ok [T 19.08 P 1.80 B 17.76]
t=4778 A0 advance_ticks(ticks=150) -> pending [T 18.52 P 0.60 B 17.50]
t=4928 A1 observe() -> ok [T 18.52 P 0.60 B 17.50]
t=4928 A0 advance_ticks(ticks=20) -> pending [T 18.45 P 0.44 B 17.47]
t=4948 A1 observe() -> ok [T 18.45 P 0.44 B 17.47]
t=4948 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.44 P 0.43 B 17.47]
t=4949 A1 advance_ticks(ticks=30) -> success [T 18.33 P 0.19 B 17.41]
t=4979 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.33 P 0.18 B 17.41]
t=4980 A0 observe() -> ok [T 20.33 P 0.18 B 17.41]
t=4980 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.32 P 0.18 B 17.41]
t=4981 A0 advance_ticks(ticks=29) -> pending [T 20.21 P 0.00 B 17.36]
t=5010 A0 advance_ticks(ticks=4) -> pending [T 20.20 P 0.00 B 17.35]
t=5014 A0 advance_ticks(ticks=2) -> pending [T 20.19 P 0.00 B 17.35]
t=5016 A0 advance_ticks(ticks=1) -> success [T 20.19 P 0.00 B 17.35]
t=5017 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.18 P 2.99 B 17.35]
t=5018 A1 observe() -> ok [T 20.18 P 2.99 B 17.35]
t=5018 A0 observe() -> ok [T 20.18 P 2.99 B 17.35]
t=5018 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.18 P 2.98 B 17.35]
t=5019 A1 observe() -> ok [T 20.18 P 2.98 B 17.35]
t=5019 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.18 P 2.98 B 17.34]
t=5020 A0 advance_ticks(ticks=150) -> pending [T 19.61 P 1.78 B 17.09]
t=5170 A0 advance_ticks(ticks=10) -> success [T 19.58 P 1.70 B 17.07]
t=5180 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.57 P 1.69 B 17.07]
t=5181 A0 advance_ticks(ticks=15) -> success [T 19.52 P 1.57 B 17.04]
t=5196 A1 observe() -> ok [T 19.52 P 1.57 B 17.04]
t=5196 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.51 P 1.56 B 17.04]
t=5197 A1 observe() -> ok [T 19.51 P 1.56 B 17.04]
t=5197 A0 advance_ticks(ticks=170) -> success [T 18.87 P 0.20 B 16.75]
t=5367 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.87 P 0.19 B 16.74]
t=5368 A0 wait_for(max_ticks=100) -> success [T 18.75 P 0.00 B 16.69]
t=5401 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.74 P 0.00 B 16.69]
t=5402 A1 observe() -> ok [T 20.74 P 0.00 B 16.69]
t=5402 A0 observe() -> ok [T 20.74 P 0.00 B 16.69]
t=5402 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.74 P 0.00 B 16.68]
t=5403 A0 observe() -> ok [T 20.74 P 0.00 B 16.68]
t=5403 A1 wait_for(max_ticks=500) -> success [T 19.02 P 0.00 B 15.89]
t=5862 A0 observe() -> ok [T 19.02 P 0.00 B 15.89]
t=5862 A1 observe() -> ok [T 19.02 P 0.00 B 15.89]
t=5862 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.01 P 0.00 B 15.89]
t=5863 A1 advance_ticks(ticks=15) -> success [T 18.96 P 0.00 B 15.86]
t=5878 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.95 P 0.00 B 15.86]
t=5879 A0 observe() -> ok [T 18.95 P 0.00 B 15.86]
t=5879 A1 advance_ticks(ticks=200) -> success [T 18.20 P 0.00 B 15.52]
t=6079 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.20 P 0.00 B 15.52]
t=6080 A1 wait_for(max_ticks=1000) -> success [T 17.75 P 0.00 B 15.31]
t=6199 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.75 P 2.99 B 15.31]
t=6200 A0 observe() -> ok [T 17.75 P 2.99 B 15.31]
t=6200 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.75 P 2.98 B 15.31]
t=6201 A1 observe() -> ok [T 17.75 P 2.98 B 15.31]
t=6201 A0 wait_for(max_ticks=400) -> success [T 16.74 P 0.83 B 14.84]
t=6470 A0 observe() -> ok [T 16.74 P 0.83 B 14.84]
t=6470 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.73 P 0.83 B 14.84]
t=6471 A1 observe() -> ok [T 16.73 P 0.83 B 14.84]
t=6471 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 16.73 P 0.82 B 14.84]
t=6472 A0 wait_for(max_ticks=100) -> success [T 16.68 P 0.71 B 14.82]
t=6486 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.67 P 0.70 B 14.81]
t=6487 A0 wait_for(max_ticks=400) -> finished [T 15.67 P 0.00 B 14.35]
