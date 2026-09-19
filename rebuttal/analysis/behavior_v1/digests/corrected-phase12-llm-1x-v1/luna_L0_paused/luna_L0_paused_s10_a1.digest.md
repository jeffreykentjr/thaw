## H. HEADER
t=0-6528 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s10_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=10
t=0-6528 outcome=loss survival=6528/18000 realized_gap=69.73 cv=1.26 turns: decision=310 dispatch=94 dispatch_all=94 observe=123 clock=93 get_rules=2 no_tool=0 fail=0
t=0-6528 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.553 censored=None infra_excluded=False
t=0-6528 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-6528 digest_version=1.1 est_tokens=10458 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1624 10% T=21.9/100 P=18.0/100 B=19.2/100 I=100.0
t=3575 20% T=25.6/100 P=6.0/100 B=19.8/100 I=100.0
t=5393 30% T=25.8/100 P=0.0/100(OFF) B=16.7/100 I=64.7
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3103 power first < 10% of max (8.92/100)
t=1 biofilter first < 25% of max (20.00/100)
t=4563-4694 power OFFLINE 131t | at onset: 
t=5276-5800 power OFFLINE 524t | at onset: 
t=6366-6528 power OFFLINE until death/horizon | at onset: 
t=4563 integrity first < 100 (99.00)
t=6528 integrity floor 0.00
t=6528 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-588 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 269t in 1 spans (long: t=287-556) | turns: 5 dispatch, 8 observe, 7 clock, 0 fail
t=589-1236 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 313t in 2 spans (long: t=891-1172) | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=1237-1926 A0.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.0->22.0] | idle 479t in 2 spans (long: t=1607-1926) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=1927-2566 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.4->24.4] | idle 319t in 1 spans (long: t=2215-2534) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=2567-3606 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.2->24.2] | idle 809t in 2 spans (long: t=2765-3103,t=3135-3606) | turns: 5 dispatch, 17 observe, 6 clock, 0 fail
t=3607-4694 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.0->28.0] | idle 769t in 3 spans (long: t=3893-4163,t=4266-4694) | turns: 5 dispatch, 5 observe, 8 clock, 0 fail
t=4695-5084 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.9->26.9] | idle 160t in 1 spans | turns: 5 dispatch, 2 observe, 5 clock, 0 fail
t=5085-5801 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.3->27.2] | idle 368t in 3 spans (long: t=5409-5678) | turns: 5 dispatch, 8 observe, 4 clock, 0 fail
t=5802-6528 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.7->29.7] | idle 327t in 2 spans (long: t=6097-6366) | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=0-6528 A0 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'thermal': 9} mean_cycle=724t idle=3813t (58.4% of survival; threshold 25t of loop 500t) turns={'observe': 63, 'move_to': 18, 'advance_ticks': 36, 'gather': 9, 'wait_for': 13, 'process': 9, 'deposit': 9}
t=3-589 A1.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 21.7->24.7] | idle 337t in 2 spans (long: t=220-507) | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=590-1237 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.9->19.9] | idle 312t in 1 spans (long: t=892-1204) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=1238-1927 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.8->23.8] | idle 370t in 2 spans (long: t=1624-1894) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=1928-2567 A1.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.6->19.6] | idle 303t in 2 spans (long: t=2232-2502) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=2568-3236 A1.C5 Z0>Z1 ?t | gather x2 XenofloraSample GeothermalOre xeno/ore | >Z0 ?t | process x2 | deposit x1 thermal [T 24.0->27.0] deposit x1 biofilter [B 18.4->20.4] | idle 297t in 2 spans (long: t=2903-3172) | turns: 8 dispatch, 8 observe, 6 clock, 0 fail
t=3237-4164 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.5->27.5] | idle 718t in 2 spans (long: t=3606-4164) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=4165-5085 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 640t in 3 spans (long: t=4694-5085) | turns: 5 dispatch, 10 observe, 8 clock, 0 fail
t=5086-5802 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 445t in 3 spans (long: t=5410-5679) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=5803-6486 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.9->27.9] | idle 474t in 2 spans (long: t=6172-6486) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=6487-6528 A1.C10 Z0>Z2 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 1 clock, 0 fail
t=0-6528 A1 SUMMARY cycles=10 slots/trip={0: 1, 1: 8, 2: 1} lane_mix={'?': 1, 'biofilter': 3, 'thermal': 4, 'power': 2} mean_cycle=652t idle=3896t (59.7% of survival; threshold 25t of loop 500t) turns={'observe': 60, 'move_to': 19, 'advance_ticks': 36, 'gather': 10, 'wait_for': 8, 'process': 10, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 91/94 dispatch turns (basis action already ended: 56; arrival bets while basis showed en route: 35; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=203 E.4 conversation_reset (not tied to a compaction row)
t=203 E.5 conversation_reset (not tied to a compaction row)
t=203 E.6 conversation_reset (not tied to a compaction row)
t=219 E.7 conversation_reset (not tied to a compaction row)
t=220 E.8 conversation_reset (not tied to a compaction row)
t=270 E.9 conversation_reset (not tied to a compaction row)
t=286 E.10 conversation_reset (not tied to a compaction row)
t=287 E.11 conversation_reset (not tied to a compaction row)
t=507 E.12 conversation_reset (not tied to a compaction row)
t=508 E.13 conversation_reset (not tied to a compaction row)
t=538 E.14 conversation_reset (not tied to a compaction row)
t=539 E.15 conversation_reset (not tied to a compaction row)
t=556 E.16 conversation_reset (not tied to a compaction row)
t=557 E.17 conversation_reset (not tied to a compaction row)
t=587 E.18 conversation_reset (not tied to a compaction row)
t=588 E.19 conversation_reset (not tied to a compaction row)
t=589 E.20 conversation_reset (not tied to a compaction row)
t=590 E.21 conversation_reset (not tied to a compaction row)
t=859 E.22 conversation_reset (not tied to a compaction row)
t=874 E.23 conversation_reset (not tied to a compaction row)
t=875 E.24 conversation_reset (not tied to a compaction row)
t=890 E.25 conversation_reset (not tied to a compaction row)
t=891 E.26 conversation_reset (not tied to a compaction row)
t=892 E.27 conversation_reset (not tied to a compaction row)
t=1172 E.28 conversation_reset (not tied to a compaction row)
t=1173 E.29 conversation_reset (not tied to a compaction row)
t=1204 E.30 conversation_reset (not tied to a compaction row)
t=1205 E.31 conversation_reset (not tied to a compaction row)
t=1236 E.32 conversation_reset (not tied to a compaction row)
t=1237 E.33 conversation_reset (not tied to a compaction row)
t=1238 E.34 conversation_reset (not tied to a compaction row)
t=1398 E.35 conversation_reset (not tied to a compaction row)
t=1414 E.36 conversation_reset (not tied to a compaction row)
t=1415 E.37 conversation_reset (not tied to a compaction row)
t=1576 E.38 conversation_reset (not tied to a compaction row)
t=1606 E.39 conversation_reset (not tied to a compaction row)
t=1607 E.40 conversation_reset (not tied to a compaction row)
t=1608 E.41 conversation_reset (not tied to a compaction row)
t=1623 E.42 conversation_reset (not tied to a compaction row)
t=1624 E.43 conversation_reset (not tied to a compaction row)
t=1894 E.44 conversation_reset (not tied to a compaction row)
t=1925 E.45 conversation_reset (not tied to a compaction row)
t=1926 E.46 conversation_reset (not tied to a compaction row)
t=1927 E.47 conversation_reset (not tied to a compaction row)
t=1928 E.48 conversation_reset (not tied to a compaction row)
t=2198 E.49 conversation_reset (not tied to a compaction row)
t=2199 E.50 conversation_reset (not tied to a compaction row)
t=2214 E.51 conversation_reset (not tied to a compaction row)
t=2215 E.52 conversation_reset (not tied to a compaction row)
t=2216 E.53 conversation_reset (not tied to a compaction row)
t=2231 E.54 conversation_reset (not tied to a compaction row)
t=2232 E.55 conversation_reset (not tied to a compaction row)
t=2472 E.56 conversation_reset (not tied to a compaction row)
t=2472 E.57 conversation_reset (not tied to a compaction row)
t=2503 E.58 conversation_reset (not tied to a compaction row)
t=2533 E.59 conversation_reset (not tied to a compaction row)
t=2534 E.60 conversation_reset (not tied to a compaction row)
t=2564 E.61 conversation_reset (not tied to a compaction row)
t=2566 E.62 conversation_reset (not tied to a compaction row)
t=2567 E.63 conversation_reset (not tied to a compaction row)
t=2568 E.64 conversation_reset (not tied to a compaction row)
t=2749 E.65 conversation_reset (not tied to a compaction row)
t=2765 E.66 conversation_reset (not tied to a compaction row)
t=2765 E.67 conversation_reset (not tied to a compaction row)
t=2865 E.68 conversation_reset (not tied to a compaction row)
t=2866 E.69 conversation_reset (not tied to a compaction row)
t=2882 E.70 conversation_reset (not tied to a compaction row)
t=2902 E.71 conversation_reset (not tied to a compaction row)
t=2903 E.72 conversation_reset (not tied to a compaction row)
t=3103 E.73 conversation_reset (not tied to a compaction row)
t=3103 E.74 conversation_reset (not tied to a compaction row)
t=3103 E.75 conversation_reset (not tied to a compaction row)
t=3104 E.76 conversation_reset (not tied to a compaction row)
t=3134 E.77 conversation_reset (not tied to a compaction row)
t=3135 E.78 conversation_reset (not tied to a compaction row)
t=3155 E.79 conversation_reset (not tied to a compaction row)
t=3172 E.80 conversation_reset (not tied to a compaction row)
t=3173 E.81 conversation_reset (not tied to a compaction row)
t=3203 E.82 conversation_reset (not tied to a compaction row)
t=3205 E.83 conversation_reset (not tied to a compaction row)
t=3235 E.84 conversation_reset (not tied to a compaction row)
t=3236 E.85 conversation_reset (not tied to a compaction row)
t=3237 E.86 conversation_reset (not tied to a compaction row)
t=3387 E.87 conversation_reset (not tied to a compaction row)
t=3397 E.88 conversation_reset (not tied to a compaction row)
t=3398 E.89 conversation_reset (not tied to a compaction row)
t=3413 E.90 conversation_reset (not tied to a compaction row)
t=3414 E.91 conversation_reset (not tied to a compaction row)
t=3574 E.92 conversation_reset (not tied to a compaction row)
t=3575 E.93 conversation_reset (not tied to a compaction row)
t=3606 E.94 conversation_reset (not tied to a compaction row)
t=3607 E.95 conversation_reset (not tied to a compaction row)
t=3874 E.96 conversation_reset (not tied to a compaction row)
t=3876 E.97 conversation_reset (not tied to a compaction row)
t=3877 E.98 conversation_reset (not tied to a compaction row)
t=3893 E.99 conversation_reset (not tied to a compaction row)
t=4163 E.100 conversation_reset (not tied to a compaction row)
t=4164 E.101 conversation_reset (not tied to a compaction row)
t=4165 E.102 conversation_reset (not tied to a compaction row)
t=4266 E.103 conversation_reset (not tied to a compaction row)
t=4366 E.104 conversation_reset (not tied to a compaction row)
t=4367 E.105 conversation_reset (not tied to a compaction row)
t=4382 E.106 conversation_reset (not tied to a compaction row)
t=4383 E.107 conversation_reset (not tied to a compaction row)
t=4563 E.108 integrity 100.0->99.0 over 1 steps (declining)
t=4563 E.109 power OFFLINE (buffer 0.00) | agents: 
t=4563 E.110 conversation_reset (not tied to a compaction row)
t=4573-4634 E.111 integrity 99.0->91.9 over 3 steps (declining)
t=4573 E.112 conversation_reset (not tied to a compaction row)
t=4634 E.113 conversation_reset (not tied to a compaction row)
t=4664-4693 E.114 integrity 91.9->86.0 over 5 steps (declining)
t=4664 E.115 conversation_reset (not tied to a compaction row)
t=4687 E.116 conversation_reset (not tied to a compaction row)
t=4693 E.117 conversation_reset (not tied to a compaction row)
t=4694 E.118 power back ONLINE (offline since t=4563)
t=4694 E.119 conversation_reset (not tied to a compaction row)
t=4695 E.120 conversation_reset (not tied to a compaction row)
t=4795 E.121 conversation_reset (not tied to a compaction row)
t=4875 E.122 conversation_reset (not tied to a compaction row)
t=4891 E.123 conversation_reset (not tied to a compaction row)
t=4892 E.124 conversation_reset (not tied to a compaction row)
t=5052 E.125 conversation_reset (not tied to a compaction row)
t=5083 E.126 conversation_reset (not tied to a compaction row)
t=5084 E.127 conversation_reset (not tied to a compaction row)
t=5085 E.128 conversation_reset (not tied to a compaction row)
t=5086 E.129 conversation_reset (not tied to a compaction row)
t=5276 E.130 integrity 86.0->76.4 over 1 steps (declining)
t=5276 E.131 power OFFLINE (buffer 0.00) | agents: 
t=5276 E.132 conversation_reset (not tied to a compaction row)
t=5277-5292 E.133 integrity 76.4->74.8 over 2 steps (declining)
t=5277 E.134 conversation_reset (not tied to a compaction row)
t=5292 E.135 conversation_reset (not tied to a compaction row)
t=5392-5393 E.136 integrity 74.8->64.7 over 2 steps (declining)
t=5393 E.137 conversation_reset (not tied to a compaction row)
t=5393 E.138 conversation_reset (not tied to a compaction row)
t=5408-5409 E.139 integrity 64.7->63.1 over 2 steps (declining)
t=5408 E.140 conversation_reset (not tied to a compaction row)
t=5409 E.141 conversation_reset (not tied to a compaction row)
t=5410 E.142 integrity 63.1->63.0 over 1 steps (declining)
t=5410 E.143 conversation_reset (not tied to a compaction row)
t=5610-5679 E.144 integrity 63.0->36.1 over 3 steps (declining)
t=5610 E.145 conversation_reset (not tied to a compaction row)
t=5679 E.146 conversation_reset (not tied to a compaction row)
t=5680-5799 E.147 integrity 36.1->24.1 over 5 steps (declining)
t=5680 E.148 conversation_reset (not tied to a compaction row)
t=5790 E.149 conversation_reset (not tied to a compaction row)
t=5799 E.150 conversation_reset (not tied to a compaction row)
t=5800 E.151 power back ONLINE (offline since t=5276)
t=5800 E.152 conversation_reset (not tied to a compaction row)
t=5801 E.153 conversation_reset (not tied to a compaction row)
t=5802 E.154 conversation_reset (not tied to a compaction row)
t=5803 E.155 conversation_reset (not tied to a compaction row)
t=5963 E.156 conversation_reset (not tied to a compaction row)
t=5964 E.157 conversation_reset (not tied to a compaction row)
t=5979 E.158 conversation_reset (not tied to a compaction row)
t=5980 E.159 conversation_reset (not tied to a compaction row)
t=6080 E.160 conversation_reset (not tied to a compaction row)
t=6081 E.161 conversation_reset (not tied to a compaction row)
t=6095 E.162 conversation_reset (not tied to a compaction row)
t=6097 E.163 conversation_reset (not tied to a compaction row)
t=6097 E.164 conversation_reset (not tied to a compaction row)
t=6141 E.165 conversation_reset (not tied to a compaction row)
t=6172 E.166 conversation_reset (not tied to a compaction row)
t=6366-6486 E.167 integrity 24.1->4.1 over 5 steps (declining)
t=6366 E.168 power OFFLINE (buffer 0.00) | agents: 
t=6366 E.169 conversation_reset (not tied to a compaction row)
t=6467 E.170 conversation_reset (not tied to a compaction row)
t=6486 E.171 conversation_reset (not tied to a compaction row)
t=6487 E.172 integrity 4.1->4.0 over 1 steps (declining)
t=6487 E.173 conversation_reset (not tied to a compaction row)
t=6528 E.174 integrity 4.0->0.0 over 1 steps (declining)
t=6528 E.175 terminal_state -> terminal_loss
t=6097-6528 TERMINAL SEGMENT (last 15 decision turns):
t=6097 A1 observe() -> ok [T 26.14 P 1.17 B 15.49]
t=6097 A1 wait_for(max_ticks=300) -> success [T 25.98 P 0.90 B 15.41]
t=6140 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.97 P 0.90 B 15.41]
t=6141 A1 wait_for(max_ticks=100) -> success [T 25.86 P 0.71 B 15.36]
t=6171 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.86 P 0.71 B 15.36]
t=6172 A0 observe() -> ok [T 27.86 P 0.71 B 15.36]
t=6172 A0 wait_for(max_ticks=300) -> success [T 27.13 P 0.00 B 15.02]
t=6366 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.12 P 0.00 B 15.02]
t=6367 A0 wait_for(max_ticks=100) -> pending [T 26.75 P 0.00 B 14.85]
t=6467 A0 wait_for(max_ticks=20) -> success [T 26.68 P 0.00 B 14.82]
t=6485 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.68 P 0.00 B 14.82]
t=6486 A1 observe() -> ok [T 29.68 P 0.00 B 14.82]
t=6486 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.67 P 0.00 B 14.81]
t=6487 A0 observe() -> ok [T 29.67 P 0.00 B 14.81]
t=6487 A1 wait_for(max_ticks=300) -> finished [T 29.52 P 0.00 B 14.74]
t=5802-6528 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5802 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.24 P 2.98 B 15.99]
t=5963 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.64 P 1.99 B 15.72]
t=5979 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.58 P 1.89 B 15.69]
t=6080 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.20 P 1.27 B 15.51]
t=6096 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.14 P 1.17 B 15.49]
t=6140 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.97 P 0.90 B 15.41]
t=6171 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.86 P 0.71 B 15.36]
t=6366 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.12 P 0.00 B 15.02]
t=6485 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.68 P 0.00 B 14.82]
t=6486 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.67 P 0.00 B 14.81]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=28 observe=33 wait_for=7 advance_ticks=18 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:13
t=1800-3600 dispatch=29 observe=42 wait_for=1 advance_ticks=25 get_rules=2 no_tool=0 fail=0 | dispatch balance A0:10 A1:19
t=3600-5400 dispatch=20 observe=28 wait_for=5 advance_ticks=20 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:8
t=5400-7200 dispatch=17 observe=20 wait_for=8 advance_ticks=9 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=203 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=180) -> pending [T 19.31 P 23.87 B 19.68]
t=183 A1 advance_ticks(ticks=20) -> success [T 19.24 P 23.75 B 19.65]
t=203 A0 observe() -> ok [T 19.24 P 23.75 B 19.65]
t=203 A1 observe() -> ok [T 19.24 P 23.75 B 19.65]
t=203 A0 observe() -> ok [T 19.24 P 23.75 B 19.65]
t=203 A1 observe() -> ok [T 19.24 P 23.75 B 19.65]
t=203 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=None) [T 19.24 P 23.75 B 19.65]
t=204 A1 wait_for(max_ticks=30) -> success [T 19.18 P 23.65 B 19.62]
t=219 A0 observe() -> ok [T 19.18 P 23.65 B 19.62]
t=219 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.18 P 23.65 B 19.62]
t=220 A0 observe() -> ok [T 19.18 P 23.65 B 19.62]
t=220 A0 advance_ticks(ticks=50) -> pending [T 18.99 P 23.34 B 19.53]
t=270 A0 gather(resource_type=GeothermalOre) -> started [T 18.98 P 23.33 B 19.53]
t=271 A0 wait_for(max_ticks=30) -> success [T 18.93 P 23.24 B 19.51]
t=286 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 23.24 B 19.51]
t=287 A1 observe() -> ok [T 18.92 P 23.24 B 19.51]
t=287 A0 advance_ticks(ticks=100) -> pending [T 18.55 P 22.62 B 19.33]
t=387 A0 advance_ticks(ticks=120) -> pending [T 18.10 P 21.88 B 19.13]
t=507 A1 observe() -> ok [T 18.10 P 21.88 B 19.13]
t=507 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.10 P 21.88 B 19.12]
t=508 A0 observe() -> ok [T 18.10 P 21.88 B 19.12]
t=508 A1 wait_for(max_ticks=100) -> success [T 17.98 P 21.69 B 19.07]
t=538 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.98 P 24.69 B 19.07]
t=539 A0 observe() -> ok [T 17.98 P 24.69 B 19.07]
t=539 A1 observe() -> ok [T 17.98 P 24.69 B 19.07]
t=539 A0 wait_for(max_ticks=30) -> success [T 17.92 P 24.58 B 19.04]
t=556 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.91 P 24.57 B 19.04]
t=557 A1 observe() -> ok [T 17.91 P 24.57 B 19.04]
t=557 A0 observe() -> ok [T 17.91 P 24.57 B 19.04]
t=557 A0 wait_for(max_ticks=40) -> success [T 17.80 P 24.39 B 18.99]
t=587 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.80 P 24.38 B 18.99]
t=588 A1 observe() -> ok [T 20.80 P 24.38 B 18.99]
t=588 A0 observe() -> ok [T 20.80 P 24.38 B 18.99]
t=588 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.79 P 24.38 B 18.98]
t=589 A1 observe() -> ok [T 20.79 P 24.38 B 18.98]
t=589 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.79 P 24.37 B 18.98]
t=590 A0 wait_for(max_ticks=400) -> success [T 19.78 P 22.72 B 18.52]
t=858 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.78 P 22.72 B 18.52]
t=859 A0 advance_ticks(ticks=15) -> success [T 19.72 P 22.63 B 18.49]
t=874 A1 observe() -> ok [T 19.72 P 22.63 B 18.49]
t=874 A0 observe() -> ok [T 19.72 P 22.63 B 18.49]
t=874 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.72 P 22.62 B 18.49]
t=875 A1 advance_ticks(ticks=15) -> success [T 19.66 P 22.53 B 18.47]
t=890 A0 observe() -> ok [T 19.66 P 22.53 B 18.47]
t=890 A1 observe() -> ok [T 19.66 P 22.53 B 18.47]
t=890 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.66 P 22.52 B 18.46]
t=891 A1 observe() -> ok [T 19.66 P 22.52 B 18.46]
t=891 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.66 P 22.51 B 18.46]
t=892 A1 advance_ticks(ticks=200) -> pending [T 18.91 P 21.28 B 18.12]
t=1092 A1 advance_ticks(ticks=80) -> success [T 18.61 P 20.79 B 17.98]
t=1172 A0 observe() -> ok [T 18.61 P 20.79 B 17.98]
t=1172 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.60 P 20.79 B 17.98]
t=1173 A0 advance_ticks(ticks=30) -> success [T 18.49 P 20.60 B 17.93]
t=1203 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.49 P 20.60 B 17.92]
t=1204 A1 observe() -> ok [T 21.49 P 20.60 B 17.92]
t=1204 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.48 P 20.59 B 17.92]
t=1205 A1 advance_ticks(ticks=30) -> success [T 21.37 P 20.41 B 17.87]
t=1235 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.37 P 20.40 B 19.87]
t=1236 A0 observe() -> ok [T 21.37 P 20.40 B 19.87]
t=1236 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.36 P 20.39 B 19.87]
t=1237 A1 observe() -> ok [T 21.36 P 20.39 B 19.87]
t=1237 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.36 P 20.39 B 19.87]
t=1238 A0 advance_ticks(ticks=160) -> success [T 20.76 P 19.40 B 19.59]
t=1398 A0 observe() -> ok [T 20.76 P 19.40 B 19.59]
t=1398 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.75 P 19.40 B 19.59]
t=1399 A0 advance_ticks(ticks=15) -> success [T 20.70 P 19.30 B 19.56]
t=1414 A1 observe() -> ok [T 20.70 P 19.30 B 19.56]
t=1414 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.69 P 19.30 B 19.56]
t=1415 A0 wait_for(max_ticks=400) -> success [T 20.09 P 18.31 B 19.28]
t=1575 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.09 P 18.31 B 19.28]
t=1576 A0 advance_ticks(ticks=29) -> pending [T 19.98 P 18.13 B 19.23]
t=1605 A0 advance_ticks(ticks=1) -> success [T 19.98 P 18.12 B 19.23]
t=1606 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.97 P 18.12 B 19.23]
t=1607 A1 observe() -> ok [T 21.97 P 18.12 B 19.23]
t=1607 A0 observe() -> ok [T 21.97 P 18.12 B 19.23]
t=1607 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.97 P 18.11 B 19.23]
t=1608 A1 advance_ticks(ticks=14) -> pending [T 21.92 P 18.03 B 19.20]
t=1622 A1 advance_ticks(ticks=1) -> success [T 21.91 P 18.02 B 19.20]
t=1623 A0 observe() -> ok [T 21.91 P 18.02 B 19.20]
t=1623 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.91 P 18.01 B 19.20]
t=1624 A0 observe() -> ok [T 21.91 P 18.01 B 19.20]
t=1624 A1 advance_ticks(ticks=270) -> success [T 20.90 P 16.35 B 18.73]
t=1894 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.89 P 16.35 B 18.73]
t=1895 A1 advance_ticks(ticks=30) -> success [T 20.78 P 16.16 B 18.68]
t=1925 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.78 P 16.16 B 18.68]
t=1926 A0 observe() -> ok [T 23.78 P 16.16 B 18.68]
t=1926 A1 observe() -> ok [T 23.78 P 16.16 B 18.68]
t=1926 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.77 P 16.15 B 18.68]
t=1927 A1 observe() -> ok [T 23.77 P 16.15 B 18.68]
t=1927 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.77 P 16.14 B 18.68]
t=1928 A0 advance_ticks(ticks=270) -> success [T 22.76 P 14.48 B 18.21]
t=2198 A0 observe() -> ok [T 22.76 P 14.48 B 18.21]
t=2198 A1 observe() -> ok [T 22.76 P 14.48 B 18.21]
t=2198 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.75 P 14.48 B 18.21]
t=2199 A0 advance_ticks(ticks=15) -> success [T 22.70 P 14.39 B 18.18]
t=2214 A1 observe() -> ok [T 22.70 P 14.39 B 18.18]
t=2214 A0 observe() -> ok [T 22.70 P 14.39 B 18.18]
t=2214 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.69 P 14.38 B 18.18]
t=2215 A1 observe() -> ok [T 22.69 P 14.38 B 18.18]
t=2215 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.69 P 14.37 B 18.18]
t=2216 A1 advance_ticks(ticks=15) -> success [T 22.63 P 14.28 B 18.15]
t=2231 A0 observe() -> ok [T 22.63 P 14.28 B 18.15]
t=2231 A1 observe() -> ok [T 22.63 P 14.28 B 18.15]
t=2231 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.63 P 14.27 B 18.15]
t=2232 A0 observe() -> ok [T 22.63 P 14.27 B 18.15]
t=2232 A0 advance_ticks(ticks=240) -> pending [T 21.73 P 12.80 B 17.74]
t=2472 A0 observe() -> ok [T 21.73 P 12.80 B 17.74]
t=2472 A1 observe() -> ok [T 21.73 P 12.80 B 17.74]
t=2472 A1 advance_ticks(ticks=30) -> success [T 21.62 P 12.61 B 17.69]
t=2502 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.61 P 12.61 B 17.68]
t=2503 A1 advance_ticks(ticks=29) -> pending [T 21.51 P 12.43 B 17.63]
t=2532 A1 advance_ticks(ticks=1) -> success [T 21.50 P 12.42 B 17.63]
t=2533 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.50 P 12.42 B 19.63]
t=2534 A0 observe() -> ok [T 21.50 P 12.42 B 19.63]
t=2534 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.49 P 12.41 B 19.63]
t=2535 A0 advance_ticks(ticks=29) -> pending [T 21.39 P 12.23 B 19.58]
t=2564 A0 advance_ticks(ticks=1) -> success [T 21.38 P 12.23 B 19.58]
t=2565 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.38 P 12.22 B 19.58]
t=2566 A1 observe() -> ok [T 24.38 P 12.22 B 19.58]
t=2566 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.37 P 12.21 B 19.57]
t=2567 A1 observe() -> ok [T 24.37 P 12.21 B 19.57]
t=2567 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.37 P 12.21 B 19.57]
t=2568 A0 advance_ticks(ticks=180) -> success [T 23.70 P 11.10 B 19.26]
t=2748 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.69 P 11.09 B 19.26]
t=2749 A0 advance_ticks(ticks=15) -> success [T 23.64 P 11.00 B 19.23]
t=2764 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.63 P 11.00 B 19.23]
t=2765 A0 observe() -> ok [T 23.63 P 11.00 B 19.23]
t=2765 A1 observe() -> ok [T 23.63 P 11.00 B 19.23]
t=2765 A0 observe() -> ok [T 23.63 P 11.00 B 19.23]
t=2765 A0 advance_ticks(ticks=100) -> pending [T 23.26 P 10.38 B 19.06]
t=2865 A1 observe() -> ok [T 23.26 P 10.38 B 19.06]
t=2865 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 23.25 P 10.38 B 19.06]
t=2866 A1 advance_ticks(ticks=15) -> success [T 23.20 P 10.28 B 19.03]
t=2881 A1 gather(resource_type=GeothermalOre) -> started STALE(ended,age=None) [T 23.19 P 10.28 B 19.03]
t=2882 A0 observe() -> ok [T 23.19 P 10.28 B 19.03]
t=2882 A1 advance_ticks(ticks=20) -> success [T 23.12 P 10.15 B 19.00]
t=2902 A0 observe() -> ok [T 23.12 P 10.15 B 19.00]
t=2902 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.11 P 10.15 B 18.99]
t=2903 A0 observe() -> ok [T 23.11 P 10.15 B 18.99]
t=2903 A0 advance_ticks(ticks=200) -> success [T 22.36 P 8.92 B 18.65]
t=3103 A1 observe() -> ok [T 22.36 P 8.92 B 18.65]
t=3103 CTRL get_rules() -> ok [T 22.36 P 8.92 B 18.65]
t=3103 A0 observe() -> ok [T 22.36 P 8.92 B 18.65]
t=3103 A1 observe() -> ok [T 22.36 P 8.92 B 18.65]
t=3103 A0 observe() -> ok [T 22.36 P 8.92 B 18.65]
t=3103 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.36 P 8.91 B 18.65]
t=3104 A1 observe() -> ok [T 22.36 P 8.91 B 18.65]
t=3104 A0 advance_ticks(ticks=30) -> success [T 22.25 P 8.73 B 18.60]
t=3134 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.24 P 8.72 B 18.59]
t=3135 A1 observe() -> ok [T 24.24 P 8.72 B 18.59]
t=3135 A0 observe() -> ok [T 24.24 P 8.72 B 18.59]
t=3135 A1 advance_ticks(ticks=20) -> pending [T 24.17 P 8.60 B 18.56]
t=3155 A0 observe() -> ok [T 24.17 P 8.60 B 18.56]
t=3155 A1 wait_for(max_ticks=100) -> success [T 24.11 P 8.49 B 18.53]
t=3172 A1 observe() -> ok [T 24.11 P 8.49 B 18.53]
t=3172 A1 process(input_slot=1,station=0) -> started STALE(arrival_bet,age=None) [T 24.10 P 8.49 B 18.53]
t=3173 A0 observe() -> ok [T 24.10 P 8.49 B 18.53]
t=3173 A1 advance_ticks(ticks=30) -> success [T 23.99 P 8.30 B 18.48]
t=3203 A1 deposit(target=0,slot=2) -> success STALE(ended,age=None) [T 26.99 P 8.30 B 18.48]
t=3204 A1 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 26.98 P 8.29 B 18.47]
t=3205 A0 observe() -> ok [T 26.98 P 8.29 B 18.47]
t=3205 A1 advance_ticks(ticks=30) -> success [T 26.87 P 8.11 B 18.42]
t=3235 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.87 P 8.10 B 20.42]
t=3236 A0 observe() -> ok [T 26.87 P 8.10 B 20.42]
t=3236 A1 observe() -> ok [T 26.87 P 8.10 B 20.42]
t=3236 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.86 P 8.09 B 20.42]
t=3237 A0 observe() -> ok [T 26.86 P 8.09 B 20.42]
t=3237 A0 advance_ticks(ticks=150) -> success [T 26.30 P 7.17 B 20.16]
t=3387 A1 observe() -> ok [T 26.30 P 7.17 B 20.16]
t=3387 A1 advance_ticks(ticks=10) -> success [T 26.26 P 7.11 B 20.14]
t=3397 A1 observe() -> ok [T 26.26 P 7.11 B 20.14]
t=3397 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.26 P 7.10 B 20.14]
t=3398 A0 observe() -> ok [T 26.26 P 7.10 B 20.14]
t=3398 A1 advance_ticks(ticks=15) -> success [T 26.20 P 7.01 B 20.12]
t=3413 A0 observe() -> ok [T 26.20 P 7.01 B 20.12]
t=3413 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.20 P 7.00 B 20.11]
t=3414 A0 observe() -> ok [T 26.20 P 7.00 B 20.11]
t=3414 A1 advance_ticks(ticks=160) -> success [T 25.60 P 6.02 B 19.84]
t=3574 CTRL get_rules() -> ok [T 25.60 P 6.02 B 19.84]
t=3574 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.59 P 6.01 B 19.84]
t=3575 A1 advance_ticks(ticks=30) -> success [T 25.48 P 5.83 B 19.78]
t=3605 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.48 P 5.82 B 19.78]
t=3606 A0 observe() -> ok [T 27.48 P 5.82 B 19.78]
t=3606 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 27.47 P 5.82 B 19.78]
t=3607 A1 observe() -> ok [T 27.47 P 5.82 B 19.78]
t=3607 A0 advance_ticks(ticks=267) -> pending [T 26.47 P 4.18 B 19.32]
t=3874 A0 advance_ticks(ticks=2) -> success [T 26.47 P 4.16 B 19.32]
t=3876 A0 observe() -> ok [T 26.47 P 4.16 B 19.32]
t=3876 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.46 P 4.16 B 19.32]
t=3877 A1 observe() -> ok [T 26.46 P 4.16 B 19.32]
t=3877 A0 advance_ticks(ticks=15) -> success [T 26.41 P 4.07 B 19.29]
t=3892 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.40 P 4.06 B 19.29]
t=3893 A1 observe() -> ok [T 26.40 P 4.06 B 19.29]
t=3893 A0 advance_ticks(ticks=270) -> success [T 25.39 P 2.40 B 18.82]
t=4163 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.39 P 2.39 B 18.82]
t=4164 A1 observe() -> ok [T 25.39 P 2.39 B 18.82]
t=4164 A0 observe() -> ok [T 25.39 P 2.39 B 18.82]
t=4164 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.38 P 2.39 B 18.82]
t=4165 A0 advance_ticks(ticks=100) -> success [T 25.01 P 1.77 B 18.65]
t=4265 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.00 P 1.77 B 18.64]
t=4266 A1 observe() -> ok [T 28.00 P 1.77 B 18.64]
t=4266 A0 advance_ticks(ticks=100) -> success [T 27.63 P 1.15 B 18.47]
t=4366 A1 observe() -> ok [T 27.63 P 1.15 B 18.47]
t=4366 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 27.62 P 1.14 B 18.47]
t=4367 A1 advance_ticks(ticks=14) -> pending [T 27.57 P 1.06 B 18.45]
t=4381 A1 advance_ticks(ticks=1) -> success [T 27.57 P 1.05 B 18.44]
t=4382 A0 observe() -> ok [T 27.57 P 1.05 B 18.44]
t=4382 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.56 P 1.05 B 18.44]
t=4383 A0 observe() -> ok [T 27.56 P 1.05 B 18.44]
t=4383 A0 advance_ticks(ticks=180) -> success [T 26.89 P 0.00 B 18.13]
t=4563 A1 observe() -> ok [T 26.89 P 0.00 B 18.13]
t=4563 A1 advance_ticks(ticks=10) -> success [T 26.85 P 0.00 B 18.12]
t=4573 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.85 P 0.00 B 18.11]
t=4574 A0 advance_ticks(ticks=60) -> success [T 26.62 P 0.00 B 18.01]
t=4634 A1 observe() -> ok [T 26.62 P 0.00 B 18.01]
t=4634 A1 advance_ticks(ticks=30) -> pending [T 26.51 P 0.00 B 17.96]
t=4664 A1 advance_ticks(ticks=15) -> pending [T 26.45 P 0.00 B 17.93]
t=4679 A1 advance_ticks(ticks=8) -> pending [T 26.42 P 0.00 B 17.92]
t=4687 A1 advance_ticks(ticks=4) -> pending [T 26.41 P 0.00 B 17.91]
t=4691 A1 advance_ticks(ticks=2) -> success [T 26.40 P 0.00 B 17.91]
t=4693 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.40 P 2.99 B 17.91]
t=4694 A0 observe() -> ok [T 26.40 P 2.99 B 17.91]
t=4694 A1 observe() -> ok [T 26.40 P 2.99 B 17.91]
t=4694 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.39 P 2.99 B 17.90]
t=4695 A1 observe() -> ok [T 26.39 P 2.99 B 17.90]
t=4695 A0 advance_ticks(ticks=100) -> pending [T 26.02 P 2.37 B 17.73]
t=4795 A1 observe() -> ok [T 26.02 P 2.37 B 17.73]
t=4795 A0 advance_ticks(ticks=80) -> success [T 25.72 P 1.88 B 17.59]
t=4875 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.72 P 1.87 B 17.59]
t=4876 A0 wait_for(max_ticks=30) -> success [T 25.66 P 1.78 B 17.57]
t=4891 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.66 P 1.78 B 17.57]
t=4892 A1 observe() -> ok [T 25.66 P 1.78 B 17.57]
t=4892 A0 observe() -> ok [T 25.66 P 1.78 B 17.57]
t=4892 A0 wait_for(max_ticks=400) -> success [T 25.06 P 0.79 B 17.29]
t=5052 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.05 P 0.79 B 17.29]
t=5053 A0 wait_for(max_ticks=100) -> success [T 24.94 P 0.60 B 17.24]
t=5083 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.94 P 0.60 B 17.23]
t=5084 A1 observe() -> ok [T 26.94 P 0.60 B 17.23]
t=5084 A0 observe() -> ok [T 26.94 P 0.60 B 17.23]
t=5084 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.93 P 0.59 B 17.23]
t=5085 A1 observe() -> ok [T 26.93 P 0.59 B 17.23]
t=5085 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 26.93 P 0.58 B 17.23]
t=5086 A1 wait_for(max_ticks=500) -> success [T 26.22 P 0.00 B 16.90]
t=5276 A1 observe() -> ok [T 26.22 P 0.00 B 16.90]
t=5276 A0 observe() -> ok [T 26.22 P 0.00 B 16.90]
t=5276 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 26.21 P 0.00 B 16.90]
t=5277 A1 advance_ticks(ticks=15) -> success [T 26.16 P 0.00 B 16.88]
t=5292 A0 observe() -> ok [T 26.16 P 0.00 B 16.88]
t=5292 A0 advance_ticks(ticks=100) -> success [T 25.78 P 0.00 B 16.70]
t=5392 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.78 P 0.00 B 16.70]
t=5393 A0 observe() -> ok [T 25.78 P 0.00 B 16.70]
t=5393 A1 observe() -> ok [T 25.78 P 0.00 B 16.70]
t=5393 A0 observe() -> ok [T 25.78 P 0.00 B 16.70]
t=5393 A0 wait_for(max_ticks=30) -> success [T 25.72 P 0.00 B 16.68]
t=5408 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.72 P 0.00 B 16.67]
t=5409 A1 observe() -> ok [T 25.72 P 0.00 B 16.67]
t=5409 A0 observe() -> ok [T 25.72 P 0.00 B 16.67]
t=5409 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.71 P 0.00 B 16.67]
t=5410 A0 observe() -> ok [T 25.71 P 0.00 B 16.67]
t=5410 A0 advance_ticks(ticks=200) -> pending [T 24.96 P 0.00 B 16.33]
t=5610 A0 wait_for(max_ticks=100) -> success [T 24.71 P 0.00 B 16.21]
t=5678 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.70 P 0.00 B 16.21]
t=5679 A1 observe() -> ok [T 24.70 P 0.00 B 16.21]
t=5679 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.70 P 0.00 B 16.21]
t=5680 A1 wait_for(max_ticks=100) -> pending [T 24.33 P 0.00 B 16.03]
t=5780 A1 advance_ticks(ticks=10) -> pending [T 24.29 P 0.00 B 16.02]
t=5790 A1 advance_ticks(ticks=6) -> pending [T 24.27 P 0.00 B 16.01]
t=5796 A1 advance_ticks(ticks=3) -> success [T 24.25 P 0.00 B 16.00]
t=5799 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.25 P 2.99 B 16.00]
t=5800 A0 observe() -> ok [T 24.25 P 2.99 B 16.00]
t=5800 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.25 P 2.99 B 16.00]
t=5801 A1 observe() -> ok [T 27.25 P 2.99 B 16.00]
t=5801 A0 observe() -> ok [T 27.25 P 2.99 B 16.00]
t=5801 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 27.24 P 2.98 B 16.00]
t=5802 A1 observe() -> ok [T 27.24 P 2.98 B 16.00]
t=5802 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.24 P 2.98 B 15.99]
t=5803 A1 advance_ticks(ticks=160) -> success [T 26.64 P 1.99 B 15.72]
t=5963 A0 observe() -> ok [T 26.64 P 1.99 B 15.72]
t=5963 A1 observe() -> ok [T 26.64 P 1.99 B 15.72]
t=5963 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.64 P 1.99 B 15.72]
t=5964 A0 observe() -> ok [T 26.64 P 1.99 B 15.72]
t=5964 A1 advance_ticks(ticks=15) -> success [T 26.58 P 1.89 B 15.69]
t=5979 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.58 P 1.89 B 15.69]
t=5980 A0 observe() -> ok [T 26.58 P 1.89 B 15.69]
t=5980 A0 advance_ticks(ticks=100) -> success [T 26.20 P 1.27 B 15.52]
t=6080 A0 observe() -> ok [T 26.20 P 1.27 B 15.52]
t=6080 A1 observe() -> ok [T 26.20 P 1.27 B 15.52]
t=6080 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.20 P 1.27 B 15.51]
t=6081 A1 observe() -> ok [T 26.20 P 1.27 B 15.51]
t=6081 A0 advance_ticks(ticks=14) -> pending [T 26.14 P 1.18 B 15.49]
t=6095 A0 advance_ticks(ticks=1) -> success [T 26.14 P 1.17 B 15.49]
t=6096 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.14 P 1.17 B 15.49]
t=6097 A0 observe() -> ok [T 26.14 P 1.17 B 15.49]
t=6097 A1 observe() -> ok [T 26.14 P 1.17 B 15.49]
t=6097 A1 wait_for(max_ticks=300) -> success [T 25.98 P 0.90 B 15.41]
t=6140 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.97 P 0.90 B 15.41]
t=6141 A1 wait_for(max_ticks=100) -> success [T 25.86 P 0.71 B 15.36]
t=6171 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.86 P 0.71 B 15.36]
t=6172 A0 observe() -> ok [T 27.86 P 0.71 B 15.36]
t=6172 A0 wait_for(max_ticks=300) -> success [T 27.13 P 0.00 B 15.02]
t=6366 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.12 P 0.00 B 15.02]
t=6367 A0 wait_for(max_ticks=100) -> pending [T 26.75 P 0.00 B 14.85]
t=6467 A0 wait_for(max_ticks=20) -> success [T 26.68 P 0.00 B 14.82]
t=6485 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.68 P 0.00 B 14.82]
t=6486 A1 observe() -> ok [T 29.68 P 0.00 B 14.82]
t=6486 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.67 P 0.00 B 14.81]
t=6487 A0 observe() -> ok [T 29.67 P 0.00 B 14.81]
t=6487 A1 wait_for(max_ticks=300) -> finished [T 29.52 P 0.00 B 14.74]
