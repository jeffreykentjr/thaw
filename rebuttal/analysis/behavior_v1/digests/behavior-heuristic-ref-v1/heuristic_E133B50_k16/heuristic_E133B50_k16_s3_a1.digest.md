## H. HEADER
t=0-16023 unit_id=behavior-heuristic-ref-v1/heuristic_E133B50_k16/s3_a1 controller=heuristic condition=heuristic_E133B50_k16 config=econ_m133_b50_1x arm=k16 K=16 jitter_cv=0.0 seed=3
t=0-16023 outcome=loss survival=16023/18000 realized_gap=39.27 cv=1.76 dispatches=408 log_steps=324 deposits(bin)=92
t=0-16023 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-16023 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16023 digest_version=1.1 est_tokens=6329 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=35 P=21 B=15 (OBS t=2001) I=100.0
t=3600 20% T=27 P=17 B=28 (OBS t=3505) I=100.0
t=5400 30% T=38 P=28 B=23 (OBS t=5505) I=100.0
t=7200 40% T=37 P=16 B=36 (OBS t=7009) I=100.0
t=9000 50% T=27 P=19 B=31 (OBS t=9009) I=100.0
t=10800 60% T=17 P=12 B=27 (OBS t=11005) I=100.0
t=12600 70% T=9 P=8 B=23 (OBS t=12513) I=100.0
t=14400 80% T=6 P=3 B=19 (OBS t=14513) I=100.0
t=1505 power first <= 25% (controller critical= readout)
t=12897 power first <= 10% (controller critical= readout)
t=13121 thermal first <= 25% (controller critical= readout)
t=14961 power first <= 0% (controller critical= readout)
t=15873 thermal first <= 10% (controller critical= readout)
t=15873 thermal first <= 0% (controller critical= readout)
t=14879 integrity first < 100 (99.90)
t=16023 integrity floor 0.00
t=16023 DEATH killing lane (last critical readout): thermal (0% at t=15969)

