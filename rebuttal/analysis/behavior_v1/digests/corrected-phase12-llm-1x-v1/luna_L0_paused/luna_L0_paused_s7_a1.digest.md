## H. HEADER
t=0-7990 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s7_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=7
t=0-7990 outcome=loss survival=7990/18000 realized_gap=76.87 cv=1.32 turns: decision=320 dispatch=103 dispatch_all=103 observe=118 clock=99 get_rules=0 no_tool=0 fail=0
t=0-7990 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.675 censored=None infra_excluded=False
t=0-7990 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-7990 digest_version=1.1 est_tokens=10862 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1561 10% T=22.1/100 P=15.4/100 B=19.3/100 I=100.0
t=3589 20% T=23.5/100 P=5.9/100 B=17.8/100 I=100.0
t=5393 30% T=24.8/100 P=1.0/100 B=14.7/100 I=96.9
t=7148 40% T=24.2/100 P=3.1/100 B=11.7/100 I=33.1
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=2443 power first < 10% of max (9.98/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5071-5072 power OFFLINE 1t | at onset: 
t=5661-5902 power OFFLINE 241t | at onset: 
t=6533-6684 power OFFLINE 151t | at onset: 
t=7705-7990 power OFFLINE until death/horizon | at onset: 
t=5071 integrity first < 100 (96.90)
t=7990 integrity floor 0.00
t=7990 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-635 A0.C1 Z0>Z1 ?t | gather x1 node7 ? | >Z0 ?t | process x1 | deposit x1 thermal [T 17.7->20.7] | idle 313t in 2 spans (long: t=290-571) | turns: 5 dispatch, 7 observe, 5 clock, 0 fail
t=636-1243 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 18.3->21.3] | idle 269t in 1 spans (long: t=941-1210) | turns: 5 dispatch, 5 observe, 6 clock, 0 fail
t=1244-1875 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.1->24.1] | idle 301t in 2 spans (long: t=1542-1811) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=1876-2698 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.0->24.0] | idle 492t in 3 spans (long: t=2174-2443) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=2699-3318 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.6->24.6] | idle 301t in 2 spans (long: t=3016-3286) | turns: 5 dispatch, 2 observe, 5 clock, 0 fail
t=3319-4628 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.3->25.3] | idle 991t in 2 spans (long: t=3605-3877,t=3909-4628) | turns: 5 dispatch, 16 observe, 7 clock, 0 fail
t=4629-5104 A0.C7 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 222t in 2 spans | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=5105-5902 A0.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.3->26.3] | idle 447t in 3 spans (long: t=5393-5661) | turns: 5 dispatch, 2 observe, 5 clock, 0 fail
t=5903-7146 A0.C9 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.8->25.8] | idle 912t in 2 spans (long: t=6202-6684,t=6716-7146) | turns: 5 dispatch, 9 observe, 6 clock, 0 fail
t=7147-7990 A0.C10 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.7->24.7] | idle 329t in 2 spans (long: t=7435-7705) | turns: 5 dispatch, 3 observe, 10 clock, 0 fail
t=0-7990 A0 SUMMARY cycles=10 slots/trip={1: 10} lane_mix={'?': 1, 'thermal': 8, 'power': 1} mean_cycle=798t idle=4577t (57.3% of survival; threshold 25t of loop 500t) turns={'observe': 61, 'move_to': 20, 'gather': 10, 'advance_ticks': 42, 'process': 10, 'deposit': 10, 'wait_for': 13}
t=3-636 A1.C1 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.9->20.9] | idle 312t in 1 spans (long: t=291-603) | turns: 5 dispatch, 7 observe, 3 clock, 0 fail
t=637-1274 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 21.2->23.2] | idle 418t in 1 spans (long: t=824-1242) | turns: 5 dispatch, 4 observe, 4 clock, 0 fail
t=1275-1876 A1.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 18.8->20.8] | idle 282t in 1 spans (long: t=1561-1843) | turns: 5 dispatch, 7 observe, 4 clock, 0 fail
t=1877-3319 A1.C4 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 8.4->11.4] | idle 1189t in 3 spans (long: t=2067-2444,t=2698-3319) | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=3320-3878 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.2->7.2] | idle 303t in 1 spans (long: t=3532-3835) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=3879-4466 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.3->26.3] | idle 269t in 1 spans (long: t=4165-4434) | turns: 5 dispatch, 3 observe, 4 clock, 0 fail
t=4467-5105 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 23.9->25.9] | idle 428t in 2 spans | turns: 5 dispatch, 7 observe, 2 clock, 0 fail
t=5106-5903 A1.C8 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 527t in 3 spans (long: t=5392-5782) | turns: 5 dispatch, 4 observe, 7 clock, 0 fail
t=5904-6716 A1.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.0->3.0] | idle 543t in 5 spans | turns: 5 dispatch, 4 observe, 6 clock, 0 fail
t=6717-7147 A1.C10 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 0.2->3.2] | idle 190t in 1 spans | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=7148-7990 A1.C11 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 409t in 1 spans (long: t=7417-7826) | turns: 3 dispatch, 2 observe, 1 clock, 0 fail
t=0-7990 A1 SUMMARY cycles=11 slots/trip={1: 11} lane_mix={'biofilter': 2, 'thermal': 4, 'power': 5} mean_cycle=725t idle=4870t (61.0% of survival; threshold 25t of loop 500t) turns={'observe': 57, 'move_to': 22, 'wait_for': 13, 'gather': 11, 'advance_ticks': 31, 'process': 10, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 101/103 dispatch turns (basis action already ended: 60; arrival bets while basis showed en route: 41; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=272 E.4 conversation_reset (not tied to a compaction row)
t=273 E.5 conversation_reset (not tied to a compaction row)
t=274 E.6 conversation_reset (not tied to a compaction row)
t=288 E.7 conversation_reset (not tied to a compaction row)
t=289 E.8 conversation_reset (not tied to a compaction row)
t=291 E.9 conversation_reset (not tied to a compaction row)
t=571 E.10 conversation_reset (not tied to a compaction row)
t=572 E.11 conversation_reset (not tied to a compaction row)
t=602 E.12 conversation_reset (not tied to a compaction row)
t=603 E.13 conversation_reset (not tied to a compaction row)
t=604 E.14 conversation_reset (not tied to a compaction row)
t=633 E.15 conversation_reset (not tied to a compaction row)
t=634 E.16 conversation_reset (not tied to a compaction row)
t=635 E.17 conversation_reset (not tied to a compaction row)
t=636 E.18 conversation_reset (not tied to a compaction row)
t=637 E.19 conversation_reset (not tied to a compaction row)
t=807 E.20 conversation_reset (not tied to a compaction row)
t=808 E.21 conversation_reset (not tied to a compaction row)
t=824 E.22 conversation_reset (not tied to a compaction row)
t=924 E.23 conversation_reset (not tied to a compaction row)
t=925 E.24 conversation_reset (not tied to a compaction row)
t=941 E.25 conversation_reset (not tied to a compaction row)
t=1101 E.26 conversation_reset (not tied to a compaction row)
t=1211 E.27 conversation_reset (not tied to a compaction row)
t=1241 E.28 conversation_reset (not tied to a compaction row)
t=1242 E.29 conversation_reset (not tied to a compaction row)
t=1243 E.30 conversation_reset (not tied to a compaction row)
t=1244 E.31 conversation_reset (not tied to a compaction row)
t=1273 E.32 conversation_reset (not tied to a compaction row)
t=1274 E.33 conversation_reset (not tied to a compaction row)
t=1275 E.34 conversation_reset (not tied to a compaction row)
t=1525 E.35 conversation_reset (not tied to a compaction row)
t=1526 E.36 conversation_reset (not tied to a compaction row)
t=1542 E.37 conversation_reset (not tied to a compaction row)
t=1544 E.38 conversation_reset (not tied to a compaction row)
t=1545 E.39 conversation_reset (not tied to a compaction row)
t=1560 E.40 conversation_reset (not tied to a compaction row)
t=1561 E.41 conversation_reset (not tied to a compaction row)
t=1811 E.42 conversation_reset (not tied to a compaction row)
t=1812 E.43 conversation_reset (not tied to a compaction row)
t=1842 E.44 conversation_reset (not tied to a compaction row)
t=1843 E.45 conversation_reset (not tied to a compaction row)
t=1874 E.46 conversation_reset (not tied to a compaction row)
t=1875 E.47 conversation_reset (not tied to a compaction row)
t=1876 E.48 conversation_reset (not tied to a compaction row)
t=1876 E.49 conversation_reset (not tied to a compaction row)
t=2057 E.50 conversation_reset (not tied to a compaction row)
t=2157 E.51 conversation_reset (not tied to a compaction row)
t=2158 E.52 conversation_reset (not tied to a compaction row)
t=2174 E.53 conversation_reset (not tied to a compaction row)
t=2444 E.54 conversation_reset (not tied to a compaction row)
t=2445 E.55 conversation_reset (not tied to a compaction row)
t=2474 E.56 conversation_reset (not tied to a compaction row)
t=2655 E.57 conversation_reset (not tied to a compaction row)
t=2656 E.58 conversation_reset (not tied to a compaction row)
t=2666 E.59 conversation_reset (not tied to a compaction row)
t=2667 E.60 conversation_reset (not tied to a compaction row)
t=2697 E.61 conversation_reset (not tied to a compaction row)
t=2698 E.62 conversation_reset (not tied to a compaction row)
t=2699 E.63 conversation_reset (not tied to a compaction row)
t=2899 E.64 conversation_reset (not tied to a compaction row)
t=2999 E.65 conversation_reset (not tied to a compaction row)
t=3015 E.66 conversation_reset (not tied to a compaction row)
t=3016 E.67 conversation_reset (not tied to a compaction row)
t=3286 E.68 conversation_reset (not tied to a compaction row)
t=3317 E.69 conversation_reset (not tied to a compaction row)
t=3318 E.70 conversation_reset (not tied to a compaction row)
t=3319 E.71 conversation_reset (not tied to a compaction row)
t=3320 E.72 conversation_reset (not tied to a compaction row)
t=3510 E.73 conversation_reset (not tied to a compaction row)
t=3511 E.74 conversation_reset (not tied to a compaction row)
t=3531 E.75 conversation_reset (not tied to a compaction row)
t=3532 E.76 conversation_reset (not tied to a compaction row)
t=3588 E.77 conversation_reset (not tied to a compaction row)
t=3589 E.78 conversation_reset (not tied to a compaction row)
t=3604 E.79 conversation_reset (not tied to a compaction row)
t=3605 E.80 conversation_reset (not tied to a compaction row)
t=3835 E.81 conversation_reset (not tied to a compaction row)
t=3836 E.82 conversation_reset (not tied to a compaction row)
t=3866 E.83 conversation_reset (not tied to a compaction row)
t=3867 E.84 conversation_reset (not tied to a compaction row)
t=3877 E.85 conversation_reset (not tied to a compaction row)
t=3878 E.86 conversation_reset (not tied to a compaction row)
t=3879 E.87 conversation_reset (not tied to a compaction row)
t=3908 E.88 conversation_reset (not tied to a compaction row)
t=3909 E.89 conversation_reset (not tied to a compaction row)
t=4148 E.90 conversation_reset (not tied to a compaction row)
t=4149 E.91 conversation_reset (not tied to a compaction row)
t=4164 E.92 conversation_reset (not tied to a compaction row)
t=4165 E.93 conversation_reset (not tied to a compaction row)
t=4434 E.94 conversation_reset (not tied to a compaction row)
t=4465 E.95 conversation_reset (not tied to a compaction row)
t=4466 E.96 conversation_reset (not tied to a compaction row)
t=4467 E.97 conversation_reset (not tied to a compaction row)
t=4627 E.98 conversation_reset (not tied to a compaction row)
t=4627 E.99 conversation_reset (not tied to a compaction row)
t=4628 E.100 conversation_reset (not tied to a compaction row)
t=4819 E.101 conversation_reset (not tied to a compaction row)
t=4820 E.102 conversation_reset (not tied to a compaction row)
t=4835 E.103 conversation_reset (not tied to a compaction row)
t=4836 E.104 conversation_reset (not tied to a compaction row)
t=4837 E.105 conversation_reset (not tied to a compaction row)
t=5026 E.106 conversation_reset (not tied to a compaction row)
t=5071 E.107 integrity 100.0->96.9 over 1 steps (declining)
t=5071 E.108 power OFFLINE (buffer 0.00) | agents: 
t=5071 E.109 conversation_reset (not tied to a compaction row)
t=5072 E.110 power back ONLINE (offline since t=5071)
t=5072 E.111 conversation_reset (not tied to a compaction row)
t=5103 E.112 conversation_reset (not tied to a compaction row)
t=5104 E.113 conversation_reset (not tied to a compaction row)
t=5105 E.114 conversation_reset (not tied to a compaction row)
t=5106 E.115 conversation_reset (not tied to a compaction row)
t=5375 E.116 conversation_reset (not tied to a compaction row)
t=5376 E.117 conversation_reset (not tied to a compaction row)
t=5392 E.118 conversation_reset (not tied to a compaction row)
t=5393 E.119 conversation_reset (not tied to a compaction row)
t=5661-5782 E.120 integrity 96.9->74.5 over 6 steps (declining)
t=5661 E.121 power OFFLINE (buffer 0.00) | agents: 
t=5662 E.122 conversation_reset (not tied to a compaction row)
t=5752 E.123 conversation_reset (not tied to a compaction row)
t=5782 E.124 conversation_reset (not tied to a compaction row)
t=5783-5901 E.125 integrity 74.5->62.6 over 7 steps (declining)
t=5783 E.126 conversation_reset (not tied to a compaction row)
t=5872 E.127 conversation_reset (not tied to a compaction row)
t=5895 E.128 conversation_reset (not tied to a compaction row)
t=5901 E.129 conversation_reset (not tied to a compaction row)
t=5902 E.130 power back ONLINE (offline since t=5661)
t=5902 E.131 conversation_reset (not tied to a compaction row)
t=5903 E.132 conversation_reset (not tied to a compaction row)
t=5904 E.133 conversation_reset (not tied to a compaction row)
t=6084 E.134 conversation_reset (not tied to a compaction row)
t=6184 E.135 conversation_reset (not tied to a compaction row)
t=6186 E.136 conversation_reset (not tied to a compaction row)
t=6202 E.137 conversation_reset (not tied to a compaction row)
t=6372 E.138 conversation_reset (not tied to a compaction row)
t=6373 E.139 conversation_reset (not tied to a compaction row)
t=6533 E.140 integrity 62.6->48.1 over 1 steps (declining)
t=6533 E.141 power OFFLINE (buffer 0.00) | agents: 
t=6533 E.142 conversation_reset (not tied to a compaction row)
t=6563-6683 E.143 integrity 48.1->33.1 over 7 steps (declining)
t=6563 E.144 conversation_reset (not tied to a compaction row)
t=6664 E.145 conversation_reset (not tied to a compaction row)
t=6679 E.146 conversation_reset (not tied to a compaction row)
t=6683 E.147 conversation_reset (not tied to a compaction row)
t=6684 E.148 power back ONLINE (offline since t=6533)
t=6684 E.149 conversation_reset (not tied to a compaction row)
t=6715 E.150 conversation_reset (not tied to a compaction row)
t=6716 E.151 conversation_reset (not tied to a compaction row)
t=6717 E.152 conversation_reset (not tied to a compaction row)
t=6897 E.153 conversation_reset (not tied to a compaction row)
t=6907 E.154 conversation_reset (not tied to a compaction row)
t=6923 E.155 conversation_reset (not tied to a compaction row)
t=6924 E.156 conversation_reset (not tied to a compaction row)
t=7114 E.157 conversation_reset (not tied to a compaction row)
t=7145 E.158 conversation_reset (not tied to a compaction row)
t=7146 E.159 conversation_reset (not tied to a compaction row)
t=7147 E.160 conversation_reset (not tied to a compaction row)
t=7148 E.161 conversation_reset (not tied to a compaction row)
t=7418 E.162 conversation_reset (not tied to a compaction row)
t=7419 E.163 conversation_reset (not tied to a compaction row)
t=7435 E.164 conversation_reset (not tied to a compaction row)
t=7705-7826 E.165 integrity 33.1->16.3 over 9 steps (declining)
t=7705 E.166 power OFFLINE (buffer 0.00) | agents: 
t=7706 E.167 conversation_reset (not tied to a compaction row)
t=7796 E.168 conversation_reset (not tied to a compaction row)
t=7819 E.169 conversation_reset (not tied to a compaction row)
t=7825 E.170 conversation_reset (not tied to a compaction row)
t=7826 E.171 conversation_reset (not tied to a compaction row)
t=7827-7842 E.172 integrity 16.3->14.7 over 2 steps (declining)
t=7842 E.173 conversation_reset (not tied to a compaction row)
t=7843 E.174 integrity 14.7->14.6 over 1 steps (declining)
t=7843 E.175 conversation_reset (not tied to a compaction row)
t=7990 E.176 integrity 14.6->0.0 over 1 steps (declining)
t=7990 E.177 terminal_state -> terminal_loss
t=7705-7990 TERMINAL SEGMENT (last 15 decision turns):
t=7705 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.10 P 0.00 B 10.71]
t=7706 A0 advance_ticks(ticks=59) -> pending [T 21.88 P 0.00 B 10.61]
t=7765 A0 advance_ticks(ticks=31) -> pending [T 21.77 P 0.00 B 10.55]
t=7796 A0 advance_ticks(ticks=15) -> pending [T 21.71 P 0.00 B 10.53]
t=7811 A0 advance_ticks(ticks=8) -> pending [T 21.68 P 0.00 B 10.52]
t=7819 A0 advance_ticks(ticks=4) -> pending [T 21.66 P 0.00 B 10.51]
t=7823 A0 advance_ticks(ticks=2) -> success [T 21.66 P 0.00 B 10.50]
t=7825 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.65 P 0.00 B 10.50]
t=7826 A1 observe() -> ok [T 24.65 P 0.00 B 10.50]
t=7826 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.65 P 0.00 B 10.50]
t=7827 A1 wait_for(max_ticks=30) -> success [T 24.59 P 0.00 B 10.48]
t=7842 A0 observe() -> ok [T 24.59 P 0.00 B 10.48]
t=7842 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.59 P 0.00 B 10.47]
t=7843 A0 observe() -> ok [T 24.59 P 0.00 B 10.47]
t=7843 A0 advance_ticks(ticks=200) -> finished [T 24.04 P 0.00 B 10.22]
t=7114-7990 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=7114 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.32 P 0.34 B 11.73]
t=7145 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.20 P 3.15 B 11.68]
t=7146 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.20 P 3.15 B 11.67]
t=7147 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.20 P 3.14 B 11.67]
t=7418 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.18 P 1.47 B 11.21]
t=7434 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.12 P 1.38 B 11.18]
t=7705 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.10 P 0.00 B 10.71]
t=7825 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.65 P 0.00 B 10.50]
t=7826 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.65 P 0.00 B 10.50]
t=7842 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.59 P 0.00 B 10.47]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=26 observe=32 wait_for=5 advance_ticks=19 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:13
t=1800-3600 dispatch=24 observe=30 wait_for=4 advance_ticks=16 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:14 A1:10
t=3600-5400 dispatch=26 observe=31 wait_for=13 advance_ticks=5 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:11 A1:15
t=5400-7200 dispatch=21 observe=20 wait_for=3 advance_ticks=24 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:8 A1:13
t=7200-9000 dispatch=6 observe=5 wait_for=1 advance_ticks=9 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:4 A1:2
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 wait_for(max_ticks=400) -> success [T 18.98 P 23.33 B 19.53]
t=272 A0 observe() -> ok [T 18.98 P 23.33 B 19.53]
t=272 A1 observe() -> ok [T 18.98 P 23.33 B 19.53]
t=272 A0 gather(resource_node=7) -> started STALE(arrival_bet,age=None) [T 18.98 P 23.32 B 19.53]
t=273 A1 observe() -> ok [T 18.98 P 23.32 B 19.53]
t=273 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 18.97 P 23.32 B 19.53]
t=274 A0 advance_ticks(ticks=14) -> success [T 18.92 P 23.23 B 19.50]
t=288 A1 observe() -> ok [T 18.92 P 23.23 B 19.50]
t=288 A1 advance_ticks(ticks=1) -> success [T 18.92 P 23.22 B 19.50]
t=289 A0 observe() -> ok [T 18.92 P 23.22 B 19.50]
t=289 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 23.22 B 19.50]
t=290 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 23.21 B 19.50]
t=291 A0 advance_ticks(ticks=140) -> pending [T 18.38 P 22.35 B 19.26]
t=431 A0 advance_ticks(ticks=140) -> success [T 17.86 P 21.49 B 19.02]
t=571 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.86 P 21.48 B 19.01]
t=572 A1 observe() -> ok [T 17.86 P 21.48 B 19.01]
t=572 A0 observe() -> ok [T 17.86 P 21.48 B 19.01]
t=572 A0 advance_ticks(ticks=30) -> success [T 17.74 P 21.30 B 18.96]
t=602 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.74 P 21.29 B 18.96]
t=603 A1 observe() -> ok [T 20.74 P 21.29 B 18.96]
t=603 A0 observe() -> ok [T 20.74 P 21.29 B 18.96]
t=603 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.74 P 21.29 B 18.96]
t=604 A0 observe() -> ok [T 20.74 P 21.29 B 18.96]
t=604 A0 advance_ticks(ticks=29) -> success [T 20.63 P 21.11 B 18.91]
t=633 A1 observe() -> ok [T 20.63 P 21.11 B 18.91]
t=633 A1 advance_ticks(ticks=1) -> success [T 20.62 P 21.10 B 18.91]
t=634 A0 observe() -> ok [T 20.62 P 21.10 B 18.91]
t=634 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.62 P 21.10 B 20.91]
t=635 A0 observe() -> ok [T 20.62 P 21.10 B 20.91]
t=635 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.62 P 21.09 B 20.90]
t=636 A1 observe() -> ok [T 20.62 P 21.09 B 20.90]
t=636 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 20.61 P 21.08 B 20.90]
t=637 A1 advance_ticks(ticks=150) -> pending [T 20.05 P 20.16 B 20.64]
t=787 A1 advance_ticks(ticks=20) -> success [T 19.97 P 20.04 B 20.61]
t=807 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.97 P 20.03 B 20.61]
t=808 A0 observe() -> ok [T 19.97 P 20.03 B 20.61]
t=808 A1 advance_ticks(ticks=15) -> success [T 19.91 P 19.94 B 20.58]
t=823 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.91 P 19.93 B 20.58]
t=824 A0 observe() -> ok [T 19.91 P 19.93 B 20.58]
t=824 A0 advance_ticks(ticks=100) -> success [T 19.54 P 19.32 B 20.41]
t=924 A0 observe() -> ok [T 19.54 P 19.32 B 20.41]
t=924 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 19.53 P 19.31 B 20.41]
t=925 A0 advance_ticks(ticks=15) -> success [T 19.48 P 19.22 B 20.38]
t=940 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.47 P 19.21 B 20.38]
t=941 A1 observe() -> ok [T 19.47 P 19.21 B 20.38]
t=941 A0 advance_ticks(ticks=160) -> pending [T 18.87 P 18.23 B 20.10]
t=1101 A0 wait_for(max_ticks=200) -> success [T 18.46 P 17.56 B 19.91]
t=1210 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 18.46 P 17.55 B 19.91]
t=1211 A0 advance_ticks(ticks=29) -> pending [T 18.35 P 17.37 B 19.86]
t=1240 A0 advance_ticks(ticks=1) -> success [T 18.35 P 17.37 B 19.86]
t=1241 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 21.34 P 17.36 B 19.86]
t=1242 A1 observe() -> ok [T 21.34 P 17.36 B 19.86]
t=1242 A0 observe() -> ok [T 21.34 P 17.36 B 19.86]
t=1242 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.34 P 17.36 B 19.86]
t=1243 A0 observe() -> ok [T 21.34 P 17.36 B 19.86]
t=1243 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 21.34 P 17.35 B 19.86]
t=1244 A1 observe() -> ok [T 21.34 P 17.35 B 19.86]
t=1244 A1 advance_ticks(ticks=29) -> success [T 21.23 P 17.17 B 19.81]
t=1273 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.22 P 17.17 B 19.80]
t=1274 A0 observe() -> ok [T 23.22 P 17.17 B 19.80]
t=1274 A1 observe() -> ok [T 23.22 P 17.17 B 19.80]
t=1274 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.22 P 17.16 B 19.80]
t=1275 A0 advance_ticks(ticks=200) -> pending [T 22.47 P 15.93 B 19.46]
t=1475 A1 advance_ticks(ticks=50) -> pending [T 22.28 P 15.62 B 19.37]
t=1525 A0 observe() -> ok [T 22.28 P 15.62 B 19.37]
t=1525 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.28 P 15.62 B 19.37]
t=1526 A0 wait_for(max_ticks=30) -> success [T 22.22 P 15.52 B 19.34]
t=1541 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.22 P 15.52 B 19.34]
t=1542 A1 observe() -> ok [T 22.22 P 15.52 B 19.34]
t=1542 A1 advance_ticks(ticks=2) -> success [T 22.21 P 15.51 B 19.34]
t=1544 A0 observe() -> ok [T 22.21 P 15.51 B 19.34]
t=1544 A1 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 22.21 P 15.50 B 19.34]
t=1545 A0 observe() -> ok [T 22.21 P 15.50 B 19.34]
t=1545 A1 wait_for(max_ticks=100) -> success [T 22.15 P 15.41 B 19.31]
t=1560 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.15 P 15.40 B 19.31]
t=1561 A0 observe() -> ok [T 22.15 P 15.40 B 19.31]
t=1561 A1 observe() -> ok [T 22.15 P 15.40 B 19.31]
t=1561 A0 wait_for(max_ticks=400) -> success [T 21.21 P 13.86 B 18.88]
t=1811 A1 observe() -> ok [T 21.21 P 13.86 B 18.88]
t=1811 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.21 P 13.86 B 18.88]
t=1812 A1 observe() -> ok [T 21.21 P 13.86 B 18.88]
t=1812 A0 wait_for(max_ticks=100) -> success [T 21.09 P 13.67 B 18.82]
t=1842 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.09 P 13.67 B 18.82]
t=1843 A1 observe() -> ok [T 24.09 P 13.67 B 18.82]
t=1843 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.09 P 13.66 B 18.82]
t=1844 A1 wait_for(max_ticks=100) -> success [T 23.97 P 13.48 B 18.77]
t=1874 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.97 P 13.47 B 20.77]
t=1875 A0 observe() -> ok [T 23.97 P 13.47 B 20.77]
t=1875 A1 observe() -> ok [T 23.97 P 13.47 B 20.77]
t=1875 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.97 P 13.46 B 20.77]
t=1876 A0 observe() -> ok [T 23.97 P 13.46 B 20.77]
t=1876 A1 observe() -> ok [T 23.97 P 13.46 B 20.77]
t=1876 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.96 P 13.46 B 20.76]
t=1877 A1 advance_ticks(ticks=180) -> pending [T 23.29 P 12.35 B 20.45]
t=2057 A0 observe() -> ok [T 23.29 P 12.35 B 20.45]
t=2057 A0 advance_ticks(ticks=100) -> success [T 22.91 P 11.74 B 20.28]
t=2157 A1 observe() -> ok [T 22.91 P 11.74 B 20.28]
t=2157 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.91 P 11.73 B 20.28]
t=2158 A0 advance_ticks(ticks=15) -> success [T 22.85 P 11.64 B 20.25]
t=2173 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.85 P 11.63 B 20.25]
t=2174 A0 wait_for(max_ticks=300) -> success [T 21.84 P 9.98 B 19.79]
t=2443 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.84 P 9.97 B 19.79]
t=2444 A1 observe() -> ok [T 21.84 P 9.97 B 19.79]
t=2444 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 21.83 P 9.96 B 19.78]
t=2445 A0 observe() -> ok [T 21.83 P 9.96 B 19.78]
t=2445 A1 advance_ticks(ticks=29) -> success [T 21.72 P 9.79 B 19.73]
t=2474 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.72 P 9.78 B 19.73]
t=2475 A1 advance_ticks(ticks=180) -> pending [T 21.04 P 8.67 B 19.42]
t=2655 A0 observe() -> ok [T 21.04 P 8.67 B 19.42]
t=2655 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.04 P 8.67 B 19.42]
t=2656 A1 observe() -> ok [T 24.04 P 8.67 B 19.42]
t=2656 A1 advance_ticks(ticks=10) -> success [T 24.00 P 8.60 B 19.40]
t=2666 A0 observe() -> ok [T 24.00 P 8.60 B 19.40]
t=2666 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.00 P 8.60 B 19.40]
t=2667 A0 observe() -> ok [T 24.00 P 8.60 B 19.40]
t=2667 A1 advance_ticks(ticks=30) -> success [T 23.89 P 8.41 B 19.35]
t=2697 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.88 P 11.41 B 19.35]
t=2698 A0 observe() -> ok [T 23.88 P 11.41 B 19.35]
t=2698 A1 observe() -> ok [T 23.88 P 11.41 B 19.35]
t=2698 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 23.88 P 11.40 B 19.35]
t=2699 A1 observe() -> ok [T 23.88 P 11.40 B 19.35]
t=2699 A0 advance_ticks(ticks=200) -> pending [T 23.13 P 10.17 B 19.00]
t=2899 A0 advance_ticks(ticks=100) -> success [T 22.75 P 9.56 B 18.83]
t=2999 A0 observe() -> ok [T 22.75 P 9.56 B 18.83]
t=2999 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.75 P 9.55 B 18.83]
t=3000 A0 advance_ticks(ticks=15) -> success [T 22.69 P 9.46 B 18.80]
t=3015 A1 observe() -> ok [T 22.69 P 9.46 B 18.80]
t=3015 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.69 P 9.45 B 18.80]
t=3016 A1 observe() -> ok [T 22.69 P 9.45 B 18.80]
t=3016 A0 advance_ticks(ticks=270) -> success [T 21.68 P 7.79 B 18.33]
t=3286 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 21.67 P 7.79 B 18.33]
t=3287 A0 advance_ticks(ticks=30) -> success [T 21.56 P 7.60 B 18.28]
t=3317 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.56 P 7.59 B 18.28]
t=3318 A1 observe() -> ok [T 24.56 P 7.59 B 18.28]
t=3318 A0 observe() -> ok [T 24.56 P 7.59 B 18.28]
t=3318 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.55 P 7.59 B 18.28]
t=3319 A1 observe() -> ok [T 24.55 P 7.59 B 18.28]
t=3319 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 24.55 P 7.58 B 18.28]
t=3320 A1 advance_ticks(ticks=180) -> pending [T 23.88 P 6.48 B 17.97]
t=3500 A1 advance_ticks(ticks=10) -> success [T 23.84 P 6.41 B 17.95]
t=3510 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 23.83 P 6.41 B 17.95]
t=3511 A0 observe() -> ok [T 23.83 P 6.41 B 17.95]
t=3511 A1 observe() -> ok [T 23.83 P 6.41 B 17.95]
t=3511 A1 advance_ticks(ticks=20) -> success [T 23.76 P 6.29 B 17.91]
t=3531 A0 observe() -> ok [T 23.76 P 6.29 B 17.91]
t=3531 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.76 P 6.28 B 17.91]
t=3532 A0 observe() -> ok [T 23.76 P 6.28 B 17.91]
t=3532 A0 wait_for(max_ticks=100) -> success [T 23.55 P 5.93 B 17.81]
t=3588 A0 observe() -> ok [T 23.55 P 5.93 B 17.81]
t=3588 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.54 P 5.93 B 17.81]
t=3589 A1 observe() -> ok [T 23.54 P 5.93 B 17.81]
t=3589 A0 advance_ticks(ticks=15) -> success [T 23.49 P 5.84 B 17.79]
t=3604 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.48 P 5.83 B 17.78]
t=3605 A1 observe() -> ok [T 23.48 P 5.83 B 17.78]
t=3605 A0 advance_ticks(ticks=100) -> pending [T 23.11 P 5.21 B 17.61]
t=3705 A0 advance_ticks(ticks=130) -> pending [T 22.62 P 4.42 B 17.39]
t=3835 A1 observe() -> ok [T 22.62 P 4.42 B 17.39]
t=3835 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.62 P 4.41 B 17.39]
t=3836 A0 observe() -> ok [T 22.62 P 4.41 B 17.39]
t=3836 A0 advance_ticks(ticks=30) -> pending [T 22.50 P 4.22 B 17.33]
t=3866 A1 observe() -> ok [T 22.50 P 4.22 B 17.33]
t=3866 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.50 P 7.22 B 17.33]
t=3867 A0 observe() -> ok [T 22.50 P 7.22 B 17.33]
t=3867 A0 advance_ticks(ticks=10) -> success [T 22.46 P 7.16 B 17.32]
t=3877 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.46 P 7.15 B 17.31]
t=3878 A1 observe() -> ok [T 22.46 P 7.15 B 17.31]
t=3878 A0 observe() -> ok [T 22.46 P 7.15 B 17.31]
t=3878 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.45 P 7.14 B 17.31]
t=3879 A0 observe() -> ok [T 22.45 P 7.14 B 17.31]
t=3879 A0 wait_for(max_ticks=40) -> success [T 22.35 P 6.97 B 17.26]
t=3908 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.34 P 6.96 B 17.26]
t=3909 A1 observe() -> ok [T 25.34 P 6.96 B 17.26]
t=3909 A0 observe() -> ok [T 25.34 P 6.96 B 17.26]
t=3909 A1 wait_for(max_ticks=400) -> success [T 24.45 P 5.49 B 16.85]
t=4148 A1 observe() -> ok [T 24.45 P 5.49 B 16.85]
t=4148 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.44 P 5.48 B 16.85]
t=4149 A0 observe() -> ok [T 24.44 P 5.48 B 16.85]
t=4149 A1 wait_for(max_ticks=100) -> success [T 24.39 P 5.39 B 16.82]
t=4164 A0 observe() -> ok [T 24.39 P 5.39 B 16.82]
t=4164 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.38 P 5.39 B 16.82]
t=4165 A0 observe() -> ok [T 24.38 P 5.39 B 16.82]
t=4165 A1 wait_for(max_ticks=400) -> success [T 23.37 P 3.73 B 16.35]
t=4434 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.37 P 3.73 B 16.35]
t=4435 A1 wait_for(max_ticks=100) -> success [T 23.26 P 3.54 B 16.30]
t=4465 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.25 P 3.53 B 16.30]
t=4466 A0 observe() -> ok [T 26.25 P 3.53 B 16.30]
t=4466 A1 observe() -> ok [T 26.25 P 3.53 B 16.30]
t=4466 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 26.25 P 3.53 B 16.30]
t=4467 A0 observe() -> ok [T 26.25 P 3.53 B 16.30]
t=4467 A1 wait_for(max_ticks=300) -> success [T 25.65 P 2.54 B 16.02]
t=4627 A0 observe() -> ok [T 25.65 P 2.54 B 16.02]
t=4627 A1 observe() -> ok [T 25.65 P 2.54 B 16.02]
t=4627 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 25.65 P 2.54 B 16.02]
t=4628 A0 observe() -> ok [T 25.65 P 2.54 B 16.02]
t=4628 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.64 P 2.53 B 16.02]
t=4629 A0 wait_for(max_ticks=300) -> success [T 24.93 P 1.36 B 15.69]
t=4819 A1 observe() -> ok [T 24.93 P 1.36 B 15.69]
t=4819 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.93 P 1.36 B 15.69]
t=4820 A1 observe() -> ok [T 24.93 P 1.36 B 15.69]
t=4820 A0 wait_for(max_ticks=30) -> success [T 24.87 P 1.27 B 15.66]
t=4835 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.87 P 1.26 B 15.66]
t=4836 A1 observe() -> ok [T 24.87 P 1.26 B 15.66]
t=4836 A0 observe() -> ok [T 24.87 P 1.26 B 15.66]
t=4836 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.86 P 1.25 B 15.66]
t=4837 A0 observe() -> ok [T 24.86 P 1.25 B 15.66]
t=4837 A0 wait_for(max_ticks=500) -> success [T 24.15 P 0.09 B 15.33]
t=5026 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.15 P 0.08 B 15.33]
t=5027 A0 wait_for(max_ticks=100) -> success [T 23.98 P 0.00 B 15.26]
t=5071 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.98 P 2.99 B 15.25]
t=5072 A1 observe() -> ok [T 23.98 P 2.99 B 15.25]
t=5072 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.98 P 2.99 B 15.25]
t=5073 A1 wait_for(max_ticks=100) -> success [T 23.86 P 2.80 B 15.20]
t=5103 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.86 P 2.80 B 15.20]
t=5104 A0 observe() -> ok [T 25.86 P 2.80 B 15.20]
t=5104 A1 observe() -> ok [T 25.86 P 2.80 B 15.20]
t=5104 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.86 P 2.79 B 15.20]
t=5105 A1 observe() -> ok [T 25.86 P 2.79 B 15.20]
t=5105 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.85 P 2.78 B 15.20]
t=5106 A0 wait_for(max_ticks=500) -> success [T 24.85 P 1.14 B 14.73]
t=5374 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.84 P 1.13 B 14.73]
t=5375 A1 observe() -> ok [T 24.84 P 1.13 B 14.73]
t=5375 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.84 P 1.12 B 14.73]
t=5376 A1 wait_for(max_ticks=30) -> success [T 24.78 P 1.03 B 14.70]
t=5391 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.78 P 1.03 B 14.70]
t=5392 A0 observe() -> ok [T 24.78 P 1.03 B 14.70]
t=5392 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.78 P 1.02 B 14.70]
t=5393 A0 advance_ticks(ticks=268) -> pending [T 23.77 P 0.00 B 14.24]
t=5661 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.77 P 0.00 B 14.24]
t=5662 A0 advance_ticks(ticks=59) -> pending [T 23.55 P 0.00 B 14.13]
t=5721 A0 advance_ticks(ticks=31) -> pending [T 23.43 P 0.00 B 14.08]
t=5752 A0 wait_for(max_ticks=100) -> success [T 23.32 P 0.00 B 14.03]
t=5781 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 26.32 P 0.00 B 14.03]
t=5782 A1 observe() -> ok [T 26.32 P 0.00 B 14.03]
t=5782 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.31 P 0.00 B 14.03]
t=5783 A1 advance_ticks(ticks=59) -> pending [T 26.09 P 0.00 B 13.93]
t=5842 A1 advance_ticks(ticks=30) -> pending [T 25.98 P 0.00 B 13.87]
t=5872 A1 advance_ticks(ticks=15) -> pending [T 25.92 P 0.00 B 13.85]
t=5887 A1 advance_ticks(ticks=8) -> pending [T 25.89 P 0.00 B 13.83]
t=5895 A1 advance_ticks(ticks=4) -> pending [T 25.88 P 0.00 B 13.83]
t=5899 A1 advance_ticks(ticks=2) -> success [T 25.87 P 0.00 B 13.82]
t=5901 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.87 P 2.99 B 13.82]
t=5902 A0 observe() -> ok [T 25.87 P 2.99 B 13.82]
t=5902 A1 observe() -> ok [T 25.87 P 2.99 B 13.82]
t=5902 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 25.86 P 2.99 B 13.82]
t=5903 A1 observe() -> ok [T 25.86 P 2.99 B 13.82]
t=5903 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.86 P 2.98 B 13.82]
t=5904 A0 advance_ticks(ticks=180) -> pending [T 25.19 P 1.87 B 13.51]
t=6084 A0 observe() -> ok [T 25.19 P 1.87 B 13.51]
t=6084 A1 observe() -> ok [T 25.19 P 1.87 B 13.51]
t=6084 A0 advance_ticks(ticks=100) -> success [T 24.81 P 1.26 B 13.34]
t=6184 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.81 P 1.25 B 13.33]
t=6185 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 24.80 P 1.25 B 13.33]
t=6186 A0 advance_ticks(ticks=15) -> success [T 24.75 P 1.15 B 13.31]
t=6201 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.74 P 1.15 B 13.30]
t=6202 A0 advance_ticks(ticks=170) -> pending [T 24.11 P 0.10 B 13.01]
t=6372 A1 observe() -> ok [T 24.11 P 0.10 B 13.01]
t=6372 A0 observe() -> ok [T 24.11 P 0.10 B 13.01]
t=6372 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.10 P 0.10 B 13.01]
t=6373 A0 observe() -> ok [T 24.10 P 0.10 B 13.01]
t=6373 A0 advance_ticks(ticks=160) -> success [T 23.50 P 0.00 B 12.73]
t=6533 A1 observe() -> ok [T 23.50 P 0.00 B 12.73]
t=6533 A1 advance_ticks(ticks=30) -> success [T 23.39 P 0.00 B 12.68]
t=6563 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 23.39 P 0.00 B 12.68]
t=6564 A1 wait_for(max_ticks=100) -> pending [T 23.01 P 0.00 B 12.51]
t=6664 A1 advance_ticks(ticks=10) -> pending [T 22.97 P 0.00 B 12.49]
t=6674 A1 advance_ticks(ticks=5) -> pending [T 22.95 P 0.00 B 12.48]
t=6679 A1 advance_ticks(ticks=3) -> pending [T 22.94 P 0.00 B 12.48]
t=6682 A1 advance_ticks(ticks=1) -> success [T 22.94 P 0.00 B 12.47]
t=6683 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.94 P 2.99 B 12.47]
t=6684 A0 observe() -> ok [T 22.94 P 2.99 B 12.47]
t=6684 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.93 P 2.99 B 12.47]
t=6685 A0 advance_ticks(ticks=30) -> success [T 22.82 P 2.80 B 12.42]
t=6715 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.82 P 2.80 B 12.42]
t=6716 A1 observe() -> ok [T 25.82 P 2.80 B 12.42]
t=6716 A0 observe() -> ok [T 25.82 P 2.80 B 12.42]
t=6716 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 25.81 P 2.79 B 12.42]
t=6717 A0 observe() -> ok [T 25.81 P 2.79 B 12.42]
t=6717 A1 advance_ticks(ticks=180) -> pending [T 25.14 P 1.68 B 12.11]
t=6897 A1 advance_ticks(ticks=10) -> success [T 25.10 P 1.62 B 12.09]
t=6907 A1 observe() -> ok [T 25.10 P 1.62 B 12.09]
t=6907 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 25.10 P 1.62 B 12.09]
t=6908 A1 advance_ticks(ticks=15) -> success [T 25.04 P 1.52 B 12.06]
t=6923 A0 observe() -> ok [T 25.04 P 1.52 B 12.06]
t=6923 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.04 P 1.52 B 12.06]
t=6924 A0 observe() -> ok [T 25.04 P 1.52 B 12.06]
t=6924 A1 advance_ticks(ticks=190) -> success [T 24.32 P 0.35 B 11.73]
t=7114 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.32 P 0.34 B 11.73]
t=7115 A1 wait_for(max_ticks=100) -> success [T 24.21 P 0.16 B 11.68]
t=7145 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.20 P 3.15 B 11.68]
t=7146 A0 observe() -> ok [T 24.20 P 3.15 B 11.68]
t=7146 A1 observe() -> ok [T 24.20 P 3.15 B 11.68]
t=7146 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.20 P 3.15 B 11.67]
t=7147 A1 observe() -> ok [T 24.20 P 3.15 B 11.67]
t=7147 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.20 P 3.14 B 11.67]
t=7148 A0 advance_ticks(ticks=270) -> success [T 23.18 P 1.48 B 11.21]
t=7418 A0 observe() -> ok [T 23.18 P 1.48 B 11.21]
t=7418 A1 observe() -> ok [T 23.18 P 1.48 B 11.21]
t=7418 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.18 P 1.47 B 11.21]
t=7419 A0 advance_ticks(ticks=15) -> success [T 23.12 P 1.38 B 11.18]
t=7434 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.12 P 1.38 B 11.18]
t=7435 A0 advance_ticks(ticks=270) -> success [T 22.11 P 0.00 B 10.71]
t=7705 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.10 P 0.00 B 10.71]
t=7706 A0 advance_ticks(ticks=59) -> pending [T 21.88 P 0.00 B 10.61]
t=7765 A0 advance_ticks(ticks=31) -> pending [T 21.77 P 0.00 B 10.55]
t=7796 A0 advance_ticks(ticks=15) -> pending [T 21.71 P 0.00 B 10.53]
t=7811 A0 advance_ticks(ticks=8) -> pending [T 21.68 P 0.00 B 10.52]
t=7819 A0 advance_ticks(ticks=4) -> pending [T 21.66 P 0.00 B 10.51]
t=7823 A0 advance_ticks(ticks=2) -> success [T 21.66 P 0.00 B 10.50]
t=7825 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.65 P 0.00 B 10.50]
t=7826 A1 observe() -> ok [T 24.65 P 0.00 B 10.50]
t=7826 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 24.65 P 0.00 B 10.50]
t=7827 A1 wait_for(max_ticks=30) -> success [T 24.59 P 0.00 B 10.48]
t=7842 A0 observe() -> ok [T 24.59 P 0.00 B 10.48]
t=7842 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 24.59 P 0.00 B 10.47]
t=7843 A0 observe() -> ok [T 24.59 P 0.00 B 10.47]
t=7843 A0 advance_ticks(ticks=200) -> finished [T 24.04 P 0.00 B 10.22]
