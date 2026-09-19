## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k4/s1_a1 controller=heuristic condition=heuristic_E133B50_k4 config=econ_m133_b50_1x arm=k4 K=4 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.78 cv=1.87 dispatches=699 log_steps=582 deposits(bin)=173
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9508 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=45 P=18 B=17 (OBS t=2001) I=100.0
t=3600 20% T=37 P=29 B=30 (OBS t=3505) I=100.0
t=5400 30% T=36 P=28 B=41 (OBS t=5503) I=100.0
t=7200 40% T=36 P=32 B=38 (OBS t=7000) I=100.0
t=9000 50% T=33 P=32 B=33 (OBS t=9000) I=100.0
t=10800 60% T=30 P=27 B=29 (OBS t=11002) I=100.0
t=12600 70% T=24 P=24 B=25 (OBS t=12502) I=100.0
t=14400 80% T=27 P=20 B=21 (OBS t=14501) I=100.0
t=16200 90% T=41 P=13 B=19 (OBS t=16004) I=100.0
t=18000 100% T=43 P=9 B=23 (OBS t=18000) I=100.0
t=1621 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-595 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=595-1447 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1447-2088 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2088-2948 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2948-3590 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3590-4454 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4454-5038 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5038-5687 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5687-6277 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6277-6748 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6748-7397 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7397-7802 A0.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7802-8445 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8445-8904 A0.C14 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=8904-9493 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9493-10025 A0.C16 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=10025-10553 A0.C17 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=10553-10962 A0.C18 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=10962-11494 A0.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11494-12133 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12133-12996 A0.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=12996-13464 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13464-13935 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13935-14406 A0.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14406-15254 A0.C25 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=15254-15779 A0.C26 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=15779-16436 A0.C27 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16436-16962 A0.C28 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=16962-17824 A0.C29 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=17824-18000 A0.C30 Z0>Z3 150t | gather x1 Z3(P)
t=0-18000 A0 SUMMARY cycles=30 gathers/trip={1: 7, 2: 6, 4: 17} zone_lanes={'T': 20, 'B/T': 24, 'P': 43} mean_cycle=599t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 87, 'noop': 29, 'process': 86, 'deposit': 86}
t=28-617 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=617-1472 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1472-2115 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2115-2955 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2955-3601 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3601-4458 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4458-5059 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5059-5540 A1.C8 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=5540-6183 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6183-6714 A1.C10 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=6714-7370 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7370-7828 A1.C12 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=7828-8471 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8471-8930 A1.C14 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=8930-9400 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9400-9988 A1.C16 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=9988-10524 A1.C17 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=10524-10993 A1.C18 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=10993-11519 A1.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11519-11970 A1.C20 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=11970-12620 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12620-13024 A1.C22 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=13024-13492 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13492-14140 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14140-14980 A1.C25 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14980-15520 A1.C26 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=15520-16104 A1.C27 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=16104-16757 A1.C28 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16757-17607 A1.C29 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=17607-18000 A1.C30 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t
t=0-18000 A1 SUMMARY cycles=30 gathers/trip={1: 4, 2: 8, 3: 3, 4: 15} zone_lanes={'T': 20, 'B/T': 20, 'P': 49} mean_cycle=599t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 89, 'noop': 29, 'process': 87, 'deposit': 87}

