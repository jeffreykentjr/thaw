## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k16/s16_a1 controller=heuristic condition=heuristic_L1_k16 config=level1_1x arm=k16 K=16 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=29.45 cv=1.23 dispatches=611 log_steps=526 deposits(bin)=159
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8774 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=37 P=21 B=17 (OBS t=2012) I=100.0
t=3600 20% T=32 P=27 B=30 (OBS t=3500) I=100.0
t=5400 30% T=41 P=29 B=35 (OBS t=5501) I=100.0
t=7200 40% T=36 P=29 B=40 (OBS t=7021) I=100.0
t=9000 50% T=28 P=32 B=43 (OBS t=9003) I=100.0
t=10800 60% T=30 P=26 B=40 (OBS t=11000) I=100.0
t=12600 70% T=33 P=23 B=37 (OBS t=12501) I=100.0
t=14400 80% T=28 P=26 B=34 (OBS t=14502) I=100.0
t=16200 90% T=25 P=25 B=31 (OBS t=16018) I=100.0
t=18000 100% T=26 P=24 B=28 (OBS t=18005) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=548 biofilter first <= 25% (controller critical= readout)
t=991 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-820 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 152t in 3 spans
t=820-1657 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 90t in 2 spans
t=1657-2598 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 42t in 1 spans
t=2598-3426 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 157t in 4 spans
t=3426-4177 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 86t in 3 spans
t=4177-5227 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 144t in 4 spans
t=5227-6086 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 194t in 4 spans
t=6086-7162 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 170t in 4 spans
t=7162-8088 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 188t in 4 spans
t=8088-8978 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 183t in 4 spans
t=8978-9756 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 105t in 2 spans
t=9756-10602 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 152t in 4 spans
t=10602-11439 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 115t in 3 spans
t=11439-12284 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 150t in 4 spans
t=12284-13126 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 107t in 3 spans
t=13126-13911 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 93t in 3 spans
t=13911-14708 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 201t in 5 spans
t=14708-15389 A0.C18 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 108t in 2 spans
t=15389-16188 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 113t in 3 spans
t=16188-16960 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 140t in 4 spans
t=16960-17566 A0.C21 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 54t in 2 spans
t=17566-18000 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=22 gathers/trip={2: 2, 4: 20} zone_lanes={'T': 20, 'P': 52, 'B/T': 12} mean_cycle=817t idle=2744t (15.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 84, 'noop': 22, 'process': 80, 'deposit': 80}
t=31-739 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 142t in 3 spans
t=739-1810 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 186t in 5 spans
t=1810-2772 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 98t in 3 spans
t=2772-3616 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 147t in 3 spans
t=3616-4636 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 128t in 3 spans
t=4636-5370 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 154t in 4 spans
t=5370-6049 A1.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 113t in 2 spans
t=6049-7158 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 216t in 4 spans
t=7158-8042 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 170t in 4 spans
t=8042-8928 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 176t in 3 spans
t=8928-9660 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 77t in 2 spans
t=9660-10509 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 149t in 4 spans
t=10509-11409 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 151t in 3 spans
t=11409-12231 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 146t in 3 spans
t=12231-13100 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 163t in 4 spans
t=13100-13762 A1.C16 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 78t in 2 spans
t=13762-14623 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 188t in 3 spans
t=14623-15495 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 136t in 3 spans
t=15495-16252 A1.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 90t in 2 spans
t=16252-17100 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 164t in 4 spans
t=17100-17985 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 211t in 4 spans
t=17985-18000 A1.C22 Z0>? ?t | ABORTED no gather
t=0-18000 A1 SUMMARY cycles=22 gathers/trip={0: 1, 2: 2, 3: 1, 4: 18} zone_lanes={'T': 19, 'B/T': 16, 'P': 44} mean_cycle=817t idle=3083t (17.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 79, 'noop': 21, 'process': 79, 'deposit': 79}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17712-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17712 A1 process critical=power(23%) energy=100
t=17738 A0 gather critical=power(23%) energy=100
t=17756 A1 deposit critical=power(23%) energy=100
t=17790 A0 gather critical=power(24%) energy=100
t=17798 A1 process critical=power(24%) energy=100
t=17814 A0 gather critical=power(24%) energy=99
t=17837 A1 deposit critical=power(23%) energy=100
t=17856 A0 gather critical=power(24%) energy=99
t=17897 A1 process critical=power(24%) energy=100
t=17950 A1 deposit critical=power(23%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=51 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 15, 'deposit': 15} bin_action_starts=40 | per-agent A0:27 A1:24
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=46 {'gather': 14, 'noop': 4, 'process': 14, 'deposit': 14} bin_action_starts=36 | per-agent A0:26 A1:20
t=7200-9000 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=9000-10800 log_steps=57 {'gather': 20, 'noop': 5, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:28 A1:29
t=10800-12600 log_steps=56 {'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=45 | per-agent A0:29 A1:27
t=12600-14400 log_steps=53 {'noop': 6, 'process': 17, 'deposit': 16, 'gather': 14} bin_action_starts=40 | per-agent A0:28 A1:25
t=14400-16200 log_steps=56 {'process': 19, 'deposit': 19, 'gather': 14, 'noop': 4} bin_action_starts=42 | per-agent A0:27 A1:29
t=16200-18000 log_steps=51 {'deposit': 15, 'gather': 18, 'noop': 4, 'process': 14} bin_action_starts=42 | per-agent A0:24 A1:27
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:3 4000:1 5000:2 6000:1 8000:1 9000:1 11000:1 12000:1 13000:1 14000:5 15000:1 16000:7
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 21/163

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=11 A1 move_to critical=thermal(20%) energy=100
t=171 A0 gather critical=thermal(19%) energy=100
t=185 A1 gather critical=thermal(19%) energy=100
t=205 A0 gather critical=thermal(19%) energy=99
t=221 A1 gather critical=thermal(19%) energy=99
t=230 A0 gather critical=thermal(19%) energy=98
t=251 A1 gather critical=thermal(19%) energy=98
t=252 A0 gather critical=thermal(19%) energy=97
t=476 A1 noop critical=thermal(18%) energy=93
t=487 A1 process critical=thermal(18%) energy=95
t=510 A0 noop critical=thermal(18%) energy=92
t=514 A0 process critical=thermal(18%) energy=93
t=530 A1 deposit critical=thermal(18%) energy=100
t=548 A1 process critical=biofilter(19%) energy=100
t=579 A0 deposit critical=biofilter(19%) energy=100
t=593 A1 deposit critical=biofilter(19%) energy=100
t=611 A0 process critical=biofilter(19%) energy=100
t=618 A1 process critical=biofilter(19%) energy=100
t=655 A0 deposit critical=biofilter(19%) energy=100
t=668 A1 deposit critical=biofilter(19%) energy=100
t=692 A0 process critical=biofilter(19%) energy=100
t=740 A0 deposit critical=biofilter(19%) energy=100
t=756 A0 process critical=biofilter(19%) energy=100
t=792 A0 deposit critical=biofilter(19%) energy=100
t=991 A1 gather critical=power(17%) energy=100
t=1003 A0 gather critical=power(17%) energy=100
t=1012 A1 gather critical=power(17%) energy=99
t=1024 A0 gather critical=power(17%) energy=100
t=1049 A1 gather critical=power(17%) energy=99
t=1078 A0 gather critical=power(16%) energy=99
t=1090 A1 gather critical=power(16%) energy=98
t=1098 A0 gather critical=power(16%) energy=99
t=1381 A0 noop critical=power(14%) energy=93
t=1400 A0 process critical=power(14%) energy=95
t=1431 A0 deposit critical=power(14%) energy=99
t=1434 A0 process critical=power(17%) energy=100
t=1467 A0 deposit critical=power(16%) energy=100
t=1484 A1 noop critical=biofilter(17%) energy=92
t=1505 A0 process critical=biofilter(17%) energy=100
t=1522 A1 process critical=biofilter(17%) energy=98
t=1542 A0 deposit critical=biofilter(17%) energy=100
t=1558 A0 process critical=biofilter(17%) energy=100
t=1576 A1 deposit critical=biofilter(17%) energy=100
t=1600 A1 process critical=biofilter(17%) energy=100
t=1619 A0 deposit critical=biofilter(17%) energy=100
t=1639 A1 deposit critical=biofilter(17%) energy=100
t=1661 A1 process critical=biofilter(17%) energy=100
t=1711 A1 deposit critical=biofilter(17%) energy=100
t=1733 A1 process critical=biofilter(17%) energy=100
t=1781 A1 deposit critical=biofilter(17%) energy=100
t=1910 A0 gather critical=biofilter(17%) energy=100
t=1928 A0 gather critical=biofilter(17%) energy=99
t=1951 A0 gather critical=biofilter(17%) energy=99
t=1967 A0 gather critical=biofilter(17%) energy=98
t=2061 A1 gather critical=biofilter(16%) energy=100
t=2082 A1 gather critical=biofilter(16%) energy=99
t=2110 A1 gather critical=biofilter(16%) energy=99
t=2134 A1 gather critical=biofilter(16%) energy=98
t=2339 A0 noop critical=biofilter(16%) energy=91
t=2356 A0 process critical=biofilter(16%) energy=93
t=2394 A0 deposit critical=biofilter(16%) energy=98
t=2408 A0 process critical=power(18%) energy=100
t=2440 A0 deposit critical=power(17%) energy=100
t=2453 A0 process critical=power(17%) energy=100
t=2494 A0 deposit critical=power(17%) energy=100
t=2507 A1 noop critical=power(17%) energy=91
t=2525 A0 process critical=power(17%) energy=100
t=2550 A1 process critical=power(17%) energy=97
t=2575 A0 deposit critical=power(16%) energy=100
t=2588 A1 deposit critical=power(16%) energy=100
t=2594 A1 process critical=power(16%) energy=100
t=2630 A1 deposit critical=power(16%) energy=100
t=2649 A1 process critical=power(16%) energy=100
t=2700 A1 deposit critical=power(15%) energy=100
t=2709 A1 process critical=power(15%) energy=100
t=2751 A1 deposit critical=power(15%) energy=100
t=2769 A0 gather critical=power(15%) energy=100
t=2786 A0 gather critical=power(15%) energy=100
t=2814 A0 gather critical=power(15%) energy=99
t=2856 A0 gather critical=power(14%) energy=99
t=2953 A1 gather critical=power(13%) energy=100
t=2969 A1 gather critical=power(13%) energy=100
t=3002 A1 gather critical=power(13%) energy=99
t=3034 A1 gather critical=power(13%) energy=99
t=3112 A0 noop critical=power(12%) energy=92
t=3129 A0 process critical=power(12%) energy=95
t=3178 A0 deposit critical=power(12%) energy=100
t=3197 A0 process critical=power(14%) energy=100
t=3254 A0 deposit critical=power(14%) energy=100
t=3281 A0 process critical=power(17%) energy=100
t=3294 A1 noop critical=power(17%) energy=92
t=3312 A1 process critical=power(17%) energy=94
t=3324 A0 deposit critical=power(16%) energy=100
t=3344 A0 process critical=power(19%) energy=100
t=3360 A1 deposit critical=power(19%) energy=100
t=3368 A1 process critical=power(22%) energy=100
t=3389 A0 deposit critical=power(22%) energy=100
t=3439 A1 deposit critical=power(25%) energy=100
t=3464 A1 process critical=power(27%) energy=100
t=3500 A1 deposit critical=power(27%) energy=100
t=3511 A1 process critical=power(30%) energy=100
t=3573 A1 deposit critical=power(29%) energy=100
t=3605 A0 gather critical=biofilter(30%) energy=100
t=3630 A0 gather critical=biofilter(30%) energy=100
t=3657 A0 gather critical=biofilter(30%) energy=99
t=3674 A0 gather critical=biofilter(30%) energy=99
t=3866 A1 gather critical=biofilter(29%) energy=100
t=3883 A1 gather critical=biofilter(29%) energy=99
t=3907 A1 gather critical=biofilter(29%) energy=99
t=3922 A0 noop critical=biofilter(29%) energy=91
t=3939 A1 gather critical=biofilter(29%) energy=98
t=3953 A0 process critical=biofilter(29%) energy=95
t=3987 A0 deposit critical=power(29%) energy=100
t=3988 A0 process critical=biofilter(29%) energy=100
t=4037 A0 deposit critical=biofilter(29%) energy=100
t=4047 A0 process critical=biofilter(29%) energy=100
t=4080 A0 deposit critical=biofilter(29%) energy=100
t=4103 A0 process critical=biofilter(29%) energy=100
t=4144 A0 deposit critical=biofilter(29%) energy=100
t=4327 A1 noop critical=biofilter(29%) energy=91
t=4348 A1 process critical=biofilter(29%) energy=94
t=4399 A1 deposit critical=biofilter(28%) energy=100
t=4428 A1 process critical=thermal(28%) energy=100
t=4440 A0 gather critical=thermal(28%) energy=100
t=4460 A1 deposit critical=thermal(28%) energy=100
t=4477 A0 gather critical=thermal(28%) energy=99
t=4499 A1 process critical=thermal(28%) energy=100
t=4510 A0 gather critical=thermal(28%) energy=99
t=4534 A1 deposit critical=thermal(28%) energy=100
t=4547 A0 gather critical=thermal(28%) energy=98
t=4566 A1 process critical=thermal(28%) energy=100
t=4602 A1 deposit critical=thermal(28%) energy=100
t=4778 A1 gather critical=thermal(27%) energy=100
t=4796 A1 gather critical=thermal(27%) energy=99
t=4825 A1 gather critical=thermal(27%) energy=98
t=4849 A1 gather critical=thermal(27%) energy=97
t=4932 A0 noop critical=thermal(27%) energy=91
t=4943 A0 process critical=thermal(26%) energy=92
t=4991 A0 deposit critical=thermal(26%) energy=99
t=5010 A0 process critical=thermal(29%) energy=100
t=5045 A0 deposit critical=thermal(29%) energy=100
t=5061 A1 noop critical=thermal(32%) energy=90
t=5088 A0 process critical=thermal(32%) energy=100
t=5112 A1 process critical=thermal(32%) energy=98
t=5128 A0 deposit critical=thermal(32%) energy=100
t=5148 A0 process critical=power(32%) energy=100
t=5156 A1 deposit critical=power(32%) energy=100
t=5172 A1 process critical=power(32%) energy=100
t=5191 A0 deposit critical=power(31%) energy=100
t=5223 A1 deposit critical=power(31%) energy=100
t=5247 A1 process critical=power(31%) energy=100
t=5291 A1 deposit critical=power(31%) energy=100
t=5292 A1 process critical=power(31%) energy=100
t=5333 A1 deposit critical=power(30%) energy=100
t=5401 A0 gather critical=power(30%) energy=100
t=5421 A0 gather critical=power(30%) energy=100
t=5444 A0 gather critical=power(29%) energy=99
t=5477 A0 gather critical=power(29%) energy=99
t=5563 A1 gather critical=power(29%) energy=100
t=5593 A1 gather critical=power(28%) energy=100
t=5728 A0 noop critical=power(27%) energy=90
t=5774 A0 process critical=power(27%) energy=97
t=5824 A0 deposit critical=power(26%) energy=100
t=5832 A1 noop critical=power(29%) energy=90
t=5843 A0 process critical=power(29%) energy=100
t=5856 A1 process critical=power(29%) energy=94
t=5881 A0 deposit critical=power(29%) energy=100
t=5897 A0 process critical=power(32%) energy=100
t=5912 A1 deposit critical=power(32%) energy=100
t=5936 A1 process critical=power(33%) energy=100
t=5961 A0 deposit critical=power(32%) energy=100
t=5976 A0 process critical=biofilter(34%) energy=100
t=6002 A1 deposit critical=biofilter(34%) energy=100
t=6042 A0 deposit critical=biofilter(34%) energy=100
t=6301 A1 gather critical=biofilter(33%) energy=100
t=6333 A1 gather critical=biofilter(33%) energy=99
t=6341 A0 gather critical=biofilter(33%) energy=100
t=6350 A1 gather critical=biofilter(33%) energy=99
t=6373 A0 gather critical=biofilter(33%) energy=99
t=6397 A1 gather critical=biofilter(33%) energy=98
t=6417 A0 gather critical=biofilter(33%) energy=99
t=6448 A0 gather critical=biofilter(33%) energy=98
t=6786 A1 noop critical=power(31%) energy=91
t=6802 A1 process critical=power(31%) energy=94
t=6841 A0 noop critical=power(30%) energy=92
t=6860 A1 deposit critical=power(30%) energy=100
t=6875 A0 process critical=power(30%) energy=97
t=6890 A1 process critical=power(30%) energy=100
t=6907 A0 deposit critical=power(30%) energy=100
t=6916 A0 process critical=power(30%) energy=100
t=6941 A1 deposit critical=power(30%) energy=100
t=6953 A1 process critical=power(29%) energy=100
t=6976 A0 deposit critical=power(29%) energy=100
t=6984 A0 process critical=power(29%) energy=100
t=7021 A1 deposit critical=power(29%) energy=100
t=7043 A0 deposit critical=power(29%) energy=100
t=7044 A1 process critical=power(29%) energy=100
t=7047 A0 process critical=power(29%) energy=100
t=7079 A1 deposit critical=power(28%) energy=100
t=7108 A0 deposit critical=power(28%) energy=100
t=7344 A1 gather critical=power(26%) energy=100
t=7374 A0 gather critical=power(26%) energy=100
t=7386 A1 gather critical=power(26%) energy=100
t=7404 A0 gather critical=power(26%) energy=100
t=7413 A1 gather critical=power(26%) energy=99
t=7437 A0 gather critical=power(26%) energy=99
t=7441 A1 gather critical=power(26%) energy=99
t=7459 A0 gather critical=power(25%) energy=99
t=7724 A1 noop critical=power(23%) energy=91
t=7732 A1 process critical=power(23%) energy=92
t=7743 A0 noop critical=power(23%) energy=91
t=7760 A0 process critical=power(23%) energy=93
t=7783 A1 deposit critical=power(23%) energy=99
t=7797 A1 process critical=power(26%) energy=100
t=7806 A0 deposit critical=power(26%) energy=100
t=7828 A0 process critical=power(26%) energy=100
t=7849 A1 deposit critical=power(26%) energy=100
t=7861 A1 process critical=power(27%) energy=100
t=7877 A0 deposit critical=power(27%) energy=100
t=7894 A0 process critical=power(28%) energy=100
t=7928 A1 deposit critical=power(28%) energy=100
t=7947 A0 deposit critical=power(28%) energy=100
t=7955 A1 process critical=power(29%) energy=100
t=7972 A0 process critical=power(29%) energy=100
t=7996 A1 deposit critical=power(29%) energy=100
t=8048 A0 deposit critical=power(30%) energy=100
t=8229 A1 gather critical=power(29%) energy=100
t=8249 A1 gather critical=power(29%) energy=100
t=8286 A0 gather critical=power(29%) energy=100
t=8310 A1 gather critical=power(29%) energy=99
t=8319 A0 gather critical=power(28%) energy=100
t=8336 A1 gather critical=power(28%) energy=99
t=8343 A0 gather critical=power(28%) energy=99
t=8382 A0 gather critical=power(28%) energy=99
t=8585 A1 noop critical=power(26%) energy=90
t=8600 A1 process critical=power(26%) energy=93
t=8638 A0 noop critical=power(26%) energy=91
t=8663 A1 deposit critical=power(26%) energy=100
t=8689 A0 process critical=power(28%) energy=99
t=8720 A1 process critical=power(27%) energy=100
t=8730 A0 deposit critical=power(27%) energy=100
t=8736 A0 process critical=power(28%) energy=100
t=8758 A1 deposit critical=power(28%) energy=100
t=8762 A1 process critical=power(29%) energy=100
t=8772 A0 deposit critical=power(29%) energy=100
t=8797 A0 process critical=thermal(29%) energy=100
t=8822 A1 deposit critical=thermal(29%) energy=100
t=8847 A1 process critical=thermal(29%) energy=100
t=8856 A0 deposit critical=thermal(29%) energy=100
t=8879 A0 process critical=thermal(29%) energy=100
t=8898 A1 deposit critical=thermal(29%) energy=100
t=8929 A0 deposit critical=thermal(29%) energy=100
t=9084 A1 gather critical=thermal(28%) energy=100
t=9107 A1 gather critical=thermal(28%) energy=99
t=9123 A0 noop critical=thermal(28%) energy=100
t=9139 A1 gather critical=thermal(28%) energy=98
t=9153 A0 gather critical=thermal(28%) energy=100
t=9162 A1 gather critical=thermal(28%) energy=97
t=9175 A0 gather critical=thermal(28%) energy=99
t=9216 A0 gather critical=thermal(27%) energy=98
t=9239 A0 gather critical=thermal(27%) energy=97
t=9402 A1 noop critical=thermal(27%) energy=90
t=9416 A1 process critical=thermal(27%) energy=92
t=9448 A1 deposit critical=thermal(27%) energy=97
t=9465 A0 noop critical=power(28%) energy=91
t=9497 A1 process critical=power(28%) energy=100
t=9517 A0 process critical=power(28%) energy=99
t=9536 A1 deposit critical=power(28%) energy=100
t=9540 A1 process critical=power(28%) energy=100
t=9551 A0 deposit critical=power(28%) energy=100
t=9561 A0 process critical=power(28%) energy=100
t=9571 A1 deposit critical=power(27%) energy=100
t=9584 A1 process critical=power(27%) energy=100
t=9596 A0 deposit critical=power(27%) energy=100
t=9607 A0 process critical=power(27%) energy=100
t=9627 A1 deposit critical=power(27%) energy=100
t=9661 A0 deposit critical=power(27%) energy=100
t=9690 A0 process critical=power(27%) energy=100
t=9733 A0 deposit critical=power(26%) energy=100
t=9847 A1 gather critical=power(25%) energy=100
t=9881 A1 gather critical=power(25%) energy=100
t=9921 A1 gather critical=power(25%) energy=99
t=9931 A0 gather critical=power(25%) energy=100
t=9938 A1 gather critical=power(25%) energy=99
t=9950 A0 gather critical=power(24%) energy=100
t=9994 A0 gather critical=power(24%) energy=99
t=10031 A0 gather critical=power(24%) energy=99
t=10203 A1 noop critical=power(22%) energy=90
t=10220 A1 process critical=power(22%) energy=93
t=10253 A1 deposit critical=power(22%) energy=97
t=10279 A1 process critical=power(25%) energy=100
t=10297 A0 noop critical=power(25%) energy=91
t=10310 A0 process critical=power(25%) energy=93
t=10325 A1 deposit critical=power(24%) energy=100
t=10357 A1 process critical=power(25%) energy=100
t=10374 A0 deposit critical=power(25%) energy=100
t=10384 A0 process critical=power(26%) energy=100
t=10401 A1 deposit critical=power(26%) energy=100
t=10419 A1 process critical=power(27%) energy=100
t=10432 A0 deposit critical=power(27%) energy=100
t=10463 A0 process critical=power(27%) energy=100
t=10475 A1 deposit critical=power(27%) energy=100
t=10507 A0 deposit critical=power(28%) energy=100
t=10526 A0 process critical=power(29%) energy=100
t=10558 A0 deposit critical=power(29%) energy=100
t=10687 A1 gather critical=power(29%) energy=100
t=10717 A1 gather critical=power(28%) energy=100
t=10748 A1 gather critical=power(28%) energy=99
t=10793 A0 gather critical=power(28%) energy=100
t=10810 A1 gather critical=power(28%) energy=99
t=10832 A0 gather critical=power(27%) energy=100
t=10871 A0 gather critical=power(27%) energy=99
t=10894 A0 gather critical=power(27%) energy=99
t=11093 A1 noop critical=power(25%) energy=93
t=11109 A1 process critical=power(25%) energy=95
t=11149 A0 noop critical=power(25%) energy=91
t=11161 A1 deposit critical=power(25%) energy=100
t=11182 A0 process critical=power(27%) energy=96
t=11187 A1 process critical=power(27%) energy=100
t=11234 A0 deposit critical=power(26%) energy=100
t=11238 A1 deposit critical=power(27%) energy=100
t=11253 A0 process critical=power(28%) energy=100
t=11270 A1 process critical=power(28%) energy=100
t=11288 A0 deposit critical=power(28%) energy=100
t=11324 A0 process critical=power(28%) energy=100
t=11339 A1 deposit critical=power(28%) energy=100
t=11350 A1 process critical=thermal(28%) energy=100
t=11359 A0 deposit critical=thermal(28%) energy=100
t=11374 A0 process critical=thermal(28%) energy=100
t=11384 A1 deposit critical=thermal(28%) energy=100
t=11411 A0 deposit critical=thermal(28%) energy=100
t=11554 A1 gather critical=thermal(28%) energy=100
t=11575 A1 gather critical=thermal(28%) energy=99
t=11590 A0 gather critical=thermal(28%) energy=100
t=11618 A1 gather critical=thermal(27%) energy=98
t=11639 A0 gather critical=thermal(27%) energy=99
t=11663 A1 gather critical=thermal(27%) energy=97
t=11699 A0 gather critical=thermal(27%) energy=98
t=11726 A0 gather critical=thermal(27%) energy=97
t=11910 A1 noop critical=thermal(26%) energy=91
t=11922 A1 process critical=thermal(26%) energy=93
t=11970 A0 noop critical=thermal(26%) energy=94
t=11993 A1 deposit critical=thermal(26%) energy=100
t=12003 A0 process critical=power(27%) energy=98
t=12027 A1 process critical=power(27%) energy=100
t=12049 A0 deposit critical=power(27%) energy=100
t=12072 A0 process critical=power(26%) energy=100
t=12085 A1 deposit critical=power(26%) energy=100
t=12091 A1 process critical=power(26%) energy=100
t=12116 A0 deposit critical=power(26%) energy=100
t=12126 A0 process critical=power(26%) energy=100
t=12139 A1 deposit critical=power(26%) energy=100
t=12158 A1 process critical=power(26%) energy=100
t=12169 A0 deposit critical=power(26%) energy=100
t=12186 A0 process critical=power(26%) energy=100
t=12192 A1 deposit critical=power(26%) energy=100
t=12244 A0 deposit critical=power(25%) energy=100
t=12404 A1 gather critical=power(24%) energy=100
t=12437 A1 gather critical=power(24%) energy=100
t=12454 A1 gather critical=power(23%) energy=99
t=12473 A0 gather critical=power(23%) energy=100
t=12501 A1 gather critical=power(23%) energy=99
t=12530 A0 gather critical=power(23%) energy=100
t=12579 A0 gather critical=power(22%) energy=99
t=12596 A0 gather critical=power(22%) energy=99
t=12794 A1 noop critical=power(21%) energy=92
t=12797 A1 process critical=power(21%) energy=92
t=12845 A0 noop critical=power(20%) energy=91
t=12859 A1 deposit critical=power(20%) energy=100
t=12878 A0 process critical=power(23%) energy=96
t=12882 A1 process critical=power(23%) energy=100
t=12916 A0 deposit critical=power(23%) energy=100
t=12924 A1 deposit critical=power(24%) energy=100
t=12933 A0 process critical=power(25%) energy=100
t=12961 A1 process critical=power(24%) energy=100
t=12989 A0 deposit critical=power(24%) energy=100
t=13012 A0 process critical=power(25%) energy=100
t=13013 A1 deposit critical=power(25%) energy=100
t=13022 A1 process critical=power(26%) energy=100
t=13047 A0 deposit critical=power(26%) energy=100
t=13058 A0 process critical=power(27%) energy=100
t=13079 A1 deposit critical=power(26%) energy=100
t=13093 A0 deposit critical=power(27%) energy=100
t=13278 A1 gather critical=power(27%) energy=100
t=13301 A0 gather critical=power(27%) energy=100
t=13315 A1 gather critical=power(27%) energy=100
t=13341 A0 gather critical=power(26%) energy=100
t=13370 A0 gather critical=power(26%) energy=99
t=13395 A0 gather critical=power(26%) energy=99
t=13585 A1 noop critical=power(24%) energy=91
t=13604 A1 process critical=power(24%) energy=94
t=13640 A0 noop critical=power(24%) energy=91
t=13643 A1 deposit critical=power(24%) energy=99
t=13656 A0 process critical=power(26%) energy=93
t=13671 A1 process critical=power(26%) energy=100
t=13696 A0 deposit critical=power(25%) energy=98
t=13708 A0 process critical=power(26%) energy=100
t=13732 A1 deposit critical=power(26%) energy=100
t=13752 A0 deposit critical=power(27%) energy=100
t=13770 A0 process critical=power(28%) energy=100
t=13809 A0 deposit critical=power(28%) energy=100
t=13835 A0 process critical=thermal(28%) energy=100
t=13875 A0 deposit critical=thermal(28%) energy=100
t=13947 A1 gather critical=thermal(28%) energy=100
t=13971 A1 gather critical=thermal(28%) energy=100
t=13992 A1 gather critical=thermal(28%) energy=99
t=14010 A1 gather critical=thermal(27%) energy=99
t=14053 A0 gather critical=thermal(27%) energy=100
t=14074 A0 gather critical=thermal(27%) energy=99
t=14109 A0 gather critical=thermal(27%) energy=98
t=14134 A0 gather critical=power(27%) energy=97
t=14273 A1 noop critical=power(26%) energy=93
t=14291 A1 process critical=power(26%) energy=96
t=14324 A1 deposit critical=power(25%) energy=100
t=14325 A1 process critical=thermal(26%) energy=100
t=14367 A0 noop critical=thermal(26%) energy=91
t=14381 A1 deposit critical=power(26%) energy=100
t=14397 A0 process critical=thermal(26%) energy=95
t=14420 A1 process critical=thermal(26%) energy=100
t=14446 A0 deposit critical=thermal(26%) energy=100
t=14474 A0 process critical=power(26%) energy=100
t=14502 A1 deposit critical=power(26%) energy=100
t=14524 A1 process critical=power(27%) energy=100
t=14537 A0 deposit critical=power(27%) energy=100
t=14556 A0 process critical=power(27%) energy=100
t=14572 A1 deposit critical=power(26%) energy=100
t=14628 A0 deposit critical=power(27%) energy=100
t=14629 A0 process critical=power(27%) energy=100
t=14668 A0 deposit critical=power(27%) energy=100
t=14806 A1 gather critical=power(26%) energy=100
t=14828 A1 gather critical=power(25%) energy=100
t=14869 A1 gather critical=power(25%) energy=99
t=14891 A0 gather critical=power(25%) energy=100
t=14920 A1 gather critical=power(25%) energy=99
t=14935 A0 gather critical=power(25%) energy=100
t=15175 A1 noop critical=power(23%) energy=90
t=15186 A0 noop critical=power(23%) energy=92
t=15195 A1 process critical=power(23%) energy=93
t=15201 A0 process critical=power(22%) energy=94
t=15238 A1 deposit critical=power(22%) energy=99
t=15258 A0 deposit critical=power(24%) energy=100
t=15290 A1 process critical=power(25%) energy=100
t=15301 A0 process critical=power(25%) energy=100
t=15321 A1 deposit critical=power(25%) energy=100
t=15344 A1 process critical=power(25%) energy=100
t=15345 A0 deposit critical=power(25%) energy=100
t=15387 A1 deposit critical=power(26%) energy=100
t=15416 A1 process critical=power(27%) energy=100
t=15447 A1 deposit critical=power(26%) energy=100
t=15564 A0 gather critical=power(27%) energy=100
t=15597 A0 gather critical=power(26%) energy=100
t=15632 A0 gather critical=power(26%) energy=99
t=15638 A1 gather critical=power(26%) energy=100
t=15657 A0 gather critical=power(26%) energy=99
t=15669 A1 gather critical=power(26%) energy=99
t=15702 A1 gather critical=power(25%) energy=98
t=15725 A1 gather critical=power(25%) energy=97
t=15900 A0 noop critical=power(24%) energy=90
t=15914 A0 process critical=power(24%) energy=92
t=15949 A0 deposit critical=power(23%) energy=97
t=15964 A1 noop critical=thermal(25%) energy=91
t=15984 A0 process critical=thermal(25%) energy=100
t=15996 A1 process critical=thermal(25%) energy=96
t=16018 A0 deposit critical=power(25%) energy=100
t=16035 A0 process critical=thermal(25%) energy=100
t=16063 A1 deposit critical=thermal(25%) energy=100
t=16084 A1 process critical=power(25%) energy=100
t=16095 A0 deposit critical=power(25%) energy=100
t=16108 A0 process critical=thermal(26%) energy=100
t=16126 A1 deposit critical=thermal(26%) energy=100
t=16136 A1 process critical=power(26%) energy=100
t=16148 A0 deposit critical=power(26%) energy=100
t=16169 A1 deposit critical=thermal(26%) energy=100
t=16180 A1 process critical=power(27%) energy=100
t=16225 A1 deposit critical=power(26%) energy=100
t=16335 A0 gather critical=power(25%) energy=100
t=16359 A0 gather critical=power(25%) energy=99
t=16386 A0 gather critical=power(25%) energy=98
t=16408 A0 gather critical=power(25%) energy=97
t=16431 A1 gather critical=power(25%) energy=100
t=16473 A1 gather critical=power(24%) energy=100
t=16506 A1 gather critical=power(24%) energy=99
t=16532 A1 gather critical=power(24%) energy=99
t=16656 A0 noop critical=power(23%) energy=91
t=16687 A0 process critical=power(23%) energy=96
t=16736 A0 deposit critical=power(22%) energy=100
t=16741 A0 process critical=power(22%) energy=100
t=16772 A0 deposit critical=power(22%) energy=100
t=16782 A1 noop critical=power(22%) energy=91
t=16800 A0 process critical=power(22%) energy=100
t=16809 A1 process critical=power(22%) energy=95
t=16833 A0 deposit critical=power(21%) energy=100
t=16860 A0 process critical=power(21%) energy=100
t=16866 A1 deposit critical=power(21%) energy=100
t=16890 A1 process critical=power(23%) energy=100
t=16915 A0 deposit critical=power(23%) energy=100
t=16951 A1 deposit critical=power(22%) energy=100
t=16968 A1 process critical=power(23%) energy=100
t=17018 A1 deposit critical=power(23%) energy=100
t=17036 A1 process critical=power(24%) energy=100
t=17076 A1 deposit critical=power(23%) energy=100
t=17135 A0 gather critical=power(24%) energy=100
t=17163 A0 gather critical=power(24%) energy=100
t=17276 A1 gather critical=power(23%) energy=100
t=17309 A1 gather critical=power(23%) energy=100
t=17344 A1 gather critical=power(22%) energy=99
t=17362 A1 gather critical=power(22%) energy=99
t=17411 A0 noop critical=power(22%) energy=92
t=17439 A0 process critical=power(22%) energy=96
t=17472 A0 deposit critical=power(21%) energy=100
t=17495 A0 process critical=power(23%) energy=100
t=17526 A0 deposit critical=power(23%) energy=100
t=17625 A1 noop critical=power(23%) energy=91
t=17634 A1 process critical=power(23%) energy=92
t=17678 A1 deposit critical=power(23%) energy=98
t=17712 A1 process critical=power(23%) energy=100
t=17738 A0 gather critical=power(23%) energy=100
t=17756 A1 deposit critical=power(23%) energy=100
t=17790 A0 gather critical=power(24%) energy=100
t=17798 A1 process critical=power(24%) energy=100
t=17814 A0 gather critical=power(24%) energy=99
t=17837 A1 deposit critical=power(23%) energy=100
t=17856 A0 gather critical=power(24%) energy=99
t=17897 A1 process critical=power(24%) energy=100
t=17950 A1 deposit critical=power(23%) energy=100
