## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k16/s16_a1 controller=heuristic condition=heuristic_E133B50_k16 config=econ_m133_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=29.52 cv=1.40 dispatches=610 log_steps=527 deposits(bin)=159
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8822 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=47 P=9 B=15 (OBS t=2012) I=100.0
t=3600 20% T=39 P=20 B=16 (OBS t=3500) I=100.0
t=5400 30% T=29 P=28 B=31 (OBS t=5501) I=100.0
t=7200 40% T=22 P=29 B=36 (OBS t=7021) I=100.0
t=9000 50% T=27 P=23 B=31 (OBS t=9003) I=100.0
t=10800 60% T=21 P=21 B=27 (OBS t=11000) I=100.0
t=12600 70% T=18 P=17 B=23 (OBS t=12501) I=100.0
t=14400 80% T=16 P=15 B=19 (OBS t=14502) I=100.0
t=16200 90% T=18 P=12 B=15 (OBS t=16018) I=100.0
t=18000 100% T=13 P=11 B=11 (OBS t=18005) I=100.0
t=1505 power first <= 25% (controller critical= readout)
t=3368 biofilter first <= 25% (controller critical= readout)
t=17059 thermal first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-820 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 152t in 3 spans
t=820-1813 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 123t in 3 spans
t=1813-2630 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 129t in 3 spans
t=2630-3736 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 207t in 5 spans
t=3736-4622 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 207t in 5 spans
t=4622-5694 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 170t in 4 spans
t=5694-6650 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 229t in 5 spans
t=6650-7461 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 160t in 3 spans
t=7461-8269 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 108t in 2 spans
t=8269-8778 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 90t in 2 spans
t=8778-9560 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 126t in 3 spans
t=9560-10394 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 103t in 3 spans
t=10394-11258 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 89t in 2 spans
t=11258-12092 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 212t in 4 spans
t=12092-12910 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 120t in 3 spans
t=12910-13772 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 141t in 4 spans
t=13772-14708 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 243t in 5 spans
t=14708-15515 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 152t in 3 spans
t=15515-16268 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16268-17120 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 198t in 5 spans
t=17120-17998 A0.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 233t in 4 spans
t=17998-18001 A0.C22 Z0>? ?t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=22 gathers/trip={0: 1, 1: 1, 4: 20} zone_lanes={'T': 29, 'B/T': 12, 'P': 40} mean_cycle=817t idle=3192t (17.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 81, 'noop': 22, 'process': 81, 'deposit': 81}
t=31-739 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 142t in 3 spans
t=739-1801 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 133t in 3 spans
t=1801-2608 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 134t in 4 spans
t=2608-3694 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 186t in 5 spans
t=3694-4586 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 230t in 5 spans
t=4586-5675 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 214t in 4 spans
t=5675-6616 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 194t in 4 spans
t=6616-7433 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 197t in 4 spans
t=7433-8227 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 117t in 3 spans
t=8227-9023 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 125t in 3 spans
t=9023-9846 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 99t in 3 spans
t=9846-10688 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 108t in 3 spans
t=10688-11144 A1.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 58t in 2 spans
t=11144-12047 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 197t in 4 spans
t=12047-12898 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 179t in 4 spans
t=12898-13752 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 145t in 3 spans
t=13752-14650 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 169t in 4 spans
t=14650-15467 A1.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 152t in 4 spans
t=15467-16038 A1.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=16038-16880 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 132t in 4 spans
t=16880-17677 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 97t in 3 spans
t=17677-18001 A1.C22 Z0>Z2 120t | gather x4 Z2(T)x4
t=0-18000 A1 SUMMARY cycles=22 gathers/trip={1: 1, 2: 1, 3: 1, 4: 19} zone_lanes={'T': 24, 'B/T': 12, 'P': 46} mean_cycle=817t idle=3008t (16.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 2, 'gather': 82, 'noop': 21, 'process': 78, 'deposit': 78}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17712-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17712 A0 process critical=biofilter(23%) energy=100
t=17756 A0 deposit critical=biofilter(22%) energy=100
t=17790 A0 process critical=biofilter(22%) energy=100
t=17837 A1 gather critical=biofilter(22%) energy=100
t=17856 A0 deposit critical=biofilter(22%) energy=100
t=17897 A1 gather critical=biofilter(22%) energy=99
t=17916 A0 process critical=biofilter(22%) energy=100
t=17924 A1 gather critical=biofilter(22%) energy=98
t=17950 A0 deposit critical=biofilter(21%) energy=100
t=17965 A1 gather critical=biofilter(21%) energy=97

