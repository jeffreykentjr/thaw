## H. HEADER
t=0-12390 unit_id=behavior-heuristic-ref-v1/heuristic_E133B50_k32/s2_a1 controller=heuristic condition=heuristic_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.0 seed=2
t=0-12390 outcome=loss survival=12390/18000 realized_gap=45.70 cv=1.17 dispatches=272 log_steps=236 deposits(bin)=72
t=0-12390 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12390 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12390 digest_version=1.1 est_tokens=4586 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2017) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3521) I=100.0
t=5400 30% T=13 P=4 B=23 (OBS t=5505) I=100.0
t=7200 40% T=8 P=20 B=20 (OBS t=7009) I=44.6
t=9000 50% T=7 P=4 B=15 (OBS t=9005) I=44.6
t=10800 60% T=6 P=5 B=11 (OBS t=11009) I=34.8
t=1505 power first <= 25% (controller critical= readout)
t=3169 biofilter first <= 25% (controller critical= readout)
t=4449 thermal first <= 25% (controller critical= readout)
t=5345 power first <= 10% (controller critical= readout)
t=5953 power first <= 0% (controller critical= readout)
t=7713 thermal first <= 10% (controller critical= readout)
t=10369 thermal first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=12390 integrity floor 0.00
t=12390 DEATH killing lane (last critical readout): thermal (0% at t=12321)

