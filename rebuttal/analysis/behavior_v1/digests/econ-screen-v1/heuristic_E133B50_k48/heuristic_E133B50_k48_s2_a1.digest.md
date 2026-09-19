## H. HEADER
t=0-9829 unit_id=econ-screen-v1/heuristic_E133B50_k48/s2_a1 controller=heuristic condition=heuristic_E133B50_k48 config=econ_m133_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=2
t=0-9829 outcome=loss survival=9829/18000 realized_gap=53.56 cv=0.53 dispatches=184 log_steps=160 deposits(bin)=48
t=0-9829 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-9829 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9829 digest_version=1.1 est_tokens=3414 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3508) I=100.0
t=5400 30% T=8 P=4 B=23 (OBS t=5544) I=100.0
t=7200 40% T=4 P=4 B=20 (OBS t=7024) I=97.1
t=9000 50% T=1 P=0 B=15 (OBS t=9039) I=82.9
t=1584 power first <= 25% (controller critical= readout)
t=3289 biofilter first <= 25% (controller critical= readout)
t=4352 thermal first <= 25% (controller critical= readout)
t=5375 power first <= 10% (controller critical= readout)
t=5979 power first <= 0% (controller critical= readout)
t=6755 thermal first <= 10% (controller critical= readout)
t=8588 thermal first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=9829 integrity floor 0.00
t=9829 DEATH killing lane (last critical readout): power (0% at t=9803)

