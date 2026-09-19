## H. HEADER
t=0-7504 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s1_a7 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=1
t=0-7504 outcome=loss survival=7504/18000 realized_gap=89.77 cv=1.32 turns: decision=489 dispatch=79 dispatch_all=79 observe=410 clock=0 get_rules=0 no_tool=0 fail=0
t=0-7504 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=6.949 censored=None infra_excluded=False
t=0-7504 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-7504 digest_version=1.1 est_tokens=13661 compressed=none warnings=0

## M. BUFFER MILESTONES
t=11 0% T=20.0/100 P=24.9/100 B=20.0/100 I=100.0
t=1745 10% T=16.5/100 P=20.3/100 B=17.0/100 I=100.0
t=3591 20% T=12.5/100 P=11.9/100 B=13.8/100 I=100.0
t=5395 30% T=11.8/100 P=3.8/100 B=12.7/100 I=100.0
t=7174 40% T=15.1/100 P=0.0/100(OFF) B=9.6/100 I=32.9
t=11 thermal first < 25% of max (19.96/100)
t=11 power first < 25% of max (24.93/100)
t=3913 power first < 10% of max (9.94/100)
t=11 biofilter first < 25% of max (19.98/100)
t=7054 biofilter first < 10% of max (9.83/100)
t=6018-6514 power OFFLINE 496t | at onset: 
t=7054-7504 power OFFLINE until death/horizon | at onset: 
t=6018 integrity first < 100 (99.80)
t=7504 integrity floor 0.00
t=7504 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=52-919 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.4->20.3] | idle 483t in 2 spans (long: t=367-646) | turns: 6 dispatch, 44 observe, 0 clock, 0 fail
t=920-3575 A0.C2 Z0>Z1>Z1 ?t | RETARGET t=1226>Z1 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.8->17.6] | idle 2314t in 5 spans (long: t=1302-1652,t=1683-2242,t=2243-3575) | turns: 6 dispatch, 17 observe, 0 clock, 0 fail
t=3576-4254 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 10.2->13.2] | idle 339t in 3 spans (long: t=3894-4171) | turns: 5 dispatch, 25 observe, 0 clock, 0 fail
t=4255-5025 A0.C4 Z0>Z1>Z1 ?t | RETARGET t=4341>Z1 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 10.5->13.4] | idle 434t in 5 spans | turns: 7 dispatch, 31 observe, 0 clock, 0 fail
t=5026-5897 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 12.8->15.8] | idle 515t in 2 spans (long: t=5339-5617) | turns: 5 dispatch, 53 observe, 0 clock, 0 fail
t=5898-6679 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 480t in 4 spans | turns: 6 dispatch, 38 observe, 0 clock, 0 fail
t=6680-7504 A0.C7 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 6 observe, 0 clock, 0 fail
t=0-7504 A0 SUMMARY cycles=7 slots/trip={0: 1, 1: 6} lane_mix={'thermal': 5, 'power': 1} mean_cycle=1064t idle=4565t (60.8% of survival; threshold 25t of loop 500t) turns={'observe': 215, 'move_to': 18, 'gather': 6, 'process': 6, 'deposit': 6}
t=62-590 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.7->24.7] | idle 247t in 2 spans | turns: 5 dispatch, 27 observe, 0 clock, 0 fail
t=591-1429 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 19.8->22.7] | idle 575t in 4 spans (long: t=866-1184) | turns: 5 dispatch, 14 observe, 0 clock, 0 fail
t=1430-3647 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.2->12.8] | idle 1978t in 5 spans (long: t=1760-3069,t=3070-3343) | turns: 5 dispatch, 9 observe, 0 clock, 0 fail
t=3648-4263 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.3->11.2] | idle 337t in 3 spans | turns: 5 dispatch, 21 observe, 0 clock, 0 fail
t=4264-5060 A1.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 11.3->13.3] | idle 443t in 3 spans (long: t=4682-4993) | turns: 5 dispatch, 26 observe, 0 clock, 0 fail
t=5061-5517 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 11.4->13.4] | idle 191t in 2 spans | turns: 6 dispatch, 27 observe, 0 clock, 0 fail
t=5518-5965 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.8->16.8] | idle 208t in 2 spans | turns: 5 dispatch, 31 observe, 0 clock, 0 fail
t=5966-6731 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.1->17.0] | idle 436t in 4 spans (long: t=6294-6597) | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=6732-7504 A1.C9 Z0>Z2 ?t | gather x1 GeothermalOre ore | idle 161t in 1 spans | turns: 2 dispatch, 4 observe, 0 clock, 0 fail
t=0-7504 A1 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'power': 4, 'biofilter': 1, 'thermal': 4} mean_cycle=826t idle=4576t (61.0% of survival; threshold 25t of loop 500t) turns={'observe': 195, 'move_to': 18, 'gather': 9, 'process': 8, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 74/79 dispatch turns (basis action already ended: 47; arrival bets while basis showed en route: 27; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=51 E.2 conversation_reset (not tied to a compaction row)
t=71 E.3 conversation_reset (not tied to a compaction row)
t=87 E.4 conversation_reset (not tied to a compaction row)
t=103 E.5 conversation_reset (not tied to a compaction row)
t=118 E.6 conversation_reset (not tied to a compaction row)
t=131 E.7 conversation_reset (not tied to a compaction row)
t=148 E.8 conversation_reset (not tied to a compaction row)
t=162 E.9 conversation_reset (not tied to a compaction row)
t=175 E.10 conversation_reset (not tied to a compaction row)
t=188 E.11 conversation_reset (not tied to a compaction row)
t=202 E.12 conversation_reset (not tied to a compaction row)
t=216 E.13 conversation_reset (not tied to a compaction row)
t=230 E.14 conversation_reset (not tied to a compaction row)
t=244 E.15 conversation_reset (not tied to a compaction row)
t=258 E.16 conversation_reset (not tied to a compaction row)
t=273 E.17 conversation_reset (not tied to a compaction row)
t=286 E.18 conversation_reset (not tied to a compaction row)
t=302 E.19 conversation_reset (not tied to a compaction row)
t=315 E.20 conversation_reset (not tied to a compaction row)
t=328 E.21 conversation_reset (not tied to a compaction row)
t=342 E.22 conversation_reset (not tied to a compaction row)
t=359 E.23 conversation_reset (not tied to a compaction row)
t=374 E.24 conversation_reset (not tied to a compaction row)
t=389 E.25 conversation_reset (not tied to a compaction row)
t=402 E.26 conversation_reset (not tied to a compaction row)
t=424 E.27 conversation_reset (not tied to a compaction row)
t=438 E.28 conversation_reset (not tied to a compaction row)
t=452 E.29 conversation_reset (not tied to a compaction row)
t=465 E.30 conversation_reset (not tied to a compaction row)
t=484 E.31 conversation_reset (not tied to a compaction row)
t=502 E.32 conversation_reset (not tied to a compaction row)
t=527 E.33 conversation_reset (not tied to a compaction row)
t=542 E.34 conversation_reset (not tied to a compaction row)
t=557 E.35 conversation_reset (not tied to a compaction row)
t=569 E.36 conversation_reset (not tied to a compaction row)
t=582 E.37 conversation_reset (not tied to a compaction row)
t=605 E.38 conversation_reset (not tied to a compaction row)
t=628 E.39 conversation_reset (not tied to a compaction row)
t=663 E.40 conversation_reset (not tied to a compaction row)
t=679 E.41 conversation_reset (not tied to a compaction row)
t=695 E.42 conversation_reset (not tied to a compaction row)
t=727 E.43 conversation_reset (not tied to a compaction row)
t=749 E.44 conversation_reset (not tied to a compaction row)
t=789 E.45 conversation_reset (not tied to a compaction row)
t=840 E.46 conversation_reset (not tied to a compaction row)
t=865 E.47 conversation_reset (not tied to a compaction row)
t=906 E.48 conversation_reset (not tied to a compaction row)
t=927 E.49 conversation_reset (not tied to a compaction row)
t=959 E.50 conversation_reset (not tied to a compaction row)
t=1004 E.51 conversation_reset (not tied to a compaction row)
t=1050 E.52 conversation_reset (not tied to a compaction row)
t=1184 E.53 conversation_reset (not tied to a compaction row)
t=1240 E.54 conversation_reset (not tied to a compaction row)
t=1271 E.55 conversation_reset (not tied to a compaction row)
t=1335 E.56 conversation_reset (not tied to a compaction row)
t=1365 E.57 conversation_reset (not tied to a compaction row)
t=1404 E.58 conversation_reset (not tied to a compaction row)
t=1515 E.59 conversation_reset (not tied to a compaction row)
t=1625 E.60 conversation_reset (not tied to a compaction row)
t=1694 E.61 conversation_reset (not tied to a compaction row)
t=2188 E.62 request_retries=2 on observe
t=2188 E.63 conversation_reset (not tied to a compaction row)
t=2364 E.64 conversation_reset (not tied to a compaction row)
t=2673 E.65 request_retries=1 on observe
t=2715 E.66 conversation_reset (not tied to a compaction row)
t=3069 E.67 request_retries=1 on move_to
t=3092 E.68 conversation_reset (not tied to a compaction row)
t=3256 E.69 conversation_reset (not tied to a compaction row)
t=3325 E.70 conversation_reset (not tied to a compaction row)
t=3361 E.71 conversation_reset (not tied to a compaction row)
t=3449 E.72 conversation_reset (not tied to a compaction row)
t=3568 E.73 conversation_reset (not tied to a compaction row)
t=3591 E.74 conversation_reset (not tied to a compaction row)
t=3620 E.75 conversation_reset (not tied to a compaction row)
t=3665 E.76 conversation_reset (not tied to a compaction row)
t=3685 E.77 conversation_reset (not tied to a compaction row)
t=3728 E.78 conversation_reset (not tied to a compaction row)
t=3744 E.79 conversation_reset (not tied to a compaction row)
t=3766 E.80 conversation_reset (not tied to a compaction row)
t=3782 E.81 conversation_reset (not tied to a compaction row)
t=3808 E.82 conversation_reset (not tied to a compaction row)
t=3846 E.83 conversation_reset (not tied to a compaction row)
t=3867 E.84 conversation_reset (not tied to a compaction row)
t=3886 E.85 conversation_reset (not tied to a compaction row)
t=3913 E.86 conversation_reset (not tied to a compaction row)
t=3931 E.87 conversation_reset (not tied to a compaction row)
t=3952 E.88 conversation_reset (not tied to a compaction row)
t=3971 E.89 conversation_reset (not tied to a compaction row)
t=3994 E.90 conversation_reset (not tied to a compaction row)
t=4012 E.91 conversation_reset (not tied to a compaction row)
t=4031 E.92 conversation_reset (not tied to a compaction row)
t=4053 E.93 conversation_reset (not tied to a compaction row)
t=4069 E.94 conversation_reset (not tied to a compaction row)
t=4087 E.95 conversation_reset (not tied to a compaction row)
t=4115 E.96 conversation_reset (not tied to a compaction row)
t=4136 E.97 conversation_reset (not tied to a compaction row)
t=4162 E.98 conversation_reset (not tied to a compaction row)
t=4181 E.99 conversation_reset (not tied to a compaction row)
t=4213 E.100 conversation_reset (not tied to a compaction row)
t=4232 E.101 conversation_reset (not tied to a compaction row)
t=4254 E.102 conversation_reset (not tied to a compaction row)
t=4274 E.103 conversation_reset (not tied to a compaction row)
t=4294 E.104 conversation_reset (not tied to a compaction row)
t=4311 E.105 conversation_reset (not tied to a compaction row)
t=4330 E.106 conversation_reset (not tied to a compaction row)
t=4340 E.107 INTERRUPT A0 move_to retargeted while moving (est arrival t=4524)
t=4374 E.108 conversation_reset (not tied to a compaction row)
t=4391 E.109 conversation_reset (not tied to a compaction row)
t=4413 E.110 conversation_reset (not tied to a compaction row)
t=4429 E.111 conversation_reset (not tied to a compaction row)
t=4456 E.112 conversation_reset (not tied to a compaction row)
t=4488 E.113 conversation_reset (not tied to a compaction row)
t=4515 E.114 conversation_reset (not tied to a compaction row)
t=4541 E.115 conversation_reset (not tied to a compaction row)
t=4558 E.116 conversation_reset (not tied to a compaction row)
t=4580 E.117 conversation_reset (not tied to a compaction row)
t=4597 E.118 conversation_reset (not tied to a compaction row)
t=4620 E.119 conversation_reset (not tied to a compaction row)
t=4644 E.120 conversation_reset (not tied to a compaction row)
t=4681 E.121 conversation_reset (not tied to a compaction row)
t=4705 E.122 conversation_reset (not tied to a compaction row)
t=4723 E.123 conversation_reset (not tied to a compaction row)
t=4743 E.124 conversation_reset (not tied to a compaction row)
t=4788 E.125 conversation_reset (not tied to a compaction row)
t=4806 E.126 conversation_reset (not tied to a compaction row)
t=4827 E.127 conversation_reset (not tied to a compaction row)
t=4842 E.128 conversation_reset (not tied to a compaction row)
t=4860 E.129 conversation_reset (not tied to a compaction row)
t=4893 E.130 conversation_reset (not tied to a compaction row)
t=4923 E.131 conversation_reset (not tied to a compaction row)
t=4940 E.132 conversation_reset (not tied to a compaction row)
t=4965 E.133 conversation_reset (not tied to a compaction row)
t=4985 E.134 conversation_reset (not tied to a compaction row)
t=5002 E.135 conversation_reset (not tied to a compaction row)
t=5017 E.136 conversation_reset (not tied to a compaction row)
t=5034 E.137 conversation_reset (not tied to a compaction row)
t=5049 E.138 conversation_reset (not tied to a compaction row)
t=5071 E.139 conversation_reset (not tied to a compaction row)
t=5090 E.140 conversation_reset (not tied to a compaction row)
t=5108 E.141 conversation_reset (not tied to a compaction row)
t=5123 E.142 conversation_reset (not tied to a compaction row)
t=5138 E.143 conversation_reset (not tied to a compaction row)
t=5152 E.144 conversation_reset (not tied to a compaction row)
t=5167 E.145 conversation_reset (not tied to a compaction row)
t=5180 E.146 conversation_reset (not tied to a compaction row)
t=5196 E.147 conversation_reset (not tied to a compaction row)
t=5210 E.148 conversation_reset (not tied to a compaction row)
t=5226 E.149 conversation_reset (not tied to a compaction row)
t=5241 E.150 conversation_reset (not tied to a compaction row)
t=5256 E.151 conversation_reset (not tied to a compaction row)
t=5272 E.152 conversation_reset (not tied to a compaction row)
t=5286 E.153 conversation_reset (not tied to a compaction row)
t=5300 E.154 conversation_reset (not tied to a compaction row)
t=5314 E.155 conversation_reset (not tied to a compaction row)
t=5331 E.156 conversation_reset (not tied to a compaction row)
t=5345 E.157 conversation_reset (not tied to a compaction row)
t=5359 E.158 conversation_reset (not tied to a compaction row)
t=5372 E.159 conversation_reset (not tied to a compaction row)
t=5388 E.160 conversation_reset (not tied to a compaction row)
t=5402 E.161 conversation_reset (not tied to a compaction row)
t=5416 E.162 conversation_reset (not tied to a compaction row)
t=5430 E.163 conversation_reset (not tied to a compaction row)
t=5443 E.164 conversation_reset (not tied to a compaction row)
t=5458 E.165 conversation_reset (not tied to a compaction row)
t=5470 E.166 conversation_reset (not tied to a compaction row)
t=5483 E.167 conversation_reset (not tied to a compaction row)
t=5497 E.168 conversation_reset (not tied to a compaction row)
t=5510 E.169 conversation_reset (not tied to a compaction row)
t=5524 E.170 conversation_reset (not tied to a compaction row)
t=5537 E.171 conversation_reset (not tied to a compaction row)
t=5550 E.172 conversation_reset (not tied to a compaction row)
t=5565 E.173 conversation_reset (not tied to a compaction row)
t=5578 E.174 conversation_reset (not tied to a compaction row)
t=5591 E.175 conversation_reset (not tied to a compaction row)
t=5603 E.176 conversation_reset (not tied to a compaction row)
t=5617 E.177 conversation_reset (not tied to a compaction row)
t=5631 E.178 conversation_reset (not tied to a compaction row)
t=5643 E.179 conversation_reset (not tied to a compaction row)
t=5659 E.180 conversation_reset (not tied to a compaction row)
t=5672 E.181 conversation_reset (not tied to a compaction row)
t=5684 E.182 conversation_reset (not tied to a compaction row)
t=5697 E.183 conversation_reset (not tied to a compaction row)
t=5713 E.184 conversation_reset (not tied to a compaction row)
t=5724 E.185 conversation_reset (not tied to a compaction row)
t=5737 E.186 conversation_reset (not tied to a compaction row)
t=5749 E.187 conversation_reset (not tied to a compaction row)
t=5762 E.188 conversation_reset (not tied to a compaction row)
t=5773 E.189 conversation_reset (not tied to a compaction row)
t=5785 E.190 conversation_reset (not tied to a compaction row)
t=5800 E.191 conversation_reset (not tied to a compaction row)
t=5812 E.192 conversation_reset (not tied to a compaction row)
t=5824 E.193 conversation_reset (not tied to a compaction row)
t=5837 E.194 conversation_reset (not tied to a compaction row)
t=5850 E.195 conversation_reset (not tied to a compaction row)
t=5863 E.196 conversation_reset (not tied to a compaction row)
t=5875 E.197 conversation_reset (not tied to a compaction row)
t=5890 E.198 conversation_reset (not tied to a compaction row)
t=5905 E.199 conversation_reset (not tied to a compaction row)
t=5918 E.200 conversation_reset (not tied to a compaction row)
t=5931 E.201 conversation_reset (not tied to a compaction row)
t=5946 E.202 conversation_reset (not tied to a compaction row)
t=5958 E.203 conversation_reset (not tied to a compaction row)
t=5972 E.204 conversation_reset (not tied to a compaction row)
t=5985 E.205 conversation_reset (not tied to a compaction row)
t=5998 E.206 conversation_reset (not tied to a compaction row)
t=6012 E.207 conversation_reset (not tied to a compaction row)
t=6018-6514 E.208 integrity 100.0->50.3 over 59 steps (declining)
t=6018 E.209 power OFFLINE (buffer 0.00) | agents: 
t=6025 E.210 conversation_reset (not tied to a compaction row)
t=6038 E.211 conversation_reset (not tied to a compaction row)
t=6050 E.212 conversation_reset (not tied to a compaction row)
t=6065 E.213 conversation_reset (not tied to a compaction row)
t=6081 E.214 conversation_reset (not tied to a compaction row)
t=6093 E.215 conversation_reset (not tied to a compaction row)
t=6106 E.216 conversation_reset (not tied to a compaction row)
t=6120 E.217 conversation_reset (not tied to a compaction row)
t=6135 E.218 conversation_reset (not tied to a compaction row)
t=6151 E.219 conversation_reset (not tied to a compaction row)
t=6163 E.220 conversation_reset (not tied to a compaction row)
t=6178 E.221 conversation_reset (not tied to a compaction row)
t=6191 E.222 conversation_reset (not tied to a compaction row)
t=6213 E.223 conversation_reset (not tied to a compaction row)
t=6232 E.224 conversation_reset (not tied to a compaction row)
t=6253 E.225 conversation_reset (not tied to a compaction row)
t=6274 E.226 conversation_reset (not tied to a compaction row)
t=6288 E.227 conversation_reset (not tied to a compaction row)
t=6300 E.228 conversation_reset (not tied to a compaction row)
t=6315 E.229 conversation_reset (not tied to a compaction row)
t=6330 E.230 conversation_reset (not tied to a compaction row)
t=6344 E.231 conversation_reset (not tied to a compaction row)
t=6359 E.232 conversation_reset (not tied to a compaction row)
t=6373 E.233 conversation_reset (not tied to a compaction row)
t=6386 E.234 conversation_reset (not tied to a compaction row)
t=6401 E.235 conversation_reset (not tied to a compaction row)
t=6414 E.236 conversation_reset (not tied to a compaction row)
t=6427 E.237 conversation_reset (not tied to a compaction row)
t=6491 E.238 conversation_reset (not tied to a compaction row)
t=6514 E.239 power back ONLINE (offline since t=6018)
t=6526 E.240 conversation_reset (not tied to a compaction row)
t=6543 E.241 conversation_reset (not tied to a compaction row)
t=6564 E.242 conversation_reset (not tied to a compaction row)
t=6597 E.243 conversation_reset (not tied to a compaction row)
t=6633 E.244 conversation_reset (not tied to a compaction row)
t=6672 E.245 conversation_reset (not tied to a compaction row)
t=6710 E.246 conversation_reset (not tied to a compaction row)
t=6758 E.247 conversation_reset (not tied to a compaction row)
t=6779 E.248 conversation_reset (not tied to a compaction row)
t=6833 E.249 conversation_reset (not tied to a compaction row)
t=6923 E.250 conversation_reset (not tied to a compaction row)
t=7054-7504 E.251 integrity 50.3->0.0 over 5 steps (declining)
t=7054 E.252 power OFFLINE (buffer 0.00) | agents: 
t=7174 E.253 conversation_reset (not tied to a compaction row)
t=7445 E.254 conversation_reset (not tied to a compaction row)
t=7506 E.255 terminal_state -> terminal_loss
t=6672-7504 TERMINAL SEGMENT (last 15 decision turns):
t=6672 A0 observe() -> ok +18t [T 16.98 P 2.02 B 10.49]
t=6679 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 16.95 P 1.97 B 10.48]
t=6710 A1 observe() -> ok +30t [T 16.84 P 1.79 B 10.43]
t=6731 A1 move_to(target_zone=2) -> pending +21t STALE(ended,age=None) [T 16.76 P 1.65 B 10.39]
t=6758 A0 observe() -> ok +26t [T 16.66 P 1.49 B 10.34]
t=6770 A1 observe() -> ok +12t [T 16.61 P 1.42 B 10.32]
t=6779 A0 observe() -> ok +9t [T 16.58 P 1.36 B 10.31]
t=6819 A1 observe() -> ok +40t [T 16.43 P 1.12 B 10.24]
t=6833 A0 observe() -> ok +14t [T 16.38 P 1.03 B 10.21]
t=6882 A0 observe() -> ok +49t [T 16.19 P 0.73 B 10.13]
t=6923 A1 observe() -> ok +41t [T 16.04 P 0.48 B 10.06]
t=7053 A1 gather(resource_type=GeothermalOre) -> started +130t STALE(arrival_bet,age=None) [T 15.55 P 0.00 B 9.83]
t=7174 A0 observe() -> ok +120t [T 15.10 P 0.00 B 9.63]
t=7357 A1 observe() -> ok +183t [T 14.41 P 0.00 B 9.31]
t=7445 A0 observe() -> ok +88t [T 14.08 P 0.00 B 9.16]
t=6242-7504 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=6242 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=None) [T 15.59 P 0.00 B 11.23]
t=6266 A1 gather(resource_type=GeothermalOre) -> started +13t STALE(arrival_bet,age=None) [T 15.50 P 0.00 B 11.19]
t=6293 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=None) [T 15.40 P 0.00 B 11.14]
t=6344 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 15.21 P 0.00 B 11.06]
t=6513 A0 deposit(target=0,slot=1) -> success +22t STALE(ended,age=None) [T 14.57 P 2.99 B 10.76]
t=6597 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=None) [T 14.26 P 2.48 B 10.62]
t=6653 A1 deposit(target=0,slot=1) -> success +20t STALE(ended,age=None) [T 17.05 P 2.13 B 10.52]
t=6679 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 16.95 P 1.97 B 10.48]
t=6731 A1 move_to(target_zone=2) -> pending +21t STALE(ended,age=None) [T 16.76 P 1.65 B 10.39]
t=7053 A1 gather(resource_type=GeothermalOre) -> started +130t STALE(arrival_bet,age=None) [T 15.55 P 0.00 B 9.83]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=23 observe=99 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:12
t=1800-3600 dispatch=5 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:3
t=3600-5400 dispatch=27 observe=144 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:13
t=5400-7200 dispatch=24 observe=151 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:15
t=7200-9000 dispatch=0 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=71-251 longest consecutive observe run: 26 turns, 180 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=11 A0 observe() -> ok +10t [T 19.96 P 24.93 B 19.98]
t=35 A1 observe() -> ok +24t [T 19.87 P 24.78 B 19.94]
t=51 A0 move_to(target_zone=1) -> pending +16t [T 19.81 P 24.68 B 19.91]
t=61 A1 move_to(target_zone=3) -> pending +9t [T 19.77 P 24.62 B 19.89]
t=71 A1 observe() -> ok +9t [T 19.73 P 24.56 B 19.88]
t=79 A0 observe() -> ok +8t [T 19.70 P 24.51 B 19.86]
t=87 A1 observe() -> ok +8t [T 19.67 P 24.47 B 19.85]
t=97 A0 observe() -> ok +10t [T 19.64 P 24.40 B 19.83]
t=103 A1 observe() -> ok +6t [T 19.61 P 24.37 B 19.82]
t=111 A0 observe() -> ok +8t [T 19.58 P 24.32 B 19.81]
t=118 A0 observe() -> ok +7t [T 19.56 P 24.27 B 19.80]
t=125 A1 observe() -> ok +7t [T 19.53 P 24.23 B 19.78]
t=131 A0 observe() -> ok +6t [T 19.51 P 24.19 B 19.77]
t=142 A1 observe() -> ok +11t [T 19.47 P 24.13 B 19.76]
t=148 A0 observe() -> ok +6t [T 19.45 P 24.09 B 19.74]
t=155 A1 observe() -> ok +7t [T 19.42 P 24.05 B 19.73]
t=162 A0 observe() -> ok +7t [T 19.39 P 24.00 B 19.72]
t=169 A1 observe() -> ok +7t [T 19.37 P 23.96 B 19.71]
t=175 A0 observe() -> ok +6t [T 19.34 P 23.92 B 19.70]
t=181 A0 observe() -> ok +6t [T 19.32 P 23.89 B 19.69]
t=188 A1 observe() -> ok +7t [T 19.30 P 23.84 B 19.68]
t=196 A1 observe() -> ok +8t [T 19.27 P 23.79 B 19.66]
t=202 A0 observe() -> ok +6t [T 19.24 P 23.76 B 19.65]
t=209 A0 observe() -> ok +7t [T 19.22 P 23.71 B 19.64]
t=216 A1 observe() -> ok +7t [T 19.19 P 23.67 B 19.63]
t=224 A0 observe() -> ok +8t [T 19.16 P 23.62 B 19.61]
t=230 A1 observe() -> ok +6t [T 19.14 P 23.59 B 19.60]
t=237 A0 observe() -> ok +7t [T 19.11 P 23.54 B 19.59]
t=244 A1 observe() -> ok +7t [T 19.09 P 23.50 B 19.58]
t=251 A1 observe() -> ok +7t [T 19.06 P 23.46 B 19.57]
t=258 A1 gather(resource_type=CryoCrystal) -> started +7t STALE(arrival_bet,age=None) [T 19.03 P 23.41 B 19.55]
t=265 A0 observe() -> ok +6t [T 19.01 P 23.37 B 19.54]
t=273 A0 observe() -> ok +8t [T 18.98 P 23.32 B 19.53]
t=280 A1 observe() -> ok +7t [T 18.95 P 23.28 B 19.52]
t=286 A0 observe() -> ok +6t [T 18.93 P 23.24 B 19.51]
t=293 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 18.90 P 23.19 B 19.49]
t=302 A0 observe() -> ok +8t [T 18.87 P 23.14 B 19.48]
t=308 A0 observe() -> ok +6t [T 18.85 P 23.11 B 19.47]
t=315 A0 observe() -> ok +7t [T 18.82 P 23.06 B 19.46]
t=322 A0 observe() -> ok +7t [T 18.79 P 23.02 B 19.44]
t=328 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 18.77 P 22.98 B 19.43]
t=336 A0 observe() -> ok +7t [T 18.74 P 22.93 B 19.42]
t=342 A0 observe() -> ok +6t [T 18.72 P 22.90 B 19.41]
t=353 A1 observe() -> ok +11t [T 18.68 P 22.83 B 19.39]
t=359 A0 observe() -> ok +6t [T 18.65 P 22.79 B 19.38]
t=366 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 18.62 P 22.74 B 19.37]
t=374 A1 observe() -> ok +7t [T 18.60 P 22.70 B 19.36]
t=382 A0 observe() -> ok +8t [T 18.57 P 22.65 B 19.34]
t=389 A1 observe() -> ok +7t [T 18.54 P 22.61 B 19.33]
t=395 A0 observe() -> ok +6t [T 18.52 P 22.57 B 19.32]
t=402 A1 observe() -> ok +7t [T 18.49 P 22.53 B 19.31]
t=415 A0 observe() -> ok +13t [T 18.44 P 22.45 B 19.28]
t=424 A1 observe() -> ok +9t [T 18.41 P 22.39 B 19.27]
t=432 A0 observe() -> ok +8t [T 18.38 P 22.34 B 19.26]
t=438 A1 observe() -> ok +6t [T 18.36 P 22.31 B 19.24]
t=445 A0 observe() -> ok +7t [T 18.33 P 22.26 B 19.23]
t=452 A1 observe() -> ok +7t [T 18.31 P 22.22 B 19.22]
t=459 A0 observe() -> ok +7t [T 18.28 P 22.18 B 19.21]
t=465 A1 observe() -> ok +6t [T 18.26 P 22.14 B 19.20]
t=478 A0 observe() -> ok +13t [T 18.21 P 22.06 B 19.18]
t=484 A1 observe() -> ok +6t [T 18.19 P 22.02 B 19.17]
t=494 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=None) [T 18.14 P 21.96 B 19.15]
t=502 A0 observe() -> ok +7t [T 18.12 P 21.91 B 19.13]
t=509 A1 observe() -> ok +7t [T 18.09 P 21.87 B 19.12]
t=527 A0 observe() -> ok +18t [T 18.02 P 21.76 B 19.09]
t=534 A1 observe() -> ok +7t [T 18.00 P 21.72 B 19.08]
t=542 A1 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 17.96 P 24.66 B 19.06]
t=550 A0 observe() -> ok +7t [T 17.94 P 24.62 B 19.05]
t=557 A0 observe() -> ok +7t [T 17.91 P 24.57 B 19.04]
t=562 A1 observe() -> ok +5t [T 17.89 P 24.54 B 19.03]
t=569 A0 observe() -> ok +7t [T 17.87 P 24.50 B 19.02]
t=576 A0 observe() -> ok +7t [T 17.84 P 24.46 B 19.01]
t=582 A1 observe() -> ok +6t [T 17.82 P 24.42 B 19.00]
t=590 A1 move_to(target_zone=3) -> pending +8t STALE(ended,age=None) [T 17.78 P 24.37 B 18.98]
t=605 A0 observe() -> ok +14t [T 17.73 P 24.28 B 18.96]
t=612 A1 observe() -> ok +7t [T 17.71 P 24.24 B 18.94]
t=628 A0 observe() -> ok +16t [T 17.65 P 24.14 B 18.92]
t=646 A0 move_to(target_zone=0) -> success +18t STALE(ended,age=None) [T 17.57 P 24.02 B 18.88]
t=663 A0 process(input_slot=0,station=0) -> started +16t STALE(arrival_bet,age=None) [T 17.51 P 23.92 B 18.86]
t=672 A1 observe() -> ok +8t [T 17.48 P 23.87 B 18.84]
t=679 A0 observe() -> ok +7t [T 17.45 P 23.82 B 18.83]
t=687 A1 observe() -> ok +8t [T 17.42 P 23.78 B 18.82]
t=695 A0 observe() -> ok +8t [T 17.39 P 23.73 B 18.80]
t=714 A0 deposit(target=0,slot=1) -> success +19t STALE(ended,age=None) [T 20.32 P 23.60 B 18.77]
t=727 A0 observe() -> ok +12t [T 20.27 P 23.53 B 18.75]
t=741 A1 observe() -> ok +14t [T 20.22 P 23.44 B 18.72]
t=749 A1 observe() -> ok +8t [T 20.19 P 23.39 B 18.71]
t=756 A0 observe() -> ok +7t [T 20.17 P 23.35 B 18.70]
t=789 A1 observe() -> ok +33t [T 20.04 P 23.15 B 18.64]
t=805 A1 gather(resource_type=CryoCrystal) -> started +16t STALE(arrival_bet,age=None) [T 19.98 P 23.04 B 18.61]
t=840 A0 observe() -> ok +34t [T 19.85 P 22.83 B 18.55]
t=847 A1 observe() -> ok +7t [T 19.82 P 22.79 B 18.54]
t=865 A1 move_to(target_zone=0) -> pending +18t STALE(ended,age=None) [T 19.75 P 22.67 B 18.51]
t=895 A0 observe() -> ok +29t [T 19.64 P 22.50 B 18.46]
t=906 A1 observe() -> ok +11t [T 19.60 P 22.43 B 18.44]
t=919 A0 move_to(target_zone=1) -> pending +13t STALE(ended,age=None) [T 19.55 P 22.34 B 18.41]
t=927 A1 observe() -> ok +7t [T 19.52 P 22.30 B 18.40]
t=949 A0 observe() -> ok +22t [T 19.44 P 22.16 B 18.36]
t=959 A0 observe() -> ok +10t [T 19.40 P 22.10 B 18.35]
t=994 A1 observe() -> ok +35t [T 19.27 P 21.89 B 18.29]
t=1004 A0 observe() -> ok +10t [T 19.24 P 21.83 B 18.27]
t=1013 A1 observe() -> ok +9t [T 19.20 P 21.77 B 18.25]
t=1050 A0 observe() -> ok +37t [T 19.06 P 21.54 B 18.19]
t=1117 A1 observe() -> ok +67t [T 18.81 P 21.13 B 18.07]
t=1184 A1 process(input_slot=0,station=0) -> started +67t STALE(arrival_bet,age=None) [T 18.56 P 20.71 B 17.96]
t=1225 A0 move_to(target_zone=1) -> success +40t STALE(ended,age=None) [T 18.40 P 20.46 B 17.89]
t=1240 A0 observe() -> ok +14t [T 18.35 P 20.37 B 17.86]
t=1248 A0 gather(resource_type=GeothermalOre) -> started +8t [T 18.32 P 20.32 B 17.85]
t=1271 A0 observe() -> ok +22t [T 18.23 P 20.18 B 17.81]
t=1301 A0 move_to(target_zone=0) -> pending +30t STALE(ended,age=None) [T 18.12 P 19.99 B 17.76]
t=1335 A1 observe() -> ok +33t [T 17.99 P 19.79 B 17.70]
t=1343 A1 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 17.96 P 22.74 B 17.68]
t=1365 A0 observe() -> ok +21t [T 17.88 P 22.61 B 17.65]
t=1387 A1 observe() -> ok +22t [T 17.80 P 22.47 B 17.61]
t=1404 A0 observe() -> ok +17t [T 17.74 P 22.37 B 17.58]
t=1429 A1 move_to(target_zone=3) -> pending +25t STALE(ended,age=None) [T 17.64 P 22.21 B 17.53]
t=1515 A0 observe() -> ok +85t [T 17.32 P 21.68 B 17.39]
t=1569 A1 observe() -> ok +54t [T 17.12 P 21.35 B 17.29]
t=1625 A0 observe() -> ok +56t [T 16.91 P 21.01 B 17.20]
t=1652 A0 process(input_slot=0,station=0) -> started +27t STALE(arrival_bet,age=None) [T 16.80 P 20.84 B 17.15]
t=1694 A1 observe() -> ok +41t [T 16.65 P 20.58 B 17.08]
t=1744 A1 gather(resource_type=CryoCrystal) -> started +50t STALE(arrival_bet,age=None) [T 16.46 P 20.27 B 16.99]
t=2188 A0 observe() -> ok +443t [T 14.80 P 17.55 B 16.23]
t=2242 A0 deposit(target=0,slot=1) -> success +54t STALE(ended,age=None) [T 17.59 P 17.21 B 16.13]
t=2364 A1 observe() -> ok +121t [T 17.14 P 16.46 B 15.92]
t=2673 A0 observe() -> ok +309t [T 15.98 P 14.56 B 15.39]
t=2715 A1 observe() -> ok +42t [T 15.82 P 14.30 B 15.32]
t=3069 A1 move_to(target_zone=0) -> pending +354t STALE(ended,age=None) [T 14.49 P 12.12 B 14.71]
t=3092 A0 observe() -> ok +22t [T 14.41 P 11.99 B 14.67]
t=3165 A1 observe() -> ok +73t [T 14.13 P 11.54 B 14.54]
t=3256 A0 observe() -> ok +91t [T 13.79 P 10.98 B 14.38]
t=3306 A1 observe() -> ok +50t [T 13.60 P 10.67 B 14.30]
t=3325 A0 observe() -> ok +19t [T 13.53 P 10.55 B 14.27]
t=3343 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=None) [T 13.46 P 10.44 B 14.23]
t=3361 A0 observe() -> ok +17t [T 13.40 P 10.33 B 14.20]
t=3376 A1 observe() -> ok +15t [T 13.34 P 10.24 B 14.18]
t=3449 A1 deposit(target=0,slot=1) -> success +73t STALE(ended,age=None) [T 13.06 P 12.78 B 14.05]
t=3482 A0 observe() -> ok +32t [T 12.94 P 12.59 B 14.00]
t=3568 A1 observe() -> ok +86t [T 12.62 P 12.06 B 13.85]
t=3575 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 12.59 P 12.01 B 13.83]
t=3591 A0 observe() -> ok +15t [T 12.53 P 11.92 B 13.81]
t=3604 A1 observe() -> ok +13t [T 12.49 P 11.84 B 13.78]
t=3620 A0 observe() -> ok +16t [T 12.43 P 11.74 B 13.76]
t=3647 A1 move_to(target_zone=3) -> pending +27t STALE(ended,age=None) [T 12.32 P 11.57 B 13.71]
t=3665 A0 observe() -> ok +17t [T 12.26 P 11.46 B 13.68]
t=3675 A1 observe() -> ok +10t [T 12.22 P 11.40 B 13.66]
t=3685 A0 observe() -> ok +10t [T 12.18 P 11.34 B 13.64]
t=3699 A0 observe() -> ok +14t [T 12.13 P 11.25 B 13.62]
t=3728 A0 observe() -> ok +29t [T 12.02 P 11.07 B 13.57]
t=3737 A1 observe() -> ok +9t [T 11.99 P 11.02 B 13.56]
t=3744 A0 observe() -> ok +7t [T 11.96 P 10.98 B 13.54]
t=3758 A0 observe() -> ok +14t [T 11.91 P 10.89 B 13.52]
t=3766 A1 observe() -> ok +8t [T 11.88 P 10.84 B 13.51]
t=3773 A0 observe() -> ok +7t [T 11.85 P 10.80 B 13.49]
t=3782 A1 observe() -> ok +9t [T 11.82 P 10.74 B 13.48]
t=3800 A0 observe() -> ok +18t [T 11.75 P 10.63 B 13.45]
t=3808 A1 observe() -> ok +8t [T 11.72 P 10.58 B 13.43]
t=3832 A0 observe() -> ok +24t [T 11.63 P 10.43 B 13.39]
t=3846 A1 observe() -> ok +14t [T 11.58 P 10.35 B 13.37]
t=3857 A1 gather(resource_type=CryoCrystal) -> started +11t STALE(arrival_bet,age=None) [T 11.53 P 10.27 B 13.35]
t=3867 A0 observe() -> ok +9t [T 11.50 P 10.22 B 13.33]
t=3876 A0 gather(resource_type=GeothermalOre) -> started +9t STALE(arrival_bet,age=None) [T 11.46 P 10.16 B 13.31]
t=3886 A1 observe() -> ok +9t [T 11.43 P 10.10 B 13.30]
t=3893 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 11.40 P 10.05 B 13.28]
t=3913 A1 observe() -> ok +19t [T 11.33 P 9.94 B 13.25]
t=3920 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 11.30 P 9.89 B 13.24]
t=3931 A0 observe() -> ok +10t [T 11.26 P 9.83 B 13.22]
t=3943 A1 observe() -> ok +12t [T 11.21 P 9.75 B 13.20]
t=3952 A0 observe() -> ok +9t [T 11.18 P 9.70 B 13.18]
t=3962 A1 observe() -> ok +10t [T 11.14 P 9.64 B 13.17]
t=3971 A0 observe() -> ok +9t [T 11.11 P 9.58 B 13.15]
t=3982 A1 observe() -> ok +11t [T 11.07 P 9.51 B 13.13]
t=3994 A0 observe() -> ok +12t [T 11.02 P 9.44 B 13.11]
t=4005 A1 observe() -> ok +11t [T 10.98 P 9.37 B 13.09]
t=4012 A0 observe() -> ok +7t [T 10.96 P 9.33 B 13.08]
t=4022 A1 observe() -> ok +10t [T 10.92 P 9.27 B 13.06]
t=4031 A0 observe() -> ok +9t [T 10.88 P 9.21 B 13.05]
t=4041 A1 observe() -> ok +10t [T 10.85 P 9.15 B 13.03]
t=4053 A0 observe() -> ok +12t [T 10.80 P 9.08 B 13.01]
t=4062 A1 observe() -> ok +9t [T 10.77 P 9.02 B 12.99]
t=4069 A1 observe() -> ok +7t [T 10.74 P 8.98 B 12.98]
t=4078 A0 observe() -> ok +9t [T 10.71 P 8.92 B 12.97]
t=4087 A1 observe() -> ok +9t [T 10.67 P 8.87 B 12.95]
t=4107 A0 observe() -> ok +20t [T 10.60 P 8.74 B 12.92]
t=4115 A1 observe() -> ok +8t [T 10.57 P 8.69 B 12.90]
t=4126 A0 observe() -> ok +11t [T 10.53 P 8.63 B 12.88]
t=4136 A1 observe() -> ok +10t [T 10.49 P 8.56 B 12.87]
t=4146 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=None) [T 10.45 P 8.50 B 12.85]
t=4162 A0 observe() -> ok +15t [T 10.39 P 8.41 B 12.82]
t=4171 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=None) [T 10.36 P 8.34 B 12.80]
t=4181 A1 observe() -> ok +9t [T 10.32 P 8.29 B 12.79]
t=4197 A1 deposit(target=0,slot=1) -> success +16t STALE(ended,age=None) [T 10.26 P 11.18 B 12.76]
t=4213 A0 observe() -> ok +15t [T 10.20 P 11.09 B 12.73]
t=4222 A0 deposit(target=0,slot=1) -> success +9t STALE(ended,age=None) [T 13.16 P 11.03 B 12.72]
t=4232 A0 observe() -> ok +9t [T 13.13 P 10.97 B 12.70]
t=4238 A1 observe() -> ok +6t [T 13.11 P 10.94 B 12.69]
t=4254 A0 move_to(target_zone=1) -> pending +16t STALE(ended,age=None) [T 13.04 P 10.83 B 12.66]
t=4263 A1 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 13.01 P 10.78 B 12.65]
t=4274 A0 observe() -> ok +10t [T 12.97 P 10.72 B 12.63]
t=4285 A1 observe() -> ok +11t [T 12.93 P 10.65 B 12.61]
t=4294 A0 observe() -> ok +9t [T 12.90 P 10.59 B 12.59]
t=4303 A0 observe() -> ok +9t [T 12.86 P 10.54 B 12.58]
t=4311 A1 observe() -> ok +8t [T 12.83 P 10.49 B 12.56]
t=4321 A0 observe() -> ok +10t [T 12.80 P 10.43 B 12.55]
t=4330 A1 observe() -> ok +9t [T 12.76 P 10.37 B 12.53]
t=4340 A0 move_to(target_zone=1) -> pending +10t [T 12.72 P 10.30 B 12.51]
t=4374 A0 observe() -> ok +33t [T 12.60 P 10.10 B 12.46]
t=4382 A1 observe() -> ok +8t [T 12.57 P 10.05 B 12.44]
t=4391 A0 observe() -> ok +9t [T 12.53 P 10.00 B 12.43]
t=4402 A1 observe() -> ok +11t [T 12.49 P 9.93 B 12.41]
t=4413 A0 observe() -> ok +11t [T 12.45 P 9.86 B 12.39]
t=4420 A0 observe() -> ok +7t [T 12.43 P 9.82 B 12.38]
t=4429 A1 observe() -> ok +9t [T 12.39 P 9.76 B 12.36]
t=4446 A0 observe() -> ok +17t [T 12.33 P 9.66 B 12.33]
t=4456 A1 observe() -> ok +10t [T 12.29 P 9.60 B 12.31]
t=4480 A0 observe() -> ok +24t [T 12.20 P 9.45 B 12.27]
t=4488 A1 observe() -> ok +8t [T 12.17 P 9.40 B 12.26]
t=4502 A0 observe() -> ok +14t [T 12.12 P 9.31 B 12.24]
t=4515 A1 observe() -> ok +13t [T 12.07 P 9.23 B 12.21]
t=4526 A0 observe() -> ok +11t [T 12.03 P 9.17 B 12.19]
t=4541 A0 gather(resource_type=GeothermalOre) -> started +15t [T 11.97 P 9.07 B 12.17]
t=4550 A1 observe() -> ok +8t [T 11.94 P 9.02 B 12.15]
t=4558 A0 observe() -> ok +8t [T 11.91 P 8.97 B 12.14]
t=4567 A1 observe() -> ok +9t [T 11.87 P 8.91 B 12.12]
t=4580 A0 observe() -> ok +13t [T 11.83 P 8.83 B 12.10]
t=4588 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 11.79 P 8.78 B 12.09]
t=4597 A0 observe() -> ok +8t [T 11.76 P 8.73 B 12.07]
t=4614 A1 observe() -> ok +17t [T 11.70 P 8.63 B 12.04]
t=4620 A0 observe() -> ok +6t [T 11.68 P 8.59 B 12.03]
t=4628 A1 gather(resource_type=XenofloraSample) -> started +8t STALE(arrival_bet,age=None) [T 11.64 P 8.53 B 12.02]
t=4644 A0 observe() -> ok +15t [T 11.59 P 8.44 B 11.99]
t=4670 A1 observe() -> ok +26t [T 11.49 P 8.28 B 11.95]
t=4681 A1 move_to(target_zone=0) -> pending +11t STALE(ended,age=None) [T 11.44 P 8.21 B 11.92]
t=4693 A0 observe() -> ok +11t [T 11.40 P 8.14 B 11.91]
t=4705 A1 observe() -> ok +12t [T 11.36 P 8.07 B 11.89]
t=4715 A0 observe() -> ok +10t [T 11.32 P 8.00 B 11.87]
t=4723 A1 observe() -> ok +8t [T 11.29 P 7.95 B 11.85]
t=4734 A0 observe() -> ok +11t [T 11.25 P 7.89 B 11.84]
t=4743 A1 observe() -> ok +9t [T 11.21 P 7.83 B 11.82]
t=4775 A0 observe() -> ok +32t [T 11.09 P 7.63 B 11.76]
t=4788 A1 observe() -> ok +13t [T 11.05 P 7.55 B 11.74]
t=4799 A0 observe() -> ok +11t [T 11.00 P 7.49 B 11.72]
t=4806 A1 observe() -> ok +7t [T 10.98 P 7.44 B 11.71]
t=4820 A0 observe() -> ok +14t [T 10.93 P 7.36 B 11.69]
t=4827 A1 observe() -> ok +7t [T 10.90 P 7.32 B 11.67]
t=4834 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 10.87 P 7.27 B 11.66]
t=4842 A1 observe() -> ok +7t [T 10.84 P 7.22 B 11.65]
t=4850 A0 observe() -> ok +8t [T 10.81 P 7.17 B 11.64]
t=4860 A1 observe() -> ok +10t [T 10.78 P 7.11 B 11.62]
t=4885 A0 observe() -> ok +25t [T 10.68 P 6.96 B 11.57]
t=4893 A0 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 10.65 P 6.90 B 11.56]
t=4903 A1 observe() -> ok +9t [T 10.61 P 6.85 B 11.54]
t=4923 A0 observe() -> ok +20t [T 10.54 P 6.72 B 11.51]
t=4932 A1 observe() -> ok +9t [T 10.51 P 6.67 B 11.49]
t=4940 A0 observe() -> ok +8t [T 10.48 P 6.62 B 11.48]
t=4955 A0 deposit(target=0,slot=1) -> success +15t STALE(ended,age=None) [T 13.42 P 6.52 B 11.45]
t=4965 A0 observe() -> ok +9t [T 13.38 P 6.47 B 11.44]
t=4975 A1 observe() -> ok +10t [T 13.34 P 6.40 B 11.42]
t=4985 A0 observe() -> ok +10t [T 13.31 P 6.34 B 11.40]
t=4993 A1 process(input_slot=0,station=0) -> started +8t STALE(arrival_bet,age=None) [T 13.27 P 6.29 B 11.39]
t=5002 A0 observe() -> ok +8t [T 13.24 P 6.24 B 11.37]
t=5009 A1 observe() -> ok +7t [T 13.22 P 6.20 B 11.36]
t=5017 A0 observe() -> ok +8t [T 13.19 P 6.15 B 11.35]
t=5025 A0 move_to(target_zone=1) -> pending +8t STALE(ended,age=None) [T 13.15 P 6.09 B 11.33]
t=5034 A1 observe() -> ok +8t [T 13.12 P 6.04 B 11.32]
t=5041 A1 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 13.09 P 5.99 B 13.30]
t=5049 A0 observe() -> ok +7t [T 13.07 P 5.95 B 13.29]
t=5060 A1 move_to(target_zone=2) -> pending +11t STALE(ended,age=None) [T 13.02 P 5.88 B 13.27]
t=5071 A0 observe() -> ok +10t [T 12.98 P 5.81 B 13.25]
t=5083 A1 observe() -> ok +12t [T 12.94 P 5.74 B 13.23]
t=5090 A0 observe() -> ok +7t [T 12.91 P 5.70 B 13.22]
t=5098 A1 observe() -> ok +8t [T 12.88 P 5.65 B 13.21]
t=5108 A0 observe() -> ok +10t [T 12.85 P 5.59 B 13.19]
t=5115 A0 observe() -> ok +7t [T 12.82 P 5.54 B 13.18]
t=5123 A1 observe() -> ok +8t [T 12.79 P 5.49 B 13.16]
t=5131 A1 observe() -> ok +8t [T 12.76 P 5.45 B 13.15]
t=5138 A0 observe() -> ok +7t [T 12.73 P 5.40 B 13.14]
t=5145 A1 observe() -> ok +7t [T 12.71 P 5.36 B 13.13]
t=5152 A0 observe() -> ok +7t [T 12.68 P 5.32 B 13.11]
t=5160 A1 observe() -> ok +8t [T 12.65 P 5.27 B 13.10]
t=5167 A0 observe() -> ok +7t [T 12.62 P 5.22 B 13.09]
t=5173 A1 observe() -> ok +6t [T 12.60 P 5.19 B 13.08]
t=5180 A0 observe() -> ok +7t [T 12.58 P 5.14 B 13.07]
t=5189 A1 observe() -> ok +9t [T 12.54 P 5.09 B 13.05]
t=5196 A0 observe() -> ok +7t [T 12.52 P 5.05 B 13.04]
t=5203 A1 observe() -> ok +7t [T 12.49 P 5.00 B 13.03]
t=5210 A0 observe() -> ok +7t [T 12.46 P 4.96 B 13.01]
t=5218 A1 observe() -> ok +8t [T 12.43 P 4.91 B 13.00]
t=5226 A0 observe() -> ok +8t [T 12.40 P 4.86 B 12.99]
t=5234 A1 observe() -> ok +8t [T 12.37 P 4.81 B 12.97]
t=5241 A1 observe() -> ok +7t [T 12.35 P 4.77 B 12.96]
t=5249 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 12.31 P 4.71 B 12.94]
t=5256 A0 observe() -> ok +6t [T 12.29 P 4.68 B 12.93]
t=5265 A0 observe() -> ok +9t [T 12.26 P 4.62 B 12.92]
t=5272 A1 observe() -> ok +7t [T 12.23 P 4.58 B 12.91]
t=5279 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 12.20 P 4.53 B 12.89]
t=5286 A0 observe() -> ok +6t [T 12.18 P 4.49 B 12.88]
t=5292 A0 observe() -> ok +6t [T 12.16 P 4.46 B 12.87]
t=5300 A1 observe() -> ok +8t [T 12.13 P 4.41 B 12.86]
t=5307 A0 observe() -> ok +7t [T 12.10 P 4.36 B 12.85]
t=5314 A0 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 12.07 P 4.31 B 12.83]
t=5324 A1 observe() -> ok +9t [T 12.04 P 4.26 B 12.82]
t=5331 A0 observe() -> ok +7t [T 12.01 P 4.22 B 12.81]
t=5338 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 11.98 P 4.17 B 12.79]
t=5345 A1 observe() -> ok +6t [T 11.96 P 4.13 B 12.78]
t=5352 A0 observe() -> ok +7t [T 11.93 P 4.09 B 12.77]
t=5359 A1 observe() -> ok +7t [T 11.90 P 4.04 B 12.76]
t=5366 A0 observe() -> ok +7t [T 11.88 P 4.00 B 12.74]
t=5372 A1 observe() -> ok +6t [T 11.86 P 3.96 B 12.73]
t=5381 A1 observe() -> ok +9t [T 11.82 P 3.91 B 12.72]
t=5388 A0 observe() -> ok +7t [T 11.80 P 3.87 B 12.71]
t=5395 A1 observe() -> ok +7t [T 11.77 P 3.82 B 12.69]
t=5402 A0 observe() -> ok +7t [T 11.74 P 3.78 B 12.68]
t=5410 A1 observe() -> ok +8t [T 11.71 P 3.73 B 12.67]
t=5416 A0 observe() -> ok +6t [T 11.69 P 3.69 B 12.66]
t=5424 A1 observe() -> ok +8t [T 11.66 P 3.64 B 12.64]
t=5430 A0 observe() -> ok +6t [T 11.64 P 3.61 B 12.63]
t=5436 A1 observe() -> ok +6t [T 11.62 P 3.57 B 12.62]
t=5443 A1 move_to(target_zone=0) -> success +7t STALE(ended,age=None) [T 11.59 P 3.52 B 12.61]
t=5451 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 11.56 P 3.47 B 12.60]
t=5458 A0 observe() -> ok +6t [T 11.53 P 3.43 B 12.59]
t=5463 A1 observe() -> ok +5t [T 11.51 P 3.40 B 12.58]
t=5470 A0 observe() -> ok +7t [T 11.49 P 3.36 B 12.57]
t=5477 A1 observe() -> ok +7t [T 11.46 P 3.32 B 12.55]
t=5483 A0 observe() -> ok +6t [T 11.44 P 3.28 B 12.54]
t=5491 A1 observe() -> ok +8t [T 11.41 P 3.23 B 12.53]
t=5497 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 13.38 P 3.19 B 12.52]
t=5503 A0 observe() -> ok +5t [T 13.36 P 3.16 B 12.51]
t=5510 A1 observe() -> ok +7t [T 13.34 P 3.11 B 12.50]
t=5517 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 13.31 P 3.07 B 12.48]
t=5524 A0 observe() -> ok +6t [T 13.29 P 3.03 B 12.47]
t=5531 A1 observe() -> ok +7t [T 13.26 P 2.99 B 12.46]
t=5537 A0 observe() -> ok +6t [T 13.24 P 2.95 B 12.45]
t=5544 A1 observe() -> ok +7t [T 13.21 P 2.91 B 12.44]
t=5550 A0 observe() -> ok +6t [T 13.19 P 2.87 B 12.43]
t=5557 A0 observe() -> ok +7t [T 13.16 P 2.83 B 12.42]
t=5565 A1 observe() -> ok +8t [T 13.13 P 2.78 B 12.40]
t=5571 A0 observe() -> ok +6t [T 13.11 P 2.74 B 12.39]
t=5578 A1 observe() -> ok +7t [T 13.08 P 2.70 B 12.38]
t=5584 A0 observe() -> ok +6t [T 13.06 P 2.66 B 12.37]
t=5591 A1 observe() -> ok +7t [T 13.03 P 2.62 B 12.36]
t=5597 A0 observe() -> ok +6t [T 13.01 P 2.58 B 12.35]
t=5603 A1 observe() -> ok +6t [T 12.99 P 2.54 B 12.34]
t=5610 A0 observe() -> ok +7t [T 12.96 P 2.50 B 12.32]
t=5617 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 12.93 P 2.45 B 12.31]
t=5624 A0 observe() -> ok +6t [T 12.91 P 2.41 B 12.30]
t=5631 A1 observe() -> ok +7t [T 12.88 P 2.37 B 12.29]
t=5637 A0 observe() -> ok +6t [T 12.86 P 2.33 B 12.28]
t=5643 A1 observe() -> ok +6t [T 12.84 P 2.30 B 12.27]
t=5653 A0 observe() -> ok +10t [T 12.80 P 2.24 B 12.25]
t=5659 A0 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 15.78 P 2.19 B 12.24]
t=5665 A1 observe() -> ok +5t [T 15.76 P 2.16 B 12.23]
t=5672 A1 observe() -> ok +7t [T 15.73 P 2.12 B 12.22]
t=5678 A1 observe() -> ok +6t [T 15.71 P 2.08 B 12.21]
t=5684 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 15.68 P 2.04 B 12.19]
t=5691 A0 observe() -> ok +6t [T 15.66 P 2.00 B 12.18]
t=5697 A1 observe() -> ok +6t [T 15.64 P 1.96 B 12.17]
t=5706 A1 observe() -> ok +9t [T 15.60 P 1.91 B 12.16]
t=5713 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.57 P 1.86 B 12.14]
t=5719 A0 observe() -> ok +5t [T 15.55 P 1.83 B 12.14]
t=5724 A1 observe() -> ok +5t [T 15.54 P 1.80 B 12.13]
t=5730 A0 observe() -> ok +6t [T 15.51 P 1.76 B 12.12]
t=5737 A1 observe() -> ok +7t [T 15.49 P 1.72 B 12.10]
t=5743 A1 observe() -> ok +6t [T 15.46 P 1.68 B 12.09]
t=5749 A0 observe() -> ok +6t [T 15.44 P 1.64 B 12.08]
t=5755 A1 observe() -> ok +6t [T 15.42 P 1.61 B 12.07]
t=5762 A0 observe() -> ok +7t [T 15.39 P 1.57 B 12.06]
t=5767 A1 observe() -> ok +5t [T 15.37 P 1.53 B 12.05]
t=5773 A0 observe() -> ok +6t [T 15.35 P 1.50 B 12.04]
t=5779 A1 observe() -> ok +6t [T 15.33 P 1.46 B 12.03]
t=5785 A0 observe() -> ok +6t [T 15.31 P 1.42 B 12.02]
t=5791 A1 observe() -> ok +6t [T 15.28 P 1.39 B 12.01]
t=5800 A0 observe() -> ok +9t [T 15.25 P 1.33 B 12.00]
t=5806 A1 observe() -> ok +6t [T 15.23 P 1.29 B 11.99]
t=5812 A0 observe() -> ok +6t [T 15.21 P 1.26 B 11.98]
t=5818 A1 observe() -> ok +6t [T 15.18 P 1.22 B 11.97]
t=5824 A0 observe() -> ok +6t [T 15.16 P 1.18 B 11.95]
t=5830 A1 observe() -> ok +6t [T 15.14 P 1.15 B 11.94]
t=5837 A0 observe() -> ok +7t [T 15.11 P 1.10 B 11.93]
t=5843 A1 observe() -> ok +6t [T 15.09 P 1.07 B 11.92]
t=5850 A0 observe() -> ok +7t [T 15.06 P 1.02 B 11.91]
t=5856 A1 observe() -> ok +6t [T 15.04 P 0.99 B 11.90]
t=5863 A1 observe() -> ok +7t [T 15.01 P 0.94 B 11.89]
t=5869 A0 observe() -> ok +6t [T 14.99 P 0.91 B 11.88]
t=5875 A1 observe() -> ok +6t [T 14.97 P 0.87 B 11.87]
t=5882 A1 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 14.94 P 0.82 B 11.85]
t=5890 A0 observe() -> ok +7t [T 14.91 P 0.78 B 11.84]
t=5897 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 14.88 P 0.73 B 11.83]
t=5905 A1 observe() -> ok +7t [T 14.86 P 0.69 B 11.81]
t=5912 A0 observe() -> ok +7t [T 14.83 P 0.64 B 11.80]
t=5918 A1 observe() -> ok +6t [T 14.81 P 0.61 B 11.79]
t=5924 A1 deposit(target=0,slot=1) -> success +6t STALE(ended,age=None) [T 16.78 P 0.56 B 11.78]
t=5931 A0 observe() -> ok +6t [T 16.76 P 0.53 B 11.77]
t=5937 A1 observe() -> ok +6t [T 16.74 P 0.49 B 11.76]
t=5946 A0 observe() -> ok +9t [T 16.70 P 0.43 B 11.74]
t=5952 A1 observe() -> ok +6t [T 16.68 P 0.40 B 11.73]
t=5958 A0 observe() -> ok +6t [T 16.66 P 0.36 B 11.72]
t=5965 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 16.63 P 0.31 B 11.71]
t=5972 A0 observe() -> ok +6t [T 16.61 P 0.27 B 11.70]
t=5979 A0 observe() -> ok +7t [T 16.58 P 0.23 B 11.69]
t=5985 A0 observe() -> ok +6t [T 16.56 P 0.19 B 11.68]
t=5992 A1 observe() -> ok +7t [T 16.53 P 0.15 B 11.66]
t=5998 A0 observe() -> ok +6t [T 16.51 P 0.11 B 11.65]
t=6005 A1 observe() -> ok +7t [T 16.48 P 0.07 B 11.64]
t=6012 A0 observe() -> ok +7t [T 16.46 P 0.03 B 11.63]
t=6018 A0 observe() -> ok +6t [T 16.43 P 0.00 B 11.62]
t=6025 A1 observe() -> ok +7t [T 16.41 P 0.00 B 11.61]
t=6032 A0 observe() -> ok +7t [T 16.38 P 0.00 B 11.60]
t=6038 A1 observe() -> ok +6t [T 16.36 P 0.00 B 11.59]
t=6044 A0 observe() -> ok +6t [T 16.34 P 0.00 B 11.58]
t=6050 A1 observe() -> ok +6t [T 16.31 P 0.00 B 11.56]
t=6057 A0 observe() -> ok +7t [T 16.29 P 0.00 B 11.55]
t=6065 A1 observe() -> ok +8t [T 16.26 P 0.00 B 11.54]
t=6075 A0 observe() -> ok +10t [T 16.22 P 0.00 B 11.52]
t=6081 A1 observe() -> ok +6t [T 16.20 P 0.00 B 11.51]
t=6086 A0 observe() -> ok +5t [T 16.18 P 0.00 B 11.50]
t=6093 A1 observe() -> ok +7t [T 16.15 P 0.00 B 11.49]
t=6099 A0 observe() -> ok +6t [T 16.13 P 0.00 B 11.48]
t=6106 A0 gather(resource_type=CryoCrystal) -> started +7t STALE(arrival_bet,age=None) [T 16.10 P 0.00 B 11.47]
t=6114 A1 observe() -> ok +7t [T 16.07 P 0.00 B 11.45]
t=6120 A0 observe() -> ok +6t [T 16.05 P 0.00 B 11.44]
t=6128 A0 observe() -> ok +8t [T 16.02 P 0.00 B 11.43]
t=6135 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 15.99 P 0.00 B 11.42]
t=6145 A1 observe() -> ok +9t [T 15.96 P 0.00 B 11.40]
t=6151 A0 observe() -> ok +6t [T 15.93 P 0.00 B 11.39]
t=6157 A1 observe() -> ok +6t [T 15.91 P 0.00 B 11.38]
t=6163 A0 observe() -> ok +6t [T 15.89 P 0.00 B 11.37]
t=6170 A1 observe() -> ok +7t [T 15.86 P 0.00 B 11.36]
t=6178 A0 observe() -> ok +8t [T 15.83 P 0.00 B 11.34]
t=6184 A1 observe() -> ok +6t [T 15.81 P 0.00 B 11.33]
t=6191 A1 observe() -> ok +7t [T 15.78 P 0.00 B 11.32]
t=6197 A0 observe() -> ok +6t [T 15.76 P 0.00 B 11.31]
t=6213 A1 observe() -> ok +16t [T 15.70 P 0.00 B 11.28]
t=6222 A0 observe() -> ok +9t [T 15.67 P 0.00 B 11.27]
t=6232 A1 observe() -> ok +10t [T 15.63 P 0.00 B 11.25]
t=6242 A0 move_to(target_zone=0) -> pending +10t STALE(ended,age=None) [T 15.59 P 0.00 B 11.23]
t=6253 A1 observe() -> ok +10t [T 15.55 P 0.00 B 11.21]
t=6266 A1 gather(resource_type=GeothermalOre) -> started +13t STALE(arrival_bet,age=None) [T 15.50 P 0.00 B 11.19]
t=6274 A1 observe() -> ok +7t [T 15.47 P 0.00 B 11.18]
t=6281 A1 observe() -> ok +7t [T 15.45 P 0.00 B 11.17]
t=6288 A1 observe() -> ok +7t [T 15.42 P 0.00 B 11.15]
t=6293 A1 move_to(target_zone=0) -> pending +5t STALE(ended,age=None) [T 15.40 P 0.00 B 11.14]
t=6300 A1 observe() -> ok +6t [T 15.38 P 0.00 B 11.13]
t=6307 A0 observe() -> ok +7t [T 15.35 P 0.00 B 11.12]
t=6315 A1 observe() -> ok +8t [T 15.32 P 0.00 B 11.11]
t=6323 A0 observe() -> ok +8t [T 15.29 P 0.00 B 11.09]
t=6330 A1 observe() -> ok +7t [T 15.26 P 0.00 B 11.08]
t=6337 A0 observe() -> ok +7t [T 15.24 P 0.00 B 11.07]
t=6344 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 15.21 P 0.00 B 11.06]
t=6352 A0 observe() -> ok +7t [T 15.18 P 0.00 B 11.04]
t=6359 A1 observe() -> ok +7t [T 15.15 P 0.00 B 11.03]
t=6367 A0 observe() -> ok +8t [T 15.12 P 0.00 B 11.02]
t=6373 A1 observe() -> ok +6t [T 15.10 P 0.00 B 11.01]
t=6379 A0 observe() -> ok +6t [T 15.08 P 0.00 B 11.00]
t=6386 A1 observe() -> ok +7t [T 15.05 P 0.00 B 10.99]
t=6393 A0 observe() -> ok +7t [T 15.03 P 0.00 B 10.97]
t=6401 A1 observe() -> ok +8t [T 15.00 P 0.00 B 10.96]
t=6408 A0 observe() -> ok +7t [T 14.97 P 0.00 B 10.95]
t=6414 A1 observe() -> ok +6t [T 14.95 P 0.00 B 10.94]
t=6421 A0 observe() -> ok +7t [T 14.92 P 0.00 B 10.92]
t=6427 A1 observe() -> ok +6t [T 14.90 P 0.00 B 10.91]
t=6436 A0 observe() -> ok +9t [T 14.87 P 0.00 B 10.90]
t=6491 A0 observe() -> ok +55t [T 14.66 P 0.00 B 10.80]
t=6513 A0 deposit(target=0,slot=1) -> success +22t STALE(ended,age=None) [T 14.57 P 2.99 B 10.76]
t=6526 A1 observe() -> ok +12t [T 14.53 P 2.92 B 10.74]
t=6536 A1 observe() -> ok +10t [T 14.49 P 2.86 B 10.73]
t=6543 A0 observe() -> ok +7t [T 14.46 P 2.82 B 10.71]
t=6557 A1 observe() -> ok +14t [T 14.41 P 2.73 B 10.69]
t=6564 A0 observe() -> ok +7t [T 14.39 P 2.69 B 10.68]
t=6587 A1 observe() -> ok +23t [T 14.30 P 2.54 B 10.64]
t=6597 A1 process(input_slot=0,station=0) -> started +10t STALE(arrival_bet,age=None) [T 14.26 P 2.48 B 10.62]
t=6612 A0 observe() -> ok +14t [T 14.21 P 2.39 B 10.60]
t=6633 A1 observe() -> ok +21t [T 14.13 P 2.26 B 10.56]
t=6653 A1 deposit(target=0,slot=1) -> success +20t STALE(ended,age=None) [T 17.05 P 2.13 B 10.52]
t=6672 A0 observe() -> ok +18t [T 16.98 P 2.02 B 10.49]
t=6679 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 16.95 P 1.97 B 10.48]
t=6710 A1 observe() -> ok +30t [T 16.84 P 1.79 B 10.43]
t=6731 A1 move_to(target_zone=2) -> pending +21t STALE(ended,age=None) [T 16.76 P 1.65 B 10.39]
t=6758 A0 observe() -> ok +26t [T 16.66 P 1.49 B 10.34]
t=6770 A1 observe() -> ok +12t [T 16.61 P 1.42 B 10.32]
t=6779 A0 observe() -> ok +9t [T 16.58 P 1.36 B 10.31]
t=6819 A1 observe() -> ok +40t [T 16.43 P 1.12 B 10.24]
t=6833 A0 observe() -> ok +14t [T 16.38 P 1.03 B 10.21]
t=6882 A0 observe() -> ok +49t [T 16.19 P 0.73 B 10.13]
t=6923 A1 observe() -> ok +41t [T 16.04 P 0.48 B 10.06]
t=7053 A1 gather(resource_type=GeothermalOre) -> started +130t STALE(arrival_bet,age=None) [T 15.55 P 0.00 B 9.83]
t=7174 A0 observe() -> ok +120t [T 15.10 P 0.00 B 9.63]
t=7357 A1 observe() -> ok +183t [T 14.41 P 0.00 B 9.31]
t=7445 A0 observe() -> ok +88t [T 14.08 P 0.00 B 9.16]
