## H. HEADER
t=0-12848 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E160S130B50_k8/s2_a1 controller=heuristic_cw condition=heuristic_cw_E160S130B50_k8 config=econ_m160_s130_b50_1x arm=k8 K=8 jitter_cv=0.0 seed=2
t=0-12848 outcome=loss survival=12848/18000 realized_gap=33.90 cv=2.22 dispatches=368 log_steps=294 deposits(bin)=84
t=0-12848 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-12848 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12848 digest_version=1.1 est_tokens=5492 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=5 B=14 (OBS t=2001) I=100.0
t=3600 20% T=39 P=15 B=26 (OBS t=3505) I=100.0
t=5400 30% T=27 P=19 B=37 (OBS t=5505) I=100.0
t=7200 40% T=24 P=28 B=33 (OBS t=7001) I=100.0
t=9000 50% T=18 P=18 B=27 (OBS t=9001) I=100.0
t=10800 60% T=8 P=7 B=22 (OBS t=11001) I=100.0
t=12600 70% T=1 P=0 B=17 (OBS t=12505) I=79.8
t=1521 power first <= 25% (controller critical= readout)
t=2281 power first <= 10% (controller critical= readout)
t=2729 biofilter first <= 25% (controller critical= readout)
t=12177 power first <= 0% (controller critical= readout)
t=12196 integrity first < 100 (99.90)
t=12848 integrity floor 0.00
t=12848 DEATH killing lane (last critical readout): power (0% at t=12425)

## T. TRIP/CYCLE TABLE
t=21-709 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=709-1717 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1717-2477 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2477-3477 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3477-4237 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4237-5237 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5237-5997 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5997-6565 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=6565-7133 A0.C9 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=7133-7621 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7621-8213 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8213-8821 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8821-9317 A0.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=9317-9925 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9925-10541 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10541-11117 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11117-11709 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11709-12221 A0.C18 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=12221-12849 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t
t=0-12848 A0 SUMMARY cycles=19 gathers/trip={1: 10, 2: 2, 4: 7} zone_lanes={'T': 11, 'B/T': 12, 'P': 19} mean_cycle=675t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 42, 'noop': 19, 'process': 41, 'deposit': 41}
t=29-725 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=725-1733 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1733-2493 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2493-3493 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3493-4253 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4253-5253 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5253-6013 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6013-6581 A1.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=6581-7109 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7109-7597 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7597-8309 A1.C11 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=8309-8805 A1.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=8805-9389 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9389-9909 A1.C14 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=9909-10565 A1.C15 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=10565-11053 A1.C16 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=11053-11645 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11645-12253 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12253-12849 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t
t=0-12848 A1 SUMMARY cycles=19 gathers/trip={1: 9, 2: 2, 3: 1, 4: 7} zone_lanes={'T': 11, 'B/T': 12, 'P': 21} mean_cycle=675t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 19, 'process': 43, 'deposit': 43}

