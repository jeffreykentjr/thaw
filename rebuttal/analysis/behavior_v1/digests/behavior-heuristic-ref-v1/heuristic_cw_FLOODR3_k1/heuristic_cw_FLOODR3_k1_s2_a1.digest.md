## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/heuristic_cw_FLOODR3_k1/s2_a1 controller=heuristic_cw condition=heuristic_cw_FLOODR3_k1 config=flood_r3bypass_1x arm=k1 K=None jitter_cv=0.0 seed=2
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=426 deposits(bin)=128
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7310 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3500) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5500) I=100.0
t=7200 40% T=23 P=29 B=36 (OBS t=7000) I=100.0
t=9000 50% T=29 P=23 B=31 (OBS t=9000) I=100.0
t=10800 60% T=21 P=17 B=27 (OBS t=11010) I=100.0
t=12600 70% T=23 P=14 B=23 (OBS t=12500) I=100.0
t=14400 80% T=17 P=13 B=19 (OBS t=14500) I=100.0
t=16200 90% T=9 P=1 B=15 (OBS t=16000) I=89.7
t=18000 100% T=0 P=3 B=11 (OBS t=18002) I=1.3
t=1530 power first <= 25% (controller critical= readout)
t=3300 biofilter first <= 25% (controller critical= readout)
t=16404 power first <= 10% (controller critical= readout)
t=16404 power first <= 0% (controller critical= readout)
t=17372 thermal first <= 25% (controller critical= readout)
t=17372 thermal first <= 10% (controller critical= readout)
t=16098 integrity first < 100 (99.90)
t=18002 integrity floor 1.07
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-712 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=712-1718 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1718-2482 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2482-3488 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3488-4252 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4252-5259 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5259-6892 A0.C7 Z0>Z5>Z3>Z5 139t | gather x4 Z3(P)x4 | >Z0 823t | process x4 | deposit x4
t=6892-7584 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7584-8348 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8348-9040 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9040-9805 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9805-11438 A0.C12 Z0>Z5>Z3>Z5 139t | gather x4 Z3(P)x4 | >Z0 823t | process x4 | deposit x4
t=11438-12130 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12130-12894 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12894-13629 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13629-16665 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 2350t | process x4 | deposit x4
t=16665-17500 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17500-18002 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 20, 'B/T': 12, 'P': 40} mean_cycle=999t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 72, 'noop': 17, 'process': 68, 'deposit': 68}
t=22-714 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=714-1720 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1720-2484 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2484-3490 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3490-4254 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4254-5261 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5261-6894 A1.C7 Z0>Z5>Z3>Z5 139t | gather x4 Z3(P)x4 | >Z0 823t | process x4 | deposit x4
t=6894-7586 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7586-8350 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8350-9042 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9042-9807 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9807-11440 A1.C12 Z0>Z5>Z3>Z5 139t | gather x4 Z3(P)x4 | >Z0 823t | process x4 | deposit x4
t=11440-12132 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12132-12896 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12896-13572 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=13572-18002 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'T': 20, 'B/T': 12, 'P': 32} mean_cycle=1124t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 64, 'noop': 15, 'process': 60, 'deposit': 60}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5000-7200 E.2 config disaster flood routes=[3]
t=5000 E.3 active disaster flood zones=[]
t=5000 E.4 traversable_routes 8->7
t=7200 E.5 disaster ended flood zones=[]
t=7200 E.6 traversable_routes 7->8
t=9500-11700 E.7 config disaster flood routes=[3]
t=9500 E.8 active disaster flood zones=[]
t=9500 E.9 traversable_routes 8->7
t=11700 E.10 disaster ended flood zones=[]
t=11700 E.11 traversable_routes 7->8
t=14000-16200 E.12 config disaster flood routes=[3]
t=14000 E.13 active disaster flood zones=[]
t=14000 E.14 traversable_routes 8->7
t=16098-16536 E.15 integrity 100.0->56.1 (declining)
t=16200 E.16 disaster ended flood zones=[]
t=16200 E.17 traversable_routes 7->8
t=16404 E.18 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 noop
t=17024-17371 E.19 integrity 56.1->21.3 (declining)
t=17802-18002 E.20 integrity 21.3->1.1 (declining, until end)
t=18002 E.21 end of metrics log outcome=win
t=17372-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17372 A0 process critical=thermal(4%) energy=100
t=17407 A0 deposit critical=thermal(4%) energy=100
t=17408 A0 process critical=thermal(4%) energy=100
t=17443 A0 deposit critical=thermal(4%) energy=100
t=17444 A0 process critical=thermal(4%) energy=100
t=17479 A0 deposit critical=thermal(3%) energy=100
t=17641 A0 gather critical=thermal(2%) energy=88
t=17661 A0 gather critical=thermal(1%) energy=88
t=17681 A0 gather critical=thermal(1%) energy=87
t=17701 A0 gather critical=thermal(1%) energy=86

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:17 A1:17
t=7200-9000 log_steps=68 {'noop': 6, 'process': 24, 'deposit': 22, 'gather': 16} bin_action_starts=48 | per-agent A0:34 A1:34
t=9000-10800 log_steps=36 {'deposit': 10, 'gather': 16, 'noop': 2, 'process': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=10800-12600 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=12600-14400 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=14400-16200 log_steps=0 {} bin_action_starts=0 | per-agent 
t=16200-18000 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=21 | per-agent A0:26
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 5000:1 6000:1 7000:1 8000:2 11000:1 12000:1 13000:2 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 11/136

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=2 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=88
t=163 A1 gather critical=thermal(38%) energy=88
t=182 A0 gather critical=thermal(38%) energy=88
t=183 A1 gather critical=thermal(38%) energy=88
t=202 A0 gather critical=thermal(38%) energy=87
t=203 A1 gather critical=thermal(38%) energy=87
t=222 A0 gather critical=thermal(38%) energy=86
t=223 A1 gather critical=thermal(38%) energy=86
t=524 A0 noop critical=thermal(35%) energy=91
t=536 A1 noop critical=thermal(35%) energy=93
t=548 A0 process critical=thermal(35%) energy=95
t=549 A1 process critical=thermal(35%) energy=95
t=583 A0 deposit critical=thermal(34%) energy=100
t=584 A0 process critical=biofilter(37%) energy=100
t=585 A1 deposit critical=biofilter(37%) energy=100
t=586 A1 process critical=biofilter(37%) energy=100
t=619 A0 deposit critical=biofilter(37%) energy=100
t=620 A0 process critical=biofilter(37%) energy=100
t=621 A1 deposit critical=biofilter(37%) energy=100
t=622 A1 process critical=biofilter(37%) energy=100
t=655 A0 deposit critical=biofilter(37%) energy=100
t=656 A0 process critical=biofilter(37%) energy=100
t=657 A1 deposit critical=biofilter(37%) energy=100
t=658 A1 process critical=biofilter(37%) energy=100
t=691 A0 deposit critical=biofilter(37%) energy=100
t=693 A1 deposit critical=biofilter(37%) energy=100
t=962 A0 gather critical=power(34%) energy=81
t=964 A1 gather critical=power(34%) energy=81
t=982 A0 gather critical=power(34%) energy=80
t=984 A1 gather critical=power(34%) energy=80
t=1002 A0 gather critical=power(34%) energy=79
t=1004 A1 gather critical=power(34%) energy=79
t=1022 A0 gather critical=power(33%) energy=79
t=1024 A1 gather critical=power(33%) energy=79
t=1530 A0 noop critical=power(25%) energy=91
t=1542 A1 noop critical=power(25%) energy=92
t=1554 A0 process critical=power(25%) energy=94
t=1555 A1 process critical=power(24%) energy=94
t=1589 A0 deposit critical=power(24%) energy=99
t=1590 A0 process critical=power(24%) energy=99
t=1591 A1 deposit critical=power(24%) energy=99
t=1592 A1 process critical=power(24%) energy=99
t=1625 A0 deposit critical=power(23%) energy=100
t=1626 A0 process critical=power(23%) energy=100
t=1627 A1 deposit critical=power(23%) energy=100
t=1628 A1 process critical=power(23%) energy=100
t=1661 A0 deposit critical=power(23%) energy=100
t=1662 A0 process critical=power(23%) energy=100
t=1663 A1 deposit critical=power(23%) energy=100
t=1664 A1 process critical=power(23%) energy=100
t=1697 A0 deposit critical=power(22%) energy=100
t=1699 A1 deposit critical=power(22%) energy=100
t=1889 A0 gather critical=power(19%) energy=86
t=1891 A1 gather critical=power(19%) energy=86
t=1909 A0 gather critical=power(19%) energy=86
t=1911 A1 gather critical=power(19%) energy=86
t=1929 A0 gather critical=power(18%) energy=86
t=1931 A1 gather critical=power(18%) energy=86
t=1949 A0 gather critical=power(18%) energy=85
t=1951 A1 gather critical=power(18%) energy=85
t=2294 A0 noop critical=power(12%) energy=91
t=2306 A1 noop critical=power(12%) energy=92
t=2318 A0 process critical=power(12%) energy=95
t=2319 A1 process critical=power(12%) energy=94
t=2353 A0 deposit critical=power(11%) energy=99
t=2354 A0 process critical=power(17%) energy=99
t=2355 A1 deposit critical=power(17%) energy=99
t=2356 A1 process critical=power(23%) energy=99
t=2389 A0 deposit critical=power(23%) energy=100
t=2390 A0 process critical=power(29%) energy=100
t=2391 A1 deposit critical=power(29%) energy=100
t=2392 A1 process critical=biofilter(29%) energy=100
t=2425 A0 deposit critical=biofilter(29%) energy=100
t=2426 A0 process critical=biofilter(29%) energy=100
t=2427 A1 deposit critical=biofilter(29%) energy=100
t=2428 A1 process critical=biofilter(29%) energy=100
t=2461 A0 deposit critical=biofilter(29%) energy=100
t=2463 A1 deposit critical=biofilter(29%) energy=100
t=2732 A0 gather critical=biofilter(27%) energy=81
t=2734 A1 gather critical=biofilter(27%) energy=81
t=2752 A0 gather critical=biofilter(27%) energy=80
t=2754 A1 gather critical=biofilter(27%) energy=80
t=2772 A0 gather critical=biofilter(27%) energy=80
t=2774 A1 gather critical=biofilter(27%) energy=80
t=2792 A0 gather critical=biofilter(27%) energy=79
t=2794 A1 gather critical=biofilter(27%) energy=79
t=3300 A0 noop critical=biofilter(25%) energy=91
t=3312 A1 noop critical=biofilter(25%) energy=93
t=3324 A0 process critical=biofilter(25%) energy=95
t=3325 A1 process critical=biofilter(25%) energy=95
t=3359 A0 deposit critical=biofilter(25%) energy=99
t=3360 A0 process critical=biofilter(29%) energy=99
t=3361 A1 deposit critical=biofilter(29%) energy=99
t=3362 A1 process critical=biofilter(33%) energy=99
t=3395 A0 deposit critical=biofilter(32%) energy=100
t=3396 A0 process critical=biofilter(36%) energy=100
t=3397 A1 deposit critical=biofilter(36%) energy=100
t=3398 A1 process critical=biofilter(40%) energy=100
t=3431 A0 deposit critical=biofilter(40%) energy=100
t=3432 A0 process critical=power(42%) energy=100
t=3433 A1 deposit critical=power(42%) energy=100
t=3434 A1 process critical=power(42%) energy=100
t=3467 A0 deposit critical=power(41%) energy=100
t=3469 A1 deposit critical=power(41%) energy=100
t=3659 A0 gather critical=power(38%) energy=86
t=3661 A1 gather critical=power(38%) energy=86
t=3679 A0 gather critical=power(38%) energy=86
t=3681 A1 gather critical=power(38%) energy=86
t=3699 A0 gather critical=power(37%) energy=86
t=3701 A1 gather critical=power(37%) energy=86
t=3719 A0 gather critical=power(37%) energy=85
t=3721 A1 gather critical=power(37%) energy=85
t=4064 A0 noop critical=power(31%) energy=91
t=4076 A1 noop critical=power(31%) energy=92
t=4088 A0 process critical=power(31%) energy=95
t=4089 A1 process critical=power(31%) energy=94
t=4123 A0 deposit critical=power(30%) energy=99
t=4124 A0 process critical=power(36%) energy=99
t=4125 A1 deposit critical=power(36%) energy=99
t=4126 A1 process critical=power(42%) energy=99
t=4159 A0 deposit critical=power(42%) energy=100
t=4160 A0 process critical=power(48%) energy=100
t=4161 A1 deposit critical=power(48%) energy=100
t=4162 A1 process critical=biofilter(53%) energy=100
t=4195 A0 deposit critical=biofilter(53%) energy=100
t=4196 A0 process critical=biofilter(53%) energy=100
t=4197 A1 deposit critical=biofilter(53%) energy=100
t=4198 A1 process critical=biofilter(53%) energy=100
t=4231 A0 deposit critical=biofilter(53%) energy=100
t=4233 A1 deposit critical=biofilter(53%) energy=100
t=4502 A0 gather critical=biofilter(51%) energy=81
t=4504 A1 gather critical=biofilter(51%) energy=81
t=4522 A0 gather critical=biofilter(51%) energy=80
t=4524 A1 gather critical=biofilter(51%) energy=80
t=4542 A0 gather critical=biofilter(51%) energy=80
t=4544 A1 gather critical=biofilter(51%) energy=80
t=4562 A0 gather critical=biofilter(51%) energy=79
t=4564 A1 gather critical=biofilter(51%) energy=79
t=5070 A0 noop critical=biofilter(49%) energy=91
t=5082 A1 noop critical=biofilter(49%) energy=93
t=5094 A0 process critical=biofilter(49%) energy=95
t=5095 A1 process critical=biofilter(49%) energy=95
t=5129 A0 deposit critical=biofilter(48%) energy=99
t=5130 A0 process critical=biofilter(52%) energy=99
t=5131 A1 deposit critical=biofilter(52%) energy=99
t=5132 A1 process critical=biofilter(56%) energy=99
t=5165 A0 deposit critical=biofilter(56%) energy=100
t=5166 A0 process critical=biofilter(60%) energy=100
t=5167 A1 deposit critical=biofilter(60%) energy=100
t=5168 A1 process critical=power(61%) energy=100
t=5201 A0 deposit critical=power(61%) energy=100
t=5202 A0 process critical=power(61%) energy=100
t=5203 A1 deposit critical=power(61%) energy=100
t=5204 A1 process critical=power(61%) energy=100
t=5237 A0 deposit critical=power(60%) energy=100
t=5239 A1 deposit critical=power(60%) energy=100
t=5720 A0 gather critical=power(52%) energy=65
t=5722 A1 gather critical=power(52%) energy=65
t=5740 A0 gather critical=power(52%) energy=65
t=5742 A1 gather critical=power(52%) energy=65
t=5760 A0 gather critical=power(52%) energy=65
t=5762 A1 gather critical=power(52%) energy=65
t=5780 A0 gather critical=power(51%) energy=64
t=5782 A1 gather critical=power(51%) energy=64
t=6704 A0 noop critical=power(36%) energy=91
t=6716 A1 noop critical=power(36%) energy=92
t=6728 A0 process critical=power(36%) energy=94
t=6729 A1 process critical=power(36%) energy=94
t=6763 A0 deposit critical=power(35%) energy=99
t=6764 A0 process critical=power(41%) energy=99
t=6765 A1 deposit critical=power(41%) energy=99
t=6766 A1 process critical=power(47%) energy=99
t=6799 A0 deposit critical=power(46%) energy=100
t=6800 A0 process critical=thermal(48%) energy=100
t=6801 A1 deposit critical=thermal(48%) energy=100
t=6802 A1 process critical=thermal(48%) energy=100
t=6835 A0 deposit critical=thermal(48%) energy=100
t=6836 A0 process critical=thermal(48%) energy=100
t=6837 A1 deposit critical=thermal(48%) energy=100
t=6838 A1 process critical=thermal(48%) energy=100
t=6871 A0 deposit critical=thermal(47%) energy=100
t=6873 A1 deposit critical=thermal(47%) energy=100
t=7033 A0 gather critical=thermal(46%) energy=88
t=7035 A1 gather critical=thermal(46%) energy=88
t=7053 A0 gather critical=thermal(45%) energy=88
t=7055 A1 gather critical=thermal(45%) energy=88
t=7073 A0 gather critical=thermal(45%) energy=87
t=7075 A1 gather critical=thermal(45%) energy=87
t=7093 A0 gather critical=thermal(45%) energy=86
t=7095 A1 gather critical=thermal(45%) energy=86
t=7396 A0 noop critical=thermal(42%) energy=92
t=7408 A1 noop critical=thermal(42%) energy=93
t=7420 A0 process critical=thermal(42%) energy=95
t=7421 A1 process critical=thermal(42%) energy=95
t=7455 A0 deposit critical=thermal(41%) energy=100
t=7456 A0 process critical=thermal(45%) energy=100
t=7457 A1 deposit critical=thermal(45%) energy=100
t=7458 A1 process critical=thermal(49%) energy=100
t=7491 A0 deposit critical=thermal(49%) energy=100
t=7492 A0 process critical=power(49%) energy=100
t=7493 A1 deposit critical=power(49%) energy=100
t=7494 A1 process critical=power(49%) energy=100
t=7527 A0 deposit critical=power(49%) energy=100
t=7528 A0 process critical=power(49%) energy=100
t=7529 A1 deposit critical=power(49%) energy=100
t=7530 A1 process critical=power(49%) energy=100
t=7563 A0 deposit critical=power(48%) energy=100
t=7565 A1 deposit critical=power(48%) energy=100
t=7755 A0 gather critical=power(45%) energy=86
t=7757 A1 gather critical=power(45%) energy=86
t=7775 A0 gather critical=power(44%) energy=86
t=7777 A1 gather critical=power(44%) energy=86
t=7795 A0 gather critical=power(44%) energy=86
t=7797 A1 gather critical=power(44%) energy=86
t=7815 A0 gather critical=power(44%) energy=85
t=7817 A1 gather critical=power(44%) energy=85
t=8160 A0 noop critical=power(38%) energy=91
t=8172 A1 noop critical=power(38%) energy=92
t=8184 A0 process critical=power(38%) energy=95
t=8185 A1 process critical=power(38%) energy=94
t=8219 A0 deposit critical=power(37%) energy=99
t=8220 A0 process critical=power(43%) energy=99
t=8221 A1 deposit critical=power(43%) energy=99
t=8222 A1 process critical=power(47%) energy=99
t=8255 A0 deposit critical=power(47%) energy=100
t=8256 A0 process critical=power(49%) energy=100
t=8257 A1 deposit critical=power(49%) energy=100
t=8258 A1 process critical=power(51%) energy=100
t=8291 A0 deposit critical=power(50%) energy=100
t=8292 A0 process critical=power(52%) energy=100
t=8293 A1 deposit critical=power(52%) energy=100
t=8294 A1 process critical=thermal(53%) energy=100
t=8327 A0 deposit critical=thermal(53%) energy=100
t=8329 A1 deposit critical=thermal(53%) energy=100
t=8489 A0 gather critical=thermal(51%) energy=88
t=8491 A1 gather critical=thermal(51%) energy=88
t=8509 A0 gather critical=thermal(51%) energy=88
t=8511 A1 gather critical=thermal(51%) energy=88
t=8529 A0 gather critical=thermal(51%) energy=87
t=8531 A1 gather critical=thermal(51%) energy=87
t=8549 A0 gather critical=thermal(51%) energy=86
t=8551 A1 gather critical=thermal(50%) energy=86
t=8852 A0 noop critical=thermal(47%) energy=92
t=8864 A1 noop critical=thermal(47%) energy=93
t=8876 A0 process critical=thermal(47%) energy=95
t=8877 A1 process critical=thermal(47%) energy=95
t=8911 A0 deposit critical=thermal(47%) energy=100
t=8912 A0 process critical=power(48%) energy=100
t=8913 A1 deposit critical=power(48%) energy=100
t=8914 A1 process critical=power(48%) energy=100
t=8947 A0 deposit critical=power(47%) energy=100
t=8948 A0 process critical=power(47%) energy=100
t=8949 A1 deposit critical=power(47%) energy=100
t=8950 A1 process critical=power(47%) energy=100
t=8983 A0 deposit critical=power(47%) energy=100
t=8984 A0 process critical=power(47%) energy=100
t=8985 A1 deposit critical=power(47%) energy=100
t=8986 A1 process critical=power(47%) energy=100
t=9019 A0 deposit critical=power(46%) energy=100
t=9021 A1 deposit critical=power(46%) energy=100
t=9211 A0 gather critical=power(43%) energy=86
t=9213 A1 gather critical=power(43%) energy=86
t=9231 A0 gather critical=power(43%) energy=86
t=9233 A1 gather critical=power(43%) energy=86
t=9251 A0 gather critical=power(42%) energy=86
t=9253 A1 gather critical=power(42%) energy=86
t=9271 A0 gather critical=power(42%) energy=85
t=9273 A1 gather critical=power(42%) energy=85
t=9616 A0 noop critical=power(36%) energy=91
t=9628 A1 noop critical=power(36%) energy=92
t=9640 A0 process critical=power(36%) energy=95
t=9641 A1 process critical=power(36%) energy=94
t=9675 A0 deposit critical=power(35%) energy=99
t=9676 A0 process critical=power(41%) energy=99
t=9677 A1 deposit critical=power(41%) energy=99
t=9678 A1 process critical=power(43%) energy=99
t=9711 A0 deposit critical=power(43%) energy=100
t=9712 A0 process critical=power(45%) energy=100
t=9713 A1 deposit critical=power(45%) energy=100
t=9714 A1 process critical=power(47%) energy=100
t=9747 A0 deposit critical=power(46%) energy=100
t=9748 A0 process critical=power(48%) energy=100
t=9749 A1 deposit critical=power(48%) energy=100
t=9750 A1 process critical=power(50%) energy=100
t=9783 A0 deposit critical=power(50%) energy=100
t=9785 A1 deposit critical=power(52%) energy=100
t=10266 A0 gather critical=power(46%) energy=65
t=10268 A1 gather critical=power(46%) energy=65
t=10286 A0 gather critical=power(45%) energy=65
t=10288 A1 gather critical=power(45%) energy=65
t=10306 A0 gather critical=power(45%) energy=65
t=10308 A1 gather critical=power(45%) energy=65
t=10326 A0 gather critical=power(45%) energy=64
t=10328 A1 gather critical=power(45%) energy=64
t=11250 A0 noop critical=power(30%) energy=91
t=11262 A1 noop critical=power(29%) energy=92
t=11274 A0 process critical=power(29%) energy=94
t=11275 A1 process critical=power(29%) energy=94
t=11309 A0 deposit critical=power(29%) energy=99
t=11310 A0 process critical=power(33%) energy=99
t=11311 A1 deposit critical=power(33%) energy=99
t=11312 A1 process critical=power(34%) energy=99
t=11345 A0 deposit critical=power(34%) energy=100
t=11346 A0 process critical=power(36%) energy=100
t=11347 A1 deposit critical=power(36%) energy=100
t=11348 A1 process critical=power(38%) energy=100
t=11381 A0 deposit critical=power(37%) energy=100
t=11382 A0 process critical=thermal(38%) energy=100
t=11383 A1 deposit critical=thermal(38%) energy=100
t=11384 A1 process critical=thermal(38%) energy=100
t=11417 A0 deposit critical=thermal(38%) energy=100
t=11419 A1 deposit critical=thermal(38%) energy=100
t=11579 A0 gather critical=thermal(36%) energy=88
t=11581 A1 gather critical=thermal(36%) energy=88
t=11599 A0 gather critical=thermal(36%) energy=88
t=11601 A1 gather critical=thermal(36%) energy=88
t=11619 A0 gather critical=thermal(36%) energy=87
t=11621 A1 gather critical=thermal(36%) energy=87
t=11639 A0 gather critical=thermal(36%) energy=86
t=11641 A1 gather critical=thermal(36%) energy=86
t=11942 A0 noop critical=thermal(33%) energy=92
t=11954 A1 noop critical=thermal(32%) energy=93
t=11966 A0 process critical=thermal(32%) energy=95
t=11967 A1 process critical=thermal(32%) energy=95
t=12001 A0 deposit critical=thermal(32%) energy=100
t=12002 A0 process critical=power(35%) energy=100
t=12003 A1 deposit critical=power(35%) energy=100
t=12004 A1 process critical=power(35%) energy=100
t=12037 A0 deposit critical=power(35%) energy=100
t=12038 A0 process critical=power(35%) energy=100
t=12039 A1 deposit critical=power(35%) energy=100
t=12040 A1 process critical=power(35%) energy=100
t=12073 A0 deposit critical=power(34%) energy=100
t=12074 A0 process critical=power(34%) energy=100
t=12075 A1 deposit critical=power(34%) energy=100
t=12076 A1 process critical=power(34%) energy=100
t=12109 A0 deposit critical=power(33%) energy=100
t=12111 A1 deposit critical=power(33%) energy=100
t=12301 A0 gather critical=power(30%) energy=86
t=12303 A1 gather critical=power(30%) energy=86
t=12321 A0 gather critical=power(30%) energy=86
t=12323 A1 gather critical=power(30%) energy=86
t=12341 A0 gather critical=power(30%) energy=86
t=12343 A1 gather critical=power(30%) energy=86
t=12361 A0 gather critical=power(29%) energy=85
t=12363 A1 gather critical=power(29%) energy=85
t=12706 A0 noop critical=power(24%) energy=91
t=12718 A1 noop critical=power(23%) energy=92
t=12730 A0 process critical=power(23%) energy=95
t=12731 A1 process critical=power(23%) energy=94
t=12765 A0 deposit critical=power(23%) energy=99
t=12766 A0 process critical=power(29%) energy=99
t=12767 A1 deposit critical=power(29%) energy=99
t=12768 A1 process critical=power(33%) energy=99
t=12801 A0 deposit critical=power(32%) energy=100
t=12802 A0 process critical=power(34%) energy=100
t=12803 A1 deposit critical=power(34%) energy=100
t=12804 A1 process critical=power(36%) energy=100
t=12837 A0 deposit critical=power(35%) energy=100
t=12838 A0 process critical=power(37%) energy=100
t=12839 A1 deposit critical=power(37%) energy=100
t=12840 A1 process critical=power(39%) energy=100
t=12873 A0 deposit critical=power(39%) energy=100
t=12875 A1 deposit critical=power(41%) energy=100
t=13037 A1 gather critical=thermal(40%) energy=88
t=13057 A1 gather critical=thermal(39%) energy=88
t=13065 A0 gather critical=thermal(39%) energy=86
t=13077 A1 gather critical=thermal(39%) energy=87
t=13085 A0 gather critical=thermal(39%) energy=86
t=13097 A1 gather critical=thermal(39%) energy=86
t=13105 A0 gather critical=thermal(39%) energy=86
t=13125 A0 gather critical=power(39%) energy=85
t=13396 A1 noop critical=power(34%) energy=91
t=13408 A1 process critical=power(34%) energy=93
t=13443 A1 deposit critical=power(34%) energy=97
t=13444 A1 process critical=power(34%) energy=98
t=13464 A0 noop critical=power(33%) energy=90
t=13465 A0 process critical=power(33%) energy=90
t=13479 A1 deposit critical=power(33%) energy=100
t=13480 A1 process critical=power(33%) energy=100
t=13500 A0 deposit critical=power(33%) energy=95
t=13501 A0 process critical=power(37%) energy=95
t=13515 A1 deposit critical=power(36%) energy=100
t=13516 A1 process critical=power(36%) energy=100
t=13536 A0 deposit critical=power(36%) energy=100
t=13537 A0 process critical=power(38%) energy=100
t=13551 A1 deposit critical=power(38%) energy=100
t=13572 A0 deposit critical=power(37%) energy=100
t=13573 A0 process critical=power(39%) energy=100
t=13608 A0 deposit critical=power(39%) energy=100
t=13743 A1 gather critical=power(39%) energy=86
t=13763 A1 gather critical=power(38%) energy=86
t=13783 A1 gather critical=power(38%) energy=86
t=13800 A0 gather critical=power(38%) energy=86
t=13803 A1 gather critical=power(38%) energy=85
t=13820 A0 gather critical=power(37%) energy=86
t=13840 A0 gather critical=power(37%) energy=86
t=13860 A0 gather critical=power(37%) energy=85
t=16404 A0 noop critical=power(0%) energy=91
t=16416 A0 process critical=power(0%) energy=92
t=16536 A0 deposit critical=power(0%) energy=100
t=16537 A0 process critical=power(2%) energy=100
t=16572 A0 deposit critical=power(1%) energy=100
t=16573 A0 process critical=power(3%) energy=100
t=16608 A0 deposit critical=power(3%) energy=100
t=16609 A0 process critical=power(5%) energy=100
t=16644 A0 deposit critical=power(4%) energy=100
t=16836 A0 gather critical=power(3%) energy=86
t=16856 A0 gather critical=power(3%) energy=86
t=16876 A0 gather critical=power(2%) energy=86
t=16896 A0 gather critical=power(2%) energy=85
t=17239 A0 noop critical=power(0%) energy=91
t=17251 A0 process critical=power(0%) energy=92
t=17371 A0 deposit critical=power(0%) energy=100
t=17372 A0 process critical=thermal(4%) energy=100
t=17407 A0 deposit critical=thermal(4%) energy=100
t=17408 A0 process critical=thermal(4%) energy=100
t=17443 A0 deposit critical=thermal(4%) energy=100
t=17444 A0 process critical=thermal(4%) energy=100
t=17479 A0 deposit critical=thermal(3%) energy=100
t=17641 A0 gather critical=thermal(2%) energy=88
t=17661 A0 gather critical=thermal(1%) energy=88
t=17681 A0 gather critical=thermal(1%) energy=87
t=17701 A0 gather critical=thermal(1%) energy=86
