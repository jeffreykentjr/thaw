## H. HEADER
t=0-16854 unit_id=econ-screen-v1/heuristic_E133B50_k24/s5_a1 controller=heuristic condition=heuristic_E133B50_k24 config=econ_m133_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=5
t=0-16854 outcome=loss survival=16854/18000 realized_gap=35.84 cv=1.04 dispatches=471 log_steps=407 deposits(bin)=121
t=0-16854 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-16854 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16854 digest_version=1.1 est_tokens=7171 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=20 B=15 (OBS t=2019) I=100.0
t=3600 20% T=16 P=20 B=26 (OBS t=3501) I=100.0
t=5400 30% T=15 P=22 B=23 (OBS t=5511) I=100.0
t=7200 40% T=15 P=16 B=20 (OBS t=7003) I=100.0
t=9000 50% T=14 P=16 B=15 (OBS t=9023) I=100.0
t=10800 60% T=13 P=10 B=11 (OBS t=11029) I=100.0
t=12600 70% T=8 P=6 B=7 (OBS t=12522) I=100.0
t=14400 80% T=9 P=4 B=5 (OBS t=14513) I=70.4
t=16200 90% T=14 P=3 B=5 (OBS t=16025) I=13.2
t=1679 power first <= 25% (controller critical= readout)
t=3156 biofilter first <= 25% (controller critical= readout)
t=6051 thermal first <= 25% (controller critical= readout)
t=12665 power first <= 10% (controller critical= readout)
t=13302 power first <= 0% (controller critical= readout)
t=14544 biofilter first <= 10% (controller critical= readout)
t=13294 integrity first < 100 (99.90)
t=16854 integrity floor 0.00
t=16854 DEATH killing lane (last critical readout): power (0% at t=16848)

## T. TRIP/CYCLE TABLE
t=21-1051 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 362t in 5 spans
t=1051-2254 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 435t in 5 spans
t=2254-3497 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 305t in 5 spans
t=3497-4491 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 381t in 5 spans
t=4491-5565 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 309t in 4 spans
t=5565-6514 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 300t in 4 spans
t=6514-7429 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 229t in 4 spans
t=7429-8480 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 322t in 5 spans
t=8480-9510 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 327t in 4 spans
t=9510-10480 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 157t in 4 spans
t=10480-11530 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 361t in 5 spans
t=11530-12870 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 374t in 5 spans
t=12870-13870 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 218t in 4 spans
t=13870-14680 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 87t in 3 spans
t=14680-16183 A0.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 230t in 4 spans
t=16183-16860 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1
t=0-16854 A0 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'T': 20, 'P': 32, 'B/T': 12} mean_cycle=1052t idle=4397t (26.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 64, 'noop': 16, 'process': 61, 'deposit': 60}
t=31-1081 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 372t in 5 spans
t=1081-2257 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 401t in 5 spans
t=2257-3553 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 341t in 5 spans
t=3553-4528 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 327t in 5 spans
t=4528-5587 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 292t in 4 spans
t=5587-6166 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 119t in 1 spans
t=6166-7115 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 180t in 4 spans
t=7115-8121 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 246t in 5 spans
t=8121-9134 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 309t in 5 spans
t=9134-10171 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 300t in 5 spans
t=10171-11135 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 252t in 5 spans
t=11135-12148 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 232t in 4 spans
t=12148-13102 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 220t in 4 spans
t=13102-14016 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 136t in 2 spans
t=14016-15236 A1.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 302t in 5 spans
t=15236-16264 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 196t in 4 spans
t=16264-16860 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-16854 A1 SUMMARY cycles=17 gathers/trip={1: 1, 4: 16} zone_lanes={'T': 25, 'P': 32, 'B/T': 8} mean_cycle=990t idle=4225t (25.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 65, 'noop': 17, 'process': 61, 'deposit': 61}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=13294-13589 E.2 integrity 100.0->70.4 (declining)
t=13302 E.3 power at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z3 move
t=15419-15990 E.4 integrity 70.4->13.2 (declining)
t=16722-16854 E.5 integrity 13.2->0.0 (declining)
t=16860 E.6 end of metrics log outcome=loss
t=16136-16854 TERMINAL SEGMENT (last 15 logged steps):
t=16136 A0 deposit critical=power(6%) energy=100
t=16164 A1 deposit critical=power(5%) energy=100
t=16208 A1 process critical=power(6%) energy=100
t=16243 A1 deposit critical=power(6%) energy=100
t=16359 A0 gather critical=power(6%) energy=100
t=16393 A0 gather critical=power(5%) energy=100
t=16422 A0 gather critical=power(5%) energy=99
t=16456 A1 gather critical=power(4%) energy=100
t=16486 A0 gather critical=power(4%) energy=99
t=16492 A1 gather critical=power(4%) energy=100
t=16528 A1 gather critical=power(3%) energy=99
t=16575 A1 gather critical=power(2%) energy=99
t=16733 A0 noop critical=power(0%) energy=90
t=16748 A0 process critical=power(0%) energy=93
t=16848 A1 noop critical=power(0%) energy=94

