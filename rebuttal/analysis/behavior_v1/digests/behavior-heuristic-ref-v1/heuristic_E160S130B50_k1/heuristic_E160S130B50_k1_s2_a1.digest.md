## H. HEADER
t=0-13017 unit_id=behavior-heuristic-ref-v1/heuristic_E160S130B50_k1/s2_a1 controller=heuristic condition=heuristic_E160S130B50_k1 config=econ_m160_s130_b50_1x arm=k1 K=None jitter_cv=0.0 seed=2
t=0-13017 outcome=loss survival=13017/18000 realized_gap=? cv=? dispatches=0 log_steps=297 deposits(bin)=85
t=0-13017 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-13017 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13017 digest_version=1.1 est_tokens=5612 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=5 B=14 (OBS t=2000) I=100.0
t=3600 20% T=39 P=15 B=26 (OBS t=3500) I=100.0
t=5400 30% T=27 P=19 B=37 (OBS t=5500) I=100.0
t=7200 40% T=26 P=28 B=33 (OBS t=7000) I=100.0
t=9000 50% T=20 P=16 B=27 (OBS t=9000) I=100.0
t=10800 60% T=9 P=8 B=22 (OBS t=11000) I=100.0
t=12600 70% T=2 P=0 B=17 (OBS t=12503) I=76.9
t=1485 power first <= 25% (controller critical= readout)
t=2220 power first <= 10% (controller critical= readout)
t=2646 biofilter first <= 25% (controller critical= readout)
t=11480 thermal first <= 25% (controller critical= readout)
t=12396 power first <= 0% (controller critical= readout)
t=12531 thermal first <= 10% (controller critical= readout)
t=12297 integrity first < 100 (99.90)
t=13017 integrity floor 0.00
t=13017 DEATH killing lane (last critical readout): thermal (1% at t=12693)

