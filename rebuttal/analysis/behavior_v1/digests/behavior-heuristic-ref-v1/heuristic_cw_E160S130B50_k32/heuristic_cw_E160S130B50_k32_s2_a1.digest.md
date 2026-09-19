## H. HEADER
t=0-6756 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E160S130B50_k32/s2_a1 controller=heuristic_cw condition=heuristic_cw_E160S130B50_k32 config=econ_m160_s130_b50_1x arm=k32 K=32 jitter_cv=0.0 seed=2
t=0-6756 outcome=loss survival=6756/18000 realized_gap=50.39 cv=1.45 dispatches=135 log_steps=117 deposits(bin)=32
t=0-6756 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-6756 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6756 digest_version=1.1 est_tokens=2689 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=5 B=14 (OBS t=2017) I=100.0
t=3600 20% T=15 P=14 B=10 (OBS t=3521) I=100.0
t=5400 30% T=3 P=12 B=21 (OBS t=5505) I=76.2
t=1249 power first <= 25% (controller critical= readout)
t=2081 power first <= 10% (controller critical= readout)
t=2945 biofilter first <= 25% (controller critical= readout)
t=5025 power first <= 0% (controller critical= readout)
t=5313 thermal first <= 25% (controller critical= readout)
t=5313 thermal first <= 10% (controller critical= readout)
t=5985 thermal first <= 0% (controller critical= readout)
t=4980 integrity first < 100 (99.90)
t=6756 integrity floor 0.00
t=6756 DEATH killing lane (last critical readout): thermal (0% at t=6753)