## E. EVENT LOG
t=0 E.1 warn: 8 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=12177 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 process, A1 Z0 noop
t=12196-12225 E.3 integrity 100.0->97.0 (declining)
t=12429-12848 E.4 integrity 97.0->0.0 (declining)
t=12849 E.5 end of metrics log outcome=loss
t=11585-12848 TERMINAL SEGMENT (last 15 logged steps):
t=11585 A1 process critical=power(6%) energy=91
t=11617 A1 deposit critical=power(5%) energy=96
t=11641 A0 noop critical=power(9%) energy=90
t=11649 A0 process critical=power(9%) energy=91
t=11681 A0 deposit critical=power(8%) energy=96
t=11817 A1 gather critical=power(7%) energy=83
t=11857 A0 gather critical=power(7%) energy=85
t=12153 A0 noop critical=power(1%) energy=90
t=12161 A0 process critical=power(1%) energy=92
t=12169 A1 noop critical=power(1%) energy=90
t=12177 A1 process critical=power(0%) energy=92
t=12193 A0 deposit critical=power(0%) energy=96
t=12225 A1 deposit critical=power(0%) energy=98
t=12393 A0 gather critical=power(1%) energy=83
t=12425 A1 gather critical=power(0%) energy=85

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=52 {'gather': 15, 'noop': 7, 'process': 15, 'deposit': 15} bin_action_starts=42 | per-agent A0:27 A1:25
t=7200-9000 log_steps=32 {'gather': 10, 'noop': 6, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:13 A1:19
t=9000-10800 log_steps=28 {'noop': 7, 'process': 7, 'deposit': 7, 'gather': 7} bin_action_starts=26 | per-agent A0:13 A1:15
t=10800-12600 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=12600-14400 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-12848 critical-lane priority flips per 1000 ticks: 0:2 2000:3 3000:1 4000:1 5000:2 7000:1 8000:3 9000:1
t=0-12848 gathers in a zone not serving the critical lane at dispatch: 13/86

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=9 A1 move_to critical=thermal(40%) energy=100
t=169 A0 gather critical=thermal(38%) energy=88
t=177 A1 gather critical=thermal(38%) energy=88
t=185 A0 gather critical=thermal(38%) energy=88
t=193 A1 gather critical=thermal(38%) energy=88
t=201 A0 gather critical=thermal(38%) energy=87
t=209 A1 gather critical=thermal(37%) energy=87
t=217 A0 gather critical=thermal(37%) energy=86
t=225 A1 gather critical=thermal(37%) energy=86
t=513 A0 noop critical=thermal(34%) energy=91
t=521 A1 noop critical=thermal(34%) energy=91
t=529 A0 process critical=thermal(34%) energy=93
t=537 A1 process critical=thermal(34%) energy=93
t=561 A0 deposit critical=thermal(33%) energy=98
t=569 A0 process critical=biofilter(37%) energy=99
t=577 A1 deposit critical=biofilter(37%) energy=99
t=585 A1 process critical=biofilter(37%) energy=100
t=601 A0 deposit critical=biofilter(37%) energy=100
t=609 A0 process critical=biofilter(37%) energy=100
t=617 A1 deposit critical=biofilter(37%) energy=100
t=625 A1 process critical=biofilter(37%) energy=100
t=641 A0 deposit critical=biofilter(36%) energy=100
t=649 A0 process critical=biofilter(36%) energy=100
t=657 A1 deposit critical=biofilter(36%) energy=100
t=665 A1 process critical=biofilter(36%) energy=100
t=681 A0 deposit critical=biofilter(36%) energy=100
t=697 A1 deposit critical=biofilter(36%) energy=100
t=961 A0 gather critical=power(31%) energy=81
t=977 A1 gather critical=power(31%) energy=81
t=985 A0 gather critical=power(31%) energy=80
t=993 A1 gather critical=power(30%) energy=80
t=1001 A0 gather critical=power(30%) energy=79
t=1009 A1 gather critical=power(30%) energy=79
t=1017 A0 gather critical=power(30%) energy=79
t=1025 A1 gather critical=power(30%) energy=79
t=1521 A0 noop critical=power(20%) energy=91
t=1529 A1 noop critical=power(20%) energy=91
t=1537 A0 process critical=power(20%) energy=93
t=1545 A1 process critical=power(20%) energy=93
t=1569 A0 deposit critical=power(19%) energy=97
t=1577 A0 process critical=power(19%) energy=98
t=1585 A1 deposit critical=power(19%) energy=98
t=1593 A1 process critical=power(19%) energy=99
t=1609 A0 deposit critical=power(18%) energy=100
t=1617 A0 process critical=power(18%) energy=100
t=1625 A1 deposit critical=power(18%) energy=100
t=1633 A1 process critical=power(18%) energy=100
t=1649 A0 deposit critical=power(18%) energy=100
t=1657 A0 process critical=power(17%) energy=100
t=1665 A1 deposit critical=power(17%) energy=100
t=1673 A1 process critical=power(17%) energy=100
t=1689 A0 deposit critical=power(17%) energy=100
t=1705 A1 deposit critical=power(16%) energy=100
t=1889 A0 gather critical=power(13%) energy=86
t=1905 A1 gather critical=power(13%) energy=86
t=1913 A0 gather critical=power(12%) energy=86
t=1921 A1 gather critical=power(12%) energy=86
t=1929 A0 gather critical=power(12%) energy=86
t=1937 A1 gather critical=power(12%) energy=86
t=1945 A0 gather critical=power(12%) energy=85
t=1953 A1 gather critical=power(12%) energy=85
t=2281 A0 noop critical=power(5%) energy=90
t=2289 A1 noop critical=power(5%) energy=90
t=2297 A0 process critical=power(5%) energy=93
t=2305 A1 process critical=power(5%) energy=93
t=2329 A0 deposit critical=power(4%) energy=97
t=2337 A0 process critical=power(10%) energy=98
t=2345 A1 deposit critical=power(10%) energy=98
t=2353 A1 process critical=power(16%) energy=99
t=2369 A0 deposit critical=power(15%) energy=100
t=2377 A0 process critical=power(21%) energy=100
t=2385 A1 deposit critical=power(21%) energy=100
t=2393 A1 process critical=biofilter(27%) energy=100
t=2409 A0 deposit critical=power(27%) energy=100
t=2417 A0 process critical=biofilter(27%) energy=100
t=2425 A1 deposit critical=biofilter(27%) energy=100
t=2433 A1 process critical=biofilter(27%) energy=100
t=2449 A0 deposit critical=biofilter(26%) energy=100
t=2465 A1 deposit critical=biofilter(26%) energy=100
t=2729 A0 gather critical=biofilter(25%) energy=81
t=2745 A1 gather critical=biofilter(25%) energy=81
t=2753 A0 gather critical=biofilter(25%) energy=80
t=2761 A1 gather critical=biofilter(25%) energy=80
t=2769 A0 gather critical=biofilter(25%) energy=80
t=2777 A1 gather critical=biofilter(25%) energy=80
t=2785 A0 gather critical=biofilter(25%) energy=79
t=2793 A1 gather critical=biofilter(25%) energy=79
t=3281 A0 noop critical=biofilter(22%) energy=90
t=3289 A1 noop critical=biofilter(22%) energy=90
t=3297 A0 process critical=biofilter(22%) energy=92
t=3305 A1 process critical=biofilter(22%) energy=92
t=3329 A0 deposit critical=biofilter(22%) energy=97
t=3337 A0 process critical=biofilter(26%) energy=98
t=3345 A1 deposit critical=biofilter(26%) energy=98
t=3353 A1 process critical=biofilter(29%) energy=99
t=3369 A0 deposit critical=biofilter(29%) energy=100
t=3377 A0 process critical=power(32%) energy=100
t=3385 A1 deposit critical=power(31%) energy=100
t=3393 A1 process critical=power(31%) energy=100
t=3409 A0 deposit critical=power(31%) energy=100
t=3417 A0 process critical=power(31%) energy=100
t=3425 A1 deposit critical=power(31%) energy=100
t=3433 A1 process critical=power(30%) energy=100
t=3449 A0 deposit critical=power(30%) energy=100
t=3465 A1 deposit critical=power(30%) energy=100
t=3649 A0 gather critical=power(26%) energy=86
t=3665 A1 gather critical=power(26%) energy=86
t=3673 A0 gather critical=power(26%) energy=86
t=3681 A1 gather critical=power(26%) energy=86
t=3689 A0 gather critical=power(25%) energy=86
t=3697 A1 gather critical=power(25%) energy=86
t=3705 A0 gather critical=power(25%) energy=85
t=3713 A1 gather critical=power(25%) energy=85
t=4041 A0 noop critical=power(18%) energy=90
t=4049 A1 noop critical=power(18%) energy=90
t=4057 A0 process critical=power(18%) energy=93
t=4065 A1 process critical=power(18%) energy=93
t=4089 A0 deposit critical=power(18%) energy=97
t=4097 A0 process critical=power(23%) energy=98
t=4105 A1 deposit critical=power(23%) energy=98
t=4113 A1 process critical=power(29%) energy=99
t=4129 A0 deposit critical=power(29%) energy=100
t=4137 A0 process critical=power(35%) energy=100
t=4145 A1 deposit critical=power(34%) energy=100
t=4153 A1 process critical=power(40%) energy=100
t=4169 A0 deposit critical=power(40%) energy=100
t=4177 A0 process critical=power(46%) energy=100
t=4185 A1 deposit critical=power(46%) energy=100
t=4193 A1 process critical=biofilter(49%) energy=100
t=4209 A0 deposit critical=biofilter(49%) energy=100
t=4225 A1 deposit critical=biofilter(49%) energy=100
t=4489 A0 gather critical=biofilter(47%) energy=81
t=4505 A1 gather critical=biofilter(47%) energy=81
t=4513 A0 gather critical=biofilter(47%) energy=80
t=4521 A1 gather critical=biofilter(47%) energy=80
t=4529 A0 gather critical=biofilter(47%) energy=80
t=4537 A1 gather critical=biofilter(47%) energy=80
t=4545 A0 gather critical=biofilter(47%) energy=79
t=4553 A1 gather critical=biofilter(47%) energy=79
t=5041 A0 noop critical=biofilter(44%) energy=90
t=5049 A1 noop critical=biofilter(44%) energy=90
t=5057 A0 process critical=biofilter(44%) energy=92
t=5065 A1 process critical=biofilter(44%) energy=92
t=5089 A0 deposit critical=biofilter(44%) energy=97
t=5097 A0 process critical=power(46%) energy=98
t=5105 A1 deposit critical=power(46%) energy=98
t=5113 A1 process critical=power(45%) energy=99
t=5129 A0 deposit critical=power(45%) energy=100
t=5137 A0 process critical=power(45%) energy=100
t=5145 A1 deposit critical=power(45%) energy=100
t=5153 A1 process critical=power(45%) energy=100
t=5169 A0 deposit critical=power(44%) energy=100
t=5177 A0 process critical=power(44%) energy=100
t=5185 A1 deposit critical=power(44%) energy=100
t=5193 A1 process critical=power(44%) energy=100
t=5209 A0 deposit critical=power(43%) energy=100
t=5225 A1 deposit critical=power(43%) energy=100
t=5409 A0 gather critical=power(40%) energy=86
t=5425 A1 gather critical=power(39%) energy=86
t=5433 A0 gather critical=power(39%) energy=86
t=5441 A1 gather critical=power(39%) energy=86
t=5449 A0 gather critical=power(39%) energy=86
t=5457 A1 gather critical=power(39%) energy=86
t=5465 A0 gather critical=power(38%) energy=85
t=5473 A1 gather critical=power(38%) energy=85
t=5801 A0 noop critical=power(32%) energy=90
t=5809 A1 noop critical=power(32%) energy=90
t=5817 A0 process critical=power(32%) energy=93
t=5825 A1 process critical=power(31%) energy=93
t=5849 A0 deposit critical=power(31%) energy=97
t=5857 A0 process critical=power(37%) energy=98
t=5865 A1 deposit critical=power(37%) energy=98
t=5873 A1 process critical=power(42%) energy=99
t=5889 A0 deposit critical=power(42%) energy=100
t=5897 A0 process critical=power(48%) energy=100
t=5905 A1 deposit critical=power(48%) energy=100
t=5913 A1 process critical=thermal(49%) energy=100
t=5929 A0 deposit critical=thermal(49%) energy=100
t=5937 A0 process critical=thermal(49%) energy=100
t=5945 A1 deposit critical=thermal(49%) energy=100
t=5953 A1 process critical=thermal(49%) energy=100
t=5969 A0 deposit critical=thermal(48%) energy=100
t=5985 A1 deposit critical=thermal(48%) energy=100
t=6145 A0 gather critical=thermal(46%) energy=88
t=6161 A1 gather critical=thermal(46%) energy=88
t=6169 A0 gather critical=thermal(46%) energy=88
t=6177 A1 gather critical=thermal(46%) energy=88
t=6449 A0 noop critical=thermal(43%) energy=90
t=6457 A1 noop critical=thermal(43%) energy=90
t=6465 A0 process critical=thermal(42%) energy=93
t=6473 A1 process critical=thermal(42%) energy=93
t=6497 A0 deposit critical=thermal(42%) energy=97
t=6505 A0 process critical=thermal(46%) energy=98
t=6513 A1 deposit critical=thermal(46%) energy=98
t=6521 A1 process critical=thermal(50%) energy=99
t=6537 A0 deposit critical=thermal(50%) energy=100
t=6553 A1 deposit critical=thermal(51%) energy=100
t=6713 A0 gather critical=thermal(51%) energy=88
t=6729 A1 noop critical=thermal(51%) energy=88
t=6737 A0 gather critical=thermal(51%) energy=88
t=6745 A1 gather critical=thermal(51%) energy=88
t=7017 A0 noop critical=thermal(48%) energy=90
t=7025 A1 noop critical=thermal(48%) energy=91
t=7033 A0 process critical=thermal(48%) energy=93
t=7041 A1 process critical=thermal(48%) energy=94
t=7065 A0 deposit critical=thermal(47%) energy=97
t=7073 A0 process critical=thermal(49%) energy=98
t=7081 A1 deposit critical=thermal(49%) energy=99
t=7105 A0 deposit critical=thermal(51%) energy=100
t=7257 A1 gather critical=thermal(51%) energy=88
t=7281 A0 gather critical=thermal(51%) energy=88
t=7529 A1 noop critical=power(46%) energy=90
t=7537 A1 process critical=power(46%) energy=91
t=7553 A0 noop critical=power(45%) energy=90
t=7561 A0 process critical=power(45%) energy=91
t=7569 A1 deposit critical=power(45%) energy=95
t=7593 A0 deposit critical=power(45%) energy=95
t=7769 A1 gather critical=power(41%) energy=83
t=7785 A1 gather critical=power(41%) energy=83
t=7793 A0 gather critical=power(41%) energy=83
t=7801 A1 gather critical=power(40%) energy=82
t=8145 A0 noop critical=power(34%) energy=90
t=8153 A0 process critical=power(34%) energy=91
t=8161 A1 noop critical=power(33%) energy=91
t=8169 A1 process critical=power(33%) energy=92
t=8185 A0 deposit critical=power(33%) energy=96
t=8201 A1 deposit critical=power(35%) energy=96
t=8209 A1 process critical=power(40%) energy=97
t=8241 A1 deposit critical=power(40%) energy=100
t=8249 A1 process critical=thermal(43%) energy=100
t=8281 A1 deposit critical=thermal(43%) energy=100
t=8385 A0 gather critical=thermal(41%) energy=83
t=8457 A1 gather critical=thermal(41%) energy=88
t=8729 A1 noop critical=thermal(37%) energy=90
t=8737 A0 noop critical=thermal(37%) energy=90
t=8745 A1 process critical=thermal(37%) energy=92
t=8753 A0 process critical=thermal(37%) energy=93
t=8777 A1 deposit critical=thermal(37%) energy=97
t=8793 A0 deposit critical=power(37%) energy=98
t=8969 A0 gather critical=thermal(36%) energy=88
t=8977 A1 gather critical=thermal(36%) energy=84
t=9249 A0 noop critical=power(32%) energy=90
t=9257 A0 process critical=power(32%) energy=92
t=9289 A0 deposit critical=power(31%) energy=96
t=9321 A1 noop critical=power(31%) energy=90
t=9329 A1 process critical=power(30%) energy=91
t=9361 A1 deposit critical=power(30%) energy=96
t=9489 A0 gather critical=power(31%) energy=83
t=9537 A1 gather critical=power(30%) energy=85
t=9833 A1 noop critical=power(24%) energy=90
t=9841 A0 noop critical=power(24%) energy=91
t=9849 A1 process critical=power(24%) energy=93
t=9857 A0 process critical=power(24%) energy=93
t=9881 A1 deposit critical=power(24%) energy=97
t=9897 A0 deposit critical=power(23%) energy=98
t=10081 A1 gather critical=power(24%) energy=84
t=10097 A0 noop critical=power(23%) energy=86
t=10105 A1 gather critical=power(23%) energy=84
t=10113 A0 gather critical=power(23%) energy=86
t=10449 A1 noop critical=power(16%) energy=90
t=10457 A0 noop critical=power(16%) energy=92
t=10465 A1 process critical=power(16%) energy=92
t=10473 A0 process critical=power(16%) energy=94
t=10497 A1 deposit critical=power(15%) energy=97
t=10505 A1 process critical=power(19%) energy=98
t=10513 A0 deposit critical=power(19%) energy=100
t=10537 A1 deposit critical=power(21%) energy=100
t=10713 A1 gather critical=power(19%) energy=88
t=10721 A0 gather critical=power(19%) energy=86
t=10985 A1 noop critical=power(14%) energy=90
t=10993 A1 process critical=power(14%) energy=91
t=11025 A1 deposit critical=power(13%) energy=95
t=11049 A0 noop critical=power(13%) energy=90
t=11057 A0 process critical=power(12%) energy=91
t=11089 A0 deposit critical=power(12%) energy=95
t=11225 A1 gather critical=power(13%) energy=83
t=11289 A0 gather critical=power(12%) energy=83
t=11577 A1 noop critical=power(6%) energy=90
t=11585 A1 process critical=power(6%) energy=91
t=11617 A1 deposit critical=power(5%) energy=96
t=11641 A0 noop critical=power(9%) energy=90
t=11649 A0 process critical=power(9%) energy=91
t=11681 A0 deposit critical=power(8%) energy=96
t=11817 A1 gather critical=power(7%) energy=83
t=11857 A0 gather critical=power(7%) energy=85
t=12153 A0 noop critical=power(1%) energy=90
t=12161 A0 process critical=power(1%) energy=92
t=12169 A1 noop critical=power(1%) energy=90
t=12177 A1 process critical=power(0%) energy=92
t=12193 A0 deposit critical=power(0%) energy=96
t=12225 A1 deposit critical=power(0%) energy=98
t=12393 A0 gather critical=power(1%) energy=83
t=12425 A1 gather critical=power(0%) energy=85
