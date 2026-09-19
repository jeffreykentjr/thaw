## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k4/s30_a1 controller=heuristic condition=heuristic_E133B50_k4 config=econ_m133_b50_1x arm=k4 K=4 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.09 cv=1.85 dispatches=718 log_steps=605 deposits(bin)=181
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9757 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=47 P=15 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=23 B=28 (OBS t=3500) I=100.0
t=5400 30% T=36 P=31 B=39 (OBS t=5500) I=100.0
t=7200 40% T=36 P=35 B=36 (OBS t=7001) I=100.0
t=9000 50% T=42 P=29 B=31 (OBS t=9001) I=100.0
t=10800 60% T=42 P=26 B=35 (OBS t=11000) I=100.0
t=12600 70% T=38 P=25 B=36 (OBS t=12500) I=100.0
t=14400 80% T=28 P=28 B=32 (OBS t=14503) I=100.0
t=16200 90% T=27 P=28 B=28 (OBS t=16004) I=100.0
t=18000 100% T=45 P=20 B=24 (OBS t=18002) I=100.0
t=1644 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-615 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=615-1473 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1473-2109 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2109-2976 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2976-3630 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3630-4474 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4474-4988 A0.C7 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=4988-5646 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5646-6229 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6229-6696 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6696-7351 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7351-7937 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7937-8575 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8575-9431 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9431-10090 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10090-10934 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=10934-11528 A0.C17 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=11528-12185 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12185-12837 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12837-13494 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13494-14138 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14138-14716 A0.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=14716-15308 A0.C23 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=15308-15835 A0.C24 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=15835-16354 A0.C25 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=16354-16994 A0.C26 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16994-17852 A0.C27 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=17852-18002 A0.C28 Z0>Z3 150t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=28 gathers/trip={0: 1, 1: 1, 2: 1, 3: 4, 4: 21} zone_lanes={'T': 22, 'B/T': 24, 'P': 53} mean_cycle=642t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 99, 'noop': 27, 'process': 99, 'deposit': 99}
t=23-627 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=627-1484 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1484-2141 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2141-3006 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3006-3654 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3654-4505 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4505-4968 A1.C7 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=4968-5617 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5617-6206 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6206-6790 A1.C10 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=6790-7638 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=7638-8102 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8102-8564 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8564-9038 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9038-9695 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9695-10352 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10352-11208 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=11208-11733 A1.C18 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11733-12220 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12220-12689 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12689-13164 A1.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13164-13804 A1.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13804-14276 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14276-14675 A1.C24 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=14675-15327 A1.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15327-15855 A1.C26 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=15855-16263 A1.C27 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=16263-16904 A1.C28 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16904-17747 A1.C29 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=17747-18002 A1.C30 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-18000 A1 SUMMARY cycles=30 gathers/trip={1: 9, 2: 3, 3: 1, 4: 17} zone_lanes={'T': 12, 'B/T': 24, 'P': 50} mean_cycle=599t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 86, 'noop': 29, 'process': 82, 'deposit': 82}