## T. TRIP/CYCLE TABLE
t=21-869 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 102t in 3 spans
t=869-1749 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=1749-2789 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=2789-3589 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=3589-4421 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 102t in 3 spans
t=4421-5573 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=5573-6709 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=6709-7509 A0.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 102t in 3 spans
t=7509-8117 A0.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8117-8725 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8725-9333 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9333-9941 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9941-10549 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=10549-11157 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=11157-11765 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=11765-12373 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=12373-12981 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=12981-13845 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 134t in 4 spans
t=13845-14453 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=14453-15157 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 41t in 1 spans
t=15157-16005 A0.C21 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 25t in 1 spans
t=16005-16026 A0.C22 Z0>? ?t | ABORTED no gather
t=0-16023 A0 SUMMARY cycles=22 gathers/trip={0: 1, 1: 11, 3: 2, 4: 8} zone_lanes={'T': 8, 'P': 29, 'B/T': 12} mean_cycle=728t idle=1220t (7.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 49, 'noop': 21, 'process': 49, 'deposit': 49}
t=37-789 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 102t in 3 spans
t=789-1925 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 66t in 2 spans
t=1925-2965 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=2965-3765 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=3765-4389 A1.C5 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 68t in 2 spans
t=4389-5541 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=5541-6677 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=6677-7477 A1.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 102t in 3 spans
t=7477-8085 A1.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8085-8693 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8693-9301 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9301-9909 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9909-10517 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=10517-11125 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=11125-11733 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=11733-12341 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=12341-12949 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=12949-13877 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 168t in 5 spans
t=13877-14485 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=14485-15173 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 36t in 1 spans
t=15173-16026 A1.C21 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t
t=0-16023 A1 SUMMARY cycles=21 gathers/trip={1: 11, 2: 1, 3: 2, 4: 7} zone_lanes={'T': 5, 'B/T': 16, 'P': 26} mean_cycle=761t idle=1222t (7.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 47, 'noop': 21, 'process': 43, 'deposit': 43}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=14879-15105 E.2 integrity 100.0->77.3 (declining)
t=14961 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=15471-16023 E.4 integrity 77.3->0.0 (declining)
t=15873 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 route>Z0 move
t=16026 E.6 end of metrics log outcome=loss
t=15329-16023 TERMINAL SEGMENT (last 15 logged steps):
t=15329 A0 gather critical=power(2%) energy=86
t=15345 A1 noop critical=power(2%) energy=86
t=15361 A0 gather critical=power(2%) energy=86
t=15393 A0 gather critical=power(1%) energy=86
t=15569 A1 gather critical=power(0%) energy=73
t=15585 A1 gather critical=power(0%) energy=73
t=15601 A1 gather critical=power(0%) energy=73
t=15617 A1 gather critical=power(0%) energy=72
t=15729 A0 noop critical=power(0%) energy=91
t=15745 A0 process critical=power(0%) energy=93
t=15873 A0 deposit critical=thermal(0%) energy=100
t=15889 A0 process critical=thermal(0%) energy=100
t=15921 A0 deposit critical=thermal(0%) energy=100
t=15937 A0 process critical=thermal(0%) energy=100
t=15969 A0 deposit critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=47 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 13, 'deposit': 13} bin_action_starts=37 | per-agent A0:27 A1:20
t=1800-3600 log_steps=50 {'process': 15, 'deposit': 15, 'gather': 16, 'noop': 4} bin_action_starts=39 | per-agent A0:26 A1:24
t=3600-5400 log_steps=44 {'process': 14, 'deposit': 12, 'gather': 14, 'noop': 4} bin_action_starts=35 | per-agent A0:21 A1:23
t=5400-7200 log_steps=40 {'deposit': 13, 'process': 11, 'gather': 14, 'noop': 2} bin_action_starts=33 | per-agent A0:21 A1:19
t=7200-9000 log_steps=32 {'noop': 6, 'process': 10, 'deposit': 10, 'gather': 6} bin_action_starts=28 | per-agent A0:16 A1:16
t=9000-10800 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=10800-12600 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=12600-14400 log_steps=37 {'noop': 6, 'process': 11, 'deposit': 10, 'gather': 10} bin_action_starts=29 | per-agent A0:19 A1:18
t=14400-16200 log_steps=26 {'process': 6, 'deposit': 7, 'gather': 9, 'noop': 4} bin_action_starts=25 | per-agent A0:15 A1:11
t=0-16023 critical-lane priority flips per 1000 ticks: 0:1 1000:2 2000:1 3000:1 4000:2 5000:1 6000:1 13000:2 15000:1
t=0-16023 gathers in a zone not serving the critical lane at dispatch: 13/96

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=17 A1 move_to critical=thermal(40%) energy=100
t=177 A0 gather critical=thermal(38%) energy=88
t=193 A1 gather critical=thermal(38%) energy=88
t=209 A0 gather critical=thermal(38%) energy=88
t=225 A1 gather critical=thermal(38%) energy=88
t=241 A0 gather critical=thermal(38%) energy=87
t=257 A1 gather critical=thermal(37%) energy=87
t=273 A0 gather critical=thermal(37%) energy=86
t=561 A1 noop critical=thermal(34%) energy=91
t=577 A1 process critical=thermal(34%) energy=93
t=593 A0 noop critical=thermal(34%) energy=92
t=609 A0 process critical=thermal(34%) energy=95
t=625 A1 deposit critical=thermal(34%) energy=100
t=641 A1 process critical=biofilter(37%) energy=100
t=657 A0 deposit critical=biofilter(37%) energy=100
t=673 A0 process critical=biofilter(37%) energy=100
t=689 A1 deposit critical=biofilter(37%) energy=100
t=705 A1 process critical=biofilter(37%) energy=100
t=721 A0 deposit critical=biofilter(37%) energy=100
t=737 A0 process critical=biofilter(37%) energy=100
t=753 A1 deposit critical=biofilter(37%) energy=100
t=785 A0 deposit critical=biofilter(36%) energy=100
t=801 A0 process critical=biofilter(36%) energy=100
t=833 A0 deposit critical=biofilter(36%) energy=100
t=1041 A1 gather critical=power(33%) energy=81
t=1057 A0 gather critical=power(33%) energy=86
t=1073 A1 gather critical=power(32%) energy=80
t=1089 A0 gather critical=power(32%) energy=86
t=1105 A1 gather critical=power(32%) energy=79
t=1121 A0 gather critical=power(32%) energy=86
t=1137 A1 gather critical=power(31%) energy=79
t=1153 A0 gather critical=power(31%) energy=85
t=1505 A0 noop critical=power(25%) energy=90
t=1521 A0 process critical=power(25%) energy=93
t=1553 A0 deposit critical=power(25%) energy=97
t=1569 A0 process critical=power(30%) energy=99
t=1601 A0 deposit critical=power(30%) energy=100
t=1617 A0 process critical=biofilter(33%) energy=100
t=1649 A0 deposit critical=biofilter(32%) energy=100
t=1665 A1 noop critical=biofilter(32%) energy=92
t=1681 A0 process critical=biofilter(32%) energy=100
t=1697 A1 process critical=biofilter(32%) energy=96
t=1713 A0 deposit critical=biofilter(32%) energy=100
t=1745 A1 deposit critical=biofilter(32%) energy=100
t=1761 A1 process critical=biofilter(32%) energy=100
t=1793 A1 deposit critical=biofilter(32%) energy=100
t=1809 A1 process critical=biofilter(32%) energy=100
t=1841 A1 deposit critical=biofilter(32%) energy=100
t=1857 A1 process critical=biofilter(31%) energy=100
t=1889 A1 deposit critical=biofilter(31%) energy=100
t=2001 A0 gather critical=biofilter(31%) energy=81
t=2017 A0 gather critical=biofilter(31%) energy=80
t=2033 A0 gather critical=biofilter(31%) energy=80
t=2049 A0 gather critical=biofilter(31%) energy=79
t=2177 A1 gather critical=biofilter(30%) energy=81
t=2193 A1 gather critical=biofilter(30%) energy=80
t=2209 A1 gather critical=biofilter(30%) energy=80
t=2225 A1 gather critical=biofilter(30%) energy=79
t=2545 A0 noop critical=biofilter(28%) energy=90
t=2561 A0 process critical=biofilter(28%) energy=92
t=2593 A0 deposit critical=biofilter(28%) energy=97
t=2609 A0 process critical=power(31%) energy=99
t=2641 A0 deposit critical=power(31%) energy=100
t=2657 A0 process critical=power(30%) energy=100
t=2689 A0 deposit critical=power(30%) energy=100
t=2705 A0 process critical=power(30%) energy=100
t=2721 A1 noop critical=power(29%) energy=90
t=2737 A1 process critical=power(29%) energy=92
t=2753 A0 deposit critical=power(29%) energy=100
t=2785 A1 deposit critical=power(28%) energy=99
t=2801 A1 process critical=power(28%) energy=100
t=2833 A1 deposit critical=power(28%) energy=100
t=2849 A1 process critical=power(27%) energy=100
t=2881 A1 deposit critical=power(27%) energy=100
t=2897 A1 process critical=power(26%) energy=100
t=2929 A1 deposit critical=power(26%) energy=100
t=2961 A0 gather critical=power(25%) energy=86
t=2977 A0 gather critical=power(25%) energy=86
t=2993 A0 gather critical=power(25%) energy=86
t=3009 A0 gather critical=power(25%) energy=85
t=3137 A1 gather critical=power(23%) energy=86
t=3153 A1 gather critical=power(22%) energy=86
t=3169 A1 gather critical=power(22%) energy=86
t=3185 A1 gather critical=power(22%) energy=85
t=3345 A0 noop critical=power(19%) energy=90
t=3361 A0 process critical=power(19%) energy=93
t=3393 A0 deposit critical=power(18%) energy=97
t=3409 A0 process critical=power(24%) energy=99
t=3441 A0 deposit critical=power(24%) energy=100
t=3457 A0 process critical=power(29%) energy=100
t=3489 A0 deposit critical=power(29%) energy=100
t=3505 A0 process critical=power(35%) energy=100
t=3521 A1 noop critical=power(34%) energy=90
t=3537 A1 process critical=power(34%) energy=93
t=3553 A0 deposit critical=power(34%) energy=100
t=3585 A1 deposit critical=power(39%) energy=99
t=3601 A1 process critical=power(45%) energy=100
t=3633 A1 deposit critical=power(44%) energy=100
t=3649 A1 process critical=power(50%) energy=100
t=3681 A1 deposit critical=power(50%) energy=100
t=3697 A1 process critical=thermal(53%) energy=100
t=3729 A1 deposit critical=thermal(53%) energy=100
t=3761 A0 gather critical=thermal(52%) energy=86
t=3777 A0 gather critical=thermal(52%) energy=86
t=3793 A0 gather critical=thermal(52%) energy=86
t=3809 A0 gather critical=thermal(52%) energy=85
t=3921 A1 gather critical=thermal(51%) energy=88
t=3937 A1 gather critical=thermal(51%) energy=88
t=4145 A0 noop critical=thermal(49%) energy=90
t=4161 A0 process critical=thermal(48%) energy=93
t=4193 A0 deposit critical=thermal(48%) energy=97
t=4209 A0 process critical=thermal(48%) energy=99
t=4225 A1 noop critical=thermal(48%) energy=92
t=4241 A1 process critical=thermal(48%) energy=94
t=4257 A0 deposit critical=thermal(47%) energy=100
t=4273 A0 process critical=thermal(47%) energy=100
t=4289 A1 deposit critical=thermal(47%) energy=100
t=4305 A1 process critical=thermal(51%) energy=100
t=4321 A0 deposit critical=thermal(51%) energy=100
t=4337 A0 process critical=thermal(51%) energy=100
t=4353 A1 deposit critical=thermal(50%) energy=100
t=4385 A0 deposit critical=biofilter(52%) energy=100
t=4641 A1 gather critical=thermal(50%) energy=81
t=4657 A1 gather critical=thermal(49%) energy=80
t=4673 A0 gather critical=thermal(49%) energy=81
t=4689 A1 gather critical=thermal(49%) energy=79
t=4705 A0 gather critical=thermal(49%) energy=80
t=4721 A1 gather critical=thermal(49%) energy=79
t=4737 A0 gather critical=thermal(49%) energy=79
t=4769 A0 gather critical=thermal(48%) energy=79
t=5249 A1 noop critical=thermal(44%) energy=92
t=5265 A1 process critical=thermal(43%) energy=94
t=5281 A0 noop critical=thermal(43%) energy=92
t=5297 A0 process critical=thermal(43%) energy=94
t=5313 A1 deposit critical=thermal(43%) energy=100
t=5329 A1 process critical=biofilter(47%) energy=100
t=5345 A0 deposit critical=biofilter(47%) energy=100
t=5361 A0 process critical=biofilter(47%) energy=100
t=5377 A1 deposit critical=biofilter(47%) energy=100
t=5393 A1 process critical=biofilter(47%) energy=100
t=5409 A0 deposit critical=biofilter(47%) energy=100
t=5425 A0 process critical=biofilter(47%) energy=100
t=5441 A1 deposit critical=biofilter(47%) energy=100
t=5457 A1 process critical=biofilter(47%) energy=100
t=5473 A0 deposit critical=biofilter(47%) energy=100
t=5489 A0 process critical=biofilter(47%) energy=100
t=5505 A1 deposit critical=biofilter(47%) energy=100
t=5537 A0 deposit critical=biofilter(47%) energy=100
t=5793 A1 gather critical=biofilter(45%) energy=81
t=5809 A1 gather critical=biofilter(45%) energy=80
t=5825 A0 gather critical=biofilter(45%) energy=81
t=5841 A1 gather critical=biofilter(45%) energy=80
t=5857 A0 gather critical=biofilter(45%) energy=80
t=5873 A1 gather critical=biofilter(45%) energy=79
t=5889 A0 gather critical=biofilter(45%) energy=80
t=5921 A0 gather critical=biofilter(45%) energy=79
t=6385 A1 noop critical=power(41%) energy=90
t=6401 A1 process critical=power(41%) energy=92
t=6417 A0 noop critical=power(41%) energy=90
t=6433 A0 process critical=power(41%) energy=92
t=6449 A1 deposit critical=power(40%) energy=99
t=6465 A1 process critical=power(40%) energy=100
t=6481 A0 deposit critical=power(40%) energy=99
t=6497 A0 process critical=power(39%) energy=100
t=6513 A1 deposit critical=power(39%) energy=100
t=6529 A1 process critical=power(39%) energy=100
t=6545 A0 deposit critical=power(39%) energy=100
t=6561 A0 process critical=power(38%) energy=100
t=6577 A1 deposit critical=power(38%) energy=100
t=6593 A1 process critical=power(38%) energy=100
t=6609 A0 deposit critical=power(38%) energy=100
t=6625 A0 process critical=power(37%) energy=100
t=6641 A1 deposit critical=power(37%) energy=100
t=6673 A0 deposit critical=power(37%) energy=100
t=6849 A1 gather critical=power(34%) energy=86
t=6865 A1 gather critical=power(33%) energy=86
t=6881 A0 gather critical=power(33%) energy=86
t=6897 A1 gather critical=power(33%) energy=86
t=6913 A0 gather critical=power(33%) energy=86
t=6945 A0 gather critical=power(32%) energy=86
t=7249 A1 noop critical=power(27%) energy=91
t=7265 A1 process critical=power(27%) energy=93
t=7281 A0 noop critical=power(27%) energy=91
t=7297 A0 process critical=power(26%) energy=93
t=7313 A1 deposit critical=power(26%) energy=99
t=7329 A1 process critical=power(32%) energy=100
t=7345 A0 deposit critical=power(32%) energy=99
t=7361 A0 process critical=power(37%) energy=100
t=7377 A1 deposit critical=power(37%) energy=100
t=7393 A1 process critical=power(43%) energy=100
t=7409 A0 deposit critical=power(42%) energy=100
t=7425 A0 process critical=power(44%) energy=100
t=7441 A1 deposit critical=power(44%) energy=100
t=7473 A0 deposit critical=power(49%) energy=100
t=7649 A1 gather critical=power(49%) energy=86
t=7681 A0 gather critical=power(48%) energy=86
t=7985 A1 noop critical=power(43%) energy=91
t=8001 A1 process critical=power(43%) energy=94
t=8017 A0 noop critical=power(43%) energy=91
t=8033 A0 process critical=power(42%) energy=94
t=8049 A1 deposit critical=power(42%) energy=100
t=8081 A0 deposit critical=power(45%) energy=100
t=8257 A1 gather critical=power(45%) energy=86
t=8289 A0 gather critical=power(44%) energy=86
t=8593 A1 noop critical=power(39%) energy=91
t=8609 A1 process critical=power(39%) energy=94
t=8625 A0 noop critical=power(39%) energy=91
t=8641 A0 process critical=power(38%) energy=94
t=8657 A1 deposit critical=power(38%) energy=100
t=8689 A0 deposit critical=power(42%) energy=100
t=8865 A1 gather critical=power(41%) energy=86
t=8897 A0 gather critical=power(40%) energy=86
t=9201 A1 noop critical=power(35%) energy=91
t=9217 A1 process critical=power(35%) energy=94
t=9233 A0 noop critical=power(35%) energy=91
t=9249 A0 process critical=power(34%) energy=94
t=9265 A1 deposit critical=power(34%) energy=100
t=9297 A0 deposit critical=power(38%) energy=100
t=9473 A1 gather critical=power(37%) energy=86
t=9505 A0 gather critical=power(36%) energy=86
t=9809 A1 noop critical=power(31%) energy=91
t=9825 A1 process critical=power(31%) energy=94
t=9841 A0 noop critical=power(31%) energy=91
t=9857 A0 process critical=power(30%) energy=94
t=9873 A1 deposit critical=power(30%) energy=100
t=9905 A0 deposit critical=power(34%) energy=100
t=10081 A1 gather critical=power(33%) energy=86
t=10113 A0 gather critical=power(32%) energy=86
t=10417 A1 noop critical=power(27%) energy=91
t=10433 A1 process critical=power(27%) energy=94
t=10449 A0 noop critical=power(27%) energy=91
t=10465 A0 process critical=power(26%) energy=94
t=10481 A1 deposit critical=power(26%) energy=100
t=10513 A0 deposit critical=power(30%) energy=100
t=10689 A1 gather critical=power(29%) energy=86
t=10721 A0 gather critical=power(28%) energy=86
t=11025 A1 noop critical=power(23%) energy=91
t=11041 A1 process critical=power(23%) energy=94
t=11057 A0 noop critical=power(23%) energy=91
t=11073 A0 process critical=power(22%) energy=94
t=11089 A1 deposit critical=power(22%) energy=100
t=11121 A0 deposit critical=power(26%) energy=100
t=11297 A1 gather critical=power(25%) energy=86
t=11329 A0 gather critical=power(24%) energy=86
t=11633 A1 noop critical=power(19%) energy=91
t=11649 A1 process critical=power(19%) energy=94
t=11665 A0 noop critical=power(19%) energy=91
t=11681 A0 process critical=power(18%) energy=94
t=11697 A1 deposit critical=power(18%) energy=100
t=11729 A0 deposit critical=power(22%) energy=100
t=11905 A1 gather critical=power(21%) energy=86
t=11937 A0 gather critical=power(20%) energy=86
t=12241 A1 noop critical=power(15%) energy=91
t=12257 A1 process critical=power(15%) energy=94
t=12273 A0 noop critical=power(15%) energy=91
t=12289 A0 process critical=power(14%) energy=94
t=12305 A1 deposit critical=power(14%) energy=100
t=12337 A0 deposit critical=power(18%) energy=100
t=12513 A1 gather critical=power(17%) energy=86
t=12545 A0 gather critical=power(16%) energy=86
t=12849 A1 noop critical=power(11%) energy=91
t=12865 A1 process critical=power(11%) energy=94
t=12881 A0 noop critical=power(11%) energy=91
t=12897 A0 process critical=power(10%) energy=94
t=12913 A1 deposit critical=power(10%) energy=100
t=12945 A0 deposit critical=power(14%) energy=100
t=13121 A1 gather critical=thermal(13%) energy=86
t=13137 A0 gather critical=power(13%) energy=88
t=13153 A1 gather critical=power(12%) energy=86
t=13169 A0 gather critical=power(12%) energy=88
t=13185 A1 gather critical=power(12%) energy=86
t=13201 A0 gather critical=power(12%) energy=87
t=13217 A1 gather critical=power(11%) energy=85
t=13233 A0 gather critical=power(11%) energy=86
t=13553 A0 noop critical=power(6%) energy=92
t=13569 A1 noop critical=power(5%) energy=90
t=13585 A0 process critical=power(5%) energy=97
t=13601 A1 process critical=power(5%) energy=95
t=13617 A0 deposit critical=power(5%) energy=100
t=13633 A0 process critical=power(4%) energy=100
t=13649 A1 deposit critical=power(4%) energy=100
t=13665 A1 process critical=power(8%) energy=100
t=13681 A0 deposit critical=power(8%) energy=100
t=13697 A0 process critical=power(7%) energy=100
t=13713 A1 deposit critical=power(7%) energy=100
t=13729 A1 process critical=power(9%) energy=100
t=13745 A0 deposit critical=power(9%) energy=100
t=13761 A0 process critical=power(8%) energy=100
t=13777 A1 deposit critical=power(8%) energy=100
t=13793 A1 process critical=power(10%) energy=100
t=13809 A0 deposit critical=power(10%) energy=100
t=13841 A1 deposit critical=power(9%) energy=100
t=14017 A0 gather critical=power(8%) energy=86
t=14049 A1 gather critical=power(8%) energy=86
t=14353 A0 noop critical=power(3%) energy=91
t=14369 A0 process critical=power(2%) energy=94
t=14385 A1 noop critical=power(2%) energy=91
t=14401 A1 process critical=power(2%) energy=94
t=14417 A0 deposit critical=power(2%) energy=100
t=14449 A1 deposit critical=power(5%) energy=100
t=14625 A0 gather critical=power(4%) energy=86
t=14657 A1 gather critical=power(4%) energy=86
t=14961 A0 noop critical=power(0%) energy=91
t=14977 A0 process critical=power(0%) energy=94
t=14993 A1 noop critical=power(0%) energy=91
t=15009 A1 process critical=power(0%) energy=94
t=15105 A0 deposit critical=power(0%) energy=100
t=15121 A1 deposit critical=power(4%) energy=100
t=15329 A0 gather critical=power(2%) energy=86
t=15345 A1 noop critical=power(2%) energy=86
t=15361 A0 gather critical=power(2%) energy=86
t=15393 A0 gather critical=power(1%) energy=86
t=15569 A1 gather critical=power(0%) energy=73
t=15585 A1 gather critical=power(0%) energy=73
t=15601 A1 gather critical=power(0%) energy=73
t=15617 A1 gather critical=power(0%) energy=72
t=15729 A0 noop critical=power(0%) energy=91
t=15745 A0 process critical=power(0%) energy=93
t=15873 A0 deposit critical=thermal(0%) energy=100
t=15889 A0 process critical=thermal(0%) energy=100
t=15921 A0 deposit critical=thermal(0%) energy=100
t=15937 A0 process critical=thermal(0%) energy=100
t=15969 A0 deposit critical=thermal(0%) energy=100