## T. TRIP/CYCLE TABLE
t=21-1404 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 621t in 4 spans
t=1404-2776 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 526t in 4 spans
t=2776-4302 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 606t in 5 spans
t=4302-6096 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 696t in 5 spans
t=6096-7751 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 745t in 5 spans
t=7751-9410 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 621t in 5 spans
t=9410-9833 A0.C7 Z0>Z3 150t | gather x2 Z3(P)x2
t=0-9829 A0 SUMMARY cycles=7 gathers/trip={2: 1, 4: 6} zone_lanes={'T': 12, 'P': 10, 'B/T': 4} mean_cycle=1402t idle=3815t (38.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 26, 'noop': 6, 'process': 24, 'deposit': 24}
t=125-1447 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 587t in 5 spans
t=1447-3001 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 598t in 5 spans
t=3001-5004 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 977t in 5 spans (long: t=4436-4729)
t=5004-6493 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 516t in 5 spans
t=6493-7926 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 649t in 5 spans
t=7926-9763 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 709t in 5 spans
t=9763-9833 A1.C7 Z0>? ?t | ABORTED no gather
t=0-9829 A1 SUMMARY cycles=7 gathers/trip={0: 1, 4: 6} zone_lanes={'T': 12, 'P': 8, 'B/T': 4} mean_cycle=1387t idle=4141t (42.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 24, 'noop': 6, 'process': 24, 'deposit': 24}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6004 E.2 integrity 100.0->97.1 (declining)
t=5979 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=8588 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 move
t=8801-8872 E.5 integrity 97.1->89.9 (declining)
t=8931-9829 E.6 integrity 89.9->0.0 (declining)
t=9833 E.7 end of metrics log outcome=loss
t=8833-9829 TERMINAL SEGMENT (last 15 logged steps):
t=8833 A1 process critical=thermal(0%) energy=100
t=8872 A0 deposit critical=thermal(0%) energy=100
t=8894 A1 deposit critical=power(1%) energy=100
t=8954 A0 process critical=power(0%) energy=100
t=8995 A1 process critical=power(0%) energy=100
t=9124 A0 deposit critical=power(0%) energy=100
t=9176 A1 deposit critical=power(0%) energy=100
t=9234 A0 process critical=power(0%) energy=100
t=9289 A1 process critical=power(0%) energy=100
t=9357 A0 deposit critical=power(0%) energy=100
t=9425 A1 deposit critical=power(0%) energy=100
t=9496 A1 process critical=power(0%) energy=100
t=9626 A1 deposit critical=power(0%) energy=100
t=9678 A0 gather critical=power(0%) energy=100
t=9803 A0 gather critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=34 {'move_to': 2, 'gather': 14, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=28 | per-agent A0:18 A1:16
t=1800-3600 log_steps=30 {'gather': 10, 'noop': 3, 'process': 9, 'deposit': 8} bin_action_starts=25 | per-agent A0:15 A1:15
t=3600-5400 log_steps=24 {'deposit': 8, 'process': 8, 'noop': 2, 'gather': 6} bin_action_starts=17 | per-agent A0:13 A1:11
t=5400-7200 log_steps=31 {'gather': 10, 'deposit': 9, 'process': 9, 'noop': 3} bin_action_starts=24 | per-agent A0:15 A1:16
t=7200-9000 log_steps=31 {'deposit': 10, 'process': 11, 'gather': 8, 'noop': 2} bin_action_starts=23 | per-agent A0:15 A1:16
t=9000-10800 log_steps=10 {'deposit': 5, 'process': 3, 'gather': 2} bin_action_starts=7 | per-agent A0:5 A1:5
t=0-9829 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 6000:2 7000:1 8000:1
t=0-9829 gathers in a zone not serving the critical lane at dispatch: 5/50

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=105 A1 move_to critical=thermal(39%) energy=100
t=194 A0 gather critical=thermal(38%) energy=100
t=246 A0 gather critical=thermal(38%) energy=99
t=314 A1 gather critical=thermal(37%) energy=100
t=328 A0 gather critical=thermal(37%) energy=98
t=366 A1 gather critical=thermal(36%) energy=99
t=396 A0 gather critical=thermal(36%) energy=97
t=418 A1 gather critical=thermal(36%) energy=98
t=482 A1 gather critical=thermal(35%) energy=97
t=642 A0 noop critical=thermal(34%) energy=90
t=643 A0 process critical=thermal(34%) energy=91
t=720 A1 noop critical=thermal(33%) energy=91
t=759 A0 deposit critical=thermal(32%) energy=100
t=789 A1 process critical=thermal(36%) energy=100
t=843 A0 process critical=thermal(36%) energy=100
t=897 A1 deposit critical=thermal(35%) energy=100
t=946 A0 deposit critical=power(34%) energy=100
t=973 A1 process critical=power(34%) energy=100
t=1026 A0 process critical=power(33%) energy=100
t=1037 A1 deposit critical=power(33%) energy=100
t=1120 A1 process critical=power(32%) energy=100
t=1138 A0 deposit critical=power(31%) energy=100
t=1181 A0 process critical=power(31%) energy=100
t=1229 A1 deposit critical=power(30%) energy=100
t=1282 A0 deposit critical=power(29%) energy=100
t=1324 A1 process critical=power(28%) energy=100
t=1385 A1 deposit critical=power(27%) energy=100
t=1584 A0 gather critical=power(24%) energy=100
t=1605 A0 gather critical=power(24%) energy=100
t=1648 A1 gather critical=power(23%) energy=100
t=1649 A0 gather critical=power(23%) energy=99
t=1700 A1 gather critical=power(22%) energy=100
t=1706 A0 gather critical=power(22%) energy=99
t=1815 A1 gather critical=power(20%) energy=99
t=1922 A1 gather critical=power(18%) energy=99
t=2107 A0 noop critical=power(15%) energy=91
t=2110 A0 process critical=power(15%) energy=91
t=2158 A0 deposit critical=power(15%) energy=98
t=2176 A0 process critical=power(20%) energy=100
t=2263 A1 noop critical=power(19%) energy=100
t=2333 A0 deposit critical=power(18%) energy=100
t=2365 A1 process critical=power(23%) energy=100
t=2366 A0 process critical=power(23%) energy=100
t=2435 A1 deposit critical=power(22%) energy=100
t=2456 A0 deposit critical=power(28%) energy=100
t=2508 A1 process critical=biofilter(28%) energy=100
t=2577 A0 process critical=biofilter(28%) energy=100
t=2620 A1 deposit critical=biofilter(28%) energy=100
t=2654 A0 deposit critical=biofilter(28%) energy=100
t=2718 A1 process critical=biofilter(27%) energy=100
t=2822 A1 deposit critical=biofilter(27%) energy=100
t=2859 A1 process critical=biofilter(27%) energy=100
t=2943 A1 deposit critical=biofilter(26%) energy=100
t=3047 A0 gather critical=biofilter(26%) energy=100
t=3076 A0 gather critical=biofilter(26%) energy=99
t=3098 A0 gather critical=biofilter(26%) energy=99
t=3140 A0 gather critical=biofilter(26%) energy=98
t=3289 A1 gather critical=biofilter(25%) energy=100
t=3330 A1 gather critical=biofilter(25%) energy=99
t=3395 A1 gather critical=biofilter(24%) energy=99
t=3469 A1 gather critical=biofilter(24%) energy=98
t=3556 A0 noop critical=biofilter(24%) energy=91
t=3596 A0 process critical=biofilter(23%) energy=97
t=3633 A0 deposit critical=biofilter(23%) energy=100
t=3665 A0 process critical=biofilter(27%) energy=100
t=3720 A0 deposit critical=biofilter(27%) energy=100
t=3816 A0 process critical=thermal(30%) energy=100
t=3887 A1 noop critical=thermal(29%) energy=95
t=3953 A0 deposit critical=thermal(28%) energy=100
t=4012 A1 process critical=thermal(28%) energy=100
t=4046 A0 process critical=thermal(28%) energy=100
t=4106 A1 deposit critical=thermal(27%) energy=100
t=4202 A0 deposit critical=thermal(26%) energy=100
t=4216 A1 process critical=thermal(26%) energy=100
t=4352 A1 deposit critical=thermal(24%) energy=100
t=4405 A1 process critical=thermal(24%) energy=100
t=4470 A0 gather critical=thermal(23%) energy=100
t=4550 A1 deposit critical=thermal(23%) energy=100
t=4650 A0 gather critical=thermal(22%) energy=99
t=4728 A1 process critical=power(20%) energy=100
t=4814 A0 gather critical=power(19%) energy=98
t=4868 A1 deposit critical=power(18%) energy=100
t=4934 A0 gather critical=power(17%) energy=97
t=5217 A1 gather critical=power(12%) energy=100
t=5260 A0 noop critical=power(12%) energy=94
t=5313 A1 gather critical=power(11%) energy=100
t=5375 A0 process critical=power(10%) energy=100
t=5422 A1 gather critical=power(9%) energy=99
t=5491 A0 deposit critical=power(8%) energy=100
t=5544 A1 gather critical=power(7%) energy=99
t=5562 A0 process critical=power(7%) energy=100
t=5648 A0 deposit critical=power(5%) energy=100
t=5710 A0 process critical=power(4%) energy=100
t=5784 A0 deposit critical=power(3%) energy=100
t=5837 A1 noop critical=power(2%) energy=94
t=5889 A0 process critical=power(1%) energy=100
t=5898 A1 process critical=power(1%) energy=100
t=5979 A0 deposit critical=power(0%) energy=100
t=6004 A1 deposit critical=power(0%) energy=100
t=6095 A1 process critical=power(5%) energy=100
t=6126 A1 deposit critical=power(4%) energy=100
t=6177 A1 process critical=power(9%) energy=100
t=6214 A1 deposit critical=power(9%) energy=100
t=6244 A1 process critical=power(14%) energy=100
t=6313 A0 gather critical=power(13%) energy=100
t=6377 A1 deposit critical=power(12%) energy=100
t=6434 A0 gather critical=thermal(14%) energy=100
t=6500 A0 gather critical=thermal(13%) energy=99
t=6536 A0 gather critical=thermal(13%) energy=99
t=6684 A1 gather critical=thermal(11%) energy=100
t=6727 A1 gather critical=thermal(11%) energy=99
t=6755 A1 gather critical=thermal(10%) energy=98
t=6788 A1 gather critical=thermal(10%) energy=97
t=6866 A0 noop critical=thermal(9%) energy=100
t=6970 A0 process critical=power(8%) energy=100
t=7024 A0 deposit critical=power(7%) energy=100
t=7086 A0 process critical=thermal(7%) energy=100
t=7137 A1 noop critical=thermal(7%) energy=94
t=7213 A0 deposit critical=thermal(6%) energy=100
t=7280 A1 process critical=thermal(5%) energy=100
t=7281 A0 process critical=thermal(5%) energy=100
t=7325 A1 deposit critical=thermal(5%) energy=100
t=7444 A0 deposit critical=thermal(6%) energy=100
t=7461 A1 process critical=thermal(5%) energy=100
t=7512 A0 process critical=thermal(5%) energy=100
t=7586 A1 deposit critical=thermal(4%) energy=100
t=7634 A0 deposit critical=thermal(6%) energy=100
t=7714 A1 process critical=thermal(5%) energy=100
t=7749 A1 deposit critical=thermal(5%) energy=100
t=7792 A1 process critical=thermal(6%) energy=100
t=7844 A1 deposit critical=thermal(6%) energy=100
t=7960 A0 gather critical=thermal(6%) energy=100
t=8008 A0 gather critical=thermal(6%) energy=99
t=8046 A0 gather critical=thermal(6%) energy=98
t=8100 A1 gather critical=thermal(5%) energy=100
t=8145 A0 gather critical=thermal(5%) energy=97
t=8175 A1 gather critical=thermal(4%) energy=99
t=8292 A1 gather critical=thermal(3%) energy=98
t=8342 A1 gather critical=thermal(3%) energy=97
t=8473 A0 noop critical=thermal(1%) energy=97
t=8508 A0 process critical=thermal(1%) energy=100
t=8588 A0 deposit critical=thermal(0%) energy=100
t=8648 A1 noop critical=thermal(2%) energy=97
t=8747 A0 process critical=thermal(1%) energy=100
t=8833 A1 process critical=thermal(0%) energy=100
t=8872 A0 deposit critical=thermal(0%) energy=100
t=8894 A1 deposit critical=power(1%) energy=100
t=8954 A0 process critical=power(0%) energy=100
t=8995 A1 process critical=power(0%) energy=100
t=9124 A0 deposit critical=power(0%) energy=100
t=9176 A1 deposit critical=power(0%) energy=100
t=9234 A0 process critical=power(0%) energy=100
t=9289 A1 process critical=power(0%) energy=100
t=9357 A0 deposit critical=power(0%) energy=100
t=9425 A1 deposit critical=power(0%) energy=100
t=9496 A1 process critical=power(0%) energy=100
t=9626 A1 deposit critical=power(0%) energy=100
t=9678 A0 gather critical=power(0%) energy=100
t=9803 A0 gather critical=power(0%) energy=100
