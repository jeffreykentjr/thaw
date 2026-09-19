## H. HEADER
t=0-7511 unit_id=econ-screen-v1/heuristic_E133B50_k48/s26_a1 controller=heuristic condition=heuristic_E133B50_k48 config=econ_m133_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=26
t=0-7511 outcome=loss survival=7511/18000 realized_gap=57.70 cv=0.79 dispatches=131 log_steps=114 deposits(bin)=32
t=0-7511 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-7511 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-7511 digest_version=1.1 est_tokens=2681 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=9 B=15 (OBS t=2005) I=100.0
t=3600 20% T=16 P=17 B=12 (OBS t=3538) I=100.0
t=5400 30% T=6 P=3 B=23 (OBS t=5554) I=100.0
t=7200 40% T=0 P=15 B=20 (OBS t=7012) I=31.2
t=1548 power first <= 25% (controller critical= readout)
t=2676 power first <= 10% (controller critical= readout)
t=3196 biofilter first <= 25% (controller critical= readout)
t=6086 power first <= 0% (controller critical= readout)
t=6288 thermal first <= 25% (controller critical= readout)
t=6288 thermal first <= 10% (controller critical= readout)
t=6781 thermal first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=7511 integrity floor 0.00
t=7511 DEATH killing lane (last critical readout): thermal (0% at t=7502)