## T. TRIP/CYCLE TABLE
t=21-684 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=684-1661 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1661-2396 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2396-3373 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3373-4108 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4108-5085 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5085-5820 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5820-6373 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=6373-6865 A0.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6865-7369 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7369-8018 A0.C11 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=8018-8510 A0.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=8510-9014 A0.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=9014-9628 A0.C14 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=9628-10129 A0.C15 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=10129-10718 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10718-11309 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11309-11874 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11874-12552 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12552-13018 A0.C20 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t
t=0-13017 A0 SUMMARY cycles=20 gathers/trip={1: 10, 2: 3, 4: 7} zone_lanes={'T': 12, 'B/T': 12, 'P': 20} mean_cycle=650t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 19, 'process': 43, 'deposit': 43}
t=22-685 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=685-1662 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1662-2397 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2397-3374 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3374-4109 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4109-5086 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5086-5821 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5821-6374 A1.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=6374-6866 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6866-7370 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7370-8019 A1.C11 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=8019-8511 A1.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=8511-9015 A1.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=9015-9592 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9592-10169 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10169-10760 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10760-11350 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11350-11871 A1.C18 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=11871-12548 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12548-13018 A1.C20 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t
t=0-13017 A1 SUMMARY cycles=20 gathers/trip={1: 11, 2: 2, 4: 7} zone_lanes={'T': 12, 'B/T': 12, 'P': 19} mean_cycle=650t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 43, 'noop': 19, 'process': 42, 'deposit': 42}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=12297-12527 E.2 integrity 100.0->76.9 (declining)
t=12396 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=12807-13017 E.4 integrity 76.9->0.0 (declining)
t=13018 E.5 end of metrics log outcome=loss
t=11819-13017 TERMINAL SEGMENT (last 15 logged steps):
t=11819 A1 process critical=power(5%) energy=93
t=11821 A0 noop critical=power(5%) energy=90
t=11822 A0 process critical=power(5%) energy=90
t=11850 A1 deposit critical=power(5%) energy=97
t=11853 A0 deposit critical=power(5%) energy=94
t=12042 A1 gather critical=power(5%) energy=83
t=12045 A0 gather critical=power(5%) energy=81
t=12396 A1 noop critical=power(0%) energy=91
t=12408 A1 process critical=power(0%) energy=93
t=12412 A0 noop critical=power(0%) energy=90
t=12413 A0 process critical=power(0%) energy=90
t=12527 A1 deposit critical=power(0%) energy=100
t=12531 A0 deposit critical=thermal(3%) energy=100
t=12689 A1 gather critical=thermal(1%) energy=88
t=12693 A0 gather critical=thermal(1%) energy=88

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:30 A1:30
t=3600-5400 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=42 | per-agent A0:26 A1:26
t=5400-7200 log_steps=42 {'noop': 6, 'process': 14, 'deposit': 14, 'gather': 8} bin_action_starts=34 | per-agent A0:21 A1:21
t=7200-9000 log_steps=36 {'noop': 8, 'process': 10, 'deposit': 10, 'gather': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=9000-10800 log_steps=27 {'gather': 7, 'noop': 6, 'process': 7, 'deposit': 7} bin_action_starts=26 | per-agent A0:15 A1:12
t=10800-12600 log_steps=24 {'gather': 6, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=12600-14400 log_steps=2 {'gather': 2} bin_action_starts=4 | per-agent A0:1 A1:1
t=0-13017 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:2 5000:1 7000:2 8000:1 11000:2 12000:1
t=0-13017 gathers in a zone not serving the critical lane at dispatch: 12/87

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=2 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=88
t=163 A1 gather critical=thermal(38%) energy=88
t=178 A0 gather critical=thermal(38%) energy=88
t=179 A1 gather critical=thermal(38%) energy=88
t=194 A0 gather critical=thermal(38%) energy=87
t=195 A1 gather critical=thermal(38%) energy=87
t=210 A0 gather critical=thermal(37%) energy=86
t=211 A1 gather critical=thermal(37%) energy=86
t=508 A0 noop critical=thermal(34%) energy=91
t=520 A1 noop critical=thermal(34%) energy=93
t=532 A0 process critical=thermal(34%) energy=95
t=533 A1 process critical=thermal(34%) energy=95
t=563 A0 deposit critical=thermal(33%) energy=99
t=564 A1 deposit critical=biofilter(37%) energy=99
t=565 A0 process critical=biofilter(37%) energy=99
t=566 A1 process critical=biofilter(37%) energy=99
t=596 A0 deposit critical=biofilter(37%) energy=100
t=597 A1 deposit critical=biofilter(37%) energy=100
t=598 A0 process critical=biofilter(37%) energy=100
t=599 A1 process critical=biofilter(37%) energy=100
t=629 A0 deposit critical=biofilter(37%) energy=100
t=630 A1 deposit critical=biofilter(37%) energy=100
t=631 A0 process critical=biofilter(37%) energy=100
t=632 A1 process critical=biofilter(37%) energy=100
t=662 A0 deposit critical=biofilter(36%) energy=100
t=663 A1 deposit critical=biofilter(36%) energy=100
t=934 A0 gather critical=power(32%) energy=81
t=935 A1 gather critical=power(32%) energy=81
t=950 A0 gather critical=power(31%) energy=80
t=951 A1 gather critical=power(31%) energy=80
t=966 A0 gather critical=power(31%) energy=79
t=967 A1 gather critical=power(31%) energy=79
t=982 A0 gather critical=power(31%) energy=79
t=983 A1 gather critical=power(31%) energy=79
t=1485 A0 noop critical=power(21%) energy=90
t=1497 A1 noop critical=power(21%) energy=92
t=1509 A0 process critical=power(20%) energy=94
t=1510 A1 process critical=power(20%) energy=94
t=1540 A0 deposit critical=power(20%) energy=98
t=1541 A1 deposit critical=power(20%) energy=98
t=1542 A0 process critical=power(20%) energy=98
t=1543 A1 process critical=power(20%) energy=98
t=1573 A0 deposit critical=power(19%) energy=100
t=1574 A1 deposit critical=power(19%) energy=100
t=1575 A0 process critical=power(19%) energy=100
t=1576 A1 process critical=power(19%) energy=100
t=1606 A0 deposit critical=power(18%) energy=100
t=1607 A1 deposit critical=power(18%) energy=100
t=1608 A0 process critical=power(18%) energy=100
t=1609 A1 process critical=power(18%) energy=100
t=1639 A0 deposit critical=power(18%) energy=100
t=1640 A1 deposit critical=power(18%) energy=100
t=1832 A0 gather critical=power(14%) energy=86
t=1833 A1 gather critical=power(14%) energy=86
t=1848 A0 gather critical=power(14%) energy=86
t=1849 A1 gather critical=power(14%) energy=86
t=1864 A0 gather critical=power(13%) energy=86
t=1865 A1 gather critical=power(13%) energy=86
t=1880 A0 gather critical=power(13%) energy=85
t=1881 A1 gather critical=power(13%) energy=85
t=2220 A0 noop critical=power(6%) energy=91
t=2232 A1 noop critical=power(6%) energy=92
t=2244 A0 process critical=power(6%) energy=94
t=2245 A1 process critical=power(6%) energy=94
t=2275 A0 deposit critical=power(5%) energy=98
t=2276 A1 deposit critical=power(11%) energy=98
t=2277 A0 process critical=power(17%) energy=99
t=2278 A1 process critical=power(17%) energy=99
t=2308 A0 deposit critical=power(17%) energy=100
t=2309 A1 deposit critical=power(23%) energy=100
t=2310 A0 process critical=biofilter(27%) energy=100
t=2311 A1 process critical=biofilter(27%) energy=100
t=2341 A0 deposit critical=biofilter(27%) energy=100
t=2342 A1 deposit critical=biofilter(27%) energy=100
t=2343 A0 process critical=biofilter(27%) energy=100
t=2344 A1 process critical=biofilter(27%) energy=100
t=2374 A0 deposit critical=biofilter(27%) energy=100
t=2375 A1 deposit critical=biofilter(27%) energy=100
t=2646 A0 gather critical=biofilter(25%) energy=81
t=2647 A1 gather critical=biofilter(25%) energy=81
t=2662 A0 gather critical=biofilter(25%) energy=80
t=2663 A1 gather critical=biofilter(25%) energy=80
t=2678 A0 gather critical=biofilter(25%) energy=80
t=2679 A1 gather critical=biofilter(25%) energy=80
t=2694 A0 gather critical=biofilter(25%) energy=79
t=2695 A1 gather critical=biofilter(25%) energy=79
t=3197 A0 noop critical=biofilter(22%) energy=91
t=3209 A1 noop critical=biofilter(22%) energy=93
t=3221 A0 process critical=biofilter(22%) energy=95
t=3222 A1 process critical=biofilter(22%) energy=95
t=3252 A0 deposit critical=biofilter(22%) energy=99
t=3253 A1 deposit critical=biofilter(26%) energy=99
t=3254 A0 process critical=biofilter(30%) energy=99
t=3255 A1 process critical=biofilter(30%) energy=99
t=3285 A0 deposit critical=biofilter(30%) energy=100
t=3286 A1 deposit critical=power(33%) energy=100
t=3287 A0 process critical=power(33%) energy=100
t=3288 A1 process critical=power(33%) energy=100
t=3318 A0 deposit critical=power(33%) energy=100
t=3319 A1 deposit critical=power(33%) energy=100
t=3320 A0 process critical=power(33%) energy=100
t=3321 A1 process critical=power(33%) energy=100
t=3351 A0 deposit critical=power(32%) energy=100
t=3352 A1 deposit critical=power(32%) energy=100
t=3544 A0 gather critical=power(28%) energy=86
t=3545 A1 gather critical=power(28%) energy=86
t=3560 A0 gather critical=power(28%) energy=86
t=3561 A1 gather critical=power(28%) energy=86
t=3576 A0 gather critical=power(28%) energy=86
t=3577 A1 gather critical=power(28%) energy=86
t=3592 A0 gather critical=power(27%) energy=85
t=3593 A1 gather critical=power(27%) energy=85
t=3932 A0 noop critical=power(21%) energy=91
t=3944 A1 noop critical=power(20%) energy=92
t=3956 A0 process critical=power(20%) energy=94
t=3957 A1 process critical=power(20%) energy=94
t=3987 A0 deposit critical=power(20%) energy=98
t=3988 A1 deposit critical=power(26%) energy=98
t=3989 A0 process critical=power(31%) energy=99
t=3990 A1 process critical=power(31%) energy=99
t=4020 A0 deposit critical=power(31%) energy=100
t=4021 A1 deposit critical=power(37%) energy=100
t=4022 A0 process critical=power(43%) energy=100
t=4023 A1 process critical=power(43%) energy=100
t=4053 A0 deposit critical=power(42%) energy=100
t=4054 A1 deposit critical=power(48%) energy=100
t=4055 A0 process critical=biofilter(50%) energy=100
t=4056 A1 process critical=biofilter(50%) energy=100
t=4086 A0 deposit critical=biofilter(49%) energy=100
t=4087 A1 deposit critical=biofilter(49%) energy=100
t=4358 A0 gather critical=biofilter(48%) energy=81
t=4359 A1 gather critical=biofilter(48%) energy=81
t=4374 A0 gather critical=biofilter(48%) energy=80
t=4375 A1 gather critical=biofilter(48%) energy=80
t=4390 A0 gather critical=biofilter(48%) energy=80
t=4391 A1 gather critical=biofilter(48%) energy=80
t=4406 A0 gather critical=biofilter(48%) energy=79
t=4407 A1 gather critical=biofilter(48%) energy=79
t=4909 A0 noop critical=biofilter(45%) energy=91
t=4921 A1 noop critical=biofilter(45%) energy=93
t=4933 A0 process critical=biofilter(45%) energy=95
t=4934 A1 process critical=biofilter(45%) energy=95
t=4964 A0 deposit critical=biofilter(45%) energy=99
t=4965 A1 deposit critical=power(48%) energy=99
t=4966 A0 process critical=power(48%) energy=99
t=4967 A1 process critical=power(48%) energy=99
t=4997 A0 deposit critical=power(48%) energy=100
t=4998 A1 deposit critical=power(48%) energy=100
t=4999 A0 process critical=power(48%) energy=100
t=5000 A1 process critical=power(48%) energy=100
t=5030 A0 deposit critical=power(47%) energy=100
t=5031 A1 deposit critical=power(47%) energy=100
t=5032 A0 process critical=power(47%) energy=100
t=5033 A1 process critical=power(47%) energy=100
t=5063 A0 deposit critical=power(46%) energy=100
t=5064 A1 deposit critical=power(46%) energy=100
t=5256 A0 gather critical=power(43%) energy=86
t=5257 A1 gather critical=power(43%) energy=86
t=5272 A0 gather critical=power(42%) energy=86
t=5273 A1 gather critical=power(42%) energy=86
t=5288 A0 gather critical=power(42%) energy=86
t=5289 A1 gather critical=power(42%) energy=86
t=5304 A0 gather critical=power(42%) energy=85
t=5305 A1 gather critical=power(42%) energy=85
t=5644 A0 noop critical=power(35%) energy=91
t=5656 A1 noop critical=power(35%) energy=92
t=5668 A0 process critical=power(34%) energy=94
t=5669 A1 process critical=power(34%) energy=94
t=5699 A0 deposit critical=power(34%) energy=98
t=5700 A1 deposit critical=power(40%) energy=98
t=5701 A0 process critical=power(46%) energy=99
t=5702 A1 process critical=power(46%) energy=99
t=5732 A0 deposit critical=power(45%) energy=100
t=5733 A1 deposit critical=thermal(51%) energy=100
t=5734 A0 process critical=thermal(51%) energy=100
t=5735 A1 process critical=thermal(51%) energy=100
t=5765 A0 deposit critical=thermal(50%) energy=100
t=5766 A1 deposit critical=thermal(50%) energy=100
t=5767 A0 process critical=thermal(50%) energy=100
t=5768 A1 process critical=thermal(50%) energy=100
t=5798 A0 deposit critical=thermal(50%) energy=100
t=5799 A1 deposit critical=thermal(50%) energy=100
t=5961 A0 gather critical=thermal(48%) energy=88
t=5962 A1 gather critical=thermal(48%) energy=88
t=5977 A0 gather critical=thermal(48%) energy=88
t=5978 A1 gather critical=thermal(48%) energy=88
t=6263 A0 noop critical=thermal(45%) energy=91
t=6275 A1 noop critical=thermal(44%) energy=93
t=6287 A0 process critical=thermal(44%) energy=95
t=6288 A1 process critical=thermal(44%) energy=95
t=6318 A0 deposit critical=thermal(44%) energy=99
t=6319 A1 deposit critical=thermal(48%) energy=99
t=6320 A0 process critical=thermal(52%) energy=99
t=6321 A1 process critical=thermal(52%) energy=99
t=6351 A0 deposit critical=thermal(51%) energy=100
t=6352 A1 deposit critical=thermal(53%) energy=100
t=6514 A0 gather critical=thermal(54%) energy=88
t=6515 A1 gather critical=thermal(53%) energy=88
t=6788 A0 noop critical=thermal(50%) energy=90
t=6800 A1 noop critical=thermal(50%) energy=92
t=6812 A0 process critical=thermal(50%) energy=94
t=6813 A1 process critical=thermal(50%) energy=94
t=6843 A0 deposit critical=thermal(50%) energy=98
t=6844 A1 deposit critical=thermal(52%) energy=98
t=7006 A0 gather critical=thermal(52%) energy=87
t=7007 A1 gather critical=thermal(52%) energy=87
t=7292 A0 noop critical=thermal(48%) energy=90
t=7304 A1 noop critical=thermal(48%) energy=92
t=7316 A0 process critical=thermal(48%) energy=94
t=7317 A1 process critical=thermal(48%) energy=94
t=7347 A0 deposit critical=thermal(48%) energy=98
t=7348 A1 deposit critical=power(49%) energy=98
t=7540 A0 gather critical=power(46%) energy=84
t=7541 A1 gather critical=power(46%) energy=84
t=7556 A0 gather critical=power(45%) energy=84
t=7557 A1 gather critical=power(45%) energy=84
t=7908 A0 noop critical=power(38%) energy=91
t=7920 A1 noop critical=power(38%) energy=93
t=7932 A0 process critical=power(38%) energy=95
t=7933 A1 process critical=power(38%) energy=95
t=7963 A0 deposit critical=power(37%) energy=99
t=7964 A1 deposit critical=power(43%) energy=99
t=7965 A0 process critical=thermal(44%) energy=99
t=7966 A1 process critical=thermal(44%) energy=99
t=7996 A0 deposit critical=thermal(44%) energy=100
t=7997 A1 deposit critical=thermal(44%) energy=100
t=8159 A0 gather critical=thermal(42%) energy=88
t=8160 A1 gather critical=thermal(42%) energy=88
t=8433 A0 noop critical=thermal(38%) energy=90
t=8445 A1 noop critical=thermal(38%) energy=92
t=8457 A0 process critical=thermal(38%) energy=94
t=8458 A1 process critical=thermal(38%) energy=94
t=8488 A0 deposit critical=thermal(38%) energy=98
t=8489 A1 deposit critical=thermal(40%) energy=98
t=8651 A0 gather critical=power(40%) energy=87
t=8652 A1 gather critical=power(40%) energy=87
t=8937 A0 noop critical=power(34%) energy=90
t=8949 A1 noop critical=power(34%) energy=92
t=8961 A0 process critical=power(34%) energy=94
t=8962 A1 process critical=power(34%) energy=94
t=8992 A0 deposit critical=power(33%) energy=98
t=8993 A1 deposit critical=power(33%) energy=98
t=9185 A0 gather critical=power(29%) energy=84
t=9186 A1 gather critical=power(29%) energy=84
t=9201 A0 gather critical=power(29%) energy=84
t=9528 A1 noop critical=power(22%) energy=90
t=9540 A1 process critical=power(22%) energy=92
t=9543 A0 noop critical=power(22%) energy=90
t=9544 A0 process critical=power(22%) energy=90
t=9571 A1 deposit critical=power(22%) energy=96
t=9575 A0 deposit critical=power(26%) energy=94
t=9576 A0 process critical=power(32%) energy=94
t=9607 A0 deposit critical=power(31%) energy=98
t=9763 A1 gather critical=power(30%) energy=83
t=9769 A0 gather critical=power(30%) energy=87
t=10054 A0 noop critical=power(24%) energy=91
t=10066 A0 process critical=power(24%) energy=92
t=10108 A0 deposit critical=power(23%) energy=98
t=10116 A1 noop critical=power(23%) energy=90
t=10117 A1 process critical=power(23%) energy=90
t=10148 A1 deposit critical=power(22%) energy=94
t=10300 A0 gather critical=power(23%) energy=84
t=10340 A1 gather critical=power(23%) energy=81
t=10643 A0 noop critical=power(17%) energy=90
t=10655 A0 process critical=power(16%) energy=92
t=10697 A0 deposit critical=power(15%) energy=98
t=10707 A1 noop critical=power(19%) energy=90
t=10708 A1 process critical=power(19%) energy=90
t=10739 A1 deposit critical=power(19%) energy=94
t=10889 A0 gather critical=power(18%) energy=84
t=10931 A1 gather critical=power(17%) energy=81
t=11234 A0 noop critical=power(11%) energy=90
t=11246 A0 process critical=power(11%) energy=92
t=11288 A0 deposit critical=power(10%) energy=98
t=11297 A1 noop critical=power(14%) energy=90
t=11298 A1 process critical=power(14%) energy=90
t=11329 A1 deposit critical=power(13%) energy=94
t=11480 A0 gather critical=thermal(12%) energy=84
t=11491 A1 gather critical=thermal(12%) energy=83
t=11807 A1 noop critical=power(6%) energy=91
t=11819 A1 process critical=power(5%) energy=93
t=11821 A0 noop critical=power(5%) energy=90
t=11822 A0 process critical=power(5%) energy=90
t=11850 A1 deposit critical=power(5%) energy=97
t=11853 A0 deposit critical=power(5%) energy=94
t=12042 A1 gather critical=power(5%) energy=83
t=12045 A0 gather critical=power(5%) energy=81
t=12396 A1 noop critical=power(0%) energy=91
t=12408 A1 process critical=power(0%) energy=93
t=12412 A0 noop critical=power(0%) energy=90
t=12413 A0 process critical=power(0%) energy=90
t=12527 A1 deposit critical=power(0%) energy=100
t=12531 A0 deposit critical=thermal(3%) energy=100
t=12689 A1 gather critical=thermal(1%) energy=88
t=12693 A0 gather critical=thermal(1%) energy=88
