## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k8/s30_a1 controller=heuristic condition=heuristic_E133B50_k8 config=econ_m133_b50_1x arm=k8 K=8 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=26.47 cv=1.68 dispatches=680 log_steps=582 deposits(bin)=174
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9400 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2006) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3510) I=100.0
t=5400 30% T=30 P=38 B=39 (OBS t=5509) I=100.0
t=7200 40% T=36 P=32 B=36 (OBS t=7000) I=100.0
t=9000 50% T=45 P=27 B=31 (OBS t=9005) I=100.0
t=10800 60% T=47 P=25 B=27 (OBS t=11003) I=100.0
t=12600 70% T=49 P=19 B=29 (OBS t=12500) I=100.0
t=14400 80% T=39 P=25 B=25 (OBS t=14509) I=100.0
t=16200 90% T=42 P=18 B=23 (OBS t=16000) I=100.0
t=18000 100% T=32 P=17 B=19 (OBS t=18006) I=100.0
t=1500 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-669 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=669-1582 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1582-2279 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2279-3193 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 29t in 1 spans
t=3193-3864 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=3864-4758 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 25t in 1 spans
t=4758-5319 A0.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=5319-5943 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5943-6601 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 34t in 1 spans
t=6601-7321 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 54t in 2 spans
t=7321-8004 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8004-8616 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=8616-9334 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9334-10232 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 25t in 1 spans
t=10232-10847 A0.C15 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=10847-11568 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 44t in 1 spans
t=11568-12444 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=12444-13151 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13151-13829 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13829-14542 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14542-15453 A0.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=15453-16175 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 61t in 2 spans
t=16175-16665 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16665-17370 A0.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=17370-18006 A0.C25 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t
t=0-18000 A0 SUMMARY cycles=25 gathers/trip={1: 1, 2: 1, 3: 1, 4: 22} zone_lanes={'T': 16, 'B/T': 28, 'P': 50} mean_cycle=719t idle=325t (1.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 94, 'noop': 24, 'process': 90, 'deposit': 90}
t=26-688 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 25t in 1 spans
t=688-1602 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1602-2306 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2306-3199 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=3199-3892 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3892-4777 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4777-5471 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5471-6086 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6086-6789 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6789-7510 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=7510-8075 A1.C11 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=8075-9014 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 28t in 1 spans
t=9014-9497 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9497-10410 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=10410-11100 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11100-11608 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11608-12506 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=12506-13008 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13008-13729 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 32t in 1 spans
t=13729-14426 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14426-14973 A1.C21 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=14973-15884 A1.C22 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=15884-16597 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16597-17288 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17288-18006 A1.C25 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1
t=0-18000 A1 SUMMARY cycles=25 gathers/trip={1: 3, 2: 1, 3: 1, 4: 20} zone_lanes={'T': 11, 'B/T': 32, 'P': 45} mean_cycle=719t idle=138t (0.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 88, 'noop': 25, 'process': 85, 'deposit': 84}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18006 E.2 end of metrics log outcome=win
t=17541-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17541 A1 gather critical=biofilter(39%) energy=100
t=17561 A1 gather critical=biofilter(39%) energy=99
t=17581 A1 gather critical=biofilter(39%) energy=99
t=17603 A1 gather critical=biofilter(39%) energy=98
t=17621 A0 gather critical=biofilter(39%) energy=100
t=17648 A0 gather critical=biofilter(39%) energy=99
t=17664 A0 gather critical=biofilter(39%) energy=99
t=17694 A0 gather critical=biofilter(39%) energy=98
t=17971 A1 noop critical=power(35%) energy=90
t=17976 A1 process critical=power(35%) energy=91