## C. CONTROLLER TURN USE
t=0-1800 log_steps=40 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 10, 'deposit': 8} bin_action_starts=34 | per-agent A0:20 A1:20
t=1800-3600 log_steps=40 {'deposit': 16, 'process': 14, 'gather': 8, 'noop': 2} bin_action_starts=28 | per-agent A0:20 A1:20
t=3600-5400 log_steps=45 {'gather': 16, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=35 | per-agent A0:23 A1:22
t=5400-7200 log_steps=46 {'deposit': 15, 'process': 14, 'gather': 13, 'noop': 4} bin_action_starts=36 | per-agent A0:25 A1:21
t=7200-9000 log_steps=46 {'process': 14, 'deposit': 13, 'gather': 16, 'noop': 3} bin_action_starts=37 | per-agent A0:21 A1:25
t=9000-10800 log_steps=46 {'noop': 4, 'deposit': 13, 'process': 13, 'gather': 16} bin_action_starts=37 | per-agent A0:26 A1:20
t=10800-12600 log_steps=41 {'deposit': 13, 'process': 13, 'noop': 3, 'gather': 12} bin_action_starts=31 | per-agent A0:17 A1:24
t=12600-14400 log_steps=48 {'deposit': 15, 'process': 14, 'noop': 3, 'gather': 16} bin_action_starts=37 | per-agent A0:22 A1:26
t=14400-16200 log_steps=42 {'noop': 4, 'process': 15, 'deposit': 15, 'gather': 8} bin_action_starts=29 | per-agent A0:22 A1:20
t=16200-18000 log_steps=13 {'process': 2, 'deposit': 1, 'gather': 8, 'noop': 2} bin_action_starts=13 | per-agent A0:6 A1:7
t=0-16854 critical-lane priority flips per 1000 ticks: 0:4 1000:1 3000:1 4000:1 5000:1 7000:2 9000:1 11000:6 12000:1 13000:1 14000:2 15000:1
t=0-16854 gathers in a zone not serving the critical lane at dispatch: 19/129

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=11 A1 move_to critical=thermal(40%) energy=100
t=180 A0 gather critical=thermal(38%) energy=100
t=198 A1 gather critical=thermal(38%) energy=100
t=227 A0 gather critical=thermal(38%) energy=99
t=248 A1 gather critical=thermal(38%) energy=99
t=263 A0 gather critical=thermal(37%) energy=98
t=289 A1 gather critical=thermal(37%) energy=98
t=298 A0 gather critical=thermal(37%) energy=97
t=318 A1 gather critical=thermal(37%) energy=97
t=549 A0 noop critical=thermal(35%) energy=91
t=569 A1 noop critical=thermal(34%) energy=90
t=617 A0 process critical=thermal(34%) energy=100
t=641 A1 process critical=thermal(34%) energy=100
t=667 A0 deposit critical=thermal(33%) energy=100
t=699 A0 process critical=biofilter(37%) energy=100
t=747 A1 deposit critical=thermal(37%) energy=100
t=768 A0 deposit critical=biofilter(36%) energy=100
t=785 A1 process critical=biofilter(36%) energy=100
t=839 A0 process critical=biofilter(36%) energy=100
t=845 A1 deposit critical=biofilter(36%) energy=100
t=865 A1 process critical=power(36%) energy=100
t=897 A0 deposit critical=power(35%) energy=100
t=948 A1 deposit critical=power(34%) energy=100
t=961 A0 process critical=power(34%) energy=100
t=962 A1 process critical=power(34%) energy=100
t=994 A0 deposit critical=power(34%) energy=100
t=1012 A1 deposit critical=power(33%) energy=100
t=1239 A0 gather critical=power(30%) energy=100
t=1258 A1 gather critical=power(29%) energy=100
t=1291 A0 gather critical=power(29%) energy=100
t=1321 A1 gather critical=power(28%) energy=100
t=1333 A0 gather critical=power(28%) energy=99
t=1351 A1 gather critical=power(28%) energy=99
t=1388 A0 gather critical=power(27%) energy=99
t=1411 A1 gather critical=power(27%) energy=99
t=1679 A0 noop critical=power(22%) energy=93
t=1716 A1 noop critical=power(22%) energy=95
t=1767 A0 process critical=power(21%) energy=100
t=1798 A1 process critical=power(21%) energy=100
t=1841 A0 deposit critical=power(20%) energy=100
t=1891 A1 deposit critical=power(25%) energy=100
t=1903 A0 process critical=power(31%) energy=100
t=1921 A1 process critical=power(30%) energy=100
t=1954 A0 deposit critical=power(30%) energy=100
t=1958 A1 deposit critical=biofilter(31%) energy=100
t=1979 A0 process critical=biofilter(31%) energy=100
t=2019 A1 process critical=biofilter(31%) energy=100
t=2056 A0 deposit critical=biofilter(31%) energy=100
t=2087 A1 deposit critical=biofilter(30%) energy=100
t=2088 A0 process critical=biofilter(30%) energy=100
t=2140 A1 process critical=biofilter(30%) energy=100
t=2171 A0 deposit critical=biofilter(30%) energy=100
t=2204 A1 deposit critical=biofilter(30%) energy=100
t=2507 A0 gather critical=biofilter(28%) energy=100
t=2546 A1 gather critical=biofilter(28%) energy=100
t=2569 A0 gather critical=biofilter(28%) energy=99
t=2586 A1 gather critical=biofilter(28%) energy=99
t=2615 A0 gather critical=biofilter(28%) energy=99
t=2620 A1 gather critical=biofilter(28%) energy=99
t=2632 A0 gather critical=biofilter(28%) energy=98
t=2644 A1 gather critical=biofilter(28%) energy=98
t=3052 A0 noop critical=biofilter(26%) energy=95
t=3072 A1 noop critical=biofilter(26%) energy=91
t=3109 A0 process critical=biofilter(26%) energy=100
t=3156 A1 process critical=biofilter(25%) energy=100
t=3180 A0 deposit critical=biofilter(25%) energy=100
t=3217 A0 process critical=biofilter(29%) energy=100
t=3239 A1 deposit critical=biofilter(29%) energy=100
t=3244 A1 process critical=biofilter(33%) energy=100
t=3269 A0 deposit critical=biofilter(33%) energy=100
t=3283 A0 process critical=thermal(35%) energy=100
t=3308 A1 deposit critical=thermal(35%) energy=100
t=3326 A1 process critical=thermal(35%) energy=100
t=3354 A0 deposit critical=thermal(34%) energy=100
t=3355 A0 process critical=thermal(34%) energy=100
t=3404 A1 deposit critical=thermal(34%) energy=100
t=3444 A0 deposit critical=thermal(34%) energy=100
t=3464 A1 process critical=thermal(33%) energy=100
t=3501 A1 deposit critical=thermal(33%) energy=100
t=3642 A0 gather critical=thermal(32%) energy=100
t=3669 A0 gather critical=thermal(31%) energy=99
t=3689 A0 gather critical=thermal(31%) energy=98
t=3696 A1 gather critical=thermal(31%) energy=100
t=3708 A0 gather critical=thermal(31%) energy=97
t=3746 A1 gather critical=thermal(31%) energy=99
t=3805 A1 gather critical=thermal(30%) energy=98
t=3831 A1 gather critical=thermal(30%) energy=97
t=3970 A0 noop critical=thermal(28%) energy=91
t=3995 A0 process critical=thermal(28%) energy=95
t=4061 A1 noop critical=thermal(27%) energy=92
t=4063 A0 deposit critical=thermal(27%) energy=100
t=4092 A1 process critical=power(31%) energy=97
t=4103 A0 process critical=power(31%) energy=100
t=4124 A1 deposit critical=power(30%) energy=100
t=4162 A1 process critical=power(30%) energy=100
t=4184 A0 deposit critical=power(29%) energy=100
t=4186 A0 process critical=power(29%) energy=100
t=4196 A1 deposit critical=power(29%) energy=100
t=4239 A1 process critical=power(28%) energy=100
t=4276 A0 deposit critical=power(28%) energy=100
t=4287 A1 deposit critical=power(28%) energy=100
t=4341 A0 process critical=power(27%) energy=100
t=4361 A1 process critical=power(26%) energy=100
t=4392 A0 deposit critical=power(26%) energy=100
t=4427 A1 deposit critical=power(25%) energy=100
t=4665 A0 gather critical=power(21%) energy=100
t=4685 A0 gather critical=power(21%) energy=100
t=4725 A1 gather critical=power(21%) energy=100
t=4750 A0 gather critical=power(20%) energy=99
t=4758 A1 gather critical=power(20%) energy=100
t=4788 A0 gather critical=power(19%) energy=99
t=4816 A1 gather critical=power(19%) energy=99
t=4880 A1 gather critical=power(18%) energy=99
t=5103 A0 noop critical=power(14%) energy=93
t=5116 A0 process critical=power(14%) energy=95
t=5143 A1 noop critical=power(14%) energy=93
t=5155 A1 process critical=power(13%) energy=94
t=5169 A0 deposit critical=power(13%) energy=100
t=5195 A0 process critical=power(19%) energy=100
t=5245 A1 deposit critical=power(18%) energy=100
t=5281 A0 deposit critical=power(23%) energy=100
t=5305 A1 process critical=power(29%) energy=100
t=5327 A0 process critical=power(29%) energy=100
t=5363 A1 deposit critical=power(28%) energy=100
t=5404 A0 deposit critical=thermal(32%) energy=100
t=5443 A1 process critical=thermal(32%) energy=100
t=5465 A0 process critical=thermal(31%) energy=100
t=5491 A1 deposit critical=thermal(31%) energy=100
t=5511 A1 process critical=thermal(31%) energy=100
t=5531 A0 deposit critical=thermal(31%) energy=100
t=5566 A1 deposit critical=thermal(30%) energy=100
t=5716 A0 gather critical=thermal(29%) energy=100
t=5731 A1 gather critical=thermal(29%) energy=100
t=5785 A0 gather critical=thermal(28%) energy=99
t=5816 A0 gather critical=thermal(28%) energy=98
t=5833 A0 gather critical=thermal(28%) energy=97
t=5990 A1 noop critical=thermal(26%) energy=92
t=5997 A1 process critical=thermal(26%) energy=93
t=6051 A0 noop critical=thermal(25%) energy=90
t=6076 A1 deposit critical=thermal(25%) energy=100
t=6110 A0 process critical=thermal(27%) energy=99
t=6168 A0 deposit critical=thermal(26%) energy=100
t=6218 A0 process critical=thermal(28%) energy=100
t=6252 A0 deposit critical=thermal(27%) energy=100
t=6271 A0 process critical=thermal(29%) energy=100
t=6309 A1 gather critical=thermal(29%) energy=100
t=6331 A0 deposit critical=thermal(29%) energy=100
t=6346 A1 gather critical=thermal(31%) energy=99
t=6375 A0 process critical=thermal(30%) energy=100
t=6413 A1 gather critical=thermal(30%) energy=98
t=6436 A0 deposit critical=thermal(30%) energy=100
t=6457 A1 gather critical=thermal(31%) energy=97
t=6677 A0 gather critical=thermal(29%) energy=100
t=6702 A0 gather critical=thermal(29%) energy=99
t=6722 A0 gather critical=thermal(29%) energy=98
t=6774 A1 noop critical=thermal(28%) energy=97
t=6800 A0 gather critical=thermal(28%) energy=97
t=6815 A1 process critical=thermal(28%) energy=100
t=6869 A1 deposit critical=thermal(27%) energy=100
t=6903 A1 process critical=thermal(29%) energy=100
t=6939 A1 deposit critical=thermal(29%) energy=100
t=6954 A1 process critical=thermal(30%) energy=100
t=7003 A1 deposit critical=thermal(30%) energy=100
t=7021 A1 process critical=power(31%) energy=100
t=7046 A0 noop critical=power(30%) energy=92
t=7060 A0 process critical=power(30%) energy=94
t=7073 A1 deposit critical=power(30%) energy=100
t=7115 A0 deposit critical=power(29%) energy=100
t=7153 A0 process critical=power(29%) energy=100
t=7193 A0 deposit critical=power(28%) energy=100
t=7216 A0 process critical=power(28%) energy=100
t=7257 A0 deposit critical=power(27%) energy=100
t=7283 A0 process critical=power(27%) energy=100
t=7315 A1 gather critical=power(26%) energy=100
t=7350 A0 deposit critical=power(25%) energy=100
t=7364 A1 gather critical=power(25%) energy=100
t=7435 A1 gather critical=power(24%) energy=99
t=7476 A1 gather critical=power(23%) energy=99
t=7608 A0 gather critical=power(21%) energy=100
t=7626 A0 gather critical=power(21%) energy=100
t=7644 A0 gather critical=power(21%) energy=99
t=7690 A0 gather critical=power(20%) energy=99
t=7735 A1 noop critical=power(19%) energy=92
t=7788 A1 process critical=power(18%) energy=100
t=7819 A1 deposit critical=power(18%) energy=100
t=7863 A1 process critical=power(23%) energy=100
t=7913 A1 deposit critical=power(22%) energy=100
t=7922 A1 process critical=power(28%) energy=100
t=7961 A1 deposit critical=power(27%) energy=100
t=7985 A1 process critical=thermal(32%) energy=100
t=8018 A0 noop critical=thermal(32%) energy=94
t=8055 A1 deposit critical=thermal(31%) energy=100
t=8081 A0 process critical=thermal(31%) energy=100
t=8128 A0 deposit critical=thermal(31%) energy=100
t=8174 A0 process critical=thermal(30%) energy=100
t=8210 A0 deposit critical=thermal(30%) energy=100
t=8253 A0 process critical=thermal(29%) energy=100
t=8280 A1 gather critical=thermal(29%) energy=100
t=8347 A0 deposit critical=thermal(29%) energy=100
t=8365 A1 gather critical=thermal(28%) energy=99
t=8388 A0 process critical=thermal(28%) energy=100
t=8408 A1 gather critical=thermal(28%) energy=98
t=8437 A0 deposit critical=thermal(28%) energy=100
t=8454 A1 gather critical=thermal(27%) energy=97
t=8639 A0 gather critical=thermal(26%) energy=100
t=8657 A0 gather critical=thermal(25%) energy=99
t=8685 A1 noop critical=thermal(25%) energy=91
t=8706 A0 gather critical=thermal(25%) energy=98
t=8728 A1 process critical=thermal(25%) energy=98
t=8761 A0 gather critical=thermal(24%) energy=97
t=8792 A1 deposit critical=thermal(24%) energy=100
t=8846 A1 process critical=thermal(26%) energy=100
t=8896 A1 deposit critical=thermal(25%) energy=100
t=8916 A1 process critical=thermal(27%) energy=100
t=8959 A1 deposit critical=thermal(26%) energy=100
t=8972 A1 process critical=thermal(28%) energy=100
t=9023 A0 noop critical=thermal(28%) energy=91
t=9043 A1 deposit critical=thermal(28%) energy=100
t=9084 A0 process critical=thermal(29%) energy=100
t=9148 A0 deposit critical=thermal(29%) energy=100
t=9186 A0 process critical=power(29%) energy=100
t=9218 A0 deposit critical=power(29%) energy=100
t=9236 A0 process critical=power(29%) energy=100
t=9298 A1 gather critical=power(28%) energy=100
t=9321 A0 deposit critical=power(27%) energy=100
t=9365 A1 gather critical=power(26%) energy=99
t=9383 A0 process critical=power(26%) energy=100
t=9406 A1 gather critical=power(26%) energy=98
t=9431 A0 deposit critical=power(25%) energy=100
t=9467 A1 gather critical=power(25%) energy=97
t=9697 A0 gather critical=power(21%) energy=100
t=9731 A1 noop critical=power(20%) energy=95
t=9745 A0 gather critical=power(20%) energy=100
t=9759 A1 process critical=power(20%) energy=99
t=9802 A0 gather critical=power(19%) energy=99
t=9845 A1 deposit critical=power(19%) energy=100
t=9873 A0 gather critical=power(18%) energy=99
t=9903 A1 process critical=power(18%) energy=100
t=9970 A1 deposit critical=power(16%) energy=100
t=9989 A1 process critical=power(16%) energy=100
t=10044 A1 deposit critical=power(15%) energy=100
t=10085 A1 process critical=power(15%) energy=100
t=10133 A1 deposit critical=power(14%) energy=100
t=10167 A0 noop critical=power(13%) energy=92
t=10183 A0 process critical=power(13%) energy=94
t=10243 A0 deposit critical=power(12%) energy=100
t=10259 A0 process critical=power(18%) energy=100
t=10295 A0 deposit critical=power(17%) energy=100
t=10323 A0 process critical=power(21%) energy=100
t=10355 A1 gather critical=power(20%) energy=100
t=10364 A0 deposit critical=power(20%) energy=100
t=10392 A0 process critical=power(22%) energy=100
t=10404 A1 gather critical=power(21%) energy=100
t=10437 A0 deposit critical=power(21%) energy=100
t=10449 A1 gather critical=power(23%) energy=99
t=10475 A1 gather critical=power(22%) energy=99
t=10665 A0 gather critical=power(19%) energy=100
t=10689 A0 gather critical=power(19%) energy=100
t=10713 A0 gather critical=power(18%) energy=99
t=10743 A1 noop critical=power(18%) energy=93
t=10758 A0 gather critical=power(18%) energy=99
t=10773 A1 process critical=power(17%) energy=97
t=10817 A1 deposit critical=power(17%) energy=100
t=10845 A1 process critical=power(18%) energy=100
t=10891 A1 deposit critical=power(17%) energy=100
t=10923 A1 process critical=power(19%) energy=100
t=10971 A1 deposit critical=power(18%) energy=100
t=10995 A1 process critical=power(20%) energy=100
t=11029 A0 noop critical=power(19%) energy=92
t=11058 A1 deposit critical=power(19%) energy=100
t=11090 A0 process critical=power(20%) energy=100
t=11153 A0 deposit critical=power(19%) energy=100
t=11204 A0 process critical=power(20%) energy=100
t=11238 A0 deposit critical=power(20%) energy=100
t=11283 A0 process critical=biofilter(20%) energy=100
t=11307 A1 gather critical=biofilter(20%) energy=100
t=11337 A0 deposit critical=biofilter(20%) energy=100
t=11374 A1 gather critical=biofilter(20%) energy=100
t=11410 A0 process critical=biofilter(20%) energy=100
t=11429 A1 gather critical=biofilter(19%) energy=99
t=11470 A0 deposit critical=biofilter(19%) energy=100
t=11493 A1 gather critical=biofilter(19%) energy=99
t=11771 A1 noop critical=power(17%) energy=92
t=11776 A1 process critical=power(17%) energy=92
t=11805 A0 gather critical=power(16%) energy=100
t=11837 A1 deposit critical=power(16%) energy=100
t=11848 A0 gather critical=biofilter(17%) energy=99
t=11849 A1 process critical=biofilter(17%) energy=100
t=11865 A0 gather critical=thermal(17%) energy=99
t=11904 A1 deposit critical=power(17%) energy=100
t=11928 A0 gather critical=thermal(17%) energy=98
t=11971 A1 process critical=thermal(16%) energy=100
t=12024 A1 deposit critical=thermal(16%) energy=100
t=12050 A1 process critical=thermal(16%) energy=100
t=12100 A1 deposit critical=thermal(15%) energy=100
t=12308 A1 gather critical=thermal(13%) energy=100
t=12329 A1 gather critical=thermal(13%) energy=99
t=12356 A0 noop critical=thermal(12%) energy=90
t=12380 A1 gather critical=thermal(12%) energy=98
t=12416 A0 process critical=thermal(12%) energy=99
t=12439 A1 gather critical=thermal(12%) energy=97
t=12467 A0 deposit critical=thermal(11%) energy=100
t=12553 A0 process critical=power(12%) energy=100
t=12620 A0 deposit critical=power(11%) energy=100
t=12632 A0 process critical=power(11%) energy=100
t=12665 A0 deposit critical=power(10%) energy=100
t=12698 A0 process critical=power(10%) energy=100
t=12727 A1 noop critical=power(9%) energy=92
t=12763 A1 process critical=power(9%) energy=97
t=12796 A0 deposit critical=power(8%) energy=100
t=12834 A1 deposit critical=power(8%) energy=100
t=12879 A1 process critical=power(7%) energy=100
t=12935 A1 deposit critical=power(6%) energy=100
t=12961 A1 process critical=power(5%) energy=100
t=12994 A1 deposit critical=power(5%) energy=100
t=13006 A1 process critical=power(5%) energy=100
t=13042 A0 gather critical=power(4%) energy=100
t=13062 A1 deposit critical=power(4%) energy=100
t=13063 A0 gather critical=power(4%) energy=100
t=13118 A0 gather critical=power(3%) energy=99
t=13146 A0 gather critical=power(2%) energy=99
t=13302 A1 gather critical=power(0%) energy=100
t=13330 A1 gather critical=power(0%) energy=100
t=13372 A1 gather critical=power(0%) energy=99
t=13400 A0 noop critical=power(0%) energy=92
t=13424 A1 gather critical=power(0%) energy=99
t=13453 A0 process critical=power(0%) energy=100
t=13589 A0 deposit critical=power(0%) energy=100
t=13616 A0 process critical=power(6%) energy=100
t=13649 A0 deposit critical=power(5%) energy=100
t=13669 A0 process critical=power(7%) energy=100
t=13697 A1 noop critical=power(6%) energy=91
t=13712 A1 process critical=power(6%) energy=94
t=13741 A0 deposit critical=power(6%) energy=100
t=13765 A0 process critical=power(7%) energy=100
t=13774 A1 deposit critical=power(7%) energy=100
t=13812 A1 process critical=power(8%) energy=100
t=13825 A0 deposit critical=power(8%) energy=100
t=13858 A1 deposit critical=power(10%) energy=100
t=13861 A1 process critical=power(12%) energy=100
t=13893 A1 deposit critical=power(11%) energy=100
t=13900 A1 process critical=biofilter(12%) energy=100
t=13950 A1 deposit critical=biofilter(12%) energy=100
t=14043 A0 gather critical=biofilter(11%) energy=100
t=14074 A0 gather critical=biofilter(11%) energy=100
t=14101 A0 gather critical=biofilter(11%) energy=99
t=14124 A0 gather critical=biofilter(11%) energy=99
t=14279 A1 gather critical=power(9%) energy=100
t=14304 A1 gather critical=power(8%) energy=99
t=14336 A1 gather critical=power(8%) energy=99
t=14368 A1 gather critical=power(7%) energy=98
t=14411 A0 noop critical=power(7%) energy=93
t=14429 A0 process critical=power(6%) energy=96
t=14461 A0 deposit critical=power(6%) energy=100
t=14490 A0 process critical=power(9%) energy=100
t=14539 A0 deposit critical=power(8%) energy=100
t=14544 A0 process critical=biofilter(9%) energy=100
t=14580 A0 deposit critical=biofilter(9%) energy=100
t=14599 A0 process critical=biofilter(9%) energy=100
t=14639 A0 deposit critical=biofilter(9%) energy=100
t=14794 A1 noop critical=biofilter(8%) energy=95
t=14829 A1 process critical=biofilter(8%) energy=100
t=14887 A1 deposit critical=biofilter(8%) energy=100
t=14914 A1 process critical=biofilter(7%) energy=100
t=14934 A0 gather critical=biofilter(7%) energy=100
t=14953 A1 deposit critical=biofilter(7%) energy=100
t=14974 A0 gather critical=biofilter(7%) energy=99
t=15003 A1 process critical=power(7%) energy=100
t=15015 A0 gather critical=power(7%) energy=99
t=15070 A1 deposit critical=power(6%) energy=100
t=15105 A0 gather critical=power(5%) energy=98
t=15144 A1 process critical=power(4%) energy=100
t=15199 A1 deposit critical=power(4%) energy=100
t=15423 A1 gather critical=power(0%) energy=100
t=15470 A1 gather critical=power(0%) energy=100
t=15491 A1 gather critical=power(0%) energy=99
t=15525 A0 noop critical=power(0%) energy=91
t=15536 A1 gather critical=power(0%) energy=99
t=15555 A0 process critical=power(0%) energy=95
t=15683 A0 deposit critical=power(0%) energy=100
t=15723 A0 process critical=power(0%) energy=100
t=15834 A1 noop critical=power(0%) energy=94
t=15848 A0 deposit critical=power(0%) energy=100
t=15862 A1 process critical=power(0%) energy=98
t=15864 A0 process critical=power(0%) energy=100
t=15990 A1 deposit critical=power(0%) energy=100
t=16025 A0 deposit critical=power(5%) energy=100
t=16048 A1 process critical=power(5%) energy=100
t=16075 A0 process critical=power(5%) energy=100
t=16095 A1 deposit critical=power(4%) energy=100
t=16130 A1 process critical=power(6%) energy=100
t=16136 A0 deposit critical=power(6%) energy=100
t=16164 A1 deposit critical=power(5%) energy=100
t=16208 A1 process critical=power(6%) energy=100
t=16243 A1 deposit critical=power(6%) energy=100
t=16359 A0 gather critical=power(6%) energy=100
t=16393 A0 gather critical=power(5%) energy=100
t=16422 A0 gather critical=power(5%) energy=99
t=16456 A1 gather critical=power(4%) energy=100
t=16486 A0 gather critical=power(4%) energy=99
t=16492 A1 gather critical=power(4%) energy=100
t=16528 A1 gather critical=power(3%) energy=99
t=16575 A1 gather critical=power(2%) energy=99
t=16733 A0 noop critical=power(0%) energy=90
t=16748 A0 process critical=power(0%) energy=93
t=16848 A1 noop critical=power(0%) energy=94