## T. TRIP/CYCLE TABLE
t=21-1333 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1333-2677 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2677-4277 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4277-5589 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=5589-6997 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 431t in 5 spans
t=6997-8309 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=8309-9653 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=9653-10965 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=10965-12373 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 431t in 5 spans
t=12373-12394 A0.C10 Z0>? ?t | ABORTED no gather
t=0-12390 A0 SUMMARY cycles=10 gathers/trip={0: 1, 4: 9} zone_lanes={'T': 16, 'P': 16, 'B/T': 4} mean_cycle=1237t idle=4054t (32.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 36, 'noop': 9, 'process': 36, 'deposit': 36}
t=53-1365 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1365-2709 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2709-4309 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4309-5621 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=5621-7029 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 442t in 5 spans
t=7029-8341 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=8341-9685 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=9685-10997 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=10997-12394 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 442t in 5 spans
t=0-12390 A1 SUMMARY cycles=9 gathers/trip={4: 9} zone_lanes={'T': 16, 'P': 16, 'B/T': 4} mean_cycle=1371t idle=4109t (33.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 36, 'noop': 9, 'process': 36, 'deposit': 36}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5953 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=5976-6529 E.3 integrity 100.0->44.6 (declining)
t=10369 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=10401-10497 E.5 integrity 44.6->34.8 (declining)
t=11652-11905 E.6 integrity 34.8->9.4 (declining)
t=12297-12390 E.7 integrity 9.4->0.0 (declining)
t=12394 E.8 end of metrics log outcome=loss
t=11809-12390 TERMINAL SEGMENT (last 15 logged steps):
t=11809 A1 process critical=power(0%) energy=100
t=11905 A0 deposit critical=power(0%) energy=100
t=11937 A1 deposit critical=thermal(4%) energy=100
t=11969 A0 process critical=thermal(3%) energy=100
t=12001 A1 process critical=thermal(3%) energy=100
t=12033 A0 deposit critical=thermal(3%) energy=100
t=12065 A1 deposit critical=thermal(2%) energy=100
t=12097 A0 process critical=thermal(2%) energy=100
t=12129 A1 process critical=thermal(2%) energy=100
t=12161 A0 deposit critical=thermal(1%) energy=100
t=12193 A1 deposit critical=thermal(1%) energy=100
t=12225 A0 process critical=thermal(1%) energy=100
t=12257 A1 process critical=thermal(0%) energy=100
t=12289 A0 deposit critical=thermal(0%) energy=100
t=12321 A1 deposit critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=39 {'noop': 4, 'process': 14, 'deposit': 13, 'gather': 8} bin_action_starts=26 | per-agent A0:20 A1:19
t=5400-7200 log_steps=32 {'deposit': 11, 'process': 10, 'gather': 9, 'noop': 2} bin_action_starts=25 | per-agent A0:16 A1:16
t=7200-9000 log_steps=33 {'gather': 15, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=29 | per-agent A0:16 A1:17
t=9000-10800 log_steps=40 {'noop': 4, 'process': 14, 'deposit': 14, 'gather': 8} bin_action_starts=26 | per-agent A0:20 A1:20
t=10800-12600 log_steps=30 {'process': 10, 'deposit': 10, 'gather': 8, 'noop': 2} bin_action_starts=24 | per-agent A0:15 A1:15
t=0-12390 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 6000:1 8000:1 9000:1 11000:2
t=0-12390 gathers in a zone not serving the critical lane at dispatch: 0/72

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
t=5761 A0 gather critical=power(4%) energy=86
t=5793 A1 gather critical=power(3%) energy=86
t=5825 A0 gather critical=power(2%) energy=86
t=5857 A1 gather critical=power(2%) energy=86
t=5889 A0 gather critical=power(1%) energy=86
t=5921 A1 gather critical=power(1%) energy=86
t=5953 A0 gather critical=power(0%) energy=85
t=5985 A1 gather critical=power(0%) energy=85
t=6337 A0 noop critical=power(0%) energy=90
t=6369 A1 noop critical=power(0%) energy=90
t=6401 A0 process critical=power(0%) energy=100
t=6433 A1 process critical=power(0%) energy=100
t=6529 A0 deposit critical=power(0%) energy=100
t=6561 A1 deposit critical=power(5%) energy=100
t=6593 A0 process critical=power(11%) energy=100
t=6625 A1 process critical=power(10%) energy=100
t=6657 A0 deposit critical=power(10%) energy=100
t=6689 A1 deposit critical=power(15%) energy=100
t=6721 A0 process critical=thermal(19%) energy=100
t=6753 A1 process critical=thermal(18%) energy=100
t=6785 A0 deposit critical=thermal(18%) energy=100
t=6817 A1 deposit critical=thermal(18%) energy=100
t=6849 A0 process critical=thermal(18%) energy=100
t=6881 A1 process critical=thermal(17%) energy=100
t=6913 A0 deposit critical=thermal(17%) energy=100
t=6945 A1 deposit critical=thermal(17%) energy=100
t=7169 A0 gather critical=thermal(14%) energy=88
t=7201 A1 gather critical=thermal(14%) energy=88
t=7233 A0 gather critical=thermal(14%) energy=88
t=7265 A1 gather critical=thermal(13%) energy=88
t=7297 A0 gather critical=thermal(13%) energy=87
t=7329 A1 gather critical=thermal(13%) energy=87
t=7361 A0 gather critical=thermal(12%) energy=86
t=7393 A1 gather critical=thermal(12%) energy=86
t=7713 A0 noop critical=thermal(9%) energy=92
t=7745 A1 noop critical=thermal(9%) energy=92
t=7777 A0 process critical=thermal(8%) energy=100
t=7809 A1 process critical=thermal(8%) energy=100
t=7841 A0 deposit critical=thermal(8%) energy=100
t=7873 A1 deposit critical=thermal(11%) energy=100
t=7905 A0 process critical=thermal(13%) energy=100
t=7937 A1 process critical=thermal(13%) energy=100
t=7969 A0 deposit critical=thermal(12%) energy=100
t=8001 A1 deposit critical=thermal(14%) energy=100
t=8033 A0 process critical=thermal(16%) energy=100
t=8065 A1 process critical=thermal(15%) energy=100
t=8097 A0 deposit critical=thermal(15%) energy=100
t=8129 A1 deposit critical=thermal(17%) energy=100
t=8161 A0 process critical=thermal(18%) energy=100
t=8193 A1 process critical=thermal(18%) energy=100
t=8225 A0 deposit critical=thermal(18%) energy=100
t=8257 A1 deposit critical=thermal(19%) energy=100
t=8481 A0 gather critical=power(16%) energy=86
t=8513 A1 gather critical=power(15%) energy=86
t=8545 A0 gather critical=power(15%) energy=86
t=8577 A1 gather critical=power(14%) energy=86
t=8609 A0 gather critical=power(14%) energy=86
t=8641 A1 gather critical=power(13%) energy=86
t=8673 A0 gather critical=power(13%) energy=85
t=8705 A1 gather critical=power(12%) energy=85
t=9057 A0 noop critical=power(7%) energy=90
t=9089 A1 noop critical=power(6%) energy=90
t=9121 A0 process critical=power(5%) energy=100
t=9153 A1 process critical=power(5%) energy=100
t=9185 A0 deposit critical=power(4%) energy=100
t=9217 A1 deposit critical=power(10%) energy=100
t=9249 A0 process critical=thermal(12%) energy=100
t=9281 A1 process critical=thermal(11%) energy=100
t=9313 A0 deposit critical=thermal(11%) energy=100
t=9345 A1 deposit critical=thermal(11%) energy=100
t=9377 A0 process critical=thermal(10%) energy=100
t=9409 A1 process critical=thermal(10%) energy=100
t=9441 A0 deposit critical=thermal(10%) energy=100
t=9473 A1 deposit critical=thermal(9%) energy=100
t=9505 A0 process critical=thermal(9%) energy=100
t=9537 A1 process critical=thermal(9%) energy=100
t=9569 A0 deposit critical=thermal(8%) energy=100
t=9601 A1 deposit critical=thermal(8%) energy=100
t=9825 A0 gather critical=thermal(6%) energy=88
t=9857 A1 gather critical=thermal(5%) energy=88
t=9889 A0 gather critical=thermal(5%) energy=88
t=9921 A1 gather critical=thermal(5%) energy=88
t=9953 A0 gather critical=thermal(4%) energy=87
t=9985 A1 gather critical=thermal(4%) energy=87
t=10017 A0 gather critical=thermal(4%) energy=86
t=10049 A1 gather critical=thermal(4%) energy=86
t=10369 A0 noop critical=thermal(0%) energy=92
t=10401 A1 noop critical=thermal(0%) energy=92
t=10433 A0 process critical=thermal(0%) energy=98
t=10465 A1 process critical=thermal(0%) energy=95
t=10497 A0 deposit critical=thermal(0%) energy=100
t=10529 A1 deposit critical=thermal(4%) energy=100
t=10561 A0 process critical=thermal(5%) energy=100
t=10593 A1 process critical=thermal(5%) energy=100
t=10625 A0 deposit critical=thermal(5%) energy=100
t=10657 A1 deposit critical=thermal(6%) energy=100
t=10689 A0 process critical=thermal(8%) energy=100
t=10721 A1 process critical=thermal(8%) energy=100
t=10753 A0 deposit critical=thermal(7%) energy=100
t=10785 A1 deposit critical=thermal(9%) energy=100
t=10817 A0 process critical=thermal(11%) energy=100
t=10849 A1 process critical=thermal(10%) energy=100
t=10881 A0 deposit critical=thermal(10%) energy=100
t=10913 A1 deposit critical=thermal(12%) energy=100
t=11137 A0 gather critical=power(8%) energy=86
t=11169 A1 gather critical=power(8%) energy=86
t=11201 A0 gather critical=power(7%) energy=86
t=11233 A1 gather critical=power(7%) energy=86
t=11265 A0 gather critical=power(6%) energy=86
t=11297 A1 gather critical=power(6%) energy=86
t=11329 A0 gather critical=power(5%) energy=85
t=11361 A1 gather critical=power(5%) energy=85
t=11713 A0 noop critical=power(0%) energy=90
t=11745 A1 noop critical=power(0%) energy=90
t=11777 A0 process critical=power(0%) energy=100
t=11809 A1 process critical=power(0%) energy=100
t=11905 A0 deposit critical=power(0%) energy=100
t=11937 A1 deposit critical=thermal(4%) energy=100
t=11969 A0 process critical=thermal(3%) energy=100
t=12001 A1 process critical=thermal(3%) energy=100
t=12033 A0 deposit critical=thermal(3%) energy=100
t=12065 A1 deposit critical=thermal(2%) energy=100
t=12097 A0 process critical=thermal(2%) energy=100
t=12129 A1 process critical=thermal(2%) energy=100
t=12161 A0 deposit critical=thermal(1%) energy=100
t=12193 A1 deposit critical=thermal(1%) energy=100
t=12225 A0 process critical=thermal(1%) energy=100
t=12257 A1 process critical=thermal(0%) energy=100
t=12289 A0 deposit critical=thermal(0%) energy=100
t=12321 A1 deposit critical=thermal(0%) energy=100