## C. CONTROLLER TURN USE
t=0-1800 log_steps=51 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 15, 'deposit': 15} bin_action_starts=40 | per-agent A0:27 A1:24
t=1800-3600 log_steps=47 {'gather': 16, 'noop': 4, 'process': 14, 'deposit': 13} bin_action_starts=36 | per-agent A0:23 A1:24
t=3600-5400 log_steps=43 {'process': 11, 'deposit': 12, 'gather': 16, 'noop': 4} bin_action_starts=35 | per-agent A0:21 A1:22
t=5400-7200 log_steps=55 {'process': 18, 'deposit': 16, 'gather': 16, 'noop': 5} bin_action_starts=42 | per-agent A0:28 A1:27
t=7200-9000 log_steps=57 {'deposit': 20, 'process': 18, 'gather': 15, 'noop': 4} bin_action_starts=42 | per-agent A0:26 A1:31
t=9000-10800 log_steps=54 {'gather': 18, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:28 A1:26
t=10800-12600 log_steps=49 {'gather': 17, 'noop': 5, 'process': 14, 'deposit': 13} bin_action_starts=40 | per-agent A0:26 A1:23
t=12600-14400 log_steps=56 {'noop': 5, 'deposit': 17, 'process': 18, 'gather': 16} bin_action_starts=42 | per-agent A0:28 A1:28
t=14400-16200 log_steps=56 {'deposit': 19, 'process': 18, 'gather': 14, 'move_to': 1, 'noop': 4} bin_action_starts=41 | per-agent A0:30 A1:26
t=16200-18000 log_steps=59 {'deposit': 18, 'process': 17, 'gather': 20, 'noop': 4} bin_action_starts=46 | per-agent A0:29 A1:30
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 5000:1 6000:1 7000:1 8000:4 10000:2 11000:3 12000:1 14000:1 15000:1 16000:1 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 36/163

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=11 A1 move_to critical=thermal(40%) energy=100
t=171 A0 gather critical=thermal(38%) energy=100
t=185 A1 gather critical=thermal(38%) energy=100
t=205 A0 gather critical=thermal(38%) energy=99
t=221 A1 gather critical=thermal(38%) energy=99
t=230 A0 gather critical=thermal(38%) energy=98
t=251 A1 gather critical=thermal(37%) energy=98
t=252 A0 gather critical=thermal(37%) energy=97
t=476 A1 noop critical=thermal(35%) energy=93
t=487 A1 process critical=thermal(35%) energy=95
t=510 A0 noop critical=thermal(35%) energy=92
t=514 A0 process critical=thermal(35%) energy=93
t=530 A1 deposit critical=thermal(35%) energy=100
t=548 A1 process critical=biofilter(37%) energy=100
t=579 A0 deposit critical=biofilter(37%) energy=100
t=593 A1 deposit critical=biofilter(37%) energy=100
t=611 A0 process critical=biofilter(37%) energy=100
t=618 A1 process critical=biofilter(37%) energy=100
t=655 A0 deposit critical=biofilter(37%) energy=100
t=668 A1 deposit critical=biofilter(37%) energy=100
t=692 A0 process critical=biofilter(37%) energy=100
t=740 A0 deposit critical=biofilter(37%) energy=100
t=756 A0 process critical=biofilter(37%) energy=100
t=792 A0 deposit critical=biofilter(36%) energy=100
t=991 A1 gather critical=power(34%) energy=100
t=1012 A1 gather critical=power(33%) energy=99
t=1049 A1 gather critical=power(33%) energy=99
t=1078 A0 gather critical=power(32%) energy=100
t=1090 A1 gather critical=power(32%) energy=98
t=1098 A0 gather critical=power(32%) energy=99
t=1139 A0 gather critical=power(31%) energy=99
t=1158 A0 gather critical=power(31%) energy=98
t=1484 A1 noop critical=power(26%) energy=92
t=1505 A1 process critical=power(25%) energy=95
t=1529 A0 noop critical=power(25%) energy=90
t=1530 A0 process critical=power(25%) energy=90
t=1542 A1 deposit critical=power(25%) energy=100
t=1558 A1 process critical=power(24%) energy=100
t=1576 A0 deposit critical=power(24%) energy=97
t=1600 A0 process critical=power(24%) energy=100
t=1619 A1 deposit critical=power(23%) energy=100
t=1637 A1 process critical=power(23%) energy=100
t=1639 A0 deposit critical=power(23%) energy=100
t=1661 A0 process critical=power(23%) energy=100
t=1678 A1 deposit critical=power(22%) energy=100
t=1711 A1 process critical=power(22%) energy=100
t=1733 A0 deposit critical=power(22%) energy=100
t=1743 A0 process critical=power(21%) energy=100
t=1760 A1 deposit critical=power(21%) energy=100
t=1790 A0 deposit critical=power(21%) energy=100
t=1973 A1 gather critical=power(18%) energy=100
t=1989 A0 gather critical=power(17%) energy=100
t=1994 A1 gather critical=power(17%) energy=100
t=2012 A0 gather critical=power(17%) energy=100
t=2019 A1 gather critical=power(17%) energy=99
t=2035 A0 gather critical=power(17%) energy=99
t=2061 A1 gather critical=power(16%) energy=99
t=2082 A0 gather critical=power(16%) energy=99
t=2320 A1 noop critical=power(12%) energy=91
t=2334 A1 process critical=power(12%) energy=93
t=2339 A0 noop critical=power(12%) energy=91
t=2356 A0 process critical=power(11%) energy=93
t=2380 A1 deposit critical=power(11%) energy=99
t=2394 A1 process critical=power(17%) energy=100
t=2408 A0 deposit critical=power(17%) energy=100
t=2425 A0 process critical=power(22%) energy=100
t=2440 A1 deposit critical=power(22%) energy=100
t=2453 A1 process critical=power(28%) energy=100
t=2466 A0 deposit critical=power(28%) energy=100
t=2494 A0 process critical=biofilter(29%) energy=100
t=2507 A1 deposit critical=biofilter(28%) energy=100
t=2525 A1 process critical=biofilter(28%) energy=100
t=2550 A0 deposit critical=biofilter(28%) energy=100
t=2575 A0 process critical=biofilter(28%) energy=100
t=2578 A1 deposit critical=biofilter(28%) energy=100
t=2609 A0 deposit critical=biofilter(28%) energy=100
t=2872 A1 gather critical=biofilter(27%) energy=100
t=2892 A0 gather critical=biofilter(27%) energy=100
t=2907 A1 gather critical=biofilter(27%) energy=99
t=2927 A0 gather critical=biofilter(27%) energy=99
t=2953 A1 gather critical=biofilter(26%) energy=99
t=2969 A0 gather critical=biofilter(26%) energy=99
t=2981 A1 gather critical=biofilter(26%) energy=98
t=3002 A0 gather critical=biofilter(26%) energy=98
t=3368 A1 noop critical=biofilter(25%) energy=91
t=3389 A0 noop critical=biofilter(24%) energy=91
t=3406 A1 process critical=biofilter(24%) energy=96
t=3439 A0 process critical=biofilter(24%) energy=99
t=3464 A1 deposit critical=biofilter(24%) energy=100
t=3468 A1 process critical=biofilter(28%) energy=100
t=3491 A0 deposit critical=biofilter(28%) energy=100
t=3500 A0 process critical=biofilter(32%) energy=100
t=3511 A1 deposit critical=biofilter(32%) energy=100
t=3526 A1 process critical=biofilter(36%) energy=100
t=3532 A0 deposit critical=biofilter(36%) energy=100
t=3573 A0 process critical=power(39%) energy=100
t=3596 A1 deposit critical=power(39%) energy=100
t=3605 A1 process critical=power(39%) energy=100
t=3630 A0 deposit critical=power(38%) energy=100
t=3631 A0 process critical=power(38%) energy=100
t=3657 A1 deposit critical=power(38%) energy=100
t=3692 A0 deposit critical=power(37%) energy=100
t=3866 A1 gather critical=power(35%) energy=100
t=3883 A1 gather critical=power(34%) energy=100
t=3907 A0 gather critical=power(34%) energy=100
t=3922 A1 gather critical=power(34%) energy=99
t=3939 A0 gather critical=power(33%) energy=100
t=3953 A1 gather critical=power(33%) energy=99
t=3977 A0 gather critical=power(33%) energy=99
t=3999 A0 gather critical=power(32%) energy=99
t=4216 A1 noop critical=power(29%) energy=91
t=4251 A1 process critical=power(28%) energy=96
t=4275 A0 noop critical=power(28%) energy=92
t=4304 A0 process critical=power(27%) energy=96
t=4327 A1 deposit critical=power(27%) energy=100
t=4348 A1 process critical=power(33%) energy=100
t=4360 A0 deposit critical=power(32%) energy=100
t=4372 A0 process critical=power(38%) energy=100
t=4399 A1 deposit critical=power(38%) energy=100
t=4428 A1 process critical=power(43%) energy=100
t=4440 A0 deposit critical=power(43%) energy=100
t=4460 A0 process critical=power(49%) energy=100
t=4477 A1 deposit critical=power(49%) energy=100
t=4499 A1 process critical=biofilter(51%) energy=100
t=4510 A0 deposit critical=biofilter(51%) energy=100
t=4534 A0 process critical=biofilter(51%) energy=100
t=4547 A1 deposit critical=biofilter(51%) energy=100
t=4577 A0 deposit critical=biofilter(51%) energy=100
t=4849 A1 gather critical=biofilter(50%) energy=100
t=4867 A1 gather critical=biofilter(50%) energy=99
t=4887 A0 gather critical=biofilter(50%) energy=100
t=4897 A1 gather critical=biofilter(49%) energy=99
t=4916 A0 gather critical=biofilter(49%) energy=99
t=4932 A1 gather critical=biofilter(49%) energy=98
t=4943 A0 gather critical=biofilter(49%) energy=99
t=4991 A0 gather critical=biofilter(49%) energy=98
t=5310 A1 noop critical=biofilter(48%) energy=90
t=5321 A1 process critical=biofilter(48%) energy=92
t=5371 A0 noop critical=biofilter(47%) energy=92
t=5372 A1 deposit critical=biofilter(47%) energy=99
t=5401 A0 process critical=biofilter(51%) energy=96
t=5421 A1 process critical=biofilter(51%) energy=100
t=5436 A0 deposit critical=biofilter(51%) energy=100
t=5444 A0 process critical=biofilter(55%) energy=100
t=5477 A1 deposit critical=biofilter(55%) energy=100
t=5487 A0 deposit critical=power(56%) energy=100
t=5501 A1 process critical=power(56%) energy=100
t=5514 A0 process critical=power(56%) energy=100
t=5563 A1 deposit critical=power(55%) energy=100
t=5593 A0 deposit critical=power(54%) energy=100
t=5600 A1 process critical=power(54%) energy=100
t=5609 A0 process critical=power(54%) energy=100
t=5637 A1 deposit critical=power(54%) energy=100
t=5663 A0 deposit critical=power(53%) energy=100
t=5856 A1 gather critical=power(50%) energy=100
t=5881 A0 gather critical=power(50%) energy=100
t=5897 A1 gather critical=power(49%) energy=100
t=5912 A0 gather critical=power(49%) energy=100
t=5936 A1 gather critical=power(49%) energy=99
t=5961 A0 gather critical=power(48%) energy=99
t=5976 A1 gather critical=power(48%) energy=99
t=6002 A0 gather critical=power(48%) energy=99
t=6263 A1 noop critical=power(43%) energy=91
t=6281 A0 noop critical=power(43%) energy=92
t=6301 A1 process critical=power(43%) energy=97
t=6333 A0 process critical=power(42%) energy=100
t=6341 A1 deposit critical=power(42%) energy=100
t=6350 A1 process critical=power(48%) energy=100
t=6373 A0 deposit critical=power(47%) energy=100
t=6397 A0 process critical=thermal(50%) energy=100
t=6417 A1 deposit critical=thermal(50%) energy=100
t=6430 A1 process critical=thermal(50%) energy=100
t=6448 A0 deposit critical=thermal(50%) energy=100
t=6483 A0 process critical=thermal(49%) energy=100
t=6498 A1 deposit critical=thermal(49%) energy=100
t=6523 A1 process critical=thermal(49%) energy=100
t=6550 A0 deposit critical=thermal(48%) energy=100
t=6560 A0 process critical=thermal(48%) energy=100
t=6573 A1 deposit critical=thermal(48%) energy=100
t=6612 A0 deposit critical=thermal(48%) energy=100
t=6766 A1 gather critical=thermal(46%) energy=100
t=6786 A1 gather critical=thermal(46%) energy=99
t=6802 A0 noop critical=thermal(46%) energy=100
t=6824 A1 gather critical=thermal(46%) energy=98
t=6827 A0 gather critical=thermal(46%) energy=100
t=6841 A1 gather critical=thermal(46%) energy=97
t=6860 A0 gather critical=thermal(45%) energy=99
t=6890 A0 gather critical=thermal(45%) energy=98
t=6907 A0 gather critical=thermal(45%) energy=97
t=7079 A1 noop critical=thermal(43%) energy=92
t=7108 A1 process critical=thermal(43%) energy=96
t=7138 A0 noop critical=thermal(43%) energy=91
t=7142 A1 deposit critical=thermal(43%) energy=100
t=7154 A0 process critical=thermal(46%) energy=93
t=7155 A1 process critical=thermal(46%) energy=100
t=7202 A0 deposit critical=thermal(46%) energy=99
t=7221 A1 deposit critical=thermal(48%) energy=100
t=7250 A0 process critical=thermal(51%) energy=100
t=7258 A1 process critical=thermal(51%) energy=100
t=7286 A0 deposit critical=thermal(51%) energy=100
t=7310 A0 process critical=thermal(53%) energy=100
t=7325 A1 deposit critical=thermal(53%) energy=100
t=7344 A1 process critical=power(54%) energy=100
t=7374 A0 deposit critical=power(53%) energy=100
t=7386 A1 deposit critical=power(53%) energy=100
t=7404 A0 process critical=power(53%) energy=100
t=7437 A0 deposit critical=power(52%) energy=100
t=7605 A1 gather critical=power(49%) energy=100
t=7623 A1 gather critical=power(49%) energy=100
t=7633 A0 gather critical=power(49%) energy=100
t=7652 A1 gather critical=power(49%) energy=99
t=7663 A0 gather critical=power(48%) energy=100
t=7677 A1 gather critical=power(48%) energy=99
t=7689 A0 gather critical=power(48%) energy=99
t=7724 A0 gather critical=power(47%) energy=99
t=7928 A1 noop critical=power(44%) energy=91
t=7947 A1 process critical=power(44%) energy=94
t=7972 A0 noop critical=power(43%) energy=91
t=7977 A0 process critical=power(43%) energy=91
t=7996 A1 deposit critical=power(43%) energy=100
t=8022 A1 process critical=power(48%) energy=100
t=8048 A0 deposit critical=power(48%) energy=100
t=8068 A0 process critical=power(50%) energy=100
t=8080 A1 deposit critical=power(49%) energy=100
t=8095 A1 process critical=power(51%) energy=100
t=8105 A0 deposit critical=power(51%) energy=100
t=8120 A0 process critical=thermal(53%) energy=100
t=8141 A1 deposit critical=power(52%) energy=100
t=8154 A1 process critical=thermal(52%) energy=100
t=8162 A0 deposit critical=thermal(52%) energy=100
t=8172 A0 process critical=thermal(52%) energy=100
t=8194 A1 deposit critical=thermal(52%) energy=100
t=8229 A0 deposit critical=thermal(52%) energy=100
t=8382 A1 gather critical=thermal(50%) energy=100
t=8405 A1 gather critical=thermal(50%) energy=99
t=8425 A0 gather critical=thermal(50%) energy=100
t=8433 A1 gather critical=thermal(50%) energy=98
t=8475 A1 gather critical=thermal(49%) energy=97
t=8638 A0 noop critical=thermal(48%) energy=92
t=8663 A0 process critical=thermal(47%) energy=96
t=8720 A1 noop critical=thermal(47%) energy=95
t=8730 A0 deposit critical=thermal(47%) energy=100
t=8736 A1 process critical=thermal(49%) energy=97
t=8772 A1 deposit critical=thermal(48%) energy=100
t=8797 A1 process critical=power(50%) energy=100
t=8847 A1 deposit critical=power(49%) energy=100
t=8856 A1 process critical=power(49%) energy=100
t=8898 A1 deposit critical=power(48%) energy=100
t=8908 A1 process critical=power(48%) energy=100
t=8929 A0 gather critical=power(48%) energy=100
t=8958 A1 deposit critical=power(47%) energy=100
t=8970 A0 gather critical=power(47%) energy=99
t=9023 A0 gather critical=power(46%) energy=98
t=9047 A0 gather critical=power(46%) energy=97
t=9206 A1 gather critical=power(43%) energy=100
t=9239 A1 gather critical=power(42%) energy=100
t=9262 A0 noop critical=power(42%) energy=91
t=9278 A1 gather critical=power(42%) energy=99
t=9301 A0 process critical=power(41%) energy=97
t=9315 A1 gather critical=power(41%) energy=99
t=9369 A0 deposit critical=power(40%) energy=100
t=9384 A0 process critical=power(40%) energy=100
t=9416 A0 deposit critical=power(40%) energy=100
t=9433 A0 process critical=power(39%) energy=100
t=9465 A0 deposit critical=power(39%) energy=100
t=9497 A0 process critical=power(38%) energy=100
t=9536 A0 deposit critical=power(38%) energy=100
t=9571 A1 noop critical=power(37%) energy=90
t=9584 A1 process critical=power(37%) energy=92
t=9627 A1 deposit critical=power(36%) energy=98
t=9640 A1 process critical=power(42%) energy=100
t=9690 A1 deposit critical=power(41%) energy=100
t=9699 A1 process critical=power(43%) energy=100
t=9733 A0 gather critical=power(42%) energy=100
t=9736 A1 deposit critical=power(42%) energy=100
t=9752 A1 process critical=power(44%) energy=100
t=9765 A0 gather critical=power(44%) energy=100
t=9794 A1 deposit critical=power(43%) energy=100
t=9806 A0 gather critical=power(45%) energy=99
t=9847 A0 gather critical=power(45%) energy=99
t=10031 A1 gather critical=power(41%) energy=100
t=10066 A1 gather critical=power(41%) energy=100
t=10083 A1 gather critical=power(41%) energy=99
t=10117 A0 noop critical=power(40%) energy=92
t=10125 A1 gather critical=power(40%) energy=99
t=10148 A0 process critical=power(40%) energy=96
t=10191 A0 deposit critical=power(39%) energy=100
t=10203 A0 process critical=power(41%) energy=100
t=10235 A0 deposit critical=power(40%) energy=100
t=10244 A0 process critical=power(42%) energy=100
t=10279 A0 deposit critical=power(41%) energy=100
t=10297 A0 process critical=power(43%) energy=100
t=10357 A0 deposit critical=power(42%) energy=100
t=10401 A1 noop critical=power(43%) energy=92
t=10419 A1 process critical=power(43%) energy=94
t=10463 A1 deposit critical=power(42%) energy=100
t=10475 A1 process critical=power(44%) energy=100
t=10507 A1 deposit critical=power(44%) energy=100
t=10526 A1 process critical=power(45%) energy=100
t=10558 A1 deposit critical=power(45%) energy=100
t=10582 A1 process critical=thermal(46%) energy=100
t=10604 A0 gather critical=thermal(46%) energy=100
t=10621 A1 deposit critical=thermal(46%) energy=100
t=10638 A0 gather critical=thermal(46%) energy=100
t=10687 A0 gather critical=thermal(45%) energy=99
t=10717 A0 gather critical=thermal(45%) energy=99
t=10832 A1 gather critical=thermal(44%) energy=100
t=10985 A0 noop critical=power(42%) energy=92
t=11000 A0 process critical=power(42%) energy=94
t=11036 A1 noop critical=power(41%) energy=92
t=11051 A0 deposit critical=power(41%) energy=100
t=11066 A1 process critical=thermal(41%) energy=96
t=11093 A0 process critical=thermal(41%) energy=100
t=11109 A1 deposit critical=thermal(41%) energy=100
t=11137 A0 deposit critical=power(41%) energy=100
t=11149 A0 process critical=thermal(43%) energy=100
t=11182 A0 deposit critical=thermal(42%) energy=100
t=11187 A0 process critical=thermal(42%) energy=100
t=11234 A0 deposit critical=thermal(42%) energy=100
t=11324 A1 gather critical=thermal(41%) energy=100
t=11350 A1 gather critical=thermal(41%) energy=100
t=11374 A1 gather critical=thermal(40%) energy=99
t=11411 A1 gather critical=thermal(40%) energy=99
t=11419 A0 gather critical=thermal(40%) energy=100
t=11464 A0 gather critical=thermal(39%) energy=99
t=11487 A0 gather critical=thermal(39%) energy=98
t=11509 A0 gather critical=thermal(39%) energy=97
t=11699 A1 noop critical=thermal(37%) energy=95
t=11710 A1 process critical=thermal(37%) energy=97
t=11732 A0 noop critical=thermal(37%) energy=90
t=11740 A0 process critical=thermal(37%) energy=91
t=11752 A1 deposit critical=thermal(36%) energy=100
t=11774 A1 process critical=thermal(36%) energy=100
t=11784 A0 deposit critical=thermal(36%) energy=97
t=11816 A0 process critical=thermal(38%) energy=100
t=11837 A1 deposit critical=thermal(38%) energy=100
t=11856 A1 process critical=thermal(37%) energy=100
t=11889 A0 deposit critical=thermal(37%) energy=100
t=11910 A1 deposit critical=thermal(39%) energy=100
t=11922 A0 process critical=thermal(39%) energy=100
t=11938 A1 process critical=thermal(39%) energy=100
t=11970 A0 deposit critical=thermal(38%) energy=100
t=11993 A1 deposit critical=thermal(40%) energy=100
t=12003 A0 process critical=thermal(40%) energy=100
t=12049 A0 deposit critical=thermal(40%) energy=100
t=12192 A1 gather critical=power(40%) energy=100
t=12211 A1 gather critical=power(40%) energy=99
t=12244 A0 gather critical=power(39%) energy=100
t=12264 A1 gather critical=power(39%) energy=98
t=12278 A0 gather critical=power(39%) energy=99
t=12285 A1 gather critical=power(39%) energy=97
t=12315 A0 gather critical=power(38%) energy=98
t=12366 A0 gather critical=power(37%) energy=97
t=12557 A1 noop critical=power(34%) energy=93
t=12579 A1 process critical=power(34%) energy=97
t=12612 A0 noop critical=power(33%) energy=92
t=12639 A1 deposit critical=power(33%) energy=100
t=12643 A0 process critical=power(33%) energy=97
t=12658 A1 process critical=power(32%) energy=100
t=12687 A0 deposit critical=power(32%) energy=100
t=12708 A0 process critical=power(32%) energy=100
t=12711 A1 deposit critical=power(32%) energy=100
t=12722 A1 process critical=power(31%) energy=100
t=12745 A0 deposit critical=power(31%) energy=100
t=12761 A0 process critical=power(31%) energy=100
t=12794 A1 deposit critical=power(30%) energy=100
t=12797 A0 deposit critical=power(30%) energy=100
t=12812 A1 process critical=power(30%) energy=100
t=12845 A0 process critical=power(29%) energy=100
t=12859 A1 deposit critical=power(29%) energy=100
t=12882 A0 deposit critical=power(29%) energy=100
t=13079 A1 gather critical=power(26%) energy=100
t=13081 A0 gather critical=power(25%) energy=100
t=13106 A1 gather critical=power(25%) energy=100
t=13123 A0 gather critical=power(25%) energy=100
t=13146 A1 gather critical=power(24%) energy=99
t=13156 A0 gather critical=power(24%) energy=99
t=13168 A1 gather critical=power(24%) energy=99
t=13178 A0 gather critical=power(24%) energy=99
t=13442 A1 noop critical=power(20%) energy=93
t=13468 A0 noop critical=power(19%) energy=95
t=13479 A1 process critical=power(19%) energy=99
t=13491 A0 process critical=power(19%) energy=99
t=13517 A1 deposit critical=power(18%) energy=100
t=13525 A1 process critical=power(24%) energy=100
t=13551 A0 deposit critical=power(24%) energy=100
t=13566 A0 process critical=power(26%) energy=100
t=13585 A1 deposit critical=power(25%) energy=100
t=13604 A1 process critical=power(27%) energy=100
t=13619 A0 deposit critical=power(27%) energy=100
t=13629 A0 process critical=power(28%) energy=100
t=13640 A1 deposit critical=power(28%) energy=100
t=13643 A1 process critical=power(30%) energy=100
t=13671 A0 deposit critical=power(30%) energy=100
t=13696 A0 process critical=power(31%) energy=100
t=13708 A1 deposit critical=power(31%) energy=100
t=13742 A0 deposit critical=power(33%) energy=100
t=13947 A1 gather critical=power(31%) energy=100
t=13959 A0 gather critical=power(31%) energy=100
t=13971 A1 gather critical=power(31%) energy=100
t=13992 A0 gather critical=power(31%) energy=100
t=14007 A1 gather critical=power(30%) energy=99
t=14010 A0 gather critical=power(30%) energy=99
t=14029 A1 gather critical=power(30%) energy=99
t=14053 A0 gather critical=power(30%) energy=99
t=14324 A1 noop critical=power(25%) energy=94
t=14325 A0 noop critical=power(25%) energy=93
t=14341 A1 process critical=power(25%) energy=96
t=14367 A0 process critical=power(24%) energy=99
t=14381 A1 deposit critical=power(24%) energy=100
t=14397 A1 process critical=power(28%) energy=100
t=14420 A0 deposit critical=power(28%) energy=100
t=14446 A0 process critical=power(29%) energy=100
t=14474 A1 deposit critical=power(29%) energy=100
t=14502 A1 process critical=power(30%) energy=100
t=14524 A0 deposit critical=power(30%) energy=100
t=14537 A0 process critical=power(32%) energy=100
t=14556 A1 deposit critical=power(31%) energy=100
t=14572 A1 process critical=thermal(32%) energy=100
t=14603 A0 deposit critical=thermal(32%) energy=100
t=14628 A1 deposit critical=thermal(32%) energy=100
t=14629 A0 process critical=thermal(32%) energy=100
t=14668 A0 deposit critical=thermal(31%) energy=100
t=14806 A1 gather critical=thermal(30%) energy=100
t=14828 A1 gather critical=thermal(30%) energy=99
t=14869 A0 gather critical=thermal(29%) energy=100
t=14891 A1 gather critical=thermal(29%) energy=98
t=14920 A0 gather critical=thermal(29%) energy=99
t=14935 A1 gather critical=thermal(29%) energy=97
t=14949 A0 gather critical=thermal(29%) energy=98
t=14951 A1 move_to critical=thermal(29%) energy=97
t=14978 A0 gather critical=thermal(28%) energy=97
t=15157 A1 noop critical=thermal(26%) energy=92
t=15175 A1 process critical=thermal(26%) energy=95
t=15201 A0 noop critical=thermal(26%) energy=90
t=15216 A0 process critical=thermal(26%) energy=92
t=15238 A1 deposit critical=thermal(26%) energy=100
t=15258 A1 process critical=power(28%) energy=100
t=15290 A0 deposit critical=power(27%) energy=100
t=15301 A1 deposit critical=power(27%) energy=100
t=15308 A0 process critical=power(27%) energy=100
t=15321 A1 process critical=power(27%) energy=100
t=15344 A0 deposit critical=power(26%) energy=100
t=15345 A0 process critical=power(26%) energy=100
t=15369 A1 deposit critical=power(26%) energy=100
t=15387 A1 process critical=power(26%) energy=100
t=15416 A0 deposit critical=power(25%) energy=100
t=15432 A0 process critical=power(25%) energy=100
t=15441 A1 deposit critical=power(25%) energy=100
t=15475 A0 deposit critical=power(24%) energy=100
t=15638 A1 gather critical=power(22%) energy=100
t=15657 A1 gather critical=power(21%) energy=100
t=15702 A0 gather critical=power(20%) energy=100
t=15725 A0 gather critical=power(20%) energy=100
t=15764 A0 gather critical=power(19%) energy=99
t=15793 A0 gather critical=power(19%) energy=99
t=15900 A1 noop critical=power(17%) energy=91
t=15914 A1 process critical=power(17%) energy=93
t=15949 A1 deposit critical=power(16%) energy=98
t=15964 A1 process critical=power(22%) energy=100
t=15996 A1 deposit critical=power(22%) energy=100
t=16063 A0 noop critical=power(23%) energy=94
t=16084 A0 process critical=power(22%) energy=97
t=16126 A0 deposit critical=power(22%) energy=100
t=16136 A0 process critical=power(23%) energy=100
t=16168 A0 deposit critical=power(23%) energy=100
t=16169 A0 process critical=power(25%) energy=100
t=16200 A0 deposit critical=power(24%) energy=100
t=16201 A0 process critical=power(26%) energy=100
t=16225 A1 gather critical=power(26%) energy=100
t=16232 A0 deposit critical=power(26%) energy=100
t=16274 A1 gather critical=power(27%) energy=100
t=16302 A1 gather critical=power(27%) energy=99
t=16335 A1 gather critical=power(26%) energy=99
t=16455 A0 gather critical=power(24%) energy=100
t=16473 A0 gather critical=power(24%) energy=100
t=16506 A0 gather critical=power(23%) energy=99
t=16532 A0 gather critical=power(23%) energy=99
t=16584 A1 noop critical=power(22%) energy=90
t=16612 A1 process critical=power(22%) energy=94
t=16656 A1 deposit critical=power(21%) energy=100
t=16687 A1 process critical=power(22%) energy=100
t=16736 A1 deposit critical=power(22%) energy=100
t=16741 A1 process critical=power(23%) energy=100
t=16772 A1 deposit critical=power(23%) energy=100
t=16782 A0 noop critical=power(25%) energy=91
t=16800 A1 process critical=power(24%) energy=100
t=16809 A0 process critical=power(24%) energy=95
t=16833 A1 deposit critical=power(24%) energy=100
t=16866 A0 deposit critical=power(25%) energy=100
t=16890 A0 process critical=biofilter(26%) energy=100
t=16940 A0 deposit critical=biofilter(26%) energy=100
t=16951 A0 process critical=biofilter(26%) energy=100
t=16997 A0 deposit critical=biofilter(26%) energy=100
t=17018 A0 process critical=biofilter(26%) energy=100
t=17059 A1 gather critical=thermal(25%) energy=100
t=17076 A0 deposit critical=thermal(25%) energy=100
t=17080 A1 gather critical=thermal(25%) energy=100
t=17116 A1 gather critical=thermal(25%) energy=99
t=17135 A1 gather critical=thermal(25%) energy=99
t=17261 A0 gather critical=thermal(23%) energy=100
t=17309 A0 gather critical=thermal(23%) energy=99
t=17344 A0 gather critical=thermal(23%) energy=98
t=17362 A0 gather critical=thermal(22%) energy=97
t=17396 A1 noop critical=thermal(22%) energy=91
t=17439 A1 process critical=thermal(22%) energy=98
t=17472 A1 deposit critical=thermal(21%) energy=100
t=17495 A1 process critical=thermal(21%) energy=100
t=17526 A1 deposit critical=thermal(21%) energy=100
t=17546 A1 process critical=thermal(21%) energy=100
t=17580 A1 deposit critical=thermal(20%) energy=100
t=17599 A1 process critical=thermal(20%) energy=100
t=17618 A0 noop critical=thermal(20%) energy=92
t=17625 A0 process critical=thermal(20%) energy=93
t=17634 A1 deposit critical=thermal(20%) energy=100
t=17678 A0 deposit critical=thermal(19%) energy=100
t=17712 A0 process critical=biofilter(23%) energy=100
t=17756 A0 deposit critical=biofilter(22%) energy=100
t=17790 A0 process critical=biofilter(22%) energy=100
t=17837 A1 gather critical=biofilter(22%) energy=100
t=17856 A0 deposit critical=biofilter(22%) energy=100
t=17897 A1 gather critical=biofilter(22%) energy=99
t=17916 A0 process critical=biofilter(22%) energy=100
t=17924 A1 gather critical=biofilter(22%) energy=98
t=17950 A0 deposit critical=biofilter(21%) energy=100
t=17965 A1 gather critical=biofilter(21%) energy=97
