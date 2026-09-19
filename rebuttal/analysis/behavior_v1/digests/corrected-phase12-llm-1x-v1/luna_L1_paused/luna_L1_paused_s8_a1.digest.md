## H. HEADER
t=0-5628 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s8_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=8
t=0-5628 outcome=loss survival=5628/18000 realized_gap=67.64 cv=1.22 turns: decision=276 dispatch=84 dispatch_all=84 observe=104 clock=88 get_rules=0 no_tool=1 fail=0
t=0-5628 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.040 censored=None infra_excluded=False
t=0-5628 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5628 digest_version=1.1 est_tokens=9446 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1792 10% T=18.3/100 P=16.7/100 B=16.9/100 I=100.0
t=3419 20% T=23.2/100 P=6.7/100 B=14.1/100 I=100.0
t=5375 30% T=24.8/100 P=0.0/100(OFF) B=10.7/100 I=25.2
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2635 power first < 10% of max (9.93/100)
t=1 biofilter first < 25% of max (20.00/100)
t=4290-4748 power OFFLINE 458t | at onset: 
t=5374-5628 power OFFLINE until death/horizon | at onset: 
t=4290 integrity first < 100 (96.20)
t=5628 integrity floor 0.00
t=5628 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-570 A0.C1 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | idle 298t in 2 spans (long: t=301-570) | turns: 2 dispatch, 5 observe, 3 clock, 0 fail
t=571-1225 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.5->20.5] | idle 336t in 3 spans (long: t=890-1161) | turns: 5 dispatch, 8 observe, 8 clock, 0 fail
t=1226-1823 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->21.2] | idle 270t in 1 spans (long: t=1521-1791) | turns: 5 dispatch, 5 observe, 9 clock, 0 fail
t=1824-2453 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.8->23.8] | idle 300t in 1 spans (long: t=2119-2419) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=2454-3083 A0.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.9->10.9] | idle 389t in 2 spans | turns: 5 dispatch, 6 observe, 8 clock, 0 fail
t=3084-3915 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.1->25.0] | idle 496t in 3 spans (long: t=3419-3689) | turns: 5 dispatch, 6 observe, 7 clock, 0 fail
t=3916-4748 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 547t in 2 spans (long: t=4139-4628) | turns: 5 dispatch, 9 observe, 7 clock, 0 fail
t=4749-5614 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.4->27.4] | idle 517t in 4 spans (long: t=5104-5374) | turns: 5 dispatch, 5 observe, 8 clock, 0 fail
t=5615-5628 A0.C9 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 2 observe, 1 clock, 0 fail
t=0-5628 A0 SUMMARY cycles=9 slots/trip={0: 2, 1: 7} lane_mix={'thermal': 5, 'power': 2} mean_cycle=624t idle=3153t (56.0% of survival; threshold 25t of loop 500t) turns={'observe': 53, 'move_to': 17, 'advance_ticks': 47, 'wait_for': 7, 'gather': 7, 'process': 7, 'deposit': 7}
t=3-571 A1.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.0->20.0] | idle 359t in 2 spans (long: t=180-501) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=572-1226 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.2->18.2] | idle 414t in 3 spans (long: t=891-1193) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=1227-1824 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 14.0->17.0] | idle 348t in 2 spans (long: t=1444-1721) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=1825-2454 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.8->20.8] | idle 418t in 1 spans (long: t=2002-2420) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=2455-3184 A1.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.4->24.4] | idle 411t in 3 spans (long: t=2779-3051) | turns: 5 dispatch, 9 observe, 2 clock, 0 fail
t=3185-3753 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 24.9->26.9] | idle 359t in 2 spans (long: t=3418-3721) | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=3754-4139 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.5->27.5] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=4140-4749 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.6->27.6] | idle 370t in 4 spans | turns: 5 dispatch, 4 observe, 8 clock, 0 fail
t=4750-5615 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 27.0->28.9] | idle 605t in 2 spans (long: t=4947-5494) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=5616-5628 A1.C10 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-5628 A1 SUMMARY cycles=10 slots/trip={0: 1, 1: 9} lane_mix={'thermal': 7, 'power': 2} mean_cycle=562t idle=3444t (61.2% of survival; threshold 25t of loop 500t) turns={'observe': 51, 'move_to': 19, 'advance_ticks': 27, 'gather': 9, 'process': 9, 'deposit': 9, 'wait_for': 7}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 82/84 dispatch turns (basis action already ended: 50; arrival bets while basis showed en route: 32; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=163 E.4 conversation_reset (not tied to a compaction row)
t=179 E.5 conversation_reset (not tied to a compaction row)
t=180 E.6 conversation_reset (not tied to a compaction row)
t=300 E.7 conversation_reset (not tied to a compaction row)
t=301 E.8 conversation_reset (not tied to a compaction row)
t=501 E.9 conversation_reset (not tied to a compaction row)
t=502 E.10 conversation_reset (not tied to a compaction row)
t=532 E.11 conversation_reset (not tied to a compaction row)
t=533 E.12 conversation_reset (not tied to a compaction row)
t=570 E.13 conversation_reset (not tied to a compaction row)
t=571 E.14 conversation_reset (not tied to a compaction row)
t=572 E.15 conversation_reset (not tied to a compaction row)
t=812 E.16 conversation_reset (not tied to a compaction row)
t=813 E.17 conversation_reset (not tied to a compaction row)
t=873 E.18 conversation_reset (not tied to a compaction row)
t=874 E.19 conversation_reset (not tied to a compaction row)
t=889 E.20 conversation_reset (not tied to a compaction row)
t=890 E.21 conversation_reset (not tied to a compaction row)
t=891 E.22 conversation_reset (not tied to a compaction row)
t=1071 E.23 conversation_reset (not tied to a compaction row)
t=1071 E.24 conversation_reset (not tied to a compaction row)
t=1151 E.25 conversation_reset (not tied to a compaction row)
t=1162 E.26 conversation_reset (not tied to a compaction row)
t=1192 E.27 conversation_reset (not tied to a compaction row)
t=1193 E.28 conversation_reset (not tied to a compaction row)
t=1194 E.29 conversation_reset (not tied to a compaction row)
t=1224 E.30 conversation_reset (not tied to a compaction row)
t=1225 E.31 conversation_reset (not tied to a compaction row)
t=1226 E.32 conversation_reset (not tied to a compaction row)
t=1227 E.33 conversation_reset (not tied to a compaction row)
t=1407 E.34 conversation_reset (not tied to a compaction row)
t=1427 E.35 conversation_reset (not tied to a compaction row)
t=1427 E.36 conversation_reset (not tied to a compaction row)
t=1428 E.37 conversation_reset (not tied to a compaction row)
t=1444 E.38 conversation_reset (not tied to a compaction row)
t=1504 E.39 conversation_reset (not tied to a compaction row)
t=1505 E.40 conversation_reset (not tied to a compaction row)
t=1521 E.41 conversation_reset (not tied to a compaction row)
t=1721 E.42 conversation_reset (not tied to a compaction row)
t=1722 E.43 conversation_reset (not tied to a compaction row)
t=1752 E.44 conversation_reset (not tied to a compaction row)
t=1753 E.45 conversation_reset (not tied to a compaction row)
t=1791 E.46 conversation_reset (not tied to a compaction row)
t=1821 E.47 conversation_reset (not tied to a compaction row)
t=1823 E.48 conversation_reset (not tied to a compaction row)
t=1824 E.49 conversation_reset (not tied to a compaction row)
t=1825 E.50 conversation_reset (not tied to a compaction row)
t=1986 E.51 conversation_reset (not tied to a compaction row)
t=2001 E.52 conversation_reset (not tied to a compaction row)
t=2002 E.53 conversation_reset (not tied to a compaction row)
t=2102 E.54 conversation_reset (not tied to a compaction row)
t=2102 E.55 conversation_reset (not tied to a compaction row)
t=2118 E.56 conversation_reset (not tied to a compaction row)
t=2119 E.57 conversation_reset (not tied to a compaction row)
t=2279 E.58 conversation_reset (not tied to a compaction row)
t=2420 E.59 conversation_reset (not tied to a compaction row)
t=2421 E.60 conversation_reset (not tied to a compaction row)
t=2452 E.61 conversation_reset (not tied to a compaction row)
t=2453 E.62 conversation_reset (not tied to a compaction row)
t=2454 E.63 conversation_reset (not tied to a compaction row)
t=2455 E.64 conversation_reset (not tied to a compaction row)
t=2645 E.65 conversation_reset (not tied to a compaction row)
t=2661 E.66 conversation_reset (not tied to a compaction row)
t=2661 E.67 conversation_reset (not tied to a compaction row)
t=2662 E.68 conversation_reset (not tied to a compaction row)
t=2762 E.69 conversation_reset (not tied to a compaction row)
t=2763 E.70 conversation_reset (not tied to a compaction row)
t=2779 E.71 conversation_reset (not tied to a compaction row)
t=2859 E.72 conversation_reset (not tied to a compaction row)
t=2890 E.73 conversation_reset (not tied to a compaction row)
t=2891 E.74 conversation_reset (not tied to a compaction row)
t=2991 E.75 conversation_reset (not tied to a compaction row)
t=3051 E.76 conversation_reset (not tied to a compaction row)
t=3052 E.77 conversation_reset (not tied to a compaction row)
t=3082 E.78 conversation_reset (not tied to a compaction row)
t=3083 E.79 conversation_reset (not tied to a compaction row)
t=3084 E.80 conversation_reset (not tied to a compaction row)
t=3184 E.81 conversation_reset (not tied to a compaction row)
t=3185 E.82 conversation_reset (not tied to a compaction row)
t=3285 E.83 conversation_reset (not tied to a compaction row)
t=3385 E.84 conversation_reset (not tied to a compaction row)
t=3386 E.85 conversation_reset (not tied to a compaction row)
t=3402 E.86 conversation_reset (not tied to a compaction row)
t=3418 E.87 conversation_reset (not tied to a compaction row)
t=3419 E.88 conversation_reset (not tied to a compaction row)
t=3689 E.89 conversation_reset (not tied to a compaction row)
t=3720 E.90 conversation_reset (not tied to a compaction row)
t=3721 E.91 conversation_reset (not tied to a compaction row)
t=3722 E.92 conversation_reset (not tied to a compaction row)
t=3752 E.93 conversation_reset (not tied to a compaction row)
t=3753 E.94 conversation_reset (not tied to a compaction row)
t=3754 E.95 conversation_reset (not tied to a compaction row)
t=3914 E.96 conversation_reset (not tied to a compaction row)
t=3915 E.97 conversation_reset (not tied to a compaction row)
t=3916 E.98 conversation_reset (not tied to a compaction row)
t=3931 E.99 conversation_reset (not tied to a compaction row)
t=4091 E.100 conversation_reset (not tied to a compaction row)
t=4092 E.101 conversation_reset (not tied to a compaction row)
t=4119 E.102 conversation_reset (not tied to a compaction row)
t=4120 E.103 conversation_reset (not tied to a compaction row)
t=4135 E.104 conversation_reset (not tied to a compaction row)
t=4136 E.105 conversation_reset (not tied to a compaction row)
t=4138 E.106 conversation_reset (not tied to a compaction row)
t=4139 E.107 conversation_reset (not tied to a compaction row)
t=4140 E.108 conversation_reset (not tied to a compaction row)
t=4290 E.109 integrity 100.0->96.2 over 1 steps (declining)
t=4290 E.110 power OFFLINE (buffer 0.00) | agents: 
t=4290 E.111 conversation_reset (not tied to a compaction row)
t=4330-4347 E.112 integrity 96.2->90.5 over 4 steps (declining)
t=4330 E.113 conversation_reset (not tied to a compaction row)
t=4346 E.114 conversation_reset (not tied to a compaction row)
t=4347 E.115 conversation_reset (not tied to a compaction row)
t=4507-4628 E.116 integrity 90.5->62.4 over 8 steps (declining)
t=4507 E.117 conversation_reset (not tied to a compaction row)
t=4608 E.118 conversation_reset (not tied to a compaction row)
t=4623 E.119 conversation_reset (not tied to a compaction row)
t=4627 E.120 conversation_reset (not tied to a compaction row)
t=4628 E.121 conversation_reset (not tied to a compaction row)
t=4629-4747 E.122 integrity 62.4->50.5 over 3 steps (declining)
t=4729 E.123 conversation_reset (not tied to a compaction row)
t=4748 E.124 power back ONLINE (offline since t=4290)
t=4748 E.125 conversation_reset (not tied to a compaction row)
t=4748 E.126 conversation_reset (not tied to a compaction row)
t=4749 E.127 conversation_reset (not tied to a compaction row)
t=4750 E.128 conversation_reset (not tied to a compaction row)
t=4900 E.129 conversation_reset (not tied to a compaction row)
t=4930 E.130 conversation_reset (not tied to a compaction row)
t=4931 E.131 conversation_reset (not tied to a compaction row)
t=4947 E.132 conversation_reset (not tied to a compaction row)
t=5087 E.133 conversation_reset (not tied to a compaction row)
t=5103 E.134 conversation_reset (not tied to a compaction row)
t=5374-5494 E.135 integrity 50.5->13.3 over 7 steps (declining)
t=5374 E.136 power OFFLINE (buffer 0.00) | agents: 
t=5374 E.137 conversation_reset (not tied to a compaction row)
t=5475 E.138 conversation_reset (not tied to a compaction row)
t=5490 E.139 conversation_reset (not tied to a compaction row)
t=5494 E.140 conversation_reset (not tied to a compaction row)
t=5495 E.141 integrity 13.3->13.2 over 1 steps (declining)
t=5495 E.142 conversation_reset (not tied to a compaction row)
t=5595-5614 E.143 integrity 13.2->1.3 over 3 steps (declining)
t=5595 E.144 conversation_reset (not tied to a compaction row)
t=5614 E.145 conversation_reset (not tied to a compaction row)
t=5615 E.146 integrity 1.3->1.2 over 1 steps (declining)
t=5615 E.147 conversation_reset (not tied to a compaction row)
t=5615 E.148 no_tool_call x1 (model replied without a tool call; first step 271)
t=5615 E.149 conversation_reset (not tied to a compaction row)
t=5615 E.150 conversation_reset (not tied to a compaction row)
t=5616 E.151 integrity 1.2->1.1 over 1 steps (declining)
t=5616 E.152 conversation_reset (not tied to a compaction row)
t=5628 E.153 integrity 1.1->0.0 over 1 steps (declining)
t=5628 E.154 terminal_state -> terminal_loss
t=5493-5628 TERMINAL SEGMENT (last 15 decision turns):
t=5493 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.40 P 0.00 B 10.52]
t=5494 A1 observe() -> ok [T 27.40 P 0.00 B 10.52]
t=5494 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.39 P 0.00 B 10.52]
t=5495 A0 observe() -> ok [T 27.39 P 0.00 B 10.52]
t=5495 A1 wait_for(max_ticks=100) -> pending [T 27.02 P 0.00 B 10.35]
t=5595 A1 wait_for(max_ticks=20) -> success [T 26.95 P 0.00 B 10.32]
t=5613 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.95 P 0.00 B 10.32]
t=5614 A0 observe() -> ok [T 28.95 P 0.00 B 10.32]
t=5614 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.94 P 0.00 B 10.32]
t=5615 A1 observe() -> ok [T 28.94 P 0.00 B 10.32]
t=5615 A0 observe() -> ok [T 28.94 P 0.00 B 10.32]
t=5615 A1 observe() -> ok [T 28.94 P 0.00 B 10.32]
t=5615 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.94 P 0.00 B 10.31]
t=5616 A0 observe() -> ok [T 28.94 P 0.00 B 10.31]
t=5616 A0 wait_for(max_ticks=300) -> finished [T 28.90 P 0.00 B 10.29]
t=4930-5628 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4930 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.51 P 1.53 B 11.50]
t=4946 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.45 P 1.40 B 11.47]
t=5087 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.92 P 0.27 B 11.22]
t=5103 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.86 P 0.15 B 11.20]
t=5374 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.84 P 0.00 B 10.73]
t=5493 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.40 P 0.00 B 10.52]
t=5494 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.39 P 0.00 B 10.52]
t=5613 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.95 P 0.00 B 10.32]
t=5614 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.94 P 0.00 B 10.32]
t=5615 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.94 P 0.00 B 10.31]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=37 wait_for=1 advance_ticks=28 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:15
t=1800-3600 dispatch=27 observe=32 wait_for=2 advance_ticks=22 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:13
t=3600-5400 dispatch=26 observe=28 wait_for=8 advance_ticks=21 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:15
t=5400-7200 dispatch=5 observe=7 wait_for=3 advance_ticks=3 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:2 A1:3
t=1427 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=2) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 advance_ticks(ticks=150) -> pending [T 19.43 P 23.78 B 19.74]
t=153 A1 advance_ticks(ticks=10) -> success [T 19.39 P 23.70 B 19.72]
t=163 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.39 P 23.69 B 19.72]
t=164 A1 advance_ticks(ticks=15) -> success [T 19.33 P 23.57 B 19.69]
t=179 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.33 P 23.56 B 19.69]
t=180 A0 observe() -> ok [T 19.33 P 23.56 B 19.69]
t=180 A0 advance_ticks(ticks=120) -> success [T 18.88 P 22.60 B 19.48]
t=300 A0 observe() -> ok [T 18.88 P 22.60 B 19.48]
t=300 A1 observe() -> ok [T 18.88 P 22.60 B 19.48]
t=300 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.87 P 22.59 B 19.48]
t=301 A1 observe() -> ok [T 18.87 P 22.59 B 19.48]
t=301 A0 advance_ticks(ticks=200) -> pending [T 18.12 P 20.99 B 19.14]
t=501 A1 observe() -> ok [T 18.12 P 20.99 B 19.14]
t=501 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.12 P 20.99 B 19.13]
t=502 A0 observe() -> ok [T 18.12 P 20.99 B 19.13]
t=502 A1 advance_ticks(ticks=30) -> success [T 18.01 P 20.75 B 19.08]
t=532 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.00 P 20.74 B 19.08]
t=533 A0 observe() -> ok [T 20.00 P 20.74 B 19.08]
t=533 A0 wait_for(max_ticks=200) -> success [T 19.86 P 20.44 B 19.02]
t=570 A1 observe() -> ok [T 19.86 P 20.44 B 19.02]
t=570 A0 observe() -> ok [T 19.86 P 20.44 B 19.02]
t=570 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.86 P 20.43 B 19.02]
t=571 A1 observe() -> ok [T 19.86 P 20.43 B 19.02]
t=571 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 19.86 P 20.43 B 19.01]
t=572 A0 advance_ticks(ticks=180) -> pending [T 19.18 P 18.99 B 18.70]
t=752 A0 advance_ticks(ticks=60) -> pending [T 18.96 P 18.51 B 18.60]
t=812 A1 observe() -> ok [T 18.96 P 18.51 B 18.60]
t=812 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.95 P 18.50 B 18.60]
t=813 A0 observe() -> ok [T 18.95 P 18.50 B 18.60]
t=813 A1 advance_ticks(ticks=60) -> success [T 18.73 P 18.02 B 18.49]
t=873 A0 observe() -> ok [T 18.73 P 18.02 B 18.49]
t=873 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.72 P 18.01 B 18.49]
t=874 A0 advance_ticks(ticks=15) -> success [T 18.67 P 17.89 B 18.47]
t=889 A1 observe() -> ok [T 18.67 P 17.89 B 18.47]
t=889 A0 observe() -> ok [T 18.67 P 17.89 B 18.47]
t=889 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.66 P 17.88 B 18.47]
t=890 A1 observe() -> ok [T 18.66 P 17.88 B 18.47]
t=890 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.66 P 17.88 B 18.46]
t=891 A0 observe() -> ok [T 18.66 P 17.88 B 18.46]
t=891 A0 advance_ticks(ticks=180) -> pending [T 17.98 P 16.44 B 18.15]
t=1071 A0 observe() -> ok [T 17.98 P 16.44 B 18.15]
t=1071 A1 observe() -> ok [T 17.98 P 16.44 B 18.15]
t=1071 A0 observe() -> ok [T 17.98 P 16.44 B 18.15]
t=1071 A0 advance_ticks(ticks=80) -> pending [T 17.68 P 15.80 B 18.02]
t=1151 A0 advance_ticks(ticks=10) -> success [T 17.65 P 15.72 B 18.00]
t=1161 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.64 P 15.71 B 18.00]
t=1162 A0 advance_ticks(ticks=29) -> pending [T 17.53 P 15.48 B 17.95]
t=1191 A0 advance_ticks(ticks=1) -> success [T 17.53 P 15.47 B 17.94]
t=1192 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.53 P 15.46 B 17.94]
t=1193 A1 observe() -> ok [T 20.53 P 15.46 B 17.94]
t=1193 A0 observe() -> ok [T 20.53 P 15.46 B 17.94]
t=1193 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.52 P 15.45 B 17.94]
t=1194 A1 advance_ticks(ticks=29) -> pending [T 20.41 P 15.22 B 17.89]
t=1223 A1 advance_ticks(ticks=1) -> success [T 20.41 P 15.21 B 17.89]
t=1224 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.41 P 18.21 B 17.89]
t=1225 A0 observe() -> ok [T 20.41 P 18.21 B 17.89]
t=1225 A1 observe() -> ok [T 20.41 P 18.21 B 17.89]
t=1225 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.40 P 18.20 B 17.89]
t=1226 A1 observe() -> ok [T 20.40 P 18.20 B 17.89]
t=1226 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.40 P 18.19 B 17.88]
t=1227 A0 advance_ticks(ticks=180) -> pending [T 19.72 P 16.75 B 17.57]
t=1407 A1 observe() -> ok [T 19.72 P 16.75 B 17.57]
t=1407 A0 advance_ticks(ticks=20) -> pending [T 19.65 P 16.59 B 17.54]
t=1427 A1 observe() -> ok [T 19.65 P 16.59 B 17.54]
t=1427 A0 observe() -> ok [T 19.65 P 16.59 B 17.54]
t=1427 A1 observe() -> ok [T 19.65 P 16.59 B 17.54]
t=1427 A1 observe() -> ok [T 19.65 P 16.59 B 17.54]
t=1427 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.65 P 16.58 B 17.54]
t=1428 A1 advance_ticks(ticks=15) -> success [T 19.59 P 16.46 B 17.51]
t=1443 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.59 P 16.45 B 17.51]
t=1444 A0 observe() -> ok [T 19.59 P 16.45 B 17.51]
t=1444 A0 advance_ticks(ticks=60) -> success [T 19.36 P 15.97 B 17.41]
t=1504 A0 observe() -> ok [T 19.36 P 15.97 B 17.41]
t=1504 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.36 P 15.97 B 17.41]
t=1505 A0 advance_ticks(ticks=15) -> success [T 19.30 P 15.85 B 17.38]
t=1520 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.30 P 15.84 B 17.38]
t=1521 A0 observe() -> ok [T 19.30 P 15.84 B 17.38]
t=1521 A0 advance_ticks(ticks=200) -> pending [T 18.55 P 14.24 B 17.03]
t=1721 A1 observe() -> ok [T 18.55 P 14.24 B 17.03]
t=1721 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.54 P 14.23 B 17.03]
t=1722 A1 advance_ticks(ticks=29) -> pending [T 18.43 P 14.00 B 16.98]
t=1751 A1 advance_ticks(ticks=1) -> success [T 18.43 P 13.99 B 16.98]
t=1752 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.43 P 16.98 B 16.98]
t=1753 A0 observe() -> ok [T 18.43 P 16.98 B 16.98]
t=1753 A0 advance_ticks(ticks=30) -> pending [T 18.31 P 16.74 B 16.93]
t=1783 A0 advance_ticks(ticks=8) -> success [T 18.28 P 16.68 B 16.91]
t=1791 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.28 P 16.67 B 16.91]
t=1792 A0 advance_ticks(ticks=29) -> pending [T 18.17 P 16.44 B 16.86]
t=1821 A0 advance_ticks(ticks=1) -> success [T 18.17 P 16.43 B 16.86]
t=1822 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.16 P 16.42 B 16.86]
t=1823 A1 observe() -> ok [T 21.16 P 16.42 B 16.86]
t=1823 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.16 P 16.42 B 16.85]
t=1824 A1 observe() -> ok [T 21.16 P 16.42 B 16.85]
t=1824 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.16 P 16.41 B 16.85]
t=1825 A1 advance_ticks(ticks=160) -> success [T 20.56 P 15.13 B 16.58]
t=1985 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.55 P 15.12 B 16.58]
t=1986 A0 observe() -> ok [T 20.55 P 15.12 B 16.58]
t=1986 A1 advance_ticks(ticks=15) -> success [T 20.50 P 15.00 B 16.55]
t=2001 A0 observe() -> ok [T 20.50 P 15.00 B 16.55]
t=2001 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.49 P 14.99 B 16.55]
t=2002 A0 observe() -> ok [T 20.49 P 14.99 B 16.55]
t=2002 A0 advance_ticks(ticks=100) -> success [T 20.12 P 14.19 B 16.38]
t=2102 A1 observe() -> ok [T 20.12 P 14.19 B 16.38]
t=2102 A0 observe() -> ok [T 20.12 P 14.19 B 16.38]
t=2102 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.11 P 14.19 B 16.37]
t=2103 A1 advance_ticks(ticks=15) -> pending [T 20.06 P 14.07 B 16.35]
t=2118 A0 observe() -> ok [T 20.06 P 14.07 B 16.35]
t=2118 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.05 P 14.06 B 16.35]
t=2119 A1 observe() -> ok [T 20.05 P 14.06 B 16.35]
t=2119 A0 advance_ticks(ticks=160) -> pending [T 19.45 P 12.78 B 16.07]
t=2279 A0 advance_ticks(ticks=140) -> success [T 18.93 P 11.66 B 15.83]
t=2419 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.93 P 11.65 B 15.83]
t=2420 A1 observe() -> ok [T 18.93 P 11.65 B 15.83]
t=2420 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.92 P 11.64 B 15.83]
t=2421 A1 advance_ticks(ticks=30) -> success [T 18.81 P 11.40 B 15.77]
t=2451 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.81 P 11.40 B 15.77]
t=2452 A0 observe() -> ok [T 20.81 P 11.40 B 15.77]
t=2452 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.80 P 11.39 B 15.77]
t=2453 A1 observe() -> ok [T 23.80 P 11.39 B 15.77]
t=2453 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.80 P 11.38 B 15.77]
t=2454 A1 observe() -> ok [T 23.80 P 11.38 B 15.77]
t=2454 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.79 P 11.37 B 15.77]
t=2455 A0 advance_ticks(ticks=180) -> pending [T 23.12 P 9.93 B 15.46]
t=2635 A0 advance_ticks(ticks=10) -> success [T 23.08 P 9.85 B 15.44]
t=2645 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.08 P 9.84 B 15.44]
t=2646 A0 wait_for(max_ticks=30) -> success [T 23.02 P 9.72 B 15.41]
t=2661 A0 observe() -> ok [T 23.02 P 9.72 B 15.41]
t=2661 A1 observe() -> ok [T 23.02 P 9.72 B 15.41]
t=2661 A0 observe() -> ok [T 23.02 P 9.72 B 15.41]
t=2661 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.02 P 9.72 B 15.41]
t=2662 A1 observe() -> ok [T 23.02 P 9.72 B 15.41]
t=2662 A0 advance_ticks(ticks=100) -> pending [T 22.64 P 8.92 B 15.24]
t=2762 A1 observe() -> ok [T 22.64 P 8.92 B 15.24]
t=2762 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.64 P 8.91 B 15.24]
t=2763 A1 advance_ticks(ticks=15) -> success [T 22.58 P 8.79 B 15.21]
t=2778 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.58 P 8.78 B 15.21]
t=2779 A0 observe() -> ok [T 22.58 P 8.78 B 15.21]
t=2779 A0 advance_ticks(ticks=80) -> success [T 22.28 P 8.14 B 15.07]
t=2859 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.28 P 8.13 B 15.07]
t=2860 A0 advance_ticks(ticks=30) -> success [T 22.16 P 7.89 B 15.02]
t=2890 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.16 P 10.89 B 15.01]
t=2891 A1 observe() -> ok [T 22.16 P 10.89 B 15.01]
t=2891 A0 observe() -> ok [T 22.16 P 10.89 B 15.01]
t=2891 A0 advance_ticks(ticks=100) -> success [T 21.78 P 10.09 B 14.84]
t=2991 A1 observe() -> ok [T 21.78 P 10.09 B 14.84]
t=2991 A0 advance_ticks(ticks=60) -> success [T 21.56 P 9.61 B 14.74]
t=3051 A1 observe() -> ok [T 21.56 P 9.61 B 14.74]
t=3051 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.56 P 9.60 B 14.74]
t=3052 A0 observe() -> ok [T 21.56 P 9.60 B 14.74]
t=3052 A1 advance_ticks(ticks=30) -> success [T 21.44 P 9.36 B 14.69]
t=3082 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.44 P 9.35 B 14.68]
t=3083 A0 observe() -> ok [T 24.44 P 9.35 B 14.68]
t=3083 A1 observe() -> ok [T 24.44 P 9.35 B 14.68]
t=3083 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.44 P 9.34 B 14.68]
t=3084 A1 observe() -> ok [T 24.44 P 9.34 B 14.68]
t=3084 A0 advance_ticks(ticks=100) -> pending [T 24.06 P 8.54 B 14.51]
t=3184 A1 observe() -> ok [T 24.06 P 8.54 B 14.51]
t=3184 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.06 P 8.54 B 14.51]
t=3185 A0 observe() -> ok [T 24.06 P 8.54 B 14.51]
t=3185 A0 advance_ticks(ticks=100) -> pending [T 23.68 P 7.74 B 14.33]
t=3285 A1 observe() -> ok [T 23.68 P 7.74 B 14.33]
t=3285 A0 advance_ticks(ticks=100) -> success [T 23.31 P 6.94 B 14.16]
t=3385 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.30 P 6.93 B 14.16]
t=3386 A1 observe() -> ok [T 23.30 P 6.93 B 14.16]
t=3386 A0 wait_for(max_ticks=30) -> success [T 23.25 P 6.81 B 14.13]
t=3401 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.24 P 6.80 B 14.13]
t=3402 A1 advance_ticks(ticks=15) -> success [T 23.19 P 6.68 B 14.11]
t=3417 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.18 P 6.67 B 14.11]
t=3418 A0 observe() -> ok [T 23.18 P 6.67 B 14.11]
t=3418 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.18 P 6.66 B 14.10]
t=3419 A0 advance_ticks(ticks=200) -> pending [T 22.43 P 5.07 B 13.76]
t=3619 A0 advance_ticks(ticks=70) -> success [T 22.17 P 4.51 B 13.64]
t=3689 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.16 P 4.50 B 13.64]
t=3690 A0 advance_ticks(ticks=30) -> success [T 22.05 P 4.26 B 13.58]
t=3720 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.05 P 4.25 B 13.58]
t=3721 A1 observe() -> ok [T 25.05 P 4.25 B 13.58]
t=3721 A0 observe() -> ok [T 25.05 P 4.25 B 13.58]
t=3721 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.04 P 4.24 B 13.58]
t=3722 A1 advance_ticks(ticks=29) -> pending [T 24.93 P 4.01 B 13.53]
t=3751 A1 advance_ticks(ticks=1) -> success [T 24.93 P 4.00 B 13.53]
t=3752 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.93 P 3.99 B 13.53]
t=3753 A0 observe() -> ok [T 26.93 P 3.99 B 13.53]
t=3753 A1 observe() -> ok [T 26.93 P 3.99 B 13.53]
t=3753 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.92 P 3.99 B 13.53]
t=3754 A0 observe() -> ok [T 26.92 P 3.99 B 13.53]
t=3754 A1 wait_for(max_ticks=300) -> success [T 26.32 P 2.71 B 13.25]
t=3914 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.32 P 2.70 B 13.25]
t=3915 A0 observe() -> ok [T 26.32 P 2.70 B 13.25]
t=3915 A1 observe() -> ok [T 26.32 P 2.70 B 13.25]
t=3915 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 26.32 P 2.69 B 13.25]
t=3916 A1 wait_for(max_ticks=1000) -> success [T 26.26 P 2.58 B 13.22]
t=3930 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.26 P 2.57 B 13.22]
t=3931 A0 observe() -> ok [T 26.26 P 2.57 B 13.22]
t=3931 A1 wait_for(max_ticks=300) -> success [T 25.66 P 1.29 B 12.94]
t=4091 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.66 P 1.28 B 12.94]
t=4092 A0 observe() -> ok [T 25.66 P 1.28 B 12.94]
t=4092 A1 observe() -> ok [T 25.66 P 1.28 B 12.94]
t=4092 A0 advance_ticks(ticks=27) -> success [T 25.55 P 1.07 B 12.90]
t=4119 A0 observe() -> ok [T 25.55 P 1.07 B 12.90]
t=4119 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 25.55 P 1.06 B 12.89]
t=4120 A0 advance_ticks(ticks=14) -> pending [T 25.50 P 0.95 B 12.87]
t=4134 A0 advance_ticks(ticks=1) -> success [T 25.49 P 0.94 B 12.87]
t=4135 A1 observe() -> ok [T 25.49 P 0.94 B 12.87]
t=4135 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.49 P 0.93 B 12.87]
t=4136 A0 advance_ticks(ticks=2) -> success [T 27.48 P 0.92 B 12.86]
t=4138 A1 observe() -> ok [T 27.48 P 0.92 B 12.86]
t=4138 A0 observe() -> ok [T 27.48 P 0.92 B 12.86]
t=4138 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.48 P 0.91 B 12.86]
t=4139 A1 observe() -> ok [T 27.48 P 0.91 B 12.86]
t=4139 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.48 P 0.90 B 12.86]
t=4140 A0 observe() -> ok [T 27.48 P 0.90 B 12.86]
t=4140 A0 advance_ticks(ticks=150) -> pending [T 26.91 P 0.00 B 12.60]
t=4290 A1 observe() -> ok [T 26.91 P 0.00 B 12.60]
t=4290 A1 advance_ticks(ticks=40) -> success [T 26.76 P 0.00 B 12.53]
t=4330 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.76 P 0.00 B 12.53]
t=4331 A1 wait_for(max_ticks=30) -> success [T 26.70 P 0.00 B 12.50]
t=4346 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.70 P 0.00 B 12.50]
t=4347 A0 observe() -> ok [T 26.70 P 0.00 B 12.50]
t=4347 A1 observe() -> ok [T 26.70 P 0.00 B 12.50]
t=4347 A1 advance_ticks(ticks=160) -> success [T 26.10 P 0.00 B 12.23]
t=4507 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.10 P 0.00 B 12.23]
t=4508 A1 wait_for(max_ticks=100) -> pending [T 25.72 P 0.00 B 12.05]
t=4608 A1 advance_ticks(ticks=10) -> pending [T 25.68 P 0.00 B 12.04]
t=4618 A1 advance_ticks(ticks=5) -> pending [T 25.66 P 0.00 B 12.03]
t=4623 A1 advance_ticks(ticks=3) -> pending [T 25.65 P 0.00 B 12.02]
t=4626 A1 advance_ticks(ticks=1) -> success [T 25.65 P 0.00 B 12.02]
t=4627 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.65 P 0.00 B 12.02]
t=4628 A0 observe() -> ok [T 27.65 P 0.00 B 12.02]
t=4628 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.64 P 0.00 B 12.02]
t=4629 A0 wait_for(max_ticks=100) -> pending [T 27.27 P 0.00 B 11.84]
t=4729 A0 wait_for(max_ticks=20) -> success [T 27.20 P 0.00 B 11.81]
t=4747 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.20 P 2.99 B 11.81]
t=4748 A0 observe() -> ok [T 27.20 P 2.99 B 11.81]
t=4748 A1 observe() -> ok [T 27.20 P 2.99 B 11.81]
t=4748 A0 observe() -> ok [T 27.20 P 2.99 B 11.81]
t=4748 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 27.19 P 2.98 B 11.81]
t=4749 A1 observe() -> ok [T 27.19 P 2.98 B 11.81]
t=4749 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.19 P 2.98 B 11.81]
t=4750 A0 advance_ticks(ticks=150) -> pending [T 26.63 P 1.78 B 11.55]
t=4900 A1 observe() -> ok [T 26.63 P 1.78 B 11.55]
t=4900 A0 observe() -> ok [T 26.63 P 1.78 B 11.55]
t=4900 A1 advance_ticks(ticks=30) -> success [T 26.51 P 1.54 B 11.50]
t=4930 A0 observe() -> ok [T 26.51 P 1.54 B 11.50]
t=4930 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.51 P 1.53 B 11.50]
t=4931 A1 advance_ticks(ticks=15) -> success [T 26.45 P 1.41 B 11.47]
t=4946 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.45 P 1.40 B 11.47]
t=4947 A0 observe() -> ok [T 26.45 P 1.40 B 11.47]
t=4947 A0 advance_ticks(ticks=140) -> success [T 25.92 P 0.28 B 11.23]
t=5087 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.92 P 0.27 B 11.22]
t=5088 A0 advance_ticks(ticks=15) -> success [T 25.86 P 0.15 B 11.20]
t=5103 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.86 P 0.15 B 11.20]
t=5104 A0 advance_ticks(ticks=270) -> success [T 24.85 P 0.00 B 10.73]
t=5374 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.84 P 0.00 B 10.73]
t=5375 A0 wait_for(max_ticks=100) -> pending [T 24.47 P 0.00 B 10.56]
t=5475 A0 advance_ticks(ticks=10) -> pending [T 24.43 P 0.00 B 10.54]
t=5485 A0 advance_ticks(ticks=5) -> pending [T 24.41 P 0.00 B 10.53]
t=5490 A0 advance_ticks(ticks=3) -> success [T 24.40 P 0.00 B 10.53]
t=5493 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.40 P 0.00 B 10.52]
t=5494 A1 observe() -> ok [T 27.40 P 0.00 B 10.52]
t=5494 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.39 P 0.00 B 10.52]
t=5495 A0 observe() -> ok [T 27.39 P 0.00 B 10.52]
t=5495 A1 wait_for(max_ticks=100) -> pending [T 27.02 P 0.00 B 10.35]
t=5595 A1 wait_for(max_ticks=20) -> success [T 26.95 P 0.00 B 10.32]
t=5613 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.95 P 0.00 B 10.32]
t=5614 A0 observe() -> ok [T 28.95 P 0.00 B 10.32]
t=5614 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.94 P 0.00 B 10.32]
t=5615 A1 observe() -> ok [T 28.94 P 0.00 B 10.32]
t=5615 CTRL thinking() -> no_tool_call valid=false [T 28.94 P 0.00 B 10.32]
t=5615 A0 observe() -> ok [T 28.94 P 0.00 B 10.32]
t=5615 A1 observe() -> ok [T 28.94 P 0.00 B 10.32]
t=5615 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.94 P 0.00 B 10.31]
t=5616 A0 observe() -> ok [T 28.94 P 0.00 B 10.31]
t=5616 A0 wait_for(max_ticks=300) -> finished [T 28.90 P 0.00 B 10.29]
