## H. HEADER
t=0-13176 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E160S130B50_k16/s2_a1 controller=heuristic_cw condition=heuristic_cw_E160S130B50_k16 config=econ_m160_s130_b50_1x arm=k16 K=16 jitter_cv=0.0 seed=2
t=0-13176 outcome=loss survival=13176/18000 realized_gap=36.28 cv=1.51 dispatches=364 log_steps=295 deposits(bin)=85
t=0-13176 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-13176 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13176 digest_version=1.1 est_tokens=5676 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=29 B=14 (OBS t=2001) I=100.0
t=3600 20% T=15 P=15 B=26 (OBS t=3505) I=100.0
t=5400 30% T=20 P=31 B=21 (OBS t=5505) I=100.0
t=7200 40% T=26 P=16 B=17 (OBS t=7009) I=100.0
t=9000 50% T=16 P=23 B=27 (OBS t=9009) I=100.0
t=10800 60% T=9 P=9 B=22 (OBS t=11009) I=100.0
t=12600 70% T=2 P=1 B=17 (OBS t=12513) I=100.0
t=1489 power first <= 25% (controller critical= readout)
t=2641 biofilter first <= 25% (controller critical= readout)
t=9921 thermal first <= 25% (controller critical= readout)
t=11569 power first <= 10% (controller critical= readout)
t=12577 power first <= 0% (controller critical= readout)
t=12897 thermal first <= 10% (controller critical= readout)
t=12897 thermal first <= 0% (controller critical= readout)
t=12602 integrity first < 100 (99.90)
t=13176 integrity floor 0.00
t=13176 DEATH killing lane (last critical readout): thermal (0% at t=13169)

