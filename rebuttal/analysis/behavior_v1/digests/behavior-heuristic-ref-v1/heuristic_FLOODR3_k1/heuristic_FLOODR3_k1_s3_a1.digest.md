## H. HEADER
t=0-12463 unit_id=behavior-heuristic-ref-v1/heuristic_FLOODR3_k1/s3_a1 controller=heuristic condition=heuristic_FLOODR3_k1 config=flood_r3bypass_1x arm=k1 K=None jitter_cv=0.0 seed=3
t=0-12463 outcome=loss survival=12463/18000 realized_gap=? cv=? dispatches=0 log_steps=222 deposits(bin)=64
t=0-12463 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12463 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12463 digest_version=1.1 est_tokens=4439 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3500) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5500) I=100.0
t=7200 40% T=23 P=25 B=36 (OBS t=7010) I=100.0
t=9000 50% T=18 P=17 B=31 (OBS t=9000) I=100.0
t=10800 60% T=10 P=2 B=27 (OBS t=11000) I=100.0
t=1497 power first <= 25% (controller critical= readout)
t=3197 biofilter first <= 25% (controller critical= readout)
t=11987 power first <= 10% (controller critical= readout)
t=11987 power first <= 0% (controller critical= readout)
t=11220 integrity first < 100 (99.90)
t=12463 integrity floor 0.00
t=12463 DEATH killing lane (last critical readout): power (0% at t=12388)

## T. TRIP/CYCLE TABLE
t=21-684 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=684-1661 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1661-2396 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2396-3373 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3373-4108 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4108-5086 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5086-6592 A0.C7 Z0>Z5>Z3>Z5 139t | gather x2 Z3(P)x2 | >Z0 775t | process x2 | deposit x2
t=6592-7113 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=7113-8135 A0.C9 Z0>Z5>Z3 139t | gather x1 Z3(P) | >Z0 468t | process x1 | deposit x1
t=8135-8716 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8716-9289 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9289-12217 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 2487t | process x1 | deposit x1
t=12217-12463 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 ?t
t=0-12463 A0 SUMMARY cycles=13 gathers/trip={1: 5, 2: 2, 4: 6} zone_lanes={'T': 6, 'B/T': 12, 'P': 15} mean_cycle=957t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 33, 'noop': 12, 'process': 32, 'deposit': 32}
t=22-685 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=685-1662 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1662-2397 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2397-3374 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3374-4109 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4109-5087 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5087-6593 A1.C7 Z0>Z5>Z3>Z5 139t | gather x2 Z3(P)x2 | >Z0 775t | process x2 | deposit x2
t=6593-7075 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7075-8166 A1.C9 Z0>Z5>Z3 139t | gather x2 Z3(P)x2 | >Z0 484t | process x2 | deposit x2
t=8166-8719 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8719-9253 A1.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=9253-12135 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 2376t | process x1 | deposit x1
t=12135-12463 A1.C13 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 ?t
t=0-12463 A1 SUMMARY cycles=13 gathers/trip={1: 4, 2: 2, 3: 1, 4: 6} zone_lanes={'T': 6, 'B/T': 12, 'P': 17} mean_cycle=957t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 35, 'noop': 12, 'process': 32, 'deposit': 32}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5000-7200 E.2 config disaster flood routes=[3]
t=5000 E.3 active disaster flood zones=[]
t=5000 E.4 traversable_routes 8->7
t=7200 E.5 disaster ended flood zones=[]
t=7200 E.6 traversable_routes 7->8
t=9500-11700 E.7 config disaster flood routes=[3]
t=9500 E.8 active disaster flood zones=[]
t=9500 E.9 traversable_routes 8->7
t=11220-12114 E.10 integrity 100.0->10.5 (declining)
t=11700 E.11 disaster ended flood zones=[]
t=11700 E.12 traversable_routes 7->8
t=11987 E.13 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=12358-12463 E.14 integrity 10.5->0.0 (declining, until end)
t=12463 E.15 end of metrics log outcome=loss
t=9236-12463 TERMINAL SEGMENT (last 15 logged steps):
t=9236 A0 noop critical=power(31%) energy=90
t=9237 A0 process critical=power(31%) energy=90
t=9268 A0 deposit critical=power(30%) energy=94
t=9424 A1 gather critical=power(29%) energy=85
t=9460 A0 gather critical=power(29%) energy=81
t=11987 A1 noop critical=power(0%) energy=90
t=11988 A1 process critical=power(0%) energy=90
t=12114 A1 deposit critical=power(0%) energy=100
t=12164 A0 noop critical=power(1%) energy=90
t=12165 A0 process critical=power(1%) energy=90
t=12196 A0 deposit critical=power(1%) energy=94
t=12306 A1 gather critical=power(1%) energy=86
t=12322 A1 gather critical=power(1%) energy=86
t=12338 A1 gather critical=power(0%) energy=86
t=12388 A0 gather critical=power(0%) energy=81

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:30 A1:30
t=3600-5400 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=32 | per-agent A0:22 A1:22
t=5400-7200 log_steps=25 {'gather': 7, 'noop': 4, 'process': 7, 'deposit': 7} bin_action_starts=22 | per-agent A0:14 A1:11
t=7200-9000 log_steps=21 {'gather': 7, 'noop': 4, 'process': 5, 'deposit': 5} bin_action_starts=22 | per-agent A0:9 A1:12
t=9000-10800 log_steps=8 {'noop': 2, 'process': 2, 'deposit': 2, 'gather': 2} bin_action_starts=8 | per-agent A0:4 A1:4
t=10800-12600 log_steps=10 {'noop': 2, 'process': 2, 'deposit': 2, 'gather': 4} bin_action_starts=12 | per-agent A0:4 A1:6
t=0-12463 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:2 6000:3 7000:1
t=0-12463 gathers in a zone not serving the critical lane at dispatch: 9/68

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
t=210 A0 gather critical=thermal(38%) energy=86
t=211 A1 gather critical=thermal(38%) energy=86
t=508 A0 noop critical=thermal(35%) energy=91
t=520 A1 noop critical=thermal(35%) energy=93
t=532 A0 process critical=thermal(35%) energy=95
t=533 A1 process critical=thermal(35%) energy=95
t=563 A0 deposit critical=thermal(34%) energy=99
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
t=662 A0 deposit critical=biofilter(37%) energy=100
t=663 A1 deposit critical=biofilter(37%) energy=100
t=934 A0 gather critical=power(35%) energy=81
t=935 A1 gather critical=power(35%) energy=81
t=950 A0 gather critical=power(34%) energy=80
t=951 A1 gather critical=power(34%) energy=80
t=966 A0 gather critical=power(34%) energy=79
t=967 A1 gather critical=power(34%) energy=79
t=982 A0 gather critical=power(34%) energy=79
t=983 A1 gather critical=power(34%) energy=79
t=1485 A0 noop critical=power(26%) energy=90
t=1497 A1 noop critical=power(25%) energy=92
t=1509 A0 process critical=power(25%) energy=94
t=1510 A1 process critical=power(25%) energy=94
t=1540 A0 deposit critical=power(25%) energy=98
t=1541 A1 deposit critical=power(25%) energy=98
t=1542 A0 process critical=power(25%) energy=98
t=1543 A1 process critical=power(25%) energy=98
t=1573 A0 deposit critical=power(24%) energy=100
t=1574 A1 deposit critical=power(24%) energy=100
t=1575 A0 process critical=power(24%) energy=100
t=1576 A1 process critical=power(24%) energy=100
t=1606 A0 deposit critical=power(24%) energy=100
t=1607 A1 deposit critical=power(24%) energy=100
t=1608 A0 process critical=power(24%) energy=100
t=1609 A1 process critical=power(24%) energy=100
t=1639 A0 deposit critical=power(23%) energy=100
t=1640 A1 deposit critical=power(23%) energy=100
t=1832 A0 gather critical=power(20%) energy=86
t=1833 A1 gather critical=power(20%) energy=86
t=1848 A0 gather critical=power(20%) energy=86
t=1849 A1 gather critical=power(20%) energy=86
t=1864 A0 gather critical=power(19%) energy=86
t=1865 A1 gather critical=power(19%) energy=86
t=1880 A0 gather critical=power(19%) energy=85
t=1881 A1 gather critical=power(19%) energy=85
t=2220 A0 noop critical=power(14%) energy=91
t=2232 A1 noop critical=power(13%) energy=92
t=2244 A0 process critical=power(13%) energy=94
t=2245 A1 process critical=power(13%) energy=94
t=2275 A0 deposit critical=power(13%) energy=98
t=2276 A1 deposit critical=power(19%) energy=98
t=2277 A0 process critical=power(25%) energy=99
t=2278 A1 process critical=power(25%) energy=99
t=2308 A0 deposit critical=power(24%) energy=100
t=2309 A1 deposit critical=biofilter(29%) energy=100
t=2310 A0 process critical=biofilter(29%) energy=100
t=2311 A1 process critical=biofilter(29%) energy=100
t=2341 A0 deposit critical=biofilter(29%) energy=100
t=2342 A1 deposit critical=biofilter(29%) energy=100
t=2343 A0 process critical=biofilter(29%) energy=100
t=2344 A1 process critical=biofilter(29%) energy=100
t=2374 A0 deposit critical=biofilter(29%) energy=100
t=2375 A1 deposit critical=biofilter(29%) energy=100
t=2646 A0 gather critical=biofilter(28%) energy=81
t=2647 A1 gather critical=biofilter(28%) energy=81
t=2662 A0 gather critical=biofilter(28%) energy=80
t=2663 A1 gather critical=biofilter(28%) energy=80
t=2678 A0 gather critical=biofilter(28%) energy=80
t=2679 A1 gather critical=biofilter(28%) energy=80
t=2694 A0 gather critical=biofilter(28%) energy=79
t=2695 A1 gather critical=biofilter(28%) energy=79
t=3197 A0 noop critical=biofilter(25%) energy=91
t=3209 A1 noop critical=biofilter(25%) energy=93
t=3221 A0 process critical=biofilter(25%) energy=95
t=3222 A1 process critical=biofilter(25%) energy=95
t=3252 A0 deposit critical=biofilter(25%) energy=99
t=3253 A1 deposit critical=biofilter(29%) energy=99
t=3254 A0 process critical=biofilter(33%) energy=99
t=3255 A1 process critical=biofilter(33%) energy=99
t=3285 A0 deposit critical=biofilter(33%) energy=100
t=3286 A1 deposit critical=biofilter(37%) energy=100
t=3287 A0 process critical=biofilter(41%) energy=100
t=3288 A1 process critical=biofilter(41%) energy=100
t=3318 A0 deposit critical=biofilter(41%) energy=100
t=3319 A1 deposit critical=power(44%) energy=100
t=3320 A0 process critical=power(44%) energy=100
t=3321 A1 process critical=power(44%) energy=100
t=3351 A0 deposit critical=power(43%) energy=100
t=3352 A1 deposit critical=power(43%) energy=100
t=3544 A0 gather critical=power(40%) energy=86
t=3545 A1 gather critical=power(40%) energy=86
t=3560 A0 gather critical=power(40%) energy=86
t=3561 A1 gather critical=power(40%) energy=86
t=3576 A0 gather critical=power(39%) energy=86
t=3577 A1 gather critical=power(39%) energy=86
t=3592 A0 gather critical=power(39%) energy=85
t=3593 A1 gather critical=power(39%) energy=85
t=3932 A0 noop critical=power(34%) energy=91
t=3944 A1 noop critical=power(33%) energy=92
t=3956 A0 process critical=power(33%) energy=94
t=3957 A1 process critical=power(33%) energy=94
t=3987 A0 deposit critical=power(33%) energy=98
t=3988 A1 deposit critical=power(39%) energy=98
t=3989 A0 process critical=power(45%) energy=99
t=3990 A1 process critical=power(45%) energy=99
t=4020 A0 deposit critical=power(44%) energy=100
t=4021 A1 deposit critical=power(50%) energy=100
t=4022 A0 process critical=biofilter(53%) energy=100
t=4023 A1 process critical=biofilter(53%) energy=100
t=4053 A0 deposit critical=biofilter(53%) energy=100
t=4054 A1 deposit critical=biofilter(53%) energy=100
t=4055 A0 process critical=biofilter(53%) energy=100
t=4056 A1 process critical=biofilter(53%) energy=100
t=4086 A0 deposit critical=biofilter(53%) energy=100
t=4087 A1 deposit critical=biofilter(53%) energy=100
t=4358 A0 gather critical=biofilter(52%) energy=81
t=4359 A1 gather critical=biofilter(52%) energy=81
t=4374 A0 gather critical=biofilter(52%) energy=80
t=4375 A1 gather critical=biofilter(52%) energy=80
t=4390 A0 gather critical=biofilter(52%) energy=80
t=4391 A1 gather critical=biofilter(52%) energy=80
t=4406 A0 gather critical=biofilter(52%) energy=79
t=4407 A1 gather critical=biofilter(52%) energy=79
t=4909 A0 noop critical=biofilter(49%) energy=91
t=4921 A1 noop critical=biofilter(49%) energy=93
t=4933 A0 process critical=biofilter(49%) energy=95
t=4934 A1 process critical=biofilter(49%) energy=95
t=4964 A0 deposit critical=biofilter(49%) energy=99
t=4965 A1 deposit critical=biofilter(53%) energy=99
t=4966 A0 process critical=biofilter(57%) energy=99
t=4967 A1 process critical=biofilter(57%) energy=99
t=4997 A0 deposit critical=biofilter(57%) energy=100
t=4998 A1 deposit critical=biofilter(61%) energy=100
t=4999 A0 process critical=power(64%) energy=100
t=5000 A1 process critical=power(64%) energy=100
t=5030 A0 deposit critical=power(64%) energy=100
t=5031 A1 deposit critical=power(63%) energy=100
t=5032 A0 process critical=power(63%) energy=100
t=5033 A1 process critical=power(63%) energy=100
t=5063 A0 deposit critical=power(63%) energy=100
t=5064 A1 deposit critical=power(63%) energy=100
t=5547 A0 gather critical=power(55%) energy=65
t=5548 A1 gather critical=power(55%) energy=65
t=5563 A0 gather critical=power(55%) energy=65
t=5564 A1 gather critical=power(55%) energy=65
t=6482 A0 noop critical=power(40%) energy=91
t=6494 A1 noop critical=power(39%) energy=93
t=6506 A0 process critical=power(39%) energy=95
t=6507 A1 process critical=power(39%) energy=95
t=6537 A0 deposit critical=power(39%) energy=99
t=6538 A1 deposit critical=power(45%) energy=99
t=6539 A0 process critical=thermal(51%) energy=99
t=6540 A1 process critical=thermal(51%) energy=99
t=6570 A0 deposit critical=power(50%) energy=100
t=6571 A1 deposit critical=thermal(50%) energy=100
t=6733 A0 gather critical=thermal(49%) energy=88
t=6734 A1 gather critical=thermal(49%) energy=88
t=6749 A0 gather critical=thermal(49%) energy=88
t=7010 A1 noop critical=thermal(46%) energy=91
t=7022 A1 process critical=thermal(46%) energy=92
t=7027 A0 noop critical=thermal(46%) energy=90
t=7028 A0 process critical=thermal(46%) energy=90
t=7053 A1 deposit critical=thermal(45%) energy=96
t=7059 A0 deposit critical=power(48%) energy=94
t=7060 A0 process critical=power(48%) energy=94
t=7091 A0 deposit critical=power(48%) energy=99
t=7536 A1 gather critical=power(40%) energy=62
t=7552 A1 gather critical=power(40%) energy=61
t=7574 A0 gather critical=power(40%) energy=64
t=8057 A1 noop critical=power(32%) energy=91
t=8069 A0 noop critical=power(32%) energy=92
t=8081 A1 process critical=power(31%) energy=95
t=8082 A0 process critical=power(31%) energy=94
t=8112 A1 deposit critical=power(31%) energy=99
t=8113 A0 deposit critical=power(37%) energy=98
t=8114 A1 process critical=power(39%) energy=99
t=8145 A1 deposit critical=power(38%) energy=100
t=8306 A0 gather critical=power(40%) energy=85
t=8337 A1 gather critical=power(39%) energy=86
t=8652 A0 noop critical=power(34%) energy=91
t=8664 A0 process critical=power(34%) energy=93
t=8666 A1 noop critical=power(34%) energy=90
t=8667 A1 process critical=power(34%) energy=90
t=8695 A0 deposit critical=power(33%) energy=97
t=8698 A1 deposit critical=power(37%) energy=94
t=8860 A1 gather critical=power(37%) energy=83
t=8887 A0 gather critical=power(36%) energy=83
t=9178 A1 noop critical=power(31%) energy=91
t=9190 A1 process critical=power(31%) energy=93
t=9232 A1 deposit critical=power(31%) energy=99
t=9236 A0 noop critical=power(31%) energy=90
t=9237 A0 process critical=power(31%) energy=90
t=9268 A0 deposit critical=power(30%) energy=94
t=9424 A1 gather critical=power(29%) energy=85
t=9460 A0 gather critical=power(29%) energy=81
t=11987 A1 noop critical=power(0%) energy=90
t=11988 A1 process critical=power(0%) energy=90
t=12114 A1 deposit critical=power(0%) energy=100
t=12164 A0 noop critical=power(1%) energy=90
t=12165 A0 process critical=power(1%) energy=90
t=12196 A0 deposit critical=power(1%) energy=94
t=12306 A1 gather critical=power(1%) energy=86
t=12322 A1 gather critical=power(1%) energy=86
t=12338 A1 gather critical=power(0%) energy=86
t=12388 A0 gather critical=power(0%) energy=81
