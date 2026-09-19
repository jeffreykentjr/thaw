## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k8/s16_a1 controller=heuristic condition=heuristic_E133B50_k8 config=econ_m133_b50_1x arm=k8 K=8 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.87 cv=1.91 dispatches=694 log_steps=595 deposits(bin)=180
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9610 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2004) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3500) I=100.0
t=5400 30% T=39 P=28 B=39 (OBS t=5500) I=100.0
t=7200 40% T=32 P=35 B=36 (OBS t=7000) I=100.0
t=9000 50% T=31 P=28 B=31 (OBS t=9001) I=100.0
t=10800 60% T=48 P=25 B=27 (OBS t=11005) I=100.0
t=12600 70% T=40 P=21 B=38 (OBS t=12502) I=100.0
t=14400 80% T=30 P=30 B=34 (OBS t=14507) I=100.0
t=16200 90% T=34 P=27 B=30 (OBS t=16001) I=100.0
t=18000 100% T=36 P=21 B=34 (OBS t=18007) I=100.0
t=1504 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-648 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=648-1552 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1552-2257 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2257-3168 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 32t in 1 spans
t=3168-3862 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3862-4788 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=4788-5432 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5432-6113 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6113-6817 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=6817-7467 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7467-7963 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7963-8509 A0.C12 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=8509-9153 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9153-9879 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9879-10796 A0.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 35t in 1 spans
t=10796-11489 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11489-12409 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=12409-13098 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13098-13845 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 75t in 3 spans
t=13845-14576 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14576-15006 A0.C21 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 33t in 1 spans
t=15006-15636 A0.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15636-16277 A0.C23 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=16277-17005 A0.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 25t in 1 spans
t=17005-17949 A0.C25 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=17949-18007 A0.C26 Z0>? ?t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=26 gathers/trip={0: 1, 1: 2, 2: 1, 3: 1, 4: 21} zone_lanes={'T': 21, 'B/T': 24, 'P': 46} mean_cycle=692t idle=253t (1.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 91, 'noop': 25, 'process': 91, 'deposit': 91}
t=26-673 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 29t in 1 spans
t=673-1571 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1571-2281 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=2281-3198 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=3198-3878 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3878-4799 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 30t in 1 spans
t=4799-5451 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 27t in 1 spans
t=5451-5974 A1.C8 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 53t in 1 spans
t=5974-6651 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6651-7299 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 28t in 1 spans
t=7299-7791 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7791-8491 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8491-9173 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9173-9904 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=9904-10820 A1.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 61t in 2 spans
t=10820-11473 A1.C16 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=11473-12392 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 25t in 1 spans
t=12392-13082 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 29t in 1 spans
t=13082-13828 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=13828-14542 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14542-15193 A1.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15193-15877 A1.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15877-16578 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16578-17522 A1.C24 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=17522-18007 A1.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-18000 A1 SUMMARY cycles=25 gathers/trip={1: 2, 3: 1, 4: 22} zone_lanes={'T': 16, 'B/T': 24, 'P': 53} mean_cycle=719t idle=390t (2.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 93, 'noop': 24, 'process': 89, 'deposit': 89}

