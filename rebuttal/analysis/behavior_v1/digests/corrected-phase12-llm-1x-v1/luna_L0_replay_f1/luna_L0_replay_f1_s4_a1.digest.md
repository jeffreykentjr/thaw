## H. HEADER
t=0-5553 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s4_a1 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=4
t=0-5553 outcome=loss survival=5553/18000 realized_gap=78.26 cv=1.05 turns: decision=590 dispatch=71 dispatch_all=71 observe=519 clock=0 get_rules=0 no_tool=0 fail=0
t=0-5553 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=8.392 censored=None infra_excluded=False
t=0-5553 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-5553 digest_version=1.1 est_tokens=6655 compressed=X step list moved to sidecar warnings=0

## M. BUFFER MILESTONES
t=7 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1797 10% T=20.3/100 P=13.9/100 B=16.9/100 I=100.0
t=3592 20% T=18.5/100 P=2.9/100 B=15.8/100 I=100.0
t=5395 30% T=20.8/100 P=0.0/100(OFF) B=14.7/100 I=15.7
t=7 thermal first < 25% of max (19.97/100)
t=7 power first < 25% of max (24.96/100)
t=2440 power first < 10% of max (9.99/100)
t=7 biofilter first < 25% of max (19.99/100)
t=4066-4309 power OFFLINE 243t | at onset: 
t=4802-5553 power OFFLINE until death/horizon | at onset: 
t=4066 integrity first < 100 (99.90)
t=5553 integrity floor 0.00
t=5553 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=14-658 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.6->22.6] | idle 276t in 1 spans (long: t=325-601) | turns: 5 dispatch, 36 observe, 0 clock, 0 fail
t=659-2125 A0.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.9->20.5] | idle 1228t in 3 spans (long: t=865-1212,t=1243-1721,t=1722-2125) | turns: 5 dispatch, 19 observe, 0 clock, 0 fail
t=2126-2960 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.6->19.5] | idle 488t in 3 spans (long: t=2440-2727) | turns: 5 dispatch, 49 observe, 0 clock, 0 fail
t=2961-3703 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.8->17.8] | idle 379t in 2 spans (long: t=3282-3559) | turns: 5 dispatch, 31 observe, 0 clock, 0 fail
t=3704-4320 A0.C5 Z0>Z3>Z3 ?t | RETARGET t=3794>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 290t in 2 spans | turns: 6 dispatch, 43 observe, 0 clock, 0 fail
t=4321-5083 A0.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.1->20.1] | idle 520t in 3 spans (long: t=4777-5083) | turns: 5 dispatch, 51 observe, 0 clock, 0 fail
t=5084-5553 A0.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 221t in 2 spans | turns: 4 dispatch, 32 observe, 0 clock, 0 fail
t=0-5553 A0 SUMMARY cycles=7 slots/trip={1: 7} lane_mix={'thermal': 5, 'biofilter': 1, 'power': 1} mean_cycle=790t idle=3402t (61.3% of survival; threshold 25t of loop 500t) turns={'observe': 262, 'move_to': 15, 'gather': 7, 'process': 7, 'deposit': 6}
t=21-616 A1.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.2->20.2] | idle 358t in 3 spans | turns: 5 dispatch, 33 observe, 0 clock, 0 fail
t=617-2136 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | idle 1233t in 3 spans (long: t=985-1897) | turns: 3 dispatch, 20 observe, 0 clock, 0 fail
t=2137-2602 A1.C3 Z0>Z2 ?t | ABORTED no gather | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.6->17.6] | idle 257t in 3 spans | turns: 4 dispatch, 25 observe, 0 clock, 0 fail
t=2603-3090 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->20.5] | idle 248t in 3 spans | turns: 5 dispatch, 25 observe, 0 clock, 0 fail
t=3091-3759 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.1->20.0] | idle 448t in 4 spans | turns: 5 dispatch, 31 observe, 0 clock, 0 fail
t=3760-4334 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.0->19.9] | idle 296t in 3 spans | turns: 5 dispatch, 36 observe, 0 clock, 0 fail
t=4335-5096 A1.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.0->22.0] | idle 392t in 3 spans (long: t=4642-4930) | turns: 5 dispatch, 59 observe, 0 clock, 0 fail
t=5097-5553 A1.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 186t in 2 spans | turns: 4 dispatch, 28 observe, 0 clock, 0 fail
t=0-5553 A1 SUMMARY cycles=8 slots/trip={0: 1, 1: 7} lane_mix={'thermal': 6, 'biofilter': 1} mean_cycle=691t idle=3418t (61.6% of survival; threshold 25t of loop 500t) turns={'move_to': 16, 'observe': 257, 'gather': 7, 'process': 7, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 67/71 dispatch turns (basis action already ended: 40; arrival bets while basis showed en route: 27; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=20 E.2 conversation_reset (not tied to a compaction row)
t=34 E.3 conversation_reset (not tied to a compaction row)
t=48 E.4 conversation_reset (not tied to a compaction row)
t=63 E.5 conversation_reset (not tied to a compaction row)
t=76 E.6 conversation_reset (not tied to a compaction row)
t=90 E.7 conversation_reset (not tied to a compaction row)
t=102 E.8 conversation_reset (not tied to a compaction row)
t=114 E.9 conversation_reset (not tied to a compaction row)
t=127 E.10 conversation_reset (not tied to a compaction row)
t=138 E.11 conversation_reset (not tied to a compaction row)
t=150 E.12 conversation_reset (not tied to a compaction row)
t=162 E.13 conversation_reset (not tied to a compaction row)
t=174 E.14 conversation_reset (not tied to a compaction row)
t=186 E.15 conversation_reset (not tied to a compaction row)
t=200 E.16 conversation_reset (not tied to a compaction row)
t=213 E.17 conversation_reset (not tied to a compaction row)
t=225 E.18 conversation_reset (not tied to a compaction row)
t=240 E.19 conversation_reset (not tied to a compaction row)
t=252 E.20 conversation_reset (not tied to a compaction row)
t=264 E.21 conversation_reset (not tied to a compaction row)
t=276 E.22 conversation_reset (not tied to a compaction row)
t=290 E.23 conversation_reset (not tied to a compaction row)
t=305 E.24 conversation_reset (not tied to a compaction row)
t=324 E.25 conversation_reset (not tied to a compaction row)
t=339 E.26 conversation_reset (not tied to a compaction row)
t=358 E.27 conversation_reset (not tied to a compaction row)
t=372 E.28 conversation_reset (not tied to a compaction row)
t=385 E.29 conversation_reset (not tied to a compaction row)
t=417 E.30 conversation_reset (not tied to a compaction row)
t=435 E.31 conversation_reset (not tied to a compaction row)
t=460 E.32 conversation_reset (not tied to a compaction row)
t=492 E.33 conversation_reset (not tied to a compaction row)
t=506 E.34 conversation_reset (not tied to a compaction row)
t=534 E.35 conversation_reset (not tied to a compaction row)
t=557 E.36 conversation_reset (not tied to a compaction row)
t=579 E.37 conversation_reset (not tied to a compaction row)
t=595 E.38 conversation_reset (not tied to a compaction row)
t=609 E.39 conversation_reset (not tied to a compaction row)
t=623 E.40 conversation_reset (not tied to a compaction row)
t=635 E.41 conversation_reset (not tied to a compaction row)
t=649 E.42 conversation_reset (not tied to a compaction row)
t=666 E.43 conversation_reset (not tied to a compaction row)
t=681 E.44 conversation_reset (not tied to a compaction row)
t=694 E.45 conversation_reset (not tied to a compaction row)
t=706 E.46 conversation_reset (not tied to a compaction row)
t=722 E.47 conversation_reset (not tied to a compaction row)
t=747 E.48 conversation_reset (not tied to a compaction row)
t=766 E.49 conversation_reset (not tied to a compaction row)
t=785 E.50 conversation_reset (not tied to a compaction row)
t=799 E.51 conversation_reset (not tied to a compaction row)
t=813 E.52 conversation_reset (not tied to a compaction row)
t=834 E.53 conversation_reset (not tied to a compaction row)
t=857 E.54 conversation_reset (not tied to a compaction row)
t=879 E.55 conversation_reset (not tied to a compaction row)
t=944 E.56 conversation_reset (not tied to a compaction row)
t=1128 E.57 conversation_reset (not tied to a compaction row)
t=1622 E.58 request_retries=2 on observe
t=1622 E.59 conversation_reset (not tied to a compaction row)
t=1797 E.60 conversation_reset (not tied to a compaction row)
t=1964 E.61 conversation_reset (not tied to a compaction row)
t=1987 E.62 conversation_reset (not tied to a compaction row)
t=2071 E.63 conversation_reset (not tied to a compaction row)
t=2093 E.64 conversation_reset (not tied to a compaction row)
t=2107 E.65 conversation_reset (not tied to a compaction row)
t=2136 E.66 conversation_reset (not tied to a compaction row)
t=2152 E.67 conversation_reset (not tied to a compaction row)
t=2173 E.68 conversation_reset (not tied to a compaction row)
t=2189 E.69 conversation_reset (not tied to a compaction row)
t=2208 E.70 conversation_reset (not tied to a compaction row)
t=2227 E.71 conversation_reset (not tied to a compaction row)
t=2241 E.72 conversation_reset (not tied to a compaction row)
t=2256 E.73 conversation_reset (not tied to a compaction row)
t=2281 E.74 conversation_reset (not tied to a compaction row)
t=2294 E.75 conversation_reset (not tied to a compaction row)
t=2306 E.76 conversation_reset (not tied to a compaction row)
t=2320 E.77 conversation_reset (not tied to a compaction row)
t=2335 E.78 conversation_reset (not tied to a compaction row)
t=2348 E.79 conversation_reset (not tied to a compaction row)
t=2364 E.80 conversation_reset (not tied to a compaction row)
t=2382 E.81 conversation_reset (not tied to a compaction row)
t=2396 E.82 conversation_reset (not tied to a compaction row)
t=2408 E.83 conversation_reset (not tied to a compaction row)
t=2425 E.84 conversation_reset (not tied to a compaction row)
t=2439 E.85 conversation_reset (not tied to a compaction row)
t=2452 E.86 conversation_reset (not tied to a compaction row)
t=2463 E.87 conversation_reset (not tied to a compaction row)
t=2475 E.88 conversation_reset (not tied to a compaction row)
t=2487 E.89 conversation_reset (not tied to a compaction row)
t=2501 E.90 conversation_reset (not tied to a compaction row)
t=2514 E.91 conversation_reset (not tied to a compaction row)
t=2528 E.92 conversation_reset (not tied to a compaction row)
t=2552 E.93 conversation_reset (not tied to a compaction row)
t=2567 E.94 conversation_reset (not tied to a compaction row)
t=2595 E.95 conversation_reset (not tied to a compaction row)
t=2610 E.96 conversation_reset (not tied to a compaction row)
t=2630 E.97 conversation_reset (not tied to a compaction row)
t=2652 E.98 conversation_reset (not tied to a compaction row)
t=2674 E.99 conversation_reset (not tied to a compaction row)
t=2687 E.100 conversation_reset (not tied to a compaction row)
t=2700 E.101 conversation_reset (not tied to a compaction row)
t=2714 E.102 conversation_reset (not tied to a compaction row)
t=2727 E.103 conversation_reset (not tied to a compaction row)
t=2741 E.104 conversation_reset (not tied to a compaction row)
t=2756 E.105 conversation_reset (not tied to a compaction row)
t=2792 E.106 conversation_reset (not tied to a compaction row)
t=2806 E.107 conversation_reset (not tied to a compaction row)
t=2826 E.108 conversation_reset (not tied to a compaction row)
t=2837 E.109 conversation_reset (not tied to a compaction row)
t=2855 E.110 conversation_reset (not tied to a compaction row)
t=2867 E.111 conversation_reset (not tied to a compaction row)
t=2879 E.112 conversation_reset (not tied to a compaction row)
t=2901 E.113 conversation_reset (not tied to a compaction row)
t=2917 E.114 conversation_reset (not tied to a compaction row)
t=2929 E.115 conversation_reset (not tied to a compaction row)
t=2941 E.116 conversation_reset (not tied to a compaction row)
t=2953 E.117 conversation_reset (not tied to a compaction row)
t=2983 E.118 conversation_reset (not tied to a compaction row)
t=2996 E.119 conversation_reset (not tied to a compaction row)
t=3013 E.120 conversation_reset (not tied to a compaction row)
t=3029 E.121 conversation_reset (not tied to a compaction row)
t=3057 E.122 conversation_reset (not tied to a compaction row)
t=3071 E.123 conversation_reset (not tied to a compaction row)
t=3084 E.124 conversation_reset (not tied to a compaction row)
t=3097 E.125 conversation_reset (not tied to a compaction row)
t=3109 E.126 conversation_reset (not tied to a compaction row)
t=3126 E.127 conversation_reset (not tied to a compaction row)
t=3139 E.128 conversation_reset (not tied to a compaction row)
t=3152 E.129 conversation_reset (not tied to a compaction row)
t=3164 E.130 conversation_reset (not tied to a compaction row)
t=3177 E.131 conversation_reset (not tied to a compaction row)
t=3192 E.132 conversation_reset (not tied to a compaction row)
t=3206 E.133 conversation_reset (not tied to a compaction row)
t=3220 E.134 conversation_reset (not tied to a compaction row)
t=3233 E.135 conversation_reset (not tied to a compaction row)
t=3246 E.136 conversation_reset (not tied to a compaction row)
t=3261 E.137 conversation_reset (not tied to a compaction row)
t=3273 E.138 conversation_reset (not tied to a compaction row)
t=3289 E.139 conversation_reset (not tied to a compaction row)
t=3305 E.140 conversation_reset (not tied to a compaction row)
t=3505 E.141 request_retries=1 on move_to
t=3505 E.142 conversation_reset (not tied to a compaction row)
t=3520 E.143 conversation_reset (not tied to a compaction row)
t=3533 E.144 conversation_reset (not tied to a compaction row)
t=3545 E.145 conversation_reset (not tied to a compaction row)
t=3559 E.146 conversation_reset (not tied to a compaction row)
t=3573 E.147 conversation_reset (not tied to a compaction row)
t=3586 E.148 conversation_reset (not tied to a compaction row)
t=3600 E.149 conversation_reset (not tied to a compaction row)
t=3613 E.150 conversation_reset (not tied to a compaction row)
t=3627 E.151 conversation_reset (not tied to a compaction row)
t=3640 E.152 conversation_reset (not tied to a compaction row)
t=3651 E.153 conversation_reset (not tied to a compaction row)
t=3667 E.154 conversation_reset (not tied to a compaction row)
t=3682 E.155 conversation_reset (not tied to a compaction row)
t=3695 E.156 conversation_reset (not tied to a compaction row)
t=3710 E.157 conversation_reset (not tied to a compaction row)
t=3724 E.158 conversation_reset (not tied to a compaction row)
t=3737 E.159 conversation_reset (not tied to a compaction row)
t=3751 E.160 conversation_reset (not tied to a compaction row)
t=3766 E.161 conversation_reset (not tied to a compaction row)
t=3779 E.162 conversation_reset (not tied to a compaction row)
t=3793 E.163 conversation_reset (not tied to a compaction row)
t=3793 E.164 INTERRUPT A0 move_to retargeted while moving (est arrival t=3894)
t=3807 E.165 conversation_reset (not tied to a compaction row)
t=3820 E.166 conversation_reset (not tied to a compaction row)
t=3840 E.167 conversation_reset (not tied to a compaction row)
t=3853 E.168 conversation_reset (not tied to a compaction row)
t=3867 E.169 conversation_reset (not tied to a compaction row)
t=3879 E.170 conversation_reset (not tied to a compaction row)
t=3891 E.171 conversation_reset (not tied to a compaction row)
t=3904 E.172 conversation_reset (not tied to a compaction row)
t=3916 E.173 conversation_reset (not tied to a compaction row)
t=3929 E.174 conversation_reset (not tied to a compaction row)
t=3942 E.175 conversation_reset (not tied to a compaction row)
t=3956 E.176 conversation_reset (not tied to a compaction row)
t=3968 E.177 conversation_reset (not tied to a compaction row)
t=3982 E.178 conversation_reset (not tied to a compaction row)
t=3994 E.179 conversation_reset (not tied to a compaction row)
t=4007 E.180 conversation_reset (not tied to a compaction row)
t=4020 E.181 conversation_reset (not tied to a compaction row)
t=4032 E.182 conversation_reset (not tied to a compaction row)
t=4045 E.183 conversation_reset (not tied to a compaction row)
t=4060 E.184 conversation_reset (not tied to a compaction row)
t=4066-4309 E.185 integrity 100.0->75.7 over 39 steps (declining)
t=4066 E.186 power OFFLINE (buffer 0.00) | agents: 
t=4072 E.187 conversation_reset (not tied to a compaction row)
t=4084 E.188 conversation_reset (not tied to a compaction row)
t=4097 E.189 conversation_reset (not tied to a compaction row)
t=4108 E.190 conversation_reset (not tied to a compaction row)
t=4120 E.191 conversation_reset (not tied to a compaction row)
t=4134 E.192 conversation_reset (not tied to a compaction row)
t=4146 E.193 conversation_reset (not tied to a compaction row)
t=4161 E.194 conversation_reset (not tied to a compaction row)
t=4174 E.195 conversation_reset (not tied to a compaction row)
t=4187 E.196 conversation_reset (not tied to a compaction row)
t=4201 E.197 conversation_reset (not tied to a compaction row)
t=4215 E.198 conversation_reset (not tied to a compaction row)
t=4228 E.199 conversation_reset (not tied to a compaction row)
t=4241 E.200 conversation_reset (not tied to a compaction row)
t=4253 E.201 conversation_reset (not tied to a compaction row)
t=4265 E.202 conversation_reset (not tied to a compaction row)
t=4278 E.203 conversation_reset (not tied to a compaction row)
t=4291 E.204 conversation_reset (not tied to a compaction row)
t=4302 E.205 conversation_reset (not tied to a compaction row)
t=4309 E.206 power back ONLINE (offline since t=4066)
t=4315 E.207 conversation_reset (not tied to a compaction row)
t=4327 E.208 conversation_reset (not tied to a compaction row)
t=4341 E.209 conversation_reset (not tied to a compaction row)
t=4354 E.210 conversation_reset (not tied to a compaction row)
t=4366 E.211 conversation_reset (not tied to a compaction row)
t=4379 E.212 conversation_reset (not tied to a compaction row)
t=4392 E.213 conversation_reset (not tied to a compaction row)
t=4406 E.214 conversation_reset (not tied to a compaction row)
t=4418 E.215 conversation_reset (not tied to a compaction row)
t=4430 E.216 conversation_reset (not tied to a compaction row)
t=4442 E.217 conversation_reset (not tied to a compaction row)
t=4455 E.218 conversation_reset (not tied to a compaction row)
t=4470 E.219 conversation_reset (not tied to a compaction row)
t=4484 E.220 conversation_reset (not tied to a compaction row)
t=4496 E.221 conversation_reset (not tied to a compaction row)
t=4508 E.222 conversation_reset (not tied to a compaction row)
t=4520 E.223 conversation_reset (not tied to a compaction row)
t=4533 E.224 conversation_reset (not tied to a compaction row)
t=4545 E.225 conversation_reset (not tied to a compaction row)
t=4559 E.226 conversation_reset (not tied to a compaction row)
t=4573 E.227 conversation_reset (not tied to a compaction row)
t=4585 E.228 conversation_reset (not tied to a compaction row)
t=4598 E.229 conversation_reset (not tied to a compaction row)
t=4610 E.230 conversation_reset (not tied to a compaction row)
t=4623 E.231 conversation_reset (not tied to a compaction row)
t=4634 E.232 conversation_reset (not tied to a compaction row)
t=4648 E.233 conversation_reset (not tied to a compaction row)
t=4661 E.234 conversation_reset (not tied to a compaction row)
t=4673 E.235 conversation_reset (not tied to a compaction row)
t=4687 E.236 conversation_reset (not tied to a compaction row)
t=4699 E.237 conversation_reset (not tied to a compaction row)
t=4713 E.238 conversation_reset (not tied to a compaction row)
t=4728 E.239 conversation_reset (not tied to a compaction row)
t=4741 E.240 conversation_reset (not tied to a compaction row)
t=4752 E.241 conversation_reset (not tied to a compaction row)
t=4764 E.242 conversation_reset (not tied to a compaction row)
t=4776 E.243 conversation_reset (not tied to a compaction row)
t=4789 E.244 conversation_reset (not tied to a compaction row)
t=4802-5553 E.245 integrity 75.7->0.0 over 115 steps (declining)
t=4802 E.246 conversation_reset (not tied to a compaction row)
t=4802 E.247 power OFFLINE (buffer 0.00) | agents: 
t=4813 E.248 conversation_reset (not tied to a compaction row)
t=4827 E.249 conversation_reset (not tied to a compaction row)
t=4839 E.250 conversation_reset (not tied to a compaction row)
t=4850 E.251 conversation_reset (not tied to a compaction row)
t=4862 E.252 conversation_reset (not tied to a compaction row)
t=4874 E.253 conversation_reset (not tied to a compaction row)
t=4886 E.254 conversation_reset (not tied to a compaction row)
t=4900 E.255 conversation_reset (not tied to a compaction row)
t=4913 E.256 conversation_reset (not tied to a compaction row)
t=4930 E.257 conversation_reset (not tied to a compaction row)
t=4942 E.258 conversation_reset (not tied to a compaction row)
t=4955 E.259 conversation_reset (not tied to a compaction row)
t=4968 E.260 conversation_reset (not tied to a compaction row)
t=4980 E.261 conversation_reset (not tied to a compaction row)
t=4993 E.262 conversation_reset (not tied to a compaction row)
t=5004 E.263 conversation_reset (not tied to a compaction row)
t=5016 E.264 conversation_reset (not tied to a compaction row)
t=5028 E.265 conversation_reset (not tied to a compaction row)
t=5040 E.266 conversation_reset (not tied to a compaction row)
t=5052 E.267 conversation_reset (not tied to a compaction row)
t=5064 E.268 conversation_reset (not tied to a compaction row)
t=5076 E.269 conversation_reset (not tied to a compaction row)
t=5090 E.270 conversation_reset (not tied to a compaction row)
t=5104 E.271 conversation_reset (not tied to a compaction row)
t=5117 E.272 conversation_reset (not tied to a compaction row)
t=5131 E.273 conversation_reset (not tied to a compaction row)
t=5144 E.274 conversation_reset (not tied to a compaction row)
t=5156 E.275 conversation_reset (not tied to a compaction row)
t=5168 E.276 conversation_reset (not tied to a compaction row)
t=5182 E.277 conversation_reset (not tied to a compaction row)
t=5196 E.278 conversation_reset (not tied to a compaction row)
t=5209 E.279 conversation_reset (not tied to a compaction row)
t=5222 E.280 conversation_reset (not tied to a compaction row)
t=5234 E.281 conversation_reset (not tied to a compaction row)
t=5247 E.282 conversation_reset (not tied to a compaction row)
t=5261 E.283 conversation_reset (not tied to a compaction row)
t=5273 E.284 conversation_reset (not tied to a compaction row)
t=5285 E.285 conversation_reset (not tied to a compaction row)
t=5299 E.286 conversation_reset (not tied to a compaction row)
t=5314 E.287 conversation_reset (not tied to a compaction row)
t=5327 E.288 conversation_reset (not tied to a compaction row)
t=5346 E.289 conversation_reset (not tied to a compaction row)
t=5358 E.290 conversation_reset (not tied to a compaction row)
t=5371 E.291 conversation_reset (not tied to a compaction row)
t=5383 E.292 conversation_reset (not tied to a compaction row)
t=5395 E.293 conversation_reset (not tied to a compaction row)
t=5412 E.294 conversation_reset (not tied to a compaction row)
t=5424 E.295 conversation_reset (not tied to a compaction row)
t=5436 E.296 conversation_reset (not tied to a compaction row)
t=5448 E.297 conversation_reset (not tied to a compaction row)
t=5463 E.298 conversation_reset (not tied to a compaction row)
t=5483 E.299 conversation_reset (not tied to a compaction row)
t=5501 E.300 conversation_reset (not tied to a compaction row)
t=5515 E.301 conversation_reset (not tied to a compaction row)
t=5530 E.302 conversation_reset (not tied to a compaction row)
t=5544 E.303 conversation_reset (not tied to a compaction row)
t=5556 E.304 terminal_state -> terminal_loss
t=5442-5553 TERMINAL SEGMENT (last 15 decision turns):
t=5442 A1 observe() -> ok +6t [T 20.59 P 0.00 B 14.62]
t=5448 A0 observe() -> ok +6t [T 20.57 P 0.00 B 14.61]
t=5455 A1 observe() -> ok +7t [T 20.54 P 0.00 B 14.59]
t=5463 A1 observe() -> ok +8t [T 20.51 P 0.00 B 14.58]
t=5473 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=None) [T 20.47 P 0.00 B 14.56]
t=5483 A0 observe() -> ok +9t [T 20.44 P 0.00 B 14.54]
t=5491 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 20.41 P 0.00 B 14.53]
t=5501 A1 observe() -> ok +9t [T 20.37 P 0.00 B 14.51]
t=5508 A0 observe() -> ok +7t [T 20.35 P 0.00 B 14.50]
t=5515 A1 observe() -> ok +7t [T 20.32 P 0.00 B 14.49]
t=5522 A0 observe() -> ok +7t [T 20.29 P 0.00 B 14.48]
t=5530 A1 observe() -> ok +8t [T 20.26 P 0.00 B 14.46]
t=5537 A0 observe() -> ok +7t [T 20.24 P 0.00 B 14.45]
t=5544 A1 observe() -> ok +7t [T 20.21 P 0.00 B 14.44]
t=5551 A0 observe() -> ok +7t [T 20.18 P 0.00 B 14.43]
t=4930-5553 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4930 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 19.51 P 0.00 B 15.50]
t=5064 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 22.01 P 0.00 B 15.27]
t=5083 A0 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 21.94 P 0.00 B 15.23]
t=5096 A1 move_to(target_zone=2) -> pending +6t STALE(ended,age=None) [T 21.89 P 0.00 B 15.21]
t=5253 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 21.30 P 0.00 B 14.94]
t=5291 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 21.16 P 0.00 B 14.87]
t=5307 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 21.10 P 0.00 B 14.85]
t=5320 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 21.05 P 0.00 B 14.82]
t=5473 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=None) [T 20.47 P 0.00 B 14.56]
t=5491 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 20.41 P 0.00 B 14.53]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=17 observe=100 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:7
t=1800-3600 dispatch=22 observe=153 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:13
t=3600-5400 dispatch=30 observe=247 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:15
t=5400-7200 dispatch=2 observe=19 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:1
t=4341-4514 longest consecutive observe run: 28 turns, 173 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