## E. EVENT LOG
t=0 E.1 warn: 2 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17680-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17680 A0 deposit critical=power(24%) energy=95
t=17684 A0 process critical=power(24%) energy=96
t=17718 A0 deposit critical=power(23%) energy=100
t=17722 A0 process critical=power(23%) energy=100
t=17755 A0 deposit critical=power(23%) energy=100
t=17761 A0 process critical=power(23%) energy=100
t=17781 A1 gather critical=power(22%) energy=100
t=17798 A0 deposit critical=power(22%) energy=100
t=17803 A1 gather critical=power(22%) energy=100
t=17996 A0 gather critical=power(19%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=62 {'move_to': 2, 'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=52 | per-agent A0:31 A1:31
t=1800-3600 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=3600-5400 log_steps=57 {'gather': 21, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=47 | per-agent A0:30 A1:27
t=5400-7200 log_steps=62 {'noop': 7, 'process': 18, 'deposit': 17, 'gather': 20} bin_action_starts=50 | per-agent A0:30 A1:32
t=7200-9000 log_steps=67 {'noop': 7, 'deposit': 23, 'process': 22, 'gather': 15} bin_action_starts=51 | per-agent A0:33 A1:34
t=9000-10800 log_steps=51 {'gather': 17, 'noop': 6, 'process': 14, 'deposit': 14} bin_action_starts=45 | per-agent A0:28 A1:23
t=10800-12600 log_steps=59 {'noop': 7, 'process': 17, 'deposit': 17, 'gather': 18} bin_action_starts=47 | per-agent A0:27 A1:32
t=12600-14400 log_steps=43 {'gather': 10, 'noop': 7, 'process': 13, 'deposit': 13} bin_action_starts=37 | per-agent A0:21 A1:22
t=14400-16200 log_steps=53 {'gather': 18, 'noop': 5, 'process': 15, 'deposit': 15} bin_action_starts=44 | per-agent A0:24 A1:29
t=16200-18000 log_steps=58 {'noop': 5, 'process': 18, 'gather': 17, 'deposit': 18} bin_action_starts=45 | per-agent A0:30 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:2 3000:1 4000:2 5000:1 6000:3 7000:2 8000:1 9000:1 10000:2 12000:7 14000:2 16000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 39/176

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=8 A1 move_to critical=thermal(40%) energy=100
t=163 A0 gather critical=thermal(38%) energy=100
t=174 A1 gather critical=thermal(38%) energy=100
t=183 A0 gather critical=thermal(38%) energy=99
t=191 A1 gather critical=thermal(38%) energy=99
t=201 A0 gather critical=thermal(38%) energy=98
t=207 A1 gather critical=thermal(38%) energy=98
t=217 A0 gather critical=thermal(38%) energy=97
t=224 A1 gather critical=thermal(38%) energy=97
t=430 A0 noop critical=thermal(36%) energy=90
t=432 A0 process critical=thermal(36%) energy=91
t=440 A1 noop critical=thermal(36%) energy=90
t=444 A1 process critical=thermal(36%) energy=91
t=467 A0 deposit critical=thermal(35%) energy=95
t=468 A0 process critical=biofilter(38%) energy=95
t=480 A1 deposit critical=biofilter(38%) energy=96
t=484 A1 process critical=biofilter(38%) energy=96
t=499 A0 deposit critical=biofilter(38%) energy=99
t=501 A0 process critical=biofilter(38%) energy=100
t=517 A1 deposit critical=biofilter(38%) energy=100
t=522 A1 process critical=biofilter(38%) energy=100
t=533 A0 deposit critical=biofilter(38%) energy=100
t=538 A0 process critical=biofilter(38%) energy=100
t=557 A1 deposit critical=biofilter(37%) energy=100
t=563 A1 process critical=biofilter(37%) energy=100
t=570 A0 deposit critical=biofilter(37%) energy=100
t=596 A1 deposit critical=biofilter(37%) energy=100
t=847 A0 gather critical=biofilter(36%) energy=100
t=865 A0 gather critical=power(36%) energy=99
t=869 A1 gather critical=power(36%) energy=100
t=886 A0 gather critical=power(35%) energy=99
t=889 A1 gather critical=power(35%) energy=99
t=903 A0 gather critical=power(35%) energy=98
t=907 A1 gather critical=power(35%) energy=99
t=924 A1 gather critical=power(35%) energy=98
t=1269 A0 noop critical=power(29%) energy=90
t=1273 A0 process critical=power(29%) energy=91
t=1297 A1 noop critical=power(29%) energy=91
t=1303 A1 process critical=power(29%) energy=91
t=1307 A0 deposit critical=power(29%) energy=95
t=1309 A0 process critical=power(29%) energy=95
t=1339 A1 deposit critical=power(28%) energy=96
t=1344 A0 deposit critical=power(28%) energy=100
t=1347 A1 process critical=power(28%) energy=97
t=1350 A0 process critical=power(28%) energy=100
t=1378 A1 deposit critical=power(27%) energy=100
t=1381 A1 process critical=power(27%) energy=100
t=1385 A0 deposit critical=power(27%) energy=100
t=1392 A0 process critical=power(27%) energy=100
t=1412 A1 deposit critical=power(27%) energy=100
t=1417 A1 process critical=power(27%) energy=100
t=1423 A0 deposit critical=power(27%) energy=100
t=1450 A1 deposit critical=power(26%) energy=100
t=1621 A0 gather critical=power(23%) energy=100
t=1638 A0 gather critical=power(23%) energy=100
t=1643 A1 gather critical=power(23%) energy=100
t=1654 A0 gather critical=power(23%) energy=99
t=1661 A1 gather critical=power(23%) energy=100
t=1676 A0 gather critical=power(23%) energy=99
t=1678 A1 gather critical=power(22%) energy=99
t=1698 A1 gather critical=power(22%) energy=99
t=1922 A0 noop critical=power(18%) energy=91
t=1924 A0 process critical=power(18%) energy=91
t=1941 A1 noop critical=power(18%) energy=90
t=1948 A1 process critical=power(18%) energy=91
t=1957 A0 deposit critical=power(18%) energy=95
t=1961 A0 process critical=power(24%) energy=96
t=1980 A1 deposit critical=power(24%) energy=95
t=1986 A1 process critical=power(29%) energy=96
t=1997 A0 deposit critical=power(29%) energy=100
t=2001 A0 process critical=biofilter(35%) energy=100
t=2020 A1 deposit critical=biofilter(35%) energy=100
t=2024 A1 process critical=biofilter(35%) energy=100
t=2033 A0 deposit critical=biofilter(35%) energy=100
t=2034 A0 process critical=biofilter(35%) energy=100
t=2055 A1 deposit critical=biofilter(35%) energy=100
t=2061 A1 process critical=biofilter(35%) energy=100
t=2067 A0 deposit critical=biofilter(34%) energy=100
t=2093 A1 deposit critical=biofilter(34%) energy=100
t=2339 A0 gather critical=biofilter(33%) energy=100
t=2357 A0 gather critical=biofilter(33%) energy=99
t=2370 A1 gather critical=biofilter(33%) energy=100
t=2376 A0 gather critical=biofilter(33%) energy=99
t=2386 A1 gather critical=biofilter(33%) energy=99
t=2393 A0 gather critical=biofilter(33%) energy=98
t=2408 A1 gather critical=biofilter(33%) energy=99
t=2425 A1 gather critical=biofilter(33%) energy=98
t=2761 A0 noop critical=biofilter(31%) energy=90
t=2767 A0 process critical=biofilter(31%) energy=91
t=2793 A1 noop critical=biofilter(31%) energy=90
t=2797 A1 process critical=biofilter(31%) energy=91
t=2801 A0 deposit critical=biofilter(31%) energy=96
t=2806 A0 process critical=biofilter(35%) energy=96
t=2828 A1 deposit critical=biofilter(35%) energy=95
t=2831 A1 process critical=biofilter(39%) energy=95
t=2842 A0 deposit critical=biofilter(39%) energy=100
t=2848 A0 process critical=biofilter(43%) energy=100
t=2864 A1 deposit critical=biofilter(43%) energy=100
t=2867 A1 process critical=biofilter(47%) energy=100
t=2886 A0 deposit critical=biofilter(47%) energy=100
t=2887 A0 process critical=power(51%) energy=100
t=2899 A1 deposit critical=power(50%) energy=100
t=2900 A1 process critical=power(50%) energy=100
t=2920 A0 deposit critical=power(50%) energy=100
t=2934 A1 deposit critical=power(50%) energy=100
t=3120 A0 gather critical=power(47%) energy=100
t=3131 A1 gather critical=power(47%) energy=100
t=3138 A0 gather critical=power(47%) energy=100
t=3147 A1 gather critical=power(46%) energy=100
t=3155 A0 gather critical=power(46%) energy=99
t=3163 A1 gather critical=power(46%) energy=99
t=3175 A0 gather critical=power(46%) energy=99
t=3184 A1 gather critical=power(46%) energy=99
t=3422 A0 noop critical=power(42%) energy=90
t=3425 A0 process critical=power(42%) energy=91
t=3433 A1 noop critical=power(42%) energy=91
t=3434 A1 process critical=power(42%) energy=91
t=3457 A0 deposit critical=power(41%) energy=95
t=3460 A0 process critical=power(47%) energy=95
t=3470 A1 deposit critical=power(47%) energy=95
t=3474 A1 process critical=power(53%) energy=96
t=3492 A0 deposit critical=power(53%) energy=99
t=3494 A0 process critical=power(59%) energy=100
t=3505 A1 deposit critical=power(59%) energy=100
t=3507 A1 process critical=biofilter(60%) energy=100
t=3527 A0 deposit critical=biofilter(60%) energy=100
t=3533 A0 process critical=biofilter(60%) energy=100
t=3541 A1 deposit critical=biofilter(60%) energy=100
t=3546 A1 process critical=biofilter(60%) energy=100
t=3566 A0 deposit critical=biofilter(60%) energy=100
t=3577 A1 deposit critical=biofilter(60%) energy=100
t=3841 A0 gather critical=biofilter(58%) energy=100
t=3852 A1 gather critical=biofilter(58%) energy=100
t=3859 A0 gather critical=biofilter(58%) energy=99
t=3872 A1 gather critical=biofilter(58%) energy=99
t=3877 A0 gather critical=biofilter(58%) energy=99
t=3888 A1 gather critical=biofilter(58%) energy=99
t=3893 A0 gather critical=biofilter(58%) energy=98
t=3908 A1 gather critical=biofilter(58%) energy=98
t=4265 A0 noop critical=biofilter(56%) energy=91
t=4269 A0 process critical=biofilter(56%) energy=91
t=4273 A1 noop critical=biofilter(56%) energy=90
t=4276 A1 process critical=biofilter(56%) energy=91
t=4306 A0 deposit critical=biofilter(56%) energy=96
t=4312 A1 deposit critical=biofilter(60%) energy=96
t=4317 A0 process critical=biofilter(64%) energy=98
t=4322 A1 process critical=biofilter(64%) energy=97
t=4348 A0 deposit critical=biofilter(64%) energy=100
t=4351 A0 process critical=thermal(66%) energy=100
t=4354 A1 deposit critical=thermal(66%) energy=100
t=4357 A1 process critical=thermal(66%) energy=100
t=4387 A0 deposit critical=thermal(66%) energy=100
t=4389 A1 deposit critical=thermal(66%) energy=100
t=4394 A0 process critical=thermal(66%) energy=100
t=4397 A1 process critical=thermal(66%) energy=100
t=4427 A0 deposit critical=thermal(66%) energy=100
t=4430 A1 deposit critical=thermal(66%) energy=100
t=4599 A0 gather critical=thermal(64%) energy=100
t=4603 A1 gather critical=thermal(64%) energy=100
t=4615 A0 gather critical=thermal(64%) energy=99
t=4621 A1 gather critical=thermal(64%) energy=99
t=4634 A0 gather critical=thermal(64%) energy=98
t=4642 A1 gather critical=thermal(64%) energy=98
t=4655 A0 gather critical=thermal(63%) energy=97
t=4660 A1 gather critical=thermal(63%) energy=97
t=4866 A0 noop critical=thermal(61%) energy=90
t=4873 A1 noop critical=thermal(61%) energy=90
t=4878 A0 process critical=thermal(61%) energy=92
t=4885 A1 process critical=thermal(61%) energy=92
t=4909 A0 deposit critical=thermal(61%) energy=96
t=4911 A0 process critical=thermal(65%) energy=96
t=4917 A1 deposit critical=thermal(65%) energy=96
t=4921 A1 process critical=power(65%) energy=97
t=4944 A0 deposit critical=power(65%) energy=100
t=4946 A0 process critical=power(65%) energy=100
t=4957 A1 deposit critical=power(65%) energy=100
t=4961 A1 process critical=power(65%) energy=100
t=4979 A0 deposit critical=power(64%) energy=100
t=4980 A0 process critical=power(64%) energy=100
t=4993 A1 deposit critical=power(64%) energy=100
t=5001 A1 process critical=power(64%) energy=100
t=5014 A0 deposit critical=power(64%) energy=100
t=5035 A1 deposit critical=power(63%) energy=100
t=5211 A0 gather critical=power(61%) energy=100
t=5228 A0 gather critical=power(60%) energy=100
t=5236 A1 gather critical=power(60%) energy=100
t=5244 A0 gather critical=power(60%) energy=99
t=5264 A0 gather critical=power(60%) energy=99
t=5471 A1 noop critical=power(56%) energy=90
t=5476 A1 process critical=power(56%) energy=91
t=5509 A0 noop critical=power(56%) energy=91
t=5512 A1 deposit critical=power(56%) energy=96
t=5515 A0 process critical=power(60%) energy=92
t=5552 A0 deposit critical=power(59%) energy=96
t=5558 A0 process critical=power(65%) energy=97
t=5589 A0 deposit critical=power(64%) energy=100
t=5593 A0 process critical=power(70%) energy=100
t=5625 A0 deposit critical=power(70%) energy=100
t=5630 A0 process critical=power(72%) energy=100
t=5662 A0 deposit critical=power(71%) energy=100
t=5712 A1 gather critical=thermal(71%) energy=100
t=5730 A1 gather critical=thermal(71%) energy=100
t=5749 A1 gather critical=thermal(71%) energy=99
t=5769 A1 gather critical=thermal(70%) energy=99
t=5828 A0 gather critical=thermal(70%) energy=100
t=5845 A0 gather critical=thermal(70%) energy=99
t=5864 A0 gather critical=thermal(69%) energy=98
t=5887 A0 gather critical=thermal(69%) energy=97
t=6017 A1 noop critical=power(67%) energy=91
t=6018 A1 process critical=power(67%) energy=91
t=6049 A1 deposit critical=power(67%) energy=95
t=6051 A1 process critical=thermal(67%) energy=95
t=6083 A1 deposit critical=thermal(67%) energy=100
t=6086 A1 process critical=thermal(67%) energy=100
t=6102 A0 noop critical=thermal(67%) energy=90
t=6106 A0 process critical=thermal(67%) energy=91
t=6118 A1 deposit critical=thermal(67%) energy=100
t=6126 A1 process critical=thermal(67%) energy=100
t=6144 A0 deposit critical=thermal(67%) energy=96
t=6149 A0 process critical=thermal(69%) energy=97
t=6159 A1 deposit critical=thermal(68%) energy=100
t=6181 A0 deposit critical=thermal(68%) energy=100
t=6185 A0 process critical=thermal(70%) energy=100
t=6217 A0 deposit critical=thermal(70%) energy=100
t=6220 A0 process critical=thermal(72%) energy=100
t=6253 A0 deposit critical=power(71%) energy=100
t=6327 A1 gather critical=power(70%) energy=100
t=6347 A1 gather critical=power(70%) energy=99
t=6367 A1 gather critical=power(70%) energy=98
t=6448 A0 gather critical=power(68%) energy=100
t=6572 A1 noop critical=power(66%) energy=90
t=6577 A1 process critical=power(66%) energy=91
t=6612 A1 deposit critical=power(66%) energy=96
t=6619 A1 process critical=power(65%) energy=97
t=6651 A1 deposit critical=power(65%) energy=100
t=6654 A1 process critical=power(65%) energy=100
t=6682 A0 noop critical=power(64%) energy=90
t=6690 A0 process critical=power(64%) energy=91
t=6692 A1 deposit critical=power(64%) energy=100
t=6724 A0 deposit critical=power(64%) energy=96
t=6886 A1 gather critical=power(65%) energy=100
t=6904 A1 gather critical=power(65%) energy=100
t=6921 A0 gather critical=power(64%) energy=100
t=6925 A1 gather critical=power(64%) energy=99
t=6939 A0 gather critical=power(64%) energy=100
t=6943 A1 gather critical=power(64%) energy=99
t=6957 A0 gather critical=power(64%) energy=99
t=6974 A0 gather critical=power(64%) energy=99
t=7187 A1 noop critical=power(60%) energy=90
t=7189 A1 process critical=power(60%) energy=91
t=7219 A0 noop critical=power(60%) energy=91
t=7224 A1 deposit critical=power(60%) energy=95
t=7228 A0 process critical=power(61%) energy=92
t=7233 A1 process critical=power(61%) energy=97
t=7261 A0 deposit critical=power(61%) energy=96
t=7264 A0 process critical=power(63%) energy=97
t=7270 A1 deposit critical=power(63%) energy=100
t=7275 A1 process critical=power(65%) energy=100
t=7299 A0 deposit critical=power(64%) energy=100
t=7302 A0 process critical=power(66%) energy=100
t=7308 A1 deposit critical=power(66%) energy=100
t=7309 A1 process critical=power(68%) energy=100
t=7333 A0 deposit critical=power(68%) energy=100
t=7339 A0 process critical=thermal(69%) energy=100
t=7346 A1 deposit critical=thermal(69%) energy=100
t=7370 A0 deposit critical=thermal(68%) energy=100
t=7514 A1 gather critical=thermal(67%) energy=100
t=7531 A1 gather critical=thermal(67%) energy=99
t=7538 A0 gather critical=thermal(67%) energy=100
t=7730 A1 noop critical=thermal(65%) energy=90
t=7734 A0 noop critical=thermal(65%) energy=91
t=7740 A1 process critical=thermal(65%) energy=92
t=7741 A0 process critical=thermal(65%) energy=92
t=7771 A1 deposit critical=thermal(64%) energy=96
t=7774 A0 deposit critical=thermal(66%) energy=96
t=7776 A1 process critical=power(66%) energy=96
t=7807 A1 deposit critical=power(66%) energy=100
t=7977 A0 gather critical=power(63%) energy=100
t=7994 A0 gather critical=power(63%) energy=100
t=8004 A1 gather critical=power(63%) energy=100
t=8013 A0 gather critical=power(63%) energy=99
t=8024 A1 gather critical=power(62%) energy=100
t=8034 A0 gather critical=power(62%) energy=99
t=8042 A1 gather critical=power(62%) energy=99
t=8060 A1 gather critical=power(62%) energy=99
t=8279 A0 noop critical=power(58%) energy=91
t=8281 A0 process critical=power(58%) energy=91
t=8303 A1 noop critical=power(58%) energy=90
t=8306 A1 process critical=power(58%) energy=91
t=8314 A0 deposit critical=power(58%) energy=95
t=8317 A0 process critical=power(62%) energy=96
t=8338 A1 deposit critical=power(61%) energy=95
t=8342 A1 process critical=power(63%) energy=95
t=8350 A0 deposit critical=power(63%) energy=100
t=8354 A0 process critical=thermal(64%) energy=100
t=8375 A1 deposit critical=thermal(64%) energy=100
t=8379 A1 process critical=thermal(64%) energy=100
t=8388 A0 deposit critical=thermal(64%) energy=100
t=8390 A0 process critical=thermal(64%) energy=100
t=8412 A1 deposit critical=thermal(64%) energy=100
t=8416 A1 process critical=thermal(64%) energy=100
t=8423 A0 deposit critical=thermal(64%) energy=100
t=8448 A1 deposit critical=thermal(64%) energy=100
t=8586 A0 gather critical=thermal(62%) energy=100
t=8604 A0 gather critical=thermal(62%) energy=99
t=8617 A1 gather critical=thermal(62%) energy=100
t=8634 A1 gather critical=thermal(62%) energy=99
t=8804 A0 noop critical=thermal(60%) energy=90
t=8805 A0 process critical=thermal(60%) energy=90
t=8832 A1 noop critical=thermal(60%) energy=90
t=8838 A1 process critical=thermal(60%) energy=91
t=8842 A0 deposit critical=thermal(60%) energy=95
t=8847 A0 process critical=thermal(62%) energy=96
t=8871 A1 deposit critical=thermal(61%) energy=95
t=8876 A1 process critical=thermal(63%) energy=96
t=8880 A0 deposit critical=thermal(63%) energy=100
t=8908 A1 deposit critical=thermal(65%) energy=100
t=9045 A0 gather critical=power(64%) energy=100
t=9067 A0 gather critical=power(63%) energy=99
t=9085 A0 gather critical=power(63%) energy=98
t=9101 A1 gather critical=power(63%) energy=100
t=9108 A0 gather critical=power(63%) energy=97
t=9319 A0 noop critical=power(59%) energy=90
t=9322 A0 process critical=power(59%) energy=91
t=9342 A1 noop critical=power(59%) energy=91
t=9345 A1 process critical=power(59%) energy=92
t=9353 A0 deposit critical=power(59%) energy=95
t=9359 A0 process critical=power(59%) energy=96
t=9377 A1 deposit critical=power(58%) energy=96
t=9392 A0 deposit critical=power(62%) energy=100
t=9398 A0 process critical=power(62%) energy=100
t=9431 A0 deposit critical=power(61%) energy=100
t=9433 A0 process critical=power(61%) energy=100
t=9469 A0 deposit critical=power(61%) energy=100
t=9572 A1 gather critical=power(59%) energy=100
t=9589 A1 gather critical=power(59%) energy=100
t=9608 A1 gather critical=power(58%) energy=99
t=9667 A0 gather critical=power(57%) energy=100
t=9685 A0 gather critical=power(57%) energy=100
t=9846 A1 noop critical=power(55%) energy=90
t=9850 A1 process critical=power(54%) energy=91
t=9883 A1 deposit critical=power(54%) energy=95
t=9886 A1 process critical=power(56%) energy=95
t=9919 A1 deposit critical=power(55%) energy=100
t=9925 A0 noop critical=power(57%) energy=91
t=9930 A1 process critical=power(57%) energy=100
t=9934 A0 process critical=power(57%) energy=92
t=9962 A1 deposit critical=power(57%) energy=100
t=9969 A0 deposit critical=power(58%) energy=97
t=9970 A0 process critical=power(60%) energy=97
t=10002 A0 deposit critical=power(60%) energy=100
t=10161 A1 gather critical=power(59%) energy=100
t=10178 A1 gather critical=power(59%) energy=100
t=10196 A0 gather critical=power(59%) energy=100
t=10214 A0 gather critical=power(58%) energy=100
t=10418 A1 noop critical=power(55%) energy=91
t=10422 A1 process critical=power(55%) energy=91
t=10451 A0 noop critical=power(55%) energy=90
t=10454 A0 process critical=power(55%) energy=91
t=10456 A1 deposit critical=power(55%) energy=96
t=10461 A1 process critical=power(56%) energy=96
t=10490 A0 deposit critical=power(56%) energy=95
t=10493 A0 process critical=power(58%) energy=96
t=10500 A1 deposit critical=power(58%) energy=100
t=10528 A0 deposit critical=thermal(59%) energy=100
t=10668 A1 gather critical=thermal(57%) energy=100
t=10689 A1 gather critical=thermal(57%) energy=99
t=10694 A0 gather critical=thermal(57%) energy=100
t=10889 A1 noop critical=thermal(55%) energy=90
t=10891 A0 noop critical=thermal(55%) energy=91
t=10898 A1 process critical=thermal(55%) energy=92
t=10902 A0 process critical=thermal(55%) energy=92
t=10929 A1 deposit critical=thermal(55%) energy=96
t=10935 A1 process critical=power(55%) energy=97
t=10939 A0 deposit critical=power(55%) energy=97
t=10969 A1 deposit critical=power(54%) energy=100
t=11134 A0 gather critical=power(51%) energy=100
t=11152 A0 gather critical=power(51%) energy=100
t=11165 A1 gather critical=power(51%) energy=100
t=11183 A1 gather critical=power(51%) energy=100
t=11388 A0 noop critical=power(47%) energy=90
t=11389 A0 process critical=power(47%) energy=90
t=11422 A1 noop critical=power(47%) energy=90
t=11427 A0 deposit critical=power(47%) energy=95
t=11428 A1 process critical=power(51%) energy=91
t=11430 A0 process critical=power(51%) energy=96
t=11459 A1 deposit critical=power(50%) energy=95
t=11463 A1 process critical=power(52%) energy=96
t=11471 A0 deposit critical=power(52%) energy=100
t=11495 A1 deposit critical=power(53%) energy=100
t=11660 A1 gather critical=power(53%) energy=100
t=11666 A0 gather critical=power(53%) energy=100
t=11677 A1 gather critical=power(52%) energy=99
t=11684 A0 gather critical=power(52%) energy=100
t=11701 A0 gather critical=power(52%) energy=99
t=11720 A0 gather critical=power(52%) energy=99
t=11876 A1 noop critical=power(49%) energy=90
t=11879 A1 process critical=power(49%) energy=91
t=11914 A1 deposit critical=power(49%) energy=95
t=11915 A1 process critical=power(49%) energy=95
t=11946 A1 deposit critical=power(48%) energy=99
t=11968 A0 noop critical=power(48%) energy=91
t=11970 A0 process critical=power(48%) energy=91
t=12002 A0 deposit critical=power(47%) energy=95
t=12006 A0 process critical=power(49%) energy=96
t=12039 A0 deposit critical=power(49%) energy=100
t=12042 A0 process critical=power(51%) energy=100
t=12073 A0 deposit critical=power(50%) energy=100
t=12076 A0 process critical=power(52%) energy=100
t=12109 A0 deposit critical=power(51%) energy=100
t=12141 A1 gather critical=biofilter(52%) energy=100
t=12159 A1 gather critical=biofilter(52%) energy=100
t=12179 A1 gather critical=biofilter(52%) energy=99
t=12197 A1 gather critical=biofilter(52%) energy=99
t=12384 A0 gather critical=power(49%) energy=100
t=12400 A0 gather critical=power(49%) energy=99
t=12417 A0 gather critical=power(48%) energy=99
t=12438 A0 gather critical=power(48%) energy=98
t=12444 A1 noop critical=power(48%) energy=90
t=12449 A1 process critical=power(48%) energy=91
t=12480 A1 deposit critical=power(47%) energy=95
t=12483 A1 process critical=thermal(49%) energy=96
t=12515 A1 deposit critical=power(49%) energy=100
t=12520 A1 process critical=thermal(49%) energy=100
t=12552 A1 deposit critical=thermal(48%) energy=100
t=12558 A1 process critical=thermal(48%) energy=100
t=12592 A1 deposit critical=thermal(48%) energy=100
t=12764 A1 gather critical=thermal(46%) energy=100
t=12811 A0 noop critical=thermal(46%) energy=90
t=12816 A0 process critical=thermal(46%) energy=91
t=12850 A0 deposit critical=thermal(45%) energy=96
t=12855 A0 process critical=biofilter(49%) energy=96
t=12886 A0 deposit critical=power(49%) energy=100
t=12890 A0 process critical=power(49%) energy=100
t=12924 A0 deposit critical=power(48%) energy=100
t=12927 A0 process critical=power(48%) energy=100
t=12957 A1 noop critical=power(47%) energy=90
t=12965 A0 deposit critical=power(47%) energy=100
t=12968 A1 process critical=power(47%) energy=92
t=12999 A1 deposit critical=power(47%) energy=96
t=13169 A0 gather critical=power(44%) energy=100
t=13196 A1 gather critical=power(44%) energy=100
t=13406 A0 noop critical=power(40%) energy=91
t=13412 A0 process critical=power(40%) energy=91
t=13430 A1 noop critical=power(40%) energy=90
t=13437 A1 process critical=power(40%) energy=91
t=13443 A0 deposit critical=power(40%) energy=95
t=13469 A1 deposit critical=power(43%) energy=95
t=13635 A0 gather critical=power(42%) energy=100
t=13664 A1 gather critical=power(42%) energy=100
t=13681 A1 gather critical=power(42%) energy=100
t=13702 A1 gather critical=power(41%) energy=99
t=13720 A1 gather critical=power(41%) energy=99
t=13869 A0 noop critical=power(39%) energy=90
t=13878 A0 process critical=power(38%) energy=91
t=13910 A0 deposit critical=power(38%) energy=96
t=13965 A1 noop critical=power(39%) energy=90
t=13971 A1 process critical=power(39%) energy=91
t=14006 A1 deposit critical=power(38%) energy=96
t=14010 A1 process critical=power(40%) energy=96
t=14046 A1 deposit critical=power(40%) energy=100
t=14049 A1 process critical=power(42%) energy=100
t=14082 A1 deposit critical=power(41%) energy=100
t=14083 A1 process critical=power(43%) energy=100
t=14111 A0 gather critical=power(43%) energy=100
t=14116 A1 deposit critical=power(42%) energy=100
t=14347 A0 noop critical=power(41%) energy=90
t=14353 A0 process critical=power(41%) energy=91
t=14385 A0 deposit critical=power(40%) energy=95
t=14391 A1 gather critical=biofilter(42%) energy=100
t=14407 A1 gather critical=power(42%) energy=99
t=14426 A1 gather critical=power(41%) energy=99
t=14443 A1 gather critical=power(41%) energy=98
t=14659 A0 gather critical=power(38%) energy=100
t=14675 A0 gather critical=power(37%) energy=99
t=14692 A0 gather critical=power(37%) energy=99
t=14713 A0 gather critical=power(37%) energy=98
t=14811 A1 noop critical=power(35%) energy=90
t=14812 A1 process critical=power(35%) energy=90
t=14843 A1 deposit critical=power(35%) energy=94
t=14849 A1 process critical=power(34%) energy=95
t=14881 A1 deposit critical=power(34%) energy=99
t=14890 A1 process critical=power(34%) energy=100
t=14921 A1 deposit critical=power(33%) energy=100
t=14923 A1 process critical=power(33%) energy=100
t=14957 A1 deposit critical=power(33%) energy=100
t=15084 A0 noop critical=power(31%) energy=90
t=15088 A0 process critical=power(31%) energy=91
t=15119 A0 deposit critical=power(30%) energy=95
t=15124 A0 process critical=power(30%) energy=95
t=15151 A1 gather critical=power(30%) energy=100
t=15157 A0 deposit critical=power(29%) energy=100
t=15163 A0 process critical=power(29%) energy=100
t=15172 A1 gather critical=power(29%) energy=100
t=15195 A0 deposit critical=power(29%) energy=100
t=15198 A0 process critical=power(29%) energy=100
t=15231 A0 deposit critical=power(28%) energy=100
t=15410 A1 noop critical=power(25%) energy=90
t=15413 A1 process critical=power(25%) energy=91
t=15426 A0 gather critical=power(25%) energy=100
t=15446 A0 gather critical=power(25%) energy=100
t=15450 A1 deposit critical=power(25%) energy=96
t=15459 A1 process critical=power(28%) energy=97
t=15496 A1 deposit critical=power(28%) energy=100
t=15682 A0 noop critical=power(27%) energy=90
t=15687 A0 process critical=power(27%) energy=91
t=15692 A1 gather critical=power(27%) energy=100
t=15709 A1 gather critical=power(26%) energy=100
t=15718 A0 deposit critical=power(26%) energy=95
t=15722 A0 process critical=power(28%) energy=95
t=15726 A1 gather critical=power(28%) energy=99
t=15755 A0 deposit critical=power(28%) energy=100
t=15951 A0 gather critical=power(26%) energy=100
t=15964 A1 noop critical=power(26%) energy=90
t=15967 A1 process critical=power(26%) energy=90
t=15969 A0 gather critical=power(26%) energy=100
t=15990 A0 gather critical=power(26%) energy=99
t=16004 A1 deposit critical=power(26%) energy=95
t=16008 A1 process critical=power(27%) energy=96
t=16014 A0 gather critical=power(27%) energy=99
t=16039 A1 deposit critical=power(27%) energy=100
t=16046 A1 process critical=power(29%) energy=100
t=16077 A1 deposit critical=power(28%) energy=100
t=16261 A0 noop critical=power(27%) energy=90
t=16263 A0 process critical=power(27%) energy=91
t=16275 A1 gather critical=power(27%) energy=100
t=16296 A1 gather critical=power(27%) energy=100
t=16299 A0 deposit critical=power(27%) energy=95
t=16304 A0 process critical=power(29%) energy=96
t=16315 A1 gather critical=power(28%) energy=99
t=16336 A1 gather critical=power(28%) energy=99
t=16342 A0 deposit critical=power(28%) energy=100
t=16346 A0 process critical=power(30%) energy=100
t=16377 A0 deposit critical=power(29%) energy=100
t=16378 A0 process critical=power(31%) energy=100
t=16411 A0 deposit critical=power(31%) energy=100
t=16585 A1 noop critical=power(30%) energy=91
t=16591 A1 process critical=power(30%) energy=92
t=16608 A0 gather critical=power(30%) energy=100
t=16624 A1 deposit critical=power(29%) energy=96
t=16629 A0 gather critical=power(31%) energy=100
t=16631 A1 process critical=power(31%) energy=97
t=16662 A1 deposit critical=power(31%) energy=100
t=16664 A1 process critical=power(33%) energy=100
t=16698 A1 deposit critical=power(32%) energy=100
t=16703 A1 process critical=power(34%) energy=100
t=16734 A1 deposit critical=power(34%) energy=100
t=16865 A0 noop critical=power(33%) energy=90
t=16866 A0 process critical=power(33%) energy=90
t=16898 A0 deposit critical=power(33%) energy=94
t=16903 A0 process critical=biofilter(34%) energy=95
t=16938 A0 deposit critical=biofilter(34%) energy=100
t=17008 A1 gather critical=biofilter(34%) energy=100
t=17025 A1 gather critical=biofilter(34%) energy=99
t=17043 A1 gather critical=biofilter(34%) energy=99
t=17059 A1 gather critical=biofilter(34%) energy=98
t=17217 A0 gather critical=power(32%) energy=100
t=17234 A0 gather critical=power(31%) energy=99
t=17254 A0 gather critical=power(31%) energy=99
t=17270 A0 gather critical=power(31%) energy=98
t=17423 A1 noop critical=power(28%) energy=90
t=17425 A1 process critical=power(28%) energy=90
t=17459 A1 deposit critical=power(28%) energy=95
t=17465 A1 process critical=power(28%) energy=96
t=17501 A1 deposit critical=power(27%) energy=100
t=17504 A1 process critical=power(27%) energy=100
t=17540 A1 deposit critical=power(26%) energy=100
t=17547 A1 process critical=power(26%) energy=100
t=17581 A1 deposit critical=power(26%) energy=100
t=17642 A0 noop critical=power(25%) energy=90
t=17647 A0 process critical=power(25%) energy=91
t=17680 A0 deposit critical=power(24%) energy=95
t=17684 A0 process critical=power(24%) energy=96
t=17718 A0 deposit critical=power(23%) energy=100
t=17722 A0 process critical=power(23%) energy=100
t=17755 A0 deposit critical=power(23%) energy=100
t=17761 A0 process critical=power(23%) energy=100
t=17781 A1 gather critical=power(22%) energy=100
t=17798 A0 deposit critical=power(22%) energy=100
t=17803 A1 gather critical=power(22%) energy=100
t=17996 A0 gather critical=power(19%) energy=100
