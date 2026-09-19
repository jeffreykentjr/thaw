## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k8/s16_a1 controller=heuristic condition=heuristic_L0_k8 config=level0_1x arm=k8 K=8 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=24.51 cv=1.61 dispatches=728 log_steps=622 deposits(bin)=187
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=10067 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=33 (OBS t=2004) I=100.0
t=3600 20% T=35 P=27 B=30 (OBS t=3500) I=100.0
t=5400 30% T=28 P=39 B=43 (OBS t=5500) I=100.0
t=7200 40% T=39 P=41 B=40 (OBS t=7000) I=100.0
t=9000 50% T=39 P=36 B=48 (OBS t=9001) I=100.0
t=10800 60% T=39 P=41 B=45 (OBS t=11005) I=100.0
t=12600 70% T=41 P=42 B=42 (OBS t=12502) I=100.0
t=14400 80% T=39 P=39 B=51 (OBS t=14507) I=100.0
t=16200 90% T=39 P=41 B=48 (OBS t=16001) I=100.0
t=18000 100% T=44 P=37 B=45 (OBS t=18007) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=502 biofilter first <= 25% (controller critical= readout)
t=1328 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-648 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=648-1561 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 30t in 1 spans
t=1561-2265 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2265-2915 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 26t in 1 spans
t=2915-3553 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=3553-4229 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4229-5150 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=5150-5784 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 26t in 1 spans
t=5784-6436 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 26t in 1 spans
t=6436-7123 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7123-7551 A0.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7551-8464 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 28t in 1 spans
t=8464-8981 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8981-9692 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9692-10258 A0.C15 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 28t in 1 spans
t=10258-10948 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10948-11624 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 62t in 2 spans
t=11624-12322 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12322-12934 A0.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12934-13617 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13617-14515 A0.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14515-15006 A0.C22 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=15006-15697 A0.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15697-16252 A0.C24 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=16252-16941 A0.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16941-17582 A0.C26 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 29t in 1 spans
t=17582-18000 A0.C27 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t
t=0-18000 A0 SUMMARY cycles=27 gathers/trip={1: 2, 2: 1, 3: 3, 4: 21} zone_lanes={'T': 41, 'B/T': 16, 'P': 40} mean_cycle=666t idle=282t (1.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 97, 'noop': 26, 'process': 94, 'deposit': 94}
t=26-673 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 29t in 1 spans
t=673-1580 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 31t in 1 spans
t=1580-2293 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2293-2792 A1.C4 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=2792-3447 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 38t in 1 spans
t=3447-4135 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4135-5051 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=5051-5669 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=5669-6218 A1.C9 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=6218-6900 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6900-7544 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 31t in 1 spans
t=7544-8438 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8438-9123 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9123-9751 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=9751-10240 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10240-10934 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10934-11616 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 31t in 1 spans
t=11616-12297 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12297-12722 A1.C19 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=12722-13422 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13422-14307 A1.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14307-14980 A1.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 35t in 1 spans
t=14980-15672 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15672-16178 A1.C24 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 26t in 1 spans
t=16178-16870 A1.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16870-17522 A1.C26 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=17522-18000 A1.C27 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-18000 A1 SUMMARY cycles=27 gathers/trip={1: 2, 2: 2, 3: 1, 4: 22} zone_lanes={'T': 40, 'B/T': 16, 'P': 41} mean_cycle=666t idle=247t (1.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 97, 'noop': 26, 'process': 93, 'deposit': 93}

