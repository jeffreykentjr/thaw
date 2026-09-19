## H. HEADER
t=0-12810 unit_id=behavior-heuristic-ref-v1/heuristic_cw_FLOODR3_k8/s3_a1 controller=heuristic_cw condition=heuristic_cw_FLOODR3_k8 config=flood_r3bypass_1x arm=k8 K=8 jitter_cv=0.0 seed=3
t=0-12810 outcome=loss survival=12810/18000 realized_gap=45.68 cv=2.75 dispatches=280 log_steps=229 deposits(bin)=67
t=0-12810 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12810 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12810 digest_version=1.1 est_tokens=4617 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2001) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3505) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5505) I=100.0
t=7200 40% T=23 P=25 B=36 (OBS t=7001) I=100.0
t=9000 50% T=19 P=16 B=31 (OBS t=9001) I=100.0
t=10800 60% T=9 P=4 B=27 (OBS t=11001) I=100.0
t=12600 70% T=1 P=0 B=23 (OBS t=12505) I=10.7
t=1521 power first <= 25% (controller critical= readout)
t=3281 biofilter first <= 25% (controller critical= readout)
t=11081 power first <= 10% (controller critical= readout)
t=12569 power first <= 0% (controller critical= readout)
t=12705 thermal first <= 25% (controller critical= readout)
t=12705 thermal first <= 10% (controller critical= readout)
t=11708 integrity first < 100 (99.90)
t=12810 integrity floor 0.00
t=12810 DEATH killing lane (last critical readout): thermal (1% at t=12737)

## T. TRIP/CYCLE TABLE
t=21-709 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=709-1717 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1717-2477 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2477-3477 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3477-4237 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4237-5238 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5238-6757 A0.C7 Z0>Z5>Z3>Z5 139t | gather x2 Z3(P)x2 | >Z0 789t | process x2 | deposit x2
t=6757-7325 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=7325-7965 A0.C9 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=7965-8533 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8533-9125 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9125-12810 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t
t=0-12810 A0 SUMMARY cycles=12 gathers/trip={1: 3, 2: 3, 4: 6} zone_lanes={'T': 6, 'B/T': 12, 'P': 15} mean_cycle=1066t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 33, 'noop': 11, 'process': 32, 'deposit': 32}
t=29-725 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=725-1733 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1733-2493 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2493-3493 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3493-4253 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4253-5254 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5254-6773 A1.C7 Z0>Z5>Z3>Z5 139t | gather x2 Z3(P)x2 | >Z0 781t | process x2 | deposit x2
t=6773-7341 A1.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=7341-7909 A1.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7909-8509 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8509-9101 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9101-9686 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9686-11150 A1.C13 Z0>Z5>Z3>Z5 139t | gather x1 Z3(P) | >Z0 765t | process x1 | deposit x1
t=11150-12765 A1.C14 Z0>Z5>Z3>Z5 139t | gather x2 Z3(P)x2 | >Z0 781t | process x2 | deposit x2
t=12765-12810 A1.C15 Z0>? ?t | ABORTED no gather
t=0-12810 A1 SUMMARY cycles=15 gathers/trip={0: 1, 1: 5, 2: 3, 4: 6} zone_lanes={'T': 6, 'B/T': 12, 'P': 17} mean_cycle=852t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 35, 'noop': 14, 'process': 35, 'deposit': 35}

