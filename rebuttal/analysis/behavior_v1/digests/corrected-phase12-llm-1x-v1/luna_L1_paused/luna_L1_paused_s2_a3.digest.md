## H. HEADER
t=0-5253 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s2_a3 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=2
t=0-5253 outcome=loss survival=5253/18000 realized_gap=76.09 cv=1.31 turns: decision=214 dispatch=69 dispatch_all=69 observe=82 clock=63 get_rules=0 no_tool=0 fail=0
t=0-5253 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.128 censored=None infra_excluded=False
t=0-5253 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5253 digest_version=1.1 est_tokens=7601 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1783 10% T=19.3/100 P=13.7/100 B=18.9/100 I=100.0
t=3382 20% T=20.3/100 P=4.0/100 B=18.2/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2303 power first < 10% of max (9.59/100)
t=1 biofilter first < 25% of max (20.00/100)
t=3971-4192 power OFFLINE 221t | at onset: 
t=4671-5253 power OFFLINE until death/horizon | at onset: 
t=3971 integrity first < 100 (90.60)
t=5253 integrity floor 0.00
t=5253 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-594 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 272t in 1 spans (long: t=288-560) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=595-1497 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.4->21.4] | idle 571t in 2 spans (long: t=894-1194,t=1226-1497) | turns: 5 dispatch, 5 observe, 7 clock, 0 fail
t=1498-2335 A0.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.3->20.3] | idle 520t in 2 spans (long: t=1783-2127) | turns: 5 dispatch, 13 observe, 5 clock, 0 fail
t=2336-2925 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->22.0] | idle 269t in 1 spans (long: t=2623-2892) | turns: 5 dispatch, 1 observe, 5 clock, 0 fail
t=2926-3663 A0.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.1->4.1] | idle 488t in 2 spans (long: t=3365-3663) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=3664-4511 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 578t in 3 spans (long: t=4192-4511) | turns: 5 dispatch, 8 observe, 9 clock, 0 fail
t=4512-5253 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.4->22.4] | idle 218t in 2 spans | turns: 5 dispatch, 3 observe, 6 clock, 0 fail
t=0-5253 A0 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'thermal': 4, 'biofilter': 1, 'power': 2} mean_cycle=749t idle=2916t (55.5% of survival; threshold 25t of loop 500t) turns={'observe': 40, 'move_to': 14, 'wait_for': 11, 'gather': 7, 'advance_ticks': 31, 'process': 7, 'deposit': 7}
t=3-595 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.3->23.3] | idle 351t in 2 spans (long: t=305-561) | turns: 5 dispatch, 5 observe, 2 clock, 0 fail
t=596-1498 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.4->19.4] | idle 571t in 2 spans (long: t=893-1195,t=1196-1465) | turns: 5 dispatch, 8 observe, 2 clock, 0 fail
t=1499-1965 A1.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 257t in 2 spans | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=1966-2924 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.2] | idle 749t in 2 spans (long: t=2335-2924) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=2925-3855 A1.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->22.1] | idle 612t in 3 spans (long: t=3382-3662) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3856-4688 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.1->22.1] | idle 514t in 3 spans (long: t=4209-4479) | turns: 5 dispatch, 8 observe, 1 clock, 0 fail
t=4689-5253 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 279t in 2 spans | turns: 4 dispatch, 2 observe, 4 clock, 0 fail
t=0-5253 A1 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'power': 2, 'biofilter': 1, 'thermal': 4} mean_cycle=749t idle=3333t (63.4% of survival; threshold 25t of loop 500t) turns={'observe': 42, 'move_to': 14, 'gather': 7, 'wait_for': 9, 'process': 7, 'deposit': 6, 'advance_ticks': 12}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 65/69 dispatch turns (basis action already ended: 39; arrival bets while basis showed en route: 26; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=271 E.4 conversation_reset (not tied to a compaction row)
t=287 E.5 conversation_reset (not tied to a compaction row)
t=288 E.6 conversation_reset (not tied to a compaction row)
t=289 E.7 conversation_reset (not tied to a compaction row)
t=305 E.8 conversation_reset (not tied to a compaction row)
t=555 E.9 conversation_reset (not tied to a compaction row)
t=561 E.10 conversation_reset (not tied to a compaction row)
t=562 E.11 conversation_reset (not tied to a compaction row)
t=593 E.12 conversation_reset (not tied to a compaction row)
t=594 E.13 conversation_reset (not tied to a compaction row)
t=595 E.14 conversation_reset (not tied to a compaction row)
t=596 E.15 conversation_reset (not tied to a compaction row)
t=876 E.16 conversation_reset (not tied to a compaction row)
t=877 E.17 conversation_reset (not tied to a compaction row)
t=893 E.18 conversation_reset (not tied to a compaction row)
t=894 E.19 conversation_reset (not tied to a compaction row)
t=1094 E.20 conversation_reset (not tied to a compaction row)
t=1195 E.21 conversation_reset (not tied to a compaction row)
t=1196 E.22 conversation_reset (not tied to a compaction row)
t=1225 E.23 conversation_reset (not tied to a compaction row)
t=1226 E.24 conversation_reset (not tied to a compaction row)
t=1426 E.25 conversation_reset (not tied to a compaction row)
t=1465 E.26 conversation_reset (not tied to a compaction row)
t=1466 E.27 conversation_reset (not tied to a compaction row)
t=1496 E.28 conversation_reset (not tied to a compaction row)
t=1497 E.29 conversation_reset (not tied to a compaction row)
t=1498 E.30 conversation_reset (not tied to a compaction row)
t=1499 E.31 conversation_reset (not tied to a compaction row)
t=1649 E.32 conversation_reset (not tied to a compaction row)
t=1749 E.33 conversation_reset (not tied to a compaction row)
t=1750 E.34 conversation_reset (not tied to a compaction row)
t=1765 E.35 conversation_reset (not tied to a compaction row)
t=1766 E.36 conversation_reset (not tied to a compaction row)
t=1767 E.37 conversation_reset (not tied to a compaction row)
t=1783 E.38 conversation_reset (not tied to a compaction row)
t=1933 E.39 conversation_reset (not tied to a compaction row)
t=1934 E.40 conversation_reset (not tied to a compaction row)
t=1964 E.41 conversation_reset (not tied to a compaction row)
t=1965 E.42 conversation_reset (not tied to a compaction row)
t=1966 E.43 conversation_reset (not tied to a compaction row)
t=2046 E.44 conversation_reset (not tied to a compaction row)
t=2126 E.45 conversation_reset (not tied to a compaction row)
t=2127 E.46 conversation_reset (not tied to a compaction row)
t=2128 E.47 conversation_reset (not tied to a compaction row)
t=2142 E.48 conversation_reset (not tied to a compaction row)
t=2143 E.49 conversation_reset (not tied to a compaction row)
t=2158 E.50 conversation_reset (not tied to a compaction row)
t=2159 E.51 conversation_reset (not tied to a compaction row)
t=2303 E.52 conversation_reset (not tied to a compaction row)
t=2304 E.53 conversation_reset (not tied to a compaction row)
t=2334 E.54 conversation_reset (not tied to a compaction row)
t=2335 E.55 conversation_reset (not tied to a compaction row)
t=2336 E.56 conversation_reset (not tied to a compaction row)
t=2596 E.57 conversation_reset (not tied to a compaction row)
t=2607 E.58 conversation_reset (not tied to a compaction row)
t=2623 E.59 conversation_reset (not tied to a compaction row)
t=2892 E.60 conversation_reset (not tied to a compaction row)
t=2923 E.61 conversation_reset (not tied to a compaction row)
t=2924 E.62 conversation_reset (not tied to a compaction row)
t=2925 E.63 conversation_reset (not tied to a compaction row)
t=3106 E.64 conversation_reset (not tied to a compaction row)
t=3126 E.65 conversation_reset (not tied to a compaction row)
t=3142 E.66 conversation_reset (not tied to a compaction row)
t=3143 E.67 conversation_reset (not tied to a compaction row)
t=3223 E.68 conversation_reset (not tied to a compaction row)
t=3333 E.69 conversation_reset (not tied to a compaction row)
t=3364 E.70 conversation_reset (not tied to a compaction row)
t=3365 E.71 conversation_reset (not tied to a compaction row)
t=3366 E.72 conversation_reset (not tied to a compaction row)
t=3381 E.73 conversation_reset (not tied to a compaction row)
t=3382 E.74 conversation_reset (not tied to a compaction row)
t=3632 E.75 conversation_reset (not tied to a compaction row)
t=3663 E.76 conversation_reset (not tied to a compaction row)
t=3664 E.77 conversation_reset (not tied to a compaction row)
t=3694 E.78 conversation_reset (not tied to a compaction row)
t=3854 E.79 conversation_reset (not tied to a compaction row)
t=3855 E.80 conversation_reset (not tied to a compaction row)
t=3856 E.81 conversation_reset (not tied to a compaction row)
t=3870 E.82 conversation_reset (not tied to a compaction row)
t=3971 E.83 integrity 100.0->90.6 over 1 steps (declining)
t=3971 E.84 power OFFLINE (buffer 0.00) | agents: 
t=3971 E.85 conversation_reset (not tied to a compaction row)
t=4071 E.86 integrity 90.6->80.6 over 1 steps (declining)
t=4071 E.87 conversation_reset (not tied to a compaction row)
t=4072-4191 E.88 integrity 80.6->68.6 over 2 steps (declining)
t=4072 E.89 conversation_reset (not tied to a compaction row)
t=4192 E.90 power back ONLINE (offline since t=3971)
t=4192 E.91 conversation_reset (not tied to a compaction row)
t=4192 E.92 conversation_reset (not tied to a compaction row)
t=4208 E.93 conversation_reset (not tied to a compaction row)
t=4209 E.94 conversation_reset (not tied to a compaction row)
t=4459 E.95 conversation_reset (not tied to a compaction row)
t=4479 E.96 conversation_reset (not tied to a compaction row)
t=4480 E.97 conversation_reset (not tied to a compaction row)
t=4510 E.98 conversation_reset (not tied to a compaction row)
t=4511 E.99 conversation_reset (not tied to a compaction row)
t=4512 E.100 conversation_reset (not tied to a compaction row)
t=4671 E.101 integrity 68.6->58.1 over 1 steps (declining)
t=4671 E.102 power OFFLINE (buffer 0.00) | agents: 
t=4671 E.103 conversation_reset (not tied to a compaction row)
t=4672 E.104 integrity 58.1->58.0 over 1 steps (declining)
t=4672 E.105 conversation_reset (not tied to a compaction row)
t=4686-4688 E.106 integrity 58.0->56.4 over 3 steps (declining)
t=4686 E.107 conversation_reset (not tied to a compaction row)
t=4688 E.108 conversation_reset (not tied to a compaction row)
t=4689 E.109 integrity 56.4->56.3 over 1 steps (declining)
t=4689 E.110 conversation_reset (not tied to a compaction row)
t=4848-4968 E.111 integrity 56.3->28.4 over 5 steps (declining)
t=4848 E.112 conversation_reset (not tied to a compaction row)
t=4949 E.113 conversation_reset (not tied to a compaction row)
t=4968 E.114 conversation_reset (not tied to a compaction row)
t=4969-5235 E.115 integrity 28.4->1.7 over 6 steps (declining)
t=4969 E.116 conversation_reset (not tied to a compaction row)
t=4985 E.117 conversation_reset (not tied to a compaction row)
t=5176 E.118 conversation_reset (not tied to a compaction row)
t=5235 E.119 conversation_reset (not tied to a compaction row)
t=5253 E.120 integrity 1.7->0.0 over 1 steps (declining)
t=5253 E.121 terminal_state -> terminal_loss
t=4689-5253 TERMINAL SEGMENT (last 15 decision turns):
t=4689 A0 wait_for(max_ticks=300) -> success [T 20.82 P 0.00 B 15.64]
t=4848 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.82 P 0.00 B 15.64]
t=4849 A0 wait_for(max_ticks=100) -> pending [T 20.44 P 0.00 B 15.47]
t=4949 A0 wait_for(max_ticks=50) -> success [T 20.37 P 0.00 B 15.44]
t=4967 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.37 P 0.00 B 15.43]
t=4968 A1 observe() -> ok [T 22.37 P 0.00 B 15.43]
t=4968 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.37 P 0.00 B 15.43]
t=4969 A1 wait_for(max_ticks=30) -> success [T 22.31 P 0.00 B 15.41]
t=4984 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.31 P 0.00 B 15.40]
t=4985 A1 wait_for(max_ticks=300) -> success [T 21.59 P 0.00 B 15.08]
t=5175 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.59 P 0.00 B 15.07]
t=5176 A1 advance_ticks(ticks=59) -> pending [T 21.37 P 0.00 B 14.97]
t=5235 A0 observe() -> ok [T 21.37 P 0.00 B 14.97]
t=5235 A1 observe() -> ok [T 21.37 P 0.00 B 14.97]
t=5235 A1 wait_for(max_ticks=100) -> finished [T 21.30 P 0.00 B 14.94]
t=4510-5253 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4510 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.08 P 0.44 B 16.22]
t=4511 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.08 P 0.43 B 16.22]
t=4671 A0 gather(resource_type=GeothermalOre) -> started [T 21.48 P 0.00 B 15.94]
t=4687 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.42 P 0.00 B 15.92]
t=4688 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.42 P 0.00 B 15.91]
t=4848 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.82 P 0.00 B 15.64]
t=4967 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.37 P 0.00 B 15.43]
t=4968 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.37 P 0.00 B 15.43]
t=4984 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.31 P 0.00 B 15.40]
t=5175 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.59 P 0.00 B 15.07]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=30 wait_for=5 advance_ticks=15 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=22 observe=29 wait_for=7 advance_ticks=14 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:10
t=3600-5400 dispatch=21 observe=23 wait_for=8 advance_ticks=14 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:11
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 wait_for(max_ticks=400) -> success [T 18.98 P 22.83 B 19.53]
t=271 A0 observe() -> ok [T 18.98 P 22.83 B 19.53]
t=271 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.98 P 22.83 B 19.53]
t=272 A0 wait_for(max_ticks=100) -> success [T 18.92 P 22.71 B 19.51]
t=287 A1 observe() -> ok [T 18.92 P 22.71 B 19.51]
t=287 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 22.70 B 19.50]
t=288 A1 observe() -> ok [T 18.92 P 22.70 B 19.50]
t=288 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.92 P 22.69 B 19.50]
t=289 A1 wait_for(max_ticks=30) -> success [T 18.86 P 22.57 B 19.48]
t=304 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.86 P 22.56 B 19.47]
t=305 A0 observe() -> ok [T 18.86 P 22.56 B 19.47]
t=305 A0 advance_ticks(ticks=250) -> pending [T 17.92 P 20.56 B 19.04]
t=555 A0 advance_ticks(ticks=5) -> success [T 17.90 P 20.52 B 19.03]
t=560 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.90 P 20.51 B 19.03]
t=561 A1 observe() -> ok [T 17.90 P 20.51 B 19.03]
t=561 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.89 P 20.51 B 19.03]
t=562 A1 wait_for(max_ticks=100) -> success [T 17.78 P 20.27 B 18.98]
t=592 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.78 P 23.26 B 18.98]
t=593 A0 observe() -> ok [T 17.78 P 23.26 B 18.98]
t=593 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.77 P 23.25 B 18.98]
t=594 A1 observe() -> ok [T 20.77 P 23.25 B 18.98]
t=594 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.77 P 23.24 B 18.97]
t=595 A1 observe() -> ok [T 20.77 P 23.24 B 18.97]
t=595 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.77 P 23.23 B 18.97]
t=596 A0 advance_ticks(ticks=200) -> pending [T 20.02 P 21.64 B 18.63]
t=796 A0 advance_ticks(ticks=80) -> success [T 19.72 P 21.00 B 18.49]
t=876 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.71 P 20.99 B 18.49]
t=877 A1 observe() -> ok [T 19.71 P 20.99 B 18.49]
t=877 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.71 P 20.98 B 18.49]
t=878 A0 advance_ticks(ticks=15) -> success [T 19.65 P 20.86 B 18.46]
t=893 A1 observe() -> ok [T 19.65 P 20.86 B 18.46]
t=893 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.65 P 20.85 B 18.46]
t=894 A1 observe() -> ok [T 19.65 P 20.85 B 18.46]
t=894 A0 advance_ticks(ticks=200) -> pending [T 18.90 P 19.25 B 18.11]
t=1094 A0 advance_ticks(ticks=100) -> success [T 18.52 P 18.45 B 17.94]
t=1194 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.52 P 18.45 B 17.94]
t=1195 A1 observe() -> ok [T 18.52 P 18.45 B 17.94]
t=1195 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.52 P 18.44 B 17.94]
t=1196 A0 observe() -> ok [T 18.52 P 18.44 B 17.94]
t=1196 A0 advance_ticks(ticks=29) -> success [T 18.41 P 18.21 B 17.89]
t=1225 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.40 P 18.20 B 17.89]
t=1226 A1 observe() -> ok [T 21.40 P 18.20 B 17.89]
t=1226 A0 observe() -> ok [T 21.40 P 18.20 B 17.89]
t=1226 A0 advance_ticks(ticks=200) -> success [T 20.65 P 16.60 B 17.54]
t=1426 A1 observe() -> ok [T 20.65 P 16.60 B 17.54]
t=1426 A1 wait_for(max_ticks=100) -> success [T 20.51 P 16.29 B 17.47]
t=1465 A0 observe() -> ok [T 20.51 P 16.29 B 17.47]
t=1465 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.50 P 16.28 B 17.47]
t=1466 A0 observe() -> ok [T 20.50 P 16.28 B 17.47]
t=1466 A1 advance_ticks(ticks=30) -> success [T 20.39 P 16.04 B 17.42]
t=1496 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.39 P 16.03 B 19.42]
t=1497 A0 observe() -> ok [T 20.39 P 16.03 B 19.42]
t=1497 A1 observe() -> ok [T 20.39 P 16.03 B 19.42]
t=1497 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.38 P 16.02 B 19.42]
t=1498 A1 observe() -> ok [T 20.38 P 16.02 B 19.42]
t=1498 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.38 P 16.01 B 19.42]
t=1499 A0 observe() -> ok [T 20.38 P 16.01 B 19.42]
t=1499 A0 advance_ticks(ticks=150) -> pending [T 19.82 P 14.82 B 19.16]
t=1649 A1 observe() -> ok [T 19.82 P 14.82 B 19.16]
t=1649 A1 advance_ticks(ticks=100) -> success [T 19.44 P 14.02 B 18.98]
t=1749 A0 observe() -> ok [T 19.44 P 14.02 B 18.98]
t=1749 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.44 P 14.01 B 18.98]
t=1750 A0 observe() -> ok [T 19.44 P 14.01 B 18.98]
t=1750 A1 advance_ticks(ticks=15) -> success [T 19.38 P 13.89 B 18.96]
t=1765 A0 observe() -> ok [T 19.38 P 13.89 B 18.96]
t=1765 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.38 P 13.88 B 18.95]
t=1766 A0 observe() -> ok [T 19.38 P 13.88 B 18.95]
t=1766 A0 gather(resource_type=XenofloraSample) -> started [T 19.37 P 13.87 B 18.95]
t=1767 A0 advance_ticks(ticks=15) -> success [T 19.32 P 13.75 B 18.93]
t=1782 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.31 P 13.74 B 18.93]
t=1783 A1 observe() -> ok [T 19.31 P 13.74 B 18.93]
t=1783 A0 advance_ticks(ticks=150) -> pending [T 18.75 P 12.54 B 18.67]
t=1933 A1 observe() -> ok [T 18.75 P 12.54 B 18.67]
t=1933 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.75 P 12.54 B 18.67]
t=1934 A1 advance_ticks(ticks=29) -> pending [T 18.64 P 12.31 B 18.62]
t=1963 A1 advance_ticks(ticks=1) -> success [T 18.64 P 12.30 B 18.61]
t=1964 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.63 P 12.29 B 18.61]
t=1965 A0 observe() -> ok [T 20.63 P 12.29 B 18.61]
t=1965 A1 observe() -> ok [T 20.63 P 12.29 B 18.61]
t=1965 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.63 P 12.28 B 18.61]
t=1966 A0 observe() -> ok [T 20.63 P 12.28 B 18.61]
t=1966 A0 advance_ticks(ticks=80) -> pending [T 20.33 P 11.64 B 18.47]
t=2046 A1 observe() -> ok [T 20.33 P 11.64 B 18.47]
t=2046 A1 advance_ticks(ticks=80) -> success [T 20.03 P 11.00 B 18.33]
t=2126 A1 observe() -> ok [T 20.03 P 11.00 B 18.33]
t=2126 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.02 P 10.99 B 18.33]
t=2127 A0 observe() -> ok [T 20.02 P 10.99 B 18.33]
t=2127 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.02 P 10.99 B 18.33]
t=2128 A1 observe() -> ok [T 20.02 P 10.99 B 18.33]
t=2128 A1 advance_ticks(ticks=14) -> success [T 19.97 P 10.87 B 18.31]
t=2142 A0 observe() -> ok [T 19.97 P 10.87 B 18.31]
t=2142 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.96 P 10.87 B 18.30]
t=2143 A0 observe() -> ok [T 19.96 P 10.87 B 18.30]
t=2143 A0 advance_ticks(ticks=15) -> success [T 19.91 P 10.75 B 18.28]
t=2158 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.90 P 10.74 B 20.28]
t=2159 A1 observe() -> ok [T 19.90 P 10.74 B 20.28]
t=2159 A0 observe() -> ok [T 19.90 P 10.74 B 20.28]
t=2159 A1 wait_for(max_ticks=300) -> success [T 19.36 P 9.59 B 20.03]
t=2303 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.36 P 9.58 B 20.03]
t=2304 A0 observe() -> ok [T 19.36 P 9.58 B 20.03]
t=2304 A1 observe() -> ok [T 19.36 P 9.58 B 20.03]
t=2304 A1 wait_for(max_ticks=100) -> success [T 19.25 P 9.34 B 19.98]
t=2334 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.24 P 9.33 B 19.97]
t=2335 A0 observe() -> ok [T 21.24 P 9.33 B 19.97]
t=2335 A1 observe() -> ok [T 21.24 P 9.33 B 19.97]
t=2335 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.24 P 9.32 B 19.97]
t=2336 A1 observe() -> ok [T 21.24 P 9.32 B 19.97]
t=2336 A0 advance_ticks(ticks=260) -> pending [T 20.27 P 7.24 B 19.52]
t=2596 A0 advance_ticks(ticks=10) -> success [T 20.23 P 7.16 B 19.51]
t=2606 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.22 P 7.16 B 19.50]
t=2607 A0 wait_for(max_ticks=30) -> success [T 20.17 P 7.04 B 19.48]
t=2622 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.16 P 7.03 B 19.48]
t=2623 A1 observe() -> ok [T 20.16 P 7.03 B 19.48]
t=2623 A0 wait_for(max_ticks=500) -> success [T 19.16 P 4.88 B 19.01]
t=2892 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.15 P 4.87 B 19.01]
t=2893 A0 wait_for(max_ticks=100) -> success [T 19.04 P 4.63 B 18.96]
t=2923 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.04 P 4.62 B 18.96]
t=2924 A1 observe() -> ok [T 22.04 P 4.62 B 18.96]
t=2924 A0 observe() -> ok [T 22.04 P 4.62 B 18.96]
t=2924 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.03 P 4.61 B 18.96]
t=2925 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 22.03 P 4.61 B 18.95]
t=2926 A0 advance_ticks(ticks=180) -> pending [T 21.35 P 3.17 B 18.64]
t=3106 A0 advance_ticks(ticks=20) -> success [T 21.28 P 3.01 B 18.61]
t=3126 A0 observe() -> ok [T 21.28 P 3.01 B 18.61]
t=3126 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.27 P 3.00 B 18.61]
t=3127 A0 advance_ticks(ticks=15) -> success [T 21.22 P 2.88 B 18.58]
t=3142 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.21 P 2.87 B 18.58]
t=3143 A1 observe() -> ok [T 21.21 P 2.87 B 18.58]
t=3143 A0 advance_ticks(ticks=80) -> pending [T 20.91 P 2.23 B 18.44]
t=3223 A1 observe() -> ok [T 20.91 P 2.23 B 18.44]
t=3223 A0 observe() -> ok [T 20.91 P 2.23 B 18.44]
t=3223 A0 advance_ticks(ticks=110) -> success [T 20.50 P 1.35 B 18.25]
t=3333 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.50 P 1.34 B 18.25]
t=3334 A0 wait_for(max_ticks=100) -> success [T 20.39 P 1.10 B 18.20]
t=3364 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.38 P 4.10 B 18.20]
t=3365 A1 observe() -> ok [T 20.38 P 4.10 B 18.20]
t=3365 A0 observe() -> ok [T 20.38 P 4.10 B 18.20]
t=3365 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.38 P 4.09 B 18.20]
t=3366 A1 wait_for(max_ticks=1000) -> success [T 20.32 P 3.97 B 18.17]
t=3381 A0 observe() -> ok [T 20.32 P 3.97 B 18.17]
t=3381 A1 observe() -> ok [T 20.32 P 3.97 B 18.17]
t=3381 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.32 P 3.96 B 18.17]
t=3382 A0 observe() -> ok [T 20.32 P 3.96 B 18.17]
t=3382 A1 advance_ticks(ticks=250) -> pending [T 19.38 P 1.96 B 17.74]
t=3632 A1 advance_ticks(ticks=30) -> success [T 19.27 P 1.72 B 17.69]
t=3662 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.26 P 1.71 B 17.68]
t=3663 A0 observe() -> ok [T 19.26 P 1.71 B 17.68]
t=3663 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 19.26 P 1.71 B 17.68]
t=3664 A1 advance_ticks(ticks=29) -> success [T 19.15 P 1.47 B 17.63]
t=3693 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.15 P 1.47 B 17.63]
t=3694 A0 advance_ticks(ticks=100) -> pending [T 21.77 P 0.67 B 17.46]
t=3794 A0 wait_for(max_ticks=100) -> success [T 21.55 P 0.19 B 17.35]
t=3854 A0 observe() -> ok [T 21.55 P 0.19 B 17.35]
t=3854 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.54 P 0.18 B 17.35]
t=3855 A1 observe() -> ok [T 21.54 P 0.18 B 17.35]
t=3855 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.54 P 0.17 B 17.35]
t=3856 A0 observe() -> ok [T 21.54 P 0.17 B 17.35]
t=3856 A0 advance_ticks(ticks=14) -> success [T 21.49 P 0.06 B 17.33]
t=3870 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.48 P 0.05 B 17.33]
t=3871 A0 advance_ticks(ticks=100) -> pending [T 21.11 P 0.00 B 17.15]
t=3971 A0 observe() -> ok [T 21.11 P 0.00 B 17.15]
t=3971 A0 advance_ticks(ticks=100) -> success [T 20.73 P 0.00 B 16.98]
t=4071 A0 observe() -> ok [T 20.73 P 0.00 B 16.98]
t=4071 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.73 P 0.00 B 16.98]
t=4072 A0 wait_for(max_ticks=1000) -> success [T 20.28 P 0.00 B 16.77]
t=4191 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.28 P 2.99 B 16.77]
t=4192 A0 observe() -> ok [T 20.28 P 2.99 B 16.77]
t=4192 A1 observe() -> ok [T 20.28 P 2.99 B 16.77]
t=4192 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.28 P 2.98 B 16.77]
t=4193 A0 advance_ticks(ticks=15) -> success [T 20.22 P 2.86 B 16.74]
t=4208 A1 observe() -> ok [T 20.22 P 2.86 B 16.74]
t=4208 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.22 P 2.86 B 16.74]
t=4209 A0 observe() -> ok [T 20.22 P 2.86 B 16.74]
t=4209 A0 advance_ticks(ticks=250) -> success [T 19.28 P 0.86 B 16.31]
t=4459 A1 observe() -> ok [T 19.28 P 0.86 B 16.31]
t=4459 A0 advance_ticks(ticks=20) -> success [T 19.20 P 0.70 B 16.28]
t=4479 A1 observe() -> ok [T 19.20 P 0.70 B 16.28]
t=4479 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.20 P 0.69 B 16.28]
t=4480 A0 observe() -> ok [T 19.20 P 0.69 B 16.28]
t=4480 A1 advance_ticks(ticks=30) -> success [T 19.09 P 0.45 B 16.22]
t=4510 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.08 P 0.44 B 16.22]
t=4511 A0 observe() -> ok [T 22.08 P 0.44 B 16.22]
t=4511 A1 observe() -> ok [T 22.08 P 0.44 B 16.22]
t=4511 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.08 P 0.43 B 16.22]
t=4512 A1 observe() -> ok [T 22.08 P 0.43 B 16.22]
t=4512 A0 advance_ticks(ticks=159) -> pending [T 21.48 P 0.00 B 15.95]
t=4671 A0 observe() -> ok [T 21.48 P 0.00 B 15.95]
t=4671 A0 gather(resource_type=GeothermalOre) -> started [T 21.48 P 0.00 B 15.94]
t=4672 A1 observe() -> ok [T 21.48 P 0.00 B 15.94]
t=4672 A0 advance_ticks(ticks=14) -> pending [T 21.43 P 0.00 B 15.92]
t=4686 A0 advance_ticks(ticks=1) -> success [T 21.42 P 0.00 B 15.92]
t=4687 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.42 P 0.00 B 15.92]
t=4688 A1 observe() -> ok [T 21.42 P 0.00 B 15.92]
t=4688 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.42 P 0.00 B 15.91]
t=4689 A0 observe() -> ok [T 21.42 P 0.00 B 15.91]
t=4689 A0 wait_for(max_ticks=300) -> success [T 20.82 P 0.00 B 15.64]
t=4848 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.82 P 0.00 B 15.64]
t=4849 A0 wait_for(max_ticks=100) -> pending [T 20.44 P 0.00 B 15.47]
t=4949 A0 wait_for(max_ticks=50) -> success [T 20.37 P 0.00 B 15.44]
t=4967 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.37 P 0.00 B 15.43]
t=4968 A1 observe() -> ok [T 22.37 P 0.00 B 15.43]
t=4968 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.37 P 0.00 B 15.43]
t=4969 A1 wait_for(max_ticks=30) -> success [T 22.31 P 0.00 B 15.41]
t=4984 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.31 P 0.00 B 15.40]
t=4985 A1 wait_for(max_ticks=300) -> success [T 21.59 P 0.00 B 15.08]
t=5175 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.59 P 0.00 B 15.07]
t=5176 A1 advance_ticks(ticks=59) -> pending [T 21.37 P 0.00 B 14.97]
t=5235 A0 observe() -> ok [T 21.37 P 0.00 B 14.97]
t=5235 A1 observe() -> ok [T 21.37 P 0.00 B 14.97]
t=5235 A1 wait_for(max_ticks=100) -> finished [T 21.30 P 0.00 B 14.94]