## T. TRIP/CYCLE TABLE
t=21-1842 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 870t in 5 spans
t=1842-3558 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 742t in 5 spans
t=3558-5418 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 758t in 5 spans
t=5418-6897 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 582t in 5 spans
t=6897-7513 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 ?t
t=0-7511 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1498t idle=2952t (39.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}
t=69-1905 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 869t in 5 spans (long: t=1210-1472)
t=1905-3645 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 771t in 5 spans (long: t=3227-3488)
t=3645-5479 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 765t in 5 spans
t=5479-7106 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 678t in 5 spans
t=7106-7513 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4
t=0-7511 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1489t idle=3132t (41.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6260 E.2 integrity 100.0->71.5 (declining)
t=6086 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 route>Z0 move
t=6781 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=6801-7511 E.5 integrity 71.5->0.0 (declining)
t=7513 E.6 end of metrics log outcome=loss
t=6624-7511 TERMINAL SEGMENT (last 15 logged steps):
t=6624 A0 process critical=thermal(2%) energy=100
t=6631 A1 deposit critical=thermal(2%) energy=100
t=6668 A1 process critical=thermal(1%) energy=100
t=6781 A0 deposit critical=thermal(0%) energy=100
t=6803 A1 deposit critical=thermal(0%) energy=100
t=6934 A1 process critical=thermal(0%) energy=100
t=7012 A1 deposit critical=thermal(0%) energy=100
t=7138 A0 gather critical=thermal(0%) energy=94
t=7200 A0 gather critical=thermal(0%) energy=93
t=7252 A1 gather critical=thermal(0%) energy=94
t=7302 A0 gather critical=thermal(0%) energy=93
t=7349 A1 gather critical=thermal(0%) energy=93
t=7413 A0 gather critical=thermal(0%) energy=92
t=7417 A1 gather critical=thermal(0%) energy=93
t=7502 A1 gather critical=thermal(0%) energy=92

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:14 A1:14
t=1800-3600 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=21 | per-agent A0:13 A1:13
t=3600-5400 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=5400-7200 log_steps=27 {'gather': 9, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=22 | per-agent A0:14 A1:13
t=7200-9000 log_steps=7 {'gather': 7} bin_action_starts=8 | per-agent A0:3 A1:4
t=0-7511 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1 6000:3
t=0-7511 gathers in a zone not serving the critical lane at dispatch: 0/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=49 A1 move_to critical=thermal(40%) energy=100
t=217 A0 gather critical=thermal(38%) energy=100
t=304 A1 gather critical=thermal(37%) energy=100
t=367 A0 gather critical=thermal(36%) energy=99
t=416 A1 gather critical=thermal(36%) energy=99
t=457 A0 gather critical=thermal(35%) energy=98
t=493 A1 gather critical=thermal(35%) energy=98
t=515 A0 gather critical=thermal(35%) energy=97
t=524 A1 gather critical=thermal(35%) energy=97
t=832 A0 noop critical=thermal(32%) energy=96
t=896 A1 noop critical=thermal(31%) energy=98
t=938 A0 process critical=thermal(31%) energy=100
t=1008 A1 process critical=thermal(30%) energy=100
t=1080 A0 deposit critical=thermal(29%) energy=100
t=1160 A1 deposit critical=power(31%) energy=100
t=1161 A0 process critical=power(31%) energy=100
t=1179 A1 process critical=power(31%) energy=100
t=1261 A0 deposit critical=power(29%) energy=100
t=1371 A1 deposit critical=power(28%) energy=100
t=1431 A0 process critical=power(27%) energy=100
t=1471 A1 process critical=power(26%) energy=100
t=1548 A0 deposit critical=power(25%) energy=100
t=1601 A1 deposit critical=power(24%) energy=100
t=1654 A0 process critical=power(23%) energy=100
t=1734 A1 process critical=power(22%) energy=100
t=1784 A0 deposit critical=power(21%) energy=100
t=1791 A1 deposit critical=power(21%) energy=100
t=2066 A0 gather critical=power(16%) energy=100
t=2102 A1 gather critical=power(16%) energy=100
t=2172 A0 gather critical=power(14%) energy=100
t=2211 A1 gather critical=power(14%) energy=100
t=2233 A0 gather critical=power(13%) energy=99
t=2294 A1 gather critical=power(12%) energy=99
t=2351 A0 gather critical=power(11%) energy=99
t=2402 A1 gather critical=power(11%) energy=99
t=2676 A0 noop critical=power(6%) energy=96
t=2734 A1 noop critical=power(5%) energy=99
t=2781 A0 process critical=power(4%) energy=100
t=2818 A1 process critical=power(4%) energy=100
t=2863 A0 deposit critical=power(3%) energy=100
t=2923 A1 deposit critical=power(8%) energy=100
t=2924 A0 process critical=power(14%) energy=100
t=2963 A1 process critical=power(13%) energy=100
t=2980 A0 deposit critical=power(13%) energy=100
t=3038 A0 process critical=power(18%) energy=100
t=3089 A1 deposit critical=power(17%) energy=100
t=3138 A0 deposit critical=power(23%) energy=100
t=3196 A1 process critical=biofilter(25%) energy=100
t=3285 A0 process critical=biofilter(25%) energy=100
t=3378 A1 deposit critical=biofilter(24%) energy=100
t=3396 A0 deposit critical=biofilter(24%) energy=100
t=3487 A1 process critical=biofilter(24%) energy=100
t=3545 A1 deposit critical=biofilter(24%) energy=100
t=3851 A0 gather critical=biofilter(22%) energy=100
t=3929 A1 gather critical=biofilter(22%) energy=100
t=3985 A0 gather critical=biofilter(22%) energy=99
t=3986 A1 gather critical=biofilter(22%) energy=99
t=4025 A0 gather critical=biofilter(21%) energy=99
t=4041 A1 gather critical=biofilter(21%) energy=99
t=4059 A0 gather critical=biofilter(21%) energy=98
t=4076 A1 gather critical=biofilter(21%) energy=98
t=4520 A0 noop critical=biofilter(19%) energy=96
t=4574 A1 noop critical=biofilter(19%) energy=97
t=4649 A0 process critical=biofilter(19%) energy=100
t=4716 A1 process critical=biofilter(18%) energy=100
t=4769 A0 deposit critical=biofilter(18%) energy=100
t=4818 A1 deposit critical=power(19%) energy=100
t=4855 A0 process critical=power(18%) energy=100
t=4880 A1 process critical=power(18%) energy=100
t=4984 A0 deposit critical=power(16%) energy=100
t=5040 A1 deposit critical=power(15%) energy=100
t=5041 A0 process critical=power(15%) energy=100
t=5092 A1 process critical=power(14%) energy=100
t=5122 A0 deposit critical=power(14%) energy=100
t=5146 A1 deposit critical=power(14%) energy=100
t=5185 A0 process critical=power(13%) energy=100
t=5240 A1 process critical=power(12%) energy=100
t=5313 A0 deposit critical=power(11%) energy=100
t=5355 A1 deposit critical=power(10%) energy=100
t=5593 A0 gather critical=power(6%) energy=100
t=5614 A0 gather critical=power(6%) energy=100
t=5640 A0 gather critical=power(6%) energy=99
t=5656 A1 gather critical=power(5%) energy=100
t=5710 A0 gather critical=power(4%) energy=99
t=5755 A1 gather critical=power(4%) energy=100
t=5876 A1 gather critical=power(2%) energy=99
t=5942 A1 gather critical=power(1%) energy=99
t=6086 A0 noop critical=power(0%) energy=97
t=6131 A0 process critical=power(0%) energy=100
t=6260 A0 deposit critical=power(0%) energy=100
t=6288 A1 noop critical=thermal(5%) energy=100
t=6349 A0 process critical=thermal(5%) energy=100
t=6407 A1 process critical=power(4%) energy=100
t=6456 A0 deposit critical=power(3%) energy=100
t=6491 A1 deposit critical=thermal(3%) energy=100
t=6538 A0 process critical=thermal(3%) energy=100
t=6579 A1 process critical=thermal(2%) energy=100
t=6601 A0 deposit critical=thermal(2%) energy=100
t=6624 A0 process critical=thermal(2%) energy=100
t=6631 A1 deposit critical=thermal(2%) energy=100
t=6668 A1 process critical=thermal(1%) energy=100
t=6781 A0 deposit critical=thermal(0%) energy=100
t=6803 A1 deposit critical=thermal(0%) energy=100
t=6934 A1 process critical=thermal(0%) energy=100
t=7012 A1 deposit critical=thermal(0%) energy=100
t=7138 A0 gather critical=thermal(0%) energy=94
t=7200 A0 gather critical=thermal(0%) energy=93
t=7252 A1 gather critical=thermal(0%) energy=94
t=7302 A0 gather critical=thermal(0%) energy=93
t=7349 A1 gather critical=thermal(0%) energy=93
t=7413 A0 gather critical=thermal(0%) energy=92
t=7417 A1 gather critical=thermal(0%) energy=93
t=7502 A1 gather critical=thermal(0%) energy=92
