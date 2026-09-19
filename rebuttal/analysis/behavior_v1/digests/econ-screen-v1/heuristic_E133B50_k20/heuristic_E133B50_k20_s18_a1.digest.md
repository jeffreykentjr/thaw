## H. HEADER
t=0-17287 unit_id=econ-screen-v1/heuristic_E133B50_k20/s18_a1 controller=heuristic condition=heuristic_E133B50_k20 config=econ_m133_b50_1x arm=k20 K=20 jitter_cv=0.5 seed=18
t=0-17287 outcome=loss survival=17287/18000 realized_gap=33.48 cv=1.26 dispatches=517 log_steps=446 deposits(bin)=134
t=0-17287 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-17287 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-17287 digest_version=1.1 est_tokens=7810 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=33 B=15 (OBS t=2001) I=100.0
t=3600 20% T=17 P=20 B=28 (OBS t=3500) I=100.0
t=5400 30% T=15 P=28 B=23 (OBS t=5528) I=100.0
t=7200 40% T=24 P=16 B=20 (OBS t=7000) I=100.0
t=9000 50% T=14 P=15 B=27 (OBS t=9008) I=100.0
t=10800 60% T=13 P=10 B=27 (OBS t=11004) I=100.0
t=12600 70% T=8 P=6 B=23 (OBS t=12508) I=100.0
t=14400 80% T=4 P=1 B=19 (OBS t=14528) I=83.0
t=16200 90% T=4 P=0 B=15 (OBS t=16013) I=41.0
t=1505 power first <= 25% (controller critical= readout)
t=9270 thermal first <= 25% (controller critical= readout)
t=10223 power first <= 10% (controller critical= readout)
t=13321 power first <= 0% (controller critical= readout)
t=14650 thermal first <= 10% (controller critical= readout)
t=15361 thermal first <= 0% (controller critical= readout)
t=13294 integrity first < 100 (99.90)
t=17287 integrity floor 0.00
t=17287 DEATH killing lane (last critical readout): thermal (0% at t=17279)

## T. TRIP/CYCLE TABLE
t=21-875 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 250t in 5 spans
t=875-1863 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 253t in 4 spans
t=1863-3070 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 247t in 5 spans
t=3070-4020 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 267t in 5 spans
t=4020-5054 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 250t in 5 spans
t=5054-5966 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 192t in 4 spans
t=5966-6867 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 214t in 4 spans
t=6867-7828 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 253t in 4 spans
t=7828-9080 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 333t in 5 spans
t=9080-10039 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 300t in 5 spans
t=10039-11024 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 237t in 4 spans
t=11024-11893 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 228t in 5 spans
t=11893-12761 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 194t in 4 spans
t=12761-13834 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 241t in 4 spans
t=13834-14913 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 319t in 5 spans
t=14913-15433 A0.C16 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 89t in 1 spans
t=15433-16192 A0.C17 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 111t in 3 spans
t=16192-17137 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 252t in 5 spans
t=17137-17288 A0.C19 Z0>Z2 120t | gather x1 Z2(T)
t=0-17287 A0 SUMMARY cycles=19 gathers/trip={1: 2, 2: 1, 4: 16} zone_lanes={'T': 28, 'P': 32, 'B/T': 8} mean_cycle=909t idle=4230t (24.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 18, 'process': 67, 'deposit': 67}
t=47-917 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 5 spans
t=917-1911 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 293t in 5 spans
t=1911-3126 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 289t in 5 spans
t=3126-4059 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 252t in 4 spans
t=4059-5077 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 237t in 5 spans
t=5077-6016 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 208t in 4 spans
t=6016-6898 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 213t in 4 spans
t=6898-7862 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 253t in 4 spans
t=7862-9093 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 286t in 5 spans
t=9093-10061 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 295t in 5 spans
t=10061-10918 A1.C11 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 201t in 3 spans
t=10918-11814 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 211t in 4 spans
t=11814-12725 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 224t in 4 spans
t=12725-13784 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 228t in 4 spans
t=13784-14833 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 261t in 5 spans
t=14833-15601 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 84t in 2 spans
t=15601-16590 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 177t in 4 spans
t=16590-17288 A1.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1
t=0-17287 A1 SUMMARY cycles=18 gathers/trip={3: 1, 4: 17} zone_lanes={'T': 32, 'P': 31, 'B/T': 8} mean_cycle=958t idle=4003t (23.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 71, 'noop': 18, 'process': 68, 'deposit': 67}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=13294-13463 E.2 integrity 100.0->83.0 (declining)
t=13321 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=15361 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=15781-16323 E.5 integrity 83.0->28.7 (declining)
t=17002-17287 E.6 integrity 28.7->0.0 (declining)
t=17288 E.7 end of metrics log outcome=loss
t=16745-17287 TERMINAL SEGMENT (last 15 logged steps):
t=16745 A0 noop critical=thermal(3%) energy=91
t=16778 A0 process critical=thermal(2%) energy=95
t=16798 A1 gather critical=thermal(2%) energy=99
t=16825 A0 deposit critical=thermal(2%) energy=100
t=16847 A1 gather critical=thermal(2%) energy=98
t=16852 A0 process critical=thermal(1%) energy=100
t=16876 A1 gather critical=thermal(1%) energy=97
t=16903 A0 deposit critical=thermal(1%) energy=100
t=16973 A0 process critical=thermal(0%) energy=100
t=17020 A0 deposit critical=thermal(0%) energy=100
t=17054 A0 process critical=thermal(0%) energy=100
t=17085 A0 deposit critical=thermal(0%) energy=100
t=17245 A1 noop critical=thermal(0%) energy=90
t=17246 A1 process critical=thermal(0%) energy=90
t=17279 A0 gather critical=thermal(0%) energy=94

