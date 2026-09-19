## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k8/s16_a1 controller=heuristic condition=heuristic_L1_k8 config=level1_1x arm=k8 K=8 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.28 cv=1.86 dispatches=712 log_steps=613 deposits(bin)=186
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9911 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=50 P=9 B=17 (OBS t=2004) I=100.0
t=3600 20% T=45 P=21 B=30 (OBS t=3500) I=100.0
t=5400 30% T=37 P=41 B=43 (OBS t=5500) I=100.0
t=7200 40% T=42 P=38 B=40 (OBS t=7000) I=100.0
t=9000 50% T=37 P=34 B=47 (OBS t=9001) I=100.0
t=10800 60% T=39 P=35 B=44 (OBS t=11005) I=100.0
t=12600 70% T=42 P=34 B=41 (OBS t=12502) I=100.0
t=14400 80% T=42 P=37 B=38 (OBS t=14507) I=100.0
t=16200 90% T=41 P=36 B=35 (OBS t=16001) I=100.0
t=18000 100% T=43 P=36 B=40 (OBS t=18007) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=502 biofilter first <= 25% (controller critical= readout)
t=899 power first <= 25% (controller critical= readout)
t=2045 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-648 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=648-1552 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1552-2257 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2257-3168 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 32t in 1 spans
t=3168-3862 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3862-4788 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=4788-5489 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5489-6160 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 38t in 1 spans
t=6160-6827 A0.C9 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 55t in 2 spans
t=6827-7528 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7528-8419 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 25t in 1 spans
t=8419-9146 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=9146-9791 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9791-10428 A0.C14 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=10428-11108 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11108-11807 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 28t in 1 spans
t=11807-12452 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 27t in 1 spans
t=12452-13153 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 25t in 1 spans
t=13153-13875 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 25t in 1 spans
t=13875-14542 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 32t in 1 spans
t=14542-15040 A0.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15040-15711 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15711-16642 A0.C23 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=16642-17263 A0.C24 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=17263-17992 A0.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17992-18000 A0.C26 Z0>? ?t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=26 gathers/trip={0: 1, 1: 1, 3: 3, 4: 21} zone_lanes={'T': 20, 'B/T': 20, 'P': 54} mean_cycle=692t idle=340t (1.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 94, 'noop': 25, 'process': 94, 'deposit': 94}
t=26-673 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 29t in 1 spans
t=673-1571 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1571-2281 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=2281-3198 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=3198-3878 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3878-4799 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 30t in 1 spans
t=4799-5520 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5520-6171 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6171-6882 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=6882-7586 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7586-8543 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 31t in 1 spans
t=8543-9173 A1.C12 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=9173-9820 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9820-10560 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=10560-11140 A1.C15 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11140-11782 A1.C16 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 27t in 1 spans
t=11782-12434 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 25t in 1 spans
t=12434-13121 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 29t in 1 spans
t=13121-13871 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 59t in 2 spans
t=13871-14528 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 51t in 2 spans
t=14528-15224 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15224-16158 A1.C22 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 54t in 2 spans
t=16158-16859 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16859-17574 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17574-18000 A1.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-18000 A1 SUMMARY cycles=25 gathers/trip={2: 1, 3: 2, 4: 22} zone_lanes={'T': 20, 'B/T': 20, 'P': 56} mean_cycle=719t idle=448t (2.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 96, 'noop': 24, 'process': 92, 'deposit': 92}