## T. TRIP/CYCLE TABLE
t=21-1333 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1333-2677 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2677-4277 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4277-5653 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 399t in 5 spans
t=5653-6758 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1 | idle 32t in 1 spans
t=0-6756 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1347t idle=1799t (26.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 5, 'process': 17, 'deposit': 16}
t=53-1365 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1365-2709 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2709-4309 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4309-5717 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 442t in 5 spans
t=5717-6758 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t
t=0-6756 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1341t idle=1843t (27.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 5, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=4980-5217 E.2 integrity 100.0->76.2 (declining)
t=5025 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=5985 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 noop, A1 Z2 noop
t=6000-6756 E.5 integrity 76.2->0.0 (declining)
t=6758 E.6 end of metrics log outcome=loss
t=5537-6756 TERMINAL SEGMENT (last 15 logged steps):
t=5537 A1 deposit critical=thermal(6%) energy=100
t=5569 A0 deposit critical=thermal(5%) energy=100
t=5601 A1 process critical=thermal(5%) energy=100
t=5665 A1 deposit critical=thermal(4%) energy=100
t=5825 A0 gather critical=thermal(2%) energy=88
t=5857 A0 gather critical=thermal(2%) energy=88
t=5889 A1 gather critical=thermal(1%) energy=88
t=5921 A0 gather critical=thermal(1%) energy=87
t=5953 A1 gather critical=thermal(1%) energy=88
t=5985 A0 gather critical=thermal(0%) energy=86
t=6017 A1 gather critical=thermal(0%) energy=87
t=6081 A1 gather critical=thermal(0%) energy=86
t=6689 A0 noop critical=thermal(0%) energy=91
t=6721 A0 process critical=thermal(0%) energy=92
t=6753 A1 noop critical=thermal(0%) energy=91

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=36 {'noop': 4, 'process': 13, 'deposit': 11, 'gather': 8} bin_action_starts=25 | per-agent A0:19 A1:17
t=5400-7200 log_steps=19 {'deposit': 5, 'process': 4, 'gather': 8, 'noop': 2} bin_action_starts=16 | per-agent A0:9 A1:10
t=0-6756 critical-lane priority flips per 1000 ticks: 0:1 2000:3 3000:1 5000:1
t=0-6756 gathers in a zone not serving the critical lane at dispatch: 0/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=33 A1 move_to critical=thermal(40%) energy=100
t=193 A0 gather critical=thermal(38%) energy=88
t=225 A1 gather critical=thermal(37%) energy=88
t=257 A0 gather critical=thermal(37%) energy=88
t=289 A1 gather critical=thermal(37%) energy=88
t=321 A0 gather critical=thermal(36%) energy=87
t=353 A1 gather critical=thermal(36%) energy=87
t=385 A0 gather critical=thermal(35%) energy=86
t=417 A1 gather critical=thermal(35%) energy=86
t=737 A0 noop critical=thermal(31%) energy=92
t=769 A1 noop critical=thermal(31%) energy=92
t=801 A0 process critical=thermal(30%) energy=100
t=833 A1 process critical=thermal(30%) energy=100
t=865 A0 deposit critical=thermal(30%) energy=100
t=897 A1 deposit critical=power(32%) energy=100
t=929 A0 process critical=power(32%) energy=100
t=961 A1 process critical=power(31%) energy=100
t=993 A0 deposit critical=power(30%) energy=100
t=1025 A1 deposit critical=power(30%) energy=100
t=1057 A0 process critical=power(29%) energy=100
t=1089 A1 process critical=power(29%) energy=100
t=1121 A0 deposit critical=power(28%) energy=100
t=1153 A1 deposit critical=power(27%) energy=100
t=1185 A0 process critical=power(27%) energy=100
t=1217 A1 process critical=power(26%) energy=100
t=1249 A0 deposit critical=power(25%) energy=100
t=1281 A1 deposit critical=power(25%) energy=100
t=1505 A0 gather critical=power(20%) energy=86
t=1537 A1 gather critical=power(20%) energy=86
t=1569 A0 gather critical=power(19%) energy=86
t=1601 A1 gather critical=power(18%) energy=86
t=1633 A0 gather critical=power(18%) energy=86
t=1665 A1 gather critical=power(17%) energy=86
t=1697 A0 gather critical=power(17%) energy=85
t=1729 A1 gather critical=power(16%) energy=85
t=2081 A0 noop critical=power(9%) energy=90
t=2113 A1 noop critical=power(8%) energy=90
t=2145 A0 process critical=power(8%) energy=100
t=2177 A1 process critical=power(7%) energy=100
t=2209 A0 deposit critical=power(7%) energy=100
t=2241 A1 deposit critical=power(12%) energy=100
t=2273 A0 process critical=power(17%) energy=100
t=2305 A1 process critical=power(17%) energy=100
t=2337 A0 deposit critical=power(16%) energy=100
t=2369 A1 deposit critical=power(21%) energy=100
t=2401 A0 process critical=biofilter(27%) energy=100
t=2433 A1 process critical=power(26%) energy=100
t=2465 A0 deposit critical=power(25%) energy=100
t=2497 A1 deposit critical=biofilter(26%) energy=100
t=2529 A0 process critical=biofilter(26%) energy=100
t=2561 A1 process critical=biofilter(26%) energy=100
t=2593 A0 deposit critical=biofilter(26%) energy=100
t=2625 A1 deposit critical=biofilter(26%) energy=100
t=2945 A0 gather critical=biofilter(24%) energy=81
t=2977 A1 gather critical=biofilter(24%) energy=81
t=3009 A0 gather critical=biofilter(23%) energy=80
t=3041 A1 gather critical=biofilter(23%) energy=80
t=3073 A0 gather critical=biofilter(23%) energy=80
t=3105 A1 gather critical=biofilter(23%) energy=80
t=3137 A0 gather critical=biofilter(23%) energy=79
t=3169 A1 gather critical=biofilter(23%) energy=79
t=3681 A0 noop critical=biofilter(20%) energy=90
t=3713 A1 noop critical=biofilter(20%) energy=90
t=3745 A0 process critical=biofilter(19%) energy=99
t=3777 A1 process critical=biofilter(19%) energy=99
t=3809 A0 deposit critical=biofilter(19%) energy=100
t=3841 A1 deposit critical=power(22%) energy=100
t=3873 A0 process critical=power(22%) energy=100
t=3905 A1 process critical=power(21%) energy=100
t=3937 A0 deposit critical=power(21%) energy=100
t=3969 A1 deposit critical=power(20%) energy=100
t=4001 A0 process critical=power(19%) energy=100
t=4033 A1 process critical=power(19%) energy=100
t=4065 A0 deposit critical=power(18%) energy=100
t=4097 A1 deposit critical=power(17%) energy=100
t=4129 A0 process critical=power(17%) energy=100
t=4161 A1 process critical=power(16%) energy=100
t=4193 A0 deposit critical=power(15%) energy=100
t=4225 A1 deposit critical=power(15%) energy=100
t=4449 A0 gather critical=power(10%) energy=86
t=4481 A1 gather critical=power(10%) energy=86
t=4513 A0 gather critical=power(9%) energy=86
t=4545 A1 gather critical=power(9%) energy=86
t=4577 A0 gather critical=power(8%) energy=86
t=4609 A1 gather critical=power(7%) energy=86
t=4641 A0 gather critical=power(7%) energy=85
t=4673 A1 gather critical=power(6%) energy=85
t=5025 A0 noop critical=power(0%) energy=90
t=5057 A1 noop critical=power(0%) energy=90
t=5089 A0 process critical=power(0%) energy=100
t=5121 A1 process critical=power(0%) energy=100
t=5217 A0 deposit critical=power(0%) energy=100
t=5249 A0 process critical=power(5%) energy=100
t=5281 A1 deposit critical=power(5%) energy=100
t=5313 A0 deposit critical=thermal(8%) energy=100
t=5345 A1 process critical=thermal(8%) energy=100
t=5377 A0 process critical=thermal(7%) energy=100
t=5409 A1 deposit critical=thermal(7%) energy=100
t=5441 A0 deposit critical=thermal(7%) energy=100
t=5473 A1 process critical=thermal(6%) energy=100
t=5505 A0 process critical=thermal(6%) energy=100
t=5537 A1 deposit critical=thermal(6%) energy=100
t=5569 A0 deposit critical=thermal(5%) energy=100
t=5601 A1 process critical=thermal(5%) energy=100
t=5665 A1 deposit critical=thermal(4%) energy=100
t=5825 A0 gather critical=thermal(2%) energy=88
t=5857 A0 gather critical=thermal(2%) energy=88
t=5889 A1 gather critical=thermal(1%) energy=88
t=5921 A0 gather critical=thermal(1%) energy=87
t=5953 A1 gather critical=thermal(1%) energy=88
t=5985 A0 gather critical=thermal(0%) energy=86
t=6017 A1 gather critical=thermal(0%) energy=87
t=6081 A1 gather critical=thermal(0%) energy=86
t=6689 A0 noop critical=thermal(0%) energy=91
t=6721 A0 process critical=thermal(0%) energy=92
t=6753 A1 noop critical=thermal(0%) energy=91