## E. EVENT LOG
t=0 E.1 warn: 10 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18007 E.2 end of metrics log outcome=win
t=17746-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17746 A0 process critical=power(47%) energy=95
t=17752 A1 gather critical=power(47%) energy=99
t=17780 A0 deposit critical=power(46%) energy=100
t=17784 A1 gather critical=power(46%) energy=99
t=17792 A0 process critical=power(46%) energy=100
t=17829 A0 deposit critical=power(46%) energy=100
t=17833 A0 process critical=power(46%) energy=100
t=17872 A0 deposit critical=power(45%) energy=100
t=17882 A0 process critical=power(45%) energy=100
t=17916 A0 deposit critical=power(44%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=60 {'move_to': 2, 'gather': 22, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:30 A1:30
t=1800-3600 log_steps=54 {'gather': 18, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:27 A1:27
t=3600-5400 log_steps=68 {'noop': 6, 'process': 24, 'deposit': 22, 'gather': 16} bin_action_starts=48 | per-agent A0:34 A1:34
t=5400-7200 log_steps=59 {'deposit': 17, 'gather': 21, 'noop': 5, 'process': 16} bin_action_starts=49 | per-agent A0:31 A1:28
t=7200-9000 log_steps=53 {'deposit': 15, 'process': 15, 'noop': 7, 'gather': 16} bin_action_starts=43 | per-agent A0:27 A1:26
t=9000-10800 log_steps=65 {'process': 22, 'deposit': 23, 'gather': 16, 'noop': 4} bin_action_starts=47 | per-agent A0:32 A1:33
t=10800-12600 log_steps=52 {'gather': 18, 'noop': 4, 'process': 15, 'deposit': 15} bin_action_starts=42 | per-agent A0:27 A1:25
t=12600-14400 log_steps=63 {'gather': 21, 'noop': 6, 'process': 19, 'deposit': 17} bin_action_starts=50 | per-agent A0:31 A1:32
t=14400-16200 log_steps=66 {'deposit': 21, 'process': 20, 'gather': 20, 'noop': 5} bin_action_starts=52 | per-agent A0:31 A1:35
t=16200-18000 log_steps=55 {'deposit': 18, 'process': 17, 'noop': 4, 'gather': 16} bin_action_starts=42 | per-agent A0:29 A1:26
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:2 4000:2 6000:1 7000:1 9000:1 10000:3 11000:3 12000:1 14000:1 15000:1 16000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 28/184

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=6 A1 move_to critical=thermal(40%) energy=100
t=163 A0 gather critical=thermal(38%) energy=100
t=175 A1 gather critical=thermal(38%) energy=100
t=184 A0 gather critical=thermal(38%) energy=99
t=196 A1 gather critical=thermal(38%) energy=99
t=205 A0 gather critical=thermal(38%) energy=98
t=216 A1 gather critical=thermal(38%) energy=98
t=224 A0 gather critical=thermal(38%) energy=97
t=239 A1 gather critical=thermal(38%) energy=97
t=441 A0 noop critical=thermal(36%) energy=90
t=451 A1 noop critical=thermal(35%) energy=90
t=459 A0 process critical=thermal(35%) energy=93
t=467 A1 process critical=thermal(35%) energy=93
t=496 A0 deposit critical=thermal(35%) energy=98
t=502 A0 process critical=biofilter(38%) energy=99
t=507 A1 deposit critical=biofilter(38%) energy=98
t=513 A1 process critical=biofilter(38%) energy=99
t=540 A0 deposit critical=biofilter(38%) energy=100
t=546 A0 process critical=biofilter(37%) energy=100
t=550 A1 deposit critical=biofilter(37%) energy=100
t=552 A1 process critical=biofilter(37%) energy=100
t=580 A0 deposit critical=biofilter(37%) energy=100
t=589 A0 process critical=biofilter(37%) energy=100
t=603 A1 deposit critical=biofilter(37%) energy=100
t=611 A1 process critical=biofilter(37%) energy=100
t=621 A0 deposit critical=biofilter(37%) energy=100
t=647 A1 deposit critical=biofilter(37%) energy=100
t=899 A0 gather critical=power(35%) energy=100
t=917 A0 gather critical=power(35%) energy=99
t=924 A1 gather critical=power(35%) energy=100
t=939 A0 gather critical=power(35%) energy=99
t=950 A1 gather critical=power(34%) energy=99
t=959 A0 gather critical=power(34%) energy=98
t=968 A1 gather critical=power(34%) energy=99
t=987 A1 gather critical=power(34%) energy=98
t=1331 A0 noop critical=power(28%) energy=90
t=1340 A0 process critical=power(28%) energy=91
t=1370 A1 noop critical=power(28%) energy=91
t=1378 A0 deposit critical=power(27%) energy=97
t=1379 A1 process critical=power(27%) energy=93
t=1388 A0 process critical=power(27%) energy=98
t=1411 A1 deposit critical=power(27%) energy=97
t=1416 A1 process critical=power(27%) energy=98
t=1431 A0 deposit critical=power(27%) energy=100
t=1439 A0 process critical=power(26%) energy=100
t=1449 A1 deposit critical=power(26%) energy=100
t=1456 A1 process critical=power(26%) energy=100
t=1479 A0 deposit critical=power(26%) energy=100
t=1487 A0 process critical=power(26%) energy=100
t=1493 A1 deposit critical=power(26%) energy=100
t=1504 A1 process critical=power(25%) energy=100
t=1520 A0 deposit critical=power(25%) energy=100
t=1541 A1 deposit critical=power(25%) energy=100
t=1735 A0 gather critical=power(22%) energy=100
t=1749 A1 gather critical=power(21%) energy=100
t=1754 A0 gather critical=power(21%) energy=100
t=1767 A1 gather critical=power(21%) energy=100
t=1770 A0 gather critical=power(21%) energy=99
t=1790 A1 gather critical=power(21%) energy=99
t=1801 A0 gather critical=power(20%) energy=99
t=1806 A1 gather critical=power(20%) energy=99
t=2045 A0 noop critical=power(16%) energy=90
t=2056 A0 process critical=power(16%) energy=92
t=2063 A1 noop critical=power(16%) energy=91
t=2076 A1 process critical=power(16%) energy=93
t=2092 A0 deposit critical=power(16%) energy=97
t=2097 A0 process critical=power(22%) energy=97
t=2110 A1 deposit critical=power(21%) energy=97
t=2115 A1 process critical=power(27%) energy=98
t=2133 A0 deposit critical=power(27%) energy=100
t=2135 A0 process critical=biofilter(30%) energy=100
t=2160 A1 deposit critical=biofilter(30%) energy=100
t=2171 A1 process critical=biofilter(30%) energy=100
t=2181 A0 deposit critical=biofilter(30%) energy=100
t=2187 A0 process critical=biofilter(30%) energy=100
t=2206 A1 deposit critical=biofilter(30%) energy=100
t=2221 A1 process critical=biofilter(30%) energy=100
t=2227 A0 deposit critical=biofilter(30%) energy=100
t=2256 A1 deposit critical=biofilter(30%) energy=100
t=2513 A0 gather critical=biofilter(28%) energy=100
t=2530 A0 gather critical=biofilter(28%) energy=99
t=2538 A1 gather critical=biofilter(28%) energy=100
t=2551 A0 gather critical=biofilter(28%) energy=99
t=2563 A1 gather critical=biofilter(28%) energy=99
t=2571 A0 gather critical=biofilter(28%) energy=98
t=2581 A1 gather critical=biofilter(28%) energy=99
t=2602 A1 gather critical=biofilter(28%) energy=98
t=2947 A0 noop critical=biofilter(26%) energy=91
t=2955 A0 process critical=biofilter(26%) energy=92
t=2975 A1 noop critical=biofilter(26%) energy=92
t=2988 A1 process critical=biofilter(26%) energy=93
t=2996 A0 deposit critical=biofilter(26%) energy=98
t=3009 A0 process critical=biofilter(30%) energy=100
t=3023 A1 deposit critical=biofilter(30%) energy=98
t=3029 A1 process critical=biofilter(34%) energy=99
t=3041 A0 deposit critical=biofilter(34%) energy=100
t=3045 A0 process critical=biofilter(38%) energy=100
t=3068 A1 deposit critical=biofilter(38%) energy=100
t=3085 A1 process critical=biofilter(42%) energy=100
t=3094 A0 deposit critical=biofilter(42%) energy=100
t=3107 A0 process critical=biofilter(46%) energy=100
t=3120 A1 deposit critical=biofilter(46%) energy=100
t=3133 A1 process critical=power(47%) energy=100
t=3139 A0 deposit critical=power(47%) energy=100
t=3174 A1 deposit critical=power(46%) energy=100
t=3343 A0 gather critical=power(43%) energy=100
t=3367 A0 gather critical=power(43%) energy=100
t=3376 A1 gather critical=power(43%) energy=100
t=3389 A0 gather critical=power(42%) energy=99
t=3399 A1 gather critical=power(42%) energy=100
t=3407 A0 gather critical=power(42%) energy=99
t=3418 A1 gather critical=power(42%) energy=99
t=3436 A1 gather critical=power(42%) energy=99
t=3653 A0 noop critical=power(38%) energy=90
t=3665 A0 process critical=power(38%) energy=92
t=3683 A1 noop critical=power(38%) energy=91
t=3698 A1 process critical=power(37%) energy=93
t=3704 A0 deposit critical=power(37%) energy=97
t=3713 A0 process critical=power(43%) energy=99
t=3729 A1 deposit critical=power(43%) energy=97
t=3731 A1 process critical=power(49%) energy=98
t=3758 A0 deposit critical=power(48%) energy=100
t=3766 A0 process critical=power(54%) energy=100
t=3773 A1 deposit critical=power(54%) energy=100
t=3782 A1 process critical=biofilter(55%) energy=100
t=3798 A0 deposit critical=biofilter(55%) energy=100
t=3804 A0 process critical=biofilter(54%) energy=100
t=3813 A1 deposit critical=biofilter(54%) energy=100
t=3822 A1 process critical=biofilter(54%) energy=100
t=3836 A0 deposit critical=biofilter(54%) energy=100
t=3855 A1 deposit critical=biofilter(54%) energy=100
t=4115 A0 gather critical=biofilter(53%) energy=100
t=4136 A1 gather critical=biofilter(53%) energy=100
t=4140 A0 gather critical=biofilter(53%) energy=99
t=4155 A1 gather critical=biofilter(53%) energy=99
t=4167 A0 gather critical=biofilter(53%) energy=99
t=4171 A1 gather critical=biofilter(53%) energy=99
t=4183 A0 gather critical=biofilter(53%) energy=98
t=4190 A1 gather critical=biofilter(53%) energy=98
t=4555 A0 noop critical=biofilter(51%) energy=91
t=4566 A1 noop critical=biofilter(51%) energy=92
t=4574 A0 process critical=biofilter(51%) energy=94
t=4582 A1 process critical=biofilter(51%) energy=94
t=4615 A0 deposit critical=biofilter(51%) energy=99
t=4620 A1 deposit critical=biofilter(55%) energy=99
t=4631 A0 process critical=biofilter(59%) energy=100
t=4642 A1 process critical=biofilter(59%) energy=100
t=4668 A0 deposit critical=biofilter(59%) energy=100
t=4675 A0 process critical=biofilter(62%) energy=100
t=4682 A1 deposit critical=biofilter(62%) energy=100
t=4694 A1 process critical=biofilter(66%) energy=100
t=4710 A0 deposit critical=biofilter(66%) energy=100
t=4717 A0 process critical=thermal(68%) energy=100
t=4725 A1 deposit critical=thermal(68%) energy=100
t=4733 A1 process critical=thermal(68%) energy=100
t=4758 A0 deposit critical=thermal(68%) energy=100
t=4777 A1 deposit critical=thermal(68%) energy=100
t=4933 A0 gather critical=power(65%) energy=100
t=4950 A1 gather critical=power(65%) energy=100
t=4955 A0 gather critical=power(65%) energy=99
t=4969 A1 gather critical=power(65%) energy=99
t=4974 A0 gather critical=power(64%) energy=98
t=4997 A1 gather critical=power(64%) energy=98
t=5005 A0 gather critical=power(64%) energy=97
t=5024 A1 gather critical=power(64%) energy=97
t=5222 A0 noop critical=power(60%) energy=90
t=5238 A1 noop critical=power(60%) energy=91
t=5244 A0 process critical=power(60%) energy=94
t=5251 A1 process critical=power(60%) energy=92
t=5276 A0 deposit critical=power(59%) energy=98
t=5285 A0 process critical=power(59%) energy=99
t=5297 A1 deposit critical=power(59%) energy=99
t=5308 A1 process critical=power(59%) energy=100
t=5316 A0 deposit critical=power(59%) energy=100
t=5324 A0 process critical=power(59%) energy=100
t=5339 A1 deposit critical=power(58%) energy=100
t=5349 A1 process critical=power(58%) energy=100
t=5357 A0 deposit critical=power(58%) energy=100
t=5365 A0 process critical=power(58%) energy=100
t=5381 A1 deposit critical=power(58%) energy=100
t=5387 A1 process critical=power(58%) energy=100
t=5403 A0 deposit critical=power(57%) energy=100
t=5423 A1 deposit critical=power(57%) energy=100
t=5608 A0 gather critical=power(54%) energy=100
t=5626 A1 gather critical=power(54%) energy=100
t=5628 A0 gather critical=power(54%) energy=100
t=5649 A0 gather critical=power(53%) energy=99
t=5671 A0 gather critical=power(53%) energy=99
t=5863 A1 noop critical=power(50%) energy=90
t=5871 A1 process critical=power(50%) energy=91
t=5916 A0 noop critical=power(49%) energy=90
t=5927 A1 deposit critical=power(49%) energy=99
t=5937 A0 process critical=power(55%) energy=93
t=5971 A0 deposit critical=power(54%) energy=98
t=5979 A0 process critical=power(60%) energy=99
t=6012 A0 deposit critical=power(59%) energy=100
t=6024 A0 process critical=power(65%) energy=100
t=6055 A0 deposit critical=power(65%) energy=100
t=6056 A0 process critical=power(67%) energy=100
t=6087 A0 deposit critical=power(66%) energy=100
t=6147 A1 gather critical=power(67%) energy=100
t=6166 A1 gather critical=power(67%) energy=100
t=6191 A1 gather critical=power(66%) energy=99
t=6210 A1 gather critical=power(66%) energy=99
t=6287 A0 gather critical=power(65%) energy=100
t=6306 A0 gather critical=power(65%) energy=100
t=6328 A0 gather critical=power(64%) energy=99
t=6352 A0 gather critical=power(64%) energy=99
t=6455 A1 noop critical=power(62%) energy=91
t=6468 A1 process critical=power(62%) energy=92
t=6505 A1 deposit critical=power(61%) energy=97
t=6516 A1 process critical=power(63%) energy=99
t=6550 A1 deposit critical=power(63%) energy=100
t=6551 A1 process critical=power(65%) energy=100
t=6585 A1 deposit critical=power(64%) energy=100
t=6590 A1 process critical=power(66%) energy=100
t=6596 A0 noop critical=power(66%) energy=90
t=6601 A0 process critical=power(66%) energy=91
t=6623 A1 deposit critical=power(65%) energy=100
t=6638 A0 deposit critical=thermal(67%) energy=96
t=6652 A0 process critical=thermal(67%) energy=98
t=6684 A0 deposit critical=thermal(67%) energy=100
t=6692 A0 process critical=thermal(66%) energy=100
t=6735 A0 deposit critical=thermal(66%) energy=100
t=6748 A0 process critical=thermal(66%) energy=100
t=6790 A0 deposit critical=thermal(65%) energy=100
t=6807 A1 gather critical=thermal(65%) energy=100
t=6824 A1 gather critical=thermal(65%) energy=99
t=6842 A1 gather critical=thermal(65%) energy=98
t=6862 A1 gather critical=thermal(65%) energy=97
t=6959 A0 gather critical=thermal(64%) energy=100
t=6987 A0 gather critical=thermal(64%) energy=99
t=7009 A0 gather critical=thermal(63%) energy=98
t=7026 A0 gather critical=thermal(63%) energy=97
t=7078 A1 noop critical=thermal(63%) energy=91
t=7085 A1 process critical=thermal(63%) energy=92
t=7124 A1 deposit critical=thermal(62%) energy=97
t=7136 A1 process critical=thermal(64%) energy=99
t=7173 A1 deposit critical=thermal(64%) energy=100
t=7174 A1 process critical=thermal(66%) energy=100
t=7210 A1 deposit critical=thermal(65%) energy=100
t=7221 A1 process critical=power(66%) energy=100
t=7248 A0 noop critical=power(65%) energy=91
t=7262 A0 process critical=power(65%) energy=93
t=7273 A1 deposit critical=power(65%) energy=100
t=7297 A0 deposit critical=power(64%) energy=98
t=7312 A0 process critical=power(64%) energy=100
t=7345 A0 deposit critical=power(64%) energy=100
t=7355 A0 process critical=power(63%) energy=100
t=7386 A0 deposit critical=power(63%) energy=100
t=7396 A0 process critical=power(63%) energy=100
t=7431 A0 deposit critical=power(62%) energy=100
t=7472 A1 gather critical=power(61%) energy=100
t=7643 A0 gather critical=power(59%) energy=100
t=7709 A1 noop critical=power(58%) energy=91
t=7724 A1 process critical=power(57%) energy=93
t=7764 A1 deposit critical=power(57%) energy=98
t=7877 A0 noop critical=power(61%) energy=90
t=7897 A0 process critical=power(60%) energy=93
t=7938 A0 deposit critical=power(60%) energy=99
t=7966 A1 gather critical=power(61%) energy=100
t=7991 A1 gather critical=power(61%) energy=100
t=8008 A1 gather critical=power(61%) energy=99
t=8025 A1 gather critical=power(60%) energy=99
t=8139 A0 gather critical=power(59%) energy=100
t=8156 A0 gather critical=power(58%) energy=100
t=8274 A1 noop critical=power(56%) energy=90
t=8280 A1 process critical=power(56%) energy=91
t=8320 A1 deposit critical=power(56%) energy=97
t=8330 A1 process critical=power(57%) energy=98
t=8367 A1 deposit critical=power(57%) energy=100
t=8381 A1 process critical=power(59%) energy=100
t=8393 A0 noop critical=power(58%) energy=90
t=8399 A0 process critical=power(58%) energy=91
t=8413 A1 deposit critical=power(58%) energy=100
t=8418 A1 process critical=power(60%) energy=100
t=8430 A0 deposit critical=power(60%) energy=95
t=8444 A0 process critical=power(62%) energy=97
t=8459 A1 deposit critical=power(61%) energy=100
t=8484 A0 deposit critical=power(63%) energy=100
t=8651 A0 gather critical=power(62%) energy=100
t=8667 A1 gather critical=power(62%) energy=100
t=8673 A0 gather critical=power(62%) energy=99
t=8684 A1 gather critical=power(62%) energy=100
t=8693 A0 gather critical=power(61%) energy=98
t=8710 A1 gather critical=power(61%) energy=99
t=8717 A0 gather critical=power(61%) energy=97
t=8731 A1 gather critical=power(61%) energy=99
t=8940 A0 noop critical=power(57%) energy=91
t=8961 A0 process critical=power(57%) energy=94
t=8974 A1 noop critical=power(57%) energy=90
t=8987 A1 process critical=power(57%) energy=92
t=8994 A0 deposit critical=power(56%) energy=99
t=9001 A0 process critical=power(56%) energy=100
t=9019 A1 deposit critical=power(56%) energy=96
t=9025 A1 process critical=power(58%) energy=97
t=9044 A0 deposit critical=power(58%) energy=100
t=9052 A0 process critical=power(58%) energy=100
t=9057 A1 deposit critical=power(57%) energy=100
t=9065 A1 process critical=power(59%) energy=100
t=9086 A0 deposit critical=power(59%) energy=100
t=9091 A0 process critical=power(59%) energy=100
t=9103 A1 deposit critical=power(59%) energy=100
t=9107 A1 process critical=power(61%) energy=100
t=9126 A0 deposit critical=power(60%) energy=100
t=9139 A1 deposit critical=power(60%) energy=100
t=9335 A0 gather critical=power(59%) energy=100
t=9346 A1 gather critical=power(59%) energy=100
t=9361 A0 gather critical=power(58%) energy=100
t=9368 A1 gather critical=power(58%) energy=100
t=9381 A0 gather critical=power(58%) energy=99
t=9393 A1 gather critical=power(58%) energy=99
t=9411 A0 gather critical=power(58%) energy=99
t=9421 A1 gather critical=power(57%) energy=99
t=9661 A0 noop critical=power(54%) energy=91
t=9672 A1 noop critical=power(53%) energy=92
t=9684 A0 process critical=power(53%) energy=95
t=9685 A1 process critical=power(53%) energy=93
t=9715 A0 deposit critical=power(53%) energy=99
t=9725 A1 deposit critical=power(57%) energy=99
t=9731 A0 process critical=power(58%) energy=100
t=9734 A1 process critical=power(58%) energy=100
t=9765 A0 deposit critical=power(58%) energy=100
t=9771 A1 deposit critical=biofilter(59%) energy=100
t=9781 A0 process critical=biofilter(59%) energy=100
t=9794 A1 process critical=biofilter(59%) energy=100
t=9815 A0 deposit critical=biofilter(59%) energy=100
t=9816 A0 process critical=biofilter(59%) energy=100
t=9835 A1 deposit critical=biofilter(59%) energy=100
t=9842 A1 process critical=biofilter(59%) energy=100
t=9847 A0 deposit critical=biofilter(59%) energy=100
t=9879 A1 deposit critical=biofilter(59%) energy=100
t=10135 A0 gather critical=thermal(56%) energy=100
t=10152 A0 gather critical=thermal(56%) energy=99
t=10157 A1 gather critical=thermal(56%) energy=100
t=10171 A0 gather critical=thermal(56%) energy=99
t=10174 A1 gather critical=thermal(56%) energy=99
t=10187 A0 gather critical=thermal(56%) energy=98
t=10200 A1 gather critical=thermal(55%) energy=99
t=10220 A1 gather critical=thermal(55%) energy=98
t=10574 A0 noop critical=thermal(52%) energy=91
t=10586 A0 process critical=thermal(52%) energy=93
t=10591 A1 noop critical=thermal(51%) energy=90
t=10602 A1 process critical=thermal(51%) energy=92
t=10623 A0 deposit critical=thermal(51%) energy=98
t=10631 A0 process critical=biofilter(55%) energy=99
t=10635 A1 deposit critical=biofilter(55%) energy=96
t=10640 A1 process critical=biofilter(55%) energy=97
t=10670 A0 deposit critical=biofilter(55%) energy=100
t=10686 A1 deposit critical=power(55%) energy=100
t=10696 A0 process critical=power(55%) energy=100
t=10705 A1 process critical=power(54%) energy=100
t=10732 A0 deposit critical=power(54%) energy=100
t=10736 A0 process critical=power(54%) energy=100
t=10738 A1 deposit critical=power(54%) energy=100
t=10744 A1 process critical=power(54%) energy=100
t=10772 A0 deposit critical=power(53%) energy=100
t=10789 A1 deposit critical=power(53%) energy=100
t=10972 A0 gather critical=power(50%) energy=100
t=10990 A0 gather critical=power(50%) energy=100
t=11005 A1 gather critical=power(50%) energy=100
t=11009 A0 gather critical=power(49%) energy=99
t=11028 A1 gather critical=power(49%) energy=100
t=11040 A0 gather critical=power(49%) energy=99
t=11053 A1 gather critical=power(49%) energy=99
t=11286 A0 noop critical=power(45%) energy=91
t=11290 A0 process critical=power(45%) energy=91
t=11296 A1 noop critical=power(45%) energy=91
t=11306 A1 process critical=power(45%) energy=92
t=11324 A0 deposit critical=power(44%) energy=96
t=11336 A0 process critical=power(50%) energy=97
t=11342 A1 deposit critical=power(50%) energy=97
t=11351 A1 process critical=biofilter(52%) energy=98
t=11373 A0 deposit critical=power(51%) energy=100
t=11383 A0 process critical=biofilter(52%) energy=100
t=11390 A1 deposit critical=biofilter(52%) energy=100
t=11401 A1 process critical=biofilter(52%) energy=100
t=11419 A0 deposit critical=biofilter(51%) energy=100
t=11427 A0 process critical=biofilter(51%) energy=100
t=11439 A1 deposit critical=biofilter(51%) energy=100
t=11462 A0 deposit critical=biofilter(51%) energy=100
t=11723 A1 gather critical=biofilter(50%) energy=100
t=11746 A1 gather critical=biofilter(50%) energy=99
t=11758 A0 gather critical=biofilter(50%) energy=100
t=11762 A1 gather critical=biofilter(50%) energy=99
t=11780 A0 gather critical=biofilter(50%) energy=99
t=11787 A1 gather critical=biofilter(50%) energy=98
t=11809 A0 gather critical=biofilter(50%) energy=99
t=11832 A0 gather critical=biofilter(50%) energy=98
t=12172 A1 noop critical=biofilter(48%) energy=91
t=12186 A1 process critical=biofilter(48%) energy=93
t=12210 A0 noop critical=power(48%) energy=91
t=12219 A0 process critical=power(48%) energy=92
t=12233 A1 deposit critical=power(47%) energy=100
t=12238 A1 process critical=power(47%) energy=100
t=12253 A0 deposit critical=power(47%) energy=97
t=12261 A0 process critical=power(47%) energy=98
t=12271 A1 deposit critical=power(47%) energy=100
t=12277 A1 process critical=power(47%) energy=100
t=12294 A0 deposit critical=power(46%) energy=100
t=12302 A0 process critical=power(46%) energy=100
t=12309 A1 deposit critical=power(46%) energy=100
t=12317 A1 process critical=power(46%) energy=100
t=12337 A0 deposit critical=power(46%) energy=100
t=12345 A0 process critical=power(46%) energy=100
t=12360 A1 deposit critical=power(45%) energy=100
t=12383 A0 deposit critical=power(45%) energy=100
t=12565 A1 gather critical=power(42%) energy=100
t=12583 A0 gather critical=power(42%) energy=100
t=12586 A1 gather critical=power(42%) energy=100
t=12604 A0 gather critical=power(41%) energy=100
t=12605 A1 gather critical=power(41%) energy=99
t=12622 A0 gather critical=power(41%) energy=99
t=12631 A1 gather critical=power(41%) energy=99
t=12639 A0 gather critical=power(41%) energy=99
t=12875 A1 noop critical=power(37%) energy=90
t=12876 A1 process critical=power(37%) energy=90
t=12893 A0 noop critical=power(37%) energy=91
t=12907 A0 process critical=power(36%) energy=93
t=12914 A1 deposit critical=power(36%) energy=95
t=12925 A1 process critical=power(42%) energy=97
t=12939 A0 deposit critical=power(42%) energy=98
t=12946 A0 process critical=power(44%) energy=99
t=12956 A1 deposit critical=power(44%) energy=100
t=12965 A1 process critical=power(45%) energy=100
t=12979 A0 deposit critical=power(45%) energy=100
t=12987 A0 process critical=power(47%) energy=100
t=13002 A1 deposit critical=power(47%) energy=100
t=13003 A1 process critical=power(49%) energy=100
t=13027 A0 deposit critical=power(48%) energy=100
t=13036 A0 process critical=power(50%) energy=100
t=13046 A1 deposit critical=power(50%) energy=100
t=13073 A0 deposit critical=power(52%) energy=100
t=13258 A1 gather critical=power(51%) energy=100
t=13273 A0 gather critical=power(50%) energy=100
t=13281 A1 gather critical=power(50%) energy=100
t=13303 A0 gather critical=power(50%) energy=100
t=13314 A1 gather critical=power(50%) energy=99
t=13328 A0 gather critical=power(49%) energy=99
t=13335 A1 gather critical=power(49%) energy=99
t=13349 A0 gather critical=power(49%) energy=99
t=13589 A1 noop critical=power(45%) energy=91
t=13597 A0 noop critical=power(45%) energy=91
t=13609 A1 process critical=power(45%) energy=94
t=13620 A0 process critical=power(45%) energy=94
t=13642 A1 deposit critical=power(44%) energy=98
t=13651 A1 process critical=power(48%) energy=99
t=13662 A0 deposit critical=power(48%) energy=100
t=13675 A0 process critical=power(50%) energy=100
t=13692 A1 deposit critical=power(49%) energy=100
t=13700 A1 process critical=power(51%) energy=100
t=13717 A0 deposit critical=power(51%) energy=100
t=13730 A0 process critical=power(53%) energy=100
t=13741 A1 deposit critical=power(53%) energy=100
t=13756 A1 process critical=power(54%) energy=100
t=13768 A0 deposit critical=power(54%) energy=100
t=13785 A0 process critical=power(56%) energy=100
t=13799 A1 deposit critical=power(56%) energy=100
t=13820 A0 deposit critical=power(57%) energy=100
t=14006 A1 gather critical=power(56%) energy=100
t=14023 A0 gather critical=power(56%) energy=100
t=14034 A1 gather critical=power(56%) energy=100
t=14048 A0 gather critical=power(56%) energy=100
t=14057 A1 gather critical=power(55%) energy=99
t=14076 A0 gather critical=power(55%) energy=99
t=14080 A1 gather critical=power(55%) energy=99
t=14099 A0 gather critical=power(55%) energy=99
t=14341 A1 noop critical=power(51%) energy=91
t=14349 A1 process critical=power(51%) energy=92
t=14363 A0 noop critical=power(50%) energy=92
t=14377 A0 process critical=power(50%) energy=94
t=14384 A1 deposit critical=power(50%) energy=96
t=14393 A1 process critical=power(54%) energy=98
t=14413 A0 deposit critical=power(54%) energy=99
t=14429 A0 process critical=power(55%) energy=100
t=14435 A1 deposit critical=power(55%) energy=100
t=14439 A1 process critical=power(57%) energy=100
t=14463 A0 deposit critical=power(57%) energy=100
t=14470 A0 process critical=power(59%) energy=100
t=14471 A1 deposit critical=power(59%) energy=100
t=14474 A1 process critical=power(61%) energy=100
t=14507 A0 deposit critical=power(60%) energy=100
t=14508 A1 deposit critical=thermal(60%) energy=100
t=14520 A0 process critical=thermal(60%) energy=100
t=14553 A0 deposit critical=thermal(60%) energy=100
t=14691 A1 gather critical=thermal(58%) energy=100
t=14711 A1 gather critical=thermal(58%) energy=99
t=14720 A0 gather critical=thermal(58%) energy=100
t=14733 A1 gather critical=thermal(58%) energy=98
t=14755 A1 gather critical=thermal(58%) energy=97
t=14919 A0 noop critical=thermal(56%) energy=91
t=14923 A0 process critical=thermal(56%) energy=92
t=14960 A0 deposit critical=thermal(56%) energy=97
t=14974 A1 noop critical=thermal(58%) energy=90
t=14997 A1 process critical=thermal(57%) energy=94
t=15028 A1 deposit critical=thermal(57%) energy=98
t=15037 A1 process critical=power(57%) energy=99
t=15071 A1 deposit critical=power(57%) energy=100
t=15078 A1 process critical=power(57%) energy=100
t=15113 A1 deposit critical=power(56%) energy=100
t=15122 A1 process critical=power(56%) energy=100
t=15151 A0 gather critical=power(56%) energy=100
t=15166 A1 deposit critical=power(55%) energy=100
t=15169 A0 gather critical=power(55%) energy=99
t=15192 A0 gather critical=power(55%) energy=98
t=15209 A0 gather critical=power(55%) energy=97
t=15367 A1 gather critical=power(52%) energy=100
t=15387 A1 gather critical=power(52%) energy=100
t=15406 A1 gather critical=power(51%) energy=99
t=15425 A1 gather critical=power(51%) energy=99
t=15430 A0 noop critical=power(51%) energy=91
t=15439 A0 process critical=power(51%) energy=92
t=15478 A0 deposit critical=power(50%) energy=97
t=15489 A0 process critical=power(50%) energy=99
t=15528 A0 deposit critical=power(49%) energy=100
t=15535 A0 process critical=power(49%) energy=100
t=15575 A0 deposit critical=power(49%) energy=100
t=15582 A0 process critical=power(48%) energy=100
t=15615 A0 deposit critical=power(48%) energy=100
t=15685 A1 noop critical=power(47%) energy=91
t=15691 A1 process critical=power(47%) energy=92
t=15725 A1 deposit critical=power(46%) energy=96
t=15730 A1 process critical=power(52%) energy=97
t=15768 A1 deposit critical=power(51%) energy=100
t=15772 A1 process critical=power(53%) energy=100
t=15803 A1 deposit critical=power(53%) energy=100
t=15811 A1 process critical=power(55%) energy=100
t=15817 A0 gather critical=power(55%) energy=100
t=15839 A0 gather critical=power(54%) energy=100
t=15848 A1 deposit critical=power(54%) energy=100
t=15864 A0 gather critical=power(56%) energy=99
t=16048 A1 gather critical=power(53%) energy=100
t=16073 A1 gather critical=power(52%) energy=100
t=16097 A1 gather critical=power(52%) energy=99
t=16105 A0 noop critical=power(52%) energy=90
t=16117 A0 process critical=power(52%) energy=92
t=16123 A1 gather critical=power(52%) energy=99
t=16158 A0 deposit critical=power(51%) energy=98
t=16166 A0 process critical=power(53%) energy=99
t=16201 A0 deposit critical=power(52%) energy=100
t=16210 A0 process critical=power(54%) energy=100
t=16250 A0 deposit critical=power(53%) energy=100
t=16375 A1 noop critical=power(53%) energy=90
t=16384 A1 process critical=power(53%) energy=91
t=16417 A1 deposit critical=power(53%) energy=96
t=16425 A1 process critical=power(55%) energy=97
t=16449 A0 gather critical=power(54%) energy=100
t=16458 A1 deposit critical=power(54%) energy=100
t=16465 A1 process critical=power(56%) energy=100
t=16473 A0 gather critical=power(56%) energy=100
t=16496 A0 gather critical=power(55%) energy=99
t=16505 A1 deposit critical=power(55%) energy=100
t=16512 A1 process critical=power(57%) energy=100
t=16522 A0 gather critical=power(57%) energy=99
t=16544 A1 deposit critical=power(57%) energy=100
t=16782 A0 noop critical=power(55%) energy=91
t=16789 A0 process critical=power(55%) energy=92
t=16826 A0 deposit critical=power(54%) energy=96
t=16829 A0 process critical=power(56%) energy=97
t=16839 A1 gather critical=power(56%) energy=100
t=16864 A1 gather critical=power(55%) energy=99
t=16874 A0 deposit critical=power(55%) energy=100
t=16880 A0 process critical=biofilter(56%) energy=100
t=16884 A1 gather critical=biofilter(56%) energy=99
t=16911 A0 deposit critical=biofilter(56%) energy=100
t=16921 A1 gather critical=biofilter(56%) energy=98
t=16935 A0 process critical=biofilter(56%) energy=100
t=16974 A0 deposit critical=biofilter(56%) energy=100
t=17258 A0 gather critical=biofilter(55%) energy=100
t=17278 A0 gather critical=biofilter(55%) energy=99
t=17298 A1 noop critical=power(54%) energy=91
t=17311 A0 gather critical=power(54%) energy=99
t=17320 A1 process critical=power(54%) energy=94
t=17335 A0 gather critical=power(54%) energy=98
t=17356 A1 deposit critical=power(53%) energy=99
t=17372 A1 process critical=power(53%) energy=100
t=17407 A1 deposit critical=power(53%) energy=100
t=17415 A1 process critical=power(52%) energy=100
t=17457 A1 deposit critical=power(52%) energy=100
t=17462 A1 process critical=power(52%) energy=100
t=17493 A1 deposit critical=power(51%) energy=100
t=17699 A1 gather critical=power(48%) energy=100
t=17722 A0 noop critical=power(47%) energy=92
t=17734 A1 gather critical=power(47%) energy=100
t=17746 A0 process critical=power(47%) energy=95
t=17752 A1 gather critical=power(47%) energy=99
t=17780 A0 deposit critical=power(46%) energy=100
t=17784 A1 gather critical=power(46%) energy=99
t=17792 A0 process critical=power(46%) energy=100
t=17829 A0 deposit critical=power(46%) energy=100
t=17833 A0 process critical=power(46%) energy=100
t=17872 A0 deposit critical=power(45%) energy=100
t=17882 A0 process critical=power(45%) energy=100
t=17916 A0 deposit critical=power(44%) energy=100
