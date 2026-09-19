## H. HEADER
t=0-6528 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s6_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=6
t=0-6528 outcome=loss survival=6528/18000 realized_gap=69.40 cv=1.36 turns: decision=302 dispatch=94 dispatch_all=94 observe=118 clock=89 get_rules=0 no_tool=0 fail=1
t=0-6528 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.416 censored=None infra_excluded=False
t=0-6528 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-6528 digest_version=1.1 est_tokens=10322 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1697 10% T=19.6/100 P=17.6/100 B=19.1/100 I=100.0
t=3590 20% T=23.5/100 P=5.9/100 B=17.8/100 I=100.0
t=5264 30% T=24.3/100 P=0.0/100(OFF) B=18.9/100 I=77.6
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3109 power first < 10% of max (8.88/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5141-5842 power OFFLINE 701t | at onset: 
t=6349-6528 power OFFLINE until death/horizon | at onset: 
t=5141 integrity first < 100 (89.90)
t=6528 integrity floor 0.00
t=6528 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-588 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 269t in 1 spans (long: t=287-556) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=589-1209 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->21.6] | idle 301t in 2 spans (long: t=876-1145) | turns: 5 dispatch, 2 observe, 3 clock, 0 fail
t=1210-1866 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.1->22.1] | idle 320t in 1 spans (long: t=1497-1817) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=1867-2236 A0.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.6->22.6] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 6 clock, 0 fail
t=2237-3144 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->23.3] | idle 589t in 2 spans (long: t=2523-2809,t=2841-3144) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=3145-3812 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.0->26.0] | idle 347t in 2 spans (long: t=3433-3710) | turns: 5 dispatch, 11 observe, 7 clock, 0 fail
t=3813-4507 A0.C7 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.2->18.2] | idle 361t in 1 spans (long: t=4112-4473) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=4508-5263 A0.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.7->25.7] | idle 543t in 2 spans (long: t=4881-5263) | turns: 5 dispatch, 7 observe, 7 clock, 0 fail
t=5264-5842 A0.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 309t in 2 spans (long: t=5471-5722) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=5843-6528 A0.C10 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.5->24.5] | idle 335t in 2 spans (long: t=6129-6406) | turns: 5 dispatch, 6 observe, 7 clock, 0 fail
t=0-6528 A0 SUMMARY cycles=10 slots/trip={1: 10} lane_mix={'thermal': 8, 'biofilter': 1, 'power': 1} mean_cycle=652t idle=3534t (54.1% of survival; threshold 25t of loop 500t) turns={'observe': 58, 'move_to': 20, 'advance_ticks': 36, 'gather': 10, 'wait_for': 17, 'process': 10, 'deposit': 10}
t=3-589 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.7->24.7] | idle 342t in 2 spans (long: t=215-507) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=590-1480 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.9->19.9] | idle 571t in 2 spans (long: t=877-1177,t=1209-1480) | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=1481-2523 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.2->20.2] | idle 724t in 3 spans (long: t=1866-2144,t=2176-2523) | turns: 5 dispatch, 11 observe, 2 clock, 0 fail
t=2524-3145 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.2->25.2] | idle 302t in 2 spans (long: t=2842-3112) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3146-3813 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.6->7.6] | idle 427t in 3 spans | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=3814-4508 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.1->25.1] | idle 483t in 3 spans | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=4509-5262 A1.C7 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.9->18.9] | idle 404t in 3 spans (long: t=4867-5141) | turns: 5 dispatch, 9 observe, 4 clock, 1 fail
t=5263-5843 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.5->24.5] | idle 341t in 3 spans | turns: 5 dispatch, 4 observe, 10 clock, 0 fail
t=5844-6528 A1.C9 Z0>Z2>Z3 ?t | RETARGET t=5845>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | idle 354t in 1 spans (long: t=6035-6389) | turns: 4 dispatch, 6 observe, 4 clock, 0 fail
t=0-6528 A1 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'power': 3, 'biofilter': 3, 'thermal': 3} mean_cycle=724t idle=3948t (60.5% of survival; threshold 25t of loop 500t) turns={'observe': 60, 'move_to': 19, 'advance_ticks': 24, 'gather': 10, 'process': 8, 'wait_for': 12, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 91/95 dispatch turns (basis action already ended: 55; arrival bets while basis showed en route: 36; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=198 E.4 conversation_reset (not tied to a compaction row)
t=199 E.5 conversation_reset (not tied to a compaction row)
t=214 E.6 conversation_reset (not tied to a compaction row)
t=215 E.7 conversation_reset (not tied to a compaction row)
t=270 E.8 conversation_reset (not tied to a compaction row)
t=270 E.9 conversation_reset (not tied to a compaction row)
t=286 E.10 conversation_reset (not tied to a compaction row)
t=287 E.11 conversation_reset (not tied to a compaction row)
t=507 E.12 conversation_reset (not tied to a compaction row)
t=538 E.13 conversation_reset (not tied to a compaction row)
t=539 E.14 conversation_reset (not tied to a compaction row)
t=556 E.15 conversation_reset (not tied to a compaction row)
t=587 E.16 conversation_reset (not tied to a compaction row)
t=588 E.17 conversation_reset (not tied to a compaction row)
t=589 E.18 conversation_reset (not tied to a compaction row)
t=590 E.19 conversation_reset (not tied to a compaction row)
t=859 E.20 conversation_reset (not tied to a compaction row)
t=860 E.21 conversation_reset (not tied to a compaction row)
t=875 E.22 conversation_reset (not tied to a compaction row)
t=877 E.23 conversation_reset (not tied to a compaction row)
t=1146 E.24 conversation_reset (not tied to a compaction row)
t=1177 E.25 conversation_reset (not tied to a compaction row)
t=1178 E.26 conversation_reset (not tied to a compaction row)
t=1209 E.27 conversation_reset (not tied to a compaction row)
t=1210 E.28 conversation_reset (not tied to a compaction row)
t=1479 E.29 conversation_reset (not tied to a compaction row)
t=1479 E.30 conversation_reset (not tied to a compaction row)
t=1479 E.31 conversation_reset (not tied to a compaction row)
t=1480 E.32 conversation_reset (not tied to a compaction row)
t=1481 E.33 conversation_reset (not tied to a compaction row)
t=1496 E.34 conversation_reset (not tied to a compaction row)
t=1697 E.35 conversation_reset (not tied to a compaction row)
t=1697 E.36 conversation_reset (not tied to a compaction row)
t=1817 E.37 conversation_reset (not tied to a compaction row)
t=1848 E.38 conversation_reset (not tied to a compaction row)
t=1849 E.39 conversation_reset (not tied to a compaction row)
t=1865 E.40 conversation_reset (not tied to a compaction row)
t=1866 E.41 conversation_reset (not tied to a compaction row)
t=1867 E.42 conversation_reset (not tied to a compaction row)
t=2027 E.43 conversation_reset (not tied to a compaction row)
t=2043 E.44 conversation_reset (not tied to a compaction row)
t=2044 E.45 conversation_reset (not tied to a compaction row)
t=2144 E.46 conversation_reset (not tied to a compaction row)
t=2175 E.47 conversation_reset (not tied to a compaction row)
t=2176 E.48 conversation_reset (not tied to a compaction row)
t=2204 E.49 conversation_reset (not tied to a compaction row)
t=2205 E.50 conversation_reset (not tied to a compaction row)
t=2235 E.51 conversation_reset (not tied to a compaction row)
t=2236 E.52 conversation_reset (not tied to a compaction row)
t=2237 E.53 conversation_reset (not tied to a compaction row)
t=2506 E.54 conversation_reset (not tied to a compaction row)
t=2506 E.55 conversation_reset (not tied to a compaction row)
t=2507 E.56 conversation_reset (not tied to a compaction row)
t=2523 E.57 conversation_reset (not tied to a compaction row)
t=2524 E.58 conversation_reset (not tied to a compaction row)
t=2793 E.59 conversation_reset (not tied to a compaction row)
t=2794 E.60 conversation_reset (not tied to a compaction row)
t=2809 E.61 conversation_reset (not tied to a compaction row)
t=2840 E.62 conversation_reset (not tied to a compaction row)
t=2841 E.63 conversation_reset (not tied to a compaction row)
t=2842 E.64 conversation_reset (not tied to a compaction row)
t=3109 E.65 conversation_reset (not tied to a compaction row)
t=3112 E.66 conversation_reset (not tied to a compaction row)
t=3143 E.67 conversation_reset (not tied to a compaction row)
t=3144 E.68 conversation_reset (not tied to a compaction row)
t=3145 E.69 conversation_reset (not tied to a compaction row)
t=3146 E.70 conversation_reset (not tied to a compaction row)
t=3296 E.71 conversation_reset (not tied to a compaction row)
t=3416 E.72 conversation_reset (not tied to a compaction row)
t=3417 E.73 conversation_reset (not tied to a compaction row)
t=3433 E.74 conversation_reset (not tied to a compaction row)
t=3433 E.75 conversation_reset (not tied to a compaction row)
t=3434 E.76 conversation_reset (not tied to a compaction row)
t=3449 E.77 conversation_reset (not tied to a compaction row)
t=3589 E.78 conversation_reset (not tied to a compaction row)
t=3590 E.79 conversation_reset (not tied to a compaction row)
t=3710 E.80 conversation_reset (not tied to a compaction row)
t=3711 E.81 conversation_reset (not tied to a compaction row)
t=3741 E.82 conversation_reset (not tied to a compaction row)
t=3742 E.83 conversation_reset (not tied to a compaction row)
t=3780 E.84 conversation_reset (not tied to a compaction row)
t=3781 E.85 conversation_reset (not tied to a compaction row)
t=3811 E.86 conversation_reset (not tied to a compaction row)
t=3812 E.87 conversation_reset (not tied to a compaction row)
t=3813 E.88 conversation_reset (not tied to a compaction row)
t=3814 E.89 conversation_reset (not tied to a compaction row)
t=4094 E.90 conversation_reset (not tied to a compaction row)
t=4095 E.91 conversation_reset (not tied to a compaction row)
t=4111 E.92 conversation_reset (not tied to a compaction row)
t=4312 E.93 conversation_reset (not tied to a compaction row)
t=4313 E.94 conversation_reset (not tied to a compaction row)
t=4473 E.95 conversation_reset (not tied to a compaction row)
t=4474 E.96 conversation_reset (not tied to a compaction row)
t=4475 E.97 conversation_reset (not tied to a compaction row)
t=4506 E.98 conversation_reset (not tied to a compaction row)
t=4507 E.99 conversation_reset (not tied to a compaction row)
t=4508 E.100 conversation_reset (not tied to a compaction row)
t=4509 E.101 conversation_reset (not tied to a compaction row)
t=4661 E.102 conversation_reset (not tied to a compaction row)
t=4671 E.103 conversation_reset (not tied to a compaction row)
t=4672 E.104 conversation_reset (not tied to a compaction row)
t=4688 E.105 conversation_reset (not tied to a compaction row)
t=4778 E.106 conversation_reset (not tied to a compaction row)
t=4778 E.107 A1 gather(resource_node=9) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=4778
t=4779 E.108 conversation_reset (not tied to a compaction row)
t=4779 E.109 conversation_reset (not tied to a compaction row)
t=4839 E.110 conversation_reset (not tied to a compaction row)
t=4850 E.111 conversation_reset (not tied to a compaction row)
t=4851 E.112 conversation_reset (not tied to a compaction row)
t=4867 E.113 conversation_reset (not tied to a compaction row)
t=4880 E.114 conversation_reset (not tied to a compaction row)
t=4881 E.115 conversation_reset (not tied to a compaction row)
t=5141-5142 E.116 integrity 100.0->89.8 over 2 steps (declining)
t=5141 E.117 power OFFLINE (buffer 0.00) | agents: 
t=5141 E.118 conversation_reset (not tied to a compaction row)
t=5142 E.119 conversation_reset (not tied to a compaction row)
t=5261 E.120 integrity 89.8->77.9 over 1 steps (declining)
t=5261 E.121 conversation_reset (not tied to a compaction row)
t=5262 E.122 integrity 77.9->77.8 over 1 steps (declining)
t=5262 E.123 conversation_reset (not tied to a compaction row)
t=5263 E.124 integrity 77.8->77.7 over 1 steps (declining)
t=5263 E.125 conversation_reset (not tied to a compaction row)
t=5264 E.126 integrity 77.7->77.6 over 1 steps (declining)
t=5264 E.127 conversation_reset (not tied to a compaction row)
t=5423 E.128 integrity 77.6->61.7 over 1 steps (declining)
t=5423 E.129 conversation_reset (not tied to a compaction row)
t=5424-5440 E.130 integrity 61.7->60.0 over 3 steps (declining)
t=5424 E.131 conversation_reset (not tied to a compaction row)
t=5440 E.132 conversation_reset (not tied to a compaction row)
t=5454 E.133 integrity 60.0->58.6 over 1 steps (declining)
t=5454 E.134 conversation_reset (not tied to a compaction row)
t=5455-5471 E.135 integrity 58.6->56.9 over 3 steps (declining)
t=5455 E.136 conversation_reset (not tied to a compaction row)
t=5471 E.137 conversation_reset (not tied to a compaction row)
t=5591-5722 E.138 integrity 56.9->31.8 over 10 steps (declining)
t=5591 E.139 conversation_reset (not tied to a compaction row)
t=5602 E.140 conversation_reset (not tied to a compaction row)
t=5692 E.141 conversation_reset (not tied to a compaction row)
t=5715 E.142 conversation_reset (not tied to a compaction row)
t=5721 E.143 conversation_reset (not tied to a compaction row)
t=5722 E.144 conversation_reset (not tied to a compaction row)
t=5723-5841 E.145 integrity 31.8->19.9 over 3 steps (declining)
t=5823 E.146 conversation_reset (not tied to a compaction row)
t=5842 E.147 power back ONLINE (offline since t=5141)
t=5842 E.148 conversation_reset (not tied to a compaction row)
t=5842 E.149 conversation_reset (not tied to a compaction row)
t=5843 E.150 conversation_reset (not tied to a compaction row)
t=5844 E.151 conversation_reset (not tied to a compaction row)
t=5844 E.152 INTERRUPT A1 move_to retargeted while moving (est arrival t=6004)
t=6015 E.153 conversation_reset (not tied to a compaction row)
t=6015 E.154 conversation_reset (not tied to a compaction row)
t=6112 E.155 conversation_reset (not tied to a compaction row)
t=6113 E.156 conversation_reset (not tied to a compaction row)
t=6129 E.157 conversation_reset (not tied to a compaction row)
t=6229 E.158 conversation_reset (not tied to a compaction row)
t=6349 E.159 integrity 19.9->17.8 over 1 steps (declining)
t=6349 E.160 power OFFLINE (buffer 0.00) | agents: 
t=6349 E.161 conversation_reset (not tied to a compaction row)
t=6389 E.162 integrity 17.8->13.8 over 1 steps (declining)
t=6389 E.163 conversation_reset (not tied to a compaction row)
t=6390 E.164 integrity 13.8->13.7 over 1 steps (declining)
t=6390 E.165 conversation_reset (not tied to a compaction row)
t=6405-6406 E.166 integrity 13.7->12.1 over 2 steps (declining)
t=6405 E.167 conversation_reset (not tied to a compaction row)
t=6406 E.168 conversation_reset (not tied to a compaction row)
t=6407-6526 E.169 integrity 12.1->0.1 over 4 steps (declining)
t=6467 E.170 conversation_reset (not tied to a compaction row)
t=6526 E.171 conversation_reset (not tied to a compaction row)
t=6527 E.172 integrity 0.1->0.0 over 1 steps (declining)
t=6527 E.173 conversation_reset (not tied to a compaction row)
t=6528 E.174 integrity 0.0->0.0 over 1 steps (declining)
t=6528 E.175 terminal_state -> terminal_loss
t=6349-6528 TERMINAL SEGMENT (last 15 decision turns):
t=6349 A0 advance_ticks(ticks=40) -> pending [T 22.04 P 0.00 B 16.98]
t=6389 A1 observe() -> ok [T 22.04 P 0.00 B 16.98]
t=6389 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.04 P 0.00 B 16.98]
t=6390 A0 observe() -> ok [T 22.04 P 0.00 B 16.98]
t=6390 A1 wait_for(max_ticks=30) -> success [T 21.98 P 0.00 B 16.96]
t=6405 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.98 P 0.00 B 16.95]
t=6406 A0 observe() -> ok [T 21.98 P 0.00 B 16.95]
t=6406 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.97 P 0.00 B 16.95]
t=6407 A0 advance_ticks(ticks=60) -> pending [T 21.75 P 0.00 B 16.85]
t=6467 A0 wait_for(max_ticks=100) -> success [T 21.53 P 0.00 B 16.75]
t=6525 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.53 P 0.00 B 16.75]
t=6526 A1 observe() -> ok [T 24.53 P 0.00 B 16.75]
t=6526 A1 advance_ticks(ticks=1) -> pending [T 24.52 P 0.00 B 16.75]
t=6527 A0 observe() -> ok [T 24.52 P 0.00 B 16.75]
t=6527 A1 advance_ticks(ticks=100) -> finished [T 24.52 P 0.00 B 16.74]
t=5841-6528 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5841 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.09 P 2.99 B 17.93]
t=5842 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.09 P 2.99 B 17.93]
t=5843 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.09 P 2.98 B 17.92]
t=5844 A1 move_to(target_zone=3) -> pending [T 24.08 P 2.98 B 17.92]
t=6112 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.08 P 1.33 B 17.46]
t=6128 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.02 P 1.23 B 17.43]
t=6389 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.04 P 0.00 B 16.98]
t=6405 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.98 P 0.00 B 16.95]
t=6406 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.97 P 0.00 B 16.95]
t=6525 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.53 P 0.00 B 16.75]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=24 observe=29 wait_for=9 advance_ticks=10 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:11
t=1800-3600 dispatch=27 observe=34 wait_for=9 advance_ticks=15 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:12
t=3600-5400 dispatch=27 observe=34 wait_for=4 advance_ticks=18 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=5400-7200 dispatch=17 observe=21 wait_for=7 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:8
t=1479 longest consecutive observe run: 5 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 advance_ticks(ticks=170) -> pending [T 19.35 P 23.94 B 19.70]
t=173 A1 advance_ticks(ticks=25) -> success [T 19.26 P 23.78 B 19.66]
t=198 A0 observe() -> ok [T 19.26 P 23.78 B 19.66]
t=198 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.25 P 23.78 B 19.66]
t=199 A1 advance_ticks(ticks=15) -> success [T 19.20 P 23.68 B 19.63]
t=214 A0 observe() -> ok [T 19.20 P 23.68 B 19.63]
t=214 A1 observe() -> ok [T 19.20 P 23.68 B 19.63]
t=214 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.19 P 23.68 B 19.63]
t=215 A0 observe() -> ok [T 19.19 P 23.68 B 19.63]
t=215 A0 advance_ticks(ticks=55) -> pending [T 18.99 P 23.34 B 19.53]
t=270 A1 observe() -> ok [T 18.99 P 23.34 B 19.53]
t=270 A0 observe() -> ok [T 18.99 P 23.34 B 19.53]
t=270 A0 gather(resource_type=GeothermalOre) -> started [T 18.98 P 23.33 B 19.53]
t=271 A0 advance_ticks(ticks=15) -> success [T 18.93 P 23.24 B 19.51]
t=286 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 23.24 B 19.51]
t=287 A1 observe() -> ok [T 18.92 P 23.24 B 19.51]
t=287 A0 advance_ticks(ticks=100) -> pending [T 18.55 P 22.62 B 19.33]
t=387 A1 advance_ticks(ticks=120) -> success [T 18.10 P 21.88 B 19.13]
t=507 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.10 P 21.88 B 19.12]
t=508 A1 wait_for(max_ticks=40) -> success [T 17.98 P 21.69 B 19.07]
t=538 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.98 P 24.69 B 19.07]
t=539 A0 observe() -> ok [T 17.98 P 24.69 B 19.07]
t=539 A1 observe() -> ok [T 17.98 P 24.69 B 19.07]
t=539 A0 wait_for(max_ticks=100) -> success [T 17.92 P 24.58 B 19.04]
t=556 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.91 P 24.57 B 19.04]
t=557 A0 wait_for(max_ticks=1000) -> success [T 17.80 P 24.39 B 18.99]
t=587 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.80 P 24.38 B 18.99]
t=588 A1 observe() -> ok [T 20.80 P 24.38 B 18.99]
t=588 A0 observe() -> ok [T 20.80 P 24.38 B 18.99]
t=588 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.79 P 24.38 B 18.98]
t=589 A1 observe() -> ok [T 20.79 P 24.38 B 18.98]
t=589 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.79 P 24.37 B 18.98]
t=590 A1 wait_for(max_ticks=400) -> success [T 19.78 P 22.72 B 18.52]
t=859 A0 observe() -> ok [T 19.78 P 22.72 B 18.52]
t=859 A1 observe() -> ok [T 19.78 P 22.72 B 18.52]
t=859 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.78 P 22.71 B 18.52]
t=860 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.77 P 22.71 B 18.52]
t=861 A0 wait_for(max_ticks=100) -> success [T 19.72 P 22.62 B 18.49]
t=875 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.72 P 22.61 B 18.49]
t=876 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.71 P 22.61 B 18.49]
t=877 A0 wait_for(max_ticks=400) -> success [T 18.71 P 20.96 B 18.03]
t=1145 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.70 P 20.95 B 18.02]
t=1146 A0 wait_for(max_ticks=100) -> success [T 18.59 P 20.77 B 17.97]
t=1176 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.59 P 20.76 B 17.97]
t=1177 A1 observe() -> ok [T 21.59 P 20.76 B 17.97]
t=1177 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.58 P 20.76 B 17.97]
t=1178 A1 wait_for(max_ticks=1000) -> success [T 21.47 P 20.57 B 17.92]
t=1208 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.47 P 20.57 B 19.92]
t=1209 A0 observe() -> ok [T 21.47 P 20.57 B 19.92]
t=1209 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.46 P 20.56 B 19.91]
t=1210 A1 observe() -> ok [T 21.46 P 20.56 B 19.91]
t=1210 A0 wait_for(max_ticks=500) -> success [T 20.45 P 18.91 B 19.45]
t=1479 A1 observe() -> ok [T 20.45 P 18.91 B 19.45]
t=1479 A0 observe() -> ok [T 20.45 P 18.91 B 19.45]
t=1479 A1 observe() -> ok [T 20.45 P 18.91 B 19.45]
t=1479 A0 observe() -> ok [T 20.45 P 18.91 B 19.45]
t=1479 A1 observe() -> ok [T 20.45 P 18.91 B 19.45]
t=1479 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.45 P 18.90 B 19.45]
t=1480 A1 observe() -> ok [T 20.45 P 18.90 B 19.45]
t=1480 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.45 P 18.89 B 19.45]
t=1481 A0 observe() -> ok [T 20.45 P 18.89 B 19.45]
t=1481 A0 advance_ticks(ticks=15) -> success [T 20.39 P 18.80 B 19.42]
t=1496 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.39 P 18.79 B 19.42]
t=1497 A0 advance_ticks(ticks=200) -> pending [T 19.64 P 17.56 B 19.07]
t=1697 A0 observe() -> ok [T 19.64 P 17.56 B 19.07]
t=1697 A1 observe() -> ok [T 19.64 P 17.56 B 19.07]
t=1697 A0 observe() -> ok [T 19.64 P 17.56 B 19.07]
t=1697 A0 advance_ticks(ticks=120) -> success [T 19.19 P 16.83 B 18.87]
t=1817 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.18 P 16.82 B 18.87]
t=1818 A0 wait_for(max_ticks=100) -> success [T 19.07 P 16.64 B 18.81]
t=1848 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.07 P 16.63 B 18.81]
t=1849 A1 observe() -> ok [T 22.07 P 16.63 B 18.81]
t=1849 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.06 P 16.62 B 18.81]
t=1850 A1 wait_for(max_ticks=100) -> success [T 22.01 P 16.53 B 18.78]
t=1865 A0 observe() -> ok [T 22.01 P 16.53 B 18.78]
t=1865 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.00 P 16.53 B 18.78]
t=1866 A0 observe() -> ok [T 22.00 P 16.53 B 18.78]
t=1866 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.00 P 16.52 B 18.78]
t=1867 A0 advance_ticks(ticks=150) -> pending [T 21.44 P 15.60 B 18.52]
t=2017 A0 advance_ticks(ticks=10) -> success [T 21.40 P 15.54 B 18.50]
t=2027 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.40 P 15.53 B 18.50]
t=2028 A0 wait_for(max_ticks=30) -> success [T 21.34 P 15.44 B 18.48]
t=2043 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.34 P 15.43 B 18.48]
t=2044 A1 observe() -> ok [T 21.34 P 15.43 B 18.48]
t=2044 A0 advance_ticks(ticks=100) -> pending [T 20.96 P 14.82 B 18.30]
t=2144 A1 observe() -> ok [T 20.96 P 14.82 B 18.30]
t=2144 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.96 P 14.81 B 18.30]
t=2145 A1 wait_for(max_ticks=40) -> success [T 20.84 P 14.63 B 18.25]
t=2175 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.84 P 14.62 B 20.25]
t=2176 A0 observe() -> ok [T 20.84 P 14.62 B 20.25]
t=2176 A1 observe() -> ok [T 20.84 P 14.62 B 20.25]
t=2176 A0 wait_for(max_ticks=500) -> success [T 20.74 P 14.45 B 20.20]
t=2204 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.73 P 14.44 B 20.20]
t=2205 A1 observe() -> ok [T 20.73 P 14.44 B 20.20]
t=2205 A0 observe() -> ok [T 20.73 P 14.44 B 20.20]
t=2205 A0 wait_for(max_ticks=100) -> success [T 20.62 P 14.26 B 20.15]
t=2235 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.62 P 14.25 B 20.14]
t=2236 A1 observe() -> ok [T 22.62 P 14.25 B 20.14]
t=2236 A0 observe() -> ok [T 22.62 P 14.25 B 20.14]
t=2236 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.61 P 14.24 B 20.14]
t=2237 A1 observe() -> ok [T 22.61 P 14.24 B 20.14]
t=2237 A0 wait_for(max_ticks=400) -> success [T 21.60 P 12.59 B 19.68]
t=2506 A1 observe() -> ok [T 21.60 P 12.59 B 19.68]
t=2506 A0 observe() -> ok [T 21.60 P 12.59 B 19.68]
t=2506 A1 observe() -> ok [T 21.60 P 12.59 B 19.68]
t=2506 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.60 P 12.58 B 19.68]
t=2507 A0 wait_for(max_ticks=30) -> success [T 21.54 P 12.49 B 19.65]
t=2522 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.54 P 12.48 B 19.65]
t=2523 A1 observe() -> ok [T 21.54 P 12.48 B 19.65]
t=2523 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.54 P 12.48 B 19.65]
t=2524 A1 advance_ticks(ticks=250) -> pending [T 20.60 P 10.94 B 19.22]
t=2774 A1 wait_for(max_ticks=50) -> success [T 20.53 P 10.82 B 19.18]
t=2793 A1 observe() -> ok [T 20.53 P 10.82 B 19.18]
t=2793 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.52 P 10.82 B 19.18]
t=2794 A1 advance_ticks(ticks=15) -> success [T 20.47 P 10.73 B 19.16]
t=2809 A0 observe() -> ok [T 20.47 P 10.73 B 19.16]
t=2809 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.46 P 10.72 B 19.15]
t=2810 A0 advance_ticks(ticks=30) -> success [T 20.35 P 10.54 B 19.10]
t=2840 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.35 P 10.53 B 19.10]
t=2841 A1 observe() -> ok [T 23.35 P 10.53 B 19.10]
t=2841 A0 observe() -> ok [T 23.35 P 10.53 B 19.10]
t=2841 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.34 P 10.52 B 19.10]
t=2842 A0 observe() -> ok [T 23.34 P 10.52 B 19.10]
t=2842 A0 advance_ticks(ticks=267) -> success [T 22.34 P 8.88 B 18.64]
t=3109 A1 observe() -> ok [T 22.34 P 8.88 B 18.64]
t=3109 A1 advance_ticks(ticks=3) -> success [T 22.33 P 8.86 B 18.63]
t=3112 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.33 P 8.86 B 18.63]
t=3113 A0 advance_ticks(ticks=30) -> success [T 22.21 P 8.67 B 18.58]
t=3143 A1 observe() -> ok [T 22.21 P 8.67 B 18.58]
t=3143 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.21 P 8.67 B 18.58]
t=3144 A0 observe() -> ok [T 25.21 P 8.67 B 18.58]
t=3144 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.21 P 8.66 B 18.58]
t=3145 A1 observe() -> ok [T 25.21 P 8.66 B 18.58]
t=3145 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.20 P 8.65 B 18.58]
t=3146 A0 advance_ticks(ticks=150) -> pending [T 24.64 P 7.73 B 18.32]
t=3296 A1 observe() -> ok [T 24.64 P 7.73 B 18.32]
t=3296 A0 observe() -> ok [T 24.64 P 7.73 B 18.32]
t=3296 A0 advance_ticks(ticks=120) -> success [T 24.19 P 6.99 B 18.11]
t=3416 A0 observe() -> ok [T 24.19 P 6.99 B 18.11]
t=3416 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.19 P 6.99 B 18.11]
t=3417 A0 advance_ticks(ticks=15) -> success [T 24.13 P 6.89 B 18.08]
t=3432 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.13 P 6.89 B 18.08]
t=3433 A0 observe() -> ok [T 24.13 P 6.89 B 18.08]
t=3433 A1 observe() -> ok [T 24.13 P 6.89 B 18.08]
t=3433 A0 observe() -> ok [T 24.13 P 6.89 B 18.08]
t=3433 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.12 P 6.88 B 18.08]
t=3434 A1 advance_ticks(ticks=15) -> success [T 24.07 P 6.79 B 18.05]
t=3449 A0 observe() -> ok [T 24.07 P 6.79 B 18.05]
t=3449 A0 advance_ticks(ticks=140) -> pending [T 23.54 P 5.93 B 17.81]
t=3589 A1 observe() -> ok [T 23.54 P 5.93 B 17.81]
t=3589 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.54 P 5.92 B 17.81]
t=3590 A0 observe() -> ok [T 23.54 P 5.92 B 17.81]
t=3590 A0 advance_ticks(ticks=100) -> pending [T 23.16 P 5.31 B 17.64]
t=3690 A0 advance_ticks(ticks=20) -> success [T 23.09 P 5.18 B 17.60]
t=3710 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.08 P 5.18 B 17.60]
t=3711 A1 observe() -> ok [T 23.08 P 5.18 B 17.60]
t=3711 A0 observe() -> ok [T 23.08 P 5.18 B 17.60]
t=3711 A0 advance_ticks(ticks=30) -> success [T 22.97 P 4.99 B 17.55]
t=3741 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.97 P 4.99 B 17.55]
t=3742 A1 observe() -> ok [T 25.97 P 4.99 B 17.55]
t=3742 A0 observe() -> ok [T 25.97 P 4.99 B 17.55]
t=3742 A1 wait_for(max_ticks=100) -> success [T 25.83 P 4.75 B 17.48]
t=3780 A0 observe() -> ok [T 25.83 P 4.75 B 17.48]
t=3780 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.82 P 4.75 B 17.48]
t=3781 A0 observe() -> ok [T 25.82 P 4.75 B 17.48]
t=3781 A1 wait_for(max_ticks=100) -> success [T 25.71 P 4.56 B 17.43]
t=3811 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.71 P 7.56 B 17.43]
t=3812 A0 observe() -> ok [T 25.71 P 7.56 B 17.43]
t=3812 A1 observe() -> ok [T 25.71 P 7.56 B 17.43]
t=3812 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.70 P 7.55 B 17.43]
t=3813 A1 observe() -> ok [T 25.70 P 7.55 B 17.43]
t=3813 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 25.70 P 7.55 B 17.42]
t=3814 A0 advance_ticks(ticks=160) -> pending [T 25.10 P 6.56 B 17.15]
t=3974 A1 advance_ticks(ticks=120) -> success [T 24.65 P 5.82 B 16.94]
t=4094 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.64 P 5.82 B 16.94]
t=4095 A0 observe() -> ok [T 24.64 P 5.82 B 16.94]
t=4095 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 24.64 P 5.81 B 16.94]
t=4096 A0 advance_ticks(ticks=15) -> success [T 24.58 P 5.72 B 16.91]
t=4111 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.58 P 5.71 B 16.91]
t=4112 A0 advance_ticks(ticks=200) -> pending [T 23.83 P 4.48 B 16.57]
t=4312 A1 observe() -> ok [T 23.83 P 4.48 B 16.57]
t=4312 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.83 P 4.48 B 16.56]
t=4313 A1 advance_ticks(ticks=160) -> success [T 23.23 P 3.49 B 16.29]
t=4473 A0 observe() -> ok [T 23.23 P 3.49 B 16.29]
t=4473 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.22 P 3.49 B 16.29]
t=4474 A1 observe() -> ok [T 23.22 P 3.49 B 16.29]
t=4474 A0 observe() -> ok [T 23.22 P 3.49 B 16.29]
t=4474 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.22 P 3.48 B 16.28]
t=4475 A0 advance_ticks(ticks=30) -> success [T 23.11 P 3.30 B 16.23]
t=4505 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.10 P 3.29 B 18.23]
t=4506 A1 observe() -> ok [T 23.10 P 3.29 B 18.23]
t=4506 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.10 P 3.28 B 18.23]
t=4507 A0 observe() -> ok [T 25.10 P 3.28 B 18.23]
t=4507 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 25.10 P 3.28 B 18.23]
t=4508 A1 observe() -> ok [T 25.10 P 3.28 B 18.23]
t=4508 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.09 P 3.27 B 18.23]
t=4509 A0 advance_ticks(ticks=150) -> pending [T 24.53 P 2.35 B 17.97]
t=4659 A0 advance_ticks(ticks=2) -> pending [T 24.52 P 2.34 B 17.96]
t=4661 A0 advance_ticks(ticks=10) -> success [T 24.48 P 2.27 B 17.95]
t=4671 A0 observe() -> ok [T 24.48 P 2.27 B 17.95]
t=4671 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.48 P 2.27 B 17.94]
t=4672 A1 observe() -> ok [T 24.48 P 2.27 B 17.94]
t=4672 A0 advance_ticks(ticks=15) -> success [T 24.42 P 2.18 B 17.92]
t=4687 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.42 P 2.17 B 17.92]
t=4688 A1 observe() -> ok [T 24.42 P 2.17 B 17.92]
t=4688 A1 advance_ticks(ticks=90) -> success [T 24.08 P 1.62 B 17.76]
t=4778 A1 observe() -> ok [T 24.08 P 1.62 B 17.76]
t=4778 A1 gather(resource_node=9) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 24.08 P 1.61 B 17.76]
t=4779 A1 observe() -> ok [T 24.08 P 1.61 B 17.76]
t=4779 A0 observe() -> ok [T 24.08 P 1.61 B 17.76]
t=4779 A1 observe() -> ok [T 24.08 P 1.61 B 17.76]
t=4779 A0 advance_ticks(ticks=60) -> pending [T 23.85 P 1.24 B 17.66]
t=4839 A0 advance_ticks(ticks=10) -> success [T 23.82 P 1.18 B 17.64]
t=4849 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.81 P 1.17 B 17.64]
t=4850 A1 observe() -> ok [T 23.81 P 1.17 B 17.64]
t=4850 A1 gather(resource_type=XenofloraSample) -> started STALE(ended,age=None) [T 23.81 P 1.17 B 17.64]
t=4851 A1 advance_ticks(ticks=15) -> success [T 23.75 P 1.08 B 17.61]
t=4866 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.75 P 1.07 B 17.61]
t=4867 A0 observe() -> ok [T 23.75 P 1.07 B 17.61]
t=4867 A0 advance_ticks(ticks=13) -> success [T 23.70 P 0.99 B 17.59]
t=4880 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.70 P 0.98 B 17.58]
t=4881 A1 observe() -> ok [T 25.70 P 0.98 B 17.58]
t=4881 A0 observe() -> ok [T 25.70 P 0.98 B 17.58]
t=4881 A1 advance_ticks(ticks=260) -> success [T 24.72 P 0.00 B 17.14]
t=5141 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.72 P 0.00 B 17.13]
t=5142 A0 observe() -> ok [T 24.72 P 0.00 B 17.13]
t=5142 A1 wait_for(max_ticks=200) -> success [T 24.27 P 0.00 B 16.93]
t=5261 A1 observe() -> ok [T 24.27 P 0.00 B 16.93]
t=5261 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.27 P 0.00 B 18.93]
t=5262 A0 observe() -> ok [T 24.27 P 0.00 B 18.93]
t=5262 A1 observe() -> ok [T 24.27 P 0.00 B 18.93]
t=5262 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.26 P 0.00 B 18.93]
t=5263 A0 observe() -> ok [T 24.26 P 0.00 B 18.93]
t=5263 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 24.26 P 0.00 B 18.92]
t=5264 A1 observe() -> ok [T 24.26 P 0.00 B 18.92]
t=5264 A1 wait_for(max_ticks=300) -> success [T 23.66 P 0.00 B 18.65]
t=5423 A0 observe() -> ok [T 23.66 P 0.00 B 18.65]
t=5423 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.66 P 0.00 B 18.65]
t=5424 A1 wait_for(max_ticks=30) -> success [T 23.60 P 0.00 B 18.62]
t=5439 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.60 P 0.00 B 18.62]
t=5440 A0 observe() -> ok [T 23.60 P 0.00 B 18.62]
t=5440 A0 wait_for(max_ticks=100) -> success [T 23.55 P 0.00 B 18.60]
t=5454 A0 observe() -> ok [T 23.55 P 0.00 B 18.60]
t=5454 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.54 P 0.00 B 18.59]
t=5455 A0 advance_ticks(ticks=15) -> success [T 23.49 P 0.00 B 18.57]
t=5470 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.48 P 0.00 B 18.57]
t=5471 A1 observe() -> ok [T 23.48 P 0.00 B 18.57]
t=5471 A1 advance_ticks(ticks=120) -> pending [T 23.03 P 0.00 B 18.36]
t=5591 A1 advance_ticks(ticks=10) -> success [T 23.00 P 0.00 B 18.34]
t=5601 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.99 P 0.00 B 18.34]
t=5602 A1 advance_ticks(ticks=60) -> pending [T 22.77 P 0.00 B 18.24]
t=5662 A1 advance_ticks(ticks=30) -> pending [T 22.66 P 0.00 B 18.19]
t=5692 A1 advance_ticks(ticks=15) -> pending [T 22.60 P 0.00 B 18.16]
t=5707 A1 advance_ticks(ticks=8) -> pending [T 22.57 P 0.00 B 18.15]
t=5715 A1 advance_ticks(ticks=4) -> pending [T 22.55 P 0.00 B 18.14]
t=5719 A1 advance_ticks(ticks=2) -> success [T 22.55 P 0.00 B 18.14]
t=5721 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.54 P 0.00 B 18.13]
t=5722 A0 observe() -> ok [T 24.54 P 0.00 B 18.13]
t=5722 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.54 P 0.00 B 18.13]
t=5723 A0 wait_for(max_ticks=100) -> pending [T 24.16 P 0.00 B 17.96]
t=5823 A0 wait_for(max_ticks=20) -> success [T 24.10 P 0.00 B 17.93]
t=5841 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.09 P 2.99 B 17.93]
t=5842 A0 observe() -> ok [T 24.09 P 2.99 B 17.93]
t=5842 A1 observe() -> ok [T 24.09 P 2.99 B 17.93]
t=5842 A0 observe() -> ok [T 24.09 P 2.99 B 17.93]
t=5842 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.09 P 2.99 B 17.93]
t=5843 A1 observe() -> ok [T 24.09 P 2.99 B 17.93]
t=5843 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.09 P 2.98 B 17.92]
t=5844 A1 move_to(target_zone=3) -> pending [T 24.08 P 2.98 B 17.92]
t=5845 A0 advance_ticks(ticks=170) -> pending [T 23.44 P 1.93 B 17.63]
t=6015 A0 observe() -> ok [T 23.44 P 1.93 B 17.63]
t=6015 A1 observe() -> ok [T 23.44 P 1.93 B 17.63]
t=6015 A0 observe() -> ok [T 23.44 P 1.93 B 17.63]
t=6015 A0 wait_for(max_ticks=200) -> success [T 23.08 P 1.33 B 17.46]
t=6112 A1 observe() -> ok [T 23.08 P 1.33 B 17.46]
t=6112 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.08 P 1.33 B 17.46]
t=6113 A0 advance_ticks(ticks=15) -> success [T 23.02 P 1.23 B 17.43]
t=6128 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.02 P 1.23 B 17.43]
t=6129 A1 observe() -> ok [T 23.02 P 1.23 B 17.43]
t=6129 A1 advance_ticks(ticks=100) -> pending [T 22.64 P 0.61 B 17.26]
t=6229 A0 observe() -> ok [T 22.64 P 0.61 B 17.26]
t=6229 A0 advance_ticks(ticks=120) -> pending [T 22.19 P 0.00 B 17.05]
t=6349 A1 observe() -> ok [T 22.19 P 0.00 B 17.05]
t=6349 A0 advance_ticks(ticks=40) -> pending [T 22.04 P 0.00 B 16.98]
t=6389 A1 observe() -> ok [T 22.04 P 0.00 B 16.98]
t=6389 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.04 P 0.00 B 16.98]
t=6390 A0 observe() -> ok [T 22.04 P 0.00 B 16.98]
t=6390 A1 wait_for(max_ticks=30) -> success [T 21.98 P 0.00 B 16.96]
t=6405 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.98 P 0.00 B 16.95]
t=6406 A0 observe() -> ok [T 21.98 P 0.00 B 16.95]
t=6406 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.97 P 0.00 B 16.95]
t=6407 A0 advance_ticks(ticks=60) -> pending [T 21.75 P 0.00 B 16.85]
t=6467 A0 wait_for(max_ticks=100) -> success [T 21.53 P 0.00 B 16.75]
t=6525 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.53 P 0.00 B 16.75]
t=6526 A1 observe() -> ok [T 24.53 P 0.00 B 16.75]
t=6526 A1 advance_ticks(ticks=1) -> pending [T 24.52 P 0.00 B 16.75]
t=6527 A0 observe() -> ok [T 24.52 P 0.00 B 16.75]
t=6527 A1 advance_ticks(ticks=100) -> finished [T 24.52 P 0.00 B 16.74]