## T. TRIP/CYCLE TABLE
t=21-885 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 134t in 4 spans
t=885-1781 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 136t in 4 spans
t=1781-2917 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=2917-3685 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=3685-4581 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 100t in 3 spans
t=4581-5461 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 68t in 2 spans
t=5461-5989 A0.C7 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 32t in 1 spans
t=5989-6549 A0.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 66t in 2 spans
t=6549-7605 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 68t in 2 spans
t=7605-8421 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 68t in 2 spans
t=8421-8965 A0.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 66t in 2 spans
t=8965-9493 A0.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=9493-10021 A0.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=10021-10533 A0.C14 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=10533-11125 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11125-11653 A0.C16 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=11653-12245 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12245-12933 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 25t in 1 spans
t=12933-13178 A0.C19 Z0>Z2 120t | gather x1 Z2(T) | >Z0 ?t
t=0-13176 A0 SUMMARY cycles=19 gathers/trip={1: 11, 4: 8} zone_lanes={'T': 16, 'P': 19, 'B/T': 8} mean_cycle=692t idle=967t (7.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 43, 'noop': 18, 'process': 42, 'deposit': 42}
t=37-917 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 168t in 5 spans
t=917-1813 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 136t in 4 spans
t=1813-2949 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=2949-4133 A1.C4 Z0>Z2>Z1 120t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 66t in 2 spans
t=4133-5029 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 66t in 2 spans
t=5029-6165 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 66t in 2 spans
t=6165-7253 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=7253-8101 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8101-8997 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 68t in 2 spans
t=8997-9525 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=9525-10053 A1.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 34t in 1 spans
t=10053-10709 A1.C12 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=10709-11221 A1.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=11221-11813 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11813-12405 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12405-13178 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1
t=0-13176 A1 SUMMARY cycles=16 gathers/trip={1: 6, 2: 1, 4: 9} zone_lanes={'T': 7, 'P': 21, 'B/T': 16} mean_cycle=821t idle=774t (5.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 17, 'process': 44, 'deposit': 43}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=12577 E.2 power at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z3 move
t=12602-13176 E.3 integrity 100.0->0.0 (declining)
t=12897 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 move
t=13178 E.5 end of metrics log outcome=loss
t=11985-13176 TERMINAL SEGMENT (last 15 logged steps):
t=11985 A1 gather critical=power(6%) energy=85
t=12161 A0 noop critical=power(3%) energy=91
t=12177 A0 process critical=power(2%) energy=94
t=12209 A0 deposit critical=power(2%) energy=98
t=12321 A1 noop critical=power(4%) energy=90
t=12337 A1 process critical=power(3%) energy=93
t=12369 A1 deposit critical=power(3%) energy=97
t=12417 A0 gather critical=power(4%) energy=86
t=12577 A1 gather critical=power(0%) energy=85
t=12753 A0 noop critical=power(0%) energy=91
t=12769 A0 process critical=power(0%) energy=94
t=12897 A0 deposit critical=thermal(0%) energy=100
t=13089 A0 gather critical=thermal(0%) energy=88
t=13153 A1 noop critical=thermal(0%) energy=90
t=13169 A1 process critical=thermal(0%) energy=91

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=41 {'gather': 16, 'noop': 4, 'process': 11, 'deposit': 10} bin_action_starts=34 | per-agent A0:23 A1:18
t=3600-5400 log_steps=54 {'deposit': 17, 'process': 17, 'gather': 16, 'noop': 4} bin_action_starts=40 | per-agent A0:28 A1:26
t=5400-7200 log_steps=34 {'deposit': 10, 'gather': 10, 'noop': 4, 'process': 10} bin_action_starts=29 | per-agent A0:13 A1:21
t=7200-9000 log_steps=53 {'deposit': 18, 'noop': 5, 'process': 17, 'gather': 13} bin_action_starts=40 | per-agent A0:26 A1:27
t=9000-10800 log_steps=28 {'gather': 8, 'noop': 6, 'process': 7, 'deposit': 7} bin_action_starts=28 | per-agent A0:13 A1:15
t=10800-12600 log_steps=25 {'gather': 7, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=26 | per-agent A0:12 A1:13
t=12600-14400 log_steps=6 {'noop': 2, 'process': 2, 'deposit': 1, 'gather': 1} bin_action_starts=5 | per-agent A0:4 A1:2
t=0-13176 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 5000:3 6000:1 7000:1 8000:1 10000:2 11000:3 12000:1
t=0-13176 gathers in a zone not serving the critical lane at dispatch: 8/87

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=17 A1 move_to critical=thermal(40%) energy=100
t=177 A0 gather critical=thermal(38%) energy=88
t=193 A1 gather critical=thermal(38%) energy=88
t=209 A0 gather critical=thermal(37%) energy=88
t=225 A1 gather critical=thermal(37%) energy=88
t=241 A0 gather critical=thermal(37%) energy=87
t=257 A1 gather critical=thermal(37%) energy=87
t=273 A0 gather critical=thermal(37%) energy=86
t=289 A1 gather critical=thermal(37%) energy=86
t=593 A0 noop critical=thermal(33%) energy=92
t=609 A1 noop critical=thermal(33%) energy=92
t=625 A0 process critical=thermal(32%) energy=97
t=641 A1 process critical=thermal(32%) energy=97
t=657 A0 deposit critical=thermal(32%) energy=100
t=673 A0 process critical=thermal(36%) energy=100
t=689 A1 deposit critical=thermal(36%) energy=100
t=705 A1 process critical=biofilter(36%) energy=100
t=721 A0 deposit critical=power(36%) energy=100
t=737 A0 process critical=power(35%) energy=100
t=753 A1 deposit critical=power(35%) energy=100
t=769 A1 process critical=power(35%) energy=100
t=785 A0 deposit critical=power(35%) energy=100
t=801 A0 process critical=power(34%) energy=100
t=817 A1 deposit critical=power(34%) energy=100
t=833 A1 process critical=power(34%) energy=100
t=849 A0 deposit critical=power(33%) energy=100
t=881 A1 deposit critical=power(33%) energy=100
t=1057 A0 gather critical=power(29%) energy=86
t=1073 A0 gather critical=power(29%) energy=86
t=1089 A1 gather critical=power(29%) energy=86
t=1105 A0 gather critical=power(28%) energy=86
t=1121 A1 gather critical=power(28%) energy=86
t=1137 A0 gather critical=power(28%) energy=85
t=1153 A1 gather critical=power(27%) energy=86
t=1185 A1 gather critical=power(27%) energy=85
t=1489 A0 noop critical=power(21%) energy=90
t=1505 A0 process critical=power(20%) energy=93
t=1521 A1 noop critical=power(20%) energy=90
t=1537 A1 process critical=power(20%) energy=93
t=1553 A0 deposit critical=power(19%) energy=99
t=1569 A0 process critical=power(25%) energy=100
t=1585 A1 deposit critical=power(25%) energy=99
t=1601 A1 process critical=power(30%) energy=100
t=1617 A0 deposit critical=power(30%) energy=100
t=1633 A0 process critical=biofilter(31%) energy=100
t=1649 A1 deposit critical=biofilter(31%) energy=100
t=1665 A1 process critical=biofilter(31%) energy=100
t=1681 A0 deposit critical=biofilter(31%) energy=100
t=1697 A0 process critical=biofilter(31%) energy=100
t=1713 A1 deposit critical=biofilter(31%) energy=100
t=1729 A1 process critical=biofilter(30%) energy=100
t=1745 A0 deposit critical=biofilter(30%) energy=100
t=1777 A1 deposit critical=biofilter(30%) energy=100
t=2033 A0 gather critical=biofilter(29%) energy=81
t=2049 A0 gather critical=biofilter(29%) energy=80
t=2065 A1 gather critical=biofilter(29%) energy=81
t=2081 A0 gather critical=biofilter(29%) energy=80
t=2097 A1 gather critical=biofilter(28%) energy=80
t=2113 A0 gather critical=biofilter(28%) energy=79
t=2129 A1 gather critical=biofilter(28%) energy=80
t=2161 A1 gather critical=biofilter(28%) energy=79
t=2625 A0 noop critical=biofilter(26%) energy=90
t=2641 A0 process critical=biofilter(25%) energy=92
t=2657 A1 noop critical=biofilter(25%) energy=90
t=2673 A1 process critical=biofilter(25%) energy=92
t=2689 A0 deposit critical=biofilter(25%) energy=99
t=2705 A0 process critical=biofilter(29%) energy=100
t=2721 A1 deposit critical=biofilter(29%) energy=99
t=2737 A1 process critical=biofilter(33%) energy=100
t=2753 A0 deposit critical=biofilter(33%) energy=100
t=2769 A0 process critical=biofilter(37%) energy=100
t=2785 A1 deposit critical=biofilter(37%) energy=100
t=2801 A1 process critical=thermal(38%) energy=100
t=2817 A0 deposit critical=thermal(38%) energy=100
t=2833 A0 process critical=thermal(38%) energy=100
t=2849 A1 deposit critical=thermal(38%) energy=100
t=2865 A1 process critical=thermal(38%) energy=100
t=2881 A0 deposit critical=thermal(37%) energy=100
t=2913 A1 deposit critical=thermal(37%) energy=100
t=3073 A0 gather critical=thermal(35%) energy=88
t=3089 A0 gather critical=thermal(35%) energy=88
t=3105 A1 noop critical=thermal(35%) energy=88
t=3121 A0 gather critical=thermal(35%) energy=87
t=3153 A0 gather critical=thermal(34%) energy=86
t=3297 A1 gather critical=thermal(32%) energy=78
t=3313 A1 gather critical=thermal(32%) energy=77
t=3329 A1 gather critical=thermal(32%) energy=77
t=3345 A1 gather critical=thermal(32%) energy=76
t=3457 A0 noop critical=power(30%) energy=92
t=3473 A0 process critical=power(30%) energy=95
t=3505 A0 deposit critical=power(29%) energy=99
t=3521 A0 process critical=power(29%) energy=100
t=3553 A0 deposit critical=power(28%) energy=100
t=3569 A0 process critical=power(28%) energy=100
t=3601 A0 deposit critical=power(27%) energy=100
t=3617 A0 process critical=power(27%) energy=100
t=3649 A0 deposit critical=power(26%) energy=100
t=3857 A0 gather critical=power(22%) energy=86
t=3873 A1 noop critical=power(22%) energy=91
t=3889 A0 gather critical=power(21%) energy=86
t=3905 A1 process critical=power(21%) energy=96
t=3921 A0 gather critical=power(21%) energy=86
t=3937 A1 deposit critical=power(21%) energy=100
t=3953 A0 gather critical=power(20%) energy=85
t=3969 A1 process critical=power(20%) energy=100
t=4001 A1 deposit critical=power(19%) energy=100
t=4017 A1 process critical=power(19%) energy=100
t=4049 A1 deposit critical=power(18%) energy=100
t=4065 A1 process critical=power(18%) energy=100
t=4097 A1 deposit critical=power(17%) energy=100
t=4305 A0 noop critical=power(13%) energy=90
t=4321 A1 gather critical=power(13%) energy=86
t=4337 A0 process critical=power(13%) energy=95
t=4353 A1 gather critical=power(12%) energy=86
t=4369 A0 deposit critical=power(12%) energy=99
t=4385 A1 gather critical=power(18%) energy=86
t=4401 A0 process critical=power(17%) energy=100
t=4417 A1 gather critical=power(17%) energy=85
t=4433 A0 deposit critical=power(17%) energy=100
t=4465 A0 process critical=power(22%) energy=100
t=4497 A0 deposit critical=power(21%) energy=100
t=4513 A0 process critical=power(27%) energy=100
t=4545 A0 deposit critical=power(27%) energy=100
t=4753 A0 gather critical=power(28%) energy=86
t=4769 A1 noop critical=power(28%) energy=90
t=4785 A0 gather critical=power(28%) energy=86
t=4801 A1 process critical=power(28%) energy=95
t=4817 A0 gather critical=power(27%) energy=86
t=4833 A1 deposit critical=power(27%) energy=99
t=4849 A0 gather critical=power(33%) energy=85
t=4865 A1 process critical=power(32%) energy=100
t=4897 A1 deposit critical=power(32%) energy=100
t=4913 A1 process critical=power(37%) energy=100
t=4945 A1 deposit critical=power(37%) energy=100
t=4961 A1 process critical=power(42%) energy=100
t=4993 A1 deposit critical=power(42%) energy=100
t=5201 A0 noop critical=biofilter(43%) energy=90
t=5217 A0 process critical=biofilter(43%) energy=93
t=5249 A0 deposit critical=power(43%) energy=97
t=5265 A0 process critical=thermal(43%) energy=99
t=5281 A1 gather critical=thermal(43%) energy=81
t=5297 A0 deposit critical=thermal(42%) energy=100
t=5313 A1 gather critical=thermal(42%) energy=80
t=5329 A0 process critical=thermal(42%) energy=100
t=5345 A1 gather critical=thermal(42%) energy=79
t=5361 A0 deposit critical=thermal(42%) energy=100
t=5377 A1 gather critical=thermal(41%) energy=79
t=5393 A0 process critical=thermal(41%) energy=100
t=5425 A0 deposit critical=thermal(41%) energy=100
t=5617 A0 gather critical=thermal(39%) energy=88
t=5889 A0 noop critical=thermal(35%) energy=90
t=5905 A1 noop critical=thermal(35%) energy=92
t=5921 A0 process critical=thermal(35%) energy=95
t=5937 A1 process critical=thermal(35%) energy=96
t=5953 A0 deposit critical=thermal(35%) energy=99
t=5985 A1 deposit critical=thermal(38%) energy=100
t=6001 A1 process critical=biofilter(39%) energy=100
t=6033 A1 deposit critical=biofilter(39%) energy=100
t=6049 A1 process critical=biofilter(39%) energy=100
t=6081 A1 deposit critical=biofilter(38%) energy=100
t=6097 A1 process critical=biofilter(38%) energy=100
t=6129 A1 deposit critical=biofilter(38%) energy=100
t=6161 A0 gather critical=biofilter(38%) energy=88
t=6417 A1 gather critical=biofilter(37%) energy=81
t=6433 A0 noop critical=biofilter(36%) energy=90
t=6449 A1 gather critical=biofilter(36%) energy=80
t=6465 A0 process critical=biofilter(36%) energy=95
t=6481 A1 gather critical=biofilter(36%) energy=80
t=6497 A0 deposit critical=biofilter(36%) energy=99
t=6513 A1 gather critical=biofilter(36%) energy=79
t=6801 A0 gather critical=biofilter(34%) energy=81
t=6817 A0 gather critical=biofilter(34%) energy=80
t=6833 A0 gather critical=biofilter(34%) energy=80
t=6849 A0 gather critical=biofilter(34%) energy=79
t=7025 A1 noop critical=power(32%) energy=90
t=7041 A1 process critical=power(31%) energy=92
t=7073 A1 deposit critical=power(31%) energy=97
t=7089 A1 process critical=power(30%) energy=99
t=7121 A1 deposit critical=power(30%) energy=100
t=7137 A1 process critical=power(30%) energy=100
t=7169 A1 deposit critical=power(29%) energy=100
t=7185 A1 process critical=power(29%) energy=100
t=7217 A1 deposit critical=power(28%) energy=100
t=7345 A0 noop critical=power(25%) energy=90
t=7361 A0 process critical=power(25%) energy=92
t=7393 A0 deposit critical=power(25%) energy=97
t=7409 A0 process critical=power(24%) energy=99
t=7425 A1 gather critical=power(24%) energy=86
t=7441 A0 deposit critical=power(24%) energy=100
t=7457 A1 gather critical=power(23%) energy=86
t=7473 A0 process critical=power(23%) energy=100
t=7489 A1 gather critical=power(23%) energy=86
t=7505 A0 deposit critical=power(22%) energy=100
t=7521 A1 gather critical=power(22%) energy=85
t=7537 A0 process critical=power(22%) energy=100
t=7569 A0 deposit critical=power(21%) energy=100
t=7777 A0 gather critical=power(17%) energy=86
t=7793 A0 gather critical=power(17%) energy=86
t=7809 A0 gather critical=power(16%) energy=86
t=7825 A0 gather critical=power(16%) energy=85
t=7873 A1 noop critical=power(15%) energy=90
t=7889 A1 process critical=power(15%) energy=93
t=7921 A1 deposit critical=power(14%) energy=97
t=7937 A1 process critical=power(20%) energy=99
t=7969 A1 deposit critical=power(19%) energy=100
t=7985 A1 process critical=power(25%) energy=100
t=8017 A1 deposit critical=power(24%) energy=100
t=8033 A1 process critical=power(30%) energy=100
t=8065 A1 deposit critical=power(29%) energy=100
t=8161 A0 noop critical=power(33%) energy=90
t=8177 A0 process critical=power(33%) energy=93
t=8209 A0 deposit critical=power(32%) energy=97
t=8225 A0 process critical=thermal(37%) energy=99
t=8257 A0 deposit critical=thermal(37%) energy=100
t=8273 A0 process critical=thermal(37%) energy=100
t=8289 A1 gather critical=thermal(37%) energy=86
t=8305 A0 deposit critical=thermal(36%) energy=100
t=8321 A1 gather critical=thermal(36%) energy=86
t=8337 A0 process critical=thermal(36%) energy=100
t=8353 A1 gather critical=thermal(36%) energy=86
t=8369 A0 deposit critical=thermal(36%) energy=100
t=8385 A1 gather critical=thermal(35%) energy=85
t=8577 A0 gather critical=thermal(33%) energy=88
t=8737 A1 noop critical=thermal(31%) energy=90
t=8753 A1 process critical=thermal(31%) energy=93
t=8785 A1 deposit critical=thermal(31%) energy=97
t=8801 A1 process critical=thermal(30%) energy=99
t=8833 A1 deposit critical=thermal(30%) energy=100
t=8849 A0 noop critical=thermal(30%) energy=90
t=8865 A1 process critical=thermal(30%) energy=100
t=8881 A0 process critical=thermal(29%) energy=95
t=8897 A1 deposit critical=thermal(29%) energy=100
t=8913 A1 process critical=thermal(29%) energy=100
t=8929 A0 deposit critical=thermal(29%) energy=100
t=8961 A1 deposit critical=thermal(32%) energy=100
t=9121 A0 gather critical=thermal(31%) energy=88
t=9153 A1 gather critical=thermal(30%) energy=88
t=9393 A0 noop critical=thermal(27%) energy=90
t=9409 A0 process critical=thermal(27%) energy=92
t=9425 A1 noop critical=thermal(27%) energy=90
t=9441 A1 process critical=thermal(27%) energy=92
t=9457 A0 deposit critical=thermal(27%) energy=99
t=9489 A1 deposit critical=thermal(28%) energy=99
t=9649 A0 gather critical=thermal(28%) energy=88
t=9681 A1 gather critical=thermal(28%) energy=88
t=9921 A0 noop critical=thermal(25%) energy=90
t=9937 A0 process critical=thermal(25%) energy=92
t=9953 A1 noop critical=thermal(25%) energy=90
t=9969 A1 process critical=thermal(24%) energy=92
t=9985 A0 deposit critical=thermal(24%) energy=99
t=10017 A1 deposit critical=thermal(26%) energy=99
t=10177 A0 gather critical=power(24%) energy=88
t=10225 A1 gather critical=power(23%) energy=86
t=10241 A1 gather critical=power(22%) energy=86
t=10449 A0 noop critical=power(18%) energy=90
t=10465 A0 process critical=power(18%) energy=92
t=10497 A0 deposit critical=power(17%) energy=97
t=10577 A1 noop critical=power(16%) energy=91
t=10593 A1 process critical=power(16%) energy=93
t=10625 A1 deposit critical=power(15%) energy=97
t=10641 A1 process critical=power(21%) energy=100
t=10673 A1 deposit critical=power(20%) energy=100
t=10705 A0 gather critical=thermal(22%) energy=85
t=10865 A1 gather critical=thermal(20%) energy=88
t=11041 A0 noop critical=power(17%) energy=90
t=11057 A0 process critical=power(16%) energy=93
t=11089 A0 deposit critical=power(16%) energy=97
t=11137 A1 noop critical=thermal(16%) energy=90
t=11153 A1 process critical=thermal(16%) energy=92
t=11185 A1 deposit critical=thermal(16%) energy=97
t=11281 A0 gather critical=power(16%) energy=87
t=11393 A1 gather critical=power(14%) energy=85
t=11569 A0 noop critical=power(10%) energy=92
t=11585 A0 process critical=power(10%) energy=94
t=11617 A0 deposit critical=power(9%) energy=98
t=11729 A1 noop critical=power(7%) energy=90
t=11745 A1 process critical=power(7%) energy=93
t=11777 A1 deposit critical=power(6%) energy=97
t=11825 A0 gather critical=power(9%) energy=86
t=11985 A1 gather critical=power(6%) energy=85
t=12161 A0 noop critical=power(3%) energy=91
t=12177 A0 process critical=power(2%) energy=94
t=12209 A0 deposit critical=power(2%) energy=98
t=12321 A1 noop critical=power(4%) energy=90
t=12337 A1 process critical=power(3%) energy=93
t=12369 A1 deposit critical=power(3%) energy=97
t=12417 A0 gather critical=power(4%) energy=86
t=12577 A1 gather critical=power(0%) energy=85
t=12753 A0 noop critical=power(0%) energy=91
t=12769 A0 process critical=power(0%) energy=94
t=12897 A0 deposit critical=thermal(0%) energy=100
t=13089 A0 gather critical=thermal(0%) energy=88
t=13153 A1 noop critical=thermal(0%) energy=90
t=13169 A1 process critical=thermal(0%) energy=91