## E. EVENT LOG
t=0 E.1 warn: 10 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17510-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17510 A0 deposit critical=power(40%) energy=100
t=17517 A0 process critical=power(40%) energy=100
t=17554 A0 deposit critical=power(40%) energy=100
t=17699 A1 gather critical=power(39%) energy=100
t=17722 A1 gather critical=power(39%) energy=100
t=17746 A1 gather critical=power(39%) energy=99
t=17754 A0 gather critical=power(39%) energy=100
t=17763 A1 gather critical=power(39%) energy=99
t=17780 A0 gather critical=power(39%) energy=100
t=17802 A0 gather critical=power(39%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=59 {'move_to': 2, 'gather': 21, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=47 | per-agent A0:30 A1:29
t=1800-3600 log_steps=67 {'gather': 17, 'noop': 6, 'process': 22, 'deposit': 22} bin_action_starts=51 | per-agent A0:36 A1:31
t=3600-5400 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=5400-7200 log_steps=71 {'noop': 6, 'process': 23, 'deposit': 23, 'gather': 19} bin_action_starts=53 | per-agent A0:35 A1:36
t=7200-9000 log_steps=51 {'gather': 14, 'noop': 6, 'process': 16, 'deposit': 15} bin_action_starts=40 | per-agent A0:21 A1:30
t=9000-10800 log_steps=59 {'deposit': 16, 'process': 17, 'gather': 20, 'noop': 6} bin_action_starts=48 | per-agent A0:29 A1:30
t=10800-12600 log_steps=69 {'deposit': 23, 'process': 21, 'gather': 21, 'noop': 4} bin_action_starts=54 | per-agent A0:37 A1:32
t=12600-14400 log_steps=59 {'noop': 6, 'process': 19, 'deposit': 18, 'gather': 16} bin_action_starts=44 | per-agent A0:30 A1:29
t=14400-16200 log_steps=67 {'deposit': 21, 'process': 21, 'gather': 19, 'noop': 6} bin_action_starts=52 | per-agent A0:34 A1:33
t=16200-18000 log_steps=60 {'deposit': 17, 'gather': 23, 'noop': 4, 'process': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:2 6000:2 7000:1 8000:1 9000:8 10000:1 11000:1 12000:2 13000:1 14000:2 15000:1 16000:2 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 10/194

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
t=899 A0 gather critical=biofilter(18%) energy=100
t=917 A0 gather critical=biofilter(18%) energy=99
t=924 A1 gather critical=biofilter(18%) energy=100
t=939 A0 gather critical=biofilter(18%) energy=99
t=950 A1 gather critical=biofilter(18%) energy=99
t=959 A0 gather critical=biofilter(18%) energy=98
t=968 A1 gather critical=biofilter(18%) energy=99
t=987 A1 gather critical=biofilter(18%) energy=98
t=1328 A0 noop critical=power(17%) energy=90
t=1331 A0 process critical=power(17%) energy=91
t=1357 A1 noop critical=power(17%) energy=90
t=1370 A1 process critical=power(17%) energy=92
t=1378 A0 deposit critical=power(17%) energy=97
t=1379 A0 process critical=power(17%) energy=97
t=1411 A1 deposit critical=power(16%) energy=97
t=1416 A0 deposit critical=power(16%) energy=100
t=1431 A1 process critical=power(16%) energy=100
t=1439 A0 process critical=power(16%) energy=100
t=1466 A1 deposit critical=power(16%) energy=100
t=1479 A1 process critical=power(16%) energy=100
t=1487 A0 deposit critical=power(16%) energy=100
t=1493 A0 process critical=power(16%) energy=100
t=1511 A1 deposit critical=power(16%) energy=100
t=1520 A1 process critical=power(16%) energy=100
t=1532 A0 deposit critical=power(16%) energy=100
t=1551 A1 deposit critical=power(15%) energy=100
t=1735 A0 gather critical=power(14%) energy=100
t=1754 A0 gather critical=power(14%) energy=100
t=1760 A1 gather critical=power(14%) energy=100
t=1770 A0 gather critical=power(14%) energy=99
t=1790 A1 gather critical=power(14%) energy=100
t=1801 A0 gather critical=power(14%) energy=99
t=1806 A1 gather critical=power(14%) energy=99
t=1833 A1 gather critical=power(14%) energy=99
t=2045 A0 noop critical=power(12%) energy=90
t=2056 A0 process critical=power(12%) energy=92
t=2076 A1 noop critical=power(12%) energy=90
t=2083 A1 process critical=power(12%) energy=91
t=2092 A0 deposit critical=power(12%) energy=97
t=2097 A0 process critical=power(15%) energy=97
t=2115 A1 deposit critical=power(15%) energy=95
t=2133 A1 process critical=power(18%) energy=98
t=2135 A0 deposit critical=power(18%) energy=100
t=2145 A0 process critical=power(21%) energy=100
t=2171 A1 deposit critical=power(21%) energy=100
t=2181 A1 process critical=power(24%) energy=100
t=2187 A0 deposit critical=power(24%) energy=100
t=2193 A0 process critical=thermal(26%) energy=100
t=2221 A1 deposit critical=thermal(26%) energy=100
t=2227 A1 process critical=thermal(26%) energy=100
t=2237 A0 deposit critical=thermal(26%) energy=100
t=2261 A1 deposit critical=thermal(26%) energy=100
t=2406 A0 gather critical=thermal(25%) energy=100
t=2431 A0 gather critical=thermal(25%) energy=99
t=2440 A1 gather critical=thermal(25%) energy=100
t=2450 A0 gather critical=thermal(25%) energy=98
t=2465 A1 gather critical=thermal(25%) energy=99
t=2473 A0 gather critical=thermal(25%) energy=97
t=2673 A1 noop critical=thermal(24%) energy=90
t=2681 A1 process critical=thermal(24%) energy=91
t=2707 A0 noop critical=thermal(24%) energy=92
t=2717 A0 process critical=thermal(24%) energy=93
t=2725 A1 deposit critical=thermal(24%) energy=97
t=2729 A1 process critical=thermal(25%) energy=98
t=2751 A0 deposit critical=thermal(25%) energy=98
t=2758 A0 process critical=thermal(27%) energy=99
t=2765 A1 deposit critical=thermal(27%) energy=100
t=2789 A0 deposit critical=thermal(28%) energy=100
t=2804 A0 process critical=thermal(28%) energy=100
t=2835 A0 deposit critical=thermal(28%) energy=100
t=2839 A0 process critical=thermal(29%) energy=100
t=2872 A0 deposit critical=thermal(29%) energy=100
t=2935 A1 gather critical=thermal(30%) energy=100
t=2955 A1 gather critical=thermal(30%) energy=99
t=2975 A1 gather critical=thermal(30%) energy=98
t=2996 A1 gather critical=thermal(30%) energy=97
t=3056 A0 gather critical=thermal(30%) energy=100
t=3085 A0 gather critical=thermal(29%) energy=99
t=3107 A0 gather critical=thermal(29%) energy=98
t=3133 A0 gather critical=thermal(29%) energy=97
t=3222 A1 noop critical=thermal(29%) energy=91
t=3231 A1 process critical=thermal(29%) energy=92
t=3267 A1 deposit critical=thermal(29%) energy=97
t=3281 A1 process critical=power(29%) energy=99
t=3312 A1 deposit critical=power(29%) energy=100
t=3321 A1 process critical=power(29%) energy=100
t=3358 A0 noop critical=power(28%) energy=91
t=3367 A1 deposit critical=power(28%) energy=100
t=3376 A0 process critical=power(28%) energy=94
t=3389 A1 process critical=power(28%) energy=100
t=3407 A0 deposit critical=power(28%) energy=98
t=3418 A0 process critical=power(28%) energy=99
t=3420 A1 deposit critical=power(28%) energy=100
t=3452 A0 deposit critical=power(28%) energy=100
t=3461 A0 process critical=power(28%) energy=100
t=3496 A0 deposit critical=power(28%) energy=100
t=3500 A0 process critical=power(27%) energy=100
t=3531 A0 deposit critical=power(27%) energy=100
t=3621 A1 gather critical=power(27%) energy=100
t=3639 A1 gather critical=power(27%) energy=100
t=3665 A1 gather critical=power(26%) energy=99
t=3683 A1 gather critical=power(26%) energy=99
t=3729 A0 gather critical=power(26%) energy=100
t=3758 A0 gather critical=power(26%) energy=100
t=3782 A0 gather critical=power(26%) energy=99
t=3798 A0 gather critical=power(26%) energy=99
t=3934 A1 noop critical=power(25%) energy=91
t=3940 A1 process critical=power(25%) energy=92
t=3973 A1 deposit critical=power(25%) energy=96
t=3983 A1 process critical=power(28%) energy=98
t=4020 A1 deposit critical=power(27%) energy=100
t=4033 A1 process critical=biofilter(29%) energy=100
t=4049 A0 noop critical=biofilter(29%) energy=90
t=4057 A0 process critical=biofilter(29%) energy=92
t=4070 A1 deposit critical=biofilter(29%) energy=100
t=4072 A1 process critical=biofilter(29%) energy=100
t=4089 A0 deposit critical=biofilter(29%) energy=96
t=4093 A0 process critical=biofilter(29%) energy=96
t=4109 A1 deposit critical=biofilter(29%) energy=100
t=4126 A0 deposit critical=biofilter(29%) energy=100
t=4136 A0 process critical=biofilter(29%) energy=100
t=4167 A0 deposit critical=biofilter(29%) energy=100
t=4171 A0 process critical=biofilter(29%) energy=100
t=4202 A0 deposit critical=biofilter(29%) energy=100
t=4390 A1 gather critical=biofilter(28%) energy=100
t=4410 A1 gather critical=biofilter(28%) energy=99
t=4434 A1 gather critical=biofilter(28%) energy=99
t=4451 A1 gather critical=biofilter(28%) energy=98
t=4492 A0 gather critical=biofilter(28%) energy=100
t=4514 A0 gather critical=biofilter(28%) energy=99
t=4531 A0 gather critical=biofilter(28%) energy=99
t=4555 A0 gather critical=biofilter(28%) energy=98
t=4824 A1 noop critical=biofilter(28%) energy=90
t=4831 A1 process critical=biofilter(28%) energy=91
t=4867 A1 deposit critical=biofilter(28%) energy=96
t=4877 A1 process critical=biofilter(30%) energy=97
t=4913 A1 deposit critical=biofilter(30%) energy=100
t=4923 A0 noop critical=thermal(31%) energy=90
t=4933 A1 process critical=thermal(31%) energy=100
t=4935 A0 process critical=thermal(30%) energy=92
t=4969 A1 deposit critical=thermal(30%) energy=100
t=4974 A0 deposit critical=thermal(30%) energy=97
t=4978 A1 process critical=thermal(30%) energy=100
t=4984 A0 process critical=thermal(30%) energy=99
t=5024 A1 deposit critical=thermal(30%) energy=100
t=5026 A0 deposit critical=thermal(30%) energy=100
t=5041 A0 process critical=thermal(30%) energy=100
t=5083 A0 deposit critical=thermal(30%) energy=100
t=5091 A0 process critical=thermal(30%) energy=100
t=5126 A0 deposit critical=thermal(30%) energy=100
t=5193 A1 gather critical=thermal(30%) energy=100
t=5216 A1 gather critical=thermal(29%) energy=99
t=5238 A1 gather critical=thermal(29%) energy=98
t=5260 A1 gather critical=thermal(29%) energy=97
t=5297 A0 gather critical=thermal(29%) energy=100
t=5316 A0 gather critical=thermal(29%) energy=99
t=5339 A0 gather critical=thermal(29%) energy=98
t=5357 A0 gather critical=thermal(29%) energy=97
t=5473 A1 noop critical=thermal(28%) energy=91
t=5483 A1 process critical=thermal(28%) energy=92
t=5515 A1 deposit critical=thermal(28%) energy=96
t=5526 A1 process critical=thermal(30%) energy=98
t=5562 A1 deposit critical=thermal(30%) energy=100
t=5570 A1 process critical=thermal(31%) energy=100
t=5577 A0 noop critical=thermal(31%) energy=90
t=5583 A0 process critical=thermal(31%) energy=91
t=5602 A1 deposit critical=thermal(31%) energy=100
t=5608 A1 process critical=thermal(32%) energy=100
t=5614 A0 deposit critical=thermal(32%) energy=95
t=5615 A0 process critical=thermal(33%) energy=95
t=5644 A1 deposit critical=thermal(33%) energy=100
t=5653 A0 deposit critical=thermal(34%) energy=100
t=5671 A0 process critical=thermal(35%) energy=100
t=5704 A0 deposit critical=thermal(35%) energy=100
t=5715 A0 process critical=thermal(36%) energy=100
t=5753 A0 deposit critical=thermal(35%) energy=100
t=5818 A1 gather critical=thermal(36%) energy=100
t=5840 A1 gather critical=thermal(36%) energy=99
t=5858 A1 gather critical=thermal(36%) energy=98
t=5927 A0 gather critical=thermal(36%) energy=100
t=5954 A0 gather critical=thermal(36%) energy=99
t=5971 A0 gather critical=thermal(36%) energy=98
t=5995 A0 gather critical=thermal(36%) energy=97
t=6067 A1 noop critical=thermal(35%) energy=91
t=6072 A1 process critical=thermal(35%) energy=92
t=6104 A1 deposit critical=thermal(35%) energy=96
t=6113 A1 process critical=power(35%) energy=97
t=6147 A1 deposit critical=power(35%) energy=100
t=6151 A1 process critical=power(35%) energy=100
t=6191 A1 deposit critical=power(35%) energy=100
t=6210 A0 noop critical=power(35%) energy=91
t=6218 A0 process critical=power(35%) energy=92
t=6260 A0 deposit critical=power(35%) energy=98
t=6274 A0 process critical=power(34%) energy=100
t=6306 A0 deposit critical=power(34%) energy=100
t=6314 A0 process critical=power(34%) energy=100
t=6352 A0 deposit critical=power(34%) energy=100
t=6363 A0 process critical=power(34%) energy=100
t=6390 A1 gather critical=power(34%) energy=100
t=6406 A0 deposit critical=power(34%) energy=100
t=6408 A1 gather critical=power(34%) energy=100
t=6432 A1 gather critical=power(33%) energy=99
t=6449 A1 gather critical=power(33%) energy=99
t=6610 A0 gather critical=power(32%) energy=100
t=6631 A0 gather critical=power(32%) energy=100
t=6652 A0 gather critical=power(32%) energy=99
t=6671 A0 gather critical=power(32%) energy=99
t=6699 A1 noop critical=power(32%) energy=91
t=6705 A1 process critical=power(32%) energy=92
t=6748 A1 deposit critical=power(32%) energy=98
t=6754 A1 process critical=power(34%) energy=99
t=6790 A1 deposit critical=power(34%) energy=100
t=6797 A1 process critical=power(37%) energy=100
t=6829 A1 deposit critical=power(37%) energy=100
t=6834 A1 process critical=thermal(39%) energy=100
t=6868 A1 deposit critical=thermal(39%) energy=100
t=6918 A0 noop critical=thermal(39%) energy=90
t=6931 A0 process critical=thermal(39%) energy=92
t=6966 A0 deposit critical=thermal(39%) energy=97
t=6973 A0 process critical=thermal(39%) energy=98
t=7009 A0 deposit critical=thermal(39%) energy=100
t=7016 A0 process critical=thermal(39%) energy=100
t=7048 A1 gather critical=thermal(39%) energy=100
t=7052 A0 deposit critical=thermal(39%) energy=100
t=7065 A0 process critical=thermal(39%) energy=100
t=7078 A1 gather critical=thermal(38%) energy=99
t=7095 A1 gather critical=thermal(38%) energy=98
t=7100 A0 deposit critical=thermal(38%) energy=100
t=7114 A1 gather critical=thermal(38%) energy=97
t=7273 A0 gather critical=thermal(38%) energy=100
t=7330 A1 noop critical=thermal(38%) energy=90
t=7332 A1 process critical=thermal(38%) energy=90
t=7371 A1 deposit critical=thermal(37%) energy=96
t=7380 A1 process critical=thermal(38%) energy=97
t=7415 A1 deposit critical=thermal(38%) energy=100
t=7419 A1 process critical=thermal(39%) energy=100
t=7458 A1 deposit critical=thermal(39%) energy=100
t=7472 A0 noop critical=biofilter(39%) energy=91
t=7480 A1 process critical=biofilter(39%) energy=100
t=7487 A0 process critical=biofilter(39%) energy=93
t=7516 A1 deposit critical=biofilter(39%) energy=100
t=7530 A0 deposit critical=biofilter(39%) energy=99
t=7799 A1 gather critical=biofilter(39%) energy=100
t=7805 A0 gather critical=biofilter(39%) energy=100
t=7815 A1 gather critical=biofilter(39%) energy=99
t=7822 A0 gather critical=biofilter(39%) energy=99
t=7832 A1 gather critical=biofilter(38%) energy=99
t=7839 A0 gather critical=biofilter(38%) energy=99
t=7850 A1 gather critical=biofilter(38%) energy=98
t=7866 A0 gather critical=biofilter(38%) energy=98
t=8230 A1 noop critical=power(36%) energy=91
t=8242 A1 process critical=power(36%) energy=93
t=8251 A0 noop critical=power(36%) energy=91
t=8256 A0 process critical=power(36%) energy=92
t=8274 A1 deposit critical=power(36%) energy=97
t=8280 A1 process critical=power(36%) energy=98
t=8290 A0 deposit critical=power(36%) energy=96
t=8299 A0 process critical=power(36%) energy=97
t=8320 A1 deposit critical=power(36%) energy=100
t=8330 A1 process critical=power(36%) energy=100
t=8342 A0 deposit critical=power(36%) energy=100
t=8357 A0 process critical=power(36%) energy=100
t=8367 A1 deposit critical=power(36%) energy=100
t=8381 A1 process critical=power(35%) energy=100
t=8393 A0 deposit critical=power(35%) energy=100
t=8399 A0 process critical=power(35%) energy=100
t=8413 A1 deposit critical=power(35%) energy=100
t=8430 A0 deposit critical=power(35%) energy=100
t=8609 A1 gather critical=power(34%) energy=100
t=8633 A1 gather critical=power(34%) energy=100
t=8643 A0 gather critical=power(34%) energy=100
t=8651 A1 gather critical=power(34%) energy=99
t=8673 A1 gather critical=power(34%) energy=99
t=8891 A0 noop critical=power(32%) energy=91
t=8908 A0 process critical=power(32%) energy=93
t=8920 A1 noop critical=power(32%) energy=90
t=8931 A1 process critical=power(32%) energy=92
t=8940 A0 deposit critical=power(32%) energy=98
t=8970 A1 deposit critical=power(33%) energy=97
t=8974 A1 process critical=power(36%) energy=98
t=9015 A1 deposit critical=power(36%) energy=100
t=9016 A1 process critical=power(38%) energy=100
t=9052 A1 deposit critical=power(37%) energy=100
t=9057 A1 process critical=power(38%) energy=100
t=9091 A1 deposit critical=power(38%) energy=100
t=9153 A0 gather critical=thermal(39%) energy=100
t=9177 A0 gather critical=power(39%) energy=100
t=9206 A0 gather critical=power(38%) energy=99
t=9224 A0 gather critical=power(38%) energy=99
t=9268 A1 gather critical=power(38%) energy=100
t=9285 A1 gather critical=power(38%) energy=99
t=9302 A1 gather critical=power(38%) energy=98
t=9322 A1 gather critical=power(38%) energy=97
t=9484 A0 noop critical=power(37%) energy=92
t=9491 A0 process critical=power(37%) energy=93
t=9524 A0 deposit critical=power(36%) energy=97
t=9531 A0 process critical=thermal(37%) energy=98
t=9540 A1 noop critical=thermal(37%) energy=90
t=9558 A1 process critical=thermal(37%) energy=93
t=9566 A0 deposit critical=thermal(37%) energy=100
t=9572 A0 process critical=thermal(37%) energy=100
t=9593 A1 deposit critical=thermal(37%) energy=97
t=9601 A1 process critical=power(38%) energy=99
t=9609 A0 deposit critical=power(38%) energy=100
t=9624 A0 process critical=thermal(38%) energy=100
t=9636 A1 deposit critical=thermal(38%) energy=100
t=9651 A1 process critical=power(39%) energy=100
t=9661 A0 deposit critical=power(39%) energy=100
t=9684 A1 deposit critical=thermal(39%) energy=100
t=9685 A1 process critical=power(39%) energy=100
t=9725 A1 deposit critical=power(39%) energy=100
t=9835 A0 gather critical=power(39%) energy=100
t=9859 A0 gather critical=power(38%) energy=99
t=9879 A0 gather critical=power(38%) energy=98
t=9927 A1 gather critical=power(38%) energy=100
t=10085 A0 noop critical=power(37%) energy=90
t=10094 A0 process critical=power(37%) energy=92
t=10135 A0 deposit critical=power(37%) energy=97
t=10152 A0 process critical=power(37%) energy=100
t=10161 A1 noop critical=power(37%) energy=90
t=10171 A1 process critical=power(36%) energy=92
t=10187 A0 deposit critical=power(36%) energy=100
t=10189 A0 process critical=power(36%) energy=100
t=10215 A1 deposit critical=power(36%) energy=97
t=10230 A0 deposit critical=power(38%) energy=100
t=10418 A1 gather critical=power(37%) energy=100
t=10438 A0 gather critical=power(37%) energy=100
t=10439 A1 gather critical=power(37%) energy=100
t=10456 A0 gather critical=power(37%) energy=100
t=10462 A1 gather critical=power(37%) energy=99
t=10474 A0 gather critical=power(37%) energy=99
t=10489 A1 gather critical=power(36%) energy=99
t=10498 A0 gather critical=power(36%) energy=99
t=10744 A1 noop critical=power(35%) energy=91
t=10745 A1 process critical=power(35%) energy=91
t=10756 A0 noop critical=power(35%) energy=91
t=10766 A0 process critical=power(35%) energy=92
t=10776 A1 deposit critical=power(35%) energy=95
t=10789 A1 process critical=power(36%) energy=97
t=10800 A0 deposit critical=power(36%) energy=97
t=10808 A0 process critical=power(37%) energy=98
t=10825 A1 deposit critical=power(36%) energy=100
t=10834 A1 process critical=power(37%) energy=100
t=10848 A0 deposit critical=power(37%) energy=100
t=10853 A0 process critical=power(38%) energy=100
t=10868 A1 deposit critical=power(38%) energy=100
t=10878 A1 process critical=power(39%) energy=100
t=10889 A0 deposit critical=power(39%) energy=100
t=10890 A0 process critical=thermal(39%) energy=100
t=10910 A1 deposit critical=thermal(39%) energy=100
t=10922 A0 deposit critical=thermal(39%) energy=100
t=11087 A1 gather critical=thermal(38%) energy=100
t=11096 A0 gather critical=thermal(38%) energy=100
t=11106 A1 gather critical=thermal(38%) energy=99
t=11120 A0 gather critical=thermal(38%) energy=99
t=11124 A1 gather critical=thermal(38%) energy=98
t=11141 A0 gather critical=thermal(38%) energy=98
t=11153 A1 gather critical=thermal(38%) energy=97
t=11159 A0 gather critical=thermal(38%) energy=97
t=11373 A1 noop critical=thermal(37%) energy=91
t=11383 A0 noop critical=thermal(37%) energy=91
t=11390 A1 process critical=thermal(37%) energy=94
t=11401 A0 process critical=thermal(37%) energy=94
t=11427 A1 deposit critical=thermal(37%) energy=99
t=11439 A1 process critical=thermal(38%) energy=100
t=11453 A0 deposit critical=thermal(38%) energy=100
t=11462 A0 process critical=power(39%) energy=100
t=11482 A1 deposit critical=power(38%) energy=100
t=11492 A1 process critical=power(38%) energy=100
t=11498 A0 deposit critical=power(38%) energy=100
t=11505 A0 process critical=power(38%) energy=100
t=11523 A1 deposit critical=power(38%) energy=100
t=11535 A1 process critical=power(38%) energy=100
t=11541 A0 deposit critical=power(38%) energy=100
t=11543 A0 process critical=power(38%) energy=100
t=11573 A1 deposit critical=power(38%) energy=100
t=11583 A0 deposit critical=power(38%) energy=100
t=11787 A1 gather critical=power(37%) energy=100
t=11795 A0 gather critical=power(36%) energy=100
t=11809 A1 gather critical=power(36%) energy=100
t=11817 A0 gather critical=power(36%) energy=100
t=11832 A1 gather critical=power(36%) energy=99
t=11834 A0 gather critical=power(36%) energy=99
t=11858 A1 gather critical=power(36%) energy=99
t=11859 A0 gather critical=power(36%) energy=99
t=12115 A1 noop critical=power(35%) energy=92
t=12116 A0 noop critical=power(34%) energy=91
t=12119 A1 process critical=power(34%) energy=92
t=12120 A0 process critical=power(34%) energy=91
t=12152 A1 deposit critical=power(34%) energy=97
t=12157 A0 deposit critical=power(37%) energy=96
t=12160 A1 process critical=power(38%) energy=98
t=12172 A0 process critical=power(38%) energy=99
t=12194 A1 deposit critical=power(38%) energy=100
t=12200 A1 process critical=power(39%) energy=100
t=12210 A0 deposit critical=power(39%) energy=100
t=12219 A0 process critical=power(40%) energy=100
t=12233 A1 deposit critical=power(40%) energy=100
t=12238 A1 process critical=power(41%) energy=100
t=12253 A0 deposit critical=power(41%) energy=100
t=12261 A0 process critical=power(42%) energy=100
t=12271 A1 deposit critical=power(42%) energy=100
t=12294 A0 deposit critical=thermal(42%) energy=100
t=12446 A1 gather critical=thermal(41%) energy=100
t=12466 A0 gather critical=thermal(41%) energy=100
t=12484 A0 gather critical=thermal(41%) energy=99
t=12502 A0 gather critical=thermal(41%) energy=98
t=12523 A0 gather critical=thermal(41%) energy=97
t=12639 A1 noop critical=thermal(41%) energy=90
t=12650 A1 process critical=thermal(41%) energy=92
t=12692 A1 deposit critical=thermal(40%) energy=97
t=12747 A0 noop critical=power(41%) energy=91
t=12763 A0 process critical=power(41%) energy=94
t=12796 A0 deposit critical=power(40%) energy=98
t=12800 A0 process critical=power(40%) energy=99
t=12835 A0 deposit critical=power(40%) energy=100
t=12837 A0 process critical=power(40%) energy=100
t=12875 A0 deposit critical=power(40%) energy=100
t=12876 A0 process critical=power(40%) energy=100
t=12893 A1 gather critical=power(40%) energy=100
t=12907 A0 deposit critical=power(40%) energy=100
t=12925 A1 gather critical=power(40%) energy=100
t=12946 A1 gather critical=power(39%) energy=99
t=12965 A1 gather critical=power(39%) energy=99
t=13105 A0 gather critical=power(38%) energy=100
t=13122 A0 gather critical=power(38%) energy=100
t=13147 A0 gather critical=power(38%) energy=99
t=13165 A0 gather critical=power(38%) energy=99
t=13216 A1 noop critical=power(38%) energy=91
t=13225 A1 process critical=power(38%) energy=92
t=13258 A1 deposit critical=power(37%) energy=96
t=13268 A1 process critical=power(39%) energy=98
t=13303 A1 deposit critical=power(39%) energy=100
t=13314 A1 process critical=power(40%) energy=100
t=13349 A1 deposit critical=power(40%) energy=100
t=13360 A1 process critical=power(41%) energy=100
t=13396 A1 deposit critical=power(41%) energy=100
t=13418 A0 noop critical=biofilter(41%) energy=91
t=13421 A0 process critical=biofilter(41%) energy=92
t=13461 A0 deposit critical=biofilter(41%) energy=97
t=13470 A0 process critical=biofilter(41%) energy=98
t=13509 A0 deposit critical=biofilter(41%) energy=100
t=13517 A0 process critical=biofilter(41%) energy=100
t=13553 A0 deposit critical=biofilter(41%) energy=100
t=13555 A0 process critical=biofilter(41%) energy=100
t=13589 A0 deposit critical=biofilter(41%) energy=100
t=13675 A1 gather critical=biofilter(40%) energy=100
t=13692 A1 gather critical=biofilter(40%) energy=99
t=13717 A1 gather critical=biofilter(40%) energy=99
t=13741 A1 gather critical=biofilter(40%) energy=98
t=13869 A0 gather critical=biofilter(40%) energy=100
t=13889 A0 gather critical=biofilter(40%) energy=99
t=13914 A0 gather critical=biofilter(40%) energy=99
t=13932 A0 gather critical=biofilter(40%) energy=98
t=14125 A1 noop critical=biofilter(40%) energy=92
t=14127 A1 process critical=biofilter(40%) energy=92
t=14158 A1 deposit critical=biofilter(40%) energy=96
t=14165 A1 process critical=thermal(40%) energy=97
t=14198 A1 deposit critical=thermal(40%) energy=100
t=14204 A1 process critical=thermal(40%) energy=100
t=14244 A1 deposit critical=thermal(40%) energy=100
t=14252 A1 process critical=thermal(40%) energy=100
t=14285 A1 deposit critical=thermal(39%) energy=100
t=14299 A0 noop critical=thermal(39%) energy=90
t=14311 A0 process critical=thermal(39%) energy=92
t=14349 A0 deposit critical=thermal(39%) energy=97
t=14363 A0 process critical=thermal(39%) energy=99
t=14405 A0 deposit critical=thermal(39%) energy=100
t=14413 A0 process critical=thermal(39%) energy=100
t=14446 A0 deposit critical=thermal(39%) energy=100
t=14450 A0 process critical=thermal(39%) energy=100
t=14463 A1 gather critical=thermal(39%) energy=100
t=14481 A0 deposit critical=thermal(39%) energy=100
t=14488 A1 gather critical=thermal(39%) energy=99
t=14507 A1 gather critical=thermal(39%) energy=98
t=14524 A1 gather critical=thermal(39%) energy=97
t=14659 A0 gather critical=power(38%) energy=100
t=14682 A0 gather critical=power(38%) energy=99
t=14742 A1 noop critical=power(37%) energy=91
t=14755 A1 process critical=power(37%) energy=93
t=14789 A1 deposit critical=power(37%) energy=97
t=14799 A1 process critical=power(37%) energy=99
t=14842 A1 deposit critical=power(37%) energy=100
t=14843 A1 process critical=power(37%) energy=100
t=14884 A0 noop critical=power(36%) energy=91
t=14890 A1 deposit critical=power(36%) energy=100
t=14898 A0 process critical=power(36%) energy=93
t=14908 A1 process critical=power(36%) energy=100
t=14935 A0 deposit critical=power(36%) energy=98
t=14937 A0 process critical=power(36%) energy=98
t=14946 A1 deposit critical=power(36%) energy=100
t=14974 A0 deposit critical=power(36%) energy=100
t=15151 A1 gather critical=power(35%) energy=100
t=15169 A1 gather critical=power(35%) energy=100
t=15180 A0 gather critical=power(35%) energy=100
t=15192 A1 gather critical=power(35%) energy=99
t=15197 A0 gather critical=power(35%) energy=100
t=15209 A1 gather critical=power(34%) energy=99
t=15219 A0 gather critical=power(34%) energy=99
t=15240 A0 gather critical=power(34%) energy=99
t=15467 A1 noop critical=power(33%) energy=91
t=15478 A1 process critical=power(33%) energy=93
t=15489 A0 noop critical=power(33%) energy=90
t=15497 A0 process critical=power(33%) energy=92
t=15519 A1 deposit critical=power(33%) energy=99
t=15528 A1 process critical=power(36%) energy=100
t=15535 A0 deposit critical=power(35%) energy=97
t=15542 A0 process critical=power(36%) energy=98
t=15565 A1 deposit critical=power(36%) energy=100
t=15575 A1 process critical=power(38%) energy=100
t=15582 A0 deposit critical=power(38%) energy=100
t=15586 A0 process critical=power(39%) energy=100
t=15615 A1 deposit critical=power(39%) energy=100
t=15616 A1 process critical=power(40%) energy=100
t=15628 A0 deposit critical=power(40%) energy=100
t=15633 A0 process critical=thermal(40%) energy=100
t=15647 A1 deposit critical=thermal(40%) energy=100
t=15672 A0 deposit critical=thermal(40%) energy=100
t=15817 A1 gather critical=thermal(40%) energy=100
t=15839 A0 gather critical=thermal(40%) energy=100
t=15848 A1 gather critical=thermal(40%) energy=99
t=15857 A0 gather critical=thermal(40%) energy=99
t=15880 A0 gather critical=thermal(39%) energy=98
t=16048 A1 noop critical=thermal(39%) energy=90
t=16061 A1 process critical=thermal(39%) energy=92
t=16085 A0 noop critical=thermal(39%) energy=90
t=16097 A0 process critical=thermal(39%) energy=92
t=16105 A1 deposit critical=thermal(39%) energy=98
t=16117 A1 process critical=thermal(40%) energy=100
t=16132 A0 deposit critical=thermal(40%) energy=97
t=16138 A0 process critical=power(40%) energy=97
t=16150 A1 deposit critical=power(40%) energy=100
t=16176 A0 deposit critical=power(40%) energy=100
t=16192 A0 process critical=power(39%) energy=100
t=16229 A0 deposit critical=power(39%) energy=100
t=16351 A1 gather critical=power(38%) energy=100
t=16375 A1 gather critical=power(38%) energy=100
t=16398 A1 gather critical=power(38%) energy=99
t=16417 A1 gather critical=power(38%) energy=99
t=16425 A0 gather critical=power(38%) energy=100
t=16443 A0 gather critical=power(38%) energy=100
t=16465 A0 gather critical=power(38%) energy=99
t=16484 A0 gather critical=power(38%) energy=99
t=16663 A1 noop critical=power(37%) energy=91
t=16669 A1 process critical=power(36%) energy=92
t=16708 A1 deposit critical=power(36%) energy=97
t=16716 A1 process critical=power(38%) energy=98
t=16738 A0 noop critical=power(38%) energy=91
t=16745 A0 process critical=power(38%) energy=92
t=16748 A1 deposit critical=power(38%) energy=100
t=16764 A1 process critical=power(39%) energy=100
t=16782 A0 deposit critical=power(39%) energy=97
t=16789 A0 process critical=power(40%) energy=98
t=16798 A1 deposit critical=power(40%) energy=100
t=16810 A1 process critical=power(41%) energy=100
t=16826 A0 deposit critical=power(41%) energy=100
t=16829 A0 process critical=thermal(41%) energy=100
t=16843 A1 deposit critical=thermal(41%) energy=100
t=16864 A0 deposit critical=thermal(41%) energy=100
t=16874 A0 process critical=thermal(41%) energy=100
t=16911 A0 deposit critical=thermal(41%) energy=100
t=17012 A1 gather critical=thermal(40%) energy=100
t=17031 A1 gather critical=thermal(40%) energy=99
t=17051 A1 gather critical=thermal(40%) energy=98
t=17070 A1 gather critical=thermal(40%) energy=97
t=17082 A0 gather critical=thermal(40%) energy=100
t=17106 A0 gather critical=thermal(40%) energy=99
t=17127 A0 gather critical=thermal(40%) energy=98
t=17151 A0 gather critical=thermal(40%) energy=97
t=17298 A1 noop critical=thermal(39%) energy=91
t=17311 A1 process critical=thermal(39%) energy=93
t=17349 A1 deposit critical=thermal(39%) energy=98
t=17356 A1 process critical=thermal(40%) energy=99
t=17372 A0 noop critical=thermal(40%) energy=91
t=17382 A0 process critical=thermal(40%) energy=92
t=17400 A1 deposit critical=thermal(40%) energy=100
t=17407 A1 process critical=thermal(41%) energy=100
t=17415 A0 deposit critical=thermal(41%) energy=97
t=17420 A0 process critical=power(41%) energy=97
t=17443 A1 deposit critical=power(41%) energy=100
t=17457 A1 process critical=power(41%) energy=100
t=17462 A0 deposit critical=power(41%) energy=100
t=17479 A0 process critical=power(41%) energy=100
t=17493 A1 deposit critical=power(40%) energy=100
t=17510 A0 deposit critical=power(40%) energy=100
t=17517 A0 process critical=power(40%) energy=100
t=17554 A0 deposit critical=power(40%) energy=100
t=17699 A1 gather critical=power(39%) energy=100
t=17722 A1 gather critical=power(39%) energy=100
t=17746 A1 gather critical=power(39%) energy=99
t=17754 A0 gather critical=power(39%) energy=100
t=17763 A1 gather critical=power(39%) energy=99
t=17780 A0 gather critical=power(39%) energy=100
t=17802 A0 gather critical=power(39%) energy=99
