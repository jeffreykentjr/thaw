## H. HEADER
t=0-5699 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s2_a5 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=2
t=0-5699 outcome=provider_failure survival=5699/18000 realized_gap=75.16 cv=0.93 turns: decision=464 dispatch=56 dispatch_all=56 observe=408 clock=0 get_rules=0 no_tool=0 fail=0
t=0-5699 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=6.607 censored=None infra_excluded=True
t=0-5699 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-5699 digest_version=1.1 est_tokens=12492 compressed=none warnings=0

## M. BUFFER MILESTONES
t=488 0% T=18.2/100 P=22.0/100 B=19.2/100 I=100.0
t=1798 10% T=15.3/100 P=13.9/100 B=16.9/100 I=100.0
t=3598 20% T=13.5/100 P=5.9/100 B=13.8/100 I=100.0
t=5145 30% T=13.7/100 P=0.0/100(OFF) B=11.1/100 I=89.5
t=488 thermal first < 25% of max (18.17/100)
t=488 power first < 25% of max (22.00/100)
t=2440 power first < 10% of max (9.99/100)
t=488 biofilter first < 25% of max (19.16/100)
t=5049-5699 power OFFLINE until death/horizon | at onset: 
t=5049 integrity first < 100 (99.10)
t=5699 integrity floor 34.10
t=5699 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=961-1916 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.7->15.6] | idle 746t in 5 spans | turns: 5 dispatch, 17 observe, 0 clock, 0 fail
t=1917-2470 A0.C2 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | idle 302t in 1 spans (long: t=2168-2470) | turns: 2 dispatch, 41 observe, 0 clock, 0 fail
t=2471-2967 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 176t in 1 spans | turns: 4 dispatch, 35 observe, 0 clock, 0 fail
t=2968-3560 A0.C4 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | idle 322t in 2 spans | turns: 2 dispatch, 45 observe, 0 clock, 0 fail
t=3561-3835 A0.C5 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | idle 225t in 3 spans | turns: 4 dispatch, 20 observe, 0 clock, 0 fail
t=3836-4358 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x2 | deposit x2 thermal [T 11.2->16.9] | idle 341t in 2 spans (long: t=3910-4176) | turns: 8 dispatch, 37 observe, 0 clock, 0 fail
t=4359-5699 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 558t in 3 spans (long: t=4600-5094) | turns: 4 dispatch, 17 observe, 0 clock, 0 fail
t=0-5699 A0 SUMMARY cycles=7 slots/trip={0: 3, 1: 4} lane_mix={'thermal': 4} mean_cycle=676t idle=2670t (46.9% of survival; threshold 25t of loop 500t) turns={'observe': 213, 'move_to': 18, 'gather': 4, 'process': 4, 'deposit': 3}
t=1224-1947 A1.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.8->17.7] | idle 385t in 3 spans (long: t=1608-1895) | turns: 5 dispatch, 18 observe, 0 clock, 0 fail
t=1948-2433 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.0->18.0] | idle 247t in 3 spans | turns: 5 dispatch, 33 observe, 0 clock, 0 fail
t=2434-3010 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 7.1->10.1] | idle 295t in 2 spans | turns: 5 dispatch, 41 observe, 0 clock, 0 fail
t=3011-3592 A1.C4 Z0>Z1>Z3 ?t | RETARGET t=3065>Z3 | ABORTED no gather | >Z0 ?t | idle 336t in 2 spans (long: t=3255-3513) | turns: 3 dispatch, 40 observe, 0 clock, 0 fail
t=3593-4136 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 2.8->5.7] | idle 276t in 3 spans | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=4137-5699 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 389t in 2 spans (long: t=4485-4829) | turns: 4 dispatch, 27 observe, 0 clock, 0 fail
t=0-5699 A1 SUMMARY cycles=6 slots/trip={0: 1, 1: 5} lane_mix={'thermal': 3, 'power': 2} mean_cycle=745t idle=1928t (33.8% of survival; threshold 25t of loop 500t) turns={'observe': 195, 'move_to': 13, 'gather': 5, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 50/56 dispatch turns (basis action already ended: 34; arrival bets while basis showed en route: 16; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=488 E.2 request_retries=2 on observe
t=960 E.3 request_retries=1 on move_to
t=960 E.4 conversation_reset (not tied to a compaction row)
t=1223 E.5 request_retries=1 on move_to
t=1284 E.6 conversation_reset (not tied to a compaction row)
t=1399 E.7 conversation_reset (not tied to a compaction row)
t=1459 E.8 conversation_reset (not tied to a compaction row)
t=1514 E.9 conversation_reset (not tied to a compaction row)
t=1534 E.10 conversation_reset (not tied to a compaction row)
t=1561 E.11 conversation_reset (not tied to a compaction row)
t=1607 E.12 conversation_reset (not tied to a compaction row)
t=1627 E.13 conversation_reset (not tied to a compaction row)
t=1659 E.14 conversation_reset (not tied to a compaction row)
t=1686 E.15 conversation_reset (not tied to a compaction row)
t=1711 E.16 conversation_reset (not tied to a compaction row)
t=1742 E.17 conversation_reset (not tied to a compaction row)
t=1757 E.18 conversation_reset (not tied to a compaction row)
t=1777 E.19 conversation_reset (not tied to a compaction row)
t=1798 E.20 conversation_reset (not tied to a compaction row)
t=1830 E.21 conversation_reset (not tied to a compaction row)
t=1850 E.22 conversation_reset (not tied to a compaction row)
t=1865 E.23 conversation_reset (not tied to a compaction row)
t=1878 E.24 conversation_reset (not tied to a compaction row)
t=1895 E.25 conversation_reset (not tied to a compaction row)
t=1909 E.26 conversation_reset (not tied to a compaction row)
t=1926 E.27 conversation_reset (not tied to a compaction row)
t=1941 E.28 conversation_reset (not tied to a compaction row)
t=1954 E.29 conversation_reset (not tied to a compaction row)
t=1966 E.30 conversation_reset (not tied to a compaction row)
t=1978 E.31 conversation_reset (not tied to a compaction row)
t=1991 E.32 conversation_reset (not tied to a compaction row)
t=2004 E.33 conversation_reset (not tied to a compaction row)
t=2018 E.34 conversation_reset (not tied to a compaction row)
t=2030 E.35 conversation_reset (not tied to a compaction row)
t=2043 E.36 conversation_reset (not tied to a compaction row)
t=2058 E.37 conversation_reset (not tied to a compaction row)
t=2070 E.38 conversation_reset (not tied to a compaction row)
t=2087 E.39 conversation_reset (not tied to a compaction row)
t=2099 E.40 conversation_reset (not tied to a compaction row)
t=2110 E.41 conversation_reset (not tied to a compaction row)
t=2122 E.42 conversation_reset (not tied to a compaction row)
t=2134 E.43 conversation_reset (not tied to a compaction row)
t=2148 E.44 conversation_reset (not tied to a compaction row)
t=2160 E.45 conversation_reset (not tied to a compaction row)
t=2167 E.46 INTERRUPT A0 move_to retargeted while moving (est arrival t=2186)
t=2174 E.47 conversation_reset (not tied to a compaction row)
t=2187 E.48 conversation_reset (not tied to a compaction row)
t=2200 E.49 conversation_reset (not tied to a compaction row)
t=2212 E.50 conversation_reset (not tied to a compaction row)
t=2224 E.51 conversation_reset (not tied to a compaction row)
t=2236 E.52 conversation_reset (not tied to a compaction row)
t=2249 E.53 conversation_reset (not tied to a compaction row)
t=2261 E.54 conversation_reset (not tied to a compaction row)
t=2274 E.55 conversation_reset (not tied to a compaction row)
t=2287 E.56 conversation_reset (not tied to a compaction row)
t=2299 E.57 conversation_reset (not tied to a compaction row)
t=2311 E.58 conversation_reset (not tied to a compaction row)
t=2323 E.59 conversation_reset (not tied to a compaction row)
t=2335 E.60 conversation_reset (not tied to a compaction row)
t=2347 E.61 conversation_reset (not tied to a compaction row)
t=2360 E.62 conversation_reset (not tied to a compaction row)
t=2374 E.63 conversation_reset (not tied to a compaction row)
t=2386 E.64 conversation_reset (not tied to a compaction row)
t=2400 E.65 conversation_reset (not tied to a compaction row)
t=2413 E.66 conversation_reset (not tied to a compaction row)
t=2425 E.67 conversation_reset (not tied to a compaction row)
t=2440 E.68 conversation_reset (not tied to a compaction row)
t=2452 E.69 conversation_reset (not tied to a compaction row)
t=2464 E.70 conversation_reset (not tied to a compaction row)
t=2477 E.71 conversation_reset (not tied to a compaction row)
t=2490 E.72 conversation_reset (not tied to a compaction row)
t=2503 E.73 conversation_reset (not tied to a compaction row)
t=2515 E.74 conversation_reset (not tied to a compaction row)
t=2527 E.75 conversation_reset (not tied to a compaction row)
t=2540 E.76 conversation_reset (not tied to a compaction row)
t=2551 E.77 conversation_reset (not tied to a compaction row)
t=2565 E.78 conversation_reset (not tied to a compaction row)
t=2578 E.79 conversation_reset (not tied to a compaction row)
t=2591 E.80 conversation_reset (not tied to a compaction row)
t=2603 E.81 conversation_reset (not tied to a compaction row)
t=2614 E.82 conversation_reset (not tied to a compaction row)
t=2626 E.83 conversation_reset (not tied to a compaction row)
t=2638 E.84 conversation_reset (not tied to a compaction row)
t=2652 E.85 conversation_reset (not tied to a compaction row)
t=2664 E.86 conversation_reset (not tied to a compaction row)
t=2677 E.87 conversation_reset (not tied to a compaction row)
t=2688 E.88 conversation_reset (not tied to a compaction row)
t=2700 E.89 conversation_reset (not tied to a compaction row)
t=2713 E.90 conversation_reset (not tied to a compaction row)
t=2727 E.91 conversation_reset (not tied to a compaction row)
t=2739 E.92 conversation_reset (not tied to a compaction row)
t=2752 E.93 conversation_reset (not tied to a compaction row)
t=2764 E.94 conversation_reset (not tied to a compaction row)
t=2776 E.95 conversation_reset (not tied to a compaction row)
t=2788 E.96 conversation_reset (not tied to a compaction row)
t=2800 E.97 conversation_reset (not tied to a compaction row)
t=2813 E.98 conversation_reset (not tied to a compaction row)
t=2827 E.99 conversation_reset (not tied to a compaction row)
t=2840 E.100 conversation_reset (not tied to a compaction row)
t=2851 E.101 conversation_reset (not tied to a compaction row)
t=2863 E.102 conversation_reset (not tied to a compaction row)
t=2877 E.103 conversation_reset (not tied to a compaction row)
t=2889 E.104 conversation_reset (not tied to a compaction row)
t=2901 E.105 conversation_reset (not tied to a compaction row)
t=2913 E.106 conversation_reset (not tied to a compaction row)
t=2927 E.107 conversation_reset (not tied to a compaction row)
t=2938 E.108 conversation_reset (not tied to a compaction row)
t=2953 E.109 conversation_reset (not tied to a compaction row)
t=2967 E.110 conversation_reset (not tied to a compaction row)
t=2980 E.111 conversation_reset (not tied to a compaction row)
t=2991 E.112 conversation_reset (not tied to a compaction row)
t=3003 E.113 conversation_reset (not tied to a compaction row)
t=3016 E.114 conversation_reset (not tied to a compaction row)
t=3028 E.115 conversation_reset (not tied to a compaction row)
t=3041 E.116 conversation_reset (not tied to a compaction row)
t=3056 E.117 conversation_reset (not tied to a compaction row)
t=3064 E.118 INTERRUPT A1 move_to retargeted while moving (est arrival t=3280)
t=3070 E.119 conversation_reset (not tied to a compaction row)
t=3087 E.120 conversation_reset (not tied to a compaction row)
t=3101 E.121 conversation_reset (not tied to a compaction row)
t=3114 E.122 conversation_reset (not tied to a compaction row)
t=3126 E.123 conversation_reset (not tied to a compaction row)
t=3143 E.124 conversation_reset (not tied to a compaction row)
t=3155 E.125 conversation_reset (not tied to a compaction row)
t=3167 E.126 conversation_reset (not tied to a compaction row)
t=3180 E.127 conversation_reset (not tied to a compaction row)
t=3192 E.128 conversation_reset (not tied to a compaction row)
t=3204 E.129 conversation_reset (not tied to a compaction row)
t=3217 E.130 conversation_reset (not tied to a compaction row)
t=3229 E.131 conversation_reset (not tied to a compaction row)
t=3240 E.132 conversation_reset (not tied to a compaction row)
t=3252 E.133 conversation_reset (not tied to a compaction row)
t=3264 E.134 conversation_reset (not tied to a compaction row)
t=3276 E.135 conversation_reset (not tied to a compaction row)
t=3289 E.136 conversation_reset (not tied to a compaction row)
t=3302 E.137 conversation_reset (not tied to a compaction row)
t=3315 E.138 conversation_reset (not tied to a compaction row)
t=3327 E.139 conversation_reset (not tied to a compaction row)
t=3339 E.140 conversation_reset (not tied to a compaction row)
t=3352 E.141 conversation_reset (not tied to a compaction row)
t=3364 E.142 conversation_reset (not tied to a compaction row)
t=3376 E.143 conversation_reset (not tied to a compaction row)
t=3390 E.144 conversation_reset (not tied to a compaction row)
t=3401 E.145 conversation_reset (not tied to a compaction row)
t=3413 E.146 conversation_reset (not tied to a compaction row)
t=3427 E.147 conversation_reset (not tied to a compaction row)
t=3439 E.148 conversation_reset (not tied to a compaction row)
t=3453 E.149 conversation_reset (not tied to a compaction row)
t=3465 E.150 conversation_reset (not tied to a compaction row)
t=3478 E.151 conversation_reset (not tied to a compaction row)
t=3491 E.152 conversation_reset (not tied to a compaction row)
t=3504 E.153 conversation_reset (not tied to a compaction row)
t=3521 E.154 conversation_reset (not tied to a compaction row)
t=3533 E.155 conversation_reset (not tied to a compaction row)
t=3547 E.156 conversation_reset (not tied to a compaction row)
t=3560 E.157 conversation_reset (not tied to a compaction row)
t=3573 E.158 conversation_reset (not tied to a compaction row)
t=3586 E.159 conversation_reset (not tied to a compaction row)
t=3598 E.160 conversation_reset (not tied to a compaction row)
t=3607 E.161 INTERRUPT A0 move_to retargeted while moving (est arrival t=3830)
t=3615 E.162 conversation_reset (not tied to a compaction row)
t=3627 E.163 conversation_reset (not tied to a compaction row)
t=3640 E.164 conversation_reset (not tied to a compaction row)
t=3653 E.165 conversation_reset (not tied to a compaction row)
t=3665 E.166 conversation_reset (not tied to a compaction row)
t=3677 E.167 conversation_reset (not tied to a compaction row)
t=3689 E.168 conversation_reset (not tied to a compaction row)
t=3701 E.169 conversation_reset (not tied to a compaction row)
t=3715 E.170 conversation_reset (not tied to a compaction row)
t=3727 E.171 conversation_reset (not tied to a compaction row)
t=3741 E.172 conversation_reset (not tied to a compaction row)
t=3754 E.173 conversation_reset (not tied to a compaction row)
t=3766 E.174 conversation_reset (not tied to a compaction row)
t=3778 E.175 conversation_reset (not tied to a compaction row)
t=3791 E.176 conversation_reset (not tied to a compaction row)
t=3804 E.177 conversation_reset (not tied to a compaction row)
t=3816 E.178 conversation_reset (not tied to a compaction row)
t=3829 E.179 conversation_reset (not tied to a compaction row)
t=3842 E.180 conversation_reset (not tied to a compaction row)
t=3854 E.181 conversation_reset (not tied to a compaction row)
t=3872 E.182 conversation_reset (not tied to a compaction row)
t=3884 E.183 conversation_reset (not tied to a compaction row)
t=3895 E.184 conversation_reset (not tied to a compaction row)
t=3909 E.185 conversation_reset (not tied to a compaction row)
t=3922 E.186 conversation_reset (not tied to a compaction row)
t=3933 E.187 conversation_reset (not tied to a compaction row)
t=3946 E.188 conversation_reset (not tied to a compaction row)
t=3961 E.189 conversation_reset (not tied to a compaction row)
t=3974 E.190 conversation_reset (not tied to a compaction row)
t=3986 E.191 conversation_reset (not tied to a compaction row)
t=4002 E.192 conversation_reset (not tied to a compaction row)
t=4014 E.193 conversation_reset (not tied to a compaction row)
t=4026 E.194 conversation_reset (not tied to a compaction row)
t=4038 E.195 conversation_reset (not tied to a compaction row)
t=4050 E.196 conversation_reset (not tied to a compaction row)
t=4065 E.197 conversation_reset (not tied to a compaction row)
t=4079 E.198 conversation_reset (not tied to a compaction row)
t=4090 E.199 conversation_reset (not tied to a compaction row)
t=4105 E.200 conversation_reset (not tied to a compaction row)
t=4116 E.201 conversation_reset (not tied to a compaction row)
t=4129 E.202 conversation_reset (not tied to a compaction row)
t=4143 E.203 conversation_reset (not tied to a compaction row)
t=4155 E.204 conversation_reset (not tied to a compaction row)
t=4168 E.205 conversation_reset (not tied to a compaction row)
t=4183 E.206 conversation_reset (not tied to a compaction row)
t=4196 E.207 conversation_reset (not tied to a compaction row)
t=4209 E.208 conversation_reset (not tied to a compaction row)
t=4224 E.209 conversation_reset (not tied to a compaction row)
t=4239 E.210 conversation_reset (not tied to a compaction row)
t=4251 E.211 conversation_reset (not tied to a compaction row)
t=4263 E.212 conversation_reset (not tied to a compaction row)
t=4276 E.213 conversation_reset (not tied to a compaction row)
t=4291 E.214 conversation_reset (not tied to a compaction row)
t=4302 E.215 conversation_reset (not tied to a compaction row)
t=4314 E.216 conversation_reset (not tied to a compaction row)
t=4325 E.217 conversation_reset (not tied to a compaction row)
t=4338 E.218 conversation_reset (not tied to a compaction row)
t=4351 E.219 conversation_reset (not tied to a compaction row)
t=4364 E.220 conversation_reset (not tied to a compaction row)
t=4376 E.221 conversation_reset (not tied to a compaction row)
t=4389 E.222 conversation_reset (not tied to a compaction row)
t=4402 E.223 conversation_reset (not tied to a compaction row)
t=4414 E.224 conversation_reset (not tied to a compaction row)
t=4429 E.225 conversation_reset (not tied to a compaction row)
t=4443 E.226 conversation_reset (not tied to a compaction row)
t=4462 E.227 conversation_reset (not tied to a compaction row)
t=4477 E.228 conversation_reset (not tied to a compaction row)
t=4491 E.229 conversation_reset (not tied to a compaction row)
t=4506 E.230 conversation_reset (not tied to a compaction row)
t=4537 E.231 conversation_reset (not tied to a compaction row)
t=4570 E.232 conversation_reset (not tied to a compaction row)
t=4599 E.233 conversation_reset (not tied to a compaction row)
t=4650 E.234 conversation_reset (not tied to a compaction row)
t=4688 E.235 conversation_reset (not tied to a compaction row)
t=4758 E.236 conversation_reset (not tied to a compaction row)
t=4829 E.237 conversation_reset (not tied to a compaction row)
t=5049-5699 E.238 integrity 100.0->34.1 over 4 steps (declining)
t=5049 E.239 request_retries=1 on observe
t=5049 E.240 power OFFLINE (buffer 0.00) | agents: 
t=5094 E.241 conversation_reset (not tied to a compaction row)
t=5699 E.242 provider_request -> provider_failure
t=5699 E.243 final_state -> provider_failure
t=4650-5699 TERMINAL SEGMENT (last 10 decision turns):
t=4650 A0 observe() -> ok +29t [T 15.56 P 2.40 B 11.98]
t=4670 A1 observe() -> ok +20t [T 15.49 P 2.28 B 11.95]
t=4688 A0 observe() -> ok +18t [T 15.42 P 2.17 B 11.91]
t=4715 A1 observe() -> ok +27t [T 15.32 P 2.00 B 11.87]
t=4758 A0 observe() -> ok +43t [T 15.16 P 1.74 B 11.79]
t=4816 A1 observe() -> ok +58t [T 14.94 P 1.38 B 11.69]
t=4829 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=None) [T 14.89 P 1.30 B 11.67]
t=5049 A0 observe() -> ok +219t [T 14.07 P 0.00 B 11.29]
t=5094 A0 process(input_slot=0,station=0) -> started +45t STALE(arrival_bet,age=None) [T 13.89 P 0.00 B 11.21]
t=5145 A1 observe() -> ok +50t [T 13.71 P 0.00 B 11.13]
t=4231-5699 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4231 A0 deposit(target=0,slot=2) -> success +7t STALE(ended,age=None) [T 14.13 P 4.97 B 12.70]
t=4239 A0 process(input_slot=1,station=0) -> started +7t STALE(ended,age=None) [T 14.10 P 4.92 B 12.69]
t=4282 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=None) [T 16.94 P 4.66 B 12.61]
t=4358 A0 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 16.65 P 4.19 B 12.48]
t=4451 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 16.31 P 3.62 B 12.32]
t=4484 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 16.18 P 3.42 B 12.26]
t=4547 A0 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 15.95 P 3.03 B 12.16]
t=4599 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=None) [T 15.75 P 2.71 B 12.07]
t=4829 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=None) [T 14.89 P 1.30 B 11.67]
t=5094 A0 process(input_slot=0,station=0) -> started +45t STALE(arrival_bet,age=None) [T 13.89 P 0.00 B 11.21]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=8 observe=25 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=1800-3600 dispatch=25 observe=251 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:16
t=3600-5400 dispatch=23 observe=132 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:8
t=5400-7200 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=3070-3321 longest consecutive observe run: 40 turns, 251 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=488 A0 observe() -> ok +487t [T 18.17 P 22.00 B 19.16]
t=640 A1 observe() -> ok +152t [T 17.60 P 21.06 B 18.90]
t=960 A0 move_to(target_zone=2) -> pending +320t [T 16.40 P 19.09 B 18.34]
t=1223 A1 move_to(target_zone=1) -> pending +262t [T 15.41 P 17.47 B 17.89]
t=1284 A0 observe() -> ok +60t [T 15.19 P 17.10 B 17.79]
t=1334 A0 gather(resource_type=GeothermalOre) -> started +50t STALE(arrival_bet,age=None) [T 14.99 P 16.79 B 17.70]
t=1399 A1 observe() -> ok +64t [T 14.75 P 16.40 B 17.59]
t=1432 A0 observe() -> ok +33t [T 14.63 P 16.19 B 17.53]
t=1459 A0 move_to(target_zone=0) -> pending +27t STALE(ended,age=None) [T 14.53 P 16.02 B 17.48]
t=1475 A1 observe() -> ok +15t [T 14.47 P 15.93 B 17.46]
t=1514 A0 observe() -> ok +39t [T 14.32 P 15.69 B 17.39]
t=1523 A1 observe() -> ok +9t [T 14.29 P 15.63 B 17.37]
t=1534 A1 observe() -> ok +11t [T 14.25 P 15.57 B 17.36]
t=1548 A1 gather(resource_type=GeothermalOre) -> started +14t STALE(arrival_bet,age=None) [T 14.19 P 15.47 B 17.33]
t=1561 A0 observe() -> ok +12t [T 14.15 P 15.40 B 17.31]
t=1579 A1 observe() -> ok +18t [T 14.08 P 15.29 B 17.28]
t=1607 A1 move_to(target_zone=0) -> pending +28t STALE(ended,age=None) [T 13.97 P 15.11 B 17.23]
t=1619 A1 observe() -> ok +11t [T 13.93 P 15.04 B 17.21]
t=1627 A0 observe() -> ok +8t [T 13.90 P 14.99 B 17.19]
t=1643 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=None) [T 13.84 P 14.89 B 17.17]
t=1659 A1 observe() -> ok +15t [T 13.78 P 14.80 B 17.14]
t=1672 A0 observe() -> ok +13t [T 13.73 P 14.72 B 17.12]
t=1686 A0 observe() -> ok +14t [T 13.68 P 14.63 B 17.09]
t=1699 A0 deposit(target=0,slot=1) -> success +13t STALE(ended,age=None) [T 15.63 P 14.55 B 17.07]
t=1711 A0 observe() -> ok +11t [T 15.58 P 14.48 B 17.05]
t=1726 A1 observe() -> ok +15t [T 15.53 P 14.39 B 17.02]
t=1742 A0 observe() -> ok +16t [T 15.47 P 14.29 B 17.00]
t=1749 A1 observe() -> ok +7t [T 15.44 P 14.24 B 16.98]
t=1757 A0 observe() -> ok +8t [T 15.41 P 14.20 B 16.97]
t=1770 A1 observe() -> ok +13t [T 15.36 P 14.12 B 16.95]
t=1777 A0 observe() -> ok +7t [T 15.34 P 14.07 B 16.94]
t=1788 A1 observe() -> ok +11t [T 15.30 P 14.00 B 16.92]
t=1798 A0 observe() -> ok +10t [T 15.26 P 13.94 B 16.90]
t=1818 A1 observe() -> ok +20t [T 15.18 P 13.82 B 16.87]
t=1830 A0 observe() -> ok +12t [T 15.14 P 13.75 B 16.84]
t=1838 A1 observe() -> ok +8t [T 15.11 P 13.70 B 16.83]
t=1850 A0 observe() -> ok +12t [T 15.06 P 13.62 B 16.81]
t=1857 A1 observe() -> ok +7t [T 15.04 P 13.58 B 16.80]
t=1865 A0 observe() -> ok +8t [T 15.01 P 13.53 B 16.78]
t=1871 A1 observe() -> ok +6t [T 14.98 P 13.49 B 16.77]
t=1878 A0 observe() -> ok +7t [T 14.96 P 13.45 B 16.76]
t=1884 A1 observe() -> ok +6t [T 14.94 P 13.41 B 16.75]
t=1895 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 14.89 P 13.34 B 16.73]
t=1902 A0 observe() -> ok +6t [T 14.87 P 13.30 B 16.72]
t=1909 A1 observe() -> ok +7t [T 14.84 P 13.26 B 16.71]
t=1916 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 14.81 P 13.21 B 16.69]
t=1926 A1 observe() -> ok +9t [T 14.78 P 13.16 B 16.68]
t=1933 A1 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 17.75 P 13.11 B 16.67]
t=1941 A0 observe() -> ok +7t [T 17.72 P 13.06 B 16.65]
t=1947 A1 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 17.70 P 13.02 B 16.64]
t=1954 A0 observe() -> ok +6t [T 17.67 P 12.98 B 16.63]
t=1960 A1 observe() -> ok +6t [T 17.65 P 12.95 B 16.62]
t=1966 A0 observe() -> ok +6t [T 17.63 P 12.91 B 16.61]
t=1973 A1 observe() -> ok +7t [T 17.60 P 12.87 B 16.60]
t=1978 A0 observe() -> ok +5t [T 17.58 P 12.84 B 16.59]
t=1985 A0 observe() -> ok +7t [T 17.56 P 12.79 B 16.58]
t=1991 A1 observe() -> ok +6t [T 17.53 P 12.76 B 16.57]
t=1998 A0 observe() -> ok +7t [T 17.51 P 12.71 B 16.55]
t=2004 A1 observe() -> ok +6t [T 17.49 P 12.68 B 16.54]
t=2012 A1 observe() -> ok +8t [T 17.46 P 12.63 B 16.53]
t=2018 A0 observe() -> ok +6t [T 17.43 P 12.59 B 16.52]
t=2024 A0 observe() -> ok +6t [T 17.41 P 12.55 B 16.51]
t=2030 A1 observe() -> ok +6t [T 17.39 P 12.52 B 16.50]
t=2037 A0 observe() -> ok +7t [T 17.36 P 12.47 B 16.49]
t=2043 A1 observe() -> ok +6t [T 17.34 P 12.44 B 16.48]
t=2051 A1 observe() -> ok +8t [T 17.31 P 12.39 B 16.46]
t=2058 A0 observe() -> ok +7t [T 17.28 P 12.34 B 16.45]
t=2064 A1 observe() -> ok +6t [T 17.26 P 12.31 B 16.44]
t=2070 A0 observe() -> ok +6t [T 17.24 P 12.27 B 16.43]
t=2081 A1 observe() -> ok +11t [T 17.20 P 12.20 B 16.41]
t=2087 A0 observe() -> ok +6t [T 17.17 P 12.17 B 16.40]
t=2093 A1 observe() -> ok +6t [T 17.15 P 12.13 B 16.39]
t=2099 A0 observe() -> ok +6t [T 17.13 P 12.09 B 16.38]
t=2104 A1 observe() -> ok +5t [T 17.11 P 12.06 B 16.37]
t=2110 A0 observe() -> ok +6t [T 17.09 P 12.02 B 16.36]
t=2116 A1 observe() -> ok +6t [T 17.07 P 11.99 B 16.35]
t=2122 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 17.04 P 11.94 B 16.34]
t=2128 A0 observe() -> ok +5t [T 17.02 P 11.91 B 16.33]
t=2134 A1 observe() -> ok +6t [T 17.00 P 11.88 B 16.32]
t=2141 A0 observe() -> ok +7t [T 16.97 P 11.83 B 16.31]
t=2148 A0 observe() -> ok +7t [T 16.95 P 11.79 B 16.30]
t=2154 A1 observe() -> ok +6t [T 16.92 P 11.75 B 16.29]
t=2160 A0 observe() -> ok +6t [T 16.90 P 11.72 B 16.28]
t=2167 A0 move_to(target_zone=0) -> pending +7t [T 16.87 P 11.67 B 16.26]
t=2174 A0 observe() -> ok +6t [T 16.85 P 11.63 B 16.25]
t=2180 A1 observe() -> ok +6t [T 16.83 P 11.59 B 16.24]
t=2187 A0 observe() -> ok +7t [T 16.80 P 11.55 B 16.23]
t=2193 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 16.77 P 11.51 B 16.22]
t=2200 A0 observe() -> ok +6t [T 16.75 P 11.47 B 16.21]
t=2206 A1 observe() -> ok +6t [T 16.73 P 11.43 B 16.20]
t=2212 A0 observe() -> ok +6t [T 16.71 P 11.40 B 16.19]
t=2218 A1 observe() -> ok +6t [T 16.68 P 11.36 B 16.18]
t=2224 A0 observe() -> ok +6t [T 16.66 P 11.32 B 16.17]
t=2230 A1 observe() -> ok +6t [T 16.64 P 11.29 B 16.15]
t=2236 A0 observe() -> ok +6t [T 16.62 P 11.25 B 16.14]
t=2242 A1 observe() -> ok +6t [T 16.59 P 11.21 B 16.13]
t=2249 A0 observe() -> ok +7t [T 16.57 P 11.17 B 16.12]
t=2255 A1 observe() -> ok +6t [T 16.54 P 11.13 B 16.11]
t=2261 A0 observe() -> ok +6t [T 16.52 P 11.10 B 16.10]
t=2268 A1 observe() -> ok +7t [T 16.50 P 11.05 B 16.09]
t=2274 A0 observe() -> ok +6t [T 16.47 P 11.02 B 16.08]
t=2281 A1 observe() -> ok +7t [T 16.45 P 10.97 B 16.07]
t=2287 A0 observe() -> ok +6t [T 16.42 P 10.94 B 16.06]
t=2293 A1 observe() -> ok +6t [T 16.40 P 10.90 B 16.05]
t=2299 A0 observe() -> ok +6t [T 16.38 P 10.86 B 16.04]
t=2305 A1 observe() -> ok +6t [T 16.36 P 10.83 B 16.03]
t=2311 A0 observe() -> ok +6t [T 16.33 P 10.79 B 16.02]
t=2317 A1 observe() -> ok +6t [T 16.31 P 10.75 B 16.00]
t=2323 A0 observe() -> ok +6t [T 16.29 P 10.71 B 15.99]
t=2330 A1 observe() -> ok +7t [T 16.26 P 10.67 B 15.98]
t=2335 A0 observe() -> ok +5t [T 16.24 P 10.64 B 15.97]
t=2341 A1 observe() -> ok +6t [T 16.22 P 10.60 B 15.96]
t=2347 A0 observe() -> ok +6t [T 16.20 P 10.57 B 15.95]
t=2353 A1 observe() -> ok +6t [T 16.18 P 10.53 B 15.94]
t=2360 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 16.15 P 10.48 B 15.93]
t=2367 A0 observe() -> ok +6t [T 16.12 P 10.44 B 15.92]
t=2374 A1 observe() -> ok +7t [T 16.10 P 10.40 B 15.91]
t=2380 A0 observe() -> ok +6t [T 16.08 P 10.36 B 15.90]
t=2386 A1 observe() -> ok +6t [T 16.05 P 10.33 B 15.89]
t=2394 A0 observe() -> ok +8t [T 16.02 P 10.28 B 15.87]
t=2400 A1 observe() -> ok +6t [T 16.00 P 10.24 B 15.86]
t=2406 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 17.97 P 10.20 B 15.85]
t=2413 A0 observe() -> ok +6t [T 17.95 P 10.16 B 15.84]
t=2419 A1 observe() -> ok +6t [T 17.93 P 10.12 B 15.83]
t=2425 A0 observe() -> ok +6t [T 17.91 P 10.09 B 15.82]
t=2433 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 17.87 P 10.03 B 15.80]
t=2440 A0 observe() -> ok +6t [T 17.85 P 9.99 B 15.79]
t=2446 A1 observe() -> ok +6t [T 17.83 P 9.96 B 15.78]
t=2452 A0 observe() -> ok +6t [T 17.81 P 9.92 B 15.77]
t=2458 A1 observe() -> ok +6t [T 17.78 P 9.88 B 15.76]
t=2464 A0 observe() -> ok +6t [T 17.76 P 9.85 B 15.75]
t=2470 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 17.73 P 9.80 B 15.74]
t=2477 A0 observe() -> ok +6t [T 17.71 P 9.77 B 15.73]
t=2484 A1 observe() -> ok +7t [T 17.69 P 9.72 B 15.72]
t=2490 A0 observe() -> ok +6t [T 17.66 P 9.69 B 15.71]
t=2496 A1 observe() -> ok +6t [T 17.64 P 9.65 B 15.70]
t=2503 A0 observe() -> ok +7t [T 17.61 P 9.61 B 15.68]
t=2509 A1 observe() -> ok +6t [T 17.59 P 9.57 B 15.67]
t=2515 A0 observe() -> ok +6t [T 17.57 P 9.53 B 15.66]
t=2521 A1 observe() -> ok +6t [T 17.55 P 9.50 B 15.65]
t=2527 A0 observe() -> ok +6t [T 17.52 P 9.46 B 15.64]
t=2534 A1 observe() -> ok +7t [T 17.50 P 9.42 B 15.63]
t=2540 A0 observe() -> ok +6t [T 17.48 P 9.38 B 15.62]
t=2546 A0 observe() -> ok +6t [T 17.45 P 9.34 B 15.61]
t=2551 A1 observe() -> ok +5t [T 17.43 P 9.31 B 15.60]
t=2559 A1 observe() -> ok +8t [T 17.40 P 9.26 B 15.59]
t=2565 A0 observe() -> ok +6t [T 17.38 P 9.23 B 15.58]
t=2571 A1 observe() -> ok +6t [T 17.36 P 9.19 B 15.57]
t=2578 A0 observe() -> ok +7t [T 17.33 P 9.15 B 15.55]
t=2584 A1 observe() -> ok +6t [T 17.31 P 9.11 B 15.54]
t=2591 A0 observe() -> ok +7t [T 17.28 P 9.07 B 15.53]
t=2596 A1 observe() -> ok +5t [T 17.27 P 9.04 B 15.52]
t=2603 A0 observe() -> ok +7t [T 17.24 P 8.99 B 15.51]
t=2608 A1 observe() -> ok +5t [T 17.22 P 8.96 B 15.50]
t=2614 A0 observe() -> ok +6t [T 17.20 P 8.92 B 15.49]
t=2621 A1 observe() -> ok +7t [T 17.17 P 8.88 B 15.48]
t=2626 A0 observe() -> ok +5t [T 17.15 P 8.85 B 15.47]
t=2632 A1 observe() -> ok +6t [T 17.13 P 8.81 B 15.46]
t=2638 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 17.10 P 8.77 B 15.45]
t=2645 A0 observe() -> ok +6t [T 17.08 P 8.73 B 15.44]
t=2652 A1 observe() -> ok +7t [T 17.06 P 8.69 B 15.43]
t=2658 A0 observe() -> ok +6t [T 17.03 P 8.65 B 15.42]
t=2664 A1 observe() -> ok +6t [T 17.01 P 8.62 B 15.41]
t=2670 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 16.98 P 8.57 B 15.39]
t=2677 A0 observe() -> ok +6t [T 16.96 P 8.54 B 15.38]
t=2682 A1 observe() -> ok +5t [T 16.94 P 8.51 B 15.38]
t=2688 A0 observe() -> ok +6t [T 16.92 P 8.47 B 15.36]
t=2695 A0 observe() -> ok +7t [T 16.89 P 8.43 B 15.35]
t=2700 A1 observe() -> ok +5t [T 16.88 P 8.40 B 15.34]
t=2707 A0 observe() -> ok +7t [T 16.85 P 8.35 B 15.33]
t=2713 A1 observe() -> ok +6t [T 16.83 P 8.32 B 15.32]
t=2720 A0 observe() -> ok +7t [T 16.80 P 8.27 B 15.31]
t=2727 A1 observe() -> ok +7t [T 16.77 P 8.23 B 15.30]
t=2732 A0 observe() -> ok +5t [T 16.76 P 8.20 B 15.29]
t=2739 A0 observe() -> ok +7t [T 16.73 P 8.16 B 15.28]
t=2745 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 16.70 P 8.11 B 15.26]
t=2752 A1 observe() -> ok +6t [T 16.68 P 8.08 B 15.25]
t=2758 A0 observe() -> ok +6t [T 16.66 P 8.04 B 15.24]
t=2764 A1 observe() -> ok +6t [T 16.64 P 8.00 B 15.23]
t=2770 A0 observe() -> ok +6t [T 16.61 P 7.97 B 15.22]
t=2776 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 16.59 P 7.92 B 15.21]
t=2783 A1 observe() -> ok +6t [T 16.56 P 7.89 B 15.20]
t=2788 A0 observe() -> ok +5t [T 16.55 P 7.85 B 15.19]
t=2794 A1 observe() -> ok +6t [T 16.52 P 7.82 B 15.18]
t=2800 A0 observe() -> ok +6t [T 16.50 P 7.78 B 15.17]
t=2806 A1 observe() -> ok +6t [T 16.48 P 7.74 B 15.16]
t=2813 A0 observe() -> ok +7t [T 16.45 P 7.70 B 15.15]
t=2820 A0 observe() -> ok +7t [T 16.43 P 7.66 B 15.14]
t=2827 A1 observe() -> ok +7t [T 16.40 P 7.61 B 15.13]
t=2834 A1 observe() -> ok +7t [T 16.37 P 7.57 B 15.11]
t=2840 A0 observe() -> ok +6t [T 16.35 P 7.53 B 15.10]
t=2845 A1 observe() -> ok +5t [T 16.33 P 7.50 B 15.09]
t=2851 A0 observe() -> ok +6t [T 16.31 P 7.47 B 15.08]
t=2857 A1 observe() -> ok +6t [T 16.29 P 7.43 B 15.07]
t=2863 A1 observe() -> ok +6t [T 16.26 P 7.39 B 15.06]
t=2870 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 16.23 P 7.34 B 15.05]
t=2877 A0 observe() -> ok +6t [T 16.21 P 7.31 B 15.04]
t=2883 A1 observe() -> ok +6t [T 16.19 P 7.27 B 15.03]
t=2889 A1 observe() -> ok +6t [T 16.17 P 7.23 B 15.02]
t=2895 A1 observe() -> ok +6t [T 16.14 P 7.20 B 15.01]
t=2901 A0 observe() -> ok +6t [T 16.12 P 7.16 B 15.00]
t=2907 A1 observe() -> ok +6t [T 16.10 P 7.12 B 14.99]
t=2913 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.07 P 10.08 B 14.97]
t=2921 A0 observe() -> ok +7t [T 16.05 P 10.04 B 14.96]
t=2927 A1 observe() -> ok +6t [T 16.02 P 10.00 B 14.95]
t=2932 A0 observe() -> ok +5t [T 16.01 P 9.97 B 14.94]
t=2938 A1 observe() -> ok +6t [T 15.98 P 9.93 B 14.93]
t=2946 A0 observe() -> ok +8t [T 15.95 P 9.88 B 14.92]
t=2953 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.92 P 9.83 B 14.91]
t=2959 A1 observe() -> ok +5t [T 15.90 P 9.80 B 14.90]
t=2967 A0 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 15.87 P 9.75 B 14.88]
t=2975 A0 observe() -> ok +7t [T 15.84 P 9.70 B 14.87]
t=2980 A1 observe() -> ok +5t [T 15.83 P 9.67 B 14.86]
t=2986 A0 observe() -> ok +6t [T 15.80 P 9.64 B 14.85]
t=2991 A1 observe() -> ok +5t [T 15.78 P 9.61 B 14.84]
t=2997 A0 observe() -> ok +6t [T 15.76 P 9.57 B 14.83]
t=3003 A1 observe() -> ok +6t [T 15.74 P 9.53 B 14.82]
t=3010 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 15.71 P 9.48 B 14.81]
t=3016 A0 observe() -> ok +5t [T 15.69 P 9.45 B 14.80]
t=3023 A1 observe() -> ok +7t [T 15.66 P 9.41 B 14.79]
t=3028 A0 observe() -> ok +5t [T 15.65 P 9.38 B 14.78]
t=3035 A1 observe() -> ok +7t [T 15.62 P 9.34 B 14.77]
t=3041 A0 observe() -> ok +6t [T 15.60 P 9.30 B 14.76]
t=3050 A1 observe() -> ok +9t [T 15.56 P 9.24 B 14.74]
t=3056 A0 observe() -> ok +6t [T 15.54 P 9.21 B 14.73]
t=3064 A1 move_to(target_zone=3) -> pending +8t [T 15.51 P 9.15 B 14.71]
t=3070 A0 observe() -> ok +5t [T 15.49 P 9.12 B 14.71]
t=3078 A0 observe() -> ok +8t [T 15.46 P 9.07 B 14.69]
t=3087 A1 observe() -> ok +9t [T 15.42 P 9.02 B 14.68]
t=3094 A0 observe() -> ok +7t [T 15.40 P 8.97 B 14.66]
t=3101 A1 observe() -> ok +7t [T 15.37 P 8.93 B 14.65]
t=3108 A0 observe() -> ok +7t [T 15.35 P 8.89 B 14.64]
t=3114 A1 observe() -> ok +6t [T 15.32 P 8.85 B 14.63]
t=3120 A0 observe() -> ok +6t [T 15.30 P 8.81 B 14.62]
t=3126 A1 observe() -> ok +6t [T 15.28 P 8.78 B 14.61]
t=3137 A0 observe() -> ok +11t [T 15.24 P 8.71 B 14.59]
t=3143 A1 observe() -> ok +6t [T 15.21 P 8.67 B 14.58]
t=3149 A0 observe() -> ok +6t [T 15.19 P 8.63 B 14.57]
t=3155 A1 observe() -> ok +6t [T 15.17 P 8.60 B 14.56]
t=3161 A0 observe() -> ok +6t [T 15.15 P 8.56 B 14.55]
t=3167 A1 observe() -> ok +6t [T 15.12 P 8.52 B 14.54]
t=3174 A1 observe() -> ok +7t [T 15.10 P 8.48 B 14.53]
t=3180 A0 observe() -> ok +6t [T 15.08 P 8.44 B 14.52]
t=3186 A1 observe() -> ok +6t [T 15.05 P 8.41 B 14.51]
t=3192 A0 observe() -> ok +6t [T 15.03 P 8.37 B 14.50]
t=3198 A1 observe() -> ok +6t [T 15.01 P 8.33 B 14.49]
t=3204 A0 observe() -> ok +6t [T 14.99 P 8.30 B 14.47]
t=3210 A1 observe() -> ok +6t [T 14.96 P 8.26 B 14.46]
t=3217 A0 observe() -> ok +7t [T 14.94 P 8.22 B 14.45]
t=3223 A1 observe() -> ok +6t [T 14.91 P 8.18 B 14.44]
t=3229 A0 observe() -> ok +6t [T 14.89 P 8.14 B 14.43]
t=3235 A1 observe() -> ok +6t [T 14.87 P 8.11 B 14.42]
t=3240 A0 observe() -> ok +5t [T 14.85 P 8.07 B 14.41]
t=3246 A1 observe() -> ok +6t [T 14.83 P 8.04 B 14.40]
t=3252 A0 observe() -> ok +6t [T 14.81 P 8.00 B 14.39]
t=3258 A1 observe() -> ok +6t [T 14.78 P 7.96 B 14.38]
t=3264 A0 observe() -> ok +6t [T 14.76 P 7.93 B 14.37]
t=3270 A1 observe() -> ok +6t [T 14.74 P 7.89 B 14.36]
t=3276 A0 observe() -> ok +6t [T 14.72 P 7.85 B 14.35]
t=3283 A1 observe() -> ok +7t [T 14.69 P 7.81 B 14.34]
t=3289 A0 observe() -> ok +6t [T 14.67 P 7.77 B 14.33]
t=3296 A1 observe() -> ok +7t [T 14.64 P 7.73 B 14.32]
t=3302 A0 observe() -> ok +6t [T 14.62 P 7.69 B 14.31]
t=3309 A0 observe() -> ok +7t [T 14.59 P 7.65 B 14.29]
t=3315 A1 observe() -> ok +6t [T 14.57 P 7.61 B 14.28]
t=3321 A0 observe() -> ok +6t [T 14.55 P 7.58 B 14.27]
t=3327 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 14.52 P 7.53 B 14.26]
t=3333 A1 observe() -> ok +5t [T 14.50 P 7.50 B 14.25]
t=3339 A0 observe() -> ok +6t [T 14.48 P 7.47 B 14.24]
t=3346 A1 observe() -> ok +7t [T 14.45 P 7.42 B 14.23]
t=3352 A0 observe() -> ok +6t [T 14.43 P 7.39 B 14.22]
t=3359 A1 observe() -> ok +7t [T 14.40 P 7.34 B 14.21]
t=3364 A0 observe() -> ok +5t [T 14.39 P 7.31 B 14.20]
t=3370 A0 observe() -> ok +6t [T 14.36 P 7.28 B 14.19]
t=3376 A1 observe() -> ok +6t [T 14.34 P 7.24 B 14.18]
t=3383 A0 observe() -> ok +7t [T 14.31 P 7.20 B 14.17]
t=3390 A1 observe() -> ok +7t [T 14.29 P 7.15 B 14.15]
t=3396 A0 observe() -> ok +6t [T 14.27 P 7.12 B 14.14]
t=3401 A1 observe() -> ok +5t [T 14.25 P 7.08 B 14.13]
t=3408 A0 observe() -> ok +7t [T 14.22 P 7.04 B 14.12]
t=3413 A1 observe() -> ok +5t [T 14.20 P 7.01 B 14.11]
t=3422 A0 observe() -> ok +9t [T 14.17 P 6.96 B 14.10]
t=3427 A1 observe() -> ok +5t [T 14.15 P 6.92 B 14.09]
t=3433 A0 observe() -> ok +6t [T 14.13 P 6.89 B 14.08]
t=3439 A1 observe() -> ok +6t [T 14.10 P 6.85 B 14.07]
t=3445 A0 observe() -> ok +6t [T 14.08 P 6.81 B 14.06]
t=3453 A1 observe() -> ok +8t [T 14.05 P 6.76 B 14.05]
t=3459 A0 observe() -> ok +6t [T 14.03 P 6.73 B 14.03]
t=3465 A1 observe() -> ok +6t [T 14.01 P 6.69 B 14.02]
t=3472 A0 observe() -> ok +7t [T 13.98 P 6.65 B 14.01]
t=3478 A1 observe() -> ok +6t [T 13.96 P 6.61 B 14.00]
t=3485 A0 observe() -> ok +7t [T 13.93 P 6.57 B 13.99]
t=3491 A1 observe() -> ok +6t [T 13.91 P 6.53 B 13.98]
t=3498 A0 observe() -> ok +7t [T 13.88 P 6.49 B 13.97]
t=3504 A1 observe() -> ok +6t [T 13.86 P 6.45 B 13.96]
t=3513 A1 move_to(target_zone=0) -> pending +9t STALE(ended,age=None) [T 13.82 P 6.39 B 13.94]
t=3521 A0 observe() -> ok +7t [T 13.80 P 6.35 B 13.93]
t=3527 A1 observe() -> ok +6t [T 13.77 P 6.31 B 13.92]
t=3533 A0 observe() -> ok +6t [T 13.75 P 6.27 B 13.91]
t=3540 A1 observe() -> ok +7t [T 13.73 P 6.23 B 13.90]
t=3547 A0 observe() -> ok +7t [T 13.70 P 6.19 B 13.88]
t=3553 A1 observe() -> ok +6t [T 13.68 P 6.15 B 13.87]
t=3560 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 13.65 P 6.10 B 13.86]
t=3567 A0 observe() -> ok +6t [T 13.62 P 6.06 B 13.85]
t=3573 A0 observe() -> ok +6t [T 13.60 P 6.03 B 13.84]
t=3579 A1 observe() -> ok +6t [T 13.58 P 5.99 B 13.83]
t=3586 A0 observe() -> ok +7t [T 13.55 P 5.95 B 13.82]
t=3592 A1 move_to(target_zone=3) -> pending +6t STALE(ended,age=None) [T 13.53 P 5.90 B 13.80]
t=3598 A0 observe() -> ok +5t [T 13.51 P 5.87 B 13.79]
t=3607 A0 move_to(target_zone=0) -> pending +9t [T 13.47 P 5.81 B 13.78]
t=3615 A1 observe() -> ok +7t [T 13.44 P 5.77 B 13.77]
t=3621 A0 observe() -> ok +6t [T 13.42 P 5.73 B 13.76]
t=3627 A1 observe() -> ok +6t [T 13.40 P 5.69 B 13.74]
t=3634 A0 observe() -> ok +7t [T 13.37 P 5.65 B 13.73]
t=3640 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 13.35 P 5.61 B 13.72]
t=3648 A1 observe() -> ok +7t [T 13.32 P 5.57 B 13.71]
t=3653 A0 observe() -> ok +5t [T 13.30 P 5.53 B 13.70]
t=3660 A1 observe() -> ok +7t [T 13.28 P 5.49 B 13.69]
t=3665 A0 observe() -> ok +5t [T 13.26 P 5.46 B 13.68]
t=3671 A1 observe() -> ok +6t [T 13.23 P 5.42 B 13.67]
t=3677 A0 observe() -> ok +6t [T 13.21 P 5.39 B 13.66]
t=3683 A1 observe() -> ok +6t [T 13.19 P 5.35 B 13.65]
t=3689 A0 observe() -> ok +6t [T 13.17 P 5.31 B 13.64]
t=3695 A1 observe() -> ok +6t [T 13.14 P 5.28 B 13.63]
t=3701 A0 observe() -> ok +6t [T 13.12 P 5.24 B 13.62]
t=3709 A1 observe() -> ok +8t [T 13.09 P 5.19 B 13.60]
t=3715 A0 observe() -> ok +6t [T 13.07 P 5.15 B 13.59]
t=3721 A1 observe() -> ok +6t [T 13.05 P 5.12 B 13.58]
t=3727 A0 observe() -> ok +6t [T 13.02 P 5.08 B 13.57]
t=3734 A1 observe() -> ok +7t [T 13.00 P 5.04 B 13.56]
t=3741 A0 observe() -> ok +7t [T 12.97 P 4.99 B 13.55]
t=3748 A1 observe() -> ok +7t [T 12.95 P 4.95 B 13.54]
t=3754 A0 observe() -> ok +6t [T 12.92 P 4.91 B 13.53]
t=3760 A1 observe() -> ok +6t [T 12.90 P 4.88 B 13.52]
t=3766 A0 observe() -> ok +6t [T 12.88 P 4.84 B 13.51]
t=3772 A1 observe() -> ok +6t [T 12.86 P 4.80 B 13.49]
t=3778 A0 observe() -> ok +6t [T 12.83 P 4.77 B 13.48]
t=3784 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 12.81 P 4.72 B 13.47]
t=3791 A1 observe() -> ok +6t [T 12.78 P 4.69 B 13.46]
t=3797 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 12.76 P 4.64 B 13.45]
t=3804 A0 observe() -> ok +6t [T 12.74 P 4.61 B 13.44]
t=3810 A1 observe() -> ok +6t [T 12.71 P 4.57 B 13.43]
t=3816 A0 observe() -> ok +6t [T 12.69 P 4.53 B 13.42]
t=3823 A1 observe() -> ok +7t [T 12.66 P 4.49 B 13.41]
t=3829 A0 observe() -> ok +6t [T 12.64 P 4.45 B 13.40]
t=3835 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 12.62 P 4.41 B 13.38]
t=3842 A0 observe() -> ok +6t [T 12.59 P 4.37 B 13.37]
t=3847 A1 observe() -> ok +5t [T 12.57 P 4.34 B 13.37]
t=3854 A0 observe() -> ok +7t [T 12.55 P 4.30 B 13.35]
t=3861 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 12.52 P 4.25 B 13.34]
t=3872 A0 observe() -> ok +10t [T 12.48 P 4.19 B 13.32]
t=3877 A0 gather(resource_type=GeothermalOre) -> started +5t [T 12.46 P 4.15 B 13.31]
t=3884 A1 observe() -> ok +6t [T 12.44 P 4.11 B 13.30]
t=3890 A0 observe() -> ok +6t [T 12.41 P 4.08 B 13.29]
t=3895 A1 observe() -> ok +5t [T 12.39 P 4.05 B 13.28]
t=3901 A0 observe() -> ok +6t [T 12.37 P 4.01 B 13.27]
t=3909 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 12.34 P 3.95 B 13.26]
t=3915 A1 observe() -> ok +5t [T 12.32 P 3.92 B 13.25]
t=3922 A0 observe() -> ok +7t [T 12.29 P 3.88 B 13.24]
t=3927 A1 observe() -> ok +5t [T 12.27 P 3.85 B 13.23]
t=3933 A0 observe() -> ok +6t [T 12.25 P 3.81 B 13.22]
t=3939 A1 observe() -> ok +6t [T 12.23 P 3.78 B 13.21]
t=3946 A0 observe() -> ok +7t [T 12.20 P 3.73 B 13.19]
t=3954 A1 observe() -> ok +8t [T 12.17 P 3.68 B 13.18]
t=3961 A0 observe() -> ok +7t [T 12.15 P 3.64 B 13.17]
t=3968 A1 observe() -> ok +7t [T 12.12 P 3.60 B 13.16]
t=3974 A0 observe() -> ok +6t [T 12.10 P 3.56 B 13.15]
t=3980 A1 observe() -> ok +6t [T 12.08 P 3.52 B 13.14]
t=3986 A0 observe() -> ok +6t [T 12.05 P 3.49 B 13.13]
t=3994 A1 observe() -> ok +8t [T 12.02 P 3.44 B 13.11]
t=4002 A0 observe() -> ok +8t [T 11.99 P 3.39 B 13.10]
t=4008 A1 observe() -> ok +6t [T 11.97 P 3.35 B 13.09]
t=4014 A0 observe() -> ok +6t [T 11.95 P 3.31 B 13.08]
t=4019 A0 observe() -> ok +5t [T 11.93 P 3.28 B 13.07]
t=4026 A1 observe() -> ok +7t [T 11.90 P 3.24 B 13.06]
t=4032 A0 observe() -> ok +6t [T 11.88 P 3.20 B 13.05]
t=4038 A1 observe() -> ok +6t [T 11.86 P 3.17 B 13.04]
t=4044 A0 observe() -> ok +6t [T 11.84 P 3.13 B 13.03]
t=4050 A1 observe() -> ok +6t [T 11.81 P 3.09 B 13.02]
t=4058 A1 observe() -> ok +8t [T 11.78 P 3.04 B 13.00]
t=4065 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 11.75 P 2.99 B 12.99]
t=4072 A0 observe() -> ok +6t [T 11.73 P 2.96 B 12.98]
t=4079 A1 observe() -> ok +7t [T 11.70 P 2.91 B 12.97]
t=4085 A0 observe() -> ok +6t [T 11.68 P 2.88 B 12.95]
t=4090 A1 observe() -> ok +5t [T 11.66 P 2.85 B 12.95]
t=4098 A0 observe() -> ok +8t [T 11.63 P 2.80 B 12.93]
t=4105 A1 observe() -> ok +7t [T 11.61 P 2.76 B 12.92]
t=4110 A1 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 11.58 P 5.72 B 12.91]
t=4116 A0 observe() -> ok +5t [T 11.57 P 5.69 B 12.90]
t=4123 A0 observe() -> ok +7t [T 11.54 P 5.64 B 12.89]
t=4129 A1 observe() -> ok +6t [T 11.52 P 5.61 B 12.88]
t=4136 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 11.49 P 5.56 B 12.87]
t=4143 A0 observe() -> ok +6t [T 11.46 P 5.52 B 12.85]
t=4149 A1 observe() -> ok +6t [T 11.44 P 5.48 B 12.84]
t=4155 A0 observe() -> ok +6t [T 11.42 P 5.45 B 12.83]
t=4161 A1 observe() -> ok +6t [T 11.40 P 5.41 B 12.82]
t=4168 A0 observe() -> ok +7t [T 11.37 P 5.37 B 12.81]
t=4176 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 11.34 P 5.31 B 12.80]
t=4183 A0 observe() -> ok +6t [T 11.31 P 5.28 B 12.79]
t=4190 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 11.28 P 5.23 B 12.77]
t=4196 A0 observe() -> ok +5t [T 11.27 P 5.20 B 12.76]
t=4203 A1 observe() -> ok +7t [T 11.24 P 5.15 B 12.75]
t=4209 A0 observe() -> ok +6t [T 11.22 P 5.12 B 12.74]
t=4219 A1 observe() -> ok +10t [T 11.18 P 5.05 B 12.72]
t=4224 A0 observe() -> ok +5t [T 11.16 P 5.02 B 12.71]
t=4231 A0 deposit(target=0,slot=2) -> success +7t STALE(ended,age=None) [T 14.13 P 4.97 B 12.70]
t=4239 A0 process(input_slot=1,station=0) -> started +7t STALE(ended,age=None) [T 14.10 P 4.92 B 12.69]
t=4245 A1 observe() -> ok +5t [T 14.08 P 4.89 B 12.68]
t=4251 A0 observe() -> ok +6t [T 14.06 P 4.86 B 12.67]
t=4258 A1 observe() -> ok +7t [T 14.03 P 4.81 B 12.66]
t=4263 A0 observe() -> ok +5t [T 14.01 P 4.78 B 12.65]
t=4270 A1 observe() -> ok +7t [T 13.99 P 4.74 B 12.64]
t=4276 A0 observe() -> ok +6t [T 13.97 P 4.70 B 12.63]
t=4282 A0 deposit(target=0,slot=0) -> success +6t STALE(ended,age=None) [T 16.94 P 4.66 B 12.61]
t=4291 A0 observe() -> ok +8t [T 16.91 P 4.61 B 12.60]
t=4296 A1 observe() -> ok +5t [T 16.89 P 4.58 B 12.59]
t=4302 A0 observe() -> ok +6t [T 16.87 P 4.54 B 12.58]
t=4308 A1 observe() -> ok +6t [T 16.85 P 4.51 B 12.57]
t=4314 A0 observe() -> ok +6t [T 16.82 P 4.47 B 12.56]
t=4319 A1 observe() -> ok +5t [T 16.80 P 4.44 B 12.55]
t=4325 A0 observe() -> ok +6t [T 16.78 P 4.40 B 12.54]
t=4332 A1 observe() -> ok +7t [T 16.76 P 4.36 B 12.53]
t=4338 A0 observe() -> ok +6t [T 16.73 P 4.32 B 12.52]
t=4345 A1 observe() -> ok +7t [T 16.71 P 4.28 B 12.51]
t=4351 A0 observe() -> ok +6t [T 16.68 P 4.24 B 12.50]
t=4358 A0 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 16.65 P 4.19 B 12.48]
t=4364 A1 observe() -> ok +5t [T 16.64 P 4.16 B 12.47]
t=4370 A0 observe() -> ok +6t [T 16.61 P 4.13 B 12.46]
t=4376 A1 observe() -> ok +6t [T 16.59 P 4.09 B 12.45]
t=4383 A0 observe() -> ok +7t [T 16.56 P 4.05 B 12.44]
t=4389 A1 observe() -> ok +6t [T 16.54 P 4.01 B 12.43]
t=4395 A0 observe() -> ok +6t [T 16.52 P 3.97 B 12.42]
t=4402 A1 observe() -> ok +7t [T 16.49 P 3.93 B 12.41]
t=4408 A1 observe() -> ok +6t [T 16.47 P 3.89 B 12.40]
t=4414 A0 observe() -> ok +6t [T 16.45 P 3.85 B 12.39]
t=4420 A1 observe() -> ok +6t [T 16.43 P 3.82 B 12.38]
t=4429 A0 observe() -> ok +9t [T 16.39 P 3.76 B 12.36]
t=4436 A1 observe() -> ok +7t [T 16.37 P 3.72 B 12.35]
t=4443 A0 observe() -> ok +7t [T 16.34 P 3.68 B 12.34]
t=4451 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 16.31 P 3.62 B 12.32]
t=4462 A0 observe() -> ok +10t [T 16.27 P 3.56 B 12.30]
t=4470 A1 observe() -> ok +8t [T 16.24 P 3.51 B 12.29]
t=4477 A0 observe() -> ok +7t [T 16.21 P 3.47 B 12.28]
t=4484 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 16.18 P 3.42 B 12.26]
t=4491 A0 observe() -> ok +6t [T 16.16 P 3.38 B 12.25]
t=4499 A1 observe() -> ok +8t [T 16.13 P 3.33 B 12.24]
t=4506 A0 observe() -> ok +7t [T 16.10 P 3.29 B 12.23]
t=4519 A0 observe() -> ok +13t [T 16.05 P 3.21 B 12.21]
t=4537 A0 observe() -> ok +18t [T 15.99 P 3.10 B 12.17]
t=4547 A0 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 15.95 P 3.03 B 12.16]
t=4570 A1 observe() -> ok +22t [T 15.86 P 2.90 B 12.12]
t=4581 A0 observe() -> ok +11t [T 15.82 P 2.83 B 12.10]
t=4599 A0 move_to(target_zone=0) -> pending +18t STALE(ended,age=None) [T 15.75 P 2.71 B 12.07]
t=4621 A1 observe() -> ok +21t [T 15.67 P 2.58 B 12.03]
t=4650 A0 observe() -> ok +29t [T 15.56 P 2.40 B 11.98]
t=4670 A1 observe() -> ok +20t [T 15.49 P 2.28 B 11.95]
t=4688 A0 observe() -> ok +18t [T 15.42 P 2.17 B 11.91]
t=4715 A1 observe() -> ok +27t [T 15.32 P 2.00 B 11.87]
t=4758 A0 observe() -> ok +43t [T 15.16 P 1.74 B 11.79]
t=4816 A1 observe() -> ok +58t [T 14.94 P 1.38 B 11.69]
t=4829 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=None) [T 14.89 P 1.30 B 11.67]
t=5049 A0 observe() -> ok +219t [T 14.07 P 0.00 B 11.29]
t=5094 A0 process(input_slot=0,station=0) -> started +45t STALE(arrival_bet,age=None) [T 13.89 P 0.00 B 11.21]
t=5145 A1 observe() -> ok +50t [T 13.71 P 0.00 B 11.13]
