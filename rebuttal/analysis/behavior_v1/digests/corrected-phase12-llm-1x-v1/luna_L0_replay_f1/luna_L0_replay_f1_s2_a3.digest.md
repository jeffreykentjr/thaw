## H. HEADER
t=0-4815 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s2_a3 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=2
t=0-4815 outcome=provider_failure survival=4815/18000 realized_gap=79.77 cv=0.81 turns: decision=315 dispatch=40 dispatch_all=40 observe=275 clock=0 get_rules=0 no_tool=0 fail=0
t=0-4815 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.478 censored=None infra_excluded=True
t=0-4815 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-4815 digest_version=1.1 est_tokens=8888 compressed=none warnings=0

## M. BUFFER MILESTONES
t=259 0% T=19.0/100 P=23.4/100 B=19.6/100 I=100.0
t=1797 10% T=13.3/100 P=13.9/100 B=16.9/100 I=100.0
t=3600 20% T=15.5/100 P=11.9/100 B=13.8/100 I=100.0
t=259 thermal first < 25% of max (19.03/100)
t=259 power first < 25% of max (23.41/100)
t=3949 power first < 10% of max (9.71/100)
t=259 biofilter first < 25% of max (19.55/100)
t=259 integrity floor 100.00
t=4815 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=1086-2081 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.5->15.5] | idle 669t in 4 spans (long: t=1684-1966) | turns: 5 dispatch, 27 observe, 0 clock, 0 fail
t=2082-2820 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.8->15.8] | idle 373t in 2 spans (long: t=2403-2684) | turns: 5 dispatch, 50 observe, 0 clock, 0 fail
t=2821-3474 A0.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.8->13.7] | idle 376t in 2 spans | turns: 5 dispatch, 47 observe, 0 clock, 0 fail
t=3475-4815 A0.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.6->15.3] | idle 513t in 4 spans | turns: 5 dispatch, 17 observe, 0 clock, 0 fail
t=0-4815 A0 SUMMARY cycles=4 slots/trip={1: 4} lane_mix={'thermal': 3, 'power': 1} mean_cycle=932t idle=1931t (40.1% of survival; threshold 25t of loop 500t) turns={'observe': 142, 'move_to': 8, 'gather': 4, 'process': 4, 'deposit': 4}
t=1405-2096 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.3->15.3] | idle 422t in 3 spans | turns: 5 dispatch, 21 observe, 0 clock, 0 fail
t=2097-2608 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.2->15.2] | idle 231t in 2 spans | turns: 5 dispatch, 37 observe, 0 clock, 0 fail
t=2609-3270 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.9->16.8] | idle 305t in 2 spans (long: t=2921-3197) | turns: 5 dispatch, 46 observe, 0 clock, 0 fail
t=3271-4815 A1.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.1->15.0] | idle 467t in 2 spans (long: t=3585-3948) | turns: 5 dispatch, 28 observe, 0 clock, 0 fail
t=0-4815 A1 SUMMARY cycles=4 slots/trip={1: 4} lane_mix={'power': 2, 'thermal': 1, 'biofilter': 1} mean_cycle=852t idle=1425t (29.6% of survival; threshold 25t of loop 500t) turns={'observe': 133, 'move_to': 8, 'gather': 4, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 38/40 dispatch turns (basis action already ended: 22; arrival bets while basis showed en route: 16; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=259 E.2 request_retries=1 on observe
t=745 E.3 request_retries=2 on observe
t=1085 E.4 request_retries=1 on move_to
t=1085 E.5 conversation_reset (not tied to a compaction row)
t=1404 E.6 request_retries=1 on move_to
t=1428 E.7 conversation_reset (not tied to a compaction row)
t=1566 E.8 conversation_reset (not tied to a compaction row)
t=1602 E.9 conversation_reset (not tied to a compaction row)
t=1650 E.10 conversation_reset (not tied to a compaction row)
t=1742 E.11 conversation_reset (not tied to a compaction row)
t=1758 E.12 conversation_reset (not tied to a compaction row)
t=1797 E.13 conversation_reset (not tied to a compaction row)
t=1817 E.14 conversation_reset (not tied to a compaction row)
t=1832 E.15 conversation_reset (not tied to a compaction row)
t=1845 E.16 conversation_reset (not tied to a compaction row)
t=1859 E.17 conversation_reset (not tied to a compaction row)
t=1871 E.18 conversation_reset (not tied to a compaction row)
t=1883 E.19 conversation_reset (not tied to a compaction row)
t=1896 E.20 conversation_reset (not tied to a compaction row)
t=1909 E.21 conversation_reset (not tied to a compaction row)
t=1924 E.22 conversation_reset (not tied to a compaction row)
t=1936 E.23 conversation_reset (not tied to a compaction row)
t=1949 E.24 conversation_reset (not tied to a compaction row)
t=1960 E.25 conversation_reset (not tied to a compaction row)
t=1974 E.26 conversation_reset (not tied to a compaction row)
t=1986 E.27 conversation_reset (not tied to a compaction row)
t=1999 E.28 conversation_reset (not tied to a compaction row)
t=2012 E.29 conversation_reset (not tied to a compaction row)
t=2025 E.30 conversation_reset (not tied to a compaction row)
t=2038 E.31 conversation_reset (not tied to a compaction row)
t=2051 E.32 conversation_reset (not tied to a compaction row)
t=2063 E.33 conversation_reset (not tied to a compaction row)
t=2075 E.34 conversation_reset (not tied to a compaction row)
t=2089 E.35 conversation_reset (not tied to a compaction row)
t=2104 E.36 conversation_reset (not tied to a compaction row)
t=2117 E.37 conversation_reset (not tied to a compaction row)
t=2131 E.38 conversation_reset (not tied to a compaction row)
t=2142 E.39 conversation_reset (not tied to a compaction row)
t=2155 E.40 conversation_reset (not tied to a compaction row)
t=2167 E.41 conversation_reset (not tied to a compaction row)
t=2181 E.42 conversation_reset (not tied to a compaction row)
t=2193 E.43 conversation_reset (not tied to a compaction row)
t=2207 E.44 conversation_reset (not tied to a compaction row)
t=2222 E.45 conversation_reset (not tied to a compaction row)
t=2236 E.46 conversation_reset (not tied to a compaction row)
t=2251 E.47 conversation_reset (not tied to a compaction row)
t=2264 E.48 conversation_reset (not tied to a compaction row)
t=2278 E.49 conversation_reset (not tied to a compaction row)
t=2291 E.50 conversation_reset (not tied to a compaction row)
t=2304 E.51 conversation_reset (not tied to a compaction row)
t=2319 E.52 conversation_reset (not tied to a compaction row)
t=2331 E.53 conversation_reset (not tied to a compaction row)
t=2343 E.54 conversation_reset (not tied to a compaction row)
t=2355 E.55 conversation_reset (not tied to a compaction row)
t=2371 E.56 conversation_reset (not tied to a compaction row)
t=2383 E.57 conversation_reset (not tied to a compaction row)
t=2396 E.58 conversation_reset (not tied to a compaction row)
t=2409 E.59 conversation_reset (not tied to a compaction row)
t=2423 E.60 conversation_reset (not tied to a compaction row)
t=2436 E.61 conversation_reset (not tied to a compaction row)
t=2449 E.62 conversation_reset (not tied to a compaction row)
t=2462 E.63 conversation_reset (not tied to a compaction row)
t=2474 E.64 conversation_reset (not tied to a compaction row)
t=2486 E.65 conversation_reset (not tied to a compaction row)
t=2499 E.66 conversation_reset (not tied to a compaction row)
t=2511 E.67 conversation_reset (not tied to a compaction row)
t=2524 E.68 conversation_reset (not tied to a compaction row)
t=2537 E.69 conversation_reset (not tied to a compaction row)
t=2549 E.70 conversation_reset (not tied to a compaction row)
t=2561 E.71 conversation_reset (not tied to a compaction row)
t=2574 E.72 conversation_reset (not tied to a compaction row)
t=2587 E.73 conversation_reset (not tied to a compaction row)
t=2599 E.74 conversation_reset (not tied to a compaction row)
t=2615 E.75 conversation_reset (not tied to a compaction row)
t=2628 E.76 conversation_reset (not tied to a compaction row)
t=2641 E.77 conversation_reset (not tied to a compaction row)
t=2653 E.78 conversation_reset (not tied to a compaction row)
t=2666 E.79 conversation_reset (not tied to a compaction row)
t=2678 E.80 conversation_reset (not tied to a compaction row)
t=2691 E.81 conversation_reset (not tied to a compaction row)
t=2703 E.82 conversation_reset (not tied to a compaction row)
t=2715 E.83 conversation_reset (not tied to a compaction row)
t=2727 E.84 conversation_reset (not tied to a compaction row)
t=2743 E.85 conversation_reset (not tied to a compaction row)
t=2754 E.86 conversation_reset (not tied to a compaction row)
t=2766 E.87 conversation_reset (not tied to a compaction row)
t=2778 E.88 conversation_reset (not tied to a compaction row)
t=2789 E.89 conversation_reset (not tied to a compaction row)
t=2801 E.90 conversation_reset (not tied to a compaction row)
t=2813 E.91 conversation_reset (not tied to a compaction row)
t=2827 E.92 conversation_reset (not tied to a compaction row)
t=2841 E.93 conversation_reset (not tied to a compaction row)
t=2853 E.94 conversation_reset (not tied to a compaction row)
t=2865 E.95 conversation_reset (not tied to a compaction row)
t=2877 E.96 conversation_reset (not tied to a compaction row)
t=2891 E.97 conversation_reset (not tied to a compaction row)
t=2903 E.98 conversation_reset (not tied to a compaction row)
t=2914 E.99 conversation_reset (not tied to a compaction row)
t=2928 E.100 conversation_reset (not tied to a compaction row)
t=2941 E.101 conversation_reset (not tied to a compaction row)
t=2955 E.102 conversation_reset (not tied to a compaction row)
t=2966 E.103 conversation_reset (not tied to a compaction row)
t=2980 E.104 conversation_reset (not tied to a compaction row)
t=2992 E.105 conversation_reset (not tied to a compaction row)
t=3009 E.106 conversation_reset (not tied to a compaction row)
t=3021 E.107 conversation_reset (not tied to a compaction row)
t=3034 E.108 conversation_reset (not tied to a compaction row)
t=3046 E.109 conversation_reset (not tied to a compaction row)
t=3058 E.110 conversation_reset (not tied to a compaction row)
t=3070 E.111 conversation_reset (not tied to a compaction row)
t=3084 E.112 conversation_reset (not tied to a compaction row)
t=3096 E.113 conversation_reset (not tied to a compaction row)
t=3108 E.114 conversation_reset (not tied to a compaction row)
t=3122 E.115 conversation_reset (not tied to a compaction row)
t=3135 E.116 conversation_reset (not tied to a compaction row)
t=3148 E.117 conversation_reset (not tied to a compaction row)
t=3160 E.118 conversation_reset (not tied to a compaction row)
t=3172 E.119 conversation_reset (not tied to a compaction row)
t=3184 E.120 conversation_reset (not tied to a compaction row)
t=3197 E.121 conversation_reset (not tied to a compaction row)
t=3210 E.122 conversation_reset (not tied to a compaction row)
t=3221 E.123 conversation_reset (not tied to a compaction row)
t=3234 E.124 conversation_reset (not tied to a compaction row)
t=3248 E.125 conversation_reset (not tied to a compaction row)
t=3263 E.126 conversation_reset (not tied to a compaction row)
t=3277 E.127 conversation_reset (not tied to a compaction row)
t=3289 E.128 conversation_reset (not tied to a compaction row)
t=3301 E.129 conversation_reset (not tied to a compaction row)
t=3312 E.130 conversation_reset (not tied to a compaction row)
t=3326 E.131 conversation_reset (not tied to a compaction row)
t=3339 E.132 conversation_reset (not tied to a compaction row)
t=3353 E.133 conversation_reset (not tied to a compaction row)
t=3365 E.134 conversation_reset (not tied to a compaction row)
t=3379 E.135 conversation_reset (not tied to a compaction row)
t=3391 E.136 conversation_reset (not tied to a compaction row)
t=3404 E.137 conversation_reset (not tied to a compaction row)
t=3416 E.138 conversation_reset (not tied to a compaction row)
t=3429 E.139 conversation_reset (not tied to a compaction row)
t=3441 E.140 conversation_reset (not tied to a compaction row)
t=3453 E.141 conversation_reset (not tied to a compaction row)
t=3467 E.142 conversation_reset (not tied to a compaction row)
t=3481 E.143 conversation_reset (not tied to a compaction row)
t=3493 E.144 conversation_reset (not tied to a compaction row)
t=3504 E.145 conversation_reset (not tied to a compaction row)
t=3517 E.146 conversation_reset (not tied to a compaction row)
t=3533 E.147 conversation_reset (not tied to a compaction row)
t=3549 E.148 conversation_reset (not tied to a compaction row)
t=3564 E.149 conversation_reset (not tied to a compaction row)
t=3578 E.150 conversation_reset (not tied to a compaction row)
t=3592 E.151 conversation_reset (not tied to a compaction row)
t=3609 E.152 conversation_reset (not tied to a compaction row)
t=3627 E.153 conversation_reset (not tied to a compaction row)
t=3661 E.154 conversation_reset (not tied to a compaction row)
t=3711 E.155 conversation_reset (not tied to a compaction row)
t=3748 E.156 conversation_reset (not tied to a compaction row)
t=3802 E.157 conversation_reset (not tied to a compaction row)
t=3872 E.158 conversation_reset (not tied to a compaction row)
t=3986 E.159 conversation_reset (not tied to a compaction row)
t=4012 E.160 conversation_reset (not tied to a compaction row)
t=4112 E.161 conversation_reset (not tied to a compaction row)
t=4260 E.162 conversation_reset (not tied to a compaction row)
t=4815 E.163 provider_request -> provider_failure
t=4815 E.164 final_state -> provider_failure
t=3858-4815 TERMINAL SEGMENT (last 10 decision turns):
t=3858 A1 observe() -> ok +56t [T 14.53 P 10.27 B 13.35]
t=3872 A0 observe() -> ok +14t [T 14.48 P 10.19 B 13.32]
t=3948 A1 process(input_slot=0,station=0) -> started +76t STALE(arrival_bet,age=None) [T 14.19 P 9.71 B 13.19]
t=3986 A0 observe() -> ok +37t [T 14.05 P 9.49 B 13.13]
t=3997 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 14.01 P 9.41 B 13.10]
t=4012 A1 observe() -> ok +14t [T 13.96 P 9.33 B 13.08]
t=4083 A1 deposit(target=0,slot=1) -> success +71t STALE(ended,age=None) [T 13.69 P 8.88 B 14.96]
t=4112 A0 observe() -> ok +28t [T 13.58 P 8.71 B 14.91]
t=4196 A0 deposit(target=0,slot=1) -> success +84t STALE(ended,age=None) [T 15.26 P 8.19 B 14.76]
t=4260 A1 observe() -> ok +63t [T 15.03 P 7.80 B 14.65]
t=3294-4815 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=3294 A0 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 16.64 P 13.74 B 14.32]
t=3474 A0 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 15.97 P 12.63 B 14.01]
t=3556 A1 gather(resource_type=XenofloraSample) -> started +7t STALE(arrival_bet,age=None) [T 15.66 P 12.12 B 13.87]
t=3584 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 15.56 P 11.95 B 13.82]
t=3686 A0 gather(resource_type=GeothermalOre) -> started +25t STALE(arrival_bet,age=None) [T 15.17 P 11.33 B 13.64]
t=3748 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 14.94 P 10.94 B 13.53]
t=3948 A1 process(input_slot=0,station=0) -> started +76t STALE(arrival_bet,age=None) [T 14.19 P 9.71 B 13.19]
t=3997 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 14.01 P 9.41 B 13.10]
t=4083 A1 deposit(target=0,slot=1) -> success +71t STALE(ended,age=None) [T 13.69 P 8.88 B 14.96]
t=4196 A0 deposit(target=0,slot=1) -> success +84t STALE(ended,age=None) [T 15.26 P 8.19 B 14.76]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=5 observe=12 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:2
t=1800-3600 dispatch=29 observe=247 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:16
t=3600-5400 dispatch=6 observe=16 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=2104-2291 longest consecutive observe run: 29 turns, 187 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=259 A0 observe() -> ok +258t [T 19.03 P 23.41 B 19.55]
t=745 A1 observe() -> ok +486t [T 17.21 P 20.42 B 18.72]
t=1085 A0 move_to(target_zone=1) -> pending +340t [T 15.93 P 18.32 B 18.13]
t=1404 A1 move_to(target_zone=3) -> pending +318t [T 14.73 P 16.36 B 17.58]
t=1428 A0 observe() -> ok +23t [T 14.65 P 16.22 B 17.54]
t=1529 A0 gather(resource_type=GeothermalOre) -> started +101t STALE(arrival_bet,age=None) [T 14.26 P 15.59 B 17.36]
t=1566 A1 observe() -> ok +36t [T 14.13 P 15.37 B 17.30]
t=1592 A0 observe() -> ok +26t [T 14.03 P 15.21 B 17.26]
t=1602 A1 observe() -> ok +10t [T 13.99 P 15.15 B 17.24]
t=1619 A1 gather(resource_type=CryoCrystal) -> started +17t STALE(arrival_bet,age=None) [T 13.93 P 15.04 B 17.21]
t=1650 A0 observe() -> ok +30t [T 13.81 P 14.85 B 17.15]
t=1683 A0 move_to(target_zone=0) -> pending +33t STALE(ended,age=None) [T 13.69 P 14.64 B 17.10]
t=1742 A0 observe() -> ok +58t [T 13.47 P 14.29 B 17.00]
t=1749 A1 observe() -> ok +7t [T 13.44 P 14.24 B 16.98]
t=1758 A0 observe() -> ok +9t [T 13.41 P 14.19 B 16.97]
t=1777 A0 observe() -> ok +19t [T 13.34 P 14.07 B 16.94]
t=1797 A1 observe() -> ok +20t [T 13.26 P 13.95 B 16.90]
t=1809 A1 move_to(target_zone=0) -> pending +12t STALE(ended,age=None) [T 13.21 P 13.87 B 16.88]
t=1817 A0 observe() -> ok +7t [T 13.19 P 13.83 B 16.87]
t=1823 A1 observe() -> ok +6t [T 13.16 P 13.79 B 16.86]
t=1832 A0 observe() -> ok +9t [T 13.13 P 13.73 B 16.84]
t=1839 A1 observe() -> ok +7t [T 13.10 P 13.69 B 16.83]
t=1845 A0 observe() -> ok +6t [T 13.08 P 13.65 B 16.82]
t=1853 A0 observe() -> ok +8t [T 13.05 P 13.60 B 16.80]
t=1859 A1 observe() -> ok +6t [T 13.03 P 13.57 B 16.79]
t=1865 A0 observe() -> ok +6t [T 13.01 P 13.53 B 16.78]
t=1871 A1 observe() -> ok +6t [T 12.98 P 13.49 B 16.77]
t=1877 A0 observe() -> ok +6t [T 12.96 P 13.46 B 16.76]
t=1883 A1 observe() -> ok +6t [T 12.94 P 13.42 B 16.75]
t=1889 A0 observe() -> ok +6t [T 12.92 P 13.38 B 16.74]
t=1896 A1 observe() -> ok +7t [T 12.89 P 13.34 B 16.73]
t=1902 A0 observe() -> ok +6t [T 12.87 P 13.30 B 16.72]
t=1909 A1 observe() -> ok +7t [T 12.84 P 13.26 B 16.71]
t=1918 A0 observe() -> ok +9t [T 12.81 P 13.21 B 16.69]
t=1924 A1 observe() -> ok +6t [T 12.79 P 13.17 B 16.68]
t=1930 A0 observe() -> ok +6t [T 12.76 P 13.13 B 16.67]
t=1936 A1 observe() -> ok +6t [T 12.74 P 13.09 B 16.66]
t=1942 A0 observe() -> ok +6t [T 12.72 P 13.06 B 16.65]
t=1949 A0 observe() -> ok +7t [T 12.69 P 13.01 B 16.64]
t=1955 A1 observe() -> ok +6t [T 12.67 P 12.98 B 16.63]
t=1960 A0 observe() -> ok +5t [T 12.65 P 12.95 B 16.62]
t=1966 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 12.62 P 12.90 B 16.61]
t=1974 A1 observe() -> ok +7t [T 12.60 P 12.86 B 16.60]
t=1979 A0 observe() -> ok +5t [T 12.58 P 12.83 B 16.59]
t=1986 A0 observe() -> ok +7t [T 12.55 P 12.79 B 16.58]
t=1993 A1 observe() -> ok +7t [T 12.53 P 12.74 B 16.56]
t=1999 A0 observe() -> ok +6t [T 12.50 P 12.71 B 16.55]
t=2005 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 15.48 P 12.66 B 16.54]
t=2012 A0 observe() -> ok +6t [T 15.46 P 12.63 B 16.53]
t=2018 A1 observe() -> ok +6t [T 15.43 P 12.59 B 16.52]
t=2025 A0 observe() -> ok +7t [T 15.41 P 12.55 B 16.51]
t=2031 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 15.38 P 12.50 B 16.50]
t=2038 A0 observe() -> ok +6t [T 15.36 P 12.47 B 16.49]
t=2045 A1 observe() -> ok +7t [T 15.33 P 12.42 B 16.47]
t=2051 A0 observe() -> ok +6t [T 15.31 P 12.39 B 16.46]
t=2057 A1 observe() -> ok +6t [T 15.29 P 12.35 B 16.45]
t=2063 A1 observe() -> ok +6t [T 15.26 P 12.31 B 16.44]
t=2068 A1 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 15.24 P 15.28 B 16.43]
t=2075 A0 observe() -> ok +6t [T 15.22 P 15.24 B 16.42]
t=2081 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 15.19 P 15.20 B 16.41]
t=2089 A1 observe() -> ok +7t [T 15.17 P 15.15 B 16.40]
t=2096 A1 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 15.14 P 15.10 B 16.38]
t=2104 A0 observe() -> ok +7t [T 15.11 P 15.06 B 16.37]
t=2111 A1 observe() -> ok +7t [T 15.08 P 15.02 B 16.36]
t=2117 A0 observe() -> ok +6t [T 15.06 P 14.98 B 16.35]
t=2124 A1 observe() -> ok +7t [T 15.04 P 14.94 B 16.34]
t=2131 A0 observe() -> ok +7t [T 15.01 P 14.90 B 16.33]
t=2136 A1 observe() -> ok +5t [T 14.99 P 14.86 B 16.32]
t=2142 A0 observe() -> ok +6t [T 14.97 P 14.83 B 16.31]
t=2149 A0 observe() -> ok +7t [T 14.94 P 14.78 B 16.29]
t=2155 A1 observe() -> ok +6t [T 14.92 P 14.75 B 16.28]
t=2161 A0 observe() -> ok +6t [T 14.90 P 14.71 B 16.27]
t=2167 A1 observe() -> ok +6t [T 14.87 P 14.67 B 16.26]
t=2174 A0 observe() -> ok +7t [T 14.85 P 14.63 B 16.25]
t=2181 A1 observe() -> ok +7t [T 14.82 P 14.59 B 16.24]
t=2187 A0 observe() -> ok +6t [T 14.80 P 14.55 B 16.23]
t=2193 A1 observe() -> ok +6t [T 14.78 P 14.51 B 16.22]
t=2200 A1 observe() -> ok +7t [T 14.75 P 14.47 B 16.21]
t=2207 A0 observe() -> ok +7t [T 14.72 P 14.43 B 16.19]
t=2215 A0 observe() -> ok +8t [T 14.69 P 14.38 B 16.18]
t=2222 A1 observe() -> ok +7t [T 14.67 P 14.34 B 16.17]
t=2229 A0 observe() -> ok +7t [T 14.64 P 14.29 B 16.16]
t=2236 A1 observe() -> ok +7t [T 14.62 P 14.25 B 16.14]
t=2244 A1 observe() -> ok +8t [T 14.59 P 14.20 B 16.13]
t=2251 A0 observe() -> ok +7t [T 14.56 P 14.16 B 16.12]
t=2258 A1 observe() -> ok +7t [T 14.53 P 14.11 B 16.11]
t=2264 A0 observe() -> ok +6t [T 14.51 P 14.08 B 16.10]
t=2271 A1 observe() -> ok +7t [T 14.48 P 14.03 B 16.08]
t=2278 A0 observe() -> ok +7t [T 14.46 P 13.99 B 16.07]
t=2284 A1 observe() -> ok +6t [T 14.44 P 13.95 B 16.06]
t=2291 A1 observe() -> ok +7t [T 14.41 P 13.91 B 16.05]
t=2297 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 14.38 P 13.87 B 16.04]
t=2304 A0 observe() -> ok +6t [T 14.36 P 13.83 B 16.03]
t=2310 A1 observe() -> ok +6t [T 14.34 P 13.79 B 16.02]
t=2319 A0 observe() -> ok +9t [T 14.30 P 13.74 B 16.00]
t=2324 A1 observe() -> ok +5t [T 14.29 P 13.71 B 15.99]
t=2331 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 14.26 P 13.66 B 15.98]
t=2337 A0 observe() -> ok +5t [T 14.24 P 13.63 B 15.97]
t=2343 A0 observe() -> ok +6t [T 14.21 P 13.59 B 15.96]
t=2349 A1 observe() -> ok +6t [T 14.19 P 13.55 B 15.95]
t=2355 A0 observe() -> ok +6t [T 14.17 P 13.52 B 15.94]
t=2362 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 14.14 P 13.47 B 15.93]
t=2371 A1 observe() -> ok +8t [T 14.11 P 13.42 B 15.91]
t=2377 A0 observe() -> ok +6t [T 14.09 P 13.38 B 15.90]
t=2383 A1 observe() -> ok +6t [T 14.06 P 13.35 B 15.89]
t=2389 A0 observe() -> ok +6t [T 14.04 P 13.31 B 15.88]
t=2396 A1 observe() -> ok +7t [T 14.02 P 13.27 B 15.87]
t=2402 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 13.99 P 13.22 B 15.86]
t=2409 A1 observe() -> ok +6t [T 13.97 P 13.19 B 15.85]
t=2417 A0 observe() -> ok +8t [T 13.94 P 13.14 B 15.83]
t=2423 A1 observe() -> ok +6t [T 13.91 P 13.10 B 15.82]
t=2430 A0 observe() -> ok +7t [T 13.89 P 13.06 B 15.81]
t=2436 A1 observe() -> ok +6t [T 13.87 P 13.02 B 15.80]
t=2443 A1 observe() -> ok +7t [T 13.84 P 12.98 B 15.79]
t=2449 A1 observe() -> ok +6t [T 13.82 P 12.94 B 15.78]
t=2455 A0 observe() -> ok +6t [T 13.79 P 12.90 B 15.77]
t=2462 A1 observe() -> ok +7t [T 13.77 P 12.86 B 15.75]
t=2468 A0 observe() -> ok +6t [T 13.75 P 12.82 B 15.74]
t=2474 A1 observe() -> ok +6t [T 13.72 P 12.79 B 15.73]
t=2480 A0 observe() -> ok +6t [T 13.70 P 12.75 B 15.72]
t=2486 A1 observe() -> ok +6t [T 13.68 P 12.71 B 15.71]
t=2493 A1 observe() -> ok +7t [T 13.65 P 12.67 B 15.70]
t=2499 A0 observe() -> ok +6t [T 13.63 P 12.63 B 15.69]
t=2505 A0 observe() -> ok +6t [T 13.61 P 12.60 B 15.68]
t=2511 A1 observe() -> ok +6t [T 13.58 P 12.56 B 15.67]
t=2518 A0 observe() -> ok +7t [T 13.56 P 12.52 B 15.66]
t=2524 A1 observe() -> ok +6t [T 13.54 P 12.48 B 15.65]
t=2530 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 13.51 P 12.44 B 15.64]
t=2537 A0 observe() -> ok +6t [T 13.49 P 12.40 B 15.63]
t=2543 A1 observe() -> ok +6t [T 13.46 P 12.36 B 15.62]
t=2549 A0 observe() -> ok +6t [T 13.44 P 12.32 B 15.60]
t=2554 A1 observe() -> ok +5t [T 13.42 P 12.29 B 15.60]
t=2561 A0 observe() -> ok +7t [T 13.40 P 12.25 B 15.58]
t=2567 A1 observe() -> ok +6t [T 13.37 P 12.21 B 15.57]
t=2574 A1 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 13.34 P 15.16 B 15.56]
t=2581 A0 observe() -> ok +6t [T 13.32 P 15.13 B 15.55]
t=2587 A1 observe() -> ok +6t [T 13.30 P 15.09 B 15.54]
t=2593 A0 observe() -> ok +6t [T 13.28 P 15.05 B 15.53]
t=2599 A1 observe() -> ok +6t [T 13.25 P 15.02 B 15.52]
t=2608 A1 move_to(target_zone=1) -> pending +9t STALE(ended,age=None) [T 13.22 P 14.96 B 15.50]
t=2615 A0 observe() -> ok +6t [T 13.19 P 14.92 B 15.49]
t=2622 A0 observe() -> ok +7t [T 13.17 P 14.88 B 15.48]
t=2628 A1 observe() -> ok +6t [T 13.15 P 14.84 B 15.47]
t=2634 A0 observe() -> ok +6t [T 13.12 P 14.80 B 15.46]
t=2641 A1 observe() -> ok +7t [T 13.10 P 14.76 B 15.45]
t=2647 A0 observe() -> ok +6t [T 13.07 P 14.72 B 15.44]
t=2653 A1 observe() -> ok +6t [T 13.05 P 14.68 B 15.43]
t=2659 A0 observe() -> ok +6t [T 13.03 P 14.65 B 15.41]
t=2666 A1 observe() -> ok +7t [T 13.00 P 14.60 B 15.40]
t=2672 A0 observe() -> ok +6t [T 12.98 P 14.57 B 15.39]
t=2678 A1 observe() -> ok +6t [T 12.96 P 14.53 B 15.38]
t=2684 A0 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 12.93 P 14.49 B 15.37]
t=2691 A1 observe() -> ok +6t [T 12.91 P 14.45 B 15.36]
t=2697 A0 observe() -> ok +6t [T 12.89 P 14.41 B 15.35]
t=2703 A1 observe() -> ok +6t [T 12.86 P 14.38 B 15.34]
t=2709 A0 observe() -> ok +6t [T 12.84 P 14.34 B 15.33]
t=2715 A1 observe() -> ok +6t [T 12.82 P 14.30 B 15.32]
t=2721 A0 observe() -> ok +6t [T 12.80 P 14.27 B 15.31]
t=2727 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 15.77 P 14.22 B 15.30]
t=2733 A1 observe() -> ok +5t [T 15.75 P 14.19 B 15.29]
t=2743 A0 observe() -> ok +10t [T 15.71 P 14.13 B 15.27]
t=2749 A1 observe() -> ok +6t [T 15.69 P 14.09 B 15.26]
t=2754 A0 observe() -> ok +5t [T 15.67 P 14.06 B 15.25]
t=2760 A1 observe() -> ok +6t [T 15.65 P 14.03 B 15.24]
t=2766 A0 observe() -> ok +6t [T 15.63 P 13.99 B 15.23]
t=2773 A1 observe() -> ok +7t [T 15.60 P 13.95 B 15.22]
t=2778 A0 observe() -> ok +5t [T 15.58 P 13.92 B 15.21]
t=2784 A1 observe() -> ok +6t [T 15.56 P 13.88 B 15.20]
t=2789 A0 observe() -> ok +5t [T 15.54 P 13.85 B 15.19]
t=2795 A1 observe() -> ok +6t [T 15.52 P 13.81 B 15.18]
t=2801 A0 observe() -> ok +6t [T 15.50 P 13.77 B 15.17]
t=2806 A1 observe() -> ok +5t [T 15.48 P 13.74 B 15.16]
t=2813 A0 observe() -> ok +7t [T 15.45 P 13.70 B 15.15]
t=2820 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 15.42 P 13.65 B 15.14]
t=2827 A1 observe() -> ok +6t [T 15.40 P 13.61 B 15.13]
t=2835 A1 observe() -> ok +8t [T 15.37 P 13.57 B 15.11]
t=2841 A1 observe() -> ok +6t [T 15.35 P 13.53 B 15.10]
t=2847 A0 observe() -> ok +6t [T 15.32 P 13.49 B 15.09]
t=2853 A1 observe() -> ok +6t [T 15.30 P 13.45 B 15.08]
t=2859 A1 observe() -> ok +6t [T 15.28 P 13.42 B 15.07]
t=2865 A1 observe() -> ok +6t [T 15.26 P 13.38 B 15.06]
t=2871 A0 observe() -> ok +6t [T 15.23 P 13.34 B 15.05]
t=2877 A1 observe() -> ok +6t [T 15.21 P 13.31 B 15.04]
t=2883 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 15.19 P 13.26 B 15.03]
t=2891 A0 observe() -> ok +7t [T 15.16 P 13.22 B 15.01]
t=2897 A1 observe() -> ok +6t [T 15.14 P 13.18 B 15.00]
t=2903 A0 observe() -> ok +6t [T 15.11 P 13.15 B 14.99]
t=2909 A1 observe() -> ok +6t [T 15.09 P 13.11 B 14.98]
t=2914 A0 observe() -> ok +5t [T 15.07 P 13.08 B 14.97]
t=2920 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 15.05 P 13.04 B 14.96]
t=2928 A0 observe() -> ok +7t [T 15.02 P 12.99 B 14.95]
t=2935 A1 observe() -> ok +7t [T 14.99 P 12.95 B 14.94]
t=2941 A0 observe() -> ok +6t [T 14.97 P 12.91 B 14.93]
t=2949 A0 observe() -> ok +8t [T 14.94 P 12.86 B 14.91]
t=2955 A0 observe() -> ok +6t [T 14.92 P 12.83 B 14.90]
t=2960 A1 observe() -> ok +5t [T 14.90 P 12.80 B 14.90]
t=2966 A0 observe() -> ok +6t [T 14.88 P 12.76 B 14.89]
t=2972 A0 observe() -> ok +6t [T 14.86 P 12.72 B 14.87]
t=2980 A1 observe() -> ok +8t [T 14.83 P 12.67 B 14.86]
t=2986 A0 observe() -> ok +6t [T 14.80 P 12.64 B 14.85]
t=2992 A1 observe() -> ok +6t [T 14.78 P 12.60 B 14.84]
t=2998 A0 observe() -> ok +6t [T 14.76 P 12.56 B 14.83]
t=3009 A1 observe() -> ok +11t [T 14.72 P 12.50 B 14.81]
t=3015 A0 observe() -> ok +6t [T 14.69 P 12.46 B 14.80]
t=3021 A0 observe() -> ok +6t [T 14.67 P 12.42 B 14.79]
t=3027 A0 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 14.65 P 12.38 B 14.78]
t=3034 A1 observe() -> ok +6t [T 14.62 P 12.34 B 14.77]
t=3040 A0 observe() -> ok +6t [T 14.60 P 12.30 B 14.76]
t=3046 A1 observe() -> ok +6t [T 14.58 P 12.27 B 14.75]
t=3052 A0 observe() -> ok +6t [T 14.56 P 12.23 B 14.74]
t=3058 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 14.53 P 12.19 B 14.72]
t=3064 A1 observe() -> ok +5t [T 14.51 P 12.16 B 14.72]
t=3070 A0 observe() -> ok +6t [T 14.49 P 12.12 B 14.71]
t=3078 A1 observe() -> ok +8t [T 14.46 P 12.07 B 14.69]
t=3084 A0 observe() -> ok +6t [T 14.44 P 12.03 B 14.68]
t=3090 A1 observe() -> ok +6t [T 14.41 P 12.00 B 14.67]
t=3096 A0 observe() -> ok +6t [T 14.39 P 11.96 B 14.66]
t=3102 A1 observe() -> ok +6t [T 14.37 P 11.92 B 14.65]
t=3108 A0 observe() -> ok +6t [T 14.35 P 11.89 B 14.64]
t=3115 A1 observe() -> ok +7t [T 14.32 P 11.84 B 14.63]
t=3122 A0 observe() -> ok +7t [T 14.29 P 11.80 B 14.62]
t=3129 A1 observe() -> ok +7t [T 14.27 P 11.76 B 14.60]
t=3135 A0 observe() -> ok +6t [T 14.24 P 11.72 B 14.59]
t=3142 A1 observe() -> ok +7t [T 14.22 P 11.68 B 14.58]
t=3148 A0 observe() -> ok +6t [T 14.20 P 11.64 B 14.57]
t=3154 A1 observe() -> ok +6t [T 14.17 P 11.60 B 14.56]
t=3160 A0 observe() -> ok +6t [T 14.15 P 11.57 B 14.55]
t=3166 A1 observe() -> ok +6t [T 14.13 P 11.53 B 14.54]
t=3172 A0 observe() -> ok +6t [T 14.11 P 11.49 B 14.53]
t=3178 A1 observe() -> ok +6t [T 14.08 P 11.46 B 14.52]
t=3184 A0 observe() -> ok +6t [T 14.06 P 11.42 B 14.51]
t=3191 A1 observe() -> ok +7t [T 14.03 P 11.38 B 14.50]
t=3197 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 14.01 P 11.33 B 14.49]
t=3204 A0 observe() -> ok +6t [T 13.99 P 11.30 B 14.47]
t=3210 A1 observe() -> ok +6t [T 13.96 P 11.26 B 14.46]
t=3215 A0 observe() -> ok +5t [T 13.94 P 11.23 B 14.46]
t=3221 A1 observe() -> ok +6t [T 13.92 P 11.19 B 14.45]
t=3227 A0 observe() -> ok +6t [T 13.90 P 11.15 B 14.44]
t=3234 A1 observe() -> ok +7t [T 13.87 P 11.11 B 14.42]
t=3240 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.85 P 11.07 B 14.41]
t=3248 A0 observe() -> ok +7t [T 16.82 P 11.03 B 14.40]
t=3256 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 16.79 P 10.97 B 14.38]
t=3263 A1 observe() -> ok +6t [T 16.76 P 10.93 B 14.37]
t=3270 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 16.73 P 10.88 B 14.36]
t=3277 A0 observe() -> ok +6t [T 16.71 P 10.85 B 14.35]
t=3283 A0 observe() -> ok +6t [T 16.69 P 10.81 B 14.34]
t=3289 A0 observe() -> ok +6t [T 16.67 P 10.77 B 14.33]
t=3294 A0 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 16.64 P 13.74 B 14.32]
t=3301 A0 observe() -> ok +6t [T 16.62 P 13.70 B 14.31]
t=3306 A1 observe() -> ok +5t [T 16.60 P 13.67 B 14.30]
t=3312 A0 observe() -> ok +6t [T 16.58 P 13.63 B 14.29]
t=3319 A1 observe() -> ok +7t [T 16.55 P 13.59 B 14.28]
t=3326 A0 observe() -> ok +7t [T 16.53 P 13.55 B 14.26]
t=3332 A1 observe() -> ok +6t [T 16.51 P 13.51 B 14.25]
t=3339 A0 observe() -> ok +7t [T 16.48 P 13.47 B 14.24]
t=3346 A1 observe() -> ok +7t [T 16.45 P 13.42 B 14.23]
t=3353 A0 observe() -> ok +7t [T 16.43 P 13.38 B 14.22]
t=3359 A1 observe() -> ok +6t [T 16.40 P 13.34 B 14.21]
t=3365 A0 observe() -> ok +6t [T 16.38 P 13.31 B 14.20]
t=3373 A1 observe() -> ok +8t [T 16.35 P 13.26 B 14.18]
t=3379 A0 observe() -> ok +6t [T 16.33 P 13.22 B 14.17]
t=3385 A1 observe() -> ok +6t [T 16.31 P 13.18 B 14.16]
t=3391 A0 observe() -> ok +6t [T 16.28 P 13.15 B 14.15]
t=3397 A1 observe() -> ok +6t [T 16.26 P 13.11 B 14.14]
t=3404 A0 observe() -> ok +7t [T 16.24 P 13.07 B 14.13]
t=3410 A1 observe() -> ok +6t [T 16.21 P 13.03 B 14.12]
t=3416 A0 observe() -> ok +6t [T 16.19 P 12.99 B 14.11]
t=3422 A1 observe() -> ok +6t [T 16.17 P 12.96 B 14.10]
t=3429 A0 observe() -> ok +7t [T 16.14 P 12.91 B 14.09]
t=3434 A1 observe() -> ok +5t [T 16.12 P 12.88 B 14.08]
t=3441 A1 observe() -> ok +7t [T 16.10 P 12.84 B 14.07]
t=3447 A0 observe() -> ok +6t [T 16.07 P 12.80 B 14.06]
t=3453 A1 observe() -> ok +6t [T 16.05 P 12.76 B 14.05]
t=3460 A1 observe() -> ok +7t [T 16.03 P 12.72 B 14.03]
t=3467 A0 observe() -> ok +7t [T 16.00 P 12.68 B 14.02]
t=3474 A0 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 15.97 P 12.63 B 14.01]
t=3481 A1 observe() -> ok +6t [T 15.95 P 12.59 B 14.00]
t=3487 A0 observe() -> ok +6t [T 15.92 P 12.56 B 13.99]
t=3493 A1 observe() -> ok +6t [T 15.90 P 12.52 B 13.98]
t=3499 A0 observe() -> ok +6t [T 15.88 P 12.48 B 13.97]
t=3504 A1 observe() -> ok +5t [T 15.86 P 12.45 B 13.96]
t=3511 A0 observe() -> ok +7t [T 15.83 P 12.41 B 13.95]
t=3517 A1 observe() -> ok +6t [T 15.81 P 12.37 B 13.93]
t=3524 A0 observe() -> ok +7t [T 15.79 P 12.33 B 13.92]
t=3533 A1 observe() -> ok +9t [T 15.75 P 12.27 B 13.91]
t=3543 A1 observe() -> ok +10t [T 15.71 P 12.21 B 13.89]
t=3549 A0 observe() -> ok +6t [T 15.69 P 12.17 B 13.88]
t=3556 A1 gather(resource_type=XenofloraSample) -> started +7t STALE(arrival_bet,age=None) [T 15.66 P 12.12 B 13.87]
t=3564 A0 observe() -> ok +7t [T 15.64 P 12.08 B 13.85]
t=3572 A1 observe() -> ok +8t [T 15.61 P 12.03 B 13.84]
t=3578 A0 observe() -> ok +6t [T 15.58 P 12.00 B 13.83]
t=3584 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 15.56 P 11.95 B 13.82]
t=3592 A0 observe() -> ok +7t [T 15.53 P 11.91 B 13.81]
t=3600 A0 observe() -> ok +8t [T 15.50 P 11.86 B 13.79]
t=3609 A1 observe() -> ok +9t [T 15.47 P 11.81 B 13.78]
t=3619 A0 observe() -> ok +10t [T 15.43 P 11.74 B 13.76]
t=3627 A0 observe() -> ok +8t [T 15.40 P 11.69 B 13.74]
t=3640 A1 observe() -> ok +13t [T 15.35 P 11.61 B 13.72]
t=3661 A0 observe() -> ok +21t [T 15.27 P 11.49 B 13.69]
t=3686 A0 gather(resource_type=GeothermalOre) -> started +25t STALE(arrival_bet,age=None) [T 15.17 P 11.33 B 13.64]
t=3711 A1 observe() -> ok +24t [T 15.08 P 11.18 B 13.60]
t=3741 A0 observe() -> ok +30t [T 14.97 P 10.99 B 13.55]
t=3748 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 14.94 P 10.94 B 13.53]
t=3763 A1 observe() -> ok +14t [T 14.89 P 10.86 B 13.51]
t=3802 A0 observe() -> ok +39t [T 14.74 P 10.62 B 13.44]
t=3858 A1 observe() -> ok +56t [T 14.53 P 10.27 B 13.35]
t=3872 A0 observe() -> ok +14t [T 14.48 P 10.19 B 13.32]
t=3948 A1 process(input_slot=0,station=0) -> started +76t STALE(arrival_bet,age=None) [T 14.19 P 9.71 B 13.19]
t=3986 A0 observe() -> ok +37t [T 14.05 P 9.49 B 13.13]
t=3997 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 14.01 P 9.41 B 13.10]
t=4012 A1 observe() -> ok +14t [T 13.96 P 9.33 B 13.08]
t=4083 A1 deposit(target=0,slot=1) -> success +71t STALE(ended,age=None) [T 13.69 P 8.88 B 14.96]
t=4112 A0 observe() -> ok +28t [T 13.58 P 8.71 B 14.91]
t=4196 A0 deposit(target=0,slot=1) -> success +84t STALE(ended,age=None) [T 15.26 P 8.19 B 14.76]
t=4260 A1 observe() -> ok +63t [T 15.03 P 7.80 B 14.65]
