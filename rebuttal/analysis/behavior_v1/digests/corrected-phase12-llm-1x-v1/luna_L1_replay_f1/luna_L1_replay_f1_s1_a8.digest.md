## H. HEADER
t=0-5628 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s1_a8 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=1
t=0-5628 outcome=loss survival=5628/18000 realized_gap=88.92 cv=1.29 turns: decision=390 dispatch=53 dispatch_all=53 observe=337 clock=0 get_rules=0 no_tool=0 fail=0
t=0-5628 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=5.549 censored=None infra_excluded=False
t=0-5628 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5628 digest_version=1.1 est_tokens=10938 compressed=none warnings=0

## M. BUFFER MILESTONES
t=79 0% T=19.7/100 P=24.4/100 B=19.9/100 I=100.0
t=1798 10% T=13.3/100 P=10.6/100 B=16.9/100 I=100.0
t=3599 20% T=15.5/100 P=5.2/100 B=13.8/100 I=100.0
t=5250 30% T=16.3/100 P=0.0/100(OFF) B=10.9/100 I=37.7
t=79 thermal first < 25% of max (19.70/100)
t=79 power first < 25% of max (24.37/100)
t=1880 power first < 10% of max (9.97/100)
t=79 biofilter first < 25% of max (19.86/100)
t=4255-4417 power OFFLINE 162t | at onset: 
t=4902-5628 power OFFLINE until death/horizon | at onset: 
t=4255 integrity first < 100 (99.70)
t=5628 integrity floor 0.00
t=5628 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=626-2192 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.4->15.3] | idle 1235t in 4 spans (long: t=895-1239,t=1255-1709,t=1710-1997) | turns: 5 dispatch, 21 observe, 0 clock, 0 fail
t=2193-2712 A0.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.6->9.5] | idle 231t in 2 spans | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=2713-3315 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.4->8.3] | idle 330t in 3 spans | turns: 5 dispatch, 41 observe, 0 clock, 0 fail
t=3316-4029 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.3->19.3] | idle 367t in 2 spans (long: t=3620-3889) | turns: 5 dispatch, 50 observe, 0 clock, 0 fail
t=4030-4559 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.0->19.0] | idle 283t in 3 spans | turns: 5 dispatch, 22 observe, 0 clock, 0 fail
t=4560-5628 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | idle 420t in 1 spans (long: t=4829-5249) | turns: 2 dispatch, 4 observe, 0 clock, 0 fail
t=0-5628 A0 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'thermal': 4, 'power': 2} mean_cycle=833t idle=2866t (50.9% of survival; threshold 25t of loop 500t) turns={'observe': 174, 'move_to': 11, 'gather': 6, 'process': 5, 'deposit': 5}
t=742-1945 A1.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 10.0->12.8] | idle 942t in 4 spans (long: t=932-1424) | turns: 5 dispatch, 9 observe, 0 clock, 0 fail
t=1946-2659 A1.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.3->16.3] | idle 357t in 2 spans (long: t=2255-2537) | turns: 5 dispatch, 40 observe, 0 clock, 0 fail
t=2660-3328 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.7->16.6] | idle 310t in 2 spans (long: t=2978-3256) | turns: 5 dispatch, 46 observe, 0 clock, 0 fail
t=3329-3793 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.9->16.9] | idle 226t in 3 spans | turns: 5 dispatch, 29 observe, 0 clock, 0 fail
t=3794-4586 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 500t in 4 spans | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=4587-5628 A1.C6 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 3 observe, 0 clock, 0 fail
t=0-5628 A1 SUMMARY cycles=6 slots/trip={0: 1, 1: 5} lane_mix={'?': 1, 'thermal': 3, 'power': 1} mean_cycle=814t idle=2335t (41.5% of survival; threshold 25t of loop 500t) turns={'observe': 163, 'move_to': 11, 'gather': 5, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 51/53 dispatch turns (basis action already ended: 30; arrival bets while basis showed en route: 21; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=625 E.2 request_retries=2 on move_to
t=625 E.3 conversation_reset (not tied to a compaction row)
t=1056 E.4 request_retries=1 on observe
t=1056 E.5 conversation_reset (not tied to a compaction row)
t=1354 E.6 conversation_reset (not tied to a compaction row)
t=1582 E.7 conversation_reset (not tied to a compaction row)
t=1646 E.8 conversation_reset (not tied to a compaction row)
t=1709 E.9 conversation_reset (not tied to a compaction row)
t=1738 E.10 conversation_reset (not tied to a compaction row)
t=1770 E.11 conversation_reset (not tied to a compaction row)
t=1798 E.12 conversation_reset (not tied to a compaction row)
t=1832 E.13 conversation_reset (not tied to a compaction row)
t=1847 E.14 conversation_reset (not tied to a compaction row)
t=1880 E.15 conversation_reset (not tied to a compaction row)
t=1914 E.16 conversation_reset (not tied to a compaction row)
t=1933 E.17 conversation_reset (not tied to a compaction row)
t=1955 E.18 conversation_reset (not tied to a compaction row)
t=1974 E.19 conversation_reset (not tied to a compaction row)
t=1989 E.20 conversation_reset (not tied to a compaction row)
t=2006 E.21 conversation_reset (not tied to a compaction row)
t=2023 E.22 conversation_reset (not tied to a compaction row)
t=2041 E.23 conversation_reset (not tied to a compaction row)
t=2062 E.24 conversation_reset (not tied to a compaction row)
t=2086 E.25 conversation_reset (not tied to a compaction row)
t=2101 E.26 conversation_reset (not tied to a compaction row)
t=2118 E.27 conversation_reset (not tied to a compaction row)
t=2138 E.28 conversation_reset (not tied to a compaction row)
t=2155 E.29 conversation_reset (not tied to a compaction row)
t=2181 E.30 conversation_reset (not tied to a compaction row)
t=2201 E.31 conversation_reset (not tied to a compaction row)
t=2215 E.32 conversation_reset (not tied to a compaction row)
t=2234 E.33 conversation_reset (not tied to a compaction row)
t=2248 E.34 conversation_reset (not tied to a compaction row)
t=2261 E.35 conversation_reset (not tied to a compaction row)
t=2275 E.36 conversation_reset (not tied to a compaction row)
t=2288 E.37 conversation_reset (not tied to a compaction row)
t=2301 E.38 conversation_reset (not tied to a compaction row)
t=2314 E.39 conversation_reset (not tied to a compaction row)
t=2332 E.40 conversation_reset (not tied to a compaction row)
t=2345 E.41 conversation_reset (not tied to a compaction row)
t=2361 E.42 conversation_reset (not tied to a compaction row)
t=2373 E.43 conversation_reset (not tied to a compaction row)
t=2386 E.44 conversation_reset (not tied to a compaction row)
t=2398 E.45 conversation_reset (not tied to a compaction row)
t=2412 E.46 conversation_reset (not tied to a compaction row)
t=2424 E.47 conversation_reset (not tied to a compaction row)
t=2437 E.48 conversation_reset (not tied to a compaction row)
t=2453 E.49 conversation_reset (not tied to a compaction row)
t=2466 E.50 conversation_reset (not tied to a compaction row)
t=2479 E.51 conversation_reset (not tied to a compaction row)
t=2491 E.52 conversation_reset (not tied to a compaction row)
t=2504 E.53 conversation_reset (not tied to a compaction row)
t=2518 E.54 conversation_reset (not tied to a compaction row)
t=2530 E.55 conversation_reset (not tied to a compaction row)
t=2545 E.56 conversation_reset (not tied to a compaction row)
t=2558 E.57 conversation_reset (not tied to a compaction row)
t=2570 E.58 conversation_reset (not tied to a compaction row)
t=2583 E.59 conversation_reset (not tied to a compaction row)
t=2597 E.60 conversation_reset (not tied to a compaction row)
t=2609 E.61 conversation_reset (not tied to a compaction row)
t=2622 E.62 conversation_reset (not tied to a compaction row)
t=2636 E.63 conversation_reset (not tied to a compaction row)
t=2650 E.64 conversation_reset (not tied to a compaction row)
t=2665 E.65 conversation_reset (not tied to a compaction row)
t=2678 E.66 conversation_reset (not tied to a compaction row)
t=2691 E.67 conversation_reset (not tied to a compaction row)
t=2704 E.68 conversation_reset (not tied to a compaction row)
t=2719 E.69 conversation_reset (not tied to a compaction row)
t=2731 E.70 conversation_reset (not tied to a compaction row)
t=2744 E.71 conversation_reset (not tied to a compaction row)
t=2757 E.72 conversation_reset (not tied to a compaction row)
t=2769 E.73 conversation_reset (not tied to a compaction row)
t=2781 E.74 conversation_reset (not tied to a compaction row)
t=2797 E.75 conversation_reset (not tied to a compaction row)
t=2810 E.76 conversation_reset (not tied to a compaction row)
t=2823 E.77 conversation_reset (not tied to a compaction row)
t=2836 E.78 conversation_reset (not tied to a compaction row)
t=2849 E.79 conversation_reset (not tied to a compaction row)
t=2862 E.80 conversation_reset (not tied to a compaction row)
t=2875 E.81 conversation_reset (not tied to a compaction row)
t=2889 E.82 conversation_reset (not tied to a compaction row)
t=2902 E.83 conversation_reset (not tied to a compaction row)
t=2915 E.84 conversation_reset (not tied to a compaction row)
t=2930 E.85 conversation_reset (not tied to a compaction row)
t=2942 E.86 conversation_reset (not tied to a compaction row)
t=2957 E.87 conversation_reset (not tied to a compaction row)
t=2971 E.88 conversation_reset (not tied to a compaction row)
t=2984 E.89 conversation_reset (not tied to a compaction row)
t=2996 E.90 conversation_reset (not tied to a compaction row)
t=3009 E.91 conversation_reset (not tied to a compaction row)
t=3026 E.92 conversation_reset (not tied to a compaction row)
t=3039 E.93 conversation_reset (not tied to a compaction row)
t=3053 E.94 conversation_reset (not tied to a compaction row)
t=3065 E.95 conversation_reset (not tied to a compaction row)
t=3078 E.96 conversation_reset (not tied to a compaction row)
t=3090 E.97 conversation_reset (not tied to a compaction row)
t=3103 E.98 conversation_reset (not tied to a compaction row)
t=3116 E.99 conversation_reset (not tied to a compaction row)
t=3129 E.100 conversation_reset (not tied to a compaction row)
t=3141 E.101 conversation_reset (not tied to a compaction row)
t=3154 E.102 conversation_reset (not tied to a compaction row)
t=3167 E.103 conversation_reset (not tied to a compaction row)
t=3181 E.104 conversation_reset (not tied to a compaction row)
t=3194 E.105 conversation_reset (not tied to a compaction row)
t=3206 E.106 conversation_reset (not tied to a compaction row)
t=3219 E.107 conversation_reset (not tied to a compaction row)
t=3231 E.108 conversation_reset (not tied to a compaction row)
t=3244 E.109 conversation_reset (not tied to a compaction row)
t=3256 E.110 conversation_reset (not tied to a compaction row)
t=3269 E.111 conversation_reset (not tied to a compaction row)
t=3283 E.112 conversation_reset (not tied to a compaction row)
t=3295 E.113 conversation_reset (not tied to a compaction row)
t=3307 E.114 conversation_reset (not tied to a compaction row)
t=3322 E.115 conversation_reset (not tied to a compaction row)
t=3336 E.116 conversation_reset (not tied to a compaction row)
t=3349 E.117 conversation_reset (not tied to a compaction row)
t=3362 E.118 conversation_reset (not tied to a compaction row)
t=3376 E.119 conversation_reset (not tied to a compaction row)
t=3388 E.120 conversation_reset (not tied to a compaction row)
t=3402 E.121 conversation_reset (not tied to a compaction row)
t=3414 E.122 conversation_reset (not tied to a compaction row)
t=3427 E.123 conversation_reset (not tied to a compaction row)
t=3442 E.124 conversation_reset (not tied to a compaction row)
t=3453 E.125 conversation_reset (not tied to a compaction row)
t=3466 E.126 conversation_reset (not tied to a compaction row)
t=3481 E.127 conversation_reset (not tied to a compaction row)
t=3493 E.128 conversation_reset (not tied to a compaction row)
t=3505 E.129 conversation_reset (not tied to a compaction row)
t=3518 E.130 conversation_reset (not tied to a compaction row)
t=3533 E.131 conversation_reset (not tied to a compaction row)
t=3545 E.132 conversation_reset (not tied to a compaction row)
t=3557 E.133 conversation_reset (not tied to a compaction row)
t=3570 E.134 conversation_reset (not tied to a compaction row)
t=3584 E.135 conversation_reset (not tied to a compaction row)
t=3599 E.136 conversation_reset (not tied to a compaction row)
t=3612 E.137 conversation_reset (not tied to a compaction row)
t=3626 E.138 conversation_reset (not tied to a compaction row)
t=3638 E.139 conversation_reset (not tied to a compaction row)
t=3650 E.140 conversation_reset (not tied to a compaction row)
t=3662 E.141 conversation_reset (not tied to a compaction row)
t=3674 E.142 conversation_reset (not tied to a compaction row)
t=3688 E.143 conversation_reset (not tied to a compaction row)
t=3703 E.144 conversation_reset (not tied to a compaction row)
t=3717 E.145 conversation_reset (not tied to a compaction row)
t=3732 E.146 conversation_reset (not tied to a compaction row)
t=3746 E.147 conversation_reset (not tied to a compaction row)
t=3760 E.148 conversation_reset (not tied to a compaction row)
t=3772 E.149 conversation_reset (not tied to a compaction row)
t=3785 E.150 conversation_reset (not tied to a compaction row)
t=3800 E.151 conversation_reset (not tied to a compaction row)
t=3814 E.152 conversation_reset (not tied to a compaction row)
t=3827 E.153 conversation_reset (not tied to a compaction row)
t=3839 E.154 conversation_reset (not tied to a compaction row)
t=3853 E.155 conversation_reset (not tied to a compaction row)
t=3868 E.156 conversation_reset (not tied to a compaction row)
t=3883 E.157 conversation_reset (not tied to a compaction row)
t=3897 E.158 conversation_reset (not tied to a compaction row)
t=3910 E.159 conversation_reset (not tied to a compaction row)
t=3923 E.160 conversation_reset (not tied to a compaction row)
t=3937 E.161 conversation_reset (not tied to a compaction row)
t=3951 E.162 conversation_reset (not tied to a compaction row)
t=3969 E.163 conversation_reset (not tied to a compaction row)
t=3983 E.164 conversation_reset (not tied to a compaction row)
t=3995 E.165 conversation_reset (not tied to a compaction row)
t=4007 E.166 conversation_reset (not tied to a compaction row)
t=4021 E.167 conversation_reset (not tied to a compaction row)
t=4036 E.168 conversation_reset (not tied to a compaction row)
t=4050 E.169 conversation_reset (not tied to a compaction row)
t=4077 E.170 conversation_reset (not tied to a compaction row)
t=4097 E.171 conversation_reset (not tied to a compaction row)
t=4111 E.172 conversation_reset (not tied to a compaction row)
t=4129 E.173 conversation_reset (not tied to a compaction row)
t=4149 E.174 conversation_reset (not tied to a compaction row)
t=4163 E.175 conversation_reset (not tied to a compaction row)
t=4176 E.176 conversation_reset (not tied to a compaction row)
t=4190 E.177 conversation_reset (not tied to a compaction row)
t=4204 E.178 conversation_reset (not tied to a compaction row)
t=4218 E.179 conversation_reset (not tied to a compaction row)
t=4241 E.180 conversation_reset (not tied to a compaction row)
t=4255-4417 E.181 integrity 100.0->83.6 over 15 steps (declining)
t=4255 E.182 power OFFLINE (buffer 0.00) | agents: 
t=4277 E.183 conversation_reset (not tied to a compaction row)
t=4299 E.184 conversation_reset (not tied to a compaction row)
t=4312 E.185 conversation_reset (not tied to a compaction row)
t=4327 E.186 conversation_reset (not tied to a compaction row)
t=4344 E.187 conversation_reset (not tied to a compaction row)
t=4359 E.188 conversation_reset (not tied to a compaction row)
t=4407 E.189 conversation_reset (not tied to a compaction row)
t=4417 E.190 power back ONLINE (offline since t=4255)
t=4430 E.191 conversation_reset (not tied to a compaction row)
t=4467 E.192 conversation_reset (not tied to a compaction row)
t=4511 E.193 conversation_reset (not tied to a compaction row)
t=4534 E.194 conversation_reset (not tied to a compaction row)
t=4550 E.195 conversation_reset (not tied to a compaction row)
t=4568 E.196 conversation_reset (not tied to a compaction row)
t=4616 E.197 conversation_reset (not tied to a compaction row)
t=4658 E.198 conversation_reset (not tied to a compaction row)
t=4779 E.199 conversation_reset (not tied to a compaction row)
t=4902-5628 E.200 integrity 83.6->0.0 over 4 steps (declining)
t=4902 E.201 power OFFLINE (buffer 0.00) | agents: 
t=5167 E.202 request_retries=1 on observe
t=5167 E.203 conversation_reset (not tied to a compaction row)
t=5628 E.204 terminal_state -> terminal_loss
t=4520-5628 TERMINAL SEGMENT (last 15 decision turns):
t=4520 A1 observe() -> ok +9t [T 17.05 P 2.17 B 12.20]
t=4534 A0 observe() -> ok +14t [T 17.00 P 2.06 B 12.18]
t=4542 A0 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 18.96 P 1.98 B 12.16]
t=4550 A1 observe() -> ok +7t [T 18.94 P 1.93 B 12.15]
t=4559 A0 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 18.90 P 1.85 B 12.14]
t=4568 A1 observe() -> ok +8t [T 18.87 P 1.78 B 12.12]
t=4586 A1 move_to(target_zone=1) -> pending +18t STALE(ended,age=None) [T 18.80 P 1.63 B 12.09]
t=4616 A0 observe() -> ok +29t [T 18.69 P 1.40 B 12.04]
t=4643 A1 observe() -> ok +27t [T 18.59 P 1.19 B 11.99]
t=4658 A0 observe() -> ok +15t [T 18.53 P 1.07 B 11.97]
t=4689 A1 observe() -> ok +31t [T 18.42 P 0.82 B 11.91]
t=4779 A0 observe() -> ok +90t [T 18.08 P 0.10 B 11.76]
t=4902 A1 observe() -> ok +123t [T 17.62 P 0.00 B 11.55]
t=5167 A0 observe() -> ok +265t [T 16.62 P 0.00 B 11.09]
t=5249 A0 gather(resource_type=GeothermalOre) -> started +82t STALE(arrival_bet,age=None) [T 16.31 P 0.00 B 10.94]
t=4050-5628 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4050 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 18.81 P 1.61 B 13.01]
t=4211 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 18.21 P 0.32 B 12.74]
t=4254 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=None) [T 18.04 P 0.00 B 12.66]
t=4290 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=None) [T 17.91 P 0.00 B 12.60]
t=4416 A1 deposit(target=0,slot=1) -> success +9t STALE(ended,age=None) [T 17.44 P 2.99 B 12.38]
t=4482 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=None) [T 17.19 P 2.46 B 12.27]
t=4542 A0 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 18.96 P 1.98 B 12.16]
t=4559 A0 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 18.90 P 1.85 B 12.14]
t=4586 A1 move_to(target_zone=1) -> pending +18t STALE(ended,age=None) [T 18.80 P 1.63 B 12.09]
t=5249 A0 gather(resource_type=GeothermalOre) -> started +82t STALE(arrival_bet,age=None) [T 16.31 P 0.00 B 10.94]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=6 observe=13 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=1800-3600 dispatch=29 observe=219 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:15
t=3600-5400 dispatch=18 observe=105 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:8
t=5400-7200 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=2719-2915 longest consecutive observe run: 31 turns, 196 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=79 A0 observe() -> ok +78t [T 19.70 P 24.37 B 19.86]
t=229 A1 observe() -> ok +150t [T 19.14 P 23.17 B 19.61]
t=625 A0 move_to(target_zone=1) -> pending +396t [T 17.65 P 19.99 B 18.92]
t=741 A1 move_to(target_zone=3) -> pending +115t [T 17.22 P 19.07 B 18.72]
t=1056 A0 observe() -> ok +314t [T 16.04 P 16.56 B 18.18]
t=1239 A0 gather(resource_type=GeothermalOre) -> started +183t STALE(arrival_bet,age=None) [T 15.35 P 15.09 B 17.86]
t=1354 A1 observe() -> ok +114t [T 14.92 P 14.17 B 17.67]
t=1424 A1 gather(resource_node=10) -> started +70t STALE(arrival_bet,age=None) [T 14.66 P 13.61 B 17.54]
t=1582 A0 observe() -> ok +157t [T 14.07 P 12.35 B 17.27]
t=1621 A1 observe() -> ok +39t [T 13.92 P 12.04 B 17.21]
t=1646 A1 move_to(target_zone=0) -> pending +25t STALE(ended,age=None) [T 13.82 P 11.83 B 17.16]
t=1677 A0 observe() -> ok +30t [T 13.71 P 11.59 B 17.11]
t=1709 A0 move_to(target_zone=0) -> pending +32t STALE(ended,age=None) [T 13.59 P 11.33 B 17.05]
t=1721 A1 observe() -> ok +11t [T 13.55 P 11.24 B 17.03]
t=1738 A0 observe() -> ok +17t [T 13.48 P 11.10 B 17.00]
t=1746 A1 observe() -> ok +8t [T 13.45 P 11.04 B 16.99]
t=1770 A0 observe() -> ok +24t [T 13.36 P 10.85 B 16.95]
t=1789 A1 observe() -> ok +19t [T 13.29 P 10.70 B 16.92]
t=1798 A1 observe() -> ok +9t [T 13.26 P 10.62 B 16.90]
t=1805 A0 observe() -> ok +7t [T 13.23 P 10.57 B 16.89]
t=1832 A0 observe() -> ok +27t [T 13.13 P 10.35 B 16.84]
t=1839 A1 observe() -> ok +7t [T 13.10 P 10.30 B 16.83]
t=1847 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 13.07 P 10.22 B 16.81]
t=1859 A0 observe() -> ok +11t [T 13.03 P 10.14 B 16.79]
t=1880 A1 observe() -> ok +21t [T 12.95 P 9.97 B 16.76]
t=1900 A1 deposit(target=0,slot=1) -> success +20t STALE(ended,age=None) [T 12.87 P 12.80 B 16.72]
t=1914 A0 observe() -> ok +13t [T 12.82 P 12.70 B 16.70]
t=1924 A1 observe() -> ok +10t [T 12.79 P 12.62 B 16.68]
t=1933 A0 observe() -> ok +9t [T 12.75 P 12.55 B 16.67]
t=1945 A1 move_to(target_zone=1) -> pending +12t STALE(ended,age=None) [T 12.70 P 12.44 B 16.64]
t=1955 A0 observe() -> ok +9t [T 12.67 P 12.37 B 16.63]
t=1964 A1 observe() -> ok +9t [T 12.64 P 12.30 B 16.61]
t=1974 A0 observe() -> ok +10t [T 12.60 P 12.22 B 16.60]
t=1982 A1 observe() -> ok +8t [T 12.57 P 12.15 B 16.58]
t=1989 A0 observe() -> ok +7t [T 12.54 P 12.10 B 16.57]
t=1997 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 12.51 P 12.03 B 16.55]
t=2006 A1 observe() -> ok +8t [T 12.48 P 11.96 B 16.54]
t=2013 A0 observe() -> ok +7t [T 12.45 P 11.91 B 16.53]
t=2023 A1 observe() -> ok +10t [T 12.41 P 11.83 B 16.51]
t=2034 A0 observe() -> ok +11t [T 12.37 P 11.74 B 16.49]
t=2041 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 15.34 P 11.67 B 16.48]
t=2051 A1 observe() -> ok +9t [T 15.31 P 11.60 B 16.46]
t=2062 A0 observe() -> ok +11t [T 15.27 P 11.51 B 16.44]
t=2073 A1 observe() -> ok +11t [T 15.23 P 11.43 B 16.43]
t=2086 A0 observe() -> ok +13t [T 15.18 P 11.32 B 16.40]
t=2094 A1 observe() -> ok +8t [T 15.15 P 11.26 B 16.39]
t=2101 A0 observe() -> ok +7t [T 15.12 P 11.20 B 16.38]
t=2108 A1 observe() -> ok +7t [T 15.10 P 11.15 B 16.37]
t=2118 A0 observe() -> ok +10t [T 15.06 P 11.07 B 16.35]
t=2131 A1 observe() -> ok +13t [T 15.01 P 10.96 B 16.33]
t=2138 A0 observe() -> ok +7t [T 14.98 P 10.91 B 16.31]
t=2147 A1 observe() -> ok +9t [T 14.95 P 10.83 B 16.30]
t=2155 A1 observe() -> ok +8t [T 14.92 P 10.77 B 16.28]
t=2172 A0 observe() -> ok +17t [T 14.86 P 10.63 B 16.25]
t=2181 A1 observe() -> ok +9t [T 14.82 P 10.56 B 16.24]
t=2192 A0 move_to(target_zone=3) -> pending +11t STALE(ended,age=None) [T 14.78 P 10.47 B 16.22]
t=2201 A1 observe() -> ok +8t [T 14.75 P 10.40 B 16.20]
t=2208 A0 observe() -> ok +7t [T 14.72 P 10.35 B 16.19]
t=2215 A1 observe() -> ok +7t [T 14.69 P 10.29 B 16.18]
t=2225 A1 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 14.65 P 10.20 B 16.16]
t=2234 A0 observe() -> ok +8t [T 14.62 P 10.14 B 16.15]
t=2241 A1 observe() -> ok +7t [T 14.60 P 10.08 B 16.14]
t=2248 A0 observe() -> ok +7t [T 14.57 P 10.03 B 16.12]
t=2254 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 14.54 P 9.97 B 16.11]
t=2261 A0 observe() -> ok +6t [T 14.52 P 9.92 B 16.10]
t=2268 A1 observe() -> ok +7t [T 14.50 P 9.87 B 16.09]
t=2275 A0 observe() -> ok +7t [T 14.47 P 9.81 B 16.08]
t=2281 A1 observe() -> ok +6t [T 14.45 P 9.76 B 16.07]
t=2288 A0 observe() -> ok +7t [T 14.42 P 9.71 B 16.05]
t=2295 A1 observe() -> ok +7t [T 14.39 P 9.65 B 16.04]
t=2301 A0 observe() -> ok +6t [T 14.37 P 9.60 B 16.03]
t=2308 A1 observe() -> ok +7t [T 14.35 P 9.55 B 16.02]
t=2314 A0 observe() -> ok +6t [T 14.32 P 9.50 B 16.01]
t=2321 A1 observe() -> ok +7t [T 14.30 P 9.44 B 16.00]
t=2332 A0 observe() -> ok +11t [T 14.26 P 9.36 B 15.98]
t=2339 A0 observe() -> ok +7t [T 14.23 P 9.30 B 15.97]
t=2345 A1 observe() -> ok +6t [T 14.21 P 9.25 B 15.96]
t=2352 A0 observe() -> ok +7t [T 14.18 P 9.20 B 15.94]
t=2361 A1 observe() -> ok +9t [T 14.15 P 9.12 B 15.93]
t=2367 A0 observe() -> ok +6t [T 14.12 P 9.08 B 15.92]
t=2373 A1 observe() -> ok +6t [T 14.10 P 9.03 B 15.91]
t=2380 A0 observe() -> ok +7t [T 14.08 P 8.97 B 15.90]
t=2386 A1 observe() -> ok +6t [T 14.05 P 8.92 B 15.89]
t=2392 A0 observe() -> ok +6t [T 14.03 P 8.88 B 15.88]
t=2398 A0 observe() -> ok +6t [T 14.01 P 8.83 B 15.87]
t=2404 A0 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 13.98 P 8.77 B 15.85]
t=2412 A1 observe() -> ok +7t [T 13.96 P 8.72 B 15.84]
t=2418 A0 observe() -> ok +6t [T 13.93 P 8.67 B 15.83]
t=2424 A1 observe() -> ok +6t [T 13.91 P 8.62 B 15.82]
t=2431 A0 observe() -> ok +7t [T 13.88 P 8.56 B 15.81]
t=2437 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 13.86 P 8.51 B 15.80]
t=2446 A1 observe() -> ok +8t [T 13.83 P 8.44 B 15.78]
t=2453 A0 observe() -> ok +7t [T 13.80 P 8.39 B 15.77]
t=2460 A1 observe() -> ok +7t [T 13.78 P 8.33 B 15.76]
t=2466 A0 observe() -> ok +6t [T 13.75 P 8.28 B 15.75]
t=2473 A0 observe() -> ok +7t [T 13.73 P 8.23 B 15.74]
t=2479 A1 observe() -> ok +6t [T 13.70 P 8.18 B 15.73]
t=2485 A0 observe() -> ok +6t [T 13.68 P 8.13 B 15.72]
t=2491 A1 observe() -> ok +6t [T 13.66 P 8.08 B 15.70]
t=2497 A0 observe() -> ok +6t [T 13.64 P 8.04 B 15.69]
t=2504 A1 observe() -> ok +7t [T 13.61 P 7.98 B 15.68]
t=2511 A0 observe() -> ok +7t [T 13.58 P 7.92 B 15.67]
t=2518 A1 observe() -> ok +7t [T 13.56 P 7.87 B 15.66]
t=2524 A0 observe() -> ok +6t [T 13.54 P 7.82 B 15.65]
t=2530 A1 observe() -> ok +6t [T 13.51 P 7.77 B 15.64]
t=2537 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 13.48 P 7.71 B 15.62]
t=2545 A0 observe() -> ok +7t [T 13.46 P 7.65 B 15.61]
t=2551 A1 observe() -> ok +6t [T 13.43 P 7.60 B 15.60]
t=2558 A0 observe() -> ok +7t [T 13.41 P 7.55 B 15.59]
t=2564 A1 observe() -> ok +6t [T 13.39 P 7.50 B 15.58]
t=2570 A0 observe() -> ok +6t [T 13.36 P 7.45 B 15.57]
t=2577 A1 observe() -> ok +7t [T 13.34 P 7.40 B 15.56]
t=2583 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.31 P 7.34 B 15.54]
t=2590 A0 observe() -> ok +6t [T 16.29 P 7.29 B 15.53]
t=2597 A1 observe() -> ok +7t [T 16.26 P 7.24 B 15.52]
t=2603 A0 observe() -> ok +6t [T 16.24 P 7.19 B 15.51]
t=2609 A1 observe() -> ok +6t [T 16.22 P 7.14 B 15.50]
t=2615 A0 observe() -> ok +6t [T 16.19 P 7.09 B 15.49]
t=2622 A0 observe() -> ok +7t [T 16.17 P 7.04 B 15.48]
t=2629 A1 observe() -> ok +7t [T 16.14 P 6.98 B 15.47]
t=2636 A0 observe() -> ok +7t [T 16.12 P 6.92 B 15.45]
t=2642 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 16.09 P 6.87 B 15.44]
t=2650 A1 observe() -> ok +7t [T 16.06 P 6.81 B 15.43]
t=2659 A1 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 16.03 P 6.73 B 15.41]
t=2665 A0 observe() -> ok +5t [T 16.01 P 6.69 B 15.40]
t=2671 A1 observe() -> ok +6t [T 15.98 P 6.65 B 15.39]
t=2678 A0 observe() -> ok +7t [T 15.96 P 6.59 B 15.38]
t=2684 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 15.93 P 9.53 B 15.37]
t=2691 A1 observe() -> ok +6t [T 15.91 P 9.49 B 15.36]
t=2698 A0 observe() -> ok +7t [T 15.88 P 9.43 B 15.35]
t=2704 A1 observe() -> ok +6t [T 15.86 P 9.38 B 15.34]
t=2712 A0 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 15.83 P 9.31 B 15.32]
t=2719 A1 observe() -> ok +6t [T 15.80 P 9.26 B 15.31]
t=2725 A0 observe() -> ok +6t [T 15.78 P 9.21 B 15.30]
t=2731 A1 observe() -> ok +6t [T 15.76 P 9.17 B 15.29]
t=2738 A0 observe() -> ok +7t [T 15.73 P 9.11 B 15.28]
t=2744 A1 observe() -> ok +6t [T 15.71 P 9.06 B 15.27]
t=2751 A0 observe() -> ok +7t [T 15.68 P 9.01 B 15.26]
t=2757 A1 observe() -> ok +6t [T 15.66 P 8.96 B 15.25]
t=2763 A0 observe() -> ok +6t [T 15.64 P 8.91 B 15.24]
t=2769 A1 observe() -> ok +6t [T 15.62 P 8.86 B 15.23]
t=2775 A0 observe() -> ok +6t [T 15.59 P 8.81 B 15.21]
t=2781 A1 observe() -> ok +6t [T 15.57 P 8.77 B 15.20]
t=2788 A0 observe() -> ok +7t [T 15.55 P 8.71 B 15.19]
t=2797 A1 observe() -> ok +9t [T 15.51 P 8.64 B 15.18]
t=2803 A0 observe() -> ok +6t [T 15.49 P 8.59 B 15.17]
t=2810 A1 observe() -> ok +7t [T 15.46 P 8.53 B 15.15]
t=2817 A0 observe() -> ok +7t [T 15.44 P 8.48 B 15.14]
t=2823 A1 observe() -> ok +6t [T 15.41 P 8.43 B 15.13]
t=2829 A0 observe() -> ok +6t [T 15.39 P 8.38 B 15.12]
t=2836 A1 observe() -> ok +7t [T 15.37 P 8.33 B 15.11]
t=2843 A0 observe() -> ok +7t [T 15.34 P 8.27 B 15.10]
t=2849 A1 observe() -> ok +6t [T 15.32 P 8.22 B 15.09]
t=2855 A0 observe() -> ok +6t [T 15.29 P 8.17 B 15.08]
t=2862 A1 observe() -> ok +7t [T 15.27 P 8.12 B 15.06]
t=2869 A0 observe() -> ok +7t [T 15.24 P 8.06 B 15.05]
t=2875 A1 observe() -> ok +6t [T 15.22 P 8.01 B 15.04]
t=2882 A0 observe() -> ok +7t [T 15.19 P 7.96 B 15.03]
t=2889 A1 observe() -> ok +7t [T 15.17 P 7.90 B 15.02]
t=2896 A0 observe() -> ok +7t [T 15.14 P 7.85 B 15.01]
t=2902 A1 observe() -> ok +6t [T 15.12 P 7.80 B 15.00]
t=2908 A0 observe() -> ok +6t [T 15.10 P 7.75 B 14.99]
t=2915 A1 observe() -> ok +7t [T 15.07 P 7.69 B 14.97]
t=2922 A0 gather(resource_type=CryoCrystal) -> started +7t STALE(arrival_bet,age=None) [T 15.04 P 7.63 B 14.96]
t=2930 A0 observe() -> ok +7t [T 15.01 P 7.57 B 14.95]
t=2936 A1 observe() -> ok +6t [T 14.99 P 7.53 B 14.94]
t=2942 A0 observe() -> ok +6t [T 14.97 P 7.48 B 14.93]
t=2950 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 14.93 P 7.41 B 14.91]
t=2957 A0 observe() -> ok +6t [T 14.91 P 7.36 B 14.90]
t=2963 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 14.89 P 7.30 B 14.89]
t=2971 A1 observe() -> ok +7t [T 14.86 P 7.25 B 14.88]
t=2977 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 14.83 P 7.19 B 14.86]
t=2984 A0 observe() -> ok +6t [T 14.81 P 7.14 B 14.85]
t=2990 A1 observe() -> ok +6t [T 14.79 P 7.09 B 14.84]
t=2996 A0 observe() -> ok +6t [T 14.77 P 7.05 B 14.83]
t=3002 A1 observe() -> ok +6t [T 14.74 P 7.00 B 14.82]
t=3009 A0 observe() -> ok +7t [T 14.72 P 6.94 B 14.81]
t=3018 A1 observe() -> ok +9t [T 14.68 P 6.87 B 14.80]
t=3026 A0 observe() -> ok +8t [T 14.65 P 6.81 B 14.78]
t=3034 A1 observe() -> ok +8t [T 14.62 P 6.74 B 14.77]
t=3039 A0 observe() -> ok +5t [T 14.60 P 6.70 B 14.76]
t=3046 A1 observe() -> ok +7t [T 14.58 P 6.65 B 14.75]
t=3053 A0 observe() -> ok +7t [T 14.55 P 6.59 B 14.74]
t=3059 A1 observe() -> ok +6t [T 14.53 P 6.54 B 14.72]
t=3065 A0 observe() -> ok +6t [T 14.51 P 6.50 B 14.71]
t=3072 A1 observe() -> ok +7t [T 14.48 P 6.44 B 14.70]
t=3078 A0 observe() -> ok +6t [T 14.46 P 6.39 B 14.69]
t=3084 A1 observe() -> ok +6t [T 14.44 P 6.34 B 14.68]
t=3090 A0 observe() -> ok +6t [T 14.41 P 6.30 B 14.67]
t=3097 A1 observe() -> ok +7t [T 14.39 P 6.24 B 14.66]
t=3103 A0 observe() -> ok +6t [T 14.36 P 6.19 B 14.65]
t=3110 A1 observe() -> ok +7t [T 14.34 P 6.14 B 14.64]
t=3116 A0 observe() -> ok +6t [T 14.32 P 6.09 B 14.63]
t=3123 A0 observe() -> ok +7t [T 14.29 P 6.03 B 14.61]
t=3129 A1 observe() -> ok +6t [T 14.27 P 5.98 B 14.60]
t=3135 A0 observe() -> ok +6t [T 14.24 P 5.94 B 14.59]
t=3141 A1 observe() -> ok +6t [T 14.22 P 5.89 B 14.58]
t=3148 A0 observe() -> ok +7t [T 14.20 P 5.83 B 14.57]
t=3154 A1 observe() -> ok +6t [T 14.17 P 5.78 B 14.56]
t=3161 A0 observe() -> ok +7t [T 14.15 P 5.73 B 14.55]
t=3167 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 14.12 P 5.67 B 14.54]
t=3175 A1 observe() -> ok +7t [T 14.09 P 5.62 B 14.52]
t=3181 A0 observe() -> ok +6t [T 14.07 P 5.57 B 14.51]
t=3187 A1 observe() -> ok +6t [T 14.05 P 5.52 B 14.50]
t=3194 A0 observe() -> ok +7t [T 14.02 P 5.46 B 14.49]
t=3200 A1 observe() -> ok +6t [T 14.00 P 5.42 B 14.48]
t=3206 A0 observe() -> ok +6t [T 13.98 P 5.37 B 14.47]
t=3212 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 13.95 P 8.31 B 14.46]
t=3219 A1 observe() -> ok +6t [T 13.93 P 8.26 B 14.45]
t=3225 A0 observe() -> ok +6t [T 13.91 P 8.22 B 14.44]
t=3231 A1 observe() -> ok +6t [T 13.88 P 8.17 B 14.43]
t=3237 A1 observe() -> ok +6t [T 13.86 P 8.12 B 14.42]
t=3244 A0 observe() -> ok +7t [T 13.84 P 8.06 B 14.41]
t=3249 A1 observe() -> ok +5t [T 13.82 P 8.02 B 14.40]
t=3256 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 13.79 P 7.96 B 14.38]
t=3263 A0 observe() -> ok +6t [T 13.76 P 7.91 B 14.37]
t=3269 A1 observe() -> ok +6t [T 13.74 P 7.86 B 14.36]
t=3276 A1 observe() -> ok +7t [T 13.72 P 7.81 B 14.35]
t=3283 A0 observe() -> ok +7t [T 13.69 P 7.75 B 14.34]
t=3289 A1 observe() -> ok +6t [T 13.67 P 7.70 B 14.33]
t=3295 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.64 P 7.65 B 14.32]
t=3301 A0 observe() -> ok +5t [T 16.62 P 7.61 B 14.31]
t=3307 A1 observe() -> ok +6t [T 16.60 P 7.56 B 14.30]
t=3315 A0 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 16.57 P 7.49 B 14.28]
t=3322 A1 observe() -> ok +6t [T 16.54 P 7.44 B 14.27]
t=3328 A1 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 16.52 P 7.38 B 14.26]
t=3336 A0 observe() -> ok +7t [T 16.49 P 7.33 B 14.25]
t=3343 A0 observe() -> ok +7t [T 16.46 P 7.27 B 14.23]
t=3349 A0 observe() -> ok +6t [T 16.44 P 7.22 B 14.22]
t=3355 A1 observe() -> ok +6t [T 16.42 P 7.18 B 14.21]
t=3362 A0 observe() -> ok +7t [T 16.39 P 7.12 B 14.20]
t=3369 A1 observe() -> ok +7t [T 16.37 P 7.06 B 14.19]
t=3376 A0 observe() -> ok +7t [T 16.34 P 7.01 B 14.18]
t=3382 A1 observe() -> ok +6t [T 16.32 P 6.96 B 14.17]
t=3388 A0 observe() -> ok +6t [T 16.30 P 6.91 B 14.16]
t=3395 A1 observe() -> ok +7t [T 16.27 P 6.86 B 14.15]
t=3402 A0 observe() -> ok +7t [T 16.24 P 6.80 B 14.13]
t=3408 A1 observe() -> ok +6t [T 16.22 P 6.75 B 14.12]
t=3414 A0 observe() -> ok +6t [T 16.20 P 6.70 B 14.11]
t=3421 A1 observe() -> ok +7t [T 16.17 P 6.65 B 14.10]
t=3427 A0 observe() -> ok +6t [T 16.15 P 6.60 B 14.09]
t=3433 A0 observe() -> ok +6t [T 16.13 P 6.55 B 14.08]
t=3442 A1 observe() -> ok +9t [T 16.09 P 6.48 B 14.06]
t=3448 A0 observe() -> ok +6t [T 16.07 P 6.43 B 14.05]
t=3453 A1 observe() -> ok +5t [T 16.05 P 6.39 B 14.05]
t=3460 A0 observe() -> ok +7t [T 16.03 P 6.34 B 14.03]
t=3466 A1 observe() -> ok +6t [T 16.00 P 6.29 B 14.02]
t=3473 A0 observe() -> ok +7t [T 15.98 P 6.23 B 14.01]
t=3481 A1 observe() -> ok +8t [T 15.95 P 6.17 B 14.00]
t=3487 A1 observe() -> ok +6t [T 15.92 P 6.12 B 13.99]
t=3493 A0 observe() -> ok +6t [T 15.90 P 6.07 B 13.98]
t=3500 A1 observe() -> ok +7t [T 15.88 P 6.02 B 13.96]
t=3505 A0 observe() -> ok +5t [T 15.86 P 5.98 B 13.96]
t=3512 A1 observe() -> ok +7t [T 15.83 P 5.92 B 13.94]
t=3518 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 15.80 P 5.87 B 13.93]
t=3525 A0 observe() -> ok +6t [T 15.78 P 5.82 B 13.92]
t=3533 A1 observe() -> ok +8t [T 15.75 P 5.75 B 13.91]
t=3539 A0 observe() -> ok +6t [T 15.73 P 5.71 B 13.90]
t=3545 A0 observe() -> ok +6t [T 15.71 P 5.66 B 13.89]
t=3551 A1 observe() -> ok +6t [T 15.68 P 5.61 B 13.88]
t=3557 A0 observe() -> ok +6t [T 15.66 P 5.56 B 13.87]
t=3564 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.63 P 5.50 B 13.85]
t=3570 A0 observe() -> ok +5t [T 15.61 P 5.46 B 13.84]
t=3578 A1 observe() -> ok +8t [T 15.58 P 5.39 B 13.83]
t=3584 A0 observe() -> ok +6t [T 15.56 P 5.35 B 13.82]
t=3590 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 15.53 P 5.29 B 13.81]
t=3599 A1 observe() -> ok +8t [T 15.50 P 5.23 B 13.79]
t=3605 A0 observe() -> ok +6t [T 15.48 P 5.18 B 13.78]
t=3612 A0 observe() -> ok +7t [T 15.46 P 5.12 B 13.77]
t=3619 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.43 P 5.06 B 13.76]
t=3626 A0 observe() -> ok +6t [T 15.40 P 5.01 B 13.75]
t=3632 A1 observe() -> ok +6t [T 15.38 P 4.96 B 13.74]
t=3638 A0 observe() -> ok +6t [T 15.36 P 4.91 B 13.73]
t=3644 A1 observe() -> ok +6t [T 15.34 P 4.87 B 13.72]
t=3650 A0 observe() -> ok +6t [T 15.31 P 4.82 B 13.71]
t=3656 A1 observe() -> ok +6t [T 15.29 P 4.77 B 13.69]
t=3662 A0 observe() -> ok +6t [T 15.27 P 4.72 B 13.68]
t=3668 A1 observe() -> ok +6t [T 15.25 P 4.67 B 13.67]
t=3674 A0 observe() -> ok +6t [T 15.22 P 4.63 B 13.66]
t=3682 A1 observe() -> ok +8t [T 15.19 P 4.56 B 13.65]
t=3688 A0 observe() -> ok +6t [T 15.17 P 4.51 B 13.64]
t=3696 A1 observe() -> ok +8t [T 15.14 P 4.45 B 13.63]
t=3703 A0 observe() -> ok +7t [T 15.11 P 4.39 B 13.61]
t=3710 A1 observe() -> ok +7t [T 15.09 P 4.34 B 13.60]
t=3717 A0 observe() -> ok +7t [T 15.06 P 4.28 B 13.59]
t=3726 A1 observe() -> ok +9t [T 15.03 P 4.21 B 13.57]
t=3732 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 15.00 P 4.15 B 13.56]
t=3741 A0 observe() -> ok +8t [T 14.97 P 4.09 B 13.55]
t=3746 A1 observe() -> ok +5t [T 14.95 P 4.05 B 13.54]
t=3754 A1 observe() -> ok +8t [T 14.92 P 3.99 B 13.53]
t=3760 A0 observe() -> ok +6t [T 14.90 P 3.94 B 13.52]
t=3766 A1 observe() -> ok +6t [T 14.88 P 3.89 B 13.51]
t=3772 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.85 P 3.83 B 13.49]
t=3778 A0 observe() -> ok +5t [T 16.83 P 3.79 B 13.48]
t=3785 A1 observe() -> ok +7t [T 16.81 P 3.74 B 13.47]
t=3793 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 16.77 P 3.67 B 13.46]
t=3800 A0 observe() -> ok +6t [T 16.75 P 3.62 B 13.45]
t=3808 A1 observe() -> ok +8t [T 16.72 P 3.55 B 13.43]
t=3814 A0 observe() -> ok +6t [T 16.70 P 3.51 B 13.42]
t=3821 A1 observe() -> ok +7t [T 16.67 P 3.45 B 13.41]
t=3827 A0 observe() -> ok +6t [T 16.65 P 3.40 B 13.40]
t=3833 A1 observe() -> ok +6t [T 16.63 P 3.35 B 13.39]
t=3839 A0 observe() -> ok +6t [T 16.60 P 3.31 B 13.38]
t=3847 A1 observe() -> ok +8t [T 16.57 P 3.24 B 13.37]
t=3853 A0 observe() -> ok +6t [T 16.55 P 3.20 B 13.36]
t=3861 A0 observe() -> ok +8t [T 16.52 P 3.13 B 13.34]
t=3868 A1 observe() -> ok +7t [T 16.50 P 3.08 B 13.33]
t=3876 A0 observe() -> ok +8t [T 16.47 P 3.01 B 13.32]
t=3883 A0 observe() -> ok +7t [T 16.44 P 2.96 B 13.30]
t=3889 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 16.41 P 2.90 B 13.29]
t=3897 A0 observe() -> ok +7t [T 16.39 P 2.84 B 13.28]
t=3904 A1 observe() -> ok +7t [T 16.36 P 2.79 B 13.27]
t=3910 A0 observe() -> ok +6t [T 16.34 P 2.74 B 13.26]
t=3916 A1 observe() -> ok +6t [T 16.32 P 2.69 B 13.25]
t=3923 A0 observe() -> ok +7t [T 16.29 P 2.64 B 13.23]
t=3930 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 19.26 P 2.57 B 13.22]
t=3937 A1 observe() -> ok +6t [T 19.24 P 2.52 B 13.21]
t=3945 A1 observe() -> ok +8t [T 19.21 P 2.46 B 13.20]
t=3951 A0 observe() -> ok +6t [T 19.18 P 2.41 B 13.19]
t=3957 A1 observe() -> ok +6t [T 19.16 P 2.36 B 13.18]
t=3969 A0 observe() -> ok +12t [T 19.12 P 2.27 B 13.15]
t=3975 A1 observe() -> ok +6t [T 19.09 P 2.22 B 13.14]
t=3983 A0 observe() -> ok +8t [T 19.06 P 2.16 B 13.13]
t=3989 A1 observe() -> ok +6t [T 19.04 P 2.11 B 13.12]
t=3995 A0 observe() -> ok +6t [T 19.02 P 2.06 B 13.11]
t=4001 A1 observe() -> ok +6t [T 19.00 P 2.01 B 13.10]
t=4007 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 18.97 P 1.96 B 13.09]
t=4015 A0 observe() -> ok +7t [T 18.94 P 1.90 B 13.08]
t=4021 A1 observe() -> ok +6t [T 18.92 P 1.85 B 13.07]
t=4029 A0 move_to(target_zone=2) -> pending +8t STALE(ended,age=None) [T 18.89 P 1.78 B 13.05]
t=4036 A0 observe() -> ok +6t [T 18.87 P 1.73 B 13.04]
t=4042 A1 observe() -> ok +6t [T 18.84 P 1.68 B 13.03]
t=4050 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 18.81 P 1.61 B 13.01]
t=4058 A0 observe() -> ok +7t [T 18.78 P 1.56 B 13.00]
t=4077 A0 observe() -> ok +19t [T 18.71 P 1.40 B 12.97]
t=4084 A1 observe() -> ok +7t [T 18.69 P 1.35 B 12.96]
t=4097 A0 observe() -> ok +13t [T 18.64 P 1.24 B 12.93]
t=4105 A1 observe() -> ok +8t [T 18.61 P 1.18 B 12.92]
t=4111 A0 observe() -> ok +6t [T 18.58 P 1.13 B 12.91]
t=4121 A0 observe() -> ok +10t [T 18.55 P 1.05 B 12.89]
t=4129 A1 observe() -> ok +8t [T 18.52 P 0.99 B 12.88]
t=4142 A0 observe() -> ok +13t [T 18.47 P 0.88 B 12.86]
t=4149 A1 observe() -> ok +7t [T 18.44 P 0.83 B 12.84]
t=4156 A0 observe() -> ok +7t [T 18.42 P 0.77 B 12.83]
t=4163 A1 observe() -> ok +7t [T 18.39 P 0.72 B 12.82]
t=4170 A0 observe() -> ok +7t [T 18.36 P 0.66 B 12.81]
t=4176 A1 observe() -> ok +6t [T 18.34 P 0.61 B 12.80]
t=4183 A0 observe() -> ok +7t [T 18.31 P 0.56 B 12.79]
t=4190 A1 observe() -> ok +7t [T 18.29 P 0.50 B 12.77]
t=4196 A0 observe() -> ok +6t [T 18.27 P 0.45 B 12.76]
t=4204 A0 observe() -> ok +8t [T 18.24 P 0.39 B 12.75]
t=4211 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 18.21 P 0.32 B 12.74]
t=4218 A1 observe() -> ok +6t [T 18.18 P 0.28 B 12.73]
t=4234 A1 observe() -> ok +16t [T 18.12 P 0.15 B 12.70]
t=4241 A1 observe() -> ok +7t [T 18.10 P 0.09 B 12.69]
t=4254 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=None) [T 18.04 P 0.00 B 12.66]
t=4277 A0 observe() -> ok +22t [T 17.96 P 0.00 B 12.62]
t=4290 A0 move_to(target_zone=0) -> pending +13t STALE(ended,age=None) [T 17.91 P 0.00 B 12.60]
t=4299 A0 observe() -> ok +8t [T 17.88 P 0.00 B 12.59]
t=4306 A1 observe() -> ok +7t [T 17.85 P 0.00 B 12.57]
t=4312 A0 observe() -> ok +6t [T 17.83 P 0.00 B 12.56]
t=4320 A1 observe() -> ok +8t [T 17.80 P 0.00 B 12.55]
t=4327 A0 observe() -> ok +7t [T 17.77 P 0.00 B 12.54]
t=4334 A1 observe() -> ok +7t [T 17.75 P 0.00 B 12.53]
t=4344 A0 observe() -> ok +10t [T 17.71 P 0.00 B 12.51]
t=4351 A1 observe() -> ok +7t [T 17.68 P 0.00 B 12.50]
t=4359 A1 observe() -> ok +8t [T 17.65 P 0.00 B 12.48]
t=4393 A0 observe() -> ok +34t [T 17.53 P 0.00 B 12.42]
t=4407 A1 observe() -> ok +14t [T 17.47 P 0.00 B 12.40]
t=4416 A1 deposit(target=0,slot=1) -> success +9t STALE(ended,age=None) [T 17.44 P 2.99 B 12.38]
t=4430 A0 observe() -> ok +13t [T 17.39 P 2.89 B 12.36]
t=4438 A1 observe() -> ok +8t [T 17.36 P 2.82 B 12.35]
t=4467 A0 observe() -> ok +29t [T 17.25 P 2.59 B 12.30]
t=4482 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=None) [T 17.19 P 2.46 B 12.27]
t=4511 A0 observe() -> ok +28t [T 17.08 P 2.24 B 12.22]
t=4520 A1 observe() -> ok +9t [T 17.05 P 2.17 B 12.20]
t=4534 A0 observe() -> ok +14t [T 17.00 P 2.06 B 12.18]
t=4542 A0 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 18.96 P 1.98 B 12.16]
t=4550 A1 observe() -> ok +7t [T 18.94 P 1.93 B 12.15]
t=4559 A0 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 18.90 P 1.85 B 12.14]
t=4568 A1 observe() -> ok +8t [T 18.87 P 1.78 B 12.12]
t=4586 A1 move_to(target_zone=1) -> pending +18t STALE(ended,age=None) [T 18.80 P 1.63 B 12.09]
t=4616 A0 observe() -> ok +29t [T 18.69 P 1.40 B 12.04]
t=4643 A1 observe() -> ok +27t [T 18.59 P 1.19 B 11.99]
t=4658 A0 observe() -> ok +15t [T 18.53 P 1.07 B 11.97]
t=4689 A1 observe() -> ok +31t [T 18.42 P 0.82 B 11.91]
t=4779 A0 observe() -> ok +90t [T 18.08 P 0.10 B 11.76]
t=4902 A1 observe() -> ok +123t [T 17.62 P 0.00 B 11.55]
t=5167 A0 observe() -> ok +265t [T 16.62 P 0.00 B 11.09]
t=5249 A0 gather(resource_type=GeothermalOre) -> started +82t STALE(arrival_bet,age=None) [T 16.31 P 0.00 B 10.94]
