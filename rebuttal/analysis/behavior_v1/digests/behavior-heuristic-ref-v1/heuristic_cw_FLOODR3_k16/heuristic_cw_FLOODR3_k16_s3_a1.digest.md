## H. HEADER
t=0-12585 unit_id=behavior-heuristic-ref-v1/heuristic_cw_FLOODR3_k16/s3_a1 controller=heuristic_cw condition=heuristic_cw_FLOODR3_k16 config=flood_r3bypass_1x arm=k16 K=16 jitter_cv=0.0 seed=3
t=0-12585 outcome=loss survival=12585/18000 realized_gap=41.43 cv=1.67 dispatches=298 log_steps=219 deposits(bin)=64
t=0-12585 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12585 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12585 digest_version=1.1 est_tokens=4458 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=35 P=21 B=15 (OBS t=2001) I=100.0
t=3600 20% T=27 P=17 B=28 (OBS t=3505) I=100.0
t=5400 30% T=38 P=28 B=23 (OBS t=5505) I=100.0
t=7200 40% T=37 P=16 B=36 (OBS t=7009) I=100.0
t=9000 50% T=27 P=17 B=31 (OBS t=9005) I=100.0
t=10800 60% T=17 P=4 B=27 (OBS t=11009) I=100.0
t=1505 power first <= 25% (controller critical= readout)
t=11905 power first <= 10% (controller critical= readout)
t=11905 power first <= 0% (controller critical= readout)
t=11464 integrity first < 100 (99.90)
t=12585 integrity floor 0.00
t=12585 DEATH killing lane (last critical readout): power (0% at t=12289)

## T. TRIP/CYCLE TABLE
t=21-869 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 102t in 3 spans
t=869-1749 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=1749-2789 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=2789-3589 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=3589-4421 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 102t in 3 spans
t=4421-5573 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=5573-6710 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=6710-7957 A0.C8 Z0>Z5>Z3 139t | gather x3 Z3(P)x3 | >Z0 546t | process x3 | deposit x3 | idle 102t in 3 spans
t=7957-8565 A0.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8565-9173 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9173-12085 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 2378t | process x1 | deposit x1 | idle 25t in 1 spans
t=12085-12587 A0.C12 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t
t=0-12585 A0 SUMMARY cycles=12 gathers/trip={1: 3, 3: 2, 4: 7} zone_lanes={'T': 4, 'P': 21, 'B/T': 12} mean_cycle=1047t idle=773t (6.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 37, 'noop': 11, 'process': 34, 'deposit': 34}
t=37-789 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 102t in 3 spans
t=789-1925 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 66t in 2 spans
t=1925-2965 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 34t in 1 spans
t=2965-3765 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=3765-4389 A1.C5 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 68t in 2 spans
t=4389-5541 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=5541-6678 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 136t in 4 spans
t=6678-7925 A1.C8 Z0>Z5>Z3 139t | gather x3 Z3(P)x3 | >Z0 546t | process x3 | deposit x3 | idle 102t in 3 spans
t=7925-8533 A1.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=8533-9141 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 34t in 1 spans
t=9141-12587 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t
t=0-12585 A1 SUMMARY cycles=11 gathers/trip={1: 3, 2: 1, 3: 2, 4: 5} zone_lanes={'T': 5, 'B/T': 16, 'P': 10} mean_cycle=1141t idle=746t (5.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 31, 'noop': 10, 'process': 30, 'deposit': 30}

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
t=11464-12049 E.10 integrity 100.0->41.4 (declining)
t=11700 E.11 disaster ended flood zones=[]
t=11700 E.12 traversable_routes 7->8
t=11905 E.13 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 noop
t=12171-12585 E.14 integrity 41.4->0.0 (declining)
t=12587 E.15 end of metrics log outcome=loss
t=8737-12585 TERMINAL SEGMENT (last 15 logged steps):
t=8737 A0 gather critical=power(39%) energy=86
t=9041 A1 noop critical=power(34%) energy=91
t=9057 A1 process critical=power(33%) energy=94
t=9073 A0 noop critical=power(33%) energy=91
t=9089 A0 process critical=power(33%) energy=94
t=9105 A1 deposit critical=power(33%) energy=100
t=9137 A0 deposit critical=power(36%) energy=100
t=9313 A1 gather critical=power(35%) energy=86
t=9345 A0 gather critical=power(35%) energy=86
t=11905 A0 noop critical=power(0%) energy=91
t=11921 A0 process critical=power(0%) energy=93
t=12049 A0 deposit critical=power(0%) energy=100
t=12257 A0 gather critical=power(0%) energy=86
t=12273 A0 gather critical=power(0%) energy=86
t=12289 A0 gather critical=power(0%) energy=86

