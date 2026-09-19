## H. HEADER
t=0-5722 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s1_a1 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=1
t=0-5722 outcome=infrastructure_failure survival=5722/18000 realized_gap=70.47 cv=0.94 turns: decision=575 dispatch=77 dispatch_all=77 observe=496 clock=0 get_rules=1 no_tool=0 fail=2
t=0-5722 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=8.182 censored=None infra_excluded=True
t=0-5722 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-5722 digest_version=1.1 est_tokens=6647 compressed=X step list moved to sidecar warnings=0

## M. BUFFER MILESTONES
t=159 0% T=19.4/100 P=23.7/100 B=19.7/100 I=100.0
t=1799 10% T=16.3/100 P=16.6/100 B=18.9/100 I=100.0
t=3592 20% T=14.5/100 P=5.3/100 B=17.8/100 I=100.0
t=5390 30% T=18.8/100 P=1.7/100 B=14.7/100 I=40.4
t=159 thermal first < 25% of max (19.40/100)
t=159 power first < 25% of max (23.73/100)
t=2662 power first < 10% of max (9.72/100)
t=159 biofilter first < 25% of max (19.73/100)
t=4255-4539 power OFFLINE 284t | at onset: 
t=4918-5224 power OFFLINE 306t | at onset: 
t=5599-5722 power OFFLINE until death/horizon | at onset: 
t=4255 integrity first < 100 (99.70)
t=5720 integrity floor 28.20
t=5722 horizon reached (infrastructure_failure)