## E. EVENT LOG
t=0 E.1 warn: 10 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17784-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17784 A0 process critical=power(34%) energy=94
t=17802 A1 gather critical=power(34%) energy=99
t=17818 A0 deposit critical=power(34%) energy=99
t=17829 A1 gather critical=power(34%) energy=99
t=17833 A0 process critical=power(34%) energy=100
t=17872 A0 deposit critical=power(34%) energy=100
t=17882 A0 process critical=power(35%) energy=100
t=17916 A0 deposit critical=power(35%) energy=100
t=17929 A0 process critical=power(36%) energy=100
t=17962 A0 deposit critical=power(35%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=60 {'move_to': 2, 'gather': 22, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:30 A1:30
t=1800-3600 log_steps=54 {'gather': 18, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:27 A1:27
t=3600-5400 log_steps=62 {'noop': 6, 'process': 21, 'deposit': 19, 'gather': 16} bin_action_starts=45 | per-agent A0:32 A1:30
t=5400-7200 log_steps=65 {'deposit': 20, 'process': 18, 'gather': 23, 'noop': 4} bin_action_starts=53 | per-agent A0:30 A1:35
t=7200-9000 log_steps=55 {'noop': 5, 'process': 18, 'deposit': 17, 'gather': 15} bin_action_starts=41 | per-agent A0:30 A1:25
t=9000-10800 log_steps=67 {'noop': 5, 'deposit': 21, 'process': 20, 'gather': 21} bin_action_starts=53 | per-agent A0:32 A1:35
t=10800-12600 log_steps=63 {'noop': 6, 'process': 21, 'deposit': 21, 'gather': 15} bin_action_starts=46 | per-agent A0:35 A1:28
t=12600-14400 log_steps=68 {'gather': 24, 'noop': 6, 'process': 20, 'deposit': 18} bin_action_starts=54 | per-agent A0:34 A1:34
t=14400-16200 log_steps=57 {'deposit': 19, 'process': 17, 'gather': 17, 'noop': 4} bin_action_starts=45 | per-agent A0:26 A1:31
t=16200-18000 log_steps=62 {'gather': 19, 'noop': 5, 'process': 19, 'deposit': 19} bin_action_starts=48 | per-agent A0:32 A1:30
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:2 4000:1 5000:4 7000:2 8000:1 9000:2 11000:1 12000:1 13000:1 14000:1 15000:5 16000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 16/190

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=6 A1 move_to critical=thermal(20%) energy=100
t=163 A0 gather critical=thermal(19%) energy=100
t=175 A1 gather critical=thermal(19%) energy=100
t=184 A0 gather critical=thermal(19%) energy=99
t=196 A1 gather critical=thermal(19%) energy=99
t=205 A0 gather critical=thermal(19%) energy=98
t=216 A1 gather critical=thermal(19%) energy=98
t=224 A0 gather critical=thermal(19%) energy=97
t=239 A1 gather critical=thermal(19%) energy=97
t=441 A0 noop critical=thermal(18%) energy=90
t=451 A1 noop critical=thermal(18%) energy=90
t=459 A0 process critical=thermal(18%) energy=93
t=467 A1 process critical=thermal(18%) energy=93
t=496 A0 deposit critical=thermal(18%) energy=98
t=502 A0 process critical=biofilter(19%) energy=99
t=507 A1 deposit critical=biofilter(19%) energy=98
t=513 A1 process critical=biofilter(19%) energy=99
t=540 A0 deposit critical=biofilter(19%) energy=100
t=546 A0 process critical=biofilter(19%) energy=100
t=550 A1 deposit critical=biofilter(19%) energy=100
t=552 A1 process critical=biofilter(19%) energy=100
t=580 A0 deposit critical=biofilter(19%) energy=100
t=589 A0 process critical=biofilter(19%) energy=100
t=603 A1 deposit critical=biofilter(19%) energy=100
t=611 A1 process critical=biofilter(19%) energy=100
t=621 A0 deposit critical=biofilter(19%) energy=100
t=647 A1 deposit critical=biofilter(19%) energy=100
t=899 A0 gather critical=power(18%) energy=100
t=917 A0 gather critical=power(18%) energy=99
t=924 A1 gather critical=power(18%) energy=100
t=939 A0 gather critical=power(17%) energy=99
t=950 A1 gather critical=power(17%) energy=99
t=959 A0 gather critical=power(17%) energy=98
t=968 A1 gather critical=power(17%) energy=99
t=987 A1 gather critical=power(17%) energy=98
t=1331 A0 noop critical=power(14%) energy=90
t=1340 A0 process critical=power(14%) energy=91
t=1370 A1 noop critical=power(14%) energy=91
t=1378 A0 deposit critical=power(14%) energy=97
t=1379 A1 process critical=power(14%) energy=93
t=1388 A0 process critical=power(14%) energy=98
t=1411 A1 deposit critical=power(14%) energy=97
t=1416 A1 process critical=power(14%) energy=98
t=1431 A0 deposit critical=power(14%) energy=100
t=1439 A0 process critical=power(13%) energy=100
t=1449 A1 deposit critical=power(13%) energy=100
t=1456 A1 process critical=power(13%) energy=100
t=1479 A0 deposit critical=power(13%) energy=100
t=1487 A0 process critical=power(13%) energy=100
t=1493 A1 deposit critical=power(13%) energy=100
t=1504 A1 process critical=power(13%) energy=100
t=1520 A0 deposit critical=power(13%) energy=100
t=1541 A1 deposit critical=power(13%) energy=100
t=1735 A0 gather critical=power(11%) energy=100
t=1749 A1 gather critical=power(11%) energy=100
t=1754 A0 gather critical=power(11%) energy=100
t=1767 A1 gather critical=power(11%) energy=100
t=1770 A0 gather critical=power(11%) energy=99
t=1790 A1 gather critical=power(11%) energy=99
t=1801 A0 gather critical=power(11%) energy=99
t=1806 A1 gather critical=power(11%) energy=99
t=2045 A0 noop critical=power(9%) energy=90
t=2056 A0 process critical=power(9%) energy=92
t=2063 A1 noop critical=power(9%) energy=91
t=2076 A1 process critical=power(8%) energy=93
t=2092 A0 deposit critical=power(8%) energy=97
t=2097 A0 process critical=power(11%) energy=97
t=2110 A1 deposit critical=power(11%) energy=97
t=2115 A1 process critical=power(14%) energy=98
t=2133 A0 deposit critical=power(14%) energy=100
t=2135 A0 process critical=biofilter(16%) energy=100
t=2160 A1 deposit critical=biofilter(16%) energy=100
t=2171 A1 process critical=biofilter(16%) energy=100
t=2181 A0 deposit critical=biofilter(16%) energy=100
t=2187 A0 process critical=biofilter(16%) energy=100
t=2206 A1 deposit critical=biofilter(16%) energy=100
t=2221 A1 process critical=biofilter(16%) energy=100
t=2227 A0 deposit critical=biofilter(16%) energy=100
t=2256 A1 deposit critical=biofilter(16%) energy=100
t=2513 A0 gather critical=biofilter(16%) energy=100
t=2530 A0 gather critical=biofilter(16%) energy=99
t=2538 A1 gather critical=biofilter(16%) energy=100
t=2551 A0 gather critical=biofilter(16%) energy=99
t=2563 A1 gather critical=biofilter(16%) energy=99
t=2571 A0 gather critical=biofilter(16%) energy=98
t=2581 A1 gather critical=biofilter(16%) energy=99
t=2602 A1 gather critical=biofilter(16%) energy=98
t=2947 A0 noop critical=biofilter(15%) energy=91
t=2955 A0 process critical=biofilter(15%) energy=92
t=2975 A1 noop critical=biofilter(15%) energy=92
t=2988 A1 process critical=biofilter(15%) energy=93
t=2996 A0 deposit critical=biofilter(15%) energy=98
t=3009 A0 process critical=biofilter(17%) energy=100
t=3023 A1 deposit critical=biofilter(17%) energy=98
t=3029 A1 process critical=biofilter(19%) energy=99
t=3041 A0 deposit critical=biofilter(19%) energy=100
t=3045 A0 process critical=biofilter(21%) energy=100
t=3068 A1 deposit critical=biofilter(21%) energy=100
t=3085 A1 process critical=biofilter(23%) energy=100
t=3094 A0 deposit critical=biofilter(23%) energy=100
t=3107 A0 process critical=power(24%) energy=100
t=3120 A1 deposit critical=power(24%) energy=100
t=3133 A1 process critical=power(24%) energy=100
t=3139 A0 deposit critical=power(24%) energy=100
t=3174 A1 deposit critical=power(24%) energy=100
t=3343 A0 gather critical=power(22%) energy=100
t=3367 A0 gather critical=power(22%) energy=100
t=3376 A1 gather critical=power(22%) energy=100
t=3389 A0 gather critical=power(22%) energy=99
t=3399 A1 gather critical=power(22%) energy=100
t=3407 A0 gather critical=power(22%) energy=99
t=3418 A1 gather critical=power(22%) energy=99
t=3436 A1 gather critical=power(22%) energy=99
t=3653 A0 noop critical=power(20%) energy=90
t=3665 A0 process critical=power(20%) energy=92
t=3683 A1 noop critical=power(20%) energy=91
t=3698 A1 process critical=power(19%) energy=93
t=3704 A0 deposit critical=power(19%) energy=97
t=3713 A0 process critical=power(22%) energy=99
t=3729 A1 deposit critical=power(22%) energy=97
t=3731 A1 process critical=power(25%) energy=98
t=3758 A0 deposit critical=power(25%) energy=100
t=3766 A0 process critical=power(28%) energy=100
t=3773 A1 deposit critical=power(28%) energy=100
t=3782 A1 process critical=biofilter(29%) energy=100
t=3798 A0 deposit critical=biofilter(29%) energy=100
t=3804 A0 process critical=biofilter(29%) energy=100
t=3813 A1 deposit critical=biofilter(29%) energy=100
t=3822 A1 process critical=biofilter(29%) energy=100
t=3836 A0 deposit critical=biofilter(29%) energy=100
t=3855 A1 deposit critical=biofilter(29%) energy=100
t=4115 A0 gather critical=biofilter(29%) energy=100
t=4136 A1 gather critical=biofilter(29%) energy=100
t=4140 A0 gather critical=biofilter(29%) energy=99
t=4155 A1 gather critical=biofilter(29%) energy=99
t=4167 A0 gather critical=biofilter(29%) energy=99
t=4171 A1 gather critical=biofilter(29%) energy=99
t=4183 A0 gather critical=biofilter(29%) energy=98
t=4190 A1 gather critical=biofilter(29%) energy=98
t=4555 A0 noop critical=biofilter(28%) energy=91
t=4566 A1 noop critical=biofilter(28%) energy=92
t=4574 A0 process critical=biofilter(28%) energy=94
t=4582 A1 process critical=biofilter(28%) energy=94
t=4615 A0 deposit critical=biofilter(28%) energy=99
t=4620 A1 deposit critical=biofilter(30%) energy=99
t=4631 A0 process critical=biofilter(32%) energy=100
t=4642 A1 process critical=biofilter(32%) energy=100
t=4668 A0 deposit critical=biofilter(32%) energy=100
t=4675 A0 process critical=biofilter(34%) energy=100
t=4682 A1 deposit critical=biofilter(34%) energy=100
t=4694 A1 process critical=power(35%) energy=100
t=4710 A0 deposit critical=power(35%) energy=100
t=4717 A0 process critical=power(35%) energy=100
t=4725 A1 deposit critical=power(35%) energy=100
t=4733 A1 process critical=power(35%) energy=100
t=4758 A0 deposit critical=power(35%) energy=100
t=4777 A1 deposit critical=power(35%) energy=100
t=4969 A0 gather critical=power(33%) energy=100
t=4974 A1 gather critical=power(33%) energy=100
t=4997 A0 gather critical=power(33%) energy=100
t=5005 A1 gather critical=power(33%) energy=100
t=5024 A0 gather critical=power(33%) energy=99
t=5026 A1 gather critical=power(33%) energy=99
t=5041 A0 gather critical=power(33%) energy=99
t=5050 A1 gather critical=power(33%) energy=99
t=5285 A0 noop critical=power(31%) energy=91
t=5297 A1 noop critical=power(31%) energy=91
t=5308 A0 process critical=power(31%) energy=94
t=5316 A1 process critical=power(30%) energy=94
t=5339 A0 deposit critical=power(30%) energy=98
t=5349 A0 process critical=power(33%) energy=99
t=5357 A1 deposit critical=power(33%) energy=99
t=5365 A1 process critical=power(36%) energy=100
t=5381 A0 deposit critical=power(36%) energy=100
t=5387 A0 process critical=power(37%) energy=100
t=5403 A1 deposit critical=power(37%) energy=100
t=5412 A1 process critical=thermal(38%) energy=100
t=5423 A0 deposit critical=power(38%) energy=100
t=5431 A0 process critical=thermal(38%) energy=100
t=5443 A1 deposit critical=thermal(38%) energy=100
t=5455 A1 process critical=thermal(38%) energy=100
t=5467 A0 deposit critical=thermal(37%) energy=100
t=5492 A1 deposit critical=thermal(37%) energy=100
t=5636 A0 gather critical=thermal(37%) energy=100
t=5653 A0 gather critical=thermal(37%) energy=99
t=5671 A1 gather critical=thermal(37%) energy=100
t=5678 A0 gather critical=thermal(37%) energy=98
t=5689 A1 gather critical=thermal(37%) energy=99
t=5696 A0 gather critical=thermal(37%) energy=97
t=5715 A1 gather critical=thermal(37%) energy=98
t=5742 A1 gather critical=thermal(36%) energy=97
t=5916 A0 noop critical=thermal(36%) energy=91
t=5927 A0 process critical=thermal(36%) energy=92
t=5965 A1 noop critical=thermal(36%) energy=91
t=5971 A0 deposit critical=thermal(36%) energy=98
t=5979 A1 process critical=power(37%) energy=93
t=5995 A0 process critical=power(37%) energy=100
t=6012 A1 deposit critical=power(37%) energy=98
t=6024 A1 process critical=power(37%) energy=99
t=6035 A0 deposit critical=power(37%) energy=100
t=6046 A0 process critical=power(37%) energy=100
t=6055 A1 deposit critical=power(37%) energy=100
t=6056 A1 process critical=power(37%) energy=100
t=6078 A0 deposit critical=power(36%) energy=100
t=6087 A0 process critical=power(36%) energy=100
t=6093 A1 deposit critical=power(36%) energy=100
t=6101 A1 process critical=power(36%) energy=100
t=6130 A0 deposit critical=power(36%) energy=100
t=6147 A1 deposit critical=power(36%) energy=100
t=6337 A0 gather critical=power(34%) energy=100
t=6343 A1 gather critical=power(34%) energy=100
t=6363 A0 gather critical=power(34%) energy=100
t=6365 A1 gather critical=power(34%) energy=100
t=6382 A0 gather critical=power(34%) energy=99
t=6390 A1 gather critical=power(34%) energy=99
t=6408 A1 gather critical=power(34%) energy=99
t=6631 A0 noop critical=power(32%) energy=90
t=6638 A0 process critical=power(32%) energy=91
t=6664 A1 noop critical=power(32%) energy=91
t=6671 A1 process critical=power(32%) energy=92
t=6684 A0 deposit critical=power(32%) energy=98
t=6692 A0 process critical=power(34%) energy=99
t=6705 A1 deposit critical=power(34%) energy=97
t=6712 A1 process critical=power(35%) energy=98
t=6735 A0 deposit critical=power(35%) energy=100
t=6748 A0 process critical=power(36%) energy=100
t=6754 A1 deposit critical=power(36%) energy=100
t=6760 A1 process critical=power(37%) energy=100
t=6790 A0 deposit critical=power(37%) energy=100
t=6797 A1 deposit critical=power(38%) energy=100
t=6817 A1 process critical=power(38%) energy=100
t=6850 A1 deposit critical=power(38%) energy=100
t=6999 A0 gather critical=power(38%) energy=100
t=7016 A0 gather critical=power(38%) energy=100
t=7038 A0 gather critical=power(38%) energy=99
t=7065 A1 gather critical=power(38%) energy=100
t=7078 A0 gather critical=power(37%) energy=99
t=7085 A1 gather critical=power(37%) energy=100
t=7103 A1 gather critical=power(37%) energy=99
t=7124 A1 gather critical=power(37%) energy=99
t=7324 A0 noop critical=power(35%) energy=91
t=7325 A0 process critical=power(35%) energy=91
t=7362 A0 deposit critical=power(35%) energy=96
t=7371 A0 process critical=power(37%) energy=97
t=7380 A1 noop critical=power(37%) energy=91
t=7386 A1 process critical=power(37%) energy=92
t=7403 A0 deposit critical=power(37%) energy=100
t=7415 A0 process critical=power(38%) energy=100
t=7419 A1 deposit critical=power(38%) energy=96
t=7426 A1 process critical=power(39%) energy=97
t=7447 A0 deposit critical=power(38%) energy=100
t=7458 A0 process critical=biofilter(39%) energy=100
t=7472 A1 deposit critical=biofilter(39%) energy=100
t=7480 A1 process critical=biofilter(39%) energy=100
t=7502 A0 deposit critical=biofilter(39%) energy=100
t=7516 A1 deposit critical=biofilter(39%) energy=100
t=7524 A1 process critical=biofilter(39%) energy=100
t=7558 A1 deposit critical=biofilter(39%) energy=100
t=7779 A0 gather critical=biofilter(39%) energy=100
t=7799 A0 gather critical=biofilter(39%) energy=99
t=7815 A0 gather critical=biofilter(39%) energy=99
t=7832 A0 gather critical=biofilter(38%) energy=98
t=7839 A1 gather critical=biofilter(38%) energy=100
t=7866 A1 gather critical=biofilter(38%) energy=99
t=7897 A1 gather critical=biofilter(38%) energy=99
t=7923 A1 gather critical=thermal(38%) energy=98
t=8198 A0 noop critical=thermal(37%) energy=90
t=8202 A0 process critical=thermal(37%) energy=91
t=8242 A0 deposit critical=thermal(37%) energy=96
t=8251 A0 process critical=power(37%) energy=97
t=8290 A0 deposit critical=power(37%) energy=100
t=8299 A1 noop critical=power(37%) energy=91
t=8306 A0 process critical=power(37%) energy=100
t=8320 A1 process critical=power(36%) energy=94
t=8342 A0 deposit critical=power(36%) energy=100
t=8357 A0 process critical=power(36%) energy=100
t=8367 A1 deposit critical=power(36%) energy=100
t=8381 A1 process critical=power(36%) energy=100
t=8393 A0 deposit critical=power(36%) energy=100
t=8413 A1 deposit critical=power(36%) energy=100
t=8418 A1 process critical=power(36%) energy=100
t=8459 A1 deposit critical=power(35%) energy=100
t=8471 A1 process critical=power(35%) energy=100
t=8513 A1 deposit critical=power(35%) energy=100
t=8594 A0 gather critical=power(34%) energy=100
t=8620 A0 gather critical=power(34%) energy=100
t=8643 A0 gather critical=power(34%) energy=99
t=8667 A0 gather critical=power(34%) energy=99
t=8717 A1 gather critical=power(33%) energy=100
t=8738 A1 gather critical=power(33%) energy=100
t=8759 A1 gather critical=power(33%) energy=99
t=8912 A0 noop critical=power(32%) energy=91
t=8920 A0 process critical=power(32%) energy=92
t=8961 A0 deposit critical=power(31%) energy=97
t=8970 A0 process critical=power(34%) energy=99
t=9001 A1 noop critical=power(34%) energy=91
t=9015 A0 deposit critical=power(34%) energy=100
t=9016 A1 process critical=power(35%) energy=93
t=9019 A0 process critical=power(35%) energy=100
t=9052 A1 deposit critical=power(35%) energy=98
t=9057 A0 deposit critical=power(36%) energy=100
t=9065 A1 process critical=power(37%) energy=99
t=9075 A0 process critical=power(36%) energy=100
t=9103 A1 deposit critical=power(36%) energy=100
t=9107 A1 process critical=thermal(37%) energy=100
t=9117 A0 deposit critical=thermal(37%) energy=100
t=9139 A1 deposit critical=thermal(37%) energy=100
t=9302 A0 gather critical=thermal(36%) energy=100
t=9316 A1 gather critical=thermal(36%) energy=100
t=9322 A0 gather critical=thermal(36%) energy=99
t=9335 A1 gather critical=thermal(36%) energy=99
t=9346 A0 gather critical=thermal(36%) energy=98
t=9361 A1 gather critical=thermal(36%) energy=98
t=9368 A0 gather critical=thermal(36%) energy=97
t=9381 A1 gather critical=thermal(36%) energy=97
t=9593 A0 noop critical=thermal(35%) energy=91
t=9601 A0 process critical=thermal(35%) energy=92
t=9609 A1 noop critical=thermal(35%) energy=91
t=9624 A1 process critical=thermal(35%) energy=93
t=9636 A0 deposit critical=thermal(35%) energy=97
t=9651 A0 process critical=power(35%) energy=99
t=9661 A1 deposit critical=power(35%) energy=98
t=9672 A1 process critical=power(35%) energy=99
t=9684 A0 deposit critical=power(35%) energy=100
t=9685 A0 process critical=power(35%) energy=100
t=9711 A1 deposit critical=power(34%) energy=100
t=9715 A1 process critical=power(34%) energy=100
t=9725 A0 deposit critical=power(34%) energy=100
t=9731 A0 process critical=power(34%) energy=100
t=9746 A1 deposit critical=power(34%) energy=100
t=9753 A1 process critical=power(34%) energy=100
t=9765 A0 deposit critical=power(34%) energy=100
t=9794 A1 deposit critical=power(34%) energy=100
t=9976 A0 gather critical=power(32%) energy=100
t=9996 A1 gather critical=power(32%) energy=100
t=9997 A0 gather critical=power(32%) energy=100
t=10015 A1 gather critical=power(32%) energy=100
t=10028 A0 gather critical=power(32%) energy=99
t=10038 A1 gather critical=power(32%) energy=99
t=10057 A1 gather critical=power(32%) energy=99
t=10266 A0 noop critical=power(30%) energy=90
t=10268 A0 process critical=power(30%) energy=90
t=10300 A0 deposit critical=power(30%) energy=94
t=10311 A1 noop critical=power(33%) energy=91
t=10319 A0 process critical=power(32%) energy=97
t=10328 A1 process critical=power(32%) energy=94
t=10355 A0 deposit critical=power(32%) energy=100
t=10365 A0 process critical=power(33%) energy=100
t=10381 A1 deposit critical=power(33%) energy=100
t=10392 A1 process critical=power(34%) energy=100
t=10396 A0 deposit critical=power(34%) energy=100
t=10438 A1 deposit critical=power(35%) energy=100
t=10439 A1 process critical=power(36%) energy=100
t=10474 A1 deposit critical=power(35%) energy=100
t=10489 A1 process critical=power(36%) energy=100
t=10525 A1 deposit critical=power(36%) energy=100
t=10602 A0 gather critical=power(36%) energy=100
t=10623 A0 gather critical=power(36%) energy=100
t=10640 A0 gather critical=power(36%) energy=99
t=10660 A0 gather critical=power(36%) energy=99
t=10732 A1 gather critical=power(35%) energy=100
t=10756 A1 gather critical=power(35%) energy=100
t=10914 A0 noop critical=power(34%) energy=91
t=10922 A0 process critical=power(34%) energy=92
t=10956 A0 deposit critical=power(33%) energy=96
t=10957 A0 process critical=power(34%) energy=96
t=10990 A0 deposit critical=power(34%) energy=100
t=11005 A1 noop critical=power(35%) energy=92
t=11009 A0 process critical=power(35%) energy=100
t=11020 A1 process critical=power(35%) energy=94
t=11040 A0 deposit critical=power(35%) energy=100
t=11053 A0 process critical=power(36%) energy=100
t=11058 A1 deposit critical=power(36%) energy=99
t=11069 A1 process critical=power(36%) energy=100
t=11087 A0 deposit critical=power(36%) energy=100
t=11106 A1 deposit critical=power(37%) energy=100
t=11286 A0 gather critical=power(37%) energy=100
t=11306 A0 gather critical=power(37%) energy=100
t=11314 A1 gather critical=power(37%) energy=100
t=11324 A0 gather critical=power(36%) energy=99
t=11336 A1 gather critical=power(36%) energy=100
t=11342 A0 gather critical=power(36%) energy=99
t=11357 A1 gather critical=power(36%) energy=99
t=11596 A0 noop critical=power(34%) energy=91
t=11604 A1 noop critical=power(34%) energy=91
t=11610 A0 process critical=power(34%) energy=93
t=11615 A1 process critical=power(34%) energy=93
t=11641 A0 deposit critical=power(34%) energy=97
t=11647 A0 process critical=power(35%) energy=98
t=11657 A1 deposit critical=power(35%) energy=99
t=11660 A1 process critical=power(36%) energy=99
t=11687 A0 deposit critical=power(36%) energy=100
t=11705 A0 process critical=thermal(36%) energy=100
t=11706 A1 deposit critical=thermal(36%) energy=100
t=11717 A1 process critical=thermal(36%) energy=100
t=11737 A0 deposit critical=thermal(36%) energy=100
t=11746 A0 process critical=thermal(36%) energy=100
t=11758 A1 deposit critical=thermal(36%) energy=100
t=11780 A0 deposit critical=thermal(36%) energy=100
t=11934 A1 gather critical=thermal(35%) energy=100
t=11949 A0 gather critical=thermal(35%) energy=100
t=11951 A1 gather critical=thermal(35%) energy=99
t=11969 A0 gather critical=thermal(35%) energy=99
t=11972 A1 gather critical=thermal(35%) energy=98
t=11991 A0 gather critical=thermal(35%) energy=98
t=11995 A1 gather critical=thermal(35%) energy=97
t=12010 A0 gather critical=thermal(35%) energy=97
t=12219 A1 noop critical=thermal(34%) energy=91
t=12233 A0 noop critical=thermal(34%) energy=91
t=12238 A1 process critical=thermal(34%) energy=93
t=12244 A0 process critical=thermal(34%) energy=93
t=12271 A1 deposit critical=thermal(34%) energy=98
t=12277 A1 process critical=power(36%) energy=99
t=12285 A0 deposit critical=power(36%) energy=98
t=12288 A0 process critical=power(36%) energy=99
t=12309 A1 deposit critical=power(36%) energy=100
t=12317 A1 process critical=power(36%) energy=100
t=12320 A0 deposit critical=power(35%) energy=100
t=12332 A0 process critical=power(35%) energy=100
t=12360 A1 deposit critical=power(35%) energy=100
t=12372 A1 process critical=power(35%) energy=100
t=12383 A0 deposit critical=power(35%) energy=100
t=12389 A0 process critical=power(35%) energy=100
t=12406 A1 deposit critical=power(35%) energy=100
t=12423 A0 deposit critical=power(35%) energy=100
t=12605 A1 gather critical=power(33%) energy=100
t=12622 A1 gather critical=power(33%) energy=100
t=12631 A0 gather critical=power(33%) energy=100
t=12639 A1 gather critical=power(33%) energy=99
t=12650 A0 gather critical=power(33%) energy=100
t=12660 A1 gather critical=power(33%) energy=99
t=12668 A0 gather critical=power(33%) energy=99
t=12692 A0 gather critical=power(33%) energy=99
t=12907 A1 noop critical=power(31%) energy=91
t=12914 A1 process critical=power(31%) energy=92
t=12939 A0 noop critical=power(31%) energy=90
t=12946 A0 process critical=power(30%) energy=91
t=12956 A1 deposit critical=power(30%) energy=97
t=12965 A1 process critical=power(33%) energy=99
t=12979 A0 deposit critical=power(33%) energy=96
t=12987 A0 process critical=power(34%) energy=97
t=13002 A1 deposit critical=power(34%) energy=100
t=13003 A1 process critical=power(35%) energy=100
t=13027 A0 deposit critical=power(35%) energy=100
t=13036 A0 process critical=power(36%) energy=100
t=13046 A1 deposit critical=power(36%) energy=100
t=13062 A1 process critical=power(37%) energy=100
t=13073 A0 deposit critical=power(36%) energy=100
t=13078 A0 process critical=power(37%) energy=100
t=13098 A1 deposit critical=power(37%) energy=100
t=13122 A0 deposit critical=power(38%) energy=100
t=13303 A1 gather critical=power(38%) energy=100
t=13328 A0 gather critical=power(37%) energy=100
t=13335 A1 gather critical=power(37%) energy=100
t=13349 A0 gather critical=power(37%) energy=100
t=13360 A1 gather critical=power(37%) energy=99
t=13369 A0 gather critical=power(37%) energy=99
t=13377 A1 gather critical=power(37%) energy=99
t=13396 A0 gather critical=power(37%) energy=99
t=13631 A1 noop critical=power(35%) energy=91
t=13636 A1 process critical=power(35%) energy=91
t=13651 A0 noop critical=power(35%) energy=91
t=13662 A0 process critical=power(35%) energy=93
t=13675 A1 deposit critical=power(35%) energy=97
t=13680 A1 process critical=power(37%) energy=97
t=13700 A0 deposit critical=power(36%) energy=98
t=13717 A0 process critical=power(37%) energy=100
t=13730 A1 deposit critical=power(37%) energy=100
t=13741 A1 process critical=thermal(37%) energy=100
t=13756 A0 deposit critical=thermal(37%) energy=100
t=13768 A0 process critical=thermal(37%) energy=100
t=13785 A1 deposit critical=thermal(37%) energy=100
t=13799 A1 process critical=thermal(37%) energy=100
t=13808 A0 deposit critical=thermal(37%) energy=100
t=13820 A0 process critical=thermal(37%) energy=100
t=13843 A1 deposit critical=thermal(37%) energy=100
t=13854 A0 deposit critical=thermal(37%) energy=100
t=14015 A1 gather critical=thermal(36%) energy=100
t=14023 A0 gather critical=thermal(36%) energy=100
t=14034 A1 gather critical=thermal(36%) energy=99
t=14048 A0 gather critical=thermal(36%) energy=99
t=14057 A1 gather critical=thermal(36%) energy=98
t=14076 A0 gather critical=thermal(36%) energy=98
t=14080 A1 gather critical=thermal(36%) energy=97
t=14099 A0 gather critical=thermal(36%) energy=97
t=14311 A1 noop critical=thermal(35%) energy=91
t=14323 A0 noop critical=thermal(35%) energy=91
t=14328 A1 process critical=thermal(35%) energy=93
t=14331 A0 process critical=thermal(35%) energy=92
t=14363 A1 deposit critical=thermal(35%) energy=98
t=14377 A0 deposit critical=thermal(37%) energy=98
t=14384 A1 process critical=power(38%) energy=100
t=14393 A0 process critical=power(38%) energy=100
t=14429 A1 deposit critical=power(38%) energy=100
t=14435 A0 deposit critical=power(38%) energy=100
t=14439 A1 process critical=power(38%) energy=100
t=14446 A0 process critical=power(37%) energy=100
t=14470 A1 deposit critical=power(37%) energy=100
t=14471 A1 process critical=power(37%) energy=100
t=14481 A0 deposit critical=power(37%) energy=100
t=14488 A0 process critical=power(37%) energy=100
t=14507 A1 deposit critical=power(37%) energy=100
t=14520 A0 deposit critical=power(37%) energy=100
t=14711 A1 gather critical=power(35%) energy=100
t=14720 A0 gather critical=power(35%) energy=100
t=14733 A1 gather critical=power(35%) energy=100
t=14755 A1 gather critical=power(35%) energy=99
t=14779 A1 gather critical=power(35%) energy=99
t=14960 A0 noop critical=power(33%) energy=91
t=14974 A0 process critical=power(33%) energy=93
t=15013 A0 deposit critical=power(33%) energy=98
t=15028 A1 noop critical=power(34%) energy=91
t=15037 A1 process critical=power(34%) energy=92
t=15071 A1 deposit critical=power(33%) energy=96
t=15078 A1 process critical=power(36%) energy=98
t=15113 A1 deposit critical=power(36%) energy=100
t=15122 A1 process critical=biofilter(37%) energy=100
t=15166 A1 deposit critical=power(37%) energy=100
t=15169 A1 process critical=biofilter(37%) energy=100
t=15203 A1 deposit critical=biofilter(37%) energy=100
t=15219 A0 gather critical=biofilter(37%) energy=100
t=15240 A0 gather critical=biofilter(37%) energy=100
t=15262 A0 gather critical=biofilter(37%) energy=99
t=15279 A0 gather critical=biofilter(37%) energy=99
t=15478 A1 gather critical=power(36%) energy=100
t=15497 A1 gather critical=power(36%) energy=99
t=15519 A1 gather critical=power(36%) energy=99
t=15528 A0 noop critical=power(36%) energy=91
t=15535 A0 process critical=power(36%) energy=92
t=15542 A1 gather critical=power(36%) energy=98
t=15575 A0 deposit critical=power(35%) energy=97
t=15582 A0 process critical=biofilter(36%) energy=98
t=15615 A0 deposit critical=biofilter(36%) energy=100
t=15616 A0 process critical=biofilter(36%) energy=100
t=15647 A0 deposit critical=biofilter(36%) energy=100
t=15652 A0 process critical=biofilter(36%) energy=100
t=15685 A0 deposit critical=biofilter(36%) energy=100
t=15919 A1 noop critical=biofilter(36%) energy=90
t=15930 A1 process critical=biofilter(36%) energy=92
t=15967 A0 gather critical=biofilter(35%) energy=100
t=15974 A1 deposit critical=biofilter(35%) energy=98
t=15983 A1 process critical=biofilter(35%) energy=99
t=15989 A0 gather critical=biofilter(35%) energy=99
t=16018 A0 gather critical=biofilter(35%) energy=99
t=16030 A1 deposit critical=biofilter(35%) energy=100
t=16042 A1 process critical=biofilter(35%) energy=100
t=16048 A0 gather critical=biofilter(35%) energy=98
t=16073 A1 deposit critical=biofilter(35%) energy=100
t=16097 A1 process critical=biofilter(35%) energy=100
t=16132 A1 deposit critical=power(35%) energy=100
t=16333 A1 gather critical=power(33%) energy=100
t=16351 A1 gather critical=power(33%) energy=100
t=16375 A1 gather critical=power(33%) energy=99
t=16398 A1 gather critical=power(33%) energy=99
t=16434 A0 noop critical=power(33%) energy=90
t=16443 A0 process critical=power(33%) energy=92
t=16476 A0 deposit critical=power(32%) energy=96
t=16484 A0 process critical=power(32%) energy=97
t=16522 A0 deposit critical=power(32%) energy=100
t=16528 A0 process critical=power(32%) energy=100
t=16565 A0 deposit critical=power(32%) energy=100
t=16571 A0 process critical=power(32%) energy=100
t=16609 A0 deposit critical=power(31%) energy=100
t=16645 A1 noop critical=power(31%) energy=91
t=16656 A1 process critical=power(31%) energy=92
t=16694 A1 deposit critical=power(31%) energy=97
t=16699 A1 process critical=power(32%) energy=98
t=16738 A1 deposit critical=power(32%) energy=100
t=16745 A1 process critical=power(33%) energy=100
t=16782 A1 deposit critical=power(33%) energy=100
t=16789 A1 process critical=power(34%) energy=100
t=16826 A0 gather critical=power(33%) energy=100
t=16829 A1 deposit critical=power(33%) energy=100
t=16843 A0 gather critical=power(34%) energy=100
t=16864 A0 gather critical=power(34%) energy=99
t=17031 A1 gather critical=power(33%) energy=100
t=17051 A1 gather critical=power(33%) energy=100
t=17070 A1 gather critical=power(33%) energy=99
t=17099 A1 gather critical=power(32%) energy=99
t=17106 A0 noop critical=power(32%) energy=91
t=17110 A0 process critical=power(32%) energy=91
t=17151 A0 deposit critical=power(32%) energy=97
t=17152 A0 process critical=power(33%) energy=97
t=17200 A0 deposit critical=power(32%) energy=100
t=17204 A0 process critical=power(33%) energy=100
t=17242 A0 deposit critical=power(33%) energy=100
t=17356 A1 noop critical=power(33%) energy=91
t=17361 A1 process critical=power(33%) energy=91
t=17400 A1 deposit critical=power(33%) energy=97
t=17407 A1 process critical=power(34%) energy=98
t=17435 A0 gather critical=power(34%) energy=100
t=17443 A1 deposit critical=power(34%) energy=100
t=17457 A1 process critical=power(34%) energy=100
t=17462 A0 gather critical=power(34%) energy=100
t=17479 A0 gather critical=power(34%) energy=99
t=17493 A1 deposit critical=power(34%) energy=100
t=17502 A1 process critical=power(35%) energy=100
t=17505 A0 gather critical=power(35%) energy=99
t=17539 A1 deposit critical=power(35%) energy=100
t=17746 A1 gather critical=power(34%) energy=100
t=17763 A0 noop critical=power(34%) energy=91
t=17780 A1 gather critical=power(34%) energy=100
t=17784 A0 process critical=power(34%) energy=94
t=17802 A1 gather critical=power(34%) energy=99
t=17818 A0 deposit critical=power(34%) energy=99
t=17829 A1 gather critical=power(34%) energy=99
t=17833 A0 process critical=power(34%) energy=100
t=17872 A0 deposit critical=power(34%) energy=100
t=17882 A0 process critical=power(35%) energy=100
t=17916 A0 deposit critical=power(35%) energy=100
t=17929 A0 process critical=power(36%) energy=100
t=17962 A0 deposit critical=power(35%) energy=100
