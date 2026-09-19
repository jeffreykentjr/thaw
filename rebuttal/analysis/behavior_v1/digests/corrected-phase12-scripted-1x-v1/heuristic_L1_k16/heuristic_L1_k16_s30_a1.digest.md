## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k16/s30_a1 controller=heuristic condition=heuristic_L1_k16 config=level1_1x arm=k16 K=16 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=29.89 cv=1.34 dispatches=601 log_steps=518 deposits(bin)=157
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8660 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=33 B=17 (OBS t=2000) I=100.0
t=3600 20% T=28 P=21 B=30 (OBS t=3506) I=100.0
t=5400 30% T=29 P=29 B=26 (OBS t=5513) I=100.0
t=7200 40% T=38 P=23 B=32 (OBS t=7000) I=100.0
t=9000 50% T=30 P=25 B=28 (OBS t=9009) I=100.0
t=10800 60% T=27 P=22 B=41 (OBS t=11002) I=100.0
t=12600 70% T=27 P=22 B=38 (OBS t=12515) I=100.0
t=14400 80% T=29 P=21 B=35 (OBS t=14516) I=100.0
t=16200 90% T=23 P=22 B=32 (OBS t=16011) I=100.0
t=18000 100% T=25 P=20 B=29 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=605 biofilter first <= 25% (controller critical= readout)
t=798 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-859 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 176t in 4 spans
t=859-1720 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 190t in 4 spans
t=1720-2787 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 131t in 3 spans
t=2787-3557 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 164t in 4 spans
t=3557-4442 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 193t in 5 spans
t=4442-5198 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 112t in 3 spans
t=5198-6252 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 141t in 4 spans
t=6252-7143 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 163t in 3 spans
t=7143-7984 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 121t in 3 spans
t=7984-9445 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 176t in 4 spans
t=9445-10488 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 125t in 3 spans
t=10488-11253 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 160t in 4 spans
t=11253-12098 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 111t in 3 spans
t=12098-12871 A0.C14 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 139t in 3 spans
t=12871-13732 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 221t in 5 spans
t=13732-14629 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 226t in 4 spans
t=14629-15168 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 30t in 1 spans
t=15168-16057 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 191t in 4 spans
t=16057-16858 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 110t in 3 spans
t=16858-17578 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 68t in 2 spans
t=17578-18000 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=21 gathers/trip={1: 1, 3: 1, 4: 19} zone_lanes={'T': 24, 'P': 44, 'B/T': 12} mean_cycle=856t idle=2948t (16.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 80, 'noop': 20, 'process': 76, 'deposit': 76}
t=31-905 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 171t in 4 spans
t=905-1767 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 196t in 4 spans
t=1767-2821 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 131t in 3 spans
t=2821-3565 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 139t in 3 spans
t=3565-4468 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 182t in 4 spans
t=4468-4900 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4900-5657 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 105t in 3 spans
t=5657-6729 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 155t in 3 spans
t=6729-7636 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 151t in 4 spans
t=7636-8517 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 141t in 3 spans
t=8517-9368 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 180t in 4 spans
t=9368-10398 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 104t in 2 spans
t=10398-11172 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 194t in 4 spans
t=11172-12005 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 124t in 4 spans
t=12005-12891 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 142t in 4 spans
t=12891-13784 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 5 spans
t=13784-14634 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 191t in 5 spans
t=14634-15425 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 76t in 2 spans
t=15425-16245 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 95t in 3 spans
t=16245-17040 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 209t in 5 spans
t=17040-17953 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 193t in 4 spans
t=17953-18000 A1.C22 Z0>? ?t | ABORTED no gather
t=0-18000 A1 SUMMARY cycles=22 gathers/trip={0: 1, 1: 1, 4: 20} zone_lanes={'T': 25, 'P': 44, 'B/T': 12} mean_cycle=817t idle=3143t (17.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 81, 'noop': 21, 'process': 81, 'deposit': 81}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17696-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17696 A1 process critical=power(20%) energy=100
t=17732 A1 deposit critical=power(19%) energy=100
t=17769 A1 process critical=power(20%) energy=100
t=17785 A0 gather critical=power(20%) energy=100
t=17808 A1 deposit critical=power(20%) energy=100
t=17825 A0 gather critical=power(20%) energy=100
t=17846 A1 process critical=power(20%) energy=100
t=17852 A0 gather critical=power(20%) energy=99
t=17869 A0 gather critical=power(20%) energy=99
t=17891 A1 deposit critical=power(20%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=49 {'gather': 17, 'noop': 5, 'process': 14, 'deposit': 13} bin_action_starts=40 | per-agent A0:26 A1:23
t=5400-7200 log_steps=50 {'deposit': 16, 'process': 15, 'gather': 16, 'noop': 3} bin_action_starts=39 | per-agent A0:26 A1:24
t=7200-9000 log_steps=43 {'noop': 3, 'gather': 16, 'process': 12, 'deposit': 12} bin_action_starts=35 | per-agent A0:17 A1:26
t=9000-10800 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=10800-12600 log_steps=52 {'noop': 5, 'process': 16, 'deposit': 16, 'gather': 15} bin_action_starts=39 | per-agent A0:25 A1:27
t=12600-14400 log_steps=55 {'noop': 5, 'process': 18, 'deposit': 16, 'gather': 16} bin_action_starts=42 | per-agent A0:28 A1:27
t=14400-16200 log_steps=54 {'deposit': 19, 'process': 18, 'gather': 13, 'noop': 4} bin_action_starts=40 | per-agent A0:22 A1:32
t=16200-18000 log_steps=57 {'deposit': 17, 'gather': 20, 'noop': 4, 'process': 16} bin_action_starts=46 | per-agent A0:30 A1:27
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:1 5000:2 9000:3 10000:2 12000:1 13000:1 16000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 15/161

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=11 A1 move_to critical=thermal(20%) energy=100
t=165 A0 gather critical=thermal(19%) energy=100
t=180 A1 gather critical=thermal(19%) energy=100
t=221 A0 gather critical=thermal(19%) energy=99
t=236 A1 gather critical=thermal(19%) energy=99
t=252 A0 gather critical=thermal(19%) energy=98
t=271 A1 gather critical=thermal(19%) energy=98
t=295 A0 gather critical=thermal(19%) energy=97
t=324 A1 gather critical=thermal(19%) energy=97
t=532 A0 noop critical=thermal(18%) energy=92
t=543 A0 process critical=thermal(18%) energy=93
t=573 A1 noop critical=thermal(18%) energy=93
t=593 A0 deposit critical=thermal(18%) energy=100
t=605 A1 process critical=biofilter(19%) energy=98
t=626 A0 process critical=biofilter(19%) energy=100
t=645 A1 deposit critical=biofilter(19%) energy=100
t=656 A1 process critical=biofilter(19%) energy=100
t=685 A0 deposit critical=biofilter(19%) energy=100
t=690 A0 process critical=biofilter(19%) energy=100
t=713 A1 deposit critical=biofilter(19%) energy=100
t=726 A1 process critical=biofilter(19%) energy=100
t=751 A0 deposit critical=biofilter(19%) energy=100
t=771 A0 process critical=biofilter(19%) energy=100
t=798 A1 deposit critical=power(19%) energy=100
t=799 A1 process critical=power(19%) energy=100
t=814 A0 deposit critical=power(18%) energy=100
t=852 A1 deposit critical=power(18%) energy=100
t=1031 A0 gather critical=power(17%) energy=100
t=1056 A0 gather critical=power(17%) energy=100
t=1073 A0 gather critical=power(16%) energy=99
t=1094 A1 gather critical=power(16%) energy=100
t=1104 A0 gather critical=power(16%) energy=99
t=1126 A1 gather critical=power(16%) energy=100
t=1146 A1 gather critical=power(16%) energy=99
t=1169 A1 gather critical=power(16%) energy=99
t=1371 A0 noop critical=power(14%) energy=91
t=1397 A0 process critical=power(14%) energy=95
t=1415 A1 noop critical=power(14%) energy=90
t=1431 A1 process critical=power(14%) energy=93
t=1455 A0 deposit critical=power(13%) energy=100
t=1474 A0 process critical=power(16%) energy=100
t=1479 A1 deposit critical=power(16%) energy=99
t=1503 A1 process critical=biofilter(17%) energy=100
t=1521 A0 deposit critical=biofilter(17%) energy=100
t=1552 A0 process critical=biofilter(17%) energy=100
t=1569 A1 deposit critical=biofilter(17%) energy=100
t=1570 A1 process critical=biofilter(17%) energy=100
t=1586 A0 deposit critical=biofilter(17%) energy=100
t=1601 A0 process critical=biofilter(17%) energy=100
t=1632 A1 deposit critical=biofilter(17%) energy=100
t=1658 A0 deposit critical=biofilter(17%) energy=100
t=1686 A1 process critical=biofilter(17%) energy=100
t=1718 A1 deposit critical=biofilter(17%) energy=100
t=1980 A0 gather critical=biofilter(17%) energy=100
t=1999 A0 gather critical=biofilter(17%) energy=99
t=2025 A1 gather critical=biofilter(17%) energy=100
t=2041 A0 gather critical=biofilter(16%) energy=99
t=2066 A1 gather critical=biofilter(16%) energy=99
t=2086 A0 gather critical=biofilter(16%) energy=98
t=2105 A1 gather critical=biofilter(16%) energy=99
t=2133 A1 gather critical=biofilter(16%) energy=98
t=2470 A0 noop critical=biofilter(16%) energy=90
t=2493 A0 process critical=biofilter(16%) energy=94
t=2506 A1 noop critical=biofilter(16%) energy=91
t=2534 A1 process critical=biofilter(16%) energy=95
t=2544 A0 deposit critical=biofilter(16%) energy=100
t=2563 A0 process critical=biofilter(18%) energy=100
t=2585 A1 deposit critical=biofilter(18%) energy=100
t=2587 A1 process critical=biofilter(20%) energy=100
t=2604 A0 deposit critical=biofilter(20%) energy=100
t=2616 A0 process critical=biofilter(21%) energy=100
t=2631 A1 deposit critical=biofilter(21%) energy=100
t=2651 A1 process critical=biofilter(23%) energy=100
t=2667 A0 deposit critical=biofilter(23%) energy=100
t=2674 A0 process critical=thermal(24%) energy=100
t=2706 A1 deposit critical=thermal(24%) energy=100
t=2732 A0 deposit critical=thermal(24%) energy=100
t=2750 A1 process critical=thermal(24%) energy=100
t=2790 A1 deposit critical=thermal(24%) energy=100
t=2933 A0 gather critical=thermal(23%) energy=100
t=2957 A0 gather critical=thermal(23%) energy=99
t=2975 A1 gather critical=thermal(23%) energy=100
t=2982 A0 gather critical=thermal(23%) energy=98
t=2995 A1 gather critical=thermal(23%) energy=99
t=3012 A0 gather critical=thermal(23%) energy=97
t=3027 A1 gather critical=thermal(23%) energy=98
t=3053 A1 gather critical=thermal(23%) energy=97
t=3233 A0 noop critical=thermal(22%) energy=90
t=3253 A0 process critical=thermal(22%) energy=93
t=3267 A1 noop critical=thermal(22%) energy=91
t=3276 A1 process critical=thermal(22%) energy=92
t=3308 A0 deposit critical=thermal(22%) energy=100
t=3331 A1 deposit critical=power(22%) energy=100
t=3341 A0 process critical=power(22%) energy=100
t=3360 A1 process critical=power(22%) energy=100
t=3380 A0 deposit critical=power(22%) energy=100
t=3399 A0 process critical=power(22%) energy=100
t=3426 A1 deposit critical=power(22%) energy=100
t=3447 A1 process critical=power(21%) energy=100
t=3459 A0 deposit critical=power(21%) energy=100
t=3477 A0 process critical=power(21%) energy=100
t=3478 A1 deposit critical=power(21%) energy=100
t=3487 A1 process critical=power(21%) energy=100
t=3521 A0 deposit critical=power(21%) energy=100
t=3529 A1 deposit critical=power(21%) energy=100
t=3738 A0 gather critical=power(19%) energy=100
t=3756 A1 gather critical=power(19%) energy=100
t=3778 A0 gather critical=power(19%) energy=100
t=3801 A1 gather critical=power(19%) energy=100
t=3825 A0 gather critical=power(18%) energy=99
t=3832 A1 gather critical=power(18%) energy=99
t=3845 A0 gather critical=power(18%) energy=99
t=3849 A1 gather critical=power(18%) energy=99
t=4109 A0 noop critical=power(16%) energy=92
t=4128 A1 noop critical=power(16%) energy=93
t=4144 A0 process critical=power(16%) energy=98
t=4174 A1 process critical=power(16%) energy=100
t=4196 A0 deposit critical=power(15%) energy=100
t=4199 A0 process critical=power(18%) energy=100
t=4227 A1 deposit critical=power(18%) energy=100
t=4232 A1 process critical=power(21%) energy=100
t=4260 A0 deposit critical=power(21%) energy=100
t=4302 A0 process critical=power(24%) energy=100
t=4311 A1 deposit critical=power(24%) energy=100
t=4337 A1 process critical=power(26%) energy=100
t=4354 A0 deposit critical=power(26%) energy=100
t=4364 A0 process critical=thermal(27%) energy=100
t=4390 A1 deposit critical=thermal(27%) energy=100
t=4400 A1 process critical=thermal(27%) energy=100
t=4413 A0 deposit critical=thermal(26%) energy=100
t=4437 A1 deposit critical=thermal(26%) energy=100
t=4586 A0 gather critical=thermal(26%) energy=100
t=4610 A1 gather critical=thermal(26%) energy=100
t=4619 A0 gather critical=thermal(26%) energy=99
t=4650 A0 gather critical=thermal(26%) energy=98
t=4690 A0 gather critical=thermal(25%) energy=97
t=4813 A1 noop critical=thermal(25%) energy=90
t=4833 A1 process critical=thermal(25%) energy=93
t=4872 A1 deposit critical=thermal(25%) energy=98
t=4920 A0 noop critical=thermal(26%) energy=93
t=4934 A0 process critical=thermal(25%) energy=95
t=4969 A0 deposit critical=thermal(25%) energy=99
t=4976 A0 process critical=thermal(26%) energy=100
t=5016 A0 deposit critical=thermal(26%) energy=100
t=5033 A0 process critical=thermal(27%) energy=100
t=5049 A1 gather critical=thermal(27%) energy=100
t=5070 A0 deposit critical=thermal(27%) energy=100
t=5083 A1 gather critical=biofilter(27%) energy=99
t=5101 A0 process critical=biofilter(27%) energy=100
t=5120 A1 gather critical=biofilter(27%) energy=98
t=5141 A0 deposit critical=biofilter(27%) energy=100
t=5154 A1 gather critical=biofilter(27%) energy=97
t=5391 A1 noop critical=biofilter(27%) energy=92
t=5393 A1 process critical=biofilter(27%) energy=92
t=5424 A1 deposit critical=biofilter(27%) energy=96
t=5442 A1 process critical=biofilter(27%) energy=99
t=5459 A0 gather critical=biofilter(27%) energy=100
t=5488 A1 deposit critical=biofilter(27%) energy=100
t=5496 A0 gather critical=biofilter(27%) energy=99
t=5513 A1 process critical=biofilter(26%) energy=100
t=5530 A0 gather critical=biofilter(26%) energy=99
t=5547 A1 deposit critical=biofilter(26%) energy=100
t=5567 A0 gather critical=biofilter(26%) energy=98
t=5582 A1 process critical=biofilter(26%) energy=100
t=5618 A1 deposit critical=biofilter(26%) energy=100
t=5909 A1 gather critical=power(26%) energy=100
t=5928 A1 gather critical=power(26%) energy=99
t=5949 A0 noop critical=power(25%) energy=92
t=5973 A1 gather critical=power(25%) energy=99
t=5977 A0 process critical=power(25%) energy=96
t=5991 A1 gather critical=power(25%) energy=98
t=6019 A0 deposit critical=power(25%) energy=100
t=6044 A0 process critical=power(25%) energy=100
t=6082 A0 deposit critical=power(24%) energy=100
t=6109 A0 process critical=power(24%) energy=100
t=6148 A0 deposit critical=power(24%) energy=100
t=6161 A0 process critical=power(24%) energy=100
t=6216 A0 deposit critical=power(23%) energy=100
t=6389 A1 noop critical=power(22%) energy=92
t=6410 A1 process critical=power(22%) energy=95
t=6425 A0 gather critical=power(22%) energy=100
t=6445 A1 deposit critical=power(21%) energy=99
t=6447 A0 gather critical=power(21%) energy=100
t=6464 A1 process critical=power(21%) energy=100
t=6489 A0 gather critical=power(21%) energy=99
t=6508 A1 deposit critical=power(21%) energy=100
t=6542 A0 gather critical=power(21%) energy=99
t=6566 A1 process critical=power(21%) energy=100
t=6614 A1 deposit critical=power(20%) energy=100
t=6632 A1 process critical=power(20%) energy=100
t=6682 A1 deposit critical=power(20%) energy=100
t=6814 A0 noop critical=power(19%) energy=91
t=6832 A0 process critical=power(18%) energy=94
t=6880 A0 deposit critical=power(18%) energy=100
t=6887 A0 process critical=power(21%) energy=100
t=6912 A1 gather critical=power(21%) energy=100
t=6930 A0 deposit critical=power(21%) energy=100
t=6957 A1 gather critical=power(23%) energy=100
t=6968 A0 process critical=power(23%) energy=100
t=7000 A1 gather critical=power(23%) energy=99
t=7032 A0 deposit critical=power(23%) energy=100
t=7068 A1 gather critical=power(25%) energy=99
t=7085 A0 process critical=power(25%) energy=100
t=7119 A0 deposit critical=power(25%) energy=100
t=7325 A1 noop critical=power(26%) energy=91
t=7333 A0 gather critical=power(26%) energy=100
t=7345 A1 process critical=power(26%) energy=93
t=7361 A0 gather critical=power(26%) energy=100
t=7383 A1 deposit critical=power(26%) energy=99
t=7403 A0 gather critical=power(27%) energy=99
t=7438 A1 process critical=power(27%) energy=100
t=7446 A0 gather critical=power(26%) energy=99
t=7477 A1 deposit critical=power(26%) energy=100
t=7498 A1 process critical=power(27%) energy=100
t=7547 A1 deposit critical=power(27%) energy=100
t=7557 A1 process critical=power(28%) energy=100
t=7601 A1 deposit critical=power(27%) energy=100
t=7696 A0 noop critical=power(27%) energy=91
t=7701 A0 process critical=power(27%) energy=92
t=7752 A0 deposit critical=power(27%) energy=99
t=7753 A0 process critical=power(28%) energy=99
t=7798 A0 deposit critical=power(28%) energy=100
t=7812 A0 process critical=power(29%) energy=100
t=7830 A1 gather critical=power(28%) energy=100
t=7849 A0 deposit critical=power(28%) energy=100
t=7856 A1 gather critical=power(29%) energy=100
t=7884 A0 process critical=power(29%) energy=100
t=7899 A1 gather critical=power(29%) energy=99
t=7915 A0 deposit critical=power(29%) energy=100
t=7948 A1 gather critical=power(29%) energy=99
t=8213 A1 noop critical=power(27%) energy=91
t=8221 A1 process critical=power(27%) energy=92
t=8260 A1 deposit critical=power(27%) energy=98
t=8266 A1 process critical=power(28%) energy=99
t=8323 A1 deposit critical=power(27%) energy=100
t=8337 A1 process critical=power(28%) energy=100
t=8354 A0 gather critical=power(28%) energy=87
t=8387 A1 deposit critical=power(28%) energy=100
t=8402 A0 gather critical=power(29%) energy=87
t=8423 A1 process critical=power(29%) energy=100
t=8439 A0 gather critical=power(29%) energy=86
t=8459 A1 deposit critical=power(28%) energy=100
t=8487 A0 gather critical=power(29%) energy=86
t=8694 A1 gather critical=power(27%) energy=100
t=8716 A1 gather critical=power(27%) energy=100
t=8751 A1 gather critical=power(27%) energy=99
t=8778 A1 gather critical=power(27%) energy=99
t=9034 A1 noop critical=power(25%) energy=92
t=9048 A1 process critical=power(25%) energy=94
t=9091 A1 deposit critical=power(24%) energy=100
t=9107 A0 noop critical=power(26%) energy=91
t=9127 A1 process critical=power(26%) energy=100
t=9145 A0 process critical=power(26%) energy=96
t=9166 A1 deposit critical=power(26%) energy=100
t=9193 A1 process critical=power(26%) energy=100
t=9217 A0 deposit critical=power(26%) energy=100
t=9238 A0 process critical=biofilter(28%) energy=100
t=9252 A1 deposit critical=power(28%) energy=100
t=9275 A1 process critical=biofilter(28%) energy=100
t=9276 A0 deposit critical=biofilter(28%) energy=100
t=9290 A0 process critical=biofilter(28%) energy=100
t=9327 A1 deposit critical=biofilter(28%) energy=100
t=9333 A0 deposit critical=biofilter(28%) energy=100
t=9365 A0 process critical=biofilter(28%) energy=100
t=9410 A0 deposit critical=biofilter(28%) energy=100
t=9629 A1 gather critical=biofilter(27%) energy=100
t=9651 A1 gather critical=biofilter(27%) energy=99
t=9677 A1 gather critical=biofilter(27%) energy=99
t=9706 A0 gather critical=biofilter(27%) energy=100
t=9736 A1 gather critical=biofilter(27%) energy=98
t=9750 A0 gather critical=biofilter(27%) energy=99
t=9773 A0 gather critical=biofilter(27%) energy=99
t=9795 A0 gather critical=biofilter(27%) energy=98
t=10111 A1 noop critical=thermal(26%) energy=92
t=10123 A1 process critical=thermal(26%) energy=93
t=10174 A1 deposit critical=thermal(26%) energy=100
t=10192 A0 noop critical=thermal(26%) energy=92
t=10220 A1 process critical=thermal(26%) energy=100
t=10222 A0 process critical=thermal(26%) energy=96
t=10264 A1 deposit critical=thermal(26%) energy=100
t=10272 A0 deposit critical=thermal(25%) energy=100
t=10287 A1 process critical=thermal(25%) energy=100
t=10311 A0 process critical=thermal(25%) energy=100
t=10320 A1 deposit critical=thermal(25%) energy=100
t=10324 A1 process critical=thermal(25%) energy=100
t=10348 A0 deposit critical=thermal(25%) energy=100
t=10350 A0 process critical=thermal(25%) energy=100
t=10368 A1 deposit critical=thermal(25%) energy=100
t=10384 A0 deposit critical=thermal(25%) energy=100
t=10402 A0 process critical=thermal(25%) energy=100
t=10447 A0 deposit critical=thermal(25%) energy=100
t=10547 A1 gather critical=thermal(24%) energy=100
t=10568 A1 gather critical=thermal(24%) energy=99
t=10589 A1 gather critical=thermal(24%) energy=98
t=10606 A1 gather critical=thermal(24%) energy=97
t=10644 A0 gather critical=thermal(24%) energy=100
t=10661 A0 gather critical=thermal(24%) energy=99
t=10679 A0 gather critical=thermal(24%) energy=98
t=10703 A0 gather critical=thermal(24%) energy=97
t=10829 A1 noop critical=thermal(23%) energy=92
t=10838 A1 process critical=power(23%) energy=93
t=10879 A1 deposit critical=power(23%) energy=99
t=10895 A1 process critical=power(23%) energy=100
t=10936 A0 noop critical=power(23%) energy=92
t=10959 A1 deposit critical=power(22%) energy=100
t=10986 A0 process critical=power(22%) energy=99
t=10987 A1 process critical=power(22%) energy=100
t=11030 A0 deposit critical=power(22%) energy=100
t=11058 A1 deposit critical=power(22%) energy=100
t=11068 A0 process critical=power(22%) energy=100
t=11079 A1 process critical=power(21%) energy=100
t=11105 A0 deposit critical=power(21%) energy=100
t=11126 A0 process critical=power(21%) energy=100
t=11137 A1 deposit critical=power(21%) energy=100
t=11164 A0 deposit critical=power(21%) energy=100
t=11186 A0 process critical=power(21%) energy=100
t=11220 A0 deposit critical=power(20%) energy=100
t=11364 A1 gather critical=power(19%) energy=100
t=11382 A1 gather critical=power(19%) energy=100
t=11414 A1 gather critical=power(19%) energy=99
t=11432 A0 gather critical=power(19%) energy=100
t=11452 A1 gather critical=power(18%) energy=99
t=11467 A0 gather critical=power(18%) energy=100
t=11528 A0 gather critical=power(18%) energy=99
t=11559 A0 gather critical=power(18%) energy=99
t=11732 A1 noop critical=power(16%) energy=91
t=11741 A1 process critical=power(16%) energy=92
t=11779 A1 deposit critical=power(16%) energy=97
t=11801 A1 process critical=power(19%) energy=100
t=11814 A0 noop critical=power(19%) energy=91
t=11825 A0 process critical=power(18%) energy=92
t=11843 A1 deposit critical=power(18%) energy=100
t=11858 A1 process critical=power(21%) energy=100
t=11880 A0 deposit critical=power(21%) energy=100
t=11903 A0 process critical=power(22%) energy=100
t=11916 A1 deposit critical=power(22%) energy=100
t=11929 A1 process critical=power(23%) energy=100
t=11946 A0 deposit critical=power(22%) energy=100
t=11959 A0 process critical=power(23%) energy=100
t=11977 A1 deposit critical=power(23%) energy=100
t=12002 A0 deposit critical=power(24%) energy=100
t=12026 A0 process critical=power(25%) energy=100
t=12065 A0 deposit critical=power(25%) energy=100
t=12207 A1 gather critical=power(24%) energy=100
t=12232 A1 gather critical=power(24%) energy=100
t=12267 A1 gather critical=power(24%) energy=99
t=12291 A0 gather critical=power(24%) energy=100
t=12304 A1 gather critical=power(24%) energy=99
t=12332 A0 gather critical=power(23%) energy=100
t=12363 A0 gather critical=power(23%) energy=99
t=12589 A1 noop critical=power(21%) energy=92
t=12610 A0 noop critical=power(21%) energy=91
t=12614 A1 process critical=power(21%) energy=96
t=12622 A0 process critical=power(21%) energy=93
t=12646 A1 deposit critical=power(21%) energy=100
t=12664 A1 process critical=power(23%) energy=100
t=12676 A0 deposit critical=power(23%) energy=100
t=12689 A0 process critical=power(24%) energy=100
t=12711 A1 deposit critical=power(23%) energy=100
t=12729 A1 process critical=power(24%) energy=100
t=12748 A0 deposit critical=power(24%) energy=100
t=12757 A0 process critical=power(25%) energy=100
t=12779 A1 deposit critical=power(25%) energy=100
t=12801 A1 process critical=power(26%) energy=100
t=12830 A0 deposit critical=power(25%) energy=100
t=12860 A1 deposit critical=thermal(26%) energy=100
t=13019 A0 gather critical=thermal(25%) energy=100
t=13038 A1 gather critical=thermal(25%) energy=100
t=13064 A0 gather critical=thermal(25%) energy=99
t=13070 A1 gather critical=thermal(25%) energy=99
t=13084 A0 gather critical=thermal(25%) energy=98
t=13099 A1 gather critical=thermal(25%) energy=98
t=13124 A0 gather critical=thermal(25%) energy=97
t=13145 A1 gather critical=thermal(25%) energy=97
t=13371 A0 noop critical=power(23%) energy=91
t=13380 A1 noop critical=power(23%) energy=91
t=13402 A0 process critical=power(23%) energy=96
t=13434 A1 process critical=power(23%) energy=99
t=13448 A0 deposit critical=power(22%) energy=100
t=13459 A0 process critical=power(22%) energy=100
t=13474 A1 deposit critical=power(22%) energy=100
t=13491 A1 process critical=power(22%) energy=100
t=13507 A0 deposit critical=power(22%) energy=100
t=13530 A0 process critical=power(22%) energy=100
t=13545 A1 deposit critical=power(22%) energy=100
t=13570 A1 process critical=power(22%) energy=100
t=13591 A0 deposit critical=power(21%) energy=100
t=13622 A0 process critical=power(21%) energy=100
t=13659 A1 deposit critical=power(21%) energy=100
t=13678 A0 deposit critical=power(21%) energy=100
t=13692 A1 process critical=power(21%) energy=100
t=13738 A1 deposit critical=power(20%) energy=100
t=13919 A0 gather critical=power(19%) energy=100
t=13939 A0 gather critical=power(19%) energy=100
t=13964 A1 gather critical=power(18%) energy=100
t=13976 A0 gather critical=power(18%) energy=99
t=13986 A1 gather critical=power(18%) energy=100
t=13995 A0 gather critical=power(18%) energy=99
t=14007 A1 gather critical=power(18%) energy=99
t=14048 A1 gather critical=power(18%) energy=99
t=14247 A0 noop critical=power(16%) energy=90
t=14263 A0 process critical=power(16%) energy=93
t=14303 A1 noop critical=power(16%) energy=91
t=14322 A0 deposit critical=power(15%) energy=100
t=14348 A1 process critical=power(18%) energy=97
t=14362 A0 process critical=power(18%) energy=100
t=14404 A1 deposit critical=power(18%) energy=100
t=14416 A0 deposit critical=power(19%) energy=100
t=14419 A1 process critical=power(20%) energy=100
t=14440 A0 process critical=power(20%) energy=100
t=14460 A1 deposit critical=power(19%) energy=100
t=14486 A1 process critical=power(20%) energy=100
t=14498 A0 deposit critical=power(20%) energy=100
t=14516 A0 process critical=power(21%) energy=100
t=14537 A1 deposit critical=power(21%) energy=100
t=14542 A1 process critical=power(22%) energy=100
t=14577 A0 deposit critical=power(21%) energy=100
t=14593 A1 deposit critical=power(22%) energy=100
t=14805 A0 gather critical=power(22%) energy=100
t=14820 A1 gather critical=power(22%) energy=100
t=14850 A1 gather critical=power(21%) energy=100
t=14874 A1 gather critical=power(21%) energy=99
t=14905 A1 gather critical=power(21%) energy=99
t=15067 A0 noop critical=power(20%) energy=92
t=15088 A0 process critical=power(19%) energy=95
t=15129 A0 deposit critical=power(19%) energy=100
t=15163 A1 noop critical=power(21%) energy=91
t=15166 A1 process critical=power(21%) energy=91
t=15199 A1 deposit critical=power(20%) energy=95
t=15225 A1 process critical=power(21%) energy=99
t=15264 A1 deposit critical=power(21%) energy=100
t=15279 A1 process critical=power(22%) energy=100
t=15314 A1 deposit critical=power(22%) energy=100
t=15328 A1 process critical=power(22%) energy=100
t=15341 A0 gather critical=power(22%) energy=100
t=15363 A1 deposit critical=power(22%) energy=100
t=15384 A0 gather critical=power(23%) energy=100
t=15428 A0 gather critical=power(23%) energy=99
t=15456 A0 gather critical=power(22%) energy=99
t=15606 A1 gather critical=power(21%) energy=100
t=15633 A1 gather critical=power(21%) energy=100
t=15651 A1 gather critical=power(21%) energy=99
t=15674 A1 gather critical=power(21%) energy=99
t=15712 A0 noop critical=power(20%) energy=92
t=15749 A0 process critical=power(20%) energy=98
t=15784 A0 deposit critical=power(20%) energy=100
t=15793 A0 process critical=power(21%) energy=100
t=15831 A0 deposit critical=power(20%) energy=100
t=15860 A0 process critical=power(21%) energy=100
t=15914 A0 deposit critical=power(21%) energy=100
t=15924 A0 process critical=power(22%) energy=100
t=15974 A1 noop critical=power(21%) energy=93
t=15988 A0 deposit critical=power(21%) energy=100
t=16011 A1 process critical=power(22%) energy=98
t=16051 A1 deposit critical=power(22%) energy=100
t=16074 A1 process critical=power(22%) energy=100
t=16113 A1 deposit critical=power(22%) energy=100
t=16129 A1 process critical=thermal(23%) energy=100
t=16172 A1 deposit critical=thermal(22%) energy=100
t=16178 A1 process critical=thermal(22%) energy=100
t=16220 A1 deposit critical=thermal(22%) energy=100
t=16246 A0 gather critical=thermal(22%) energy=100
t=16267 A0 gather critical=thermal(22%) energy=100
t=16284 A0 gather critical=thermal(22%) energy=99
t=16303 A0 gather critical=thermal(22%) energy=99
t=16391 A1 gather critical=thermal(22%) energy=100
t=16422 A1 gather critical=thermal(21%) energy=99
t=16450 A1 gather critical=thermal(21%) energy=98
t=16478 A1 gather critical=thermal(21%) energy=97
t=16570 A0 noop critical=thermal(21%) energy=93
t=16585 A0 process critical=thermal(21%) energy=96
t=16627 A0 deposit critical=thermal(21%) energy=100
t=16638 A0 process critical=thermal(21%) energy=100
t=16688 A0 deposit critical=thermal(20%) energy=100
t=16691 A1 noop critical=thermal(20%) energy=90
t=16715 A0 process critical=thermal(20%) energy=100
t=16737 A1 process critical=thermal(20%) energy=97
t=16755 A0 deposit critical=thermal(20%) energy=100
t=16776 A0 process critical=thermal(20%) energy=100
t=16797 A1 deposit critical=thermal(20%) energy=100
t=16809 A1 process critical=thermal(22%) energy=100
t=16813 A0 deposit critical=thermal(22%) energy=100
t=16857 A1 deposit critical=thermal(22%) energy=100
t=16888 A1 process critical=thermal(23%) energy=100
t=16932 A1 deposit critical=thermal(23%) energy=100
t=16959 A1 process critical=power(23%) energy=100
t=17015 A1 deposit critical=power(23%) energy=100
t=17017 A0 gather critical=power(23%) energy=100
t=17041 A0 gather critical=power(23%) energy=99
t=17069 A0 gather critical=power(23%) energy=98
t=17099 A0 gather critical=power(22%) energy=97
t=17214 A1 gather critical=power(21%) energy=100
t=17258 A1 gather critical=power(21%) energy=100
t=17300 A1 gather critical=power(21%) energy=99
t=17315 A0 noop critical=power(21%) energy=90
t=17347 A1 gather critical=power(20%) energy=99
t=17358 A0 process critical=power(20%) energy=97
t=17394 A0 deposit critical=power(20%) energy=100
t=17403 A0 process critical=power(20%) energy=100
t=17445 A0 deposit critical=power(20%) energy=100
t=17456 A0 process critical=power(19%) energy=100
t=17488 A0 deposit critical=power(19%) energy=100
t=17503 A0 process critical=power(19%) energy=100
t=17542 A0 deposit critical=power(19%) energy=100
t=17608 A1 noop critical=power(18%) energy=92
t=17620 A1 process critical=power(18%) energy=94
t=17662 A1 deposit critical=power(18%) energy=100
t=17696 A1 process critical=power(20%) energy=100
t=17732 A1 deposit critical=power(19%) energy=100
t=17769 A1 process critical=power(20%) energy=100
t=17785 A0 gather critical=power(20%) energy=100
t=17808 A1 deposit critical=power(20%) energy=100
t=17825 A0 gather critical=power(20%) energy=100
t=17846 A1 process critical=power(20%) energy=100
t=17852 A0 gather critical=power(20%) energy=99
t=17869 A0 gather critical=power(20%) energy=99
t=17891 A1 deposit critical=power(20%) energy=100
