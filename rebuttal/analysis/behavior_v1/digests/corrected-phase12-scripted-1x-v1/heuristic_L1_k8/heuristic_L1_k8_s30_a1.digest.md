## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k8/s30_a1 controller=heuristic condition=heuristic_L1_k8 config=level1_1x arm=k8 K=8 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.97 cv=1.61 dispatches=693 log_steps=593 deposits(bin)=178
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9670 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=50 P=9 B=17 (OBS t=2006) I=100.0
t=3600 20% T=45 P=21 B=30 (OBS t=3510) I=100.0
t=5400 30% T=37 P=39 B=43 (OBS t=5509) I=100.0
t=7200 40% T=42 P=35 B=40 (OBS t=7000) I=100.0
t=9000 50% T=48 P=34 B=36 (OBS t=9005) I=100.0
t=10800 60% T=41 P=29 B=46 (OBS t=11003) I=100.0
t=12600 70% T=38 P=38 B=43 (OBS t=12500) I=100.0
t=14400 80% T=39 P=38 B=40 (OBS t=14509) I=100.0
t=16200 90% T=36 P=39 B=37 (OBS t=16000) I=100.0
t=18000 100% T=36 P=33 B=38 (OBS t=18006) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=511 biofilter first <= 25% (controller critical= readout)
t=930 power first <= 25% (controller critical= readout)
t=1819 power first <= 10% (controller critical= readout)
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
t=5319-5943 A0.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=5943-6601 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 34t in 1 spans
t=6601-7321 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 54t in 2 spans
t=7321-8029 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=8029-8476 A0.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 31t in 1 spans
t=8476-9133 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9133-9830 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9830-10734 A0.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 28t in 1 spans
t=10734-11947 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | deposit x4
t=11947-12444 A0.C17 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 26t in 1 spans
t=12444-13159 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13159-13729 A0.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 32t in 1 spans
t=13729-14440 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=14440-15016 A0.C21 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 36t in 1 spans
t=15016-15747 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 37t in 1 spans
t=15747-16385 A0.C23 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=16385-16874 A0.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16874-17501 A0.C25 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 27t in 1 spans
t=17501-18000 A0.C26 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=26 gathers/trip={1: 2, 2: 3, 3: 3, 4: 18} zone_lanes={'T': 18, 'B/T': 20, 'P': 51} mean_cycle=692t idle=442t (2.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 89, 'noop': 25, 'process': 85, 'deposit': 85}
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
t=7510-8466 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=8466-8946 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8946-9623 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9623-10513 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=10513-11076 A1.C15 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11076-11744 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11744-12458 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 42t in 1 spans
t=12458-13142 A1.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 81t in 3 spans
t=13142-13829 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13829-14481 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 25t in 1 spans
t=14481-15174 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15174-15871 A1.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15871-16483 A1.C23 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=16483-17196 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=17196-18000 A1.C25 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | deposit x2
t=0-18000 A1 SUMMARY cycles=25 gathers/trip={1: 1, 2: 1, 4: 23} zone_lanes={'T': 20, 'B/T': 24, 'P': 51} mean_cycle=719t idle=280t (1.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 95, 'noop': 25, 'process': 94, 'deposit': 93}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17761-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17761 A0 gather critical=biofilter(34%) energy=100
t=17783 A0 gather critical=biofilter(34%) energy=99
t=17812 A0 gather critical=biofilter(34%) energy=99
t=17832 A0 gather critical=biofilter(34%) energy=98
t=17876 A1 noop critical=power(34%) energy=90
t=17884 A1 process critical=power(34%) energy=91
t=17916 A1 deposit critical=power(34%) energy=95
t=17930 A1 process critical=power(34%) energy=97
t=17967 A1 deposit critical=power(33%) energy=100
t=17971 A1 process critical=power(33%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=58 {'move_to': 2, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:30 A1:28
t=1800-3600 log_steps=56 {'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:27 A1:29
t=3600-5400 log_steps=61 {'noop': 6, 'process': 21, 'deposit': 20, 'gather': 14} bin_action_starts=44 | per-agent A0:29 A1:32
t=5400-7200 log_steps=65 {'deposit': 19, 'process': 18, 'gather': 23, 'noop': 5} bin_action_starts=52 | per-agent A0:32 A1:33
t=7200-9000 log_steps=55 {'process': 18, 'deposit': 17, 'noop': 6, 'gather': 14} bin_action_starts=43 | per-agent A0:29 A1:26
t=9000-10800 log_steps=59 {'deposit': 19, 'process': 18, 'gather': 18, 'noop': 4} bin_action_starts=46 | per-agent A0:31 A1:28
t=10800-12600 log_steps=51 {'noop': 5, 'process': 16, 'deposit': 16, 'gather': 14} bin_action_starts=39 | per-agent A0:20 A1:31
t=12600-14400 log_steps=69 {'gather': 22, 'noop': 6, 'process': 21, 'deposit': 20} bin_action_starts=53 | per-agent A0:32 A1:37
t=14400-16200 log_steps=62 {'process': 17, 'deposit': 17, 'gather': 23, 'noop': 5} bin_action_starts=52 | per-agent A0:30 A1:32
t=16200-18000 log_steps=57 {'deposit': 18, 'process': 18, 'noop': 5, 'gather': 16} bin_action_starts=44 | per-agent A0:25 A1:32
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:2 4000:1 5000:2 7000:3 8000:1 9000:3 10000:1 11000:1 12000:5 13000:1 14000:5 15000:1 16000:1 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 36/184

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=6 A1 move_to critical=thermal(20%) energy=100
t=162 A0 gather critical=thermal(19%) energy=100
t=180 A1 gather critical=thermal(19%) energy=100
t=187 A0 gather critical=thermal(19%) energy=99
t=202 A1 gather critical=thermal(19%) energy=99
t=217 A0 gather critical=thermal(19%) energy=98
t=226 A1 gather critical=thermal(19%) energy=98
t=233 A0 gather critical=thermal(19%) energy=97
t=242 A1 gather critical=thermal(19%) energy=97
t=456 A0 noop critical=thermal(18%) energy=91
t=468 A1 noop critical=thermal(18%) energy=91
t=474 A0 process critical=thermal(18%) energy=93
t=475 A1 process critical=thermal(18%) energy=92
t=509 A0 deposit critical=thermal(18%) energy=98
t=511 A1 deposit critical=biofilter(19%) energy=97
t=516 A0 process critical=biofilter(19%) energy=99
t=517 A1 process critical=biofilter(19%) energy=98
t=548 A0 deposit critical=biofilter(19%) energy=100
t=553 A1 deposit critical=biofilter(19%) energy=100
t=564 A0 process critical=biofilter(19%) energy=100
t=572 A1 process critical=biofilter(19%) energy=100
t=596 A0 deposit critical=biofilter(19%) energy=100
t=606 A0 process critical=biofilter(19%) energy=100
t=609 A1 deposit critical=biofilter(19%) energy=100
t=616 A1 process critical=biofilter(19%) energy=100
t=642 A0 deposit critical=biofilter(19%) energy=100
t=654 A1 deposit critical=biofilter(19%) energy=100
t=930 A0 gather critical=power(18%) energy=100
t=946 A1 gather critical=power(17%) energy=100
t=954 A0 gather critical=power(17%) energy=99
t=964 A1 gather critical=power(17%) energy=99
t=976 A0 gather critical=power(17%) energy=99
t=982 A1 gather critical=power(17%) energy=99
t=992 A0 gather critical=power(17%) energy=98
t=1000 A1 gather critical=power(17%) energy=98
t=1368 A0 noop critical=power(14%) energy=91
t=1377 A1 noop critical=power(14%) energy=91
t=1386 A0 process critical=power(14%) energy=93
t=1398 A1 process critical=power(14%) energy=94
t=1418 A0 deposit critical=power(14%) energy=97
t=1429 A0 process critical=power(14%) energy=99
t=1440 A1 deposit critical=power(13%) energy=99
t=1448 A1 process critical=power(13%) energy=100
t=1464 A0 deposit critical=power(13%) energy=100
t=1468 A0 process critical=power(13%) energy=100
t=1480 A1 deposit critical=power(13%) energy=100
t=1489 A1 process critical=power(13%) energy=100
t=1500 A0 deposit critical=power(13%) energy=100
t=1508 A0 process critical=power(13%) energy=100
t=1522 A1 deposit critical=power(13%) energy=100
t=1530 A1 process critical=power(13%) energy=100
t=1550 A0 deposit critical=power(13%) energy=100
t=1569 A1 deposit critical=power(12%) energy=100
t=1757 A0 gather critical=power(11%) energy=100
t=1776 A0 gather critical=power(11%) energy=100
t=1784 A1 gather critical=power(11%) energy=100
t=1797 A0 gather critical=power(11%) energy=99
t=1803 A1 gather critical=power(11%) energy=100
t=1813 A0 gather critical=power(11%) energy=99
t=1819 A1 gather critical=power(10%) energy=99
t=1838 A1 gather critical=power(10%) energy=99
t=2056 A0 noop critical=power(9%) energy=90
t=2066 A0 process critical=power(8%) energy=92
t=2089 A1 noop critical=power(8%) energy=91
t=2100 A1 process critical=power(8%) energy=93
t=2101 A0 deposit critical=power(8%) energy=96
t=2115 A0 process critical=power(11%) energy=98
t=2131 A1 deposit critical=power(11%) energy=97
t=2152 A1 process critical=power(14%) energy=100
t=2156 A0 deposit critical=power(14%) energy=100
t=2169 A0 process critical=biofilter(16%) energy=100
t=2183 A1 deposit critical=biofilter(16%) energy=100
t=2196 A1 process critical=biofilter(16%) energy=100
t=2201 A0 deposit critical=biofilter(16%) energy=100
t=2208 A0 process critical=biofilter(16%) energy=100
t=2230 A1 deposit critical=biofilter(16%) energy=100
t=2243 A1 process critical=biofilter(16%) energy=100
t=2255 A0 deposit critical=biofilter(16%) energy=100
t=2278 A1 deposit critical=biofilter(16%) energy=100
t=2536 A0 gather critical=biofilter(16%) energy=100
t=2552 A0 gather critical=biofilter(16%) energy=99
t=2562 A1 gather critical=biofilter(16%) energy=100
t=2573 A0 gather critical=biofilter(16%) energy=99
t=2580 A1 gather critical=biofilter(16%) energy=99
t=2592 A0 gather critical=biofilter(16%) energy=98
t=2596 A1 gather critical=biofilter(16%) energy=99
t=2616 A1 gather critical=biofilter(15%) energy=98
t=2963 A0 noop critical=biofilter(15%) energy=91
t=2973 A0 process critical=biofilter(15%) energy=93
t=2994 A1 noop critical=biofilter(15%) energy=91
t=2998 A1 process critical=biofilter(15%) energy=91
t=3008 A0 deposit critical=biofilter(15%) energy=97
t=3012 A0 process critical=biofilter(17%) energy=98
t=3031 A1 deposit critical=biofilter(17%) energy=96
t=3040 A1 process critical=biofilter(19%) energy=97
t=3054 A0 deposit critical=biofilter(19%) energy=100
t=3065 A0 process critical=biofilter(21%) energy=100
t=3073 A1 deposit critical=biofilter(21%) energy=100
t=3079 A1 process critical=biofilter(23%) energy=100
t=3106 A0 deposit critical=biofilter(23%) energy=100
t=3114 A0 process critical=power(24%) energy=100
t=3121 A1 deposit critical=power(24%) energy=100
t=3122 A1 process critical=power(24%) energy=100
t=3155 A0 deposit critical=power(24%) energy=100
t=3158 A1 deposit critical=power(24%) energy=100
t=3370 A0 gather critical=power(22%) energy=100
t=3378 A1 gather critical=power(22%) energy=100
t=3387 A0 gather critical=power(22%) energy=100
t=3394 A1 gather critical=power(22%) energy=100
t=3411 A0 gather critical=power(22%) energy=99
t=3413 A1 gather critical=power(22%) energy=99
t=3434 A0 gather critical=power(22%) energy=99
t=3438 A1 gather critical=power(22%) energy=99
t=3675 A0 noop critical=power(20%) energy=90
t=3681 A0 process critical=power(20%) energy=91
t=3686 A1 noop critical=power(20%) energy=90
t=3696 A1 process critical=power(19%) energy=92
t=3714 A0 deposit critical=power(19%) energy=95
t=3718 A0 process critical=power(22%) energy=96
t=3728 A1 deposit critical=power(22%) energy=96
t=3734 A1 process critical=power(25%) energy=97
t=3749 A0 deposit critical=power(25%) energy=100
t=3755 A0 process critical=power(28%) energy=100
t=3769 A1 deposit critical=power(28%) energy=100
t=3774 A1 process critical=biofilter(29%) energy=100
t=3786 A0 deposit critical=biofilter(29%) energy=100
t=3787 A0 process critical=biofilter(29%) energy=100
t=3809 A1 deposit critical=biofilter(29%) energy=100
t=3820 A1 process critical=biofilter(29%) energy=100
t=3833 A0 deposit critical=biofilter(29%) energy=100
t=3856 A1 deposit critical=biofilter(29%) energy=100
t=4116 A0 gather critical=biofilter(29%) energy=100
t=4136 A0 gather critical=biofilter(29%) energy=99
t=4143 A1 gather critical=biofilter(29%) energy=100
t=4158 A0 gather critical=biofilter(29%) energy=99
t=4165 A1 gather critical=biofilter(29%) energy=99
t=4178 A0 gather critical=biofilter(29%) energy=98
t=4189 A1 gather critical=biofilter(29%) energy=99
t=4207 A1 gather critical=biofilter(29%) energy=98
t=4548 A0 noop critical=biofilter(28%) energy=91
t=4558 A0 process critical=biofilter(28%) energy=92
t=4577 A1 noop critical=biofilter(28%) energy=91
t=4591 A1 process critical=biofilter(28%) energy=93
t=4603 A0 deposit critical=biofilter(28%) energy=98
t=4613 A0 process critical=biofilter(30%) energy=100
t=4631 A1 deposit critical=biofilter(30%) energy=98
t=4632 A1 process critical=biofilter(32%) energy=98
t=4645 A0 deposit critical=biofilter(32%) energy=100
t=4658 A0 process critical=biofilter(34%) energy=100
t=4668 A1 deposit critical=biofilter(34%) energy=100
t=4676 A1 process critical=power(36%) energy=100
t=4698 A0 deposit critical=power(35%) energy=100
t=4705 A0 process critical=power(35%) energy=100
t=4711 A1 deposit critical=power(35%) energy=100
t=4715 A1 process critical=power(35%) energy=100
t=4736 A0 deposit critical=power(35%) energy=100
t=4747 A1 deposit critical=power(35%) energy=100
t=4936 A0 gather critical=power(34%) energy=100
t=4960 A1 gather critical=power(33%) energy=100
t=4965 A0 gather critical=power(33%) energy=100
t=4976 A1 gather critical=power(33%) energy=100
t=4994 A1 gather critical=power(33%) energy=99
t=5015 A1 gather critical=power(33%) energy=99
t=5202 A0 noop critical=power(31%) energy=90
t=5206 A0 process critical=power(31%) energy=91
t=5238 A0 deposit critical=power(31%) energy=95
t=5249 A0 process critical=power(34%) energy=97
t=5270 A1 noop critical=power(34%) energy=91
t=5281 A1 process critical=power(34%) energy=92
t=5291 A0 deposit critical=power(34%) energy=100
t=5318 A1 deposit critical=power(34%) energy=97
t=5327 A1 process critical=power(37%) energy=98
t=5360 A1 deposit critical=power(37%) energy=100
t=5368 A1 process critical=thermal(38%) energy=100
t=5402 A1 deposit critical=thermal(38%) energy=100
t=5410 A1 process critical=thermal(38%) energy=100
t=5442 A1 deposit critical=thermal(38%) energy=100
t=5495 A0 gather critical=thermal(37%) energy=100
t=5523 A0 gather critical=thermal(37%) energy=100
t=5546 A0 gather critical=thermal(37%) energy=99
t=5617 A1 gather critical=thermal(37%) energy=100
t=5636 A1 gather critical=thermal(37%) energy=99
t=5656 A1 gather critical=thermal(37%) energy=98
t=5675 A1 gather critical=thermal(37%) energy=97
t=5785 A0 noop critical=thermal(36%) energy=90
t=5792 A0 process critical=thermal(36%) energy=91
t=5832 A0 deposit critical=thermal(36%) energy=97
t=5838 A0 process critical=thermal(36%) energy=97
t=5875 A0 deposit critical=thermal(36%) energy=100
t=5884 A0 process critical=thermal(36%) energy=100
t=5895 A1 noop critical=thermal(36%) energy=92
t=5902 A1 process critical=thermal(36%) energy=93
t=5916 A0 deposit critical=thermal(36%) energy=100
t=5934 A1 deposit critical=thermal(36%) energy=97
t=5946 A1 process critical=thermal(38%) energy=99
t=5981 A1 deposit critical=thermal(38%) energy=100
t=5985 A1 process critical=power(38%) energy=100
t=6018 A1 deposit critical=power(38%) energy=100
t=6025 A1 process critical=power(38%) energy=100
t=6059 A1 deposit critical=power(38%) energy=100
t=6099 A0 gather critical=power(37%) energy=100
t=6116 A0 gather critical=power(37%) energy=99
t=6142 A0 gather critical=power(37%) energy=98
t=6163 A0 gather critical=power(37%) energy=97
t=6259 A1 gather critical=power(36%) energy=100
t=6281 A1 gather critical=power(36%) energy=100
t=6303 A1 gather critical=power(36%) energy=99
t=6321 A1 gather critical=power(35%) energy=99
t=6373 A0 noop critical=power(35%) energy=90
t=6377 A0 process critical=power(35%) energy=91
t=6413 A0 deposit critical=power(35%) energy=95
t=6424 A0 process critical=power(35%) energy=97
t=6464 A0 deposit critical=power(34%) energy=100
t=6473 A0 process critical=power(34%) energy=100
t=6508 A0 deposit critical=power(34%) energy=100
t=6517 A0 process critical=power(34%) energy=100
t=6559 A0 deposit critical=power(34%) energy=100
t=6569 A1 noop critical=power(33%) energy=90
t=6585 A1 process critical=power(33%) energy=93
t=6626 A1 deposit critical=power(33%) energy=98
t=6637 A1 process critical=power(35%) energy=100
t=6670 A1 deposit critical=power(35%) energy=100
t=6677 A1 process critical=power(36%) energy=100
t=6713 A1 deposit critical=power(35%) energy=100
t=6720 A1 process critical=power(36%) energy=100
t=6762 A1 deposit critical=power(36%) energy=100
t=6781 A0 gather critical=power(37%) energy=100
t=6808 A0 gather critical=power(37%) energy=100
t=6826 A0 gather critical=power(36%) energy=99
t=6843 A0 gather critical=power(36%) energy=99
t=6961 A1 gather critical=power(35%) energy=100
t=6979 A1 gather critical=power(35%) energy=100
t=7000 A1 gather critical=power(35%) energy=99
t=7021 A1 gather critical=power(35%) energy=99
t=7095 A0 noop critical=power(34%) energy=91
t=7100 A0 process critical=power(34%) energy=91
t=7137 A0 deposit critical=power(34%) energy=96
t=7147 A0 process critical=power(35%) energy=98
t=7197 A0 deposit critical=power(34%) energy=100
t=7203 A0 process critical=power(35%) energy=100
t=7237 A0 deposit critical=power(35%) energy=100
t=7243 A0 process critical=power(36%) energy=100
t=7283 A1 noop critical=power(36%) energy=92
t=7291 A0 deposit critical=power(36%) energy=100
t=7299 A1 process critical=power(37%) energy=94
t=7330 A1 deposit critical=power(36%) energy=98
t=7340 A1 process critical=power(37%) energy=100
t=7384 A1 deposit critical=power(37%) energy=100
t=7396 A1 process critical=power(38%) energy=100
t=7431 A1 deposit critical=power(38%) energy=100
t=7446 A1 process critical=power(38%) energy=100
t=7485 A1 deposit critical=power(38%) energy=100
t=7494 A0 gather critical=biofilter(39%) energy=100
t=7517 A0 gather critical=power(39%) energy=100
t=7536 A0 gather critical=power(39%) energy=99
t=7557 A0 gather critical=power(39%) energy=99
t=7767 A1 gather critical=power(37%) energy=100
t=7793 A1 gather critical=power(37%) energy=99
t=7807 A0 noop critical=power(37%) energy=91
t=7816 A0 process critical=power(37%) energy=93
t=7822 A1 gather critical=power(36%) energy=99
t=7847 A0 deposit critical=power(36%) energy=97
t=7856 A1 gather critical=power(37%) energy=98
t=7865 A0 process critical=power(37%) energy=99
t=7906 A0 deposit critical=power(37%) energy=100
t=7921 A0 process critical=power(38%) energy=100
t=7953 A0 deposit critical=power(37%) energy=100
t=7964 A0 process critical=thermal(38%) energy=100
t=7996 A0 deposit critical=thermal(38%) energy=100
t=8176 A0 gather critical=thermal(37%) energy=100
t=8230 A1 noop critical=thermal(37%) energy=91
t=8234 A1 process critical=thermal(37%) energy=91
t=8277 A1 deposit critical=power(37%) energy=97
t=8284 A1 process critical=power(37%) energy=98
t=8320 A1 deposit critical=power(36%) energy=100
t=8335 A1 process critical=power(36%) energy=100
t=8368 A1 deposit critical=power(36%) energy=100
t=8378 A0 noop critical=power(36%) energy=91
t=8389 A1 process critical=power(36%) energy=100
t=8395 A0 process critical=power(36%) energy=94
t=8434 A1 deposit critical=power(36%) energy=100
t=8435 A0 deposit critical=power(36%) energy=99
t=8639 A1 gather critical=power(34%) energy=100
t=8647 A0 gather critical=power(34%) energy=100
t=8668 A0 gather critical=power(34%) energy=100
t=8687 A0 gather critical=power(34%) energy=99
t=8705 A0 gather critical=power(33%) energy=99
t=8882 A1 noop critical=power(32%) energy=90
t=8886 A1 process critical=power(32%) energy=91
t=8917 A1 deposit critical=power(32%) energy=95
t=8958 A0 noop critical=power(33%) energy=91
t=8959 A0 process critical=power(33%) energy=91
t=8993 A0 deposit critical=power(33%) energy=95
t=8994 A0 process critical=power(34%) energy=95
t=9034 A0 deposit critical=power(34%) energy=100
t=9039 A0 process critical=power(35%) energy=100
t=9071 A0 deposit critical=power(34%) energy=100
t=9074 A0 process critical=power(35%) energy=100
t=9108 A0 deposit critical=power(35%) energy=100
t=9124 A1 gather critical=power(36%) energy=100
t=9145 A1 gather critical=power(36%) energy=100
t=9162 A1 gather critical=power(36%) energy=99
t=9181 A1 gather critical=power(36%) energy=99
t=9310 A0 gather critical=power(35%) energy=100
t=9327 A0 gather critical=power(34%) energy=100
t=9353 A0 gather critical=power(34%) energy=99
t=9370 A0 gather critical=power(34%) energy=99
t=9430 A1 noop critical=power(34%) energy=91
t=9441 A1 process critical=power(34%) energy=92
t=9474 A1 deposit critical=power(33%) energy=97
t=9477 A1 process critical=power(34%) energy=97
t=9508 A1 deposit critical=power(34%) energy=100
t=9516 A1 process critical=power(35%) energy=100
t=9558 A1 deposit critical=power(35%) energy=100
t=9565 A1 process critical=biofilter(36%) energy=100
t=9596 A1 deposit critical=power(35%) energy=100
t=9621 A0 noop critical=biofilter(35%) energy=91
t=9625 A0 process critical=biofilter(35%) energy=92
t=9659 A0 deposit critical=biofilter(35%) energy=96
t=9675 A0 process critical=biofilter(35%) energy=99
t=9714 A0 deposit critical=biofilter(35%) energy=100
t=9722 A0 process critical=biofilter(35%) energy=100
t=9765 A0 deposit critical=biofilter(35%) energy=100
t=9766 A0 process critical=biofilter(35%) energy=100
t=9800 A0 deposit critical=biofilter(35%) energy=100
t=9887 A1 gather critical=biofilter(35%) energy=100
t=9907 A1 gather critical=biofilter(35%) energy=99
t=9925 A1 gather critical=biofilter(35%) energy=99
t=9944 A1 gather critical=biofilter(35%) energy=98
t=10085 A0 gather critical=biofilter(35%) energy=100
t=10101 A0 gather critical=biofilter(35%) energy=99
t=10120 A0 gather critical=biofilter(35%) energy=99
t=10141 A0 gather critical=biofilter(35%) energy=98
t=10314 A1 noop critical=biofilter(34%) energy=90
t=10315 A1 process critical=biofilter(34%) energy=90
t=10356 A1 deposit critical=biofilter(34%) energy=96
t=10365 A1 process critical=power(34%) energy=97
t=10402 A1 deposit critical=power(34%) energy=100
t=10412 A1 process critical=power(34%) energy=100
t=10448 A1 deposit critical=power(33%) energy=100
t=10449 A1 process critical=power(33%) energy=100
t=10482 A1 deposit critical=power(33%) energy=100
t=10514 A0 noop critical=power(33%) energy=91
t=10518 A0 process critical=power(33%) energy=92
t=10561 A0 deposit critical=power(33%) energy=97
t=10570 A0 process critical=power(32%) energy=99
t=10602 A0 deposit critical=power(32%) energy=100
t=10614 A0 process critical=power(32%) energy=100
t=10645 A0 deposit critical=power(32%) energy=100
t=10656 A0 process critical=power(32%) energy=100
t=10698 A1 gather critical=power(31%) energy=100
t=10708 A0 deposit critical=power(31%) energy=100
t=10715 A1 gather critical=power(31%) energy=100
t=10956 A1 noop critical=power(29%) energy=91
t=10973 A1 process critical=power(29%) energy=93
t=11013 A1 deposit critical=power(29%) energy=99
t=11014 A1 process critical=power(32%) energy=99
t=11051 A1 deposit critical=power(32%) energy=100
t=11092 A0 gather critical=power(32%) energy=87
t=11112 A0 gather critical=power(32%) energy=87
t=11133 A0 gather critical=power(32%) energy=86
t=11150 A0 gather critical=power(32%) energy=86
t=11247 A1 gather critical=power(31%) energy=100
t=11268 A1 gather critical=power(31%) energy=100
t=11285 A1 gather critical=power(31%) energy=99
t=11307 A1 gather critical=power(31%) energy=99
t=11552 A1 noop critical=power(29%) energy=90
t=11553 A1 process critical=power(29%) energy=90
t=11588 A1 deposit critical=power(28%) energy=95
t=11589 A1 process critical=power(29%) energy=95
t=11624 A1 deposit critical=power(29%) energy=100
t=11633 A1 process critical=power(30%) energy=100
t=11674 A1 deposit critical=power(30%) energy=100
t=11682 A1 process critical=power(31%) energy=100
t=11716 A1 deposit critical=power(30%) energy=100
t=11751 A0 noop critical=power(31%) energy=90
t=11761 A0 process critical=power(31%) energy=92
t=11792 A0 deposit critical=power(31%) energy=96
t=11793 A0 process critical=power(33%) energy=96
t=11829 A0 deposit critical=power(32%) energy=100
t=11839 A0 process critical=power(34%) energy=100
t=11877 A0 deposit critical=power(34%) energy=100
t=11892 A0 process critical=power(36%) energy=100
t=11915 A1 gather critical=power(36%) energy=100
t=11925 A0 deposit critical=power(36%) energy=100
t=11934 A1 gather critical=thermal(37%) energy=100
t=11951 A1 gather critical=thermal(37%) energy=99
t=11976 A1 gather critical=thermal(37%) energy=99
t=12090 A0 gather critical=power(36%) energy=100
t=12114 A0 gather critical=power(36%) energy=99
t=12225 A1 noop critical=power(35%) energy=91
t=12235 A1 process critical=power(35%) energy=93
t=12273 A1 deposit critical=power(35%) energy=98
t=12282 A1 process critical=thermal(36%) energy=99
t=12321 A0 noop critical=thermal(36%) energy=91
t=12335 A1 deposit critical=thermal(36%) energy=100
t=12347 A0 process critical=thermal(36%) energy=95
t=12354 A1 process critical=thermal(36%) energy=100
t=12378 A0 deposit critical=thermal(36%) energy=99
t=12384 A0 process critical=power(37%) energy=100
t=12388 A1 deposit critical=power(37%) energy=100
t=12397 A1 process critical=thermal(38%) energy=100
t=12422 A0 deposit critical=thermal(37%) energy=100
t=12428 A1 deposit critical=power(38%) energy=100
t=12608 A1 gather critical=power(37%) energy=100
t=12622 A0 gather critical=power(37%) energy=100
t=12633 A1 gather critical=power(37%) energy=99
t=12645 A0 gather critical=power(37%) energy=100
t=12650 A1 gather critical=power(37%) energy=98
t=12669 A0 gather critical=power(37%) energy=99
t=12677 A1 gather critical=power(37%) energy=97
t=12690 A0 gather critical=power(37%) energy=99
t=12901 A1 noop critical=power(35%) energy=90
t=12913 A1 process critical=power(35%) energy=92
t=12945 A0 noop critical=power(34%) energy=90
t=12956 A1 deposit critical=power(34%) energy=98
t=12960 A0 process critical=power(34%) energy=92
t=12970 A1 process critical=power(34%) energy=100
t=13000 A0 deposit critical=power(34%) energy=98
t=13001 A1 deposit critical=power(36%) energy=100
t=13008 A0 process critical=power(36%) energy=99
t=13025 A1 process critical=power(36%) energy=100
t=13045 A0 deposit critical=power(36%) energy=100
t=13056 A0 process critical=power(37%) energy=100
t=13070 A1 deposit critical=power(36%) energy=100
t=13084 A1 process critical=power(36%) energy=100
t=13090 A0 deposit critical=power(36%) energy=100
t=13099 A0 process critical=power(37%) energy=100
t=13120 A1 deposit critical=power(37%) energy=100
t=13131 A0 deposit critical=power(37%) energy=100
t=13317 A1 gather critical=power(37%) energy=100
t=13335 A0 gather critical=power(36%) energy=100
t=13346 A1 gather critical=power(36%) energy=100
t=13358 A0 gather critical=power(36%) energy=100
t=13363 A1 gather critical=power(36%) energy=99
t=13383 A1 gather critical=power(36%) energy=99
t=13595 A0 noop critical=power(34%) energy=90
t=13600 A0 process critical=power(34%) energy=91
t=13635 A1 noop critical=power(34%) energy=91
t=13643 A0 deposit critical=power(34%) energy=97
t=13653 A1 process critical=power(35%) energy=93
t=13662 A0 process critical=power(35%) energy=99
t=13693 A1 deposit critical=power(35%) energy=99
t=13701 A0 deposit critical=power(36%) energy=100
t=13704 A1 process critical=power(37%) energy=100
t=13735 A1 deposit critical=power(37%) energy=100
t=13744 A1 process critical=thermal(37%) energy=100
t=13776 A1 deposit critical=thermal(37%) energy=100
t=13777 A1 process critical=thermal(37%) energy=100
t=13808 A1 deposit critical=thermal(37%) energy=100
t=13902 A0 gather critical=thermal(37%) energy=100
t=13924 A0 gather critical=thermal(37%) energy=100
t=13947 A0 gather critical=thermal(37%) energy=99
t=13970 A0 gather critical=thermal(37%) energy=99
t=13981 A1 gather critical=thermal(37%) energy=100
t=13999 A1 gather critical=thermal(37%) energy=99
t=14025 A1 gather critical=thermal(36%) energy=98
t=14045 A1 gather critical=thermal(36%) energy=97
t=14214 A0 noop critical=thermal(36%) energy=90
t=14230 A0 process critical=thermal(36%) energy=92
t=14265 A1 noop critical=thermal(36%) energy=90
t=14269 A0 deposit critical=thermal(35%) energy=98
t=14270 A1 process critical=thermal(35%) energy=91
t=14278 A0 process critical=thermal(35%) energy=99
t=14306 A1 deposit critical=thermal(35%) energy=96
t=14316 A1 process critical=thermal(36%) energy=97
t=14328 A0 deposit critical=thermal(36%) energy=100
t=14338 A0 process critical=thermal(36%) energy=100
t=14352 A1 deposit critical=thermal(36%) energy=100
t=14358 A1 process critical=thermal(37%) energy=100
t=14369 A0 deposit critical=power(37%) energy=100
t=14380 A0 process critical=thermal(37%) energy=100
t=14391 A1 deposit critical=thermal(37%) energy=100
t=14406 A1 process critical=power(38%) energy=100
t=14414 A0 deposit critical=power(38%) energy=100
t=14449 A1 deposit critical=thermal(38%) energy=100
t=14581 A0 gather critical=power(37%) energy=100
t=14604 A0 gather critical=power(37%) energy=99
t=14621 A0 gather critical=power(37%) energy=98
t=14663 A1 gather critical=power(37%) energy=100
t=14682 A1 gather critical=power(37%) energy=100
t=14704 A1 gather critical=power(36%) energy=99
t=14722 A1 gather critical=power(36%) energy=99
t=14827 A0 noop critical=power(35%) energy=90
t=14834 A0 process critical=power(35%) energy=91
t=14870 A0 deposit critical=power(35%) energy=96
t=14882 A0 process critical=power(35%) energy=98
t=14917 A0 deposit critical=power(35%) energy=100
t=14930 A0 process critical=power(35%) energy=100
t=14970 A1 noop critical=power(34%) energy=91
t=14981 A0 deposit critical=power(34%) energy=100
t=14987 A1 process critical=power(34%) energy=94
t=15024 A1 deposit critical=power(34%) energy=99
t=15025 A1 process critical=power(36%) energy=99
t=15060 A1 deposit critical=power(36%) energy=100
t=15067 A1 process critical=power(37%) energy=100
t=15102 A1 deposit critical=power(36%) energy=100
t=15110 A1 process critical=power(37%) energy=100
t=15143 A1 deposit critical=power(37%) energy=100
t=15196 A0 gather critical=power(37%) energy=100
t=15220 A0 gather critical=power(37%) energy=100
t=15239 A0 gather critical=power(37%) energy=99
t=15266 A0 gather critical=power(37%) energy=99
t=15351 A1 gather critical=power(36%) energy=100
t=15369 A1 gather critical=power(36%) energy=100
t=15390 A1 gather critical=power(36%) energy=99
t=15409 A1 gather critical=power(36%) energy=99
t=15514 A0 noop critical=power(35%) energy=91
t=15533 A0 process critical=power(35%) energy=94
t=15569 A0 deposit critical=power(35%) energy=99
t=15570 A0 process critical=power(36%) energy=99
t=15608 A0 deposit critical=power(35%) energy=100
t=15615 A0 process critical=power(36%) energy=100
t=15653 A1 noop critical=power(36%) energy=91
t=15658 A0 deposit critical=power(36%) energy=100
t=15672 A1 process critical=power(37%) energy=93
t=15682 A0 process critical=power(37%) energy=100
t=15711 A1 deposit critical=power(36%) energy=99
t=15712 A1 process critical=thermal(37%) energy=99
t=15722 A0 deposit critical=thermal(37%) energy=100
t=15749 A1 deposit critical=thermal(37%) energy=100
t=15759 A1 process critical=thermal(37%) energy=100
t=15790 A1 deposit critical=thermal(37%) energy=100
t=15804 A1 process critical=thermal(37%) energy=100
t=15837 A1 deposit critical=thermal(37%) energy=100
t=15888 A0 gather critical=thermal(36%) energy=100
t=15909 A0 gather critical=thermal(36%) energy=99
t=15933 A0 gather critical=thermal(36%) energy=98
t=15957 A0 gather critical=thermal(36%) energy=97
t=16012 A1 gather critical=thermal(36%) energy=100
t=16035 A1 gather critical=thermal(36%) energy=99
t=16054 A1 gather critical=thermal(36%) energy=98
t=16073 A1 gather critical=thermal(36%) energy=97
t=16180 A0 noop critical=thermal(35%) energy=92
t=16187 A0 process critical=thermal(35%) energy=93
t=16219 A0 deposit critical=thermal(35%) energy=97
t=16234 A0 process critical=thermal(36%) energy=99
t=16272 A0 deposit critical=thermal(36%) energy=100
t=16280 A0 process critical=power(37%) energy=100
t=16292 A1 noop critical=power(37%) energy=91
t=16295 A1 process critical=power(37%) energy=92
t=16317 A0 deposit critical=power(37%) energy=100
t=16324 A0 process critical=power(36%) energy=100
t=16336 A1 deposit critical=power(36%) energy=97
t=16340 A1 process critical=power(36%) energy=98
t=16363 A0 deposit critical=power(36%) energy=100
t=16372 A1 deposit critical=power(36%) energy=100
t=16377 A1 process critical=power(36%) energy=100
t=16408 A1 deposit critical=power(36%) energy=100
t=16414 A1 process critical=power(36%) energy=100
t=16455 A1 deposit critical=power(35%) energy=100
t=16561 A0 gather critical=power(35%) energy=100
t=16658 A1 gather critical=power(34%) energy=100
t=16679 A1 gather critical=power(34%) energy=100
t=16698 A1 gather critical=power(33%) energy=99
t=16722 A1 gather critical=power(33%) energy=99
t=16799 A0 noop critical=power(33%) energy=91
t=16811 A0 process critical=power(33%) energy=92
t=16845 A0 deposit critical=power(32%) energy=97
t=16976 A1 noop critical=power(34%) energy=92
t=16983 A1 process critical=power(34%) energy=93
t=17026 A1 deposit critical=power(34%) energy=99
t=17040 A1 process critical=power(35%) energy=100
t=17046 A0 gather critical=power(35%) energy=100
t=17064 A0 gather critical=power(35%) energy=100
t=17079 A1 deposit critical=power(34%) energy=100
t=17085 A0 gather critical=power(35%) energy=99
t=17092 A1 process critical=power(35%) energy=100
t=17123 A1 deposit critical=power(35%) energy=100
t=17133 A1 process critical=biofilter(35%) energy=100
t=17168 A1 deposit critical=biofilter(35%) energy=100
t=17327 A0 noop critical=biofilter(35%) energy=91
t=17338 A0 process critical=biofilter(35%) energy=92
t=17371 A0 deposit critical=biofilter(35%) energy=97
t=17381 A0 process critical=biofilter(35%) energy=98
t=17417 A0 deposit critical=biofilter(35%) energy=100
t=17424 A0 process critical=biofilter(35%) energy=100
t=17446 A1 gather critical=biofilter(35%) energy=100
t=17462 A0 deposit critical=biofilter(35%) energy=100
t=17473 A1 gather critical=biofilter(35%) energy=99
t=17490 A1 gather critical=biofilter(35%) energy=99
t=17507 A1 gather critical=biofilter(35%) energy=98
t=17761 A0 gather critical=biofilter(34%) energy=100
t=17783 A0 gather critical=biofilter(34%) energy=99
t=17812 A0 gather critical=biofilter(34%) energy=99
t=17832 A0 gather critical=biofilter(34%) energy=98
t=17876 A1 noop critical=power(34%) energy=90
t=17884 A1 process critical=power(34%) energy=91
t=17916 A1 deposit critical=power(34%) energy=95
t=17930 A1 process critical=power(34%) energy=97
t=17967 A1 deposit critical=power(33%) energy=100
t=17971 A1 process critical=power(33%) energy=100
