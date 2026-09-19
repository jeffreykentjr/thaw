## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k8/s30_a1 controller=heuristic condition=heuristic_L0_k8 config=level0_1x arm=k8 K=8 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.10 cv=1.69 dispatches=717 log_steps=612 deposits(bin)=185
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9953 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=33 (OBS t=2006) I=100.0
t=3600 20% T=33 P=27 B=30 (OBS t=3510) I=100.0
t=5400 30% T=25 P=39 B=43 (OBS t=5509) I=100.0
t=7200 40% T=37 P=42 B=40 (OBS t=7000) I=100.0
t=9000 50% T=36 P=33 B=49 (OBS t=9005) I=100.0
t=10800 60% T=38 P=41 B=46 (OBS t=11003) I=100.0
t=12600 70% T=40 P=42 B=43 (OBS t=12500) I=100.0
t=14400 80% T=41 P=39 B=42 (OBS t=14509) I=100.0
t=16200 90% T=40 P=37 B=49 (OBS t=16000) I=100.0
t=18000 100% T=40 P=41 B=46 (OBS t=18006) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=511 biofilter first <= 25% (controller critical= readout)
t=1368 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-669 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=669-1582 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1582-2279 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2279-2788 A0.C4 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=2788-3433 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=3433-4127 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 38t in 1 spans
t=4127-5042 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=5042-5695 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5695-6329 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 28t in 1 spans
t=6329-7084 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 61t in 2 spans
t=7084-7634 A0.C11 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=7634-8558 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=8558-9260 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9260-9874 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9874-10488 A0.C15 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=10488-11049 A0.C16 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11049-11702 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=11702-12404 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12404-13046 A0.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=13046-13743 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13743-14664 A0.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14664-15380 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15380-15884 A0.C23 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=15884-16562 A0.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16562-17196 A0.C25 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=17196-17832 A0.C26 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=17832-18000 A0.C27 Z0>Z3 150t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=27 gathers/trip={0: 1, 2: 3, 3: 3, 4: 20} zone_lanes={'T': 39, 'B/T': 16, 'P': 40} mean_cycle=666t idle=181t (1.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 95, 'noop': 26, 'process': 95, 'deposit': 95}
t=26-688 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 25t in 1 spans
t=688-1602 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1602-2306 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2306-2730 A1.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2730-3376 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 35t in 1 spans
t=3376-4112 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 43t in 1 spans
t=4112-5028 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5028-5669 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5669-6323 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 28t in 1 spans
t=6323-7066 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 89t in 3 spans
t=7066-7693 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7693-8616 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 31t in 1 spans
t=8616-9334 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9334-9986 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9986-10703 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=10703-11347 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=11347-11966 A1.C17 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=11966-12670 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 28t in 1 spans
t=12670-13337 A1.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 29t in 1 spans
t=13337-13827 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13827-14735 A1.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14735-15241 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15241-15716 A1.C23 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=15716-16398 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16398-16891 A1.C25 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=16891-17329 A1.C26 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=17329-18000 A1.C27 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3
t=0-18000 A1 SUMMARY cycles=27 gathers/trip={1: 4, 2: 2, 3: 1, 4: 20} zone_lanes={'T': 38, 'B/T': 16, 'P': 37} mean_cycle=666t idle=334t (1.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 91, 'noop': 27, 'process': 91, 'deposit': 90}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17761-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17761 A0 process critical=power(39%) energy=100
t=17798 A0 deposit critical=power(39%) energy=100
t=17820 A1 noop critical=power(39%) energy=90
t=17832 A1 process critical=power(39%) energy=92
t=17871 A1 deposit critical=power(39%) energy=97
t=17876 A1 process critical=thermal(40%) energy=98
t=17916 A1 deposit critical=thermal(40%) energy=100
t=17930 A1 process critical=thermal(40%) energy=100
t=17967 A1 deposit critical=thermal(40%) energy=100
t=17971 A1 process critical=thermal(40%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=58 {'move_to': 2, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:30 A1:28
t=1800-3600 log_steps=62 {'gather': 18, 'noop': 6, 'process': 19, 'deposit': 19} bin_action_starts=49 | per-agent A0:30 A1:32
t=3600-5400 log_steps=57 {'gather': 21, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=47 | per-agent A0:30 A1:27
t=5400-7200 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=7200-9000 log_steps=57 {'gather': 23, 'noop': 4, 'process': 15, 'deposit': 15} bin_action_starts=48 | per-agent A0:27 A1:30
t=9000-10800 log_steps=69 {'noop': 6, 'process': 23, 'deposit': 23, 'gather': 17} bin_action_starts=51 | per-agent A0:34 A1:35
t=10800-12600 log_steps=68 {'gather': 21, 'noop': 6, 'process': 21, 'deposit': 20} bin_action_starts=52 | per-agent A0:33 A1:35
t=12600-14400 log_steps=50 {'gather': 19, 'deposit': 14, 'noop': 4, 'process': 13} bin_action_starts=43 | per-agent A0:28 A1:22
t=14400-16200 log_steps=57 {'noop': 6, 'process': 17, 'deposit': 17, 'gather': 17} bin_action_starts=46 | per-agent A0:33 A1:24
t=16200-18000 log_steps=64 {'noop': 7, 'process': 22, 'deposit': 21, 'gather': 14} bin_action_starts=47 | per-agent A0:32 A1:32
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:2 4000:1 6000:2 7000:1 8000:1 9000:2 10000:1 11000:1 12000:1 13000:2 14000:1 15000:2 16000:1 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 2/186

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
t=930 A0 gather critical=biofilter(18%) energy=100
t=946 A1 gather critical=biofilter(18%) energy=100
t=954 A0 gather critical=biofilter(18%) energy=99
t=964 A1 gather critical=biofilter(18%) energy=99
t=976 A0 gather critical=biofilter(18%) energy=99
t=982 A1 gather critical=biofilter(18%) energy=99
t=992 A0 gather critical=biofilter(18%) energy=98
t=1000 A1 gather critical=biofilter(18%) energy=98
t=1368 A0 noop critical=power(17%) energy=91
t=1377 A1 noop critical=power(17%) energy=91
t=1386 A0 process critical=power(16%) energy=94
t=1398 A1 process critical=power(16%) energy=94
t=1418 A0 deposit critical=power(16%) energy=98
t=1429 A0 process critical=power(16%) energy=100
t=1440 A1 deposit critical=power(16%) energy=100
t=1448 A1 process critical=power(16%) energy=100
t=1464 A0 deposit critical=power(16%) energy=100
t=1468 A0 process critical=power(16%) energy=100
t=1480 A1 deposit critical=power(16%) energy=100
t=1489 A1 process critical=power(16%) energy=100
t=1500 A0 deposit critical=power(16%) energy=100
t=1508 A0 process critical=power(16%) energy=100
t=1522 A1 deposit critical=power(16%) energy=100
t=1530 A1 process critical=power(16%) energy=100
t=1550 A0 deposit critical=power(15%) energy=100
t=1569 A1 deposit critical=power(15%) energy=100
t=1757 A0 gather critical=power(14%) energy=100
t=1776 A0 gather critical=power(14%) energy=100
t=1784 A1 gather critical=power(14%) energy=100
t=1797 A0 gather critical=power(14%) energy=99
t=1803 A1 gather critical=power(14%) energy=100
t=1813 A0 gather critical=power(14%) energy=99
t=1819 A1 gather critical=power(14%) energy=99
t=1838 A1 gather critical=power(14%) energy=99
t=2056 A0 noop critical=power(12%) energy=90
t=2066 A0 process critical=power(12%) energy=92
t=2089 A1 noop critical=power(12%) energy=91
t=2100 A1 process critical=power(12%) energy=93
t=2101 A0 deposit critical=power(12%) energy=96
t=2115 A0 process critical=power(15%) energy=98
t=2131 A1 deposit critical=power(15%) energy=97
t=2152 A1 process critical=power(18%) energy=100
t=2156 A0 deposit critical=power(18%) energy=100
t=2169 A0 process critical=power(21%) energy=100
t=2183 A1 deposit critical=power(21%) energy=100
t=2196 A1 process critical=power(23%) energy=100
t=2201 A0 deposit critical=power(23%) energy=100
t=2208 A0 process critical=thermal(26%) energy=100
t=2230 A1 deposit critical=thermal(26%) energy=100
t=2243 A1 process critical=thermal(26%) energy=100
t=2255 A0 deposit critical=thermal(26%) energy=100
t=2278 A1 deposit critical=thermal(25%) energy=100
t=2429 A0 gather critical=thermal(25%) energy=100
t=2452 A1 gather critical=thermal(25%) energy=100
t=2461 A0 gather critical=thermal(25%) energy=99
t=2658 A1 noop critical=thermal(24%) energy=92
t=2667 A0 noop critical=thermal(24%) energy=91
t=2673 A1 process critical=thermal(24%) energy=94
t=2682 A0 process critical=thermal(24%) energy=93
t=2709 A1 deposit critical=thermal(24%) energy=99
t=2714 A0 deposit critical=thermal(25%) energy=98
t=2723 A0 process critical=thermal(27%) energy=99
t=2759 A0 deposit critical=thermal(27%) energy=100
t=2872 A1 gather critical=thermal(27%) energy=100
t=2889 A1 gather critical=thermal(27%) energy=99
t=2911 A1 gather critical=thermal(27%) energy=98
t=2928 A1 gather critical=thermal(27%) energy=97
t=2934 A0 gather critical=thermal(27%) energy=100
t=2963 A0 gather critical=thermal(27%) energy=99
t=2985 A0 gather critical=thermal(27%) energy=98
t=3008 A0 gather critical=thermal(27%) energy=97
t=3155 A1 noop critical=thermal(26%) energy=91
t=3158 A1 process critical=thermal(26%) energy=92
t=3191 A1 deposit critical=thermal(26%) energy=96
t=3201 A1 process critical=thermal(27%) energy=97
t=3228 A0 noop critical=thermal(27%) energy=91
t=3240 A0 process critical=thermal(27%) energy=92
t=3249 A1 deposit critical=thermal(27%) energy=100
t=3266 A1 process critical=thermal(28%) energy=100
t=3278 A0 deposit critical=thermal(28%) energy=97
t=3286 A0 process critical=thermal(29%) energy=99
t=3302 A1 deposit critical=thermal(29%) energy=100
t=3311 A1 process critical=power(29%) energy=100
t=3320 A0 deposit critical=power(29%) energy=100
t=3336 A0 process critical=power(28%) energy=100
t=3349 A1 deposit critical=power(28%) energy=100
t=3370 A0 deposit critical=power(28%) energy=100
t=3378 A0 process critical=power(28%) energy=100
t=3411 A0 deposit critical=power(28%) energy=100
t=3547 A1 gather critical=power(27%) energy=100
t=3568 A1 gather critical=power(27%) energy=100
t=3592 A1 gather critical=power(27%) energy=99
t=3607 A0 gather critical=power(27%) energy=100
t=3611 A1 gather critical=power(27%) energy=99
t=3624 A0 gather critical=power(27%) energy=100
t=3644 A0 gather critical=power(27%) energy=99
t=3661 A0 gather critical=power(26%) energy=99
t=3856 A1 noop critical=power(25%) energy=90
t=3872 A1 process critical=power(25%) energy=93
t=3911 A0 noop critical=power(25%) energy=91
t=3917 A1 deposit critical=power(25%) energy=99
t=3921 A0 process critical=power(28%) energy=92
t=3925 A1 process critical=power(28%) energy=100
t=3953 A0 deposit critical=power(28%) energy=96
t=3955 A0 process critical=biofilter(29%) energy=97
t=3971 A1 deposit critical=biofilter(29%) energy=100
t=3979 A1 process critical=biofilter(29%) energy=100
t=3987 A0 deposit critical=biofilter(29%) energy=100
t=3989 A0 process critical=biofilter(29%) energy=100
t=4025 A1 deposit critical=biofilter(29%) energy=100
t=4043 A0 deposit critical=biofilter(29%) energy=100
t=4052 A1 process critical=biofilter(29%) energy=100
t=4057 A0 process critical=biofilter(29%) energy=100
t=4083 A1 deposit critical=biofilter(29%) energy=100
t=4103 A0 deposit critical=biofilter(29%) energy=100
t=4372 A1 gather critical=biofilter(28%) energy=100
t=4385 A0 gather critical=biofilter(28%) energy=100
t=4394 A1 gather critical=biofilter(28%) energy=99
t=4404 A0 gather critical=biofilter(28%) energy=99
t=4425 A1 gather critical=biofilter(28%) energy=99
t=4438 A0 gather critical=biofilter(28%) energy=99
t=4449 A1 gather critical=biofilter(28%) energy=98
t=4456 A0 gather critical=biofilter(28%) energy=98
t=4818 A1 noop critical=biofilter(28%) energy=91
t=4822 A1 process critical=biofilter(28%) energy=91
t=4831 A0 noop critical=biofilter(28%) energy=91
t=4834 A0 process critical=biofilter(28%) energy=91
t=4861 A1 deposit critical=biofilter(28%) energy=96
t=4868 A1 process critical=thermal(28%) energy=97
t=4869 A0 deposit critical=thermal(28%) energy=96
t=4879 A0 process critical=thermal(28%) energy=97
t=4908 A1 deposit critical=thermal(28%) energy=100
t=4914 A1 process critical=thermal(28%) energy=100
t=4926 A0 deposit critical=thermal(28%) energy=100
t=4936 A0 process critical=thermal(27%) energy=100
t=4945 A1 deposit critical=thermal(27%) energy=100
t=4960 A1 process critical=thermal(27%) energy=100
t=4969 A0 deposit critical=thermal(27%) energy=100
t=4976 A0 process critical=thermal(27%) energy=100
t=4994 A1 deposit critical=thermal(27%) energy=100
t=5015 A0 deposit critical=thermal(27%) energy=100
t=5169 A1 gather critical=thermal(27%) energy=100
t=5184 A0 gather critical=thermal(27%) energy=100
t=5187 A1 gather critical=thermal(27%) energy=99
t=5202 A0 gather critical=thermal(26%) energy=99
t=5206 A1 gather critical=thermal(26%) energy=98
t=5219 A0 gather critical=thermal(26%) energy=98
t=5230 A1 gather critical=thermal(26%) energy=97
t=5238 A0 gather critical=thermal(26%) energy=97
t=5451 A1 noop critical=thermal(26%) energy=91
t=5463 A0 noop critical=thermal(26%) energy=91
t=5474 A1 process critical=thermal(25%) energy=95
t=5487 A0 process critical=thermal(25%) energy=95
t=5509 A1 deposit critical=thermal(25%) energy=99
t=5523 A1 process critical=thermal(27%) energy=100
t=5528 A0 deposit critical=thermal(27%) energy=100
t=5533 A0 process critical=thermal(28%) energy=100
t=5557 A1 deposit critical=thermal(28%) energy=100
t=5562 A1 process critical=thermal(29%) energy=100
t=5570 A0 deposit critical=thermal(29%) energy=100
t=5576 A0 process critical=thermal(30%) energy=100
t=5604 A1 deposit critical=thermal(30%) energy=100
t=5610 A1 process critical=thermal(31%) energy=100
t=5617 A0 deposit critical=thermal(31%) energy=100
t=5628 A0 process critical=thermal(32%) energy=100
t=5641 A1 deposit critical=thermal(32%) energy=100
t=5663 A0 deposit critical=thermal(33%) energy=100
t=5810 A1 gather critical=thermal(33%) energy=100
t=5832 A1 gather critical=thermal(33%) energy=99
t=5838 A0 gather critical=thermal(33%) energy=100
t=5853 A1 gather critical=thermal(33%) energy=98
t=5856 A0 gather critical=thermal(33%) energy=99
t=5875 A1 gather critical=thermal(33%) energy=97
t=5884 A0 gather critical=thermal(33%) energy=98
t=5902 A0 gather critical=thermal(33%) energy=97
t=6099 A1 noop critical=thermal(32%) energy=92
t=6105 A1 process critical=thermal(32%) energy=92
t=6117 A0 noop critical=thermal(32%) energy=90
t=6130 A0 process critical=thermal(32%) energy=92
t=6142 A1 deposit critical=thermal(32%) energy=97
t=6149 A1 process critical=thermal(33%) energy=98
t=6163 A0 deposit critical=thermal(33%) energy=96
t=6173 A0 process critical=thermal(34%) energy=98
t=6187 A1 deposit critical=thermal(34%) energy=100
t=6207 A1 process critical=thermal(35%) energy=100
t=6216 A0 deposit critical=thermal(35%) energy=100
t=6231 A0 process critical=power(35%) energy=100
t=6240 A1 deposit critical=power(35%) energy=100
t=6255 A1 process critical=power(35%) energy=100
t=6266 A0 deposit critical=power(34%) energy=100
t=6273 A0 process critical=power(34%) energy=100
t=6293 A1 deposit critical=power(34%) energy=100
t=6305 A0 deposit critical=power(34%) energy=100
t=6494 A1 gather critical=power(33%) energy=100
t=6508 A0 gather critical=power(33%) energy=100
t=6517 A1 gather critical=power(33%) energy=100
t=6530 A0 gather critical=power(33%) energy=100
t=6533 A1 gather critical=power(33%) energy=99
t=6547 A0 gather critical=power(33%) energy=99
t=6559 A1 gather critical=power(33%) energy=99
t=6569 A0 gather critical=power(33%) energy=99
t=6808 A1 noop critical=power(31%) energy=90
t=6826 A0 noop critical=power(31%) energy=92
t=6836 A1 process critical=power(31%) energy=94
t=6843 A0 process critical=power(31%) energy=95
t=6879 A1 deposit critical=power(31%) energy=100
t=6881 A0 deposit critical=power(34%) energy=100
t=6893 A1 process critical=power(37%) energy=100
t=6897 A0 process critical=power(37%) energy=100
t=6936 A1 deposit critical=power(36%) energy=100
t=6948 A0 deposit critical=thermal(37%) energy=100
t=6957 A1 process critical=thermal(37%) energy=100
t=6961 A0 process critical=thermal(37%) energy=100
t=6990 A1 deposit critical=thermal(37%) energy=100
t=6994 A1 process critical=thermal(37%) energy=100
t=7000 A0 deposit critical=thermal(37%) energy=100
t=7007 A0 process critical=thermal(37%) energy=100
t=7034 A1 deposit critical=thermal(37%) energy=100
t=7060 A0 deposit critical=thermal(37%) energy=100
t=7214 A1 gather critical=thermal(36%) energy=100
t=7237 A0 gather critical=thermal(36%) energy=100
t=7243 A1 gather critical=thermal(36%) energy=99
t=7263 A0 gather critical=thermal(36%) energy=99
t=7265 A1 gather critical=thermal(36%) energy=98
t=7283 A0 gather critical=thermal(36%) energy=98
t=7291 A1 gather critical=thermal(36%) energy=97
t=7490 A0 noop critical=thermal(35%) energy=91
t=7494 A0 process critical=thermal(35%) energy=91
t=7507 A1 noop critical=thermal(35%) energy=91
t=7517 A1 process critical=thermal(35%) energy=92
t=7526 A0 deposit critical=thermal(35%) energy=95
t=7536 A0 process critical=thermal(36%) energy=97
t=7550 A1 deposit critical=thermal(36%) energy=96
t=7557 A1 process critical=thermal(37%) energy=97
t=7567 A0 deposit critical=thermal(37%) energy=100
t=7574 A0 process critical=thermal(38%) energy=100
t=7589 A1 deposit critical=thermal(38%) energy=100
t=7592 A1 process critical=thermal(39%) energy=100
t=7605 A0 deposit critical=thermal(38%) energy=100
t=7624 A1 deposit critical=biofilter(39%) energy=100
t=7632 A1 process critical=biofilter(39%) energy=100
t=7667 A1 deposit critical=biofilter(39%) energy=100
t=7887 A0 gather critical=biofilter(38%) energy=100
t=7906 A0 gather critical=biofilter(38%) energy=99
t=7932 A0 gather critical=biofilter(38%) energy=99
t=7948 A1 gather critical=biofilter(38%) energy=100
t=7953 A0 gather critical=biofilter(38%) energy=98
t=7964 A1 gather critical=biofilter(38%) energy=99
t=7984 A1 gather critical=biofilter(38%) energy=99
t=8009 A1 gather critical=biofilter(38%) energy=98
t=8335 A0 noop critical=power(37%) energy=92
t=8336 A0 process critical=power(37%) energy=92
t=8368 A0 deposit critical=power(37%) energy=96
t=8378 A1 noop critical=power(36%) energy=91
t=8389 A0 process critical=power(36%) energy=99
t=8395 A1 process critical=power(36%) energy=93
t=8434 A0 deposit critical=power(36%) energy=100
t=8435 A1 deposit critical=power(36%) energy=98
t=8446 A0 process critical=power(36%) energy=100
t=8456 A1 process critical=power(36%) energy=100
t=8483 A0 deposit critical=power(36%) energy=100
t=8497 A0 process critical=power(36%) energy=100
t=8498 A1 deposit critical=power(36%) energy=100
t=8499 A1 process critical=power(36%) energy=100
t=8528 A0 deposit critical=power(36%) energy=100
t=8549 A1 deposit critical=power(35%) energy=100
t=8553 A1 process critical=power(35%) energy=100
t=8592 A1 deposit critical=power(35%) energy=100
t=8730 A0 gather critical=power(34%) energy=100
t=8748 A0 gather critical=power(34%) energy=100
t=8769 A0 gather critical=power(34%) energy=99
t=8794 A1 gather critical=power(34%) energy=100
t=8800 A0 gather critical=power(34%) energy=99
t=8821 A1 gather critical=power(34%) energy=100
t=8846 A1 gather critical=power(34%) energy=99
t=8874 A1 gather critical=power(33%) energy=99
t=9071 A0 noop critical=power(32%) energy=91
t=9074 A0 process critical=power(32%) energy=92
t=9108 A0 deposit critical=power(32%) energy=96
t=9113 A0 process critical=power(35%) energy=97
t=9124 A1 noop critical=power(35%) energy=91
t=9136 A1 process critical=power(35%) energy=93
t=9145 A0 deposit critical=power(35%) energy=100
t=9155 A0 process critical=thermal(36%) energy=100
t=9175 A1 deposit critical=thermal(36%) energy=98
t=9181 A1 process critical=thermal(36%) energy=99
t=9191 A0 deposit critical=thermal(36%) energy=100
t=9195 A0 process critical=thermal(36%) energy=100
t=9219 A1 deposit critical=thermal(35%) energy=100
t=9228 A1 process critical=thermal(35%) energy=100
t=9235 A0 deposit critical=thermal(35%) energy=100
t=9265 A1 deposit critical=thermal(35%) energy=100
t=9271 A1 process critical=thermal(35%) energy=100
t=9310 A1 deposit critical=thermal(35%) energy=100
t=9404 A0 gather critical=thermal(35%) energy=100
t=9421 A0 gather critical=thermal(35%) energy=99
t=9441 A0 gather critical=thermal(35%) energy=98
t=9459 A0 gather critical=thermal(35%) energy=97
t=9489 A1 gather critical=thermal(34%) energy=100
t=9508 A1 gather critical=thermal(34%) energy=99
t=9529 A1 gather critical=thermal(34%) energy=98
t=9558 A1 gather critical=thermal(34%) energy=97
t=9675 A0 noop critical=thermal(34%) energy=91
t=9681 A0 process critical=thermal(34%) energy=92
t=9714 A0 deposit critical=thermal(34%) energy=96
t=9722 A0 process critical=thermal(36%) energy=97
t=9765 A0 deposit critical=thermal(35%) energy=100
t=9766 A0 process critical=thermal(36%) energy=100
t=9775 A1 noop critical=thermal(36%) energy=90
t=9789 A1 process critical=thermal(36%) energy=92
t=9800 A0 deposit critical=thermal(36%) energy=100
t=9810 A0 process critical=thermal(37%) energy=100
t=9821 A1 deposit critical=thermal(37%) energy=97
t=9833 A1 process critical=thermal(38%) energy=98
t=9841 A0 deposit critical=thermal(38%) energy=100
t=9872 A1 deposit critical=power(38%) energy=100
t=9887 A1 process critical=power(38%) energy=100
t=9920 A1 deposit critical=power(38%) energy=100
t=9921 A1 process critical=power(38%) energy=100
t=9954 A1 deposit critical=power(38%) energy=100
t=10045 A0 gather critical=power(37%) energy=100
t=10064 A0 gather critical=power(37%) energy=100
t=10085 A0 gather critical=power(37%) energy=99
t=10161 A1 gather critical=power(37%) energy=100
t=10178 A1 gather critical=power(36%) energy=100
t=10200 A1 gather critical=power(36%) energy=99
t=10222 A1 gather critical=power(36%) energy=99
t=10324 A0 noop critical=power(36%) energy=90
t=10331 A0 process critical=power(35%) energy=91
t=10365 A0 deposit critical=power(35%) energy=96
t=10375 A0 process critical=power(38%) energy=97
t=10412 A0 deposit critical=power(38%) energy=100
t=10423 A0 process critical=power(39%) energy=100
t=10458 A0 deposit critical=power(39%) energy=100
t=10482 A1 noop critical=power(40%) energy=91
t=10493 A1 process critical=power(39%) energy=93
t=10525 A1 deposit critical=power(39%) energy=97
t=10541 A1 process critical=thermal(39%) energy=99
t=10581 A1 deposit critical=thermal(39%) energy=100
t=10582 A1 process critical=thermal(39%) energy=100
t=10614 A1 deposit critical=thermal(39%) energy=100
t=10627 A1 process critical=thermal(39%) energy=100
t=10664 A1 deposit critical=thermal(39%) energy=100
t=10676 A0 gather critical=thermal(39%) energy=100
t=10698 A0 gather critical=thermal(39%) energy=100
t=10845 A1 gather critical=thermal(38%) energy=100
t=10871 A1 gather critical=thermal(38%) energy=99
t=10891 A1 gather critical=thermal(38%) energy=98
t=10915 A1 gather critical=thermal(38%) energy=97
t=10941 A0 noop critical=thermal(38%) energy=91
t=10947 A0 process critical=thermal(38%) energy=92
t=10982 A0 deposit critical=thermal(38%) energy=97
t=10988 A0 process critical=thermal(38%) energy=97
t=11021 A0 deposit critical=thermal(38%) energy=100
t=11133 A1 noop critical=thermal(37%) energy=91
t=11140 A1 process critical=thermal(37%) energy=92
t=11178 A1 deposit critical=thermal(37%) energy=97
t=11179 A1 process critical=thermal(38%) energy=98
t=11192 A0 gather critical=thermal(38%) energy=100
t=11211 A1 deposit critical=thermal(38%) energy=100
t=11223 A0 gather critical=thermal(39%) energy=99
t=11232 A1 process critical=thermal(39%) energy=100
t=11247 A0 gather critical=thermal(39%) energy=98
t=11268 A1 deposit critical=thermal(39%) energy=100
t=11277 A0 gather critical=thermal(40%) energy=97
t=11279 A1 process critical=thermal(40%) energy=100
t=11319 A1 deposit critical=thermal(40%) energy=100
t=11495 A0 noop critical=power(39%) energy=91
t=11502 A0 process critical=power(39%) energy=92
t=11527 A1 gather critical=power(39%) energy=100
t=11538 A0 deposit critical=power(39%) energy=97
t=11548 A0 process critical=power(39%) energy=99
t=11552 A1 gather critical=power(39%) energy=100
t=11573 A1 gather critical=power(39%) energy=99
t=11588 A0 deposit critical=power(39%) energy=100
t=11598 A0 process critical=power(39%) energy=100
t=11633 A0 deposit critical=power(38%) energy=100
t=11638 A0 process critical=power(38%) energy=100
t=11674 A0 deposit critical=power(38%) energy=100
t=11814 A1 noop critical=power(37%) energy=90
t=11818 A1 process critical=power(37%) energy=91
t=11857 A1 deposit critical=power(37%) energy=96
t=11869 A1 process critical=power(39%) energy=98
t=11877 A0 gather critical=power(39%) energy=100
t=11902 A0 gather critical=power(39%) energy=100
t=11903 A1 deposit critical=power(39%) energy=100
t=11907 A1 process critical=power(40%) energy=100
t=11925 A0 gather critical=power(40%) energy=99
t=11939 A1 deposit critical=power(40%) energy=100
t=11951 A0 gather critical=power(41%) energy=99
t=12140 A1 gather critical=power(39%) energy=100
t=12164 A1 gather critical=power(39%) energy=100
t=12182 A1 gather critical=power(39%) energy=99
t=12199 A1 gather critical=power(39%) energy=99
t=12204 A0 noop critical=power(39%) energy=91
t=12214 A0 process critical=power(39%) energy=92
t=12251 A0 deposit critical=power(39%) energy=97
t=12263 A0 process critical=power(40%) energy=99
t=12294 A0 deposit critical=power(39%) energy=100
t=12300 A0 process critical=power(40%) energy=100
t=12335 A0 deposit critical=power(40%) energy=100
t=12347 A0 process critical=thermal(41%) energy=100
t=12378 A0 deposit critical=thermal(41%) energy=100
t=12451 A1 noop critical=thermal(40%) energy=90
t=12456 A1 process critical=thermal(40%) energy=91
t=12494 A1 deposit critical=thermal(40%) energy=96
t=12500 A1 process critical=thermal(40%) energy=97
t=12537 A1 deposit critical=thermal(40%) energy=100
t=12540 A1 process critical=thermal(40%) energy=100
t=12552 A0 gather critical=thermal(40%) energy=100
t=12577 A1 deposit critical=thermal(40%) energy=100
t=12584 A0 gather critical=thermal(40%) energy=99
t=12598 A1 process critical=thermal(40%) energy=100
t=12608 A0 gather critical=thermal(40%) energy=98
t=12633 A0 gather critical=thermal(40%) energy=97
t=12645 A1 deposit critical=thermal(40%) energy=100
t=12816 A1 gather critical=thermal(39%) energy=100
t=12834 A1 gather critical=thermal(39%) energy=99
t=12855 A0 noop critical=thermal(39%) energy=91
t=12864 A1 gather critical=thermal(39%) energy=98
t=12866 A0 process critical=thermal(39%) energy=93
t=12881 A1 gather critical=thermal(39%) energy=97
t=12901 A0 deposit critical=thermal(39%) energy=97
t=12914 A0 process critical=thermal(40%) energy=99
t=12945 A0 deposit critical=thermal(39%) energy=100
t=12956 A0 process critical=thermal(40%) energy=100
t=12987 A0 deposit critical=thermal(40%) energy=100
t=12988 A0 process critical=thermal(41%) energy=100
t=13025 A0 deposit critical=thermal(41%) energy=100
t=13111 A1 noop critical=power(41%) energy=91
t=13120 A1 process critical=power(41%) energy=92
t=13151 A1 deposit critical=power(41%) energy=96
t=13162 A1 process critical=power(41%) energy=98
t=13202 A1 deposit critical=power(41%) energy=100
t=13212 A1 process critical=power(41%) energy=100
t=13221 A0 gather critical=power(41%) energy=100
t=13244 A1 deposit critical=power(41%) energy=100
t=13251 A0 gather critical=power(41%) energy=100
t=13258 A1 process critical=power(40%) energy=100
t=13269 A0 gather critical=power(40%) energy=99
t=13295 A1 deposit critical=power(40%) energy=100
t=13296 A0 gather critical=power(40%) energy=99
t=13511 A1 gather critical=power(39%) energy=100
t=13551 A0 noop critical=power(39%) energy=91
t=13554 A0 process critical=power(39%) energy=92
t=13595 A0 deposit critical=power(38%) energy=97
t=13600 A0 process critical=power(40%) energy=98
t=13635 A0 deposit critical=power(40%) energy=100
t=13643 A0 process critical=power(41%) energy=100
t=13677 A0 deposit critical=power(41%) energy=100
t=13683 A0 process critical=biofilter(41%) energy=100
t=13722 A0 deposit critical=biofilter(41%) energy=100
t=13757 A1 noop critical=biofilter(41%) energy=92
t=13768 A1 process critical=biofilter(41%) energy=93
t=13803 A1 deposit critical=biofilter(41%) energy=98
t=13999 A0 gather critical=biofilter(41%) energy=100
t=14025 A0 gather critical=biofilter(41%) energy=99
t=14045 A0 gather critical=biofilter(41%) energy=99
t=14070 A0 gather critical=biofilter(41%) energy=98
t=14079 A1 gather critical=biofilter(41%) energy=100
t=14096 A1 gather critical=biofilter(41%) energy=99
t=14121 A1 gather critical=biofilter(41%) energy=99
t=14139 A1 gather critical=biofilter(41%) energy=98
t=14449 A0 noop critical=power(39%) energy=91
t=14461 A0 process critical=power(39%) energy=93
t=14494 A0 deposit critical=power(39%) energy=97
t=14509 A0 process critical=power(39%) energy=100
t=14522 A1 noop critical=power(39%) energy=92
t=14530 A1 process critical=power(39%) energy=93
t=14540 A0 deposit critical=power(39%) energy=100
t=14554 A0 process critical=power(39%) energy=100
t=14562 A1 deposit critical=power(38%) energy=97
t=14577 A1 process critical=power(38%) energy=99
t=14588 A0 deposit critical=power(38%) energy=100
t=14604 A0 process critical=power(38%) energy=100
t=14608 A1 deposit critical=power(38%) energy=100
t=14617 A1 process critical=power(38%) energy=100
t=14637 A0 deposit critical=power(38%) energy=100
t=14651 A1 deposit critical=power(38%) energy=100
t=14663 A1 process critical=power(38%) energy=100
t=14704 A1 deposit critical=power(38%) energy=100
t=14849 A0 gather critical=power(37%) energy=100
t=14870 A0 gather critical=power(37%) energy=100
t=14888 A0 gather critical=power(36%) energy=99
t=14911 A0 gather critical=power(36%) energy=99
t=14917 A1 gather critical=power(36%) energy=100
t=15154 A1 noop critical=power(35%) energy=91
t=15161 A0 noop critical=power(35%) energy=91
t=15170 A1 process critical=power(35%) energy=93
t=15177 A0 process critical=power(35%) energy=93
t=15211 A1 deposit critical=power(34%) energy=98
t=15220 A0 deposit critical=power(35%) energy=99
t=15228 A0 process critical=thermal(38%) energy=100
t=15266 A0 deposit critical=thermal(38%) energy=100
t=15269 A0 process critical=thermal(38%) energy=100
t=15305 A0 deposit critical=thermal(38%) energy=100
t=15317 A0 process critical=thermal(38%) energy=100
t=15351 A0 deposit critical=thermal(37%) energy=100
t=15390 A1 gather critical=thermal(37%) energy=100
t=15409 A1 gather critical=thermal(37%) energy=99
t=15533 A0 gather critical=thermal(37%) energy=100
t=15553 A0 gather critical=thermal(37%) energy=99
t=15608 A1 noop critical=thermal(36%) energy=90
t=15615 A1 process critical=thermal(36%) energy=91
t=15653 A1 deposit critical=thermal(36%) energy=96
t=15658 A1 process critical=thermal(38%) energy=97
t=15689 A1 deposit critical=thermal(38%) energy=100
t=15759 A0 noop critical=power(38%) energy=91
t=15769 A0 process critical=power(38%) energy=93
t=15804 A0 deposit critical=power(38%) energy=97
t=15811 A0 process critical=power(38%) energy=98
t=15851 A0 deposit critical=power(38%) energy=100
t=15888 A1 gather critical=power(37%) energy=100
t=15909 A1 gather critical=power(37%) energy=100
t=15933 A1 gather critical=power(37%) energy=99
t=15957 A1 gather critical=power(37%) energy=99
t=16062 A0 gather critical=power(36%) energy=100
t=16089 A0 gather critical=power(36%) energy=100
t=16112 A0 gather critical=power(36%) energy=99
t=16133 A0 gather critical=power(36%) energy=99
t=16207 A1 noop critical=power(35%) energy=91
t=16216 A1 process critical=power(35%) energy=93
t=16251 A1 deposit critical=power(35%) energy=97
t=16256 A1 process critical=power(37%) energy=98
t=16292 A1 deposit critical=power(37%) energy=100
t=16295 A1 process critical=power(38%) energy=100
t=16336 A1 deposit critical=power(38%) energy=100
t=16340 A1 process critical=power(39%) energy=100
t=16372 A1 deposit critical=power(38%) energy=100
t=16377 A0 noop critical=thermal(39%) energy=90
t=16381 A0 process critical=thermal(39%) energy=91
t=16414 A0 deposit critical=thermal(38%) energy=95
t=16422 A0 process critical=thermal(38%) energy=96
t=16455 A0 deposit critical=thermal(38%) energy=100
t=16463 A0 process critical=thermal(38%) energy=100
t=16495 A0 deposit critical=thermal(38%) energy=100
t=16500 A0 process critical=thermal(38%) energy=100
t=16531 A0 deposit critical=thermal(38%) energy=100
t=16548 A1 gather critical=thermal(38%) energy=100
t=16566 A1 gather critical=thermal(38%) energy=99
t=16707 A0 gather critical=thermal(37%) energy=100
t=16728 A0 gather critical=thermal(37%) energy=99
t=16748 A0 gather critical=thermal(37%) energy=98
t=16769 A1 noop critical=thermal(37%) energy=91
t=16778 A0 gather critical=thermal(37%) energy=97
t=16788 A1 process critical=thermal(37%) energy=94
t=16824 A1 deposit critical=thermal(37%) energy=98
t=16833 A1 process critical=thermal(38%) energy=100
t=16864 A1 deposit critical=thermal(38%) energy=100
t=16997 A0 noop critical=thermal(38%) energy=91
t=17004 A0 process critical=thermal(38%) energy=92
t=17040 A1 gather critical=thermal(38%) energy=100
t=17046 A0 deposit critical=thermal(38%) energy=97
t=17050 A0 process critical=thermal(39%) energy=98
t=17085 A0 deposit critical=thermal(39%) energy=100
t=17092 A0 process critical=power(39%) energy=100
t=17123 A0 deposit critical=power(39%) energy=100
t=17133 A0 process critical=power(39%) energy=100
t=17168 A0 deposit critical=power(38%) energy=100
t=17252 A1 noop critical=power(38%) energy=93
t=17261 A1 process critical=power(38%) energy=94
t=17299 A1 deposit critical=power(38%) energy=99
t=17371 A0 gather critical=power(37%) energy=100
t=17395 A0 gather critical=power(37%) energy=100
t=17417 A0 gather critical=power(37%) energy=99
t=17507 A1 gather critical=power(36%) energy=100
t=17529 A1 gather critical=power(36%) energy=100
t=17546 A1 gather critical=power(36%) energy=99
t=17573 A1 gather critical=power(36%) energy=99
t=17664 A0 noop critical=power(35%) energy=91
t=17675 A0 process critical=power(35%) energy=93
t=17707 A0 deposit critical=power(35%) energy=97
t=17714 A0 process critical=power(38%) energy=98
t=17749 A0 deposit critical=power(38%) energy=100
t=17761 A0 process critical=power(39%) energy=100
t=17798 A0 deposit critical=power(39%) energy=100
t=17820 A1 noop critical=power(39%) energy=90
t=17832 A1 process critical=power(39%) energy=92
t=17871 A1 deposit critical=power(39%) energy=97
t=17876 A1 process critical=thermal(40%) energy=98
t=17916 A1 deposit critical=thermal(40%) energy=100
t=17930 A1 process critical=thermal(40%) energy=100
t=17967 A1 deposit critical=thermal(40%) energy=100
t=17971 A1 process critical=thermal(40%) energy=100
