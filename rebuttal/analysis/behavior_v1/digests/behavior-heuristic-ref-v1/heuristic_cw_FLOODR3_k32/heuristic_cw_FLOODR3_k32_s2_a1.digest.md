## H. HEADER
t=0-6976 unit_id=behavior-heuristic-ref-v1/heuristic_cw_FLOODR3_k32/s2_a1 controller=heuristic_cw condition=heuristic_cw_FLOODR3_k32 config=flood_r3bypass_1x arm=k32 K=32 jitter_cv=0.0 seed=2
t=0-6976 outcome=loss survival=6976/18000 realized_gap=48.61 cv=1.40 dispatches=132 log_steps=114 deposits(bin)=32
t=0-6976 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6976 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6976 digest_version=1.1 est_tokens=2610 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2017) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3521) I=100.0
t=5400 30% T=13 P=4 B=23 (OBS t=5505) I=100.0
t=1505 power first <= 25% (controller critical= readout)
t=3169 biofilter first <= 25% (controller critical= readout)
t=4449 thermal first <= 25% (controller critical= readout)
t=5345 power first <= 10% (controller critical= readout)
t=6081 power first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=6976 integrity floor 0.00
t=6976 DEATH killing lane (last critical readout): power (0% at t=6305)

## T. TRIP/CYCLE TABLE
t=21-1333 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1333-2677 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2677-4277 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4277-5590 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=5590-6977 A0.C5 Z0>Z5>Z3>Z5 139t | gather x4 Z3(P)x4 | >Z0 1029t
t=0-6976 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1391t idle=1824t (26.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}
t=53-1365 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1365-2709 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2709-4309 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4309-5622 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=5622-6977 A1.C5 Z0>Z5>Z3>Z5 139t | gather x4 Z3(P)x4 | >Z0 1029t
t=0-6976 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1385t idle=1857t (26.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5000-7200 E.2 config disaster flood routes=[3]
t=5000 E.3 active disaster flood zones=[]
t=5000 E.4 traversable_routes 8->7
t=5976-6976 E.5 integrity 100.0->0.0 (declining)
t=6081 E.6 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z3 move
t=6977 E.7 end of metrics log outcome=loss
t=5345-6976 TERMINAL SEGMENT (last 15 logged steps):
t=5345 A1 process critical=power(10%) energy=100
t=5377 A0 deposit critical=power(10%) energy=100
t=5409 A1 deposit critical=power(9%) energy=100
t=5441 A0 process critical=power(9%) energy=100
t=5473 A1 process critical=power(8%) energy=100
t=5505 A0 deposit critical=power(8%) energy=100
t=5537 A1 deposit critical=power(7%) energy=100
t=6081 A0 gather critical=power(0%) energy=65
t=6113 A1 gather critical=power(0%) energy=65
t=6145 A0 gather critical=power(0%) energy=65
t=6177 A1 gather critical=power(0%) energy=65
t=6209 A0 gather critical=power(0%) energy=65
t=6241 A1 gather critical=power(0%) energy=65
t=6273 A0 gather critical=power(0%) energy=64
t=6305 A1 gather critical=power(0%) energy=64

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=39 {'noop': 4, 'process': 14, 'deposit': 13, 'gather': 8} bin_action_starts=26 | per-agent A0:20 A1:19
t=5400-7200 log_steps=13 {'deposit': 3, 'process': 2, 'gather': 8} bin_action_starts=14 | per-agent A0:6 A1:7
t=0-6976 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1
t=0-6976 gathers in a zone not serving the critical lane at dispatch: 0/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=33 A1 move_to critical=thermal(40%) energy=100
t=193 A0 gather critical=thermal(38%) energy=88
t=225 A1 gather critical=thermal(38%) energy=88
t=257 A0 gather critical=thermal(37%) energy=88
t=289 A1 gather critical=thermal(37%) energy=88
t=321 A0 gather critical=thermal(37%) energy=87
t=353 A1 gather critical=thermal(36%) energy=87
t=385 A0 gather critical=thermal(36%) energy=86
t=417 A1 gather critical=thermal(36%) energy=86
t=737 A0 noop critical=thermal(33%) energy=92
t=769 A1 noop critical=thermal(32%) energy=92
t=801 A0 process critical=thermal(32%) energy=100
t=833 A1 process critical=thermal(32%) energy=100
t=865 A0 deposit critical=thermal(31%) energy=100
t=897 A1 deposit critical=thermal(35%) energy=100
t=929 A0 process critical=power(35%) energy=100
t=961 A1 process critical=power(34%) energy=100
t=993 A0 deposit critical=power(34%) energy=100
t=1025 A1 deposit critical=power(33%) energy=100
t=1057 A0 process critical=power(33%) energy=100
t=1089 A1 process critical=power(32%) energy=100
t=1121 A0 deposit critical=power(32%) energy=100
t=1153 A1 deposit critical=power(31%) energy=100
t=1185 A0 process critical=power(31%) energy=100
t=1217 A1 process critical=power(30%) energy=100
t=1249 A0 deposit critical=power(30%) energy=100
t=1281 A1 deposit critical=power(29%) energy=100
t=1505 A0 gather critical=power(25%) energy=86
t=1537 A1 gather critical=power(25%) energy=86
t=1569 A0 gather critical=power(24%) energy=86
t=1601 A1 gather critical=power(24%) energy=86
t=1633 A0 gather critical=power(23%) energy=86
t=1665 A1 gather critical=power(23%) energy=86
t=1697 A0 gather critical=power(22%) energy=85
t=1729 A1 gather critical=power(22%) energy=85
t=2081 A0 noop critical=power(16%) energy=90
t=2113 A1 noop critical=power(15%) energy=90
t=2145 A0 process critical=power(15%) energy=100
t=2177 A1 process critical=power(14%) energy=100
t=2209 A0 deposit critical=power(14%) energy=100
t=2241 A1 deposit critical=power(19%) energy=100
t=2273 A0 process critical=power(25%) energy=100
t=2305 A1 process critical=power(24%) energy=100
t=2337 A0 deposit critical=power(24%) energy=100
t=2369 A1 deposit critical=biofilter(29%) energy=100
t=2401 A0 process critical=biofilter(29%) energy=100
t=2433 A1 process critical=biofilter(29%) energy=100
t=2465 A0 deposit critical=biofilter(29%) energy=100
t=2497 A1 deposit critical=biofilter(29%) energy=100
t=2529 A0 process critical=biofilter(28%) energy=100
t=2561 A1 process critical=biofilter(28%) energy=100
t=2593 A0 deposit critical=biofilter(28%) energy=100
t=2625 A1 deposit critical=biofilter(28%) energy=100
t=2945 A0 gather critical=biofilter(26%) energy=81
t=2977 A1 gather critical=biofilter(26%) energy=81
t=3009 A0 gather critical=biofilter(26%) energy=80
t=3041 A1 gather critical=biofilter(26%) energy=80
t=3073 A0 gather critical=biofilter(26%) energy=80
t=3105 A1 gather critical=biofilter(26%) energy=80
t=3137 A0 gather critical=biofilter(26%) energy=79
t=3169 A1 gather critical=biofilter(25%) energy=79
t=3681 A0 noop critical=biofilter(23%) energy=90
t=3713 A1 noop critical=biofilter(23%) energy=90
t=3745 A0 process critical=biofilter(23%) energy=99
t=3777 A1 process critical=biofilter(23%) energy=99
t=3809 A0 deposit critical=biofilter(22%) energy=100
t=3841 A1 deposit critical=biofilter(26%) energy=100
t=3873 A0 process critical=thermal(29%) energy=100
t=3905 A1 process critical=thermal(29%) energy=100
t=3937 A0 deposit critical=thermal(29%) energy=100
t=3969 A1 deposit critical=thermal(28%) energy=100
t=4001 A0 process critical=thermal(28%) energy=100
t=4033 A1 process critical=thermal(28%) energy=100
t=4065 A0 deposit critical=thermal(27%) energy=100
t=4097 A1 deposit critical=thermal(27%) energy=100
t=4129 A0 process critical=thermal(27%) energy=100
t=4161 A1 process critical=thermal(26%) energy=100
t=4193 A0 deposit critical=thermal(26%) energy=100
t=4225 A1 deposit critical=thermal(26%) energy=100
t=4449 A0 gather critical=thermal(24%) energy=88
t=4481 A1 gather critical=thermal(23%) energy=88
t=4513 A0 gather critical=thermal(23%) energy=88
t=4545 A1 gather critical=thermal(23%) energy=88
t=4577 A0 gather critical=thermal(22%) energy=87
t=4609 A1 gather critical=thermal(22%) energy=87
t=4641 A0 gather critical=thermal(22%) energy=86
t=4673 A1 gather critical=thermal(21%) energy=86
t=4993 A0 noop critical=power(16%) energy=92
t=5025 A1 noop critical=power(16%) energy=92
t=5057 A0 process critical=power(15%) energy=100
t=5089 A1 process critical=power(15%) energy=100
t=5121 A0 deposit critical=power(14%) energy=100
t=5153 A1 deposit critical=power(13%) energy=100
t=5185 A0 process critical=power(13%) energy=100
t=5217 A1 process critical=power(12%) energy=100
t=5249 A0 deposit critical=power(12%) energy=100
t=5281 A1 deposit critical=power(11%) energy=100
t=5313 A0 process critical=power(11%) energy=100
t=5345 A1 process critical=power(10%) energy=100
t=5377 A0 deposit critical=power(10%) energy=100
t=5409 A1 deposit critical=power(9%) energy=100
t=5441 A0 process critical=power(9%) energy=100
t=5473 A1 process critical=power(8%) energy=100
t=5505 A0 deposit critical=power(8%) energy=100
t=5537 A1 deposit critical=power(7%) energy=100
t=6081 A0 gather critical=power(0%) energy=65
t=6113 A1 gather critical=power(0%) energy=65
t=6145 A0 gather critical=power(0%) energy=65
t=6177 A1 gather critical=power(0%) energy=65
t=6209 A0 gather critical=power(0%) energy=65
t=6241 A1 gather critical=power(0%) energy=65
t=6273 A0 gather critical=power(0%) energy=64
t=6305 A1 gather critical=power(0%) energy=64
