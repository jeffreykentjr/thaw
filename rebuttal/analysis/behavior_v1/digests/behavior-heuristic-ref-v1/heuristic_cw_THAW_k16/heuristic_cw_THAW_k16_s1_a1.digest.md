## H. HEADER
t=0-13405 unit_id=behavior-heuristic-ref-v1/heuristic_cw_THAW_k16/s1_a1 controller=heuristic_cw condition=heuristic_cw_THAW_k16 config=thaw_econ133_1x arm=k16 K=16 jitter_cv=0.0 seed=1
t=0-13405 outcome=loss survival=13405/18000 realized_gap=36.37 cv=1.70 dispatches=360 log_steps=292 deposits(bin)=85
t=0-13405 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-13405 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13405 digest_version=1.1 est_tokens=5664 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=35 P=21 B=15 (OBS t=2001) I=100.0
t=3600 20% T=27 P=17 B=28 (OBS t=3505) I=100.0
t=5400 30% T=34 P=27 B=23 (OBS t=5505) I=100.0
t=7200 40% T=26 P=13 B=35 (OBS t=7009) I=100.0
t=9000 50% T=19 P=17 B=30 (OBS t=9009) I=100.0
t=10800 60% T=7 P=6 B=24 (OBS t=11009) I=100.0
t=12600 70% T=3 P=8 B=20 (OBS t=12513) I=74.3
t=1505 power first <= 25% (controller critical= readout)
t=11217 power first <= 10% (controller critical= readout)
t=11921 power first <= 0% (controller critical= readout)
t=12129 thermal first <= 25% (controller critical= readout)
t=12129 thermal first <= 10% (controller critical= readout)
t=11857 integrity first < 100 (99.90)
t=13405 integrity floor 0.00
t=13405 DEATH killing lane (last critical readout): thermal (2% at t=13041)

## T. TRIP/CYCLE TABLE
t=21-869 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 102t in 3 spans
t=869-1749 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=1749-2789 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=2789-3589 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=3589-4421 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 102t in 3 spans
t=4421-4933 A0.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4933-5477 A0.C7 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=5477-6613 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=6613-7413 A0.C9 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 102t in 3 spans
t=7413-8277 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 134t in 4 spans
t=8277-8885 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8885-9493 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9493-10101 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=10101-10709 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=10709-11318 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=11318-12325 A0.C16 Z0>Z5 139t | gather x4 Z5(B/P)x4 | >Z0 139t | process x4 | deposit x4 | idle 141t in 4 spans
t=12325-12853 A0.C17 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=12853-13405 A0.C18 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t
t=0-13405 A0 SUMMARY cycles=18 gathers/trip={1: 9, 3: 1, 4: 8} zone_lanes={'T': 12, 'P': 20, 'B/T': 8, 'B/P': 4} mean_cycle=744t idle=1057t (7.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 17, 'process': 43, 'deposit': 43}
t=37-789 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 102t in 3 spans
t=789-1925 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 66t in 2 spans
t=1925-2965 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=2965-3765 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=3765-4389 A1.C5 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 68t in 2 spans
t=4389-5445 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=5445-6581 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=6581-7381 A1.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 102t in 3 spans
t=7381-8309 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 168t in 5 spans
t=8309-8917 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8917-9525 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9525-10133 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=10133-10741 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=10741-11349 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=11349-12357 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 169t in 5 spans
t=12357-12885 A1.C16 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=12885-13405 A1.C17 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t
t=0-13405 A1 SUMMARY cycles=17 gathers/trip={1: 7, 2: 1, 3: 2, 4: 7} zone_lanes={'T': 11, 'B/T': 16, 'P': 16} mean_cycle=786t idle=1117t (8.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 43, 'noop': 16, 'process': 42, 'deposit': 42}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=11113 E.2 accessible_resource_nodes 5->7
t=11857-12113 E.3 integrity 100.0->74.3 (declining)
t=11921 E.4 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=13005 E.5 accessible_resource_nodes 7->8
t=13197-13405 E.6 integrity 74.3->0.0 (declining, until end)
t=13405 E.7 end of metrics log outcome=loss
t=12241-13405 TERMINAL SEGMENT (last 15 logged steps):
t=12241 A0 process critical=thermal(5%) energy=100
t=12257 A1 deposit critical=thermal(4%) energy=100
t=12273 A1 process critical=thermal(6%) energy=100
t=12289 A0 deposit critical=thermal(6%) energy=100
t=12321 A1 deposit critical=thermal(6%) energy=100
t=12481 A0 gather critical=thermal(5%) energy=88
t=12513 A1 gather critical=thermal(5%) energy=88
t=12753 A0 noop critical=thermal(2%) energy=90
t=12769 A0 process critical=thermal(2%) energy=92
t=12785 A1 noop critical=thermal(1%) energy=90
t=12801 A1 process critical=thermal(1%) energy=92
t=12817 A0 deposit critical=thermal(1%) energy=99
t=12849 A1 deposit critical=thermal(3%) energy=99
t=13009 A0 gather critical=thermal(2%) energy=88
t=13041 A1 gather critical=thermal(2%) energy=88