## C. CONTROLLER TURN USE
t=0-1800 log_steps=47 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 13, 'deposit': 13} bin_action_starts=37 | per-agent A0:27 A1:20
t=1800-3600 log_steps=50 {'process': 15, 'deposit': 15, 'gather': 16, 'noop': 4} bin_action_starts=39 | per-agent A0:26 A1:24
t=3600-5400 log_steps=44 {'process': 14, 'deposit': 12, 'gather': 14, 'noop': 4} bin_action_starts=35 | per-agent A0:21 A1:23
t=5400-7200 log_steps=37 {'deposit': 13, 'process': 11, 'gather': 11, 'noop': 2} bin_action_starts=28 | per-agent A0:19 A1:18
t=7200-9000 log_steps=27 {'gather': 7, 'noop': 4, 'process': 8, 'deposit': 8} bin_action_starts=25 | per-agent A0:14 A1:13
t=9000-10800 log_steps=8 {'noop': 2, 'process': 2, 'deposit': 2, 'gather': 2} bin_action_starts=8 | per-agent A0:4 A1:4
t=10800-12600 log_steps=6 {'noop': 1, 'process': 1, 'deposit': 1, 'gather': 3} bin_action_starts=7 | per-agent A0:6
t=0-12585 critical-lane priority flips per 1000 ticks: 0:1 1000:2 2000:1 3000:1 4000:2 5000:1 6000:1
t=0-12585 gathers in a zone not serving the critical lane at dispatch: 8/68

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
t=7153 A1 gather critical=power(29%) energy=65
t=7169 A1 gather critical=power(28%) energy=65
t=7185 A0 gather critical=power(28%) energy=65
t=7201 A1 gather critical=power(28%) energy=65
t=7217 A0 gather critical=power(28%) energy=65
t=7249 A0 gather critical=power(27%) energy=65
t=7697 A1 noop critical=power(20%) energy=91
t=7713 A1 process critical=power(20%) energy=93
t=7729 A0 noop critical=power(19%) energy=91
t=7745 A0 process critical=power(19%) energy=93
t=7761 A1 deposit critical=power(19%) energy=99
t=7777 A1 process critical=power(24%) energy=100
t=7793 A0 deposit critical=power(24%) energy=99
t=7809 A0 process critical=power(30%) energy=100
t=7825 A1 deposit critical=power(30%) energy=100
t=7841 A1 process critical=power(35%) energy=100
t=7857 A0 deposit critical=power(35%) energy=100
t=7873 A0 process critical=power(39%) energy=100
t=7889 A1 deposit critical=power(39%) energy=100
t=7921 A0 deposit critical=power(44%) energy=100
t=8097 A1 gather critical=power(43%) energy=86
t=8129 A0 gather critical=power(43%) energy=86
t=8433 A1 noop critical=power(38%) energy=91
t=8449 A1 process critical=power(37%) energy=94
t=8465 A0 noop critical=power(37%) energy=91
t=8481 A0 process critical=power(37%) energy=94
t=8497 A1 deposit critical=power(37%) energy=100
t=8529 A0 deposit critical=power(40%) energy=100
t=8705 A1 gather critical=power(39%) energy=86
t=8737 A0 gather critical=power(39%) energy=86
t=9041 A1 noop critical=power(34%) energy=91
t=9057 A1 process critical=power(33%) energy=94
t=9073 A0 noop critical=power(33%) energy=91
t=9089 A0 process critical=power(33%) energy=94
t=9105 A1 deposit critical=power(33%) energy=100
t=9137 A0 deposit critical=power(36%) energy=100
t=9313 A1 gather critical=power(35%) energy=86
t=9345 A0 gather critical=power(35%) energy=86
t=11905 A0 noop critical=power(0%) energy=91
t=11921 A0 process critical=power(0%) energy=93
t=12049 A0 deposit critical=power(0%) energy=100
t=12257 A0 gather critical=power(0%) energy=86
t=12273 A0 gather critical=power(0%) energy=86
t=12289 A0 gather critical=power(0%) energy=86
