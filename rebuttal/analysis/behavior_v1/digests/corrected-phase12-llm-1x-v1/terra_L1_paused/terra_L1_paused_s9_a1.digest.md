## H. HEADER
t=0-9754 unit_id=corrected-phase12-llm-1x-v1/terra_L1_paused/s9_a1 model=openai.gpt-5.6-terra condition=terra_L1_paused config=level1_1x arm=paused effort=? seed=9
t=0-9754 outcome=loss survival=9754/18000 realized_gap=55.06 cv=1.31 turns: decision=585 dispatch=176 dispatch_all=177 observe=260 clock=148 get_rules=0 no_tool=7 fail=1
t=0-9754 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=8.882 censored=None infra_excluded=False
t=0-9754 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-9754 digest_version=1.1 est_tokens=8340 compressed=X step list moved to sidecar warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1795 10% T=20.3/100 P=16.6/100 B=18.9/100 I=100.0
t=3372 20% T=20.4/100 P=16.0/100 B=18.2/100 I=100.0
t=5273 30% T=21.2/100 P=6.8/100 B=16.9/100 I=100.0
t=7188 40% T=22.0/100 P=3.0/100 B=13.6/100 I=69.3
t=8984 50% T=22.3/100 P=1.1/100 B=12.5/100 I=26.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=4668 power first < 10% of max (8.68/100)
t=1 biofilter first < 25% of max (20.00/100)
t=6525-6546 power OFFLINE 21t | at onset: 
t=7066-7186 power OFFLINE 120t | at onset: 
t=7588-7708 power OFFLINE 120t | at onset: 
t=8106-8226 power OFFLINE 120t | at onset: 
t=8624-8744 power OFFLINE 120t | at onset: 
t=9174-9294 power OFFLINE 120t | at onset: 
t=9692-9754 power OFFLINE until death/horizon | at onset: 
t=6525 integrity first < 100 (97.80)
t=9754 integrity floor 0.00
t=9754 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-371 A0.C1 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.6->20.6] | idle 159t in 1 spans | turns: 5 dispatch, 1 observe, 5 clock, 0 fail
t=372-962 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.4->21.4] | idle 269t in 1 spans (long: t=660-929) | turns: 5 dispatch, 9 observe, 4 clock, 0 fail
t=963-1331 A0.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.0->22.0] | idle 159t in 1 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=1332-1923 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.8->22.8] | idle 269t in 1 spans (long: t=1621-1890) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=1924-2511 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.6->23.6] | idle 269t in 1 spans (long: t=2210-2479) | turns: 5 dispatch, 10 observe, 5 clock, 0 fail
t=2512-2941 A0.C6 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.5->16.5] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=2942-3371 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 13.1->16.0] | idle 190t in 1 spans | turns: 5 dispatch, 10 observe, 5 clock, 0 fail
t=3372-3811 A0.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.7->20.7] | idle 230t in 2 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=3812-4399 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.5->21.5] | idle 269t in 1 spans (long: t=4098-4367) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=4400-4986 A0.C10 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.3->22.3] | idle 269t in 1 spans (long: t=4685-4954) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=4987-5574 A0.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.1->23.1] | idle 269t in 1 spans (long: t=5273-5542) | turns: 5 dispatch, 12 observe, 5 clock, 0 fail
t=5575-5944 A0.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.7->23.7] | idle 160t in 1 spans | turns: 5 dispatch, 3 observe, 6 clock, 0 fail
t=5945-6546 A0.C13 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 342t in 2 spans | turns: 5 dispatch, 5 observe, 7 clock, 0 fail
t=6547-7187 A0.C14 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 370t in 3 spans | turns: 5 dispatch, 7 observe, 6 clock, 0 fail
t=7188-7708 A0.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 250t in 2 spans | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=7709-8226 A0.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=8227-8745 A0.C17 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=8746-9754 A0.C18 Z0>Z1>Z1 ?t | gather x1 GeothermalOre ore | idle 455t in 1 spans (long: t=9031-9486) | turns: 3 dispatch, 22 observe, 4 clock, 1 fail
t=0-9754 A0 SUMMARY cycles=18 slots/trip={1: 18} lane_mix={'thermal': 11, 'power': 7} mean_cycle=541t idle=4615t (47.3% of survival; threshold 25t of loop 500t) turns={'observe': 133, 'move_to': 37, 'advance_ticks': 34, 'gather': 18, 'process': 17, 'wait_for': 52, 'deposit': 17}
t=3-674 A1.C1 Z0>Z3 ?t | gather x2 CryoCrystal node10 cryo/? | >Z0 ?t | process x2 | deposit x2 power [P 19.9->25.6] | idle 368t in 3 spans | turns: 8 dispatch, 8 observe, 3 clock, 0 fail
t=675-1300 A1.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.8->19.8] | idle 269t in 1 spans (long: t=979-1248) | turns: 5 dispatch, 10 observe, 2 clock, 0 fail
t=1301-1922 A1.C3 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 16.4->19.4] | idle 382t in 4 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=1923-2351 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 15.2->18.2] | idle 189t in 1 spans | turns: 5 dispatch, 6 observe, 7 clock, 0 fail
t=2352-3004 A1.C5 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.8->18.8] | idle 335t in 2 spans (long: t=2704-2972) | turns: 5 dispatch, 10 observe, 3 clock, 0 fail
t=3005-3651 A1.C6 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 17.7->19.7] | idle 328t in 2 spans (long: t=3341-3619) | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=3652-4082 A1.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 10.4->13.4] | idle 190t in 1 spans | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=4083-5050 A1.C8 Z0>Z1>Z3>Z3 ?t | RETARGET t=4099>Z3,t=4401>Z3 | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.6->8.6] | idle 521t in 3 spans | turns: 7 dispatch, 11 observe, 4 clock, 0 fail
t=5051-5480 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 5.2->8.2] | idle 190t in 1 spans | turns: 5 dispatch, 5 observe, 3 clock, 0 fail
t=5481-6606 A1.C10 Z0>Z1>Z3>Z3>Z3>Z1 ?t | RETARGET t=5482>Z3,t=5544>Z3,t=5737>Z3,t=5946>Z1 | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.2->24.2] | idle 342t in 2 spans (long: t=6306-6574) | turns: 9 dispatch, 17 observe, 2 clock, 0 fail
t=6607-7218 A1.C11 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 13.6->15.6] | idle 293t in 1 spans (long: t=6893-7186) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=7219-7709 A1.C12 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.5->22.4] | idle 280t in 3 spans | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=7710-8079 A1.C13 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.7->22.7] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 5 clock, 0 fail
t=8080-8776 A1.C14 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.1->23.1] | idle 378t in 2 spans (long: t=8435-8744) | turns: 5 dispatch, 7 observe, 1 clock, 0 fail
t=8777-9294 A1.C15 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 248t in 2 spans | turns: 5 dispatch, 6 observe, 7 clock, 0 fail
t=9295-9754 A1.C16 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | idle 190t in 1 spans | turns: 4 dispatch, 8 observe, 6 clock, 0 fail
t=0-9754 A1 SUMMARY cycles=16 slots/trip={1: 15, 2: 1} lane_mix={'power': 8, '?': 1, 'biofilter': 4, 'thermal': 4} mean_cycle=608t idle=4663t (47.8% of survival; threshold 25t of loop 500t) turns={'observe': 127, 'move_to': 38, 'gather': 17, 'wait_for': 38, 'process': 17, 'deposit': 16, 'advance_ticks': 24}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 169/177 dispatch turns (basis action already ended: 104; arrival bets while basis showed en route: 65; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=163 E.4 conversation_reset (not tied to a compaction row)
t=179 E.5 conversation_reset (not tied to a compaction row)
t=180 E.6 conversation_reset (not tied to a compaction row)
t=340 E.7 conversation_reset (not tied to a compaction row)
t=341 E.8 conversation_reset (not tied to a compaction row)
t=370 E.9 conversation_reset (not tied to a compaction row)
t=372 E.10 conversation_reset (not tied to a compaction row)
t=373 E.11 conversation_reset (not tied to a compaction row)
t=388 E.12 conversation_reset (not tied to a compaction row)
t=579 E.13 conversation_reset (not tied to a compaction row)
t=580 E.14 conversation_reset (not tied to a compaction row)
t=641 E.15 conversation_reset (not tied to a compaction row)
t=642 E.16 conversation_reset (not tied to a compaction row)
t=643 E.17 conversation_reset (not tied to a compaction row)
t=644 E.18 conversation_reset (not tied to a compaction row)
t=659 E.19 conversation_reset (not tied to a compaction row)
t=660 E.20 conversation_reset (not tied to a compaction row)
t=673 E.21 conversation_reset (not tied to a compaction row)
t=674 E.22 no_tool_call x1 (model replied without a tool call; first step 41)
t=674 E.23 conversation_reset (not tied to a compaction row)
t=674 E.24 conversation_reset (not tied to a compaction row)
t=675 E.25 conversation_reset (not tied to a compaction row)
t=929 E.26 conversation_reset (not tied to a compaction row)
t=930 E.27 conversation_reset (not tied to a compaction row)
t=961 E.28 conversation_reset (not tied to a compaction row)
t=962 E.29 conversation_reset (not tied to a compaction row)
t=963 E.30 conversation_reset (not tied to a compaction row)
t=978 E.31 conversation_reset (not tied to a compaction row)
t=1123 E.32 conversation_reset (not tied to a compaction row)
t=1124 E.33 conversation_reset (not tied to a compaction row)
t=1139 E.34 conversation_reset (not tied to a compaction row)
t=1140 E.35 conversation_reset (not tied to a compaction row)
t=1248 E.36 conversation_reset (not tied to a compaction row)
t=1249 E.37 conversation_reset (not tied to a compaction row)
t=1279 E.38 conversation_reset (not tied to a compaction row)
t=1280 E.39 conversation_reset (not tied to a compaction row)
t=1299 E.40 conversation_reset (not tied to a compaction row)
t=1300 E.41 conversation_reset (not tied to a compaction row)
t=1301 E.42 conversation_reset (not tied to a compaction row)
t=1330 E.43 conversation_reset (not tied to a compaction row)
t=1332 E.44 conversation_reset (not tied to a compaction row)
t=1523 E.45 conversation_reset (not tied to a compaction row)
t=1523 E.46 A-1 wait_for() -> invalid_json valid=false
t=1523 E.47 conversation_reset (not tied to a compaction row)
t=1603 E.48 conversation_reset (not tied to a compaction row)
t=1604 E.49 conversation_reset (not tied to a compaction row)
t=1605 E.50 conversation_reset (not tied to a compaction row)
t=1620 E.51 conversation_reset (not tied to a compaction row)
t=1621 E.52 conversation_reset (not tied to a compaction row)
t=1794 E.53 conversation_reset (not tied to a compaction row)
t=1825 E.54 conversation_reset (not tied to a compaction row)
t=1826 E.55 conversation_reset (not tied to a compaction row)
t=1891 E.56 conversation_reset (not tied to a compaction row)
t=1922 E.57 conversation_reset (not tied to a compaction row)
t=1923 E.58 conversation_reset (not tied to a compaction row)
t=1924 E.59 conversation_reset (not tied to a compaction row)
t=2104 E.60 conversation_reset (not tied to a compaction row)
t=2114 E.61 conversation_reset (not tied to a compaction row)
t=2129 E.62 conversation_reset (not tied to a compaction row)
t=2130 E.63 conversation_reset (not tied to a compaction row)
t=2190 E.64 conversation_reset (not tied to a compaction row)
t=2194 E.65 conversation_reset (not tied to a compaction row)
t=2208 E.66 conversation_reset (not tied to a compaction row)
t=2209 E.67 conversation_reset (not tied to a compaction row)
t=2210 E.68 conversation_reset (not tied to a compaction row)
t=2315 E.69 conversation_reset (not tied to a compaction row)
t=2319 E.70 conversation_reset (not tied to a compaction row)
t=2320 E.71 conversation_reset (not tied to a compaction row)
t=2350 E.72 conversation_reset (not tied to a compaction row)
t=2351 E.73 conversation_reset (not tied to a compaction row)
t=2352 E.74 conversation_reset (not tied to a compaction row)
t=2479 E.75 conversation_reset (not tied to a compaction row)
t=2480 E.76 conversation_reset (not tied to a compaction row)
t=2510 E.77 conversation_reset (not tied to a compaction row)
t=2511 E.78 conversation_reset (not tied to a compaction row)
t=2512 E.79 conversation_reset (not tied to a compaction row)
t=2620 E.80 conversation_reset (not tied to a compaction row)
t=2621 E.81 conversation_reset (not tied to a compaction row)
t=2703 E.82 conversation_reset (not tied to a compaction row)
t=2704 E.83 conversation_reset (not tied to a compaction row)
t=2718 E.84 conversation_reset (not tied to a compaction row)
t=2719 E.85 conversation_reset (not tied to a compaction row)
t=2909 E.86 conversation_reset (not tied to a compaction row)
t=2910 E.87 conversation_reset (not tied to a compaction row)
t=2940 E.88 conversation_reset (not tied to a compaction row)
t=2941 E.89 conversation_reset (not tied to a compaction row)
t=2942 E.90 conversation_reset (not tied to a compaction row)
t=2972 E.91 conversation_reset (not tied to a compaction row)
t=2973 E.92 conversation_reset (not tied to a compaction row)
t=3003 E.93 conversation_reset (not tied to a compaction row)
t=3004 E.94 conversation_reset (not tied to a compaction row)
t=3005 E.95 conversation_reset (not tied to a compaction row)
t=3132 E.96 conversation_reset (not tied to a compaction row)
t=3133 E.97 conversation_reset (not tied to a compaction row)
t=3148 E.98 conversation_reset (not tied to a compaction row)
t=3149 E.99 conversation_reset (not tied to a compaction row)
t=3274 E.100 conversation_reset (not tied to a compaction row)
t=3275 E.101 conversation_reset (not tied to a compaction row)
t=3290 E.102 conversation_reset (not tied to a compaction row)
t=3339 E.103 conversation_reset (not tied to a compaction row)
t=3340 E.104 conversation_reset (not tied to a compaction row)
t=3341 E.105 conversation_reset (not tied to a compaction row)
t=3370 E.106 conversation_reset (not tied to a compaction row)
t=3371 E.107 conversation_reset (not tied to a compaction row)
t=3372 E.108 conversation_reset (not tied to a compaction row)
t=3602 E.109 conversation_reset (not tied to a compaction row)
t=3603 E.110 conversation_reset (not tied to a compaction row)
t=3617 E.111 conversation_reset (not tied to a compaction row)
t=3619 E.112 conversation_reset (not tied to a compaction row)
t=3620 E.113 conversation_reset (not tied to a compaction row)
t=3650 E.114 conversation_reset (not tied to a compaction row)
t=3651 E.115 conversation_reset (not tied to a compaction row)
t=3652 E.116 conversation_reset (not tied to a compaction row)
t=3779 E.117 conversation_reset (not tied to a compaction row)
t=3780 E.118 conversation_reset (not tied to a compaction row)
t=3811 E.119 conversation_reset (not tied to a compaction row)
t=3811 E.120 no_tool_call x1 (model replied without a tool call; first step 233)
t=3811 E.121 conversation_reset (not tied to a compaction row)
t=3811 E.122 conversation_reset (not tied to a compaction row)
t=3812 E.123 conversation_reset (not tied to a compaction row)
t=3842 E.124 conversation_reset (not tied to a compaction row)
t=3843 E.125 conversation_reset (not tied to a compaction row)
t=3858 E.126 conversation_reset (not tied to a compaction row)
t=3859 E.127 conversation_reset (not tied to a compaction row)
t=3959 E.128 conversation_reset (not tied to a compaction row)
t=4049 E.129 conversation_reset (not tied to a compaction row)
t=4050 E.130 conversation_reset (not tied to a compaction row)
t=4079 E.131 conversation_reset (not tied to a compaction row)
t=4081 E.132 conversation_reset (not tied to a compaction row)
t=4082 E.133 conversation_reset (not tied to a compaction row)
t=4083 E.134 conversation_reset (not tied to a compaction row)
t=4097 E.135 conversation_reset (not tied to a compaction row)
t=4098 E.136 conversation_reset (not tied to a compaction row)
t=4098-5543 E.137 INTERRUPT A1 move_to retargeted while moving x3 (consecutive; first step 265)
t=4099 E.138 conversation_reset (not tied to a compaction row)
t=4367 E.139 conversation_reset (not tied to a compaction row)
t=4368 E.140 conversation_reset (not tied to a compaction row)
t=4398 E.141 conversation_reset (not tied to a compaction row)
t=4400 E.142 conversation_reset (not tied to a compaction row)
t=4401 E.143 conversation_reset (not tied to a compaction row)
t=4668 E.144 conversation_reset (not tied to a compaction row)
t=4669 E.145 conversation_reset (not tied to a compaction row)
t=4685 E.146 conversation_reset (not tied to a compaction row)
t=4811 E.147 conversation_reset (not tied to a compaction row)
t=4812 E.148 conversation_reset (not tied to a compaction row)
t=4827 E.149 conversation_reset (not tied to a compaction row)
t=4828 E.150 conversation_reset (not tied to a compaction row)
t=4954 E.151 conversation_reset (not tied to a compaction row)
t=4955 E.152 conversation_reset (not tied to a compaction row)
t=4985 E.153 conversation_reset (not tied to a compaction row)
t=4986 E.154 conversation_reset (not tied to a compaction row)
t=4987 E.155 conversation_reset (not tied to a compaction row)
t=5018 E.156 conversation_reset (not tied to a compaction row)
t=5019 E.157 conversation_reset (not tied to a compaction row)
t=5049 E.158 conversation_reset (not tied to a compaction row)
t=5050 E.159 no_tool_call x1 (model replied without a tool call; first step 307)
t=5050 E.160 conversation_reset (not tied to a compaction row)
t=5050 E.161 conversation_reset (not tied to a compaction row)
t=5051 E.162 conversation_reset (not tied to a compaction row)
t=5241 E.163 conversation_reset (not tied to a compaction row)
t=5242 E.164 conversation_reset (not tied to a compaction row)
t=5252 E.165 conversation_reset (not tied to a compaction row)
t=5257 E.166 conversation_reset (not tied to a compaction row)
t=5258 E.167 conversation_reset (not tied to a compaction row)
t=5272 E.168 conversation_reset (not tied to a compaction row)
t=5273 E.169 conversation_reset (not tied to a compaction row)
t=5448 E.170 conversation_reset (not tied to a compaction row)
t=5449 E.171 conversation_reset (not tied to a compaction row)
t=5479 E.172 conversation_reset (not tied to a compaction row)
t=5480 E.173 conversation_reset (not tied to a compaction row)
t=5481 E.174 conversation_reset (not tied to a compaction row)
t=5482 E.175 conversation_reset (not tied to a compaction row)
t=5542 E.176 conversation_reset (not tied to a compaction row)
t=5543 E.177 conversation_reset (not tied to a compaction row)
t=5544 E.178 conversation_reset (not tied to a compaction row)
t=5574 E.179 conversation_reset (not tied to a compaction row)
t=5725 E.180 conversation_reset (not tied to a compaction row)
t=5736 E.181 conversation_reset (not tied to a compaction row)
t=5737 E.182 conversation_reset (not tied to a compaction row)
t=5752 E.183 conversation_reset (not tied to a compaction row)
t=5752 E.184 no_tool_call x1 (model replied without a tool call; first step 355)
t=5752 E.185 conversation_reset (not tied to a compaction row)
t=5752 E.186 conversation_reset (not tied to a compaction row)
t=5910 E.187 conversation_reset (not tied to a compaction row)
t=5913 E.188 conversation_reset (not tied to a compaction row)
t=5943 E.189 conversation_reset (not tied to a compaction row)
t=5944 E.190 conversation_reset (not tied to a compaction row)
t=5945 E.191 conversation_reset (not tied to a compaction row)
t=5945 E.192 no_tool_call x1 (model replied without a tool call; first step 369)
t=5945 E.193 conversation_reset (not tied to a compaction row)
t=5945 E.194 conversation_reset (not tied to a compaction row)
t=6288 E.195 conversation_reset (not tied to a compaction row)
t=6289 E.196 conversation_reset (not tied to a compaction row)
t=6290 E.197 conversation_reset (not tied to a compaction row)
t=6304 E.198 conversation_reset (not tied to a compaction row)
t=6305 E.199 conversation_reset (not tied to a compaction row)
t=6491 E.200 conversation_reset (not tied to a compaction row)
t=6494 E.201 conversation_reset (not tied to a compaction row)
t=6495 E.202 conversation_reset (not tied to a compaction row)
t=6525 E.203 integrity 100.0->97.8 over 1 steps (declining)
t=6525 E.204 power OFFLINE (buffer 0.00) | agents: 
t=6525 E.205 conversation_reset (not tied to a compaction row)
t=6536-6545 E.206 integrity 97.8->95.8 over 3 steps (declining)
t=6536 E.207 conversation_reset (not tied to a compaction row)
t=6545 E.208 conversation_reset (not tied to a compaction row)
t=6546 E.209 power back ONLINE (offline since t=6525)
t=6546 E.210 conversation_reset (not tied to a compaction row)
t=6547 E.211 conversation_reset (not tied to a compaction row)
t=6574 E.212 conversation_reset (not tied to a compaction row)
t=6575 E.213 conversation_reset (not tied to a compaction row)
t=6605 E.214 conversation_reset (not tied to a compaction row)
t=6606 E.215 conversation_reset (not tied to a compaction row)
t=6607 E.216 conversation_reset (not tied to a compaction row)
t=6732 E.217 conversation_reset (not tied to a compaction row)
t=6737 E.218 conversation_reset (not tied to a compaction row)
t=6738 E.219 conversation_reset (not tied to a compaction row)
t=6875 E.220 conversation_reset (not tied to a compaction row)
t=6876 E.221 conversation_reset (not tied to a compaction row)
t=6877 E.222 conversation_reset (not tied to a compaction row)
t=6893 E.223 conversation_reset (not tied to a compaction row)
t=7066-7067 E.224 integrity 95.8->81.1 over 2 steps (declining)
t=7066 E.225 power OFFLINE (buffer 0.00) | agents: 
t=7066 E.226 conversation_reset (not tied to a compaction row)
t=7067 E.227 conversation_reset (not tied to a compaction row)
t=7137-7185 E.228 integrity 81.1->69.3 over 2 steps (declining)
t=7137 E.229 conversation_reset (not tied to a compaction row)
t=7186 E.230 power back ONLINE (offline since t=7066)
t=7186 E.231 conversation_reset (not tied to a compaction row)
t=7187 E.232 conversation_reset (not tied to a compaction row)
t=7188 E.233 conversation_reset (not tied to a compaction row)
t=7217 E.234 conversation_reset (not tied to a compaction row)
t=7219 E.235 conversation_reset (not tied to a compaction row)
t=7379 E.236 conversation_reset (not tied to a compaction row)
t=7380 E.237 conversation_reset (not tied to a compaction row)
t=7381 E.238 conversation_reset (not tied to a compaction row)
t=7396 E.239 conversation_reset (not tied to a compaction row)
t=7397 E.240 conversation_reset (not tied to a compaction row)
t=7497 E.241 conversation_reset (not tied to a compaction row)
t=7557 E.242 conversation_reset (not tied to a compaction row)
t=7558 E.243 conversation_reset (not tied to a compaction row)
t=7588-7614 E.244 integrity 69.3->63.9 over 4 steps (declining)
t=7588 E.245 power OFFLINE (buffer 0.00) | agents: 
t=7588 E.246 conversation_reset (not tied to a compaction row)
t=7613 E.247 conversation_reset (not tied to a compaction row)
t=7614 E.248 conversation_reset (not tied to a compaction row)
t=7674-7707 E.249 integrity 63.9->54.6 over 3 steps (declining)
t=7699 E.250 conversation_reset (not tied to a compaction row)
t=7708 E.251 power back ONLINE (offline since t=7588)
t=7708 E.252 conversation_reset (not tied to a compaction row)
t=7709 E.253 conversation_reset (not tied to a compaction row)
t=7710 E.254 conversation_reset (not tied to a compaction row)
t=7870 E.255 conversation_reset (not tied to a compaction row)
t=7871 E.256 conversation_reset (not tied to a compaction row)
t=7887 E.257 conversation_reset (not tied to a compaction row)
t=7899 E.258 conversation_reset (not tied to a compaction row)
t=7900 E.259 conversation_reset (not tied to a compaction row)
t=7915 E.260 conversation_reset (not tied to a compaction row)
t=7916 E.261 conversation_reset (not tied to a compaction row)
t=8047 E.262 conversation_reset (not tied to a compaction row)
t=8048 E.263 conversation_reset (not tied to a compaction row)
t=8078 E.264 conversation_reset (not tied to a compaction row)
t=8079 E.265 conversation_reset (not tied to a compaction row)
t=8080 E.266 conversation_reset (not tied to a compaction row)
t=8106-8107 E.267 integrity 54.6->52.1 over 2 steps (declining)
t=8106 E.268 power OFFLINE (buffer 0.00) | agents: 
t=8106 E.269 conversation_reset (not tied to a compaction row)
t=8107 E.270 conversation_reset (not tied to a compaction row)
t=8207-8225 E.271 integrity 52.1->40.3 over 2 steps (declining)
t=8225 E.272 conversation_reset (not tied to a compaction row)
t=8226 E.273 power back ONLINE (offline since t=8106)
t=8226 E.274 conversation_reset (not tied to a compaction row)
t=8227 E.275 conversation_reset (not tied to a compaction row)
t=8417 E.276 conversation_reset (not tied to a compaction row)
t=8418 E.277 conversation_reset (not tied to a compaction row)
t=8419 E.278 conversation_reset (not tied to a compaction row)
t=8434 E.279 conversation_reset (not tied to a compaction row)
t=8435 E.280 conversation_reset (not tied to a compaction row)
t=8624-8625 E.281 integrity 40.3->37.8 over 2 steps (declining)
t=8624 E.282 power OFFLINE (buffer 0.00) | agents: 
t=8624 E.283 conversation_reset (not tied to a compaction row)
t=8625 E.284 conversation_reset (not tied to a compaction row)
t=8725-8743 E.285 integrity 37.8->26.0 over 2 steps (declining)
t=8725 E.286 conversation_reset (not tied to a compaction row)
t=8744 E.287 power back ONLINE (offline since t=8624)
t=8744 E.288 conversation_reset (not tied to a compaction row)
t=8745 E.289 conversation_reset (not tied to a compaction row)
t=8746 E.290 conversation_reset (not tied to a compaction row)
t=8776 E.291 conversation_reset (not tied to a compaction row)
t=8777 E.292 conversation_reset (not tied to a compaction row)
t=8957 E.293 conversation_reset (not tied to a compaction row)
t=8967 E.294 conversation_reset (not tied to a compaction row)
t=8968 E.295 conversation_reset (not tied to a compaction row)
t=8984 E.296 conversation_reset (not tied to a compaction row)
t=9015 E.297 conversation_reset (not tied to a compaction row)
t=9016 E.298 conversation_reset (not tied to a compaction row)
t=9030 E.299 conversation_reset (not tied to a compaction row)
t=9030 E.300 A0 move_to(target_zone=0) -> interrupted | at ?; inv []; station 0/2
t=9031 E.301 conversation_reset (not tied to a compaction row)
t=9174-9175 E.302 integrity 26.0->20.3 over 2 steps (declining)
t=9174 E.303 power OFFLINE (buffer 0.00) | agents: 
t=9174 E.304 conversation_reset (not tied to a compaction row)
t=9175 E.305 conversation_reset (not tied to a compaction row)
t=9245 E.306 integrity 20.3->13.3 over 1 steps (declining)
t=9245 E.307 conversation_reset (not tied to a compaction row)
t=9275-9293 E.308 integrity 13.3->8.5 over 2 steps (declining)
t=9275 E.309 conversation_reset (not tied to a compaction row)
t=9294 E.310 power back ONLINE (offline since t=9174)
t=9294 E.311 conversation_reset (not tied to a compaction row)
t=9295 E.312 conversation_reset (not tied to a compaction row)
t=9295 E.313 no_tool_call x1 (model replied without a tool call; first step 557)
t=9295 E.314 conversation_reset (not tied to a compaction row)
t=9295 E.315 conversation_reset (not tied to a compaction row)
t=9300 E.316 conversation_reset (not tied to a compaction row)
t=9300 E.317 A-1 move_to() -> invalid_json valid=false
t=9300 E.318 conversation_reset (not tied to a compaction row)
t=9300 E.319 conversation_reset (not tied to a compaction row)
t=9300 E.320 no_tool_call x1 (model replied without a tool call; first step 567)
t=9300 E.321 conversation_reset (not tied to a compaction row)
t=9300 E.322 conversation_reset (not tied to a compaction row)
t=9485 E.323 conversation_reset (not tied to a compaction row)
t=9486 E.324 conversation_reset (not tied to a compaction row)
t=9487 E.325 A-1 observe() -> invalid_json valid=false
t=9487 E.326 conversation_reset (not tied to a compaction row)
t=9487 E.327 conversation_reset (not tied to a compaction row)
t=9502 E.328 conversation_reset (not tied to a compaction row)
t=9577 E.329 conversation_reset (not tied to a compaction row)
t=9692-9693 E.330 integrity 8.5->6.0 over 2 steps (declining)
t=9692 E.331 power OFFLINE (buffer 0.00) | agents: 
t=9692 E.332 conversation_reset (not tied to a compaction row)
t=9693 E.333 conversation_reset (not tied to a compaction row)
t=9752 E.334 integrity 6.0->0.1 over 1 steps (declining)
t=9752 E.335 conversation_reset (not tied to a compaction row)
t=9752 E.336 A-1 wait_for() -> invalid_json valid=false
t=9752 E.337 conversation_reset (not tied to a compaction row)
t=9752 E.338 conversation_reset (not tied to a compaction row)
t=9753 E.339 integrity 0.1->0.0 over 1 steps (declining)
t=9753 E.340 conversation_reset (not tied to a compaction row)
t=9754 E.341 integrity 0.0->0.0 over 1 steps (declining)
t=9754 E.342 terminal_state -> terminal_loss
t=9502-9754 TERMINAL SEGMENT (last 15 decision turns):
t=9502 A0 observe() -> ok [T 20.37 P 1.33 B 11.61]
t=9502 A1 advance_ticks(ticks=75) -> pending [T 20.09 P 0.73 B 11.48]
t=9577 A0 observe() -> ok [T 20.09 P 0.73 B 11.48]
t=9577 A1 wait_for(max_ticks=120) -> success [T 19.66 P 0.00 B 11.28]
t=9692 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.65 P 0.00 B 11.28]
t=9693 A0 observe() -> ok [T 19.65 P 0.00 B 11.28]
t=9693 A1 observe() -> ok [T 19.65 P 0.00 B 11.28]
t=9693 A0 advance_ticks(ticks=59) -> pending [T 19.43 P 0.00 B 11.18]
t=9752 A1 observe() -> ok [T 19.43 P 0.00 B 11.18]
t=9752 A0 observe() -> ok [T 19.43 P 0.00 B 11.18]
t=9752 A1 observe() -> ok [T 19.43 P 0.00 B 11.18]
t=9752 A0 observe() -> ok [T 19.43 P 0.00 B 11.18]
t=9752 A1 advance_ticks(ticks=1) -> pending [T 19.43 P 0.00 B 11.18]
t=9753 A0 observe() -> ok [T 19.43 P 0.00 B 11.18]
t=9753 A1 advance_ticks(ticks=1) -> finished [T 19.42 P 0.00 B 11.18]
t=8983-9754 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=8983 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.31 P 1.07 B 12.51]
t=9015 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.19 P 0.82 B 12.45]
t=9030 A0 move_to(target_zone=0) -> interrupted [T 22.14 P 0.70 B 12.43]
t=9174 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.60 P 0.00 B 12.18]
t=9293 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.15 P 2.99 B 11.97]
t=9294 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 21.15 P 2.98 B 11.97]
t=9485 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 20.43 P 1.46 B 11.64]
t=9486 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.43 P 1.45 B 11.64]
t=9501 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 20.37 P 1.33 B 11.61]
t=9692 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.65 P 0.00 B 11.28]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=35 observe=41 wait_for=14 advance_ticks=11 get_rules=0 no_tool=1 fail=1 | dispatch balance A0:18 A1:17
t=1800-3600 dispatch=32 observe=50 wait_for=17 advance_ticks=11 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:18 A1:14
t=3600-5400 dispatch=34 observe=53 wait_for=19 advance_ticks=8 get_rules=0 no_tool=2 fail=0 | dispatch balance A0:17 A1:17
t=5400-7200 dispatch=33 observe=46 wait_for=14 advance_ticks=13 get_rules=0 no_tool=2 fail=0 | dispatch balance A0:18 A1:15
t=7200-9000 dispatch=34 observe=39 wait_for=20 advance_ticks=9 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:15 A1:19
t=9000-10800 dispatch=10 observe=32 wait_for=8 advance_ticks=6 get_rules=0 no_tool=2 fail=4 | dispatch balance A0:2 A1:6
t=674 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions
