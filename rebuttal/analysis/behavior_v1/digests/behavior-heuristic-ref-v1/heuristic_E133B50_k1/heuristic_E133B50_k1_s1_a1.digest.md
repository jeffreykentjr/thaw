## H. HEADER
t=0-13714 unit_id=behavior-heuristic-ref-v1/heuristic_E133B50_k1/s1_a1 controller=heuristic condition=heuristic_E133B50_k1 config=econ_m133_b50_1x arm=k1 K=None jitter_cv=0.0 seed=1
t=0-13714 outcome=loss survival=13714/18000 realized_gap=? cv=? dispatches=0 log_steps=284 deposits(bin)=80
t=0-13714 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-13714 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13714 digest_version=1.1 est_tokens=5553 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3500) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5504) I=100.0
t=7200 40% T=29 P=28 B=36 (OBS t=7000) I=100.0
t=9000 50% T=19 P=17 B=31 (OBS t=9000) I=100.0
t=10800 60% T=9 P=9 B=27 (OBS t=11000) I=100.0
t=12600 70% T=4 P=0 B=23 (OBS t=12511) I=96.1
t=1497 power first <= 25% (controller critical= readout)
t=3197 biofilter first <= 25% (controller critical= readout)
t=11612 power first <= 10% (controller critical= readout)
t=12547 power first <= 0% (controller critical= readout)
t=13307 thermal first <= 25% (controller critical= readout)
t=13307 thermal first <= 10% (controller critical= readout)
t=13441 thermal first <= 0% (controller critical= readout)
t=12562 integrity first < 100 (99.90)
t=13714 integrity floor 0.00
t=13714 DEATH killing lane (last critical readout): thermal (0% at t=13469)

