## H. HEADER
t=0-13081 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E133B50_k8/s3_a1 controller=heuristic_cw condition=heuristic_cw_E133B50_k8 config=econ_m133_b50_1x arm=k8 K=8 jitter_cv=0.0 seed=3
t=0-13081 outcome=loss survival=13081/18000 realized_gap=37.76 cv=1.90 dispatches=347 log_steps=272 deposits(bin)=76
t=0-13081 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-13081 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13081 digest_version=1.1 est_tokens=5314 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2001) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3505) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5505) I=100.0
t=7200 40% T=29 P=28 B=36 (OBS t=7001) I=100.0
t=9000 50% T=19 P=17 B=31 (OBS t=9001) I=100.0
t=10800 60% T=9 P=7 B=27 (OBS t=11001) I=100.0
t=12600 70% T=1 P=0 B=23 (OBS t=12505) I=96.1
t=1521 power first <= 25% (controller critical= readout)
t=3281 biofilter first <= 25% (controller critical= readout)
t=11561 power first <= 10% (controller critical= readout)
t=12745 power first <= 0% (controller critical= readout)
t=12873 thermal first <= 25% (controller critical= readout)
t=12873 thermal first <= 10% (controller critical= readout)
t=12873 thermal first <= 0% (controller critical= readout)
t=12562 integrity first < 100 (99.90)
t=13081 integrity floor 0.00
t=13081 DEATH killing lane (last critical readout): thermal (0% at t=13065)

## T. TRIP/CYCLE TABLE
t=21-709 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=709-1717 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1717-2477 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2477-3477 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3477-4237 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4237-5237 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5237-5885 A0.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=5885-6445 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=6445-7013 A0.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7013-7605 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7605-8197 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8197-8789 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8789-9381 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9381-9973 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9973-10565 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10565-11157 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11157-11749 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11749-12341 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12341-13081 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1
t=0-13081 A0 SUMMARY cycles=19 gathers/trip={1: 11, 2: 2, 4: 6} zone_lanes={'T': 6, 'B/T': 12, 'P': 21} mean_cycle=687t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 39, 'noop': 19, 'process': 39, 'deposit': 38}
t=29-725 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=725-1733 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1733-2493 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2493-3493 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3493-4253 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4253-5253 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5253-5901 A1.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=5901-6389 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6389-6901 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6901-7493 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7493-8085 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8085-8677 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8677-9269 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9269-9861 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9861-10453 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10453-11045 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11045-11629 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11629-12221 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12221-12901 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12901-13081 A1.C20 Z0>Z2 120t | gather x2 Z2(T)x2
t=0-13081 A1 SUMMARY cycles=20 gathers/trip={1: 12, 2: 2, 4: 6} zone_lanes={'T': 8, 'B/T': 12, 'P': 20} mean_cycle=653t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 19, 'process': 38, 'deposit': 38}

