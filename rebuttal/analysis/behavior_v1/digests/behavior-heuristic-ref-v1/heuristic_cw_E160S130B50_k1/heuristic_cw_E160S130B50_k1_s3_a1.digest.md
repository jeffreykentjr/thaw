## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E160S130B50_k1/s3_a1 controller=heuristic_cw condition=heuristic_cw_E160S130B50_k1 config=econ_m160_s130_b50_1x arm=k1 K=None jitter_cv=0.0 seed=3
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=600 deposits(bin)=184
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9557 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=5 B=14 (OBS t=2000) I=100.0
t=3600 20% T=39 P=15 B=26 (OBS t=3500) I=100.0
t=5400 30% T=27 P=19 B=37 (OBS t=5500) I=100.0
t=7200 40% T=28 P=28 B=33 (OBS t=7000) I=100.0
t=9000 50% T=24 P=29 B=27 (OBS t=9000) I=100.0
t=10800 60% T=21 P=20 B=22 (OBS t=11004) I=100.0
t=12600 70% T=12 P=16 B=33 (OBS t=12500) I=100.0
t=14400 80% T=13 P=11 B=28 (OBS t=14500) I=100.0
t=16200 90% T=12 P=6 B=24 (OBS t=16000) I=100.0
t=18000 100% T=8 P=9 B=18 (OBS t=18000) I=70.3
t=1530 power first <= 25% (controller critical= readout)
t=2294 power first <= 10% (controller critical= readout)
t=2732 biofilter first <= 25% (controller critical= readout)
t=12664 thermal first <= 25% (controller critical= readout)
t=17734 power first <= 0% (controller critical= readout)
t=17582 integrity first < 100 (99.90)
t=17878 integrity floor 70.30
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
t=6714-7406 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7406-8170 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8170-8934 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8934-9626 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9626-10390 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10390-11396 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=11396-12160 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12160-12852 A0.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12852-13616 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13616-14351 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14351-15086 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15086-15745 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15745-16480 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16480-17160 A0.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=17160-18000 A0.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=0-18000 A0 SUMMARY cycles=23 gathers/trip={4: 23} zone_lanes={'T': 28, 'B/T': 16, 'P': 48} mean_cycle=782t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 92, 'noop': 23, 'process': 92, 'deposit': 92}
t=22-714 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=714-1720 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1720-2484 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2484-3490 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3490-4254 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4254-5260 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5260-6024 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6024-6716 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6716-7408 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7408-8172 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8172-8936 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8936-9628 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9628-10392 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10392-11398 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=11398-12162 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12162-12854 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12854-13618 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13618-14294 A1.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=14294-15041 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15041-15716 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15716-16471 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16471-17158 A1.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=17158-18000 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=0-18000 A1 SUMMARY cycles=23 gathers/trip={4: 23} zone_lanes={'T': 32, 'B/T': 16, 'P': 44} mean_cycle=782t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 92, 'noop': 23, 'process': 92, 'deposit': 92}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=17582-17878 E.2 integrity 100.0->70.3 (declining)
t=17734 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=18000 E.4 end of metrics log outcome=win
t=17914-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17914 A1 deposit critical=power(7%) energy=100
t=17915 A1 process critical=power(9%) energy=100
t=17916 A0 deposit critical=power(9%) energy=100
t=17917 A0 process critical=power(11%) energy=100
t=17950 A1 deposit critical=power(11%) energy=100
t=17951 A1 process critical=power(13%) energy=100
t=17952 A0 deposit critical=power(13%) energy=100
t=17953 A0 process critical=power(15%) energy=100
t=17986 A1 deposit critical=power(14%) energy=100
t=17988 A0 deposit critical=power(16%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=7200-9000 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=9000-10800 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=10800-12600 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=12600-14400 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=14400-16200 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=16200-18000 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:3 3000:1 4000:1 5000:2 7000:1 8000:1 9000:1 10000:1 11000:1 12000:2 13000:2 14000:1 15000:1 16000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 10/184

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
t=222 A0 gather critical=thermal(37%) energy=86
t=223 A1 gather critical=thermal(37%) energy=86
t=524 A0 noop critical=thermal(34%) energy=91
t=536 A1 noop critical=thermal(34%) energy=93
t=548 A0 process critical=thermal(33%) energy=95
t=549 A1 process critical=thermal(33%) energy=95
t=583 A0 deposit critical=thermal(33%) energy=100
t=584 A0 process critical=biofilter(37%) energy=100
t=585 A1 deposit critical=biofilter(37%) energy=100
t=586 A1 process critical=biofilter(37%) energy=100
t=619 A0 deposit critical=biofilter(37%) energy=100
t=620 A0 process critical=biofilter(37%) energy=100
t=621 A1 deposit critical=biofilter(37%) energy=100
t=622 A1 process critical=biofilter(37%) energy=100
t=655 A0 deposit critical=biofilter(36%) energy=100
t=656 A0 process critical=biofilter(36%) energy=100
t=657 A1 deposit critical=biofilter(36%) energy=100
t=658 A1 process critical=biofilter(36%) energy=100
t=691 A0 deposit critical=biofilter(36%) energy=100
t=693 A1 deposit critical=biofilter(36%) energy=100
t=962 A0 gather critical=power(31%) energy=81
t=964 A1 gather critical=power(31%) energy=81
t=982 A0 gather critical=power(31%) energy=80
t=984 A1 gather critical=power(31%) energy=80
t=1002 A0 gather critical=power(30%) energy=79
t=1004 A1 gather critical=power(30%) energy=79
t=1022 A0 gather critical=power(30%) energy=79
t=1024 A1 gather critical=power(30%) energy=79
t=1530 A0 noop critical=power(20%) energy=91
t=1542 A1 noop critical=power(20%) energy=92
t=1554 A0 process critical=power(19%) energy=94
t=1555 A1 process critical=power(19%) energy=94
t=1589 A0 deposit critical=power(19%) energy=99
t=1590 A0 process critical=power(19%) energy=99
t=1591 A1 deposit critical=power(19%) energy=99
t=1592 A1 process critical=power(19%) energy=99
t=1625 A0 deposit critical=power(18%) energy=100
t=1626 A0 process critical=power(18%) energy=100
t=1627 A1 deposit critical=power(18%) energy=100
t=1628 A1 process critical=power(18%) energy=100
t=1661 A0 deposit critical=power(17%) energy=100
t=1662 A0 process critical=power(17%) energy=100
t=1663 A1 deposit critical=power(17%) energy=100
t=1664 A1 process critical=power(17%) energy=100
t=1697 A0 deposit critical=power(17%) energy=100
t=1699 A1 deposit critical=power(17%) energy=100
t=1889 A0 gather critical=power(13%) energy=86
t=1891 A1 gather critical=power(13%) energy=86
t=1909 A0 gather critical=power(12%) energy=86
t=1911 A1 gather critical=power(12%) energy=86
t=1929 A0 gather critical=power(12%) energy=86
t=1931 A1 gather critical=power(12%) energy=86
t=1949 A0 gather critical=power(12%) energy=85
t=1951 A1 gather critical=power(12%) energy=85
t=2294 A0 noop critical=power(5%) energy=91
t=2306 A1 noop critical=power(5%) energy=92
t=2318 A0 process critical=power(4%) energy=95
t=2319 A1 process critical=power(4%) energy=94
t=2353 A0 deposit critical=power(4%) energy=99
t=2354 A0 process critical=power(10%) energy=99
t=2355 A1 deposit critical=power(10%) energy=99
t=2356 A1 process critical=power(16%) energy=99
t=2389 A0 deposit critical=power(15%) energy=100
t=2390 A0 process critical=power(21%) energy=100
t=2391 A1 deposit critical=power(21%) energy=100
t=2392 A1 process critical=biofilter(27%) energy=100
t=2425 A0 deposit critical=power(26%) energy=100
t=2426 A0 process critical=biofilter(27%) energy=100
t=2427 A1 deposit critical=biofilter(27%) energy=100
t=2428 A1 process critical=biofilter(27%) energy=100
t=2461 A0 deposit critical=biofilter(26%) energy=100
t=2463 A1 deposit critical=biofilter(26%) energy=100
t=2732 A0 gather critical=biofilter(25%) energy=81
t=2734 A1 gather critical=biofilter(25%) energy=81
t=2752 A0 gather critical=biofilter(25%) energy=80
t=2754 A1 gather critical=biofilter(25%) energy=80
t=2772 A0 gather critical=biofilter(25%) energy=80
t=2774 A1 gather critical=biofilter(25%) energy=80
t=2792 A0 gather critical=biofilter(25%) energy=79
t=2794 A1 gather critical=biofilter(25%) energy=79
t=3300 A0 noop critical=biofilter(22%) energy=91
t=3312 A1 noop critical=biofilter(22%) energy=93
t=3324 A0 process critical=biofilter(22%) energy=95
t=3325 A1 process critical=biofilter(22%) energy=95
t=3359 A0 deposit critical=biofilter(21%) energy=99
t=3360 A0 process critical=biofilter(25%) energy=99
t=3361 A1 deposit critical=biofilter(25%) energy=99
t=3362 A1 process critical=biofilter(29%) energy=99
t=3395 A0 deposit critical=biofilter(29%) energy=100
t=3396 A0 process critical=power(31%) energy=100
t=3397 A1 deposit critical=power(31%) energy=100
t=3398 A1 process critical=power(31%) energy=100
t=3431 A0 deposit critical=power(30%) energy=100
t=3432 A0 process critical=power(30%) energy=100
t=3433 A1 deposit critical=power(30%) energy=100
t=3434 A1 process critical=power(30%) energy=100
t=3467 A0 deposit critical=power(30%) energy=100
t=3469 A1 deposit critical=power(30%) energy=100
t=3659 A0 gather critical=power(26%) energy=86
t=3661 A1 gather critical=power(26%) energy=86
t=3679 A0 gather critical=power(26%) energy=86
t=3681 A1 gather critical=power(26%) energy=86
t=3699 A0 gather critical=power(25%) energy=86
t=3701 A1 gather critical=power(25%) energy=86
t=3719 A0 gather critical=power(25%) energy=85
t=3721 A1 gather critical=power(25%) energy=85
t=4064 A0 noop critical=power(18%) energy=91
t=4076 A1 noop critical=power(18%) energy=92
t=4088 A0 process critical=power(18%) energy=95
t=4089 A1 process critical=power(18%) energy=94
t=4123 A0 deposit critical=power(17%) energy=99
t=4124 A0 process critical=power(23%) energy=99
t=4125 A1 deposit critical=power(23%) energy=99
t=4126 A1 process critical=power(29%) energy=99
t=4159 A0 deposit critical=power(28%) energy=100
t=4160 A0 process critical=power(34%) energy=100
t=4161 A1 deposit critical=power(34%) energy=100
t=4162 A1 process critical=power(40%) energy=100
t=4195 A0 deposit critical=power(39%) energy=100
t=4196 A0 process critical=power(45%) energy=100
t=4197 A1 deposit critical=power(45%) energy=100
t=4198 A1 process critical=biofilter(49%) energy=100
t=4231 A0 deposit critical=biofilter(49%) energy=100
t=4233 A1 deposit critical=biofilter(49%) energy=100
t=4502 A0 gather critical=biofilter(47%) energy=81
t=4504 A1 gather critical=biofilter(47%) energy=81
t=4522 A0 gather critical=biofilter(47%) energy=80
t=4524 A1 gather critical=biofilter(47%) energy=80
t=4542 A0 gather critical=biofilter(47%) energy=80
t=4544 A1 gather critical=biofilter(47%) energy=80
t=4562 A0 gather critical=biofilter(47%) energy=79
t=4564 A1 gather critical=biofilter(47%) energy=79
t=5070 A0 noop critical=biofilter(44%) energy=91
t=5082 A1 noop critical=biofilter(44%) energy=93
t=5094 A0 process critical=biofilter(44%) energy=95
t=5095 A1 process critical=biofilter(44%) energy=95
t=5129 A0 deposit critical=biofilter(44%) energy=99
t=5130 A0 process critical=power(45%) energy=99
t=5131 A1 deposit critical=power(45%) energy=99
t=5132 A1 process critical=power(45%) energy=99
t=5165 A0 deposit critical=power(44%) energy=100
t=5166 A0 process critical=power(44%) energy=100
t=5167 A1 deposit critical=power(44%) energy=100
t=5168 A1 process critical=power(44%) energy=100
t=5201 A0 deposit critical=power(44%) energy=100
t=5202 A0 process critical=power(44%) energy=100
t=5203 A1 deposit critical=power(44%) energy=100
t=5204 A1 process critical=power(44%) energy=100
t=5237 A0 deposit critical=power(43%) energy=100
t=5239 A1 deposit critical=power(43%) energy=100
t=5429 A0 gather critical=power(39%) energy=86
t=5431 A1 gather critical=power(39%) energy=86
t=5449 A0 gather critical=power(39%) energy=86
t=5451 A1 gather critical=power(39%) energy=86
t=5469 A0 gather critical=power(38%) energy=86
t=5471 A1 gather critical=power(38%) energy=86
t=5489 A0 gather critical=power(38%) energy=85
t=5491 A1 gather critical=power(38%) energy=85
t=5834 A0 noop critical=power(31%) energy=91
t=5846 A1 noop critical=power(31%) energy=92
t=5858 A0 process critical=power(31%) energy=95
t=5859 A1 process critical=power(31%) energy=94
t=5893 A0 deposit critical=power(30%) energy=99
t=5894 A0 process critical=power(36%) energy=99
t=5895 A1 deposit critical=power(36%) energy=99
t=5896 A1 process critical=power(42%) energy=99
t=5929 A0 deposit critical=power(41%) energy=100
t=5930 A0 process critical=power(47%) energy=100
t=5931 A1 deposit critical=power(47%) energy=100
t=5932 A1 process critical=thermal(49%) energy=100
t=5965 A0 deposit critical=thermal(48%) energy=100
t=5966 A0 process critical=thermal(48%) energy=100
t=5967 A1 deposit critical=thermal(48%) energy=100
t=5968 A1 process critical=thermal(48%) energy=100
t=6001 A0 deposit critical=thermal(48%) energy=100
t=6003 A1 deposit critical=thermal(48%) energy=100
t=6163 A0 gather critical=thermal(46%) energy=88
t=6165 A1 gather critical=thermal(46%) energy=88
t=6183 A0 gather critical=thermal(46%) energy=88
t=6185 A1 gather critical=thermal(46%) energy=88
t=6203 A0 gather critical=thermal(46%) energy=87
t=6205 A1 gather critical=thermal(46%) energy=87
t=6223 A0 gather critical=thermal(45%) energy=86
t=6225 A1 gather critical=thermal(45%) energy=86
t=6526 A0 noop critical=thermal(42%) energy=92
t=6538 A1 noop critical=thermal(42%) energy=93
t=6550 A0 process critical=thermal(41%) energy=95
t=6551 A1 process critical=thermal(41%) energy=95
t=6585 A0 deposit critical=thermal(41%) energy=100
t=6586 A0 process critical=thermal(45%) energy=100
t=6587 A1 deposit critical=thermal(45%) energy=100
t=6588 A1 process critical=thermal(49%) energy=100
t=6621 A0 deposit critical=thermal(49%) energy=100
t=6622 A0 process critical=thermal(51%) energy=100
t=6623 A1 deposit critical=thermal(51%) energy=100
t=6624 A1 process critical=thermal(53%) energy=100
t=6657 A0 deposit critical=thermal(52%) energy=100
t=6658 A0 process critical=thermal(54%) energy=100
t=6659 A1 deposit critical=thermal(54%) energy=100
t=6660 A1 process critical=thermal(56%) energy=100
t=6693 A0 deposit critical=thermal(56%) energy=100
t=6695 A1 deposit critical=thermal(58%) energy=100
t=6855 A0 gather critical=thermal(58%) energy=88
t=6857 A1 gather critical=thermal(58%) energy=88
t=6875 A0 gather critical=thermal(57%) energy=88
t=6877 A1 gather critical=thermal(57%) energy=88
t=6895 A0 gather critical=thermal(57%) energy=87
t=6897 A1 gather critical=thermal(57%) energy=87
t=6915 A0 gather critical=thermal(57%) energy=86
t=6917 A1 gather critical=thermal(57%) energy=86
t=7218 A0 noop critical=power(52%) energy=92
t=7230 A1 noop critical=power(52%) energy=93
t=7242 A0 process critical=power(51%) energy=95
t=7243 A1 process critical=power(51%) energy=95
t=7277 A0 deposit critical=power(51%) energy=100
t=7278 A0 process critical=power(51%) energy=100
t=7279 A1 deposit critical=power(51%) energy=100
t=7280 A1 process critical=power(51%) energy=100
t=7313 A0 deposit critical=power(50%) energy=100
t=7314 A0 process critical=power(50%) energy=100
t=7315 A1 deposit critical=power(50%) energy=100
t=7316 A1 process critical=power(50%) energy=100
t=7349 A0 deposit critical=power(49%) energy=100
t=7350 A0 process critical=power(49%) energy=100
t=7351 A1 deposit critical=power(49%) energy=100
t=7352 A1 process critical=power(49%) energy=100
t=7385 A0 deposit critical=power(49%) energy=100
t=7387 A1 deposit critical=power(49%) energy=100
t=7577 A0 gather critical=power(45%) energy=86
t=7579 A1 gather critical=power(45%) energy=86
t=7597 A0 gather critical=power(44%) energy=86
t=7599 A1 gather critical=power(44%) energy=86
t=7617 A0 gather critical=power(44%) energy=86
t=7619 A1 gather critical=power(44%) energy=86
t=7637 A0 gather critical=power(44%) energy=85
t=7639 A1 gather critical=power(44%) energy=85
t=7982 A0 noop critical=power(37%) energy=91
t=7994 A1 noop critical=power(37%) energy=92
t=8006 A0 process critical=power(36%) energy=95
t=8007 A1 process critical=power(36%) energy=94
t=8041 A0 deposit critical=power(36%) energy=99
t=8042 A0 process critical=power(42%) energy=99
t=8043 A1 deposit critical=power(42%) energy=99
t=8044 A1 process critical=power(48%) energy=99
t=8077 A0 deposit critical=power(47%) energy=100
t=8078 A0 process critical=power(49%) energy=100
t=8079 A1 deposit critical=power(49%) energy=100
t=8080 A1 process critical=power(51%) energy=100
t=8113 A0 deposit critical=power(50%) energy=100
t=8114 A0 process critical=power(52%) energy=100
t=8115 A1 deposit critical=power(52%) energy=100
t=8116 A1 process critical=power(54%) energy=100
t=8149 A0 deposit critical=power(54%) energy=100
t=8151 A1 deposit critical=power(56%) energy=100
t=8341 A0 gather critical=power(54%) energy=86
t=8343 A1 gather critical=power(54%) energy=86
t=8361 A0 gather critical=power(53%) energy=86
t=8363 A1 gather critical=power(53%) energy=86
t=8381 A0 gather critical=power(53%) energy=86
t=8383 A1 gather critical=power(53%) energy=86
t=8401 A0 gather critical=power(53%) energy=85
t=8403 A1 gather critical=power(53%) energy=85
t=8746 A0 noop critical=power(46%) energy=91
t=8758 A1 noop critical=power(46%) energy=92
t=8770 A0 process critical=power(45%) energy=95
t=8771 A1 process critical=power(45%) energy=94
t=8805 A0 deposit critical=power(45%) energy=99
t=8806 A0 process critical=power(49%) energy=99
t=8807 A1 deposit critical=power(49%) energy=99
t=8808 A1 process critical=thermal(50%) energy=99
t=8841 A0 deposit critical=thermal(50%) energy=100
t=8842 A0 process critical=thermal(50%) energy=100
t=8843 A1 deposit critical=thermal(50%) energy=100
t=8844 A1 process critical=thermal(50%) energy=100
t=8877 A0 deposit critical=thermal(49%) energy=100
t=8878 A0 process critical=thermal(49%) energy=100
t=8879 A1 deposit critical=thermal(49%) energy=100
t=8880 A1 process critical=thermal(49%) energy=100
t=8913 A0 deposit critical=thermal(49%) energy=100
t=8915 A1 deposit critical=thermal(49%) energy=100
t=9075 A0 gather critical=thermal(47%) energy=88
t=9077 A1 gather critical=thermal(47%) energy=88
t=9095 A0 gather critical=thermal(47%) energy=88
t=9097 A1 gather critical=thermal(47%) energy=88
t=9115 A0 gather critical=thermal(47%) energy=87
t=9117 A1 gather critical=thermal(47%) energy=87
t=9135 A0 gather critical=thermal(46%) energy=86
t=9137 A1 gather critical=thermal(46%) energy=86
t=9438 A0 noop critical=thermal(43%) energy=92
t=9450 A1 noop critical=thermal(43%) energy=93
t=9462 A0 process critical=thermal(42%) energy=95
t=9463 A1 process critical=thermal(42%) energy=95
t=9497 A0 deposit critical=thermal(42%) energy=100
t=9498 A0 process critical=thermal(46%) energy=100
t=9499 A1 deposit critical=thermal(46%) energy=100
t=9500 A1 process critical=thermal(48%) energy=100
t=9533 A0 deposit critical=thermal(48%) energy=100
t=9534 A0 process critical=power(48%) energy=100
t=9535 A1 deposit critical=power(48%) energy=100
t=9536 A1 process critical=power(48%) energy=100
t=9569 A0 deposit critical=power(48%) energy=100
t=9570 A0 process critical=power(48%) energy=100
t=9571 A1 deposit critical=power(48%) energy=100
t=9572 A1 process critical=power(48%) energy=100
t=9605 A0 deposit critical=power(47%) energy=100
t=9607 A1 deposit critical=power(47%) energy=100
t=9797 A0 gather critical=power(43%) energy=86
t=9799 A1 gather critical=power(43%) energy=86
t=9817 A0 gather critical=power(43%) energy=86
t=9819 A1 gather critical=power(43%) energy=86
t=9837 A0 gather critical=power(42%) energy=86
t=9839 A1 gather critical=power(42%) energy=86
t=9857 A0 gather critical=power(42%) energy=85
t=9859 A1 gather critical=power(42%) energy=85
t=10202 A0 noop critical=power(35%) energy=91
t=10214 A1 noop critical=power(35%) energy=92
t=10226 A0 process critical=power(35%) energy=95
t=10227 A1 process critical=power(35%) energy=94
t=10261 A0 deposit critical=power(34%) energy=99
t=10262 A0 process critical=power(40%) energy=99
t=10263 A1 deposit critical=power(40%) energy=99
t=10264 A1 process critical=power(42%) energy=99
t=10297 A0 deposit critical=power(41%) energy=100
t=10298 A0 process critical=power(43%) energy=100
t=10299 A1 deposit critical=power(43%) energy=100
t=10300 A1 process critical=power(45%) energy=100
t=10333 A0 deposit critical=power(45%) energy=100
t=10334 A0 process critical=power(47%) energy=100
t=10335 A1 deposit critical=power(47%) energy=100
t=10336 A1 process critical=biofilter(47%) energy=100
t=10369 A0 deposit critical=biofilter(47%) energy=100
t=10371 A1 deposit critical=biofilter(47%) energy=100
t=10640 A0 gather critical=biofilter(45%) energy=81
t=10642 A1 gather critical=biofilter(45%) energy=81
t=10660 A0 gather critical=biofilter(45%) energy=80
t=10662 A1 gather critical=biofilter(45%) energy=80
t=10680 A0 gather critical=biofilter(45%) energy=80
t=10682 A1 gather critical=biofilter(45%) energy=80
t=10700 A0 gather critical=biofilter(45%) energy=79
t=10702 A1 gather critical=biofilter(45%) energy=79
t=11208 A0 noop critical=power(35%) energy=91
t=11220 A1 noop critical=power(35%) energy=93
t=11232 A0 process critical=power(35%) energy=95
t=11233 A1 process critical=power(35%) energy=95
t=11267 A0 deposit critical=power(34%) energy=99
t=11268 A0 process critical=power(34%) energy=99
t=11269 A1 deposit critical=power(34%) energy=99
t=11270 A1 process critical=power(34%) energy=99
t=11303 A0 deposit critical=power(34%) energy=100
t=11304 A0 process critical=power(34%) energy=100
t=11305 A1 deposit critical=power(34%) energy=100
t=11306 A1 process critical=power(34%) energy=100
t=11339 A0 deposit critical=power(33%) energy=100
t=11340 A0 process critical=power(33%) energy=100
t=11341 A1 deposit critical=power(33%) energy=100
t=11342 A1 process critical=power(33%) energy=100
t=11375 A0 deposit critical=power(32%) energy=100
t=11377 A1 deposit critical=power(32%) energy=100
t=11567 A0 gather critical=power(28%) energy=86
t=11569 A1 gather critical=power(28%) energy=86
t=11587 A0 gather critical=power(28%) energy=86
t=11589 A1 gather critical=power(28%) energy=86
t=11607 A0 gather critical=power(28%) energy=86
t=11609 A1 gather critical=power(28%) energy=86
t=11627 A0 gather critical=power(27%) energy=85
t=11629 A1 gather critical=power(27%) energy=85
t=11972 A0 noop critical=power(20%) energy=91
t=11984 A1 noop critical=power(20%) energy=92
t=11996 A0 process critical=power(20%) energy=95
t=11997 A1 process critical=power(20%) energy=94
t=12031 A0 deposit critical=power(19%) energy=99
t=12032 A0 process critical=power(25%) energy=99
t=12033 A1 deposit critical=power(25%) energy=99
t=12034 A1 process critical=power(29%) energy=99
t=12067 A0 deposit critical=power(29%) energy=100
t=12068 A0 process critical=thermal(29%) energy=100
t=12069 A1 deposit critical=thermal(29%) energy=100
t=12070 A1 process critical=thermal(29%) energy=100
t=12103 A0 deposit critical=thermal(29%) energy=100
t=12104 A0 process critical=thermal(29%) energy=100
t=12105 A1 deposit critical=thermal(29%) energy=100
t=12106 A1 process critical=thermal(29%) energy=100
t=12139 A0 deposit critical=thermal(28%) energy=100
t=12141 A1 deposit critical=thermal(28%) energy=100
t=12301 A0 gather critical=thermal(26%) energy=88
t=12303 A1 gather critical=thermal(26%) energy=88
t=12321 A0 gather critical=thermal(26%) energy=88
t=12323 A1 gather critical=thermal(26%) energy=88
t=12341 A0 gather critical=thermal(26%) energy=87
t=12343 A1 gather critical=thermal(26%) energy=87
t=12361 A0 gather critical=thermal(26%) energy=86
t=12363 A1 gather critical=thermal(26%) energy=86
t=12664 A0 noop critical=thermal(22%) energy=92
t=12676 A1 noop critical=thermal(22%) energy=93
t=12688 A0 process critical=thermal(22%) energy=95
t=12689 A1 process critical=thermal(22%) energy=95
t=12723 A0 deposit critical=thermal(21%) energy=100
t=12724 A0 process critical=thermal(25%) energy=100
t=12725 A1 deposit critical=thermal(25%) energy=100
t=12726 A1 process critical=thermal(27%) energy=100
t=12759 A0 deposit critical=thermal(27%) energy=100
t=12760 A0 process critical=power(27%) energy=100
t=12761 A1 deposit critical=power(27%) energy=100
t=12762 A1 process critical=power(27%) energy=100
t=12795 A0 deposit critical=power(26%) energy=100
t=12796 A0 process critical=power(26%) energy=100
t=12797 A1 deposit critical=power(26%) energy=100
t=12798 A1 process critical=power(26%) energy=100
t=12831 A0 deposit critical=power(25%) energy=100
t=12833 A1 deposit critical=power(25%) energy=100
t=13023 A0 gather critical=power(22%) energy=86
t=13025 A1 gather critical=power(22%) energy=86
t=13043 A0 gather critical=power(21%) energy=86
t=13045 A1 gather critical=power(21%) energy=86
t=13063 A0 gather critical=power(21%) energy=86
t=13065 A1 gather critical=power(21%) energy=86
t=13083 A0 gather critical=power(21%) energy=85
t=13085 A1 gather critical=power(20%) energy=85
t=13428 A0 noop critical=power(14%) energy=91
t=13440 A1 noop critical=power(14%) energy=92
t=13452 A0 process critical=power(13%) energy=95
t=13453 A1 process critical=power(13%) energy=94
t=13487 A0 deposit critical=power(13%) energy=99
t=13488 A0 process critical=power(19%) energy=99
t=13489 A1 deposit critical=power(19%) energy=99
t=13490 A1 process critical=power(21%) energy=99
t=13523 A0 deposit critical=power(20%) energy=100
t=13524 A0 process critical=power(22%) energy=100
t=13525 A1 deposit critical=power(22%) energy=100
t=13526 A1 process critical=power(24%) energy=100
t=13559 A0 deposit critical=power(23%) energy=100
t=13560 A0 process critical=power(25%) energy=100
t=13561 A1 deposit critical=power(25%) energy=100
t=13562 A1 process critical=power(27%) energy=100
t=13595 A0 deposit critical=power(26%) energy=100
t=13597 A1 deposit critical=power(28%) energy=100
t=13759 A1 gather critical=thermal(27%) energy=88
t=13779 A1 gather critical=thermal(27%) energy=88
t=13787 A0 gather critical=thermal(27%) energy=86
t=13799 A1 gather critical=thermal(26%) energy=87
t=13807 A0 gather critical=power(26%) energy=86
t=13819 A1 gather critical=power(26%) energy=86
t=13827 A0 gather critical=power(26%) energy=86
t=13847 A0 gather critical=power(25%) energy=85
t=14118 A1 noop critical=power(20%) energy=91
t=14130 A1 process critical=power(20%) energy=93
t=14165 A1 deposit critical=power(19%) energy=97
t=14166 A1 process critical=power(19%) energy=98
t=14186 A0 noop critical=power(19%) energy=90
t=14187 A0 process critical=power(19%) energy=90
t=14201 A1 deposit critical=power(19%) energy=100
t=14202 A1 process critical=power(19%) energy=100
t=14222 A0 deposit critical=power(18%) energy=95
t=14223 A0 process critical=power(22%) energy=95
t=14237 A1 deposit critical=power(22%) energy=100
t=14238 A1 process critical=power(22%) energy=100
t=14258 A0 deposit critical=power(21%) energy=100
t=14259 A0 process critical=power(23%) energy=100
t=14273 A1 deposit critical=power(23%) energy=100
t=14294 A0 deposit critical=power(23%) energy=100
t=14295 A0 process critical=power(25%) energy=100
t=14330 A0 deposit critical=power(24%) energy=100
t=14465 A1 gather critical=power(23%) energy=86
t=14485 A1 gather critical=power(23%) energy=86
t=14505 A1 gather critical=power(23%) energy=86
t=14522 A0 gather critical=power(22%) energy=86
t=14525 A1 gather critical=power(22%) energy=85
t=14542 A0 gather critical=power(22%) energy=86
t=14562 A0 gather critical=power(21%) energy=86
t=14582 A0 gather critical=power(21%) energy=85
t=14865 A1 noop critical=power(15%) energy=90
t=14877 A1 process critical=power(15%) energy=92
t=14912 A1 deposit critical=power(15%) energy=97
t=14913 A1 process critical=power(19%) energy=97
t=14921 A0 noop critical=power(18%) energy=90
t=14922 A0 process critical=power(18%) energy=90
t=14948 A1 deposit critical=power(18%) energy=100
t=14949 A1 process critical=power(20%) energy=100
t=14957 A0 deposit critical=power(20%) energy=95
t=14958 A0 process critical=thermal(20%) energy=95
t=14984 A1 deposit critical=thermal(20%) energy=100
t=14985 A1 process critical=thermal(20%) energy=100
t=14993 A0 deposit critical=thermal(20%) energy=100
t=14994 A0 process critical=thermal(20%) energy=100
t=15020 A1 deposit critical=thermal(20%) energy=100
t=15029 A0 deposit critical=thermal(20%) energy=100
t=15030 A0 process critical=thermal(20%) energy=100
t=15065 A0 deposit critical=thermal(19%) energy=100
t=15182 A1 gather critical=thermal(18%) energy=88
t=15202 A1 gather critical=thermal(18%) energy=88
t=15222 A1 gather critical=thermal(17%) energy=87
t=15227 A0 gather critical=thermal(17%) energy=88
t=15242 A1 gather critical=thermal(17%) energy=86
t=15247 A0 gather critical=thermal(17%) energy=88
t=15267 A0 gather critical=thermal(17%) energy=87
t=15287 A0 gather critical=thermal(17%) energy=86
t=15540 A1 noop critical=thermal(14%) energy=91
t=15552 A1 process critical=thermal(13%) energy=93
t=15580 A0 noop critical=thermal(13%) energy=90
t=15581 A0 process critical=thermal(13%) energy=90
t=15587 A1 deposit critical=thermal(13%) energy=97
t=15588 A1 process critical=thermal(15%) energy=97
t=15616 A0 deposit critical=thermal(15%) energy=95
t=15617 A0 process critical=thermal(17%) energy=95
t=15623 A1 deposit critical=thermal(17%) energy=100
t=15624 A1 process critical=thermal(19%) energy=100
t=15652 A0 deposit critical=power(18%) energy=100
t=15653 A0 process critical=power(18%) energy=100
t=15659 A1 deposit critical=power(18%) energy=100
t=15660 A1 process critical=power(18%) energy=100
t=15688 A0 deposit critical=power(17%) energy=100
t=15689 A0 process critical=power(17%) energy=100
t=15695 A1 deposit critical=power(17%) energy=100
t=15724 A0 deposit critical=power(17%) energy=100
t=15887 A1 gather critical=power(13%) energy=86
t=15907 A1 gather critical=power(13%) energy=86
t=15916 A0 gather critical=power(13%) energy=86
t=15927 A1 gather critical=power(13%) energy=86
t=15936 A0 gather critical=power(12%) energy=86
t=15947 A1 gather critical=power(12%) energy=85
t=15956 A0 gather critical=power(12%) energy=86
t=15976 A0 gather critical=power(12%) energy=85
t=16295 A1 noop critical=power(5%) energy=91
t=16307 A1 process critical=power(5%) energy=93
t=16315 A0 noop critical=power(5%) energy=90
t=16316 A0 process critical=power(5%) energy=90
t=16342 A1 deposit critical=power(4%) energy=98
t=16343 A1 process critical=power(10%) energy=98
t=16351 A0 deposit critical=power(10%) energy=95
t=16352 A0 process critical=power(12%) energy=95
t=16378 A1 deposit critical=power(12%) energy=100
t=16379 A1 process critical=power(14%) energy=100
t=16387 A0 deposit critical=power(14%) energy=100
t=16388 A0 process critical=power(15%) energy=100
t=16414 A1 deposit critical=power(15%) energy=100
t=16415 A1 process critical=power(17%) energy=100
t=16423 A0 deposit critical=power(17%) energy=100
t=16424 A0 process critical=power(19%) energy=100
t=16450 A1 deposit critical=power(18%) energy=100
t=16459 A0 deposit critical=thermal(18%) energy=100
t=16612 A1 gather critical=thermal(17%) energy=88
t=16621 A0 gather critical=thermal(17%) energy=88
t=16632 A1 gather critical=thermal(16%) energy=88
t=16641 A0 gather critical=thermal(16%) energy=88
t=16652 A1 gather critical=thermal(16%) energy=87
t=16661 A0 gather critical=thermal(16%) energy=87
t=16672 A1 gather critical=thermal(16%) energy=86
t=16681 A0 gather critical=thermal(16%) energy=86
t=16970 A1 noop critical=power(12%) energy=91
t=16982 A0 noop critical=power(12%) energy=91
t=16994 A1 process critical=power(12%) energy=94
t=16995 A0 process critical=power(12%) energy=93
t=17029 A1 deposit critical=power(11%) energy=99
t=17030 A1 process critical=power(11%) energy=99
t=17031 A0 deposit critical=power(11%) energy=98
t=17032 A0 process critical=power(11%) energy=98
t=17065 A1 deposit critical=power(10%) energy=100
t=17066 A1 process critical=power(10%) energy=100
t=17067 A0 deposit critical=power(10%) energy=100
t=17068 A0 process critical=power(10%) energy=100
t=17101 A1 deposit critical=power(9%) energy=100
t=17102 A1 process critical=power(9%) energy=100
t=17103 A0 deposit critical=power(9%) energy=100
t=17104 A0 process critical=power(9%) energy=100
t=17137 A1 deposit critical=power(9%) energy=100
t=17139 A0 deposit critical=power(9%) energy=100
t=17329 A1 gather critical=power(5%) energy=86
t=17331 A0 gather critical=power(5%) energy=86
t=17349 A1 gather critical=power(5%) energy=86
t=17351 A0 gather critical=power(5%) energy=86
t=17369 A1 gather critical=power(4%) energy=86
t=17371 A0 gather critical=power(4%) energy=86
t=17389 A1 gather critical=power(4%) energy=85
t=17391 A0 gather critical=power(4%) energy=85
t=17734 A1 noop critical=power(0%) energy=91
t=17746 A0 noop critical=power(0%) energy=92
t=17758 A1 process critical=power(0%) energy=95
t=17759 A0 process critical=power(0%) energy=94
t=17878 A1 deposit critical=power(0%) energy=100
t=17879 A1 process critical=power(6%) energy=100
t=17880 A0 deposit critical=power(6%) energy=100
t=17881 A0 process critical=power(8%) energy=100
t=17914 A1 deposit critical=power(7%) energy=100
t=17915 A1 process critical=power(9%) energy=100
t=17916 A0 deposit critical=power(9%) energy=100
t=17917 A0 process critical=power(11%) energy=100
t=17950 A1 deposit critical=power(11%) energy=100
t=17951 A1 process critical=power(13%) energy=100
t=17952 A0 deposit critical=power(13%) energy=100
t=17953 A0 process critical=power(15%) energy=100
t=17986 A1 deposit critical=power(14%) energy=100
t=17988 A0 deposit critical=power(16%) energy=100
