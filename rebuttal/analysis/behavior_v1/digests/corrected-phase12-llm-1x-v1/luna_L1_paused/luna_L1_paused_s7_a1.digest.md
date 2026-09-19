## H. HEADER
t=0-5253 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s7_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=7
t=0-5253 outcome=loss survival=5253/18000 realized_gap=74.99 cv=1.34 turns: decision=225 dispatch=70 dispatch_all=70 observe=87 clock=68 get_rules=0 no_tool=0 fail=0
t=0-5253 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.284 censored=None infra_excluded=False
t=0-5253 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5253 digest_version=1.1 est_tokens=7928 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1797 10% T=19.3/100 P=13.6/100 B=16.9/100 I=100.0
t=3594 20% T=21.5/100 P=2.3/100 B=17.8/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2343 power first < 10% of max (9.27/100)
t=1 biofilter first < 25% of max (20.00/100)
t=4037-4876 power OFFLINE 839t | at onset: 
t=5253 power OFFLINE until death/horizon | at onset: 
t=4037 integrity first < 100 (84.00)
t=5253 integrity floor 0.00
t=5253 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-646 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.7->20.7] | idle 312t in 2 spans (long: t=302-582) | turns: 5 dispatch, 7 observe, 7 clock, 0 fail
t=647-1236 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.4->21.4] | idle 270t in 1 spans (long: t=934-1204) | turns: 5 dispatch, 1 observe, 5 clock, 0 fail
t=1237-2161 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.1->22.1] | idle 603t in 2 spans (long: t=1526-1796,t=1828-2161) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=2162-2789 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 309t in 2 spans (long: t=2487-2757) | turns: 5 dispatch, 9 observe, 7 clock, 0 fail
t=2790-3410 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.3->22.3] | idle 302t in 2 spans (long: t=3076-3346) | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=3411-4356 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.8->22.8] | idle 730t in 2 spans (long: t=3786-4356) | turns: 5 dispatch, 9 observe, 9 clock, 0 fail
t=4357-4876 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 249t in 2 spans | turns: 5 dispatch, 4 observe, 8 clock, 0 fail
t=4877-5253 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | turns: 3 dispatch, 4 observe, 5 clock, 0 fail
t=0-5253 A0 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'thermal': 7, 'power': 1} mean_cycle=656t idle=2775t (52.8% of survival; threshold 25t of loop 500t) turns={'observe': 42, 'move_to': 16, 'advance_ticks': 40, 'gather': 8, 'process': 7, 'deposit': 7, 'wait_for': 9}
t=3-1237 A1.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 19.8->22.8] | idle 994t in 3 spans (long: t=301-614,t=646-1237) | turns: 5 dispatch, 10 observe, 1 clock, 0 fail
t=1238-2162 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.3->18.3] | idle 603t in 2 spans (long: t=1525-1828,t=1829-2129) | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=2163-2790 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.3->9.3] | idle 388t in 2 spans (long: t=2370-2687) | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=2791-3411 A1.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.1->18.1] | idle 301t in 1 spans (long: t=3077-3378) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=3412-4178 A1.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.3->24.3] | idle 405t in 3 spans (long: t=3787-4057) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=4179-4877 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.6->24.6] | idle 459t in 3 spans | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=4878-5253 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | idle 90t in 1 spans | turns: 2 dispatch, 3 observe, 0 clock, 0 fail
t=0-5253 A1 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'?': 1, 'biofilter': 2, 'power': 2, 'thermal': 2} mean_cycle=749t idle=3240t (61.7% of survival; threshold 25t of loop 500t) turns={'observe': 45, 'move_to': 13, 'gather': 7, 'process': 6, 'advance_ticks': 13, 'deposit': 6, 'wait_for': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 68/70 dispatch turns (basis action already ended: 40; arrival bets while basis showed en route: 28; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=183 E.4 conversation_reset (not tied to a compaction row)
t=283 E.5 conversation_reset (not tied to a compaction row)
t=283 E.6 conversation_reset (not tied to a compaction row)
t=284 E.7 conversation_reset (not tied to a compaction row)
t=285 E.8 conversation_reset (not tied to a compaction row)
t=300 E.9 conversation_reset (not tied to a compaction row)
t=301 E.10 conversation_reset (not tied to a compaction row)
t=552 E.11 conversation_reset (not tied to a compaction row)
t=583 E.12 conversation_reset (not tied to a compaction row)
t=612 E.13 conversation_reset (not tied to a compaction row)
t=614 E.14 conversation_reset (not tied to a compaction row)
t=614 E.15 conversation_reset (not tied to a compaction row)
t=615 E.16 conversation_reset (not tied to a compaction row)
t=646 E.17 conversation_reset (not tied to a compaction row)
t=647 E.18 conversation_reset (not tied to a compaction row)
t=847 E.19 conversation_reset (not tied to a compaction row)
t=918 E.20 conversation_reset (not tied to a compaction row)
t=934 E.21 conversation_reset (not tied to a compaction row)
t=1204 E.22 conversation_reset (not tied to a compaction row)
t=1235 E.23 conversation_reset (not tied to a compaction row)
t=1236 E.24 conversation_reset (not tied to a compaction row)
t=1237 E.25 conversation_reset (not tied to a compaction row)
t=1238 E.26 conversation_reset (not tied to a compaction row)
t=1508 E.27 conversation_reset (not tied to a compaction row)
t=1509 E.28 conversation_reset (not tied to a compaction row)
t=1510 E.29 conversation_reset (not tied to a compaction row)
t=1526 E.30 conversation_reset (not tied to a compaction row)
t=1796 E.31 conversation_reset (not tied to a compaction row)
t=1797 E.32 conversation_reset (not tied to a compaction row)
t=1828 E.33 conversation_reset (not tied to a compaction row)
t=1829 E.34 conversation_reset (not tied to a compaction row)
t=2130 E.35 conversation_reset (not tied to a compaction row)
t=2161 E.36 conversation_reset (not tied to a compaction row)
t=2162 E.37 conversation_reset (not tied to a compaction row)
t=2163 E.38 conversation_reset (not tied to a compaction row)
t=2353 E.39 conversation_reset (not tied to a compaction row)
t=2354 E.40 conversation_reset (not tied to a compaction row)
t=2369 E.41 conversation_reset (not tied to a compaction row)
t=2370 E.42 conversation_reset (not tied to a compaction row)
t=2470 E.43 conversation_reset (not tied to a compaction row)
t=2486 E.44 conversation_reset (not tied to a compaction row)
t=2487 E.45 conversation_reset (not tied to a compaction row)
t=2687 E.46 conversation_reset (not tied to a compaction row)
t=2687 E.47 conversation_reset (not tied to a compaction row)
t=2688 E.48 conversation_reset (not tied to a compaction row)
t=2718 E.49 conversation_reset (not tied to a compaction row)
t=2719 E.50 conversation_reset (not tied to a compaction row)
t=2749 E.51 conversation_reset (not tied to a compaction row)
t=2757 E.52 conversation_reset (not tied to a compaction row)
t=2758 E.53 conversation_reset (not tied to a compaction row)
t=2788 E.54 conversation_reset (not tied to a compaction row)
t=2789 E.55 conversation_reset (not tied to a compaction row)
t=2790 E.56 conversation_reset (not tied to a compaction row)
t=2791 E.57 conversation_reset (not tied to a compaction row)
t=3059 E.58 conversation_reset (not tied to a compaction row)
t=3060 E.59 conversation_reset (not tied to a compaction row)
t=3061 E.60 conversation_reset (not tied to a compaction row)
t=3076 E.61 conversation_reset (not tied to a compaction row)
t=3077 E.62 conversation_reset (not tied to a compaction row)
t=3346 E.63 conversation_reset (not tied to a compaction row)
t=3347 E.64 conversation_reset (not tied to a compaction row)
t=3378 E.65 conversation_reset (not tied to a compaction row)
t=3379 E.66 conversation_reset (not tied to a compaction row)
t=3409 E.67 conversation_reset (not tied to a compaction row)
t=3410 E.68 conversation_reset (not tied to a compaction row)
t=3411 E.69 conversation_reset (not tied to a compaction row)
t=3412 E.70 conversation_reset (not tied to a compaction row)
t=3567 E.71 conversation_reset (not tied to a compaction row)
t=3578 E.72 conversation_reset (not tied to a compaction row)
t=3594 E.73 conversation_reset (not tied to a compaction row)
t=3594 E.74 conversation_reset (not tied to a compaction row)
t=3694 E.75 conversation_reset (not tied to a compaction row)
t=3695 E.76 conversation_reset (not tied to a compaction row)
t=3754 E.77 conversation_reset (not tied to a compaction row)
t=3785 E.78 conversation_reset (not tied to a compaction row)
t=3786 E.79 conversation_reset (not tied to a compaction row)
t=3787 E.80 conversation_reset (not tied to a compaction row)
t=4037 E.81 integrity 100.0->84.0 over 1 steps (declining)
t=4037 E.82 power OFFLINE (buffer 0.00) | agents: 
t=4037 E.83 conversation_reset (not tied to a compaction row)
t=4057-4118 E.84 integrity 84.0->75.9 over 3 steps (declining)
t=4057 E.85 conversation_reset (not tied to a compaction row)
t=4118 E.86 conversation_reset (not tied to a compaction row)
t=4148-4171 E.87 integrity 75.9->70.6 over 3 steps (declining)
t=4148 E.88 conversation_reset (not tied to a compaction row)
t=4171 E.89 conversation_reset (not tied to a compaction row)
t=4177-4178 E.90 integrity 70.6->69.9 over 2 steps (declining)
t=4177 E.91 conversation_reset (not tied to a compaction row)
t=4178 E.92 conversation_reset (not tied to a compaction row)
t=4179 E.93 integrity 69.9->69.8 over 1 steps (declining)
t=4179 E.94 conversation_reset (not tied to a compaction row)
t=4339-4355 E.95 integrity 69.8->52.2 over 3 steps (declining)
t=4339 E.96 conversation_reset (not tied to a compaction row)
t=4355 E.97 conversation_reset (not tied to a compaction row)
t=4356 E.98 integrity 52.2->52.1 over 1 steps (declining)
t=4356 E.99 conversation_reset (not tied to a compaction row)
t=4357 E.100 integrity 52.1->52.0 over 1 steps (declining)
t=4357 E.101 conversation_reset (not tied to a compaction row)
t=4507-4518 E.102 integrity 52.0->35.9 over 3 steps (declining)
t=4507 E.103 conversation_reset (not tied to a compaction row)
t=4518 E.104 conversation_reset (not tied to a compaction row)
t=4523 E.105 integrity 35.9->35.4 over 1 steps (declining)
t=4523 E.106 conversation_reset (not tied to a compaction row)
t=4543-4565 E.107 integrity 35.4->31.2 over 6 steps (declining)
t=4543 E.108 conversation_reset (not tied to a compaction row)
t=4549 E.109 conversation_reset (not tied to a compaction row)
t=4564 E.110 conversation_reset (not tied to a compaction row)
t=4565 E.111 conversation_reset (not tied to a compaction row)
t=4637-4638 E.112 integrity 31.2->23.9 over 2 steps (declining)
t=4638 E.113 conversation_reset (not tied to a compaction row)
t=4755-4875 E.114 integrity 23.9->0.2 over 4 steps (declining)
t=4755 E.115 conversation_reset (not tied to a compaction row)
t=4856 E.116 conversation_reset (not tied to a compaction row)
t=4876 E.117 power back ONLINE (offline since t=4037)
t=4876 E.118 conversation_reset (not tied to a compaction row)
t=4876 E.119 conversation_reset (not tied to a compaction row)
t=4877 E.120 conversation_reset (not tied to a compaction row)
t=4878 E.121 conversation_reset (not tied to a compaction row)
t=5128 E.122 conversation_reset (not tied to a compaction row)
t=5158 E.123 conversation_reset (not tied to a compaction row)
t=5159 E.124 conversation_reset (not tied to a compaction row)
t=5160 E.125 conversation_reset (not tied to a compaction row)
t=5175 E.126 conversation_reset (not tied to a compaction row)
t=5176 E.127 conversation_reset (not tied to a compaction row)
t=5246 E.128 conversation_reset (not tied to a compaction row)
t=5253 E.129 integrity 0.2->0.0 over 1 steps (declining)
t=5253 E.130 power OFFLINE (buffer 0.00) | agents: 
t=5253 E.131 terminal_state -> terminal_loss
t=4878-5253 TERMINAL SEGMENT (last 15 decision turns):
t=4878 A0 observe() -> ok [T 23.71 P 2.98 B 15.59]
t=4878 A0 advance_ticks(ticks=250) -> pending [T 22.77 P 0.98 B 15.16]
t=5128 A0 advance_ticks(ticks=30) -> success [T 22.66 P 0.74 B 15.11]
t=5158 A0 observe() -> ok [T 22.66 P 0.74 B 15.11]
t=5158 A1 observe() -> ok [T 22.66 P 0.74 B 15.11]
t=5158 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.65 P 0.73 B 15.10]
t=5159 A0 observe() -> ok [T 22.65 P 0.73 B 15.10]
t=5159 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.65 P 0.72 B 15.10]
t=5160 A1 observe() -> ok [T 22.65 P 0.72 B 15.10]
t=5160 A0 wait_for(max_ticks=30) -> success [T 22.59 P 0.60 B 15.08]
t=5175 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.59 P 0.59 B 15.07]
t=5176 A1 observe() -> ok [T 22.59 P 0.59 B 15.07]
t=5176 A0 observe() -> ok [T 22.59 P 0.59 B 15.07]
t=5176 A0 advance_ticks(ticks=70) -> pending [T 22.33 P 0.03 B 14.95]
t=5246 A0 advance_ticks(ticks=197) -> finished [T 22.30 P 0.00 B 14.94]
t=4548-5253 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4548 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.94 P 0.00 B 16.16]
t=4564 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.88 P 0.00 B 16.13]
t=4637 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.61 P 0.00 B 16.00]
t=4755 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.17 P 0.00 B 15.80]
t=4875 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.72 P 2.99 B 15.59]
t=4876 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.71 P 2.98 B 15.59]
t=4877 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.71 P 2.98 B 15.59]
t=5158 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.65 P 0.73 B 15.10]
t=5159 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.65 P 0.72 B 15.10]
t=5175 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.59 P 0.59 B 15.07]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=21 observe=24 wait_for=0 advance_ticks=18 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:7
t=1800-3600 dispatch=28 observe=34 wait_for=6 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:14
t=3600-5400 dispatch=21 observe=29 wait_for=9 advance_ticks=18 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:11
t=614 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=180) -> pending [T 19.31 P 23.54 B 19.68]
t=183 A1 observe() -> ok [T 19.31 P 23.54 B 19.68]
t=183 A0 observe() -> ok [T 19.31 P 23.54 B 19.68]
t=183 A0 advance_ticks(ticks=100) -> success [T 18.94 P 22.74 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 22.74 B 19.51]
t=283 A1 observe() -> ok [T 18.94 P 22.74 B 19.51]
t=283 A1 gather(resource_node=10) -> started STALE(arrival_bet,age=None) [T 18.94 P 22.73 B 19.51]
t=284 A0 observe() -> ok [T 18.94 P 22.73 B 19.51]
t=284 A1 observe() -> ok [T 18.94 P 22.73 B 19.51]
t=284 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.93 P 22.72 B 19.51]
t=285 A0 advance_ticks(ticks=15) -> success [T 18.88 P 22.60 B 19.48]
t=300 A1 observe() -> ok [T 18.88 P 22.60 B 19.48]
t=300 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.87 P 22.59 B 19.48]
t=301 A0 observe() -> ok [T 18.87 P 22.59 B 19.48]
t=301 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.87 P 22.59 B 19.48]
t=302 A0 advance_ticks(ticks=250) -> pending [T 17.93 P 20.59 B 19.05]
t=552 A0 advance_ticks(ticks=30) -> success [T 17.82 P 20.35 B 19.00]
t=582 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.81 P 20.34 B 18.99]
t=583 A1 observe() -> ok [T 17.81 P 20.34 B 18.99]
t=583 A0 advance_ticks(ticks=29) -> pending [T 17.71 P 20.11 B 18.94]
t=612 A0 advance_ticks(ticks=1) -> success [T 17.70 P 20.10 B 18.94]
t=613 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.70 P 20.09 B 18.94]
t=614 A0 observe() -> ok [T 20.70 P 20.09 B 18.94]
t=614 A1 observe() -> ok [T 20.70 P 20.09 B 18.94]
t=614 A0 observe() -> ok [T 20.70 P 20.09 B 18.94]
t=614 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.69 P 20.08 B 18.94]
t=615 A1 advance_ticks(ticks=30) -> success [T 20.58 P 19.84 B 18.89]
t=645 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.58 P 22.83 B 18.89]
t=646 A0 observe() -> ok [T 20.58 P 22.83 B 18.89]
t=646 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.57 P 22.83 B 18.88]
t=647 A1 observe() -> ok [T 20.57 P 22.83 B 18.88]
t=647 A0 advance_ticks(ticks=200) -> pending [T 19.82 P 21.23 B 18.54]
t=847 A0 advance_ticks(ticks=70) -> success [T 19.56 P 20.67 B 18.42]
t=917 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.56 P 20.66 B 18.42]
t=918 A0 advance_ticks(ticks=15) -> success [T 19.50 P 20.54 B 18.39]
t=933 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.50 P 20.53 B 18.39]
t=934 A1 observe() -> ok [T 19.50 P 20.53 B 18.39]
t=934 A0 advance_ticks(ticks=270) -> success [T 18.49 P 18.37 B 17.92]
t=1204 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.48 P 18.37 B 17.92]
t=1205 A0 advance_ticks(ticks=30) -> success [T 18.37 P 18.13 B 17.87]
t=1235 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.37 P 18.12 B 17.87]
t=1236 A1 observe() -> ok [T 21.37 P 18.12 B 17.87]
t=1236 A0 observe() -> ok [T 21.37 P 18.12 B 17.87]
t=1236 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.36 P 18.11 B 17.87]
t=1237 A1 observe() -> ok [T 21.36 P 18.11 B 17.87]
t=1237 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.36 P 18.10 B 17.87]
t=1238 A0 advance_ticks(ticks=250) -> pending [T 20.42 P 16.10 B 17.43]
t=1488 A0 advance_ticks(ticks=20) -> success [T 20.35 P 15.94 B 17.40]
t=1508 A0 observe() -> ok [T 20.35 P 15.94 B 17.40]
t=1508 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.34 P 15.93 B 17.40]
t=1509 A1 observe() -> ok [T 20.34 P 15.93 B 17.40]
t=1509 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 20.34 P 15.93 B 17.40]
t=1510 A0 advance_ticks(ticks=15) -> success [T 20.28 P 15.81 B 17.37]
t=1525 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.28 P 15.80 B 17.37]
t=1526 A0 advance_ticks(ticks=270) -> success [T 19.27 P 13.64 B 16.90]
t=1796 A1 observe() -> ok [T 19.27 P 13.64 B 16.90]
t=1796 A0 observe() -> ok [T 19.27 P 13.64 B 16.90]
t=1796 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.26 P 13.63 B 16.90]
t=1797 A0 advance_ticks(ticks=30) -> success [T 19.15 P 13.39 B 16.85]
t=1827 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.15 P 13.38 B 16.85]
t=1828 A1 observe() -> ok [T 22.15 P 13.38 B 16.85]
t=1828 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.14 P 13.38 B 16.85]
t=1829 A1 advance_ticks(ticks=300) -> success [T 21.02 P 10.98 B 16.33]
t=2129 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.01 P 10.97 B 16.33]
t=2130 A1 advance_ticks(ticks=30) -> success [T 20.90 P 10.73 B 16.28]
t=2160 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.90 P 10.72 B 18.27]
t=2161 A0 observe() -> ok [T 20.90 P 10.72 B 18.27]
t=2161 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.89 P 10.71 B 18.27]
t=2162 A1 observe() -> ok [T 20.89 P 10.71 B 18.27]
t=2162 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.89 P 10.71 B 18.27]
t=2163 A1 advance_ticks(ticks=180) -> pending [T 20.21 P 9.27 B 17.96]
t=2343 A1 advance_ticks(ticks=10) -> success [T 20.18 P 9.19 B 17.94]
t=2353 A0 observe() -> ok [T 20.18 P 9.19 B 17.94]
t=2353 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.17 P 9.18 B 17.94]
t=2354 A1 wait_for(max_ticks=30) -> success [T 20.12 P 9.06 B 17.92]
t=2369 A0 observe() -> ok [T 20.12 P 9.06 B 17.92]
t=2369 A1 observe() -> ok [T 20.12 P 9.06 B 17.92]
t=2369 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.11 P 9.05 B 17.91]
t=2370 A0 observe() -> ok [T 20.11 P 9.05 B 17.91]
t=2370 A0 advance_ticks(ticks=100) -> success [T 19.74 P 8.25 B 17.74]
t=2470 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.73 P 8.24 B 17.74]
t=2471 A0 wait_for() -> success [T 19.68 P 8.12 B 17.71]
t=2486 A1 observe() -> ok [T 19.68 P 8.12 B 17.71]
t=2486 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.67 P 8.12 B 17.71]
t=2487 A1 observe() -> ok [T 19.67 P 8.12 B 17.71]
t=2487 A0 advance_ticks(ticks=200) -> pending [T 18.92 P 6.52 B 17.37]
t=2687 A0 observe() -> ok [T 18.92 P 6.52 B 17.37]
t=2687 A1 observe() -> ok [T 18.92 P 6.52 B 17.37]
t=2687 A0 observe() -> ok [T 18.92 P 6.52 B 17.37]
t=2687 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.92 P 6.51 B 17.37]
t=2688 A0 observe() -> ok [T 18.92 P 6.51 B 17.37]
t=2688 A0 advance_ticks(ticks=30) -> pending [T 18.81 P 6.27 B 17.31]
t=2718 A1 observe() -> ok [T 18.81 P 6.27 B 17.31]
t=2718 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.80 P 9.26 B 17.31]
t=2719 A0 observe() -> ok [T 18.80 P 9.26 B 17.31]
t=2719 A0 advance_ticks(ticks=30) -> pending [T 18.69 P 9.02 B 17.26]
t=2749 A1 observe() -> ok [T 18.69 P 9.02 B 17.26]
t=2749 A0 advance_ticks(ticks=8) -> success [T 18.66 P 8.96 B 17.25]
t=2757 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.66 P 8.95 B 17.24]
t=2758 A1 observe() -> ok [T 18.66 P 8.95 B 17.24]
t=2758 A0 observe() -> ok [T 18.66 P 8.95 B 17.24]
t=2758 A0 wait_for(max_ticks=40) -> success [T 18.55 P 8.71 B 17.19]
t=2788 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.54 P 8.70 B 17.19]
t=2789 A1 observe() -> ok [T 21.54 P 8.70 B 17.19]
t=2789 A0 observe() -> ok [T 21.54 P 8.70 B 17.19]
t=2789 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.54 P 8.69 B 17.19]
t=2790 A1 observe() -> ok [T 21.54 P 8.69 B 17.19]
t=2790 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.53 P 8.69 B 17.19]
t=2791 A0 wait_for(max_ticks=400) -> success [T 20.53 P 6.54 B 16.73]
t=3059 A0 observe() -> ok [T 20.53 P 6.54 B 16.73]
t=3059 A0 observe() -> ok [T 20.53 P 6.54 B 16.73]
t=3059 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.53 P 6.53 B 16.72]
t=3060 A1 observe() -> ok [T 20.53 P 6.53 B 16.72]
t=3060 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 20.52 P 6.53 B 16.72]
t=3061 A0 wait_for(max_ticks=30) -> success [T 20.47 P 6.41 B 16.70]
t=3075 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.47 P 6.41 B 16.70]
t=3076 A1 observe() -> ok [T 20.47 P 6.41 B 16.70]
t=3076 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.46 P 6.40 B 16.69]
t=3077 A1 wait_for(max_ticks=400) -> success [T 19.45 P 4.25 B 16.23]
t=3346 A0 observe() -> ok [T 19.45 P 4.25 B 16.23]
t=3346 A1 observe() -> ok [T 19.45 P 4.25 B 16.23]
t=3346 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.45 P 4.24 B 16.23]
t=3347 A0 advance_ticks(ticks=30) -> success [T 19.34 P 4.00 B 16.18]
t=3377 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.33 P 3.99 B 16.18]
t=3378 A1 observe() -> ok [T 22.33 P 3.99 B 16.18]
t=3378 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.33 P 3.98 B 16.17]
t=3379 A1 advance_ticks(ticks=29) -> pending [T 22.22 P 3.75 B 16.12]
t=3408 A1 advance_ticks(ticks=1) -> success [T 22.22 P 3.74 B 16.12]
t=3409 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.21 P 3.74 B 18.12]
t=3410 A0 observe() -> ok [T 22.21 P 3.74 B 18.12]
t=3410 A1 observe() -> ok [T 22.21 P 3.74 B 18.12]
t=3410 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.21 P 3.73 B 18.12]
t=3411 A1 observe() -> ok [T 22.21 P 3.73 B 18.12]
t=3411 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.21 P 3.72 B 18.12]
t=3412 A0 advance_ticks(ticks=150) -> pending [T 21.64 P 2.52 B 17.86]
t=3562 A0 advance_ticks(ticks=5) -> pending [T 21.62 P 2.48 B 17.85]
t=3567 A0 advance_ticks(ticks=10) -> success [T 21.59 P 2.40 B 17.83]
t=3577 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.58 P 2.39 B 17.83]
t=3578 A0 advance_ticks(ticks=15) -> success [T 21.53 P 2.27 B 17.80]
t=3593 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.52 P 2.27 B 17.80]
t=3594 A0 observe() -> ok [T 21.52 P 2.27 B 17.80]
t=3594 A1 observe() -> ok [T 21.52 P 2.27 B 17.80]
t=3594 A0 observe() -> ok [T 21.52 P 2.27 B 17.80]
t=3594 A0 advance_ticks(ticks=100) -> pending [T 21.15 P 1.47 B 17.63]
t=3694 A1 observe() -> ok [T 21.15 P 1.47 B 17.63]
t=3694 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.14 P 1.46 B 17.63]
t=3695 A0 observe() -> ok [T 21.14 P 1.46 B 17.63]
t=3695 A0 wait_for(max_ticks=100) -> success [T 20.92 P 0.99 B 17.53]
t=3754 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.92 P 0.98 B 17.53]
t=3755 A0 advance_ticks(ticks=30) -> success [T 20.81 P 0.74 B 17.47]
t=3785 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.80 P 0.73 B 17.47]
t=3786 A1 observe() -> ok [T 22.80 P 0.73 B 17.47]
t=3786 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.80 P 0.72 B 17.47]
t=3787 A0 observe() -> ok [T 22.80 P 0.72 B 17.47]
t=3787 A1 observe() -> ok [T 22.80 P 0.72 B 17.47]
t=3787 A0 advance_ticks(ticks=250) -> success [T 21.86 P 0.00 B 17.04]
t=4037 A1 observe() -> ok [T 21.86 P 0.00 B 17.04]
t=4037 A1 advance_ticks(ticks=20) -> success [T 21.79 P 0.00 B 17.00]
t=4057 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.78 P 0.00 B 17.00]
t=4058 A0 advance_ticks(ticks=60) -> success [T 21.56 P 0.00 B 16.90]
t=4118 A1 observe() -> ok [T 21.56 P 0.00 B 16.90]
t=4118 A1 advance_ticks(ticks=30) -> pending [T 21.45 P 0.00 B 16.85]
t=4148 A1 advance_ticks(ticks=15) -> pending [T 21.39 P 0.00 B 16.82]
t=4163 A1 advance_ticks(ticks=8) -> pending [T 21.36 P 0.00 B 16.81]
t=4171 A0 observe() -> ok [T 21.36 P 0.00 B 16.81]
t=4171 A1 wait_for(max_ticks=20) -> success [T 21.34 P 0.00 B 16.80]
t=4177 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.33 P 0.00 B 16.80]
t=4178 A0 observe() -> ok [T 24.33 P 0.00 B 16.80]
t=4178 A1 observe() -> ok [T 24.33 P 0.00 B 16.80]
t=4178 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.33 P 0.00 B 16.79]
t=4179 A0 observe() -> ok [T 24.33 P 0.00 B 16.79]
t=4179 A1 wait_for(max_ticks=300) -> success [T 23.73 P 0.00 B 16.52]
t=4339 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.73 P 0.00 B 16.52]
t=4340 A1 wait_for(max_ticks=30) -> success [T 23.67 P 0.00 B 16.49]
t=4355 A0 observe() -> ok [T 23.67 P 0.00 B 16.49]
t=4355 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.67 P 0.00 B 16.49]
t=4356 A0 observe() -> ok [T 23.67 P 0.00 B 16.49]
t=4356 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.66 P 0.00 B 16.49]
t=4357 A1 observe() -> ok [T 23.66 P 0.00 B 16.49]
t=4357 A1 advance_ticks(ticks=150) -> pending [T 23.10 P 0.00 B 16.23]
t=4507 A1 advance_ticks(ticks=10) -> success [T 23.06 P 0.00 B 16.21]
t=4517 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.06 P 0.00 B 16.21]
t=4518 A0 observe() -> ok [T 23.06 P 0.00 B 16.21]
t=4518 A0 advance_ticks(ticks=5) -> pending [T 23.04 P 0.00 B 16.20]
t=4523 A1 observe() -> ok [T 23.04 P 0.00 B 16.20]
t=4523 A0 advance_ticks(ticks=20) -> pending [T 22.96 P 0.00 B 16.17]
t=4543 A0 advance_ticks(ticks=5) -> success [T 22.95 P 0.00 B 16.16]
t=4548 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.94 P 0.00 B 16.16]
t=4549 A0 advance_ticks(ticks=14) -> pending [T 22.89 P 0.00 B 16.13]
t=4563 A0 advance_ticks(ticks=1) -> success [T 22.89 P 0.00 B 16.13]
t=4564 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.88 P 0.00 B 16.13]
t=4565 A1 observe() -> ok [T 22.88 P 0.00 B 16.13]
t=4565 A1 wait_for(max_ticks=100) -> success [T 22.61 P 0.00 B 16.00]
t=4637 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.61 P 0.00 B 16.00]
t=4638 A0 observe() -> ok [T 24.61 P 0.00 B 16.00]
t=4638 A0 wait_for(max_ticks=200) -> success [T 24.17 P 0.00 B 15.80]
t=4755 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.17 P 0.00 B 15.80]
t=4756 A0 wait_for(max_ticks=100) -> pending [T 23.79 P 0.00 B 15.63]
t=4856 A0 wait_for(max_ticks=20) -> success [T 23.72 P 0.00 B 15.59]
t=4875 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.72 P 2.99 B 15.59]
t=4876 A0 observe() -> ok [T 23.72 P 2.99 B 15.59]
t=4876 A1 observe() -> ok [T 23.72 P 2.99 B 15.59]
t=4876 A0 observe() -> ok [T 23.72 P 2.99 B 15.59]
t=4876 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.71 P 2.98 B 15.59]
t=4877 A1 observe() -> ok [T 23.71 P 2.98 B 15.59]
t=4877 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.71 P 2.98 B 15.59]
t=4878 A0 observe() -> ok [T 23.71 P 2.98 B 15.59]
t=4878 A0 advance_ticks(ticks=250) -> pending [T 22.77 P 0.98 B 15.16]
t=5128 A0 advance_ticks(ticks=30) -> success [T 22.66 P 0.74 B 15.11]
t=5158 A0 observe() -> ok [T 22.66 P 0.74 B 15.11]
t=5158 A1 observe() -> ok [T 22.66 P 0.74 B 15.11]
t=5158 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.65 P 0.73 B 15.10]
t=5159 A0 observe() -> ok [T 22.65 P 0.73 B 15.10]
t=5159 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.65 P 0.72 B 15.10]
t=5160 A1 observe() -> ok [T 22.65 P 0.72 B 15.10]
t=5160 A0 wait_for(max_ticks=30) -> success [T 22.59 P 0.60 B 15.08]
t=5175 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.59 P 0.59 B 15.07]
t=5176 A1 observe() -> ok [T 22.59 P 0.59 B 15.07]
t=5176 A0 observe() -> ok [T 22.59 P 0.59 B 15.07]
t=5176 A0 advance_ticks(ticks=70) -> pending [T 22.33 P 0.03 B 14.95]
t=5246 A0 advance_ticks(ticks=197) -> finished [T 22.30 P 0.00 B 14.94]