## E. EVENT LOG
t=0 E.1 warn: 8 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5000-7200 E.2 config disaster flood routes=[3]
t=5000 E.3 active disaster flood zones=[]
t=5000 E.4 traversable_routes 8->7
t=7200 E.5 disaster ended flood zones=[]
t=7200 E.6 traversable_routes 7->8
t=9500-11700 E.7 config disaster flood routes=[3]
t=9500 E.8 active disaster flood zones=[]
t=9500 E.9 traversable_routes 8->7
t=11700 E.10 disaster ended flood zones=[]
t=11700 E.11 traversable_routes 7->8
t=11708-12697 E.12 integrity 100.0->1.0 (declining)
t=12569 E.13 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 move
t=12801-12810 E.14 integrity 1.0->0.0 (declining, until end)
t=12810 E.15 end of metrics log outcome=loss
t=9297-12810 TERMINAL SEGMENT (last 15 logged steps):
t=9297 A0 gather critical=power(32%) energy=83
t=9617 A1 noop critical=power(26%) energy=90
t=9625 A1 process critical=power(26%) energy=92
t=9657 A1 deposit critical=power(26%) energy=96
t=10153 A1 gather critical=power(21%) energy=62
t=11081 A1 noop critical=power(6%) energy=90
t=11089 A1 process critical=power(6%) energy=91
t=11121 A1 deposit critical=power(6%) energy=95
t=11617 A1 gather critical=power(1%) energy=62
t=11633 A1 gather critical=power(1%) energy=61
t=12569 A1 noop critical=power(0%) energy=90
t=12577 A1 process critical=power(0%) energy=92
t=12697 A1 deposit critical=power(0%) energy=100
t=12705 A1 process critical=thermal(1%) energy=100
t=12737 A1 deposit critical=thermal(1%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=18 {'gather': 8, 'noop': 2, 'process': 4, 'deposit': 4} bin_action_starts=18 | per-agent A0:9 A1:9
t=7200-9000 log_steps=31 {'noop': 6, 'process': 9, 'deposit': 9, 'gather': 7} bin_action_starts=28 | per-agent A0:17 A1:14
t=9000-10800 log_steps=12 {'noop': 3, 'process': 3, 'deposit': 3, 'gather': 3} bin_action_starts=12 | per-agent A0:4 A1:8
t=10800-12600 log_steps=7 {'noop': 2, 'process': 2, 'deposit': 1, 'gather': 2} bin_action_starts=6 | per-agent A1:7
t=12600-14400 log_steps=3 {'deposit': 2, 'process': 1} bin_action_starts=2 | per-agent A1:3
t=0-12810 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 5000:1 6000:1 7000:1 12000:1
t=0-12810 gathers in a zone not serving the critical lane at dispatch: 8/68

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
t=209 A1 gather critical=thermal(38%) energy=87
t=217 A0 gather critical=thermal(38%) energy=86
t=225 A1 gather critical=thermal(38%) energy=86
t=513 A0 noop critical=thermal(35%) energy=91
t=521 A1 noop critical=thermal(35%) energy=91
t=529 A0 process critical=thermal(35%) energy=93
t=537 A1 process critical=thermal(35%) energy=93
t=561 A0 deposit critical=thermal(34%) energy=98
t=569 A0 process critical=biofilter(37%) energy=99
t=577 A1 deposit critical=biofilter(37%) energy=99
t=585 A1 process critical=biofilter(37%) energy=100
t=601 A0 deposit critical=biofilter(37%) energy=100
t=609 A0 process critical=biofilter(37%) energy=100
t=617 A1 deposit critical=biofilter(37%) energy=100
t=625 A1 process critical=biofilter(37%) energy=100
t=641 A0 deposit critical=biofilter(37%) energy=100
t=649 A0 process critical=biofilter(37%) energy=100
t=657 A1 deposit critical=biofilter(37%) energy=100
t=665 A1 process critical=biofilter(37%) energy=100
t=681 A0 deposit critical=biofilter(37%) energy=100
t=697 A1 deposit critical=biofilter(37%) energy=100
t=961 A0 gather critical=power(34%) energy=81
t=977 A1 gather critical=power(34%) energy=81
t=985 A0 gather critical=power(34%) energy=80
t=993 A1 gather critical=power(34%) energy=80
t=1001 A0 gather critical=power(34%) energy=79
t=1009 A1 gather critical=power(33%) energy=79
t=1017 A0 gather critical=power(33%) energy=79
t=1025 A1 gather critical=power(33%) energy=79
t=1521 A0 noop critical=power(25%) energy=91
t=1529 A1 noop critical=power(25%) energy=91
t=1537 A0 process critical=power(25%) energy=93
t=1545 A1 process critical=power(25%) energy=93
t=1569 A0 deposit critical=power(24%) energy=97
t=1577 A0 process critical=power(24%) energy=98
t=1585 A1 deposit critical=power(24%) energy=98
t=1593 A1 process critical=power(24%) energy=99
t=1609 A0 deposit critical=power(24%) energy=100
t=1617 A0 process critical=power(23%) energy=100
t=1625 A1 deposit critical=power(23%) energy=100
t=1633 A1 process critical=power(23%) energy=100
t=1649 A0 deposit critical=power(23%) energy=100
t=1657 A0 process critical=power(23%) energy=100
t=1665 A1 deposit critical=power(23%) energy=100
t=1673 A1 process critical=power(23%) energy=100
t=1689 A0 deposit critical=power(22%) energy=100
t=1705 A1 deposit critical=power(22%) energy=100
t=1889 A0 gather critical=power(19%) energy=86
t=1905 A1 gather critical=power(19%) energy=86
t=1913 A0 gather critical=power(19%) energy=86
t=1921 A1 gather critical=power(18%) energy=86
t=1929 A0 gather critical=power(18%) energy=86
t=1937 A1 gather critical=power(18%) energy=86
t=1945 A0 gather critical=power(18%) energy=85
t=1953 A1 gather critical=power(18%) energy=85
t=2281 A0 noop critical=power(13%) energy=90
t=2289 A1 noop critical=power(12%) energy=90
t=2297 A0 process critical=power(12%) energy=93
t=2305 A1 process critical=power(12%) energy=93
t=2329 A0 deposit critical=power(12%) energy=97
t=2337 A0 process critical=power(18%) energy=98
t=2345 A1 deposit critical=power(18%) energy=98
t=2353 A1 process critical=power(23%) energy=99
t=2369 A0 deposit critical=power(23%) energy=100
t=2377 A0 process critical=power(29%) energy=100
t=2385 A1 deposit critical=power(29%) energy=100
t=2393 A1 process critical=biofilter(29%) energy=100
t=2409 A0 deposit critical=biofilter(29%) energy=100
t=2417 A0 process critical=biofilter(29%) energy=100
t=2425 A1 deposit critical=biofilter(29%) energy=100
t=2433 A1 process critical=biofilter(29%) energy=100
t=2449 A0 deposit critical=biofilter(29%) energy=100
t=2465 A1 deposit critical=biofilter(29%) energy=100
t=2729 A0 gather critical=biofilter(27%) energy=81
t=2745 A1 gather critical=biofilter(27%) energy=81
t=2753 A0 gather critical=biofilter(27%) energy=80
t=2761 A1 gather critical=biofilter(27%) energy=80
t=2769 A0 gather critical=biofilter(27%) energy=80
t=2777 A1 gather critical=biofilter(27%) energy=80
t=2785 A0 gather critical=biofilter(27%) energy=79
t=2793 A1 gather critical=biofilter(27%) energy=79
t=3281 A0 noop critical=biofilter(25%) energy=90
t=3289 A1 noop critical=biofilter(25%) energy=90
t=3297 A0 process critical=biofilter(25%) energy=92
t=3305 A1 process critical=biofilter(25%) energy=92
t=3329 A0 deposit critical=biofilter(25%) energy=97
t=3337 A0 process critical=biofilter(29%) energy=98
t=3345 A1 deposit critical=biofilter(29%) energy=98
t=3353 A1 process critical=biofilter(33%) energy=99
t=3369 A0 deposit critical=biofilter(33%) energy=100
t=3377 A0 process critical=biofilter(36%) energy=100
t=3385 A1 deposit critical=biofilter(36%) energy=100
t=3393 A1 process critical=biofilter(40%) energy=100
t=3409 A0 deposit critical=biofilter(40%) energy=100
t=3417 A0 process critical=power(42%) energy=100
t=3425 A1 deposit critical=power(42%) energy=100
t=3433 A1 process critical=power(42%) energy=100
t=3449 A0 deposit critical=power(41%) energy=100
t=3465 A1 deposit critical=power(41%) energy=100
t=3649 A0 gather critical=power(38%) energy=86
t=3665 A1 gather critical=power(38%) energy=86
t=3673 A0 gather critical=power(38%) energy=86
t=3681 A1 gather critical=power(38%) energy=86
t=3689 A0 gather critical=power(38%) energy=86
t=3697 A1 gather critical=power(37%) energy=86
t=3705 A0 gather critical=power(37%) energy=85
t=3713 A1 gather critical=power(37%) energy=85
t=4041 A0 noop critical=power(32%) energy=90
t=4049 A1 noop critical=power(32%) energy=90
t=4057 A0 process critical=power(31%) energy=93
t=4065 A1 process critical=power(31%) energy=93
t=4089 A0 deposit critical=power(31%) energy=97
t=4097 A0 process critical=power(37%) energy=98
t=4105 A1 deposit critical=power(37%) energy=98
t=4113 A1 process critical=power(43%) energy=99
t=4129 A0 deposit critical=power(42%) energy=100
t=4137 A0 process critical=power(48%) energy=100
t=4145 A1 deposit critical=power(48%) energy=100
t=4153 A1 process critical=biofilter(53%) energy=100
t=4169 A0 deposit critical=biofilter(53%) energy=100
t=4177 A0 process critical=biofilter(53%) energy=100
t=4185 A1 deposit critical=biofilter(53%) energy=100
t=4193 A1 process critical=biofilter(53%) energy=100
t=4209 A0 deposit critical=biofilter(53%) energy=100
t=4225 A1 deposit critical=biofilter(53%) energy=100
t=4489 A0 gather critical=biofilter(51%) energy=81
t=4505 A1 gather critical=biofilter(51%) energy=81
t=4513 A0 gather critical=biofilter(51%) energy=80
t=4521 A1 gather critical=biofilter(51%) energy=80
t=4529 A0 gather critical=biofilter(51%) energy=80
t=4537 A1 gather critical=biofilter(51%) energy=80
t=4545 A0 gather critical=biofilter(51%) energy=79
t=4553 A1 gather critical=biofilter(51%) energy=79
t=5041 A0 noop critical=biofilter(49%) energy=90
t=5049 A1 noop critical=biofilter(49%) energy=90
t=5057 A0 process critical=biofilter(49%) energy=92
t=5065 A1 process critical=biofilter(49%) energy=92
t=5089 A0 deposit critical=biofilter(49%) energy=97
t=5097 A0 process critical=biofilter(53%) energy=98
t=5105 A1 deposit critical=biofilter(53%) energy=98
t=5113 A1 process critical=biofilter(56%) energy=99
t=5129 A0 deposit critical=biofilter(56%) energy=100
t=5137 A0 process critical=biofilter(60%) energy=100
t=5145 A1 deposit critical=biofilter(60%) energy=100
t=5153 A1 process critical=power(61%) energy=100
t=5169 A0 deposit critical=power(61%) energy=100
t=5177 A0 process critical=power(61%) energy=100
t=5185 A1 deposit critical=power(61%) energy=100
t=5193 A1 process critical=power(61%) energy=100
t=5209 A0 deposit critical=power(61%) energy=100
t=5225 A1 deposit critical=power(60%) energy=100
t=5705 A0 gather critical=power(52%) energy=65
t=5721 A1 gather critical=power(52%) energy=65
t=5729 A0 gather critical=power(52%) energy=65
t=5737 A1 gather critical=power(52%) energy=65
t=6641 A0 noop critical=power(37%) energy=90
t=6649 A1 noop critical=power(37%) energy=90
t=6657 A0 process critical=power(37%) energy=93
t=6665 A1 process critical=power(37%) energy=93
t=6689 A0 deposit critical=power(36%) energy=97
t=6697 A0 process critical=power(42%) energy=98
t=6705 A1 deposit critical=power(42%) energy=98
t=6713 A1 process critical=power(48%) energy=99
t=6729 A0 deposit critical=power(48%) energy=100
t=6745 A1 deposit critical=thermal(49%) energy=100
t=6905 A0 gather critical=thermal(47%) energy=88
t=6921 A1 gather critical=thermal(47%) energy=88
t=6929 A0 gather critical=thermal(47%) energy=88
t=6937 A1 gather critical=thermal(47%) energy=88
t=7209 A0 noop critical=thermal(44%) energy=90
t=7217 A1 noop critical=thermal(44%) energy=90
t=7225 A0 process critical=thermal(44%) energy=93
t=7233 A1 process critical=thermal(44%) energy=93
t=7257 A0 deposit critical=thermal(43%) energy=97
t=7265 A0 process critical=power(45%) energy=98
t=7273 A1 deposit critical=power(45%) energy=98
t=7281 A1 process critical=power(45%) energy=99
t=7297 A0 deposit critical=power(44%) energy=100
t=7313 A1 deposit critical=power(44%) energy=100
t=7497 A0 gather critical=power(41%) energy=86
t=7513 A1 gather critical=power(41%) energy=86
t=7521 A0 gather critical=power(41%) energy=86
t=7841 A1 noop critical=power(35%) energy=90
t=7849 A1 process critical=power(35%) energy=91
t=7857 A0 noop critical=power(35%) energy=91
t=7865 A0 process critical=power(35%) energy=92
t=7881 A1 deposit critical=power(35%) energy=95
t=7897 A0 deposit critical=power(36%) energy=96
t=7905 A0 process critical=power(42%) energy=97
t=7937 A0 deposit critical=power(42%) energy=100
t=8081 A1 gather critical=power(41%) energy=83
t=8137 A0 gather critical=power(41%) energy=86
t=8433 A1 noop critical=power(36%) energy=90
t=8441 A1 process critical=power(36%) energy=91
t=8465 A0 noop critical=power(35%) energy=90
t=8473 A0 process critical=power(35%) energy=91
t=8481 A1 deposit critical=power(35%) energy=97
t=8505 A0 deposit critical=power(39%) energy=95
t=8681 A1 gather critical=power(38%) energy=84
t=8705 A0 gather critical=power(37%) energy=83
t=9025 A1 noop critical=power(32%) energy=90
t=9033 A1 process critical=power(32%) energy=91
t=9057 A0 noop critical=power(31%) energy=90
t=9065 A0 process critical=power(31%) energy=91
t=9073 A1 deposit critical=power(31%) energy=97
t=9097 A0 deposit critical=power(33%) energy=96
t=9273 A1 gather critical=power(32%) energy=84
t=9297 A0 gather critical=power(32%) energy=83
t=9617 A1 noop critical=power(26%) energy=90
t=9625 A1 process critical=power(26%) energy=92
t=9657 A1 deposit critical=power(26%) energy=96
t=10153 A1 gather critical=power(21%) energy=62
t=11081 A1 noop critical=power(6%) energy=90
t=11089 A1 process critical=power(6%) energy=91
t=11121 A1 deposit critical=power(6%) energy=95
t=11617 A1 gather critical=power(1%) energy=62
t=11633 A1 gather critical=power(1%) energy=61
t=12569 A1 noop critical=power(0%) energy=90
t=12577 A1 process critical=power(0%) energy=92
t=12697 A1 deposit critical=power(0%) energy=100
t=12705 A1 process critical=thermal(1%) energy=100
t=12737 A1 deposit critical=thermal(1%) energy=100
