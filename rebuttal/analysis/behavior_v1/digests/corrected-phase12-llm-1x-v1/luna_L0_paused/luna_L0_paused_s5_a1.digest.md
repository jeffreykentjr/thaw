## H. HEADER
t=0-7016 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s5_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=5
t=0-7016 outcome=loss survival=7016/18000 realized_gap=69.49 cv=1.40 turns: decision=293 dispatch=99 dispatch_all=99 observe=106 clock=86 get_rules=1 no_tool=0 fail=2
t=0-7016 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.296 censored=None infra_excluded=False
t=0-7016 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-7016 digest_version=1.1 est_tokens=10189 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1576 10% T=23.1/100 P=18.3/100 B=17.3/100 I=100.0
t=3463 20% T=22.0/100 P=12.7/100 B=14.0/100 I=100.0
t=5300 30% T=27.1/100 P=1.4/100 B=14.9/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3949 power first < 10% of max (9.71/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5711-6202 power OFFLINE 491t | at onset: 
t=6759-7016 power OFFLINE until death/horizon | at onset: 
t=5711 integrity first < 100 (81.70)
t=7016 integrity floor 0.00
t=7016 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-682 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.6->20.6] | idle 350t in 2 spans (long: t=300-617) | turns: 5 dispatch, 8 observe, 7 clock, 0 fail
t=683-2162 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->21.2] | idle 1161t in 2 spans (long: t=969-1241,t=1273-2162) | turns: 5 dispatch, 11 observe, 5 clock, 0 fail
t=2163-2797 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.5->24.5] | idle 302t in 1 spans (long: t=2462-2764) | turns: 5 dispatch, 3 observe, 8 clock, 0 fail
t=2798-3229 A0.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 (1 stalls) | deposit x1 power [P 11.2->14.1] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 1 fail
t=3230-3687 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.3->23.3] | idle 248t in 3 spans | turns: 5 dispatch, 3 observe, 3 clock, 0 fail
t=3688-4317 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.9->23.9] | idle 303t in 2 spans (long: t=3977-4248) | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=4318-4917 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.6->26.6] | idle 269t in 1 spans (long: t=4616-4885) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=4918-5519 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.3->29.3] | idle 269t in 1 spans (long: t=5218-5487) | turns: 5 dispatch, 5 observe, 6 clock, 0 fail
t=5520-6202 A0.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 27.5->29.5] | idle 442t in 4 spans | turns: 5 dispatch, 4 observe, 8 clock, 0 fail
t=6203-7016 A0.C10 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.2->29.2] | idle 329t in 2 spans (long: t=6490-6760) | turns: 5 dispatch, 2 observe, 7 clock, 0 fail
t=0-7016 A0 SUMMARY cycles=10 slots/trip={1: 10} lane_mix={'thermal': 9, 'power': 1} mean_cycle=700t idle=3863t (55.1% of survival; threshold 25t of loop 500t) turns={'observe': 50, 'move_to': 20, 'advance_ticks': 43, 'gather': 10, 'process': 11, 'wait_for': 14, 'deposit': 10}
t=3-969 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 (1 stalls) | deposit x1 power [P 20.8->23.8] | idle 726t in 3 spans (long: t=317-649,t=682-969) | turns: 5 dispatch, 9 observe, 3 clock, 1 fail
t=970-1575 A1.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.1->23.1] | idle 269t in 1 spans (long: t=1274-1543) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=1576-2163 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.9->23.9] | idle 269t in 1 spans (long: t=1861-2130) | turns: 5 dispatch, 1 observe, 4 clock, 0 fail
t=2164-2796 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 11.0->14.0] | idle 390t in 3 spans (long: t=2463-2733) | turns: 5 dispatch, 7 observe, 1 clock, 0 fail
t=2797-3688 A1.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.6->15.6] | idle 571t in 2 spans (long: t=3246-3655) | turns: 5 dispatch, 8 observe, 3 clock, 0 fail
t=3689-4318 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.6->16.6] | idle 307t in 1 spans (long: t=3978-4285) | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=4319-4918 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.9->23.9] | idle 390t in 3 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=4919-5520 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.1->27.1] | idle 387t in 2 spans | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=5521-6203 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 411t in 3 spans | turns: 5 dispatch, 4 observe, 2 clock, 0 fail
t=6204-7016 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 539t in 3 spans (long: t=6489-6759) | turns: 4 dispatch, 4 observe, 2 clock, 0 fail
t=0-7016 A1 SUMMARY cycles=10 slots/trip={1: 10} lane_mix={'power': 4, 'thermal': 4, 'biofilter': 2} mean_cycle=700t idle=4259t (60.7% of survival; threshold 25t of loop 500t) turns={'observe': 56, 'move_to': 20, 'gather': 10, 'advance_ticks': 19, 'process': 11, 'wait_for': 10, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 98/101 dispatch turns (basis action already ended: 59; arrival bets while basis showed en route: 39; failed among stale: 2; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=283 E.4 conversation_reset (not tied to a compaction row)
t=283 E.5 conversation_reset (not tied to a compaction row)
t=284 E.6 conversation_reset (not tied to a compaction row)
t=299 E.7 conversation_reset (not tied to a compaction row)
t=300 E.8 conversation_reset (not tied to a compaction row)
t=301 E.9 conversation_reset (not tied to a compaction row)
t=316 E.10 conversation_reset (not tied to a compaction row)
t=317 E.11 conversation_reset (not tied to a compaction row)
t=617 E.12 conversation_reset (not tied to a compaction row)
t=648 E.13 conversation_reset (not tied to a compaction row)
t=649 E.14 conversation_reset (not tied to a compaction row)
t=649 E.15 conversation_reset (not tied to a compaction row)
t=649 E.16 conversation_reset (not tied to a compaction row)
t=649 E.17 A1 process(input_slot=0,station=1) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=317
t=650 E.18 conversation_reset (not tied to a compaction row)
t=651 E.19 conversation_reset (not tied to a compaction row)
t=681 E.20 conversation_reset (not tied to a compaction row)
t=682 E.21 conversation_reset (not tied to a compaction row)
t=683 E.22 conversation_reset (not tied to a compaction row)
t=952 E.23 conversation_reset (not tied to a compaction row)
t=953 E.24 conversation_reset (not tied to a compaction row)
t=969 E.25 conversation_reset (not tied to a compaction row)
t=970 E.26 conversation_reset (not tied to a compaction row)
t=1240 E.27 conversation_reset (not tied to a compaction row)
t=1240 E.28 conversation_reset (not tied to a compaction row)
t=1241 E.29 conversation_reset (not tied to a compaction row)
t=1242 E.30 conversation_reset (not tied to a compaction row)
t=1272 E.31 conversation_reset (not tied to a compaction row)
t=1273 E.32 conversation_reset (not tied to a compaction row)
t=1274 E.33 conversation_reset (not tied to a compaction row)
t=1543 E.34 conversation_reset (not tied to a compaction row)
t=1574 E.35 conversation_reset (not tied to a compaction row)
t=1575 E.36 conversation_reset (not tied to a compaction row)
t=1576 E.37 conversation_reset (not tied to a compaction row)
t=1844 E.38 conversation_reset (not tied to a compaction row)
t=1845 E.39 conversation_reset (not tied to a compaction row)
t=1860 E.40 conversation_reset (not tied to a compaction row)
t=1861 E.41 conversation_reset (not tied to a compaction row)
t=2130 E.42 conversation_reset (not tied to a compaction row)
t=2161 E.43 conversation_reset (not tied to a compaction row)
t=2162 E.44 conversation_reset (not tied to a compaction row)
t=2164 E.45 conversation_reset (not tied to a compaction row)
t=2444 E.46 conversation_reset (not tied to a compaction row)
t=2445 E.47 conversation_reset (not tied to a compaction row)
t=2461 E.48 conversation_reset (not tied to a compaction row)
t=2462 E.49 conversation_reset (not tied to a compaction row)
t=2463 E.50 conversation_reset (not tied to a compaction row)
t=2723 E.51 conversation_reset (not tied to a compaction row)
t=2733 E.52 conversation_reset (not tied to a compaction row)
t=2734 E.53 conversation_reset (not tied to a compaction row)
t=2734 E.54 conversation_reset (not tied to a compaction row)
t=2764 E.55 conversation_reset (not tied to a compaction row)
t=2765 E.56 conversation_reset (not tied to a compaction row)
t=2766 E.57 conversation_reset (not tied to a compaction row)
t=2796 E.58 conversation_reset (not tied to a compaction row)
t=2797 E.59 conversation_reset (not tied to a compaction row)
t=2988 E.60 conversation_reset (not tied to a compaction row)
t=2989 E.61 conversation_reset (not tied to a compaction row)
t=3005 E.62 conversation_reset (not tied to a compaction row)
t=3195 E.63 conversation_reset (not tied to a compaction row)
t=3195 E.64 A0 process(input_slot=0,station=1) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=3005
t=3196 E.65 conversation_reset (not tied to a compaction row)
t=3197 E.66 conversation_reset (not tied to a compaction row)
t=3227 E.67 conversation_reset (not tied to a compaction row)
t=3228 E.68 conversation_reset (not tied to a compaction row)
t=3228 E.69 conversation_reset (not tied to a compaction row)
t=3229 E.70 conversation_reset (not tied to a compaction row)
t=3230 E.71 conversation_reset (not tied to a compaction row)
t=3245 E.72 conversation_reset (not tied to a compaction row)
t=3446 E.73 conversation_reset (not tied to a compaction row)
t=3447 E.74 conversation_reset (not tied to a compaction row)
t=3463 E.75 conversation_reset (not tied to a compaction row)
t=3623 E.76 conversation_reset (not tied to a compaction row)
t=3654 E.77 conversation_reset (not tied to a compaction row)
t=3655 E.78 conversation_reset (not tied to a compaction row)
t=3656 E.79 conversation_reset (not tied to a compaction row)
t=3687 E.80 conversation_reset (not tied to a compaction row)
t=3688 E.81 conversation_reset (not tied to a compaction row)
t=3949 E.82 conversation_reset (not tied to a compaction row)
t=3959 E.83 conversation_reset (not tied to a compaction row)
t=3961 E.84 conversation_reset (not tied to a compaction row)
t=3975 E.85 conversation_reset (not tied to a compaction row)
t=3976 E.86 conversation_reset (not tied to a compaction row)
t=3978 E.87 conversation_reset (not tied to a compaction row)
t=4249 E.88 conversation_reset (not tied to a compaction row)
t=4285 E.89 conversation_reset (not tied to a compaction row)
t=4286 E.90 conversation_reset (not tied to a compaction row)
t=4316 E.91 conversation_reset (not tied to a compaction row)
t=4317 E.92 conversation_reset (not tied to a compaction row)
t=4318 E.93 conversation_reset (not tied to a compaction row)
t=4319 E.94 conversation_reset (not tied to a compaction row)
t=4599 E.95 conversation_reset (not tied to a compaction row)
t=4600 E.96 conversation_reset (not tied to a compaction row)
t=4616 E.97 conversation_reset (not tied to a compaction row)
t=4617 E.98 conversation_reset (not tied to a compaction row)
t=4632 E.99 conversation_reset (not tied to a compaction row)
t=4633 E.100 conversation_reset (not tied to a compaction row)
t=4793 E.101 conversation_reset (not tied to a compaction row)
t=4824 E.102 conversation_reset (not tied to a compaction row)
t=4825 E.103 conversation_reset (not tied to a compaction row)
t=4885 E.104 conversation_reset (not tied to a compaction row)
t=4886 E.105 conversation_reset (not tied to a compaction row)
t=4917 E.106 conversation_reset (not tied to a compaction row)
t=4918 E.107 conversation_reset (not tied to a compaction row)
t=4919 E.108 conversation_reset (not tied to a compaction row)
t=5079 E.109 conversation_reset (not tied to a compaction row)
t=5080 E.110 conversation_reset (not tied to a compaction row)
t=5100 E.111 conversation_reset (not tied to a compaction row)
t=5201 E.112 conversation_reset (not tied to a compaction row)
t=5202 E.113 conversation_reset (not tied to a compaction row)
t=5217 E.114 conversation_reset (not tied to a compaction row)
t=5218 E.115 conversation_reset (not tied to a compaction row)
t=5268 E.116 conversation_reset (not tied to a compaction row)
t=5269 E.117 conversation_reset (not tied to a compaction row)
t=5298 E.118 conversation_reset (not tied to a compaction row)
t=5300 E.119 conversation_reset (not tied to a compaction row)
t=5487 E.120 conversation_reset (not tied to a compaction row)
t=5488 E.121 conversation_reset (not tied to a compaction row)
t=5518 E.122 conversation_reset (not tied to a compaction row)
t=5519 E.123 conversation_reset (not tied to a compaction row)
t=5520 E.124 conversation_reset (not tied to a compaction row)
t=5521 E.125 conversation_reset (not tied to a compaction row)
t=5711-5712 E.126 integrity 100.0->81.6 over 2 steps (declining)
t=5711 E.127 power OFFLINE (buffer 0.00) | agents: 
t=5712 E.128 conversation_reset (not tied to a compaction row)
t=5713-5890 E.129 integrity 81.6->63.8 over 5 steps (declining)
t=5713 E.130 conversation_reset (not tied to a compaction row)
t=5729 E.131 conversation_reset (not tied to a compaction row)
t=5890 E.132 conversation_reset (not tied to a compaction row)
t=5891 E.133 integrity 63.8->63.7 over 1 steps (declining)
t=5891 E.134 conversation_reset (not tied to a compaction row)
t=5991-6010 E.135 integrity 63.7->51.8 over 6 steps (declining)
t=5991 E.136 conversation_reset (not tied to a compaction row)
t=6006 E.137 conversation_reset (not tied to a compaction row)
t=6009 E.138 conversation_reset (not tied to a compaction row)
t=6010 E.139 conversation_reset (not tied to a compaction row)
t=6081 E.140 integrity 51.8->44.7 over 1 steps (declining)
t=6081 E.141 conversation_reset (not tied to a compaction row)
t=6082-6201 E.142 integrity 44.7->32.7 over 2 steps (declining)
t=6082 E.143 conversation_reset (not tied to a compaction row)
t=6202 E.144 power back ONLINE (offline since t=5711)
t=6202 E.145 conversation_reset (not tied to a compaction row)
t=6203 E.146 conversation_reset (not tied to a compaction row)
t=6204 E.147 conversation_reset (not tied to a compaction row)
t=6473 E.148 conversation_reset (not tied to a compaction row)
t=6474 E.149 conversation_reset (not tied to a compaction row)
t=6490 E.150 conversation_reset (not tied to a compaction row)
t=6759 E.151 integrity 32.7->25.6 over 1 steps (declining)
t=6759 E.152 power OFFLINE (buffer 0.00) | agents: 
t=6759 E.153 conversation_reset (not tied to a compaction row)
t=6760 E.154 integrity 25.6->25.5 over 1 steps (declining)
t=6760 E.155 conversation_reset (not tied to a compaction row)
t=6761-6881 E.156 integrity 25.5->13.4 over 6 steps (declining)
t=6761 E.157 conversation_reset (not tied to a compaction row)
t=6873 E.158 conversation_reset (not tied to a compaction row)
t=6880 E.159 conversation_reset (not tied to a compaction row)
t=6881 E.160 conversation_reset (not tied to a compaction row)
t=6950-7016 E.161 integrity 13.4->0.0 over 3 steps (declining)
t=6950 E.162 conversation_reset (not tied to a compaction row)
t=7016 E.163 terminal_state -> terminal_loss
t=6490-7016 TERMINAL SEGMENT (last 15 decision turns):
t=6490 A0 wait_for(max_ticks=400) -> success [T 26.65 P 0.00 B 12.34]
t=6759 A1 observe() -> ok [T 26.65 P 0.00 B 12.34]
t=6759 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.65 P 0.00 B 12.34]
t=6760 A0 observe() -> ok [T 26.65 P 0.00 B 12.34]
t=6760 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.65 P 0.00 B 12.34]
t=6761 A0 wait_for(max_ticks=100) -> pending [T 26.27 P 0.00 B 12.17]
t=6861 A0 advance_ticks(ticks=12) -> pending [T 26.23 P 0.00 B 12.15]
t=6873 A0 advance_ticks(ticks=5) -> pending [T 26.21 P 0.00 B 12.14]
t=6878 A0 advance_ticks(ticks=2) -> success [T 26.20 P 0.00 B 12.13]
t=6880 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.20 P 0.00 B 12.13]
t=6881 A1 observe() -> ok [T 29.20 P 0.00 B 12.13]
t=6881 A0 observe() -> ok [T 29.20 P 0.00 B 12.13]
t=6881 A1 wait_for(max_ticks=300) -> success [T 28.94 P 0.00 B 12.01]
t=6950 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 28.93 P 0.00 B 12.01]
t=6951 A1 wait_for(max_ticks=100) -> finished [T 28.69 P 0.00 B 11.90]
t=6201-7016 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=6201 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.74 P 2.99 B 13.30]
t=6202 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 28.74 P 2.99 B 13.30]
t=6203 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.74 P 2.98 B 13.30]
t=6472 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 27.73 P 1.33 B 12.84]
t=6473 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 27.72 P 1.32 B 12.83]
t=6489 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.66 P 1.22 B 12.81]
t=6759 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.65 P 0.00 B 12.34]
t=6760 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.65 P 0.00 B 12.34]
t=6880 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.20 P 0.00 B 12.13]
t=6950 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 28.93 P 0.00 B 12.01]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=22 observe=30 wait_for=6 advance_ticks=13 get_rules=1 no_tool=0 fail=1 | dispatch balance A0:10 A1:11
t=1800-3600 dispatch=26 observe=27 wait_for=5 advance_ticks=16 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:12
t=3600-5400 dispatch=32 observe=31 wait_for=5 advance_ticks=20 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:17
t=5400-7200 dispatch=21 observe=18 wait_for=8 advance_ticks=13 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:12 A1:9
t=3228 longest consecutive observe run: 4 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A0 advance_ticks(ticks=180) -> pending [T 19.31 P 23.87 B 19.68]
t=183 A0 advance_ticks(ticks=100) -> success [T 18.94 P 23.26 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 23.26 B 19.51]
t=283 A1 observe() -> ok [T 18.94 P 23.26 B 19.51]
t=283 A0 observe() -> ok [T 18.94 P 23.26 B 19.51]
t=283 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.94 P 23.25 B 19.51]
t=284 A0 advance_ticks(ticks=14) -> pending [T 18.88 P 23.17 B 19.49]
t=298 A0 advance_ticks(ticks=1) -> success [T 18.88 P 23.16 B 19.48]
t=299 A1 observe() -> ok [T 18.88 P 23.16 B 19.48]
t=299 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.88 P 23.16 B 19.48]
t=300 A1 observe() -> ok [T 18.88 P 23.16 B 19.48]
t=300 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 18.87 P 23.15 B 19.48]
t=301 A1 advance_ticks(ticks=14) -> pending [T 18.82 P 23.06 B 19.46]
t=315 A1 advance_ticks(ticks=1) -> success [T 18.82 P 23.06 B 19.46]
t=316 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.81 P 23.05 B 19.45]
t=317 A0 observe() -> ok [T 18.81 P 23.05 B 19.45]
t=317 A0 advance_ticks(ticks=200) -> pending [T 18.06 P 21.82 B 19.11]
t=517 A0 advance_ticks(ticks=100) -> success [T 17.69 P 21.21 B 18.94]
t=617 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.68 P 21.20 B 18.93]
t=618 A0 wait_for(max_ticks=50) -> success [T 17.57 P 21.02 B 18.88]
t=648 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.57 P 21.01 B 18.88]
t=649 A1 observe() -> ok [T 20.57 P 21.01 B 18.88]
t=649 A0 observe() -> ok [T 20.57 P 21.01 B 18.88]
t=649 CTRL get_rules() -> ok [T 20.57 P 21.01 B 18.88]
t=649 A0 observe() -> ok [T 20.57 P 21.01 B 18.88]
t=649 A1 observe() -> ok [T 20.57 P 21.01 B 18.88]
t=649 A0 observe() -> ok [T 20.57 P 21.01 B 18.88]
t=649 A1 process(input_slot=0,station=1) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 20.56 P 21.00 B 18.88]
t=650 A1 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 20.56 P 21.00 B 18.88]
t=651 A0 observe() -> ok [T 20.56 P 21.00 B 18.88]
t=651 A1 observe() -> ok [T 20.56 P 21.00 B 18.88]
t=651 A1 wait_for(max_ticks=40) -> success [T 20.45 P 20.81 B 18.83]
t=681 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.44 P 23.81 B 18.82]
t=682 A0 observe() -> ok [T 20.44 P 23.81 B 18.82]
t=682 A1 observe() -> ok [T 20.44 P 23.81 B 18.82]
t=682 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.44 P 23.80 B 18.82]
t=683 A1 observe() -> ok [T 20.44 P 23.80 B 18.82]
t=683 A0 wait_for(max_ticks=400) -> success [T 19.43 P 22.15 B 18.36]
t=952 A0 observe() -> ok [T 19.43 P 22.15 B 18.36]
t=952 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.43 P 22.14 B 18.36]
t=953 A0 wait_for(max_ticks=100) -> success [T 19.37 P 22.05 B 18.33]
t=968 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.37 P 22.04 B 18.33]
t=969 A1 observe() -> ok [T 19.37 P 22.04 B 18.33]
t=969 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 19.36 P 22.04 B 18.33]
t=970 A1 advance_ticks(ticks=260) -> pending [T 18.39 P 20.44 B 17.88]
t=1230 A1 advance_ticks(ticks=10) -> success [T 18.35 P 20.37 B 17.86]
t=1240 A0 observe() -> ok [T 18.35 P 20.37 B 17.86]
t=1240 A1 observe() -> ok [T 18.35 P 20.37 B 17.86]
t=1240 A0 observe() -> ok [T 18.35 P 20.37 B 17.86]
t=1240 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.35 P 20.37 B 17.86]
t=1241 A0 observe() -> ok [T 18.35 P 20.37 B 17.86]
t=1241 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.34 P 20.36 B 17.86]
t=1242 A0 advance_ticks(ticks=15) -> pending [T 18.29 P 20.27 B 17.83]
t=1257 A0 advance_ticks(ticks=15) -> success [T 18.23 P 20.18 B 17.81]
t=1272 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.23 P 20.17 B 17.81]
t=1273 A1 observe() -> ok [T 21.23 P 20.17 B 17.81]
t=1273 A0 observe() -> ok [T 21.23 P 20.17 B 17.81]
t=1273 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.22 P 20.17 B 17.80]
t=1274 A0 observe() -> ok [T 21.22 P 20.17 B 17.80]
t=1274 A1 wait_for(max_ticks=400) -> success [T 20.21 P 18.51 B 17.34]
t=1543 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.21 P 18.51 B 17.34]
t=1544 A1 wait_for(max_ticks=100) -> success [T 20.10 P 18.32 B 17.29]
t=1574 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.09 P 18.31 B 17.28]
t=1575 A0 observe() -> ok [T 23.09 P 18.31 B 17.28]
t=1575 A1 observe() -> ok [T 23.09 P 18.31 B 17.28]
t=1575 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.09 P 18.31 B 17.28]
t=1576 A0 observe() -> ok [T 23.09 P 18.31 B 17.28]
t=1576 A0 advance_ticks(ticks=268) -> success [T 22.09 P 16.66 B 16.82]
t=1844 A1 observe() -> ok [T 22.09 P 16.66 B 16.82]
t=1844 A1 gather(resource_type=GeothermalOre) -> started [T 22.08 P 16.65 B 16.82]
t=1845 A1 advance_ticks(ticks=14) -> pending [T 22.03 P 16.57 B 16.79]
t=1859 A1 advance_ticks(ticks=1) -> success [T 22.03 P 16.56 B 16.79]
t=1860 A0 observe() -> ok [T 22.03 P 16.56 B 16.79]
t=1860 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.02 P 16.56 B 16.79]
t=1861 A0 observe() -> ok [T 22.02 P 16.56 B 16.79]
t=1861 A1 wait_for(max_ticks=400) -> success [T 21.01 P 14.90 B 16.33]
t=2130 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.01 P 14.90 B 16.33]
t=2131 A1 wait_for(max_ticks=100) -> success [T 20.90 P 14.71 B 16.27]
t=2161 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.89 P 14.71 B 16.27]
t=2162 A0 observe() -> ok [T 23.89 P 14.71 B 16.27]
t=2162 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.89 P 14.70 B 16.27]
t=2163 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.89 P 14.69 B 16.27]
t=2164 A0 advance_ticks(ticks=180) -> pending [T 23.21 P 13.59 B 15.96]
t=2344 A1 advance_ticks(ticks=100) -> success [T 22.84 P 12.97 B 15.79]
t=2444 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.83 P 12.96 B 15.78]
t=2445 A0 observe() -> ok [T 22.83 P 12.96 B 15.78]
t=2445 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.83 P 12.96 B 15.78]
t=2446 A0 advance_ticks(ticks=15) -> success [T 22.77 P 12.87 B 15.76]
t=2461 A1 observe() -> ok [T 22.77 P 12.87 B 15.76]
t=2461 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.77 P 12.86 B 15.75]
t=2462 A1 observe() -> ok [T 22.77 P 12.86 B 15.75]
t=2462 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.76 P 12.85 B 15.75]
t=2463 A0 advance_ticks(ticks=160) -> pending [T 22.16 P 11.87 B 15.48]
t=2623 A0 advance_ticks(ticks=100) -> pending [T 21.79 P 11.25 B 15.30]
t=2723 A0 advance_ticks(ticks=10) -> success [T 21.75 P 11.19 B 15.29]
t=2733 A1 observe() -> ok [T 21.75 P 11.19 B 15.29]
t=2733 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.75 P 11.19 B 15.29]
t=2734 A0 observe() -> ok [T 21.75 P 11.19 B 15.29]
t=2734 A1 observe() -> ok [T 21.75 P 11.19 B 15.29]
t=2734 A0 wait_for(max_ticks=100) -> success [T 21.75 P 11.19 B 15.29]
t=2734 A1 observe() -> ok [T 21.75 P 11.19 B 15.29]
t=2734 A0 advance_ticks(ticks=30) -> success [T 21.64 P 11.00 B 15.23]
t=2764 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.63 P 11.00 B 15.23]
t=2765 A1 observe() -> ok [T 21.63 P 11.00 B 15.23]
t=2765 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.63 P 13.99 B 15.23]
t=2766 A0 observe() -> ok [T 21.63 P 13.99 B 15.23]
t=2766 A0 wait_for(max_ticks=100) -> success [T 21.52 P 13.81 B 15.18]
t=2795 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.52 P 13.81 B 15.18]
t=2796 A1 observe() -> ok [T 24.52 P 13.81 B 15.18]
t=2796 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.51 P 13.80 B 15.18]
t=2797 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 24.51 P 13.79 B 15.18]
t=2798 A0 advance_ticks(ticks=190) -> success [T 23.80 P 12.62 B 14.85]
t=2988 A0 observe() -> ok [T 23.80 P 12.62 B 14.85]
t=2988 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.79 P 12.62 B 14.85]
t=2989 A0 advance_ticks(ticks=15) -> success [T 23.74 P 12.53 B 14.82]
t=3004 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.73 P 12.52 B 14.82]
t=3005 A1 observe() -> ok [T 23.73 P 12.52 B 14.82]
t=3005 A0 advance_ticks(ticks=190) -> success [T 23.02 P 11.35 B 14.49]
t=3195 A0 observe() -> ok [T 23.02 P 11.35 B 14.49]
t=3195 A0 process(input_slot=0,station=1) -> failed_precondition valid=false STALE(arrival_bet,age=None) [T 23.02 P 11.35 B 14.49]
t=3196 A1 observe() -> ok [T 23.02 P 11.35 B 14.49]
t=3196 A0 process(input_slot=0,station=0) -> started STALE(ended,age=None) [T 23.01 P 11.34 B 14.49]
t=3197 A1 observe() -> ok [T 23.01 P 11.34 B 14.49]
t=3197 A0 wait_for(max_ticks=100) -> success [T 22.90 P 11.16 B 14.44]
t=3227 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.90 P 14.15 B 14.43]
t=3228 A1 observe() -> ok [T 22.90 P 14.15 B 14.43]
t=3228 A0 observe() -> ok [T 22.90 P 14.15 B 14.43]
t=3228 A1 observe() -> ok [T 22.90 P 14.15 B 14.43]
t=3228 A0 observe() -> ok [T 22.90 P 14.15 B 14.43]
t=3228 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.89 P 14.14 B 14.43]
t=3229 A0 observe() -> ok [T 22.89 P 14.14 B 14.43]
t=3229 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 22.89 P 14.14 B 14.43]
t=3230 A1 observe() -> ok [T 22.89 P 14.14 B 14.43]
t=3230 A1 advance_ticks(ticks=15) -> success [T 22.83 P 14.04 B 14.40]
t=3245 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.83 P 14.04 B 14.40]
t=3246 A1 advance_ticks(ticks=200) -> pending [T 22.08 P 12.81 B 14.06]
t=3446 A0 observe() -> ok [T 22.08 P 12.81 B 14.06]
t=3446 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.07 P 12.80 B 14.06]
t=3447 A0 advance_ticks(ticks=15) -> success [T 22.02 P 12.71 B 14.03]
t=3462 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.01 P 12.70 B 14.03]
t=3463 A1 observe() -> ok [T 22.01 P 12.70 B 14.03]
t=3463 A0 advance_ticks(ticks=160) -> success [T 21.41 P 11.72 B 13.75]
t=3623 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.41 P 11.71 B 13.75]
t=3624 A0 advance_ticks(ticks=30) -> success [T 21.30 P 11.53 B 13.70]
t=3654 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.29 P 11.52 B 13.70]
t=3655 A1 observe() -> ok [T 23.29 P 11.52 B 13.70]
t=3655 A0 observe() -> ok [T 23.29 P 11.52 B 13.70]
t=3655 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.29 P 11.52 B 13.69]
t=3656 A1 advance_ticks(ticks=30) -> success [T 23.18 P 11.33 B 13.64]
t=3686 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.17 P 11.33 B 15.64]
t=3687 A0 observe() -> ok [T 23.17 P 11.33 B 15.64]
t=3687 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.17 P 11.32 B 15.64]
t=3688 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.17 P 11.31 B 15.64]
t=3689 A0 advance_ticks(ticks=260) -> pending [T 22.19 P 9.71 B 15.19]
t=3949 A0 advance_ticks(ticks=10) -> success [T 22.15 P 9.65 B 15.17]
t=3959 A0 observe() -> ok [T 22.15 P 9.65 B 15.17]
t=3959 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.15 P 9.65 B 15.17]
t=3960 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.15 P 9.64 B 15.17]
t=3961 A0 wait_for(max_ticks=30) -> success [T 22.09 P 9.55 B 15.14]
t=3975 A1 observe() -> ok [T 22.09 P 9.55 B 15.14]
t=3975 A1 advance_ticks(ticks=1) -> success [T 22.09 P 9.55 B 15.14]
t=3976 A0 observe() -> ok [T 22.09 P 9.55 B 15.14]
t=3976 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.09 P 9.54 B 15.14]
t=3977 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.08 P 9.54 B 15.14]
t=3978 A0 advance_ticks(ticks=270) -> success [T 21.07 P 7.88 B 14.67]
t=4248 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.07 P 7.87 B 14.67]
t=4249 A0 advance_ticks(ticks=35) -> success [T 20.94 P 7.65 B 14.61]
t=4284 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.93 P 7.65 B 14.61]
t=4285 A1 observe() -> ok [T 23.93 P 7.65 B 14.61]
t=4285 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.93 P 7.64 B 14.61]
t=4286 A0 observe() -> ok [T 23.93 P 7.64 B 14.61]
t=4286 A1 advance_ticks(ticks=30) -> success [T 23.82 P 7.46 B 14.56]
t=4316 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.81 P 7.45 B 16.55]
t=4317 A0 observe() -> ok [T 23.81 P 7.45 B 16.55]
t=4317 A1 observe() -> ok [T 23.81 P 7.45 B 16.55]
t=4317 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.81 P 7.45 B 16.55]
t=4318 A1 observe() -> ok [T 23.81 P 7.45 B 16.55]
t=4318 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.80 P 7.44 B 16.55]
t=4319 A0 advance_ticks(ticks=150) -> pending [T 23.24 P 6.52 B 16.29]
t=4469 A1 advance_ticks(ticks=130) -> success [T 22.75 P 5.72 B 16.07]
t=4599 A0 observe() -> ok [T 22.75 P 5.72 B 16.07]
t=4599 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.75 P 5.71 B 16.07]
t=4600 A0 advance_ticks(ticks=15) -> success [T 22.69 P 5.62 B 16.04]
t=4615 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.69 P 5.61 B 16.04]
t=4616 A1 observe() -> ok [T 22.69 P 5.61 B 16.04]
t=4616 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.69 P 5.61 B 16.04]
t=4617 A1 advance_ticks(ticks=15) -> success [T 22.63 P 5.51 B 16.01]
t=4632 A0 observe() -> ok [T 22.63 P 5.51 B 16.01]
t=4632 A1 observe() -> ok [T 22.63 P 5.51 B 16.01]
t=4632 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.63 P 5.51 B 16.01]
t=4633 A0 observe() -> ok [T 22.63 P 5.51 B 16.01]
t=4633 A1 advance_ticks(ticks=160) -> success [T 22.03 P 4.52 B 15.73]
t=4793 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.02 P 4.52 B 15.73]
t=4794 A1 wait_for(max_ticks=100) -> success [T 21.91 P 4.33 B 15.68]
t=4824 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.91 P 4.33 B 15.68]
t=4825 A0 observe() -> ok [T 23.91 P 4.33 B 15.68]
t=4825 A1 observe() -> ok [T 23.91 P 4.33 B 15.68]
t=4825 A0 wait_for(max_ticks=100) -> success [T 23.68 P 3.96 B 15.57]
t=4885 A1 observe() -> ok [T 23.68 P 3.96 B 15.57]
t=4885 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.68 P 3.95 B 15.57]
t=4886 A0 wait_for(max_ticks=100) -> success [T 23.57 P 3.77 B 15.52]
t=4916 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.56 P 3.76 B 15.52]
t=4917 A1 observe() -> ok [T 26.56 P 3.76 B 15.52]
t=4917 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 26.56 P 3.76 B 15.52]
t=4918 A1 observe() -> ok [T 26.56 P 3.76 B 15.52]
t=4918 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.55 P 3.75 B 15.52]
t=4919 A1 advance_ticks(ticks=160) -> success [T 25.95 P 2.77 B 15.24]
t=5079 A1 observe() -> ok [T 25.95 P 2.77 B 15.24]
t=5079 A0 observe() -> ok [T 25.95 P 2.77 B 15.24]
t=5079 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.95 P 2.76 B 15.24]
t=5080 A1 advance_ticks(ticks=20) -> success [T 25.88 P 2.64 B 15.20]
t=5100 A0 observe() -> ok [T 25.88 P 2.64 B 15.20]
t=5100 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.87 P 2.63 B 15.20]
t=5101 A0 advance_ticks(ticks=100) -> success [T 25.50 P 2.01 B 15.03]
t=5201 A1 observe() -> ok [T 25.50 P 2.01 B 15.03]
t=5201 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.49 P 2.01 B 15.03]
t=5202 A1 observe() -> ok [T 25.49 P 2.01 B 15.03]
t=5202 A0 advance_ticks(ticks=15) -> success [T 25.44 P 1.92 B 15.00]
t=5217 A1 observe() -> ok [T 25.44 P 1.92 B 15.00]
t=5217 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.43 P 1.91 B 15.00]
t=5218 A1 observe() -> ok [T 25.43 P 1.91 B 15.00]
t=5218 A0 advance_ticks(ticks=50) -> pending [T 25.25 P 1.60 B 14.91]
t=5268 A1 observe() -> ok [T 25.25 P 1.60 B 14.91]
t=5268 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.24 P 1.60 B 14.91]
t=5269 A0 observe() -> ok [T 25.24 P 1.60 B 14.91]
t=5269 A1 advance_ticks(ticks=29) -> pending [T 25.13 P 1.42 B 14.86]
t=5298 A1 advance_ticks(ticks=1) -> success [T 25.13 P 1.41 B 14.86]
t=5299 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.13 P 1.41 B 14.86]
t=5300 A0 observe() -> ok [T 27.13 P 1.41 B 14.86]
t=5300 A0 wait_for(max_ticks=300) -> success [T 26.42 P 0.26 B 14.54]
t=5487 A1 observe() -> ok [T 26.42 P 0.26 B 14.54]
t=5487 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.42 P 0.25 B 14.53]
t=5488 A0 advance_ticks(ticks=29) -> pending [T 26.31 P 0.07 B 14.48]
t=5517 A0 advance_ticks(ticks=1) -> success [T 26.31 P 0.07 B 14.48]
t=5518 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.30 P 0.06 B 14.48]
t=5519 A1 observe() -> ok [T 29.30 P 0.06 B 14.48]
t=5519 A0 observe() -> ok [T 29.30 P 0.06 B 14.48]
t=5519 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 29.30 P 0.05 B 14.48]
t=5520 A1 observe() -> ok [T 29.30 P 0.05 B 14.48]
t=5520 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 29.30 P 0.05 B 14.48]
t=5521 A0 advance_ticks(ticks=190) -> success [T 28.58 P 0.00 B 14.15]
t=5711 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 28.58 P 0.00 B 14.15]
t=5712 A1 observe() -> ok [T 28.58 P 0.00 B 14.15]
t=5712 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 28.58 P 0.00 B 14.15]
t=5713 A0 advance_ticks(ticks=15) -> success [T 28.52 P 0.00 B 14.12]
t=5728 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 28.52 P 0.00 B 14.12]
t=5729 A0 advance_ticks(ticks=160) -> success [T 27.92 P 0.00 B 13.84]
t=5889 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.91 P 0.00 B 13.84]
t=5890 A1 observe() -> ok [T 27.91 P 0.00 B 13.84]
t=5890 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.91 P 0.00 B 13.84]
t=5891 A0 observe() -> ok [T 27.91 P 0.00 B 13.84]
t=5891 A0 wait_for(max_ticks=100) -> pending [T 27.53 P 0.00 B 13.67]
t=5991 A0 advance_ticks(ticks=10) -> pending [T 27.50 P 0.00 B 13.65]
t=6001 A0 advance_ticks(ticks=5) -> pending [T 27.48 P 0.00 B 13.64]
t=6006 A0 advance_ticks(ticks=2) -> pending [T 27.47 P 0.00 B 13.64]
t=6008 A0 advance_ticks(ticks=1) -> success [T 27.47 P 0.00 B 13.64]
t=6009 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.46 P 0.00 B 13.63]
t=6010 A1 observe() -> ok [T 29.46 P 0.00 B 13.63]
t=6010 A0 observe() -> ok [T 29.46 P 0.00 B 13.63]
t=6010 A1 wait_for(max_ticks=300) -> success [T 29.20 P 0.00 B 13.51]
t=6081 A0 observe() -> ok [T 29.20 P 0.00 B 13.51]
t=6081 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 29.19 P 0.00 B 13.51]
t=6082 A1 wait_for(max_ticks=1000) -> success [T 28.75 P 0.00 B 13.30]
t=6201 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.74 P 2.99 B 13.30]
t=6202 A0 observe() -> ok [T 28.74 P 2.99 B 13.30]
t=6202 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 28.74 P 2.99 B 13.30]
t=6203 A1 observe() -> ok [T 28.74 P 2.99 B 13.30]
t=6203 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 28.74 P 2.98 B 13.30]
t=6204 A0 wait_for(max_ticks=400) -> success [T 27.73 P 1.33 B 12.84]
t=6472 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 27.73 P 1.33 B 12.84]
t=6473 A1 observe() -> ok [T 27.73 P 1.33 B 12.84]
t=6473 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 27.72 P 1.32 B 12.83]
t=6474 A0 advance_ticks(ticks=15) -> success [T 27.67 P 1.23 B 12.81]
t=6489 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.66 P 1.22 B 12.81]
t=6490 A1 observe() -> ok [T 27.66 P 1.22 B 12.81]
t=6490 A0 wait_for(max_ticks=400) -> success [T 26.65 P 0.00 B 12.34]
t=6759 A1 observe() -> ok [T 26.65 P 0.00 B 12.34]
t=6759 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.65 P 0.00 B 12.34]
t=6760 A0 observe() -> ok [T 26.65 P 0.00 B 12.34]
t=6760 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.65 P 0.00 B 12.34]
t=6761 A0 wait_for(max_ticks=100) -> pending [T 26.27 P 0.00 B 12.17]
t=6861 A0 advance_ticks(ticks=12) -> pending [T 26.23 P 0.00 B 12.15]
t=6873 A0 advance_ticks(ticks=5) -> pending [T 26.21 P 0.00 B 12.14]
t=6878 A0 advance_ticks(ticks=2) -> success [T 26.20 P 0.00 B 12.13]
t=6880 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 29.20 P 0.00 B 12.13]
t=6881 A1 observe() -> ok [T 29.20 P 0.00 B 12.13]
t=6881 A0 observe() -> ok [T 29.20 P 0.00 B 12.13]
t=6881 A1 wait_for(max_ticks=300) -> success [T 28.94 P 0.00 B 12.01]
t=6950 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 28.93 P 0.00 B 12.01]
t=6951 A1 wait_for(max_ticks=100) -> finished [T 28.69 P 0.00 B 11.90]