## C. CONTROLLER TURN USE
t=0-1800 log_steps=52 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 14} bin_action_starts=40 | per-agent A0:26 A1:26
t=1800-3600 log_steps=36 {'deposit': 10, 'gather': 16, 'noop': 2, 'process': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=3600-5400 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=38 | per-agent A0:26 A1:26
t=5400-7200 log_steps=51 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 15} bin_action_starts=40 | per-agent A0:26 A1:25
t=7200-9000 log_steps=43 {'gather': 9, 'noop': 4, 'process': 16, 'deposit': 14} bin_action_starts=30 | per-agent A0:21 A1:22
t=9000-10800 log_steps=45 {'deposit': 14, 'gather': 15, 'noop': 4, 'process': 12} bin_action_starts=35 | per-agent A0:23 A1:22
t=10800-12600 log_steps=52 {'process': 16, 'deposit': 16, 'gather': 16, 'noop': 4} bin_action_starts=40 | per-agent A0:26 A1:26
t=12600-14400 log_steps=40 {'process': 11, 'deposit': 11, 'gather': 16, 'noop': 2} bin_action_starts=35 | per-agent A0:21 A1:19
t=14400-16200 log_steps=48 {'noop': 6, 'process': 16, 'deposit': 15, 'gather': 11} bin_action_starts=35 | per-agent A0:20 A1:28
t=16200-18000 log_steps=27 {'deposit': 8, 'process': 8, 'gather': 9, 'noop': 2} bin_action_starts=21 | per-agent A0:14 A1:13
t=0-17287 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:1 6000:1 7000:1 8000:1 9000:1 11000:1 12000:1 14000:1 15000:1 16000:1
t=0-17287 gathers in a zone not serving the critical lane at dispatch: 6/139

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=27 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=100
t=181 A0 gather critical=thermal(38%) energy=99
t=209 A1 gather critical=thermal(38%) energy=100
t=226 A0 gather critical=thermal(38%) energy=98
t=238 A1 gather critical=thermal(38%) energy=99
t=250 A0 gather critical=thermal(38%) energy=97
t=254 A1 gather critical=thermal(37%) energy=98
t=292 A1 gather critical=thermal(37%) energy=97
t=485 A0 noop critical=thermal(35%) energy=90
t=513 A1 noop critical=thermal(35%) energy=91
t=560 A0 process critical=thermal(34%) energy=100
t=581 A1 process critical=thermal(34%) energy=100
t=604 A0 deposit critical=thermal(34%) energy=100
t=640 A0 process critical=biofilter(37%) energy=100
t=647 A1 deposit critical=biofilter(37%) energy=100
t=664 A1 process critical=biofilter(37%) energy=100
t=683 A0 deposit critical=biofilter(37%) energy=100
t=696 A0 process critical=biofilter(37%) energy=100
t=711 A1 deposit critical=biofilter(37%) energy=100
t=740 A1 process critical=biofilter(37%) energy=100
t=768 A0 deposit critical=biofilter(36%) energy=100
t=793 A0 process critical=biofilter(36%) energy=100
t=810 A1 deposit critical=biofilter(36%) energy=100
t=824 A1 process critical=biofilter(36%) energy=100
t=831 A0 deposit critical=biofilter(36%) energy=100
t=881 A1 deposit critical=power(36%) energy=100
t=1072 A0 gather critical=power(32%) energy=100
t=1098 A1 gather critical=power(32%) energy=100
t=1107 A0 gather critical=power(32%) energy=100
t=1132 A1 gather critical=power(31%) energy=100
t=1155 A0 gather critical=power(31%) energy=99
t=1177 A1 gather critical=power(31%) energy=99
t=1200 A0 gather critical=power(30%) energy=99
t=1213 A1 gather critical=power(30%) energy=99
t=1455 A0 noop critical=power(26%) energy=91
t=1478 A1 noop critical=power(26%) energy=91
t=1492 A0 process critical=power(26%) energy=97
t=1505 A1 process critical=power(25%) energy=95
t=1529 A0 deposit critical=power(25%) energy=100
t=1537 A0 process critical=power(31%) energy=100
t=1566 A1 deposit critical=power(30%) energy=100
t=1592 A1 process critical=biofilter(33%) energy=100
t=1619 A0 deposit critical=biofilter(33%) energy=100
t=1644 A0 process critical=biofilter(32%) energy=100
t=1657 A1 deposit critical=biofilter(32%) energy=100
t=1700 A1 process critical=biofilter(32%) energy=100
t=1743 A0 deposit critical=biofilter(32%) energy=100
t=1761 A1 deposit critical=biofilter(32%) energy=100
t=1781 A0 process critical=biofilter(32%) energy=100
t=1796 A1 process critical=biofilter(32%) energy=100
t=1814 A0 deposit critical=biofilter(32%) energy=100
t=1877 A1 deposit critical=biofilter(31%) energy=100
t=2124 A0 gather critical=biofilter(30%) energy=100
t=2152 A0 gather critical=biofilter(30%) energy=99
t=2187 A1 gather critical=biofilter(30%) energy=100
t=2223 A0 gather critical=biofilter(30%) energy=99
t=2239 A1 gather critical=biofilter(30%) energy=99
t=2258 A0 gather critical=biofilter(30%) energy=98
t=2281 A1 gather critical=biofilter(30%) energy=99
t=2313 A1 gather critical=biofilter(29%) energy=98
t=2683 A0 noop critical=biofilter(28%) energy=94
t=2697 A1 noop critical=biofilter(28%) energy=92
t=2709 A0 process critical=biofilter(28%) energy=97
t=2735 A1 process critical=biofilter(27%) energy=98
t=2758 A0 deposit critical=biofilter(27%) energy=100
t=2779 A0 process critical=biofilter(31%) energy=100
t=2799 A1 deposit critical=biofilter(31%) energy=100
t=2835 A1 process critical=biofilter(35%) energy=100
t=2847 A0 deposit critical=biofilter(35%) energy=100
t=2874 A0 process critical=biofilter(39%) energy=100
t=2896 A1 deposit critical=biofilter(39%) energy=100
t=2915 A1 process critical=thermal(39%) energy=100
t=2942 A0 deposit critical=thermal(39%) energy=100
t=2965 A0 process critical=thermal(38%) energy=100
t=2990 A1 deposit critical=thermal(38%) energy=100
t=3005 A1 process critical=thermal(38%) energy=100
t=3015 A0 deposit critical=thermal(38%) energy=100
t=3082 A1 deposit critical=thermal(37%) energy=100
t=3242 A0 gather critical=thermal(36%) energy=100
t=3280 A1 gather critical=thermal(35%) energy=100
t=3323 A0 gather critical=thermal(35%) energy=99
t=3351 A1 gather critical=thermal(34%) energy=99
t=3376 A0 gather critical=thermal(34%) energy=98
t=3382 A1 gather critical=thermal(34%) energy=98
t=3399 A0 gather critical=thermal(34%) energy=97
t=3400 A1 gather critical=thermal(34%) energy=97
t=3613 A0 noop critical=thermal(32%) energy=91
t=3643 A1 noop critical=thermal(32%) energy=92
t=3660 A0 process critical=thermal(31%) energy=97
t=3667 A1 process critical=thermal(31%) energy=95
t=3713 A0 deposit critical=thermal(31%) energy=100
t=3742 A1 deposit critical=thermal(35%) energy=100
t=3773 A0 process critical=power(36%) energy=100
t=3798 A1 process critical=power(36%) energy=100
t=3819 A0 deposit critical=power(35%) energy=100
t=3837 A0 process critical=power(35%) energy=100
t=3846 A1 deposit critical=power(35%) energy=100
t=3876 A1 process critical=power(34%) energy=100
t=3897 A0 deposit critical=power(34%) energy=100
t=3928 A0 process critical=power(34%) energy=100
t=3943 A1 deposit critical=power(33%) energy=100
t=3962 A1 process critical=power(33%) energy=100
t=3987 A0 deposit critical=power(33%) energy=100
t=4020 A1 deposit critical=power(32%) energy=100
t=4222 A0 gather critical=power(29%) energy=100
t=4257 A1 gather critical=power(28%) energy=100
t=4278 A0 gather critical=power(28%) energy=100
t=4307 A1 gather critical=power(27%) energy=100
t=4318 A0 gather critical=power(27%) energy=99
t=4339 A1 gather critical=power(27%) energy=99
t=4365 A0 gather critical=power(26%) energy=99
t=4417 A1 gather critical=power(26%) energy=99
t=4664 A0 noop critical=power(22%) energy=91
t=4700 A1 noop critical=power(21%) energy=93
t=4717 A0 process critical=power(21%) energy=98
t=4744 A1 process critical=power(20%) energy=99
t=4762 A0 deposit critical=power(20%) energy=100
t=4788 A0 process critical=power(25%) energy=100
t=4813 A1 deposit critical=power(25%) energy=100
t=4826 A1 process critical=power(31%) energy=100
t=4860 A0 deposit critical=power(30%) energy=100
t=4874 A1 deposit critical=power(36%) energy=100
t=4875 A0 process critical=thermal(37%) energy=100
t=4890 A1 process critical=thermal(37%) energy=100
t=4908 A0 deposit critical=thermal(37%) energy=100
t=4930 A0 process critical=thermal(37%) energy=100
t=4948 A1 deposit critical=thermal(37%) energy=100
t=4965 A1 process critical=thermal(36%) energy=100
t=5009 A0 deposit critical=thermal(36%) energy=100
t=5017 A1 deposit critical=thermal(36%) energy=100
t=5218 A0 gather critical=thermal(34%) energy=100
t=5245 A1 gather critical=thermal(34%) energy=100
t=5259 A0 gather critical=thermal(33%) energy=99
t=5282 A1 gather critical=thermal(33%) energy=99
t=5308 A0 gather critical=thermal(33%) energy=98
t=5325 A1 gather critical=thermal(33%) energy=98
t=5346 A0 gather critical=thermal(33%) energy=97
t=5372 A1 gather critical=thermal(32%) energy=97
t=5621 A0 noop critical=thermal(30%) energy=94
t=5646 A1 noop critical=thermal(30%) energy=92
t=5665 A0 process critical=thermal(29%) energy=100
t=5676 A1 process critical=thermal(29%) energy=97
t=5705 A0 deposit critical=thermal(29%) energy=100
t=5708 A0 process critical=thermal(31%) energy=100
t=5718 A1 deposit critical=thermal(31%) energy=100
t=5742 A1 process critical=thermal(33%) energy=100
t=5754 A0 deposit critical=thermal(32%) energy=100
t=5773 A0 process critical=thermal(34%) energy=100
t=5818 A1 deposit critical=thermal(34%) energy=100
t=5839 A0 deposit critical=thermal(36%) energy=100
t=5870 A1 process critical=thermal(37%) energy=100
t=5882 A0 process critical=thermal(37%) energy=100
t=5907 A1 deposit critical=thermal(37%) energy=100
t=5922 A1 process critical=thermal(39%) energy=100
t=5941 A0 deposit critical=thermal(39%) energy=100
t=5969 A1 deposit critical=thermal(40%) energy=100
t=6120 A0 gather critical=thermal(41%) energy=100
t=6149 A0 gather critical=thermal(41%) energy=99
t=6185 A1 gather critical=thermal(40%) energy=100
t=6199 A0 gather critical=thermal(40%) energy=98
t=6229 A1 gather critical=thermal(40%) energy=99
t=6243 A0 gather critical=thermal(40%) energy=97
t=6268 A1 gather critical=thermal(39%) energy=98
t=6309 A1 gather critical=thermal(39%) energy=97
t=6509 A0 noop critical=thermal(37%) energy=92
t=6513 A0 process critical=thermal(37%) energy=93
t=6542 A1 noop critical=thermal(37%) energy=92
t=6545 A1 process critical=thermal(37%) energy=93
t=6584 A0 deposit critical=thermal(36%) energy=100
t=6613 A1 deposit critical=power(38%) energy=100
t=6626 A0 process critical=power(37%) energy=100
t=6627 A1 process critical=power(37%) energy=100
t=6669 A0 deposit critical=power(37%) energy=100
t=6693 A1 deposit critical=power(36%) energy=100
t=6708 A0 process critical=power(36%) energy=100
t=6743 A1 process critical=power(35%) energy=100
t=6760 A0 deposit critical=power(35%) energy=100
t=6785 A0 process critical=power(35%) energy=100
t=6793 A1 deposit critical=power(35%) energy=100
t=6806 A1 process critical=power(34%) energy=100
t=6823 A0 deposit critical=power(34%) energy=100
t=6855 A1 deposit critical=power(34%) energy=100
t=7040 A0 gather critical=power(31%) energy=100
t=7072 A0 gather critical=power(30%) energy=100
t=7096 A1 gather critical=power(30%) energy=100
t=7124 A0 gather critical=power(29%) energy=99
t=7143 A1 gather critical=power(29%) energy=100
t=7157 A0 gather critical=power(29%) energy=99
t=7178 A1 gather critical=power(28%) energy=99
t=7214 A1 gather critical=power(28%) energy=99
t=7418 A0 noop critical=power(24%) energy=91
t=7435 A0 process critical=power(24%) energy=93
t=7457 A1 noop critical=power(24%) energy=90
t=7469 A1 process critical=power(24%) energy=92
t=7493 A0 deposit critical=power(23%) energy=100
t=7515 A0 process critical=power(29%) energy=100
t=7528 A1 deposit critical=power(29%) energy=100
t=7549 A1 process critical=power(34%) energy=100
t=7567 A0 deposit critical=power(34%) energy=100
t=7599 A0 process critical=biofilter(37%) energy=100
t=7626 A1 deposit critical=biofilter(37%) energy=100
t=7658 A1 process critical=biofilter(37%) energy=100
t=7672 A0 deposit critical=biofilter(37%) energy=100
t=7704 A0 process critical=biofilter(37%) energy=100
t=7743 A1 deposit critical=biofilter(36%) energy=100
t=7762 A0 deposit critical=biofilter(36%) energy=100
t=7781 A1 process critical=biofilter(36%) energy=100
t=7835 A1 deposit critical=biofilter(36%) energy=100
t=8081 A0 gather critical=biofilter(35%) energy=100
t=8107 A0 gather critical=biofilter(35%) energy=99
t=8147 A1 gather critical=biofilter(35%) energy=100
t=8162 A0 gather critical=biofilter(34%) energy=99
t=8192 A1 gather critical=biofilter(34%) energy=99
t=8209 A0 gather critical=biofilter(34%) energy=98
t=8227 A1 gather critical=biofilter(34%) energy=99
t=8283 A1 gather critical=biofilter(34%) energy=98
t=8607 A0 noop critical=thermal(32%) energy=91
t=8635 A0 process critical=thermal(32%) energy=95
t=8667 A1 noop critical=thermal(31%) energy=93
t=8691 A0 deposit critical=thermal(31%) energy=100
t=8712 A1 process critical=thermal(31%) energy=99
t=8746 A0 process critical=thermal(31%) energy=100
t=8788 A1 deposit critical=thermal(30%) energy=100
t=8789 A0 deposit critical=thermal(30%) energy=100
t=8808 A1 process critical=thermal(30%) energy=100
t=8843 A0 process critical=thermal(30%) energy=100
t=8858 A1 deposit critical=thermal(29%) energy=100
t=8890 A1 process critical=thermal(29%) energy=100
t=8933 A0 deposit critical=thermal(29%) energy=100
t=8955 A1 deposit critical=thermal(28%) energy=100
t=8978 A0 process critical=thermal(28%) energy=100
t=8981 A1 process critical=thermal(28%) energy=100
t=9034 A0 deposit critical=thermal(28%) energy=100
t=9044 A1 deposit critical=thermal(28%) energy=100
t=9223 A0 gather critical=thermal(26%) energy=100
t=9245 A1 gather critical=thermal(26%) energy=100
t=9270 A0 gather critical=thermal(25%) energy=99
t=9288 A1 gather critical=thermal(25%) energy=99
t=9297 A0 gather critical=thermal(25%) energy=98
t=9320 A1 gather critical=thermal(25%) energy=98
t=9352 A0 gather critical=thermal(24%) energy=97
t=9376 A1 gather critical=power(24%) energy=97
t=9599 A0 noop critical=power(21%) energy=90
t=9626 A1 noop critical=power(20%) energy=91
t=9646 A0 process critical=power(20%) energy=97
t=9679 A1 process critical=power(19%) energy=99
t=9700 A0 deposit critical=power(19%) energy=100
t=9709 A0 process critical=power(19%) energy=100
t=9717 A1 deposit critical=power(19%) energy=100
t=9751 A1 process critical=power(18%) energy=100
t=9763 A0 deposit critical=power(18%) energy=100
t=9775 A0 process critical=power(18%) energy=100
t=9786 A1 deposit critical=power(18%) energy=100
t=9829 A1 process critical=power(17%) energy=100
t=9866 A0 deposit critical=power(16%) energy=100
t=9901 A1 deposit critical=power(16%) energy=100
t=9913 A0 process critical=power(15%) energy=100
t=9954 A1 process critical=power(15%) energy=100
t=9989 A0 deposit critical=power(14%) energy=100
t=10013 A1 deposit critical=power(14%) energy=100
t=10223 A0 gather critical=power(10%) energy=100
t=10263 A1 gather critical=power(10%) energy=100
t=10269 A0 gather critical=power(10%) energy=100
t=10284 A1 gather critical=power(9%) energy=100
t=10322 A0 gather critical=power(9%) energy=99
t=10342 A1 gather critical=power(8%) energy=99
t=10347 A0 gather critical=power(8%) energy=99
t=10586 A1 noop critical=power(4%) energy=91
t=10607 A1 process critical=power(4%) energy=94
t=10623 A0 noop critical=power(4%) energy=92
t=10647 A0 process critical=power(3%) energy=95
t=10682 A1 deposit critical=power(3%) energy=100
t=10711 A0 deposit critical=power(8%) energy=100
t=10734 A1 process critical=power(14%) energy=100
t=10741 A0 process critical=power(14%) energy=100
t=10775 A1 deposit critical=power(13%) energy=100
t=10799 A0 deposit critical=power(15%) energy=100
t=10820 A1 process critical=power(17%) energy=100
t=10836 A0 process critical=power(16%) energy=100
t=10860 A1 deposit critical=power(16%) energy=100
t=10905 A0 deposit critical=power(17%) energy=100
t=10928 A0 process critical=power(19%) energy=100
t=10975 A0 deposit critical=power(18%) energy=100
t=11093 A1 gather critical=power(18%) energy=100
t=11118 A1 gather critical=power(18%) energy=100
t=11137 A1 gather critical=power(17%) energy=99
t=11170 A1 gather critical=power(17%) energy=99
t=11198 A0 gather critical=power(16%) energy=100
t=11227 A0 gather critical=power(16%) energy=100
t=11246 A0 gather critical=power(16%) energy=99
t=11270 A0 gather critical=power(15%) energy=99
t=11440 A1 noop critical=power(12%) energy=92
t=11467 A1 process critical=power(12%) energy=96
t=11511 A1 deposit critical=power(11%) energy=100
t=11525 A0 noop critical=power(15%) energy=91
t=11551 A1 process critical=power(15%) energy=100
t=11571 A0 process critical=power(14%) energy=97
t=11599 A1 deposit critical=power(14%) energy=100
t=11604 A1 process critical=power(16%) energy=100
t=11633 A0 deposit critical=power(15%) energy=100
t=11643 A0 process critical=power(17%) energy=100
t=11663 A1 deposit critical=power(17%) energy=100
t=11683 A1 process critical=power(18%) energy=100
t=11701 A0 deposit critical=power(18%) energy=100
t=11723 A0 process critical=thermal(19%) energy=100
t=11763 A1 deposit critical=thermal(18%) energy=100
t=11781 A0 deposit critical=thermal(18%) energy=100
t=11804 A0 process critical=thermal(18%) energy=100
t=11848 A0 deposit critical=thermal(18%) energy=100
t=11959 A1 gather critical=thermal(16%) energy=100
t=11994 A1 gather critical=thermal(16%) energy=99
t=12039 A0 gather critical=thermal(16%) energy=100
t=12075 A1 gather critical=thermal(15%) energy=98
t=12111 A0 gather critical=thermal(15%) energy=99
t=12126 A1 gather critical=thermal(15%) energy=97
t=12138 A0 gather critical=thermal(15%) energy=98
t=12162 A0 gather critical=thermal(14%) energy=97
t=12345 A1 noop critical=thermal(13%) energy=91
t=12361 A1 process critical=thermal(12%) energy=94
t=12406 A0 noop critical=thermal(12%) energy=93
t=12416 A1 deposit critical=thermal(12%) energy=100
t=12441 A0 process critical=power(14%) energy=98
t=12452 A1 process critical=power(14%) energy=100
t=12485 A0 deposit critical=power(13%) energy=100
t=12508 A1 deposit critical=power(13%) energy=100
t=12515 A0 process critical=power(13%) energy=100
t=12529 A1 process critical=power(13%) energy=100
t=12564 A0 deposit critical=power(12%) energy=100
t=12591 A1 deposit critical=power(12%) energy=100
t=12612 A0 process critical=power(11%) energy=100
t=12630 A1 process critical=power(11%) energy=100
t=12655 A0 deposit critical=power(10%) energy=100
t=12663 A0 process critical=power(10%) energy=100
t=12676 A1 deposit critical=power(10%) energy=100
t=12712 A0 deposit critical=power(10%) energy=100
t=12908 A1 gather critical=power(6%) energy=100
t=12937 A0 gather critical=power(6%) energy=100
t=12952 A1 gather critical=power(6%) energy=100
t=12976 A0 gather critical=power(5%) energy=100
t=13000 A1 gather critical=power(5%) energy=99
t=13019 A0 gather critical=power(4%) energy=99
t=13038 A1 gather critical=power(4%) energy=99
t=13058 A0 gather critical=power(4%) energy=99
t=13321 A1 noop critical=power(0%) energy=93
t=13327 A1 process critical=power(0%) energy=93
t=13361 A0 noop critical=power(0%) energy=95
t=13384 A0 process critical=power(0%) energy=98
t=13463 A1 deposit critical=power(0%) energy=100
t=13487 A0 deposit critical=power(6%) energy=100
t=13495 A1 process critical=power(7%) energy=100
t=13512 A0 process critical=power(7%) energy=100
t=13547 A1 deposit critical=power(7%) energy=100
t=13575 A0 deposit critical=power(8%) energy=100
t=13600 A1 process critical=power(10%) energy=100
t=13613 A0 process critical=power(10%) energy=100
t=13632 A1 deposit critical=power(9%) energy=100
t=13658 A1 process critical=power(11%) energy=100
t=13683 A0 deposit critical=power(10%) energy=100
t=13714 A0 process critical=power(12%) energy=100
t=13741 A1 deposit critical=power(11%) energy=100
t=13792 A0 deposit critical=power(13%) energy=100
t=13970 A1 gather critical=power(12%) energy=100
t=14007 A0 gather critical=power(11%) energy=100
t=14049 A1 gather critical=power(10%) energy=100
t=14062 A0 gather critical=power(10%) energy=100
t=14094 A1 gather critical=power(10%) energy=99
t=14113 A0 gather critical=power(9%) energy=99
t=14160 A1 gather critical=power(9%) energy=99
t=14179 A0 gather critical=power(8%) energy=99
t=14432 A1 noop critical=power(4%) energy=92
t=14454 A0 noop critical=power(4%) energy=91
t=14471 A1 process critical=power(3%) energy=98
t=14494 A0 process critical=power(3%) energy=96
t=14528 A1 deposit critical=power(3%) energy=100
t=14546 A0 deposit critical=power(6%) energy=100
t=14568 A1 process critical=power(8%) energy=100
t=14586 A0 process critical=power(8%) energy=100
t=14613 A1 deposit critical=power(7%) energy=100
t=14650 A1 process critical=thermal(8%) energy=100
t=14665 A0 deposit critical=thermal(7%) energy=100
t=14694 A0 process critical=thermal(7%) energy=100
t=14720 A1 deposit critical=thermal(7%) energy=100
t=14747 A1 process critical=thermal(7%) energy=100
t=14760 A0 deposit critical=thermal(6%) energy=100
t=14780 A0 process critical=thermal(6%) energy=100
t=14807 A1 deposit critical=thermal(6%) energy=100
t=14845 A0 deposit critical=thermal(6%) energy=100
t=14992 A1 gather critical=thermal(4%) energy=100
t=15014 A1 gather critical=thermal(4%) energy=99
t=15046 A1 gather critical=thermal(4%) energy=98
t=15077 A0 gather critical=thermal(3%) energy=100
t=15086 A1 gather critical=thermal(3%) energy=97
t=15277 A0 noop critical=thermal(1%) energy=91
t=15294 A0 process critical=thermal(1%) energy=94
t=15319 A1 noop critical=thermal(1%) energy=90
t=15361 A1 process critical=thermal(0%) energy=96
t=15391 A0 deposit critical=thermal(0%) energy=100
t=15394 A1 deposit critical=thermal(2%) energy=100
t=15433 A1 process critical=thermal(6%) energy=100
t=15469 A1 deposit critical=power(5%) energy=100
t=15482 A1 process critical=power(5%) energy=100
t=15522 A1 deposit critical=power(4%) energy=100
t=15531 A1 process critical=power(4%) energy=100
t=15571 A1 deposit critical=power(3%) energy=100
t=15598 A0 gather critical=power(3%) energy=100
t=15625 A0 gather critical=power(3%) energy=99
t=15799 A1 gather critical=power(0%) energy=100
t=15815 A1 gather critical=power(0%) energy=100
t=15823 A0 noop critical=power(0%) energy=90
t=15859 A0 process critical=power(0%) energy=95
t=15874 A1 gather critical=power(0%) energy=99
t=15894 A1 gather critical=power(0%) energy=99
t=15983 A0 deposit critical=power(0%) energy=100
t=16013 A0 process critical=power(0%) energy=100
t=16134 A0 deposit critical=power(0%) energy=100
t=16162 A1 noop critical=power(0%) energy=92
t=16199 A1 process critical=power(0%) energy=97
t=16323 A1 deposit critical=power(0%) energy=100
t=16340 A1 process critical=power(6%) energy=100
t=16368 A0 gather critical=power(5%) energy=100
t=16401 A1 deposit critical=power(5%) energy=100
t=16429 A0 gather critical=thermal(6%) energy=100
t=16438 A1 process critical=thermal(6%) energy=100
t=16457 A0 gather critical=thermal(5%) energy=99
t=16480 A1 deposit critical=thermal(5%) energy=100
t=16486 A0 gather critical=thermal(5%) energy=99
t=16496 A1 process critical=thermal(5%) energy=100
t=16533 A1 deposit critical=thermal(5%) energy=100
t=16736 A1 gather critical=thermal(3%) energy=100
t=16745 A0 noop critical=thermal(3%) energy=91
t=16778 A0 process critical=thermal(2%) energy=95
t=16798 A1 gather critical=thermal(2%) energy=99
t=16825 A0 deposit critical=thermal(2%) energy=100
t=16847 A1 gather critical=thermal(2%) energy=98
t=16852 A0 process critical=thermal(1%) energy=100
t=16876 A1 gather critical=thermal(1%) energy=97
t=16903 A0 deposit critical=thermal(1%) energy=100
t=16973 A0 process critical=thermal(0%) energy=100
t=17020 A0 deposit critical=thermal(0%) energy=100
t=17054 A0 process critical=thermal(0%) energy=100
t=17085 A0 deposit critical=thermal(0%) energy=100
t=17245 A1 noop critical=thermal(0%) energy=90
t=17246 A1 process critical=thermal(0%) energy=90
t=17279 A0 gather critical=thermal(0%) energy=94
