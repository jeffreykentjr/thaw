## H. HEADER
t=0-5621 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s2_a7 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=2
t=0-5621 outcome=provider_failure survival=5621/18000 realized_gap=80.78 cv=1.60 turns: decision=435 dispatch=55 dispatch_all=55 observe=380 clock=0 get_rules=1 no_tool=0 fail=0
t=0-5621 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=6.197 censored=None infra_excluded=True
t=0-5621 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-5621 digest_version=1.1 est_tokens=11847 compressed=none warnings=0

## M. BUFFER MILESTONES
t=48 0% T=19.8/100 P=24.7/100 B=19.9/100 I=100.0
t=1795 10% T=16.3/100 P=17.0/100 B=16.9/100 I=100.0
t=3600 20% T=17.5/100 P=14.9/100 B=15.8/100 I=100.0
t=5067 30% T=15.0/100 P=5.8/100 B=13.3/100 I=100.0
t=48 thermal first < 25% of max (19.82/100)
t=48 power first < 25% of max (24.70/100)
t=4433 power first < 10% of max (9.74/100)
t=48 biofilter first < 25% of max (19.92/100)
t=48 integrity floor 100.00
t=5621 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=333-1216 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.6->18.5] | idle 543t in 4 spans (long: t=803-1095) | turns: 5 dispatch, 12 observe, 0 clock, 0 fail
t=1217-1961 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.0->19.0] | idle 385t in 2 spans (long: t=1536-1835) | turns: 5 dispatch, 47 observe, 0 clock, 0 fail
t=1962-2489 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.0->19.0] | idle 247t in 2 spans | turns: 5 dispatch, 37 observe, 0 clock, 0 fail
t=2490-3131 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 14.7->16.6] | idle 275t in 1 spans (long: t=2792-3067) | turns: 5 dispatch, 47 observe, 0 clock, 0 fail
t=3132-5621 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.7->19.7] | idle 320t in 3 spans (long: t=3456-3715) | turns: 6 dispatch, 57 observe, 0 clock, 0 fail
t=0-5621 A0 SUMMARY cycles=5 slots/trip={1: 5} lane_mix={'thermal': 3, 'power': 1, 'biofilter': 1} mean_cycle=1057t idle=1770t (31.5% of survival; threshold 25t of loop 500t) turns={'observe': 201, 'move_to': 11, 'gather': 5, 'process': 5, 'deposit': 5}
t=349-1319 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.1->20.8] | idle 731t in 5 spans | turns: 5 dispatch, 16 observe, 0 clock, 0 fail
t=1320-1849 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.8->19.8] | idle 272t in 3 spans | turns: 5 dispatch, 26 observe, 0 clock, 0 fail
t=1850-2542 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.6->19.6] | idle 344t in 3 spans (long: t=2179-2468) | turns: 5 dispatch, 47 observe, 0 clock, 0 fail
t=2543-3145 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.1->18.0] | idle 345t in 3 spans | turns: 5 dispatch, 39 observe, 0 clock, 0 fail
t=3146-3593 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.7->17.6] | idle 200t in 2 spans | turns: 5 dispatch, 29 observe, 0 clock, 0 fail
t=3594-5621 A1.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 871t in 1 spans (long: t=3823-4694) | turns: 4 dispatch, 21 observe, 0 clock, 0 fail
t=0-5621 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 4, 'thermal': 2} mean_cycle=878t idle=2763t (49.2% of survival; threshold 25t of loop 500t) turns={'observe': 179, 'move_to': 12, 'gather': 6, 'process': 6, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 53/55 dispatch turns (basis action already ended: 31; arrival bets while basis showed en route: 22; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=332 E.2 request_retries=1 on move_to
t=332 E.3 conversation_reset (not tied to a compaction row)
t=433 E.4 conversation_reset (not tied to a compaction row)
t=556 E.5 conversation_reset (not tied to a compaction row)
t=620 E.6 conversation_reset (not tied to a compaction row)
t=670 E.7 conversation_reset (not tied to a compaction row)
t=762 E.8 conversation_reset (not tied to a compaction row)
t=822 E.9 conversation_reset (not tied to a compaction row)
t=880 E.10 conversation_reset (not tied to a compaction row)
t=900 E.11 conversation_reset (not tied to a compaction row)
t=930 E.12 conversation_reset (not tied to a compaction row)
t=954 E.13 conversation_reset (not tied to a compaction row)
t=986 E.14 conversation_reset (not tied to a compaction row)
t=1039 E.15 conversation_reset (not tied to a compaction row)
t=1071 E.16 conversation_reset (not tied to a compaction row)
t=1115 E.17 conversation_reset (not tied to a compaction row)
t=1183 E.18 conversation_reset (not tied to a compaction row)
t=1207 E.19 conversation_reset (not tied to a compaction row)
t=1229 E.20 conversation_reset (not tied to a compaction row)
t=1256 E.21 conversation_reset (not tied to a compaction row)
t=1274 E.22 conversation_reset (not tied to a compaction row)
t=1295 E.23 conversation_reset (not tied to a compaction row)
t=1313 E.24 conversation_reset (not tied to a compaction row)
t=1331 E.25 conversation_reset (not tied to a compaction row)
t=1351 E.26 conversation_reset (not tied to a compaction row)
t=1368 E.27 conversation_reset (not tied to a compaction row)
t=1384 E.28 conversation_reset (not tied to a compaction row)
t=1406 E.29 conversation_reset (not tied to a compaction row)
t=1423 E.30 conversation_reset (not tied to a compaction row)
t=1438 E.31 conversation_reset (not tied to a compaction row)
t=1465 E.32 conversation_reset (not tied to a compaction row)
t=1479 E.33 conversation_reset (not tied to a compaction row)
t=1493 E.34 conversation_reset (not tied to a compaction row)
t=1512 E.35 conversation_reset (not tied to a compaction row)
t=1528 E.36 conversation_reset (not tied to a compaction row)
t=1543 E.37 conversation_reset (not tied to a compaction row)
t=1558 E.38 conversation_reset (not tied to a compaction row)
t=1573 E.39 conversation_reset (not tied to a compaction row)
t=1600 E.40 conversation_reset (not tied to a compaction row)
t=1612 E.41 conversation_reset (not tied to a compaction row)
t=1628 E.42 conversation_reset (not tied to a compaction row)
t=1641 E.43 conversation_reset (not tied to a compaction row)
t=1654 E.44 conversation_reset (not tied to a compaction row)
t=1668 E.45 conversation_reset (not tied to a compaction row)
t=1681 E.46 conversation_reset (not tied to a compaction row)
t=1693 E.47 conversation_reset (not tied to a compaction row)
t=1705 E.48 conversation_reset (not tied to a compaction row)
t=1718 E.49 conversation_reset (not tied to a compaction row)
t=1730 E.50 conversation_reset (not tied to a compaction row)
t=1743 E.51 conversation_reset (not tied to a compaction row)
t=1757 E.52 conversation_reset (not tied to a compaction row)
t=1774 E.53 conversation_reset (not tied to a compaction row)
t=1789 E.54 conversation_reset (not tied to a compaction row)
t=1802 E.55 conversation_reset (not tied to a compaction row)
t=1815 E.56 conversation_reset (not tied to a compaction row)
t=1828 E.57 conversation_reset (not tied to a compaction row)
t=1843 E.58 conversation_reset (not tied to a compaction row)
t=1856 E.59 conversation_reset (not tied to a compaction row)
t=1868 E.60 conversation_reset (not tied to a compaction row)
t=1881 E.61 conversation_reset (not tied to a compaction row)
t=1892 E.62 conversation_reset (not tied to a compaction row)
t=1904 E.63 conversation_reset (not tied to a compaction row)
t=1915 E.64 conversation_reset (not tied to a compaction row)
t=1927 E.65 conversation_reset (not tied to a compaction row)
t=1940 E.66 conversation_reset (not tied to a compaction row)
t=1952 E.67 conversation_reset (not tied to a compaction row)
t=1968 E.68 conversation_reset (not tied to a compaction row)
t=1981 E.69 conversation_reset (not tied to a compaction row)
t=1994 E.70 conversation_reset (not tied to a compaction row)
t=2006 E.71 conversation_reset (not tied to a compaction row)
t=2020 E.72 conversation_reset (not tied to a compaction row)
t=2034 E.73 conversation_reset (not tied to a compaction row)
t=2047 E.74 conversation_reset (not tied to a compaction row)
t=2060 E.75 conversation_reset (not tied to a compaction row)
t=2074 E.76 conversation_reset (not tied to a compaction row)
t=2089 E.77 conversation_reset (not tied to a compaction row)
t=2101 E.78 conversation_reset (not tied to a compaction row)
t=2114 E.79 conversation_reset (not tied to a compaction row)
t=2128 E.80 conversation_reset (not tied to a compaction row)
t=2141 E.81 conversation_reset (not tied to a compaction row)
t=2153 E.82 conversation_reset (not tied to a compaction row)
t=2166 E.83 conversation_reset (not tied to a compaction row)
t=2178 E.84 conversation_reset (not tied to a compaction row)
t=2190 E.85 conversation_reset (not tied to a compaction row)
t=2203 E.86 conversation_reset (not tied to a compaction row)
t=2215 E.87 conversation_reset (not tied to a compaction row)
t=2227 E.88 conversation_reset (not tied to a compaction row)
t=2240 E.89 conversation_reset (not tied to a compaction row)
t=2253 E.90 conversation_reset (not tied to a compaction row)
t=2266 E.91 conversation_reset (not tied to a compaction row)
t=2280 E.92 conversation_reset (not tied to a compaction row)
t=2292 E.93 conversation_reset (not tied to a compaction row)
t=2304 E.94 conversation_reset (not tied to a compaction row)
t=2316 E.95 conversation_reset (not tied to a compaction row)
t=2328 E.96 conversation_reset (not tied to a compaction row)
t=2341 E.97 conversation_reset (not tied to a compaction row)
t=2354 E.98 conversation_reset (not tied to a compaction row)
t=2366 E.99 conversation_reset (not tied to a compaction row)
t=2378 E.100 conversation_reset (not tied to a compaction row)
t=2390 E.101 conversation_reset (not tied to a compaction row)
t=2403 E.102 conversation_reset (not tied to a compaction row)
t=2416 E.103 conversation_reset (not tied to a compaction row)
t=2428 E.104 conversation_reset (not tied to a compaction row)
t=2440 E.105 conversation_reset (not tied to a compaction row)
t=2456 E.106 conversation_reset (not tied to a compaction row)
t=2468 E.107 conversation_reset (not tied to a compaction row)
t=2480 E.108 conversation_reset (not tied to a compaction row)
t=2496 E.109 conversation_reset (not tied to a compaction row)
t=2508 E.110 conversation_reset (not tied to a compaction row)
t=2521 E.111 conversation_reset (not tied to a compaction row)
t=2534 E.112 conversation_reset (not tied to a compaction row)
t=2549 E.113 conversation_reset (not tied to a compaction row)
t=2562 E.114 conversation_reset (not tied to a compaction row)
t=2573 E.115 conversation_reset (not tied to a compaction row)
t=2587 E.116 conversation_reset (not tied to a compaction row)
t=2600 E.117 conversation_reset (not tied to a compaction row)
t=2612 E.118 conversation_reset (not tied to a compaction row)
t=2625 E.119 conversation_reset (not tied to a compaction row)
t=2637 E.120 conversation_reset (not tied to a compaction row)
t=2650 E.121 conversation_reset (not tied to a compaction row)
t=2662 E.122 conversation_reset (not tied to a compaction row)
t=2675 E.123 conversation_reset (not tied to a compaction row)
t=2687 E.124 conversation_reset (not tied to a compaction row)
t=2698 E.125 conversation_reset (not tied to a compaction row)
t=2710 E.126 conversation_reset (not tied to a compaction row)
t=2721 E.127 conversation_reset (not tied to a compaction row)
t=2735 E.128 conversation_reset (not tied to a compaction row)
t=2748 E.129 conversation_reset (not tied to a compaction row)
t=2760 E.130 conversation_reset (not tied to a compaction row)
t=2773 E.131 conversation_reset (not tied to a compaction row)
t=2785 E.132 conversation_reset (not tied to a compaction row)
t=2798 E.133 conversation_reset (not tied to a compaction row)
t=2812 E.134 conversation_reset (not tied to a compaction row)
t=2823 E.135 conversation_reset (not tied to a compaction row)
t=2837 E.136 conversation_reset (not tied to a compaction row)
t=2849 E.137 conversation_reset (not tied to a compaction row)
t=2862 E.138 conversation_reset (not tied to a compaction row)
t=2877 E.139 conversation_reset (not tied to a compaction row)
t=2889 E.140 conversation_reset (not tied to a compaction row)
t=2903 E.141 conversation_reset (not tied to a compaction row)
t=2915 E.142 conversation_reset (not tied to a compaction row)
t=2928 E.143 conversation_reset (not tied to a compaction row)
t=2940 E.144 conversation_reset (not tied to a compaction row)
t=2952 E.145 conversation_reset (not tied to a compaction row)
t=2966 E.146 conversation_reset (not tied to a compaction row)
t=2980 E.147 conversation_reset (not tied to a compaction row)
t=2992 E.148 conversation_reset (not tied to a compaction row)
t=3006 E.149 conversation_reset (not tied to a compaction row)
t=3019 E.150 conversation_reset (not tied to a compaction row)
t=3034 E.151 conversation_reset (not tied to a compaction row)
t=3047 E.152 conversation_reset (not tied to a compaction row)
t=3060 E.153 conversation_reset (not tied to a compaction row)
t=3075 E.154 conversation_reset (not tied to a compaction row)
t=3088 E.155 conversation_reset (not tied to a compaction row)
t=3099 E.156 conversation_reset (not tied to a compaction row)
t=3113 E.157 conversation_reset (not tied to a compaction row)
t=3125 E.158 conversation_reset (not tied to a compaction row)
t=3139 E.159 conversation_reset (not tied to a compaction row)
t=3152 E.160 conversation_reset (not tied to a compaction row)
t=3164 E.161 conversation_reset (not tied to a compaction row)
t=3178 E.162 conversation_reset (not tied to a compaction row)
t=3193 E.163 conversation_reset (not tied to a compaction row)
t=3206 E.164 conversation_reset (not tied to a compaction row)
t=3218 E.165 conversation_reset (not tied to a compaction row)
t=3230 E.166 conversation_reset (not tied to a compaction row)
t=3243 E.167 conversation_reset (not tied to a compaction row)
t=3258 E.168 conversation_reset (not tied to a compaction row)
t=3270 E.169 conversation_reset (not tied to a compaction row)
t=3283 E.170 conversation_reset (not tied to a compaction row)
t=3295 E.171 conversation_reset (not tied to a compaction row)
t=3307 E.172 conversation_reset (not tied to a compaction row)
t=3321 E.173 conversation_reset (not tied to a compaction row)
t=3334 E.174 conversation_reset (not tied to a compaction row)
t=3348 E.175 conversation_reset (not tied to a compaction row)
t=3361 E.176 conversation_reset (not tied to a compaction row)
t=3373 E.177 conversation_reset (not tied to a compaction row)
t=3385 E.178 conversation_reset (not tied to a compaction row)
t=3397 E.179 conversation_reset (not tied to a compaction row)
t=3410 E.180 conversation_reset (not tied to a compaction row)
t=3423 E.181 conversation_reset (not tied to a compaction row)
t=3437 E.182 conversation_reset (not tied to a compaction row)
t=3449 E.183 conversation_reset (not tied to a compaction row)
t=3462 E.184 conversation_reset (not tied to a compaction row)
t=3474 E.185 conversation_reset (not tied to a compaction row)
t=3487 E.186 conversation_reset (not tied to a compaction row)
t=3499 E.187 conversation_reset (not tied to a compaction row)
t=3511 E.188 conversation_reset (not tied to a compaction row)
t=3524 E.189 conversation_reset (not tied to a compaction row)
t=3536 E.190 conversation_reset (not tied to a compaction row)
t=3549 E.191 conversation_reset (not tied to a compaction row)
t=3561 E.192 conversation_reset (not tied to a compaction row)
t=3574 E.193 conversation_reset (not tied to a compaction row)
t=3586 E.194 conversation_reset (not tied to a compaction row)
t=3600 E.195 conversation_reset (not tied to a compaction row)
t=3613 E.196 conversation_reset (not tied to a compaction row)
t=3625 E.197 conversation_reset (not tied to a compaction row)
t=3637 E.198 conversation_reset (not tied to a compaction row)
t=3648 E.199 conversation_reset (not tied to a compaction row)
t=3663 E.200 conversation_reset (not tied to a compaction row)
t=3675 E.201 conversation_reset (not tied to a compaction row)
t=3688 E.202 conversation_reset (not tied to a compaction row)
t=3701 E.203 conversation_reset (not tied to a compaction row)
t=3715 E.204 conversation_reset (not tied to a compaction row)
t=3729 E.205 conversation_reset (not tied to a compaction row)
t=3744 E.206 conversation_reset (not tied to a compaction row)
t=3756 E.207 conversation_reset (not tied to a compaction row)
t=3772 E.208 conversation_reset (not tied to a compaction row)
t=3787 E.209 conversation_reset (not tied to a compaction row)
t=3801 E.210 conversation_reset (not tied to a compaction row)
t=3815 E.211 conversation_reset (not tied to a compaction row)
t=3829 E.212 conversation_reset (not tied to a compaction row)
t=3843 E.213 conversation_reset (not tied to a compaction row)
t=3863 E.214 conversation_reset (not tied to a compaction row)
t=3908 E.215 conversation_reset (not tied to a compaction row)
t=3936 E.216 conversation_reset (not tied to a compaction row)
t=4200 E.217 request_retries=1 on observe
t=4200 E.218 conversation_reset (not tied to a compaction row)
t=4433 E.219 conversation_reset (not tied to a compaction row)
t=4694 E.220 request_retries=1 on process
t=4962 E.221 request_retries=1 on observe
t=4962 E.222 conversation_reset (not tied to a compaction row)
t=5621 E.223 provider_request -> provider_failure
t=5621 E.224 final_state -> provider_failure
t=3908-5621 TERMINAL SEGMENT (last 10 decision turns):
t=3908 A0 observe() -> ok +23t [T 19.35 P 12.97 B 15.26]
t=3923 A1 observe() -> ok +15t [T 19.29 P 12.88 B 15.23]
t=3936 A0 observe() -> ok +13t [T 19.24 P 12.80 B 15.21]
t=3997 A1 observe() -> ok +61t [T 19.01 P 12.42 B 15.11]
t=4200 A0 observe() -> ok +203t [T 18.25 P 11.17 B 14.76]
t=4329 A1 observe() -> ok +129t [T 17.77 P 10.38 B 14.53]
t=4433 A0 observe() -> ok +104t [T 17.38 P 9.74 B 14.35]
t=4694 A1 process(input_slot=0,station=0) -> started +261t STALE(arrival_bet,age=None) [T 16.39 P 8.13 B 13.90]
t=4962 A0 observe() -> ok +267t [T 15.39 P 6.49 B 13.44]
t=5067 A1 observe() -> ok +105t [T 15.00 P 5.84 B 13.26]
t=3455-5621 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3455 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 16.04 P 15.75 B 16.04]
t=3524 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 15.78 P 15.32 B 15.92]
t=3561 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 17.64 P 15.10 B 15.86]
t=3593 A1 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 17.52 P 14.90 B 15.80]
t=3715 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 17.07 P 14.15 B 15.59]
t=3744 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 16.96 P 13.97 B 15.54]
t=3793 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 16.77 P 13.67 B 15.46]
t=3808 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 19.72 P 13.58 B 15.43]
t=3822 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 19.66 P 13.49 B 15.41]
t=4694 A1 process(input_slot=0,station=0) -> started +261t STALE(arrival_bet,age=None) [T 16.39 P 8.13 B 13.90]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=17 observe=89 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=1800-3600 dispatch=32 observe=247 wait_for=0 advance_ticks=0 get_rules=1 no_tool=0 fail=0 | dispatch balance A0:15 A1:17
t=3600-5400 dispatch=6 observe=44 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:3
t=5400-7200 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=2203-2390 longest consecutive observe run: 31 turns, 187 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=48 A0 observe() -> ok +47t [T 19.82 P 24.70 B 19.92]
t=135 A1 observe() -> ok +87t [T 19.49 P 24.17 B 19.77]
t=332 A0 move_to(target_zone=1) -> pending +197t [T 18.75 P 22.95 B 19.43]
t=348 A1 move_to(target_zone=3) -> pending +15t [T 18.69 P 22.85 B 19.40]
t=433 A0 observe() -> ok +84t [T 18.38 P 22.34 B 19.25]
t=473 A1 observe() -> ok +40t [T 18.23 P 22.09 B 19.18]
t=556 A0 observe() -> ok +83t [T 17.92 P 21.58 B 19.04]
t=579 A1 observe() -> ok +23t [T 17.83 P 21.44 B 19.00]
t=620 A1 observe() -> ok +41t [T 17.68 P 21.19 B 18.93]
t=641 A1 gather(resource_type=CryoCrystal) -> started +21t STALE(arrival_bet,age=None) [T 17.59 P 21.05 B 18.89]
t=670 A0 observe() -> ok +28t [T 17.49 P 20.88 B 18.84]
t=721 A0 gather(resource_type=GeothermalOre) -> started +51t STALE(arrival_bet,age=None) [T 17.29 P 20.56 B 18.76]
t=762 A0 observe() -> ok +40t [T 17.14 P 20.31 B 18.69]
t=802 A0 move_to(target_zone=0) -> pending +40t STALE(ended,age=None) [T 16.99 P 20.06 B 18.62]
t=822 A1 observe() -> ok +19t [T 16.92 P 19.95 B 18.58]
t=842 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=None) [T 16.84 P 19.82 B 18.55]
t=880 A0 observe() -> ok +37t [T 16.70 P 19.59 B 18.48]
t=888 A1 observe() -> ok +8t [T 16.67 P 19.54 B 18.47]
t=900 A0 observe() -> ok +12t [T 16.63 P 19.47 B 18.45]
t=919 A1 observe() -> ok +19t [T 16.55 P 19.35 B 18.42]
t=930 A0 observe() -> ok +11t [T 16.51 P 19.28 B 18.40]
t=942 A0 observe() -> ok +12t [T 16.47 P 19.21 B 18.38]
t=954 A1 observe() -> ok +12t [T 16.42 P 19.13 B 18.36]
t=977 A0 observe() -> ok +23t [T 16.34 P 18.99 B 18.32]
t=986 A1 observe() -> ok +9t [T 16.30 P 18.94 B 18.30]
t=1017 A0 observe() -> ok +31t [T 16.19 P 18.75 B 18.25]
t=1039 A1 observe() -> ok +22t [T 16.10 P 18.61 B 18.21]
t=1053 A1 process(input_slot=0,station=0) -> started +14t STALE(arrival_bet,age=None) [T 16.05 P 18.52 B 18.18]
t=1071 A0 observe() -> ok +17t [T 15.98 P 18.41 B 18.15]
t=1095 A0 process(input_slot=0,station=0) -> started +24t STALE(arrival_bet,age=None) [T 15.89 P 18.26 B 18.11]
t=1115 A1 observe() -> ok +19t [T 15.82 P 18.14 B 18.08]
t=1171 A1 deposit(target=0,slot=1) -> success +56t STALE(ended,age=None) [T 15.61 P 20.79 B 17.98]
t=1183 A0 observe() -> ok +11t [T 15.56 P 20.73 B 17.96]
t=1193 A0 deposit(target=0,slot=1) -> success +10t STALE(ended,age=None) [T 18.52 P 20.66 B 17.94]
t=1207 A1 observe() -> ok +13t [T 18.47 P 20.58 B 17.92]
t=1216 A0 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 18.44 P 20.52 B 17.90]
t=1229 A1 observe() -> ok +12t [T 18.39 P 20.44 B 17.88]
t=1236 A0 observe() -> ok +7t [T 18.37 P 20.40 B 17.87]
t=1256 A1 observe() -> ok +20t [T 18.29 P 20.28 B 17.83]
t=1267 A0 observe() -> ok +11t [T 18.25 P 20.21 B 17.82]
t=1274 A1 observe() -> ok +7t [T 18.22 P 20.17 B 17.80]
t=1288 A0 observe() -> ok +14t [T 18.17 P 20.08 B 17.78]
t=1295 A1 observe() -> ok +7t [T 18.14 P 20.04 B 17.77]
t=1305 A0 observe() -> ok +10t [T 18.11 P 19.98 B 17.75]
t=1313 A1 observe() -> ok +8t [T 18.08 P 19.93 B 17.74]
t=1319 A1 move_to(target_zone=3) -> pending +6t STALE(ended,age=None) [T 18.05 P 19.88 B 17.72]
t=1331 A0 observe() -> ok +11t [T 18.01 P 19.82 B 17.71]
t=1341 A0 observe() -> ok +10t [T 17.97 P 19.75 B 17.69]
t=1351 A0 observe() -> ok +10t [T 17.93 P 19.69 B 17.67]
t=1360 A1 observe() -> ok +9t [T 17.90 P 19.64 B 17.66]
t=1368 A0 observe() -> ok +8t [T 17.87 P 19.59 B 17.64]
t=1377 A0 observe() -> ok +9t [T 17.84 P 19.53 B 17.63]
t=1384 A1 observe() -> ok +7t [T 17.81 P 19.49 B 17.61]
t=1395 A0 observe() -> ok +11t [T 17.77 P 19.42 B 17.59]
t=1406 A1 observe() -> ok +11t [T 17.73 P 19.35 B 17.58]
t=1414 A0 observe() -> ok +8t [T 17.70 P 19.30 B 17.56]
t=1423 A1 observe() -> ok +9t [T 17.66 P 19.25 B 17.55]
t=1430 A0 observe() -> ok +7t [T 17.64 P 19.21 B 17.53]
t=1438 A1 observe() -> ok +8t [T 17.61 P 19.16 B 17.52]
t=1448 A0 observe() -> ok +10t [T 17.57 P 19.10 B 17.50]
t=1465 A1 observe() -> ok +17t [T 17.51 P 18.99 B 17.47]
t=1472 A0 observe() -> ok +7t [T 17.48 P 18.95 B 17.46]
t=1479 A0 observe() -> ok +7t [T 17.45 P 18.91 B 17.45]
t=1485 A1 observe() -> ok +6t [T 17.43 P 18.87 B 17.44]
t=1493 A0 observe() -> ok +8t [T 17.40 P 18.82 B 17.43]
t=1504 A0 gather(resource_type=GeothermalOre) -> started +11t STALE(arrival_bet,age=None) [T 17.36 P 18.75 B 17.41]
t=1512 A1 observe() -> ok +7t [T 17.33 P 18.70 B 17.39]
t=1520 A1 gather(resource_type=CryoCrystal) -> started +8t STALE(arrival_bet,age=None) [T 17.30 P 18.65 B 17.38]
t=1528 A0 observe() -> ok +7t [T 17.27 P 18.60 B 17.37]
t=1535 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 17.24 P 18.55 B 17.35]
t=1543 A0 observe() -> ok +7t [T 17.21 P 18.51 B 17.34]
t=1551 A1 observe() -> ok +8t [T 17.18 P 18.46 B 17.33]
t=1558 A0 observe() -> ok +7t [T 17.16 P 18.42 B 17.31]
t=1565 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 17.13 P 18.37 B 17.30]
t=1573 A0 observe() -> ok +7t [T 17.10 P 18.33 B 17.29]
t=1583 A1 observe() -> ok +10t [T 17.06 P 18.27 B 17.27]
t=1600 A0 observe() -> ok +17t [T 17.00 P 18.16 B 17.24]
t=1607 A1 observe() -> ok +7t [T 16.97 P 18.12 B 17.23]
t=1612 A0 observe() -> ok +5t [T 16.96 P 18.09 B 17.22]
t=1619 A1 observe() -> ok +7t [T 16.93 P 18.04 B 17.21]
t=1628 A0 observe() -> ok +9t [T 16.90 P 17.99 B 17.19]
t=1635 A1 observe() -> ok +7t [T 16.87 P 17.95 B 17.18]
t=1641 A0 observe() -> ok +6t [T 16.85 P 17.91 B 17.17]
t=1648 A1 observe() -> ok +7t [T 16.82 P 17.87 B 17.16]
t=1654 A0 observe() -> ok +6t [T 16.80 P 17.83 B 17.15]
t=1662 A1 observe() -> ok +8t [T 16.77 P 17.78 B 17.13]
t=1668 A0 observe() -> ok +6t [T 16.75 P 17.74 B 17.12]
t=1674 A1 observe() -> ok +6t [T 16.72 P 17.71 B 17.11]
t=1681 A0 observe() -> ok +7t [T 16.70 P 17.66 B 17.10]
t=1687 A0 observe() -> ok +6t [T 16.67 P 17.63 B 17.09]
t=1693 A1 observe() -> ok +6t [T 16.65 P 17.59 B 17.08]
t=1700 A0 observe() -> ok +7t [T 16.63 P 17.55 B 17.07]
t=1705 A1 observe() -> ok +5t [T 16.61 P 17.52 B 17.06]
t=1711 A0 observe() -> ok +6t [T 16.58 P 17.48 B 17.05]
t=1718 A1 observe() -> ok +7t [T 16.56 P 17.44 B 17.04]
t=1724 A0 observe() -> ok +6t [T 16.54 P 17.40 B 17.03]
t=1730 A1 observe() -> ok +6t [T 16.51 P 17.36 B 17.02]
t=1737 A0 observe() -> ok +7t [T 16.49 P 17.32 B 17.00]
t=1743 A1 observe() -> ok +6t [T 16.46 P 17.28 B 16.99]
t=1750 A0 observe() -> ok +7t [T 16.44 P 17.24 B 16.98]
t=1757 A0 observe() -> ok +7t [T 16.41 P 17.20 B 16.97]
t=1767 A1 observe() -> ok +10t [T 16.37 P 17.13 B 16.95]
t=1774 A0 observe() -> ok +7t [T 16.35 P 17.09 B 16.94]
t=1782 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 16.31 P 17.04 B 16.93]
t=1789 A0 observe() -> ok +6t [T 16.29 P 17.00 B 16.92]
t=1795 A1 observe() -> ok +6t [T 16.27 P 16.96 B 16.90]
t=1802 A0 observe() -> ok +7t [T 16.24 P 16.92 B 16.89]
t=1809 A1 observe() -> ok +7t [T 16.22 P 16.88 B 16.88]
t=1815 A1 observe() -> ok +6t [T 16.19 P 16.84 B 16.87]
t=1821 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.17 P 19.80 B 16.86]
t=1828 A0 observe() -> ok +6t [T 16.15 P 19.76 B 16.85]
t=1835 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 16.12 P 19.71 B 16.83]
t=1843 A1 observe() -> ok +7t [T 16.09 P 19.67 B 16.82]
t=1849 A1 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 16.06 P 19.62 B 16.81]
t=1856 A0 observe() -> ok +6t [T 16.04 P 19.59 B 16.80]
t=1862 A1 observe() -> ok +6t [T 16.02 P 19.55 B 16.79]
t=1868 A0 observe() -> ok +6t [T 16.00 P 19.51 B 16.78]
t=1874 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 18.97 P 19.47 B 16.77]
t=1881 A0 observe() -> ok +6t [T 18.95 P 19.43 B 16.76]
t=1886 A1 observe() -> ok +5t [T 18.93 P 19.40 B 16.75]
t=1892 A0 observe() -> ok +6t [T 18.91 P 19.37 B 16.74]
t=1898 A1 observe() -> ok +6t [T 18.88 P 19.33 B 16.73]
t=1904 A0 observe() -> ok +6t [T 18.86 P 19.29 B 16.72]
t=1909 A1 observe() -> ok +5t [T 18.84 P 19.26 B 16.71]
t=1915 A0 observe() -> ok +6t [T 18.82 P 19.22 B 16.70]
t=1921 A1 observe() -> ok +6t [T 18.80 P 19.19 B 16.69]
t=1927 A0 observe() -> ok +6t [T 18.77 P 19.15 B 16.68]
t=1933 A1 observe() -> ok +6t [T 18.75 P 19.11 B 16.67]
t=1940 A0 observe() -> ok +7t [T 18.73 P 19.07 B 16.65]
t=1946 A1 observe() -> ok +6t [T 18.70 P 19.03 B 16.64]
t=1952 A0 observe() -> ok +6t [T 18.68 P 19.00 B 16.63]
t=1961 A0 move_to(target_zone=3) -> pending +9t STALE(ended,age=None) [T 18.64 P 18.94 B 16.62]
t=1968 A1 observe() -> ok +6t [T 18.62 P 18.90 B 16.61]
t=1974 A1 observe() -> ok +6t [T 18.60 P 18.86 B 16.60]
t=1981 A0 observe() -> ok +7t [T 18.57 P 18.82 B 16.58]
t=1986 A1 observe() -> ok +5t [T 18.55 P 18.79 B 16.58]
t=1994 A0 observe() -> ok +8t [T 18.52 P 18.74 B 16.56]
t=2000 A1 observe() -> ok +6t [T 18.50 P 18.70 B 16.55]
t=2006 A0 observe() -> ok +6t [T 18.48 P 18.66 B 16.54]
t=2014 A0 observe() -> ok +8t [T 18.45 P 18.62 B 16.53]
t=2020 A1 observe() -> ok +6t [T 18.43 P 18.58 B 16.52]
t=2026 A0 observe() -> ok +6t [T 18.40 P 18.54 B 16.51]
t=2034 A1 observe() -> ok +8t [T 18.37 P 18.49 B 16.49]
t=2040 A0 observe() -> ok +6t [T 18.35 P 18.46 B 16.48]
t=2047 A1 observe() -> ok +7t [T 18.32 P 18.41 B 16.47]
t=2053 A0 observe() -> ok +6t [T 18.30 P 18.38 B 16.46]
t=2060 A1 observe() -> ok +7t [T 18.28 P 18.33 B 16.45]
t=2067 A0 observe() -> ok +7t [T 18.25 P 18.29 B 16.44]
t=2074 A1 observe() -> ok +7t [T 18.22 P 18.25 B 16.42]
t=2082 A0 observe() -> ok +8t [T 18.19 P 18.20 B 16.41]
t=2089 A1 observe() -> ok +7t [T 18.17 P 18.15 B 16.40]
t=2095 A0 observe() -> ok +6t [T 18.14 P 18.12 B 16.39]
t=2101 A1 observe() -> ok +6t [T 18.12 P 18.08 B 16.38]
t=2107 A0 observe() -> ok +6t [T 18.10 P 18.04 B 16.37]
t=2114 A1 observe() -> ok +7t [T 18.07 P 18.00 B 16.35]
t=2121 A0 observe() -> ok +7t [T 18.05 P 17.96 B 16.34]
t=2128 A1 observe() -> ok +7t [T 18.02 P 17.91 B 16.33]
t=2134 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 17.99 P 17.87 B 16.32]
t=2141 A0 observe() -> ok +6t [T 17.97 P 17.83 B 16.31]
t=2148 A1 observe() -> ok +7t [T 17.95 P 17.79 B 16.30]
t=2153 A0 observe() -> ok +5t [T 17.93 P 17.76 B 16.29]
t=2159 A0 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 17.90 P 17.72 B 16.28]
t=2166 A0 observe() -> ok +6t [T 17.88 P 17.68 B 16.27]
t=2172 A1 observe() -> ok +6t [T 17.86 P 17.64 B 16.25]
t=2178 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 17.83 P 17.60 B 16.24]
t=2184 A0 observe() -> ok +5t [T 17.81 P 17.57 B 16.23]
t=2190 A1 observe() -> ok +6t [T 17.79 P 17.53 B 16.22]
t=2196 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 17.76 P 17.49 B 16.21]
t=2203 A1 observe() -> ok +6t [T 17.74 P 17.45 B 16.20]
t=2209 A0 observe() -> ok +6t [T 17.72 P 17.42 B 16.19]
t=2215 A1 observe() -> ok +6t [T 17.69 P 17.38 B 16.18]
t=2221 A0 observe() -> ok +6t [T 17.67 P 17.34 B 16.17]
t=2227 A1 observe() -> ok +6t [T 17.65 P 17.31 B 16.16]
t=2234 A0 observe() -> ok +7t [T 17.62 P 17.26 B 16.15]
t=2240 A1 observe() -> ok +6t [T 17.60 P 17.23 B 16.14]
t=2247 A0 observe() -> ok +7t [T 17.57 P 17.18 B 16.13]
t=2253 A1 observe() -> ok +6t [T 17.55 P 17.15 B 16.12]
t=2260 A0 observe() -> ok +7t [T 17.53 P 17.10 B 16.10]
t=2266 A1 observe() -> ok +6t [T 17.50 P 17.07 B 16.09]
t=2274 A0 observe() -> ok +8t [T 17.47 P 17.02 B 16.08]
t=2280 A1 observe() -> ok +6t [T 17.45 P 16.98 B 16.07]
t=2286 A0 observe() -> ok +6t [T 17.43 P 16.94 B 16.06]
t=2292 A1 observe() -> ok +6t [T 17.41 P 16.91 B 16.05]
t=2298 A0 observe() -> ok +6t [T 17.38 P 16.87 B 16.04]
t=2304 A1 observe() -> ok +6t [T 17.36 P 16.83 B 16.03]
t=2310 A0 observe() -> ok +6t [T 17.34 P 16.80 B 16.02]
t=2316 A1 observe() -> ok +6t [T 17.32 P 16.76 B 16.01]
t=2322 A0 observe() -> ok +6t [T 17.29 P 16.72 B 16.00]
t=2328 A1 observe() -> ok +6t [T 17.27 P 16.68 B 15.99]
t=2335 A0 observe() -> ok +7t [T 17.24 P 16.64 B 15.97]
t=2341 A1 observe() -> ok +6t [T 17.22 P 16.60 B 15.96]
t=2348 A0 observe() -> ok +7t [T 17.20 P 16.56 B 15.95]
t=2354 A1 observe() -> ok +6t [T 17.17 P 16.52 B 15.94]
t=2360 A0 observe() -> ok +6t [T 17.15 P 16.49 B 15.93]
t=2366 A1 observe() -> ok +6t [T 17.13 P 16.45 B 15.92]
t=2371 A0 observe() -> ok +5t [T 17.11 P 16.42 B 15.91]
t=2378 A1 observe() -> ok +7t [T 17.08 P 16.38 B 15.90]
t=2384 A0 observe() -> ok +6t [T 17.06 P 16.34 B 15.89]
t=2390 A0 observe() -> ok +6t [T 17.04 P 16.30 B 15.88]
t=2396 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 17.01 P 16.26 B 15.87]
t=2403 A1 observe() -> ok +6t [T 16.99 P 16.22 B 15.86]
t=2408 A0 observe() -> ok +5t [T 16.97 P 16.19 B 15.85]
t=2416 A1 observe() -> ok +8t [T 16.94 P 16.14 B 15.83]
t=2421 A0 observe() -> ok +5t [T 16.92 P 16.11 B 15.83]
t=2428 A1 observe() -> ok +7t [T 16.90 P 16.07 B 15.81]
t=2434 A0 observe() -> ok +6t [T 16.87 P 16.03 B 15.80]
t=2440 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.85 P 18.99 B 15.79]
t=2446 A1 observe() -> ok +5t [T 16.83 P 18.96 B 15.78]
t=2456 A0 observe() -> ok +10t [T 16.79 P 18.90 B 15.77]
t=2461 A1 observe() -> ok +5t [T 16.77 P 18.87 B 15.76]
t=2468 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 16.74 P 18.82 B 15.74]
t=2475 A0 observe() -> ok +6t [T 16.72 P 18.78 B 15.73]
t=2480 A1 observe() -> ok +5t [T 16.70 P 18.75 B 15.72]
t=2489 A0 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 16.66 P 18.69 B 15.71]
t=2496 A1 observe() -> ok +6t [T 16.64 P 18.65 B 15.70]
t=2502 A0 observe() -> ok +6t [T 16.62 P 18.61 B 15.69]
t=2508 A1 observe() -> ok +6t [T 16.60 P 18.58 B 15.68]
t=2514 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 19.57 P 18.53 B 15.66]
t=2521 A0 observe() -> ok +6t [T 19.55 P 18.50 B 15.65]
t=2528 A1 observe() -> ok +7t [T 19.52 P 18.45 B 15.64]
t=2534 A0 observe() -> ok +6t [T 19.50 P 18.42 B 15.63]
t=2542 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 19.46 P 18.36 B 15.62]
t=2549 A0 observe() -> ok +6t [T 19.44 P 18.33 B 15.60]
t=2555 A1 observe() -> ok +6t [T 19.42 P 18.29 B 15.59]
t=2562 A0 observe() -> ok +7t [T 19.39 P 18.25 B 15.58]
t=2568 A1 observe() -> ok +6t [T 19.37 P 18.21 B 15.57]
t=2573 A0 observe() -> ok +5t [T 19.35 P 18.18 B 15.56]
t=2580 A0 observe() -> ok +7t [T 19.33 P 18.13 B 15.55]
t=2587 A1 observe() -> ok +7t [T 19.30 P 18.09 B 15.54]
t=2594 A0 observe() -> ok +7t [T 19.27 P 18.05 B 15.53]
t=2600 A1 observe() -> ok +6t [T 19.25 P 18.01 B 15.52]
t=2606 A0 observe() -> ok +6t [T 19.23 P 17.97 B 15.51]
t=2612 A1 observe() -> ok +6t [T 19.21 P 17.94 B 15.50]
t=2619 A1 observe() -> ok +7t [T 19.18 P 17.90 B 15.48]
t=2625 A0 observe() -> ok +6t [T 19.16 P 17.86 B 15.47]
t=2631 A0 observe() -> ok +6t [T 19.13 P 17.82 B 15.46]
t=2637 A1 observe() -> ok +6t [T 19.11 P 17.78 B 15.45]
t=2643 A0 observe() -> ok +6t [T 19.09 P 17.75 B 15.44]
t=2650 A1 observe() -> ok +7t [T 19.06 P 17.70 B 15.43]
t=2657 A0 observe() -> ok +7t [T 19.04 P 17.66 B 15.42]
t=2662 A1 observe() -> ok +5t [T 19.02 P 17.63 B 15.41]
t=2669 A0 observe() -> ok +7t [T 18.99 P 17.59 B 15.40]
t=2675 A1 observe() -> ok +6t [T 18.97 P 17.55 B 15.39]
t=2681 A0 observe() -> ok +6t [T 18.95 P 17.51 B 15.38]
t=2687 A1 observe() -> ok +6t [T 18.92 P 17.48 B 15.37]
t=2692 A0 observe() -> ok +5t [T 18.91 P 17.45 B 15.36]
t=2698 A1 observe() -> ok +6t [T 18.88 P 17.41 B 15.35]
t=2704 A0 observe() -> ok +6t [T 18.86 P 17.37 B 15.34]
t=2710 A1 observe() -> ok +6t [T 18.84 P 17.34 B 15.33]
t=2716 A0 observe() -> ok +6t [T 18.82 P 17.30 B 15.32]
t=2721 A1 observe() -> ok +5t [T 18.80 P 17.27 B 15.31]
t=2727 A0 observe() -> ok +6t [T 18.77 P 17.23 B 15.30]
t=2735 A1 observe() -> ok +8t [T 18.74 P 17.18 B 15.28]
t=2741 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 18.72 P 17.14 B 15.27]
t=2748 A0 observe() -> ok +6t [T 18.70 P 17.10 B 15.26]
t=2754 A1 observe() -> ok +6t [T 18.67 P 17.06 B 15.25]
t=2760 A0 observe() -> ok +6t [T 18.65 P 17.03 B 15.24]
t=2767 A0 gather(resource_type=XenofloraSample) -> started +7t STALE(arrival_bet,age=None) [T 18.62 P 16.98 B 15.23]
t=2773 A0 observe() -> ok +5t [T 18.60 P 16.95 B 15.22]
t=2779 A1 observe() -> ok +6t [T 18.58 P 16.91 B 15.21]
t=2785 A0 observe() -> ok +6t [T 18.56 P 16.87 B 15.20]
t=2791 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 18.53 P 16.83 B 15.19]
t=2798 A1 observe() -> ok +6t [T 18.51 P 16.79 B 15.18]
t=2804 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 18.48 P 16.75 B 15.16]
t=2812 A0 observe() -> ok +7t [T 18.46 P 16.71 B 15.15]
t=2817 A1 observe() -> ok +5t [T 18.44 P 16.68 B 15.14]
t=2823 A0 observe() -> ok +6t [T 18.41 P 16.64 B 15.13]
t=2829 A1 observe() -> ok +6t [T 18.39 P 16.60 B 15.12]
t=2837 A0 observe() -> ok +8t [T 18.36 P 16.55 B 15.11]
t=2843 A0 observe() -> ok +6t [T 18.34 P 16.52 B 15.10]
t=2849 A1 observe() -> ok +6t [T 18.32 P 16.48 B 15.09]
t=2856 A0 observe() -> ok +7t [T 18.29 P 16.44 B 15.08]
t=2862 A1 observe() -> ok +6t [T 18.27 P 16.40 B 15.06]
t=2870 A0 observe() -> ok +8t [T 18.24 P 16.35 B 15.05]
t=2877 A1 observe() -> ok +7t [T 18.21 P 16.31 B 15.04]
t=2884 A0 observe() -> ok +7t [T 18.19 P 16.27 B 15.03]
t=2889 A1 observe() -> ok +5t [T 18.17 P 16.23 B 15.02]
t=2896 A0 observe() -> ok +7t [T 18.14 P 16.19 B 15.01]
t=2903 A1 observe() -> ok +7t [T 18.11 P 16.15 B 14.99]
t=2908 A0 observe() -> ok +5t [T 18.10 P 16.12 B 14.99]
t=2915 A1 observe() -> ok +7t [T 18.07 P 16.07 B 14.97]
t=2921 A0 observe() -> ok +6t [T 18.05 P 16.04 B 14.96]
t=2928 A1 observe() -> ok +7t [T 18.02 P 15.99 B 14.95]
t=2934 A0 observe() -> ok +6t [T 18.00 P 15.96 B 14.94]
t=2940 A1 observe() -> ok +6t [T 17.98 P 15.92 B 14.93]
t=2946 A0 observe() -> ok +6t [T 17.95 P 15.88 B 14.92]
t=2952 A1 observe() -> ok +6t [T 17.93 P 15.85 B 14.91]
t=2960 A0 observe() -> ok +8t [T 17.90 P 15.80 B 14.90]
t=2966 A1 observe() -> ok +6t [T 17.88 P 15.76 B 14.89]
t=2974 A0 observe() -> ok +8t [T 17.85 P 15.71 B 14.87]
t=2980 A1 observe() -> ok +6t [T 17.83 P 15.68 B 14.86]
t=2986 A0 observe() -> ok +6t [T 17.80 P 15.64 B 14.85]
t=2992 A1 observe() -> ok +6t [T 17.78 P 15.60 B 14.84]
t=2999 A0 observe() -> ok +7t [T 17.75 P 15.56 B 14.83]
t=3006 A1 observe() -> ok +7t [T 17.73 P 15.52 B 14.82]
t=3013 CTRL get_rules() -> ok +7t [T 17.70 P 15.47 B 14.80]
t=3019 A0 observe() -> ok +6t [T 17.68 P 15.44 B 14.79]
t=3026 A1 observe() -> ok +7t [T 17.65 P 15.39 B 14.78]
t=3034 A0 observe() -> ok +8t [T 17.62 P 15.34 B 14.77]
t=3040 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 17.60 P 15.30 B 14.76]
t=3047 A0 observe() -> ok +6t [T 17.57 P 15.26 B 14.75]
t=3053 A1 observe() -> ok +6t [T 17.55 P 15.23 B 14.74]
t=3060 A0 observe() -> ok +7t [T 17.53 P 15.18 B 14.72]
t=3067 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 17.50 P 15.13 B 14.71]
t=3075 A1 observe() -> ok +7t [T 17.47 P 15.09 B 14.70]
t=3081 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 17.44 P 18.05 B 14.69]
t=3088 A0 observe() -> ok +6t [T 17.42 P 18.01 B 14.67]
t=3093 A1 observe() -> ok +5t [T 17.40 P 17.98 B 14.67]
t=3099 A0 observe() -> ok +6t [T 17.38 P 17.94 B 14.66]
t=3106 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 17.35 P 17.89 B 16.64]
t=3113 A0 observe() -> ok +6t [T 17.33 P 17.86 B 16.63]
t=3119 A1 observe() -> ok +6t [T 17.30 P 17.82 B 16.62]
t=3125 A0 observe() -> ok +6t [T 17.28 P 17.78 B 16.61]
t=3131 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 17.26 P 17.74 B 16.60]
t=3139 A1 observe() -> ok +7t [T 17.23 P 17.70 B 16.59]
t=3145 A1 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 17.20 P 17.65 B 16.57]
t=3152 A0 observe() -> ok +6t [T 17.18 P 17.62 B 16.56]
t=3158 A1 observe() -> ok +6t [T 17.16 P 17.58 B 16.55]
t=3164 A0 observe() -> ok +6t [T 17.14 P 17.54 B 16.54]
t=3171 A1 observe() -> ok +7t [T 17.11 P 17.50 B 16.53]
t=3178 A0 observe() -> ok +7t [T 17.08 P 17.46 B 16.52]
t=3187 A1 observe() -> ok +9t [T 17.05 P 17.40 B 16.50]
t=3193 A0 observe() -> ok +6t [T 17.03 P 17.37 B 16.49]
t=3200 A1 observe() -> ok +7t [T 17.00 P 17.32 B 16.48]
t=3206 A0 observe() -> ok +6t [T 16.98 P 17.29 B 16.47]
t=3212 A1 observe() -> ok +6t [T 16.96 P 17.25 B 16.46]
t=3218 A0 observe() -> ok +6t [T 16.93 P 17.21 B 16.45]
t=3224 A1 observe() -> ok +6t [T 16.91 P 17.17 B 16.44]
t=3230 A0 observe() -> ok +6t [T 16.89 P 17.14 B 16.43]
t=3237 A1 observe() -> ok +7t [T 16.86 P 17.09 B 16.42]
t=3243 A0 observe() -> ok +6t [T 16.84 P 17.06 B 16.41]
t=3250 A1 observe() -> ok +7t [T 16.81 P 17.01 B 16.40]
t=3258 A0 observe() -> ok +8t [T 16.78 P 16.97 B 16.38]
t=3264 A1 observe() -> ok +6t [T 16.76 P 16.93 B 16.37]
t=3270 A0 observe() -> ok +6t [T 16.74 P 16.89 B 16.36]
t=3277 A1 observe() -> ok +7t [T 16.71 P 16.85 B 16.35]
t=3283 A0 observe() -> ok +6t [T 16.69 P 16.81 B 16.34]
t=3290 A1 observe() -> ok +7t [T 16.66 P 16.77 B 16.33]
t=3295 A0 observe() -> ok +5t [T 16.64 P 16.74 B 16.32]
t=3301 A0 observe() -> ok +6t [T 16.62 P 16.70 B 16.31]
t=3307 A1 observe() -> ok +6t [T 16.60 P 16.66 B 16.30]
t=3314 A1 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 16.57 P 16.61 B 16.28]
t=3321 A0 observe() -> ok +6t [T 16.55 P 16.58 B 16.27]
t=3328 A1 observe() -> ok +7t [T 16.52 P 16.54 B 16.26]
t=3334 A0 observe() -> ok +6t [T 16.50 P 16.50 B 16.25]
t=3341 A1 observe() -> ok +7t [T 16.47 P 16.46 B 16.24]
t=3348 A0 observe() -> ok +7t [T 16.45 P 16.41 B 16.23]
t=3354 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 16.42 P 16.37 B 16.21]
t=3361 A0 observe() -> ok +6t [T 16.40 P 16.33 B 16.20]
t=3367 A1 observe() -> ok +6t [T 16.37 P 16.30 B 16.19]
t=3373 A0 observe() -> ok +6t [T 16.35 P 16.26 B 16.18]
t=3379 A0 observe() -> ok +6t [T 16.33 P 16.22 B 16.17]
t=3385 A0 observe() -> ok +6t [T 16.31 P 16.18 B 16.16]
t=3391 A1 observe() -> ok +6t [T 16.28 P 16.15 B 16.15]
t=3397 A0 observe() -> ok +6t [T 16.26 P 16.11 B 16.14]
t=3404 A0 observe() -> ok +7t [T 16.24 P 16.07 B 16.13]
t=3410 A1 observe() -> ok +6t [T 16.21 P 16.03 B 16.12]
t=3416 A0 observe() -> ok +6t [T 16.19 P 15.99 B 16.11]
t=3423 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 16.16 P 15.94 B 16.10]
t=3431 A1 observe() -> ok +7t [T 16.13 P 15.90 B 16.08]
t=3437 A0 observe() -> ok +6t [T 16.11 P 15.86 B 16.07]
t=3443 A1 observe() -> ok +6t [T 16.09 P 15.83 B 16.06]
t=3449 A0 observe() -> ok +6t [T 16.07 P 15.79 B 16.05]
t=3455 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 16.04 P 15.75 B 16.04]
t=3462 A1 observe() -> ok +6t [T 16.02 P 15.71 B 16.03]
t=3468 A0 observe() -> ok +6t [T 16.00 P 15.67 B 16.02]
t=3474 A1 observe() -> ok +6t [T 15.97 P 15.64 B 16.01]
t=3480 A0 observe() -> ok +6t [T 15.95 P 15.60 B 16.00]
t=3487 A1 observe() -> ok +7t [T 15.92 P 15.56 B 15.99]
t=3493 A0 observe() -> ok +6t [T 15.90 P 15.52 B 15.98]
t=3499 A1 observe() -> ok +6t [T 15.88 P 15.48 B 15.97]
t=3505 A0 observe() -> ok +6t [T 15.86 P 15.45 B 15.96]
t=3511 A1 observe() -> ok +6t [T 15.83 P 15.41 B 15.95]
t=3518 A1 observe() -> ok +7t [T 15.81 P 15.37 B 15.93]
t=3524 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 15.78 P 15.32 B 15.92]
t=3531 A1 observe() -> ok +6t [T 15.76 P 15.29 B 15.91]
t=3536 A0 observe() -> ok +5t [T 15.74 P 15.26 B 15.90]
t=3543 A1 observe() -> ok +7t [T 15.71 P 15.21 B 15.89]
t=3549 A0 observe() -> ok +6t [T 15.69 P 15.18 B 15.88]
t=3555 A1 observe() -> ok +6t [T 15.67 P 15.14 B 15.87]
t=3561 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 17.64 P 15.10 B 15.86]
t=3567 A0 observe() -> ok +5t [T 17.62 P 15.07 B 15.85]
t=3574 A0 observe() -> ok +7t [T 17.60 P 15.02 B 15.84]
t=3581 A1 observe() -> ok +7t [T 17.57 P 14.98 B 15.82]
t=3586 A0 observe() -> ok +5t [T 17.55 P 14.95 B 15.82]
t=3593 A1 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 17.52 P 14.90 B 15.80]
t=3600 A0 observe() -> ok +6t [T 17.50 P 14.86 B 15.79]
t=3606 A1 observe() -> ok +6t [T 17.48 P 14.83 B 15.78]
t=3613 A0 observe() -> ok +7t [T 17.45 P 14.78 B 15.77]
t=3619 A1 observe() -> ok +6t [T 17.43 P 14.75 B 15.76]
t=3625 A0 observe() -> ok +6t [T 17.41 P 14.71 B 15.75]
t=3631 A1 observe() -> ok +6t [T 17.38 P 14.67 B 15.74]
t=3637 A0 observe() -> ok +6t [T 17.36 P 14.63 B 15.73]
t=3642 A1 observe() -> ok +5t [T 17.34 P 14.60 B 15.72]
t=3648 A0 observe() -> ok +6t [T 17.32 P 14.57 B 15.71]
t=3654 A0 observe() -> ok +6t [T 17.30 P 14.53 B 15.70]
t=3663 A1 observe() -> ok +9t [T 17.26 P 14.47 B 15.68]
t=3669 A0 observe() -> ok +6t [T 17.24 P 14.44 B 15.67]
t=3675 A1 observe() -> ok +6t [T 17.22 P 14.40 B 15.66]
t=3682 A0 observe() -> ok +7t [T 17.19 P 14.36 B 15.65]
t=3688 A1 observe() -> ok +6t [T 17.17 P 14.32 B 15.64]
t=3695 A0 observe() -> ok +7t [T 17.14 P 14.28 B 15.63]
t=3701 A1 observe() -> ok +6t [T 17.12 P 14.24 B 15.62]
t=3709 A0 observe() -> ok +8t [T 17.09 P 14.19 B 15.60]
t=3715 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 17.07 P 14.15 B 15.59]
t=3722 A0 observe() -> ok +6t [T 17.04 P 14.11 B 15.58]
t=3729 A1 observe() -> ok +7t [T 17.02 P 14.07 B 15.57]
t=3736 A0 observe() -> ok +7t [T 16.99 P 14.03 B 15.56]
t=3744 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 16.96 P 13.97 B 15.54]
t=3750 A1 observe() -> ok +5t [T 16.94 P 13.94 B 15.53]
t=3756 A0 observe() -> ok +6t [T 16.92 P 13.90 B 15.52]
t=3765 A1 observe() -> ok +9t [T 16.88 P 13.85 B 15.51]
t=3772 A0 observe() -> ok +7t [T 16.86 P 13.80 B 15.50]
t=3779 A1 observe() -> ok +7t [T 16.83 P 13.76 B 15.48]
t=3787 A1 observe() -> ok +8t [T 16.80 P 13.71 B 15.47]
t=3793 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 16.77 P 13.67 B 15.46]
t=3801 A0 observe() -> ok +7t [T 16.75 P 13.63 B 15.45]
t=3808 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 19.72 P 13.58 B 15.43]
t=3815 A1 observe() -> ok +6t [T 19.69 P 13.54 B 15.42]
t=3822 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 19.66 P 13.49 B 15.41]
t=3829 A0 observe() -> ok +6t [T 19.64 P 13.45 B 15.40]
t=3836 A1 observe() -> ok +7t [T 19.62 P 13.41 B 15.38]
t=3843 A0 observe() -> ok +7t [T 19.59 P 13.37 B 15.37]
t=3857 A1 observe() -> ok +14t [T 19.54 P 13.28 B 15.35]
t=3863 A0 observe() -> ok +6t [T 19.51 P 13.24 B 15.34]
t=3885 A1 observe() -> ok +22t [T 19.43 P 13.11 B 15.30]
t=3908 A0 observe() -> ok +23t [T 19.35 P 12.97 B 15.26]
t=3923 A1 observe() -> ok +15t [T 19.29 P 12.88 B 15.23]
t=3936 A0 observe() -> ok +13t [T 19.24 P 12.80 B 15.21]
t=3997 A1 observe() -> ok +61t [T 19.01 P 12.42 B 15.11]
t=4200 A0 observe() -> ok +203t [T 18.25 P 11.17 B 14.76]
t=4329 A1 observe() -> ok +129t [T 17.77 P 10.38 B 14.53]
t=4433 A0 observe() -> ok +104t [T 17.38 P 9.74 B 14.35]
t=4694 A1 process(input_slot=0,station=0) -> started +261t STALE(arrival_bet,age=None) [T 16.39 P 8.13 B 13.90]
t=4962 A0 observe() -> ok +267t [T 15.39 P 6.49 B 13.44]
t=5067 A1 observe() -> ok +105t [T 15.00 P 5.84 B 13.26]