## T. TRIP/CYCLE TABLE
t=21-684 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=684-1661 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1661-2396 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2396-3373 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3373-4108 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4108-5085 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5085-5722 A0.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=5722-6242 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=6242-6803 A0.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6803-7393 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7393-7984 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7984-8574 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8574-9164 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9164-9754 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9754-10344 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10344-10935 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10935-11504 A0.C17 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=11504-12073 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12073-12697 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12697-13328 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13328-13716 A0.C21 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t
t=0-13714 A0 SUMMARY cycles=21 gathers/trip={1: 12, 2: 3, 4: 6} zone_lanes={'T': 9, 'B/T': 12, 'P': 21} mean_cycle=652t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 42, 'noop': 20, 'process': 41, 'deposit': 41}
t=22-685 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=685-1662 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1662-2397 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2397-3374 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3374-4109 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4109-5086 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5086-5723 A1.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=5723-6204 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6204-6719 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6719-7316 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7316-7906 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7906-8497 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8497-9087 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9087-9677 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9677-10267 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10267-10857 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10857-11441 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11441-12042 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 26t in 1 spans
t=12042-12638 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12638-13300 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13300-13716 A1.C21 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t
t=0-13714 A1 SUMMARY cycles=21 gathers/trip={1: 14, 2: 1, 4: 6} zone_lanes={'T': 7, 'B/T': 12, 'P': 21} mean_cycle=652t idle=26t (0.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 20, 'process': 39, 'deposit': 39}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=12547 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=12562-12617 E.3 integrity 100.0->94.4 (declining)
t=12861-13279 E.4 integrity 94.4->52.5 (declining)
t=13401-13714 E.5 integrity 52.5->0.0 (declining)
t=13441 E.6 thermal at 0% (offline) per controller critical= readout | agents: A0 route>Z2 move, A1 Z2 move
t=13716 E.7 end of metrics log outcome=loss
t=12559-13714 TERMINAL SEGMENT (last 15 logged steps):
t=12559 A1 process critical=power(0%) energy=93
t=12601 A0 noop critical=power(0%) energy=91
t=12613 A0 process critical=power(0%) energy=93
t=12617 A1 deposit critical=power(0%) energy=100
t=12676 A0 deposit critical=power(1%) energy=100
t=12809 A1 gather critical=power(1%) energy=86
t=12868 A0 gather critical=power(0%) energy=86
t=13147 A1 noop critical=power(0%) energy=91
t=13159 A1 process critical=power(0%) energy=93
t=13201 A0 noop critical=power(0%) energy=91
t=13213 A0 process critical=power(0%) energy=92
t=13279 A1 deposit critical=power(0%) energy=100
t=13307 A0 deposit critical=thermal(1%) energy=100
t=13441 A1 gather critical=thermal(0%) energy=88
t=13469 A0 gather critical=thermal(0%) energy=88

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:30 A1:30
t=3600-5400 log_steps=48 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 12} bin_action_starts=38 | per-agent A0:24 A1:24
t=5400-7200 log_steps=31 {'noop': 6, 'process': 9, 'deposit': 9, 'gather': 7} bin_action_starts=28 | per-agent A0:17 A1:14
t=7200-9000 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=9000-10800 log_steps=26 {'noop': 7, 'process': 7, 'deposit': 6, 'gather': 6} bin_action_starts=25 | per-agent A0:12 A1:14
t=10800-12600 log_steps=27 {'deposit': 7, 'noop': 6, 'process': 7, 'gather': 7} bin_action_starts=26 | per-agent A0:15 A1:12
t=12600-14400 log_steps=14 {'noop': 3, 'process': 3, 'deposit': 4, 'gather': 4} bin_action_starts=15 | per-agent A0:8 A1:6
t=0-13714 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:2 5000:1 6000:1 13000:1
t=0-13714 gathers in a zone not serving the critical lane at dispatch: 11/82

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
t=5256 A0 gather critical=power(60%) energy=86
t=5257 A1 gather critical=power(60%) energy=86
t=5272 A0 gather critical=power(60%) energy=86
t=5273 A1 gather critical=power(60%) energy=86
t=5612 A0 noop critical=power(54%) energy=91
t=5624 A1 noop critical=power(54%) energy=93
t=5636 A0 process critical=power(54%) energy=95
t=5637 A1 process critical=power(54%) energy=95
t=5667 A0 deposit critical=power(53%) energy=99
t=5668 A1 deposit critical=power(59%) energy=99
t=5669 A0 process critical=thermal(59%) energy=99
t=5670 A1 process critical=thermal(59%) energy=99
t=5700 A0 deposit critical=thermal(59%) energy=100
t=5701 A1 deposit critical=thermal(59%) energy=100
t=5863 A0 gather critical=thermal(57%) energy=88
t=5864 A1 gather critical=thermal(57%) energy=88
t=5879 A0 gather critical=thermal(57%) energy=88
t=6140 A1 noop critical=thermal(55%) energy=91
t=6152 A1 process critical=thermal(54%) energy=92
t=6157 A0 noop critical=thermal(54%) energy=90
t=6158 A0 process critical=thermal(54%) energy=90
t=6183 A1 deposit critical=thermal(54%) energy=96
t=6189 A0 deposit critical=thermal(58%) energy=94
t=6190 A0 process critical=thermal(62%) energy=94
t=6221 A0 deposit critical=thermal(62%) energy=99
t=6345 A1 gather critical=power(60%) energy=85
t=6413 A0 gather critical=power(59%) energy=85
t=6644 A1 noop critical=power(55%) energy=91
t=6656 A1 process critical=power(55%) energy=92
t=6698 A1 deposit critical=power(54%) energy=98
t=6750 A0 noop critical=power(53%) energy=90
t=6751 A0 process critical=power(53%) energy=90
t=6782 A0 deposit critical=power(53%) energy=94
t=6890 A1 gather critical=power(57%) energy=84
t=6974 A0 gather critical=power(56%) energy=81
t=7241 A1 noop critical=power(51%) energy=92
t=7253 A1 process critical=power(51%) energy=93
t=7295 A1 deposit critical=power(50%) energy=99
t=7340 A0 noop critical=power(52%) energy=90
t=7341 A0 process critical=power(52%) energy=90
t=7372 A0 deposit critical=power(51%) energy=94
t=7487 A1 gather critical=power(51%) energy=85
t=7564 A0 gather critical=power(50%) energy=81
t=7831 A1 noop critical=power(46%) energy=92
t=7843 A1 process critical=power(45%) energy=93
t=7885 A1 deposit critical=power(45%) energy=99
t=7931 A0 noop critical=power(46%) energy=90
t=7932 A0 process critical=power(46%) energy=90
t=7963 A0 deposit critical=power(45%) energy=94
t=8077 A1 gather critical=power(46%) energy=85
t=8155 A0 gather critical=power(44%) energy=81
t=8422 A1 noop critical=power(40%) energy=92
t=8434 A1 process critical=power(40%) energy=93
t=8476 A1 deposit critical=power(39%) energy=99
t=8521 A0 noop critical=power(40%) energy=90
t=8522 A0 process critical=power(40%) energy=90
t=8553 A0 deposit critical=power(40%) energy=94
t=8668 A1 gather critical=power(40%) energy=86
t=8745 A0 gather critical=power(39%) energy=81
t=9012 A1 noop critical=power(34%) energy=92
t=9024 A1 process critical=power(34%) energy=93
t=9066 A1 deposit critical=power(33%) energy=99
t=9111 A0 noop critical=power(35%) energy=90
t=9112 A0 process critical=power(35%) energy=90
t=9143 A0 deposit critical=power(34%) energy=94
t=9258 A1 gather critical=power(34%) energy=85
t=9335 A0 gather critical=power(33%) energy=81
t=9602 A1 noop critical=power(29%) energy=92
t=9614 A1 process critical=power(28%) energy=93
t=9656 A1 deposit critical=power(28%) energy=99
t=9701 A0 noop critical=power(29%) energy=90
t=9702 A0 process critical=power(29%) energy=90
t=9733 A0 deposit critical=power(28%) energy=94
t=9848 A1 gather critical=power(28%) energy=85
t=9925 A0 gather critical=power(27%) energy=81
t=10192 A1 noop critical=power(23%) energy=92
t=10204 A1 process critical=power(23%) energy=93
t=10246 A1 deposit critical=power(22%) energy=99
t=10291 A0 noop critical=power(23%) energy=90
t=10292 A0 process critical=power(23%) energy=90
t=10323 A0 deposit critical=power(23%) energy=94
t=10438 A1 gather critical=power(23%) energy=85
t=10515 A0 gather critical=power(22%) energy=81
t=10782 A1 noop critical=power(17%) energy=92
t=10794 A1 process critical=power(17%) energy=93
t=10836 A1 deposit critical=power(16%) energy=99
t=10882 A0 noop critical=power(18%) energy=90
t=10883 A0 process critical=power(18%) energy=90
t=10914 A0 deposit critical=power(17%) energy=94
t=11028 A1 gather critical=power(17%) energy=85
t=11076 A0 gather critical=power(16%) energy=83
t=11092 A0 gather critical=power(16%) energy=82
t=11365 A1 noop critical=power(12%) energy=91
t=11377 A1 process critical=power(11%) energy=92
t=11407 A0 noop critical=power(11%) energy=90
t=11419 A1 deposit critical=power(11%) energy=98
t=11420 A0 process critical=power(13%) energy=92
t=11451 A0 deposit critical=power(12%) energy=96
t=11452 A0 process critical=power(12%) energy=96
t=11483 A0 deposit critical=power(12%) energy=100
t=11612 A1 gather critical=power(10%) energy=84
t=11675 A0 gather critical=power(9%) energy=86
t=11954 A1 noop critical=power(4%) energy=90
t=11966 A1 process critical=power(4%) energy=92
t=12008 A0 noop critical=power(3%) energy=91
t=12020 A1 deposit critical=power(3%) energy=100
t=12021 A0 process critical=power(7%) energy=93
t=12052 A0 deposit critical=power(6%) energy=97
t=12213 A1 gather critical=power(6%) energy=86
t=12244 A0 gather critical=power(5%) energy=83
t=12547 A1 noop critical=power(0%) energy=91
t=12559 A1 process critical=power(0%) energy=93
t=12601 A0 noop critical=power(0%) energy=91
t=12613 A0 process critical=power(0%) energy=93
t=12617 A1 deposit critical=power(0%) energy=100
t=12676 A0 deposit critical=power(1%) energy=100
t=12809 A1 gather critical=power(1%) energy=86
t=12868 A0 gather critical=power(0%) energy=86
t=13147 A1 noop critical=power(0%) energy=91
t=13159 A1 process critical=power(0%) energy=93
t=13201 A0 noop critical=power(0%) energy=91
t=13213 A0 process critical=power(0%) energy=92
t=13279 A1 deposit critical=power(0%) energy=100
t=13307 A0 deposit critical=thermal(1%) energy=100
t=13441 A1 gather critical=thermal(0%) energy=88
t=13469 A0 gather critical=thermal(0%) energy=88
