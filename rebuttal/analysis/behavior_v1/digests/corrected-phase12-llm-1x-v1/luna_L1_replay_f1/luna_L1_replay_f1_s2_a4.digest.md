## H. HEADER
t=0-4878 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s2_a4 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=2
t=0-4878 outcome=loss survival=4878/18000 realized_gap=63.10 cv=0.97 turns: decision=469 dispatch=63 dispatch_all=64 observe=404 clock=0 get_rules=0 no_tool=0 fail=2
t=0-4878 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=6.667 censored=None infra_excluded=False
t=0-4878 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-4878 digest_version=1.1 est_tokens=12931 compressed=none warnings=1
t=0-4878 WARNING summary survival_ticks=4878 vs trace last tick=4889

## M. BUFFER MILESTONES
t=330 0% T=18.8/100 P=22.4/100 B=19.4/100 I=100.0
t=1800 10% T=16.3/100 P=13.6/100 B=16.9/100 I=100.0
t=3595 20% T=23.5/100 P=0.0/100(OFF) B=15.8/100 I=90.7
t=330 thermal first < 25% of max (18.76/100)
t=330 power first < 25% of max (22.36/100)
t=2253 power first < 10% of max (9.99/100)
t=330 biofilter first < 25% of max (19.43/100)
t=3507-3841 power OFFLINE 334t | at onset: 
t=4250-4878 power OFFLINE until death/horizon | at onset: 
t=3507 integrity first < 100 (99.50)
t=4878 integrity floor 0.00
t=4878 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=602-1269 A0.C1 Z0>Z3 ?t | gather x1 node10 ? | >Z0 ?t | process x1 | deposit x1 power [P 15.5->18.4] | idle 409t in 4 spans | turns: 5 dispatch, 13 observe, 0 clock, 0 fail
t=1270-1933 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->20.9] | idle 325t in 2 spans (long: t=1566-1851) | turns: 5 dispatch, 45 observe, 0 clock, 0 fail
t=1934-2390 A0.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->21.1] | idle 219t in 3 spans | turns: 5 dispatch, 37 observe, 0 clock, 0 fail
t=2391-2936 A0.C4 Z0>Z2>Z2 ?t | RETARGET t=2554>Z2 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.5->21.5] | idle 302t in 3 spans | turns: 7 dispatch, 36 observe, 0 clock, 1 fail
t=2937-3356 A0.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.5->24.5] | idle 165t in 1 spans | turns: 5 dispatch, 31 observe, 0 clock, 0 fail
t=3357-3871 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.6->24.5] | idle 248t in 2 spans | turns: 5 dispatch, 36 observe, 0 clock, 0 fail
t=3872-4889 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 362t in 2 spans (long: t=4216-4519) | turns: 3 dispatch, 11 observe, 0 clock, 0 fail
t=0-4878 A0 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'?': 1, 'thermal': 6} mean_cycle=612t idle=2030t (41.6% of survival; threshold 25t of loop 500t) turns={'observe': 210, 'move_to': 16, 'gather': 8, 'process': 6, 'deposit': 6}
t=679-1400 A1.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.8->17.8] | idle 366t in 3 spans (long: t=1043-1331) | turns: 5 dispatch, 18 observe, 0 clock, 0 fail
t=1401-1865 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.2->18.2] | idle 211t in 2 spans | turns: 5 dispatch, 33 observe, 0 clock, 0 fail
t=1866-2582 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.7->17.7] | idle 370t in 3 spans (long: t=2205-2484) | turns: 5 dispatch, 47 observe, 0 clock, 0 fail
t=2583-3259 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.9->22.9] | idle 417t in 4 spans (long: t=2908-3185) | turns: 5 dispatch, 47 observe, 0 clock, 1 fail
t=3260-3889 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 325t in 3 spans | turns: 5 dispatch, 40 observe, 0 clock, 0 fail
t=3890-4889 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 401t in 2 spans (long: t=4286-4576) | turns: 3 dispatch, 8 observe, 0 clock, 0 fail
t=0-4878 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'thermal': 4, 'biofilter': 1, 'power': 1} mean_cycle=701t idle=2090t (42.8% of survival; threshold 25t of loop 500t) turns={'observe': 194, 'move_to': 12, 'gather': 7, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 60/65 dispatch turns (basis action already ended: 38; arrival bets while basis showed en route: 22; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=330 E.2 request_retries=1 on observe
t=601 E.3 conversation_reset (not tied to a compaction row)
t=714 E.4 conversation_reset (not tied to a compaction row)
t=826 E.5 conversation_reset (not tied to a compaction row)
t=877 E.6 conversation_reset (not tied to a compaction row)
t=939 E.7 conversation_reset (not tied to a compaction row)
t=959 E.8 conversation_reset (not tied to a compaction row)
t=997 E.9 conversation_reset (not tied to a compaction row)
t=1023 E.10 conversation_reset (not tied to a compaction row)
t=1068 E.11 conversation_reset (not tied to a compaction row)
t=1096 E.12 conversation_reset (not tied to a compaction row)
t=1138 E.13 conversation_reset (not tied to a compaction row)
t=1158 E.14 conversation_reset (not tied to a compaction row)
t=1172 E.15 conversation_reset (not tied to a compaction row)
t=1195 E.16 conversation_reset (not tied to a compaction row)
t=1219 E.17 conversation_reset (not tied to a compaction row)
t=1253 E.18 conversation_reset (not tied to a compaction row)
t=1277 E.19 conversation_reset (not tied to a compaction row)
t=1292 E.20 conversation_reset (not tied to a compaction row)
t=1309 E.21 conversation_reset (not tied to a compaction row)
t=1324 E.22 conversation_reset (not tied to a compaction row)
t=1339 E.23 conversation_reset (not tied to a compaction row)
t=1354 E.24 conversation_reset (not tied to a compaction row)
t=1367 E.25 conversation_reset (not tied to a compaction row)
t=1380 E.26 conversation_reset (not tied to a compaction row)
t=1393 E.27 conversation_reset (not tied to a compaction row)
t=1407 E.28 conversation_reset (not tied to a compaction row)
t=1418 E.29 conversation_reset (not tied to a compaction row)
t=1431 E.30 conversation_reset (not tied to a compaction row)
t=1444 E.31 conversation_reset (not tied to a compaction row)
t=1456 E.32 conversation_reset (not tied to a compaction row)
t=1468 E.33 conversation_reset (not tied to a compaction row)
t=1480 E.34 conversation_reset (not tied to a compaction row)
t=1493 E.35 conversation_reset (not tied to a compaction row)
t=1508 E.36 conversation_reset (not tied to a compaction row)
t=1522 E.37 conversation_reset (not tied to a compaction row)
t=1534 E.38 conversation_reset (not tied to a compaction row)
t=1547 E.39 conversation_reset (not tied to a compaction row)
t=1559 E.40 conversation_reset (not tied to a compaction row)
t=1572 E.41 conversation_reset (not tied to a compaction row)
t=1585 E.42 conversation_reset (not tied to a compaction row)
t=1597 E.43 conversation_reset (not tied to a compaction row)
t=1611 E.44 conversation_reset (not tied to a compaction row)
t=1623 E.45 conversation_reset (not tied to a compaction row)
t=1634 E.46 conversation_reset (not tied to a compaction row)
t=1646 E.47 conversation_reset (not tied to a compaction row)
t=1658 E.48 conversation_reset (not tied to a compaction row)
t=1669 E.49 conversation_reset (not tied to a compaction row)
t=1681 E.50 conversation_reset (not tied to a compaction row)
t=1696 E.51 conversation_reset (not tied to a compaction row)
t=1707 E.52 conversation_reset (not tied to a compaction row)
t=1719 E.53 conversation_reset (not tied to a compaction row)
t=1731 E.54 conversation_reset (not tied to a compaction row)
t=1744 E.55 conversation_reset (not tied to a compaction row)
t=1757 E.56 conversation_reset (not tied to a compaction row)
t=1769 E.57 conversation_reset (not tied to a compaction row)
t=1781 E.58 conversation_reset (not tied to a compaction row)
t=1794 E.59 conversation_reset (not tied to a compaction row)
t=1806 E.60 conversation_reset (not tied to a compaction row)
t=1819 E.61 conversation_reset (not tied to a compaction row)
t=1832 E.62 conversation_reset (not tied to a compaction row)
t=1845 E.63 conversation_reset (not tied to a compaction row)
t=1858 E.64 conversation_reset (not tied to a compaction row)
t=1872 E.65 conversation_reset (not tied to a compaction row)
t=1887 E.66 conversation_reset (not tied to a compaction row)
t=1899 E.67 conversation_reset (not tied to a compaction row)
t=1911 E.68 conversation_reset (not tied to a compaction row)
t=1923 E.69 conversation_reset (not tied to a compaction row)
t=1940 E.70 conversation_reset (not tied to a compaction row)
t=1953 E.71 conversation_reset (not tied to a compaction row)
t=1964 E.72 conversation_reset (not tied to a compaction row)
t=1975 E.73 conversation_reset (not tied to a compaction row)
t=1988 E.74 conversation_reset (not tied to a compaction row)
t=1999 E.75 conversation_reset (not tied to a compaction row)
t=2011 E.76 conversation_reset (not tied to a compaction row)
t=2024 E.77 conversation_reset (not tied to a compaction row)
t=2035 E.78 conversation_reset (not tied to a compaction row)
t=2048 E.79 conversation_reset (not tied to a compaction row)
t=2060 E.80 conversation_reset (not tied to a compaction row)
t=2071 E.81 conversation_reset (not tied to a compaction row)
t=2084 E.82 conversation_reset (not tied to a compaction row)
t=2096 E.83 conversation_reset (not tied to a compaction row)
t=2107 E.84 conversation_reset (not tied to a compaction row)
t=2119 E.85 conversation_reset (not tied to a compaction row)
t=2133 E.86 conversation_reset (not tied to a compaction row)
t=2146 E.87 conversation_reset (not tied to a compaction row)
t=2159 E.88 conversation_reset (not tied to a compaction row)
t=2175 E.89 conversation_reset (not tied to a compaction row)
t=2187 E.90 conversation_reset (not tied to a compaction row)
t=2198 E.91 conversation_reset (not tied to a compaction row)
t=2211 E.92 conversation_reset (not tied to a compaction row)
t=2223 E.93 conversation_reset (not tied to a compaction row)
t=2236 E.94 conversation_reset (not tied to a compaction row)
t=2247 E.95 conversation_reset (not tied to a compaction row)
t=2259 E.96 conversation_reset (not tied to a compaction row)
t=2273 E.97 conversation_reset (not tied to a compaction row)
t=2285 E.98 conversation_reset (not tied to a compaction row)
t=2297 E.99 conversation_reset (not tied to a compaction row)
t=2309 E.100 conversation_reset (not tied to a compaction row)
t=2321 E.101 conversation_reset (not tied to a compaction row)
t=2334 E.102 conversation_reset (not tied to a compaction row)
t=2346 E.103 conversation_reset (not tied to a compaction row)
t=2358 E.104 conversation_reset (not tied to a compaction row)
t=2370 E.105 conversation_reset (not tied to a compaction row)
t=2383 E.106 conversation_reset (not tied to a compaction row)
t=2397 E.107 conversation_reset (not tied to a compaction row)
t=2409 E.108 conversation_reset (not tied to a compaction row)
t=2422 E.109 conversation_reset (not tied to a compaction row)
t=2434 E.110 conversation_reset (not tied to a compaction row)
t=2446 E.111 conversation_reset (not tied to a compaction row)
t=2458 E.112 conversation_reset (not tied to a compaction row)
t=2471 E.113 conversation_reset (not tied to a compaction row)
t=2484 E.114 conversation_reset (not tied to a compaction row)
t=2497 E.115 conversation_reset (not tied to a compaction row)
t=2510 E.116 conversation_reset (not tied to a compaction row)
t=2521 E.117 conversation_reset (not tied to a compaction row)
t=2534 E.118 conversation_reset (not tied to a compaction row)
t=2541 E.119 A0 gather(resource_type=GeothermalOre) -> failed_precondition valid=false | at ?; inv []; station 0/2
t=2547 E.120 conversation_reset (not tied to a compaction row)
t=2562 E.121 conversation_reset (not tied to a compaction row)
t=2575 E.122 conversation_reset (not tied to a compaction row)
t=2588 E.123 conversation_reset (not tied to a compaction row)
t=2602 E.124 conversation_reset (not tied to a compaction row)
t=2614 E.125 conversation_reset (not tied to a compaction row)
t=2629 E.126 conversation_reset (not tied to a compaction row)
t=2642 E.127 conversation_reset (not tied to a compaction row)
t=2653 E.128 conversation_reset (not tied to a compaction row)
t=2664 E.129 conversation_reset (not tied to a compaction row)
t=2677 E.130 conversation_reset (not tied to a compaction row)
t=2688 E.131 conversation_reset (not tied to a compaction row)
t=2700 E.132 conversation_reset (not tied to a compaction row)
t=2712 E.133 conversation_reset (not tied to a compaction row)
t=2725 E.134 conversation_reset (not tied to a compaction row)
t=2738 E.135 conversation_reset (not tied to a compaction row)
t=2751 E.136 conversation_reset (not tied to a compaction row)
t=2763 E.137 conversation_reset (not tied to a compaction row)
t=2776 E.138 conversation_reset (not tied to a compaction row)
t=2782 E.139 inert gather (rejected) x1 A1 gather(resource_type=GeothermalOre) -> ok with 0 ticks elapsed and no gather started (can_gather empty / node unavailable); first step 271; at ?
t=2788 E.140 conversation_reset (not tied to a compaction row)
t=2800 E.141 conversation_reset (not tied to a compaction row)
t=2812 E.142 conversation_reset (not tied to a compaction row)
t=2824 E.143 conversation_reset (not tied to a compaction row)
t=2836 E.144 conversation_reset (not tied to a compaction row)
t=2848 E.145 conversation_reset (not tied to a compaction row)
t=2859 E.146 conversation_reset (not tied to a compaction row)
t=2874 E.147 conversation_reset (not tied to a compaction row)
t=2887 E.148 conversation_reset (not tied to a compaction row)
t=2901 E.149 conversation_reset (not tied to a compaction row)
t=2915 E.150 conversation_reset (not tied to a compaction row)
t=2927 E.151 conversation_reset (not tied to a compaction row)
t=2942 E.152 conversation_reset (not tied to a compaction row)
t=2955 E.153 conversation_reset (not tied to a compaction row)
t=2967 E.154 conversation_reset (not tied to a compaction row)
t=2979 E.155 conversation_reset (not tied to a compaction row)
t=2994 E.156 conversation_reset (not tied to a compaction row)
t=3006 E.157 conversation_reset (not tied to a compaction row)
t=3020 E.158 conversation_reset (not tied to a compaction row)
t=3032 E.159 conversation_reset (not tied to a compaction row)
t=3045 E.160 conversation_reset (not tied to a compaction row)
t=3056 E.161 conversation_reset (not tied to a compaction row)
t=3068 E.162 conversation_reset (not tied to a compaction row)
t=3080 E.163 conversation_reset (not tied to a compaction row)
t=3093 E.164 conversation_reset (not tied to a compaction row)
t=3105 E.165 conversation_reset (not tied to a compaction row)
t=3118 E.166 conversation_reset (not tied to a compaction row)
t=3130 E.167 conversation_reset (not tied to a compaction row)
t=3142 E.168 conversation_reset (not tied to a compaction row)
t=3154 E.169 conversation_reset (not tied to a compaction row)
t=3166 E.170 conversation_reset (not tied to a compaction row)
t=3179 E.171 conversation_reset (not tied to a compaction row)
t=3192 E.172 conversation_reset (not tied to a compaction row)
t=3203 E.173 conversation_reset (not tied to a compaction row)
t=3215 E.174 conversation_reset (not tied to a compaction row)
t=3227 E.175 conversation_reset (not tied to a compaction row)
t=3240 E.176 conversation_reset (not tied to a compaction row)
t=3253 E.177 conversation_reset (not tied to a compaction row)
t=3266 E.178 conversation_reset (not tied to a compaction row)
t=3278 E.179 conversation_reset (not tied to a compaction row)
t=3290 E.180 conversation_reset (not tied to a compaction row)
t=3303 E.181 conversation_reset (not tied to a compaction row)
t=3315 E.182 conversation_reset (not tied to a compaction row)
t=3326 E.183 conversation_reset (not tied to a compaction row)
t=3338 E.184 conversation_reset (not tied to a compaction row)
t=3350 E.185 conversation_reset (not tied to a compaction row)
t=3363 E.186 conversation_reset (not tied to a compaction row)
t=3377 E.187 conversation_reset (not tied to a compaction row)
t=3392 E.188 conversation_reset (not tied to a compaction row)
t=3404 E.189 conversation_reset (not tied to a compaction row)
t=3415 E.190 conversation_reset (not tied to a compaction row)
t=3427 E.191 conversation_reset (not tied to a compaction row)
t=3439 E.192 conversation_reset (not tied to a compaction row)
t=3451 E.193 conversation_reset (not tied to a compaction row)
t=3463 E.194 conversation_reset (not tied to a compaction row)
t=3476 E.195 conversation_reset (not tied to a compaction row)
t=3488 E.196 conversation_reset (not tied to a compaction row)
t=3501 E.197 conversation_reset (not tied to a compaction row)
t=3507-3841 E.198 integrity 100.0->66.2 over 53 steps (declining)
t=3507 E.199 power OFFLINE (buffer 0.00) | agents: 
t=3514 E.200 conversation_reset (not tied to a compaction row)
t=3526 E.201 conversation_reset (not tied to a compaction row)
t=3538 E.202 conversation_reset (not tied to a compaction row)
t=3551 E.203 conversation_reset (not tied to a compaction row)
t=3562 E.204 conversation_reset (not tied to a compaction row)
t=3575 E.205 conversation_reset (not tied to a compaction row)
t=3586 E.206 conversation_reset (not tied to a compaction row)
t=3601 E.207 conversation_reset (not tied to a compaction row)
t=3614 E.208 conversation_reset (not tied to a compaction row)
t=3626 E.209 conversation_reset (not tied to a compaction row)
t=3638 E.210 conversation_reset (not tied to a compaction row)
t=3650 E.211 conversation_reset (not tied to a compaction row)
t=3662 E.212 conversation_reset (not tied to a compaction row)
t=3675 E.213 conversation_reset (not tied to a compaction row)
t=3688 E.214 conversation_reset (not tied to a compaction row)
t=3701 E.215 conversation_reset (not tied to a compaction row)
t=3714 E.216 conversation_reset (not tied to a compaction row)
t=3729 E.217 conversation_reset (not tied to a compaction row)
t=3741 E.218 conversation_reset (not tied to a compaction row)
t=3755 E.219 conversation_reset (not tied to a compaction row)
t=3768 E.220 conversation_reset (not tied to a compaction row)
t=3780 E.221 conversation_reset (not tied to a compaction row)
t=3792 E.222 conversation_reset (not tied to a compaction row)
t=3805 E.223 conversation_reset (not tied to a compaction row)
t=3818 E.224 conversation_reset (not tied to a compaction row)
t=3830 E.225 conversation_reset (not tied to a compaction row)
t=3841 E.226 power back ONLINE (offline since t=3507)
t=3847 E.227 conversation_reset (not tied to a compaction row)
t=3863 E.228 conversation_reset (not tied to a compaction row)
t=3879 E.229 conversation_reset (not tied to a compaction row)
t=3898 E.230 conversation_reset (not tied to a compaction row)
t=3921 E.231 conversation_reset (not tied to a compaction row)
t=3934 E.232 conversation_reset (not tied to a compaction row)
t=3962 E.233 conversation_reset (not tied to a compaction row)
t=3995 E.234 conversation_reset (not tied to a compaction row)
t=4035 E.235 conversation_reset (not tied to a compaction row)
t=4096 E.236 conversation_reset (not tied to a compaction row)
t=4126 E.237 conversation_reset (not tied to a compaction row)
t=4200 E.238 conversation_reset (not tied to a compaction row)
t=4250-4889 E.239 integrity 66.2->0.0 over 7 steps (declining)
t=4250 E.240 power OFFLINE (buffer 0.00) | agents: 
t=4270 E.241 conversation_reset (not tied to a compaction row)
t=4477 E.242 request_retries=1 on observe
t=4519 E.243 conversation_reset (not tied to a compaction row)
t=4759 E.244 conversation_reset (not tied to a compaction row)
t=4889 E.245 provider_request -> provider_failure
t=4889 E.246 terminal_state -> terminal_loss
t=3995-4878 TERMINAL SEGMENT (last 15 decision turns):
t=3995 A1 observe() -> ok +21t [T 24.02 P 1.76 B 15.11]
t=4006 A0 observe() -> ok +11t [T 23.98 P 1.67 B 15.09]
t=4035 A1 observe() -> ok +29t [T 23.87 P 1.44 B 15.04]
t=4051 A0 observe() -> ok +16t [T 23.81 P 1.31 B 15.01]
t=4096 A1 observe() -> ok +45t [T 23.64 P 0.95 B 14.94]
t=4110 A0 observe() -> ok +14t [T 23.59 P 0.84 B 14.91]
t=4126 A1 observe() -> ok +16t [T 23.53 P 0.71 B 14.88]
t=4179 A0 observe() -> ok +53t [T 23.33 P 0.29 B 14.79]
t=4200 A0 gather(resource_type=GeothermalOre) -> started +21t STALE(arrival_bet,age=None) [T 23.25 P 0.11 B 14.76]
t=4250 A1 observe() -> ok +49t [T 23.06 P 0.00 B 14.67]
t=4270 A1 gather(resource_type=GeothermalOre) -> started +20t STALE(arrival_bet,age=None) [T 22.98 P 0.00 B 14.63]
t=4477 A0 observe() -> ok +206t [T 22.21 P 0.00 B 14.28]
t=4519 A0 move_to(target_zone=0) -> pending +42t STALE(ended,age=None) [T 22.05 P 0.00 B 14.21]
t=4576 A1 move_to(target_zone=0) -> pending +56t STALE(ended,age=None) [T 21.84 P 0.00 B 14.11]
t=4759 A0 observe() -> ok +182t [T 21.15 P 0.00 B 13.79]
t=3707-4878 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3707 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 23.10 P 0.00 B 15.61]
t=3722 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 23.04 P 0.00 B 15.58]
t=3840 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=None) [T 22.60 P 2.99 B 15.38]
t=3854 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 24.54 P 2.88 B 15.35]
t=3871 A0 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 24.48 P 2.74 B 15.32]
t=3889 A1 move_to(target_zone=1) -> pending +10t STALE(ended,age=None) [T 24.41 P 2.60 B 15.29]
t=4200 A0 gather(resource_type=GeothermalOre) -> started +21t STALE(arrival_bet,age=None) [T 23.25 P 0.11 B 14.76]
t=4270 A1 gather(resource_type=GeothermalOre) -> started +20t STALE(arrival_bet,age=None) [T 22.98 P 0.00 B 14.63]
t=4519 A0 move_to(target_zone=0) -> pending +42t STALE(ended,age=None) [T 22.05 P 0.00 B 14.21]
t=4576 A1 move_to(target_zone=0) -> pending +56t STALE(ended,age=None) [T 21.84 P 0.00 B 14.11]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=17 observe=98 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:9
t=1800-3600 dispatch=38 observe=249 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=2 | dispatch balance A0:22 A1:14
t=3600-5400 dispatch=10 observe=57 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:5
t=1940-2113 longest consecutive observe run: 30 turns, 173 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=330 A0 observe() -> ok +329t [T 18.76 P 22.36 B 19.43]
t=497 A1 observe() -> ok +167t [T 18.14 P 21.03 B 19.14]
t=601 A0 move_to(target_zone=3) -> pending +104t [T 17.74 P 20.19 B 18.96]
t=678 A1 move_to(target_zone=1) -> pending +76t [T 17.45 P 19.57 B 18.83]
t=714 A0 observe() -> ok +35t [T 17.32 P 19.29 B 18.77]
t=802 A1 observe() -> ok +88t [T 16.99 P 18.59 B 18.62]
t=826 A0 observe() -> ok +24t [T 16.90 P 18.40 B 18.58]
t=866 A0 gather(resource_node=10) -> started +40t STALE(arrival_bet,age=None) [T 16.75 P 18.07 B 18.51]
t=877 A0 observe() -> ok +10t [T 16.71 P 17.99 B 18.49]
t=911 A1 observe() -> ok +34t [T 16.58 P 17.72 B 18.43]
t=939 A0 observe() -> ok +28t [T 16.48 P 17.49 B 18.38]
t=948 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=None) [T 16.44 P 17.41 B 18.36]
t=959 A1 observe() -> ok +10t [T 16.40 P 17.33 B 18.35]
t=986 A1 gather(resource_type=GeothermalOre) -> started +27t STALE(arrival_bet,age=None) [T 16.30 P 17.11 B 18.30]
t=997 A0 observe() -> ok +10t [T 16.26 P 17.03 B 18.28]
t=1012 A1 observe() -> ok +15t [T 16.21 P 16.91 B 18.26]
t=1023 A0 observe() -> ok +11t [T 16.16 P 16.82 B 18.24]
t=1042 A1 move_to(target_zone=0) -> pending +19t STALE(ended,age=None) [T 16.09 P 16.66 B 18.20]
t=1068 A0 observe() -> ok +25t [T 16.00 P 16.46 B 18.16]
t=1076 A1 observe() -> ok +8t [T 15.97 P 16.40 B 18.14]
t=1096 A0 observe() -> ok +20t [T 15.89 P 16.24 B 18.11]
t=1122 A1 observe() -> ok +26t [T 15.79 P 16.03 B 18.07]
t=1138 A0 observe() -> ok +16t [T 15.73 P 15.90 B 18.04]
t=1145 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 15.70 P 15.84 B 18.02]
t=1158 A1 observe() -> ok +12t [T 15.66 P 15.74 B 18.00]
t=1165 A0 observe() -> ok +7t [T 15.63 P 15.69 B 17.99]
t=1172 A1 observe() -> ok +7t [T 15.61 P 15.63 B 17.98]
t=1185 A0 observe() -> ok +13t [T 15.56 P 15.53 B 17.96]
t=1195 A0 deposit(target=0,slot=1) -> success +10t STALE(ended,age=None) [T 15.52 P 18.44 B 17.94]
t=1203 A1 observe() -> ok +7t [T 15.49 P 18.38 B 17.93]
t=1219 A0 observe() -> ok +16t [T 15.43 P 18.25 B 17.90]
t=1244 A1 observe() -> ok +25t [T 15.34 P 18.05 B 17.86]
t=1253 A0 observe() -> ok +9t [T 15.30 P 17.98 B 17.84]
t=1269 A0 move_to(target_zone=1) -> pending +16t STALE(ended,age=None) [T 15.24 P 17.85 B 17.81]
t=1277 A1 observe() -> ok +7t [T 15.21 P 17.79 B 17.80]
t=1285 A0 observe() -> ok +8t [T 15.18 P 17.73 B 17.78]
t=1292 A1 observe() -> ok +7t [T 15.16 P 17.67 B 17.77]
t=1298 A0 observe() -> ok +6t [T 15.13 P 17.62 B 17.76]
t=1309 A1 observe() -> ok +11t [T 15.09 P 17.53 B 17.74]
t=1318 A0 observe() -> ok +9t [T 15.06 P 17.46 B 17.73]
t=1324 A1 observe() -> ok +6t [T 15.04 P 17.41 B 17.72]
t=1331 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 15.01 P 17.35 B 17.70]
t=1339 A0 observe() -> ok +7t [T 14.98 P 17.29 B 17.69]
t=1347 A1 observe() -> ok +8t [T 14.95 P 17.23 B 17.68]
t=1354 A0 observe() -> ok +7t [T 14.92 P 17.17 B 17.67]
t=1360 A1 observe() -> ok +6t [T 14.90 P 17.13 B 17.66]
t=1367 A0 observe() -> ok +7t [T 14.87 P 17.07 B 17.64]
t=1374 A1 observe() -> ok +7t [T 14.85 P 17.01 B 17.63]
t=1380 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 17.82 P 16.96 B 17.62]
t=1387 A0 observe() -> ok +6t [T 17.80 P 16.91 B 17.61]
t=1393 A1 observe() -> ok +6t [T 17.78 P 16.86 B 17.60]
t=1400 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 17.75 P 16.80 B 17.58]
t=1407 A0 observe() -> ok +6t [T 17.72 P 16.75 B 17.57]
t=1413 A1 observe() -> ok +6t [T 17.70 P 16.70 B 17.56]
t=1418 A0 observe() -> ok +5t [T 17.68 P 16.66 B 17.56]
t=1425 A1 observe() -> ok +7t [T 17.66 P 16.61 B 17.54]
t=1431 A0 observe() -> ok +6t [T 17.63 P 16.56 B 17.53]
t=1438 A0 observe() -> ok +7t [T 17.61 P 16.50 B 17.52]
t=1444 A1 observe() -> ok +6t [T 17.59 P 16.45 B 17.51]
t=1449 A0 observe() -> ok +5t [T 17.57 P 16.41 B 17.50]
t=1456 A1 observe() -> ok +7t [T 17.54 P 16.36 B 17.49]
t=1462 A0 observe() -> ok +6t [T 17.52 P 16.31 B 17.48]
t=1468 A0 observe() -> ok +6t [T 17.50 P 16.26 B 17.47]
t=1474 A1 observe() -> ok +6t [T 17.47 P 16.21 B 17.46]
t=1480 A0 observe() -> ok +6t [T 17.45 P 16.17 B 17.45]
t=1487 A1 observe() -> ok +7t [T 17.42 P 16.11 B 17.44]
t=1493 A0 observe() -> ok +6t [T 17.40 P 16.06 B 17.43]
t=1502 A1 observe() -> ok +9t [T 17.37 P 15.99 B 17.41]
t=1508 A0 observe() -> ok +6t [T 17.35 P 15.94 B 17.40]
t=1516 A0 observe() -> ok +8t [T 17.32 P 15.88 B 17.39]
t=1522 A1 observe() -> ok +6t [T 17.29 P 15.83 B 17.38]
t=1529 A0 observe() -> ok +7t [T 17.27 P 15.77 B 17.36]
t=1534 A1 observe() -> ok +5t [T 17.25 P 15.73 B 17.36]
t=1540 A0 observe() -> ok +6t [T 17.23 P 15.69 B 17.34]
t=1547 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 17.20 P 15.62 B 17.33]
t=1553 A1 observe() -> ok +5t [T 17.18 P 15.58 B 17.32]
t=1559 A0 observe() -> ok +6t [T 17.15 P 15.53 B 17.31]
t=1565 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 17.13 P 15.48 B 17.30]
t=1572 A1 observe() -> ok +6t [T 17.11 P 15.43 B 17.29]
t=1578 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 17.08 P 15.38 B 17.28]
t=1585 A0 observe() -> ok +6t [T 17.06 P 15.33 B 17.27]
t=1591 A1 observe() -> ok +6t [T 17.03 P 15.28 B 17.26]
t=1597 A0 observe() -> ok +6t [T 17.01 P 15.23 B 17.25]
t=1605 A1 observe() -> ok +8t [T 16.98 P 15.17 B 17.23]
t=1611 A0 observe() -> ok +6t [T 16.96 P 15.12 B 17.22]
t=1616 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=None) [T 16.94 P 15.07 B 17.21]
t=1623 A0 observe() -> ok +6t [T 16.91 P 15.02 B 17.20]
t=1629 A1 observe() -> ok +6t [T 16.89 P 14.98 B 17.19]
t=1634 A0 observe() -> ok +5t [T 16.87 P 14.94 B 17.18]
t=1640 A1 observe() -> ok +6t [T 16.85 P 14.89 B 17.17]
t=1646 A0 observe() -> ok +6t [T 16.83 P 14.84 B 17.16]
t=1652 A1 observe() -> ok +6t [T 16.81 P 14.79 B 17.15]
t=1658 A0 observe() -> ok +6t [T 16.78 P 14.74 B 17.14]
t=1664 A1 observe() -> ok +6t [T 16.76 P 14.70 B 17.13]
t=1669 A0 observe() -> ok +5t [T 16.74 P 14.66 B 17.12]
t=1675 A1 observe() -> ok +6t [T 16.72 P 14.61 B 17.11]
t=1681 A0 observe() -> ok +6t [T 16.70 P 14.56 B 17.10]
t=1690 A1 observe() -> ok +9t [T 16.66 P 14.49 B 17.09]
t=1696 A0 observe() -> ok +6t [T 16.64 P 14.44 B 17.08]
t=1701 A1 observe() -> ok +5t [T 16.62 P 14.40 B 17.07]
t=1707 A0 observe() -> ok +6t [T 16.60 P 14.35 B 17.06]
t=1713 A1 observe() -> ok +6t [T 16.58 P 14.30 B 17.05]
t=1719 A0 observe() -> ok +6t [T 16.55 P 14.26 B 17.04]
t=1724 A1 observe() -> ok +5t [T 16.54 P 14.22 B 17.03]
t=1731 A0 observe() -> ok +7t [T 16.51 P 14.16 B 17.02]
t=1738 A1 observe() -> ok +7t [T 16.48 P 14.10 B 17.00]
t=1744 A1 observe() -> ok +6t [T 16.46 P 14.06 B 16.99]
t=1751 A0 observe() -> ok +7t [T 16.43 P 14.00 B 16.98]
t=1757 A1 observe() -> ok +6t [T 16.41 P 13.95 B 16.97]
t=1763 A1 observe() -> ok +6t [T 16.39 P 13.90 B 16.96]
t=1769 A1 observe() -> ok +6t [T 16.37 P 13.86 B 16.95]
t=1776 A0 observe() -> ok +7t [T 16.34 P 13.80 B 16.94]
t=1781 A1 observe() -> ok +5t [T 16.32 P 13.76 B 16.93]
t=1788 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 16.29 P 13.70 B 16.92]
t=1794 A0 observe() -> ok +5t [T 16.27 P 13.66 B 16.91]
t=1800 A1 observe() -> ok +6t [T 16.25 P 13.61 B 16.90]
t=1806 A0 observe() -> ok +6t [T 16.23 P 13.56 B 16.89]
t=1813 A1 observe() -> ok +7t [T 16.20 P 13.50 B 16.87]
t=1819 A1 observe() -> ok +6t [T 16.18 P 13.46 B 16.86]
t=1824 A1 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 18.16 P 13.41 B 16.85]
t=1832 A0 observe() -> ok +7t [T 18.13 P 13.35 B 16.84]
t=1838 A1 observe() -> ok +6t [T 18.11 P 13.30 B 16.83]
t=1845 A0 observe() -> ok +7t [T 18.08 P 13.25 B 16.82]
t=1851 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 18.06 P 13.19 B 16.81]
t=1858 A1 observe() -> ok +6t [T 18.03 P 13.14 B 16.80]
t=1865 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 18.00 P 13.08 B 16.78]
t=1872 A0 observe() -> ok +6t [T 17.98 P 13.03 B 16.77]
t=1878 A1 observe() -> ok +6t [T 17.96 P 12.98 B 16.76]
t=1887 A0 observe() -> ok +9t [T 17.92 P 12.91 B 16.75]
t=1892 A0 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 20.90 P 12.86 B 16.74]
t=1899 A0 observe() -> ok +6t [T 20.88 P 12.82 B 16.73]
t=1904 A1 observe() -> ok +5t [T 20.86 P 12.78 B 16.72]
t=1911 A0 observe() -> ok +7t [T 20.83 P 12.72 B 16.70]
t=1916 A1 observe() -> ok +5t [T 20.82 P 12.68 B 16.70]
t=1923 A0 observe() -> ok +7t [T 20.79 P 12.62 B 16.68]
t=1933 A0 move_to(target_zone=2) -> pending +10t STALE(ended,age=None) [T 20.75 P 12.54 B 16.67]
t=1940 A0 observe() -> ok +6t [T 20.73 P 12.49 B 16.65]
t=1946 A1 observe() -> ok +6t [T 20.70 P 12.44 B 16.64]
t=1953 A0 observe() -> ok +7t [T 20.68 P 12.39 B 16.63]
t=1958 A1 observe() -> ok +5t [T 20.66 P 12.35 B 16.62]
t=1964 A0 observe() -> ok +6t [T 20.64 P 12.30 B 16.61]
t=1969 A0 observe() -> ok +5t [T 20.62 P 12.26 B 16.60]
t=1975 A1 observe() -> ok +6t [T 20.59 P 12.21 B 16.59]
t=1982 A0 observe() -> ok +7t [T 20.57 P 12.15 B 16.58]
t=1988 A1 observe() -> ok +6t [T 20.55 P 12.11 B 16.57]
t=1993 A0 observe() -> ok +5t [T 20.53 P 12.07 B 16.56]
t=1999 A1 observe() -> ok +6t [T 20.50 P 12.02 B 16.55]
t=2005 A0 observe() -> ok +6t [T 20.48 P 11.97 B 16.54]
t=2011 A0 observe() -> ok +6t [T 20.46 P 11.92 B 16.53]
t=2018 A1 observe() -> ok +7t [T 20.43 P 11.87 B 16.52]
t=2024 A0 observe() -> ok +6t [T 20.41 P 11.82 B 16.51]
t=2030 A1 observe() -> ok +6t [T 20.39 P 11.77 B 16.50]
t=2035 A0 observe() -> ok +5t [T 20.37 P 11.73 B 16.49]
t=2042 A1 observe() -> ok +7t [T 20.34 P 11.67 B 16.48]
t=2048 A0 observe() -> ok +6t [T 20.32 P 11.63 B 16.47]
t=2054 A1 observe() -> ok +6t [T 20.30 P 11.58 B 16.46]
t=2060 A0 observe() -> ok +6t [T 20.28 P 11.53 B 16.45]
t=2066 A1 observe() -> ok +6t [T 20.25 P 11.48 B 16.44]
t=2071 A0 observe() -> ok +5t [T 20.23 P 11.44 B 16.43]
t=2077 A0 observe() -> ok +6t [T 20.21 P 11.39 B 16.42]
t=2084 A1 observe() -> ok +7t [T 20.19 P 11.34 B 16.41]
t=2090 A0 observe() -> ok +6t [T 20.16 P 11.29 B 16.40]
t=2096 A1 observe() -> ok +6t [T 20.14 P 11.24 B 16.39]
t=2101 A0 observe() -> ok +5t [T 20.12 P 11.20 B 16.38]
t=2107 A1 observe() -> ok +6t [T 20.10 P 11.15 B 16.37]
t=2113 A0 observe() -> ok +6t [T 20.08 P 11.11 B 16.36]
t=2119 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 20.05 P 11.05 B 16.34]
t=2126 A1 observe() -> ok +6t [T 20.03 P 11.00 B 16.33]
t=2133 A0 observe() -> ok +7t [T 20.00 P 10.95 B 16.32]
t=2139 A1 observe() -> ok +6t [T 19.98 P 10.90 B 16.31]
t=2146 A0 observe() -> ok +7t [T 19.95 P 10.84 B 16.30]
t=2152 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 19.93 P 10.79 B 16.29]
t=2159 A1 observe() -> ok +6t [T 19.90 P 10.74 B 16.28]
t=2166 A1 gather(resource_type=XenofloraSample) -> started +7t STALE(arrival_bet,age=None) [T 19.87 P 10.67 B 16.26]
t=2175 A1 observe() -> ok +8t [T 19.84 P 10.61 B 16.25]
t=2181 A0 observe() -> ok +6t [T 19.82 P 10.56 B 16.24]
t=2187 A0 observe() -> ok +6t [T 19.80 P 10.51 B 16.23]
t=2192 A1 observe() -> ok +5t [T 19.78 P 10.47 B 16.22]
t=2198 A0 observe() -> ok +6t [T 19.76 P 10.43 B 16.21]
t=2204 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 19.73 P 10.37 B 16.20]
t=2211 A0 observe() -> ok +6t [T 19.71 P 10.32 B 16.19]
t=2218 A1 observe() -> ok +7t [T 19.68 P 10.27 B 16.18]
t=2223 A0 observe() -> ok +5t [T 19.66 P 10.23 B 16.17]
t=2229 A1 observe() -> ok +6t [T 19.64 P 10.18 B 16.16]
t=2236 A0 observe() -> ok +7t [T 19.62 P 10.12 B 16.14]
t=2241 A0 observe() -> ok +5t [T 19.60 P 10.08 B 16.14]
t=2247 A1 observe() -> ok +6t [T 19.57 P 10.03 B 16.13]
t=2253 A0 observe() -> ok +6t [T 19.55 P 9.99 B 16.12]
t=2259 A1 observe() -> ok +6t [T 19.53 P 9.94 B 16.10]
t=2267 A0 observe() -> ok +8t [T 19.50 P 9.87 B 16.09]
t=2273 A1 observe() -> ok +6t [T 19.48 P 9.83 B 16.08]
t=2279 A0 observe() -> ok +6t [T 19.45 P 9.78 B 16.07]
t=2285 A1 observe() -> ok +6t [T 19.43 P 9.73 B 16.06]
t=2290 A0 observe() -> ok +5t [T 19.41 P 9.69 B 16.05]
t=2297 A1 observe() -> ok +7t [T 19.39 P 9.63 B 16.04]
t=2303 A0 observe() -> ok +6t [T 19.36 P 9.59 B 16.03]
t=2309 A0 observe() -> ok +6t [T 19.34 P 9.54 B 16.02]
t=2314 A0 observe() -> ok +5t [T 19.32 P 9.50 B 16.01]
t=2321 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 19.29 P 9.44 B 16.00]
t=2327 A1 observe() -> ok +5t [T 19.27 P 9.40 B 15.99]
t=2334 A0 observe() -> ok +7t [T 19.25 P 9.34 B 15.98]
t=2340 A1 observe() -> ok +6t [T 19.23 P 9.29 B 15.97]
t=2346 A0 observe() -> ok +6t [T 19.20 P 9.24 B 15.95]
t=2352 A1 observe() -> ok +6t [T 19.18 P 9.20 B 15.94]
t=2358 A0 observe() -> ok +6t [T 19.16 P 9.15 B 15.93]
t=2363 A0 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 21.14 P 9.10 B 15.92]
t=2370 A1 observe() -> ok +6t [T 21.11 P 9.05 B 15.91]
t=2377 A0 observe() -> ok +7t [T 21.09 P 9.00 B 15.90]
t=2383 A1 observe() -> ok +6t [T 21.06 P 8.95 B 15.89]
t=2390 A0 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 21.03 P 8.88 B 15.88]
t=2397 A1 observe() -> ok +6t [T 21.01 P 8.84 B 15.87]
t=2403 A0 observe() -> ok +6t [T 20.99 P 8.79 B 15.86]
t=2409 A1 observe() -> ok +6t [T 20.97 P 8.74 B 15.85]
t=2416 A0 observe() -> ok +7t [T 20.94 P 8.68 B 15.83]
t=2422 A1 observe() -> ok +6t [T 20.92 P 8.64 B 15.82]
t=2428 A0 observe() -> ok +6t [T 20.90 P 8.59 B 15.81]
t=2434 A1 observe() -> ok +6t [T 20.87 P 8.54 B 15.80]
t=2440 A1 observe() -> ok +6t [T 20.85 P 8.49 B 15.79]
t=2446 A0 observe() -> ok +6t [T 20.83 P 8.44 B 15.78]
t=2452 A1 observe() -> ok +6t [T 20.81 P 8.40 B 15.77]
t=2458 A0 observe() -> ok +6t [T 20.78 P 8.35 B 15.76]
t=2465 A1 observe() -> ok +7t [T 20.76 P 8.29 B 15.75]
t=2471 A0 observe() -> ok +6t [T 20.73 P 8.24 B 15.74]
t=2477 A1 observe() -> ok +6t [T 20.71 P 8.20 B 15.73]
t=2484 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 20.68 P 8.13 B 15.72]
t=2491 A1 observe() -> ok +6t [T 20.66 P 8.08 B 15.70]
t=2497 A0 observe() -> ok +6t [T 20.64 P 8.04 B 15.69]
t=2504 A1 observe() -> ok +7t [T 20.61 P 7.98 B 15.68]
t=2510 A1 observe() -> ok +6t [T 20.59 P 7.93 B 15.67]
t=2516 A1 observe() -> ok +6t [T 20.57 P 7.88 B 15.66]
t=2521 A1 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 20.54 P 7.84 B 17.65]
t=2528 A0 observe() -> ok +6t [T 20.52 P 7.79 B 17.64]
t=2534 A1 observe() -> ok +6t [T 20.50 P 7.74 B 17.63]
t=2541 A0 gather(resource_type=GeothermalOre) -> failed_precondition valid=false +7t [T 20.47 P 7.68 B 17.62]
t=2547 A0 observe() -> ok +5t [T 20.45 P 7.64 B 17.61]
t=2553 A0 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 20.42 P 7.58 B 17.60]
t=2562 A0 observe() -> ok +8t [T 20.39 P 7.52 B 17.58]
t=2568 A0 gather(resource_type=GeothermalOre) -> started +6t [T 20.37 P 7.46 B 17.57]
t=2575 A1 observe() -> ok +6t [T 20.34 P 7.41 B 17.56]
t=2582 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 20.31 P 7.35 B 17.55]
t=2588 A0 observe() -> ok +5t [T 20.30 P 7.31 B 17.54]
t=2594 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 20.27 P 7.25 B 17.53]
t=2602 A1 observe() -> ok +7t [T 20.24 P 7.20 B 17.51]
t=2608 A0 observe() -> ok +6t [T 20.22 P 7.15 B 17.50]
t=2614 A1 observe() -> ok +6t [T 20.20 P 7.10 B 17.49]
t=2623 A0 observe() -> ok +9t [T 20.16 P 7.03 B 17.48]
t=2629 A1 observe() -> ok +6t [T 20.14 P 6.98 B 17.47]
t=2636 A0 observe() -> ok +7t [T 20.12 P 6.92 B 17.45]
t=2642 A1 observe() -> ok +6t [T 20.09 P 6.88 B 17.44]
t=2647 A0 observe() -> ok +5t [T 20.07 P 6.84 B 17.44]
t=2653 A1 observe() -> ok +6t [T 20.05 P 6.79 B 17.43]
t=2658 A0 observe() -> ok +5t [T 20.03 P 6.75 B 17.42]
t=2664 A1 observe() -> ok +6t [T 20.01 P 6.70 B 17.41]
t=2671 A0 observe() -> ok +7t [T 19.98 P 6.64 B 17.39]
t=2677 A1 observe() -> ok +6t [T 19.96 P 6.60 B 17.38]
t=2682 A0 observe() -> ok +5t [T 19.94 P 6.56 B 17.38]
t=2688 A1 observe() -> ok +6t [T 19.92 P 6.51 B 17.37]
t=2694 A0 observe() -> ok +6t [T 19.90 P 6.46 B 17.35]
t=2700 A1 observe() -> ok +6t [T 19.88 P 6.41 B 17.34]
t=2706 A0 observe() -> ok +6t [T 19.85 P 6.37 B 17.33]
t=2712 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 19.83 P 6.31 B 17.32]
t=2719 A1 observe() -> ok +6t [T 19.80 P 6.26 B 17.31]
t=2725 A0 observe() -> ok +6t [T 19.78 P 6.21 B 17.30]
t=2731 A1 observe() -> ok +6t [T 19.76 P 6.17 B 17.29]
t=2738 A0 observe() -> ok +7t [T 19.73 P 6.11 B 17.28]
t=2744 A1 observe() -> ok +6t [T 19.71 P 6.06 B 17.27]
t=2751 A0 observe() -> ok +7t [T 19.68 P 6.01 B 17.26]
t=2757 A1 observe() -> ok +6t [T 19.66 P 5.96 B 17.25]
t=2763 A0 observe() -> ok +6t [T 19.64 P 5.91 B 17.24]
t=2769 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 19.61 P 5.85 B 17.22]
t=2776 A1 observe() -> ok +6t [T 19.59 P 5.81 B 17.21]
t=2782 A1 gather(resource_type=GeothermalOre) -> ok +6t INERT [T 19.57 P 5.76 B 17.20]
t=2788 A0 observe() -> ok +6t [T 19.55 P 5.71 B 17.19]
t=2794 A1 observe() -> ok +6t [T 19.52 P 5.66 B 17.18]
t=2800 A0 observe() -> ok +6t [T 19.50 P 5.61 B 17.17]
t=2806 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 21.47 P 5.56 B 17.16]
t=2812 A0 observe() -> ok +5t [T 21.46 P 5.52 B 17.15]
t=2818 A1 observe() -> ok +6t [T 21.43 P 5.47 B 17.14]
t=2824 A0 observe() -> ok +6t [T 21.41 P 5.42 B 17.13]
t=2830 A1 observe() -> ok +6t [T 21.39 P 5.37 B 17.12]
t=2836 A0 observe() -> ok +6t [T 21.37 P 5.33 B 17.11]
t=2842 A1 observe() -> ok +6t [T 21.34 P 5.28 B 17.10]
t=2848 A0 observe() -> ok +6t [T 21.32 P 5.23 B 17.09]
t=2853 A1 observe() -> ok +5t [T 21.30 P 5.19 B 17.08]
t=2859 A0 observe() -> ok +6t [T 21.28 P 5.14 B 17.07]
t=2866 A1 gather(resource_type=GeothermalOre) -> started +7t STALE(ended,age=None) [T 21.25 P 5.08 B 17.06]
t=2874 A0 observe() -> ok +7t [T 21.22 P 5.02 B 17.04]
t=2880 A1 observe() -> ok +6t [T 21.20 P 4.97 B 17.03]
t=2887 A0 observe() -> ok +7t [T 21.17 P 4.92 B 17.02]
t=2894 A1 observe() -> ok +7t [T 21.15 P 4.86 B 17.01]
t=2901 A0 observe() -> ok +7t [T 21.12 P 4.81 B 17.00]
t=2907 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 21.10 P 4.75 B 16.99]
t=2915 A0 observe() -> ok +7t [T 21.07 P 4.69 B 16.97]
t=2921 A1 observe() -> ok +6t [T 21.05 P 4.65 B 16.96]
t=2927 A0 observe() -> ok +6t [T 21.02 P 4.60 B 16.95]
t=2936 A0 move_to(target_zone=2) -> pending +9t STALE(ended,age=None) [T 20.99 P 4.52 B 16.94]
t=2942 A1 observe() -> ok +5t [T 20.97 P 4.48 B 16.93]
t=2949 A0 observe() -> ok +7t [T 20.94 P 4.42 B 16.92]
t=2955 A1 observe() -> ok +6t [T 20.92 P 4.37 B 16.90]
t=2961 A0 observe() -> ok +6t [T 20.90 P 4.33 B 16.89]
t=2967 A1 observe() -> ok +6t [T 20.87 P 4.28 B 16.88]
t=2973 A0 observe() -> ok +6t [T 20.85 P 4.23 B 16.87]
t=2979 A1 observe() -> ok +6t [T 20.83 P 4.18 B 16.86]
t=2988 A0 observe() -> ok +9t [T 20.80 P 4.11 B 16.85]
t=2994 A1 observe() -> ok +6t [T 20.77 P 4.06 B 16.84]
t=3001 A0 observe() -> ok +7t [T 20.75 P 4.01 B 16.83]
t=3006 A1 observe() -> ok +5t [T 20.73 P 3.97 B 16.82]
t=3014 A0 observe() -> ok +8t [T 20.70 P 3.90 B 16.80]
t=3020 A1 observe() -> ok +6t [T 20.68 P 3.85 B 16.79]
t=3027 A0 observe() -> ok +7t [T 20.65 P 3.80 B 16.78]
t=3032 A1 observe() -> ok +5t [T 20.63 P 3.76 B 16.77]
t=3039 A0 observe() -> ok +7t [T 20.60 P 3.70 B 16.76]
t=3045 A0 observe() -> ok +6t [T 20.58 P 3.65 B 16.75]
t=3050 A1 observe() -> ok +5t [T 20.56 P 3.61 B 16.74]
t=3056 A0 observe() -> ok +6t [T 20.54 P 3.57 B 16.73]
t=3062 A0 observe() -> ok +6t [T 20.52 P 3.52 B 16.72]
t=3068 A1 observe() -> ok +6t [T 20.50 P 3.47 B 16.71]
t=3074 A0 observe() -> ok +6t [T 20.47 P 3.42 B 16.70]
t=3080 A1 observe() -> ok +6t [T 20.45 P 3.37 B 16.69]
t=3086 A0 observe() -> ok +6t [T 20.43 P 3.33 B 16.68]
t=3093 A1 observe() -> ok +7t [T 20.40 P 3.27 B 16.67]
t=3098 A0 observe() -> ok +5t [T 20.38 P 3.23 B 16.66]
t=3105 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 20.35 P 3.17 B 16.64]
t=3112 A1 observe() -> ok +6t [T 20.33 P 3.12 B 16.63]
t=3118 A1 observe() -> ok +6t [T 20.31 P 3.07 B 16.62]
t=3123 A0 observe() -> ok +5t [T 20.29 P 3.03 B 16.61]
t=3130 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 20.26 P 2.97 B 16.60]
t=3136 A1 observe() -> ok +5t [T 20.24 P 2.93 B 16.59]
t=3142 A1 observe() -> ok +6t [T 20.22 P 2.88 B 16.58]
t=3148 A0 observe() -> ok +6t [T 20.20 P 2.83 B 16.57]
t=3154 A1 observe() -> ok +6t [T 20.17 P 2.78 B 16.56]
t=3160 A0 observe() -> ok +6t [T 20.15 P 2.74 B 16.55]
t=3166 A1 observe() -> ok +6t [T 20.13 P 2.69 B 16.54]
t=3172 A1 observe() -> ok +6t [T 20.11 P 2.64 B 16.53]
t=3179 A1 observe() -> ok +7t [T 20.08 P 2.58 B 16.52]
t=3185 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 20.05 P 2.53 B 16.51]
t=3192 A0 observe() -> ok +6t [T 20.03 P 2.48 B 16.50]
t=3198 A1 observe() -> ok +6t [T 20.01 P 2.43 B 16.49]
t=3203 A0 observe() -> ok +5t [T 19.99 P 2.39 B 16.48]
t=3209 A1 observe() -> ok +6t [T 19.97 P 2.34 B 16.47]
t=3215 A0 observe() -> ok +6t [T 19.94 P 2.30 B 16.46]
t=3221 A1 observe() -> ok +6t [T 19.92 P 2.25 B 16.45]
t=3227 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 22.90 P 2.19 B 16.43]
t=3234 A0 observe() -> ok +6t [T 22.87 P 2.14 B 16.42]
t=3240 A1 observe() -> ok +6t [T 22.85 P 2.10 B 16.41]
t=3246 A0 observe() -> ok +6t [T 22.83 P 2.05 B 16.40]
t=3253 A1 observe() -> ok +7t [T 22.80 P 1.99 B 16.39]
t=3259 A1 move_to(target_zone=3) -> pending +6t STALE(ended,age=None) [T 22.78 P 1.94 B 16.38]
t=3266 A0 observe() -> ok +6t [T 22.75 P 1.89 B 16.37]
t=3272 A1 observe() -> ok +6t [T 22.73 P 1.84 B 16.36]
t=3278 A0 observe() -> ok +6t [T 22.71 P 1.79 B 16.35]
t=3284 A0 observe() -> ok +6t [T 22.69 P 1.74 B 16.34]
t=3290 A0 observe() -> ok +6t [T 22.66 P 1.70 B 16.33]
t=3296 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 22.64 P 1.64 B 16.31]
t=3303 A1 observe() -> ok +6t [T 22.61 P 1.59 B 16.30]
t=3309 A0 observe() -> ok +6t [T 22.59 P 1.54 B 16.29]
t=3315 A1 observe() -> ok +6t [T 22.57 P 1.50 B 16.28]
t=3321 A0 observe() -> ok +6t [T 22.55 P 1.45 B 16.27]
t=3326 A0 observe() -> ok +5t [T 22.53 P 1.41 B 16.26]
t=3332 A0 observe() -> ok +6t [T 22.51 P 1.36 B 16.25]
t=3338 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 24.48 P 1.30 B 16.24]
t=3344 A1 observe() -> ok +5t [T 24.46 P 1.26 B 16.23]
t=3350 A0 observe() -> ok +6t [T 24.44 P 1.22 B 16.22]
t=3356 A0 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 24.41 P 1.16 B 16.21]
t=3363 A1 observe() -> ok +6t [T 24.39 P 1.11 B 16.20]
t=3370 A0 observe() -> ok +7t [T 24.36 P 1.06 B 16.19]
t=3377 A1 observe() -> ok +7t [T 24.34 P 1.00 B 16.18]
t=3383 A0 observe() -> ok +6t [T 24.31 P 0.95 B 16.17]
t=3392 A1 observe() -> ok +9t [T 24.28 P 0.88 B 16.15]
t=3398 A1 observe() -> ok +6t [T 24.26 P 0.83 B 16.14]
t=3404 A0 observe() -> ok +6t [T 24.24 P 0.78 B 16.13]
t=3409 A1 observe() -> ok +5t [T 24.22 P 0.74 B 16.12]
t=3415 A0 observe() -> ok +6t [T 24.19 P 0.70 B 16.11]
t=3421 A1 observe() -> ok +6t [T 24.17 P 0.65 B 16.10]
t=3427 A0 observe() -> ok +6t [T 24.15 P 0.60 B 16.09]
t=3433 A1 observe() -> ok +6t [T 24.13 P 0.55 B 16.08]
t=3439 A0 observe() -> ok +6t [T 24.10 P 0.50 B 16.07]
t=3445 A1 observe() -> ok +6t [T 24.08 P 0.46 B 16.06]
t=3451 A0 observe() -> ok +6t [T 24.06 P 0.41 B 16.05]
t=3457 A1 observe() -> ok +6t [T 24.04 P 0.36 B 16.04]
t=3463 A0 observe() -> ok +6t [T 24.01 P 0.31 B 16.03]
t=3469 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 23.99 P 0.26 B 16.02]
t=3476 A0 observe() -> ok +6t [T 23.97 P 0.21 B 16.01]
t=3483 A1 observe() -> ok +7t [T 23.94 P 0.15 B 15.99]
t=3488 A0 observe() -> ok +5t [T 23.92 P 0.11 B 15.99]
t=3495 A1 observe() -> ok +7t [T 23.89 P 0.06 B 15.97]
t=3501 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 23.87 P 0.00 B 15.96]
t=3507 A0 observe() -> ok +5t [T 23.85 P 0.00 B 15.95]
t=3514 A0 observe() -> ok +7t [T 23.82 P 0.00 B 15.94]
t=3519 A0 gather(resource_type=GeothermalOre) -> started +5t STALE(arrival_bet,age=None) [T 23.80 P 0.00 B 15.93]
t=3526 A0 observe() -> ok +6t [T 23.78 P 0.00 B 15.92]
t=3531 A1 observe() -> ok +5t [T 23.76 P 0.00 B 15.91]
t=3538 A0 observe() -> ok +7t [T 23.73 P 0.00 B 15.90]
t=3544 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 23.71 P 0.00 B 15.89]
t=3551 A0 observe() -> ok +6t [T 23.68 P 0.00 B 15.88]
t=3556 A1 observe() -> ok +5t [T 23.67 P 0.00 B 15.87]
t=3562 A0 observe() -> ok +6t [T 23.64 P 0.00 B 15.86]
t=3568 A1 observe() -> ok +6t [T 23.62 P 0.00 B 15.85]
t=3575 A0 observe() -> ok +7t [T 23.59 P 0.00 B 15.84]
t=3580 A1 observe() -> ok +5t [T 23.58 P 0.00 B 15.83]
t=3586 A0 observe() -> ok +6t [T 23.55 P 0.00 B 15.82]
t=3595 A1 observe() -> ok +9t [T 23.52 P 0.00 B 15.80]
t=3601 A0 observe() -> ok +6t [T 23.50 P 0.00 B 15.79]
t=3608 A1 observe() -> ok +7t [T 23.47 P 0.00 B 15.78]
t=3614 A0 observe() -> ok +6t [T 23.45 P 0.00 B 15.77]
t=3620 A1 observe() -> ok +6t [T 23.43 P 0.00 B 15.76]
t=3626 A0 observe() -> ok +6t [T 23.40 P 0.00 B 15.75]
t=3632 A1 observe() -> ok +6t [T 23.38 P 0.00 B 15.74]
t=3638 A0 observe() -> ok +6t [T 23.36 P 0.00 B 15.73]
t=3644 A1 observe() -> ok +6t [T 23.34 P 0.00 B 15.72]
t=3650 A0 observe() -> ok +6t [T 23.31 P 0.00 B 15.71]
t=3656 A1 observe() -> ok +6t [T 23.29 P 0.00 B 15.70]
t=3662 A0 observe() -> ok +6t [T 23.27 P 0.00 B 15.69]
t=3669 A1 observe() -> ok +7t [T 23.24 P 0.00 B 15.67]
t=3675 A1 observe() -> ok +6t [T 23.22 P 0.00 B 15.66]
t=3682 A0 observe() -> ok +7t [T 23.19 P 0.00 B 15.65]
t=3688 A1 observe() -> ok +6t [T 23.17 P 0.00 B 15.64]
t=3694 A0 observe() -> ok +6t [T 23.15 P 0.00 B 15.63]
t=3701 A1 observe() -> ok +7t [T 23.12 P 0.00 B 15.62]
t=3707 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 23.10 P 0.00 B 15.61]
t=3714 A0 observe() -> ok +6t [T 23.07 P 0.00 B 15.60]
t=3722 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 23.04 P 0.00 B 15.58]
t=3729 A0 observe() -> ok +6t [T 23.02 P 0.00 B 15.57]
t=3735 A1 observe() -> ok +6t [T 22.99 P 0.00 B 15.56]
t=3741 A0 observe() -> ok +6t [T 22.97 P 0.00 B 15.55]
t=3748 A1 observe() -> ok +7t [T 22.95 P 0.00 B 15.54]
t=3755 A0 observe() -> ok +7t [T 22.92 P 0.00 B 15.53]
t=3762 A1 observe() -> ok +7t [T 22.89 P 0.00 B 15.51]
t=3768 A0 observe() -> ok +6t [T 22.87 P 0.00 B 15.50]
t=3774 A1 observe() -> ok +6t [T 22.85 P 0.00 B 15.49]
t=3780 A0 observe() -> ok +6t [T 22.83 P 0.00 B 15.48]
t=3786 A1 observe() -> ok +6t [T 22.80 P 0.00 B 15.47]
t=3792 A1 observe() -> ok +6t [T 22.78 P 0.00 B 15.46]
t=3798 A0 observe() -> ok +6t [T 22.76 P 0.00 B 15.45]
t=3805 A1 observe() -> ok +7t [T 22.73 P 0.00 B 15.44]
t=3811 A0 observe() -> ok +6t [T 22.71 P 0.00 B 15.43]
t=3818 A1 observe() -> ok +7t [T 22.68 P 0.00 B 15.42]
t=3824 A0 observe() -> ok +6t [T 22.66 P 0.00 B 15.41]
t=3830 A1 observe() -> ok +6t [T 22.64 P 0.00 B 15.40]
t=3840 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=None) [T 22.60 P 2.99 B 15.38]
t=3847 A0 observe() -> ok +6t [T 22.57 P 2.94 B 15.37]
t=3854 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 24.54 P 2.88 B 15.35]
t=3863 A1 observe() -> ok +8t [T 24.51 P 2.82 B 15.34]
t=3871 A0 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 24.48 P 2.74 B 15.32]
t=3879 A1 observe() -> ok +7t [T 24.45 P 2.69 B 15.31]
t=3889 A1 move_to(target_zone=1) -> pending +10t STALE(ended,age=None) [T 24.41 P 2.60 B 15.29]
t=3898 A0 observe() -> ok +8t [T 24.38 P 2.54 B 15.28]
t=3914 A1 observe() -> ok +16t [T 24.32 P 2.41 B 15.25]
t=3921 A0 observe() -> ok +7t [T 24.30 P 2.35 B 15.24]
t=3928 A1 observe() -> ok +7t [T 24.27 P 2.30 B 15.23]
t=3934 A0 observe() -> ok +6t [T 24.25 P 2.25 B 15.22]
t=3949 A0 observe() -> ok +15t [T 24.19 P 2.13 B 15.19]
t=3962 A1 observe() -> ok +13t [T 24.14 P 2.02 B 15.17]
t=3974 A0 observe() -> ok +12t [T 24.10 P 1.93 B 15.15]
t=3995 A1 observe() -> ok +21t [T 24.02 P 1.76 B 15.11]
t=4006 A0 observe() -> ok +11t [T 23.98 P 1.67 B 15.09]
t=4035 A1 observe() -> ok +29t [T 23.87 P 1.44 B 15.04]
t=4051 A0 observe() -> ok +16t [T 23.81 P 1.31 B 15.01]
t=4096 A1 observe() -> ok +45t [T 23.64 P 0.95 B 14.94]
t=4110 A0 observe() -> ok +14t [T 23.59 P 0.84 B 14.91]
t=4126 A1 observe() -> ok +16t [T 23.53 P 0.71 B 14.88]
t=4179 A0 observe() -> ok +53t [T 23.33 P 0.29 B 14.79]
t=4200 A0 gather(resource_type=GeothermalOre) -> started +21t STALE(arrival_bet,age=None) [T 23.25 P 0.11 B 14.76]
t=4250 A1 observe() -> ok +49t [T 23.06 P 0.00 B 14.67]
t=4270 A1 gather(resource_type=GeothermalOre) -> started +20t STALE(arrival_bet,age=None) [T 22.98 P 0.00 B 14.63]
t=4477 A0 observe() -> ok +206t [T 22.21 P 0.00 B 14.28]
t=4519 A0 move_to(target_zone=0) -> pending +42t STALE(ended,age=None) [T 22.05 P 0.00 B 14.21]
t=4576 A1 move_to(target_zone=0) -> pending +56t STALE(ended,age=None) [T 21.84 P 0.00 B 14.11]
t=4759 A0 observe() -> ok +182t [T 21.15 P 0.00 B 13.79]