## C. CONTROLLER TURN USE
t=0-1800 log_steps=47 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 13, 'deposit': 13} bin_action_starts=37 | per-agent A0:27 A1:20
t=1800-3600 log_steps=50 {'process': 15, 'deposit': 15, 'gather': 16, 'noop': 4} bin_action_starts=39 | per-agent A0:26 A1:24
t=3600-5400 log_steps=45 {'process': 15, 'deposit': 13, 'gather': 12, 'noop': 5} bin_action_starts=36 | per-agent A0:20 A1:25
t=5400-7200 log_steps=37 {'deposit': 10, 'gather': 14, 'noop': 4, 'process': 9} bin_action_starts=31 | per-agent A0:18 A1:19
t=7200-9000 log_steps=45 {'process': 15, 'deposit': 16, 'gather': 10, 'noop': 4} bin_action_starts=35 | per-agent A0:23 A1:22
t=9000-10800 log_steps=24 {'gather': 6, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=10800-12600 log_steps=36 {'gather': 12, 'noop': 4, 'process': 10, 'deposit': 10} bin_action_starts=32 | per-agent A0:18 A1:18
t=12600-14400 log_steps=8 {'noop': 2, 'process': 2, 'deposit': 2, 'gather': 2} bin_action_starts=8 | per-agent A0:4 A1:4
t=0-13405 critical-lane priority flips per 1000 ticks: 0:1 1000:2 2000:1 3000:1 5000:1 6000:1 12000:1
t=0-13405 gathers in a zone not serving the critical lane at dispatch: 16/87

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
t=1553 A0 deposit critical=power(24%) energy=97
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
t=1841 A1 deposit critical=biofilter(31%) energy=100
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
t=2641 A0 deposit critical=power(30%) energy=100
t=2657 A0 process critical=power(30%) energy=100
t=2689 A0 deposit critical=power(30%) energy=100
t=2705 A0 process critical=power(29%) energy=100
t=2721 A1 noop critical=power(29%) energy=90
t=2737 A1 process critical=power(29%) energy=92
t=2753 A0 deposit critical=power(28%) energy=100
t=2785 A1 deposit critical=power(28%) energy=99
t=2801 A1 process critical=power(28%) energy=100
t=2833 A1 deposit critical=power(27%) energy=100
t=2849 A1 process critical=power(27%) energy=100
t=2881 A1 deposit critical=power(26%) energy=100
t=2897 A1 process critical=power(26%) energy=100
t=2929 A1 deposit critical=power(26%) energy=100
t=2961 A0 gather critical=power(25%) energy=86
t=2977 A0 gather critical=power(25%) energy=86
t=2993 A0 gather critical=power(24%) energy=86
t=3009 A0 gather critical=power(24%) energy=85
t=3137 A1 gather critical=power(22%) energy=86
t=3153 A1 gather critical=power(22%) energy=86
t=3169 A1 gather critical=power(22%) energy=86
t=3185 A1 gather critical=power(21%) energy=85
t=3345 A0 noop critical=power(19%) energy=90
t=3361 A0 process critical=power(18%) energy=93
t=3393 A0 deposit critical=power(18%) energy=97
t=3409 A0 process critical=power(23%) energy=99
t=3441 A0 deposit critical=power(23%) energy=100
t=3457 A0 process critical=power(29%) energy=100
t=3489 A0 deposit critical=power(28%) energy=100
t=3505 A0 process critical=power(34%) energy=100
t=3521 A1 noop critical=power(34%) energy=90
t=3537 A1 process critical=power(33%) energy=93
t=3553 A0 deposit critical=power(33%) energy=100
t=3585 A1 deposit critical=power(39%) energy=99
t=3601 A1 process critical=power(44%) energy=100
t=3633 A1 deposit critical=power(44%) energy=100
t=3649 A1 process critical=power(49%) energy=100
t=3681 A1 deposit critical=power(49%) energy=100
t=3697 A1 process critical=thermal(53%) energy=100
t=3729 A1 deposit critical=thermal(52%) energy=100
t=3761 A0 gather critical=thermal(52%) energy=86
t=3777 A0 gather critical=thermal(52%) energy=86
t=3793 A0 gather critical=thermal(52%) energy=86
t=3809 A0 gather critical=thermal(51%) energy=85
t=3921 A1 gather critical=thermal(50%) energy=88
t=3937 A1 gather critical=thermal(50%) energy=88
t=4145 A0 noop critical=thermal(48%) energy=90
t=4161 A0 process critical=thermal(48%) energy=93
t=4193 A0 deposit critical=thermal(47%) energy=97
t=4209 A0 process critical=thermal(47%) energy=99
t=4225 A1 noop critical=thermal(47%) energy=92
t=4241 A1 process critical=thermal(47%) energy=94
t=4257 A0 deposit critical=thermal(47%) energy=100
t=4273 A0 process critical=thermal(47%) energy=100
t=4289 A1 deposit critical=thermal(46%) energy=100
t=4305 A1 process critical=thermal(50%) energy=100
t=4321 A0 deposit critical=thermal(50%) energy=100
t=4337 A0 process critical=thermal(50%) energy=100
t=4353 A1 deposit critical=thermal(50%) energy=100
t=4385 A0 deposit critical=thermal(51%) energy=100
t=4577 A0 gather critical=thermal(49%) energy=88
t=4641 A1 gather critical=thermal(49%) energy=81
t=4657 A1 gather critical=thermal(49%) energy=80
t=4673 A1 gather critical=thermal(48%) energy=79
t=4689 A1 gather critical=thermal(48%) energy=79
t=4849 A0 noop critical=thermal(47%) energy=90
t=4865 A0 process critical=thermal(46%) energy=92
t=4897 A0 deposit critical=thermal(46%) energy=97
t=5089 A0 gather critical=thermal(46%) energy=87
t=5201 A1 noop critical=thermal(45%) energy=92
t=5217 A1 process critical=thermal(45%) energy=94
t=5249 A1 deposit critical=thermal(44%) energy=98
t=5265 A1 process critical=biofilter(47%) energy=100
t=5297 A1 deposit critical=biofilter(47%) energy=100
t=5313 A1 process critical=biofilter(47%) energy=100
t=5345 A1 deposit critical=biofilter(47%) energy=100
t=5361 A1 process critical=biofilter(47%) energy=100
t=5377 A0 noop critical=biofilter(47%) energy=91
t=5393 A0 process critical=biofilter(47%) energy=94
t=5409 A1 deposit critical=biofilter(47%) energy=100
t=5441 A0 deposit critical=biofilter(46%) energy=100
t=5697 A1 gather critical=biofilter(45%) energy=81
t=5713 A1 gather critical=biofilter(45%) energy=80
t=5729 A0 gather critical=biofilter(45%) energy=81
t=5745 A1 gather critical=biofilter(45%) energy=80
t=5761 A0 gather critical=biofilter(45%) energy=80
t=5777 A1 gather critical=biofilter(45%) energy=79
t=5793 A0 gather critical=biofilter(45%) energy=80
t=5825 A0 gather critical=biofilter(44%) energy=79
t=6289 A1 noop critical=power(40%) energy=90
t=6305 A1 process critical=power(39%) energy=92
t=6321 A0 noop critical=power(39%) energy=90
t=6337 A0 process critical=power(39%) energy=92
t=6353 A1 deposit critical=power(38%) energy=99
t=6369 A1 process critical=power(38%) energy=100
t=6385 A0 deposit critical=power(38%) energy=99
t=6401 A0 process critical=power(38%) energy=100
t=6417 A1 deposit critical=power(37%) energy=100
t=6433 A1 process critical=power(37%) energy=100
t=6449 A0 deposit critical=power(37%) energy=100
t=6465 A0 process critical=power(36%) energy=100
t=6481 A1 deposit critical=power(36%) energy=100
t=6497 A1 process critical=power(36%) energy=100
t=6513 A0 deposit critical=power(36%) energy=100
t=6529 A0 process critical=power(35%) energy=100
t=6545 A1 deposit critical=power(35%) energy=100
t=6577 A0 deposit critical=power(34%) energy=100
t=6753 A1 gather critical=power(31%) energy=86
t=6769 A1 gather critical=power(31%) energy=86
t=6785 A0 gather critical=power(31%) energy=86
t=6801 A1 gather critical=power(30%) energy=86
t=6817 A0 gather critical=power(30%) energy=86
t=6849 A0 gather critical=power(30%) energy=86
t=7153 A1 noop critical=power(24%) energy=91
t=7169 A1 process critical=power(24%) energy=93
t=7185 A0 noop critical=power(23%) energy=91
t=7201 A0 process critical=power(23%) energy=93
t=7217 A1 deposit critical=power(23%) energy=99
t=7233 A1 process critical=power(29%) energy=100
t=7249 A0 deposit critical=power(28%) energy=99
t=7265 A0 process critical=power(34%) energy=100
t=7281 A1 deposit critical=power(34%) energy=100
t=7297 A1 process critical=power(39%) energy=100
t=7313 A0 deposit critical=power(39%) energy=100
t=7329 A0 process critical=power(41%) energy=100
t=7345 A1 deposit critical=power(41%) energy=100
t=7377 A0 deposit critical=power(46%) energy=100
t=7553 A1 gather critical=power(45%) energy=86
t=7569 A0 gather critical=power(44%) energy=88
t=7585 A1 gather critical=power(44%) energy=86
t=7601 A0 gather critical=power(44%) energy=88
t=7617 A1 gather critical=power(44%) energy=86
t=7633 A0 gather critical=power(43%) energy=87
t=7649 A1 gather critical=power(43%) energy=85
t=7665 A0 gather critical=power(43%) energy=86
t=7985 A0 noop critical=power(37%) energy=92
t=8001 A1 noop critical=power(36%) energy=90
t=8017 A0 process critical=power(36%) energy=97
t=8033 A1 process critical=power(36%) energy=95
t=8049 A0 deposit critical=power(35%) energy=100
t=8065 A0 process critical=power(35%) energy=100
t=8081 A1 deposit critical=power(35%) energy=100
t=8097 A1 process critical=power(39%) energy=100
t=8113 A0 deposit critical=power(38%) energy=100
t=8129 A0 process critical=power(38%) energy=100
t=8145 A1 deposit critical=power(38%) energy=100
t=8161 A1 process critical=power(39%) energy=100
t=8177 A0 deposit critical=power(39%) energy=100
t=8193 A0 process critical=power(39%) energy=100
t=8209 A1 deposit critical=power(39%) energy=100
t=8225 A1 process critical=power(40%) energy=100
t=8241 A0 deposit critical=power(40%) energy=100
t=8273 A1 deposit critical=power(39%) energy=100
t=8449 A0 gather critical=power(38%) energy=86
t=8481 A1 gather critical=power(37%) energy=86
t=8785 A0 noop critical=power(32%) energy=91
t=8801 A0 process critical=power(31%) energy=94
t=8817 A1 noop critical=power(31%) energy=91
t=8833 A1 process critical=power(31%) energy=94
t=8849 A0 deposit critical=power(30%) energy=100
t=8881 A1 deposit critical=power(34%) energy=100
t=9057 A0 gather critical=power(32%) energy=86
t=9089 A1 gather critical=power(32%) energy=86
t=9393 A0 noop critical=power(26%) energy=91
t=9409 A0 process critical=power(26%) energy=94
t=9425 A1 noop critical=power(25%) energy=91
t=9441 A1 process critical=power(25%) energy=94
t=9457 A0 deposit critical=power(25%) energy=100
t=9489 A1 deposit critical=power(28%) energy=100
t=9665 A0 gather critical=power(27%) energy=86
t=9697 A1 gather critical=power(26%) energy=86
t=10001 A0 noop critical=power(20%) energy=91
t=10017 A0 process critical=power(20%) energy=94
t=10033 A1 noop critical=power(19%) energy=91
t=10049 A1 process critical=power(19%) energy=94
t=10065 A0 deposit critical=power(19%) energy=100
t=10097 A1 deposit critical=power(22%) energy=100
t=10273 A0 gather critical=power(21%) energy=86
t=10305 A1 gather critical=power(20%) energy=86
t=10609 A0 noop critical=power(14%) energy=91
t=10625 A0 process critical=power(13%) energy=94
t=10641 A1 noop critical=power(13%) energy=91
t=10657 A1 process critical=power(13%) energy=94
t=10673 A0 deposit critical=power(12%) energy=100
t=10705 A1 deposit critical=power(16%) energy=100
t=10881 A0 gather critical=power(14%) energy=86
t=10913 A1 gather critical=power(14%) energy=86
t=11217 A0 noop critical=power(7%) energy=91
t=11233 A0 process critical=power(7%) energy=94
t=11249 A1 noop critical=power(7%) energy=91
t=11265 A1 process critical=power(6%) energy=94
t=11281 A0 deposit critical=power(6%) energy=100
t=11313 A1 deposit critical=power(9%) energy=100
t=11489 A0 gather critical=power(8%) energy=87
t=11505 A1 gather critical=power(7%) energy=88
t=11521 A0 gather critical=power(7%) energy=87
t=11537 A1 gather critical=power(7%) energy=88
t=11553 A0 gather critical=power(6%) energy=86
t=11569 A1 gather critical=power(6%) energy=87
t=11585 A0 gather critical=power(6%) energy=86
t=11601 A1 gather critical=power(5%) energy=86
t=11921 A1 noop critical=power(0%) energy=92
t=11937 A0 noop critical=power(0%) energy=93
t=11953 A1 process critical=power(0%) energy=97
t=11969 A0 process critical=power(0%) energy=98
t=12081 A1 deposit critical=power(0%) energy=100
t=12097 A1 process critical=power(0%) energy=100
t=12113 A0 deposit critical=power(0%) energy=100
t=12129 A0 process critical=thermal(4%) energy=100
t=12161 A0 deposit critical=thermal(4%) energy=100
t=12177 A0 process critical=thermal(3%) energy=100
t=12193 A1 deposit critical=thermal(3%) energy=100
t=12209 A1 process critical=thermal(5%) energy=100
t=12225 A0 deposit critical=thermal(5%) energy=100
t=12241 A0 process critical=thermal(5%) energy=100
t=12257 A1 deposit critical=thermal(4%) energy=100
t=12273 A1 process critical=thermal(6%) energy=100
t=12289 A0 deposit critical=thermal(6%) energy=100
t=12321 A1 deposit critical=thermal(6%) energy=100
t=12481 A0 gather critical=thermal(5%) energy=88
t=12513 A1 gather critical=thermal(5%) energy=88
t=12753 A0 noop critical=thermal(2%) energy=90
t=12769 A0 process critical=thermal(2%) energy=92
t=12785 A1 noop critical=thermal(1%) energy=90
t=12801 A1 process critical=thermal(1%) energy=92
t=12817 A0 deposit critical=thermal(1%) energy=99
t=12849 A1 deposit critical=thermal(3%) energy=99
t=13009 A0 gather critical=thermal(2%) energy=88
t=13041 A1 gather critical=thermal(2%) energy=88
