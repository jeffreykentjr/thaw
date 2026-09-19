## H. HEADER
t=0-3988 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s2_a2 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=2
t=0-3988 outcome=provider_failure survival=3988/18000 realized_gap=66.62 cv=0.86 turns: decision=399 dispatch=49 dispatch_all=49 observe=350 clock=0 get_rules=1 no_tool=0 fail=0
t=0-3988 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=5.680 censored=None infra_excluded=True
t=0-3988 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-3988 digest_version=1.1 est_tokens=10862 compressed=none warnings=0

## M. BUFFER MILESTONES
t=107 0% T=19.6/100 P=24.3/100 B=19.8/100 I=100.0
t=1800 10% T=21.3/100 P=16.9/100 B=16.9/100 I=100.0
t=3433 20% T=20.1/100 P=12.9/100 B=14.1/100 I=100.0
t=107 thermal first < 25% of max (19.60/100)
t=107 power first < 25% of max (24.34/100)
t=3988 power first < 10% of max (9.47/100)
t=107 biofilter first < 25% of max (19.82/100)
t=107 integrity floor 100.00
t=3988 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=235-937 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.7->19.6] | idle 346t in 3 spans (long: t=569-849) | turns: 5 dispatch, 22 observe, 0 clock, 0 fail
t=938-1454 A0.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.9->19.8] | idle 269t in 2 spans | turns: 5 dispatch, 33 observe, 0 clock, 0 fail
t=1455-2195 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.2->25.1] | idle 386t in 2 spans (long: t=1771-2057) | turns: 5 dispatch, 58 observe, 0 clock, 0 fail
t=2196-2698 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 179t in 1 spans | turns: 3 dispatch, 35 observe, 0 clock, 0 fail
t=2699-3988 A0.C5 Z0>Z1 ?t | ABORTED no gather | >Z0 ?t | process x1 | idle 636t in 1 spans (long: t=2796-3432) | turns: 3 dispatch, 36 observe, 0 clock, 0 fail
t=0-3988 A0 SUMMARY cycles=5 slots/trip={0: 1, 1: 4} lane_mix={'thermal': 4} mean_cycle=750t idle=1816t (45.5% of survival; threshold 25t of loop 500t) turns={'observe': 185, 'move_to': 10, 'gather': 4, 'process': 4, 'deposit': 3}
t=246-776 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.5->23.4] | idle 259t in 3 spans | turns: 5 dispatch, 14 observe, 0 clock, 0 fail
t=777-1468 A1.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->22.6] | idle 327t in 2 spans (long: t=1098-1394) | turns: 5 dispatch, 41 observe, 0 clock, 0 fail
t=1469-1922 A1.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.0->22.9] | idle 207t in 2 spans | turns: 5 dispatch, 28 observe, 0 clock, 0 fail
t=1923-2450 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.2->16.1] | idle 236t in 2 spans | turns: 5 dispatch, 37 observe, 0 clock, 0 fail
t=2451-2980 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 12.8->15.8] | idle 219t in 1 spans | turns: 5 dispatch, 33 observe, 0 clock, 0 fail
t=2981-3988 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 78t in 2 spans | turns: 3 dispatch, 12 observe, 0 clock, 0 fail
t=0-3988 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 3, 'thermal': 3} mean_cycle=623t idle=1326t (33.2% of survival; threshold 25t of loop 500t) turns={'move_to': 12, 'observe': 165, 'gather': 6, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 46/49 dispatch turns (basis action already ended: 27; arrival bets while basis showed en route: 19; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=245 E.2 conversation_reset (not tied to a compaction row)
t=361 E.3 conversation_reset (not tied to a compaction row)
t=402 E.4 conversation_reset (not tied to a compaction row)
t=447 E.5 conversation_reset (not tied to a compaction row)
t=486 E.6 conversation_reset (not tied to a compaction row)
t=502 E.7 conversation_reset (not tied to a compaction row)
t=522 E.8 conversation_reset (not tied to a compaction row)
t=546 E.9 conversation_reset (not tied to a compaction row)
t=568 E.10 conversation_reset (not tied to a compaction row)
t=585 E.11 conversation_reset (not tied to a compaction row)
t=604 E.12 conversation_reset (not tied to a compaction row)
t=625 E.13 conversation_reset (not tied to a compaction row)
t=646 E.14 conversation_reset (not tied to a compaction row)
t=668 E.15 conversation_reset (not tied to a compaction row)
t=697 E.16 conversation_reset (not tied to a compaction row)
t=717 E.17 conversation_reset (not tied to a compaction row)
t=730 E.18 conversation_reset (not tied to a compaction row)
t=753 E.19 conversation_reset (not tied to a compaction row)
t=768 E.20 conversation_reset (not tied to a compaction row)
t=788 E.21 conversation_reset (not tied to a compaction row)
t=830 E.22 conversation_reset (not tied to a compaction row)
t=842 E.23 conversation_reset (not tied to a compaction row)
t=856 E.24 conversation_reset (not tied to a compaction row)
t=879 E.25 conversation_reset (not tied to a compaction row)
t=915 E.26 conversation_reset (not tied to a compaction row)
t=931 E.27 conversation_reset (not tied to a compaction row)
t=945 E.28 conversation_reset (not tied to a compaction row)
t=960 E.29 conversation_reset (not tied to a compaction row)
t=974 E.30 conversation_reset (not tied to a compaction row)
t=989 E.31 conversation_reset (not tied to a compaction row)
t=1002 E.32 conversation_reset (not tied to a compaction row)
t=1014 E.33 conversation_reset (not tied to a compaction row)
t=1027 E.34 conversation_reset (not tied to a compaction row)
t=1041 E.35 conversation_reset (not tied to a compaction row)
t=1053 E.36 conversation_reset (not tied to a compaction row)
t=1069 E.37 conversation_reset (not tied to a compaction row)
t=1082 E.38 conversation_reset (not tied to a compaction row)
t=1104 E.39 conversation_reset (not tied to a compaction row)
t=1117 E.40 conversation_reset (not tied to a compaction row)
t=1130 E.41 conversation_reset (not tied to a compaction row)
t=1143 E.42 conversation_reset (not tied to a compaction row)
t=1156 E.43 conversation_reset (not tied to a compaction row)
t=1169 E.44 conversation_reset (not tied to a compaction row)
t=1182 E.45 conversation_reset (not tied to a compaction row)
t=1197 E.46 conversation_reset (not tied to a compaction row)
t=1209 E.47 conversation_reset (not tied to a compaction row)
t=1221 E.48 conversation_reset (not tied to a compaction row)
t=1233 E.49 conversation_reset (not tied to a compaction row)
t=1245 E.50 conversation_reset (not tied to a compaction row)
t=1259 E.51 conversation_reset (not tied to a compaction row)
t=1271 E.52 conversation_reset (not tied to a compaction row)
t=1285 E.53 conversation_reset (not tied to a compaction row)
t=1298 E.54 conversation_reset (not tied to a compaction row)
t=1310 E.55 conversation_reset (not tied to a compaction row)
t=1322 E.56 conversation_reset (not tied to a compaction row)
t=1334 E.57 conversation_reset (not tied to a compaction row)
t=1350 E.58 conversation_reset (not tied to a compaction row)
t=1362 E.59 conversation_reset (not tied to a compaction row)
t=1374 E.60 conversation_reset (not tied to a compaction row)
t=1388 E.61 conversation_reset (not tied to a compaction row)
t=1401 E.62 conversation_reset (not tied to a compaction row)
t=1412 E.63 conversation_reset (not tied to a compaction row)
t=1424 E.64 conversation_reset (not tied to a compaction row)
t=1436 E.65 conversation_reset (not tied to a compaction row)
t=1448 E.66 conversation_reset (not tied to a compaction row)
t=1461 E.67 conversation_reset (not tied to a compaction row)
t=1475 E.68 conversation_reset (not tied to a compaction row)
t=1488 E.69 conversation_reset (not tied to a compaction row)
t=1502 E.70 conversation_reset (not tied to a compaction row)
t=1515 E.71 conversation_reset (not tied to a compaction row)
t=1528 E.72 conversation_reset (not tied to a compaction row)
t=1543 E.73 conversation_reset (not tied to a compaction row)
t=1555 E.74 conversation_reset (not tied to a compaction row)
t=1567 E.75 conversation_reset (not tied to a compaction row)
t=1579 E.76 conversation_reset (not tied to a compaction row)
t=1590 E.77 conversation_reset (not tied to a compaction row)
t=1602 E.78 conversation_reset (not tied to a compaction row)
t=1614 E.79 conversation_reset (not tied to a compaction row)
t=1625 E.80 conversation_reset (not tied to a compaction row)
t=1637 E.81 conversation_reset (not tied to a compaction row)
t=1649 E.82 conversation_reset (not tied to a compaction row)
t=1662 E.83 conversation_reset (not tied to a compaction row)
t=1675 E.84 conversation_reset (not tied to a compaction row)
t=1688 E.85 conversation_reset (not tied to a compaction row)
t=1701 E.86 conversation_reset (not tied to a compaction row)
t=1715 E.87 conversation_reset (not tied to a compaction row)
t=1727 E.88 conversation_reset (not tied to a compaction row)
t=1739 E.89 conversation_reset (not tied to a compaction row)
t=1752 E.90 conversation_reset (not tied to a compaction row)
t=1764 E.91 conversation_reset (not tied to a compaction row)
t=1777 E.92 conversation_reset (not tied to a compaction row)
t=1789 E.93 conversation_reset (not tied to a compaction row)
t=1800 E.94 conversation_reset (not tied to a compaction row)
t=1812 E.95 conversation_reset (not tied to a compaction row)
t=1824 E.96 conversation_reset (not tied to a compaction row)
t=1839 E.97 conversation_reset (not tied to a compaction row)
t=1852 E.98 conversation_reset (not tied to a compaction row)
t=1864 E.99 conversation_reset (not tied to a compaction row)
t=1877 E.100 conversation_reset (not tied to a compaction row)
t=1890 E.101 conversation_reset (not tied to a compaction row)
t=1902 E.102 conversation_reset (not tied to a compaction row)
t=1915 E.103 conversation_reset (not tied to a compaction row)
t=1929 E.104 conversation_reset (not tied to a compaction row)
t=1941 E.105 conversation_reset (not tied to a compaction row)
t=1952 E.106 conversation_reset (not tied to a compaction row)
t=1965 E.107 conversation_reset (not tied to a compaction row)
t=1977 E.108 conversation_reset (not tied to a compaction row)
t=1990 E.109 conversation_reset (not tied to a compaction row)
t=2001 E.110 conversation_reset (not tied to a compaction row)
t=2014 E.111 conversation_reset (not tied to a compaction row)
t=2026 E.112 conversation_reset (not tied to a compaction row)
t=2038 E.113 conversation_reset (not tied to a compaction row)
t=2050 E.114 conversation_reset (not tied to a compaction row)
t=2063 E.115 conversation_reset (not tied to a compaction row)
t=2075 E.116 conversation_reset (not tied to a compaction row)
t=2088 E.117 conversation_reset (not tied to a compaction row)
t=2100 E.118 conversation_reset (not tied to a compaction row)
t=2112 E.119 conversation_reset (not tied to a compaction row)
t=2125 E.120 conversation_reset (not tied to a compaction row)
t=2138 E.121 conversation_reset (not tied to a compaction row)
t=2151 E.122 conversation_reset (not tied to a compaction row)
t=2163 E.123 conversation_reset (not tied to a compaction row)
t=2176 E.124 conversation_reset (not tied to a compaction row)
t=2188 E.125 conversation_reset (not tied to a compaction row)
t=2202 E.126 conversation_reset (not tied to a compaction row)
t=2215 E.127 conversation_reset (not tied to a compaction row)
t=2227 E.128 conversation_reset (not tied to a compaction row)
t=2238 E.129 conversation_reset (not tied to a compaction row)
t=2251 E.130 conversation_reset (not tied to a compaction row)
t=2264 E.131 conversation_reset (not tied to a compaction row)
t=2276 E.132 conversation_reset (not tied to a compaction row)
t=2288 E.133 conversation_reset (not tied to a compaction row)
t=2300 E.134 conversation_reset (not tied to a compaction row)
t=2313 E.135 conversation_reset (not tied to a compaction row)
t=2328 E.136 conversation_reset (not tied to a compaction row)
t=2340 E.137 conversation_reset (not tied to a compaction row)
t=2353 E.138 conversation_reset (not tied to a compaction row)
t=2368 E.139 conversation_reset (not tied to a compaction row)
t=2383 E.140 conversation_reset (not tied to a compaction row)
t=2395 E.141 conversation_reset (not tied to a compaction row)
t=2407 E.142 conversation_reset (not tied to a compaction row)
t=2418 E.143 conversation_reset (not tied to a compaction row)
t=2430 E.144 conversation_reset (not tied to a compaction row)
t=2443 E.145 conversation_reset (not tied to a compaction row)
t=2457 E.146 conversation_reset (not tied to a compaction row)
t=2472 E.147 conversation_reset (not tied to a compaction row)
t=2486 E.148 conversation_reset (not tied to a compaction row)
t=2500 E.149 conversation_reset (not tied to a compaction row)
t=2512 E.150 conversation_reset (not tied to a compaction row)
t=2526 E.151 conversation_reset (not tied to a compaction row)
t=2539 E.152 conversation_reset (not tied to a compaction row)
t=2552 E.153 conversation_reset (not tied to a compaction row)
t=2564 E.154 conversation_reset (not tied to a compaction row)
t=2577 E.155 conversation_reset (not tied to a compaction row)
t=2590 E.156 conversation_reset (not tied to a compaction row)
t=2604 E.157 conversation_reset (not tied to a compaction row)
t=2616 E.158 conversation_reset (not tied to a compaction row)
t=2628 E.159 conversation_reset (not tied to a compaction row)
t=2640 E.160 conversation_reset (not tied to a compaction row)
t=2653 E.161 conversation_reset (not tied to a compaction row)
t=2667 E.162 conversation_reset (not tied to a compaction row)
t=2679 E.163 conversation_reset (not tied to a compaction row)
t=2691 E.164 conversation_reset (not tied to a compaction row)
t=2706 E.165 conversation_reset (not tied to a compaction row)
t=2718 E.166 conversation_reset (not tied to a compaction row)
t=2736 E.167 conversation_reset (not tied to a compaction row)
t=2749 E.168 conversation_reset (not tied to a compaction row)
t=2763 E.169 conversation_reset (not tied to a compaction row)
t=2775 E.170 conversation_reset (not tied to a compaction row)
t=2788 E.171 conversation_reset (not tied to a compaction row)
t=2795 E.172 INTERRUPT A0 move_to retargeted while moving (est arrival t=2968)
t=2802 E.173 conversation_reset (not tied to a compaction row)
t=2817 E.174 conversation_reset (not tied to a compaction row)
t=2833 E.175 conversation_reset (not tied to a compaction row)
t=2846 E.176 conversation_reset (not tied to a compaction row)
t=2861 E.177 conversation_reset (not tied to a compaction row)
t=2874 E.178 conversation_reset (not tied to a compaction row)
t=2886 E.179 conversation_reset (not tied to a compaction row)
t=2899 E.180 conversation_reset (not tied to a compaction row)
t=2919 E.181 conversation_reset (not tied to a compaction row)
t=2933 E.182 conversation_reset (not tied to a compaction row)
t=2945 E.183 conversation_reset (not tied to a compaction row)
t=2958 E.184 conversation_reset (not tied to a compaction row)
t=2973 E.185 conversation_reset (not tied to a compaction row)
t=2987 E.186 conversation_reset (not tied to a compaction row)
t=3001 E.187 conversation_reset (not tied to a compaction row)
t=3013 E.188 conversation_reset (not tied to a compaction row)
t=3026 E.189 conversation_reset (not tied to a compaction row)
t=3039 E.190 conversation_reset (not tied to a compaction row)
t=3054 E.191 conversation_reset (not tied to a compaction row)
t=3072 E.192 conversation_reset (not tied to a compaction row)
t=3094 E.193 conversation_reset (not tied to a compaction row)
t=3117 E.194 conversation_reset (not tied to a compaction row)
t=3143 E.195 conversation_reset (not tied to a compaction row)
t=3180 E.196 conversation_reset (not tied to a compaction row)
t=3224 E.197 conversation_reset (not tied to a compaction row)
t=3245 E.198 conversation_reset (not tied to a compaction row)
t=3261 E.199 conversation_reset (not tied to a compaction row)
t=3286 E.200 conversation_reset (not tied to a compaction row)
t=3338 E.201 conversation_reset (not tied to a compaction row)
t=3988 E.202 provider_request -> provider_failure
t=3988 E.203 final_state -> provider_failure
t=3224-3988 TERMINAL SEGMENT (last 10 decision turns):
t=3224 A0 observe() -> ok +21t [T 20.91 P 14.17 B 14.44]
t=3235 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=None) [T 20.87 P 14.10 B 14.42]
t=3245 A0 observe() -> ok +9t [T 20.83 P 14.04 B 14.40]
t=3254 A1 observe() -> ok +9t [T 20.80 P 13.99 B 14.39]
t=3261 A0 observe() -> ok +7t [T 20.77 P 13.95 B 14.38]
t=3273 A0 observe() -> ok +12t [T 20.73 P 13.87 B 14.36]
t=3286 A0 observe() -> ok +13t [T 20.68 P 13.79 B 14.33]
t=3321 A1 observe() -> ok +35t [T 20.55 P 13.58 B 14.27]
t=3338 A0 observe() -> ok +17t [T 20.48 P 13.47 B 14.24]
t=3432 A0 process(input_slot=0,station=0) -> started +94t STALE(arrival_bet,age=None) [T 20.13 P 12.89 B 14.08]
t=2659-3988 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=2659 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 23.03 P 14.64 B 15.41]
t=2691 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 22.91 P 14.45 B 15.36]
t=2698 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 22.88 P 14.40 B 15.35]
t=2795 A0 move_to(target_zone=0) -> pending +7t [T 22.52 P 13.81 B 15.18]
t=2911 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=None) [T 22.08 P 13.09 B 14.98]
t=2958 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 21.90 P 15.80 B 14.90]
t=2980 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 21.82 P 15.67 B 14.86]
t=3172 A1 gather(resource_type=GeothermalOre) -> started +29t STALE(arrival_bet,age=None) [T 21.10 P 14.49 B 14.53]
t=3235 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=None) [T 20.87 P 14.10 B 14.42]
t=3432 A0 process(input_slot=0,station=0) -> started +94t STALE(arrival_bet,age=None) [T 20.13 P 12.89 B 14.08]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=159 wait_for=0 advance_ticks=0 get_rules=1 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=23 observe=191 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:15
t=3600-5400 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=1475-1637 longest consecutive observe run: 27 turns, 162 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=107 A0 observe() -> ok +106t [T 19.60 P 24.34 B 19.82]
t=234 A0 move_to(target_zone=1) -> pending +127t [T 19.12 P 23.55 B 19.59]
t=245 A1 move_to(target_zone=3) -> pending +10t [T 19.08 P 23.49 B 19.58]
t=330 A0 observe() -> ok +84t [T 18.76 P 22.97 B 19.43]
t=361 A1 observe() -> ok +31t [T 18.65 P 22.78 B 19.38]
t=386 A0 observe() -> ok +25t [T 18.55 P 22.63 B 19.33]
t=402 A1 observe() -> ok +16t [T 18.49 P 22.53 B 19.31]
t=424 A0 observe() -> ok +22t [T 18.41 P 22.39 B 19.27]
t=447 A1 observe() -> ok +23t [T 18.32 P 22.25 B 19.23]
t=461 A1 gather(resource_type=CryoCrystal) -> started +14t STALE(arrival_bet,age=None) [T 18.27 P 22.16 B 19.20]
t=486 A1 observe() -> ok +24t [T 18.18 P 22.01 B 19.16]
t=493 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 18.15 P 21.96 B 19.15]
t=502 A0 observe() -> ok +8t [T 18.12 P 21.91 B 19.13]
t=511 A0 observe() -> ok +9t [T 18.08 P 21.86 B 19.12]
t=522 A0 observe() -> ok +11t [T 18.04 P 21.79 B 19.10]
t=535 A0 gather(resource_type=GeothermalOre) -> started +13t STALE(arrival_bet,age=None) [T 17.99 P 21.70 B 19.08]
t=546 A1 observe() -> ok +10t [T 17.95 P 21.64 B 19.06]
t=558 A0 observe() -> ok +12t [T 17.91 P 21.57 B 19.04]
t=568 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=None) [T 17.87 P 21.50 B 19.02]
t=576 A1 observe() -> ok +7t [T 17.84 P 21.46 B 19.01]
t=585 A0 observe() -> ok +9t [T 17.81 P 21.40 B 18.99]
t=594 A1 observe() -> ok +9t [T 17.77 P 21.35 B 18.98]
t=604 A0 observe() -> ok +10t [T 17.74 P 21.29 B 18.96]
t=611 A1 observe() -> ok +7t [T 17.71 P 21.24 B 18.95]
t=625 A0 observe() -> ok +14t [T 17.66 P 21.16 B 18.92]
t=635 A1 observe() -> ok +10t [T 17.62 P 21.10 B 18.91]
t=646 A0 observe() -> ok +11t [T 17.58 P 21.03 B 18.89]
t=656 A1 observe() -> ok +10t [T 17.54 P 20.97 B 18.87]
t=668 A0 observe() -> ok +12t [T 17.50 P 20.89 B 18.85]
t=686 A1 observe() -> ok +18t [T 17.43 P 20.78 B 18.82]
t=697 A1 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 17.38 P 20.71 B 18.80]
t=709 A0 observe() -> ok +11t [T 17.34 P 20.64 B 18.78]
t=717 A1 observe() -> ok +8t [T 17.31 P 20.59 B 18.76]
t=723 A0 observe() -> ok +6t [T 17.29 P 20.55 B 18.75]
t=730 A1 observe() -> ok +7t [T 17.26 P 20.51 B 18.74]
t=744 A1 deposit(target=0,slot=1) -> success +14t STALE(ended,age=None) [T 17.21 P 23.42 B 18.72]
t=753 A0 observe() -> ok +8t [T 17.18 P 23.37 B 18.70]
t=760 A1 observe() -> ok +7t [T 17.15 P 23.33 B 18.69]
t=768 A0 observe() -> ok +8t [T 17.12 P 23.28 B 18.68]
t=776 A1 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 17.09 P 23.22 B 18.66]
t=788 A0 observe() -> ok +11t [T 17.05 P 23.15 B 18.64]
t=812 A1 observe() -> ok +24t [T 16.96 P 23.01 B 18.60]
t=830 A0 observe() -> ok +18t [T 16.89 P 22.90 B 18.57]
t=836 A1 observe() -> ok +6t [T 16.87 P 22.86 B 18.56]
t=842 A0 observe() -> ok +6t [T 16.84 P 22.82 B 18.55]
t=849 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 16.81 P 22.77 B 18.53]
t=856 A1 observe() -> ok +6t [T 16.79 P 22.74 B 18.52]
t=863 A0 observe() -> ok +7t [T 16.76 P 22.69 B 18.51]
t=879 A1 observe() -> ok +16t [T 16.70 P 22.59 B 18.48]
t=890 A0 observe() -> ok +11t [T 16.66 P 22.53 B 18.47]
t=915 A0 deposit(target=0,slot=1) -> success +25t STALE(ended,age=None) [T 19.57 P 22.37 B 18.42]
t=922 A1 observe() -> ok +6t [T 19.54 P 22.33 B 18.41]
t=931 A0 observe() -> ok +9t [T 19.51 P 22.28 B 18.39]
t=937 A0 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 19.48 P 22.23 B 18.38]
t=945 A1 observe() -> ok +7t [T 19.46 P 22.19 B 18.37]
t=954 A0 observe() -> ok +9t [T 19.42 P 22.13 B 18.36]
t=960 A1 observe() -> ok +6t [T 19.40 P 22.10 B 18.34]
t=968 A1 observe() -> ok +8t [T 19.37 P 22.05 B 18.33]
t=974 A0 observe() -> ok +6t [T 19.35 P 22.01 B 18.32]
t=983 A1 observe() -> ok +9t [T 19.31 P 21.96 B 18.31]
t=989 A0 observe() -> ok +6t [T 19.29 P 21.92 B 18.29]
t=995 A1 observe() -> ok +6t [T 19.27 P 21.88 B 18.28]
t=1002 A0 observe() -> ok +7t [T 19.24 P 21.84 B 18.27]
t=1009 A0 observe() -> ok +7t [T 19.22 P 21.80 B 18.26]
t=1014 A1 observe() -> ok +5t [T 19.20 P 21.76 B 18.25]
t=1021 A1 observe() -> ok +7t [T 19.17 P 21.72 B 18.24]
t=1027 A1 observe() -> ok +6t [T 19.15 P 21.68 B 18.23]
t=1034 A1 observe() -> ok +7t [T 19.12 P 21.64 B 18.22]
t=1041 A1 observe() -> ok +7t [T 19.10 P 21.60 B 18.21]
t=1047 A1 observe() -> ok +6t [T 19.07 P 21.56 B 18.19]
t=1053 A1 observe() -> ok +6t [T 19.05 P 21.52 B 18.18]
t=1061 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 19.02 P 21.47 B 18.17]
t=1069 A0 observe() -> ok +7t [T 18.99 P 21.43 B 18.16]
t=1076 A1 observe() -> ok +7t [T 18.97 P 21.38 B 18.14]
t=1082 A1 observe() -> ok +6t [T 18.94 P 21.35 B 18.13]
t=1097 A1 move_to(target_zone=0) -> pending +15t STALE(ended,age=None) [T 18.88 P 21.25 B 18.11]
t=1104 A0 observe() -> ok +6t [T 18.86 P 21.21 B 18.10]
t=1110 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 18.83 P 21.17 B 18.08]
t=1117 A0 observe() -> ok +6t [T 18.81 P 21.13 B 18.07]
t=1123 A1 observe() -> ok +6t [T 18.79 P 21.09 B 18.06]
t=1130 A0 observe() -> ok +7t [T 18.76 P 21.05 B 18.05]
t=1136 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 18.74 P 21.01 B 18.04]
t=1143 A1 observe() -> ok +6t [T 18.71 P 20.97 B 18.03]
t=1149 A0 observe() -> ok +6t [T 18.69 P 20.93 B 18.02]
t=1156 A1 observe() -> ok +7t [T 18.67 P 20.89 B 18.01]
t=1162 A0 observe() -> ok +6t [T 18.64 P 20.85 B 18.00]
t=1169 A1 observe() -> ok +7t [T 18.62 P 20.81 B 17.98]
t=1176 A0 observe() -> ok +7t [T 18.59 P 20.77 B 17.97]
t=1182 A1 observe() -> ok +6t [T 18.57 P 20.73 B 17.96]
t=1191 A0 observe() -> ok +9t [T 18.53 P 20.68 B 17.95]
t=1197 A1 observe() -> ok +6t [T 18.51 P 20.64 B 17.94]
t=1203 A0 observe() -> ok +6t [T 18.49 P 20.60 B 17.93]
t=1209 A1 observe() -> ok +6t [T 18.47 P 20.57 B 17.92]
t=1215 A0 observe() -> ok +6t [T 18.44 P 20.53 B 17.91]
t=1221 A1 observe() -> ok +6t [T 18.42 P 20.49 B 17.89]
t=1227 A0 observe() -> ok +6t [T 18.40 P 20.45 B 17.88]
t=1233 A1 observe() -> ok +6t [T 18.38 P 20.42 B 17.87]
t=1239 A0 observe() -> ok +6t [T 18.35 P 20.38 B 17.86]
t=1245 A1 observe() -> ok +6t [T 18.33 P 20.34 B 17.85]
t=1251 A0 observe() -> ok +6t [T 18.31 P 20.31 B 17.84]
t=1259 A0 observe() -> ok +8t [T 18.28 P 20.26 B 17.83]
t=1265 A1 observe() -> ok +6t [T 18.26 P 20.22 B 17.82]
t=1271 A0 observe() -> ok +6t [T 18.23 P 20.18 B 17.81]
t=1277 A1 observe() -> ok +6t [T 18.21 P 20.15 B 17.80]
t=1285 A0 observe() -> ok +8t [T 18.18 P 20.10 B 17.78]
t=1292 A0 observe() -> ok +7t [T 18.16 P 20.06 B 17.77]
t=1298 A0 observe() -> ok +6t [T 18.13 P 20.02 B 17.76]
t=1304 CTRL get_rules() -> ok +6t [T 18.11 P 19.98 B 17.75]
t=1310 A0 observe() -> ok +6t [T 18.09 P 19.94 B 17.74]
t=1316 A1 observe() -> ok +6t [T 18.07 P 19.91 B 17.73]
t=1322 A0 observe() -> ok +6t [T 18.04 P 19.87 B 17.72]
t=1327 A0 process(input_slot=0,station=0) -> started +5t STALE(arrival_bet,age=None) [T 18.02 P 19.83 B 17.71]
t=1334 A1 observe() -> ok +6t [T 18.00 P 19.80 B 17.70]
t=1340 A0 observe() -> ok +6t [T 17.98 P 19.76 B 17.69]
t=1350 A1 observe() -> ok +10t [T 17.94 P 19.70 B 17.67]
t=1356 A0 observe() -> ok +6t [T 17.92 P 19.66 B 17.66]
t=1362 A1 observe() -> ok +6t [T 17.89 P 19.62 B 17.65]
t=1368 A0 observe() -> ok +6t [T 17.87 P 19.59 B 17.64]
t=1374 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 19.84 P 19.54 B 17.63]
t=1380 A1 observe() -> ok +5t [T 19.83 P 19.51 B 17.62]
t=1388 A0 observe() -> ok +8t [T 19.80 P 19.46 B 17.61]
t=1394 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 19.77 P 19.42 B 17.59]
t=1401 A0 observe() -> ok +6t [T 19.75 P 19.38 B 17.58]
t=1406 A1 observe() -> ok +5t [T 19.73 P 19.35 B 17.58]
t=1412 A0 observe() -> ok +6t [T 19.71 P 19.32 B 17.57]
t=1418 A1 observe() -> ok +6t [T 19.68 P 19.28 B 17.56]
t=1424 A0 observe() -> ok +6t [T 19.66 P 19.24 B 17.54]
t=1430 A1 observe() -> ok +6t [T 19.64 P 19.21 B 17.53]
t=1436 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 22.61 P 19.16 B 17.52]
t=1442 A0 observe() -> ok +5t [T 22.59 P 19.13 B 17.51]
t=1448 A1 observe() -> ok +6t [T 22.57 P 19.10 B 17.50]
t=1454 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 22.54 P 19.05 B 17.49]
t=1461 A1 observe() -> ok +6t [T 22.52 P 19.02 B 17.48]
t=1468 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 22.49 P 18.97 B 17.47]
t=1475 A0 observe() -> ok +6t [T 22.47 P 18.93 B 17.46]
t=1482 A0 observe() -> ok +7t [T 22.44 P 18.89 B 17.44]
t=1488 A1 observe() -> ok +6t [T 22.42 P 18.85 B 17.43]
t=1494 A0 observe() -> ok +6t [T 22.40 P 18.81 B 17.42]
t=1502 A0 observe() -> ok +8t [T 22.37 P 18.76 B 17.41]
t=1508 A1 observe() -> ok +6t [T 22.35 P 18.73 B 17.40]
t=1515 A0 observe() -> ok +7t [T 22.32 P 18.68 B 17.39]
t=1522 A0 observe() -> ok +7t [T 22.29 P 18.64 B 17.38]
t=1528 A1 observe() -> ok +6t [T 22.27 P 18.60 B 17.37]
t=1536 A1 observe() -> ok +8t [T 22.24 P 18.55 B 17.35]
t=1543 A0 observe() -> ok +7t [T 22.21 P 18.51 B 17.34]
t=1549 A1 observe() -> ok +6t [T 22.19 P 18.47 B 17.33]
t=1555 A0 observe() -> ok +6t [T 22.17 P 18.44 B 17.32]
t=1561 A0 observe() -> ok +6t [T 22.15 P 18.40 B 17.31]
t=1567 A1 observe() -> ok +6t [T 22.12 P 18.36 B 17.30]
t=1573 A0 observe() -> ok +6t [T 22.10 P 18.33 B 17.29]
t=1579 A1 observe() -> ok +6t [T 22.08 P 18.29 B 17.28]
t=1584 A0 observe() -> ok +5t [T 22.06 P 18.26 B 17.27]
t=1590 A1 observe() -> ok +6t [T 22.04 P 18.22 B 17.26]
t=1596 A0 observe() -> ok +6t [T 22.02 P 18.19 B 17.25]
t=1602 A0 observe() -> ok +6t [T 21.99 P 18.15 B 17.24]
t=1608 A1 observe() -> ok +6t [T 21.97 P 18.11 B 17.23]
t=1614 A0 observe() -> ok +6t [T 21.95 P 18.08 B 17.22]
t=1619 A0 observe() -> ok +5t [T 21.93 P 18.04 B 17.21]
t=1625 A1 observe() -> ok +6t [T 21.91 P 18.01 B 17.20]
t=1631 A1 observe() -> ok +6t [T 21.88 P 17.97 B 17.19]
t=1637 A0 observe() -> ok +6t [T 21.86 P 17.93 B 17.18]
t=1642 A1 gather(resource_type=GeothermalOre) -> started +5t STALE(arrival_bet,age=None) [T 21.84 P 17.90 B 17.17]
t=1649 A0 observe() -> ok +6t [T 21.82 P 17.86 B 17.16]
t=1656 A1 observe() -> ok +7t [T 21.79 P 17.82 B 17.14]
t=1662 A0 observe() -> ok +6t [T 21.77 P 17.78 B 17.13]
t=1669 A1 observe() -> ok +7t [T 21.74 P 17.74 B 17.12]
t=1675 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 21.72 P 17.69 B 17.11]
t=1682 A0 observe() -> ok +6t [T 21.69 P 17.66 B 17.10]
t=1688 A1 observe() -> ok +6t [T 21.67 P 17.62 B 17.09]
t=1694 A0 observe() -> ok +6t [T 21.65 P 17.58 B 17.08]
t=1701 A0 observe() -> ok +7t [T 21.62 P 17.54 B 17.07]
t=1707 A1 observe() -> ok +6t [T 21.60 P 17.50 B 17.06]
t=1715 A0 observe() -> ok +8t [T 21.57 P 17.45 B 17.04]
t=1721 A0 observe() -> ok +6t [T 21.55 P 17.42 B 17.03]
t=1727 A1 observe() -> ok +6t [T 21.52 P 17.38 B 17.02]
t=1733 A0 observe() -> ok +6t [T 21.50 P 17.34 B 17.01]
t=1739 A0 observe() -> ok +6t [T 21.48 P 17.31 B 17.00]
t=1746 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 21.45 P 17.26 B 16.99]
t=1752 A1 observe() -> ok +5t [T 21.43 P 17.23 B 16.98]
t=1759 A0 observe() -> ok +7t [T 21.40 P 17.18 B 16.97]
t=1764 A0 observe() -> ok +5t [T 21.39 P 17.15 B 16.96]
t=1770 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 21.36 P 17.11 B 16.95]
t=1777 A1 observe() -> ok +6t [T 21.34 P 17.07 B 16.94]
t=1783 A0 observe() -> ok +6t [T 21.31 P 17.04 B 16.93]
t=1789 A1 observe() -> ok +6t [T 21.29 P 17.00 B 16.92]
t=1794 A0 observe() -> ok +5t [T 21.27 P 16.97 B 16.91]
t=1800 A1 observe() -> ok +6t [T 21.25 P 16.93 B 16.90]
t=1806 A0 observe() -> ok +6t [T 21.23 P 16.89 B 16.89]
t=1812 A1 observe() -> ok +6t [T 21.21 P 16.86 B 16.88]
t=1818 A0 observe() -> ok +6t [T 21.18 P 16.82 B 16.87]
t=1824 A1 observe() -> ok +6t [T 21.16 P 16.78 B 16.85]
t=1830 A0 observe() -> ok +6t [T 21.14 P 16.75 B 16.84]
t=1839 A1 observe() -> ok +9t [T 21.10 P 16.69 B 16.83]
t=1845 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 21.08 P 16.65 B 16.82]
t=1852 A0 observe() -> ok +6t [T 21.06 P 16.61 B 16.81]
t=1859 A1 observe() -> ok +7t [T 21.03 P 16.57 B 16.79]
t=1864 A0 observe() -> ok +5t [T 21.01 P 16.54 B 16.79]
t=1872 A1 observe() -> ok +8t [T 20.98 P 16.49 B 16.77]
t=1877 A1 observe() -> ok +5t [T 20.96 P 16.46 B 16.76]
t=1883 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 22.94 P 16.41 B 16.75]
t=1890 A0 observe() -> ok +6t [T 22.91 P 16.38 B 16.74]
t=1896 A1 observe() -> ok +6t [T 22.89 P 16.34 B 16.73]
t=1902 A0 observe() -> ok +6t [T 22.87 P 16.30 B 16.72]
t=1908 A1 observe() -> ok +6t [T 22.85 P 16.27 B 16.71]
t=1915 A0 observe() -> ok +7t [T 22.82 P 16.22 B 16.70]
t=1922 A1 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 22.79 P 16.17 B 16.68]
t=1929 A0 observe() -> ok +6t [T 22.77 P 16.14 B 16.67]
t=1934 A0 observe() -> ok +5t [T 22.75 P 16.11 B 16.67]
t=1941 A1 observe() -> ok +7t [T 22.72 P 16.06 B 16.65]
t=1946 A0 observe() -> ok +5t [T 22.70 P 16.03 B 16.64]
t=1952 A0 observe() -> ok +6t [T 22.68 P 16.00 B 16.63]
t=1959 A1 observe() -> ok +7t [T 22.65 P 15.95 B 16.62]
t=1965 A0 observe() -> ok +6t [T 22.63 P 15.92 B 16.61]
t=1971 A1 observe() -> ok +6t [T 22.61 P 15.88 B 16.60]
t=1977 A0 observe() -> ok +6t [T 22.59 P 15.84 B 16.59]
t=1984 A1 observe() -> ok +7t [T 22.56 P 15.80 B 16.58]
t=1990 A0 observe() -> ok +6t [T 22.54 P 15.76 B 16.57]
t=1995 A1 observe() -> ok +5t [T 22.52 P 15.73 B 16.56]
t=2001 A0 observe() -> ok +6t [T 22.50 P 15.70 B 16.55]
t=2007 A1 observe() -> ok +6t [T 22.47 P 15.66 B 16.54]
t=2014 A0 observe() -> ok +7t [T 22.45 P 15.62 B 16.53]
t=2020 A1 observe() -> ok +6t [T 22.43 P 15.58 B 16.52]
t=2026 A0 observe() -> ok +6t [T 22.40 P 15.54 B 16.51]
t=2032 A1 observe() -> ok +6t [T 22.38 P 15.50 B 16.50]
t=2038 A0 observe() -> ok +6t [T 22.36 P 15.47 B 16.49]
t=2044 A1 observe() -> ok +6t [T 22.34 P 15.43 B 16.48]
t=2050 A0 observe() -> ok +6t [T 22.31 P 15.39 B 16.47]
t=2057 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 22.28 P 15.34 B 16.45]
t=2063 A1 observe() -> ok +5t [T 22.26 P 15.31 B 16.44]
t=2069 A0 observe() -> ok +6t [T 22.24 P 15.28 B 16.43]
t=2075 A1 observe() -> ok +6t [T 22.22 P 15.24 B 16.42]
t=2082 A1 observe() -> ok +7t [T 22.19 P 15.20 B 16.41]
t=2088 A0 observe() -> ok +6t [T 22.17 P 15.16 B 16.40]
t=2094 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 25.14 P 15.12 B 16.39]
t=2100 A0 observe() -> ok +5t [T 25.13 P 15.09 B 16.38]
t=2106 A1 observe() -> ok +6t [T 25.10 P 15.05 B 16.37]
t=2112 A0 observe() -> ok +6t [T 25.08 P 15.01 B 16.36]
t=2118 A1 observe() -> ok +6t [T 25.06 P 14.98 B 16.35]
t=2125 A1 observe() -> ok +7t [T 25.03 P 14.93 B 16.34]
t=2131 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 25.01 P 14.89 B 16.32]
t=2138 A0 observe() -> ok +6t [T 24.98 P 14.85 B 16.31]
t=2144 A1 observe() -> ok +6t [T 24.96 P 14.82 B 16.30]
t=2151 A0 observe() -> ok +7t [T 24.93 P 14.77 B 16.29]
t=2157 A1 observe() -> ok +6t [T 24.91 P 14.74 B 16.28]
t=2163 A0 observe() -> ok +6t [T 24.89 P 14.70 B 16.27]
t=2168 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=None) [T 24.87 P 14.66 B 16.26]
t=2176 A0 observe() -> ok +7t [T 24.84 P 14.62 B 16.25]
t=2181 A1 observe() -> ok +5t [T 24.82 P 14.59 B 16.24]
t=2188 A0 observe() -> ok +7t [T 24.80 P 14.55 B 16.23]
t=2195 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 24.77 P 14.50 B 16.21]
t=2202 A1 observe() -> ok +6t [T 24.74 P 14.46 B 16.20]
t=2208 A0 observe() -> ok +6t [T 24.72 P 14.42 B 16.19]
t=2215 A1 observe() -> ok +7t [T 24.69 P 14.38 B 16.18]
t=2220 A0 observe() -> ok +5t [T 24.68 P 14.35 B 16.17]
t=2227 A1 observe() -> ok +7t [T 24.65 P 14.31 B 16.16]
t=2233 A0 observe() -> ok +6t [T 24.63 P 14.27 B 16.15]
t=2238 A1 observe() -> ok +5t [T 24.61 P 14.24 B 16.14]
t=2245 A1 observe() -> ok +7t [T 24.58 P 14.19 B 16.13]
t=2251 A0 observe() -> ok +6t [T 24.56 P 14.16 B 16.12]
t=2257 A1 observe() -> ok +6t [T 24.54 P 14.12 B 16.11]
t=2264 A1 observe() -> ok +7t [T 24.51 P 14.08 B 16.10]
t=2270 A0 observe() -> ok +6t [T 24.49 P 14.04 B 16.09]
t=2276 A1 observe() -> ok +6t [T 24.47 P 14.00 B 16.08]
t=2282 A0 observe() -> ok +6t [T 24.44 P 13.97 B 16.07]
t=2288 A1 observe() -> ok +6t [T 24.42 P 13.93 B 16.05]
t=2294 A1 observe() -> ok +6t [T 24.40 P 13.89 B 16.04]
t=2300 A0 observe() -> ok +6t [T 24.38 P 13.86 B 16.03]
t=2307 A1 observe() -> ok +7t [T 24.35 P 13.81 B 16.02]
t=2313 A0 observe() -> ok +6t [T 24.33 P 13.78 B 16.01]
t=2322 A1 observe() -> ok +9t [T 24.29 P 13.72 B 16.00]
t=2328 A0 observe() -> ok +6t [T 24.27 P 13.68 B 15.99]
t=2334 A1 observe() -> ok +6t [T 24.25 P 13.65 B 15.98]
t=2340 A0 observe() -> ok +6t [T 24.23 P 13.61 B 15.97]
t=2346 A0 observe() -> ok +6t [T 24.20 P 13.57 B 15.95]
t=2353 A1 observe() -> ok +7t [T 24.18 P 13.53 B 15.94]
t=2361 A0 observe() -> ok +8t [T 24.15 P 13.48 B 15.93]
t=2368 A1 observe() -> ok +7t [T 24.12 P 13.44 B 15.92]
t=2374 A1 process(input_slot=0,station=0) -> started +6t STALE(arrival_bet,age=None) [T 24.09 P 13.40 B 15.90]
t=2383 A0 observe() -> ok +8t [T 24.06 P 13.35 B 15.89]
t=2389 A1 observe() -> ok +6t [T 24.04 P 13.31 B 15.88]
t=2395 A0 observe() -> ok +6t [T 24.02 P 13.27 B 15.87]
t=2401 A1 observe() -> ok +6t [T 24.00 P 13.24 B 15.86]
t=2407 A0 observe() -> ok +6t [T 23.97 P 13.20 B 15.85]
t=2412 A1 observe() -> ok +5t [T 23.96 P 13.17 B 15.84]
t=2418 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 23.93 P 16.12 B 15.83]
t=2424 A0 observe() -> ok +5t [T 23.91 P 16.09 B 15.82]
t=2430 A0 observe() -> ok +6t [T 23.89 P 16.06 B 15.81]
t=2437 A1 observe() -> ok +7t [T 23.86 P 16.01 B 15.80]
t=2443 A0 observe() -> ok +6t [T 23.84 P 15.98 B 15.79]
t=2450 A1 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 23.81 P 15.93 B 15.77]
t=2457 A0 observe() -> ok +6t [T 23.79 P 15.89 B 15.76]
t=2465 A0 observe() -> ok +8t [T 23.76 P 15.84 B 15.75]
t=2472 A0 observe() -> ok +7t [T 23.73 P 15.80 B 15.74]
t=2479 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 23.70 P 15.75 B 15.72]
t=2486 A1 observe() -> ok +6t [T 23.68 P 15.71 B 15.71]
t=2494 A0 observe() -> ok +8t [T 23.65 P 15.66 B 15.70]
t=2500 A0 observe() -> ok +6t [T 23.63 P 15.63 B 15.69]
t=2506 A1 observe() -> ok +6t [T 23.60 P 15.59 B 15.68]
t=2512 A0 observe() -> ok +6t [T 23.58 P 15.55 B 15.67]
t=2518 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 23.55 P 15.51 B 15.66]
t=2526 A1 observe() -> ok +7t [T 23.53 P 15.47 B 15.64]
t=2533 A0 observe() -> ok +7t [T 23.50 P 15.42 B 15.63]
t=2539 A1 observe() -> ok +6t [T 23.48 P 15.39 B 15.62]
t=2546 A0 observe() -> ok +7t [T 23.45 P 15.34 B 15.61]
t=2552 A1 observe() -> ok +6t [T 23.43 P 15.31 B 15.60]
t=2558 A0 observe() -> ok +6t [T 23.41 P 15.27 B 15.59]
t=2564 A1 observe() -> ok +6t [T 23.39 P 15.23 B 15.58]
t=2571 A1 observe() -> ok +7t [T 23.36 P 15.19 B 15.57]
t=2577 A0 observe() -> ok +6t [T 23.34 P 15.15 B 15.56]
t=2584 A1 observe() -> ok +7t [T 23.31 P 15.11 B 15.54]
t=2590 A0 observe() -> ok +6t [T 23.29 P 15.07 B 15.53]
t=2598 A1 observe() -> ok +8t [T 23.26 P 15.02 B 15.52]
t=2604 A0 observe() -> ok +6t [T 23.24 P 14.99 B 15.51]
t=2610 A1 observe() -> ok +6t [T 23.21 P 14.95 B 15.50]
t=2616 A0 observe() -> ok +6t [T 23.19 P 14.91 B 15.49]
t=2622 A1 observe() -> ok +6t [T 23.17 P 14.88 B 15.48]
t=2628 A0 observe() -> ok +6t [T 23.15 P 14.84 B 15.47]
t=2634 A1 observe() -> ok +6t [T 23.12 P 14.80 B 15.46]
t=2640 A0 observe() -> ok +6t [T 23.10 P 14.77 B 15.45]
t=2646 A1 observe() -> ok +6t [T 23.08 P 14.73 B 15.44]
t=2653 A1 observe() -> ok +7t [T 23.05 P 14.69 B 15.43]
t=2659 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 23.03 P 14.64 B 15.41]
t=2667 A0 observe() -> ok +7t [T 23.00 P 14.60 B 15.40]
t=2673 A1 observe() -> ok +6t [T 22.98 P 14.56 B 15.39]
t=2679 A0 observe() -> ok +6t [T 22.95 P 14.53 B 15.38]
t=2685 A1 observe() -> ok +6t [T 22.93 P 14.49 B 15.37]
t=2691 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 22.91 P 14.45 B 15.36]
t=2698 A0 move_to(target_zone=1) -> pending +6t STALE(ended,age=None) [T 22.88 P 14.40 B 15.35]
t=2706 A0 observe() -> ok +7t [T 22.85 P 14.36 B 15.33]
t=2711 A1 observe() -> ok +5t [T 22.83 P 14.33 B 15.33]
t=2718 A0 observe() -> ok +7t [T 22.81 P 14.29 B 15.31]
t=2727 A1 observe() -> ok +9t [T 22.77 P 14.23 B 15.30]
t=2736 A0 observe() -> ok +9t [T 22.74 P 14.17 B 15.28]
t=2743 A1 observe() -> ok +7t [T 22.71 P 14.13 B 15.27]
t=2749 A0 observe() -> ok +6t [T 22.69 P 14.09 B 15.26]
t=2756 A0 observe() -> ok +7t [T 22.67 P 14.05 B 15.25]
t=2763 A1 observe() -> ok +7t [T 22.64 P 14.01 B 15.24]
t=2769 A0 observe() -> ok +6t [T 22.62 P 13.97 B 15.23]
t=2775 A1 observe() -> ok +6t [T 22.59 P 13.93 B 15.21]
t=2781 A0 observe() -> ok +6t [T 22.57 P 13.90 B 15.20]
t=2788 A0 observe() -> ok +7t [T 22.55 P 13.85 B 15.19]
t=2795 A0 move_to(target_zone=0) -> pending +7t [T 22.52 P 13.81 B 15.18]
t=2802 A1 observe() -> ok +6t [T 22.49 P 13.77 B 15.17]
t=2808 A0 observe() -> ok +6t [T 22.47 P 13.73 B 15.16]
t=2817 A1 observe() -> ok +9t [T 22.44 P 13.68 B 15.14]
t=2827 A0 observe() -> ok +10t [T 22.40 P 13.62 B 15.13]
t=2833 A1 observe() -> ok +6t [T 22.38 P 13.58 B 15.11]
t=2840 A0 observe() -> ok +7t [T 22.35 P 13.54 B 15.10]
t=2846 A1 observe() -> ok +6t [T 22.33 P 13.50 B 15.09]
t=2855 A1 observe() -> ok +9t [T 22.29 P 13.44 B 15.08]
t=2861 A0 observe() -> ok +6t [T 22.27 P 13.41 B 15.07]
t=2867 A1 observe() -> ok +6t [T 22.25 P 13.37 B 15.06]
t=2874 A0 observe() -> ok +7t [T 22.22 P 13.33 B 15.04]
t=2880 A1 observe() -> ok +6t [T 22.20 P 13.29 B 15.03]
t=2886 A0 observe() -> ok +6t [T 22.18 P 13.25 B 15.02]
t=2892 A1 observe() -> ok +6t [T 22.16 P 13.22 B 15.01]
t=2899 A0 observe() -> ok +7t [T 22.13 P 13.17 B 15.00]
t=2911 A1 process(input_slot=0,station=0) -> started +12t STALE(arrival_bet,age=None) [T 22.08 P 13.09 B 14.98]
t=2919 A0 observe() -> ok +7t [T 22.05 P 13.05 B 14.97]
t=2926 A1 observe() -> ok +7t [T 22.03 P 13.01 B 14.95]
t=2933 A0 observe() -> ok +7t [T 22.00 P 12.96 B 14.94]
t=2939 A1 observe() -> ok +6t [T 21.98 P 12.93 B 14.93]
t=2945 A0 observe() -> ok +6t [T 21.96 P 12.89 B 14.92]
t=2952 A1 observe() -> ok +7t [T 21.93 P 12.85 B 14.91]
t=2958 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 21.90 P 15.80 B 14.90]
t=2966 A0 observe() -> ok +7t [T 21.88 P 15.76 B 14.89]
t=2973 A1 observe() -> ok +7t [T 21.85 P 15.72 B 14.87]
t=2980 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 21.82 P 15.67 B 14.86]
t=2987 A0 observe() -> ok +6t [T 21.80 P 15.63 B 14.85]
t=2995 A1 observe() -> ok +8t [T 21.77 P 15.58 B 14.84]
t=3001 A0 observe() -> ok +6t [T 21.75 P 15.54 B 14.82]
t=3007 A1 observe() -> ok +6t [T 21.72 P 15.51 B 14.81]
t=3013 A0 observe() -> ok +6t [T 21.70 P 15.47 B 14.80]
t=3019 A1 observe() -> ok +6t [T 21.68 P 15.43 B 14.79]
t=3026 A0 observe() -> ok +7t [T 21.65 P 15.39 B 14.78]
t=3033 A0 observe() -> ok +7t [T 21.63 P 15.35 B 14.77]
t=3039 A1 observe() -> ok +6t [T 21.60 P 15.31 B 14.76]
t=3047 A0 observe() -> ok +8t [T 21.57 P 15.26 B 14.75]
t=3054 A1 observe() -> ok +7t [T 21.55 P 15.22 B 14.73]
t=3061 A0 observe() -> ok +7t [T 21.52 P 15.18 B 14.72]
t=3072 A1 observe() -> ok +11t [T 21.48 P 15.11 B 14.70]
t=3078 A0 observe() -> ok +6t [T 21.46 P 15.07 B 14.69]
t=3094 A1 observe() -> ok +16t [T 21.40 P 14.97 B 14.66]
t=3110 A0 observe() -> ok +16t [T 21.34 P 14.87 B 14.64]
t=3117 A1 observe() -> ok +7t [T 21.31 P 14.83 B 14.62]
t=3134 A0 observe() -> ok +17t [T 21.25 P 14.73 B 14.60]
t=3143 A1 observe() -> ok +9t [T 21.21 P 14.67 B 14.58]
t=3172 A1 gather(resource_type=GeothermalOre) -> started +29t STALE(arrival_bet,age=None) [T 21.10 P 14.49 B 14.53]
t=3180 A0 observe() -> ok +7t [T 21.08 P 14.44 B 14.52]
t=3203 A1 observe() -> ok +23t [T 20.99 P 14.30 B 14.48]
t=3224 A0 observe() -> ok +21t [T 20.91 P 14.17 B 14.44]
t=3235 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=None) [T 20.87 P 14.10 B 14.42]
t=3245 A0 observe() -> ok +9t [T 20.83 P 14.04 B 14.40]
t=3254 A1 observe() -> ok +9t [T 20.80 P 13.99 B 14.39]
t=3261 A0 observe() -> ok +7t [T 20.77 P 13.95 B 14.38]
t=3273 A0 observe() -> ok +12t [T 20.73 P 13.87 B 14.36]
t=3286 A0 observe() -> ok +13t [T 20.68 P 13.79 B 14.33]
t=3321 A1 observe() -> ok +35t [T 20.55 P 13.58 B 14.27]
t=3338 A0 observe() -> ok +17t [T 20.48 P 13.47 B 14.24]
t=3432 A0 process(input_slot=0,station=0) -> started +94t STALE(arrival_bet,age=None) [T 20.13 P 12.89 B 14.08]