## E. EVENT LOG
t=0 E.1 warn: 8 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=12562-13081 E.2 integrity 100.0->0.0 (declining, until end)
t=12745 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=12873 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 noop
t=13081 E.5 end of metrics log outcome=loss
t=12153-13081 TERMINAL SEGMENT (last 15 logged steps):
t=12153 A1 noop critical=power(3%) energy=90
t=12161 A1 process critical=power(3%) energy=91
t=12193 A1 deposit critical=power(2%) energy=95
t=12273 A0 noop critical=power(3%) energy=91
t=12281 A0 process critical=power(3%) energy=92
t=12313 A0 deposit critical=power(2%) energy=96
t=12393 A1 gather critical=power(3%) energy=83
t=12513 A0 gather critical=power(1%) energy=84
t=12745 A1 noop critical=power(0%) energy=90
t=12753 A1 process critical=power(0%) energy=91
t=12873 A1 deposit critical=thermal(0%) energy=100
t=13033 A0 noop critical=thermal(0%) energy=90
t=13041 A0 process critical=thermal(0%) energy=91
t=13049 A1 gather critical=thermal(0%) energy=88
t=13065 A1 gather critical=thermal(0%) energy=87

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=35 {'gather': 11, 'noop': 6, 'process': 9, 'deposit': 9} bin_action_starts=33 | per-agent A0:19 A1:16
t=7200-9000 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=25 | per-agent A0:12 A1:12
t=9000-10800 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=10800-12600 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=12600-14400 log_steps=7 {'noop': 2, 'process': 2, 'deposit': 1, 'gather': 2} bin_action_starts=5 | per-agent A0:2 A1:5
t=0-13081 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 5000:2 6000:1 12000:1
t=0-13081 gathers in a zone not serving the critical lane at dispatch: 9/79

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
t=5409 A0 gather critical=power(57%) energy=86
t=5425 A1 gather critical=power(57%) energy=86
t=5433 A0 gather critical=power(57%) energy=86
t=5441 A1 gather critical=power(57%) energy=86
t=5769 A0 noop critical=power(51%) energy=91
t=5777 A1 noop critical=power(51%) energy=91
t=5785 A0 process critical=power(51%) energy=93
t=5793 A1 process critical=power(51%) energy=93
t=5817 A0 deposit critical=power(51%) energy=97
t=5825 A0 process critical=power(56%) energy=99
t=5833 A1 deposit critical=power(56%) energy=99
t=5841 A1 process critical=thermal(58%) energy=100
t=5857 A0 deposit critical=thermal(57%) energy=100
t=5873 A1 deposit critical=thermal(57%) energy=100
t=6033 A0 gather critical=thermal(56%) energy=88
t=6049 A1 gather critical=thermal(56%) energy=88
t=6057 A0 gather critical=thermal(55%) energy=88
t=6321 A1 noop critical=thermal(53%) energy=90
t=6329 A1 process critical=thermal(53%) energy=91
t=6337 A0 noop critical=thermal(53%) energy=90
t=6345 A0 process critical=thermal(53%) energy=92
t=6361 A1 deposit critical=thermal(52%) energy=95
t=6377 A0 deposit critical=thermal(56%) energy=96
t=6385 A0 process critical=power(59%) energy=97
t=6417 A0 deposit critical=power(59%) energy=100
t=6537 A1 gather critical=power(57%) energy=85
t=6617 A0 gather critical=power(55%) energy=86
t=6833 A1 noop critical=power(52%) energy=90
t=6841 A1 process critical=power(52%) energy=91
t=6873 A1 deposit critical=power(51%) energy=96
t=6945 A0 noop critical=power(50%) energy=90
t=6953 A0 process critical=power(50%) energy=91
t=6985 A0 deposit critical=power(49%) energy=95
t=7073 A1 gather critical=power(54%) energy=83
t=7185 A0 gather critical=power(52%) energy=83
t=7425 A1 noop critical=power(48%) energy=90
t=7433 A1 process critical=power(48%) energy=92
t=7465 A1 deposit critical=power(48%) energy=96
t=7537 A0 noop critical=power(48%) energy=90
t=7545 A0 process critical=power(48%) energy=91
t=7577 A0 deposit critical=power(48%) energy=96
t=7665 A1 gather critical=power(48%) energy=83
t=7777 A0 gather critical=power(46%) energy=83
t=8017 A1 noop critical=power(43%) energy=90
t=8025 A1 process critical=power(42%) energy=92
t=8057 A1 deposit critical=power(42%) energy=96
t=8129 A0 noop critical=power(43%) energy=90
t=8137 A0 process critical=power(43%) energy=91
t=8169 A0 deposit critical=power(42%) energy=96
t=8257 A1 gather critical=power(43%) energy=83
t=8369 A0 gather critical=power(41%) energy=83
t=8609 A1 noop critical=power(37%) energy=91
t=8617 A1 process critical=power(37%) energy=92
t=8649 A1 deposit critical=power(36%) energy=96
t=8721 A0 noop critical=power(37%) energy=90
t=8729 A0 process critical=power(37%) energy=92
t=8761 A0 deposit critical=power(36%) energy=96
t=8849 A1 gather critical=power(37%) energy=83
t=8961 A0 gather critical=power(35%) energy=83
t=9201 A1 noop critical=power(31%) energy=91
t=9209 A1 process critical=power(31%) energy=92
t=9241 A1 deposit critical=power(30%) energy=96
t=9313 A0 noop critical=power(31%) energy=91
t=9321 A0 process critical=power(31%) energy=92
t=9353 A0 deposit critical=power(31%) energy=96
t=9441 A1 gather critical=power(31%) energy=83
t=9553 A0 gather critical=power(29%) energy=83
t=9793 A1 noop critical=power(25%) energy=91
t=9801 A1 process critical=power(25%) energy=92
t=9833 A1 deposit critical=power(25%) energy=96
t=9905 A0 noop critical=power(26%) energy=91
t=9913 A0 process critical=power(25%) energy=92
t=9945 A0 deposit critical=power(25%) energy=96
t=10033 A1 gather critical=power(25%) energy=84
t=10145 A0 gather critical=power(24%) energy=83
t=10385 A1 noop critical=power(20%) energy=91
t=10393 A1 process critical=power(20%) energy=92
t=10425 A1 deposit critical=power(19%) energy=96
t=10497 A0 noop critical=power(20%) energy=91
t=10505 A0 process critical=power(20%) energy=92
t=10537 A0 deposit critical=power(19%) energy=96
t=10625 A1 gather critical=power(20%) energy=84
t=10737 A0 gather critical=power(18%) energy=84
t=10977 A1 noop critical=power(14%) energy=91
t=10985 A1 process critical=power(14%) energy=92
t=11017 A1 deposit critical=power(13%) energy=96
t=11089 A0 noop critical=power(14%) energy=91
t=11097 A0 process critical=power(14%) energy=92
t=11129 A0 deposit critical=power(13%) energy=96
t=11217 A1 gather critical=power(14%) energy=84
t=11329 A0 gather critical=power(12%) energy=84
t=11561 A1 noop critical=power(8%) energy=90
t=11569 A1 process critical=power(8%) energy=91
t=11601 A1 deposit critical=power(8%) energy=95
t=11681 A0 noop critical=power(8%) energy=91
t=11689 A0 process critical=power(8%) energy=92
t=11721 A0 deposit critical=power(8%) energy=96
t=11801 A1 gather critical=power(8%) energy=83
t=11921 A0 gather critical=power(6%) energy=84
t=12153 A1 noop critical=power(3%) energy=90
t=12161 A1 process critical=power(3%) energy=91
t=12193 A1 deposit critical=power(2%) energy=95
t=12273 A0 noop critical=power(3%) energy=91
t=12281 A0 process critical=power(3%) energy=92
t=12313 A0 deposit critical=power(2%) energy=96
t=12393 A1 gather critical=power(3%) energy=83
t=12513 A0 gather critical=power(1%) energy=84
t=12745 A1 noop critical=power(0%) energy=90
t=12753 A1 process critical=power(0%) energy=91
t=12873 A1 deposit critical=thermal(0%) energy=100
t=13033 A0 noop critical=thermal(0%) energy=90
t=13041 A0 process critical=thermal(0%) energy=91
t=13049 A1 gather critical=thermal(0%) energy=88
t=13065 A1 gather critical=thermal(0%) energy=87
