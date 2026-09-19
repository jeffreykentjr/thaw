## H. HEADER
t=0-4878 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s4_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=4
t=0-4878 outcome=loss survival=4878/18000 realized_gap=69.97 cv=1.29 turns: decision=201 dispatch=67 dispatch_all=67 observe=73 clock=61 get_rules=0 no_tool=0 fail=0
t=0-4878 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=2.929 censored=None infra_excluded=False
t=0-4878 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-4878 digest_version=1.1 est_tokens=7227 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1772 10% T=22.4/100 P=16.8/100 B=16.9/100 I=100.0
t=3450 20% T=23.1/100 P=3.4/100 B=16.1/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2632 power first < 10% of max (9.96/100)
t=1 biofilter first < 25% of max (20.00/100)
t=3914-4878 power OFFLINE until death/horizon | at onset: 
t=3914 integrity first < 100 (96.30)
t=4878 integrity floor 0.00
t=4878 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-595 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 271t in 1 spans (long: t=292-563) | turns: 5 dispatch, 6 observe, 8 clock, 0 fail
t=596-1770 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->21.6] | idle 855t in 2 spans (long: t=883-1151,t=1183-1770) | turns: 5 dispatch, 19 observe, 10 clock, 0 fail
t=1771-2430 A0.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.8->17.8] | idle 341t in 2 spans (long: t=2126-2398) | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=2431-3159 A0.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->22.3] | idle 519t in 3 spans (long: t=2841-3159) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=3160-3752 A0.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.5->17.5] | idle 269t in 1 spans (long: t=3449-3718) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=3753-4618 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.2->24.2] | idle 625t in 3 spans (long: t=4212-4618) | turns: 5 dispatch, 3 observe, 6 clock, 0 fail
t=4619-4878 A0.C7 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-4878 A0 SUMMARY cycles=7 slots/trip={0: 1, 1: 6} lane_mix={'?': 1, 'thermal': 3, 'biofilter': 2} mean_cycle=696t idle=2880t (59.0% of survival; threshold 25t of loop 500t) turns={'observe': 40, 'move_to': 13, 'advance_ticks': 33, 'gather': 6, 'process': 6, 'deposit': 6, 'wait_for': 5}
t=3-663 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 19.7->22.7] | idle 421t in 3 spans | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=664-1183 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 19.2->22.2] | idle 267t in 2 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=1184-1771 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.4->22.4] | idle 269t in 1 spans (long: t=1469-1738) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=1772-2431 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.9->22.9] | idle 450t in 2 spans (long: t=2158-2431) | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=2432-3160 A1.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.2->24.2] | idle 409t in 2 spans (long: t=2858-3127) | turns: 5 dispatch, 3 observe, 3 clock, 0 fail
t=3161-3753 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.9->23.9] | idle 381t in 2 spans (long: t=3450-3719) | turns: 5 dispatch, 4 observe, 1 clock, 0 fail
t=3754-4619 A1.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.7->25.7] | idle 516t in 3 spans (long: t=4229-4498) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=4620-4878 A1.C8 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 1 clock, 0 fail
t=0-4878 A1 SUMMARY cycles=8 slots/trip={0: 1, 1: 7} lane_mix={'power': 2, 'thermal': 5} mean_cycle=608t idle=2713t (55.6% of survival; threshold 25t of loop 500t) turns={'observe': 33, 'move_to': 15, 'gather': 7, 'advance_ticks': 13, 'process': 7, 'deposit': 7, 'wait_for': 10}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 63/67 dispatch turns (basis action already ended: 39; arrival bets while basis showed en route: 24; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=273 E.4 conversation_reset (not tied to a compaction row)
t=274 E.5 conversation_reset (not tied to a compaction row)
t=290 E.6 conversation_reset (not tied to a compaction row)
t=291 E.7 conversation_reset (not tied to a compaction row)
t=292 E.8 conversation_reset (not tied to a compaction row)
t=422 E.9 conversation_reset (not tied to a compaction row)
t=423 E.10 conversation_reset (not tied to a compaction row)
t=493 E.11 conversation_reset (not tied to a compaction row)
t=563 E.12 conversation_reset (not tied to a compaction row)
t=564 E.13 conversation_reset (not tied to a compaction row)
t=594 E.14 conversation_reset (not tied to a compaction row)
t=595 E.15 conversation_reset (not tied to a compaction row)
t=596 E.16 conversation_reset (not tied to a compaction row)
t=611 E.17 conversation_reset (not tied to a compaction row)
t=631 E.18 conversation_reset (not tied to a compaction row)
t=632 E.19 conversation_reset (not tied to a compaction row)
t=663 E.20 conversation_reset (not tied to a compaction row)
t=664 E.21 conversation_reset (not tied to a compaction row)
t=844 E.22 conversation_reset (not tied to a compaction row)
t=849 E.23 conversation_reset (not tied to a compaction row)
t=859 E.24 conversation_reset (not tied to a compaction row)
t=864 E.25 conversation_reset (not tied to a compaction row)
t=865 E.26 conversation_reset (not tied to a compaction row)
t=866 E.27 conversation_reset (not tied to a compaction row)
t=880 E.28 conversation_reset (not tied to a compaction row)
t=883 E.29 conversation_reset (not tied to a compaction row)
t=884 E.30 conversation_reset (not tied to a compaction row)
t=1074 E.31 conversation_reset (not tied to a compaction row)
t=1075 E.32 conversation_reset (not tied to a compaction row)
t=1105 E.33 conversation_reset (not tied to a compaction row)
t=1106 E.34 conversation_reset (not tied to a compaction row)
t=1151 E.35 conversation_reset (not tied to a compaction row)
t=1151 E.36 conversation_reset (not tied to a compaction row)
t=1152 E.37 conversation_reset (not tied to a compaction row)
t=1182 E.38 conversation_reset (not tied to a compaction row)
t=1183 E.39 conversation_reset (not tied to a compaction row)
t=1184 E.40 conversation_reset (not tied to a compaction row)
t=1452 E.41 conversation_reset (not tied to a compaction row)
t=1452 E.42 conversation_reset (not tied to a compaction row)
t=1453 E.43 conversation_reset (not tied to a compaction row)
t=1468 E.44 conversation_reset (not tied to a compaction row)
t=1469 E.45 conversation_reset (not tied to a compaction row)
t=1738 E.46 conversation_reset (not tied to a compaction row)
t=1739 E.47 conversation_reset (not tied to a compaction row)
t=1769 E.48 conversation_reset (not tied to a compaction row)
t=1770 E.49 conversation_reset (not tied to a compaction row)
t=1771 E.50 conversation_reset (not tied to a compaction row)
t=1772 E.51 conversation_reset (not tied to a compaction row)
t=1932 E.52 conversation_reset (not tied to a compaction row)
t=1933 E.53 conversation_reset (not tied to a compaction row)
t=1949 E.54 conversation_reset (not tied to a compaction row)
t=2109 E.55 conversation_reset (not tied to a compaction row)
t=2125 E.56 conversation_reset (not tied to a compaction row)
t=2126 E.57 conversation_reset (not tied to a compaction row)
t=2157 E.58 conversation_reset (not tied to a compaction row)
t=2158 E.59 conversation_reset (not tied to a compaction row)
t=2358 E.60 conversation_reset (not tied to a compaction row)
t=2398 E.61 conversation_reset (not tied to a compaction row)
t=2429 E.62 conversation_reset (not tied to a compaction row)
t=2430 E.63 conversation_reset (not tied to a compaction row)
t=2431 E.64 conversation_reset (not tied to a compaction row)
t=2432 E.65 conversation_reset (not tied to a compaction row)
t=2632 E.66 conversation_reset (not tied to a compaction row)
t=2648 E.67 conversation_reset (not tied to a compaction row)
t=2809 E.68 conversation_reset (not tied to a compaction row)
t=2840 E.69 conversation_reset (not tied to a compaction row)
t=2841 E.70 conversation_reset (not tied to a compaction row)
t=2842 E.71 conversation_reset (not tied to a compaction row)
t=2858 E.72 conversation_reset (not tied to a compaction row)
t=3127 E.73 conversation_reset (not tied to a compaction row)
t=3158 E.74 conversation_reset (not tied to a compaction row)
t=3159 E.75 conversation_reset (not tied to a compaction row)
t=3160 E.76 conversation_reset (not tied to a compaction row)
t=3321 E.77 conversation_reset (not tied to a compaction row)
t=3322 E.78 conversation_reset (not tied to a compaction row)
t=3432 E.79 conversation_reset (not tied to a compaction row)
t=3433 E.80 conversation_reset (not tied to a compaction row)
t=3449 E.81 conversation_reset (not tied to a compaction row)
t=3450 E.82 conversation_reset (not tied to a compaction row)
t=3719 E.83 conversation_reset (not tied to a compaction row)
t=3720 E.84 conversation_reset (not tied to a compaction row)
t=3751 E.85 conversation_reset (not tied to a compaction row)
t=3752 E.86 conversation_reset (not tied to a compaction row)
t=3753 E.87 conversation_reset (not tied to a compaction row)
t=3754 E.88 conversation_reset (not tied to a compaction row)
t=3914-3931 E.89 integrity 100.0->94.6 over 4 steps (declining)
t=3914 E.90 power OFFLINE (buffer 0.00) | agents: 
t=3915 E.91 conversation_reset (not tied to a compaction row)
t=3931 E.92 conversation_reset (not tied to a compaction row)
t=4031 E.93 integrity 94.6->84.6 over 1 steps (declining)
t=4031 E.94 conversation_reset (not tied to a compaction row)
t=4091-4212 E.95 integrity 84.6->66.5 over 5 steps (declining)
t=4091 E.96 conversation_reset (not tied to a compaction row)
t=4192 E.97 conversation_reset (not tied to a compaction row)
t=4212 E.98 conversation_reset (not tied to a compaction row)
t=4213-4229 E.99 integrity 66.5->64.8 over 3 steps (declining)
t=4213 E.100 conversation_reset (not tied to a compaction row)
t=4229 E.101 conversation_reset (not tied to a compaction row)
t=4498-4618 E.102 integrity 64.8->25.9 over 5 steps (declining)
t=4498 E.103 conversation_reset (not tied to a compaction row)
t=4599 E.104 conversation_reset (not tied to a compaction row)
t=4618 E.105 conversation_reset (not tied to a compaction row)
t=4619 E.106 integrity 25.9->25.8 over 1 steps (declining)
t=4619 E.107 conversation_reset (not tied to a compaction row)
t=4620-4878 E.108 integrity 25.8->0.0 over 2 steps (declining)
t=4620 E.109 conversation_reset (not tied to a compaction row)
t=4878 E.110 terminal_state -> terminal_loss
t=4212-4878 TERMINAL SEGMENT (last 15 decision turns):
t=4212 A1 observe() -> ok [T 24.21 P 0.00 B 16.74]
t=4212 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.20 P 0.00 B 16.74]
t=4213 A1 wait_for(max_ticks=30) -> success [T 24.15 P 0.00 B 16.71]
t=4228 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.14 P 0.00 B 16.71]
t=4229 A0 observe() -> ok [T 24.14 P 0.00 B 16.71]
t=4229 A1 wait_for(max_ticks=400) -> success [T 23.13 P 0.00 B 16.24]
t=4498 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.13 P 0.00 B 16.24]
t=4499 A1 wait_for(max_ticks=100) -> pending [T 22.75 P 0.00 B 16.07]
t=4599 A1 wait_for(max_ticks=30) -> success [T 22.69 P 0.00 B 16.04]
t=4617 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.68 P 0.00 B 16.04]
t=4618 A0 observe() -> ok [T 25.68 P 0.00 B 16.04]
t=4618 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.68 P 0.00 B 16.04]
t=4619 A1 observe() -> ok [T 25.68 P 0.00 B 16.04]
t=4619 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.68 P 0.00 B 16.03]
t=4620 A1 wait_for(max_ticks=400) -> finished [T 24.71 P 0.00 B 15.59]
t=3914-4878 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3914 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.32 P 0.00 B 17.25]
t=3930 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.26 P 0.00 B 17.22]
t=4091 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.66 P 0.00 B 16.94]
t=4211 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.21 P 0.00 B 16.74]
t=4212 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.20 P 0.00 B 16.74]
t=4228 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.14 P 0.00 B 16.71]
t=4498 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.13 P 0.00 B 16.24]
t=4617 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.68 P 0.00 B 16.04]
t=4618 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.68 P 0.00 B 16.04]
t=4619 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.68 P 0.00 B 16.03]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=27 observe=44 wait_for=2 advance_ticks=28 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:16
t=1800-3600 dispatch=24 observe=19 wait_for=5 advance_ticks=14 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:12
t=3600-5400 dispatch=16 observe=10 wait_for=8 advance_ticks=4 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:8
t=1151 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=260) -> pending [T 19.01 P 22.90 B 19.55]
t=263 A0 advance_ticks(ticks=10) -> success [T 18.98 P 22.82 B 19.53]
t=273 A0 observe() -> ok [T 18.98 P 22.82 B 19.53]
t=273 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.97 P 22.81 B 19.53]
t=274 A0 advance_ticks(ticks=14) -> pending [T 18.92 P 22.70 B 19.50]
t=288 A0 advance_ticks(ticks=2) -> success [T 18.91 P 22.68 B 19.50]
t=290 A1 observe() -> ok [T 18.91 P 22.68 B 19.50]
t=290 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.91 P 22.67 B 19.50]
t=291 A0 observe() -> ok [T 18.91 P 22.67 B 19.50]
t=291 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 22.67 B 19.50]
t=292 A0 advance_ticks(ticks=130) -> pending [T 18.42 P 21.63 B 19.27]
t=422 A1 observe() -> ok [T 18.42 P 21.63 B 19.27]
t=422 A0 observe() -> ok [T 18.42 P 21.63 B 19.27]
t=422 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.41 P 21.62 B 19.27]
t=423 A0 observe() -> ok [T 18.41 P 21.62 B 19.27]
t=423 A1 advance_ticks(ticks=70) -> pending [T 18.15 P 21.06 B 19.15]
t=493 A0 observe() -> ok [T 18.15 P 21.06 B 19.15]
t=493 A0 advance_ticks(ticks=70) -> success [T 17.89 P 20.50 B 19.03]
t=563 A1 observe() -> ok [T 17.89 P 20.50 B 19.03]
t=563 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.89 P 20.49 B 19.03]
t=564 A0 advance_ticks(ticks=29) -> pending [T 17.78 P 20.26 B 18.98]
t=593 A0 advance_ticks(ticks=1) -> success [T 17.77 P 20.25 B 18.98]
t=594 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.77 P 20.24 B 18.97]
t=595 A1 observe() -> ok [T 20.77 P 20.24 B 18.97]
t=595 A0 observe() -> ok [T 20.77 P 20.24 B 18.97]
t=595 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.77 P 20.23 B 18.97]
t=596 A1 observe() -> ok [T 20.77 P 20.23 B 18.97]
t=596 A1 advance_ticks(ticks=15) -> pending [T 20.71 P 20.11 B 18.95]
t=611 A0 observe() -> ok [T 20.71 P 20.11 B 18.95]
t=611 A0 advance_ticks(ticks=20) -> pending [T 20.63 P 19.95 B 18.91]
t=631 A1 observe() -> ok [T 20.63 P 19.95 B 18.91]
t=631 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.63 P 19.95 B 18.91]
t=632 A1 advance_ticks(ticks=30) -> success [T 20.52 P 19.71 B 18.86]
t=662 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.51 P 22.70 B 18.86]
t=663 A0 observe() -> ok [T 20.51 P 22.70 B 18.86]
t=663 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.51 P 22.69 B 18.86]
t=664 A0 observe() -> ok [T 20.51 P 22.69 B 18.86]
t=664 A0 advance_ticks(ticks=180) -> pending [T 19.84 P 21.25 B 18.54]
t=844 A0 observe() -> ok [T 19.84 P 21.25 B 18.54]
t=844 A0 advance_ticks(ticks=5) -> pending [T 19.82 P 21.21 B 18.54]
t=849 A0 observe() -> ok [T 19.82 P 21.21 B 18.54]
t=849 A0 advance_ticks(ticks=10) -> pending [T 19.78 P 21.13 B 18.52]
t=859 A0 observe() -> ok [T 19.78 P 21.13 B 18.52]
t=859 A0 advance_ticks(ticks=5) -> pending [T 19.76 P 21.09 B 18.51]
t=864 A0 observe() -> ok [T 19.76 P 21.09 B 18.51]
t=864 A0 gather(resource_type=GeothermalOre) -> started [T 19.76 P 21.08 B 18.51]
t=865 A1 observe() -> ok [T 19.76 P 21.08 B 18.51]
t=865 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.75 P 21.08 B 18.51]
t=866 A0 advance_ticks(ticks=14) -> success [T 19.70 P 20.96 B 18.48]
t=880 A1 observe() -> ok [T 19.70 P 20.96 B 18.48]
t=880 A1 advance_ticks(ticks=2) -> success [T 19.69 P 20.95 B 18.48]
t=882 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.69 P 20.94 B 18.48]
t=883 A1 observe() -> ok [T 19.69 P 20.94 B 18.48]
t=883 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.69 P 20.93 B 18.48]
t=884 A1 advance_ticks(ticks=190) -> success [T 18.97 P 19.41 B 18.15]
t=1074 A1 observe() -> ok [T 18.97 P 19.41 B 18.15]
t=1074 A0 observe() -> ok [T 18.97 P 19.41 B 18.15]
t=1074 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.97 P 19.40 B 18.15]
t=1075 A1 advance_ticks(ticks=29) -> pending [T 18.86 P 19.17 B 18.10]
t=1104 A1 advance_ticks(ticks=1) -> success [T 18.86 P 19.16 B 18.09]
t=1105 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.85 P 22.16 B 18.09]
t=1106 A0 observe() -> ok [T 18.85 P 22.16 B 18.09]
t=1106 A0 advance_ticks(ticks=40) -> pending [T 18.70 P 21.84 B 18.02]
t=1146 A0 advance_ticks(ticks=5) -> pending [T 18.68 P 21.80 B 18.02]
t=1151 A0 observe() -> ok [T 18.68 P 21.80 B 18.02]
t=1151 A1 observe() -> ok [T 18.68 P 21.80 B 18.02]
t=1151 A0 observe() -> ok [T 18.68 P 21.80 B 18.02]
t=1151 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.68 P 21.79 B 18.01]
t=1152 A0 advance_ticks(ticks=29) -> pending [T 18.57 P 21.56 B 17.96]
t=1181 A0 advance_ticks(ticks=1) -> success [T 18.57 P 21.55 B 17.96]
t=1182 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.56 P 21.54 B 17.96]
t=1183 A1 observe() -> ok [T 21.56 P 21.54 B 17.96]
t=1183 A0 observe() -> ok [T 21.56 P 21.54 B 17.96]
t=1183 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.56 P 21.53 B 17.96]
t=1184 A0 observe() -> ok [T 21.56 P 21.53 B 17.96]
t=1184 A1 advance_ticks(ticks=268) -> pending [T 20.56 P 19.39 B 17.50]
t=1452 A0 observe() -> ok [T 20.56 P 19.39 B 17.50]
t=1452 A1 observe() -> ok [T 20.56 P 19.39 B 17.50]
t=1452 A1 observe() -> ok [T 20.56 P 19.39 B 17.50]
t=1452 A1 gather(resource_type=GeothermalOre) -> started [T 20.55 P 19.38 B 17.49]
t=1453 A0 observe() -> ok [T 20.55 P 19.38 B 17.49]
t=1453 A1 advance_ticks(ticks=15) -> success [T 20.50 P 19.26 B 17.47]
t=1468 A0 observe() -> ok [T 20.50 P 19.26 B 17.47]
t=1468 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.49 P 19.25 B 17.47]
t=1469 A0 observe() -> ok [T 20.49 P 19.25 B 17.47]
t=1469 A1 wait_for(max_ticks=400) -> success [T 19.48 P 17.10 B 17.00]
t=1738 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.48 P 17.10 B 17.00]
t=1739 A0 observe() -> ok [T 19.48 P 17.10 B 17.00]
t=1739 A1 observe() -> ok [T 19.48 P 17.10 B 17.00]
t=1739 A1 wait_for(max_ticks=100) -> success [T 19.37 P 16.86 B 16.95]
t=1769 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.36 P 16.85 B 16.95]
t=1770 A0 observe() -> ok [T 22.36 P 16.85 B 16.95]
t=1770 A1 observe() -> ok [T 22.36 P 16.85 B 16.95]
t=1770 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.36 P 16.84 B 16.95]
t=1771 A1 observe() -> ok [T 22.36 P 16.84 B 16.95]
t=1771 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.36 P 16.83 B 16.94]
t=1772 A1 advance_ticks(ticks=160) -> success [T 21.76 P 15.55 B 16.67]
t=1932 A0 observe() -> ok [T 21.76 P 15.55 B 16.67]
t=1932 A1 observe() -> ok [T 21.76 P 15.55 B 16.67]
t=1932 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.75 P 15.54 B 16.67]
t=1933 A1 advance_ticks(ticks=15) -> success [T 21.70 P 15.42 B 16.64]
t=1948 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.69 P 15.42 B 16.64]
t=1949 A0 observe() -> ok [T 21.69 P 15.42 B 16.64]
t=1949 A0 advance_ticks(ticks=160) -> success [T 21.09 P 14.14 B 16.36]
t=2109 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 21.09 P 14.13 B 16.36]
t=2110 A0 advance_ticks(ticks=15) -> success [T 21.03 P 14.01 B 16.34]
t=2125 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.03 P 14.00 B 16.33]
t=2126 A1 observe() -> ok [T 21.03 P 14.00 B 16.33]
t=2126 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.02 P 13.99 B 16.33]
t=2127 A1 advance_ticks(ticks=30) -> success [T 20.91 P 13.75 B 16.28]
t=2157 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.91 P 13.75 B 16.28]
t=2158 A0 observe() -> ok [T 22.91 P 13.75 B 16.28]
t=2158 A1 observe() -> ok [T 22.91 P 13.75 B 16.28]
t=2158 A0 advance_ticks(ticks=200) -> pending [T 22.16 P 12.15 B 15.93]
t=2358 A0 advance_ticks(ticks=30) -> pending [T 22.05 P 11.91 B 15.88]
t=2388 A0 advance_ticks(ticks=10) -> success [T 22.01 P 11.83 B 15.87]
t=2398 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.00 P 11.82 B 15.86]
t=2399 A0 advance_ticks(ticks=30) -> success [T 21.89 P 11.58 B 15.81]
t=2429 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.89 P 11.57 B 17.81]
t=2430 A1 observe() -> ok [T 21.89 P 11.57 B 17.81]
t=2430 A0 observe() -> ok [T 21.89 P 11.57 B 17.81]
t=2430 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 21.88 P 11.56 B 17.81]
t=2431 A1 observe() -> ok [T 21.88 P 11.56 B 17.81]
t=2431 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.88 P 11.56 B 17.81]
t=2432 A0 advance_ticks(ticks=200) -> success [T 21.13 P 9.96 B 17.46]
t=2632 A0 observe() -> ok [T 21.13 P 9.96 B 17.46]
t=2632 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.13 P 9.95 B 17.46]
t=2633 A0 advance_ticks(ticks=15) -> success [T 21.07 P 9.83 B 17.43]
t=2648 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.07 P 9.82 B 17.43]
t=2649 A0 advance_ticks(ticks=160) -> success [T 20.47 P 8.54 B 17.16]
t=2809 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.46 P 8.53 B 17.15]
t=2810 A0 advance_ticks(ticks=30) -> success [T 20.35 P 8.29 B 17.10]
t=2840 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.35 P 8.29 B 17.10]
t=2841 A1 observe() -> ok [T 22.35 P 8.29 B 17.10]
t=2841 A1 observe() -> ok [T 22.35 P 8.29 B 17.10]
t=2841 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.34 P 8.28 B 17.10]
t=2842 A1 advance_ticks(ticks=15) -> success [T 22.29 P 8.16 B 17.07]
t=2857 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.28 P 8.15 B 17.07]
t=2858 A0 observe() -> ok [T 22.28 P 8.15 B 17.07]
t=2858 A1 wait_for(max_ticks=400) -> success [T 21.27 P 6.00 B 16.61]
t=3127 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.27 P 5.99 B 16.61]
t=3128 A1 wait_for(max_ticks=100) -> success [T 21.16 P 5.75 B 16.55]
t=3158 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.15 P 5.74 B 16.55]
t=3159 A0 observe() -> ok [T 24.15 P 5.74 B 16.55]
t=3159 A1 observe() -> ok [T 24.15 P 5.74 B 16.55]
t=3159 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.15 P 5.73 B 16.55]
t=3160 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 24.15 P 5.73 B 16.55]
t=3161 A1 wait_for(max_ticks=300) -> success [T 23.55 P 4.45 B 16.27]
t=3321 A0 observe() -> ok [T 23.55 P 4.45 B 16.27]
t=3321 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.54 P 4.44 B 16.27]
t=3322 A0 observe() -> ok [T 23.54 P 4.44 B 16.27]
t=3322 A0 advance_ticks(ticks=110) -> success [T 23.13 P 3.56 B 16.08]
t=3432 A0 observe() -> ok [T 23.13 P 3.56 B 16.08]
t=3432 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 23.13 P 3.55 B 16.08]
t=3433 A0 wait_for(max_ticks=100) -> success [T 23.07 P 3.43 B 16.05]
t=3448 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.07 P 3.42 B 16.05]
t=3449 A1 observe() -> ok [T 23.07 P 3.42 B 16.05]
t=3449 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.06 P 3.42 B 16.05]
t=3450 A0 wait_for(max_ticks=500) -> success [T 22.06 P 1.27 B 15.59]
t=3718 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.05 P 1.27 B 15.59]
t=3719 A1 observe() -> ok [T 22.05 P 1.27 B 15.59]
t=3719 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.05 P 1.26 B 15.59]
t=3720 A0 advance_ticks(ticks=30) -> success [T 21.94 P 1.02 B 15.53]
t=3750 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.93 P 1.01 B 17.53]
t=3751 A1 observe() -> ok [T 21.93 P 1.01 B 17.53]
t=3751 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.93 P 1.00 B 17.53]
t=3752 A0 observe() -> ok [T 23.93 P 1.00 B 17.53]
t=3752 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.93 P 0.99 B 17.53]
t=3753 A1 observe() -> ok [T 23.93 P 0.99 B 17.53]
t=3753 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.92 P 0.99 B 17.53]
t=3754 A0 advance_ticks(ticks=160) -> success [T 23.32 P 0.00 B 17.25]
t=3914 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.32 P 0.00 B 17.25]
t=3915 A0 advance_ticks(ticks=15) -> success [T 23.26 P 0.00 B 17.22]
t=3930 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.26 P 0.00 B 17.22]
t=3931 A1 observe() -> ok [T 23.26 P 0.00 B 17.22]
t=3931 A0 advance_ticks(ticks=100) -> pending [T 22.88 P 0.00 B 17.05]
t=4031 A0 observe() -> ok [T 22.88 P 0.00 B 17.05]
t=4031 A0 wait_for(max_ticks=200) -> success [T 22.66 P 0.00 B 16.95]
t=4091 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.66 P 0.00 B 16.94]
t=4092 A0 wait_for(max_ticks=100) -> pending [T 22.28 P 0.00 B 16.77]
t=4192 A0 wait_for(max_ticks=30) -> success [T 22.21 P 0.00 B 16.74]
t=4211 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.21 P 0.00 B 16.74]
t=4212 A1 observe() -> ok [T 24.21 P 0.00 B 16.74]
t=4212 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.20 P 0.00 B 16.74]
t=4213 A1 wait_for(max_ticks=30) -> success [T 24.15 P 0.00 B 16.71]
t=4228 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.14 P 0.00 B 16.71]
t=4229 A0 observe() -> ok [T 24.14 P 0.00 B 16.71]
t=4229 A1 wait_for(max_ticks=400) -> success [T 23.13 P 0.00 B 16.24]
t=4498 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.13 P 0.00 B 16.24]
t=4499 A1 wait_for(max_ticks=100) -> pending [T 22.75 P 0.00 B 16.07]
t=4599 A1 wait_for(max_ticks=30) -> success [T 22.69 P 0.00 B 16.04]
t=4617 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.68 P 0.00 B 16.04]
t=4618 A0 observe() -> ok [T 25.68 P 0.00 B 16.04]
t=4618 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.68 P 0.00 B 16.04]
t=4619 A1 observe() -> ok [T 25.68 P 0.00 B 16.04]
t=4619 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.68 P 0.00 B 16.03]
t=4620 A1 wait_for(max_ticks=400) -> finished [T 24.71 P 0.00 B 15.59]
