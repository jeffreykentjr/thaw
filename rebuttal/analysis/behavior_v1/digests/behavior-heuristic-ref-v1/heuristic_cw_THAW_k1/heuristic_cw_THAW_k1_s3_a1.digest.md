## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/heuristic_cw_THAW_k1/s3_a1 controller=heuristic_cw condition=heuristic_cw_THAW_k1 config=thaw_econ133_1x arm=k1 K=None jitter_cv=0.0 seed=3
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=608 deposits(bin)=184
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9679 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3500) I=100.0
t=5400 30% T=30 P=27 B=39 (OBS t=5500) I=100.0
t=7200 40% T=32 P=26 B=35 (OBS t=7000) I=100.0
t=9000 50% T=28 P=28 B=30 (OBS t=9000) I=100.0
t=10800 60% T=25 P=17 B=24 (OBS t=11000) I=100.0
t=12600 70% T=16 P=17 B=44 (OBS t=12500) I=100.0
t=14400 80% T=19 P=13 B=38 (OBS t=14510) I=100.0
t=16200 90% T=17 P=10 B=33 (OBS t=16000) I=100.0
t=18000 100% T=10 P=4 B=26 (OBS t=18000) I=100.0
t=1530 power first <= 25% (controller critical= readout)
t=3300 biofilter first <= 25% (controller critical= readout)
t=13122 thermal first <= 25% (controller critical= readout)
t=17394 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-712 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=712-1718 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1718-2482 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2482-3488 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3488-4252 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4252-5258 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5258-6022 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6022-6714 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6714-7478 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7478-8170 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=8170-8934 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8934-9698 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9698-10390 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=10390-11155 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11155-11887 A0.C15 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=11887-12618 A0.C16 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=12618-13310 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=13310-14003 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=14003-14734 A0.C19 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=14734-15427 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15427-16158 A0.C21 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=16158-16851 A0.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=16851-17583 A0.C23 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=17583-18000 A0.C24 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t
t=0-18000 A0 SUMMARY cycles=24 gathers/trip={4: 24} zone_lanes={'T': 32, 'B/T': 12, 'P': 28, 'B/P': 24} mean_cycle=749t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 96, 'noop': 23, 'process': 92, 'deposit': 92}
t=22-714 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=714-1720 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1720-2484 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2484-3490 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3490-4254 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4254-5260 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5260-6024 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6024-6716 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6716-7480 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7480-8172 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=8172-8936 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8936-9700 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9700-10392 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=10392-11157 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11157-11889 A1.C15 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=11889-12620 A1.C16 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=12620-13312 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=13312-14005 A1.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=14005-14736 A1.C19 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=14736-15429 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15429-16160 A1.C21 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=16160-16853 A1.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=16853-17585 A1.C23 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4
t=17585-18000 A1.C24 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t
t=0-18000 A1 SUMMARY cycles=24 gathers/trip={4: 24} zone_lanes={'T': 32, 'B/T': 12, 'P': 28, 'B/P': 24} mean_cycle=749t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 96, 'noop': 23, 'process': 92, 'deposit': 92}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=11113 E.2 accessible_resource_nodes 5->7
t=13005 E.3 accessible_resource_nodes 7->8
t=18000 E.4 end of metrics log outcome=win
t=17561-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17561 A0 deposit critical=power(14%) energy=100
t=17563 A1 deposit critical=power(16%) energy=100
t=17743 A0 gather critical=power(14%) energy=87
t=17745 A1 gather critical=power(14%) energy=87
t=17763 A0 gather critical=power(13%) energy=87
t=17765 A1 gather critical=power(13%) energy=87
t=17783 A0 gather critical=power(13%) energy=86
t=17785 A1 gather critical=power(13%) energy=86
t=17803 A0 gather critical=power(12%) energy=86
t=17805 A1 gather critical=power(12%) energy=86

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=7200-9000 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=9000-10800 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=10800-12600 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=49 | per-agent A0:35 A1:35
t=12600-14400 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=51 | per-agent A0:30 A1:30
t=14400-16200 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=16200-18000 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:3 5000:2 6000:1 7000:1 8000:1 9000:1 10000:1 11000:3 12000:1 13000:1 14000:1 15000:1 16000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 16/192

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
t=1554 A0 process critical=power(24%) energy=94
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
t=3359 A0 deposit critical=biofilter(24%) energy=99
t=3360 A0 process critical=biofilter(28%) energy=99
t=3361 A1 deposit critical=biofilter(28%) energy=99
t=3362 A1 process critical=biofilter(32%) energy=99
t=3395 A0 deposit critical=biofilter(32%) energy=100
t=3396 A0 process critical=biofilter(36%) energy=100
t=3397 A1 deposit critical=biofilter(36%) energy=100
t=3398 A1 process critical=biofilter(40%) energy=100
t=3431 A0 deposit critical=biofilter(40%) energy=100
t=3432 A0 process critical=power(41%) energy=100
t=3433 A1 deposit critical=power(41%) energy=100
t=3434 A1 process critical=power(41%) energy=100
t=3467 A0 deposit critical=power(40%) energy=100
t=3469 A1 deposit critical=power(40%) energy=100
t=3659 A0 gather critical=power(37%) energy=86
t=3661 A1 gather critical=power(37%) energy=86
t=3679 A0 gather critical=power(37%) energy=86
t=3681 A1 gather critical=power(37%) energy=86
t=3699 A0 gather critical=power(37%) energy=86
t=3701 A1 gather critical=power(37%) energy=86
t=3719 A0 gather critical=power(36%) energy=85
t=3721 A1 gather critical=power(36%) energy=85
t=4064 A0 noop critical=power(30%) energy=91
t=4076 A1 noop critical=power(30%) energy=92
t=4088 A0 process critical=power(30%) energy=95
t=4089 A1 process critical=power(30%) energy=94
t=4123 A0 deposit critical=power(29%) energy=99
t=4124 A0 process critical=power(35%) energy=99
t=4125 A1 deposit critical=power(35%) energy=99
t=4126 A1 process critical=power(41%) energy=99
t=4159 A0 deposit critical=power(41%) energy=100
t=4160 A0 process critical=power(47%) energy=100
t=4161 A1 deposit critical=power(47%) energy=100
t=4162 A1 process critical=biofilter(53%) energy=100
t=4195 A0 deposit critical=power(52%) energy=100
t=4196 A0 process critical=biofilter(52%) energy=100
t=4197 A1 deposit critical=biofilter(52%) energy=100
t=4198 A1 process critical=biofilter(52%) energy=100
t=4231 A0 deposit critical=biofilter(52%) energy=100
t=4233 A1 deposit critical=biofilter(52%) energy=100
t=4502 A0 gather critical=biofilter(51%) energy=81
t=4504 A1 gather critical=biofilter(51%) energy=81
t=4522 A0 gather critical=biofilter(51%) energy=80
t=4524 A1 gather critical=biofilter(51%) energy=80
t=4542 A0 gather critical=biofilter(51%) energy=80
t=4544 A1 gather critical=biofilter(51%) energy=80
t=4562 A0 gather critical=biofilter(51%) energy=79
t=4564 A1 gather critical=biofilter(51%) energy=79
t=5070 A0 noop critical=biofilter(48%) energy=91
t=5082 A1 noop critical=biofilter(48%) energy=93
t=5094 A0 process critical=biofilter(48%) energy=95
t=5095 A1 process critical=biofilter(48%) energy=95
t=5129 A0 deposit critical=biofilter(48%) energy=99
t=5130 A0 process critical=biofilter(52%) energy=99
t=5131 A1 deposit critical=biofilter(52%) energy=99
t=5132 A1 process critical=biofilter(56%) energy=99
t=5165 A0 deposit critical=biofilter(56%) energy=100
t=5166 A0 process critical=power(59%) energy=100
t=5167 A1 deposit critical=power(59%) energy=100
t=5168 A1 process critical=power(59%) energy=100
t=5201 A0 deposit critical=power(59%) energy=100
t=5202 A0 process critical=power(59%) energy=100
t=5203 A1 deposit critical=power(59%) energy=100
t=5204 A1 process critical=power(59%) energy=100
t=5237 A0 deposit critical=power(58%) energy=100
t=5239 A1 deposit critical=power(58%) energy=100
t=5429 A0 gather critical=power(55%) energy=86
t=5431 A1 gather critical=power(55%) energy=86
t=5449 A0 gather critical=power(54%) energy=86
t=5451 A1 gather critical=power(54%) energy=86
t=5469 A0 gather critical=power(54%) energy=86
t=5471 A1 gather critical=power(54%) energy=86
t=5489 A0 gather critical=power(54%) energy=85
t=5491 A1 gather critical=power(54%) energy=85
t=5834 A0 noop critical=power(48%) energy=91
t=5846 A1 noop critical=power(47%) energy=92
t=5858 A0 process critical=power(47%) energy=95
t=5859 A1 process critical=power(47%) energy=94
t=5893 A0 deposit critical=power(47%) energy=99
t=5894 A0 process critical=power(53%) energy=99
t=5895 A1 deposit critical=power(53%) energy=99
t=5896 A1 process critical=thermal(55%) energy=99
t=5929 A0 deposit critical=thermal(55%) energy=100
t=5930 A0 process critical=thermal(55%) energy=100
t=5931 A1 deposit critical=thermal(55%) energy=100
t=5932 A1 process critical=thermal(55%) energy=100
t=5965 A0 deposit critical=thermal(55%) energy=100
t=5966 A0 process critical=thermal(55%) energy=100
t=5967 A1 deposit critical=thermal(55%) energy=100
t=5968 A1 process critical=thermal(55%) energy=100
t=6001 A0 deposit critical=thermal(54%) energy=100
t=6003 A1 deposit critical=thermal(54%) energy=100
t=6163 A0 gather critical=thermal(52%) energy=88
t=6165 A1 gather critical=thermal(52%) energy=88
t=6183 A0 gather critical=thermal(52%) energy=88
t=6185 A1 gather critical=thermal(52%) energy=88
t=6203 A0 gather critical=thermal(52%) energy=87
t=6205 A1 gather critical=thermal(52%) energy=87
t=6223 A0 gather critical=thermal(52%) energy=86
t=6225 A1 gather critical=thermal(52%) energy=86
t=6526 A0 noop critical=thermal(49%) energy=92
t=6538 A1 noop critical=thermal(48%) energy=93
t=6550 A0 process critical=thermal(48%) energy=95
t=6551 A1 process critical=thermal(48%) energy=95
t=6585 A0 deposit critical=thermal(48%) energy=100
t=6586 A0 process critical=thermal(52%) energy=100
t=6587 A1 deposit critical=thermal(52%) energy=100
t=6588 A1 process critical=thermal(56%) energy=100
t=6621 A0 deposit critical=thermal(55%) energy=100
t=6622 A0 process critical=thermal(57%) energy=100
t=6623 A1 deposit critical=thermal(57%) energy=100
t=6624 A1 process critical=thermal(59%) energy=100
t=6657 A0 deposit critical=power(59%) energy=100
t=6658 A0 process critical=power(59%) energy=100
t=6659 A1 deposit critical=power(59%) energy=100
t=6660 A1 process critical=power(59%) energy=100
t=6693 A0 deposit critical=power(58%) energy=100
t=6695 A1 deposit critical=power(58%) energy=100
t=6885 A0 gather critical=power(55%) energy=86
t=6887 A1 gather critical=power(55%) energy=86
t=6905 A0 gather critical=power(55%) energy=86
t=6907 A1 gather critical=power(54%) energy=86
t=6925 A0 gather critical=power(54%) energy=86
t=6927 A1 gather critical=power(54%) energy=86
t=6945 A0 gather critical=power(54%) energy=85
t=6947 A1 gather critical=power(54%) energy=85
t=7290 A0 noop critical=power(48%) energy=91
t=7302 A1 noop critical=power(47%) energy=92
t=7314 A0 process critical=power(47%) energy=95
t=7315 A1 process critical=power(47%) energy=94
t=7349 A0 deposit critical=power(46%) energy=99
t=7350 A0 process critical=power(52%) energy=99
t=7351 A1 deposit critical=power(52%) energy=99
t=7352 A1 process critical=power(54%) energy=99
t=7385 A0 deposit critical=power(54%) energy=100
t=7386 A0 process critical=power(56%) energy=100
t=7387 A1 deposit critical=power(56%) energy=100
t=7388 A1 process critical=power(58%) energy=100
t=7421 A0 deposit critical=power(57%) energy=100
t=7422 A0 process critical=thermal(59%) energy=100
t=7423 A1 deposit critical=thermal(59%) energy=100
t=7424 A1 process critical=thermal(59%) energy=100
t=7457 A0 deposit critical=thermal(58%) energy=100
t=7459 A1 deposit critical=thermal(58%) energy=100
t=7619 A0 gather critical=thermal(56%) energy=88
t=7621 A1 gather critical=thermal(56%) energy=88
t=7639 A0 gather critical=thermal(56%) energy=88
t=7641 A1 gather critical=thermal(56%) energy=88
t=7659 A0 gather critical=thermal(56%) energy=87
t=7661 A1 gather critical=thermal(56%) energy=87
t=7679 A0 gather critical=thermal(56%) energy=86
t=7681 A1 gather critical=thermal(56%) energy=86
t=7982 A0 noop critical=thermal(52%) energy=92
t=7994 A1 noop critical=thermal(52%) energy=93
t=8006 A0 process critical=thermal(52%) energy=95
t=8007 A1 process critical=thermal(52%) energy=95
t=8041 A0 deposit critical=thermal(52%) energy=100
t=8042 A0 process critical=thermal(54%) energy=100
t=8043 A1 deposit critical=power(54%) energy=100
t=8044 A1 process critical=power(54%) energy=100
t=8077 A0 deposit critical=power(53%) energy=100
t=8078 A0 process critical=power(53%) energy=100
t=8079 A1 deposit critical=power(53%) energy=100
t=8080 A1 process critical=power(53%) energy=100
t=8113 A0 deposit critical=power(52%) energy=100
t=8114 A0 process critical=power(52%) energy=100
t=8115 A1 deposit critical=power(52%) energy=100
t=8116 A1 process critical=power(52%) energy=100
t=8149 A0 deposit critical=power(52%) energy=100
t=8151 A1 deposit critical=power(52%) energy=100
t=8341 A0 gather critical=power(48%) energy=86
t=8343 A1 gather critical=power(48%) energy=86
t=8361 A0 gather critical=power(48%) energy=86
t=8363 A1 gather critical=power(48%) energy=86
t=8381 A0 gather critical=power(47%) energy=86
t=8383 A1 gather critical=power(47%) energy=86
t=8401 A0 gather critical=power(47%) energy=85
t=8403 A1 gather critical=power(47%) energy=85
t=8746 A0 noop critical=power(40%) energy=91
t=8758 A1 noop critical=power(40%) energy=92
t=8770 A0 process critical=power(40%) energy=95
t=8771 A1 process critical=power(40%) energy=94
t=8805 A0 deposit critical=power(39%) energy=99
t=8806 A0 process critical=power(45%) energy=99
t=8807 A1 deposit critical=power(45%) energy=99
t=8808 A1 process critical=power(47%) energy=99
t=8841 A0 deposit critical=power(47%) energy=100
t=8842 A0 process critical=power(49%) energy=100
t=8843 A1 deposit critical=power(48%) energy=100
t=8844 A1 process critical=power(50%) energy=100
t=8877 A0 deposit critical=power(50%) energy=100
t=8878 A0 process critical=power(52%) energy=100
t=8879 A1 deposit critical=power(52%) energy=100
t=8880 A1 process critical=power(54%) energy=100
t=8913 A0 deposit critical=power(53%) energy=100
t=8915 A1 deposit critical=power(55%) energy=100
t=9105 A0 gather critical=power(53%) energy=86
t=9107 A1 gather critical=power(53%) energy=86
t=9125 A0 gather critical=power(53%) energy=86
t=9127 A1 gather critical=power(53%) energy=86
t=9145 A0 gather critical=power(53%) energy=86
t=9147 A1 gather critical=power(53%) energy=86
t=9165 A0 gather critical=power(52%) energy=85
t=9167 A1 gather critical=power(52%) energy=85
t=9510 A0 noop critical=power(46%) energy=91
t=9522 A1 noop critical=power(45%) energy=92
t=9534 A0 process critical=power(45%) energy=95
t=9535 A1 process critical=power(45%) energy=94
t=9569 A0 deposit critical=power(44%) energy=99
t=9570 A0 process critical=power(48%) energy=99
t=9571 A1 deposit critical=power(48%) energy=99
t=9572 A1 process critical=thermal(50%) energy=99
t=9605 A0 deposit critical=thermal(49%) energy=100
t=9606 A0 process critical=thermal(49%) energy=100
t=9607 A1 deposit critical=thermal(49%) energy=100
t=9608 A1 process critical=thermal(49%) energy=100
t=9641 A0 deposit critical=thermal(49%) energy=100
t=9642 A0 process critical=thermal(49%) energy=100
t=9643 A1 deposit critical=thermal(49%) energy=100
t=9644 A1 process critical=thermal(49%) energy=100
t=9677 A0 deposit critical=thermal(49%) energy=100
t=9679 A1 deposit critical=thermal(49%) energy=100
t=9839 A0 gather critical=thermal(47%) energy=88
t=9841 A1 gather critical=thermal(47%) energy=88
t=9859 A0 gather critical=thermal(46%) energy=88
t=9861 A1 gather critical=thermal(46%) energy=88
t=9879 A0 gather critical=thermal(46%) energy=87
t=9881 A1 gather critical=thermal(46%) energy=87
t=9899 A0 gather critical=thermal(46%) energy=86
t=9901 A1 gather critical=thermal(46%) energy=86
t=10202 A0 noop critical=thermal(42%) energy=92
t=10214 A1 noop critical=thermal(42%) energy=93
t=10226 A0 process critical=thermal(42%) energy=95
t=10227 A1 process critical=thermal(42%) energy=95
t=10261 A0 deposit critical=thermal(42%) energy=100
t=10262 A0 process critical=thermal(45%) energy=100
t=10263 A1 deposit critical=thermal(45%) energy=100
t=10264 A1 process critical=thermal(47%) energy=100
t=10297 A0 deposit critical=thermal(47%) energy=100
t=10298 A0 process critical=power(48%) energy=100
t=10299 A1 deposit critical=power(48%) energy=100
t=10300 A1 process critical=power(48%) energy=100
t=10333 A0 deposit critical=power(47%) energy=100
t=10334 A0 process critical=power(47%) energy=100
t=10335 A1 deposit critical=power(47%) energy=100
t=10336 A1 process critical=power(47%) energy=100
t=10369 A0 deposit critical=power(47%) energy=100
t=10371 A1 deposit critical=power(47%) energy=100
t=10561 A0 gather critical=power(43%) energy=86
t=10563 A1 gather critical=power(43%) energy=86
t=10581 A0 gather critical=power(42%) energy=86
t=10583 A1 gather critical=power(42%) energy=86
t=10601 A0 gather critical=power(42%) energy=86
t=10603 A1 gather critical=power(42%) energy=86
t=10621 A0 gather critical=power(42%) energy=85
t=10623 A1 gather critical=power(42%) energy=85
t=10966 A0 noop critical=power(35%) energy=91
t=10978 A1 noop critical=power(34%) energy=92
t=10990 A0 process critical=power(34%) energy=95
t=10991 A1 process critical=power(34%) energy=94
t=11025 A0 deposit critical=power(33%) energy=99
t=11026 A0 process critical=power(39%) energy=99
t=11027 A1 deposit critical=power(39%) energy=99
t=11028 A1 process critical=power(41%) energy=99
t=11061 A0 deposit critical=power(41%) energy=100
t=11062 A0 process critical=power(43%) energy=100
t=11063 A1 deposit critical=power(43%) energy=100
t=11064 A1 process critical=power(45%) energy=100
t=11097 A0 deposit critical=power(44%) energy=100
t=11098 A0 process critical=power(46%) energy=100
t=11099 A1 deposit critical=power(46%) energy=100
t=11100 A1 process critical=power(48%) energy=100
t=11133 A0 deposit critical=power(47%) energy=100
t=11135 A1 deposit critical=biofilter(48%) energy=100
t=11315 A0 gather critical=thermal(46%) energy=87
t=11317 A1 gather critical=thermal(46%) energy=87
t=11335 A0 gather critical=thermal(46%) energy=86
t=11337 A1 gather critical=thermal(46%) energy=86
t=11355 A0 gather critical=thermal(46%) energy=86
t=11357 A1 gather critical=thermal(46%) energy=86
t=11375 A0 gather critical=thermal(46%) energy=85
t=11377 A1 gather critical=thermal(46%) energy=85
t=11698 A0 noop critical=power(39%) energy=90
t=11710 A1 noop critical=power(39%) energy=91
t=11722 A0 process critical=power(39%) energy=94
t=11723 A1 process critical=power(39%) energy=93
t=11757 A0 deposit critical=power(38%) energy=98
t=11758 A0 process critical=power(38%) energy=98
t=11759 A1 deposit critical=power(38%) energy=98
t=11760 A1 process critical=power(38%) energy=98
t=11793 A0 deposit critical=power(37%) energy=100
t=11794 A0 process critical=power(37%) energy=100
t=11795 A1 deposit critical=power(37%) energy=100
t=11796 A1 process critical=power(37%) energy=100
t=11829 A0 deposit critical=power(37%) energy=100
t=11830 A0 process critical=power(37%) energy=100
t=11831 A1 deposit critical=power(37%) energy=100
t=11832 A1 process critical=power(37%) energy=100
t=11865 A0 deposit critical=power(36%) energy=100
t=11867 A1 deposit critical=power(36%) energy=100
t=12047 A0 gather critical=power(32%) energy=87
t=12049 A1 gather critical=power(32%) energy=87
t=12067 A0 gather critical=power(32%) energy=87
t=12069 A1 gather critical=power(32%) energy=87
t=12087 A0 gather critical=power(31%) energy=86
t=12089 A1 gather critical=power(31%) energy=86
t=12107 A0 gather critical=power(31%) energy=86
t=12109 A1 gather critical=power(31%) energy=86
t=12430 A0 noop critical=power(24%) energy=91
t=12442 A1 noop critical=power(24%) energy=92
t=12454 A0 process critical=power(23%) energy=94
t=12455 A1 process critical=power(23%) energy=94
t=12489 A0 deposit critical=power(23%) energy=99
t=12490 A0 process critical=power(29%) energy=99
t=12491 A1 deposit critical=power(29%) energy=99
t=12492 A1 process critical=thermal(31%) energy=99
t=12525 A0 deposit critical=thermal(31%) energy=100
t=12526 A0 process critical=thermal(31%) energy=100
t=12527 A1 deposit critical=thermal(31%) energy=100
t=12528 A1 process critical=thermal(31%) energy=100
t=12561 A0 deposit critical=thermal(30%) energy=100
t=12562 A0 process critical=thermal(30%) energy=100
t=12563 A1 deposit critical=thermal(30%) energy=100
t=12564 A1 process critical=thermal(30%) energy=100
t=12597 A0 deposit critical=thermal(30%) energy=100
t=12599 A1 deposit critical=thermal(30%) energy=100
t=12759 A0 gather critical=thermal(28%) energy=88
t=12761 A1 gather critical=thermal(28%) energy=88
t=12779 A0 gather critical=thermal(28%) energy=88
t=12781 A1 gather critical=thermal(27%) energy=88
t=12799 A0 gather critical=thermal(27%) energy=87
t=12801 A1 gather critical=thermal(27%) energy=87
t=12819 A0 gather critical=thermal(27%) energy=86
t=12821 A1 gather critical=thermal(27%) energy=86
t=13122 A0 noop critical=thermal(23%) energy=92
t=13134 A1 noop critical=thermal(23%) energy=93
t=13146 A0 process critical=thermal(23%) energy=95
t=13147 A1 process critical=thermal(23%) energy=95
t=13181 A0 deposit critical=thermal(22%) energy=100
t=13182 A0 process critical=thermal(26%) energy=100
t=13183 A1 deposit critical=thermal(26%) energy=100
t=13184 A1 process critical=thermal(28%) energy=100
t=13217 A0 deposit critical=thermal(28%) energy=100
t=13218 A0 process critical=thermal(30%) energy=100
t=13219 A1 deposit critical=thermal(30%) energy=100
t=13220 A1 process critical=thermal(32%) energy=100
t=13253 A0 deposit critical=thermal(31%) energy=100
t=13254 A0 process critical=thermal(33%) energy=100
t=13255 A1 deposit critical=thermal(33%) energy=100
t=13256 A1 process critical=thermal(35%) energy=100
t=13289 A0 deposit critical=thermal(35%) energy=100
t=13291 A1 deposit critical=thermal(37%) energy=100
t=13451 A0 gather critical=thermal(37%) energy=88
t=13453 A1 gather critical=thermal(37%) energy=88
t=13471 A0 gather critical=thermal(36%) energy=88
t=13473 A1 gather critical=thermal(36%) energy=88
t=13491 A0 gather critical=thermal(36%) energy=87
t=13493 A1 gather critical=thermal(36%) energy=87
t=13511 A0 gather critical=thermal(36%) energy=86
t=13513 A1 gather critical=thermal(36%) energy=86
t=13814 A0 noop critical=thermal(32%) energy=92
t=13826 A1 noop critical=thermal(32%) energy=93
t=13838 A0 process critical=thermal(31%) energy=95
t=13839 A1 process critical=thermal(31%) energy=95
t=13873 A0 deposit critical=thermal(31%) energy=100
t=13874 A0 process critical=thermal(33%) energy=100
t=13875 A1 deposit critical=thermal(33%) energy=100
t=13876 A1 process critical=thermal(35%) energy=100
t=13909 A0 deposit critical=thermal(34%) energy=100
t=13910 A0 process critical=thermal(36%) energy=100
t=13911 A1 deposit critical=thermal(36%) energy=100
t=13912 A1 process critical=thermal(38%) energy=100
t=13945 A0 deposit critical=thermal(38%) energy=100
t=13946 A0 process critical=power(39%) energy=100
t=13947 A1 deposit critical=power(39%) energy=100
t=13948 A1 process critical=power(39%) energy=100
t=13981 A0 deposit critical=power(38%) energy=100
t=13983 A1 deposit critical=power(38%) energy=100
t=14163 A0 gather critical=power(34%) energy=87
t=14165 A1 gather critical=power(34%) energy=87
t=14183 A0 gather critical=power(33%) energy=87
t=14185 A1 gather critical=power(33%) energy=87
t=14203 A0 gather critical=power(33%) energy=86
t=14205 A1 gather critical=power(33%) energy=86
t=14223 A0 gather critical=power(33%) energy=86
t=14225 A1 gather critical=power(32%) energy=86
t=14546 A0 noop critical=power(25%) energy=91
t=14558 A1 noop critical=power(25%) energy=92
t=14570 A0 process critical=power(25%) energy=94
t=14571 A1 process critical=power(25%) energy=94
t=14605 A0 deposit critical=power(24%) energy=99
t=14606 A0 process critical=power(30%) energy=99
t=14607 A1 deposit critical=power(30%) energy=99
t=14608 A1 process critical=power(36%) energy=99
t=14641 A0 deposit critical=power(35%) energy=100
t=14642 A0 process critical=thermal(36%) energy=100
t=14643 A1 deposit critical=thermal(36%) energy=100
t=14644 A1 process critical=thermal(36%) energy=100
t=14677 A0 deposit critical=thermal(36%) energy=100
t=14678 A0 process critical=thermal(36%) energy=100
t=14679 A1 deposit critical=thermal(36%) energy=100
t=14680 A1 process critical=thermal(36%) energy=100
t=14713 A0 deposit critical=thermal(35%) energy=100
t=14715 A1 deposit critical=thermal(35%) energy=100
t=14875 A0 gather critical=thermal(33%) energy=88
t=14877 A1 gather critical=thermal(33%) energy=88
t=14895 A0 gather critical=thermal(33%) energy=88
t=14897 A1 gather critical=thermal(33%) energy=88
t=14915 A0 gather critical=thermal(33%) energy=87
t=14917 A1 gather critical=thermal(32%) energy=87
t=14935 A0 gather critical=thermal(32%) energy=86
t=14937 A1 gather critical=thermal(32%) energy=86
t=15238 A0 noop critical=thermal(28%) energy=92
t=15250 A1 noop critical=thermal(28%) energy=93
t=15262 A0 process critical=thermal(28%) energy=95
t=15263 A1 process critical=thermal(28%) energy=95
t=15297 A0 deposit critical=thermal(27%) energy=100
t=15298 A0 process critical=thermal(29%) energy=100
t=15299 A1 deposit critical=thermal(29%) energy=100
t=15300 A1 process critical=thermal(31%) energy=100
t=15333 A0 deposit critical=thermal(31%) energy=100
t=15334 A0 process critical=thermal(33%) energy=100
t=15335 A1 deposit critical=thermal(33%) energy=100
t=15336 A1 process critical=thermal(35%) energy=100
t=15369 A0 deposit critical=thermal(34%) energy=100
t=15370 A0 process critical=power(34%) energy=100
t=15371 A1 deposit critical=power(34%) energy=100
t=15372 A1 process critical=power(34%) energy=100
t=15405 A0 deposit critical=power(33%) energy=100
t=15407 A1 deposit critical=power(33%) energy=100
t=15587 A0 gather critical=power(29%) energy=87
t=15589 A1 gather critical=power(29%) energy=87
t=15607 A0 gather critical=power(29%) energy=87
t=15609 A1 gather critical=power(29%) energy=87
t=15627 A0 gather critical=power(28%) energy=86
t=15629 A1 gather critical=power(28%) energy=86
t=15647 A0 gather critical=power(28%) energy=86
t=15649 A1 gather critical=power(28%) energy=86
t=15970 A0 noop critical=power(20%) energy=91
t=15982 A1 noop critical=power(20%) energy=92
t=15994 A0 process critical=power(20%) energy=94
t=15995 A1 process critical=power(20%) energy=94
t=16029 A0 deposit critical=power(19%) energy=99
t=16030 A0 process critical=power(23%) energy=99
t=16031 A1 deposit critical=power(23%) energy=99
t=16032 A1 process critical=power(25%) energy=99
t=16065 A0 deposit critical=power(24%) energy=100
t=16066 A0 process critical=power(26%) energy=100
t=16067 A1 deposit critical=power(26%) energy=100
t=16068 A1 process critical=power(28%) energy=100
t=16101 A0 deposit critical=power(27%) energy=100
t=16102 A0 process critical=power(29%) energy=100
t=16103 A1 deposit critical=power(29%) energy=100
t=16104 A1 process critical=power(31%) energy=100
t=16137 A0 deposit critical=power(30%) energy=100
t=16139 A1 deposit critical=thermal(31%) energy=100
t=16299 A0 gather critical=thermal(29%) energy=88
t=16301 A1 gather critical=thermal(29%) energy=88
t=16319 A0 gather critical=thermal(28%) energy=88
t=16321 A1 gather critical=thermal(28%) energy=88
t=16339 A0 gather critical=thermal(28%) energy=87
t=16341 A1 gather critical=thermal(28%) energy=87
t=16359 A0 gather critical=thermal(28%) energy=86
t=16361 A1 gather critical=thermal(28%) energy=86
t=16662 A0 noop critical=power(22%) energy=92
t=16674 A1 noop critical=power(21%) energy=93
t=16686 A0 process critical=power(21%) energy=95
t=16687 A1 process critical=power(21%) energy=95
t=16721 A0 deposit critical=power(20%) energy=100
t=16722 A0 process critical=power(20%) energy=100
t=16723 A1 deposit critical=power(20%) energy=100
t=16724 A1 process critical=power(20%) energy=100
t=16757 A0 deposit critical=power(19%) energy=100
t=16758 A0 process critical=power(19%) energy=100
t=16759 A1 deposit critical=power(19%) energy=100
t=16760 A1 process critical=power(19%) energy=100
t=16793 A0 deposit critical=power(19%) energy=100
t=16794 A0 process critical=power(19%) energy=100
t=16795 A1 deposit critical=power(18%) energy=100
t=16796 A1 process critical=power(18%) energy=100
t=16829 A0 deposit critical=power(18%) energy=100
t=16831 A1 deposit critical=power(18%) energy=100
t=17011 A0 gather critical=power(13%) energy=87
t=17013 A1 gather critical=power(13%) energy=87
t=17031 A0 gather critical=power(13%) energy=87
t=17033 A1 gather critical=power(13%) energy=87
t=17051 A0 gather critical=power(12%) energy=86
t=17053 A1 gather critical=power(12%) energy=86
t=17071 A0 gather critical=power(12%) energy=86
t=17073 A1 gather critical=power(12%) energy=86
t=17394 A0 noop critical=power(4%) energy=91
t=17406 A1 noop critical=power(4%) energy=92
t=17418 A0 process critical=power(3%) energy=94
t=17419 A1 process critical=power(3%) energy=94
t=17453 A0 deposit critical=power(3%) energy=99
t=17454 A0 process critical=power(7%) energy=99
t=17455 A1 deposit critical=power(7%) energy=99
t=17456 A1 process critical=power(9%) energy=99
t=17489 A0 deposit critical=power(8%) energy=100
t=17490 A0 process critical=power(10%) energy=100
t=17491 A1 deposit critical=power(10%) energy=100
t=17492 A1 process critical=power(12%) energy=100
t=17525 A0 deposit critical=power(11%) energy=100
t=17526 A0 process critical=power(13%) energy=100
t=17527 A1 deposit critical=power(13%) energy=100
t=17528 A1 process critical=power(15%) energy=100
t=17561 A0 deposit critical=power(14%) energy=100
t=17563 A1 deposit critical=power(16%) energy=100
t=17743 A0 gather critical=power(14%) energy=87
t=17745 A1 gather critical=power(14%) energy=87
t=17763 A0 gather critical=power(13%) energy=87
t=17765 A1 gather critical=power(13%) energy=87
t=17783 A0 gather critical=power(13%) energy=86
t=17785 A1 gather critical=power(13%) energy=86
t=17803 A0 gather critical=power(12%) energy=86
t=17805 A1 gather critical=power(12%) energy=86
