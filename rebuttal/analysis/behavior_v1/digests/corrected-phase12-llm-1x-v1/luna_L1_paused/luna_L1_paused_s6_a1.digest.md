## H. HEADER
t=0-4878 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s6_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=6
t=0-4878 outcome=loss survival=4878/18000 realized_gap=74.44 cv=1.28 turns: decision=206 dispatch=64 dispatch_all=64 observe=74 clock=67 get_rules=1 no_tool=0 fail=1
t=0-4878 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.012 censored=None infra_excluded=False
t=0-4878 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-4878 digest_version=1.1 est_tokens=7464 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1792 10% T=19.3/100 P=13.7/100 B=18.9/100 I=100.0
t=3529 20% T=22.8/100 P=0.0/100(OFF) B=15.9/100 I=97.3
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2262 power first < 10% of max (9.91/100)
t=1 biofilter first < 25% of max (20.00/100)
t=3526-4178 power OFFLINE 652t | at onset: 
t=4573-4878 power OFFLINE until death/horizon | at onset: 
t=3526 integrity first < 100 (97.60)
t=4878 integrity floor 0.00
t=4878 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-632 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 313t in 2 spans (long: t=287-568) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=633-1519 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.4->21.4] | idle 568t in 2 spans (long: t=919-1189,t=1221-1519) | turns: 5 dispatch, 6 observe, 8 clock, 0 fail
t=1520-2110 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.1->21.1] | idle 270t in 1 spans (long: t=1808-2078) | turns: 5 dispatch, 1 observe, 7 clock, 0 fail
t=2111-2816 A0.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->21.6] | idle 480t in 2 spans (long: t=2496-2816) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=2817-3649 A0.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.7->17.7] | idle 483t in 3 spans (long: t=3172-3528) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=3650-4178 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 259t in 2 spans | turns: 5 dispatch, 4 observe, 9 clock, 0 fail
t=4179-4878 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.9->22.8] | idle 176t in 1 spans | turns: 5 dispatch, 5 observe, 7 clock, 0 fail
t=0-4878 A0 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'thermal': 5, 'biofilter': 1, 'power': 1} mean_cycle=696t idle=2549t (52.3% of survival; threshold 25t of loop 500t) turns={'observe': 39, 'move_to': 14, 'advance_ticks': 39, 'gather': 7, 'process': 7, 'deposit': 7, 'wait_for': 6}
t=3-903 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.0->22.9] | idle 641t in 3 spans (long: t=288-600,t=632-903) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=904-2111 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.9->18.9] | idle 889t in 4 spans (long: t=1238-1518,t=1792-2111) | turns: 5 dispatch, 10 observe, 4 clock, 0 fail
t=2112-2815 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->23.4] | idle 385t in 2 spans (long: t=2513-2783) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=2816-3188 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.0->24.0] | idle 160t in 1 spans | turns: 5 dispatch, 4 observe, 3 clock, 0 fail
t=3189-4179 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.3->24.3] | idle 750t in 3 spans (long: t=3649-4179) | turns: 5 dispatch, 6 observe, 3 clock, 1 fail
t=4180-4878 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 376t in 2 spans | turns: 4 dispatch, 4 observe, 2 clock, 0 fail
t=0-4878 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 2, 'biofilter': 1, 'thermal': 3} mean_cycle=812t idle=3201t (65.6% of survival; threshold 25t of loop 500t) turns={'observe': 35, 'move_to': 12, 'advance_ticks': 17, 'gather': 6, 'process': 6, 'deposit': 6, 'wait_for': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 62/65 dispatch turns (basis action already ended: 37; arrival bets while basis showed en route: 25; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=183 E.4 conversation_reset (not tied to a compaction row)
t=213 E.5 conversation_reset (not tied to a compaction row)
t=214 E.6 conversation_reset (not tied to a compaction row)
t=230 E.7 conversation_reset (not tied to a compaction row)
t=270 E.8 conversation_reset (not tied to a compaction row)
t=271 E.9 conversation_reset (not tied to a compaction row)
t=287 E.10 conversation_reset (not tied to a compaction row)
t=288 E.11 conversation_reset (not tied to a compaction row)
t=568 E.12 conversation_reset (not tied to a compaction row)
t=569 E.13 conversation_reset (not tied to a compaction row)
t=599 E.14 conversation_reset (not tied to a compaction row)
t=600 E.15 conversation_reset (not tied to a compaction row)
t=631 E.16 conversation_reset (not tied to a compaction row)
t=632 E.17 conversation_reset (not tied to a compaction row)
t=633 E.18 conversation_reset (not tied to a compaction row)
t=902 E.19 conversation_reset (not tied to a compaction row)
t=903 E.20 conversation_reset (not tied to a compaction row)
t=918 E.21 conversation_reset (not tied to a compaction row)
t=919 E.22 conversation_reset (not tied to a compaction row)
t=929 E.23 conversation_reset (not tied to a compaction row)
t=929 E.24 conversation_reset (not tied to a compaction row)
t=1079 E.25 conversation_reset (not tied to a compaction row)
t=1179 E.26 conversation_reset (not tied to a compaction row)
t=1190 E.27 conversation_reset (not tied to a compaction row)
t=1220 E.28 conversation_reset (not tied to a compaction row)
t=1221 E.29 conversation_reset (not tied to a compaction row)
t=1222 E.30 conversation_reset (not tied to a compaction row)
t=1236 E.31 conversation_reset (not tied to a compaction row)
t=1238 E.32 conversation_reset (not tied to a compaction row)
t=1438 E.33 conversation_reset (not tied to a compaction row)
t=1518 E.34 conversation_reset (not tied to a compaction row)
t=1520 E.35 conversation_reset (not tied to a compaction row)
t=1790 E.36 conversation_reset (not tied to a compaction row)
t=1791 E.37 conversation_reset (not tied to a compaction row)
t=1792 E.38 conversation_reset (not tied to a compaction row)
t=1808 E.39 conversation_reset (not tied to a compaction row)
t=2068 E.40 conversation_reset (not tied to a compaction row)
t=2079 E.41 conversation_reset (not tied to a compaction row)
t=2109 E.42 conversation_reset (not tied to a compaction row)
t=2110 E.43 conversation_reset (not tied to a compaction row)
t=2111 E.44 conversation_reset (not tied to a compaction row)
t=2112 E.45 conversation_reset (not tied to a compaction row)
t=2262 E.46 conversation_reset (not tied to a compaction row)
t=2272 E.47 conversation_reset (not tied to a compaction row)
t=2273 E.48 conversation_reset (not tied to a compaction row)
t=2304 E.49 conversation_reset (not tied to a compaction row)
t=2465 E.50 conversation_reset (not tied to a compaction row)
t=2496 E.51 conversation_reset (not tied to a compaction row)
t=2497 E.52 conversation_reset (not tied to a compaction row)
t=2512 E.53 conversation_reset (not tied to a compaction row)
t=2513 E.54 conversation_reset (not tied to a compaction row)
t=2773 E.55 conversation_reset (not tied to a compaction row)
t=2783 E.56 conversation_reset (not tied to a compaction row)
t=2814 E.57 conversation_reset (not tied to a compaction row)
t=2815 E.58 conversation_reset (not tied to a compaction row)
t=2816 E.59 conversation_reset (not tied to a compaction row)
t=2817 E.60 conversation_reset (not tied to a compaction row)
t=2978 E.61 conversation_reset (not tied to a compaction row)
t=2993 E.62 conversation_reset (not tied to a compaction row)
t=2994 E.63 conversation_reset (not tied to a compaction row)
t=3154 E.64 conversation_reset (not tied to a compaction row)
t=3154 E.65 conversation_reset (not tied to a compaction row)
t=3154 E.66 conversation_reset (not tied to a compaction row)
t=3155 E.67 conversation_reset (not tied to a compaction row)
t=3156 E.68 conversation_reset (not tied to a compaction row)
t=3171 E.69 conversation_reset (not tied to a compaction row)
t=3172 E.70 conversation_reset (not tied to a compaction row)
t=3188 E.71 conversation_reset (not tied to a compaction row)
t=3189 E.72 conversation_reset (not tied to a compaction row)
t=3349 E.73 conversation_reset (not tied to a compaction row)
t=3365 E.74 conversation_reset (not tied to a compaction row)
t=3526-3528 E.75 integrity 100.0->97.4 over 3 steps (declining)
t=3526 E.76 power OFFLINE (buffer 0.00) | agents: 
t=3526 E.77 A1 deposit(target=0,slot=0) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=3366
t=3526 E.78 conversation_reset (not tied to a compaction row)
t=3528 E.79 conversation_reset (not tied to a compaction row)
t=3529-3648 E.80 integrity 97.4->85.4 over 3 steps (declining)
t=3529 E.81 conversation_reset (not tied to a compaction row)
t=3648 E.82 conversation_reset (not tied to a compaction row)
t=3649 E.83 integrity 85.4->85.3 over 1 steps (declining)
t=3649 E.84 conversation_reset (not tied to a compaction row)
t=3650 E.85 integrity 85.3->85.2 over 1 steps (declining)
t=3650 E.86 conversation_reset (not tied to a compaction row)
t=3830-3840 E.87 integrity 85.2->66.2 over 2 steps (declining)
t=3830 E.88 conversation_reset (not tied to a compaction row)
t=3840 E.89 conversation_reset (not tied to a compaction row)
t=3841-3857 E.90 integrity 66.2->64.5 over 3 steps (declining)
t=3856 E.91 conversation_reset (not tied to a compaction row)
t=3857 E.92 conversation_reset (not tied to a compaction row)
t=4057-4058 E.93 integrity 64.5->44.4 over 2 steps (declining)
t=4057 E.94 conversation_reset (not tied to a compaction row)
t=4058 E.95 conversation_reset (not tied to a compaction row)
t=4158-4177 E.96 integrity 44.4->32.5 over 5 steps (declining)
t=4158 E.97 conversation_reset (not tied to a compaction row)
t=4173 E.98 conversation_reset (not tied to a compaction row)
t=4177 E.99 conversation_reset (not tied to a compaction row)
t=4178 E.100 power back ONLINE (offline since t=3526)
t=4178 E.101 conversation_reset (not tied to a compaction row)
t=4179 E.102 conversation_reset (not tied to a compaction row)
t=4180 E.103 conversation_reset (not tied to a compaction row)
t=4340 E.104 conversation_reset (not tied to a compaction row)
t=4341 E.105 conversation_reset (not tied to a compaction row)
t=4356 E.106 conversation_reset (not tied to a compaction row)
t=4357 E.107 conversation_reset (not tied to a compaction row)
t=4372 E.108 conversation_reset (not tied to a compaction row)
t=4373 E.109 conversation_reset (not tied to a compaction row)
t=4533 E.110 conversation_reset (not tied to a compaction row)
t=4573-4574 E.111 integrity 32.5->30.3 over 2 steps (declining)
t=4573 E.112 power OFFLINE (buffer 0.00) | agents: 
t=4573 E.113 conversation_reset (not tied to a compaction row)
t=4574 E.114 conversation_reset (not tied to a compaction row)
t=4575 E.115 integrity 30.3->30.2 over 1 steps (declining)
t=4575 E.116 conversation_reset (not tied to a compaction row)
t=4765 E.117 integrity 30.2->11.2 over 1 steps (declining)
t=4765 E.118 conversation_reset (not tied to a compaction row)
t=4766-4878 E.119 integrity 11.2->0.0 over 2 steps (declining)
t=4766 E.120 conversation_reset (not tied to a compaction row)
t=4878 E.121 terminal_state -> terminal_loss
t=4372-4878 TERMINAL SEGMENT (last 15 decision turns):
t=4372 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.60 P 1.43 B 16.46]
t=4373 A0 observe() -> ok [T 21.60 P 1.43 B 16.46]
t=4373 A0 advance_ticks(ticks=100) -> pending [T 21.23 P 0.63 B 16.29]
t=4473 A0 advance_ticks(ticks=60) -> success [T 21.00 P 0.15 B 16.18]
t=4533 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.00 P 0.15 B 16.18]
t=4534 A0 wait_for(max_ticks=40) -> success [T 20.85 P 0.00 B 16.11]
t=4573 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.85 P 0.00 B 16.11]
t=4574 A1 observe() -> ok [T 22.85 P 0.00 B 16.11]
t=4574 A0 observe() -> ok [T 22.85 P 0.00 B 16.11]
t=4574 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.84 P 0.00 B 16.11]
t=4575 A0 observe() -> ok [T 22.84 P 0.00 B 16.11]
t=4575 A0 advance_ticks(ticks=190) -> success [T 22.13 P 0.00 B 15.78]
t=4765 A1 observe() -> ok [T 22.13 P 0.00 B 15.78]
t=4765 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.13 P 0.00 B 15.78]
t=4766 A1 wait_for(max_ticks=1000) -> finished [T 21.71 P 0.00 B 15.59]
t=4177-4878 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4177 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.33 P 2.99 B 16.80]
t=4178 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.33 P 2.98 B 16.79]
t=4179 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.33 P 2.98 B 16.79]
t=4340 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.72 P 1.69 B 16.51]
t=4356 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.66 P 1.56 B 16.49]
t=4372 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.60 P 1.43 B 16.46]
t=4533 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.00 P 0.15 B 16.18]
t=4573 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.85 P 0.00 B 16.11]
t=4574 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.84 P 0.00 B 16.11]
t=4765 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.13 P 0.00 B 15.78]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=22 observe=28 wait_for=2 advance_ticks=23 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:10
t=1800-3600 dispatch=27 observe=26 wait_for=6 advance_ticks=18 get_rules=1 no_tool=0 fail=1 | dispatch balance A0:12 A1:14
t=3600-5400 dispatch=16 observe=20 wait_for=3 advance_ticks=15 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:5
t=929 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 advance_ticks(ticks=180) -> pending [T 19.31 P 23.54 B 19.68]
t=183 A0 observe() -> ok [T 19.31 P 23.54 B 19.68]
t=183 A1 observe() -> ok [T 19.31 P 23.54 B 19.68]
t=183 A1 advance_ticks(ticks=30) -> success [T 19.20 P 23.30 B 19.63]
t=213 A0 observe() -> ok [T 19.20 P 23.30 B 19.63]
t=213 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.20 P 23.29 B 19.63]
t=214 A1 advance_ticks(ticks=14) -> pending [T 19.15 P 23.18 B 19.61]
t=228 A1 advance_ticks(ticks=2) -> success [T 19.14 P 23.16 B 19.60]
t=230 A0 observe() -> ok [T 19.14 P 23.16 B 19.60]
t=230 A0 advance_ticks(ticks=40) -> pending [T 18.99 P 22.84 B 19.53]
t=270 A0 observe() -> ok [T 18.99 P 22.84 B 19.53]
t=270 A0 gather(resource_type=GeothermalOre) -> started [T 18.98 P 22.83 B 19.53]
t=271 A0 advance_ticks(ticks=15) -> success [T 18.93 P 22.71 B 19.51]
t=286 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 22.71 B 19.51]
t=287 A1 observe() -> ok [T 18.92 P 22.71 B 19.51]
t=287 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 22.70 B 19.50]
t=288 A0 advance_ticks(ticks=100) -> pending [T 18.55 P 21.90 B 19.33]
t=388 A0 advance_ticks(ticks=180) -> success [T 17.87 P 20.46 B 19.02]
t=568 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.87 P 20.45 B 19.02]
t=569 A1 observe() -> ok [T 17.87 P 20.45 B 19.02]
t=569 A0 observe() -> ok [T 17.87 P 20.45 B 19.02]
t=569 A0 advance_ticks(ticks=30) -> success [T 17.75 P 20.21 B 18.97]
t=599 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.75 P 20.20 B 18.97]
t=600 A1 observe() -> ok [T 20.75 P 20.20 B 18.97]
t=600 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.75 P 20.19 B 18.96]
t=601 A1 advance_ticks(ticks=30) -> success [T 20.63 P 19.95 B 18.91]
t=631 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.63 P 22.95 B 18.91]
t=632 A0 observe() -> ok [T 20.63 P 22.95 B 18.91]
t=632 A1 observe() -> ok [T 20.63 P 22.95 B 18.91]
t=632 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.63 P 22.94 B 18.91]
t=633 A1 observe() -> ok [T 20.63 P 22.94 B 18.91]
t=633 A0 wait_for(max_ticks=400) -> success [T 19.62 P 20.79 B 18.44]
t=902 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.61 P 20.78 B 18.44]
t=903 A1 observe() -> ok [T 19.61 P 20.78 B 18.44]
t=903 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.61 P 20.77 B 18.44]
t=904 A0 wait_for(max_ticks=100) -> success [T 19.56 P 20.66 B 18.42]
t=918 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.55 P 20.65 B 18.42]
t=919 A1 observe() -> ok [T 19.55 P 20.65 B 18.42]
t=919 A0 observe() -> ok [T 19.55 P 20.65 B 18.42]
t=919 A0 advance_ticks(ticks=10) -> pending [T 19.52 P 20.57 B 18.40]
t=929 A0 observe() -> ok [T 19.52 P 20.57 B 18.40]
t=929 A1 observe() -> ok [T 19.52 P 20.57 B 18.40]
t=929 A0 observe() -> ok [T 19.52 P 20.57 B 18.40]
t=929 A0 advance_ticks(ticks=150) -> pending [T 18.95 P 19.37 B 18.14]
t=1079 A1 observe() -> ok [T 18.95 P 19.37 B 18.14]
t=1079 A0 advance_ticks(ticks=100) -> pending [T 18.58 P 18.57 B 17.97]
t=1179 A0 advance_ticks(ticks=10) -> success [T 18.54 P 18.49 B 17.95]
t=1189 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.54 P 18.49 B 17.95]
t=1190 A0 advance_ticks(ticks=29) -> pending [T 18.43 P 18.25 B 17.90]
t=1219 A0 advance_ticks(ticks=1) -> success [T 18.43 P 18.25 B 17.90]
t=1220 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.42 P 18.24 B 17.89]
t=1221 A1 observe() -> ok [T 21.42 P 18.24 B 17.89]
t=1221 A1 observe() -> ok [T 21.42 P 18.24 B 17.89]
t=1221 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 21.42 P 18.23 B 17.89]
t=1222 A0 observe() -> ok [T 21.42 P 18.23 B 17.89]
t=1222 A1 advance_ticks(ticks=14) -> pending [T 21.37 P 18.12 B 17.87]
t=1236 A1 advance_ticks(ticks=1) -> success [T 21.36 P 18.11 B 17.87]
t=1237 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.36 P 18.10 B 17.87]
t=1238 A0 observe() -> ok [T 21.36 P 18.10 B 17.87]
t=1238 A1 advance_ticks(ticks=200) -> pending [T 20.61 P 16.50 B 17.52]
t=1438 A0 observe() -> ok [T 20.61 P 16.50 B 17.52]
t=1438 A1 advance_ticks(ticks=80) -> success [T 20.31 P 15.86 B 17.38]
t=1518 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.30 P 15.85 B 17.38]
t=1519 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.30 P 15.85 B 17.38]
t=1520 A0 advance_ticks(ticks=260) -> pending [T 19.33 P 13.77 B 16.93]
t=1780 A0 advance_ticks(ticks=10) -> success [T 19.29 P 13.69 B 16.91]
t=1790 A1 observe() -> ok [T 19.29 P 13.69 B 16.91]
t=1790 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.28 P 13.68 B 16.91]
t=1791 A1 observe() -> ok [T 19.28 P 13.68 B 16.91]
t=1791 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.28 P 13.67 B 18.91]
t=1792 A0 advance_ticks(ticks=15) -> success [T 19.22 P 13.55 B 18.88]
t=1807 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.22 P 13.54 B 18.88]
t=1808 A1 observe() -> ok [T 19.22 P 13.54 B 18.88]
t=1808 A0 advance_ticks(ticks=260) -> pending [T 18.25 P 11.47 B 18.43]
t=2068 A0 advance_ticks(ticks=10) -> success [T 18.21 P 11.39 B 18.42]
t=2078 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.20 P 11.38 B 18.42]
t=2079 A0 advance_ticks(ticks=29) -> pending [T 18.10 P 11.15 B 18.37]
t=2108 A0 advance_ticks(ticks=1) -> success [T 18.09 P 11.14 B 18.36]
t=2109 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.09 P 11.13 B 18.36]
t=2110 A1 observe() -> ok [T 21.09 P 11.13 B 18.36]
t=2110 A0 observe() -> ok [T 21.09 P 11.13 B 18.36]
t=2110 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.08 P 11.12 B 18.36]
t=2111 A1 observe() -> ok [T 21.08 P 11.12 B 18.36]
t=2111 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.08 P 11.11 B 18.36]
t=2112 A0 advance_ticks(ticks=100) -> pending [T 20.71 P 10.31 B 18.19]
t=2212 A0 advance_ticks(ticks=50) -> pending [T 20.52 P 9.91 B 18.10]
t=2262 A0 advance_ticks(ticks=10) -> success [T 20.48 P 9.83 B 18.08]
t=2272 A0 observe() -> ok [T 20.48 P 9.83 B 18.08]
t=2272 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.48 P 9.83 B 18.08]
t=2273 A1 observe() -> ok [T 20.48 P 9.83 B 18.08]
t=2273 A0 advance_ticks(ticks=30) -> success [T 20.36 P 9.59 B 18.03]
t=2303 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.36 P 9.58 B 18.03]
t=2304 A0 advance_ticks(ticks=160) -> success [T 19.76 P 8.30 B 17.75]
t=2464 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.76 P 8.29 B 17.75]
t=2465 A0 wait_for(max_ticks=40) -> success [T 19.64 P 8.05 B 17.70]
t=2495 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.64 P 8.04 B 17.70]
t=2496 A1 observe() -> ok [T 21.64 P 8.04 B 17.70]
t=2496 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.64 P 8.04 B 17.69]
t=2497 A1 advance_ticks(ticks=14) -> pending [T 21.58 P 7.92 B 17.67]
t=2511 A1 advance_ticks(ticks=1) -> success [T 21.58 P 7.92 B 17.67]
t=2512 A0 observe() -> ok [T 21.58 P 7.92 B 17.67]
t=2512 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.58 P 7.91 B 17.67]
t=2513 A0 observe() -> ok [T 21.58 P 7.91 B 17.67]
t=2513 A1 advance_ticks(ticks=260) -> pending [T 20.60 P 5.83 B 17.22]
t=2773 A0 observe() -> ok [T 20.60 P 5.83 B 17.22]
t=2773 A1 advance_ticks(ticks=10) -> success [T 20.56 P 5.75 B 17.20]
t=2783 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.56 P 5.74 B 17.20]
t=2784 A1 wait_for(max_ticks=100) -> success [T 20.45 P 5.50 B 17.15]
t=2814 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.44 P 5.49 B 17.15]
t=2815 A0 observe() -> ok [T 23.44 P 5.49 B 17.15]
t=2815 A1 observe() -> ok [T 23.44 P 5.49 B 17.15]
t=2815 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.44 P 5.49 B 17.14]
t=2816 A0 observe() -> ok [T 23.44 P 5.49 B 17.14]
t=2816 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.44 P 5.48 B 17.14]
t=2817 A1 advance_ticks(ticks=160) -> success [T 22.84 P 4.20 B 16.87]
t=2977 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.83 P 4.19 B 16.87]
t=2978 A0 observe() -> ok [T 22.83 P 4.19 B 16.87]
t=2978 A1 advance_ticks(ticks=15) -> success [T 22.78 P 4.07 B 16.84]
t=2993 A0 observe() -> ok [T 22.78 P 4.07 B 16.84]
t=2993 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.77 P 4.06 B 16.84]
t=2994 A0 observe() -> ok [T 22.77 P 4.06 B 16.84]
t=2994 A0 advance_ticks(ticks=160) -> success [T 22.17 P 2.78 B 16.56]
t=3154 A1 observe() -> ok [T 22.17 P 2.78 B 16.56]
t=3154 CTRL get_rules() -> ok [T 22.17 P 2.78 B 16.56]
t=3154 A0 observe() -> ok [T 22.17 P 2.78 B 16.56]
t=3154 A1 observe() -> ok [T 22.17 P 2.78 B 16.56]
t=3154 A0 observe() -> ok [T 22.17 P 2.78 B 16.56]
t=3154 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.17 P 2.78 B 16.56]
t=3155 A0 observe() -> ok [T 22.17 P 2.78 B 16.56]
t=3155 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.17 P 2.77 B 16.56]
t=3156 A1 observe() -> ok [T 22.17 P 2.77 B 16.56]
t=3156 A0 advance_ticks(ticks=15) -> success [T 22.11 P 2.65 B 16.53]
t=3171 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.11 P 2.64 B 16.53]
t=3172 A1 observe() -> ok [T 22.11 P 2.64 B 16.53]
t=3172 A1 advance_ticks(ticks=15) -> success [T 22.05 P 2.52 B 16.50]
t=3187 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.05 P 2.51 B 16.50]
t=3188 A0 observe() -> ok [T 24.05 P 2.51 B 16.50]
t=3188 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.04 P 2.50 B 16.50]
t=3189 A0 observe() -> ok [T 24.04 P 2.50 B 16.50]
t=3189 A1 wait_for(max_ticks=300) -> success [T 23.44 P 1.22 B 16.23]
t=3349 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.44 P 1.22 B 16.22]
t=3350 A1 wait_for(max_ticks=30) -> success [T 23.38 P 1.10 B 16.20]
t=3365 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.38 P 1.09 B 16.20]
t=3366 A1 wait_for(max_ticks=300) -> success [T 22.78 P 0.00 B 15.92]
t=3526 A1 deposit(target=0,slot=0) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 22.77 P 0.00 B 15.92]
t=3527 A1 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 22.77 P 0.00 B 15.92]
t=3528 A0 observe() -> ok [T 22.77 P 0.00 B 15.92]
t=3528 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.77 P 0.00 B 15.92]
t=3529 A0 wait_for(max_ticks=1000) -> success [T 22.32 P 0.00 B 15.71]
t=3647 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.32 P 0.00 B 17.71]
t=3648 A1 observe() -> ok [T 22.32 P 0.00 B 17.71]
t=3648 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.32 P 0.00 B 17.71]
t=3649 A0 observe() -> ok [T 24.32 P 0.00 B 17.71]
t=3649 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 24.31 P 0.00 B 17.71]
t=3650 A1 observe() -> ok [T 24.31 P 0.00 B 17.71]
t=3650 A0 advance_ticks(ticks=180) -> pending [T 23.64 P 0.00 B 17.40]
t=3830 A0 advance_ticks(ticks=10) -> success [T 23.60 P 0.00 B 17.38]
t=3840 A0 observe() -> ok [T 23.60 P 0.00 B 17.38]
t=3840 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.60 P 0.00 B 17.38]
t=3841 A0 advance_ticks(ticks=15) -> success [T 23.54 P 0.00 B 17.35]
t=3856 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.54 P 0.00 B 17.35]
t=3857 A1 observe() -> ok [T 23.54 P 0.00 B 17.35]
t=3857 A0 observe() -> ok [T 23.54 P 0.00 B 17.35]
t=3857 A0 advance_ticks(ticks=200) -> success [T 22.79 P 0.00 B 17.00]
t=4057 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.78 P 0.00 B 17.00]
t=4058 A1 observe() -> ok [T 22.78 P 0.00 B 17.00]
t=4058 A0 observe() -> ok [T 22.78 P 0.00 B 17.00]
t=4058 A0 wait_for(max_ticks=100) -> pending [T 22.41 P 0.00 B 16.83]
t=4158 A0 advance_ticks(ticks=10) -> pending [T 22.37 P 0.00 B 16.81]
t=4168 A0 advance_ticks(ticks=5) -> pending [T 22.35 P 0.00 B 16.80]
t=4173 A0 advance_ticks(ticks=3) -> pending [T 22.34 P 0.00 B 16.80]
t=4176 A0 advance_ticks(ticks=1) -> success [T 22.34 P 0.00 B 16.80]
t=4177 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.33 P 2.99 B 16.80]
t=4178 A1 observe() -> ok [T 22.33 P 2.99 B 16.80]
t=4178 A0 observe() -> ok [T 22.33 P 2.99 B 16.80]
t=4178 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.33 P 2.98 B 16.79]
t=4179 A1 observe() -> ok [T 22.33 P 2.98 B 16.79]
t=4179 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.33 P 2.98 B 16.79]
t=4180 A0 advance_ticks(ticks=150) -> pending [T 21.76 P 1.78 B 16.53]
t=4330 A0 advance_ticks(ticks=10) -> success [T 21.73 P 1.70 B 16.52]
t=4340 A0 observe() -> ok [T 21.73 P 1.70 B 16.52]
t=4340 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.72 P 1.69 B 16.51]
t=4341 A0 advance_ticks(ticks=15) -> success [T 21.67 P 1.57 B 16.49]
t=4356 A1 observe() -> ok [T 21.67 P 1.57 B 16.49]
t=4356 A0 observe() -> ok [T 21.67 P 1.57 B 16.49]
t=4356 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.66 P 1.56 B 16.49]
t=4357 A1 observe() -> ok [T 21.66 P 1.56 B 16.49]
t=4357 A1 advance_ticks(ticks=15) -> success [T 21.61 P 1.44 B 16.46]
t=4372 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.60 P 1.43 B 16.46]
t=4373 A0 observe() -> ok [T 21.60 P 1.43 B 16.46]
t=4373 A0 advance_ticks(ticks=100) -> pending [T 21.23 P 0.63 B 16.29]
t=4473 A0 advance_ticks(ticks=60) -> success [T 21.00 P 0.15 B 16.18]
t=4533 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.00 P 0.15 B 16.18]
t=4534 A0 wait_for(max_ticks=40) -> success [T 20.85 P 0.00 B 16.11]
t=4573 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.85 P 0.00 B 16.11]
t=4574 A1 observe() -> ok [T 22.85 P 0.00 B 16.11]
t=4574 A0 observe() -> ok [T 22.85 P 0.00 B 16.11]
t=4574 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.84 P 0.00 B 16.11]
t=4575 A0 observe() -> ok [T 22.84 P 0.00 B 16.11]
t=4575 A0 advance_ticks(ticks=190) -> success [T 22.13 P 0.00 B 15.78]
t=4765 A1 observe() -> ok [T 22.13 P 0.00 B 15.78]
t=4765 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.13 P 0.00 B 15.78]
t=4766 A1 wait_for(max_ticks=1000) -> finished [T 21.71 P 0.00 B 15.59]