## C. CONTROLLER TURN USE
t=0-1800 log_steps=58 {'move_to': 2, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:30 A1:28
t=1800-3600 log_steps=56 {'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:27 A1:29
t=3600-5400 log_steps=61 {'noop': 6, 'process': 21, 'deposit': 20, 'gather': 14} bin_action_starts=44 | per-agent A0:29 A1:32
t=5400-7200 log_steps=68 {'deposit': 20, 'process': 19, 'gather': 24, 'noop': 5} bin_action_starts=54 | per-agent A0:35 A1:33
t=7200-9000 log_steps=66 {'process': 21, 'deposit': 21, 'noop': 5, 'gather': 19} bin_action_starts=51 | per-agent A0:34 A1:32
t=9000-10800 log_steps=52 {'noop': 5, 'process': 16, 'deposit': 15, 'gather': 16} bin_action_starts=41 | per-agent A0:31 A1:21
t=10800-12600 log_steps=53 {'deposit': 18, 'noop': 5, 'process': 17, 'gather': 13} bin_action_starts=40 | per-agent A0:27 A1:26
t=12600-14400 log_steps=64 {'gather': 21, 'noop': 6, 'process': 19, 'deposit': 18} bin_action_starts=50 | per-agent A0:34 A1:30
t=14400-16200 log_steps=55 {'deposit': 17, 'process': 16, 'gather': 18, 'noop': 4} bin_action_starts=45 | per-agent A0:31 A1:24
t=16200-18000 log_steps=49 {'gather': 17, 'noop': 5, 'process': 14, 'deposit': 13} bin_action_starts=40 | per-agent A0:21 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:2 4000:2 5000:2 7000:1 8000:1 11000:4 14000:4 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 39/182

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=6 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=100
t=180 A1 gather critical=thermal(38%) energy=100
t=187 A0 gather critical=thermal(38%) energy=99
t=202 A1 gather critical=thermal(38%) energy=99
t=217 A0 gather critical=thermal(38%) energy=98
t=226 A1 gather critical=thermal(38%) energy=98
t=233 A0 gather critical=thermal(38%) energy=97
t=242 A1 gather critical=thermal(38%) energy=97
t=456 A0 noop critical=thermal(35%) energy=91
t=468 A1 noop critical=thermal(35%) energy=91
t=474 A0 process critical=thermal(35%) energy=93
t=475 A1 process critical=thermal(35%) energy=92
t=509 A0 deposit critical=thermal(35%) energy=98
t=511 A1 deposit critical=biofilter(38%) energy=97
t=516 A0 process critical=biofilter(38%) energy=99
t=517 A1 process critical=biofilter(38%) energy=98
t=548 A0 deposit critical=biofilter(37%) energy=100
t=553 A1 deposit critical=biofilter(37%) energy=100
t=564 A0 process critical=biofilter(37%) energy=100
t=572 A1 process critical=biofilter(37%) energy=100
t=596 A0 deposit critical=biofilter(37%) energy=100
t=606 A0 process critical=biofilter(37%) energy=100
t=609 A1 deposit critical=biofilter(37%) energy=100
t=616 A1 process critical=biofilter(37%) energy=100
t=642 A0 deposit critical=biofilter(37%) energy=100
t=654 A1 deposit critical=biofilter(37%) energy=100
t=930 A0 gather critical=power(35%) energy=100
t=946 A1 gather critical=power(34%) energy=100
t=954 A0 gather critical=power(34%) energy=99
t=964 A1 gather critical=power(34%) energy=99
t=976 A0 gather critical=power(34%) energy=99
t=982 A1 gather critical=power(34%) energy=99
t=992 A0 gather critical=power(34%) energy=98
t=1000 A1 gather critical=power(34%) energy=98
t=1368 A0 noop critical=power(28%) energy=91
t=1377 A1 noop critical=power(27%) energy=91
t=1386 A0 process critical=power(27%) energy=93
t=1398 A1 process critical=power(27%) energy=94
t=1418 A0 deposit critical=power(27%) energy=97
t=1429 A0 process critical=power(27%) energy=99
t=1440 A1 deposit critical=power(26%) energy=99
t=1448 A1 process critical=power(26%) energy=100
t=1464 A0 deposit critical=power(26%) energy=100
t=1468 A0 process critical=power(26%) energy=100
t=1480 A1 deposit critical=power(26%) energy=100
t=1489 A1 process critical=power(26%) energy=100
t=1500 A0 deposit critical=power(25%) energy=100
t=1508 A0 process critical=power(25%) energy=100
t=1522 A1 deposit critical=power(25%) energy=100
t=1530 A1 process critical=power(25%) energy=100
t=1550 A0 deposit critical=power(25%) energy=100
t=1569 A1 deposit critical=power(24%) energy=100
t=1757 A0 gather critical=power(21%) energy=100
t=1776 A0 gather critical=power(21%) energy=100
t=1784 A1 gather critical=power(21%) energy=100
t=1797 A0 gather critical=power(21%) energy=99
t=1803 A1 gather critical=power(20%) energy=100
t=1813 A0 gather critical=power(20%) energy=99
t=1819 A1 gather critical=power(20%) energy=99
t=1838 A1 gather critical=power(20%) energy=99
t=2056 A0 noop critical=power(16%) energy=90
t=2066 A0 process critical=power(16%) energy=92
t=2089 A1 noop critical=power(16%) energy=91
t=2100 A1 process critical=power(16%) energy=93
t=2101 A0 deposit critical=power(16%) energy=96
t=2115 A0 process critical=power(21%) energy=98
t=2131 A1 deposit critical=power(21%) energy=97
t=2152 A1 process critical=power(27%) energy=100
t=2156 A0 deposit critical=power(27%) energy=100
t=2169 A0 process critical=biofilter(30%) energy=100
t=2183 A1 deposit critical=biofilter(30%) energy=100
t=2196 A1 process critical=biofilter(30%) energy=100
t=2201 A0 deposit critical=biofilter(30%) energy=100
t=2208 A0 process critical=biofilter(30%) energy=100
t=2230 A1 deposit critical=biofilter(30%) energy=100
t=2243 A1 process critical=biofilter(30%) energy=100
t=2255 A0 deposit critical=biofilter(30%) energy=100
t=2278 A1 deposit critical=biofilter(30%) energy=100
t=2536 A0 gather critical=biofilter(28%) energy=100
t=2552 A0 gather critical=biofilter(28%) energy=99
t=2562 A1 gather critical=biofilter(28%) energy=100
t=2573 A0 gather critical=biofilter(28%) energy=99
t=2580 A1 gather critical=biofilter(28%) energy=99
t=2592 A0 gather critical=biofilter(28%) energy=98
t=2596 A1 gather critical=biofilter(28%) energy=99
t=2616 A1 gather critical=biofilter(28%) energy=98
t=2963 A0 noop critical=biofilter(26%) energy=91
t=2973 A0 process critical=biofilter(26%) energy=93
t=2994 A1 noop critical=biofilter(26%) energy=91
t=2998 A1 process critical=biofilter(26%) energy=91
t=3008 A0 deposit critical=biofilter(26%) energy=97
t=3012 A0 process critical=biofilter(30%) energy=98
t=3031 A1 deposit critical=biofilter(30%) energy=96
t=3040 A1 process critical=biofilter(34%) energy=97
t=3054 A0 deposit critical=biofilter(34%) energy=100
t=3065 A0 process critical=biofilter(38%) energy=100
t=3073 A1 deposit critical=biofilter(38%) energy=100
t=3079 A1 process critical=biofilter(42%) energy=100
t=3106 A0 deposit critical=biofilter(42%) energy=100
t=3114 A0 process critical=biofilter(46%) energy=100
t=3121 A1 deposit critical=biofilter(46%) energy=100
t=3122 A1 process critical=power(47%) energy=100
t=3155 A0 deposit critical=power(46%) energy=100
t=3158 A1 deposit critical=power(46%) energy=100
t=3370 A0 gather critical=power(43%) energy=100
t=3378 A1 gather critical=power(43%) energy=100
t=3387 A0 gather critical=power(42%) energy=100
t=3394 A1 gather critical=power(42%) energy=100
t=3411 A0 gather critical=power(42%) energy=99
t=3413 A1 gather critical=power(42%) energy=99
t=3434 A0 gather critical=power(42%) energy=99
t=3438 A1 gather critical=power(42%) energy=99
t=3675 A0 noop critical=power(38%) energy=90
t=3681 A0 process critical=power(38%) energy=91
t=3686 A1 noop critical=power(38%) energy=90
t=3696 A1 process critical=power(37%) energy=92
t=3714 A0 deposit critical=power(37%) energy=95
t=3718 A0 process critical=power(43%) energy=96
t=3728 A1 deposit critical=power(43%) energy=96
t=3734 A1 process critical=power(49%) energy=97
t=3749 A0 deposit critical=power(49%) energy=100
t=3755 A0 process critical=power(54%) energy=100
t=3769 A1 deposit critical=power(54%) energy=100
t=3774 A1 process critical=biofilter(55%) energy=100
t=3786 A0 deposit critical=biofilter(55%) energy=100
t=3787 A0 process critical=biofilter(55%) energy=100
t=3809 A1 deposit critical=biofilter(54%) energy=100
t=3820 A1 process critical=biofilter(54%) energy=100
t=3833 A0 deposit critical=biofilter(54%) energy=100
t=3856 A1 deposit critical=biofilter(54%) energy=100
t=4116 A0 gather critical=biofilter(53%) energy=100
t=4136 A0 gather critical=biofilter(53%) energy=99
t=4143 A1 gather critical=biofilter(53%) energy=100
t=4158 A0 gather critical=biofilter(53%) energy=99
t=4165 A1 gather critical=biofilter(53%) energy=99
t=4178 A0 gather critical=biofilter(53%) energy=98
t=4189 A1 gather critical=biofilter(53%) energy=99
t=4207 A1 gather critical=biofilter(53%) energy=98
t=4548 A0 noop critical=biofilter(51%) energy=91
t=4558 A0 process critical=biofilter(51%) energy=92
t=4577 A1 noop critical=biofilter(51%) energy=91
t=4591 A1 process critical=biofilter(51%) energy=93
t=4603 A0 deposit critical=biofilter(51%) energy=98
t=4613 A0 process critical=biofilter(55%) energy=100
t=4631 A1 deposit critical=biofilter(55%) energy=98
t=4632 A1 process critical=biofilter(59%) energy=98
t=4645 A0 deposit critical=biofilter(59%) energy=100
t=4658 A0 process critical=biofilter(63%) energy=100
t=4668 A1 deposit critical=biofilter(63%) energy=100
t=4676 A1 process critical=biofilter(66%) energy=100
t=4698 A0 deposit critical=biofilter(66%) energy=100
t=4705 A0 process critical=thermal(69%) energy=100
t=4711 A1 deposit critical=thermal(69%) energy=100
t=4715 A1 process critical=thermal(69%) energy=100
t=4736 A0 deposit critical=thermal(68%) energy=100
t=4747 A1 deposit critical=power(68%) energy=100
t=4936 A0 gather critical=power(65%) energy=100
t=4960 A1 gather critical=power(65%) energy=100
t=4965 A0 gather critical=power(65%) energy=100
t=4976 A1 gather critical=power(64%) energy=100
t=4994 A1 gather critical=power(64%) energy=99
t=5015 A1 gather critical=power(64%) energy=99
t=5202 A0 noop critical=power(61%) energy=90
t=5206 A0 process critical=power(61%) energy=91
t=5238 A0 deposit critical=power(60%) energy=95
t=5249 A0 process critical=thermal(63%) energy=97
t=5270 A1 noop critical=thermal(63%) energy=91
t=5281 A1 process critical=thermal(63%) energy=92
t=5291 A0 deposit critical=thermal(63%) energy=100
t=5318 A1 deposit critical=thermal(63%) energy=97
t=5327 A1 process critical=thermal(62%) energy=98
t=5360 A1 deposit critical=thermal(62%) energy=100
t=5368 A1 process critical=thermal(62%) energy=100
t=5402 A1 deposit critical=thermal(62%) energy=100
t=5410 A1 process critical=thermal(62%) energy=100
t=5442 A1 deposit critical=thermal(61%) energy=100
t=5463 A0 gather critical=thermal(61%) energy=100
t=5487 A0 gather critical=thermal(61%) energy=99
t=5509 A0 gather critical=thermal(61%) energy=98
t=5528 A0 gather critical=thermal(60%) energy=97
t=5617 A1 gather critical=thermal(60%) energy=100
t=5636 A1 gather critical=thermal(59%) energy=99
t=5656 A1 gather critical=thermal(59%) energy=98
t=5675 A1 gather critical=thermal(59%) energy=97
t=5745 A0 noop critical=thermal(58%) energy=91
t=5757 A0 process critical=thermal(58%) energy=93
t=5792 A0 deposit critical=thermal(58%) energy=97
t=5800 A0 process critical=thermal(62%) energy=98
t=5832 A0 deposit critical=thermal(61%) energy=100
t=5838 A0 process critical=thermal(63%) energy=100
t=5875 A0 deposit critical=thermal(63%) energy=100
t=5884 A0 process critical=thermal(65%) energy=100
t=5895 A1 noop critical=thermal(65%) energy=92
t=5902 A1 process critical=thermal(65%) energy=93
t=5916 A0 deposit critical=thermal(65%) energy=100
t=5934 A1 deposit critical=thermal(66%) energy=97
t=5946 A1 process critical=thermal(68%) energy=99
t=5981 A1 deposit critical=thermal(68%) energy=100
t=5985 A1 process critical=power(68%) energy=100
t=6018 A1 deposit critical=power(67%) energy=100
t=6025 A1 process critical=power(67%) energy=100
t=6059 A1 deposit critical=power(67%) energy=100
t=6099 A0 gather critical=power(66%) energy=100
t=6116 A0 gather critical=power(66%) energy=99
t=6142 A0 gather critical=power(65%) energy=98
t=6163 A0 gather critical=power(65%) energy=97
t=6259 A1 gather critical=power(63%) energy=100
t=6281 A1 gather critical=power(63%) energy=100
t=6303 A1 gather critical=power(63%) energy=99
t=6321 A1 gather critical=power(62%) energy=99
t=6373 A0 noop critical=power(61%) energy=90
t=6377 A0 process critical=power(61%) energy=91
t=6413 A0 deposit critical=power(61%) energy=95
t=6424 A0 process critical=power(61%) energy=97
t=6464 A0 deposit critical=power(60%) energy=100
t=6473 A0 process critical=power(60%) energy=100
t=6508 A0 deposit critical=power(59%) energy=100
t=6517 A0 process critical=power(59%) energy=100
t=6559 A0 deposit critical=power(58%) energy=100
t=6569 A1 noop critical=power(58%) energy=90
t=6585 A1 process critical=power(58%) energy=93
t=6626 A1 deposit critical=power(57%) energy=98
t=6637 A1 process critical=power(63%) energy=100
t=6670 A1 deposit critical=power(63%) energy=100
t=6677 A1 process critical=power(64%) energy=100
t=6713 A1 deposit critical=power(64%) energy=100
t=6720 A1 process critical=power(66%) energy=100
t=6762 A1 deposit critical=power(65%) energy=100
t=6781 A0 gather critical=power(67%) energy=100
t=6808 A0 gather critical=power(66%) energy=100
t=6826 A0 gather critical=power(66%) energy=99
t=6843 A0 gather critical=power(66%) energy=99
t=6961 A1 gather critical=power(64%) energy=100
t=6979 A1 gather critical=power(64%) energy=100
t=7000 A1 gather critical=power(63%) energy=99
t=7021 A1 gather critical=power(63%) energy=99
t=7095 A0 noop critical=power(62%) energy=91
t=7100 A0 process critical=power(62%) energy=91
t=7137 A0 deposit critical=power(61%) energy=96
t=7147 A0 process critical=power(63%) energy=98
t=7197 A0 deposit critical=power(62%) energy=100
t=7203 A0 process critical=power(64%) energy=100
t=7237 A0 deposit critical=power(63%) energy=100
t=7243 A0 process critical=power(65%) energy=100
t=7283 A1 noop critical=power(65%) energy=92
t=7291 A0 deposit critical=power(64%) energy=100
t=7299 A1 process critical=power(66%) energy=94
t=7330 A1 deposit critical=power(66%) energy=98
t=7340 A1 process critical=power(68%) energy=100
t=7384 A1 deposit critical=power(67%) energy=100
t=7396 A1 process critical=thermal(68%) energy=100
t=7431 A1 deposit critical=thermal(67%) energy=100
t=7446 A1 process critical=thermal(67%) energy=100
t=7485 A1 deposit critical=thermal(67%) energy=100
t=7494 A0 gather critical=thermal(67%) energy=100
t=7517 A0 gather critical=thermal(67%) energy=100
t=7536 A0 gather critical=thermal(66%) energy=99
t=7557 A0 gather critical=thermal(66%) energy=99
t=7656 A1 gather critical=thermal(65%) energy=100
t=7673 A1 gather critical=thermal(65%) energy=99
t=7694 A1 gather critical=thermal(65%) energy=98
t=7807 A0 noop critical=thermal(64%) energy=91
t=7816 A0 process critical=thermal(64%) energy=93
t=7847 A0 deposit critical=thermal(63%) energy=97
t=7856 A0 process critical=thermal(63%) energy=98
t=7887 A0 deposit critical=thermal(63%) energy=100
t=7893 A0 process critical=thermal(63%) energy=100
t=7906 A1 noop critical=thermal(63%) energy=91
t=7921 A1 process critical=thermal(62%) energy=93
t=7932 A0 deposit critical=thermal(62%) energy=100
t=7935 A0 process critical=thermal(62%) energy=100
t=7953 A1 deposit critical=thermal(62%) energy=98
t=7964 A1 process critical=thermal(64%) energy=99
t=7977 A0 deposit critical=thermal(64%) energy=100
t=7996 A1 deposit critical=thermal(64%) energy=100
t=8009 A1 process critical=thermal(66%) energy=100
t=8047 A1 deposit critical=thermal(65%) energy=100
t=8146 A0 gather critical=thermal(66%) energy=100
t=8169 A0 gather critical=thermal(66%) energy=99
t=8186 A0 gather critical=thermal(66%) energy=98
t=8204 A0 gather critical=thermal(66%) energy=97
t=8335 A1 gather critical=thermal(64%) energy=100
t=8359 A1 gather critical=thermal(64%) energy=99
t=8378 A1 gather critical=thermal(64%) energy=99
t=8395 A1 gather critical=thermal(64%) energy=98
t=8419 A0 noop critical=thermal(63%) energy=91
t=8435 A0 process critical=thermal(63%) energy=93
t=8469 A0 deposit critical=thermal(63%) energy=98
t=8476 A0 process critical=power(63%) energy=99
t=8510 A0 deposit critical=power(62%) energy=100
t=8517 A0 process critical=power(62%) energy=100
t=8549 A0 deposit critical=power(62%) energy=100
t=8553 A0 process critical=power(62%) energy=100
t=8592 A0 deposit critical=power(61%) energy=100
t=8794 A1 noop critical=power(58%) energy=91
t=8800 A0 gather critical=power(58%) energy=100
t=8809 A1 process critical=power(58%) energy=93
t=8821 A0 gather critical=power(57%) energy=100
t=8838 A0 gather critical=power(57%) energy=99
t=8846 A1 deposit critical=power(57%) energy=98
t=8856 A1 process critical=power(57%) energy=100
t=8874 A0 gather critical=power(56%) energy=99
t=8894 A1 deposit critical=power(56%) energy=100
t=8914 A1 process critical=power(56%) energy=100
t=8949 A1 deposit critical=power(55%) energy=100
t=8958 A1 process critical=power(55%) energy=100
t=8993 A1 deposit critical=power(55%) energy=100
t=9136 A0 noop critical=power(52%) energy=91
t=9145 A0 process critical=power(52%) energy=93
t=9181 A0 deposit critical=power(51%) energy=97
t=9183 A0 process critical=power(57%) energy=98
t=9191 A1 gather critical=power(57%) energy=100
t=9219 A0 deposit critical=power(57%) energy=100
t=9228 A0 process critical=power(59%) energy=100
t=9265 A0 deposit critical=power(58%) energy=100
t=9271 A0 process critical=power(60%) energy=100
t=9310 A0 deposit critical=power(59%) energy=100
t=9430 A1 noop critical=power(59%) energy=91
t=9441 A1 process critical=power(59%) energy=92
t=9474 A1 deposit critical=power(59%) energy=97
t=9586 A0 gather critical=power(59%) energy=100
t=9603 A0 gather critical=power(59%) energy=99
t=9621 A0 gather critical=power(58%) energy=99
t=9638 A0 gather critical=power(58%) energy=98
t=9751 A1 gather critical=power(56%) energy=100
t=9775 A1 gather critical=power(56%) energy=99
t=9800 A1 gather critical=power(55%) energy=99
t=9818 A1 gather critical=power(55%) energy=98
t=10008 A0 noop critical=power(52%) energy=90
t=10017 A0 process critical=power(52%) energy=92
t=10053 A0 deposit critical=power(51%) energy=96
t=10064 A0 process critical=power(51%) energy=98
t=10101 A0 deposit critical=power(50%) energy=100
t=10106 A0 process critical=power(50%) energy=100
t=10141 A0 deposit critical=power(50%) energy=100
t=10161 A0 process critical=power(49%) energy=100
t=10193 A1 noop critical=power(49%) energy=90
t=10200 A0 deposit critical=power(49%) energy=100
t=10205 A1 process critical=power(49%) energy=92
t=10237 A1 deposit critical=power(48%) energy=96
t=10249 A1 process critical=power(48%) energy=98
t=10288 A1 deposit critical=power(47%) energy=100
t=10295 A1 process critical=power(47%) energy=100
t=10331 A1 deposit critical=power(47%) energy=100
t=10345 A1 process critical=power(46%) energy=100
t=10386 A1 deposit critical=power(46%) energy=100
t=10412 A0 gather critical=power(45%) energy=100
t=10434 A0 gather critical=power(45%) energy=100
t=10452 A0 gather critical=power(45%) energy=99
t=10581 A1 gather critical=power(42%) energy=100
t=10602 A1 gather critical=power(42%) energy=100
t=10627 A1 gather critical=power(42%) energy=99
t=10645 A1 gather critical=power(41%) energy=99
t=10698 A0 noop critical=power(41%) energy=91
t=10708 A0 process critical=power(40%) energy=93
t=10747 A0 deposit critical=power(40%) energy=98
t=10749 A0 process critical=power(46%) energy=98
t=10781 A0 deposit critical=power(45%) energy=100
t=10790 A0 process critical=power(47%) energy=100
t=10826 A0 deposit critical=power(46%) energy=100
t=10891 A1 noop critical=power(47%) energy=90
t=10906 A1 process critical=power(47%) energy=93
t=10941 A1 deposit critical=power(47%) energy=97
t=10947 A1 process critical=power(48%) energy=98
t=10982 A1 deposit critical=power(48%) energy=100
t=10988 A1 process critical=power(50%) energy=100
t=11021 A0 gather critical=power(49%) energy=100
t=11029 A1 deposit critical=power(49%) energy=100
t=11035 A1 process critical=power(51%) energy=100
t=11041 A0 gather critical=power(51%) energy=100
t=11062 A0 gather critical=power(51%) energy=99
t=11074 A1 deposit critical=power(50%) energy=100
t=11084 A0 gather critical=power(52%) energy=99
t=11277 A1 gather critical=power(49%) energy=100
t=11329 A0 noop critical=power(48%) energy=90
t=11340 A0 process critical=power(48%) energy=92
t=11371 A0 deposit critical=power(48%) energy=96
t=11382 A0 process critical=power(49%) energy=98
t=11422 A0 deposit critical=power(49%) energy=100
t=11432 A0 process critical=power(51%) energy=100
t=11466 A0 deposit critical=power(50%) energy=100
t=11474 A0 process critical=biofilter(51%) energy=100
t=11517 A1 noop critical=biofilter(51%) energy=91
t=11527 A0 deposit critical=power(51%) energy=100
t=11538 A1 process critical=biofilter(51%) energy=94
t=11573 A1 deposit critical=biofilter(51%) energy=99
t=11818 A0 gather critical=biofilter(50%) energy=100
t=11839 A0 gather critical=biofilter(50%) energy=99
t=11857 A0 gather critical=biofilter(49%) energy=99
t=11869 A1 gather critical=power(49%) energy=100
t=11877 A0 gather critical=power(49%) energy=98
t=11892 A1 gather critical=power(49%) energy=99
t=11914 A1 gather critical=power(49%) energy=99
t=11934 A1 gather critical=power(48%) energy=98
t=12251 A0 noop critical=power(43%) energy=90
t=12263 A0 process critical=power(43%) energy=92
t=12294 A0 deposit critical=power(42%) energy=96
t=12300 A0 process critical=power(42%) energy=97
t=12310 A1 noop critical=power(42%) energy=91
t=12321 A1 process critical=power(42%) energy=93
t=12335 A0 deposit critical=power(42%) energy=100
t=12347 A0 process critical=power(42%) energy=100
t=12354 A1 deposit critical=power(41%) energy=97
t=12361 A1 process critical=power(41%) energy=98
t=12378 A0 deposit critical=power(41%) energy=100
t=12384 A0 process critical=power(41%) energy=100
t=12397 A1 deposit critical=power(41%) energy=100
t=12407 A1 process critical=power(41%) energy=100
t=12422 A0 deposit critical=power(40%) energy=100
t=12438 A1 deposit critical=power(40%) energy=100
t=12442 A1 process critical=power(40%) energy=100
t=12475 A1 deposit critical=power(39%) energy=100
t=12622 A0 gather critical=power(37%) energy=100
t=12645 A0 gather critical=power(37%) energy=100
t=12669 A0 gather critical=power(36%) energy=99
t=12677 A1 gather critical=power(36%) energy=100
t=12690 A0 gather critical=power(36%) energy=99
t=12935 A1 noop critical=power(32%) energy=92
t=12945 A0 noop critical=power(32%) energy=90
t=12956 A1 process critical=power(32%) energy=95
t=12960 A0 process critical=power(31%) energy=92
t=12987 A1 deposit critical=power(31%) energy=99
t=13000 A0 deposit critical=power(33%) energy=98
t=13001 A0 process critical=power(39%) energy=98
t=13036 A0 deposit critical=power(38%) energy=100
t=13045 A0 process critical=power(40%) energy=100
t=13084 A0 deposit critical=power(39%) energy=100
t=13090 A0 process critical=power(41%) energy=100
t=13122 A0 deposit critical=power(41%) energy=100
t=13182 A1 gather critical=power(42%) energy=100
t=13202 A1 gather critical=power(41%) energy=100
t=13221 A1 gather critical=power(41%) energy=99
t=13244 A1 gather critical=power(41%) energy=99
t=13329 A0 gather critical=power(39%) energy=100
t=13346 A0 gather critical=power(39%) energy=100
t=13363 A0 gather critical=power(39%) energy=99
t=13383 A0 gather critical=power(39%) energy=99
t=13502 A1 noop critical=power(37%) energy=91
t=13511 A1 process critical=power(36%) energy=93
t=13551 A1 deposit critical=power(36%) energy=98
t=13554 A1 process critical=power(38%) energy=98
t=13595 A1 deposit critical=power(37%) energy=100
t=13600 A1 process critical=power(39%) energy=100
t=13635 A0 noop critical=power(38%) energy=91
t=13643 A1 deposit critical=power(38%) energy=100
t=13653 A0 process critical=power(40%) energy=93
t=13662 A1 process critical=power(40%) energy=100
t=13693 A0 deposit critical=power(39%) energy=99
t=13701 A1 deposit critical=power(41%) energy=100
t=13704 A0 process critical=power(43%) energy=100
t=13735 A0 deposit critical=power(43%) energy=100
t=13744 A0 process critical=power(45%) energy=100
t=13776 A0 deposit critical=power(44%) energy=100
t=13777 A0 process critical=power(46%) energy=100
t=13808 A0 deposit critical=power(46%) energy=100
t=13902 A1 gather critical=power(46%) energy=100
t=13924 A1 gather critical=power(46%) energy=100
t=13947 A1 gather critical=power(45%) energy=99
t=13970 A1 gather critical=power(45%) energy=99
t=14014 A0 gather critical=power(44%) energy=100
t=14033 A0 gather critical=power(44%) energy=100
t=14051 A0 gather critical=power(44%) energy=99
t=14070 A0 gather critical=power(43%) energy=99
t=14214 A1 noop critical=power(41%) energy=90
t=14230 A1 process critical=power(41%) energy=92
t=14265 A1 deposit critical=power(40%) energy=97
t=14269 A1 process critical=power(42%) energy=98
t=14306 A1 deposit critical=power(41%) energy=100
t=14316 A1 process critical=power(43%) energy=100
t=14328 A0 noop critical=power(43%) energy=92
t=14338 A0 process critical=power(43%) energy=93
t=14352 A1 deposit critical=power(43%) energy=100
t=14358 A1 process critical=power(45%) energy=100
t=14369 A0 deposit critical=power(44%) energy=97
t=14380 A0 process critical=power(46%) energy=99
t=14391 A1 deposit critical=power(46%) energy=100
t=14414 A0 deposit critical=power(48%) energy=100
t=14420 A0 process critical=power(50%) energy=100
t=14461 A0 deposit critical=power(49%) energy=100
t=14472 A0 process critical=biofilter(49%) energy=100
t=14509 A0 deposit critical=biofilter(49%) energy=100
t=14604 A1 gather critical=biofilter(49%) energy=100
t=14621 A1 gather critical=biofilter(49%) energy=100
t=14798 A0 gather critical=power(47%) energy=100
t=14817 A0 gather critical=power(47%) energy=99
t=14834 A0 gather critical=power(47%) energy=99
t=14859 A1 noop critical=power(46%) energy=90
t=14863 A0 gather critical=power(46%) energy=98
t=14870 A1 process critical=power(46%) energy=92
t=14903 A1 deposit critical=power(46%) energy=96
t=14911 A1 process critical=biofilter(47%) energy=97
t=14943 A1 deposit critical=power(47%) energy=100
t=15228 A1 gather critical=power(44%) energy=100
t=15239 A0 noop critical=power(44%) energy=91
t=15254 A0 process critical=power(44%) energy=93
t=15266 A1 gather critical=power(44%) energy=99
t=15282 A1 gather critical=power(43%) energy=99
t=15293 A0 deposit critical=power(43%) energy=98
t=15297 A0 process critical=power(43%) energy=99
t=15305 A1 gather critical=power(43%) energy=98
t=15338 A0 deposit critical=power(42%) energy=100
t=15343 A0 process critical=power(42%) energy=100
t=15377 A0 deposit critical=power(42%) energy=100
t=15390 A0 process critical=power(42%) energy=100
t=15425 A0 deposit critical=power(41%) energy=100
t=15627 A0 gather critical=power(38%) energy=100
t=15653 A0 gather critical=power(37%) energy=100
t=15672 A0 gather critical=power(37%) energy=99
t=15682 A1 noop critical=power(37%) energy=91
t=15689 A1 process critical=power(37%) energy=92
t=15696 A0 gather critical=power(37%) energy=99
t=15722 A1 deposit critical=power(36%) energy=96
t=15727 A1 process critical=power(36%) energy=97
t=15759 A1 deposit critical=power(36%) energy=100
t=15769 A1 process critical=power(35%) energy=100
t=15804 A1 deposit critical=power(35%) energy=100
t=15811 A1 process critical=power(35%) energy=100
t=15851 A1 deposit critical=power(34%) energy=100
t=15939 A0 noop critical=power(33%) energy=90
t=15947 A0 process critical=power(32%) energy=92
t=15981 A0 deposit critical=power(32%) energy=96
t=15991 A0 process critical=power(36%) energy=98
t=16035 A0 deposit critical=power(35%) energy=100
t=16046 A0 process critical=power(37%) energy=100
t=16062 A1 gather critical=power(37%) energy=100
t=16089 A0 deposit critical=power(36%) energy=100
t=16103 A1 gather critical=power(38%) energy=100
t=16112 A0 process critical=power(38%) energy=100
t=16120 A1 gather critical=power(38%) energy=99
t=16141 A1 gather critical=power(37%) energy=99
t=16152 A0 deposit critical=power(37%) energy=100
t=16347 A0 gather critical=power(36%) energy=100
t=16392 A1 noop critical=power(35%) energy=90
t=16393 A1 process critical=power(35%) energy=91
t=16433 A1 deposit critical=power(34%) energy=96
t=16443 A1 process critical=power(36%) energy=97
t=16482 A1 deposit critical=power(36%) energy=100
t=16495 A1 process critical=power(37%) energy=100
t=16526 A1 deposit critical=power(37%) energy=100
t=16531 A1 process critical=power(39%) energy=100
t=16566 A1 deposit critical=power(38%) energy=100
t=16582 A0 noop critical=power(40%) energy=90
t=16596 A0 process critical=power(40%) energy=92
t=16629 A0 deposit critical=power(39%) energy=97
t=16769 A1 gather critical=power(39%) energy=100
t=16788 A1 gather critical=power(39%) energy=100
t=16811 A1 gather critical=power(38%) energy=99
t=16833 A1 gather critical=power(38%) energy=99
t=16845 A0 gather critical=power(38%) energy=100
t=16864 A0 gather critical=power(37%) energy=100
t=16883 A0 gather critical=power(37%) energy=99
t=16901 A0 gather critical=power(37%) energy=99
t=17079 A1 noop critical=power(34%) energy=90
t=17085 A1 process critical=power(34%) energy=91
t=17123 A1 deposit critical=power(33%) energy=96
t=17133 A1 process critical=power(35%) energy=98
t=17145 A0 noop critical=power(35%) energy=91
t=17156 A0 process critical=power(35%) energy=92
t=17168 A1 deposit critical=power(34%) energy=100
t=17176 A1 process critical=power(36%) energy=100
t=17190 A0 deposit critical=power(36%) energy=97
t=17196 A0 process critical=power(38%) energy=98
t=17211 A1 deposit critical=power(38%) energy=100
t=17220 A1 process critical=power(40%) energy=100
t=17232 A0 deposit critical=power(39%) energy=100
t=17252 A0 process critical=biofilter(41%) energy=100
t=17261 A1 deposit critical=biofilter(41%) energy=100
t=17287 A0 deposit critical=biofilter(40%) energy=100
t=17299 A0 process critical=biofilter(40%) energy=100
t=17338 A0 deposit critical=biofilter(40%) energy=100
t=17541 A1 gather critical=biofilter(39%) energy=100
t=17561 A1 gather critical=biofilter(39%) energy=99
t=17581 A1 gather critical=biofilter(39%) energy=99
t=17603 A1 gather critical=biofilter(39%) energy=98
t=17621 A0 gather critical=biofilter(39%) energy=100
t=17648 A0 gather critical=biofilter(39%) energy=99
t=17664 A0 gather critical=biofilter(39%) energy=99
t=17694 A0 gather critical=biofilter(39%) energy=98
t=17971 A1 noop critical=power(35%) energy=90
t=17976 A1 process critical=power(35%) energy=91
