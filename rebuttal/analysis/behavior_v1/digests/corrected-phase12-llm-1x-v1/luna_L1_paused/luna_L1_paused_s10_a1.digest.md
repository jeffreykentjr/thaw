## H. HEADER
t=0-6003 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s10_a1 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=10
t=0-6003 outcome=loss survival=6003/18000 realized_gap=73.05 cv=1.32 turns: decision=252 dispatch=83 dispatch_all=83 observe=96 clock=73 get_rules=0 no_tool=0 fail=0
t=0-6003 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=3.684 censored=None infra_excluded=False
t=0-6003 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-6003 digest_version=1.1 est_tokens=8761 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1760 10% T=21.4/100 P=13.9/100 B=19.0/100 I=100.0
t=3507 20% T=19.8/100 P=3.0/100 B=20.0/100 I=100.0
t=5395 30% T=18.8/100 P=0.7/100 B=16.7/100 I=52.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2334 power first < 10% of max (9.34/100)
t=1 biofilter first < 25% of max (20.00/100)
t=4271-4272 power OFFLINE 1t | at onset: 
t=4867-5108 power OFFLINE 241t | at onset: 
t=5664-6003 power OFFLINE until death/horizon | at onset: 
t=4271 integrity first < 100 (98.10)
t=6003 integrity floor 0.00
t=6003 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-592 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.8->20.8] | idle 269t in 1 spans (long: t=291-560) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=593-1154 A0.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.4->21.4] | idle 352t in 2 spans | turns: 5 dispatch, 4 observe, 9 clock, 0 fail
t=1155-2062 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 589t in 2 spans (long: t=1441-1711,t=1743-2062) | turns: 5 dispatch, 10 observe, 9 clock, 0 fail
t=2063-2653 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.4->21.4] | idle 269t in 1 spans (long: t=2352-2621) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=2654-3298 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->20.6] | idle 313t in 1 spans (long: t=2953-3266) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=3299-4273 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->20.9] | idle 656t in 3 spans (long: t=3724-3993) | turns: 5 dispatch, 8 observe, 6 clock, 0 fail
t=4274-5108 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.3->20.3] | idle 486t in 4 spans (long: t=4598-4867) | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=5109-6003 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.3->20.3] | idle 327t in 2 spans (long: t=5395-5664) | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=0-6003 A0 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'?': 1, 'thermal': 6, 'biofilter': 1} mean_cycle=749t idle=3261t (54.3% of survival; threshold 25t of loop 500t) turns={'observe': 47, 'move_to': 16, 'advance_ticks': 32, 'gather': 8, 'wait_for': 17, 'process': 8, 'deposit': 8}
t=3-962 A1.C1 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.4->20.4] | idle 639t in 3 spans (long: t=290-561,t=562-870) | turns: 5 dispatch, 11 observe, 2 clock, 0 fail
t=963-1424 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.9->16.9] | idle 221t in 2 spans | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=1425-2063 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.4->20.4] | idle 319t in 2 spans (long: t=1760-2030) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=2064-2654 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->20.5] | idle 379t in 3 spans | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=2655-3299 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.9->4.9] | idle 404t in 3 spans (long: t=2954-3234) | turns: 5 dispatch, 6 observe, 2 clock, 0 fail
t=3300-3756 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 1.0->4.0] | idle 217t in 1 spans | turns: 5 dispatch, 3 observe, 2 clock, 0 fail
t=3757-4272 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 268t in 2 spans | turns: 5 dispatch, 1 observe, 3 clock, 0 fail
t=4273-5784 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 1241t in 3 spans (long: t=4481-4988,t=5108-5784) | turns: 5 dispatch, 8 observe, 5 clock, 0 fail
t=5785-6003 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | turns: 3 dispatch, 1 observe, 3 clock, 0 fail
t=0-6003 A1 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'biofilter': 2, 'power': 6, 'thermal': 1} mean_cycle=666t idle=3688t (61.4% of survival; threshold 25t of loop 500t) turns={'observe': 49, 'move_to': 18, 'gather': 9, 'process': 8, 'advance_ticks': 17, 'deposit': 8, 'wait_for': 7}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 80/83 dispatch turns (basis action already ended: 48; arrival bets while basis showed en route: 32; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=273 E.4 conversation_reset (not tied to a compaction row)
t=274 E.5 conversation_reset (not tied to a compaction row)
t=275 E.6 conversation_reset (not tied to a compaction row)
t=291 E.7 conversation_reset (not tied to a compaction row)
t=561 E.8 conversation_reset (not tied to a compaction row)
t=562 E.9 conversation_reset (not tied to a compaction row)
t=591 E.10 conversation_reset (not tied to a compaction row)
t=592 E.11 conversation_reset (not tied to a compaction row)
t=593 E.12 conversation_reset (not tied to a compaction row)
t=743 E.13 conversation_reset (not tied to a compaction row)
t=753 E.14 conversation_reset (not tied to a compaction row)
t=754 E.15 conversation_reset (not tied to a compaction row)
t=770 E.16 conversation_reset (not tied to a compaction row)
t=870 E.17 conversation_reset (not tied to a compaction row)
t=871 E.18 conversation_reset (not tied to a compaction row)
t=901 E.19 conversation_reset (not tied to a compaction row)
t=902 E.20 conversation_reset (not tied to a compaction row)
t=930 E.21 conversation_reset (not tied to a compaction row)
t=931 E.22 conversation_reset (not tied to a compaction row)
t=960 E.23 conversation_reset (not tied to a compaction row)
t=962 E.24 conversation_reset (not tied to a compaction row)
t=963 E.25 conversation_reset (not tied to a compaction row)
t=1063 E.26 conversation_reset (not tied to a compaction row)
t=1153 E.27 conversation_reset (not tied to a compaction row)
t=1154 E.28 conversation_reset (not tied to a compaction row)
t=1155 E.29 conversation_reset (not tied to a compaction row)
t=1171 E.30 conversation_reset (not tied to a compaction row)
t=1351 E.31 conversation_reset (not tied to a compaction row)
t=1361 E.32 conversation_reset (not tied to a compaction row)
t=1362 E.33 conversation_reset (not tied to a compaction row)
t=1392 E.34 conversation_reset (not tied to a compaction row)
t=1393 E.35 conversation_reset (not tied to a compaction row)
t=1413 E.36 conversation_reset (not tied to a compaction row)
t=1423 E.37 conversation_reset (not tied to a compaction row)
t=1424 E.38 conversation_reset (not tied to a compaction row)
t=1425 E.39 conversation_reset (not tied to a compaction row)
t=1440 E.40 conversation_reset (not tied to a compaction row)
t=1441 E.41 conversation_reset (not tied to a compaction row)
t=1701 E.42 conversation_reset (not tied to a compaction row)
t=1712 E.43 conversation_reset (not tied to a compaction row)
t=1743 E.44 conversation_reset (not tied to a compaction row)
t=1744 E.45 conversation_reset (not tied to a compaction row)
t=1759 E.46 conversation_reset (not tied to a compaction row)
t=1760 E.47 conversation_reset (not tied to a compaction row)
t=2010 E.48 conversation_reset (not tied to a compaction row)
t=2030 E.49 conversation_reset (not tied to a compaction row)
t=2031 E.50 conversation_reset (not tied to a compaction row)
t=2061 E.51 conversation_reset (not tied to a compaction row)
t=2062 E.52 conversation_reset (not tied to a compaction row)
t=2063 E.53 conversation_reset (not tied to a compaction row)
t=2064 E.54 conversation_reset (not tied to a compaction row)
t=2334 E.55 conversation_reset (not tied to a compaction row)
t=2335 E.56 conversation_reset (not tied to a compaction row)
t=2336 E.57 conversation_reset (not tied to a compaction row)
t=2352 E.58 conversation_reset (not tied to a compaction row)
t=2353 E.59 conversation_reset (not tied to a compaction row)
t=2513 E.60 conversation_reset (not tied to a compaction row)
t=2514 E.61 conversation_reset (not tied to a compaction row)
t=2545 E.62 conversation_reset (not tied to a compaction row)
t=2621 E.63 conversation_reset (not tied to a compaction row)
t=2652 E.64 conversation_reset (not tied to a compaction row)
t=2653 E.65 conversation_reset (not tied to a compaction row)
t=2654 E.66 conversation_reset (not tied to a compaction row)
t=2655 E.67 conversation_reset (not tied to a compaction row)
t=2835 E.68 conversation_reset (not tied to a compaction row)
t=2935 E.69 conversation_reset (not tied to a compaction row)
t=2935 E.70 conversation_reset (not tied to a compaction row)
t=2936 E.71 conversation_reset (not tied to a compaction row)
t=2937 E.72 conversation_reset (not tied to a compaction row)
t=2953 E.73 conversation_reset (not tied to a compaction row)
t=2954 E.74 conversation_reset (not tied to a compaction row)
t=3234 E.75 conversation_reset (not tied to a compaction row)
t=3265 E.76 conversation_reset (not tied to a compaction row)
t=3266 E.77 conversation_reset (not tied to a compaction row)
t=3297 E.78 conversation_reset (not tied to a compaction row)
t=3298 E.79 conversation_reset (not tied to a compaction row)
t=3299 E.80 conversation_reset (not tied to a compaction row)
t=3300 E.81 conversation_reset (not tied to a compaction row)
t=3490 E.82 conversation_reset (not tied to a compaction row)
t=3491 E.83 conversation_reset (not tied to a compaction row)
t=3507 E.84 conversation_reset (not tied to a compaction row)
t=3707 E.85 conversation_reset (not tied to a compaction row)
t=3723 E.86 conversation_reset (not tied to a compaction row)
t=3724 E.87 conversation_reset (not tied to a compaction row)
t=3755 E.88 conversation_reset (not tied to a compaction row)
t=3756 E.89 conversation_reset (not tied to a compaction row)
t=3757 E.90 conversation_reset (not tied to a compaction row)
t=3937 E.91 conversation_reset (not tied to a compaction row)
t=3994 E.92 conversation_reset (not tied to a compaction row)
t=4025 E.93 conversation_reset (not tied to a compaction row)
t=4026 E.94 conversation_reset (not tied to a compaction row)
t=4041 E.95 conversation_reset (not tied to a compaction row)
t=4042 E.96 conversation_reset (not tied to a compaction row)
t=4232 E.97 conversation_reset (not tied to a compaction row)
t=4233 E.98 conversation_reset (not tied to a compaction row)
t=4271 E.99 integrity 100.0->98.1 over 1 steps (declining)
t=4271 E.100 power OFFLINE (buffer 0.00) | agents: 
t=4272 E.101 power back ONLINE (offline since t=4271)
t=4272 E.102 conversation_reset (not tied to a compaction row)
t=4274 E.103 conversation_reset (not tied to a compaction row)
t=4464 E.104 conversation_reset (not tied to a compaction row)
t=4465 E.105 conversation_reset (not tied to a compaction row)
t=4480 E.106 conversation_reset (not tied to a compaction row)
t=4481 E.107 conversation_reset (not tied to a compaction row)
t=4581 E.108 conversation_reset (not tied to a compaction row)
t=4581 E.109 conversation_reset (not tied to a compaction row)
t=4597 E.110 conversation_reset (not tied to a compaction row)
t=4598 E.111 conversation_reset (not tied to a compaction row)
t=4867-4988 E.112 integrity 98.1->63.9 over 5 steps (declining)
t=4867 E.113 power OFFLINE (buffer 0.00) | agents: 
t=4868 E.114 conversation_reset (not tied to a compaction row)
t=4987 E.115 conversation_reset (not tied to a compaction row)
t=4988 E.116 conversation_reset (not tied to a compaction row)
t=4989-5107 E.117 integrity 63.9->52.0 over 3 steps (declining)
t=5089 E.118 conversation_reset (not tied to a compaction row)
t=5108 E.119 power back ONLINE (offline since t=4867)
t=5108 E.120 conversation_reset (not tied to a compaction row)
t=5109 E.121 conversation_reset (not tied to a compaction row)
t=5378 E.122 conversation_reset (not tied to a compaction row)
t=5379 E.123 conversation_reset (not tied to a compaction row)
t=5395 E.124 conversation_reset (not tied to a compaction row)
t=5664-5784 E.125 integrity 52.0->21.8 over 5 steps (declining)
t=5664 E.126 power OFFLINE (buffer 0.00) | agents: 
t=5664 E.127 conversation_reset (not tied to a compaction row)
t=5765 E.128 conversation_reset (not tied to a compaction row)
t=5784 E.129 conversation_reset (not tied to a compaction row)
t=5784 E.130 conversation_reset (not tied to a compaction row)
t=5785 E.131 integrity 21.8->21.7 over 1 steps (declining)
t=5785 E.132 conversation_reset (not tied to a compaction row)
t=5975-5976 E.133 integrity 21.7->2.6 over 2 steps (declining)
t=5975 E.134 conversation_reset (not tied to a compaction row)
t=5976 E.135 conversation_reset (not tied to a compaction row)
t=5991 E.136 integrity 2.6->1.1 over 1 steps (declining)
t=5991 E.137 conversation_reset (not tied to a compaction row)
t=5992 E.138 integrity 1.1->1.0 over 1 steps (declining)
t=5992 E.139 conversation_reset (not tied to a compaction row)
t=6003 E.140 integrity 1.0->0.0 over 1 steps (declining)
t=6003 E.141 terminal_state -> terminal_loss
t=5783-6003 TERMINAL SEGMENT (last 15 decision turns):
t=5783 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.31 P 0.00 B 16.03]
t=5784 A0 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5784 A1 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5784 A0 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5784 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.31 P 0.00 B 16.03]
t=5785 A0 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5785 A1 wait_for(max_ticks=300) -> success [T 19.59 P 0.00 B 15.70]
t=5975 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.59 P 0.00 B 15.70]
t=5976 A0 observe() -> ok [T 19.59 P 0.00 B 15.70]
t=5976 A1 observe() -> ok [T 19.59 P 0.00 B 15.70]
t=5976 A1 wait_for(max_ticks=30) -> success [T 19.53 P 0.00 B 15.67]
t=5991 A0 observe() -> ok [T 19.53 P 0.00 B 15.67]
t=5991 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.53 P 0.00 B 15.67]
t=5992 A0 observe() -> ok [T 19.53 P 0.00 B 15.67]
t=5992 A1 advance_ticks(ticks=190) -> finished [T 19.49 P 0.00 B 15.65]
t=4988-6003 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4988 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.29 P 0.00 B 17.40]
t=5107 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.85 P 2.99 B 17.19]
t=5108 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.84 P 2.98 B 17.19]
t=5378 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.83 P 0.83 B 16.73]
t=5394 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.77 P 0.70 B 16.70]
t=5664 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.76 P 0.00 B 16.23]
t=5783 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.31 P 0.00 B 16.03]
t=5784 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.31 P 0.00 B 16.03]
t=5975 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.59 P 0.00 B 15.70]
t=5991 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.53 P 0.00 B 15.67]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=28 observe=38 wait_for=6 advance_ticks=22 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:13
t=1800-3600 dispatch=26 observe=29 wait_for=1 advance_ticks=18 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:15
t=3600-5400 dispatch=24 observe=21 wait_for=13 advance_ticks=8 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:12
t=5400-7200 dispatch=5 observe=8 wait_for=4 advance_ticks=1 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:3
t=2935 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=260) -> pending [T 19.01 P 22.90 B 19.55]
t=263 A0 advance_ticks(ticks=10) -> success [T 18.98 P 22.82 B 19.53]
t=273 A0 observe() -> ok [T 18.98 P 22.82 B 19.53]
t=273 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.97 P 22.81 B 19.53]
t=274 A1 observe() -> ok [T 18.97 P 22.81 B 19.53]
t=274 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 18.97 P 22.80 B 19.53]
t=275 A0 advance_ticks(ticks=15) -> success [T 18.91 P 22.68 B 19.50]
t=290 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 22.67 B 19.50]
t=291 A0 wait_for(max_ticks=400) -> success [T 17.90 P 20.52 B 19.03]
t=560 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.90 P 20.51 B 19.03]
t=561 A1 observe() -> ok [T 17.90 P 20.51 B 19.03]
t=561 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.89 P 20.51 B 19.03]
t=562 A0 observe() -> ok [T 17.89 P 20.51 B 19.03]
t=562 A0 wait_for(max_ticks=100) -> success [T 17.78 P 20.27 B 18.98]
t=591 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.78 P 20.27 B 18.98]
t=592 A1 observe() -> ok [T 20.78 P 20.27 B 18.98]
t=592 A0 observe() -> ok [T 20.78 P 20.27 B 18.98]
t=592 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.78 P 20.26 B 18.98]
t=593 A1 observe() -> ok [T 20.78 P 20.26 B 18.98]
t=593 A0 advance_ticks(ticks=150) -> pending [T 20.21 P 19.06 B 18.72]
t=743 A0 wait_for(max_ticks=20) -> success [T 20.18 P 18.98 B 18.70]
t=753 A0 observe() -> ok [T 20.18 P 18.98 B 18.70]
t=753 A1 observe() -> ok [T 20.18 P 18.98 B 18.70]
t=753 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 20.17 P 18.97 B 18.70]
t=754 A0 wait_for(max_ticks=30) -> success [T 20.12 P 18.85 B 18.67]
t=769 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.11 P 18.84 B 18.67]
t=770 A1 observe() -> ok [T 20.11 P 18.84 B 18.67]
t=770 A0 advance_ticks(ticks=100) -> pending [T 19.74 P 18.04 B 18.50]
t=870 A1 observe() -> ok [T 19.74 P 18.04 B 18.50]
t=870 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.73 P 18.04 B 18.50]
t=871 A1 advance_ticks(ticks=29) -> pending [T 19.63 P 17.80 B 18.45]
t=900 A1 advance_ticks(ticks=1) -> success [T 19.62 P 17.80 B 18.45]
t=901 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.62 P 17.79 B 20.44]
t=902 A0 observe() -> ok [T 19.62 P 17.79 B 20.44]
t=902 A1 observe() -> ok [T 19.62 P 17.79 B 20.44]
t=902 A0 wait_for(max_ticks=100) -> success [T 19.51 P 17.56 B 20.40]
t=930 A1 observe() -> ok [T 19.51 P 17.56 B 20.40]
t=930 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.51 P 17.56 B 20.39]
t=931 A1 observe() -> ok [T 19.51 P 17.56 B 20.39]
t=931 A0 advance_ticks(ticks=29) -> pending [T 19.40 P 17.32 B 20.34]
t=960 A0 wait_for(max_ticks=10) -> success [T 19.40 P 17.32 B 20.34]
t=961 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.39 P 17.31 B 20.34]
t=962 A1 observe() -> ok [T 21.39 P 17.31 B 20.34]
t=962 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.39 P 17.30 B 20.34]
t=963 A0 observe() -> ok [T 21.39 P 17.30 B 20.34]
t=963 A0 advance_ticks(ticks=100) -> success [T 21.01 P 16.50 B 20.17]
t=1063 A1 observe() -> ok [T 21.01 P 16.50 B 20.17]
t=1063 A0 advance_ticks(ticks=90) -> success [T 20.68 P 15.78 B 20.01]
t=1153 A1 observe() -> ok [T 20.68 P 15.78 B 20.01]
t=1153 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.67 P 15.77 B 20.01]
t=1154 A0 observe() -> ok [T 20.67 P 15.77 B 20.01]
t=1154 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.67 P 15.77 B 20.01]
t=1155 A1 advance_ticks(ticks=15) -> success [T 20.61 P 15.65 B 19.98]
t=1170 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.61 P 15.64 B 19.98]
t=1171 A1 advance_ticks(ticks=180) -> pending [T 19.93 P 14.20 B 19.67]
t=1351 A0 observe() -> ok [T 19.93 P 14.20 B 19.67]
t=1351 A1 observe() -> ok [T 19.93 P 14.20 B 19.67]
t=1351 A0 advance_ticks(ticks=10) -> pending [T 19.90 P 14.12 B 19.65]
t=1361 A1 observe() -> ok [T 19.90 P 14.12 B 19.65]
t=1361 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.89 P 14.11 B 19.65]
t=1362 A0 observe() -> ok [T 19.89 P 14.11 B 19.65]
t=1362 A0 advance_ticks(ticks=30) -> pending [T 19.78 P 13.87 B 19.60]
t=1392 A1 observe() -> ok [T 19.78 P 13.87 B 19.60]
t=1392 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.78 P 16.86 B 19.60]
t=1393 A0 observe() -> ok [T 19.78 P 16.86 B 19.60]
t=1393 A0 advance_ticks(ticks=20) -> pending [T 19.70 P 16.70 B 19.56]
t=1413 A0 advance_ticks(ticks=10) -> pending [T 19.66 P 16.62 B 19.55]
t=1423 A0 observe() -> ok [T 19.66 P 16.62 B 19.55]
t=1423 A1 observe() -> ok [T 19.66 P 16.62 B 19.55]
t=1423 A0 gather(resource_type=GeothermalOre) -> started [T 19.66 P 16.61 B 19.54]
t=1424 A1 observe() -> ok [T 19.66 P 16.61 B 19.54]
t=1424 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.66 P 16.61 B 19.54]
t=1425 A0 observe() -> ok [T 19.66 P 16.61 B 19.54]
t=1425 A0 advance_ticks(ticks=15) -> success [T 19.60 P 16.49 B 19.52]
t=1440 A1 observe() -> ok [T 19.60 P 16.49 B 19.52]
t=1440 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.60 P 16.48 B 19.52]
t=1441 A1 observe() -> ok [T 19.60 P 16.48 B 19.52]
t=1441 A0 advance_ticks(ticks=260) -> pending [T 18.62 P 14.40 B 19.07]
t=1701 A0 advance_ticks(ticks=10) -> success [T 18.58 P 14.32 B 19.05]
t=1711 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.58 P 14.31 B 19.05]
t=1712 A0 advance_ticks(ticks=30) -> success [T 18.47 P 14.07 B 19.00]
t=1742 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.46 P 14.06 B 18.99]
t=1743 A1 observe() -> ok [T 21.46 P 14.06 B 18.99]
t=1743 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 21.46 P 14.06 B 18.99]
t=1744 A0 observe() -> ok [T 21.46 P 14.06 B 18.99]
t=1744 A0 advance_ticks(ticks=15) -> success [T 21.40 P 13.94 B 18.97]
t=1759 A1 observe() -> ok [T 21.40 P 13.94 B 18.97]
t=1759 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.40 P 13.93 B 18.97]
t=1760 A0 observe() -> ok [T 21.40 P 13.93 B 18.97]
t=1760 A1 advance_ticks(ticks=250) -> pending [T 20.46 P 11.93 B 18.53]
t=2010 A0 observe() -> ok [T 20.46 P 11.93 B 18.53]
t=2010 A1 advance_ticks(ticks=20) -> success [T 20.39 P 11.77 B 18.50]
t=2030 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.38 P 11.76 B 18.50]
t=2031 A0 observe() -> ok [T 20.38 P 11.76 B 18.50]
t=2031 A1 observe() -> ok [T 20.38 P 11.76 B 18.50]
t=2031 A1 advance_ticks(ticks=30) -> success [T 20.27 P 11.52 B 18.45]
t=2061 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.27 P 11.51 B 20.44]
t=2062 A0 observe() -> ok [T 20.27 P 11.51 B 20.44]
t=2062 A1 observe() -> ok [T 20.27 P 11.51 B 20.44]
t=2062 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.26 P 11.51 B 20.44]
t=2063 A1 observe() -> ok [T 20.26 P 11.51 B 20.44]
t=2063 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.26 P 11.50 B 20.44]
t=2064 A0 advance_ticks(ticks=150) -> pending [T 19.70 P 10.30 B 20.18]
t=2214 A1 advance_ticks(ticks=120) -> success [T 19.25 P 9.34 B 19.98]
t=2334 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.24 P 9.33 B 19.97]
t=2335 A0 observe() -> ok [T 19.24 P 9.33 B 19.97]
t=2335 A0 observe() -> ok [T 19.24 P 9.33 B 19.97]
t=2335 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 19.24 P 9.32 B 19.97]
t=2336 A0 advance_ticks(ticks=15) -> success [T 19.18 P 9.20 B 19.95]
t=2351 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.18 P 9.20 B 19.94]
t=2352 A1 observe() -> ok [T 19.18 P 9.20 B 19.94]
t=2352 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.18 P 9.19 B 19.94]
t=2353 A0 observe() -> ok [T 19.18 P 9.19 B 19.94]
t=2353 A0 advance_ticks(ticks=160) -> pending [T 18.58 P 7.91 B 19.67]
t=2513 A1 observe() -> ok [T 18.58 P 7.91 B 19.67]
t=2513 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.57 P 7.90 B 19.67]
t=2514 A1 advance_ticks(ticks=30) -> success [T 18.46 P 7.66 B 19.61]
t=2544 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.46 P 7.65 B 19.61]
t=2545 A0 observe() -> ok [T 20.46 P 7.65 B 19.61]
t=2545 A0 wait_for(max_ticks=500) -> success [T 20.17 P 7.04 B 19.48]
t=2621 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.17 P 7.04 B 19.48]
t=2622 A0 advance_ticks(ticks=30) -> success [T 20.06 P 6.80 B 19.43]
t=2652 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.05 P 6.79 B 21.43]
t=2653 A1 observe() -> ok [T 20.05 P 6.79 B 21.43]
t=2653 A0 observe() -> ok [T 20.05 P 6.79 B 21.43]
t=2653 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.05 P 6.78 B 21.42]
t=2654 A1 observe() -> ok [T 20.05 P 6.78 B 21.42]
t=2654 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.04 P 6.77 B 21.42]
t=2655 A0 advance_ticks(ticks=180) -> pending [T 19.37 P 5.33 B 21.11]
t=2835 A1 observe() -> ok [T 19.37 P 5.33 B 21.11]
t=2835 A0 observe() -> ok [T 19.37 P 5.33 B 21.11]
t=2835 A0 advance_ticks(ticks=100) -> success [T 18.99 P 4.53 B 20.94]
t=2935 A0 observe() -> ok [T 18.99 P 4.53 B 20.94]
t=2935 A1 observe() -> ok [T 18.99 P 4.53 B 20.94]
t=2935 A0 observe() -> ok [T 18.99 P 4.53 B 20.94]
t=2935 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.99 P 4.53 B 20.94]
t=2936 A1 observe() -> ok [T 18.99 P 4.53 B 20.94]
t=2936 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.99 P 4.52 B 20.94]
t=2937 A0 advance_ticks(ticks=15) -> success [T 18.93 P 4.40 B 20.91]
t=2952 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.93 P 4.39 B 20.91]
t=2953 A1 observe() -> ok [T 18.93 P 4.39 B 20.91]
t=2953 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.92 P 4.38 B 20.91]
t=2954 A0 advance_ticks(ticks=180) -> pending [T 18.25 P 2.94 B 20.60]
t=3134 A1 advance_ticks(ticks=100) -> success [T 17.87 P 2.14 B 20.42]
t=3234 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.87 P 2.14 B 20.42]
t=3235 A1 advance_ticks(ticks=30) -> success [T 17.76 P 1.90 B 20.37]
t=3265 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.75 P 4.89 B 20.37]
t=3266 A0 observe() -> ok [T 17.75 P 4.89 B 20.37]
t=3266 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.75 P 4.88 B 20.37]
t=3267 A0 advance_ticks(ticks=30) -> success [T 17.64 P 4.64 B 20.32]
t=3297 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.63 P 4.63 B 20.31]
t=3298 A1 observe() -> ok [T 20.63 P 4.63 B 20.31]
t=3298 A0 observe() -> ok [T 20.63 P 4.63 B 20.31]
t=3298 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.63 P 4.62 B 20.31]
t=3299 A1 observe() -> ok [T 20.63 P 4.62 B 20.31]
t=3299 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.63 P 4.62 B 20.31]
t=3300 A0 advance_ticks(ticks=190) -> pending [T 19.91 P 3.10 B 19.98]
t=3490 A1 observe() -> ok [T 19.91 P 3.10 B 19.98]
t=3490 A0 observe() -> ok [T 19.91 P 3.10 B 19.98]
t=3490 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.91 P 3.09 B 19.98]
t=3491 A1 advance_ticks(ticks=15) -> success [T 19.85 P 2.97 B 19.95]
t=3506 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.85 P 2.96 B 19.95]
t=3507 A0 observe() -> ok [T 19.85 P 2.96 B 19.95]
t=3507 A0 advance_ticks(ticks=200) -> success [T 19.10 P 1.36 B 19.61]
t=3707 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.10 P 1.35 B 19.61]
t=3708 A0 advance_ticks(ticks=15) -> success [T 19.04 P 1.23 B 19.58]
t=3723 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.04 P 1.23 B 19.58]
t=3724 A1 observe() -> ok [T 19.04 P 1.23 B 19.58]
t=3724 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.03 P 1.22 B 19.58]
t=3725 A1 advance_ticks(ticks=30) -> success [T 18.92 P 0.98 B 19.53]
t=3755 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.92 P 3.97 B 19.52]
t=3756 A0 observe() -> ok [T 18.92 P 3.97 B 19.52]
t=3756 A1 observe() -> ok [T 18.92 P 3.97 B 19.52]
t=3756 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 18.91 P 3.96 B 19.52]
t=3757 A0 observe() -> ok [T 18.91 P 3.96 B 19.52]
t=3757 A0 advance_ticks(ticks=180) -> pending [T 18.24 P 2.52 B 19.21]
t=3937 A0 wait_for(max_ticks=1000) -> success [T 18.03 P 2.08 B 19.12]
t=3993 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.02 P 2.07 B 19.11]
t=3994 A0 advance_ticks(ticks=30) -> success [T 17.91 P 1.83 B 19.06]
t=4024 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.91 P 1.82 B 19.06]
t=4025 A1 observe() -> ok [T 20.91 P 1.82 B 19.06]
t=4025 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.90 P 1.81 B 19.06]
t=4026 A0 observe() -> ok [T 20.90 P 1.81 B 19.06]
t=4026 A1 wait_for(max_ticks=30) -> success [T 20.85 P 1.69 B 19.03]
t=4041 A0 observe() -> ok [T 20.85 P 1.69 B 19.03]
t=4041 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.84 P 1.68 B 19.03]
t=4042 A0 observe() -> ok [T 20.84 P 1.68 B 19.03]
t=4042 A1 wait_for(max_ticks=250) -> success [T 20.13 P 0.16 B 18.70]
t=4232 A0 observe() -> ok [T 20.13 P 0.16 B 18.70]
t=4232 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.13 P 0.16 B 18.70]
t=4233 A1 wait_for(max_ticks=100) -> success [T 19.98 P 0.00 B 18.64]
t=4271 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.98 P 2.99 B 18.63]
t=4272 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 19.98 P 2.98 B 18.63]
t=4273 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.97 P 2.98 B 18.63]
t=4274 A1 advance_ticks(ticks=180) -> pending [T 19.30 P 1.54 B 18.32]
t=4454 A1 advance_ticks(ticks=10) -> success [T 19.26 P 1.46 B 18.30]
t=4464 A1 observe() -> ok [T 19.26 P 1.46 B 18.30]
t=4464 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.26 P 1.45 B 18.30]
t=4465 A0 observe() -> ok [T 19.26 P 1.45 B 18.30]
t=4465 A1 advance_ticks(ticks=15) -> success [T 19.20 P 1.33 B 18.28]
t=4480 A0 observe() -> ok [T 19.20 P 1.33 B 18.28]
t=4480 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.20 P 1.32 B 18.27]
t=4481 A0 observe() -> ok [T 19.20 P 1.32 B 18.27]
t=4481 A0 advance_ticks(ticks=100) -> success [T 18.82 P 0.52 B 18.10]
t=4581 A1 observe() -> ok [T 18.82 P 0.52 B 18.10]
t=4581 A0 observe() -> ok [T 18.82 P 0.52 B 18.10]
t=4581 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.82 P 0.51 B 18.10]
t=4582 A0 wait_for(max_ticks=30) -> success [T 18.76 P 0.39 B 18.07]
t=4597 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.76 P 0.39 B 18.07]
t=4598 A1 observe() -> ok [T 18.76 P 0.39 B 18.07]
t=4598 A0 wait_for(max_ticks=500) -> success [T 17.75 P 0.00 B 17.61]
t=4867 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.75 P 0.00 B 17.61]
t=4868 A0 wait_for(max_ticks=100) -> pending [T 17.37 P 0.00 B 17.43]
t=4968 A0 wait_for(max_ticks=20) -> success [T 17.30 P 0.00 B 17.40]
t=4987 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.30 P 0.00 B 17.40]
t=4988 A1 observe() -> ok [T 20.30 P 0.00 B 17.40]
t=4988 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.29 P 0.00 B 17.40]
t=4989 A1 wait_for(max_ticks=100) -> pending [T 19.92 P 0.00 B 17.23]
t=5089 A1 wait_for(max_ticks=30) -> success [T 19.85 P 0.00 B 17.19]
t=5107 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 19.85 P 2.99 B 17.19]
t=5108 A0 observe() -> ok [T 19.85 P 2.99 B 17.19]
t=5108 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.84 P 2.98 B 17.19]
t=5109 A1 observe() -> ok [T 19.84 P 2.98 B 17.19]
t=5109 A0 wait_for(max_ticks=400) -> success [T 18.83 P 0.83 B 16.73]
t=5378 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.83 P 0.83 B 16.73]
t=5379 A1 observe() -> ok [T 18.83 P 0.83 B 16.73]
t=5379 A0 wait_for(max_ticks=1000) -> success [T 18.77 P 0.71 B 16.70]
t=5394 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.77 P 0.70 B 16.70]
t=5395 A1 observe() -> ok [T 18.77 P 0.70 B 16.70]
t=5395 A0 wait_for(max_ticks=500) -> success [T 17.76 P 0.00 B 16.23]
t=5664 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.76 P 0.00 B 16.23]
t=5665 A0 wait_for(max_ticks=100) -> pending [T 17.38 P 0.00 B 16.06]
t=5765 A0 wait_for(max_ticks=1000) -> success [T 17.31 P 0.00 B 16.03]
t=5783 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.31 P 0.00 B 16.03]
t=5784 A0 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5784 A1 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5784 A0 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5784 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 20.31 P 0.00 B 16.03]
t=5785 A0 observe() -> ok [T 20.31 P 0.00 B 16.03]
t=5785 A1 wait_for(max_ticks=300) -> success [T 19.59 P 0.00 B 15.70]
t=5975 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.59 P 0.00 B 15.70]
t=5976 A0 observe() -> ok [T 19.59 P 0.00 B 15.70]
t=5976 A1 observe() -> ok [T 19.59 P 0.00 B 15.70]
t=5976 A1 wait_for(max_ticks=30) -> success [T 19.53 P 0.00 B 15.67]
t=5991 A0 observe() -> ok [T 19.53 P 0.00 B 15.67]
t=5991 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.53 P 0.00 B 15.67]
t=5992 A0 observe() -> ok [T 19.53 P 0.00 B 15.67]
t=5992 A1 advance_ticks(ticks=190) -> finished [T 19.49 P 0.00 B 15.65]
