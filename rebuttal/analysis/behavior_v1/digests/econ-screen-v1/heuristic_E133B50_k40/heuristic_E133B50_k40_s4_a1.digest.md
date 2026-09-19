## H. HEADER
t=0-6976 unit_id=econ-screen-v1/heuristic_E133B50_k40/s4_a1 controller=heuristic condition=heuristic_E133B50_k40 config=econ_m133_b50_1x arm=k40 K=40 jitter_cv=0.5 seed=4
t=0-6976 outcome=loss survival=6976/18000 realized_gap=52.17 cv=0.88 dispatches=133 log_steps=115 deposits(bin)=32
t=0-6976 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6976 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6976 digest_version=1.1 est_tokens=2576 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2021) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3514) I=100.0
t=5400 30% T=8 P=4 B=23 (OBS t=5533) I=100.0
t=1568 power first <= 25% (controller critical= readout)
t=3196 biofilter first <= 25% (controller critical= readout)
t=4251 thermal first <= 25% (controller critical= readout)
t=5375 power first <= 10% (controller critical= readout)
t=5953 power first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=6976 integrity floor 0.00
t=6976 DEATH killing lane (last critical readout): power (0% at t=6888)

## T. TRIP/CYCLE TABLE
t=21-1348 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 485t in 5 spans
t=1348-2798 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 573t in 5 spans
t=2798-4586 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 664t in 5 spans
t=4586-6155 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 533t in 4 spans
t=6155-6978 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6976 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1391t idle=2255t (32.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 5, 'process': 16, 'deposit': 16}
t=62-1396 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 476t in 5 spans
t=1396-2851 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 604t in 5 spans
t=2851-4626 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 665t in 5 spans
t=4626-6276 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 591t in 5 spans
t=6276-6978 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6976 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1383t idle=2378t (34.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5953 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=5976-6976 E.3 integrity 100.0->0.0 (declining)
t=6978 E.4 end of metrics log outcome=loss
t=5953-6976 TERMINAL SEGMENT (last 15 logged steps):
t=5953 A1 process critical=power(0%) energy=100
t=5992 A0 process critical=power(0%) energy=100
t=6056 A1 deposit critical=power(0%) energy=100
t=6079 A1 process critical=power(0%) energy=100
t=6127 A0 deposit critical=power(0%) energy=100
t=6206 A1 deposit critical=power(0%) energy=100
t=6335 A0 gather critical=power(0%) energy=100
t=6412 A0 gather critical=power(0%) energy=100
t=6450 A1 gather critical=power(0%) energy=100
t=6515 A0 gather critical=power(0%) energy=99
t=6564 A1 gather critical=power(0%) energy=100
t=6577 A0 gather critical=power(0%) energy=99
t=6627 A1 gather critical=power(0%) energy=99
t=6667 A1 gather critical=power(0%) energy=99
t=6888 A0 noop critical=power(0%) energy=93

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:18 A1:18
t=1800-3600 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=22 | per-agent A0:13 A1:13
t=3600-5400 log_steps=28 {'noop': 3, 'process': 9, 'deposit': 8, 'gather': 8} bin_action_starts=21 | per-agent A0:15 A1:13
t=5400-7200 log_steps=25 {'noop': 2, 'deposit': 8, 'process': 7, 'gather': 8} bin_action_starts=19 | per-agent A0:12 A1:13
t=0-6976 critical-lane priority flips per 1000 ticks: 0:1 2000:1 4000:2
t=0-6976 gathers in a zone not serving the critical lane at dispatch: 8/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=42 A1 move_to critical=thermal(40%) energy=100
t=169 A0 gather critical=thermal(38%) energy=100
t=228 A1 gather critical=thermal(38%) energy=100
t=276 A0 gather critical=thermal(37%) energy=99
t=347 A1 gather critical=thermal(37%) energy=99
t=369 A0 gather critical=thermal(36%) energy=98
t=410 A1 gather critical=thermal(36%) energy=98
t=436 A0 gather critical=thermal(36%) energy=97
t=460 A1 gather critical=thermal(35%) energy=97
t=723 A0 noop critical=thermal(33%) energy=95
t=780 A1 noop critical=thermal(32%) energy=97
t=788 A0 process critical=thermal(32%) energy=100
t=832 A1 process critical=thermal(32%) energy=100
t=860 A0 deposit critical=thermal(31%) energy=100
t=890 A0 process critical=thermal(35%) energy=100
t=956 A1 deposit critical=power(34%) energy=100
t=992 A0 deposit critical=power(34%) energy=100
t=993 A1 process critical=power(34%) energy=100
t=1039 A0 process critical=power(33%) energy=100
t=1073 A1 deposit critical=power(32%) energy=100
t=1090 A0 deposit critical=power(32%) energy=100
t=1112 A1 process critical=power(32%) energy=100
t=1139 A0 process critical=power(31%) energy=100
t=1179 A1 deposit critical=power(31%) energy=100
t=1210 A0 deposit critical=power(30%) energy=100
t=1251 A1 process critical=power(29%) energy=100
t=1352 A1 deposit critical=power(28%) energy=100
t=1568 A0 gather critical=power(24%) energy=100
t=1582 A1 gather critical=power(24%) energy=100
t=1601 A0 gather critical=power(24%) energy=100
t=1640 A1 gather critical=power(23%) energy=100
t=1663 A0 gather critical=power(23%) energy=99
t=1691 A1 gather critical=power(22%) energy=99
t=1740 A0 gather critical=power(21%) energy=99
t=1794 A1 gather critical=power(21%) energy=99
t=2085 A0 noop critical=power(16%) energy=94
t=2107 A1 noop critical=power(15%) energy=92
t=2150 A0 process critical=power(15%) energy=100
t=2203 A1 process critical=power(14%) energy=100
t=2243 A0 deposit critical=power(13%) energy=100
t=2272 A1 deposit critical=power(19%) energy=100
t=2319 A0 process critical=power(24%) energy=100
t=2348 A1 process critical=power(23%) energy=100
t=2376 A0 deposit critical=power(23%) energy=100
t=2396 A0 process critical=power(29%) energy=100
t=2462 A1 deposit critical=power(28%) energy=100
t=2491 A0 deposit critical=biofilter(29%) energy=100
t=2554 A1 process critical=biofilter(28%) energy=100
t=2602 A0 process critical=biofilter(28%) energy=100
t=2637 A1 deposit critical=biofilter(28%) energy=100
t=2690 A0 deposit critical=biofilter(28%) energy=100
t=2735 A1 process critical=biofilter(27%) energy=100
t=2790 A1 deposit critical=biofilter(27%) energy=100
t=3069 A0 gather critical=biofilter(26%) energy=100
t=3117 A1 gather critical=biofilter(26%) energy=100
t=3196 A0 gather critical=biofilter(25%) energy=99
t=3206 A1 gather critical=biofilter(25%) energy=99
t=3241 A0 gather critical=biofilter(25%) energy=99
t=3242 A1 gather critical=biofilter(25%) energy=99
t=3298 A0 gather critical=biofilter(25%) energy=98
t=3340 A1 gather critical=biofilter(25%) energy=98
t=3782 A0 noop critical=biofilter(23%) energy=93
t=3821 A1 noop critical=biofilter(22%) energy=94
t=3863 A0 process critical=biofilter(22%) energy=100
t=3915 A1 process critical=biofilter(22%) energy=100
t=3958 A0 deposit critical=biofilter(22%) energy=100
t=4002 A1 deposit critical=biofilter(26%) energy=100
t=4023 A0 process critical=thermal(28%) energy=100
t=4061 A1 process critical=thermal(27%) energy=100
t=4110 A0 deposit critical=thermal(27%) energy=100
t=4171 A1 deposit critical=thermal(26%) energy=100
t=4209 A0 process critical=thermal(26%) energy=100
t=4251 A1 process critical=thermal(25%) energy=100
t=4298 A0 deposit critical=thermal(25%) energy=100
t=4349 A1 deposit critical=thermal(25%) energy=100
t=4393 A0 process critical=thermal(24%) energy=100
t=4428 A1 process critical=thermal(24%) energy=100
t=4458 A0 deposit critical=thermal(23%) energy=100
t=4520 A1 deposit critical=thermal(23%) energy=100
t=4774 A0 gather critical=power(20%) energy=100
t=4831 A1 gather critical=power(19%) energy=100
t=4874 A0 gather critical=power(18%) energy=99
t=4894 A1 gather critical=power(18%) energy=99
t=4957 A0 gather critical=power(17%) energy=98
t=4995 A1 gather critical=power(16%) energy=98
t=5036 A0 gather critical=power(15%) energy=97
t=5097 A1 gather critical=power(14%) energy=97
t=5375 A0 noop critical=power(10%) energy=94
t=5394 A0 process critical=power(10%) energy=96
t=5449 A1 noop critical=power(9%) energy=98
t=5492 A0 deposit critical=power(8%) energy=100
t=5533 A1 process critical=power(7%) energy=100
t=5587 A0 process critical=power(6%) energy=100
t=5632 A1 deposit critical=power(6%) energy=100
t=5712 A0 deposit critical=power(4%) energy=100
t=5756 A1 process critical=power(4%) energy=100
t=5801 A0 process critical=power(3%) energy=100
t=5864 A1 deposit critical=power(2%) energy=100
t=5893 A0 deposit critical=power(1%) energy=100
t=5953 A1 process critical=power(0%) energy=100
t=5992 A0 process critical=power(0%) energy=100
t=6056 A1 deposit critical=power(0%) energy=100
t=6079 A1 process critical=power(0%) energy=100
t=6127 A0 deposit critical=power(0%) energy=100
t=6206 A1 deposit critical=power(0%) energy=100
t=6335 A0 gather critical=power(0%) energy=100
t=6412 A0 gather critical=power(0%) energy=100
t=6450 A1 gather critical=power(0%) energy=100
t=6515 A0 gather critical=power(0%) energy=99
t=6564 A1 gather critical=power(0%) energy=100
t=6577 A0 gather critical=power(0%) energy=99
t=6627 A1 gather critical=power(0%) energy=99
t=6667 A1 gather critical=power(0%) energy=99
t=6888 A0 noop critical=power(0%) energy=93