## E. EVENT LOG
t=0 E.1 warn: 7 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18002 E.2 end of metrics log outcome=win
t=17721-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17721 A1 deposit critical=power(45%) energy=100
t=17754 A0 deposit critical=power(45%) energy=100
t=17760 A0 process critical=power(45%) energy=100
t=17792 A0 deposit critical=power(44%) energy=100
t=17794 A0 process critical=power(44%) energy=100
t=17827 A0 deposit critical=power(44%) energy=100
t=17918 A1 gather critical=power(42%) energy=100
t=17936 A1 gather critical=power(42%) energy=100
t=17955 A1 gather critical=power(42%) energy=99
t=17972 A1 gather critical=power(41%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=62 {'move_to': 2, 'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=52 | per-agent A0:31 A1:31
t=1800-3600 log_steps=67 {'noop': 6, 'process': 23, 'deposit': 22, 'gather': 16} bin_action_starts=47 | per-agent A0:34 A1:33
t=3600-5400 log_steps=54 {'process': 14, 'deposit': 15, 'gather': 21, 'noop': 4} bin_action_starts=47 | per-agent A0:28 A1:26
t=5400-7200 log_steps=68 {'noop': 7, 'process': 21, 'deposit': 20, 'gather': 20} bin_action_starts=53 | per-agent A0:32 A1:36
t=7200-9000 log_steps=57 {'deposit': 18, 'process': 18, 'noop': 6, 'gather': 15} bin_action_starts=45 | per-agent A0:37 A1:20
t=9000-10800 log_steps=59 {'deposit': 17, 'gather': 20, 'noop': 5, 'process': 17} bin_action_starts=47 | per-agent A0:28 A1:31
t=10800-12600 log_steps=55 {'deposit': 18, 'process': 17, 'noop': 5, 'gather': 15} bin_action_starts=44 | per-agent A0:34 A1:21
t=12600-14400 log_steps=63 {'noop': 7, 'process': 19, 'deposit': 19, 'gather': 18} bin_action_starts=50 | per-agent A0:39 A1:24
t=14400-16200 log_steps=54 {'gather': 16, 'noop': 6, 'process': 16, 'deposit': 16} bin_action_starts=45 | per-agent A0:29 A1:25
t=16200-18000 log_steps=66 {'noop': 6, 'process': 20, 'deposit': 20, 'gather': 20} bin_action_starts=51 | per-agent A0:33 A1:33
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:2 3000:1 4000:2 5000:3 6000:1 7000:2 10000:2 14000:2 15000:1 16000:2 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 19/185

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=3 A1 move_to critical=thermal(40%) energy=100
t=164 A0 gather critical=thermal(38%) energy=100
t=167 A1 gather critical=thermal(38%) energy=100
t=181 A0 gather critical=thermal(38%) energy=99
t=184 A1 gather critical=thermal(38%) energy=99
t=202 A0 gather critical=thermal(38%) energy=98
t=203 A1 gather critical=thermal(38%) energy=98
t=224 A0 gather critical=thermal(38%) energy=97
t=230 A1 gather critical=thermal(38%) energy=97
t=435 A0 noop critical=thermal(36%) energy=90
t=442 A1 noop critical=thermal(36%) energy=90
t=444 A0 process critical=thermal(36%) energy=92
t=449 A1 process critical=thermal(36%) energy=91
t=477 A0 deposit critical=thermal(35%) energy=96
t=481 A0 process critical=biofilter(38%) energy=97
t=482 A1 deposit critical=biofilter(38%) energy=95
t=483 A1 process critical=biofilter(38%) energy=96
t=515 A0 deposit critical=biofilter(38%) energy=100
t=521 A1 deposit critical=biofilter(38%) energy=100
t=526 A0 process critical=biofilter(38%) energy=100
t=531 A1 process critical=biofilter(38%) energy=100
t=559 A0 deposit critical=biofilter(37%) energy=100
t=561 A0 process critical=biofilter(37%) energy=100
t=565 A1 deposit critical=biofilter(37%) energy=100
t=566 A1 process critical=biofilter(37%) energy=100
t=592 A0 deposit critical=biofilter(37%) energy=100
t=601 A1 deposit critical=biofilter(37%) energy=100
t=869 A0 gather critical=power(36%) energy=100
t=877 A1 gather critical=power(36%) energy=100
t=889 A0 gather critical=power(35%) energy=99
t=893 A1 gather critical=power(35%) energy=99
t=905 A0 gather critical=power(35%) energy=99
t=909 A1 gather critical=power(35%) energy=99
t=921 A0 gather critical=power(35%) energy=98
t=927 A1 gather critical=power(35%) energy=98
t=1297 A0 noop critical=power(29%) energy=91
t=1300 A1 noop critical=power(29%) energy=90
t=1306 A0 process critical=power(29%) energy=92
t=1308 A1 process critical=power(29%) energy=91
t=1339 A0 deposit critical=power(28%) energy=96
t=1344 A1 deposit critical=power(28%) energy=96
t=1347 A0 process critical=power(28%) energy=98
t=1352 A1 process critical=power(28%) energy=97
t=1378 A0 deposit critical=power(27%) energy=100
t=1379 A0 process critical=power(27%) energy=100
t=1386 A1 deposit critical=power(27%) energy=100
t=1388 A1 process critical=power(27%) energy=100
t=1412 A0 deposit critical=power(27%) energy=100
t=1416 A0 process critical=power(27%) energy=100
t=1423 A1 deposit critical=power(27%) energy=100
t=1428 A1 process critical=power(27%) energy=100
t=1450 A0 deposit critical=power(26%) energy=100
t=1459 A1 deposit critical=power(26%) energy=100
t=1644 A0 gather critical=power(23%) energy=100
t=1659 A1 gather critical=power(23%) energy=100
t=1663 A0 gather critical=power(23%) energy=100
t=1676 A1 gather critical=power(23%) energy=100
t=1680 A0 gather critical=power(22%) energy=99
t=1695 A1 gather critical=power(22%) energy=99
t=1699 A0 gather critical=power(22%) energy=99
t=1715 A1 gather critical=power(22%) energy=99
t=1947 A0 noop critical=power(18%) energy=91
t=1948 A0 process critical=power(18%) energy=91
t=1960 A1 noop critical=power(18%) energy=90
t=1961 A1 process critical=power(18%) energy=91
t=1980 A0 deposit critical=power(18%) energy=95
t=1983 A0 process critical=power(23%) energy=95
t=1994 A1 deposit critical=power(23%) energy=95
t=1998 A1 process critical=power(29%) energy=95
t=2017 A0 deposit critical=power(29%) energy=100
t=2018 A0 process critical=biofilter(31%) energy=100
t=2037 A1 deposit critical=biofilter(31%) energy=100
t=2046 A1 process critical=biofilter(31%) energy=100
t=2051 A0 deposit critical=biofilter(31%) energy=100
t=2053 A0 process critical=biofilter(31%) energy=100
t=2077 A1 deposit critical=biofilter(30%) energy=100
t=2082 A1 process critical=biofilter(30%) energy=100
t=2087 A0 deposit critical=biofilter(30%) energy=100
t=2115 A1 deposit critical=biofilter(30%) energy=100
t=2359 A0 gather critical=biofilter(29%) energy=100
t=2375 A0 gather critical=biofilter(29%) energy=99
t=2395 A1 gather critical=biofilter(29%) energy=100
t=2396 A0 gather critical=biofilter(29%) energy=99
t=2416 A1 gather critical=biofilter(29%) energy=99
t=2420 A0 gather critical=biofilter(29%) energy=98
t=2437 A1 gather critical=biofilter(29%) energy=99
t=2459 A1 gather critical=biofilter(29%) energy=98
t=2787 A0 noop critical=biofilter(27%) energy=90
t=2794 A0 process critical=biofilter(27%) energy=91
t=2827 A1 noop critical=biofilter(27%) energy=91
t=2836 A0 deposit critical=biofilter(27%) energy=97
t=2839 A1 process critical=biofilter(31%) energy=92
t=2842 A0 process critical=biofilter(31%) energy=98
t=2870 A1 deposit critical=biofilter(31%) energy=96
t=2875 A1 process critical=biofilter(35%) energy=97
t=2879 A0 deposit critical=biofilter(35%) energy=100
t=2883 A0 process critical=biofilter(39%) energy=100
t=2906 A1 deposit critical=biofilter(39%) energy=100
t=2912 A1 process critical=biofilter(43%) energy=100
t=2915 A0 deposit critical=biofilter(43%) energy=100
t=2920 A0 process critical=biofilter(47%) energy=100
t=2945 A1 deposit critical=biofilter(46%) energy=100
t=2950 A1 process critical=power(50%) energy=100
t=2953 A0 deposit critical=power(50%) energy=100
t=2983 A1 deposit critical=power(49%) energy=100
t=3147 A0 gather critical=power(46%) energy=100
t=3166 A0 gather critical=power(46%) energy=100
t=3180 A1 gather critical=power(46%) energy=100
t=3185 A0 gather critical=power(46%) energy=99
t=3199 A1 gather critical=power(46%) energy=100
t=3202 A0 gather critical=power(45%) energy=99
t=3216 A1 gather critical=power(45%) energy=99
t=3234 A1 gather critical=power(45%) energy=99
t=3447 A0 noop critical=power(41%) energy=90
t=3452 A0 process critical=power(41%) energy=91
t=3480 A1 noop critical=power(41%) energy=91
t=3482 A1 process critical=power(41%) energy=91
t=3488 A0 deposit critical=power(41%) energy=96
t=3494 A0 process critical=power(47%) energy=97
t=3515 A1 deposit critical=power(46%) energy=95
t=3521 A1 process critical=power(52%) energy=96
t=3527 A0 deposit critical=power(52%) energy=100
t=3529 A0 process critical=biofilter(56%) energy=100
t=3554 A1 deposit critical=biofilter(56%) energy=100
t=3561 A1 process critical=biofilter(56%) energy=100
t=3563 A0 deposit critical=biofilter(56%) energy=100
t=3567 A0 process critical=biofilter(56%) energy=100
t=3595 A1 deposit critical=biofilter(55%) energy=100
t=3600 A1 process critical=biofilter(55%) energy=100
t=3605 A0 deposit critical=biofilter(55%) energy=100
t=3631 A1 deposit critical=biofilter(55%) energy=100
t=3880 A0 gather critical=biofilter(54%) energy=100
t=3897 A0 gather critical=biofilter(54%) energy=99
t=3906 A1 gather critical=biofilter(54%) energy=100
t=3914 A0 gather critical=biofilter(54%) energy=99
t=3922 A1 gather critical=biofilter(54%) energy=99
t=3931 A0 gather critical=biofilter(54%) energy=98
t=3938 A1 gather critical=biofilter(54%) energy=99
t=3959 A1 gather critical=biofilter(54%) energy=98
t=4298 A0 noop critical=biofilter(52%) energy=90
t=4302 A0 process critical=biofilter(52%) energy=91
t=4326 A1 noop critical=biofilter(52%) energy=90
t=4330 A1 process critical=biofilter(52%) energy=91
t=4339 A0 deposit critical=biofilter(52%) energy=96
t=4341 A0 process critical=biofilter(56%) energy=96
t=4362 A1 deposit critical=biofilter(56%) energy=95
t=4366 A1 process critical=biofilter(60%) energy=96
t=4374 A0 deposit critical=biofilter(60%) energy=100
t=4377 A0 process critical=biofilter(64%) energy=100
t=4398 A1 deposit critical=biofilter(64%) energy=100
t=4401 A1 process critical=biofilter(68%) energy=100
t=4409 A0 deposit critical=biofilter(68%) energy=100
t=4413 A0 process critical=thermal(70%) energy=100
t=4440 A1 deposit critical=thermal(70%) energy=100
t=4443 A1 process critical=thermal(70%) energy=100
t=4448 A0 deposit critical=thermal(70%) energy=100
t=4481 A1 deposit critical=thermal(70%) energy=100
t=4616 A0 gather critical=thermal(68%) energy=100
t=4633 A0 gather critical=thermal(68%) energy=99
t=4646 A1 gather critical=thermal(68%) energy=100
t=4652 A0 gather critical=thermal(68%) energy=98
t=4663 A1 gather critical=thermal(68%) energy=99
t=4860 A0 noop critical=thermal(66%) energy=91
t=4862 A1 noop critical=thermal(66%) energy=90
t=4865 A0 process critical=thermal(66%) energy=91
t=4869 A1 process critical=thermal(66%) energy=91
t=4896 A0 deposit critical=thermal(66%) energy=95
t=4900 A0 process critical=power(66%) energy=96
t=4901 A1 deposit critical=power(66%) energy=95
t=4907 A1 process critical=power(66%) energy=96
t=4931 A0 deposit critical=power(65%) energy=100
t=4932 A0 process critical=power(65%) energy=100
t=4943 A1 deposit critical=power(65%) energy=100
t=4964 A0 deposit critical=power(65%) energy=100
t=5139 A1 gather critical=power(62%) energy=100
t=5157 A1 gather critical=power(61%) energy=100
t=5163 A0 gather critical=power(61%) energy=100
t=5177 A1 gather critical=power(61%) energy=99
t=5182 A0 gather critical=power(61%) energy=100
t=5197 A1 gather critical=power(61%) energy=99
t=5201 A0 gather critical=power(61%) energy=99
t=5219 A0 gather critical=power(60%) energy=99
t=5447 A1 noop critical=power(57%) energy=91
t=5451 A1 process critical=power(57%) energy=92
t=5464 A0 noop critical=power(56%) energy=91
t=5470 A0 process critical=power(56%) energy=91
t=5484 A1 deposit critical=power(56%) energy=96
t=5485 A1 process critical=power(62%) energy=96
t=5504 A0 deposit critical=power(62%) energy=96
t=5511 A0 process critical=power(66%) energy=97
t=5517 A1 deposit critical=power(66%) energy=100
t=5523 A1 process critical=thermal(71%) energy=100
t=5545 A0 deposit critical=power(71%) energy=100
t=5549 A0 process critical=thermal(71%) energy=100
t=5554 A1 deposit critical=thermal(71%) energy=100
t=5560 A1 process critical=thermal(71%) energy=100
t=5580 A0 deposit critical=thermal(71%) energy=100
t=5585 A0 process critical=thermal(71%) energy=100
t=5591 A1 deposit critical=thermal(71%) energy=100
t=5621 A0 deposit critical=thermal(70%) energy=100
t=5761 A1 gather critical=thermal(69%) energy=100
t=5780 A1 gather critical=thermal(69%) energy=99
t=5792 A0 gather critical=thermal(69%) energy=100
t=5797 A1 gather critical=thermal(69%) energy=98
t=5811 A0 gather critical=thermal(68%) energy=99
t=5814 A1 gather critical=thermal(68%) energy=97
t=5831 A0 gather critical=thermal(68%) energy=98
t=5849 A0 gather critical=thermal(68%) energy=97
t=6030 A1 noop critical=thermal(66%) energy=90
t=6033 A1 process critical=thermal(66%) energy=91
t=6062 A0 noop critical=thermal(66%) energy=90
t=6066 A0 process critical=thermal(66%) energy=91
t=6067 A1 deposit critical=thermal(66%) energy=95
t=6070 A1 process critical=thermal(68%) energy=95
t=6099 A0 deposit critical=thermal(68%) energy=95
t=6103 A0 process critical=thermal(70%) energy=96
t=6106 A1 deposit critical=thermal(70%) energy=100
t=6112 A1 process critical=thermal(71%) energy=100
t=6135 A0 deposit critical=thermal(71%) energy=100
t=6138 A0 process critical=power(71%) energy=100
t=6144 A1 deposit critical=power(71%) energy=100
t=6150 A1 process critical=power(71%) energy=100
t=6169 A0 deposit critical=power(71%) energy=100
t=6171 A0 process critical=power(71%) energy=100
t=6181 A1 deposit critical=power(71%) energy=100
t=6205 A0 deposit critical=power(70%) energy=100
t=6381 A1 gather critical=power(67%) energy=100
t=6398 A1 gather critical=power(67%) energy=100
t=6400 A0 gather critical=power(67%) energy=100
t=6415 A1 gather critical=power(67%) energy=99
t=6635 A0 noop critical=power(63%) energy=90
t=6636 A0 process critical=power(63%) energy=90
t=6656 A1 noop critical=power(63%) energy=90
t=6662 A1 process critical=power(63%) energy=91
t=6669 A0 deposit critical=power(63%) energy=95
t=6697 A1 deposit critical=power(64%) energy=96
t=6700 A1 process critical=power(70%) energy=96
t=6733 A1 deposit critical=power(70%) energy=100
t=6734 A1 process critical=power(72%) energy=100
t=6765 A1 deposit critical=power(71%) energy=100
t=6869 A0 gather critical=power(71%) energy=100
t=6893 A0 gather critical=power(71%) energy=100
t=6910 A0 gather critical=power(71%) energy=99
t=6929 A0 gather critical=power(70%) energy=99
t=7043 A1 gather critical=power(68%) energy=100
t=7060 A1 gather critical=power(68%) energy=99
t=7079 A1 gather critical=power(68%) energy=99
t=7095 A1 gather critical=power(68%) energy=98
t=7171 A0 noop critical=power(66%) energy=90
t=7179 A0 process critical=power(66%) energy=91
t=7211 A0 deposit critical=power(66%) energy=95
t=7212 A0 process critical=power(68%) energy=96
t=7247 A0 deposit critical=power(67%) energy=100
t=7254 A0 process critical=power(69%) energy=100
t=7286 A0 deposit critical=power(69%) energy=100
t=7290 A0 process critical=thermal(70%) energy=100
t=7323 A0 deposit critical=thermal(69%) energy=100
t=7466 A1 noop critical=thermal(68%) energy=90
t=7469 A1 process critical=thermal(68%) energy=91
t=7499 A0 gather critical=thermal(68%) energy=100
t=7504 A1 deposit critical=thermal(68%) energy=95
t=7506 A1 process critical=power(69%) energy=96
t=7516 A0 gather critical=power(69%) energy=99
t=7534 A0 gather critical=power(68%) energy=98
t=7541 A1 deposit critical=power(68%) energy=100
t=7543 A1 process critical=power(68%) energy=100
t=7552 A0 gather critical=power(68%) energy=97
t=7576 A1 deposit critical=power(68%) energy=100
t=7579 A1 process critical=power(68%) energy=100
t=7614 A1 deposit critical=power(67%) energy=100
t=7762 A0 noop critical=power(65%) energy=90
t=7769 A0 process critical=power(65%) energy=91
t=7800 A0 deposit critical=power(64%) energy=95
t=7804 A0 process critical=power(64%) energy=96
t=7809 A1 gather critical=power(64%) energy=100
t=7840 A0 deposit critical=power(63%) energy=100
t=7844 A0 process critical=power(63%) energy=100
t=7877 A0 deposit critical=power(63%) energy=100
t=7881 A0 process critical=power(63%) energy=100
t=7914 A0 deposit critical=power(62%) energy=100
t=8044 A1 noop critical=power(60%) energy=90
t=8048 A1 process critical=power(60%) energy=91
t=8079 A1 deposit critical=power(59%) energy=95
t=8108 A0 gather critical=power(63%) energy=100
t=8128 A0 gather critical=power(63%) energy=100
t=8146 A0 gather critical=power(62%) energy=99
t=8166 A0 gather critical=power(62%) energy=99
t=8273 A1 gather critical=power(60%) energy=100
t=8409 A0 noop critical=power(58%) energy=90
t=8413 A0 process critical=power(58%) energy=91
t=8444 A0 deposit critical=power(58%) energy=95
t=8445 A0 process critical=power(59%) energy=95
t=8480 A0 deposit critical=power(59%) energy=100
t=8486 A0 process critical=power(61%) energy=100
t=8508 A1 noop critical=power(60%) energy=90
t=8509 A1 process critical=power(60%) energy=90
t=8517 A0 deposit critical=power(60%) energy=100
t=8520 A0 process critical=power(62%) energy=100
t=8541 A1 deposit critical=power(62%) energy=95
t=8552 A0 deposit critical=power(64%) energy=100
t=8742 A1 gather critical=power(63%) energy=100
t=8827 A0 gather critical=power(61%) energy=100
t=8845 A0 gather critical=power(61%) energy=99
t=8864 A0 gather critical=power(61%) energy=99
t=8882 A0 gather critical=power(60%) energy=98
t=8981 A1 noop critical=power(59%) energy=91
t=8985 A1 process critical=power(59%) energy=91
t=9017 A1 deposit critical=power(58%) energy=96
t=9209 A1 gather critical=power(57%) energy=100
t=9226 A1 gather critical=power(57%) energy=100
t=9244 A1 gather critical=power(56%) energy=99
t=9254 A0 noop critical=power(56%) energy=90
t=9260 A0 process critical=power(56%) energy=91
t=9264 A1 gather critical=power(56%) energy=99
t=9293 A0 deposit critical=power(56%) energy=95
t=9296 A0 process critical=power(56%) energy=96
t=9332 A0 deposit critical=power(55%) energy=100
t=9335 A0 process critical=power(55%) energy=100
t=9368 A0 deposit critical=power(54%) energy=100
t=9374 A0 process critical=power(54%) energy=100
t=9408 A0 deposit critical=power(54%) energy=100
t=9517 A1 noop critical=power(52%) energy=90
t=9518 A1 process critical=power(52%) energy=91
t=9556 A1 deposit critical=power(51%) energy=96
t=9561 A1 process critical=power(53%) energy=96
t=9595 A1 deposit critical=power(53%) energy=100
t=9597 A1 process critical=power(55%) energy=100
t=9607 A0 gather critical=power(54%) energy=100
t=9627 A0 gather critical=power(54%) energy=100
t=9630 A1 deposit critical=power(54%) energy=100
t=9633 A1 process critical=power(56%) energy=100
t=9645 A0 gather critical=power(56%) energy=99
t=9665 A0 gather critical=power(55%) energy=99
t=9669 A1 deposit critical=power(55%) energy=100
t=9866 A1 gather critical=power(54%) energy=100
t=9884 A1 gather critical=power(54%) energy=100
t=9901 A1 gather critical=power(54%) energy=99
t=9914 A0 noop critical=power(53%) energy=91
t=9919 A0 process critical=power(53%) energy=91
t=9924 A1 gather critical=power(53%) energy=99
t=9956 A0 deposit critical=power(53%) energy=96
t=9961 A0 process critical=power(55%) energy=97
t=9992 A0 deposit critical=power(54%) energy=100
t=9998 A0 process critical=power(56%) energy=100
t=10029 A0 deposit critical=power(56%) energy=100
t=10035 A0 process critical=power(57%) energy=100
t=10066 A0 deposit critical=power(57%) energy=100
t=10173 A1 noop critical=power(57%) energy=91
t=10178 A1 process critical=power(57%) energy=92
t=10210 A1 deposit critical=power(57%) energy=96
t=10218 A1 process critical=biofilter(57%) energy=97
t=10251 A1 deposit critical=biofilter(57%) energy=100
t=10256 A1 process critical=biofilter(57%) energy=100
t=10288 A1 deposit critical=biofilter(57%) energy=100
t=10294 A1 process critical=biofilter(57%) energy=100
t=10328 A1 deposit critical=biofilter(56%) energy=100
t=10341 A0 gather critical=biofilter(56%) energy=100
t=10358 A0 gather critical=biofilter(56%) energy=99
t=10375 A0 gather critical=biofilter(56%) energy=99
t=10394 A0 gather critical=biofilter(56%) energy=98
t=10604 A1 gather critical=biofilter(55%) energy=100
t=10623 A1 gather critical=biofilter(55%) energy=99
t=10640 A1 gather critical=biofilter(55%) energy=99
t=10656 A1 gather critical=biofilter(55%) energy=98
t=10763 A0 noop critical=biofilter(54%) energy=91
t=10770 A0 process critical=biofilter(54%) energy=92
t=10803 A0 deposit critical=biofilter(54%) energy=96
t=10807 A0 process critical=power(55%) energy=96
t=10838 A0 deposit critical=power(54%) energy=100
t=10842 A0 process critical=power(54%) energy=100
t=10873 A0 deposit critical=power(54%) energy=100
t=10875 A0 process critical=power(54%) energy=100
t=10907 A0 deposit critical=power(53%) energy=100
t=11031 A1 noop critical=power(51%) energy=92
t=11035 A1 process critical=power(51%) energy=92
t=11066 A1 deposit critical=power(51%) energy=96
t=11070 A1 process critical=power(50%) energy=97
t=11103 A1 deposit critical=power(50%) energy=100
t=11108 A1 process critical=power(50%) energy=100
t=11115 A0 gather critical=power(50%) energy=100
t=11133 A0 gather critical=power(49%) energy=100
t=11141 A1 deposit critical=power(49%) energy=100
t=11146 A1 process critical=power(49%) energy=100
t=11153 A0 gather critical=power(49%) energy=99
t=11181 A1 deposit critical=power(49%) energy=100
t=11382 A1 gather critical=power(45%) energy=100
t=11394 A0 noop critical=power(45%) energy=90
t=11395 A0 process critical=power(45%) energy=91
t=11402 A1 gather critical=power(45%) energy=100
t=11426 A0 deposit critical=power(45%) energy=95
t=11431 A0 process critical=power(51%) energy=95
t=11462 A0 deposit critical=power(50%) energy=99
t=11468 A0 process critical=power(52%) energy=100
t=11503 A0 deposit critical=power(51%) energy=100
t=11639 A1 noop critical=power(51%) energy=90
t=11643 A1 process critical=power(51%) energy=91
t=11677 A1 deposit critical=power(50%) energy=95
t=11680 A1 process critical=power(52%) energy=96
t=11699 A0 gather critical=power(52%) energy=100
t=11712 A1 deposit critical=power(52%) energy=100
t=11719 A0 gather critical=power(54%) energy=100
t=11738 A0 gather critical=power(53%) energy=99
t=11759 A0 gather critical=power(53%) energy=99
t=11908 A1 gather critical=power(51%) energy=100
t=12003 A0 noop critical=power(49%) energy=90
t=12005 A0 process critical=power(49%) energy=91
t=12038 A0 deposit critical=power(49%) energy=95
t=12040 A0 process critical=power(51%) energy=95
t=12075 A0 deposit critical=power(50%) energy=100
t=12079 A0 process critical=power(52%) energy=100
t=12110 A0 deposit critical=power(51%) energy=100
t=12115 A0 process critical=power(53%) energy=100
t=12145 A1 noop critical=power(53%) energy=91
t=12155 A0 deposit critical=power(53%) energy=100
t=12162 A1 process critical=power(55%) energy=93
t=12194 A1 deposit critical=power(54%) energy=97
t=12360 A0 gather critical=power(53%) energy=100
t=12379 A0 gather critical=power(53%) energy=100
t=12393 A1 gather critical=power(53%) energy=100
t=12396 A0 gather critical=power(53%) energy=99
t=12415 A0 gather critical=power(52%) energy=99
t=12630 A1 noop critical=power(49%) energy=91
t=12636 A1 process critical=power(49%) energy=91
t=12660 A0 noop critical=power(48%) energy=90
t=12664 A0 process critical=power(48%) energy=91
t=12667 A1 deposit critical=power(48%) energy=95
t=12696 A0 deposit critical=power(50%) energy=95
t=12700 A0 process critical=power(52%) energy=96
t=12731 A0 deposit critical=power(51%) energy=100
t=12737 A0 process critical=power(53%) energy=100
t=12773 A0 deposit critical=power(53%) energy=100
t=12778 A0 process critical=power(54%) energy=100
t=12813 A0 deposit critical=power(54%) energy=100
t=12862 A1 gather critical=power(55%) energy=100
t=13010 A0 gather critical=power(53%) energy=100
t=13028 A0 gather critical=power(52%) energy=100
t=13045 A0 gather critical=power(52%) energy=99
t=13065 A0 gather critical=power(52%) energy=99
t=13101 A1 noop critical=power(51%) energy=91
t=13107 A1 process critical=power(51%) energy=92
t=13141 A1 deposit critical=power(50%) energy=96
t=13310 A0 noop critical=power(50%) energy=91
t=13316 A0 process critical=power(50%) energy=92
t=13335 A1 gather critical=power(49%) energy=100
t=13348 A0 deposit critical=power(49%) energy=96
t=13350 A0 process critical=power(51%) energy=96
t=13352 A1 gather critical=power(51%) energy=100
t=13369 A1 gather critical=power(51%) energy=99
t=13385 A0 deposit critical=power(50%) energy=100
t=13392 A1 gather critical=power(52%) energy=99
t=13396 A0 process critical=power(52%) energy=100
t=13427 A0 deposit critical=power(52%) energy=100
t=13430 A0 process critical=power(54%) energy=100
t=13468 A0 deposit critical=power(53%) energy=100
t=13635 A1 noop critical=power(52%) energy=90
t=13639 A1 process critical=power(52%) energy=91
t=13665 A0 gather critical=power(52%) energy=100
t=13671 A1 deposit critical=power(52%) energy=95
t=13675 A1 process critical=power(54%) energy=96
t=13684 A0 gather critical=power(54%) energy=100
t=13704 A0 gather critical=power(53%) energy=99
t=13707 A1 deposit critical=power(53%) energy=100
t=13712 A1 process critical=power(55%) energy=100
t=13724 A0 gather critical=power(55%) energy=99
t=13743 A1 deposit critical=power(55%) energy=100
t=13747 A1 process critical=power(57%) energy=100
t=13779 A1 deposit critical=power(56%) energy=100
t=13965 A0 noop critical=power(55%) energy=90
t=13968 A0 process critical=power(55%) energy=91
t=13977 A1 gather critical=power(55%) energy=100
t=14000 A0 deposit critical=power(54%) energy=95
t=14004 A0 process critical=power(56%) energy=95
t=14039 A0 deposit critical=power(56%) energy=100
t=14044 A0 process critical=power(58%) energy=100
t=14078 A0 deposit critical=power(57%) energy=100
t=14083 A0 process critical=power(59%) energy=100
t=14114 A0 deposit critical=power(59%) energy=100
t=14212 A1 noop critical=thermal(58%) energy=90
t=14216 A1 process critical=thermal(58%) energy=91
t=14250 A1 deposit critical=thermal(58%) energy=95
t=14279 A0 gather critical=thermal(57%) energy=100
t=14298 A0 gather critical=thermal(57%) energy=99
t=14316 A0 gather critical=thermal(57%) energy=98
t=14334 A0 gather critical=thermal(57%) energy=97
t=14418 A1 gather critical=thermal(56%) energy=100
t=14548 A0 noop critical=thermal(55%) energy=90
t=14551 A0 process critical=thermal(55%) energy=91
t=14582 A0 deposit critical=thermal(54%) energy=95
t=14583 A0 process critical=power(55%) energy=95
t=14612 A1 noop critical=power(54%) energy=90
t=14616 A1 process critical=power(54%) energy=91
t=14618 A0 deposit critical=power(54%) energy=100
t=14619 A0 process critical=power(54%) energy=100
t=14650 A1 deposit critical=power(54%) energy=95
t=14652 A0 deposit critical=power(54%) energy=100
t=14661 A0 process critical=power(54%) energy=100
t=14692 A0 deposit critical=power(53%) energy=100
t=14849 A1 gather critical=power(50%) energy=100
t=14870 A1 gather critical=power(50%) energy=100
t=14889 A1 gather critical=power(50%) energy=99
t=14892 A0 gather critical=power(50%) energy=100
t=14906 A1 gather critical=power(50%) energy=99
t=14911 A0 gather critical=power(49%) energy=100
t=14931 A0 gather critical=power(49%) energy=99
t=15149 A1 noop critical=power(46%) energy=90
t=15153 A1 process critical=power(45%) energy=91
t=15171 A0 noop critical=power(45%) energy=90
t=15174 A0 process critical=power(45%) energy=91
t=15186 A1 deposit critical=power(45%) energy=95
t=15192 A1 process critical=power(49%) energy=96
t=15207 A0 deposit critical=power(49%) energy=95
t=15210 A0 process critical=power(51%) energy=96
t=15227 A1 deposit critical=power(50%) energy=100
t=15233 A1 process critical=power(52%) energy=100
t=15243 A0 deposit critical=power(52%) energy=100
t=15248 A0 process critical=power(54%) energy=100
t=15265 A1 deposit critical=power(54%) energy=100
t=15269 A1 process critical=power(56%) energy=100
t=15281 A0 deposit critical=power(55%) energy=100
t=15301 A1 deposit critical=power(57%) energy=100
t=15479 A0 gather critical=power(56%) energy=100
t=15496 A0 gather critical=power(56%) energy=100
t=15500 A1 gather critical=power(56%) energy=100
t=15521 A1 gather critical=power(55%) energy=100
t=15739 A0 noop critical=power(52%) energy=90
t=15742 A0 process critical=power(52%) energy=91
t=15760 A1 noop critical=power(52%) energy=90
t=15764 A1 process critical=power(51%) energy=91
t=15774 A0 deposit critical=power(51%) energy=95
t=15776 A0 process critical=power(53%) energy=95
t=15795 A1 deposit critical=power(53%) energy=95
t=15798 A1 process critical=power(55%) energy=96
t=15811 A0 deposit critical=power(55%) energy=100
t=15830 A1 deposit critical=thermal(56%) energy=100
t=15979 A0 gather critical=thermal(54%) energy=100
t=15998 A0 gather critical=thermal(54%) energy=99
t=16004 A1 gather critical=thermal(54%) energy=100
t=16017 A0 gather critical=thermal(54%) energy=98
t=16202 A1 noop critical=thermal(52%) energy=91
t=16206 A1 process critical=thermal(52%) energy=91
t=16224 A0 noop critical=thermal(52%) energy=91
t=16227 A0 process critical=thermal(52%) energy=91
t=16238 A1 deposit critical=power(52%) energy=96
t=16260 A0 deposit critical=power(51%) energy=95
t=16261 A0 process critical=power(51%) energy=95
t=16292 A0 deposit critical=power(51%) energy=99
t=16293 A0 process critical=power(51%) energy=100
t=16326 A0 deposit critical=power(50%) energy=100
t=16436 A1 gather critical=power(48%) energy=100
t=16455 A1 gather critical=power(48%) energy=100
t=16473 A1 gather critical=power(48%) energy=99
t=16492 A1 gather critical=power(48%) energy=99
t=16530 A0 gather critical=power(47%) energy=100
t=16550 A0 gather critical=power(47%) energy=100
t=16571 A0 gather critical=power(46%) energy=99
t=16588 A0 gather critical=power(46%) energy=99
t=16737 A1 noop critical=power(44%) energy=91
t=16741 A1 process critical=power(43%) energy=91
t=16773 A1 deposit critical=power(43%) energy=95
t=16776 A1 process critical=power(47%) energy=96
t=16808 A1 deposit critical=power(46%) energy=100
t=16812 A1 process critical=power(48%) energy=100
t=16831 A0 noop critical=power(48%) energy=90
t=16836 A0 process critical=power(48%) energy=91
t=16846 A1 deposit critical=power(48%) energy=100
t=16850 A1 process critical=power(50%) energy=100
t=16867 A0 deposit critical=power(49%) energy=95
t=16869 A0 process critical=power(51%) energy=95
t=16881 A1 deposit critical=power(51%) energy=100
t=16900 A0 deposit critical=biofilter(52%) energy=99
t=16903 A0 process critical=biofilter(52%) energy=100
t=16937 A0 deposit critical=biofilter(52%) energy=100
t=16941 A0 process critical=biofilter(52%) energy=100
t=16972 A0 deposit critical=biofilter(52%) energy=100
t=17155 A1 gather critical=thermal(51%) energy=100
t=17177 A1 gather critical=thermal(50%) energy=99
t=17193 A1 gather critical=thermal(50%) energy=99
t=17209 A1 gather critical=thermal(50%) energy=98
t=17245 A0 gather critical=thermal(50%) energy=100
t=17262 A0 gather critical=thermal(49%) energy=99
t=17279 A0 gather critical=thermal(49%) energy=99
t=17297 A0 gather critical=thermal(49%) energy=98
t=17579 A1 noop critical=thermal(46%) energy=90
t=17581 A1 process critical=thermal(46%) energy=91
t=17612 A1 deposit critical=thermal(46%) energy=95
t=17617 A1 process critical=power(47%) energy=95
t=17648 A1 deposit critical=power(47%) energy=99
t=17650 A1 process critical=power(47%) energy=100
t=17670 A0 noop critical=power(46%) energy=90
t=17675 A0 process critical=power(46%) energy=91
t=17683 A1 deposit critical=power(46%) energy=100
t=17686 A1 process critical=power(46%) energy=100
t=17711 A0 deposit critical=power(46%) energy=96
t=17718 A0 process critical=power(45%) energy=97
t=17721 A1 deposit critical=power(45%) energy=100
t=17754 A0 deposit critical=power(45%) energy=100
t=17760 A0 process critical=power(45%) energy=100
t=17792 A0 deposit critical=power(44%) energy=100
t=17794 A0 process critical=power(44%) energy=100
t=17827 A0 deposit critical=power(44%) energy=100
t=17918 A1 gather critical=power(42%) energy=100
t=17936 A1 gather critical=power(42%) energy=100
t=17955 A1 gather critical=power(42%) energy=99
t=17972 A1 gather critical=power(41%) energy=99