## T. TRIP/CYCLE TABLE
t=200-854 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->19.9] | idle 279t in 1 spans (long: t=517-796) | turns: 5 dispatch, 41 observe, 0 clock, 0 fail
t=855-1440 A0.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 17.3->20.2] | idle 295t in 2 spans | turns: 5 dispatch, 38 observe, 0 clock, 0 fail
t=1441-2119 A0.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.4->20.4] | idle 315t in 2 spans (long: t=1768-2053) | turns: 5 dispatch, 43 observe, 0 clock, 0 fail
t=2120-3162 A0.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 6.2->9.1] | idle 803t in 5 spans (long: t=2559-2873) | turns: 5 dispatch, 17 observe, 0 clock, 0 fail
t=3163-3952 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.8->18.8] | idle 434t in 2 spans (long: t=3476-3758) | turns: 5 dispatch, 42 observe, 0 clock, 0 fail
t=3953-4581 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 333t in 3 spans | turns: 5 dispatch, 33 observe, 0 clock, 1 fail
t=4582-5307 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 447t in 4 spans | turns: 5 dispatch, 25 observe, 0 clock, 0 fail
t=5308-5722 A0.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | idle 199t in 2 spans | turns: 4 dispatch, 15 observe, 0 clock, 0 fail
t=0-5722 A0 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'thermal': 3, 'power': 4, 'biofilter': 1} mean_cycle=689t idle=3105t (54.3% of survival; threshold 25t of loop 500t) turns={'observe': 255, 'move_to': 16, 'gather': 8, 'process': 8, 'deposit': 8}
t=228-810 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 18.9->21.8] | idle 302t in 3 spans | turns: 5 dispatch, 33 observe, 0 clock, 0 fail
t=811-1488 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.5->19.5] | idle 309t in 2 spans (long: t=1120-1396) | turns: 5 dispatch, 41 observe, 0 clock, 1 fail
t=1489-2040 A1.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.5->17.5] | idle 317t in 3 spans | turns: 5 dispatch, 31 observe, 0 clock, 0 fail
t=2041-3180 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 13.3->16.2] | idle 821t in 5 spans (long: t=2502-3068) | turns: 5 dispatch, 21 observe, 0 clock, 0 fail
t=3181-3625 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.5->16.5] | idle 195t in 2 spans | turns: 5 dispatch, 23 observe, 0 clock, 0 fail
t=3626-4316 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.0->20.0] | idle 330t in 2 spans (long: t=3937-4222) | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=4317-5361 A1.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.0->19.8] | idle 718t in 4 spans (long: t=4638-4910) | turns: 5 dispatch, 40 observe, 0 clock, 0 fail
t=5362-5722 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | turns: 3 dispatch, 16 observe, 0 clock, 0 fail
t=0-5722 A1 SUMMARY cycles=8 slots/trip={1: 8} lane_mix={'power': 1, 'biofilter': 1, 'thermal': 6} mean_cycle=686t idle=2992t (52.3% of survival; threshold 25t of loop 500t) turns={'observe': 241, 'move_to': 16, 'gather': 8, 'process': 7, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 77/79 dispatch turns (basis action already ended: 46; arrival bets while basis showed en route: 31; failed among stale: 2; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=199 E.2 conversation_reset (not tied to a compaction row)
t=242 E.3 conversation_reset (not tied to a compaction row)
t=264 E.4 conversation_reset (not tied to a compaction row)
t=283 E.5 conversation_reset (not tied to a compaction row)
t=298 E.6 conversation_reset (not tied to a compaction row)
t=311 E.7 conversation_reset (not tied to a compaction row)
t=325 E.8 conversation_reset (not tied to a compaction row)
t=342 E.9 conversation_reset (not tied to a compaction row)
t=354 E.10 conversation_reset (not tied to a compaction row)
t=370 E.11 conversation_reset (not tied to a compaction row)
t=385 E.12 conversation_reset (not tied to a compaction row)
t=399 E.13 conversation_reset (not tied to a compaction row)
t=418 E.14 conversation_reset (not tied to a compaction row)
t=430 E.15 conversation_reset (not tied to a compaction row)
t=446 E.16 conversation_reset (not tied to a compaction row)
t=459 E.17 conversation_reset (not tied to a compaction row)
t=477 E.18 conversation_reset (not tied to a compaction row)
t=492 E.19 conversation_reset (not tied to a compaction row)
t=510 E.20 conversation_reset (not tied to a compaction row)
t=523 E.21 conversation_reset (not tied to a compaction row)
t=535 E.22 conversation_reset (not tied to a compaction row)
t=549 E.23 conversation_reset (not tied to a compaction row)
t=561 E.24 conversation_reset (not tied to a compaction row)
t=573 E.25 conversation_reset (not tied to a compaction row)
t=586 E.26 conversation_reset (not tied to a compaction row)
t=601 E.27 conversation_reset (not tied to a compaction row)
t=613 E.28 conversation_reset (not tied to a compaction row)
t=628 E.29 conversation_reset (not tied to a compaction row)
t=641 E.30 conversation_reset (not tied to a compaction row)
t=654 E.31 conversation_reset (not tied to a compaction row)
t=666 E.32 conversation_reset (not tied to a compaction row)
t=680 E.33 conversation_reset (not tied to a compaction row)
t=692 E.34 conversation_reset (not tied to a compaction row)
t=705 E.35 conversation_reset (not tied to a compaction row)
t=726 E.36 conversation_reset (not tied to a compaction row)
t=739 E.37 conversation_reset (not tied to a compaction row)
t=751 E.38 conversation_reset (not tied to a compaction row)
t=764 E.39 conversation_reset (not tied to a compaction row)
t=777 E.40 conversation_reset (not tied to a compaction row)
t=789 E.41 conversation_reset (not tied to a compaction row)
t=803 E.42 conversation_reset (not tied to a compaction row)
t=818 E.43 conversation_reset (not tied to a compaction row)
t=830 E.44 conversation_reset (not tied to a compaction row)
t=845 E.45 conversation_reset (not tied to a compaction row)
t=863 E.46 conversation_reset (not tied to a compaction row)
t=874 E.47 conversation_reset (not tied to a compaction row)
t=889 E.48 conversation_reset (not tied to a compaction row)
t=900 E.49 conversation_reset (not tied to a compaction row)
t=912 E.50 conversation_reset (not tied to a compaction row)
t=925 E.51 conversation_reset (not tied to a compaction row)
t=942 E.52 conversation_reset (not tied to a compaction row)
t=957 E.53 conversation_reset (not tied to a compaction row)
t=970 E.54 conversation_reset (not tied to a compaction row)
t=982 E.55 conversation_reset (not tied to a compaction row)
t=999 E.56 conversation_reset (not tied to a compaction row)
t=1018 E.57 conversation_reset (not tied to a compaction row)
t=1030 E.58 conversation_reset (not tied to a compaction row)
t=1043 E.59 conversation_reset (not tied to a compaction row)
t=1058 E.60 conversation_reset (not tied to a compaction row)
t=1072 E.61 conversation_reset (not tied to a compaction row)
t=1084 E.62 conversation_reset (not tied to a compaction row)
t=1100 E.63 conversation_reset (not tied to a compaction row)
t=1113 E.64 conversation_reset (not tied to a compaction row)
t=1126 E.65 conversation_reset (not tied to a compaction row)
t=1144 E.66 conversation_reset (not tied to a compaction row)
t=1157 E.67 conversation_reset (not tied to a compaction row)
t=1170 E.68 conversation_reset (not tied to a compaction row)
t=1187 E.69 conversation_reset (not tied to a compaction row)
t=1201 E.70 conversation_reset (not tied to a compaction row)
t=1212 E.71 conversation_reset (not tied to a compaction row)
t=1225 E.72 conversation_reset (not tied to a compaction row)
t=1238 E.73 conversation_reset (not tied to a compaction row)
t=1251 E.74 conversation_reset (not tied to a compaction row)
t=1264 E.75 conversation_reset (not tied to a compaction row)
t=1277 E.76 conversation_reset (not tied to a compaction row)
t=1295 E.77 conversation_reset (not tied to a compaction row)
t=1307 E.78 conversation_reset (not tied to a compaction row)
t=1326 E.79 conversation_reset (not tied to a compaction row)
t=1339 E.80 conversation_reset (not tied to a compaction row)
t=1352 E.81 conversation_reset (not tied to a compaction row)
t=1365 E.82 conversation_reset (not tied to a compaction row)
t=1377 E.83 conversation_reset (not tied to a compaction row)
t=1390 E.84 conversation_reset (not tied to a compaction row)
t=1396 E.85 A1 deposit(target=0,slot=0) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed move in flight, ended ~t=1120
t=1408 E.86 conversation_reset (not tied to a compaction row)
t=1421 E.87 conversation_reset (not tied to a compaction row)
t=1433 E.88 conversation_reset (not tied to a compaction row)
t=1448 E.89 conversation_reset (not tied to a compaction row)
t=1461 E.90 conversation_reset (not tied to a compaction row)
t=1476 E.91 conversation_reset (not tied to a compaction row)
t=1495 E.92 conversation_reset (not tied to a compaction row)
t=1513 E.93 conversation_reset (not tied to a compaction row)
t=1525 E.94 conversation_reset (not tied to a compaction row)
t=1540 E.95 conversation_reset (not tied to a compaction row)
t=1552 E.96 conversation_reset (not tied to a compaction row)
t=1565 E.97 conversation_reset (not tied to a compaction row)
t=1579 E.98 conversation_reset (not tied to a compaction row)
t=1592 E.99 conversation_reset (not tied to a compaction row)
t=1607 E.100 conversation_reset (not tied to a compaction row)
t=1624 E.101 conversation_reset (not tied to a compaction row)
t=1635 E.102 conversation_reset (not tied to a compaction row)
t=1652 E.103 conversation_reset (not tied to a compaction row)
t=1666 E.104 conversation_reset (not tied to a compaction row)
t=1679 E.105 conversation_reset (not tied to a compaction row)
t=1728 E.106 conversation_reset (not tied to a compaction row)
t=1747 E.107 conversation_reset (not tied to a compaction row)
t=1761 E.108 conversation_reset (not tied to a compaction row)
t=1774 E.109 conversation_reset (not tied to a compaction row)
t=1786 E.110 conversation_reset (not tied to a compaction row)
t=1799 E.111 conversation_reset (not tied to a compaction row)
t=1811 E.112 conversation_reset (not tied to a compaction row)
t=1824 E.113 conversation_reset (not tied to a compaction row)
t=1837 E.114 conversation_reset (not tied to a compaction row)
t=1852 E.115 conversation_reset (not tied to a compaction row)
t=1866 E.116 conversation_reset (not tied to a compaction row)
t=1880 E.117 conversation_reset (not tied to a compaction row)
t=1893 E.118 conversation_reset (not tied to a compaction row)
t=1912 E.119 conversation_reset (not tied to a compaction row)
t=1923 E.120 conversation_reset (not tied to a compaction row)
t=1936 E.121 conversation_reset (not tied to a compaction row)
t=1951 E.122 conversation_reset (not tied to a compaction row)
t=1965 E.123 conversation_reset (not tied to a compaction row)
t=1980 E.124 conversation_reset (not tied to a compaction row)
t=1992 E.125 conversation_reset (not tied to a compaction row)
t=2006 E.126 conversation_reset (not tied to a compaction row)
t=2019 E.127 conversation_reset (not tied to a compaction row)
t=2032 E.128 conversation_reset (not tied to a compaction row)
t=2047 E.129 conversation_reset (not tied to a compaction row)
t=2061 E.130 conversation_reset (not tied to a compaction row)
t=2074 E.131 conversation_reset (not tied to a compaction row)
t=2087 E.132 conversation_reset (not tied to a compaction row)
t=2099 E.133 conversation_reset (not tied to a compaction row)
t=2112 E.134 conversation_reset (not tied to a compaction row)
t=2127 E.135 conversation_reset (not tied to a compaction row)
t=2147 E.136 conversation_reset (not tied to a compaction row)
t=2162 E.137 conversation_reset (not tied to a compaction row)
t=2179 E.138 conversation_reset (not tied to a compaction row)
t=2196 E.139 conversation_reset (not tied to a compaction row)
t=2226 E.140 conversation_reset (not tied to a compaction row)
t=2247 E.141 conversation_reset (not tied to a compaction row)
t=2264 E.142 conversation_reset (not tied to a compaction row)
t=2319 E.143 conversation_reset (not tied to a compaction row)
t=2350 E.144 conversation_reset (not tied to a compaction row)
t=2405 E.145 conversation_reset (not tied to a compaction row)
t=2459 E.146 conversation_reset (not tied to a compaction row)
t=2532 E.147 conversation_reset (not tied to a compaction row)
t=2570 E.148 conversation_reset (not tied to a compaction row)
t=2687 E.149 conversation_reset (not tied to a compaction row)
t=2763 E.150 conversation_reset (not tied to a compaction row)
t=2873 E.151 conversation_reset (not tied to a compaction row)
t=3068 E.152 conversation_reset (not tied to a compaction row)
t=3112 E.153 conversation_reset (not tied to a compaction row)
t=3135 E.154 conversation_reset (not tied to a compaction row)
t=3154 E.155 conversation_reset (not tied to a compaction row)
t=3171 E.156 conversation_reset (not tied to a compaction row)
t=3188 E.157 conversation_reset (not tied to a compaction row)
t=3204 E.158 conversation_reset (not tied to a compaction row)
t=3220 E.159 conversation_reset (not tied to a compaction row)
t=3235 E.160 conversation_reset (not tied to a compaction row)
t=3252 E.161 conversation_reset (not tied to a compaction row)
t=3268 E.162 conversation_reset (not tied to a compaction row)
t=3287 E.163 conversation_reset (not tied to a compaction row)
t=3302 E.164 conversation_reset (not tied to a compaction row)
t=3319 E.165 conversation_reset (not tied to a compaction row)
t=3336 E.166 conversation_reset (not tied to a compaction row)
t=3352 E.167 conversation_reset (not tied to a compaction row)
t=3367 E.168 conversation_reset (not tied to a compaction row)
t=3384 E.169 conversation_reset (not tied to a compaction row)
t=3399 E.170 conversation_reset (not tied to a compaction row)
t=3415 E.171 conversation_reset (not tied to a compaction row)
t=3432 E.172 conversation_reset (not tied to a compaction row)
t=3447 E.173 conversation_reset (not tied to a compaction row)
t=3467 E.174 conversation_reset (not tied to a compaction row)
t=3485 E.175 conversation_reset (not tied to a compaction row)
t=3504 E.176 conversation_reset (not tied to a compaction row)
t=3520 E.177 conversation_reset (not tied to a compaction row)
t=3537 E.178 conversation_reset (not tied to a compaction row)
t=3553 E.179 conversation_reset (not tied to a compaction row)
t=3570 E.180 conversation_reset (not tied to a compaction row)
t=3585 E.181 conversation_reset (not tied to a compaction row)
t=3600 E.182 conversation_reset (not tied to a compaction row)
t=3616 E.183 conversation_reset (not tied to a compaction row)
t=3633 E.184 conversation_reset (not tied to a compaction row)
t=3653 E.185 conversation_reset (not tied to a compaction row)
t=3668 E.186 conversation_reset (not tied to a compaction row)
t=3684 E.187 conversation_reset (not tied to a compaction row)
t=3700 E.188 conversation_reset (not tied to a compaction row)
t=3716 E.189 conversation_reset (not tied to a compaction row)
t=3732 E.190 conversation_reset (not tied to a compaction row)
t=3750 E.191 conversation_reset (not tied to a compaction row)
t=3767 E.192 conversation_reset (not tied to a compaction row)
t=3783 E.193 conversation_reset (not tied to a compaction row)
t=3799 E.194 conversation_reset (not tied to a compaction row)
t=3815 E.195 conversation_reset (not tied to a compaction row)
t=3834 E.196 conversation_reset (not tied to a compaction row)
t=3849 E.197 conversation_reset (not tied to a compaction row)
t=3866 E.198 conversation_reset (not tied to a compaction row)
t=3880 E.199 conversation_reset (not tied to a compaction row)
t=3896 E.200 conversation_reset (not tied to a compaction row)
t=3912 E.201 conversation_reset (not tied to a compaction row)
t=3928 E.202 conversation_reset (not tied to a compaction row)
t=3945 E.203 conversation_reset (not tied to a compaction row)
t=3960 E.204 conversation_reset (not tied to a compaction row)
t=3977 E.205 conversation_reset (not tied to a compaction row)
t=3993 E.206 conversation_reset (not tied to a compaction row)
t=4013 E.207 conversation_reset (not tied to a compaction row)
t=4029 E.208 conversation_reset (not tied to a compaction row)
t=4049 E.209 conversation_reset (not tied to a compaction row)
t=4066 E.210 conversation_reset (not tied to a compaction row)
t=4081 E.211 conversation_reset (not tied to a compaction row)
t=4097 E.212 conversation_reset (not tied to a compaction row)
t=4114 E.213 conversation_reset (not tied to a compaction row)
t=4128 E.214 conversation_reset (not tied to a compaction row)
t=4145 E.215 conversation_reset (not tied to a compaction row)
t=4163 E.216 conversation_reset (not tied to a compaction row)
t=4177 E.217 conversation_reset (not tied to a compaction row)
t=4199 E.218 conversation_reset (not tied to a compaction row)
t=4214 E.219 conversation_reset (not tied to a compaction row)
t=4232 E.220 conversation_reset (not tied to a compaction row)
t=4247 E.221 conversation_reset (not tied to a compaction row)
t=4255-4539 E.222 integrity 100.0->71.4 over 36 steps (declining)
t=4255 E.223 power OFFLINE (buffer 0.00) | agents: 
t=4263 E.224 conversation_reset (not tied to a compaction row)
t=4278 E.225 conversation_reset (not tied to a compaction row)
t=4293 E.226 conversation_reset (not tied to a compaction row)
t=4308 E.227 conversation_reset (not tied to a compaction row)
t=4327 E.228 conversation_reset (not tied to a compaction row)
t=4343 E.229 conversation_reset (not tied to a compaction row)
t=4358 E.230 conversation_reset (not tied to a compaction row)
t=4376 E.231 conversation_reset (not tied to a compaction row)
t=4390 E.232 conversation_reset (not tied to a compaction row)
t=4406 E.233 conversation_reset (not tied to a compaction row)
t=4420 E.234 conversation_reset (not tied to a compaction row)
t=4435 E.235 conversation_reset (not tied to a compaction row)
t=4451 E.236 conversation_reset (not tied to a compaction row)
t=4468 E.237 conversation_reset (not tied to a compaction row)
t=4484 E.238 conversation_reset (not tied to a compaction row)
t=4502 E.239 conversation_reset (not tied to a compaction row)
t=4521 E.240 conversation_reset (not tied to a compaction row)
t=4530 E.241 A0 deposit(target=0,slot=0) -> failed_precondition valid=false | at ?; inv []; station 0/2; STALE basis t=None showed process in flight, ended ~t=4458
t=4538 E.242 conversation_reset (not tied to a compaction row)
t=4539 E.243 power back ONLINE (offline since t=4255)
t=4557 E.244 conversation_reset (not tied to a compaction row)
t=4572 E.245 conversation_reset (not tied to a compaction row)
t=4589 E.246 conversation_reset (not tied to a compaction row)
t=4606 E.247 conversation_reset (not tied to a compaction row)
t=4622 E.248 conversation_reset (not tied to a compaction row)
t=4637 E.249 conversation_reset (not tied to a compaction row)
t=4658 E.250 conversation_reset (not tied to a compaction row)
t=4675 E.251 conversation_reset (not tied to a compaction row)
t=4690 E.252 conversation_reset (not tied to a compaction row)
t=4709 E.253 conversation_reset (not tied to a compaction row)
t=4724 E.254 conversation_reset (not tied to a compaction row)
t=4743 E.255 conversation_reset (not tied to a compaction row)
t=4759 E.256 conversation_reset (not tied to a compaction row)
t=4779 E.257 conversation_reset (not tied to a compaction row)
t=4797 E.258 conversation_reset (not tied to a compaction row)
t=4813 E.259 conversation_reset (not tied to a compaction row)
t=4831 E.260 conversation_reset (not tied to a compaction row)
t=4847 E.261 conversation_reset (not tied to a compaction row)
t=4864 E.262 conversation_reset (not tied to a compaction row)
t=4880 E.263 conversation_reset (not tied to a compaction row)
t=4897 E.264 conversation_reset (not tied to a compaction row)
t=4918-5224 E.265 integrity 71.4->40.4 over 17 steps (declining)
t=4918 E.266 conversation_reset (not tied to a compaction row)
t=4918 E.267 power OFFLINE (buffer 0.00) | agents: 
t=4940 E.268 conversation_reset (not tied to a compaction row)
t=4958 E.269 conversation_reset (not tied to a compaction row)
t=4980 E.270 conversation_reset (not tied to a compaction row)
t=4999 E.271 conversation_reset (not tied to a compaction row)
t=5023 E.272 conversation_reset (not tied to a compaction row)
t=5054 E.273 conversation_reset (not tied to a compaction row)
t=5111 E.274 conversation_reset (not tied to a compaction row)
t=5223 E.275 conversation_reset (not tied to a compaction row)
t=5224 E.276 power back ONLINE (offline since t=4918)
t=5285 E.277 conversation_reset (not tied to a compaction row)
t=5348 E.278 conversation_reset (not tied to a compaction row)
t=5375 E.279 conversation_reset (not tied to a compaction row)
t=5416 E.280 conversation_reset (not tied to a compaction row)
t=5447 E.281 conversation_reset (not tied to a compaction row)
t=5466 E.282 conversation_reset (not tied to a compaction row)
t=5483 E.283 conversation_reset (not tied to a compaction row)
t=5503 E.284 conversation_reset (not tied to a compaction row)
t=5521 E.285 conversation_reset (not tied to a compaction row)
t=5537 E.286 conversation_reset (not tied to a compaction row)
t=5554 E.287 conversation_reset (not tied to a compaction row)
t=5572 E.288 conversation_reset (not tied to a compaction row)
t=5591 E.289 conversation_reset (not tied to a compaction row)
t=5599-5720 E.290 integrity 40.4->28.2 over 15 steps (declining)
t=5599 E.291 power OFFLINE (buffer 0.00) | agents: 
t=5609 E.292 conversation_reset (not tied to a compaction row)
t=5630 E.293 conversation_reset (not tied to a compaction row)
t=5646 E.294 conversation_reset (not tied to a compaction row)
t=5662 E.295 conversation_reset (not tied to a compaction row)
t=5678 E.296 conversation_reset (not tied to a compaction row)
t=5696 E.297 conversation_reset (not tied to a compaction row)
t=5713 E.298 conversation_reset (not tied to a compaction row)
t=5722 E.299 provider_request -> infrastructure_error
t=5722 E.300 final_state -> infrastructure_error
t=5646-5722 TERMINAL SEGMENT (last 10 decision turns):
t=5646 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 17.82 P 0.00 B 14.26]
t=5655 A1 observe() -> ok +8t [T 17.79 P 0.00 B 14.25]
t=5662 A0 observe() -> ok +7t [T 17.77 P 0.00 B 14.24]
t=5670 A1 observe() -> ok +8t [T 17.74 P 0.00 B 14.22]
t=5678 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 17.70 P 0.00 B 14.21]
t=5687 A0 observe() -> ok +8t [T 17.67 P 0.00 B 14.19]
t=5696 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=None) [T 17.64 P 0.00 B 14.18]
t=5704 A1 observe() -> ok +7t [T 17.61 P 0.00 B 14.16]
t=5713 A0 observe() -> ok +9t [T 17.58 P 0.00 B 14.15]
t=5720 A1 observe() -> ok +7t [T 17.55 P 0.00 B 14.14]
t=5034-5722 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5034 A0 process(input_slot=0,station=0) -> started +11t STALE(arrival_bet,age=None) [T 17.12 P 0.00 B 15.32]
t=5111 A1 deposit(target=0,slot=1) -> success +35t STALE(ended,age=None) [T 19.83 P 0.00 B 15.19]
t=5223 A0 deposit(target=0,slot=1) -> success +34t STALE(ended,age=None) [T 19.41 P 2.99 B 14.99]
t=5307 A0 move_to(target_zone=2) -> pending +22t STALE(ended,age=None) [T 19.10 P 2.32 B 14.85]
t=5361 A1 move_to(target_zone=1) -> pending +13t STALE(ended,age=None) [T 18.89 P 1.89 B 14.75]
t=5493 A0 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 18.40 P 0.83 B 14.53]
t=5521 A0 move_to(target_zone=0) -> pending +9t STALE(ended,age=None) [T 18.29 P 0.61 B 14.48]
t=5646 A1 gather(resource_type=GeothermalOre) -> started +8t STALE(arrival_bet,age=None) [T 17.82 P 0.00 B 14.26]
t=5678 A1 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 17.70 P 0.00 B 14.21]
t=5696 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=None) [T 17.64 P 0.00 B 14.18]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=27 observe=192 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=21 observe=120 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:11
t=3600-5400 dispatch=26 observe=155 wait_for=0 advance_ticks=0 get_rules=1 no_tool=0 fail=1 | dispatch balance A0:13 A1:12
t=5400-7200 dispatch=5 observe=29 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:3 A1:2
t=523-705 longest consecutive observe run: 29 turns, 182 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
